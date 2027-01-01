"""Independent recurrence, two-arc bounds and optimality witnesses."""

import json
import unittest
from fractions import Fraction as Q
from math import comb
from pathlib import Path

from composition.sixtyone.diagonal_pi import coeff, law


class Pi(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(
            (
                Path(__file__).parent / "artifacts/campaign61/diagonal_pi.json"
            ).read_text()
        )

    def test_arcs(self):
        # pi / 4 = atan 1/2 + atan 1/3, by addition with both positive
        lo = sum(
            Q(4 * (-1) ** k, (2 * k + 1) * r ** (2 * k + 1))
            for r in (2, 3)
            for k in range(410)
        )
        hi = lo + Q(8, 821 * 2**821)
        for key, d in self.data["tables"].items():
            for kind, row in d.items():
                n = int(key)
                t = law(n, kind)
                p = 3 + sum(
                    Q(2 * c, 3 * comb(2 * j + 4, 3)) for j, c in enumerate(coeff(t))
                ) / sum(t)
                self.assertEqual(p, Q(int(row["numerator"]), int(row["denominator"])))
                est = Q(row["error"])
                for end in (lo, hi):
                    self.assertLess(abs(abs(p - end) - est), est / 10**11)
                if kind == "chebyshev":
                    c = Q(row["cutoff"])
                    self.assertTrue(1 <= 2 ** row["bits_needed"] * c < 2)

    def test_turns(self):
        a, b = [1], [1, 2]
        for n in range(1, 257):
            self.assertEqual(b, law(n, "chebyshev"))
            if n <= 12:
                new = [0] * (n + 2)
                for j, r in enumerate(self.data["prefixes"][n - 1]["advance"]):
                    u = Q(b[j], sum(b))
                    new[j] += u * (1 - Q(r))
                    new[j + 1] += u * Q(r)
                self.assertEqual(
                    new,
                    [
                        Q(z, sum(law(n + 1, "chebyshev")))
                        for z in law(n + 1, "chebyshev")
                    ],
                )
            a, b = (
                b,
                [
                    2 * x + 4 * y - z
                    for x, y, z in zip(b + [0], [0] + b, a + [0, 0], strict=True)
                ],
            )

    def test_stretched(self):
        cuts = []
        for i in range(25):
            b = 1 + Q(i, 24)
            e = 1 / (1 + 8 / b + 8 / b**2)
            g = e * (8 / b + 16 / b**2)
            delta = e / (1 + 2 / (2 + b) - g)
            cuts.append(delta)
            v = e + delta * g
            # Atoms at t=0 and t=b/2, normalized by their targets.
            u = (1 + v) / 2
            w = (1 - v) / 2
            self.assertTrue(0 < w < u < 1)
            self.assertEqual(u - (1 + b / 2) * w, delta)
            self.assertEqual(w * b / 2 * (1 + b / 2), delta)
        self.assertEqual(cuts[0], Q(3, 13))
        self.assertEqual(cuts[-1], Q(2, 5))
        self.assertEqual(sorted(set(cuts)), cuts)
