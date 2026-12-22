"""Asymmetric finite witnesses and limiting tangents in the Klein disk."""

from ..killing_pilot import root, distance, F
from itertools import product
from math import gcd, isqrt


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
    S = square(4, 4)
    A, B, C, D = map(box, S)
    seen = {}
    checked = 0
    hits = []
    for q in range(1, 151):
        for x in range(1, isqrt(20 * q * q - 2) + 1, 2):
            z = 20 * q * q - 2 - x * x
            y = isqrt(z)
            if y * y != z or x == y:
                continue
            u, v = x - 3 * q, y - 3 * q
            if u * v >= 0:
                continue
            site = ((x * x - 1) // 2, (y * y - 1) // 2)
            assert sum(site) + 2 == 10 * q * q
            checked += 1
            if not contains([A, C, box(site)], B if u > 0 else D):
                continue
            d = gcd(u, v)
            t = (u // d, v // d)
            if r := seen.get((-t[0], -t[1])):
                hits.append([r, [site, x, y, q], t])
            seen.setdefault(t, [site, x, y, q])
    assert hits
    values = [distance(S[i - 1], S[i]) for i in range(4)]
    bounds = [str(sum(x) / 2) for x in zip(*values)]
    # Tangent through C, extended to the unit circle in both directions.
    tests = []
    for a, b in product(range(1, 10), repeat=2):
        if a == b and a != 1:
            continue
        A, B, C, D = map(box, square(a, b))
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
        assert len(ends) == 2
        records = []
        for N in [10000, 10**6, 10**8]:
            g, other = [(i, N - i) for i in [round(N * e[0][0] ** 2) for e in ends]]
            if not contains([A, C, box(g)], B) or not contains([A, C, box(other)], D):
                continue
            # The geodesic contains this Euclidean midpoint.
            errors = []
            for i, j, c in zip(box(g), box(other), C):
                errors.append(max(abs((x + y) / 2 - z) for x, y, z in product(i, j, c)))
            top = sum(
                max(c[1], (x[1] + y[1]) / 2) ** 2
                for c, x, y in zip(C, box(g), box(other))
            )
            assert top < 1
            records.append([N, g, other, str(sum(errors) / (1 - top))])
        tests.append([a, b, records])
    return dict(trials=checked, hits=hits, price=bounds, limits=tests)
