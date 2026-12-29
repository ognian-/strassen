"""Check both orientations at full support, including the operator on 16 spin states."""

from fractions import Fraction
from itertools import product
from math import factorial, prod
from unittest import TestCase

import numpy as np

from composition.lvii_pilot.gln import clifford as c
from composition.lvii_pilot.gln import quarters as q


class QuartersTest(TestCase):
    def test_counts(self):
        for r in ((2,), (1, 1), (3, 1), (2, 2), (4,)):
            h = sum(r)
            wanted = factorial(h) * 4**h // (2 * prod(factorial(i) for i in r))
            self.assertEqual(q.trace_polynomial(h, r), [wanted, wanted])

    def test_improper(self):
        for k in (1, 3):
            for a in range(4**k):
                b, _ = q.turn(k, a)
                self.assertEqual((b ^ a).bit_count() % 2, 1)

    def test_h2(self):
        n = 4
        m = 2**n
        z = list(map(Fraction, (2, 3, 5, 7)))
        A = np.zeros((m, m), dtype=object)
        B = np.zeros_like(A)
        for a, (b, t) in enumerate(q.cover(2)):
            val = t * prod(z[i] for i in range(n) if b & (1 << i))
            A[b, a] = val
            B[a, b] = 1 / val
        assert np.array_equal(A @ B, np.eye(m, dtype=object))
        F = [A @ M for M in c.operations(n, B)]
        R = [np.zeros_like(A) for _ in F]
        for (j, a, b, v), sign in q.predicted(2).items():
            R[j][a, b] += sign * prod(x**k for x, k in zip(z, v, strict=True))
        for j in range(len(F)):
            self.assertTrue(np.array_equal(sum(F[j::-2]), R[j]))

    def test_signed_sum(self):
        for a, b in product(range(4), repeat=2):
            u, v, e = q.local(2, a + 4 * b, (0, 1))
            j, k, _ = q.local(2, u, (0, 1))
            self.assertEqual((j, v * k), (a + 4 * b, 1))
            self.assertEqual(sum(map(abs, e)), 2)
            self.assertEqual((e[1] + e[3]) % 2, (a + 4 * b).bit_count() % 2)
