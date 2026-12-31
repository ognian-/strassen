"""Independent exact and analytic controls on the Green calibration."""

import json
from fractions import Fraction as F
from unittest import TestCase

import numpy as np

from composition.campaign59 import ARCHIVE
from composition.fiftyeight.radial import law
from composition.fiftynine import greencal as p


class TestGreen(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads((ARCHIVE / "greencal.json").read_text())

    def test_kernel(self):
        for k, m in [(3, 3), (8, 1), (3, 2)]:
            K, g, _e, L, z = p.kernel(k, m)
            for h in range(m + 1):
                self.assertEqual(
                    sum(2 * c / (2 * i + 1 + 2 * h) for i, c in enumerate(K)),
                    int(h == 0),
                )
            # Rate-one gamma with d=3, F(1/2)=1/8
            self.assertEqual(sum(c * F(3, 3 + i) for i, c in enumerate(z)), F(1, 8))
            W, LUT, _sgn = p.menu(g, 64)
            self.assertLessEqual(W, float(L) ** 0.5)
            self.assertTrue(all(np.diff(LUT) >= 0))
            self.assertEqual(LUT[-1], 1 << 24)
        R = self.report["cost_trial"]
        self.assertLess(abs(R["Z"] - R["exact"]), self.report["prices"][0][0])

    def test_independent_laws(self):
        t = np.arange(1, 100) / 64
        for n in ("original", "selected"):
            np.testing.assert_allclose(p.transform(t, n), law(t, n + "3"), atol=2e-10)
        ordinary = self.report["clocks"][2]
        for s, r in zip([*p.DESIGNS, 4096], ordinary["forecasts"], strict=True):
            self.assertLess(abs(r["moment"] - 3 / (3 + s)), 1 / 16386)
            for u, v in zip(r["bracket"], r["bracket"][1:]):
                self.assertGreater(u[1], v[1])

    def test_observers(self):
        for r in self.report["controls"]:
            for row in r["rows"]:
                self.assertTrue(row["p"][0] <= row["pred"] <= row["p"][1])
                self.assertEqual(row["point_reused"][1:3], [0, 0])
        for r in self.report["clocks"]:
            for z, c in zip(r["forecasts"], r["trial"]["rows"]):
                for i, row in zip(c["order"], c["records"], strict=True):
                    self.assertEqual(sum(row["counts"]), p.N)
                    self.assertLess(row["p"][0], z["bracket"][i][2])
                    self.assertGreater(row["p"][1], z["bracket"][i][0])

    def test_replicated(self):
        r = self.report["replica"]
        self.assertLess(abs(r["true"][1] - 4 / 21), r["bound"])
        self.assertLess(abs(r["released"][1]), r["bound"])
        self.assertAlmostEqual(r["expected"], 4 / 21)
        self.assertAlmostEqual(p.recall(3.5 - 2**1.5)[0], 0.5)

    def test_extreme_ordinary(self):
        # x and y as in predict(). Control the endpoint error analytically.
        b = F(5, 2)
        s = F(4096)

        def A(i):
            return s * (s + b) / ((s - i) * (s + b - i))

        E2 = A(2) - 2 * A(1) + 1
        E3 = A(3) - 3 * A(2) + 3 * A(1) - 1
        Et = A(b + 1) - A(b) - A(1) + 1
        lower = (6 * E2 - 60 * E3) * (s + 3) / 3
        upper = (6 / b * Et) * (s + 3) / 3
        self.assertTrue(F(29, 10000) < lower < upper < F(30, 10000))
        self.assertGreater(p.recall(float(upper))[0], 0.998)

    def test_joint_calibration(self):
        from math import comb, log, sqrt

        z = self.report["clocks"][0]
        r = z["trial"]["rows"][0]
        record = r["records"][r["order"].index(0)]
        j, o, t, _ = record["counts"]
        k = j + o + t
        self.assertEqual((j, k), (16811, 23609))
        err = 8 * z["trial"]["tail"] + 2 * p.GRID
        h = k / p.N - sqrt(log(2 / p.RISK) / (2 * p.N)) - err
        self.assertGreater(h, 0.707)
        # Exact left binomial tail bound at theta = .7245 by summing
        # descending probabilities with the first ratio as majorant.
        a, b = 1449, 551
        self.assertLess(
            comb(k, j) * a**j * b ** (k - j) * (k - j + 1) * a * 51200,
            (a + b) ** k * ((k - j + 1) * a - j * b),
        )
        self.assertLess(a / (a + b) + 2 * err / h, 263 / 363)
        self.assertGreater(record["b"][0], 2.30)
        self.assertGreater(h * (1 + 50 / 263), 0.84)
        K, _g, _e, _L, _q = p.kernel(8, 1)
        self.assertTrue(
            all(
                c == K[0] * (-1) ** i * (comb(8, i) + (7 * comb(8, i - 1) if i else 0))
                for i, c in enumerate(K)
            )
        )
        # Every integral below is scaled by sqrt(7).
        mass = sum(2 * c / (7**i * (2 * i + 1)) for i, c in enumerate(K))
        second = sum(2 * c / (7 ** (i + 1) * (2 * i + 3)) for i, c in enumerate(K))
        self.assertLess(mass**2, 7 * F(114, 100) ** 2)
        W = (second + mass) / 4 + F(24, 100) * mass
        self.assertLess((W * F(13, 250)) ** 2, 7 * F(31, 1000) ** 2)
        self.assertGreater(
            self.report["cost_trial"]["Z"] - self.report["prices"][0][0] - 0.031,
            1 / 1.2,
        )
