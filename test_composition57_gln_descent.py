"""Independent arithmetic Frobenii in F_17^4 and the extension problem over the group."""

import unittest
from itertools import product

from sympy import Matrix, symbols

from composition.lvii_pilot.gln import descent as d


# Coefficients in 1,lambda,lambda^2,lambda^3 with lambda^4=3.
def scalar(j):
    return (j % 17, 0, 0, 0)


U = (0, 1, 0, 0)
V = (0, 13, 0, 0)


def plus(a, b, t=1):
    return tuple((x + t * y) % 17 for x, y in zip(a, b, strict=True))


def times(a, b):
    v = [0] * 4
    for i, x in enumerate(a):
        if not x:
            continue
        for j, y in enumerate(b):
            v[(i + j) % 4] += x * y * (3 if i + j > 3 else 1)
    return tuple(x % 17 for x in v)


def power(x, n):
    if n < 0:
        return power(x, n + 17**4 - 1)
    if n == 0:
        return scalar(1)
    v = power(times(x, x), n // 2)
    return times(v, x) if n % 2 else v


def eigen(z, i, j):
    return power(times(z, scalar(4**i)), j)


def F(A):
    return Matrix(8, 8, lambda i, j: int(A[j] == i + 1) - int(A[j] == -1 - i))


class DescentTests(unittest.TestCase):
    def test_splitting(self):
        self.assertEqual(power(U, 17), V)
        self.assertEqual(power(V, 17), times(scalar(-1), U))
        selected = [
            (1, 0, 0, 0, 0, 1),
            (6, 0, 0, 0, 1, 1),
            (8, 0, 1, 0, 0, 1),
            (2, 1, 0, 0, 0, 2),
            (0, 3, 0, 0, 1, 2),
            (13, 8, 2, 2, 1, 2),
        ]
        choices = {}
        for w in product(range(17), repeat=4):
            t = times(w, w)
            for x, y, *_ in selected:
                if t == (x, 0, y, 0):
                    choices.setdefault((x, y), []).append(w)
        fourth = {}

        def target(s, z):
            return times(plus(s, z, -1), power(plus(s, z), -1))

        for S in choices.values():
            self.assertEqual(len(S), 2)
            for s, z in product(S, (U, V)):
                fourth[target(s, z)] = []
        for w in product(range(17), repeat=4):
            h = power(w, 4)
            if h in fourth:
                fourth[h].append(w)
        self.assertTrue(all(len(L) == 4 for L in fourth.values()))
        for x, y, a, b, e, j in selected:
            ok = 0
            for s in choices[x, y]:
                self.assertEqual(power(s, 17**j), times(s, scalar((-1) ** e)))
                for u, v in product(fourth[target(s, U)], fourth[target(s, V)]):
                    exp = (-1) ** e
                    if j == 1:
                        h = eigen(v, b, exp), eigen(u, a, -exp)
                    else:
                        h = eigen(u, a, -exp), eigen(v, b, -exp)
                    ok += int(h == (power(u, 17**j), power(v, 17**j)))
            self.assertGreater(ok, 0)

    def test_actions(self):
        for i in d.LABELS:
            A = d.image(d.ONE, 1, i)
            X = d.image((0, 0, 1), 1, i)
            self.assertEqual(d.mul(d.TAU, A), X)
            for g in d.G:
                self.assertIn(d.cnj(A, d.rho(g)), d.both(d.rho(d.theta(g))))
                for e in range(4):
                    T = d.image(g, e, i)
                    t = d.tr(T)
                    s = d.tr(d.mul(T, T))
                    lin = (8 + s) // 2
                    real = sum(d.tr(d.exp(T, j)) for j in range(4)) // 4
                    self.assertEqual(2 * real, t + lin)
                    self.assertEqual(d.det(T), 1)
                    self.assertGreater(lin, 0)

    def test_exact_conjugation(self):
        # Combined half-turn coordinates have a second, signed-permutation evaluator.
        def pack(g):
            p, h, s = g
            self.assertFalse(any(j % 2 for j in h))
            out = [0] * 8
            for i, j in enumerate(p):
                out[2 * j : 2 * j + 2] = d.plane(i, h[i] // 2, s >> i & 1)
            return tuple(out)

        n = 0
        for x, y in product(d.G, repeat=2):
            R = d.witness(x, y)
            if R is None:
                continue
            n += 1
            X, Y, Z = [pack(g) for g in (d.coord(x), d.odd(y, 8), d.odd(y, 9))]
            self.assertEqual(X, d.rho(x))
            self.assertIn(Y, d.both(d.image(y, 1, 8)))
            self.assertIn(Z, d.both(d.image(y, 1, 9)))
            if any(j % 2 for j in R[1]):
                continue
            A = pack(R)
            self.assertEqual(d.det(A), 1)
            self.assertIn(d.cnj(A, X), d.both(X))
            self.assertIn(d.cnj(A, Y), d.both(Z))
        self.assertEqual(n, 960)

    def test_polynomial(self):
        u, v = symbols("u v")
        for i, r in product(d.LABELS, range(2)):
            X = F(d.image((0, 0, 1), 0, i, r))
            Y = F(d.image(d.ONE, 1, i, r))
            Z = X * Y
            M = u * (Y - Y.T) + v * (Z - Z.T)
            # Pure fourth powers vanish. Independent square of the polarization.
            h = d.marked(i, r)[1]
            self.assertEqual(M.det().expand(), (h * u**2 * v**2) ** 2)
        self.assertEqual(len(set(map(sum, d.cert()))), 8)

    def test_panel(self):
        t = d.cycles()
        self.assertEqual(
            sum(v["count"] for v in t["quadratic_squared_traces"].values()), 135
        )
        self.assertEqual(
            sum(
                v["count"]
                for k, v in t["quadratic_squared_traces"].items()
                if "64" in k
            ),
            13,
        )
        self.assertEqual(d.profiles()["kernels"], [2, 2, 1, 1])


if __name__ == "__main__":
    unittest.main()
