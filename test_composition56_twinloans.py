"""Exact schedule graph versus the debt and live readings."""

import unittest
from collections import Counter
from itertools import permutations

from composition.fiftysix.twinloans import schedules
from composition.fortyseven.common import past


class TestLoanPair(unittest.TestCase):
    def test_graph(self):
        names = set(permutations((0, 0, 1, 1)))
        self.assertEqual(set(schedules()), names)
        edges = set()
        for v in names:
            for i in range(3):
                if v[i] < v[i + 1]:
                    edges.add((v, v[:i] + (1, 0) + v[i + 2 :], 2 * i))
        self.assertEqual(len(edges), 6)
        for _, _, _, _, rows in past(56, "twinloans")["updates"]:
            self.assertEqual({(tuple(x), tuple(y), i) for x, y, i, _ in rows}, edges)
            self.assertEqual(
                Counter(tuple(a) for _, _, _, a in rows), {(1, 1, 1): 4, (1, 0, 1): 2}
            )

    def test_projection(self):
        R = past(56, "twinloans")["updates"]
        L = past(55, "motioncycles")["signed_exchanges"]
        self.assertEqual(
            [(k, h, q) for k, _, h, q, _ in R], [(k, h, q) for k, _, h, q in L]
        )
