"""Reconstruct the width equations independently along the continued ridge."""

import math
import unittest

from composition.fiftyseven.movement import read


def direct(m, n, u):
    def point(a, b):
        t = math.sqrt(2 * (a + b + 2)) + math.sqrt(2 * a + 1)
        return math.sqrt(2 * b + 1) / t, 2 / t**2

    z, Z = point(m + n + 2 * u, 0)
    p, P = point(m, n + u)
    h = (P - Z + p * p - z * z) / (p - z)
    x = (h - math.sqrt(h * h - 4 * (z * h - Z - z * z))) / 2
    c = h - x
    t = (5 + 2 * math.sqrt(6)) * x
    v = ((3 * (1 - x * t) / (x + t)) ** 2 - 1) / 2
    l, L = point(min(max(m, v), m + u), 0)
    t = l + L / (l - x)
    return [
        v - m,
        v - m - u,
        *[(t - a) * (c - a) + b for a, b in (point(m + u, n), point(m + n + u, n + u))],
    ]


class Ridge(unittest.TestCase):
    def test_sections(self):
        d = read("movement_ridge", 61)
        ctr = read("movement_pascal", 60)
        self.assertEqual(d["old"], ctr["rectangle"])
        self.assertGreater(ctr["events"][0]["slopes"][2][0], 0)
        for j, (a, b, m, M, u, U) in enumerate(d["isolations"]):
            n = (a + b) / 8388608
            f = direct((m + M) / 2e6, n, (u + U) / 2e6)
            self.assertLess(max(map(abs, f[2:])), 2e-8)
            if j:
                self.assertLess(abs(f[j - 1]), 1e-5)
            else:
                X = (m + M) / 2e6
                self.assertLess(
                    abs(
                        direct(X + 0.001, n, (u + U) / 2e6)[-1]
                        - direct(X - 0.001, n, (u + U) / 2e6)[-1]
                    ),
                    1e-12,
                )
        for mode, count, k, g, r in d["charts"]:
            self.assertTrue(count > 0 and k < 10**8 and g > 0)
            self.assertTrue(
                r[0][1] < 0 and r[1][1] < 0 and r[2][0] > 0 and r[13][1] < 0
            )
            self.assertTrue(r[9][0] > 0 or r[10][0] > 0)
        self.assertLess(d["charts"][1][-1][11][1], 0)
        self.assertGreater(d["charts"][1][-1][12][0], 0)

    def test_prices(self):
        for row in read("movement_ridge", 61)["prices"]:
            from fractions import Fraction

            d = float(Fraction(row["delta"]))
            x, m, y, z = [a / 1e16 for a, b in row["origins"]]
            u, U, loss, r = [a / 1e16 for a, b in row["widths"]]
            self.assertTrue(x < z < m < y and 0 < r < loss)
            self.assertAlmostEqual(u - U, loss)
            for center, left, right in [
                (x + d, u, u),
                (y - d, u, u),
                (m, U, U),
                (z, U - r, u - r),
            ]:
                shift = 0 if left == u else d
                self.assertAlmostEqual(direct(center - shift, 37.8 + d, left)[2], 0, 12)
                self.assertAlmostEqual(
                    direct(center + shift, 37.8 + d, right)[3], 0, 12
                )
