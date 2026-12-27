"""Odd primitive classes. A signed diagram basis and physical radii for offset readings."""

from collections import Counter
from functools import cache
from itertools import combinations

import numpy as np
from sympy import Matrix
from sympy.matrices.normalforms import hermite_normal_form

from .ulamodd import offset_map
from .ulamrank import diagrams, smith


def orient(M, r, rev):
    n = 2 * len(M)
    p = [(r + (-1 - i if rev else i)) % n for i in range(n)]
    pairs = [(p[a], p[b]) for a, b in M]
    sign = (-1) ** (int(rev) + sum(x > y for x, y in pairs))
    return tuple(sorted((min(a, b), max(a, b)) for a, b in pairs)), sign


@cache
def sectors(m):
    used = set()
    out = []
    for M in diagrams(m):
        if M in used:
            continue
        orbit = {}
        ok = True
        for r in range(2 * m):
            for rev in (False, True):
                P, s = orient(M, r, rev)
                assert s == (-1) ** (r + int(rev) * (m + 1))
                if orbit.setdefault(P, s) != s:
                    ok = False
        used.update(orbit)
        if ok:
            out.append(orbit)
    assert used == set(diagrams(m))
    return sorted(out, key=lambda a: min(opens(x) for x in a))


def opens(M):
    return tuple(a for a, b in M)


def expand(M):
    A = {0: 1}
    for l, r in M:
        A = {x | 1 << j: t * s for x, s in A.items() for j, t in ((l, 1), (r, -1))}
    return A


def mask(t):
    return sum(1 << i for i in t)


def rows(m):
    sectors0 = sectors(m)
    coords = list(combinations(range(2 * m), m))
    index = {mask(x): i for i, x in enumerate(coords)}
    C = np.zeros((len(index), len(sectors0)), dtype=np.int64)
    gram = []
    pivots = []
    for i, orbit in enumerate(sectors0):
        for M, s in orbit.items():
            for x, t in expand(M).items():
                C[index[x], i] += s * t
        j = np.flatnonzero(C[:, i])[0]
        assert coords[j] == min(opens(x) for x in orbit) and abs(C[j, i]) == 1
        pivots.append(coords[j])
    assert pivots == sorted(set(pivots))
    for orbit in sectors0:
        q = next(iter(orbit))
        gram.append(
            [
                int(a)
                for a in sum(
                    (t * C[index[x]] for x, t in expand(q).items()),
                    start=np.zeros(len(sectors0), dtype=np.int64),
                )
            ]
        )
    factors = smith(Matrix(gram))
    assert len(factors) == len(sectors0) and all(t % 6 == 0 for t in factors)
    return coords, C, pivots, factors


def arrange(t):
    m = len(t)
    best, s = min(
        (sum(abs(i + j - x) for j, x in enumerate(t)), i) for i in range(m + 1)
    )
    u = list(range(2 * m))
    target = [i for i in u if i not in t]
    target = target[:s] + list(t) + target[s:]
    steps = []
    for a, x in enumerate(target):
        j = u.index(x)
        while j > a:
            u[j - 1], u[j] = u[j], u[j - 1]
            j -= 1
            steps.append(j)
    assert tuple(u[s : s + m]) == t and len(steps) == best
    return tuple(u[s + m :] + u[: s + m]), s, steps


def replay(coords, C, chosen):
    m = len(coords[0])
    H = offset_map(m)
    assert set(H) == set(coords)
    plans = []
    for i in chosen:
        u, s, steps = arrange(coords[i])
        order = [u.index(j) for j in range(2 * m)]
        data = np.array(
            [H[tuple(sorted(order[x] for x in t))] for t in coords], dtype=np.int64
        )
        assert np.array_equal(data @ C, C[i] * 4 ** (m - 1))
        plans.append([coords[i], s, steps])
    return plans


def profile(m):
    coords, C, pivots, factors = rows(m)
    d = len(factors)
    seen = set()
    radius = []
    mat = Matrix.zeros(d, 0)
    picked = []
    for i in sorted(range(len(coords)), key=lambda i: len(arrange(coords[i])[2])):
        v = tuple(map(int, C[i]))
        if v in seen or not any(v):
            continue
        seen.update((v, tuple(-x for x in v)))
        new = hermite_normal_form(mat.row_join(Matrix(v)))
        if mat != new:
            picked.append(i)
            mat = new
            k = len(arrange(coords[i])[2])
            if radius and radius[-1][0] == k:
                radius.pop()
            radius.append((k, mat.cols, smith(mat)))
        if mat == Matrix.eye(d):
            break
    assert mat == Matrix.eye(d)
    return {
        "pairs": m,
        "orbits": sorted(Counter(map(len, sectors(m))).items()),
        "smith": factors,
        "thresholds": radius,
        "pivots": pivots,
        "moves": replay(coords, C, picked),
    }


def nearest(M, c):
    n = len(M) * 2

    def dist(x):
        return min((x - c) % n, (c - x) % n)

    return tuple(sorted(min(p, key=dist) for p in M))


def minimum(M):
    m = len(M)

    def f(c):
        t = nearest(M, c)
        radius = sum(min((x - c) % (2 * m), (c - x) % (2 * m)) for x in t) - m * m // 4
        return radius, c, t

    return min(map(f, range(2 * m)))


