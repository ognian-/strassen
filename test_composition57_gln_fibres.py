"""Semilinear equations, triality with all signs and the two factors of the value order."""

import unittest
from itertools import permutations, product

from sympy import cancel, expand, symbols

from composition.lvii_pilot.gln import descent as d
from composition.lvii_pilot.gln import fibres as f


class FibreTests(unittest.TestCase):
    def test_inversion(self):
        s, l, u, v = symbols("s l u v")
        eta = 2

        # The finite-field identities use eta^2=i, i^2=-1.
        def same(a, b):
            p = cancel(a - b).as_numer_denom()[0]
            from sympy import Poly

            return Poly(expand(p), s, l, u, v, modulus=17).is_zero

        def second(t, a):
            return (t - a) / (t + a)

        self.assertTrue(same(second(l * l / s, l), -second(s, l)))
        self.assertTrue(same(second(l * l / s, 13 * l), -1 / second(s, 13 * l)))
        A = (s, l, u, v)
        B = (l * l / s, l, eta * u, eta / v)

        def act(t, g):
            x, L, y, w = t
            (a, b, e), j = g
            i = (-1) ** e
            y = (y * 4**a) ** i
            w = (w * 4**b) ** i
            for _ in range(j):
                y, w = w, 1 / y
            return (i * x, L * 13**j, y, w)

        for g in [((1, 0, 0), 0), ((0, 1, 0), 0), ((0, 0, 1), 0), (d.ONE, 1)]:
            x, a, b, c = act(A, f.conjugate(g))
            h = (a * a / x, a, eta * b, eta / c)
            self.assertTrue(all(same(i, j) for i, j in zip(act(B, g), h, strict=True)))

    def test_weyl(self):
        # Explicit group orbit versus the compact representative.
        T = f.systems()
        values = set().union(*map(set, T))
        visited = set()
        for v in values:
            orbit = {
                tuple((a * x + 4 * b) % 8 for a, x in zip(w, r, strict=True))
                for w in set(permutations(v))
                for r in product((-1, 1), repeat=4)
                if r.count(-1) % 2 == 0
                for b in (0, 1)
            }
            self.assertTrue(visited.isdisjoint(orbit))
            self.assertEqual(min(orbit), v)
            self.assertEqual(len({f.fundamentals(w) for w in orbit}), 1)
            visited.update(orbit)
        self.assertEqual(
            f.separate(T)[0], {"structure": 6, "diagram": 20, "constant": 102}
        )

    def test_invariance(self):
        for x in f.AR:
            for i in d.LABELS:
                y = f.conjugate(x)
                X = d.image(*x, i)
                Y = d.image(*y, i)
                self.assertEqual(d.split(X), d.split(Y))
                self.assertEqual(
                    f.weyl(f.coords(Y)), f.weyl(f.coords(d.image(*x, f.PERM[i])))
                )
        for t in f.moves():
            self.assertEqual(len({(g, e) for g, e, l in t}), 6)

    def test_cost(self):
        result = f.order(f.systems())
        self.assertEqual(result["factors"][-1], 128)
        # Its largest denominator is witnessed by a rectangular difference.
        v = [int(i == j == 0) for i, j in product(range(3), repeat=2)]

        def rect(y):
            return y[0] - y[1] - y[3] + y[4]

        self.assertEqual(rect(v), 1)
        for x, y in product(result["D"], result["A"]):
            self.assertEqual(rect([p * q for p, q in product(x, y)]) % 128, 0)
        self.assertEqual(len(set(f.marked())), 24)
