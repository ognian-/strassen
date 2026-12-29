import unittest

import numpy as np

from composition.fiftyseven import readbanks as s


class Multiplicity(unittest.TestCase):
    def check_all(self, pair, scale, limit):
        X, H = pair
        n, k = X.shape
        best = 0
        for t in range(n):
            B = np.delete(H - H[:, [t]], t, 1)
            best = max(best, np.count_nonzero(B, axis=1).max())
            self.assertTrue(np.array_equal(B @ np.delete(X, t, 0), scale * np.eye(k)))
        self.assertEqual(best, limit)

    def test_integers_and_ramified_size(self):
        for k in range(1, 21):
            self.check_all(s.integral(k), 1, 1 if k == 1 else 1 + (k + 1) // 2)
        for d in (2, 3, 4, 5, 6, 8, 11):
            X, H = s.higher(d)
            self.check_all((X, H), d, d)
            # After forgetting any one coordinate, the denominator d
            # is exact on the input side for this choice of readings.
            for j in range(2 * d):
                self.assertEqual(
                    round(abs(np.linalg.det(np.delete(H - H[:, [j]], j, 1)))), d
                )
            self.assertEqual(X[1, 1], -1)

    def test_more_spares_than_symbols(self):
        for c in range(1, 17):
            for k in range(1, 150):
                n, h, q, i, _ = s.receipt(k, c)
                self.assertEqual((n, h), (k, c))
                # Direct capacity inversion, separate from the formulas.
                self.assertEqual(
                    q, next(t for t in range(1, 100) if (2 * t - 1) * c >= k)
                )
                self.assertEqual(
                    i, next(t for t in range(1, 100) if max(1, 2 * t - 2) * c >= k)
                )
