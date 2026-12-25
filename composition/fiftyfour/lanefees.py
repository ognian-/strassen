"""Nonnegative movement and channel prices, including ties."""

from fractions import Fraction as F
from itertools import combinations

from ..fortyseven.common import get


def region(U, Z):
    p, c, m = U
    H = [(m - b, c - a, q - p) for q, a, b in Z if (q, a, b) != U] + [
        (-1, 0, 0),
        (0, -1, 0),
    ]
    points = set()
    for (a, b, f), (d, e, g) in combinations(H, 2):
        D = a * e - b * d
        if not D:
            continue
        x = F(f * e - g * b, D)
        y = F(g * a - f * d, D)
        if all(i * x + j * y <= k for i, j, k in H):
            points.add((x, y))
    if not points:
        return
    # In the first quadrant each extreme ray can be normalized by x+y=1.
    rays = {
        r
        for i, j, _ in H
        if i != j
        and 0 <= (r := F(j, j - i)) <= 1
        and all(a * r + b * (1 - r) <= 0 for a, b, _ in H)
    }
    return [[[str(x), str(y)] for x, y in sorted(points)], list(map(str, sorted(rays)))]


def price(Z, y):
    # Lower envelope as x increases, at fixed y.
    def f(U):
        return U[0] + y * U[1]

    cases = {F(0)}
    for L, R in combinations(Z, 2):
        if L[2] == R[2]:
            continue
        t = F(f(L) - f(R), R[2] - L[2])
        if t >= 0:
            cases.add(t)

    def ties(x):
        val = min(f(v) + x * v[2] for v in Z)
        return [v for v in Z if f(v) + x * v[2] == val]

    cuts = sorted(cases)
    out = []
    for i, x in enumerate(cuts):
        W = ties(x)
        if i and len({v[2] for v in W}) < 2:
            continue
        out.append(
            [str(x), W, ties((x + cuts[i + 1]) / 2 if i + 1 < len(cuts) else x + 1)]
        )
    return out


def run(times, inputs):
    result = get("laneprices", inputs)
    out = []
    for h, _, once, rolling in result["front"]:
        U = sorted({tuple(row[0]) for row in rolling})
        if not U:
            continue
        P = sorted({tuple(row[0]) for row in once})
        assert all(v in P for v in U if v[2] <= 1)
        cells = [[V, region(V, U)] for V in U]
        out.append([h, cells, [price(U, y) for y in (0, 1, 3, 7)]])
    return out
