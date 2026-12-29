"""A global lift by generators, independent cyclotomic computations and marked points."""

import unittest
from itertools import product

from sympy import eye, symbols

from composition.lvii_pilot.gln import descent as d
from composition.lvii_pilot.gln import similitudes as s
from test_composition57_gln_descent import F, U, V, eigen, plus, power, scalar, times


class SimilitudesTests(unittest.TestCase):
    def test_group(self):
        gens = [(d.ONE, 1, 0), (s.T, 0, 1), (d.E, 0, 0), (s.E2, 0, 0)]
        identity = (d.ONE, 0, 0)
        seen = {identity}
        stack = [identity]
        while stack:
            x = stack.pop()
            for g in gens:
                y = s.multiply(x, g)
                self.assertEqual(y[0][2], y[2] % 2)
                if y not in seen:
                    stack.append(y)
                    seen.add(y)
                for i in d.LABELS:
                    a, A = s.repr_key(i, x)
                    b, B = s.repr_key(i, g)
                    self.assertEqual(
                        s.repr_key(i, y),
                        ((a + b) % 16, d.both(d.mul(A, B))[(a + b) // 16]),
                    )
        self.assertEqual(len(seen), 2048)
        x = identity
        for j in range(1, 33):
            x = s.multiply(x, gens[1])
            k, A = s.repr_key(8, x)
            if j == 16:
                self.assertEqual((k, A), (0, d.both(d.I)[1]))
            self.assertEqual((k, A) == (0, d.I), j == 32)

    def test_local(self):
        for i in d.LABELS:
            for a, b in product(range(4), repeat=2):
                g = ((a, b, 1), 0)
                for h in d.G:
                    f = (h, 1)
                    if s.on_base(g, f) != s.on_base(f, g):
                        continue
                    X = d.image(*g, i)
                    W = d.image(*f, i)
                    self.assertEqual(d.cnj(W, X), d.both(X)[i // 8])

    def test_points(self):
        # Construct actual fourth roots with prescribed s, independently of
        # the two quadratic characters used to pick rational places.
        D = times(U, U)
        xi = times(D, scalar(4))
        for t in (scalar(1), D):

            def ratio(z, t=t):
                return times(plus(t, z, -1), power(plus(t, z), -1))

            table = {ratio(U): [], ratio(V): []}
            for w in product(range(17), repeat=4):
                z = power(w, 4)
                if z in table:
                    table[z].append(w)
            a = 0 if t == scalar(1) else 1
            valid = 0
            for u, v in product(table[ratio(U)], table[ratio(V)]):
                valid += power(u, 17) == eigen(v, 0, (-1) ** a) and power(
                    v, 17
                ) == eigen(u, a, -((-1) ** a))
            self.assertGreater(valid, 0)
            self.assertEqual(power(xi, 9 * a), t)
        self.assertEqual(power(xi, 16), scalar(-1))
        self.assertEqual(power(plus(scalar(2), D), 9), scalar(-1))
        self.assertEqual(power(plus(scalar(3), times(scalar(2), D)), 9), xi)

    def test_polarization(self):
        x, y = symbols("x y")
        for r in s.panel():
            i, j = r["lift"], r["orientation"]
            Y = F(d.image(d.ONE, 1, i, j))
            Z = F(d.image((1, 0, 1), 0, i, j)) * Y * Y
            V = Y * Z * Y.T
            self.assertEqual(Z * Z.T, eye(8))
            a = (x * (Z - Z.T) + y * (V - V.T)).det().expand()
            self.assertEqual(a.coeff(x, 6).coeff(y, 2), r["polar"] ** 2)
            self.assertEqual(r["trace"], Z.trace())
        self.assertEqual(sum(s.ambiguity().values()), 2048)
