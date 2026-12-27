"""Independent finite arcs, conductor relation and address obstructions."""

import unittest
from itertools import product

from composition.fiftyfive import thickpinch as t


class ThickConductor(unittest.TestCase):
    def test_normalized_counts(self):
        for p, N, r, e in product((3, 5), (2, 3, 4), (0, 1, 2, 4), (1, 2, 3, 5)):
            m = p**N
            actual = set()
            for u in range(m):
                a = (u * u - p ** (2 * r)) % m
                if a % p == 0:
                    actual.add((a, u * pow(a, e, m) % m))
            self.assertEqual(len(actual), t.count(p, N, r, t.horizon(N, r, e), e))

    def test_tied_digit(self):
        for p, r, e in product((3, 5), (1, 2, 3), (1, 2, 4)):
            N = 2 * r + 2
            M = 2 * r * (2 * e + 1) + 2
            self.assertTrue(t.first_change(e, N, M, r))
            # The series word -pi^(2r) is a zero. The same integer
            # digits give odd order M-1, independently of higher digits.
            for c in range(p):
                a = (p - 1) * p ** (2 * r) + c * p**N
                x = a ** (2 * e) * (a + p ** (2 * r))
                self.assertEqual((x // p ** (M - 1)) % p, 1)
                self.assertEqual(x % p ** (M - 1), 0)

    def test_first_one_way_threshold(self):
        for p in (3, 5, 7, 11):
            n = 2 * p
            M = n + 3

            def values(a, p=p, M=M):
                return pow(a, p - 1, p**M) * (a + p**4) % p**M

            self.assertEqual(len({values(p * p + j * p**3) for j in range(p)}), p)
            # Frobenius and the order-four displacement on the series side
            # annihilate the same variation through horizon M.
            self.assertGreaterEqual(3 * p, M)
            self.assertEqual(4 + 2 * (p - 2) + 3, M)
