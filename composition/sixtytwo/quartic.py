"""Finite confirmations for the quartic equations, node rows and actual loops."""

from collections import Counter
from functools import cache
from itertools import combinations, product
from math import comb, prod

from ._write import emit

PAIRS = (
    (0, 1, 0),
    (0, 2, 0),
    (0, 1, 1),
    (0, 1, 2),
    (1, 3, 0),
    (0, 4, 0),
    (0, 5, 0),
    (1, 7, 0),
    (1, 2, 1),
    (1, 5, 0),
    (2, 5, 1),
    (5, 6, 1),
)
STAR = ((0, 1, 2),) + tuple((0, i, t) for i in range(1, 8) for t in (0, 1))
PILOT = tuple(e for e in STAR if e[-1] != 1 or e[1] <= 4) + ((1, 2, 0),)
SITES = tuple(range(6))
CASES = (
    ((1, 1, 1, 1, 4, 8), 1),
    ((2, 2, 1, 1, 1, 1), 2),
    ((3, 3, 1, 1, 2, 2), 3),
    ((3, 4, 1, 2, 8, 16), 3),
    ((1, 1, 2, 2, 7, 9), 3),
    ((1, 2, 1, 2, 7, 9), 3),
)


def subsets(sites):
    return [frozenset(c) for k in range(len(sites) + 1) for c in combinations(sites, k)]


@cache
def tableaux(shape):
    if not sum(shape):
        return 1
    return sum(
        tableaux(shape[:i] + (s - 1,) + shape[i + 1 :])
        for i, s in enumerate(shape)
        if s and (i == 2 or s > shape[i + 1])
    )


def one_block(p, q):
    if p < q:
        return one_block(q, p)
    if (p - q) % 3:
        return 0
    k = (p - q) // 3
    return sum(
        tableaux(l) * tableaux(tuple(n + k for n in l))
        for l in product(range(q + 1), repeat=3)
        if sum(l) == q and l[0] >= l[1] >= l[2]
    )


def types():
    ctr = [sum(sum(w) == 0 for w in product((-1, 0, 1), repeat=t)) for t in range(9)]
    highest = [1]
    full = []
    for t in range(1, 9):
        dim = max(
            one_block(i, k - i) * highest[t - k]
            for k in range(1, t + 1)
            for i in range(k + 1)
        )
        highest.append(dim)
        full.append(dim * ctr[8 - t])
    degrees = Counter(sum(w) for w in product((0, 1, 2), repeat=8))
    return {
        "central": ctr,
        "active": highest[1:],
        "full": full,
        "primitive": [degrees[d] for d in range(0, 17, 4)],
    }


@cache
def words():
    return {
        w: i
        for i, w in enumerate(w for w in product((-1, 0, 1), repeat=8) if not sum(w))
    }


@cache
def triples(i, j):
    ans = []
    for w in words():
        if w[i] != 1 or w[j] != -1:
            continue
        v = list(w)
        row = []
        for a in (1, 0, -1):
            v[i] = a
            v[j] = -a
            row.append(words()[tuple(v)])
        ans.append(tuple(row))
    return ans


def modular_rank(rows, p=17):
    pivots = {}
    for row in rows:
        v = dict(row)
        while v:
            h = min(v)
            a = v.pop(h) % p
            if not a:
                continue
            if h not in pivots:
                inv = pow(a, -1, p)
                pivots[h] = tuple((k, z * inv % p) for k, z in v.items())
                break
            for k, c in pivots[h]:
                m = (v.get(k, 0) - a * c) % p
                if m:
                    v[k] = m
                else:
                    v.pop(k, None)
    return len(pivots)


def cone_rank(menu):
    def equations():
        for i, j, t in menu:
            r = pow(2, 2 * t + 1, 17)
            assert pow(r, 4, 17) == 16
            for h, k, m in triples(i, j):
                yield ((h, 1), (k, r), (m, r * r % 17))

    return modular_rank(equations())


