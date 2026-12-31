"""Whole-graph bounds on the supplied seven-variable Jones slice."""

import unittest
from collections import Counter
from math import prod

import numpy as np

from composition.sixty.calibrationsflags import (
    AX,
    GOALS,
    READINGS,
    past,
    place,
    simplex,
)


class Geometry(unittest.TestCase):
    def test_orders(self):
        old = past(55, "coflags")["cubic"]["degree15"]
        fit = past(60, "calibrationsflags")
        self.assertEqual(len(fit["charts"]), 44)
        direct = set()
        sizes = Counter()
        for i, c, A, B in fit["charts"]:
            f, g = old[i]
            self.assertEqual(c, 6**7 * prod(min(len(w), 3) for w in g))
            for line in A, B:
                self.assertEqual(line, sorted(line))
                self.assertLessEqual(max(line), 6**7 * 81)
            if max(A + B) > c:
                direct.add(i)
                sizes[max(A + B)] += 1
                self.assertIn(2, list(map(len, f)))
                self.assertEqual(c, 6**7 * 54)
        self.assertEqual(direct, {5, 14, 36, 37, 38, 39, 40, 41, 42, 43})
        self.assertEqual(sizes, {22277376: 7, 22063104: 2, 21378816: 1})
        self.assertEqual(len(fit["removed"]), 14)
        self.assertIn(34, fit["removed"])
        self.assertTrue(direct <= set(fit["removed"]))
        self.assertEqual(direct & set(range(1, 6)), {5})

    def test_reverse_pivots(self):
        old = past(55, "coflags")["cubic"]["degree15"]
        for i in [14, 37, 43]:
            flag = old[i][0]
            self.assertIn("uy", flag)
            S = simplex()
            # Reverse the actual placing order to change all intermediate cells.
            for c, w in [
                *[(6, t) for t in flag[::-1]],
                *[(2, READINGS[j]) for j in GOALS[::-1]],
            ]:
                S = place(S, np.array([c * w.count(x) for x in AX], dtype=np.int64))
            self.assertEqual(int(S[2].sum()), 22277376)

    def test_rates(self):
        fit = past(60, "calibrationsflags")
        h = {(b, k): w for b, k, r, s, t, w in fit["powers"]}
        self.assertEqual(
            [[h[b, k] for k in (1, 2, 3)] for b in (1, 2, 4)],
            [[7, 6, 5], [6, 4, 4], [4, 4, 4]],
        )
        for a, L in fit["poles"]:
            self.assertEqual(
                sorted(L),
                sorted([i, j, 5 - i - j] for i in range(1, a + 1) for j in (0, 1)),
            )
