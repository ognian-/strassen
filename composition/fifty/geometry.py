"""Simultaneous anchor and side bounds in square-root coordinates."""

from fractions import Fraction as F
from itertools import product
from math import isqrt

import numpy as np

from ..fortyfive.pilots.verify import boundary, inside, scale
from ..fortysix.geometry import square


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


def run(times, inputs):
    from scipy.optimize import differential_evolution

    from .common import old

    rows = []
    for A, _, data in old("geometry"):
        for n in (15, 32):
            # Optimize on a sampled grid. Keep this proposal fixed.
            pts = np.array(
                [
                    [(l + h) / 2 for l, h in box(p)]
                    for j, k in product(range(5), repeat=2)
                    for p in square(A[0] + F(j, 4), n + F(k, 4))
                ],
                float,
            )

            def score(t, *, pts=pts):
                v = np.array([boundary(x) for x in sorted(t)])
                x, y = v.T
                return -np.min(
                    np.diff(x, append=x[0]) * (pts[:, 1, None] - y)
                    - np.diff(y, append=y[0]) * (pts[:, 0, None] - x)
                )

            opt = differential_evolution(score, [(0, 1)] * 3, seed=49, tol=1e-6)
            u = sorted(round(x * 10**8) for x in opt.x)
            T = [tuple((v, v) for v in boundary(F(x, 10**8))) for x in u]
            results = []
            for d in (1, 2, 4, 8, 16, 32):
                margin = min(
                    inside(*T, p)
                    for i, j in product(range(d), repeat=2)
                    for p in bounds(
                        [A[0] + F(i + v, d) for v in [0, 1]],
                        [n + F(j + v, d) for v in [0, 1]],
                    )
                )
                results.append([d, str(margin)])
                if margin > 0:
                    break
            rows.append([A, n, u, results])
    return rows