def bound(m):
    return (m - 1) ** 2 // 4 - 3 * int(m % 2 == 0)


def geometric(m):
    costs = []
    for O in sectors(m):
        q = next(iter(O))
        r, c, t = minimum(q)
        # Rotate the labels so that the median is m and the cut opposite it.
        cut = tuple(sorted((x - c + m) % (2 * m) for x in t))
        assert len(arrange(cut)[2]) == r
        costs.append((r, cut))
    if m >= 3 and m != 4:
        assert max(x for x, t in costs) == bound(m)
        assert min(x for x, t in costs) == 1 + (1 - m % 2)
    return costs


def witness():
    from sympy import isprime

    g = Counter()
    for r, j, sign in [
        (2050, 562, 1),
        (2055, 438, 1),
        (2060, 1480, 1),
        (2070, 1506, -1),
        (2050, 1548, -1),
        (2055, 1356, -1),
    ]:
        t = [i for i in range(10) if isprime((2 * r - 1) ** 2 + j + 4 * r // 5 * i)]
        assert len(t) == 5
        for c in range(10):
            g[tuple(sorted((i + c) % 10 for i in t))] += sign
    H = offset_map(5)
    items = []
    for t, v in g.items():
        u, s, w = arrange(t)
        beta = sum(a * H[tuple(sorted(u.index(i) for i in x))] for x, a in g.items())
        assert beta == 256 * v
        items.append([len(w), t, v, beta, s, w])
    return min(items)


def run(times, inputs):
    result = []
    for m in range(3, 9):
        rec = profile(m)
        costs = geometric(m)
        coords, C, _, _ = rows(m)
        order = sorted(range(len(costs)), key=costs.__getitem__)
        for i, k in enumerate(order):
            row = C[coords.index(costs[k][1])]
            assert abs(row[k]) == 1 and not any(row[v] for v in order[i + 1 :])
        assert len(rec["moves"]) == len(costs)
        assert [x for x, t in sorted(costs)] == [len(v[2]) for v in rec["moves"]]
        rec["nearest"] = costs
        if costs:
            rec["joint"] = journey(m, coords, C)
        result.append(rec)
    return {"radii": result, "prime": witness()}


ROUTES = {
    3: [2],
    5: [1, 3, 4, 2, 7],
    6: [9, 8, 2],
    7: [8, 9, 6, 2, 10, 3, 9, 2, 1, 7, 0, 2, 8, 9, 2, 1, 2, 8, 9, 7, 1, 8, 0],
    8: [
        10,
        13,
        11,
        12,
        4,
        5,
        6,
        14,
        4,
        13,
        3,
        14,
        5,
        12,
        13,
        2,
        4,
        5,
        3,
        11,
        12,
        13,
        5,
        11,
        3,
        12,
        4,
        11,
        5,
        4,
        3,
        11,
    ],
}


def append_row(basis, row):
    from math import gcd

    for i, y in basis.items():
        if row[i]:
            row = [y[i] * a - row[i] * c for a, c in zip(row, y, strict=True)]
    if not any(row):
        return None
    h = gcd(*row)
    i = next(i for i, v in enumerate(row) if v)
    return basis | {i: [v // h for v in row]}


def journey(m, coords, C):
    d = C.shape[1]
    raw = {mask(t): list(map(int, r)) for t, r in zip(coords, C, strict=True)}

    def moved(u, i):
        p = list(u)
        p[i], p[i + 1] = p[i + 1], p[i]
        p = p[i + 1 :] + p[: i + 1]
        return raw[mask(p[:m])], tuple(p)

    def exchange(p, t):
        p[t], p[t + 1] = p[t + 1], p[t]

    counts = Counter()

    def extend(p, b, depth):
        counts[depth] += 1
        assert len(b) < d
        for t in range(2 * m - 1):
            v, _ = moved(p, t)
            extra = append_row(b, v)
            if extra is None and (depth or m % 2):
                continue
            exchange(p, t)
            extend(p, extra or b, depth + 1)
            exchange(p, t)

    if m in (5, 7, 8):
        extend(list(range(2 * m)), {}, 0)
    else:
        assert len(ROUTES[m]) == d + 1 - m % 2
    p = list(range(2 * m))
    b = {}
    seen = []
    H = offset_map(m)
    panel = []
    for t in ROUTES[m]:
        v, u = moved(p, t)
        exchange(p, t)
        # Place the observed half last in the actual shortcut addresses.
        order = {x: i for i, x in enumerate(u[m:] + u[:m])}
        data = np.array(
            [H[tuple(sorted(order[x] for x in z))] for z in coords], dtype=np.int64
        )
        assert np.array_equal(data @ C, np.array(v) * 4 ** (m - 1))
        bb = append_row(b, v)
        seen.append(int(bb is not None))
        if bb is not None:
            b = bb
            panel.append(v)
    assert len(b) == d and abs(Matrix(panel).det()) == 1
    assert len(ROUTES[m]) == d + 1 - m % 2 + bool(counts)
    return {"gates": ROUTES[m], "take": seen, "prefixes": sorted(counts.items())}
