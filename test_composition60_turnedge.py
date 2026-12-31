"""Independent residual and threshold tests for the four-plane."""

import json
import unittest

import sympy as sp

from composition.sixty import turnedge as z
from composition.sixty import turnprice as t


class FourPlane(unittest.TestCase):
    def test_exact(self):
        T, L, G, H, Y = z.parameters(sp.sympify, sp.sqrt)
        e = sp.Rational(1, 10**6)
        for v in [
            2 * T + L - 5 * e / 2,
            (6 * T - 11 * L) * (1 - L / 4) - L**2 / 4,
            6 * T + G**2 - H * L,
            4 * T * (1 / H + 1 / (6 + Y**2)) - e,
            T * (1 + Y**2 / (6 + Y**2)) + G**2 / H - e,
        ]:
            self.assertEqual(sp.cancel(v), 0)
        self.assertTrue(0 < L < T < e)
        self.assertTrue(T > 55 * e / 56)

    def test_original_chambers(self):
        # Polynomial identities on the varied plane, before selecting parameters.
        a, y, x = sp.symbols("a y x")
        n = sp.Matrix(z.tilted(a, y, sp.sympify))
        self.assertTrue((sp.Matrix(t.OLD) * n.T).expand().is_zero_matrix)
        h = 11 + a + a * a / 4
        self.assertTrue((n * n.T - sp.diag(5, h, 1, 6 + y**2)).expand().is_zero_matrix)
        r = sp.Matrix(t.responses(0))
        v = (sp.Matrix(t.responses(1)) + (x - 1) * r) * n.T
        active = 0
        for line in v.tolist():
            u, b, c, f = map(sp.expand, line)
            if c in [1 * x, -x] and u == 0:
                self.assertIn(b, [a, -a])
                self.assertIn(f, [x * y, -x * y])
                active += 1
            elif c == 0 and b in [2 * x, -2 * x]:
                self.assertEqual(u, 0)
                self.assertIn(f, [2 * x, -2 * x])
                active += 1
        self.assertEqual(active, 8)

    def test_replay(self):
        data = json.loads(z.Path("artifacts/campaign60/turnedge.json").read_bytes())
        self.assertEqual(z.run(), data)
        self.assertEqual(data["checked"], 91)
        self.assertLessEqual(data["gain_below"], 100)
