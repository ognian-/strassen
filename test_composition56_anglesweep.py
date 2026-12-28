from fractions import Fraction as Q
from itertools import product
from unittest import TestCase

from sympy import discriminant, symbols

from composition.fiftysix import anglesweep as a
from composition.fiftysix import sliding as s
from composition.lvi_pilot import triples


class Arity(TestCase):
    def test_disc(self):
        x, u, v = symbols("x u v")
        self.assertEqual(
            (discriminant((x * x + u) ** 2 + v - x, x) - a.discriminant(u, v)).expand(),
            0,
        )
        self.assertEqual(a.discriminant(Q(1, 4), Q(1, 4)), 0)

    def test_degree(self):
        tables = [a.forms(w) for w in a.WORDS]
        for x, e in [(Q(0), -2), (Q(1, 10), -1), (Q(34, 100), -1), (a.END, 1)]:
            vis = [i for i, p in enumerate(a.pair(tables, x)) if a.discriminant(*p) > 0]
            self.assertEqual(a.degree(vis), e)
        proof = a.stability(tables)
        for (u, v), (bit, cert) in zip(
            a.pair(tables, a.END), proof["proof"], strict=True
        ):
            self.assertEqual(bool(bit), triples.verdict(u, v)[0])
            self.assertEqual(len(cert), 2)
            if not bit:
                r, t = [Q(x, a.SCALE) for x in cert]
                eps = triples.EPS + Q(8, 2 ** proof["power"])
                self.assertLess(r * r + u + eps, t)
                self.assertLess(t * t + v + eps, r)

    def test_six(self):
        for bits in product(range(2), repeat=6):
            args = [s.alpha(1, bits[:3]), s.alpha(4, bits[3:])]
            self.assertEqual(
                a.certify(args, s.EPS, 500)[0], int(a.discriminant(*args) > 0)
            )
        for slide, want in [(False, 23), (True, 25)]:
            self.assertEqual(len(s.six(slide)[0]), want)

    def test_seven(self):
        triples = s.sliding(7)
        for j in range(7):
            levels = set()
            for word in product([0, 1], repeat=7):
                masks = [
                    sum(word[x - 1] for x in t) % 2
                    for i, t in enumerate(triples)
                    if i != j
                ]
                if not any(masks):
                    levels.add(sum(word) % 2)
            self.assertEqual(levels, {0, 1})
        self.assertEqual(s.signed(triples, s.H)["visible"], [0])
