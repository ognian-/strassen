import unittest
from collections import Counter

import numpy as np

from composition.fiftysix import twocharts as tc


def census(n, r):
    # All 3^8 words with zero first digit and no normalization.
    m = 9
    a = np.arange(0, 3**m, 3)
    v = a[:, None] // 3 ** np.arange(m) % 3
    x = v.copy()
    for _ in range(n - 2):
        x = np.array([np.convolve(i, j)[:m] % 3 for i, j in zip(x, v, strict=True)])
    w = v.copy()
    w[:, 2 * r] += 1
    expr = np.array(
        [
            (np.convolve(i, j)[:m] % 3) @ 3 ** np.arange(m)
            for i, j in zip(x, w, strict=True)
        ]
    )
    ys = np.array([(np.convolve(i, i)[:m] % 3) @ 3 ** np.arange(m) for i in v])
    z = np.array([pow(int(i), n - 1, 3**m) * (int(i) + 3 ** (2 * r)) % 3**m for i in a])

    def hist(y, f):
        c = Counter(f)
        return Counter(c[j] for j in y)

    for k in range(1, m + 1):
        yield hist(ys % 3**k, expr % 3**k) == hist((a * a) % 3**k, z % 3**k)


class Charts(unittest.TestCase):
    def test_literal(self):
        for n, r in [(3, 2), (7, 0)]:
            self.assertEqual(list(census(n, r)), [True] * 8 + [False])
            self.assertEqual(tc.exponent(3, n, r, 9), 1)

    def test_root_boundaries(self):
        self.assertEqual(tc.first(3, 9, 2), [2, 18, 2, "low tie"])
        self.assertIsNone(tc.first(3, 45, 2))
        self.assertIsNone(tc.first(3, 27, 2))
        self.assertEqual(tc.exponent(3, 45, 3, 101), 8)
        self.assertEqual(tc.exponent(3, 19, 3, 157), 4)

    def test_subleading_tie(self):
        self.assertEqual(tc.probe(3, 9, 2, -1, 2), [9, 9, 45])
        self.assertEqual(tc.probe(3, 9, 9, -1, 2), [9, 81, 9])
        self.assertEqual(tc.probe(7, 21, 2, -1, 1), [7, 147, 63])
