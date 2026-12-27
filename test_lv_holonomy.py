"""Independent geometric, cochain and interpolation checks for the LV pilot."""

import json
import unittest
from fractions import Fraction
from itertools import pairwise
from pathlib import Path

import sympy as sp

from composition.lv_pilot import holonomy as h


def cut_transports(points):
    for (x, y), (a, b) in pairwise(points):
        T = sp.eye(2)
        for p, R in [(3, h.A), (5, h.B)]:
            for j in range(len(points) // 4):
                X = Fraction(p, 2) + 4 * j
                if min(x, a) < X < max(x, a) and y + (X - x) * (b - y) / (a - x) > 1:
                    T *= R if x < a else R.inv()
        yield T


class HolonomyPilot(unittest.TestCase):
    def test_artifact(self):
        ref = Path(__file__).with_name("artifacts") / "campaign55_pilot/holonomy.json"
        self.assertEqual(h.run(), json.loads(ref.read_text()))

    def test_same_labels_different_visits(self):
        self.assertEqual(
            h.path("A")[1], ((0, 0), (1, 0), (1, 2), (3, 0), (4, 0), (0, 0))
        )
        self.assertEqual(
            h.path("B")[1], ((0, 0), (1, 0), (3, 2), (3, 0), (4, 0), (0, 0))
        )
        ids, x = h.path(h.FIRST)
        labels, y = h.path(h.SECOND)
        self.assertEqual(ids, labels)
        self.assertNotEqual(sorted(pairwise(x)), sorted(pairwise(y)))
        self.assertEqual(h.edge_readings(x)[0], h.edge_readings(y)[0])

    def test_uncontracted_cycle(self):
        for word, sign in [(h.FIRST, 1), (h.SECOND, -1)]:
            _, z = h.path(word)
            maps = list(cut_transports(z))
            self.assertEqual(
                [T for T in maps if T != h.E], [h.A if c == "A" else h.B for c in word]
            )
            n = 2 * len(maps)
            for twist in (1, -1):
                D = sp.zeros(n)
                for j, T in enumerate(maps):
                    i, k = 2 * j, (2 * j + 2) % n
                    D[i : i + 2, k : k + 2] = h.E
                    D[i : i + 2, i : i + 2] = -T.T * (twist if k == 0 else 1)
                self.assertEqual(n - D.rank(), int(sign == twist))

    def test_return_jets(self):
        z = sp.Symbol("z")
        pi = sp.pi
        for c in [0, 3 / (2 * pi)]:
            f = (
                z
                + sp.Rational(1, 4)
                - (z / 2 + sp.Rational(1, 4)) * sp.cos(pi * z)
                + c * sp.sin(pi * z)
            )
            self.assertEqual([f.subs(z, i) for i in [1, 2]], [2, 1])
            ret = f.subs(z, f)
            self.assertEqual(ret.diff(z).subs(z, 1), 0 if c else sp.Rational(3, 4))
            if c:
                self.assertEqual(ret.diff(z, 2).subs(z, 1) / 2, -3 * pi**2 / 4)