def cones():
    # Keep a specific failed leading list and a phase control.
    failed = (
        (0, 1, 0),
        (0, 2, 0),
        (0, 3, 0),
        (0, 4, 0),
        (0, 5, 0),
        (0, 6, 0),
        (0, 1, 1),
        (0, 1, 2),
        (3, 5, 1),
        (0, 7, 1),
        (0, 5, 1),
        (1, 5, 2),
    )
    return {
        "star": cone_rank(STAR),
        "pilot": cone_rank(PILOT),
        "new": cone_rank(PAIRS),
        "failed": cone_rank(failed),
        "without_last": cone_rank(PAIRS[:-1]),
        "phases_hidden": cone_rank(tuple((i, j, 0) for i, j, _ in PAIRS)),
        "menu": PAIRS,
    }


def node_counts(q, h):
    """Moment bound with no equal-weight group decomposition supplied."""
    nodes = [j for j in subsets(SITES) if sum(q[i] for i in j) == h]
    defect = 0
    for t in subsets(tuple(range(8))):
        if len(t) % 2:
            continue
        slots = [j for j in nodes if j <= t]
        if not slots:
            continue
        rows = [
            {i: 1 for i, j in enumerate(slots) if k <= j}
            for k in subsets(sorted(t.intersection(SITES)))
            if len(k) < len(t) // 2
        ]
        defect += len(slots) - modular_rank(rows, 101)
    counts = Counter(q)
    groups = sorted(counts)
    predicted = 0
    for ns in product(*(range(counts[r] // 2 + 1) for r in groups)):
        if sum(r * n for r, n in zip(groups, ns)) == h:
            predicted += prod(
                comb(counts[r], 2 * n) * (comb(2 * n, n) // (n + 1))
                for r, n in zip(groups, ns)
            )
    assert predicted == defect
    return [sum(2 ** (7 - len(j)) for j in nodes), defect]


@cache
def nc(seq):
    if not seq:
        return ((),)
    return tuple(
        ((seq[0], seq[k]),) + l + r
        for k in range(1, len(seq), 2)
        for l in nc(seq[1:k])
        for r in nc(seq[k + 1 :])
    )


def c(p, j):
    return prod((i in j) - (k in j) for i, k in p)


def gram(k):
    t = tuple(range(2 * k))
    masks = list(combinations(t, k))

    def entry(p, q):
        # Complementary monomials in the Jacobian socle.
        top = sum(c(p, j) * c(q, set(t) - set(j)) for j in masks)
        ambient = -64 * (-1) ** k * top // 2**k
        # The signs over active lifts agree for this common paired set.
        links = sum(c(p, j) * c(q, j) for j in masks) * 2 ** (7 - k)
        assert 2 * ambient == -links
        return ambient

    return [[entry(p, q) for q in nc(t)] for p in nc(t)]


def inverse():
    p, r = nc((0, 1, 2, 3))
    masks = list(combinations(range(4), 2))
    data = {}
    for z in (-1, 0, 1):
        want = [j for j in masks if c(p, j) + z * c(r, j)]
        allowed = []
        for q in product(range(1, 4), repeat=4):
            if len({sum(q[i] for i in j) for j in want}) == 1:
                allowed.append(q)
        data[str(z)] = {
            "sets": want,
            "count": len(allowed),
            "separating": [-64 + 32 * z, 32 - 64 * z],
        }
    return data


def jets():
    base = [(1,) + w for w in product((-1, 1), repeat=7)]
    wanted = [v for v in base if sum(v) == 6]
    extra = [(1,) * 8]

    def rk(vs):
        return modular_rank((dict(enumerate(v)) for v in vs), 101)

    return [
        len(wanted),
        rk(wanted),
        rk(wanted + extra),
        sum((sum(v[1:]) - 5 * v[0]) ** 2 != 0 for v in base),
    ]


def lattice():
    """Signed incidence of the selected cube after orienting each edge by its endpoints."""
    verts = list(product((1, -1), repeat=6))
    edges = [e for e in product((1, -1, 0), repeat=6) if e.count(0) == 1]
    faces = [e for e in product((1, -1, 0), repeat=6) if e.count(0) == 2]

    def refill(e, i, x):
        return e[:i] + (x,) + e[i + 1 :]

    def incident(f):
        for i, x in enumerate(f):
            if not x:
                for s in (1, -1):
                    yield refill(f, i, s), s

    v = {x: x[0] * x[1] for x in verts}
    w = {e: -sum(s * v[x] for x, s in incident(e)) // 2 for e in edges}
    assert [sum(abs(w[e]) for e in edges if e[i] == 0) for i in SITES] == [
        32,
        32,
        0,
        0,
        0,
        0,
    ]
    back = Counter()
    for e in edges:
        for x, s in incident(e):
            back[x] -= s * w[e]
    assert all(back[x] == 2 * v[x] for x in verts)
    # The upper path fixes the adjacent signs of edge to face.
    coef = {f: -sum(s * w[e] for e, s in incident(f)) for f in faces}
    assert all(k == (4 if f[:2] == (0, 0) else 0) for f, k in coef.items())
    u = [f for f, k in coef.items() if k]
    back = Counter()
    for f in u:
        for e, s in incident(f):
            back[e] += s
    assert all(back[e] == -w[e] for e in edges)
    return {
        "cells": [len(verts), len(edges), len(faces)],
        "support": [len(v), sum(map(abs, w.values())), len(u)],
        "paired": [-2 * sum(k * k for k in w.values()), 4 * len(u)],
    }


def mul(a, b):
    return tuple(
        tuple(sum(x * y for x, y in zip(row, col)) for col in zip(*b)) for row in a
    )


def action():
    x = ((1, 2, -1), (0, 1, 0), (0, 0, 1))
    y = ((1, 0, 0), (-2, 1, -1), (0, 0, 1))
    z = ((1, 0, 0), (0, 1, 0), (4, 4, 1))
    b = ((0, -128, 64), (128, 0, 64), (-64, -64, 0))
    radical = ((-1,), (1,), (2,))
    assert mul(b, radical) == ((0,), (0,), (0,))
    quotient = ((2, 0, 1), (0, 2, -1))
    xx = ((1, 2), (0, 1))
    yy = ((1, 0), (-2, 1))
    zz = ((3, 2), (-2, -1))
    for op, q in ((x, xx), (y, yy), (z, zz)):
        assert mul(op, radical) == radical
        assert mul(mul(tuple(zip(*op)), b), op) == b
        assert mul(quotient, op) == mul(q, quotient)

    def det(m):
        return abs((1 - m[0][0]) * (1 - m[1][1]) - m[0][1] * m[1][0])

    lower = mul(mul(((1, 0), (2, 1)), zz), yy)
    suffix = [
        ((1, 0), (0, 1)),
        xx,
        yy,
        ((1, -2), (0, 1)),
        ((1, 0), (2, 1)),
        mul(xx, yy),
        zz,
        lower,
    ]
    return {
        "full": mul(mul(y, x), z),
        "projected": mul(mul(yy, xx), zz),
        "signatures": [
            [det(mul(a, k)) for a in (mul(xx, yy), mul(yy, xx))] for k in suffix
        ],
    }


def nodal():
    # Coordinates of the cube roots of unity in the integral basis (1,omega).
    roots = ((1, 0), (0, 1), (-1, -1))
    diff = [(x - u, y - v) for x, y in roots for u, v in roots]
    totals = Counter({(0, 0): 1})
    for j in range(4):
        new = Counter()
        for (u, v), freq in totals.items():
            for x, y in diff:
                new[u + 16**j * x, v + 16**j * y] += freq
        totals = new
    # Coordinate-root square test on sum u_i=0.
    columns = list(combinations(range(1, 8), 2)) + [(i, i) for i in range(1, 8)]

    def row(i, j):
        v = [int(k == i) - int(k == j) for k in range(8)]
        return {r: v[a] * v[b] for r, (a, b) in enumerate(columns)}

    return {
        "nodes": totals[0, 0] // 3,
        "squares": modular_rank(row(i, j) for i, j in combinations(range(8), 2)),
        "singular_twelfth": [
            comb(8, 2 * j) * comb(2 * j, j) * 4 ** (2 * j) // 8 for j in range(1, 5)
        ],
    }


def run():
    return {
        "hodge": types(),
        "nodal": nodal(),
        "cones": cones(),
        "gram": [gram(k) for k in range(4)],
        "equal": [node_counts((1,) * 6, j) for j in range(7)],
        "split": [[q, h, *node_counts(q, h)] for q, h in CASES],
        "inverse": inverse(),
        "jets": jets(),
        "cube": lattice(),
        "loops": action(),
    }


if __name__ == "__main__":
    emit(run)
