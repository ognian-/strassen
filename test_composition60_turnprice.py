"""Independent projection, real family and endpoint checks for the perturbed turn."""

import json
import unittest
from itertools import combinations
from math import comb
from pathlib import Path

import sympy as sp

from composition.sixty import turnprice as t


class Perturbed(unittest.TestCase):
    def test_complete_real_list(self):
        a, b, c, d = sp.symbols("a b c d")
        m = sp.Matrix(
            [
                [2 * a - b, 2 * c - d, a - 2 * b, c - 2 * d],
                [0, 2 * a + 2 * c - d, 0, 2 * a - 2 * b + c - 2 * d],
                [2 * c - 2 * d, -2 * c + d, -2 * d, -c + 2 * d],
                [b, 0, a, 0],
                [0, d, 0, c],
            ]
        )

        def q(i, j):
            return i * i - i * j + j * j

        s = a * c - a * d + b * d
        self.assertEqual(
            sp.expand(m[[0, 1, 3, 4], :].det() - 4 * q(a, b) * (s + q(c, d))), 0
        )
        self.assertEqual(
            sp.expand(m[[0, 2, 3, 4], :].det() + 4 * q(c, d) * (s + q(a, b))), 0
        )
        cases = [
            ([a, b, 0, 0], [0, b - a, 0, a]),
            ([0, 0, a, b], [b, 0, a - b, 0]),
            ([a, b, -a, -b], [a, a, -b, -b]),
            ([a, b, -b, a - b], [a, b, -b, a - b]),
        ]
        for x, y in cases:
            w = m.xreplace(dict(zip([a, b, c, d], x, strict=True)))
            self.assertTrue((w * sp.Matrix(y)).expand().is_zero_matrix)
            # Cauchy-Binet. Sum of principal 3-minors of the Gram matrix.
            r = w.T * w
            f = sp.expand(
                sum(r[list(i), list(i)].det() for i in combinations(range(4), 3))
            )
            self.assertGreater(f.subs({a: 0, b: 1}), 0)
            self.assertEqual(sp.Poly(f.subs(a, 1), b).count_roots(-sp.oo, sp.oo), 0)

    def test_two_sign_identity(self):
        p, q, r = sp.symbols("p q r")
        a = (p + 2 * q - r / 2) / 3
        b = 2 * a - q
        c = p - b
        self.assertEqual(sp.expand(2 * a - 2 * b + 2 * c - r), 0)
        self.assertEqual(
            sp.expand(
                18 * (2 * a * a + b * b + c * c)
                - 4 * p * p
                - 10 * q * q
                - 10 * (p + q) ** 2
                + 8 * (p + 2 * q) * r
                - 5 * r * r
            ),
            0,
        )

    def test_metric(self):
        u, h, f, p, q = sp.symbols("u h f p q")
        z = sp.Matrix(t.vec(u, h, f, p, q))
        self.assertTrue((sp.Matrix(t.OLD) * z).expand().is_zero_matrix)
        self.assertEqual(
            sp.expand(
                z.dot(z) - 5 * u * u - 11 * h * h - 6 * f * f - (p * p + q * q) / 2
            ),
            0,
        )
        # Entirely in the five coordinates, independent of the chamber generator.
        basis = sp.Matrix.hstack(*(z.diff(c) for c in (u, h, f, p, q)))
        left = (basis.T * basis).inv() * basis.T
        for k in range(1, 6):
            n = sp.Matrix(t.frames(k, sp.sympify, sp.sqrt))
            v = left * n.T
            a, b, c, w = (
                v[0, :] - v[1, :],
                v[2, :] + v[1, :],
                v[2, :] - v[1, :],
                v[0, :] + v[1, :],
            )
            x, y = v[3, :], v[4, :]
            r = (n * n.T).inv()
            readings = (
                x,
                y,
                (3 * a + x) / 2,
                (3 * a - x) / 2,
                (3 * w + y) / 2,
                (3 * w - y) / 2,
                2 * b,
                2 * c,
            )
            self.assertEqual(
                max(sp.simplify((l * r * l.T)[0]) for l in readings),
                sp.Rational(t.SLOPES[k]),
            )

    def test_archive(self):
        data = json.loads(Path("artifacts/campaign60/turnprice.json").read_bytes())
        self.assertEqual(data, t.run())
        for k, row in enumerate(data["panels"]):
            e = 1 if k == 5 else 2
            self.assertEqual(row["checked"], comb(16 - k + e, e))
            self.assertLessEqual(row["gain_below"], 100)
        t2 = sp.Rational(data["tilt"]["sufficient_squared"])
        self.assertGreater(t2, sp.Rational(1, 2 * 10**6))
        self.assertLess(t2, sp.Rational(data["tilt"]["necessary_squared"]))
