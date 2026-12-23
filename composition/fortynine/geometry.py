"""Simultaneous anchor and side bounds in square-root coordinates."""

from fractions import Fraction as F
from itertools import product
from math import isqrt

import numpy as np

from ..fortyfive.pilots.verify import boundary, inside, scale
from ..fortysix.geometry import exclude, square


def box(point):
    def interval(v):
        u = isqrt((2 * v + 1) * scale**2 // (2 * (2 + sum(point))))
        return F(u, scale), F(u + 1, scale)

    return tuple(map(interval, point))


def bounds(A, B):
    return [
        tuple((min(x[0] for x in z), max(x[1] for x in z)) for z in zip(*map(box, P)))
        for P in zip(*(square(a, b) for a, b in product(A, B)))
    ]


def inner(A, B):
    from scipy.optimize import differential_evolution

    P = bounds(A, B)
    pts = np.array([p for q in P for p in product(*q)], float)

    def score(t):
        v = np.array([boundary(x) for x in sorted(t)])
        x, y = v.T
        return -np.min(
            np.diff(x, append=x[0]) * (pts[:, 1, None] - y)
            - np.diff(y, append=y[0]) * (pts[:, 0, None] - x)
        )

    opt = differential_evolution(score, [(0, 1)] * 3, seed=49, tol=1e-6)
    u = sorted(round(x * 10**8) for x in opt.x)
    T = [tuple((v, v) for v in boundary(F(x, 10**8))) for x in u]
    val = min(inside(*T, p) for p in P)
    return [u, str(val)] if val > 0 else None


def run(times, inputs):
    result = []
    for A in [(16, 17), (18, 19), (19, 20)]:

        def outer(a, b, depth=0):
            Q = [square(i, j) for i, j in product(A, (a, b))]
            try:
                h = exclude(Q[0], 4096, corners=Q[1:])
                if h[-1][1] < 0:
                    return [[a, b, h[-1]]]
            except AssertionError:
                pass
            if a == b:
                return [[a, b, None]]
            m = (a + b) // 2
            return outer(a, m, depth + 1) + outer(m + 1, b, depth + 1)

        result.append(
            [
                A,
                outer(84, 96),
                [
                    [n, str(step), inner((A[0], A[0] + step), (n, n + step))]
                    for n in (15, 32)
                    for step in (F(1), F(1, 16), F(1, 256))
                ],
            ]
        )
    return result
