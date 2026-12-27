"""Verify fixed and adaptive two-hit probes in the actual alphabet."""

import unittest
from itertools import combinations, pairwise
from math import comb

from composition.fiftyfive.halfprice import adaptive, long, panel, tri
from composition.fiftyfour.rulers import verify


class Rulers(unittest.TestCase):
    def test_installed(self):
        for r, n in [(32, 572), (33, 573), (33, 606), (34, 607), (34, 608), (34, 641)]:
            answer = panel(r, n)
            check = verify(r, n, answer[3])
            self.assertEqual(check[3:], [answer[4], answer[7], answer[6]])
            self.assertEqual(adaptive(n), [n, (n + 1) // 2, comb(n, 2)])

    def test_layout(self):
        for r in range(1200, 1401):
            X, Y, _, _ = long(r)
            m = (tri(r) + (r + 1) // 2 + 128) // 2
            seen = set()
            singles = set()
            for bins in (X, Y):
                last = -1
                for v in bins:
                    self.assertGreater(v[0], last)
                    last = v[-1]
                    for i, j in combinations(v, 2):
                        self.assertNotIn(j - i, seen)
                        seen.add(j - i)
                    singles.update(b - a for a, b in pairwise(v))
                self.assertLess(last, m)
            self.assertEqual(singles, set(range(1, r + 1)))
            self.assertTrue(set().union(*X).isdisjoint(set().union(*Y)))
