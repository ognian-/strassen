"""Small alternating sweeps and exact predecessor transition tests."""

import unittest
from fractions import Fraction as Q
from itertools import product

from composition.fiftyfour.blockfees import alphabetic
from composition.fiftyfour.common import past
from composition.fiftysix.missbranch import (
    SHIFT,
    actual,
    alternative,
    spatial,
    terms,
    tree,
)


class Branch(unittest.TestCase):
    def test_dynamic(self):
        for h in product(range(3), repeat=5):
            self.assertEqual(tree(h), alphabetic(h))

    def test_direct(self):
        h = [2, 1, 3, 1, 2]
        n = sum(h)
        Z = spatial(h)
        M = terms(h, Z)
        for t in (0, 1, 3, 4):
            q = Q(t, 4)
            r, T = alternative(Z, M, q)
            v = [0] * 7
            for i, j in product(range(n), repeat=2):
                count = 32 - 7 * t + n * t * sum((i + d) % n == j for d in SHIFT)
                for k, z in enumerate(actual(h, T, i, [j])):
                    v[k] += count * z
            self.assertEqual(tuple(Q(w, 32 * n * n) for w in v), r)

    def test_tables(self):
        group = past(56, "missbranch")
        self.assertEqual(list(map(len, group)), [4] * 12)
        for layouts in group:
            for chart in layouts:
                k = chart["size"][-1]
                for rates, plans, first, fees in chart["rows"]:
                    _stat, old, one, sign, *_ = map(Q, rates)
                    self.assertLessEqual(sign, one)
                    self.assertLessEqual(one, old)
                    for w in plans[:-1]:
                        self.assertEqual(len(w), 2 * k - 1)
                        self.assertEqual(w.count("0"), k)
                    self.assertEqual(len(fees), 2)
                    self.assertEqual(len(first), 3)
                trace = chart["first"]
                if len(trace) > 2:
                    self.assertLessEqual(Q(trace[-2]), 0)
                    self.assertGreater(Q(trace[-1]), 0)

    def test_paid_full_sample(self):
        counts = [[0, 0, 0] for _ in range(5)]
        for group in past(56, "missbranch"):
            for chart in group:
                k = chart["size"][-1]
                width = (k - 1).bit_length()
                f = 2 * k - 1
                for i, (_, _, _, fees) in enumerate(chart["rows"]):
                    for stat, old, one, sign, further, _, flips in fees:
                        for j, r in enumerate((0, Q(1, 32), 1)):
                            base = (1 + r) * width + r * flips
                            best = min(stat, base + min(old, one))
                            counts[i][j] += sign + base + f < best
                            if j == 0:
                                self.assertGreaterEqual(
                                    further + base + f + width, best
                                )
        self.assertEqual(counts, [[0] * 3] * 2 + [[96, 96, 0]] + [[96] * 3] * 2)
