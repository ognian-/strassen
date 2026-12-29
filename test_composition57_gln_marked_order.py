"""Independent Walsh description, centralizer and sharp obstruction."""

from itertools import product
from math import gcd
from unittest import TestCase

from sympy import Matrix

from composition.lvii_pilot.gln import marked_order as m


class FullOrderTest(TestCase):
    def test_oriented(self):
        for k, r, e in m.s.POINTS:
            g = m.frame(k, e)
            for x in (m.p.V, m.p.W, m.p.B[r]):
                self.assertEqual(
                    m.act(g, m.p.rep(k, e, m.first(x))), m.w(m.act(g, m.p.rep(k, e, x)))
                )
        for h in m.central():
            for j in range(4):
                t = tuple(int(j == i) for i in range(4))
                self.assertEqual(m.w(m.act(h, t)), m.act(h, m.w(t)))

    def test_walsh(self):
        # At row 0, order arithmetic bits by the sign pattern after orientation.
        # chi_1 sees B_2, chi_2 sees the swap between the last two columns.
        v = [m.s.ONE]
        for j, a, b, d in product(range(3), range(2), range(2), range(2)):
            scale = 4 if (a, d) == (0, 0) else 8
            col = []
            for k, r, e in m.s.POINTS:
                u = int(r > 1)
                w = r % 2 ^ (int(r > 1) * int(not e))
                col.append(int(k == j) * scale * (-1) ** (a * e + b * u + d * w))
            v.append(tuple(col))
        H = m.s.basis(v)
        Z, _ = m.formulas(m.normalized())
        self.assertEqual(H, Z)
        self.assertEqual(abs(int(H.det())), 2**100)
        self.assertTrue(all(x.is_Integer for x in H.inv() * 64))

    def test_price(self):
        B, _ = m.formulas(m.normalized())
        for j in range(3):
            eff = Matrix([[int(k == j) * (-1) ** e for k, r, e in m.s.POINTS]]) * B
            self.assertEqual(gcd(*map(int, eff)), 64)

    def test_distinct_valuations(self):
        v = m.normalized()
        # A reduced trivial character at b can have nontrivial orbit size upstairs.
        x = (0, 0, 0, 0)
        d = (0, 0, 0, 2)
        self.assertEqual(m.evaluate(m.orbit(x, d), v), (8,) * 24)
        self.assertEqual(m.evaluate(m.orbit(x, x), v), m.s.ONE)
