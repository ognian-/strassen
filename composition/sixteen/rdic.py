"""Isolate the missed base and test portable identities on new observations."""

import json
from collections import Counter
from functools import lru_cache
from time import perf_counter
from ..campaign15 import ARCHIVE
from ..fifteen.rdic import XIV, XIII, u, prev, basis, indices, HOLD, FRESH

NEXT = tuple(range(56, 68))


def study(r, source, loops):
    level = r["level"]
    axes = (*u.BASES, r["base"])
    pool = source["library"] + r["trained"]
    functions = basis(c["functional"] for c in pool)
    obs = {b: u.observe(loops, b) for b in (*axes, 53, *NEXT)}

    @lru_cache(None)
    def single(k, deleted):
        a = {(k, j): v for j, v in enumerate(obs[k]) if j != deleted}
        return a, u.flags(u.reduce_flags(list(a.values()), depth=level))[-1]

    def trial(m, drop, b):
        chosen = [axes[i] for i in indices(m)] + [b]
        parts = [single(k, drop[1] if drop and drop[0] == k else None) for k in chosen]
        rows = {k: v for p, _ in parts for k, v in p.items()}
        sep = basis(v for _, g in parts for v in g)
        joint = u.flags(u.reduce_flags(list(rows.values()), depth=level))[-1]
        gap = len(joint) - len(sep)
        # Gain in the intersection of the library span with the joint
        # constraints versus its intersection with the separate ones.
        loss = len(basis(joint + functions)) - len(basis(sep + functions))
        return rows, sep, joint, gap, loss

    gaps = {53: [], 58: []}
    missed = []
    proofs = []
    total = Counter()
    for m, b, drop, *_ in r["cases"]:
        if b != HOLD[FRESH.index(53)]:
            continue
        rows, sep, joint, gap, loss = trial(m, drop, 53)
        total["cases"] += 1
        total["positive"] += int(gap > 0)
        if not gap or gap > loss:
            continue
        total["missed"] += 1
        if not any(
            all(k in rows for k in c["rows"]) and prev.outside(sep, c["functional"]) for c in proofs
        ):
            proofs.append(prev.small(rows, len(loops), level, sep))
        f = next(v for v in joint if prev.outside(sep, v))
        gaps[53].append((sep, f))
        missed.append([m, drop, len(sep), len(joint), loss, len(basis(sep + functions)), f])

    def witness(c):
        return [obs[k][j] for k, j in c["rows"]]

    lib = [witness(c) for c in proofs]

    def applies(c, values, rows, sep):
        return prev.outside(sep, c["functional"]) and all(v in rows.values() for v in values)

    cover = [[] for c in proofs]
    for i, (m, drop, *_) in enumerate(missed):
        rows, sep, *_ = trial(m, drop, 53)
        for j, c in enumerate(proofs):
            if applies(c, lib[j], rows, sep):
                cover[j].append(i)
    fresh = {}
    for b in NEXT:
        tally = Counter()
        for m, k, drop, *_ in r["cases"]:
            if k != HOLD[0]:
                continue
            rows, sep, joint, gap, loss = trial(m, drop, b)
            tally["cases"] += 1
            if gap:
                tally["truth"] += 1
                if b == 58 and loss == gap:
                    if gap != 1:
                        raise ArithmeticError("higher gap")
                    gaps[58].append((sep, next(v for v in joint if prev.outside(sep, v))))
                if loss < gap:
                    tally["span"] += 1
                elif any(applies(c, v, rows, sep) for c, v in zip(proofs, lib)):
                    tally["transfer"] += 1
                elif any(
                    prev.outside(sep, c["functional"]) and not prev.outside(joint, c["functional"])
                    for c in proofs
                ):
                    tally["function"] += 1
                else:
                    tally["miss"] += 1
        fresh[b] = tally
    meeting = {
        tag: affine(cases, len(loops))
        for tag, cases in [("53", gaps[53]), ("58", gaps[58]), ("both", gaps[53] + gaps[58])]
    }
    modulo = {
        tag: affine([(basis(s + functions), f) for s, f in cases], len(loops))
        for tag, cases in [("53", gaps[53]), ("58", gaps[58]), ("both", gaps[53] + gaps[58])]
    }
    return dict(
        modulo=modulo,
        width=len(loops),
        affine=meeting,
        minimum=minimum(cover, len(missed)),
        level=level,
        rank=len(functions),
        total=total,
        proofs=proofs,
        cover=cover,
        missed=missed,
        fresh=fresh,
    )


