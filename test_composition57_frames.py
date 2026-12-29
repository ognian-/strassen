"""Integral closure, one-exchange updates and compatible cover controls."""

import unittest
from itertools import combinations, product
from math import gcd

from composition.fiftyseven._descent import change, measure
from composition.fiftyseven._recoverframe import install
from composition.fiftyseven.replayframes import covering


class Receiver(unittest.TestCase):
    def test_loss(self):
        for g in [(6, 0, 35), (6, 2, 35), (4, 7, 9)]:
            W = [(1, 2, 5), (2, 5, 7), (4, 3, 7), (3, 2, 5), (5, 5, 5)]
            best = next(
                k
                for k in range(len(W))
                if any(
                    all(gcd(r, *(a[i] for a in R)) == 1 for i, r in enumerate(g))
                    for R in combinations(W, k)
                )
            )
            chosen, _ = install(g, W)
            self.assertEqual(len(chosen), best)
            self.assertTrue(
                all(gcd(r, *(W[j][i] for j in chosen)) == 1 for i, r in enumerate(g))
            )

    def test_cover(self):
        # Both masks of size one pass parity. Only the second survives
        # an additional congruence and the full coefficient test.
        W = [(3, 5), (1, 1)]
        self.assertEqual(covering([6, 5], W, [2]), [1, 2, 1])
        self.assertEqual(covering([6, 5], W, [2, 3]), [1, 1, 1])

    def test_preservation(self):
        # One-dimensional examples include zero and negative projection.
        for a, b in [(0, 1), (3, -5), (-2, 3)]:
            for j in (0, 1):
                g = [b, -a]
                for x, y in product(range(-2, 3), repeat=2):
                    if abs(g[j]) == 1 or gcd(g[j], (x, y)[j]) != 1:
                        continue
                    C = [[x, y], [3, 4], [-1, 1]]
                    H = [a, b]
                    target = [H[j], 3 * a + 4 * b, b - a]
                    H[j] = x * a + y * b
                    if gcd(*H) != 1:
                        continue
                    f = change(g, C, 0, j)
                    self.assertEqual(gcd(*f), 1)
                    self.assertEqual(sum(u * v for u, v in zip(f, H, strict=True)), 0)
                    self.assertEqual([u * H[0] + v * H[1] for u, v in C], target)
                    peak, total = measure(f, C[1:])
                    at = [
                        [
                            (max(abs(p), abs(q)), abs(p) + abs(q))
                            for p, q in [
                                (u + t * f[0], v + t * f[1]) for t in range(-30, 31)
                            ]
                        ]
                        for u, v in C[1:]
                    ]
                    self.assertEqual(peak, max(min(x[0] for x in h) for h in at))
                    self.assertEqual(total, sum(min(x[1] for x in h) for h in at))
