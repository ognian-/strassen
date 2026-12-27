"""Independent full-coordinate tests for both moving products."""

import json
import unittest
from pathlib import Path

import sympy as sp
from sympy.matrices.normalforms import smith_normal_form

from composition.fiftyfive import twolabels as t
from composition.fiftyfour.areas import basis, subsets


class MovingProducts(unittest.TestCase):
    def test_saturated_index(self):
        for p in (2, 3, 4):
            rows = subsets(2 * p, p)
            _, B = basis(2 * p, p, rows)
            for x in [(3, 2, 3, 2), (3, 2, 2, 3), (3, 2, 9, 4), (2, 3, 5, 7)]:
                a, b, c, d = x
                w = [(a if k & 1 else b) * (c if k & 2 else d) for k in rows]
                H = sp.diag(*w) * sp.Matrix(B.toarray())
                diag = [abs(j) for j in smith_normal_form(H, domain=sp.ZZ).diagonal()]
                case = t.area(p, x)
                self.assertEqual(sp.prod(diag), case["index"])
                self.assertEqual(diag[-1], case["least"])

    def test_product_and_descent(self):
        self.assertEqual(t.crossed(2), {0: 1, 15: 1, 6: 1, 9: 1})
        for p in (2, 3, 4):
            W = t.crossed(p)
            inv = t.act(W, 1, 1)
            self.assertNotEqual(inv, W)
            self.assertEqual(t.act(inv, 1, 1), W)
            self.assertEqual(t.act(W, 2, 0), t.neg(W))
            self.assertEqual(t.act(W, 0, 2), t.neg(W))
        ref = Path(__file__).with_name("artifacts") / "campaign55/twolabels.json"
        self.assertEqual(t.run({}, None), json.loads(ref.read_text()))
