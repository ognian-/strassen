"""Asymmetric finite witnesses and limiting tangents in the Klein disk."""

from ..killing_pilot import root, F
from itertools import product


def box(p):
    return [
        tuple(root(F(2 * x + 1, 2 * (2 + sum(p))), u) for u in (False, True)) for x in p
    ]


def contains(tri, b):
    def sign(A, B, C):
        return min(
            (x - a) * (v - d) - (y - d) * (u - a)
            for a, d, x, y, u, v in product(*A, *B, *C)
        )

    for i in range(3):
        A, C = tri[i - 1], tri[i]
        if sign(A, C, tri[i - 2]) > 0:
            if sign(A, C, b) <= 0:
                return False
        elif sign(C, A, tri[i - 2]) <= 0 or sign(C, A, b) <= 0:
            return False
    return True


def square(a, b):
    return [(a - 1, b - 1), (a, b - 1), (a, b), (a - 1, b)]


def run(times, inputs):
    tests = []
    for a, b in product(range(1, 7), repeat=2):
        for i, j in product(range(1, a + 1), range(1, b + 1)):
            if i == j == 1:
                continue
            A, B, C, D = map(box, [(a - i, b - j), (a, b - j), (a, b), (a - i, b)])
            dx, dy = i, j
            n = a + b + 2
            factors = [F(2 * a + 1, 2 * n), F(2 * b + 1, 2 * n)]
            h = F(1, n - 1)
            ends = []
            for sign, target in [(1, B), (-1, D)]:
                E = []
                for j, m in enumerate(factors):
                    s = sign * (-1) ** j
                    z = h * factors[1 - j]
                    E.append(
                        tuple(
                            root(m, k) + s * root(z, k if s > 0 else not k)
                            for k in (False, True)
                        )
                    )
                if min(t[0] for t in E) <= 0 or not contains([A, C, E], target):
                    break
                ends.append(E)
            if len(ends) < 2:
                tests.append([a, b, dx, dy, len(ends), tilt(A, B, C, D)])
                continue
            records = []
            for N in [10000, 10**6, 10**8]:
                g, other = [(i, N - i) for i in [round(N * e[0][0] ** 2) for e in ends]]
                if not contains([A, C, box(g)], B) or not contains(
                    [A, C, box(other)], D
                ):
                    continue
                # The geodesic contains this Euclidean midpoint.
                errors = []
                for i, j, c in zip(box(g), box(other), C):
                    errors.append(
                        max(abs((x + y) / 2 - z) for x, y, z in product(i, j, c))
                    )
                top = sum(
                    max(c[1], (x[1] + y[1]) / 2) ** 2
                    for c, x, y in zip(C, box(g), box(other))
                )
                assert top < 1
                records.append([N, g, other, str(sum(errors) / (1 - top))])
            tests.append([a, b, dx, dy, len(ends), records])
    return tests


def tilt(A, B, C, D):
    # A rational point on the ideal arc fixes the second endpoint
    # by the power of C. Screen in double, accept via directed intervals.
    from mpmath import iv as I
    from math import floor

    u, v = [float(z[0]) for z in C]
    aa, bb, cc, dd = [[float(p[0]) for p in t] for t in (A, B, C, D)]

    def test(t, k):
        x, y = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
        r = (1 - u * u - v * v) / ((x - u) ** 2 + (y - v) ** 2)
        X, Y = u + r * (u - x), v + r * (v - y)
        if min(X, Y) <= 1.0e-6:
            return

        def inside(q, p):
            d = [
                (s[0] - p[0]) * (w[1] - p[1]) - (s[1] - p[1]) * (w[0] - p[0])
                for s, w in [(aa, cc), (cc, q), (q, aa)]
            ]
            return min(d) > 1e-8 or max(d) < -1e-8

        if not (inside([x, y], bb) and inside([X, Y], dd)):
            return
        prec = I.dps
        try:
            I.dps = 35

            def number(f):
                return I.mpf(f.numerator) / f.denominator

            def interval(q):
                return I.mpf([number(q[0]).a, number(q[1]).b])

            t = I.mpf(k) / 1000
            x, y = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
            a, b = map(interval, C)
            r = (1 - a * a - b * b) / ((x - a) ** 2 + (y - b) ** 2)
            X, Y = a + r * (a - x), b + r * (b - y)
            assert min(X, Y) > 0 and r > 0

            def point(z):
                low = floor(float(z.a) * 10**12) - 1
                assert z > number(F(low, 10**12)) and z < number(F(low + 3, 10**12))
                return F(low, 10**12), F(low + 3, 10**12)

            if not contains([A, C, list(map(point, [x, y]))], B) or not contains(
                [A, C, list(map(point, [X, Y]))], D
            ):
                return
            result = []
            for N in [10000, 10**6, 10**8]:
                g, h = [
                    (j, N - j) for j in [round(N * float(q.a) ** 2) for q in (x, X)]
                ]
                if not contains([A, C, box(g)], B) or not contains([A, C, box(h)], D):
                    continue
                P = [
                    (interval(f) * r + interval(z)) / (1 + r)
                    for f, z in zip(box(g), box(h))
                ]
                gap = sum(abs(x - y) for x, y in zip(P, (a, b)))
                den = 1 - max(sum(x * x for x in P), a * a + b * b)
                assert den > 0
                result.append([N, g, h, str((gap / den).b)])
            return [k, result]
        finally:
            I.dps = prec

    for k in range(1, 1000):
        q = test(k / 1000, k)
        if q:
            return q
    return []
