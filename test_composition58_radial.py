"""Independent incidence tests with a power-series integral and Simpson rule."""

import unittest
from math import exp, factorial, log, pi

import numpy as np

from composition.fiftyeight import radial as r
from composition.fortyseven.common import past

A = past(58, "radial")


def angular(t):
    x = np.sqrt(0.75 * np.asarray(t))
    # Integrate the auxiliary logarithm in terms of Ci and Si, directly
    # expanding the functions at zero instead of using the Thorin quadrature.
    C = sum(
        ((-1) ** k / (2 * k * factorial(2 * k))) * x ** (2 * k) for k in range(1, 28)
    )
    S = sum(
        ((-1) ** k / ((1 + 2 * k) * factorial(1 + 2 * k))) * x ** (2 * k + 1)
        for k in range(28)
    )
    return (
        (np.euler_gamma + np.log(np.where(x == 0.0, 1.0, x))) * (1 - np.cos(x))
        - np.cos(x) * C
        + np.sin(x) * (pi / 2 - S)
    )


def integral(rho, name):
    x = rho**5
    y = np.linspace(0, 1, 769)
    # Condition on the uniform volume variable first. For y below the
    # boundary x the event is certain.
    t = ((x + (1 - x) * y**4) / x) ** 0.4 - 1
    u = int(name[-1])
    v = np.exp(-u * angular(t))
    if name.startswith("selected"):
        v = (v - np.exp(-u * angular(t + 1))) / (1 - exp(-u * angular(1)))
    p = 4 * (1 - x) * y**3 * v
    return x + (p[-1] + 4 * p[1::2].sum() + 2 * p[2:-1:2].sum()) / (3 * 768)


class TestReceiver(unittest.TestCase):
    def test_control(self):
        for v in (3, 5, 7):
            for rho in r.R:
                x = rho**5
                goal = rho**v
                h = 1e-6 * min(x, 1 - x)

                def J(u, v=v):
                    return r.exact(u**0.2, v)

                value = J(x) - x * (J(x + h) - J(x - h)) / (2 * h)
                self.assertAlmostEqual(value, goal, places=7)
                self.assertAlmostEqual(r.exact(rho, v), r.exact(rho, 5, v), places=13)

    def test_original(self):
        self.assertAlmostEqual(1 - exp(-3 * angular(1)), A["limits"]["Z"], places=12)
        for t in (0.0, 0.04, 0.5, 1.0, 2.0, 32.0):
            self.assertAlmostEqual(float(angular(t)), float(r.psi(t)), places=11)
        for case in A["samples"][3:]:
            for row in case["rows"]:
                self.assertAlmostEqual(
                    row["H"][3], integral(row["r"], case["name"]), places=8
                )
        ((g, h), (a, b)) = A["rational_e8"]
        self.assertLess(g, np.euler_gamma * 1e8)
        self.assertGreater(h, np.euler_gamma * 1e8)
        self.assertLess(a, angular(1) * 2e8)
        self.assertGreater(b, angular(1) * 2e8)

    def test_uniform_bounds(self):
        for case in A["samples"]:
            for row in case["rows"]:
                x = row["r"] ** 5
                for i, (h, base, noisy, det) in enumerate(row["trial"]):
                    lo, hi = base[0]
                    self.assertLessEqual(lo, row["F"])
                    self.assertLessEqual(row["F"], hi)
                    self.assertTrue(all(u <= row["F"] <= v for u, v in noisy))
                    for s in range(8):
                        p, q, z = [
                            row["H"][k] + (-1) ** (s >> j & 1) * 1e-4
                            for j, k in enumerate([i, 3, 6 - i])
                        ]
                        self.assertLessEqual(q - x * (q - p) / h - det, row["F"])
                        self.assertGreaterEqual(q - x * (z - q) / h + det, row["F"])

    def test_coverage(self):
        self.assertEqual(A["coverage"], [192, 0.01])
        self.assertEqual(A["nested"][0], 240)
        for case, extra in zip(A["samples"], A["nested"][1], strict=True):
            for row, (lo, hi) in zip(case["rows"], extra, strict=True):
                self.assertTrue(row["covered"])
                self.assertTrue(lo <= row["F"] <= hi)
                self.assertEqual(row["counts"], sorted(row["counts"]))
                self.assertLessEqual(row["direct"][0], row["counts"][3])
        for i in [1, 2]:
            intervals = [u["rows"][i]["hit"][3] for u in A["samples"][3:]]
            self.assertGreater(intervals[0][0], intervals[1][1])
            self.assertGreater(intervals[1][0], intervals[2][1])
        q, _ = r.interval(r.N)
        self.assertAlmostEqual(q, exp(log(0.01 / 384) / r.N), places=12)

    def test_log(self):
        K = A["limits"]
        a = K["large"][-1][-1]
        for x, y in zip(a, [-4, -95 / 12, -20 / 3], strict=True):
            self.assertLess(abs(x - y), 0.001)
        for j, c in [(2, 1.5 * K["C"] / K["Z"]), (3, K["C"] ** (5 / 3))]:
            x, y = K["scaled"][-2:]
            self.assertAlmostEqual(
                (y[j] - x[j]) / ((y[0] - x[0]) * log(2)), 5 * c, places=6
            )
        self.assertAlmostEqual(K["Z"], K["annuli"][-1][-1], places=5)
        self.assertAlmostEqual(K["annuli"][-1][1], -12.5 * K["C"], places=4)

    def test_identification(self):
        k, missing, u, weight, q, m = A["upper"][-1]
        self.assertEqual([k, q], [44, 1])
        self.assertLess(max(abs(u - 3), abs(m - 5)), 0.0001)
        self.assertLess(float(missing[0]), 2e-19)
        delta = 1e-6
        vals = [exp(-3 * angular(1 + h)) for h in (-delta, delta)]
        self.assertLess(abs(weight - (vals[0] - vals[1]) / (2 * delta)), 0.0005)
