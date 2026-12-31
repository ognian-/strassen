"""Count every clean tree without fixing the privately cheapest repairs first."""

import argparse
import json
from collections import Counter
from fractions import Fraction
from functools import cache
from pathlib import Path

from ..fiftyfive.polechoice import I, J, code
from ..fiftynine.gainsieve import registers
from ..fiftyseven.calibrations_poles import decode
from ..fortyseven.common import past


def census(T, X, Y, archive):
    # Records of first bits used only as a necessary filter for a final read.
    count = (X | Y).bit_length()
    probe = [0] * count
    for j, L in enumerate(T):
        for i, k in enumerate(L[0].to_bytes((count + 7) // 8, "little")):
            while k:
                z = (k & -k).bit_length() - 1
                probe[8 * i + z] |= 1 << j
                k &= k - 1

    def trials(S):
        x, y, p = S
        for j, L in enumerate(T):
            z = L[p.count(j)]
            q = tuple(sorted((*p, j)))
            u = x & z
            v = y & z
            yield j, (x ^ u, y ^ v, q), (u, v, q)

    def splits(S):
        x, y, p = S
        assert x and y
        a, b = probe[x.bit_length() - 1], probe[y.bit_length() - 1]
        cand = a ^ b
        cand &= b ^ probe[(x & -x).bit_length() - 1]
        cand &= a ^ probe[(y & -y).bit_length() - 1]
        for j in p:
            cand |= 1 << j
        while cand:
            j = (cand & -cand).bit_length() - 1
            cand &= cand - 1
            z = T[j][p.count(j)]
            u = x & z
            if u and u != x:
                continue
            v = y & z
            if (not u and v == y) or (not v and u == x):
                yield f"1{j:06b}" + ("0100" if u else "0001")

    def best(S):
        x, y, p = S
        if not x or not y:
            return "01" if y else "00"
        if len(p) == 3:
            return next(splits(S), None)
        return least(S)

    @cache
    def least(S):
        w = next(splits(S), None)
        if w:
            return w
        for j, L, R in trials(S):
            r = best(R)
            if r and (l := best(L)):
                v = f"1{j:06b}" + l + r
                w = min(w or v, v, key=lambda a: (len(a), a))
        return w

    states = []

    @cache
    def repair(S):
        s = best(S)
        if not s:
            return -1
        H = frozenset(splits(S)) if len(s) == 11 else frozenset()
        r = len(states)
        states.append((S, s, H))
        return r

    def subtree(S):
        x, y, p = S
        if not x or not y:
            return [((0, 0, ()), 1, "01" if y else "00")]
        if len(p) == 3:
            words = list(splits(S))
            return (
                [(((x | y).bit_count(), 0, ()), len(words), words[0])] if words else []
            )
        return inner(S)

    @cache
    def inner(S):
        x, y, _p = S
        n = (x | y).bit_count()
        counts = Counter()
        first = {}
        for j, L, R in trials(S):
            if not (v := subtree(R)) or not (u := subtree(L)):
                continue
            t = repair((x, y, L[2]))
            w = (t,) if t >= 0 else ()
            for (a, b, f), m, l in u:
                for (A, B, F), M, r in v:
                    s = f"1{j:06b}" + l + r
                    key = (len(s), a + A + n, b + B + n * bool(w), w + f + F)
                    counts[key] += m * M
                    first[key] = min(first.get(key, s), s)
        # Keep distinct word lengths in separate records.
        return tuple((key[1:], m, first[key]) for key, m in counts.items())

    clean = subtree((X, Y, ()))
    inner.cache_clear()
    least.cache_clear()
    repair.cache_clear()
    assert sum(m for _, m, _ in clean) == archive["total"]
    print(len(clean), len(states), flush=True)

    def tail(S):
        # A child may be pure in just one invocation, so test all together.
        if not any(x for x, y, p in S):
            return "01"
        if not any(y for x, y, p in S):
            return "00"
        for j, L in enumerate(T):
            z = [L[p.count(j)] for x, y, p in S]
            if all(not x & w and not y & ~w for (x, y, _), w in zip(S, z, strict=True)):
                return f"1{j:06b}0001"
            if all(not y & w and not x & ~w for (x, y, _), w in zip(S, z, strict=True)):
                return f"1{j:06b}0100"

    @cache
    def common(B):
        if len(B) == 1:
            return states[B[0]][1]
        opts = set.intersection(*(set(states[t][2]) for t in B))
        if opts:
            return min(opts)
        if max(len(states[t][0][2]) for t in B) > 2:
            return None
        if max(len(states[t][1]) for t in B) > 29:
            return None
        choice = None
        S = [states[t][0] for t in B]
        for rows in zip(*(trials(s) for s in S), strict=True):
            l = tail([r[1] for r in rows])
            if l and (h := tail([r[2] for r in rows])):
                v = f"1{rows[0][0]:06b}" + l + h
                choice = min(choice or v, v, key=lambda w: (len(w), w))
        return choice

    @cache
    def books(B, tied):
        if not B:
            return ((0, 0, ()),)
        rows = {}
        for mask in range(1, 1 << len(B), 2):
            C = tuple(t for i, t in enumerate(B) if mask >> i & 1)
            w = common(C)
            if not w or (tied and any(len(states[t][1]) != len(w) for t in C)):
                continue
            R = tuple(t for i, t in enumerate(B) if not mask >> i & 1)
            cnt = mask.bit_count()
            for k, val, plan in books(R, tied):
                joint = tuple((w, i) for i in range(len(B)) if mask >> i & 1)
                other = [i for i in range(len(B)) if not mask >> i & 1]
                rest = tuple((doc, other[i]) for doc, i in plan)
                assert cnt + len(rest) == len(B)
                record = (k + 1, val + len(w), joint + rest)
                rows[k + 1] = min(record, rows.get(k + 1, record))
        return tuple(sorted(rows.values()))

    def quote(P, B, tied):
        return min(
            (v + P * k.bit_length() + P.bit_length(), sorted(plan, key=lambda r: r[1]))
            for k, v, plan in books(B, tied)
        )

    def replay(s, plan):
        tree, left = decode(s)
        assert not left
        S = []
        count = total = paid = 0

        def apply(t, x, y, p):
            if type(t) is int:
                assert not (x if t else y)
                return
            assert len(p) < 4
            j, l, r = t
            w = T[j][p.count(j)]
            q = p + (j,)
            if x & ~w or y & ~w:
                apply(l, x & ~w, y & ~w, q)
            if x & w or y & w:
                apply(r, x & w, y & w, q)

        def visit(t, x, y, p):
            nonlocal count, total, paid
            if type(t) is int:
                assert not (x if t else y)
                return
            j, l, r = t
            assert x and y and len(p) < 4
            count += 1
            total += (x | y).bit_count()
            w = T[j][p.count(j)]
            q = p + (j,)
            if len(q) < 4 and (a := live.get((x, y, tuple(sorted(q))))) is not None:
                z = plan[len(S)][0]
                u, left = decode(z)
                assert not left
                apply(u, x, y, q)
                S.append([count - 1, z])
                assert len(z) >= len(states[a][1])
                paid += (x | y).bit_count()
            visit(l, x & ~w, y & ~w, q)
            visit(r, x & w, y & w, q)

        visit(tree, X, Y, ())
        assert len(plan) == len(S) and len(s) == 9 * count + 2
        return total, paid, S

    live = {s: t for t, (s, w, H) in enumerate(states)}
    checked = Counter()
    witnesses = {}
    out = Counter()
    scores = Counter()
    rates = {}
    overall = 0
    roots = Counter()
    for (a, b, F), m, s in clean:
        p = (len(s) - 2) // 9
        private = tuple(states[t][1] for t in F)
        root = next((len(states[t][1]) for t in F if len(states[t][0][2]) == 1), 0)
        roots[root] += m
        fixed = set(private)
        D = sum(map(len, private))
        Q = sum(map(len, fixed))
        H = p * len(fixed).bit_length() + p.bit_length()
        k = (len(s), a, b, len(F), D, Q, H)
        checked[k] += m
        inline = D + p
        tied, _ = quote(p, F, True)
        anyprice, plan = quote(p, F, False)
        assert anyprice <= tied <= Q + H
        fees = [min(inline, z) for z in [Q + H, tied, anyprice]]
        total = len(s) + 1 + fees[-1]
        rate = Fraction(b, a)
        delta = (Q + H - tied, tied - anyprice, fees[0] - fees[1], fees[1] - fees[2])
        out[delta] += m
        scores[total] += m
        t, u, docs = replay(s, plan)
        assert (t, u) == (a, b)
        assert (
            anyprice
            == sum(map(len, {z for _, z in docs}))
            + p * len({z for _, z in docs}).bit_length()
            + p.bit_length()
        )
        witness = [s, a, b, D, Q + H, tied, anyprice, docs]
        witnesses[delta] = min(witness, witnesses.get(delta, witness))
        rates[total] = min((-rate, witness), rates.get(total, (-rate, witness)))
        overall += m * a
    assert checked == Counter({tuple(k): m for k, m, s in archive["plans"]})
    front = []
    r = 0
    for fee, (v, w) in sorted(rates.items()):
        if -v > r:
            front.append([fee, w])
            r = -v
    for method in (common, books):
        method.cache_clear()
    return {
        "classes": len(clean),
        "visits": overall,
        "root": sorted(roots.items()),
        "gains": [[list(k), m, witnesses[k]] for k, m in sorted(out.items())],
        "prices": sorted(scores.items()),
        "front": front,
    }


def run():
    old = past(58, "calibrations_poles")
    R, T = registers()
    a, b, c = (R[j] >> 2 for j in (J, I, 0))
    return {
        k: census(T, code(~z), code(z), old[k]) for k, z in (("A", a > b), ("C", c > a))
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True, type=Path)
    p.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
