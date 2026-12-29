"""Independent enumeration by row differences and reduction by invariant factors."""

import unittest
from itertools import permutations, product
from math import gcd

from sympy import ZZ, Matrix
from sympy.matrices.normalforms import smith_normal_form

from composition.lvii_pilot.gln import excursion as e
from composition.lvii_pilot.gln import triality as t


def smith(A):
    return [abs(int(x)) for x in smith_normal_form(Matrix(A), domain=ZZ).diagonal()]


class Triality(unittest.TestCase):
    def test_root_datum(self):
        roots = [(1, -1, 0, 0), (0, 1, -1, 0), (0, 0, 1, -1), (0, 0, 1, 1)]
        image = [roots.index(t.rotate(x)) for x in roots]
        self.assertEqual(image, [3, 1, 0, 2])
        for a, b, c, d in product(range(4), repeat=4):
            x = (2 * a, 2 * b, 2 * (a + b), 2 * (a - b))
            y = (2 * c, 2 * d, 2 * (c + d), 2 * (c - d))
            self.assertEqual(t.E(x, y), e.uniform(e.rho((a, b, 0)), e.rho((c, d, 0))))

    def test_lattice(self):
        A, F = t.columns()
        r = [(1,) * 6, *A, *F, *(t.pointwise(x, y) for x in A for y in F)]
        self.assertEqual(smith(r), [1, 4, 4, 16, 16, 64])
        # Include every product. The price remains 64 for the full algebra.
        self.assertEqual(
            smith(r + [t.pointwise(x, y) for x in r for y in r]), [1, 4, 4, 16, 16, 64]
        )
        P, Q = t.add(A[1], F[0]), t.add(A[2], F[2])
        self.assertEqual(smith(t.square(P, Q))[-1], 439 * 64)
        self.assertEqual(
            smith(t.square(P, Q) + [t.pointwise(Q, t.pointwise(Q, Q))]),
            [1, 4, 4, 64, 64, 64],
        )
        for i, j in permutations(range(6), 2):
            x = gcd(abs(P[i] - P[j]), abs(Q[i] - Q[j]))
            self.assertGreater(x, 0)
            self.assertEqual(x & -x, x)

    def test_arity(self):
        # C_i alone and E_i alone retain different partitions.
        rows = t.table()
        self.assertEqual(len({x for x, _ in rows}), 3)
        self.assertEqual(len({y for _, y in rows}), 3)
        self.assertEqual(len(set(rows)), 6)
        for q in (3, 5, 7, 11, 13, 17):
            self.assertEqual(len({(r[0].index(4) % q, r[1][0] % q) for r in rows}), 6)

    def test_one(self):
        candidates = []
        for d in product((-8, -4, 4, 8), repeat=3):
            if sum(d) % 16:
                continue
            for b, c in product(range(-10, 11), repeat=2):
                W = [0, d[0], b, b + d[1], c, c + d[2]]
                if len(set(W)) == 6 and max(W) - min(W) <= 10:
                    candidates.append(t.one_price(W))
        self.assertEqual(min(candidates), 1680)
        self.assertEqual(t.optimum()["price"], min(candidates) * 4**5)


if __name__ == "__main__":
    unittest.main()
