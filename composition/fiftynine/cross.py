"""Intersections of inner restrictions, then a six-dimensional real angular control."""

from collections import Counter
from itertools import product

from ..fiftyeight.exterior import Basis, vectors

POINTS = (
    ((1, 0), -1 + 1j),
    ((0, 1), 1 + 1j),
    ((1, 1), -1j),
    ((1, 1j), 1),
)
PAIR = (
    (36, 47, (0, 1, 0, 0), (0, 0, 0, 1), (1, 0, 0, 0)),
    (72, 93, (0, 0, 1, 0), (1, 0, 0, 0), (0, 0, 0, 1)),
    (18, 115, (-1, 1, -1, 1), (-1, 1, 0, 0), (1, 0, 1, 0)),
)


def dot(a, x):
    return sum(c * x[i] for i, c in a.items())


def restrictions():
    out = []
    for i, j, p, a, b in PAIR:
        table = []
        for x, y in ((p, p), (p, b), (a, p)):
            assert all(dot(u, x) * dot(v, y) == 0 for u, v in vectors())
            table.append(
                [
                    x[2 * s + 1] * y[t] - x[2 * s] * y[2 + t]
                    for s, t in product(range(2), repeat=2)
                ]
            )
        assert rank(table) == 3
        out.append([i, j, table])
    return out


def rank(rows):
    return Basis().include(dict(enumerate(t)) for t in rows)


def split(a):
    assert all(int(x.real) == x.real and int(x.imag) == x.imag for x in a)
    return [int(x.real) for x in a] + [int(x.imag) for x in a]


def crank(rows):
    r = rank([split(t) for t in rows] + [split([1j * x for x in t]) for t in rows])
    assert not r % 2
    return r // 2


def factors(i, f, c):
    z, l = POINTS[i]
    n = f * f.conjugate()
    return tuple(
        [x * y for y in z]
        for x in (
            c * n,
            c * f.conjugate() ** 2,
            c.conjugate() * l * f,
            c.conjugate() * l * f.conjugate(),
        )
    )


def row(i, f, c):
    u, w, v, h = factors(i, f, c)
    pairs = [(u, v), (u, h), (w, v)]
    E = [a * b for l, r in pairs for a, b in product(l, r)]
    D = [a * b.conjugate() for l, r in pairs for a, b in product(l, r)]
    return E, D


def panel(selected):
    A = [
        row(i, f, c)
        for i in range(4)
        for f in (1, 1j, 1 + 1j, 1 - 1j)
        for c in selected
    ]
    M = [split(e) + split(d) for e, d in A]
    k = rank(M)
    e = rank([v[:24] for v in M])
    j = rank([v[:24] + v[36:] for v in M])
    full = M + [[int(k == t) for t in range(48)] for k in range(24, 36)]
    assert k + 12 - rank(full) == k - j
    partial = []
    for L, R in ((0, 4), (0, 8), (0, 12)):
        partial.append([crank([a[L:R] for a, _ in A]), crank([b[L:R] for _, b in A])])
    classes = []
    for i in range(4):
        bunch = [row(i, f, c) for f in (1, 1j, 1 + 1j, 1 - 1j) for c in selected]
        classes.append(
            (rank([split(a) for a, b in bunch]), crank([b for a, b in bunch]))
        )
    return {
        "products": len(A),
        "E": e,
        "complex": partial,
        "classes": sorted([*x, m] for x, m in Counter(classes).items()),
        "joint": k,
        "excess": j - e,
        "ordinary": k - j,
    }


def run(times, inputs):
    results = [panel(x) for x in [(1,), (1, 1j), (1, 1 + 1j), (1, 1j, 1 + 1j)]]
    assert all(r["E"] == 6 and r["complex"][-1][1] == 12 for r in results)
    return {"restrictions": restrictions(), "experiments": results}
