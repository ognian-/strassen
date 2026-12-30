from fractions import Fraction
from unittest import TestCase

from composition.lvii_pilot.gln import monomials as m


class Coefficients(TestCase):
    def test_histories(self):
        self.assertEqual(m.old_cubic(), [88, 138, 152, 238])
        self.assertEqual(m.terms(((1, 1), (1, -1)))[(1, 1)], 0)

    def test_square_frames(self):
        self.assertEqual(m.panel(m.FIVE, 3)["smith"][-1], 36)
        self.assertEqual(m.panel(m.SIX, 3)["smith"], [1, *([2] * 6), 6, 6, 6])
        self.assertEqual(m.panel(m.SEVEN, 4)["smith"][-1], 24)
        self.assertEqual(m.cross((3, 3, 3), (1, 0, 0)), (0, 1, -1))

    def test_quartic_obstruction(self):
        self.assertEqual(m.exclude_six(), [65536, 24576, 36, 0])
        q = (*m.BASIS, (2, 1, 1), (1, 2, 1), (1, 1, 2))
        self.assertEqual(m.panel(q, 4)["smith"][-1], 288)

    def test_metric(self):
        self.assertEqual(len(m.S), 12)
        for k in (0, 1, 2, 3, 10):
            v = m.fisher(k)
            self.assertEqual(Fraction(v["difference"]), Fraction(22, 64 * (12 + k)))
            self.assertEqual(
                64 * Fraction(v["total"]),
                Fraction(1, 4) - Fraction(k * k, 4 * (12 + k) ** 2),
            )
