from unittest import TestCase

import sympy as sp

from composition.fiftyfive import lapdomain as L


class Transmission(TestCase):
    def test_interval_retract(self):
        # Polynomial de Rham complex with equal derivative and function degrees
        # shifted by one. Impose transmitted endpoint constraints before ranking.
        for w in L.BASE:
            t = sp.kronecker_product(L.word(w).T, sp.eye(3) + 8 * L.N)
            eq = sp.eye(6) - t
            for n in (1, 2, 4):
                boundary = sp.Matrix.hstack(eq, *[-t] * n)
                z = sp.Matrix.hstack(*boundary.nullspace())
                end = sp.Matrix.hstack(*[sp.eye(6)] * (n + 1)) * z
                self.assertEqual(z[:6, :], t * end)
                d = sp.diag(*range(1, n + 1))
                derivative = sp.zeros(6 * n, 6).row_join(
                    sp.kronecker_product(d, sp.eye(6))
                )
                self.assertEqual(z.cols - (derivative * z).rank(), 6 - eq.rank())
                self.assertEqual(6 * n - (derivative * z).rank(), 6 - eq.rank())

    def test_nonsplitting(self):
        m = L.word(L.BASE[0]).T
        a = sp.kronecker_product(m, sp.eye(3) + 8 * L.N) - sp.eye(6)
        self.assertEqual((a**2).rank(), 1)
        self.assertEqual((a**3).rank(), 0)
        self.assertEqual((m - L.E) ** 2, sp.zeros(2))

    def test_pressure_identity(self):
        z = sp.Symbol("z")
        x = sp.Matrix([[1 + z, z], [z * z, z * z]])
        y = sp.Matrix([[1, 1], [z, z + z * z]])
        for r in (1, 2):
            u, v = x**r, y**r
            a, b, d = u.trace(), (u * v).trace(), u.det()
            for pair in (L.BASE, L.REVERSE, L.TIE):
                traces = []
                for w in pair:
                    q = L.E
                    for t in w:
                        q = (q * (u if t == "2" else v)).applyfunc(sp.expand)
                    traces.append(q.trace())
                expected = (
                    0
                    if pair == L.BASE
                    else d * d * a * a * (b - 2 * d) * (a * a - 2 * d - b) ** 2
                )
                self.assertEqual(sp.expand(traces[1] - traces[0] - expected), 0)
