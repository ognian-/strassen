"""All minimal lifted windows, with exact comparisons to a right angle."""

from functools import cmp_to_key
from itertools import pairwise
from math import atan2, degrees, sqrt

from ._write import emit
from .angles import cmp, intervals, negative, product, sign


def tests(p):
    data = intervals(p)
    rays = sorted({x for a, b, w, k in data for x in (a, b)}, key=cmp_to_key(cmp))
    n = len(rays)

    def r(i):
        d, j = divmod(i, n)
        return negative(rays[j]) if d % 2 else rays[j]

    def degrees_of(i):
        d, j = divmod(i, n)
        a, b, c, e = rays[j]
        return round(180 * d + degrees(atan2(c + e * sqrt(3), a + b * sqrt(3))), 8)

    def acute(i, j):
        x = product(r(j), r(i))
        return sign(*x[2:]) >= 0 and sign(*x[:2]) > 0 and j - i < n

    pairs = {}
    for x, y, w, k in data:
        pairs.setdefault((rays.index(x), rays.index(y) + n * w), k)
    minimal = [
        (a, b)
        for a, b in sorted(pairs)
        if not any(
            (a, b) != (c + t, d + t) and a <= c + t and d + t <= b
            for c, d in pairs
            for t in (0, n)
        )
    ]
    more = [*minimal, (minimal[0][0] + n, minimal[0][1] + n)]
    tests = []
    for (a, b), (c, d) in pairwise(more):
        assert a < c and b < d and acute(a, b)
        tests.append(
            {
                "left": r(a),
                "right": r(b),
                "shift": pairs[a, b],
                "degrees": [degrees_of(a), degrees_of(b)],
                "join_acute": acute(a, d),
            }
        )
    needed = sum(not t["join_acute"] for t in tests)
    assert needed == (1 if p == 37 else 0)
    if p == 37:
        assert minimal[0][0] == 0 and rays[0][2:] == (0, 0) and minimal[-1][1] == n
        x, y = map(r, [minimal[-1][0], minimal[0][1] + n])
        assert x[:2] == y[:2] and x[2:] == negative(y)[2:]
        a, b, c, d = product(y, x)
        assert sign(c, d) > 0 and sign(40 * a + (16 * p) ** 2, 40 * b) < 0
    return tests


def run():
    return {str(p): tests(p) for p in (13, 37)}


if __name__ == "__main__":
    emit(run)
