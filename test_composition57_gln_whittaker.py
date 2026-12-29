"""Independent finite-field, moment and lattice checks for the three marked legs."""

import unittest
from itertools import pairwise, product
from math import lcm

from sympy import GF, Matrix, Poly, symbols
from sympy.matrices.normalforms import hermite_normal_form

from composition.lvii_pilot.gln import whittaker as w


class WhittakerTests(unittest.TestCase):
    def test_closed_point(self):
        z = symbols("z")
        field = GF(17)

        def poly(t):
            return Poly(t, z, domain=field)

        f = poly(z**3 - z - 2)
        self.assertTrue(f.is_irreducible)
        t, y = 6 * z**2, 3 * z + 10 * z**2
        self.assertTrue(
            poly(y**4 - 3 * t**2 * (t**2 - 3) * (t**2 - 7 * t + 3)).rem(f).is_zero
        )
        for u in (t, t**2 - 3):
            # quadratic character via the norm over F_17
            self.assertEqual(pow(int(f.resultant(poly(u))), 8, 17), 16)
        # Orders of the differential at all ramification types.
        for exponent, index in [(2, 2), (-6, 2), (1, 4), (0, 1)]:
            v = index - 1 - 2 * index * (exponent == -6) - exponent * index // 4
            self.assertEqual(v, 2 * (index == 4))
        self.assertEqual(-3 * pow(6, -1, 17) % 17, 8)
        rho = (3, 2, 1, 0)
        self.assertEqual(sum(rho) % 2, 0)
        self.assertEqual(
            [x - y for x, y in pairwise(rho)] + [rho[-2] + rho[-1]], [1] * 4
        )

    def test_whole_order(self):
        # Keep the diagram offsets throughout and use the actual adjoint rows on columns 0 and 2.
        row = w.panel()
        A = [(k, i) for k, i in product(range(3), range(8))]
        M = []
        for a, b in product(range(3), repeat=2):
            M.append(
                [
                    (1 if a == 0 else (4 if a == k else 8))
                    * (1, 28 if i < 2 else -4, 8 if i >= 4 else 0)[b]
                    for k, i in A
                ]
            )
        p = [4 * (128 * k + row[i]) for k, i in A]
        N = Matrix(M)
        D = Matrix.diag(*p)
        W = N
        for j, rank in enumerate((9, 18, 21, 24)):
            if j:
                W = W.col_join(N * D**j)
            self.assertEqual(W.rank(), rank)
        # HNF basis is closed under one more application. Inverse clears all
        # point indicators, and exhibits the worst required denominator.
        B = hermite_normal_form(W.T)
        inv = B.inv()
        self.assertTrue(all(v.is_Integer for v in inv * D * B))
        self.assertEqual(lcm(*(int(v.q) for v in inv)), w.orders(row)["multiplier"])
        for k, b in product(range(3), repeat=2):
            self.assertEqual(len({p[8 * k + 2 * b], p[8 * k + 2 * b + 1]}), 2)
        for k in range(3):
            self.assertEqual(len(set(p[8 * k + 4 : 8 * k + 8])), 4)
        self.assertEqual(len(set(p)), 18)
        self.assertEqual(len({u + 128 * (i % 8 < 2) for i, u in enumerate(p)}), 24)
        self.assertLess(len({u + 64 * (i % 8 < 2) for i, u in enumerate(p)}), 24)


if __name__ == "__main__":
    unittest.main()
