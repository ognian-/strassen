"""Independent determinant and finite-field checks for the auxiliary orbits."""

import unittest
from itertools import combinations, product

from sympy import Matrix, eye, zeros

from composition.lvii_pilot.gln import conormal as c
from composition.lvii_pilot.gln import descent as d
from test_composition57_gln_descent import F


def wedge(A):
    B = list(combinations(range(8), 2))

    def entry(i, j):
        a, b = B[i]
        p, q = B[j]
        return A[a, p] * A[b, q] - A[a, q] * A[b, p]

    return Matrix(28, 28, entry)


class ConormalTests(unittest.TestCase):
    def test_pure(self):
        for i in d.LABELS:
            a = wedge(F(d.image(d.ONE, 1, i)))
            self.assertEqual(a.T * a, eye(28))
            self.assertEqual(
                (eye(28) - 17 * a).det(), (1 - 17**2) ** 6 * (1 + 17**2) ** 8
            )
            self.assertEqual((eye(28) - a).det(), 0)
        self.assertEqual(c.run()["calibration"], [-64, "64/125"])

    def test_cyclic(self):
        # Direct 56x56 determinant on the two summands.
        data = c.arithmetic((0, 0, 1), 2)
        for k, r in zip(d.LABELS, data["by_class"], strict=True):
            Y = F(d.C(k)) * F(d.W)
            U = wedge(Y)
            V = wedge(F(d.TAU) * Y)
            A = zeros(56)
            A[:28, 28:] = U
            A[28:, :28] = V
            self.assertEqual(A.T * A, eye(56))
            self.assertEqual((eye(56) - 17 * A).det(), r)
        self.assertEqual(sum(data["characters"]), (1 - 17**2) ** 28)

    def test_kernel(self):
        # Independent Fourier projection using projectors on the two-point restrictions.
        A = Matrix([[(-1) ** ((u & v).bit_count()) for u in c.FIXED] for v in d.LABELS])
        self.assertEqual(A * A.T, 4 * eye(4))
        for g in d.G:
            t = c.arithmetic(g, 2)
            self.assertEqual(A.inv() * Matrix(t["by_class"]), Matrix(t["characters"]))

    def test_points(self):
        # Direct enumeration with D^2=3. Include the conjugate roots above
        # rational base points, ignore the nodes.
        def m(a, b):
            return (
                (a[0] * b[0] + 3 * a[1] * b[1]) % 17,
                (a[1] * b[0] + a[0] * b[1]) % 17,
            )

        def s(t):
            a = m(t, t)
            return m(
                m(t, ((a[0] - 3) % 17, a[1])), m((t[0] - 2, t[1]), (t[0] - 3, t[1]))
            )

        rational = total = 0
        for t in product(range(17), repeat=2):
            h = s(t)
            if h == (0, 0):
                continue
            for z in product(range(17), repeat=2):
                if m(m(z, z), z) == h:
                    total += 1
                    rational += t[1] == z[1] == 0
        rec = c.punctures()
        self.assertEqual(rational, len(rec["rational"]))
        self.assertEqual(total, rational + 2 * rec["quadratic_closed_count"])
        self.assertEqual(s((0, 7)), (2, 0))
        data = rec["quadratic"]
        self.assertTrue(data["[64, 0, 0, 0]"]["count"] > 0)
