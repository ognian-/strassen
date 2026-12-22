"""Response coordinates for Gamma moments, Fisher differential and finite steps."""

from fractions import Fraction as F
from itertools import product, combinations
from math import gcd


def lift(H):
    lam = 1 / (1 + sum(H))
    return (lam, *(lam * x for x in H))


def update(H, j):
    return tuple(x + (j == i) for i, x in enumerate(H))


def experiment(d, stop, scales):
    samples = []
    rays = updates = angles = entries = steps = 0
    for v in product(range(1, stop, 2), repeat=d):
        if gcd(*v) != 1:
            continue
        rays += 1
        for c in range(1, scales, 2):
            h = tuple(F(x * c, 2) for x in v)
            s = sum(h)
            p = tuple(x / s for x in h)
            pi = lift(h)
            L = pi[0]
            Q = []
            for j in range(d):
                y = update(h, j)
                q = tuple(x / sum(y) for x in y)
                assert q == tuple(pi[i + 1] + (i == j) * L for i in range(d))
                # One updated statistic and the original direction.
                assert (1 - q[j]) / (q[j] - p[j]) == s
                w = update(y, j)
                t = w[j] / sum(w)
                assert (1 - t) / (t - q[j]) == s + 1
                rho = lift(y)
                assert rho[0] == L / (1 + L)
                # Compare coefficients of the independent square roots
                # in the finite formula, including the reference coordinate.
                assert sum(pi) == sum(rho) == 1
                assert 1 / (L * rho[0]) == (1 + s) * (2 + s)
                assert all(
                    a * b / (L * rho[0]) == x * z
                    for a, b, x, z in zip(pi[1:], rho[1:], h, y)
                )
                steps += 1
                Q.append(q)
                updates += 1
            base = tuple(Q[(i + 1) % d][i] for i in range(d))
            scale = 1 - sum(base)
            assert all(x / scale == h[i] for i, x in enumerate(base)) and scale == L
            for i, j in combinations(range(d), 2):
                u, w = Q[j][i], Q[i][j]
                assert u * w / ((1 - u) * (1 - w)) == h[i] * h[j] / (
                    (1 + s - h[i]) * (1 + s - h[j])
                )
                angles += 1
            J = [
                [-L * L] + [L * ((j == i) - b) for j, b in enumerate(base)]
                for i in range(d)
            ]
            for i, j in product(range(d), repeat=2):
                assert (
                    sum(x * y / z for x, y, z in zip(J[i], J[j], pi)) / L
                    == int(i == j) / h[i] - L
                )
                entries += 1
            if rays == 1 and c in (1, 3, 7):
                samples.append([c, list(map(str, pi)), [list(map(str, g)) for g in Q]])
    return dict(
        d=d,
        rays=rays,
        updates=updates,
        angles=angles,
        entries=entries,
        finite=steps,
        examples=samples,
    )


def run(times, inputs):
    return [
        experiment(2, 16, 64),
        experiment(3, 16, 64),
        experiment(4, 10, 32),
        experiment(5, 8, 16),
    ]
