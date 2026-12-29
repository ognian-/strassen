"""Check the toral covariants independently by signed monomials and conjugation."""

import unittest
from fractions import Fraction
from itertools import combinations, product
from math import prod

import numpy as np

from composition.lvii_pilot.gln import clifford as c


class CliffordTest(unittest.TestCase):
    def test_create(self):
        for n in range(2, 5):
            p = [c.creation(n, j) for j in range(n)]
            I = np.eye(1 << n, dtype=object)
            for i, j in product(range(n), repeat=2):
                self.assertFalse((p[i] @ p[j] + p[j] @ p[i]).any())
                self.assertTrue(
                    np.array_equal(p[i].T @ p[j] + p[j] @ p[i].T, I * int(i == j))
                )

    def test_eigenvalues(self):
        for n in range(3, 6):
            z = [Fraction(x) for x in (2, -3, 5, 7, 11)[:n]]
            D = [
                prod(q for i, q in enumerate(z) if a & (1 << i)) for a in range(1 << n)
            ]
            lhs = c.operations(
                n, np.diag(np.array([Fraction(1, v) for v in D], dtype=object))
            )
            for j, M in enumerate(lhs):
                self.assertFalse((M - np.diag(np.diag(M))).any())
                for a, d in enumerate(D):
                    v = [q if a & (1 << i) else 1 / q for i, q in enumerate(z)]
                    self.assertEqual(
                        M[a, a] * d, sum(prod(w) for w in combinations(v, j))
                    )

    def test_weight_complement(self):
        # A non-diagonal block with two differences needs the factor 1-t^2.
        a = {(j, v): k for j, v, k in c.entries(4, 1, 2)}
        self.assertEqual(a[2, (1, 2)], -1)
        self.assertEqual(a[4, (13, 14)], -1)
        self.assertFalse(list(c.entries(4, 1, 0)))

    def test_off_torus(self):
        t = c.off_torus()
        self.assertEqual(t[0][0], (8, 8))
        self.assertTrue(any(x != y for pairs in t for x, y in pairs))

    def test_independent_spin(self):
        # Direct Fock contraction gives the coefficient of t at every even unit.
        m = 4
        p = [c.creation(m, i) for i in range(m)]
        for a, b in product(range(1 << m), repeat=2):
            if (a ^ b).bit_count() % 2:
                continue
            unit = np.zeros_like(p[0])
            unit[a, b] = 1
            single = sum(x @ unit @ x.T + x.T @ unit @ x for x in p)
            self.assertTrue(np.array_equal(single, c.operations(m, unit)[1]))
