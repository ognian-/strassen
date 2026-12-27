"""Minimum incoming names under paid route, page, or residual checkpoints."""

from collections import Counter
from functools import cache
from itertools import accumulate
from math import comb

import numpy as np

from ..fiftyfour import _pages, levels
from ..fiftyfour.common import old, past
from ..fiftythree.streaming import step
from .deadline import tail


@cache
def tree(key):
    # Number of visits, accepted leaves, winning offset, winning fork prefixes.
    n, s, _ = key
    if not s:
        return 1, 1, 0, ()
    visits = 1
    leaves = 0
    opts = []
    kids = list(_pages.children(*key))
    for child in kids:
        v, c, b, f = tree(child)
        visits += v
        leaves += c
        if c:
            t = int(child[1] != s)
            opts.append((b * (3 if t else 1) + t * (1 << (n - 1)), t, v, f))
    if not leaves:
        return visits, 0, -1, ()
    B, bit, V, F = max(opts)
    if len(kids) == 2:
        F = ((str(bit), 1 + V),) + tuple((str(bit) + z, x + 1) for z, x in F)
    else:
        F = tuple((z, x + 1) for z, x in F)
    return visits, leaves, B, F


def record(key, q):
    visits, count, offset, prefix = tree(key)
    n, s, r = key
    assert count > 0 and offset == _pages.page(n, s)[4][r]
    if q < 2:
        return []
    # payload, query visits, payload bits (literal or route)
    options = [(0, 1, (3**n).bit_length())] + [
        (int("1" + w, 2), v, len(w)) for w, v in prefix
    ]
    return [
        ((35 + d + 7) // 8, q * (visits - v) - visits, f, v)
        for f, v, d in options
        if q * (visits - v) > visits
    ]


def lookup(key, code):
    if not code:
        return 1, tree(key)[2]
    bits = bin(code)[3:]

    def replay(key, i):
        n, s, _r = key
        if i == len(bits):
            return tree(key)[0], tree(key)[2]
        children = list(_pages.children(*key))
        pairs = [(int(z[1] != s), z) for z in children]
        if len(pairs) == 2:
            pairs = [(b, z) for b, z in pairs if b == int(bits[i])]
            i += 1
        ((b, z),) = pairs
        v, B = replay(z, i)
        return v + 1, (3 if b else 1) * B + b * (1 << (n - 1))

    return replay(key, 0)


def cohorts():
    rows = Counter()
    later = Counter()
    first = {}
    missed = 0
    for start in range(1, 8193):
        x = start
        s = B = 0
        for n in range(1, 15):
            b = x & 1
            if b:
                B = 3 * B + 2 ** (n - 1)
                s += 1
            x = step(x)
            goal = first.setdefault((x, n, n + s), start)
            key = n, s, B % 3**s
            assert tree(key)[2] == B + 3**s * (start - goal)
            if start <= 4096:
                rows[key] += 1
            elif x > 4096:
                later[key] += 1
                missed += goal < 4097
    assert rows == _pages.workload()
    return rows, later, missed


def replay_pages(W, names):
    chosen = set(map(tuple, names))

    @cache
    def trace(key):
        if not key[1]:
            return 1
        if key[:2] in chosen:
            return 1
        return 1 + sum(trace(z) for z in _pages.children(*key))

    return [sum(comb(*z) for z in chosen), sum(q * trace(k) for k, q in W.items())]


def total(W):
    return sum(tree(k)[0] * q for k, q in W.items())


def price(W, bank):
    build = sum(tree(k)[0] for k in bank)
    hits = lookups = visits = bits = 0
    for k, q in W.items():
        v = tree(k)[0]
        if k in bank:
            code, bytesize = bank[k]
            cost, b = lookup(k, code)
            assert b == tree(k)[2]
            visits += q * cost
            hits += q
            if code:
                lookups += q
            bits += q * bytesize * 8
        else:
            visits += q * v
    return [build, visits, hits, lookups, bits, build + visits]


def options(W, mode):
    for k, q in sorted(W.items()):
        z = record(k, q)
        if mode == "literal":
            z = [a for a in z if not a[2]]
        if mode == "fork":
            z = [a for a in z if a[2]]
        if z:
            yield k, z


def forced(rows, cap=40):
    # All optimal choices in the first few bytes, with union and intersection.
    best = [(0, 1, frozenset(), frozenset())] * (cap + 1)
    for k, z in rows:
        nxt = best.copy()
        added = {k}
        for d, g, _, _ in z:
            for i in range(d, cap + 1):
                old, count, U, V = best[i - d]
                val, tie, A, B = nxt[i]
                if old + g > val:
                    nxt[i] = old + g, count, U | added, V | added
                elif old + g == val:
                    nxt[i] = val, count + tie, A | U | added, B & (V | added)
        best = nxt
    changes = []
    for i, (_, a, _, V) in enumerate(best[:-1]):
        Y, b, U, _ = best[i + 1]
        if V - U:
            changes.append([i, best[i][0], Y, a, b, sorted(V - U)])
    return changes


def bank_dp(W, T, mode):
    # Fixed local tie order, omit before any hint, then literal then shortest.
    rows = list(options(W, mode))
    zmax = 65536 // 8 - 64 - 1
    table = np.zeros((len(rows), zmax + 1), np.uint8)
    prev = np.zeros(zmax + 1, np.int32)
    assert total(W) < 2**30
    for i, (_, records) in enumerate(rows):
        best = prev.copy()
        for code, (width, gain, _, _) in enumerate(records, 1):
            after = prev[:-width] + gain
            table[i, width:][after > best[width:]] = code
            np.maximum(best[width:], after, out=best[width:])
        prev = best

    def choose(cap):
        if cap <= 512:
            return {}, 0
        n = cap // 8 - 65
        bank = {}
        need = n
        for i in reversed(range(len(rows))):
            idx = table[i, need]
            if idx:
                key, choices = rows[i]
                d, _, c, _ = choices[int(idx) - 1]
                bank[key] = (c, d)
                need -= d
        return bank, int(prev[n])

    result = []
    for cap in (512, 1024, 8192, 65536):
        Z, gain = choose(cap)
        build, visits, hits, forks, bits, allin = price(W, Z)
        assert allin == total(W) - gain
        names = sorted([*k, c] for k, (c, _) in Z.items())
        used = 8 * (int(bool(Z)) + sum(d for c, d in Z.values()))
        assert used + 512 <= cap
        result.append(
            {
                "cap": cap,
                "used": used,
                "count": len(Z),
                "routes": sum(bool(v) for v, d in Z.values()),
                "sample": names[:3],
                "train": [build, visits, hits, forks, bits, allin],
                "test": price(T, Z),
            }
        )
    changes = []
    # Independent exclusion certificate for capacities fitting a single record.
    winners = None
    for b in range(5, 10):
        allmoves = [
            (g, k, c) for k, records in rows for d, g, c, _ in records if d <= b
        ]
        if not allmoves:
            continue
        best = max(allmoves)[0]
        names = {(k, c) for g, k, c in allmoves if g == best}
        assert best == int(prev[b])
        if names != winners:
            changes.append(
                [b, best, len(names), [list(x[0]) + [x[1]] for x in sorted(names)[:3]]]
            )
        winners = names
    return {"menu": mode, "compare": result, "early": changes, "forced": forced(rows)}


def level_table(w, seed, check):
    """Price a minimum or a successor at every threshold in the twin table."""
    n, s = len(w), w.count("1")
    power = [3**i for i in range(s + 1)]
    debt = levels.debt(w)
    visits = []
    winners = []
    for j in range(0, s + 1, 2):
        t = s - j
        d = debt
        steps = 0
        if d >= (1 << n) + power[t] - (2 << t):
            for m in range(n, 0, -1):
                if not levels.allowed(d, t, m, power):
                    break
                d, t = levels.advance(d, t, power)
                steps += 1
        if steps == n and d == 0 and t == 0:
            winners.extend((j, j + 1))
        visits.append(steps)
    assert winners == check
    prefix = list(accumulate(visits, initial=0))
    good = [j // 2 for j in winners[::2]]
    b = len(visits).bit_length()
    future = 0
    gaps = []
    start = 0
    for g in [*good, len(visits)]:
        end = g + int(g < len(visits))
        blind = sum(prefix[end] - prefix[j] for j in range(start, end))
        future += blind
        save = blind - (end - start) * n * int(g < len(visits))
        if save:
            gaps.append([save, start, g])
        start = end
    gaps.sort(reverse=True)
    table = [
        [i, i * 2 * b, future - sum(v[0] for v in gaps[:i])]
        for i in sorted({0, 1, min(4, len(gaps)), len(gaps)})
        if i <= len(gaps)
    ]
    return [
        seed,
        n,
        s,
        winners[0],
        prefix[good[0] + 1],
        b,
        n,
        prefix[-1],
        len(visits),
        table,
        gaps[:3],
    ]


def run(times, inputs):
    W, T, missed = cohorts()
    prior = past(54, "slices")
    assert len(W) == prior["keys"] and sum(W.values()) == prior["queries"]
    pages = []
    for c in (1024, 8192, 65536):
        for h in (c, c - 112):
            row = prior["winners"][str(h)]
            names = row["pages"]
            score = replay_pages(W, names)
            assert sum(score) == row["table"]["charge"][0]
            pages.append([c, c - h, *score, *replay_pages(T, names)])
    banks = [bank_dp(W, T, mode) for mode in ("literal", "fork", "both")]
    tests = []
    for z, b in zip(
        old("spaced")["examples"], past(54, "levels")["paths"], strict=True
    ):
        t = level_table(z["W"], z["k"], b["levels"])
        assert t[4] == b["measure"]["least"][1] and t[7] == b["measure"]["paired"][1]
        tests.append(t)
    w = tail(1024)
    t = level_table(w, 1024, levels.direct(w))
    return {
        "base": [len(W), sum(W.values()), total(W)],
        "filtered": [len(T), sum(T.values()), total(T), missed],
        "pages": pages,
        "banks": banks,
        "thresholds": tests,
        "new": t,
    }
