"""Actual irreversible suffixes, pilot endpoint and diagonal kernels."""

import unittest
from fractions import Fraction as Q
from itertools import combinations, product
from math import gcd

from composition.fiftynine.addressjets import old


class Renewal(unittest.TestCase):
    def test_pilot(self):
        intervals, counts = old(66, "renewal")["green"]
        self.assertEqual(counts, [108] * 16)
        for (_, _, a, b), (_, _, c, d) in combinations(intervals, 2):
            self.assertTrue(Q(b) < Q(c) or Q(d) < Q(a))

        def two(g, r, c):
            return g * (13 + r), g * c * (1 - r)

        self.assertEqual(two(Q(1, 2), Q(1, 3), 1), two(Q(32, 63), Q(1, 8), Q(3, 4)))

    def test_subgroups(self):
        for a, table in zip([14, 16], old(66, "renewal")["rings"], strict=True):
            for p, d, i, k, V in table:
                t = [1, -a, a + 1, 3 * (a + 1), 5 * (a + 1)][i]
                n = p**d
                self.assertEqual(k, gcd(t, n))
                self.assertEqual(
                    V, [[j, (-a * j) % n] for j in range(n) if t * j % n == 0][:2]
                )
                if (p, d, i) in [(3, 2, 3), (5, 2, 4)]:
                    self.assertEqual(k, n if a == 14 else p)

    def test_distances(self):
        prices = {3: (2, 4), 11: (1, 3), 19: (1, 2), 131: (1, 2)}

        def bit(k, i):
            return (k >> i) & 1

        for n, y, X, c, arms, erased, both in old(66, "renewal")["proof"]:
            self.assertEqual((c, len(erased)), prices.get(y, (0, 1)))
            self.assertEqual(len(both), 1 + len(erased))
            for _, keys, orig, extra in arms:
                self.assertEqual((len(orig), len(extra)), (c, c + bool(c)))
                for maskset, h, e in [
                    (keys, orig, 0),
                    (keys, extra, 1),
                    ([0], erased, 0),
                    ([0], both, 1),
                ]:
                    self.assertEqual(len(h), len({name for _, name in h}))
                    for (i, u), (j, v) in combinations(X, 2):
                        if any(
                            (bit(k, i) ^ bit(k, 7)) == (bit(t, j) ^ bit(t, 7))
                            for k, t in product(maskset, repeat=2)
                        ):
                            self.assertGreater(
                                sum(bit(k, i) ^ bit(k, j) for k, _ in h), u + v + e
                            )
