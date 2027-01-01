"""Audit the local charts, actual shortcut words and delayed instructions."""

import unittest
from fractions import Fraction as Q

from composition.sixtyone import movement_zero as a


class EarlyZero(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.archive = a.old.read("movement_zero", 61)

    def test_all_charts(self):
        f = a.L
        for lo, hi, u, num, bits, rank in self.archive["partial"]["cover"]:
            l, h = Q(lo), Q(hi)
            self.assertTrue(l < f < h)
            f = h
            n = len(u)
            self.assertTrue(n <= 16 and u[0] == "0")
            x, t, left, right = a.library()[u]
            self.assertTrue(left <= l < h <= right)
            for g in (l, h):
                for digit in u:
                    g = (3 * g if digit == "1" else g - 1) / 2
                self.assertTrue(a.L <= g <= a.H)
            offers = [
                (len(v), y - x, c)
                for v, (y, c, s, r) in a.library().items()
                if v[0] == "0" and len(v) <= n and u != v and max(s, l) < min(r, h)
            ]
            self.assertEqual(num, len(offers))
            self.assertTrue(all(y * (1 << bits) % (1 << m) == 0 for m, y, c in offers))
            self.assertTrue(
                all(a.old.code(z, n).count("1") == t == u.count("1") - 6 for z in rank)
            )
            for V in range(1, 1 << bits, 8):
                self.assertTrue(
                    any(
                        all(
                            a.old.weights(m)[(z + V * y) % (1 << m)] < c
                            for m, y, c in offers
                        )
                        for z in rank
                    )
                )
        self.assertGreater(f, a.H)

    def test_positive_starts(self):
        w, period, roots = a.old.read("movement_entry", 58)["entrance"]["progressions"][
            -1
        ]
        for start in self.archive["partial"]["starts"]:
            sample = start["sample"]
            k, n, X = sample["K"], sample["N"], sample["X"]
            self.assertEqual((k - roots[0][0]) % period, 0)
            Y = ((X + 5) * pow(3, k, 1 << n) - 1) % (1 << n)
            prefix = w + start["first"]
            x, y = a.old.code(X, n), a.old.code(Y, n)
            self.assertTrue(x.startswith(prefix))
            j = len(prefix)
            for u, c, _ in sample["trail"]:
                self.assertEqual((x[j : j + len(u)], y[j : j + len(u)]), (u, c))
                self.assertEqual(u.count("1") - c.count("1"), 6)
                j += len(u)
            self.assertEqual(j, n)
            self.assertEqual(len(sample["trail"]), 24)

    def test_disclosure(self):
        rows = self.archive["third"][1]["advice"]
        self.assertEqual(
            next((len(x), len(y), z) for j, x, y, z in rows if j == 7),
            (3, 7, [[3, 4], [3, 5]]),
        )
        self.assertEqual(
            self.archive["calendar"][4][2],
            [[[1, 2, 3, 5], [[[1, 2, 3, 5, 6, 7]], [[1, 2, 3, 5, 7, 8]]]]],
        )
        self.assertEqual(
            [n for _, n, _ in self.archive["calendar"][:6]], [1, 1, 36, 0, 1, 0]
        )
        self.assertTrue(
            all(
                (len({i % 2 for i in g}) == 2) == (n == 120)
                for g, n in self.archive["signed"]
            )
        )
        self.assertEqual(
            [x[0][1] - x[-1][1] for _, x in self.archive["router"]], [140, 140]
        )
