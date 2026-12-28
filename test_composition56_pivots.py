import json
import unittest
from itertools import product
from pathlib import Path

import numpy as np
from sympy import Matrix

from composition.fiftyfour import _addresses as ad
from composition.fiftysix import pivots


class Matching(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p = Path(__file__).parent / "artifacts"
        cls.row = json.loads((p / "campaign56" / "pivots.json").read_text())["twelve"]
        _, words = ad.route(7, ad.menu(7, "open"))
        cls.O = words
        cls.m = [1933, 1989, 4730, 6262, 6266, 6501]
        R, _ = ad.inverse(7, words)
        cls.G = np.column_stack([R[cls.m], -np.eye(6, dtype=int)])

    def test_direct(self):
        for i, j in [(4, 387), (5, 155)]:
            W = self.O + self.m
            W[j], W[429 + i] = W[429 + i], W[j]
            R, _ = ad.inverse(7, W[:429])
            H = pivots.pivot(self.G, i, j)
            self.assertTrue(np.array_equal(H[:, :429], R[W[429:]]))

    def test_six_bounds(self):
        # Independent direct bounds and box. Six bounded physical coordinates suffice.
        g = self.G
        minor = g[:, [117, 94, 75, 114, 57, 244]]
        inverse = Matrix(minor).inv()
        box = [int(sum(abs(x) for x in inverse[:, i]) * 12) for i in range(6)]
        self.assertEqual(box, [3, 3, 3, 5, 5, 4])
        b = np.array(list(product(*(range(-n, n + 1) for n in box))))
        b = b[np.max(abs(b @ minor), axis=1) <= 12]
        v = b @ g
        mask = np.max(abs(v), axis=1) <= 12
        self.assertFalse(np.any(abs(v[mask, 267]) == 1))
        allowed = b[mask & (v[:, 267] == 0)]
        expected = self.row["forced_spare"]["multipliers"]
        self.assertEqual(
            sorted(row for row in allowed.tolist() if row > [0] * 6), expected
        )
        self.assertEqual(Matrix(expected).rank(), 4)
        price, *x = self.row["minimum"]
        self.assertEqual((price, int(max(abs(x @ g))), int((x @ g)[267])), (13, 13, 1))

    def test_independent_fee(self):
        g = self.G
        fees = []
        for i in range(6):
            for j in np.flatnonzero(abs(g[i, :429]) == 1):
                # Full set minus all single-unit suppliers, counting old and new spares too.
                z = g - g[:, [j]] * (g[i] * g[i, j])
                z[i] = g[i]
                fees.append(int((abs(z) != 1).all(axis=0).sum()))
        self.assertEqual((len(fees), min(fees)), (897, 30))
