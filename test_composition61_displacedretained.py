import unittest
from fractions import Fraction as Q
from itertools import combinations

import numpy as np

from composition.sixtyone import displacedretained as d
from composition.sixtyone.calibrations import old


class Installed(unittest.TestCase):
    def test_intermediate(self):
        rows = old(61, "displacedretained")
        winners = [r for r in rows if r[-2]["full_gain_milli"] < 100000]
        self.assertEqual(len(winners), 1)
        m, j, p, s, seed, C, _ = winners[0]
        self.assertEqual((m, j, p, s), (5, 0, 2, 0))
        M = d.offer(m, j, p, s, seed)
        self.assertEqual(M[:13], d.b.pivots(m, j))
        A = d.b.fixed(m, M) / d.b.UNIT
        # Direct chamber matrices in original coordinates, with both signs.
        c = (1 + 5**0.5) / 2
        S = np.array([[-1, c], [0, 1]])
        T = np.array([[1, 0], [c, -1]])
        W = [np.eye(2)]
        a = np.eye(2)
        for k in range(10):
            for e in (-0.0011, 0.0011):
                W.append(a @ np.array([[c, -2 + e], [2 + e, -c]]) @ np.linalg.inv(a))
            a = a @ (S if k % 2 == 0 else T)
        W = np.asarray([d.b.response(tuple(u.ravel())) for u in W]).reshape(-1, 16)
        B = np.array([np.delete(A, k, axis=0) for k in combinations(range(17), 2)])
        self.assertEqual(len(B), C["patterns"])
        Y = W @ np.linalg.pinv(B)
        self.assertLess(np.linalg.norm(Y, ord=1, axis=2).max(), 98.14)
        self.assertLess(np.linalg.norm(Y @ B - W, axis=2).max(), 0.001)

    def test_duals(self):
        rows = old(61, "displacedretained")
        self.assertEqual(len(rows), 24)
        for m, j, p, s, seed, C, D in rows:
            U = d.b.fixed(m, d.offer(m, j, p, s, seed)) / d.b.UNIT
            for rate, mask, target, q, lower in D:
                u = d.b.fixed(m, [d.b.testing(m, Q(rate), s)[target]])[0] / d.b.UNIT
                x = np.asarray(q, dtype=float)
                cap = np.max(abs(np.delete(U, mask, axis=0) @ x))
                self.assertGreater(
                    (u @ x - 0.001 * np.linalg.norm(x)) / cap, lower / 1000 - 1e-8
                )
                self.assertEqual(lower < 100000, C["full_gain_milli"] < 100000)
