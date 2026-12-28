"""Price-profile compression against the direct noisy search."""

import unittest
from itertools import product
from random import Random

from composition.fiftyfour.quotes4 import direct
from composition.fiftysix import markerdates as m


class TestDates(unittest.TestCase):
    def test_examples(self):
        for k, P, Q, a, b in m.run({}, None)["swaps"]:
            self.assertEqual((a, b), (k == 4, k >= 2))
            for D, z in [(P, a), (Q, b)]:
                A = tuple(tuple(10 if v < 0 else 10 - v for v in x) for x in D)
                self.assertEqual(z, direct(A, 1, 4)[0] <= 9)

    def test_replacements(self):
        D = ((1, 2, 3), (-1, 3, -1), (3, -1, 2))
        A, n = m.exposure(D, 3)
        self.assertLessEqual(n, 32)
        for t in product([-1, 1, 2, 3], repeat=3):
            cost = tuple(tuple(9 if v < 0 else 9 - v for v in row) for row in (*D, t))
            self.assertEqual(
                direct(cost, 1, 3)[0] <= 8,
                any(all(a <= b for a, b in zip(x, t, strict=True)) for x in A),
            )

    def test_random(self):
        rng = Random(5659)
        for f in [0, 1, 3]:
            for n in range(1, 6):
                for h in range(6):
                    A = tuple(
                        tuple(rng.randint(0, 20) for j in range(3)) for i in range(n)
                    )
                    price = direct(A, f, h)[0]
                    self.assertTrue(m.success(m.deadlines(A, price, f, h), h))
                    self.assertFalse(m.success(m.deadlines(A, price - 1, f, h), h))
