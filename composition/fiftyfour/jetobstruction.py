"""A successful ordinary line equation defeated only by the missing derivative."""

from fractions import Fraction

import sympy as sp

from ._descentcheck import equal


def run(times, inputs):
    z, u, d = sp.symbols("z u d")
    T = sp.Rational(1, 4)
    B2 = d + 4
    g = 1 - 6 * u + 9 * u**2 + d * u**3
    # Flex condition with V=sqrt(d+4)/8 at t.
    lhs = sp.diff(g, u).subs(u, T) ** 2 * 16 / B2
    rhs = 9 + 3 * d * T
    equal(lhs - rhs, -3 * d * (d + 112) / (16 * (d + 4)))
    d0 = -112
    A = -6 * d0 - 27
    C = d0 * d0 + 18 * d0 + 54
    j = Fraction(1728 * 4 * A**3, 4 * A**3 + 27 * C**2)
    assert j.denominator != 1
    eta = sp.sqrt(-3)
    w = (eta - 1) / 2
    H = (z + w**2) / (z + w)
    v = w * z
    U = v / (1 + v) ** 2
    W = 1 / (1 + v) ** 3
    report = []
    for s in (-1, 1):
        B = 6 * s * eta
        # Both ramification points have the displayed tangent to the cubic at -t.
        line = B / 8 + 5 * B * (u - T) / 6
        equal(g.subs(d, d0) - line**2, d0 * (u - T) ** 3)
        f = z**6 + (d0 + 2) * z**3 + 1
        Y = B * (1 + 3 * (z - 1) / 2)
        assert sp.rem(Y**2 - f, (z - 1) ** 2, z) == 0
        L = W * Y + line.subs(u, U)

        def value(t):
            return sp.simplify(sp.expand_complex(t.subs(z, 1)))

        def log(t):
            return sp.simplify(value(sp.diff(t, z)) / value(t))

        equal(value(U), 1)
        equal(value(W * Y), -B)
        equal(value(L), -B / 4)
        equal(log(H), eta)
        equal(log(L), -8 * eta / 3)
        R = 1 / (L * H**3)
        delta = sp.simplify(log(R))
        equal(delta, -eta / 3)
        # Direct truncated division with Y and z allowed to move together.
        P, Q = sp.cancel(R).as_numer_denom()
        numerator = sp.expand(P - value(R) * (1 + delta * (z - 1)) * Q)
        assert sp.rem(numerator, (z - 1) ** 2, z, domain="EX") == 0
        report.append(
            {
                "B": str(B),
                "L_at_Q": str(value(L)),
                "residual": str(value(R)),
                "log_ratio": str(delta),
                "log_ratio_squared": str(sp.simplify(delta**2)),
            }
        )
    return {
        "j": str(j),
        "d": d0,
        "two_fibres": report,
        "ordinary_solution": [1, 3, 2],
        "order": 2,
    }
