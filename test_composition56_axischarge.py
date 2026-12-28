"""Literal character sums and alternate square actions."""

import unittest
from itertools import combinations

from composition.fiftysix import axischarge as A
from composition.fortyseven.common import past


class TestAxisCharge(unittest.TestCase):
    def test_literals(self):
        for m, j in ((64, 0), (64, 1), (32, 6), (8, 2)):
            name = "labels" if m == 32 else "01022313324"
            k = 1 if m == 32 else 7
            h = A.signvec(A.transfers()[name][k], j, m)
            x = A.cost(tuple(h))
            self.assertEqual(x[0], A.support(h))
            for result in x[2:4]:
                if result:
                    F, S = A.directed(A.lift(m, result[3]))
                    self.assertGreater(F, 2 * m * m.bit_length())
                    self.assertEqual(result[1], A.changed(h, A.lift(m, result[3])))
                    self.assertLessEqual(result[2], S)

    def test_common(self):
        words = A.transfers()["labels"]
        for j in (24, 29):
            L = [A.signvec(words[k], j, 64) for k in (1, 3, 4, 5)]
            pairs = [
                (x, y)
                for x, y in combinations(range(64), 2)
                if (x ^ y).bit_count() == 1
            ]
            for h in L:
                t = A.support(h)
                pairs = [p for p in pairs if A.changed(h, A.lift(64, p)) < t]
            self.assertEqual(pairs, [(18, 26), (48, 56)] if j == 29 else [])
            for x, y in pairs:
                self.assertTrue(any(h[x] == h[y] for h in L))

    def test_prices(self):
        z = past(56, "axischarge")
        self.assertEqual(z[2][2][0][-2:], [36, 26])
        self.assertEqual(
            [sum(bool(r[6]) and r[2] for r in rows) for _, _, rows in z],
            [41, 0, 36, 0, 67, 11],
        )
        for name, m, L in z:
            if m != 8:
                continue
            for row in L:
                if row[2] or not row[7]:
                    continue
                F, S, a = row[7]
                h = A.signvec(A.transfers()[name][row[0]], row[1], m)
                self.assertEqual(A.directed(a), [F, S])
                self.assertEqual(A.changed(h, a), 1)
