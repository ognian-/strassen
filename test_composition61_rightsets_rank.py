"""Small independent checks on the marked rank and announced-clock results."""

import unittest
from collections import Counter

from composition.fiftyeight.rightsets_rank import stock
from composition.fiftyseven.rightsets import read
from composition.sixtyone.rightsets_inspect import guard


class Inspection(unittest.TestCase):
    def test_four(self):
        D = read("rightsets_four", 61)
        self.assertEqual(len(D["spaces"]), 20)
        self.assertEqual(sorted(j for g in D["spaces"] for j in g), list(range(26)))
        self.assertEqual(sum(m for tag, m in D["exchange"]), 1680)
        self.assertEqual(len(D["census"]), 9)
        self.assertEqual(sum(r[2] for r in D["census"]), 387)
        self.assertEqual(
            [sum(n[j] for B, k, n, c in D["cases"]) for j in range(5)],
            [112, 6, 6, 36, 0],
        )
        self.assertEqual(D["positive"][1:], [137, 3, 20])

    def test_recipes(self):
        d = read("rightsets_inspect", 61)
        W = [V for r, V in stock() if r == 7][26]
        self.assertEqual(len(d["overlap"]), 49)
        count = 0
        for (k, cost, bound, *order), arr in d["overlap"]:
            self.assertGreaterEqual(cost, bound)
            for exposure, t in arr:
                count += 1
                self.assertEqual(cost, bound)
                self.assertGreaterEqual(exposure, 8)
                self.assertEqual(t[::7], order)
                due = W[13][2]
                fee = 0
                for pos in range(0, len(t), 7):
                    j, r, a, c, s, dest, q = t[pos : pos + 7]
                    self.assertEqual((r ^ c) ^ (dest if s & 1 else 0), due)
                    self.assertEqual((a ^ c) ^ (dest if s & 2 else 0), W[j][2])
                    due = dest
                    fee += q + r.bit_count() + a.bit_count() + c.bit_count()
                self.assertFalse(due)
                self.assertEqual(fee, bound)
        self.assertEqual(count, 326)

    def test_days(self):
        d = read("rightsets_inspect", 61)
        g = read("rightsets_dates", 61)
        self.assertEqual(d["starts"], g["starts"])
        self.assertEqual(sum(t["tests"] for t in g["bounds"]), 3403)
        self.assertEqual(Counter(t["gap"][0] for t in g["bounds"]), {1: 4})
        W = [V for r, V in stock() if r == 7][26]
        self.assertEqual([guard(W, T) for T in d["new"]], [16, 28])
        self.assertEqual(len(d["four"]), 5)
        for Q in d["four"]:
            self.assertTrue(all(any(h <= p < h + 8 for p in Q) for h in d["starts"]))
        for Q, h in (([14, 15, 24, 32, 40], 16), ([14, 22, 27, 36, 37], 28)):
            self.assertEqual(
                [k for k in d["starts"] if not any(k <= p < k + 8 for p in Q)], [h]
            )
