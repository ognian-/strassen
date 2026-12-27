"""Small independent cover and laminar response checks."""

import unittest
from itertools import combinations, product

from composition.fiftyfive import treebatch as B


class Batch(unittest.TestCase):
    def test_lower(self):
        for h in range(1, 8):
            # Maximize the number of response cells at each integer budget.
            old = [1] * (2 * h + 2)
            for k in range(1, 2 * h + 2):
                new = [
                    max((q + 1) * old[a - q] for q in range(a + 1))
                    for a in range(2 * h + 2)
                ]
                if new[-1] >= 1 << h:
                    self.assertEqual(B.required(h), k)
                    break
                old = new

    def test_product(self):
        for suffix in 6650, 7164:
            H, P, _E = B.product(1, suffix)
            for S in combinations(P, 2):
                self.assertTrue(all(x & ~H == 0 for x in S))
            cost = []
            for j in range(H.bit_length()):
                rivals = [i for i in range(H.bit_length()) if i != j]
                D = [[((x >> i) ^ (x >> j)) & 1 for x in P] for i in rivals]
                cost.append(
                    min(
                        sum(z)
                        for z in product(range(3), repeat=len(P))
                        if all(sum(a * b for a, b in zip(z, row)) >= 2 for row in D)
                    )
                )
            self.assertEqual(max(cost), 8)
