from unittest import TestCase

from composition.lvii_pilot.gln import newton as n


class TestCyclic(TestCase):
    def test_interpolation(self):
        for m, r in ((2, 4), (3, 2), (5, 3), (6, 3), (10, 4)):
            for ranks in (True, False):
                k, t = n.profile(m, r, ranks)
                self.assertEqual(t + [0] * k, n.factors(n.full(m, r, ranks)))

    def test_no_torsion(self):
        self.assertEqual(n.profile(1, 4), (4, []))
        self.assertEqual(n.profile(6, 1), (1, []))
        self.assertEqual(n.profile(6, 1, True), (0, [6]))
        self.assertEqual(n.profile(2, 2), (3, []))

    def test_primary(self):
        self.assertEqual(n.profile(11, 3), (3, [11] * 3))
        self.assertEqual(n.profile(11, 3, True), (0, [11] * 6))
        self.assertEqual(n.profile(6, 2, True), (1, [3, 3, 6]))

    def test_lifting(self):
        self.assertEqual([n.sharp_hole(m) for m in range(3, 8)], [3, 2, 5, 3, 7])
        self.assertEqual(n.combine((6, 12, 10, 5)), [2, 30, 60])
