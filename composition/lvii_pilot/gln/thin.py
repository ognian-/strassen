"""The fixed three-reading boundary for one rank-one input and one arbitrary rank."""

from collections import Counter
from itertools import combinations, permutations, product
from math import isqrt

from .chambers import det
from .global_twists import AXES, labels, measure, shifts

ZERO = (0,) * 4


def cofactors():
    v = []
    for h in range(4):
        r = Counter()
        for a, b, c in permutations(sorted(set(range(4)) - {h})):
            r[AXES[b] + AXES[c]] += (-1) ** (h + (a > b) + (b > c) + (a > c))
        assert len(r) == 6 and set(r.values()) == {-1, 1} and r.total() == 0
        v.append(r)
    return v


def shapes():
    v = cofactors()
    out = []
    for p in v:
        t = [(*k, 1) for k in p]
        relation = [sum(p[k] * w for k, w in zip(p, r)) for r in zip(*t)]
        assert not any(relation)
        d = [abs(det([list(x) for x in z])) for z in combinations(t, 5)]
        assert min(d) > 0
        out.append(d)
    m = Counter(tuple(t - s for t, s in zip(b, a)) for a, b in product(v[0], v[1]))
    assert max(m.values()) == 2
    return {"affine_minors": out, "common_shift_sizes": Counter(m.values())}


def bounds(b):
    # Return possible torsion orders left by the two orbit-size bounds only.
    return [
        d for d in range(2, b + 1) if b % d == 0 and b >= 3 * d and (d != 2 or b >= 12)
    ]


def pair(b):
    d = next((k for k in range(2, isqrt(b) + 1) if b % k == 0), None)
    return (d, b // d) if d and b >= 12 else None


def phase(d):
    assert d >= 2
    v = cofactors()
    A = []
    for i in [0, 2]:
        C, D = Counter(), Counter()
        for m in set(v[i]) | set(v[i + 1]):
            for X, h in [(C, 1), (D, 0)]:
                X[m, d - 1] += v[i + 1][m]
                X[m, h] -= v[i][m]
            g = -min(min(C[m, j], D[m, j]) for j in range(d))
            for j in range(d):
                C[m, j] += g
                D[m, j] += g
        n = 6 if d == 2 else 5
        assert min(C.values()) >= 0 and min(D.values()) >= 0
        assert C.total() == D.total() == d * n
        A.append((+C, +D))
    return A


def collision(b, panel):
    d, copies = pair(b)
    rows = phase(d)
    u = panel[0]
    normal = [(s - u[0], t - u[1]) for s, t in panel]
    powers = normal[1] + normal[2]
    w = [(0, j) for _ in range(copies - (6 if d == 2 else 5)) for j in range(d)]

    def B(r):
        ans = []
        for p, q in rows:
            vals = [
                (sum(a * k for a, k in zip(t, powers, strict=True)), e)
                for t, e in (p, q)[r].elements()
            ]
            z = tuple(sorted([*vals, *w]))
            assert len(z) == b
            ans.append(z)
        return tuple(ans)

    def side(r):
        return labels((((0, 0),), ((0, (1 + r) % d),)), B(r), d)

    x, y = side(0), side(1)
    assert x != y
    readings = []
    for row in shifts(normal, d):
        p = measure(x, row, d)
        assert p == measure(y, row, d) and len(p) == 4 * b
        readings.append(len(set(p)))
    return {"rank": b, "d": d, "c": copies, "panel": normal, "distinct": readings}


def norm_two():
    n = 0
    for m in range(41):
        for a, b in product(range(m + 1), repeat=2):
            assert abs(a - b) + abs(a - (m - b)) <= m
            n += 1
    return n


def run():
    assert [(b, bounds(b)) for b in range(1, 12) if bounds(b)] == [(9, [3])]
    for b in range(12, 513):
        d = pair(b)
        if d:
            assert d[0] in bounds(b) and d[1] >= (6 if d[0] == 2 else 5)
        else:
            assert not bounds(b)
    d = 8 * 9 + 1
    return {
        "geometry": shapes(),
        "small": [[b, bounds(b)] for b in range(1, 12)],
        "variation": norm_two(),
        "threshold": [b for b in range(1, 101) if pair(b) is None],
        "examples": [
            collision(b, r)
            for b in [12, 14, 15, 21, 25, 27, 35, 49, 121, 143, 169]
            for r in [
                ((0, 0), (1, d), (d**3, d**2)),
                ((1, -7), (3, -5), (2, -6)),
                ((1, 4), (-5, 2), (4, 3)),
            ]
        ],
    }
