"""Brute-force the first sender and an analytic continuous check."""

import unittest
from fractions import Fraction as Q
from itertools import product

from composition.fiftyfive.onecomparison import directional, grid, regimes


class Compare(unittest.TestCase):
    def test_cells(self):
        for a, b in product(range(-1, 4), repeat=2):
            costs = []
            for w in product(range(4), repeat=4):
                if all(
                    all((max(X) - t <= a or t - min(X) <= b) for t in range(4))
                    for X in [[i for i in range(4) if w[i] == v] for v in set(w)]
                ):
                    costs.append(len(set(w)))
            if costs:
                self.assertEqual(min(costs), grid(4, a, b)[0])
            else:
                self.assertIsNone(grid(4, a, b))

    def test_intervals(self):
        for k in range(1, 13):
            self.assertEqual(directional((0, 10), (0, 10), k), Q(5, k))
        self.assertEqual(directional((0, 1), (3, 7), 1), 0)
        self.assertEqual(
            regimes(11, -1, 1, 4)[:2],
            [["0", None, None, None, 11], ["1/4", 6, 6, 12, 6]],
        )
