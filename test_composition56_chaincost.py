from itertools import pairwise
from unittest import TestCase

from sympy import Poly, cyclotomic_poly, symbols

from composition.fiftysix import chaincost as cc


class Chain(TestCase):
    def test_rem(self):
        x = symbols("x")
        for p, h in [(2, 3), (3, 2), (5, 1)]:
            cols = list(zip(*cc.columns(p, h)))
            for k, v in enumerate(cols):
                wanted = []
                for i in range(h + 1):
                    f = Poly(cyclotomic_poly(p**i, x), x)
                    g = Poly(x**k, x).rem(f)
                    wanted.extend(g.nth(j) for j in range(f.degree()))
                self.assertEqual(list(v), wanted)

    def test_small(self):
        self.assertEqual(cc.exhaustive(2, 2)[2:], [3, 2])
        self.assertEqual(cc.price(2, 5)["unnamed"], 311)

    def test_plateau(self):
        for p, h in [(2, 3), (3, 2)]:
            d = cc.check(p, h)
            for s, row in enumerate(d["precision"]):
                increments = [b - a for a, b in pairwise(row)]
                self.assertEqual(sum(v > 0 for v in increments), h - s)
                self.assertEqual(increments, sorted(increments, reverse=True))
