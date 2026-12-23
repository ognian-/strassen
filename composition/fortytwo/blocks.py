"""Trace each saturated line block, including both slots of each pattern."""

from itertools import product, combinations
from sympy import symbols, Poly, cancel, QQ
from .common import get


def run(times, inputs):
    result = []
    t = symbols("t")
    c = (1 + t * t) / (1 - t * t)
    d = 2 * t / (1 - t * t)
    V = [(x, y, x * y, w) for x, y, w in product((1, -1), repeat=3)]

    def numerator(expr):
        return Poly(cancel(expr).as_numer_denom()[0], t, domain=QQ)

    for (P, terms), (a, b) in zip(
        get("wires", inputs)[0][2],
        [(1 / d, c / d), (-c / d, -1 / d), (c / d, 1 / d), (-1 / d, -c / d)],
        strict=True,
    ):
        X = [cancel(1 + a * x + b * y) for x, y, z, w in V]
        Y = [cancel(1 + c * z + d * w) for x, y, z, w in V]

        def det(i, j):
            return numerator(X[i] * Y[j] - X[j] * Y[i])

        assert all(det(i, j).is_zero for i, j in P)
        bad = set([-1, 0, 1])
        collisions = []
        for (i, _), (j, _) in combinations(P, 2):
            h = det(i, j)
            assert not h.is_zero
            for q in set(h.ground_roots()) - bad:
                collisions.append([i, j, str(q)])
        rows = []
        for A, B, C in product(range(2), repeat=3):
            values = [x**A * y**B * w**C for x, y, z, w in V]
            f = [
                cancel((X[i] * values[j] - X[j] * values[i]) / (X[i] - X[j]))
                for i, j in P
            ]
            g = numerator(f[1] - f[0])
            for v in f[2:]:
                g = g.gcd(numerator(v - f[0]))
            rows.append(
                [
                    A,
                    B,
                    C,
                    list(map(str, f)),
                    None
                    if g.is_zero
                    else sorted(str(z) for z in set(g.ground_roots()) - bad),
                ]
            )
        result.append([P, collisions, rows])
    return result
