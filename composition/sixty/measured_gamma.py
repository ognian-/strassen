"""LX. Sharp conditioning of a physical two-date heat inverse."""

from itertools import combinations
from math import cos, pi

import numpy as np
import sympy as sy
from numpy.polynomial import Polynomial

from .measured import save


def heat_cost(n):
    c = cos(pi / (2 * n))
    x = Polynomial([-c, 2 * c])
    P, R = Polynomial([1]), x
    for _ in range(2, n + 1):
        P, R = R, 2 * x * R - P
    extremes = (1 + np.cos(np.arange(n - 1, 0, -1) * pi / n) / c) / 2
    coeff = R.coef[1:]
    assert abs(R(1)) + abs(R(0)) < 1e-6
    assert np.max(abs(abs(R(extremes)) - 1)) < 2e-8
    V = extremes[:, None] ** np.arange(1, n)
    V -= extremes[:, None] ** n
    F = np.vstack((np.eye(n - 1), -np.ones(n - 1)))
    inv = F @ np.linalg.inv(V)
    assert np.max(abs(abs(coeff) - abs(inv).sum(axis=1))) < 1e-6 * max(abs(coeff))
    return {
        "extrema": [round(x, 12) for x in extremes],
        "powers": [round(x, 8) for x in coeff],
        "multiplier": max(abs(coeff)) ** 2,
    }


def grid():
    nodes = np.array(list(combinations(range(1, 16), 4)))
    t = nodes[:, :, None] / 16
    V = t ** np.arange(1, 5) - t**5
    F = np.vstack((np.eye(4), -np.ones(4)))
    costs = np.max(abs(F @ np.linalg.inv(V)).sum(2), axis=1)
    choose = np.argmin(costs)
    picked = [int(a) for a in nodes[choose]]
    M = sy.Matrix(
        [
            [sy.Rational(j, 16) ** i - sy.Rational(j, 16) ** 5 for i in range(1, 5)]
            for j in picked
        ]
    )
    A = sy.eye(4).col_join(-sy.ones(1, 4)) * M.inv()
    bound = max(sum(map(abs, A[i, :])) for i in range(5))

    # Independent enumeration by rational Lagrange coefficients,
    # with magnitudes evaluated from elementary symmetric sums.
    def one(row):
        out = [sy.Rational(0)] * 5
        for i, j in enumerate(row):
            card = [1]
            den = 1
            for k in [16, *row]:
                if k == j:
                    continue
                card = [
                    k * a + 16 * b for a, b in zip([*card, 0], [0, *card], strict=True)
                ]
                den *= abs(j - k)
            for u, val in enumerate(card):
                out[u] += sy.Rational(16 * val, j * den)
        return max(out)

    true = min((one(row), row) for row in combinations(range(1, 16), 4))
    assert bound == true[0]
    return {"picked": picked, "amplification": str(bound**2), "value": float(bound**2)}


def clipped(x, n):
    # The finite threshold law giving exactly the same unlabelled readings.
    d = {0: x**n, n: n * x ** (n - 1) * (1 - x)}
    for j in range(1, n):
        d[j] = j * x ** (j - 1) * (1 - x) ** 2
    assert sum(d.values()) == 1
    for i in range(1, n + 1):
        assert (
            d[0] + sum(d[j] * sy.Rational(j - i, j) for j in range(i + 1, n + 1))
            == x**i
        )
    return d


def originals():
    x = sy.Rational(1, 2)
    A = sy.Matrix([0, 0, 0, 1, -1])
    B = sy.Matrix([1, -2, 1, 0, 0])
    diff = -(A * B.T + B * A.T) / 50
    v = sy.Matrix([x**i for i in range(1, 6)])
    hit = (v.T * diff * v)[0]
    assert hit == -sy.Rational(1, 6400)
    # A skew three-cycle has both marginal sums zero and defeats the common rate.
    J = sy.Matrix([[0, 1, -1], [-1, 0, 1], [1, -1, 0]])
    a = v[:3, :]
    u = sy.Matrix([sy.Rational(3, 4) ** i for i in range(1, 4)])
    assert J * sy.ones(3, 1) == sy.zeros(3, 1) and (a.T * J * a)[0] == 0
    return {
        "gap": str(hit),
        "directed": str((a.T * J * u)[0]),
        "threshold_weights": {k: str(v) for k, v in clipped(x, 5).items()},
    }


if __name__ == "__main__":
    save(
        {
            "optimal": {n: heat_cost(n) for n in range(2, 11)},
            "grid": grid(),
            "old": originals(),
        }
    )
