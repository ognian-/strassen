"""Independent determinant and finite spectral checks of the twist panel."""

import unittest
from itertools import product

from sympy import ZZ, Matrix, Poly, Symbol, cyclotomic_poly, resultant
from sympy.matrices.normalforms import smith_normal_form

from composition.lvii_pilot.gln import twists as t


class Twists(unittest.TestCase):
    def test_smith(self):
        for ex in [[(0, 0), (1, 2), (3, 6)], [(0, 0), (1, 1), (2, 3)]]:
            # Restrict scalars to Z over the degree-six cyclotomic ring.
            A = t.coefficients(7, ex)
            M = []
            for row in A:
                for i in range(6):
                    M.append(
                        [x for w in row for x in t.divrem(t.shift(w, i), [1] * 7)[1]]
                    )
            smith = smith_normal_form(Matrix(M), domain=ZZ)
            v = t.smith7(A)
            self.assertEqual(
                [abs(int(x)) for x in smith.diagonal()],
                [1] * (54 - sum(v)) + [7] * sum(v),
            )

    def test_norm(self):
        z = Symbol("z")
        for h, tri in [
            (28, [(0, 0), (1, 9), (2, 19)]),
            (20, [(0, 0), (1, 9), (2, 11)]),
            (7, [(0, 0), (1, 2), (3, 6)]),
        ]:
            f = t.fast_det(h, tri)
            g = sum(a * z**i for i, a in enumerate(f))
            H = cyclotomic_poly(h, z)
            self.assertEqual(
                t.cyclo(h), list(map(int, reversed(Poly(H, z).all_coeffs())))
            )
            self.assertEqual(abs(int(resultant(H, g, z))), t.norm(f, h))

    def test_exponents(self):
        for h, tri in [(7, [(0, 0), (1, 1), (2, 3)]), (28, [(0, 0), (1, 9), (2, 19)])]:
            codes = set()
            for a, b, c in product(range(h), repeat=3):
                w = (a, b, c, b + c - a)
                key = tuple(
                    tuple(sorted((i + j) % h for i, j in zip(w, r)))
                    for r in t.moment_labels(tri)
                )
                self.assertNotIn(key, codes)
                codes.add(key)
            self.assertEqual(len(codes), h**3)

    def test_polar(self):
        for h in range(2, 10):
            for tri in [
                [(1, 2), (0, 3), (4, 1)],
                [(0, 0), (1, 2), (3, 6)],
                [(7, 6), (4, 8), (3, 7)],
            ]:
                A = t.coefficients(h, tri)
                self.assertEqual(t.fast_det(h, tri), t.scale(t.det_ring(A), -1))

    def test_phase_count(self):
        # Exhaust the remaining h=20 phase patterns after the first row and
        # first s-coordinate are normalized. Count the projections directly.
        keep = set()
        for j, k, l in product(range(20), repeat=3):
            if all(
                len({x % m for x in u}) == 3
                for m in (4, 5)
                for u in [(0, 1, k), (0, j, l)]
            ):
                keep.add(((0, 0), (1, j), (k, l)))
        self.assertEqual({tuple(tu) for tu in t.triples(20)}, keep)
        self.assertEqual(len(keep), 432)


if __name__ == "__main__":
    unittest.main()
