"""A translated obstruction, joint finite extensions and transport margins."""

from fractions import Fraction as F
from itertools import combinations
from math import factorial

from mpmath import iv as I

from ..fortythree.diameter import optimize
from .pilots.verify import box, corners


def barrier():
    # Coefficients and RHS can each vary by e. A relaxed member remains
    # inside the cap obtained by reducing its threshold by 3e.
    e = F(1, 10**7)
    caps = [
        (1, 0, F(".99999")),
        (0, 1, F(".999")),
        (1, 1, F("1.41")),
        (1, F(".30"), F("1.005")),
    ]
    rows = []
    for n in (100000, 1000000):
        sites = [(16 + n, 0), (16, n), (16 + n, n), (16, 0)]
        margins = [
            min(a * x + b * y - c for x, y in corners(box(t)))
            for (a, b, c), t in zip(caps, sites)
        ]
        assert min(margins) > 3 * e
        rows.append([n, list(map(str, margins))])
    # Positive combinations of two normals separate each relaxed intersection from the disk.
    proofs = []
    for (a, b, c), (r, s, t) in combinations(caps, 2):
        c -= 3 * e
        t -= 3 * e
        u = t * (a * a + b * b) - c * (a * r + b * s)
        v = c * (r * r + s * s) - t * (a * r + b * s)
        slack = (v * c + u * t) ** 2 - (v * a + u * r) ** 2 - (v * b + u * s) ** 2
        assert min(u, v, slack) > 0
        proofs.append(list(map(str, (v, u, slack))))
    # In normalized cut coordinates take angular & offset halfwidth e/2.
    # Density at least 1/4 and the four disjoint cuts give a uniform discount.
    return dict(rows=rows, proofs=proofs, discount=str(e * e / 4))


def run(times, inputs):
    result = barrier()
    g = []
    for c in (1, 2, 5):
        h = F(1)
        for m in range(1, 33):
            h *= 1 + F(c, m + 1)
            assert h == F(factorial(m + 1 + c), factorial(1 + c) * factorial(m + 1))
        g.append([c, str(h)])
    result["gamma"] = g
    old = I.dps
    try:
        I.dps = 55
        result["charts"] = charts()
        base = [(0, 0), (1, 0), (1, 2), (0, 2)]
        result["joint"] = []
        for m in (3, 27):
            k = m // 2
            q = optimize(
                base
                + [(8 * m + k, k), (k, 16 * m + k), (9 * m - 1, 0), (0, 17 * m - 1)]
            )
            result["joint"].append([m, q[1], *[t[0] for t in q[2:]]])
        # limiting triangle excess for fixed-proportion approaches
        u, v = I.sqrt(17) / I.sqrt(18), 1 / I.sqrt(18)
        x, y = 1 / I.sqrt(34), I.sqrt(33) / I.sqrt(34)
        limit = (
            I.log(4 * (1 - (u + v) / 2) * (1 - (x + y) / 2) / (1 - u * x - v * y)) / 2
        )
        assert limit > 0
        result["limit"] = str(limit)
    finally:
        I.dps = old
    return result


def charts():
    # Keep the normal in the same Lorentz convention as the sites.
    def lift(x, y):
        return (I.sqrt(x + I.mpf(1) / 2), I.sqrt(y + I.mpf(1) / 2), I.sqrt(2 + x + y))

    def boost(p):
        x, y, z = p
        return ((5 * x + 3 * z) / 4, y, (3 * x + 5 * z) / 4)

    def dot(p, q):
        return p[0] * q[0] + p[1] * q[1] - p[2] * q[2]

    base = [(0, 0), (1, 0), (1, 2), (0, 2)]
    sites = [lift(*p) for p in base]
    normal = (I.mpf(1), I.mpf(0), I.mpf(3) / 5)
    decisions = []
    for p in sites:
        for q in sites:
            assert abs(dot(boost(p), boost(q)) - dot(p, q)) < I.mpf("1e-48")
        a = dot(normal, p)
        b = dot(boost(normal), boost(p))
        c = dot(normal, boost(p))
        assert all(abs(z) > 0 for z in (a, b, c)) and (a > 0) == (b > 0)
        decisions.append([int(x > 0) for x in (a, b, c)])
    # Equal radius at fixed total count. Relative Gamma mass of the
    # half-prior sites (n,0) and (n-1,1) under the beta-binomial law.
    import math

    moves = []
    for n in [2, 8, 32]:
        p, q = lift(n, 0), lift(n - 1, 1)
        assert abs(p[2] - q[2]) < I.mpf("1e-48")
        cos = (p[0] * q[0] + p[1] * q[1]) / (1 + n)
        angle = I.atan2(I.sqrt(1 - cos * cos), cos)
        assert angle > 0
        ratio = F(math.comb(2 * n, n), 2 * math.comb(2 * n - 2, n - 1))
        assert ratio == F(2 * n - 1, n)
        moves.append([n, str(angle), str(ratio)])

    def ideal(r, d):
        return tuple(
            (F(isqrt(k * 10**34 // d), 10**17), F(isqrt(k * 10**34 // d) + 1, 10**17))
            for k in r
        )

    from math import isqrt

    from .pilots.verify import inside

    A, B, C, D = map(box, base)
    margins = [inside(A, ideal([17, 1], 18), C, B), inside(A, C, ideal([1, 33], 34), D)]
    assert min(margins) > 0
    return dict(decisions=decisions, moves=moves, margins=list(map(str, margins)))
