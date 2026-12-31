"""Independent linear-polynomial test for the last two dense rectangles."""

import json
import unittest
from collections import Counter
from functools import reduce
from itertools import combinations, product

from sympy import Poly, Symbol

from composition.campaign59 import ARCHIVE


def character(a, b):
    return 1 - 2 * ((a & b).bit_count() % 2)


def columns(L, side, weights):
    left = sorted(set(range(16)).difference(*(set(row) for row in L[side : side + 4])))
    out = {}
    for y in left:
        direct = []
        complement = []
        for j in range(4 - side, 8 - side):
            r, s = (character(y, a) for a in L[j])
            p, q = weights[j]
            direct.append(p * r + q * s)
            complement.append(q * r - p * s)
        out[y] = direct[0], [(z - complement[0]) / 2 for z in complement[1:]]
    return out


class TestCellPath(unittest.TestCase):
    def test_population(self):
        D = json.loads((ARCHIVE / "cellpath.json").read_text())
        self.assertEqual(D["dense"], [[4, 2, 2, 2]])
        self.assertEqual(sum(r[-1] for r in D["pentagon"] if r[-2] == 0), 25)
        C = Counter()
        for n, k, *w in D["remaining"]:
            pairs = [divmod(t, 16) for t in w]
            for group in (pairs[:n], pairs[n:]):
                self.assertEqual(len(set().union(*group)), 2 * len(group))
            parity = sum(
                character(a ^ b, c ^ d) < 0
                for (a, b), (c, d) in product(pairs[:n], pairs[n:])
            )
            self.assertEqual(parity, k)
            C[n, k] += 1
        self.assertEqual(
            C, Counter({(n, k): v[-1] for n, k, v in D["stages"] if k >= 7})
        )
        self.assertEqual(
            [k for k in range(7, 17) if C[4, k]], [7, 8, 9, 10, 12, 13, 16]
        )
        self.assertEqual([k for k in range(7, 16) if C[5, k]], [7, 8, 9, 10, 12])

    def test_dense_minor_criterion(self):
        dense = json.loads((ARCHIVE / "dense.json").read_text())
        x = Symbol("x")
        A, B = (1, x), (-x, 1)
        for e, data in enumerate(dense):
            L = data["oriented"]
            self.assertEqual(len(data["real"]), 21)
            V = [B, A, B, A, A, B, B, A] if not e else [B, A, A, B, A, B, A, B]
            for i, j in product(range(4), range(4, 8)):
                for R in [V, [(q, -p) for p, q in V]]:
                    z = sum(
                        a * b * character(c, d)
                        for a, c in zip(R[i], L[i], strict=True)
                        for b, d in zip(R[j], L[j], strict=True)
                    )
                    self.assertEqual(z.expand(), 1 + x * x)
            for s in (0, 4):
                W = columns(L, s, V)
                self.assertTrue(
                    all(any(v == 1 or v == -1 for v in a) for g, a in W.values())
                )
                G = Counter()
                pairs = []
                for a, b in combinations(W, 2):
                    g, u = W[a]
                    h, v = W[b]
                    D = [
                        Poly(u[i] * v[j] - u[j] * v[i], x)
                        for i, j in combinations(range(3), 2)
                    ]
                    f = reduce(Poly.gcd, D).monic().as_expr()
                    G[f] += 1
                    if f == x * x - 1:
                        pairs.extend([a, b])
                        for i, t in product(range(3), [1, -1]):
                            self.assertEqual((g * u[i] + h * v[i]).subs(x, t), 0)
                self.assertEqual(G, Counter({1: 12, x: 8, x * x - 1: 4, x * x + 1: 4}))
                self.assertEqual(sorted(pairs), sorted(W))