def run(times, inputs):
    panel = json.loads((XIV / "rdic.json").read_text())
    source = json.loads((XIII / "rdic.json").read_text())
    loops = next(c["loops"] for c in u.charts() if c["centre"] == 3070663)
    return [
        study(r, q, loops) for r, q in zip(panel, source, strict=True) if r["centre"] == 3070663
    ]


def affine(cases, width):
    # Intersect f_i+S_i using equations for the orthogonal complements.
    piv = {}
    for s, f in cases:
        echelon = sorted(basis(s))
        heads = {x.bit_length() - 1 for x in echelon}
        for j in range(width):
            if j in heads:
                continue
            u0 = 1 << j
            for row in echelon:
                if (row & u0).bit_count() % 2:
                    u0 |= 1 << (row.bit_length() - 1)
            y = (f & u0).bit_count() % 2
            while u0:
                k = u0.bit_length() - 1
                if k not in piv:
                    piv[k] = (u0, y)
                    break
                v, z = piv[k]
                u0 ^= v
                y ^= z
            if not u0 and y:
                return None
    target = 0
    for j, (row, y) in sorted(piv.items()):
        if (row & target).bit_count() % 2 != y:
            target |= 1 << j
    if any(prev.outside(s, target ^ f) for s, f in cases):
        raise ArithmeticError("affine meeting")
    return [width - len(piv), target]


def minimum(cover, n):
    from itertools import combinations

    for i in range(len(cover) + 1):
        for ids in combinations(range(len(cover)), i):
            if len({v for j in ids for v in cover[j]}) == n:
                return ids
    raise ArithmeticError("cover")


def union(times, inputs):
    from random import Random
    from statistics import median

    data = json.loads((ARCHIVE / "union.json").read_text())
    d = data["dag"]
    nodes, values, roots = d["nodes"], d["values"], d["roots"]
    direct = [(r["neutral"], r["terms"]) for r in data["panels"]]

    def tree(i, m):
        u = roots[i]
        while u >= 0:
            j, a, b = nodes[u]
            u = b if (m >> j) & 1 else a
        return values[-1 - u]

    def sparse(i, m):
        mask, terms = direct[i]
        if mask & m:
            return 0
        total = 0
        for a, b in terms:
            if a & m == a:
                total += b
        return total

    table = []
    counts = []
    for i, (mask, terms) in enumerate(direct):
        row = []
        prices = []
        for m in range(256):
            v = tree(i, m)
            if sparse(i, m) != v:
                raise ArithmeticError("correction")
            row.append(v)
            u = roots[i]
            cost = 0
            while u >= 0:
                j, a, b = nodes[u]
                u = b if m >> j & 1 else a
                cost += 1
            prices.append((cost, 1 + (0 if mask & m else len(terms))))
        table.append(row)
        counts.append(prices)
    rng = Random(1608)
    masks = [rng.sample(range(256), 256) for _ in direct]
    result = []
    for k in (1, 2, 4, 8, 16, 64, 256):
        queries = [(i, m) for i, seq in enumerate(masks) for m in seq[:k]]
        prices = [counts[i][m] for i, m in queries]
        truth = [table[i][m] for i, m in queries]
        timings = [[], [], []]
        fn = (tree, sparse, lambda i, m: table[i][m])
        repetitions = max(1, 8000 // len(queries))
        for t in range(7):
            for j in range(3):
                h = (j + t) % 3
                f = fn[h]
                start = perf_counter()
                for _ in range(repetitions):
                    found = [f(i, m) for i, m in queries]
                dt = (perf_counter() - start) / repetitions
                if found != truth:
                    raise ArithmeticError("queries")
                if t:
                    timings[h].append(dt)
        times[k] = list(map(median, timings))
        result.append(
            dict(
                k=k,
                queries=len(queries),
                nonzero=sum(bool(v) for v in truth),
                tree=sum(x for x, y in prices),
                sparse=sum(y for x, y in prices),
                wins=sum(x < y for x, y in prices),
                ties=sum(x == y for x, y in prices),
            )
        )
    return result
