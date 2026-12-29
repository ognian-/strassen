"""Independent word character classes, Arthur raising/lowering matrices and integral filters."""

import unittest
from collections import Counter
from fractions import Fraction
from itertools import product
from math import comb

from sympy import Poly, diag, symbols, zeros

from composition.lvii_pilot.gln import arthur as a
from composition.lvii_pilot.gln import descent as d


class ArthurTests(unittest.TestCase):
    def test_symmetric_powers(self):
        for m in range(1, 13):
            n = m - 1
            X, Y, J = zeros(m), zeros(m), zeros(m)
            for i in range(m):
                if i:
                    X[i - 1, i] = i
                if i < n:
                    Y[i + 1, i] = n - i
                J[i, n - i] = Fraction((-1) ** i, comb(n, i))
            H = diag(*(n - 2 * j for j in range(m)))
            self.assertEqual(J.T, (-1) ** n * J)
            self.assertEqual(J.rank(), m)
            self.assertEqual(X * Y - Y * X, H)
            for B in (X, Y, H):
                self.assertTrue((B.T * J + J * B).is_zero_matrix)
            self.assertEqual(H * X - X * H, 2 * X)
            self.assertEqual(H * Y - Y * H, -2 * Y)
            self.assertEqual(X.rank(), m - 1)

    def test_filters(self):
        x = symbols("x")
        for q in (3, 5, 17, 25):
            for m in range(1, 13, 2):
                v = [Fraction(q) ** (4 * i) for i in range(-(m // 2), m // 2 + 1) if i]
                P = Poly(1, x)
                for z in v:
                    P = P * Poly(x - z, x)
                u = P.eval(1)
                self.assertEqual(abs(int(u.p)), a.odd_price(m, q))
                self.assertTrue(all(P.eval(z) == 0 for z in v))
                self.assertEqual(P.degree(), m - 1)
        for j in range(1, 16):
            val = sum(Fraction(17) ** i for i in range(1 - j, j, 2))
            self.assertEqual(a.table(j)["trace_factor"], str(val * val * j))

    def test_direct_words(self):
        # Compare actual matrices until each generated word has repeated. Choose
        # several pairs in every degree including the smaller commuting images.
        R, T = a.quotient()
        for g in [d.ONE, (2, 1, 1), (3, 3, 0), (1, 0, 1)]:
            for h, j in product([d.ONE, (1, 0, 0), (2, 3, 1)], range(3)):
                x = (g, 0)
                y = (h, j)
                stack = [0]
                seen = {0: [d.I] * 4}
                while stack:
                    i = stack.pop()
                    self.assertEqual([u[0] for u in T[i]], [d.tr(M) for M in seen[i]])
                    for u, k in [(x, 1), (y, 2)]:
                        t = R[u][i >> 3] ^ ((i & 7) ^ k)
                        M = [
                            d.mul(M, d.image(*u, q))
                            for M, q in zip(seen[i], d.LABELS, strict=True)
                        ]
                        if t not in seen:
                            seen[t] = M
                            stack.append(t)
                        else:
                            self.assertEqual(seen[t], M)

    def test_lower(self):
        data = a.pairs()
        self.assertEqual(data[0], {1: 1024})
        self.assertEqual(sum(data[2].values()), 1024)
        self.assertTrue(all(max(r) < 4 for r in data.values()))
        # Direct rotation spectra for the second-degree rotation subcase.
        bins = Counter()

        def pair(x, y):
            def base(z):
                a, b, _ = z
                return (a, b, (a + b) % 4, (a - b) % 4)

            x, y = base(x), base(y)

            def classify(r):
                return min(
                    tuple(
                        sorted(
                            min(
                                ((u + i) % 4, (w + j) % 4), ((-u + i) % 4, (-w + j) % 4)
                            )
                            for u, w in zip(x, r, strict=True)
                        )
                    )
                    for i, j in product((0, 2), repeat=2)
                )

            return len(
                {
                    classify(
                        tuple((v + 2 * ((b >> k) & 1)) % 4 for k, v in enumerate(y))
                    )
                    for b in (0, 3, 5, 6)
                }
            )

        for x, y in product(d.G, repeat=2):
            if not (x[2] or y[2]):
                bins[pair(x, y)] += 1
        self.assertEqual(bins, {1: 68, 2: 106, 3: 82})
