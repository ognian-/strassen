"""Hybrid dot and decomposition plans on the expanded host neighborhood."""

import json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product

from ..campaign14 import ARCHIVE
from ..fourteen import compiler as old
from ..geometry import indices

x = old.x


def library():
    hosts, ids = old.library()
    s = json.loads((ARCHIVE / "search.json").read_text())
    for (i, path), price in zip(s["routes"], s["prices"], strict=True):
        if price == 66:
            h = hosts[i]
            for j in path:
                h = list(x.a.x.flips(h))[j][1]
            if h not in hosts:
                hosts.append(h)
    return hosts, ids[111]


def support(h):
    return [sum(1 << j for j, v in enumerate(w) if v) for a, b, w in h]


def inclusion(src, tgt):
    mates = {}

    def extend(i, seen):
        for j, t in enumerate(tgt):
            if j in seen or src[i] & ~t:
                continue
            seen.add(j)
            if j not in mates or extend(mates[j], seen):
                mates[j] = i
                return True
        return False

    for i in range(len(src)):
        seen = set()
        if not extend(i, seen):
            return dict(left=sorted([i] + [mates[j] for j in seen]), right=sorted(seen))
    return dict(order=[mates[j] for j in range(len(tgt))])


def search(times, inputs):
    hosts, base = library()
    forest = [
        s["forest_one"]
        for s in json.loads((x.a.x.NINE / "compiler.json").read_text())["smirnov-2"]["stages"]
    ]
    jobs = {}
    paths = {}
    for i, host in enumerate(hosts):
        for path, h in x.a.walks(host):
            paths.setdefault(h, (i, path))
    links = [
        [jobs.setdefault((axis, v), len(jobs)) for axis, v in enumerate(zip(*host))]
        for host in paths
    ]
    with ProcessPoolExecutor(4) as pool:
        stages = list(pool.map(x.stage, ((i, rows, forest[i]) for i, rows in jobs), chunksize=2))
    prices = [x.a.x.f.verify([stages[i] for i in ids]) for ids in links]
    ref = support(hosts[base])
    distinct = {}
    ids = []
    for h in paths:
        ids.append(distinct.setdefault(tuple(support(h)), len(distinct)))
    cases = []
    for target in distinct:
        cert = inclusion(ref, target)
        better = [
            m
            for m in range(1, 512)
            if sum(bool(m & t) for t in target) < sum(bool(m & t) for t in ref)
        ]
        if "order" in cert and better:
            raise ArithmeticError("embedding")
        cases.append(
            dict(
                target=target, certificate=cert, better=len(better), first=next(iter(better), None)
            )
        )
    return dict(
        roots=len(hosts),
        stages=len(jobs),
        routes=list(paths.values()),
        prices=prices,
        ref=ref,
        ids=ids,
        cases=cases,
    )


def sign(a):
    return next(v for v in a if v)


def orient(a):
    return tuple(sign(a) * v for v in a)


def embed(v, axis, j):
    row = [0] * 9
    for i, x in enumerate(v):
        row[3 * j + i if not axis else i * 3 + j] = x
    return tuple(row)


def bases():
    def cross(a, b):
        return tuple(a[i - 2] * b[i - 1] - a[i - 1] * b[i - 2] for i in range(3))

    forms = [v for v in product((-1, 0, 1), repeat=3) if any(v) and sign(v) > 0]
    for a, b, c in combinations(forms, 3):
        inv = cross(b, c), cross(c, a), cross(a, b)
        det = sum(x * y for x, y in zip(a, inv[0]))
        if abs(det) != 1 or any(abs(z) > 1 for r in inv for z in r):
            continue
        pairs = [(u, tuple(det * z for z in v)) for u, v in zip((a, b, c), inv)]
        for i, j in product(range(3), repeat=2):
            if sum(u[i] * v[j] for u, v in pairs) != (i == j):
                raise ArithmeticError("dot")
        yield pairs


def compact(options):
    # A reusable preparation is an actual signed pair, shared across dots.
    keep = {}
    for mask, (saved, path) in sorted(options.items(), key=lambda z: (z[0].bit_count(), -z[1][0])):
        if not any(k & mask == k and h >= saved for k, (h, _) in keep.items()):
            keep[mask] = (saved, path)
    return keep


