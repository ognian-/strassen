"""Verify shift permissions by explicit pole orders."""

from unittest import TestCase

from composition.fiftyfour.common import past


class Jets(TestCase):
    def test_poles(self):
        for i, row in enumerate(past(55, "offaxis")["forms"]):
            for du, dl, checks in row[-1]:
                S = (0, 4 - i + du, i + dl)
                for q, (power, d) in zip(checks, [(1, 4), (1, 2), (3, 4)], strict=True):
                    for observed, v, e in zip(q, S, (1, 8, 1), strict=True):
                        self.assertGreaterEqual(power * v + d * (observed - e), 0)
                        if observed:
                            self.assertLess(power * v + d * (observed - 1 - e), 0)

    def test_centre(self):
        # Direct evaluation of the first and second coefficients with z=1/t formal.
        import sympy as sp

        a, u, d, L, m, n, z = sp.symbols("a u d L m n z")
        q = ((u**4 - a * u**2 * z + a * z**3) ** 2 - z**8) * (
            L + 4 * d * (z * m + z**2 * n)
        ) ** 2 + z**10
        for j, s in enumerate(past(55, "offaxis")["branch"]):
            self.assertEqual(
                sp.expand(
                    sp.diff(q, z, j).subs(z, 0) / sp.factorial(j)
                    - sp.sympify(s, locals={"L": L, "M": m, "N": n})
                ),
                0,
            )
