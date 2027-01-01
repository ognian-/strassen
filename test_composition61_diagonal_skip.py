"""Independent verification of active sets and adaptive histories for the high-noise plateau."""

import json
import unittest
from fractions import Fraction as F
from math import comb
from pathlib import Path

from composition.sixtyone.diagonal_skip import coefficients, noise


class Heights(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = json.loads(
            (
                Path(__file__).parent / "artifacts/campaign61/diagonal_skip.json"
            ).read_text()
        )

    def test_endpoints(self):
        self.assertEqual(noise(2, F(1, 3)), F(4, 63))
        self.assertEqual(noise(2, F(1, 2)), F(6, 77))
        for d in self.rows:
            n = d["n"]
            a, b = map(F, d["bracket"])
            self.assertEqual(b - a, F(1, 2**53))
            for x, lower in ((a, True), (b, False)):
                u, v, w = coefficients(n, x)
                self.assertEqual(0 > -(u + 3 * v + (1 + 2 * n) * w), lower)
            self.assertEqual(coefficients(n, F(1, 2)), [F(16, 17), -F(8, 17), 0])

    def test_omissions(self):
        for d in self.rows:
            if not d["sample"]:
                continue
            R = d["sample"]
            n = d["n"]
            y = list(map(F, R["transcript"]))
            r = F(R["delta"])
            V = F(R["risk"])
            e = F(1, 2 ** R["step"])
            x = F(R["x"])
            c = 2 * r / (x - x**n)
            b = (x * c - r) / 2
            w = c / (1 + x)
            a = 1 - w - b
            p = (x + x**n) * (1 + x) / 4
            z = x + e * e
            W = (2 - 3 * r) / (4 + z - z * z)
            B = ((z + z * z) * W - r) / 2
            for j, S, T in (
                (0, {0: a + e, 1: b}, {x: w - e, 0: e * (1 - p), 1: e * p}),
                (1, {0: a + e, 1: b - e}, {x + e: w - e * e}),
                (n, {0: 1 - B - W, 1: B}, {z: W}),
            ):
                L, U = sum(T.values()), sum(S.values())
                self.assertGreater(U * (1 - V), L * (1 + V))
                for law in (S, T):
                    for i, Y in enumerate(y):
                        if i == j:
                            continue
                        K = sum(m * (t**i + t ** (i + 1)) for t, m in law.items())
                        self.assertLessEqual(abs(Y - K), r * sum(law.values()))

    def test_pascal(self):
        for d in self.rows:
            R = d["sample"]
            if not R:
                continue
            value = 3 + sum(
                2 * F(w) / (3 * comb(2 * j + 4, 3))
                for w, j in zip(R["coefficients"], (0, 1, d["n"]), strict=True)
            )
            self.assertEqual(value, F(R["pascal"]))