def run(times, inputs):
    panel = json.loads((ARCHIVE / "compiler.json").read_text())
    hosts, _ = library()
    lib = list(bases())
    letters = {}
    dot = []
    for i in range(9):
        choices = []
        for j, pairs in enumerate(lib):
            mask = 0
            large = 0
            keys = set()
            for u, v in pairs:
                a = embed(u, 0, i // 3)
                b = embed(orient(v), 1, i % 3)
                keys.add((a, b))
                for axis, w in enumerate((a, b)):
                    k = sum(map(abs, w))
                    if k > 1:
                        flag = 1 << letters.setdefault((axis, w), len(letters))
                        mask |= flag
                        if k > 2:
                            large |= flag
            choices.append((j, keys, mask, large))
        dot.append(choices)

    @lru_cache(None)
    def menu(i, products, known):
        opts = {0: (0, ())}
        for j, keys, mask, large in dot[i]:
            if large & ~known:
                continue
            hit = len(keys & products)
            if hit > opts.get(mask & ~known, (0,))[0]:
                opts[mask & ~known] = (hit, ((i, j),))
        return compact(opts)

    prices = [1, 8, 12, 16, 24, 32, 64, 128]
    # For each product count retain a cheapest witness at that count.
    ledgers = [{} for m in range(512)]
    for m in range(1, 512):
        k = m.bit_count()
        ledgers[m][3 * k] = [2 * k, -1, 0, (), 0]
    counts = Counter()
    for j, (host, cert) in enumerate(zip(hosts, panel["certificates"], strict=True)):
        active = support(host)
        delta = {
            m: v
            for on, off, v in cert["cubes"]
            for m in range(1, 512)
            if m & on == on and not m & off
        }
        keys = [(orient(a), orient(b)) for a, b, c in host]
        if len(set(keys)) != 23:
            raise ArithmeticError("slots")
        for m, row in enumerate(panel["baseline"], 1):
            p, a, b, c = [x + y for x, y in zip(row, delta.get(m, [0] * 4))]
            used = frozenset(v for v, s in zip(keys, active) if s & m)
            if len(used) != p:
                raise ArithmeticError("active")
            known = sum(
                1 << idx for (axis, w), idx in letters.items() if any(k[axis] == w for k in used)
            )

            def record(r, choices):
                for extra, (saved, how) in choices.items():
                    count = p + 3 * r.bit_count() - saved
                    add = a + b + c + 2 * r.bit_count() + extra.bit_count()
                    counts["plans"] += 1
                    if saved:
                        counts["shared"] += 1
                    old = ledgers[m | r].get(count)
                    if old is None or old[0] > add:
                        ledgers[m | r][count] = [add, j, m, how, saved]

            work = {0: {0: (0, ())}}
            record(0, work[0])
            for i in indices(511 ^ m):
                opts = menu(i, used, known)
                for r, plans in list(work.items()):
                    nxt = {}
                    for u, (h, path) in plans.items():
                        for v, (k, steps) in opts.items():
                            if h + k > nxt.get(u | v, (-1,))[0]:
                                nxt[u | v] = (h + k, path + steps)
                    work[r | 1 << i] = compact(nxt)
                    record(r | 1 << i, work[r | 1 << i])
    curves = []
    trials = {}
    for m in range(1, 512):
        choices = ledgers[m]
        rows = []
        for p, (a, *plan) in sorted(choices.items()):
            lo = max(
                [Fraction(0)] + [Fraction(a - r[0], q - p) for q, r in choices.items() if q > p]
            )
            hi = min((Fraction(r[0] - a, p - q) for q, r in choices.items() if q < p), default=None)
            if hi is None or hi > lo:
                rows.append([p, a, str(lo), str(hi) if hi is not None else None, *plan])
        curves.append(rows)
    for price in prices:
        oldcost = [
            min(3 * m.bit_count() * price + 2 * m.bit_count(), old.price(v, price))
            for m, v in enumerate(panel["baseline"], 1)
        ]
        best = [
            min((p * price + a, p, h) for p, a, lo, u, j, m, path, h in rows) for rows in curves
        ]
        if any(c > r for r, (c, _, _) in zip(oldcost, best)):
            raise ArithmeticError("price")
        trials[price] = dict(
            before=sum(oldcost),
            after=sum(c for c, _, _ in best),
            wins=sum(c < r for r, (c, _, _) in zip(oldcost, best)),
            shared=sum(h > 0 for _, _, h in best),
        )
    return dict(bases=lib, letters=len(letters), counts=counts, curves=curves, prices=trials)
