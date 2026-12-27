"""Recompute the raw readings as principal minors, with an unknown base."""

from fractions import Fraction as F
from itertools import combinations
from unittest import TestCase

import sympy as sp

from composition.fiftyfive.calibration import feasible, witness
from composition.fiftyfour._multiaxis import E, S


class Calibration(TestCase):
    def test_witness(self):
        for c in [F(1), F(16, 15)]:
            _, v, d, Q, P = witness(c)
            g = sp.diag(*(sp.Rational(x) / c for x in v))
            for e, (i, j) in zip(d, [(0, 1), (2, 3)], strict=True):
                g[i, j] = g[j, i] = -sp.sqrt(sp.Rational(e))
            m = (g - sp.eye(6)).inv()
            self.assertTrue(m.is_positive_definite)
            self.assertEqual(sum(m[i, j] != 0 for i, j in combinations(range(6), 2)), 2)
            for s, z in zip(S + E, Q + P, strict=True):
                L = [i for i in range(6) if s >> i & 1]
                self.assertEqual(c * g.extract(L, L).det(), sp.Rational(z))

    def test_signs(self):
        a = [(1, 0, 1, 0, 0), (0, 1, -1, 1, 0)]
        self.assertTrue(feasible(a + [(0, 0, 1, -3, 1)]))
        self.assertFalse(feasible(a + [(0, 0, 1, -3, 1), (0, 0, -1, 4, 0)]))
        self.assertFalse(feasible(a + [(0, 0, 0, 0, 1)]))
