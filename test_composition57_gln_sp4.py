"""Build the finite geometry, the boundary and the two Smith forms independently."""

import functools
import operator
import unittest
from collections import Counter
from itertools import product
from math import gcd, prod

from sympy import Matrix, eye, factorint
from sympy.matrices.normalforms import hermite_normal_form

from composition.lvii_pilot.gln import sp4 as s


class Sp4Tests(unittest.TestCase):
    def test_building(self):
        for q in (2, 3, 4):
            G = s.Gallery(q)
            F = G.F
            points = {F.norm(v) for v in product(F.r, repeat=4) if any(v)}
            self.assertEqual(len(points), (q + 1) * (q * q + 1))
            self.assertEqual(
                set(G.stars),
                points
                | {
                    F.plane(x, y)
                    for x in points
                    for y in points
                    if x < y and F.pair(x, y) == 0
                },
            )
            for x in points:
                self.assertEqual(
                    {t for z, t in G.stars[x]},
                    {F.plane(x, y) for y in points if y != x and F.pair(x, y) == 0},
                )
            for W in G.legs:
                z = Counter()
                for j, e in enumerate(W):
                    for a in e:
                        z[a] += (-1) ** j
                self.assertFalse(any(z.values()))

    def test_independent_lattices(self):
        for q in (2, 3):
            G = s.Gallery(q)
            A = Matrix(
                [[G.rows[z].get(j, 0) for z in G.edges] for j in range(len(G.U))]
            )
            B = Matrix([[int(t in z) for z in G.edges] for t in G.stars])
            self.assertTrue((A * B.T).is_zero_matrix)
            self.assertEqual(A.cols, B.rows - 1 + A.rows)
            E = A * A.T
            levels = s.profile(q)
            # The columns at the antipodes are the standard basis.
            _, lifts = G.returns()
            L = Matrix(lifts).T
            self.assertEqual(E * L, G.N * A)
            I = eye(E.rows)
            self.assertEqual(A[:, [G.edges.index(d) for d in G.opp]], I)
            # E * L = N A implies that both Smith lists divide N.
            # Check every local length by a separate Hermite computation.
            # Direct recursive Smith reduction of these wide matrices can
            # produce unbounded intermediate coefficient growth.
            self.assertEqual(sum(r for _, r, t in levels), E.rows)
            self.assertEqual(sum(t for _, r, t in levels), E.rows)
            for p, k in factorint(G.N).items():
                for j in range(1, k + 1):
                    m = p**j
                    for i, M in enumerate((E, L), 1):
                        # mI is a full sublattice, so the index divides m^r.
                        H = hermite_normal_form(M.row_join(m * I), D=m**M.rows)
                        self.assertEqual(
                            prod(H.diagonal()),
                            prod(gcd(row[0], m) ** row[i] for row in levels),
                        )
            self.assertEqual(E.det(), (B * B.T)[:-1, :-1].det())

    def test_group_product(self):
        for q in (2, 3, 4):
            F = s.Field(q)
            for u in product(F.r, repeat=4):
                M = F.columns(u)
                for v in [s.X(k) for k in F.r] + [s.Y(k) for k in F.r]:
                    N = F.columns(v)
                    expect = tuple(
                        tuple(
                            F.add(*(F.mul(M[i][j], N[l][i]) for i in range(4)))
                            for j in range(4)
                        )
                        for l in range(4)
                    )
                    self.assertEqual(expect, F.columns(F.us(u, v)))

    def test_two_witnesses(self):
        F = s.Field(3)
        info = s.common(F)
        self.assertEqual(info["size"], 81)
        self.assertEqual(info["W0_sums"], [1, 1, 0, 0, 1])
        G = s.Gallery(3)
        W = {}
        for i, j in product((0, 1), repeat=2):
            c = [(i * a + j * d) % 3 for a, b, y, d in G.U]
            W[i, j] = [sum(int(t == k) for t in c) for k in range(3)]
        self.assertEqual(W[1, 1], [27] * 3)
        self.assertEqual(W[0, 0], [81, 0, 0])
        self.assertEqual(s.normalizer()["squares"], [[2, 1, 1, 2]] * 4)

    def test_local_reduction(self):
        for p, e in [(2, 5), (3, 3), (5, 2)]:
            for a, b in product(range(e + 1), repeat=2):
                k, w = p**a, p**b
                M = [[2 * k + w, 3 * k + w], [2 * k + 2 * w, 3 * k + 2 * w]]
                self.assertEqual(
                    gcd(*functools.reduce(operator.iadd, M, [])), min(k, w)
                )
                self.assertEqual(s.smith_local(M, p, e), sorted([k, w]))


if __name__ == "__main__":
    unittest.main()
