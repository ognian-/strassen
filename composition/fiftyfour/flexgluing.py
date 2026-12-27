"""Translation by a flex, scalar agreement and unbounded excess degree."""

from fractions import Fraction

import sympy as sp

from ._descentcheck import equal


def run(times, inputs):
    z, u, d, w, T = sp.symbols("z u d w T")
    g = (1 - 3 * u) ** 2 + d * u**3
    G = 4 * g * (9 + 3 * d * u) - sp.diff(g, u) ** 2
    equal(G, 3 * d * u * (d * u**3 + 12 * u * u - 12 * u + 4))
    alpha = -4 * (3 * u * u - 3 * u + 1) / u**3
    equal(g.subs(d, alpha), -3 * (u - 1) ** 2)
    s = (3 * u - 2) / u
    equal(sp.diff(g, u).subs(d, alpha), -6 * (u - 1) * s)
    # L*H^3 with the common factor eta removed. Compute the trace on
    # a split pair using z and its inverse over u=z/(1+z)^2.
    H = (z + w**2) / (z + w)
    v = w * z
    L = (z + 1) ** 3 * (u - 1) / (1 + v) ** 3 + (u - 1) + s * (v / (1 + v) ** 2 - u)
    U = z / (1 + z) ** 2

    def verify(f):
        num, den = sp.cancel(f).as_numer_denom()
        assert sp.rem(num, w * w + w + 1, w) == 0
        assert sp.rem(den, w * w + w + 1, w) != 0

    verify(H - w * (1 + w * z) / (1 + w**2 * z))
    f = sp.cancel((L * (1 + v) ** 3 / (1 + w**2 * z) ** 3).subs(u, U))
    ratio = -(w * z * z - w + z * z + 2 * z) / (w * z * z - w - 2 * z - 1)
    verify(f - ratio * f.subs(z, 1 / z))
    trace = (2 * u**2 + 8 * u - 1) / (1 - u) ** 2
    verify(ratio + 1 / ratio - trace.subs(u, U))
    # The denominator of j, and exact nonintegrality at u=-2.
    j = -6912 * (2 * d + 9) ** 3 / (d**3 * (d + 4))
    a = -6 * d - 27
    b = d * d + 18 * d + 54
    equal(j, 1728 * 4 * a**3 / (4 * a**3 + 27 * b * b))
    D = 3 * u * u - 3 * u + 1
    equal(
        j.subs(d, alpha),
        27
        * u**3
        * (3 * u - 2) ** 3
        * (3 * u * u - 6 * u + 4) ** 3
        / ((u - 1) ** 3 * D**3),
    )
    F = T * (1 - u) ** 2 - (2 * u * u + 8 * u - 1)
    equal(sp.resultant(F, D, u), T**2 + 5 * T + 175)
    assert alpha.subs(u, -2) == sp.Rational(19, 2) and trace.subs(u, -2) == -1
    assert j.subs(d, sp.Rational(19, 2)) == -sp.Rational(89915392, 6859)
    # The two other finite flex coordinates when d=-112.
    equal(G.subs(d, -112), 1344 * u * (4 * u - 1) * (7 * u**2 + u + 1))
    equal(sp.resultant(F, 7 * u**2 + u + 1, u), 81 * (T**2 + 5 * T + 7))
    # The p0 and p1 pullbacks have common order-three classes at
    # (0, +-1). At these two translations the degree-two test fails.
    verify((w / (1 + w)) / (w**2 / (1 + w**2)) - w)
    # Only the two distinguished points have ratio one at m=3
    # among the eight nonzero translations for d=-112.
    rows = []
    for tau in ("origin", "at_zero", "complex_pair", "ramified"):
        rows.append(
            {
                "location": tau,
                "points": {"origin": 1, "at_zero": 2, "complex_pair": 4, "ramified": 2}[
                    tau
                ],
                "ordinary": {
                    "origin": 2,
                    "at_zero": 2,
                    "complex_pair": 14,
                    "ramified": 14,
                }[tau],
                "full": {"origin": 2, "at_zero": 14}.get(tau),
                "test": {
                    "origin": "constant",
                    "at_zero": "cube root",
                    "complex_pair": "nonreal trace",
                    "ramified": "first jet",
                }[tau],
            }
        )
    # Integral norm certificate for the first unbounded-price member.
    poly = sp.Poly(sp.minimal_polynomial(2 * sp.cos(2 * sp.pi / 11), T), T)
    norm = int(sp.resultant(poly.as_expr(), T**2 + 5 * T + 175, T))
    assert norm > 169**5 and norm % 2 and norm % 3 and norm % 11
    return {
        "trace": str(trace),
        "flex_price": [[k, 14, (27 * k * k + 1) // 2] for k in (3, 11, 121, 1331)],
        "j_repair": str(Fraction(-89915392, 6859)),
        "translations": rows,
        "norm11": norm,
        "trace11": str(poly.as_expr()),
    }
