from fractions import Fraction as F
from unittest import TestCase

from composition.lvii_pilot.gln import place_fan as p


class PlaceFanTests(TestCase):
    def test_flat(self):
        triangle = ((0, 0), (2, 0), (0, 3))
        self.assertEqual(p.mixed(triangle, triangle), 6)
        self.assertEqual(p.mixed(triangle, ((0, 0), (1, 0))), 3)
        self.assertEqual(p.mixed(((0, 0), (1, 2)), ((0, 0), (2, 4))), 0)
        self.assertEqual(
            p.mixed(*([((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1))] * 3)), 1
        )

    def test_orientation(self):
        for sign, expected in [(-1, [6, 8]), (1, [2, 2])]:
            P, Q = (p.hull(2, 2, i, sign) for i in [9, 6])
            f = p.auxiliaries(2, 2)
            self.assertEqual([p.mixed(P, P, *f), p.mixed(P, Q, *f)], expected)

    def test_fractional_bend(self):
        f = p.profile(1, 1, ((0, 0), (-2, 0), (0, -3)))
        self.assertEqual(f[2][0], [(F(3, 2), 2)])
        self.assertEqual(p.pairing(f, f), 6)
        self.assertEqual(
            p.mixed(((0, 0), (-2, 0), (0, -3)), ((0, 0), (-2, 0), (0, -3))), 6
        )

    def test_budget(self):
        self.assertEqual(p.covers(2, 2, 0), (0, 0))
        self.assertEqual(p.covers(2, 2, 15), (2, 2))
        self.assertEqual(p.covers(3, 3, 273), (F(3, 2), 2))
        self.assertEqual(p.arc(16)["nonincident"], 52)
