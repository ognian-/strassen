"""Independent small geometric checks on the conic obstruction."""

from itertools import combinations as choose
from itertools import product
from unittest import TestCase

import sympy as sp

from composition.fiftyfive import _axispoints as pt
from composition.fiftyfive import sevenaxes as s


class Conics(TestCase):
    def test_intersections(self):
        points = list(product(range(2), repeat=4))[1:]
        for j in range(0, len(points), 3):
            u, v, w = [points[(j + h) % len(points)] for h in (0, 1, 7)]
            if sp.Matrix([u, v, w]).rank() < 3:
                continue
            L = pt.proj(pt.wedge(u, v))
            R = pt.proj(pt.wedge(w, u))
            self.assertEqual(pt.intersection(L, R), pt.proj(u))
            for x in points:
                self.assertEqual(pt.has(x, L), sp.Matrix([u, v, x]).rank() == 2)
        self.assertIsNone(pt.intersection(pt.wedge(*pt.ID[:2]), pt.wedge(*pt.ID[2:])))

    def test_gale(self):
        P = sp.Matrix([[1, x, x * x] for x in range(6)]).T
        Q = sp.Matrix.hstack(*P.nullspace()).T
        D = sp.Matrix(
            [[a * a, b * b, c * c, a * b, b * c, a * c] for a, b, c in Q.T.tolist()]
        )
        self.assertEqual(D.rank(), 5)
        for J in choose(range(6), 3):
            U = sorted(set(range(6)) - set(J))
            self.assertTrue(P[:, list(J)].det() and Q[:, U].det())

    def test_planes(self):
        # Exhaust the normals from actual independent subsets.
        V = [(1, *p) for p in product((1, -1), repeat=4)]
        T = {
            sum(1 << j for j, y in enumerate(V) if pt.dot(k, y) == 0)
            for k in product((-1, 0, 1), repeat=5)
            if sum(abs(v) for v in k) in (2, 4)
        }
        planes = set()
        for P in choose(V, 4):
            normal = []
            for j in range(5):
                normal.append((-1) ** j * s.det4([x[:j] + x[j + 1 :] for x in P]))
            if not any(normal):
                continue
            bits = sum(1 << i for i, x in enumerate(V) if pt.dot(x, normal) == 0)
            if bits.bit_count() >= 6:
                planes.add(bits)
        self.assertEqual(planes, T)
        self.assertEqual(len(planes), 60)

    def test_seven_slot_pair(self):
        B = [1, 3, 5, 6, 7, 9, 14]
        V = sp.Matrix([[(x >> j) & 1 for x in B] for j in range(4)])
        P = sp.Matrix.hstack(*V.nullspace())
        y = [3, 5, 6, 7, *range(9, 16)]
        F = {i: sp.Matrix([[s.sign(x, i) - 1 for x in B]]) * P for i in y}
        T = [
            (i, j)
            for i, j in choose(y, 2)
            if F[i] != F[j] and F[i].col_join(F[j]).rank() == 1
        ]
        self.assertEqual(T, [(6, 7), (7, 14), (9, 10), (9, 12)])
        self.assertFalse(any(len(set(a + b + c)) == 6 for a, b, c in choose(T, 3)))
