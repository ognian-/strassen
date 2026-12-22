"""Symbolic subset prices attaining the conditional four-site intervals."""

from fractions import Fraction as F
from itertools import combinations, product
from ..killing_pilot import root, four_points
from .common import get


def incidences(sites):
    # Each determinant is multi-affine in the six coordinates.
    box = [
        [(root(z), root(z, True)) for x in p for z in [F(2 * x + 1, 2 * (2 + sum(p)))]]
        for p in sites
    ]

    def area(a, b, c, d, e, f):
        return (c - a) * (f - b) - (d - b) * (e - a)

    sign = {}
    for triple in combinations(range(len(sites)), 3):
        i, j, k = triple
        values = [area(*p) for p in product(*box[i], *box[j], *box[k])]
        assert min(values) * max(values) > 0
        for a, b, c in [(i, j, k), (j, k, i), (k, i, j)]:
            sign[a, b, c] = 1 if min(values) > 0 else -1
            sign[b, a, c] = -sign[a, b, c]
    return [
        [sum(1 << j for j in g), 1 << i]
        for g in combinations(range(len(sites)), 3)
        for i in range(len(sites))
        if i not in g and all(sign[g[j - 1], g[j], i] == sign[g] for j in range(3))
    ]


def system(n, interior):
    # Each row represents sum(positive terms) >= sum(negative terms).
    for s in range(1, 1 << n):
        missing = [1 << i for i in range(n) if not s >> i & 1]
        for x in missing:
            yield (s | x,), (s,)
        for x, y in combinations(missing, 2):
            yield (s | x, s | y), (s, s | x | y)
        for t, x in interior:
            if t & s == t and x in missing:
                yield (s,), (s | x,)


def proof(n, interior, D, price, side):
    swap = [0, 3, 2, 1, 5, 4]

    def rep(i, j):
        return min((i, j), tuple(sorted((swap[i], swap[j]))))

    pairs = sorted({rep(i, j) for i, j in combinations(range(n), 2)})
    bounds = [D[k] for k in pairs]
    assert all(D[i, j] == D[rep(i, j)] for i, j in combinations(range(n), 2))

    def interval(q):
        return [
            sum(c * d[k ^ (c < 0)] for c, d in zip(q, bounds, strict=True))
            for k in [0, 1]
        ]

    def add(a, b, m=1):
        return [x + m * y for x, y in zip(a, b, strict=True)]

    zero = [F(0)] * len(pairs)
    keys = range(1, 1 << n)
    open_sets = [s for s in keys if s.bit_count() >= 4]
    base = {}
    for s in keys:
        if s in open_sets:
            continue
        r = zero.copy()
        for i, j in combinations([i for i in range(n) if s >> i & 1], 2):
            r[pairs.index(rep(i, j))] += F(1, 2) if s.bit_count() == 3 else F(1)
        base[s] = r

    def residual(row, known):
        v = zero.copy()
        for group, m in zip(row, (1, -1)):
            for s in group:
                v = add(v, known.get(s, zero), m)
        return v

    # Find candidate equalities in a numerical witness. Prove every
    # constraint again without using the approximate witness.
    basis = {}
    equations = list(system(n, interior))
    for pos, neg in equations:
        gap = sum(price[s - 1] for s in pos) - sum(price[s - 1] for s in neg)
        if abs(gap) > 1e-8:
            continue
        row = [F(pos.count(s) - neg.count(s)) for s in open_sets] + residual(
            (pos, neg), base
        )
        for k, r in sorted(basis.items()):
            if row[k]:
                row = add(row, r, -row[k])
        j = next((k for k in range(len(open_sets)) if row[k]), None)
        if j is None:
            continue
        row = [v / row[j] for v in row]
        for k, r in basis.items():
            if r[j]:
                basis[k] = add(r, row, -r[j])
        basis[j] = row
    assert len(basis) == len(open_sets)
    for k, s in enumerate(open_sets):
        base[s] = [-v for v in basis[k][len(open_sets) :]]
    slack = [interval(residual(e, base))[0] for e in equations]
    assert min(slack) >= 0
    lower = base[14]
    if n == 6:
        lower = residual(((7, 13, 49), (21, 37)), base)
    if side < 0:
        lower = residual(((7, 13), (5,)), base)
    assert lower == base[15]
    return dict(
        n=n,
        side=side,
        pairs=pairs,
        coefficients=[list(map(str, base[s])) for s in keys],
        price=list(map(str, interval(lower))),
        gap=list(map(str, interval(add(lower, base[14], -1)))),
        inequalities=len(slack),
        tight=slack.count(0),
        margin=str(min(x for x in slack if x)),
    )


def run(times, inputs):
    panel = get("geometry", inputs)
    G = four_points()
    D = {(i, j): (F(a), F(b)) for i, j, a, b in G["distances"]}
    interior = incidences(G["sites"])
    assert interior == panel["interior"]
    out = []
    for t in panel["tests"]:
        for side in [1, -1]:
            price = next(
                r[-1]
                for tri, lock, logs in t["trials"]
                if tri and not lock
                for r in logs
                if r[:3] == [15, 0, side]
            )
            out.append(proof(t["n"], interior, D, price, side))
    return out
