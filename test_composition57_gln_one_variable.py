from collections import Counter
from unittest import TestCase

from composition.lvii_pilot.gln import one_variable as p


class TestOneVariable(TestCase):
    def test_strict_boundary(self):
        for m in range(1, 10):
            a, c = (1,) * m, (0,) * m
            self.assertEqual(p.read(a, c, (0, 1)), p.read(c, a, (0, 1)))
            self.assertEqual(p.ranks(a, c, (0, 1)), Counter({0: 1, m: 1}))
            self.assertEqual(
                p.ranks((2,) * m, a, (0, 1)), Counter({m * k: 1 for k in range(4)})
            )
            if m > 1:
                b = (0,) + (1,) * (m - 1)
                self.assertEqual(p.ranks(b, c, (0, 1)), Counter({m - 1: 1}))

    def test_same_size(self):
        a, b = (2, 0, 2, 0, 3, 1), (0, 1, 1, 2, 1, 1)
        self.assertEqual(p.boxes(a, b, (0, 2, 4)), [(-2, 0), (0, 1)])
        self.assertEqual(p.ranks(a, b, (0, 2, 4)), Counter({2: 1, 5: 2, 8: 2, 11: 1}))
        self.assertEqual(p.ranks(a, b, (0, 1, 2)), Counter({8: 1}))
        self.assertEqual(p.ranks(a, b, (1, 3, 5))[8], 1)

    def test_distance(self):
        self.assertEqual(p.best(6, 4, 1), 3)
        self.assertEqual(p.best(6, 4, 4), 2)
        self.assertEqual(p.best(6, 7, 0), 7)
        self.assertEqual(p.best(6, 7, 6), 0)
        self.assertEqual(p.distance(6, (1, 3, 5), 4), 0)
        self.assertEqual(p.distance(6, (1, 3, 5), 2), 2)
