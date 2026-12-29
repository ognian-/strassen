import unittest

from composition.lvii_pilot.gln import thin


class Thin(unittest.TestCase):
    def test_orders(self):
        self.assertEqual(thin.bounds(9), [3])
        self.assertEqual(thin.bounds(10), [])
        self.assertEqual(thin.pair(12), (2, 6))
        self.assertEqual(thin.bounds(101), [])

    def test_price(self):
        for d in (2, 3, 7):
            for x, y in thin.phase(d):
                self.assertEqual(x.total(), (6 if d == 2 else 5) * d)
                self.assertEqual(x.total(), y.total())

    def test_parallel(self):
        self.assertEqual(thin.shapes()["common_shift_sizes"], {1: 24, 2: 6})

    def test_forced(self):
        for b in (12, 15, 77):
            self.assertEqual(thin.collision(b, ((0, 0), (1, 3), (2, 6)))["rank"], b)
