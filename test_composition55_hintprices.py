import json
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
from unittest import TestCase

import sympy as sp

from composition.fiftyfive import hintprices as H


class Hints(TestCase):
    def test_explicit_coefficients(self):
        for mask in (7, 27, 93, 255):
            exact = [10000] * 5
            paths = [
                [0] + [(1 << i) + (x >> (3 - i)) for i in range(3)]
                for x in range(8)
                if mask >> x & 1
            ]
            for w in product(range(3), repeat=8):
                t = min(
                    sum(w[i] > 0 for i in path) - int(any(w[i] == 1 for i in path))
                    for path in paths
                )
                for k in range(t + 1):
                    exact[k] = min(exact[k], sum(w))
            self.assertEqual(exact, [H.coefficients(mask, 3, t, 1) for t in range(5)])

    def test_direct_gram(self):
        for mask in [127, 32768 + 128, 127 * 256, 31713]:
            s = [x for x in range(16) if mask >> x & 1]
            g = sp.Matrix(
                [[4 - (i ^ j).bit_length() if i != j else 5 for i in s] for j in s]
            )
            u = g.inv() * sp.ones(len(s), 1)
            self.assertTrue(all(z > 0 for z in u))
            self.assertEqual(1 / sum(u), H.resistance(mask, 4))

    def test_quantizer(self):
        data = json.loads(
            (Path(__file__).parent / "artifacts/campaign55/hintprices.json").read_text()
        )
        d = data["error_scale"]
        for g, intervals in data["bounds"].items():
            a = Q(g) / 5
            lo, hi = intervals[0]
            self.assertTrue(2 * lo < d or (2 * Q(lo, d) - 1) ** 2 < 1 - a)
            self.assertGreaterEqual((2 * Q(hi, d) - 1) ** 2, 1 - a)
            for i, (l, h) in enumerate(intervals):
                if a == 1:
                    self.assertEqual(h, d // 2 ** (i + 1))

    def test_six_cell_terminal_gain(self):
        # Discard one unit combination of the three bottom sibling contrasts.
        a = sp.Matrix(
            [
                [5 if i == j else 4 - (i ^ j).bit_length() for i in range(6)]
                for j in range(6)
            ]
        )
        v = sp.Matrix([1, -1] * 3)
        self.assertEqual(a * v, 2 * v)
        c = a - 2 * v * v.T / 6
        self.assertEqual(c.rank(), 5)
        self.assertEqual(set(c.diagonal()), {sp.Rational(14, 3)})
