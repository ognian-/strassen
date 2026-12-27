"""Tight dimension loss at matched ring windows."""

from fractions import Fraction
from math import log, log1p, sqrt

try:
    from gmpy2 import mpz
except ImportError:
    mpz = int

from ..lv_pilot.periodic import pairs, power, pressure, rings

LOW = (2, 2, 2, 2, 2, 4, 2, 4, 2, 2, 4, 4)
HIGH = (2, 2, 2, 2, 4, 2, 2, 2, 4, 2, 4, 4)


def blowup(a, m):
    return tuple((6 - c if i % 2 else c) for c in a for i in range(m))


def mat(a, z):
    x, y, v, w, s = (1, 0, 0, 1, 1)
    for c in a:
        i, j, k, l = (1 + z, z, z * z, z * z) if c == 2 else (1, 1, z, z + z * z)
        x, y, v, w, s = (
            x * i + y * k,
            x * j + y * l,
            v * i + w * k,
            v * j + w * l,
            s * z * z,
        )
    assert x * w - y * v == s
    return x + w, s


def root(poly, bits):
    # Evaluate the signed numerator at every dyadic bisection point.
    n = len(poly) - 1
    k = mpz(0)
    for j in range(1, bits + 1):
        a = k * 2 + 1
        v = mpz(poly[-1])
        for i, c in enumerate(reversed(poly[:-1]), 1):
            v = v * a + (mpz(c) << (j * i))
        sign = (
            (mpz(1) << (7 * j * n)) + a ** (7 * n) - ((a ** (3 * n) * v) << (3 * n * j))
        )
        k = 2 * k + (sign > 0)
    return Fraction(int(k), 2**bits), Fraction(int(k) + 1, 2**bits)


def rank_control(a):
    t, _ = mat(a, 1)
    prev, now = 2, t
    torsion = []
    for _ in range(3):
        torsion.append(now - 2)
        prev, now = now, t * now - prev
    return {
        "ranks": [0, 0, 0, 0],
        "cokernel_order": torsion,
        "resonant_ranks": [1, 2, 1, 0],
    }


def receipt(m):
    l, h = blowup(LOW, m), blowup(HIGH, m)
    X, Y = rings(l), rings(h)
    assert power(X) == power(Y)
    assert pairs(X, 4 * m + 2) == pairs(Y, 4 * m + 2)
    assert pairs(X, 4 * m + 3) != pairs(Y, 4 * m + 3)
    for z in (1, 2, 3):
        c, d = blowup((2,), m), blowup((4,), m)
        x, s = mat(c, z)
        assert mat(d, z) == (x, s)
        y, _ = mat(c + d, z)
        assert (
            mat(h, z)[0] - mat(l, z)[0]
            == s * s * x * x * (y - 2 * s) * (x * x - 2 * s - y) ** 2
        )
    P, Q = pressure(X), pressure(Y)
    assert sum(P) == mat(l, 1)[0] and sum(Q) == mat(h, 1)[0]
    b = 12 * m + 48
    a1, a2 = root(P, b)
    b1, b2 = root(Q, b)
    assert b2 < a1
    return {
        "m": m,
        "window": 4 * m + 2,
        "length": len(X),
        "cohomology": [rank_control(l), rank_control(h)],
        "traces": [sum(P), sum(Q)],
        "subdivisions": b,
        "binary_log_arguments": [str(a1 / b2), str(a2 / b1)],
        "binary_gap_approx": log1p(float(a1 / b2 - 1)) / log(2),
        "plane_gap_approx": log1p(
            2
            * (sum(Q) - sum(P))
            / (sqrt(sum(P) ** 2 - 4) + sum(P))
            * (1 + (sum(P) + sum(Q)) / (sqrt(sum(P) ** 2 - 4) + sqrt(sum(Q) ** 2 - 4)))
            / 2
        )
        / (len(X) * log(1.5)),
    }


def run(times, inputs):
    return {
        "results": [receipt(m) for m in (1, 3, 5, 7, 9, 13)],
        "plane_alpha": 1 + sqrt(2),
    }
