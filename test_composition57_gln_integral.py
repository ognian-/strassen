import unittest

from composition.lvii_pilot.gln import integral as i


class Integral(unittest.TestCase):
    def test_exact_orbits(self):
        self.assertEqual(len(set(map(i.key, i.weights()))), 256)
        self.assertEqual(sum(1 for _ in i.normal_forms()), 31494)

    def test_signs(self):
        self.assertEqual(i.direct((1, 1, 1, 1), (0, 0, 1, 1)), (8, -8, 0, 0, -8, 8))
        self.assertEqual(i.direct((1, 1, 2, 0), (0, 0, 0, 2)), (0, 0, 16, -16, 16, -16))

    def test_quotient(self):
        self.assertFalse(i.relation((-1, -1, 1, 1, -1, -1)))
        self.assertTrue(i.relation(i.direct((0, 0, 0, 0), (2, 2, 2, 2))))

    def test_cycle(self):
        self.assertFalse(i.relation((32, 0, 0, 0, 0, 0)))
        self.assertTrue(i.relation((64, 0, 0, 0, 0, 0)))
        self.assertTrue(i.relation((16, 0, 0, 16, 0, 0)))
