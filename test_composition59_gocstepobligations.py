"""Verify winners, minimal request sizes and equality across calendars."""

import unittest
from itertools import permutations

from composition.fiftyseven.choicesbase import past


class CommonOrders(unittest.TestCase):
    def test_orders(self):
        for ids, G, sizes, total, W in past(59, "gocstepobligations"):
            n = len(sizes)
            literal = {
                tuple(max(obj, key=lambda x: tuple(x >> a & 1 for a in p)) for obj in G)
                for p in permutations(range(n))
            }
            self.assertEqual(literal, {tuple(q) for k, q, w, B in W if k == 1})
            self.assertEqual(len({tuple(z[1]) for z in W}), sizes[-1])
            for k, q, word, barriers in W:
                self.assertEqual(max(z.bit_count() for z in word), k)
                self.assertEqual(
                    q,
                    [
                        max(obj, key=lambda x: tuple(bool(x & z) for z in word))
                        for obj in G
                    ],
                )
                self.assertEqual(len(barriers), k - 1)
                for j, edges in enumerate(barriers, 1):
                    self.assertTrue(edges)
                    self.assertTrue(
                        all(
                            any(
                                x == v and y in M and x != y
                                for v, M in zip(q, G, strict=True)
                            )
                            for x, y in edges
                        )
                    )
                    for z in range(1, 1 << n):
                        if z.bit_count() > j:
                            continue
                        if any(z & x and not z & y for x, y in edges):
                            self.assertTrue(any(z & y and not z & x for x, y in edges))
