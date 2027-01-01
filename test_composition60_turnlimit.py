"""Independent exact tests for the five-dimensional transition."""

import itertools
import json
import unittest
from pathlib import Path

import sympy as sp

from composition.sixty import turnlimit as z
from composition.sixty import turnprice as t


class FivePlane(unittest.TestCase):
    def test_receipt(self):
        path = Path("artifacts/campaign60/turnlimit.json")
        self.assertEqual(z.run(), json.loads(path.read_bytes()))
        self.assertEqual(z.HI - z.LO, sp.Rational(22, 10**27))

    def test_upper_from_legal_signs(self):
        # Work directly in the nine-space perpendicular to the seven purchases.
        n = sp.Matrix.hstack(*sp.Matrix(t.OLD).nullspace())
        self.assertEqual(n.shape, (16, 9))
        g = n.T * n
        t0 = z.HI
        y = sp.Matrix(t.responses(0))
        c = sp.Matrix(t.responses(1)) - y
        # The four unperturbed D readings need not be observable separately.
        # Extract the designated active sign pair at each position.
        j = sp.Matrix(t.g.response(t.g.D))
        h = sp.Matrix(t.g.response((1, -1, 0, -1)))
        b = sp.Matrix(t.g.response(t.g.E))
        cost = sp.zeros(9)
        for i, slope in enumerate((b[0, :], (h + b)[1, :], h[2, :], b[3, :])):
            off = i in (1, 2)
            weight = z.W if off else sp.Rational(1, 2)
            delta = (z.NU - t0 * t0 / 2) / t0 if off else 0
            self.assertTrue(abs(delta) < 1)
            for sign in (-1, 1):
                row = (j[i, :] + sign * t0 * slope) * n
                target = (c + t0 * y) * n
                self.assertTrue(
                    any(
                        row == k * target.row(i2)
                        for k in (-1, 1)
                        for i2 in range(target.rows)
                    )
                )
                cost += weight * (1 + sign * delta) / 2 * row.T * row
        # Sign changes of successive principal minors away from zero pivots.
        # Count below T using a rational shift strictly below it.
        limits = [z.LOW_H, z.LOW_F, z.HI**2 - sp.Rational(1, 10**34)]
        for number, shift in enumerate(limits, 1):
            m = cost - shift * g
            seq = [1] + [sp.sign(m[:i, :i].det()) for i in range(1, 10)]
            self.assertNotIn(0, seq)
            self.assertEqual(sum(a != b for a, b in itertools.pairwise(seq)), number)
        self.assertGreater(sum(limits) + limits[-1], (1 + 2 * z.W) * z.E)

    def test_lower_coordinates(self):
        n = z.plane()
        u, h, p, q, f = (n.row(i) for i in range(5))
        self.assertEqual((p - q)[5], z.BETA / 2)
        self.assertEqual((p - q)[10], z.BETA / 2)
        self.assertEqual(f[5], -f[10])
        self.assertEqual(h[5], h[10])
        self.assertEqual(u[5], 0)
        fixed = sp.Matrix(t.frames(5, sp.sympify, sp.sqrt))
        self.assertLess(
            max(sum(map(abs, r)) for r in (n - fixed).tolist()), sp.Rational(349, 10**6)
        )
