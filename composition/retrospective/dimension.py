"""Checks on the Walsh-Gamma ensemble, the radial transition and its projection."""

from fractions import Fraction as Q
from math import comb, exp, factorial, prod


def rising(a, n):
    return prod(a + i for i in range(n))


def nb(a, n, r):
    return rising(a, n) * (1 - r) ** a * r**n / factorial(n)


def shrink(r, N=50):
    # A=2. Truncate the first fraction eigenvalue with a rigorous probability tail.
    partial = sum(nb(2, n, r) * Q(n, n + 2) for n in range(N))
    tail = 1 - sum(nb(2, n, r) for n in range(N))
    return partial, partial + tail


def project():
    a, b = shrink(Q(1, 2))
    c, d = shrink(Q(1, 4))
    assert b * b < c
    return dict(
        restart=[str(a * a), str(b * b)],
        retain_radius=[str(c), str(d)],
        gap=[float(c - b * b), float(d - a * a)],
    )


def kernel(r, s):
    # Conditional Laplace transform C^A exp(-x L).
    den = 1 + (1 - r) * s
    return 1 / den, r * s / den


def run():
    # Weight-k subspaces of the h/2-scaled combinatorial cube Laplacian.
    checks = 0
    for m in range(7):
        for mask in range(1 << m):
            for x in range(1 << m):

                def char(y):
                    return (-1) ** ((y & mask).bit_count())

                assert sum(
                    char(x) - char(x ^ (1 << j)) for j in range(m)
                ) == 2 * mask.bit_count() * char(x)
                checks += 1
    # Conditional on the total, block allocation is independent of the rate.
    allocations = []
    for a, b in [(Q(1, 2), Q(1, 2)), (Q(1), Q(1)), (Q(3, 2), Q(5, 2))]:
        for n in range(10):
            weights = [
                comb(n, k) * rising(a, k) * rising(b, n - k) / rising(a + b, n)
                for k in range(n + 1)
            ]
            assert sum(weights) == 1
            if n == 2:
                allocations.append(list(map(str, weights)))
    for i in range(1, 7):
        for j in range(1, 7):
            r, q = Q(i, 7), Q(j, 7)
            for s in (Q(1, 7), Q(1), Q(19, 2)):
                c, laplace = kernel(q, s)
                v, w = kernel(r, laplace)
                assert (v * c, w) == kernel(r * q, s)
    # Exact negative-binomial size bias, equivalent to pointing a Walsh bit.
    for a in range(1, 6):
        for n in range(16):
            p = Q(3, 5)
            assert (n + 1) * nb(a, n + 1, p) == a * p / (1 - p) * nb(a + 1, n, p)
    rows = []
    for t, h in [(10, 0.1), (100, 0.1), (100, 0.001), (100, 1e-6), (10000, 1e-6)]:
        u = (1 - exp(-h * t)) / h
        rows.append([t, h, round(2.5 * t * exp(-h * t) / (1 + u), 8)])
    return dict(
        walsh=checks,
        degree_two=allocations,
        radial_tests=108,
        projection=project(),
        effective_dimension=rows,
    )
