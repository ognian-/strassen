"""Check the Lie triples, mirrored breaks and first-order module obstructions independently."""

import unittest
from itertools import product

from sympy import Matrix, diag, zeros

from composition.lvii_pilot.gln import lifting as l


class LiftingTests(unittest.TestCase):
    def test_triples(self):
        for m in range(1, 10):
            n = m // 2
            D = diag(*(17 ** (2 * (m - 1 - i)) for i in range(m)))
            J = zeros(m)
            for i in range(m):
                J[i, m - 1 - i] = (-1) ** i
            for mask in range(2**n):
                a, b, h = l.operators(m, mask)
                E, F, H = zeros(m), zeros(m), diag(*h)
                for i in range(m - 1):
                    E[i, i + 1] = a[i]
                    F[i + 1, i] = b[i]
                for X in (E, F, H):
                    self.assertEqual(J * X + X.T * J, zeros(m))
                self.assertEqual(E * F - F * E, H)
                self.assertEqual(H * F - F * H, -2 * F)
                self.assertEqual(H * E - E * H, 2 * E)
                self.assertEqual(D * E, 289 * E * D)
                self.assertEqual(J.T, (-1) ** (m - 1) * J)
                self.assertEqual(m - E.rank(), len(l.strings(m, mask)))

    def test_gaps(self):
        for m in range(2, 15):
            h = m // 2
            variables = Matrix.eye(h)
            A = variables.col_join(zeros(1, h) if m % 2 else zeros(0, h)).col_join(
                -variables[::-1, :]
            )
            B = A[:h, :] - A[1 : h + 1, :]
            self.assertEqual(B.det(), 1 if m % 2 else 2)
            for u in range(2**h):
                edges = [i for i in range(m - 1) if not (u >> min(i, m - 2 - i)) & 1]
                C = [A[i, :] - A[i + 1, :] for i in edges]
                rank = Matrix.vstack(*C).rank() if C else 0
                self.assertEqual(h - rank, u.bit_count())

    def test_layers(self):
        for m in range(2, 11):
            a = l.smaller(m)
            self.assertEqual(sum(a["dimensions"]), 2 ** (2 * (m // 2)))
            self.assertEqual(a["dimensions"][1], 2 * (m // 2))
            self.assertEqual(len(a["axes"]), m // 2)
            if m >= 4:
                p, q = [tuple(sorted(l.strings(m, i), reverse=True)) for i in (1, 2)]
                self.assertTrue(l.dominant(p, q) or l.dominant(q, p))

    def test_node(self):
        # y vanishes on the x-branch, x on the y-branch.
        # Constant compatibility identifies the two entries of a correction.
        for p in (2, 3, 5, 7):
            a = l.glue([(1, 1)], 2, p)
            self.assertEqual(a["socle"], 1)
            self.assertEqual(a["hidden"], 1)
            self.assertFalse(any((1 + v) % p == v == 0 for v in range(p)))
            self.assertTrue(
                any((1 + v) % p == w == 0 for v, w in product(range(p), repeat=2))
            )
            # Q=M/(x+y)M has basis (1,1), (x,0).
            X = Matrix([[0, 0], [1, 0]])
            for A, B in product([X, -X], repeat=2):
                self.assertEqual(A * B, zeros(2))


if __name__ == "__main__":
    unittest.main()
