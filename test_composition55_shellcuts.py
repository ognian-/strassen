import unittest
from itertools import product

import numpy as np

from composition.fiftyfive import shellcuts as s


class Shell(unittest.TestCase):
    def test_interior_and_seam(self):
        points = [(0, 0)]
        a = b = 0
        for n in range(1, 28, 2):
            for x, y, m in ((1, 0, n), (0, 1, n), (-1, 0, n + 1), (0, -1, n + 1)):
                for _ in range(m):
                    a += x
                    b += y
                    points.append((a, b))
        P = points[:625]
        code = s.table()
        N = 0
        for i, (x, y) in enumerate(P):
            F = [
                code[s.key(a, b)]
                for a, b in P[i + 1 :]
                if max(abs(x - a), abs(y - b)) == 4
            ]
            N += len(F)
            if not F:
                continue
            X = s.channel(F)
            if i < 9 or i % 11 == 0:
                R = np.zeros((len(F), 33), dtype=int)
                for j in range(len(F)):
                    m, q = s.isolate(F, j)
                    R[j] = [q * int(m >> t & 1) for t in range(33)]
                for t in range(33):
                    B = np.delete(R - R[:, [t]], t, axis=1)
                    self.assertLessEqual(np.count_nonzero(B, axis=1).max(), 17)
                    self.assertTrue(
                        np.array_equal(B @ np.delete(X, t, axis=0), np.eye(len(F)))
                    )
        self.assertEqual(N, 7728)

    def test_folds(self):
        T = s.table()
        self.assertEqual(len(T), 1921)
        for k, d in product((1, 5, 11, 16, 19, 20, 45, 87), (0, 4, 11, 17, 23, 24, 71)):
            for a, b in ((k, -k - d), (-k - d, k), (k + d, k), (-k, -k - d)):
                f = [
                    s.key(a + i, b + j)
                    for i in range(-4, 5)
                    for j in range(-4, 5)
                    if max(abs(i), abs(j)) == 4
                    and s.index(a + i, b + j) > s.index(a, b)
                ]
                s.audit(tuple(T[t] for t in f))

    def test_four_are_needed(self):
        for i, j in product(range(-9, 10), repeat=2):
            q = sum(t % 2 for t in (i, j, -i - j))
            self.assertIn(q, (0, 2))
        with self.assertRaises((AssertionError, ArithmeticError)):
            s.isolate([(1, 2), (1, 2)], 0)
