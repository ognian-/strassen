"""Independent spectral, cut and coefficient checks."""

from fractions import Fraction as F
from itertools import combinations, product
from unittest import TestCase

import mpmath as mp
import numpy as np

from composition.fiftyfour._haar import gain, indicator, maps, tariff
from composition.fiftyfour.tracemeans import critical, first
from composition.fortyseven.common import past


class Means(TestCase):
    def test_direct_series(self):
        x = np.arange(1, 100001) * np.pi
        for s, t in ((0.5, 0.5), (0.1, 0.3), (0.125, 0.25), (0.25, 1.0)):
            u = 2 * np.sinc(x * s / np.pi) * np.sinc(x * t / np.pi)
            for a, val in (
                (0, 1 / t),
                (0.5, critical(mp.mpf(s), mp.mpf(t), 320)),
                (1, first(mp.mpf(s), mp.mpf(t))),
            ):
                estimate = 1 + np.sum(u / (1 + x * x) ** a)
                self.assertAlmostEqual(
                    float(val), float(estimate), delta=1e-4 if a == 0 else 1.6e-7
                )
        items = past(54, "tracemeans")["rows"]
        self.assertLess(float(items[-1]["half_squared"]), 0.005)
        self.assertGreater(float(items[-1]["square_squared"]), 0.49)
        self.assertAlmostEqual(
            float(items[-1]["strong_scaled"]), np.tanh(1.0) / 3, places=9
        )

    def test_collision_gaps(self):
        with mp.workdps(55):
            for m in (5, 10, 20, 30):
                s = mp.mpf(2) ** (-m)
                g = first(s, s) + first(0, 0) - 2 * first(0, s)
                self.assertLess(abs(g / s - mp.mpf(1) / 3), s)


class Price(TestCase):
    def test_exhaustive_one_erasure(self):
        # Try all physical multiplicities through two. For each
        # guarantee ask whether any class of the required size survives.
        for m in (1, 2, 3):
            paths = [indicator(m, x) for x in range(1 << m)]
            table = {}
            for marks in product(range(3), repeat=1 << m):
                total = sum(marks)
                hits = [[marks[i] for i in p if marks[i]] for p in paths]
                counts = sorted((len(h) - int(1 in h) for h in hits), reverse=True)
                for b in range(m + 1):
                    for t in range(1, 1 + counts[(1 << (m - b)) - 1]):
                        table[b, t] = min(table.get((b, t), 100), total)
            for b in range(m + 1):
                for t in range(1, m + 2):
                    self.assertEqual(table[b, t], tariff(m, b, t, 1)[0])

    def test_average_is_insufficient(self):
        from numpy.linalg import eigvalsh

        n = 16
        Gram = np.array(
            [
                [5 if i == j else 4 - (i ^ j).bit_length() for i in range(n)]
                for j in range(n)
            ]
        )
        # A missing leaf can concentrate some of the recovery.
        X = [0, 1, 2, 3, 4, 5, 8, 9]
        W = Gram[np.ix_(X, X)]
        self.assertAlmostEqual(eigvalsh(W)[-3:].sum() / 8, 3.5)
        U = np.array([[int(k >> 2 == x >> 2) for x in X] for k in (0, 4, 8)])
        Q = U.T @ np.linalg.inv(U @ U.T) @ U
        self.assertGreater(np.ptp(np.diag(Q @ W @ Q)), 0.4)
        self.assertAlmostEqual(np.diag(Q @ W @ Q).mean(), 3.5)

    def test_common_and_scattered(self):
        for m in range(1, 5):
            for b in range(m + 1):
                for rank in range(1, (1 << (m - b)) + 1):
                    h = rank.bit_length() - 1
                    size = 1 << h
                    depth = b + h
                    goal = gain(m, b, rank)
                    for p in combinations(range(1 << depth), size):
                        if len(p) > 4 and b and p[-1] > (size + 2):
                            break
                        X, A, L, R, c = maps(m, b, rank, p)
                        self.assertEqual(c, goal.denominator)
                        self.assertEqual(len(X), 1 << (m - b))
                        T = L.T @ np.linalg.inv(L @ L.T) @ L
                        self.assertTrue(np.allclose(c * A @ T, R @ L))
                        self.assertEqual(
                            set((A * (R @ L)).sum(axis=1)), {int(goal * c)}
                        )
                        self.assertEqual(F(int((R @ L)[0] @ A[0]), c), goal)

    def test_erasure_layers(self):
        for m in range(1, 6):
            for b in range(m + 1):
                for t in range(1, m + 2):
                    for e in range(3):
                        w, layers = tariff(m, b, t, e)
                        copies = [sum(j < k for k in layers) for j in range(m + 1)]
                        self.assertGreater(sum(copies[t - 1 :]), e)
                        self.assertEqual(
                            w,
                            copies[0]
                            + sum(
                                c * (1 << max(0, k - b))
                                for k, c in enumerate(copies[1:])
                            ),
                        )
