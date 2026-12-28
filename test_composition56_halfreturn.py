"""Independent contraction of the rank-one complement and its corrected contrasts."""

from fractions import Fraction
from itertools import product
from unittest import TestCase

from composition.fiftysix import halfreturn as a


def h(x, y):
    return (-1) ** ((x & y).bit_count())


def contract(A, B):
    return sum(h(i, j) * x * y for i, x in A.items() for j, y in B.items())


def specialize(terms, t):
    return {i: p + q * t for i, (p, q) in terms}


class HalfReturn(TestCase):
    def test_pivot_and_correction(self):
        for k, t in product((1, 2), (Fraction(1, 3), Fraction(-2), Fraction(4, 3))):
            P = {2: t, 4: 1 - t}
            B = (
                {2: (t - 1) / (2 * t - 1), 4: t / (2 * t - 1)}
                if k == 1
                else {2: 1 / (1 - t), 6: -t / (1 - t)}
            )
            self.assertEqual(contract(P, B), 1)
            p, q, v = a.anchors(k)
            X, Y = specialize(p, t), specialize(q, t)
            self.assertEqual(sum(P[i] * X[i] for i in P), 0)
            self.assertEqual(sum(B[i] * Y[i] for i in B), 0)
            d = contract(X, Y)
            self.assertEqual(a.val(v, t), d)
            self.assertNotEqual(d, 0)
            for x in a.layouts(k)[2][::4]:
                for f in a.annihil(x):
                    U = specialize(f, t)
                    c = contract(U, Y)
                    patched = {
                        i: d * U.get(i, 0) - c * X.get(i, 0)
                        for i in X.keys() | U.keys()
                    }
                    self.assertEqual(contract(patched, Y), 0)
                    self.assertEqual(
                        [contract(patched, {i: 1}) for i in range(16)],
                        [a.val(z, t) for z in a.F(f, k)],
                    )

    def test_ordinary_cells_do_survive(self):
        X, Y = a.layouts(2)[2:]

        def find(rows, S):
            return next(r for r in rows if r[:3] == S)

        x = find(X, (3, 8, 10))
        y = find(Y, (10, 3, 5))
        R = a.edge(x, y, 2, False)
        self.assertIn(Fraction(1, 3), R)
        self.assertFalse(a.edge(x, y, 2, True))

    def test_projective_roots(self):
        self.assertEqual(a.roots((-3, 10, -6, 20)), {Fraction(3, 10)})
        self.assertEqual(a.prune(None, (1, -6, 9), {Fraction(1, 3)}), set())
