from fractions import Fraction as F
from unittest import TestCase

from composition.lvii_pilot.gln import alias


class Alias(TestCase):
    def test_interlace(self):
        self.assertEqual(
            [alias.threshold(k) for k in range(1, 9)], [1, 1, 3, 4, 12, 16, 48, 64]
        )
        self.assertTrue(alias.same_phase())
        self.assertEqual(alias.mixed_failure(3), 4)

    def test_odd(self):
        data = alias.example(3)
        face = {x[:2]: v for x, v in data.items() if x[2] == 1}
        self.assertEqual(
            {x for x, v in face.items() if v == 1}, {(-1, 0), (0, 1), (1, -1)}
        )
        self.assertTrue(alias.separate(face))
        del face[-1, 0]
        self.assertFalse(alias.separate(face))

    def test_even(self):
        self.assertEqual(alias.small(2, 0)["survivors"], {"1+1": 1})
        self.assertFalse(alias.small(3, 0)["survivors"])

    def test_lifts(self):
        self.assertGreater(alias.gap(F(1, 2)), 0)
        self.assertLess(alias.gap(F(1)), 0)
        self.assertEqual(alias.simplex(3, 5), {0: 3, 1: 3})
        self.assertEqual(alias.simplex(3, 6)[2], 1)
