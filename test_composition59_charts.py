"""Independent rectangle inversion, geometry and calibration controls."""

import json
import unittest
from fractions import Fraction as Q
from math import factorial

from composition.campaign59 import ARCHIVE
from composition.fiftynine.calibration import stencil


class Charts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.charts = json.loads((ARCHIVE / "charts.json").read_text())
        cls.cal = json.loads((ARCHIVE / "calibration.json").read_text())

    def test_inverse(self):
        inv = self.charts["inverse"]
        for j, row in enumerate(inv["inverse"]):
            for i in range(5, 0, -1):
                self.assertEqual(
                    sum(
                        Q(a) * min(1, i * Q(x))
                        for a, x in zip(row, inv["radii"], strict=True)
                    ),
                    int(j == 5 - i),
                )
        self.assertEqual(Q(inv["worst"]), 256)

    def test_cap(self):
        for v in self.charts["curvature"]["positive_margins"].values():
            self.assertGreater(Q(v), 0)
        # Uniform first real coordinate on S^3 has density 2 sqrt(1-a²)/pi.
        self.assertGreater(
            (1 - Q(199, 200) ** 2) * (Q(2, 200) * Q(7, 22)) ** 2, Q(1, 5000) ** 2
        )

    def test_swap(self):
        for rows in self.charts["calibration"]:
            self.assertEqual(rows[0]["fresh"], rows[1]["fresh"])
            for i, row in enumerate(rows):
                d, b, t = row["d"], row["b"], Q(row["threshold"])
                for key, m in [("hits", b), ("paired", 2 * b)]:
                    self.assertEqual(
                        Q(row[key]), t**d + d * t**m * (1 - t ** (d - m)) / (d - m)
                    )
                rate = Q(row["outcomes"][3], row["pairs"])
                self.assertLess(abs(rate - Q(row["paired"])), Q(1, 180))
                self.assertGreater(abs(rate - Q(rows[1 - i]["paired"])), Q(1, 180))

    def test_moments(self):
        for k in range(5):
            for j in (1, 4, 8):
                t = Q(1, (k + 2) * 2**j)
                for h in range(k + 1):
                    self.assertEqual(
                        sum(x**h * w for x, w in stencil(j, k, False)),
                        factorial(k) * t**k if h == k else 0,
                    )
                    if h < k:
                        self.assertEqual(
                            sum(x**h * w for x, w in stencil(j, k, True)), 1
                        )

    def test_growth(self):
        slope = {}
        for w in self.cal["witnesses"]:
            k = w["k"]
            self.assertEqual(w["s"], 1 + 2 * k)
            ratio = Q(w["root_n_gap"]) / w["levels"]
            self.assertEqual(ratio, slope.setdefault(k, ratio))
            self.assertTrue(all(0 <= v < 1 for h, v in w["scaled_chi_square"]))
