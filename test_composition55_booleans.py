"""Cross-check a relaxation by trying every branch size, and test total decoding."""

import unittest
from functools import cache
from itertools import product

from composition.fiftyfive.booleans import centres, decode, encode, envelope


class Arbitrary(unittest.TestCase):
    def test_sizes(self):
        for n in range(1, 5):
            _, k, cap, F = envelope(n)

            @cache
            def enough(i, j, c, l, n=n, k=k, cap=cap):
                if not c + l:
                    return True
                if i >= n or j >= n + k or not cap[i][j]:
                    return False
                if cap[i][j] >= c + l:
                    return True
                for a, b, y in product(range(c + 1), range(l + 1), range(2)):
                    if enough(i + 1 - y, j + y, a, b + y * (c - a)) and enough(
                        i + 1 - y, j + y, c - a, l - b + y * a
                    ):
                        return True
                return False

            self.assertFalse(enough(0, 0, 1 << n, 0))
            self.assertTrue(enough(0, 0, len(F[0][0]) - 1, 0))

    def test_nearest(self):
        V = centres(4, 11)
        self.assertTrue(
            all(sum((x ^ v).bit_count() <= 1 for v in V) == 1 for x in range(128))
        )
        self.assertEqual(len(V), 16)
        W = centres(12, 2787)
        for t in (0, 1, 7, 211, 2353, 4095):
            x = encode(t)
            for i in range(17):
                v = x ^ (1 << i)
                self.assertEqual(W[decode(v)], W[t])
                self.assertEqual(
                    min((v ^ encode(s)).bit_count() for s in (t, t ^ 1, t ^ 2)), 1
                )
