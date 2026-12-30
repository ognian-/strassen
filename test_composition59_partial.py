"""Independent coefficient, price and endpoint checks for the two-row tests."""

import json
import unittest
from fractions import Fraction as F
from itertools import product
from math import comb

from composition.campaign59 import ARCHIVE


class Partial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.partial = json.loads((ARCHIVE / "partial.json").read_text())
        cls.noise = json.loads((ARCHIVE / "conditioning.json").read_text())

    def test_sizes(self):
        for h, r, c, n in self.partial["columns"]:
            self.assertEqual(n, comb(h, r - h) * 2 ** (2 * h - r))
            self.assertEqual(c, (3 * r + h + 1) // 2)
        for h, r, c in self.partial["minimum"]:
            self.assertEqual(c, max(2 * h, (3 * r + h + 1) // 2))
            self.assertGreaterEqual(4 * c, 7 * r)
        for d, (size, r, hs), _ in self.partial["screen"]:
            self.assertEqual(size, (7 * d + 6) // 3)
            self.assertIn((r + 1) // 2, hs)

    def test_rank_one_readouts(self):
        for entry in self.noise["frames"]:
            g = F(entry["g"])
            b = F(entry["s"]) ** 2 / g
            for key, (items, read) in entry["bank"].items():
                vals = [list(map(F, row)) for row in items]
                for a, c, d, e in vals:
                    self.assertEqual(a * e, c * d)
                    self.assertEqual(a * a + c * c + d * d + e * e, 1)
                for j, coeff in enumerate(read):
                    signed = [
                        sum(x * F(y) for x, y in zip(t, coeff, strict=True))
                        for t in zip(*vals, strict=True)
                    ]
                    sign = -1 if key in ("stable-", "shared") else 1
                    self.assertEqual(
                        signed, [1, 0, 0, 1] if not j else [0, g, sign * b, 0]
                    )
                    gain = max(
                        abs(sum(F(y) * x for y, x in zip(coeff, z, strict=True)))
                        for z in product((-1, 1), repeat=len(items))
                    )
                    self.assertEqual(gain, F(entry["gain"][key][j]))

    def test_records(self):
        self.assertEqual([x["prices"][0][8] for x in self.noise["frames"]], [16, 3, 8])
        self.assertEqual([x["prices"][1][8] for x in self.noise["frames"]], [18, 9, 12])
        for n, k, s, g, mu, lo, nu, best, p, _, next_due in self.noise["terms"]:
            s, g, mu, lo, best = map(F, (s, g, mu, lo, best))
            self.assertEqual(best, 2 * n + 2 * (n - k) * (mu - 1))
            self.assertEqual(mu, (g / s + s / g) / 2)
            if s == g:
                self.assertEqual(p, 2 * n + k)
                continue
            self.assertEqual(lo, g + 3 * s * s / g)
            # Negative branch pays the cost of the skew readout on the
            # shared projector and the two absolute residual eigenvalues.
            nu = F(nu)
            b = s * s / g
            skew = (g + b) / (g - b) * 2 * s
            self.assertEqual(
                nu, skew * mu + s * (g + s) / (g - s) + s * (g - s) / (g + s)
            )
            self.assertEqual(p, 3 * k + min(n - k, (n * (2 - lo)) // (nu - lo)))
            if p == n + 2 * k:
                self.assertIsNone(next_due)
            else:
                self.assertGreater(F(next_due), 2 * n)
                self.assertLessEqual(F(next_due) - nu + lo, 2 * n)

    def test_mixed_optimum(self):
        # A non-block-diagonal positive optimum. Mix one spectral product
        # and a symmetric one at the same ratio, retaining unit gains.
        s = F(1, 8)
        u, v = (2, 2 * s, 0, 0), (2 * s, 2, 0, 0)

        def tilt(c, d):
            def mix(x):
                return (x[0] * c, x[1] * c, d, 0)

            return mix(u), mix(v), 1, s

        p = tilt(F(3, 5), F(4, 5))
        q = tilt(-F(4, 5), F(3, 5))
        items = [
            p,
            q,
            ((2, -2 * s, 0, 0), (2 * s, -2, 0, 0), 1, -s),
            ((0, 0, 0, 1), (0, 0, 0, 1), 1, s),
            ((0, 0, 1, -s), (0, 0, -s, 1), 0, 1),
        ]
        for i, j in product(range(4), repeat=2):
            a, c = [sum(x[i] * y[j] * t[z] for x, y, *t in items) for z in (0, 1)]
            self.assertEqual(a, int(i == j))
            self.assertEqual(c, (1 if i % 2 == 0 else s * s) if i ^ 1 == j else 0)
        for x, y, *_ in items:
            self.assertEqual(sum(r * r for r in x), sum(r * r for r in y))
        gain = max(
            sum(abs(t[z]) * sum(r * r for r in x) for x, _, *t in items) for z in (0, 1)
        )
        self.assertEqual(gain, 2 + (1 + s * s) / s)
        # Both mixed slots use the same nonzero channel in the skew
        # direction. They cannot both be on a common negative prefix.
        self.assertNotEqual(p[0][0] * q[0][0], 0)
