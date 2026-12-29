"""Independent clock checks against rectangular Smith forms and dated readings."""

import unittest
from itertools import combinations
from math import gcd, lcm

from sympy import ZZ, Matrix
from sympy.matrices.normalforms import smith_normal_form

from composition.lvii_pilot.gln import calendars as c


class CalendarTests(unittest.TestCase):
    def test_inverses(self):
        for v in [(1, 4, 7, 10), (1, 5, 7, 11, 13), (6, 12, 18, 24, 30, 36)]:
            for d in range(3, len(v) + 1):
                for indices in combinations(v, d):
                    nodes = [2**i for i in indices]
                    M = Matrix([[1, x, x * x] for x in nodes])
                    a, T = c.inverse(nodes)
                    self.assertEqual(Matrix(T) * M, a * Matrix.eye(3))
                    self.assertEqual(a, abs(smith_normal_form(M, domain=ZZ)[2, 2]))

    def test_layers(self):
        for L, read in ((36, 44), (60, 62), (70, 48)):
            cert = c.clock(L)
            self.assertEqual(cert["minimum"], read)
            for g, h, dates, b, r, why in cert["groups"]:
                self.assertEqual(max(dates) <= 6 * L, True)
                self.assertEqual({gcd(z, L) for z in dates}, {g})
                self.assertEqual(
                    b * r * lcm(1, cert["scalar"] // (b * r)), cert["scalar"]
                )
                if len(dates) == 6:
                    m = why[1]
                    self.assertGreater(m, 1)
                    self.assertEqual(gcd(m, cert["scalar"] // r), 1)
                    self.assertEqual(pow(2, 3 * g, m), 1)
                    self.assertEqual(
                        [sum((x // g) % 3 == j for x in dates) for j in range(3)],
                        [2] * 3,
                    )
                elif len(dates) == 5:
                    allowed = why[1]
                    self.assertTrue(h in (3, 6))
                    for shift in range(1, h + 1):
                        if gcd(shift, h) > 1:
                            continue
                        for z in combinations(allowed, 3):
                            s = [shift] + [t + shift for t in z]
                            self.assertFalse(
                                all(gcd(v, h) == 1 for v in s)
                                and all(t - u in allowed for u, t in combinations(s, 2))
                            )
                else:
                    self.assertEqual(len(dates), 4)

    def test_absence_controls(self):
        for s in (2, 3, 4, 6, 12, 20, 45, 70):
            for d in c.f.divisors(s):
                expect = d
                for j in range(2, s // d + 1):
                    if (s // d) % j == 0 and all(j % i for i in range(2, j)):
                        expect *= j
                self.assertEqual(c.gamma(d, s, c.f.cycles(s)), expect)


if __name__ == "__main__":
    unittest.main()
