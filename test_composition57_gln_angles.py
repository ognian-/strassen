import unittest
from fractions import Fraction as F

from composition.lvii_pilot.gln import angles as a


class Angles(unittest.TestCase):
    def test_exact(self):
        self.assertEqual(a.tail(4, F(1, 7)), F(5, 21))
        self.assertEqual(a.jumps(4)[7], F(7, 6))
        self.assertEqual(a.clearance(F(2, 7), 4), F(1, 7))

    def test_first_overlap(self):
        self.assertEqual(a.ramanujan(4, 1), 0)
        self.assertAlmostEqual(a.shell_mode(4, F(1, 7), 1), 0)
        self.assertGreater(a.shell_mode(4, F(1, 6), 1), 0)

    def test_odd(self):
        self.assertEqual(a.pin(4)["jump_norm"], "6")
        self.assertEqual(a.pin(70)["order"], 139)

    def test_places(self):
        self.assertEqual(len(a.gaussian_angles(100)), 11)
