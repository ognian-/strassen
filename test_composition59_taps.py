"""Check the sealed prediction, the acceptance ledger and exact shift control."""

import json
import unittest
from math import log, sqrt

from composition.campaign59 import ARCHIVE


class Taps(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ledger = json.loads((ARCHIVE / "taps.json").read_text())
        cls.bands = json.loads((ARCHIVE / "bands.json").read_text())

    def test_blind(self):
        n = self.ledger["trials"]
        k = self.ledger["original"]["walsh"][0][1]
        l, r = self.bands["acceptance"]
        self.assertTrue(l <= k / n <= r < 1)
        self.assertLess(self.bands["bill"][-1], 1.2)
        for f, a, v, lo, hi in self.bands["bands"]:
            self.assertEqual(v, 1 - (self.bands["mid"] - a / (2 * f)) / n)
            self.assertTrue(lo <= k / n <= hi)
        self.assertTrue(self.bands["shifted"][-2] < k / n < self.bands["shifted"][-1])

    def test_correction(self):
        old = {}
        for name, h, first, second in self.ledger["corrections"]:
            target = {"weight": 125 / 42, "selected": 65 / 12, "time": 25 / 6}[name]
            self.assertLess(abs(first - second), 1e-4)
            self.assertLess(abs(target - second), old.get(name, 1))
            old[name] = abs(target - second)
            if h == 65536:
                self.assertLess(old[name], 0.006)

    def test_shift_identity(self):
        # Exponential clock X=1. The conditional clock is the same.
        # Integrate the translated kernel explicitly by a discrete check
        # on both sides, with quadrature only in this test.
        from math import exp

        b = 2.5

        def H(t):
            from math import erf, pi

            def phi(x):
                return -exp(-x) * sqrt(x) * (x + 1.5) + 0.75 * sqrt(pi) * erf(sqrt(x))

            return (1 + b * exp(1) * (phi(1 + t) - phi(1))) / (1 + t) ** b

        steps = 128
        from math import expm1

        z = -expm1(-1)

        def f(i):
            x = 1 + i / steps
            return x ** (b - 2) * H(x)

        integ = sum(f(j) * (2 + 2 * (j % 2)) for j in range(1, steps)) + f(0) + f(steps)
        J = 2 ** (b - 1) * 3 * H(2) - 2 * H(1) - (b - 1) * integ / (3 * steps)
        self.assertAlmostEqual((2**b * H(1) - 1) * (1 - z), J, places=8)

    def test_prices(self):
        for key in ("original", "ordinary"):
            wells = self.ledger[key]
            for t in wells["taps"]:
                self.assertAlmostEqual(
                    t["first_estimate"],
                    1.4 * t["membership_hits"] * 2 / self.ledger["trials"] - 0.4,
                )
            for h, n, x, y in wells["walsh"]:
                self.assertTrue(0 < x < n and 0 < y < n)
            self.assertEqual([x[0] for x in wells["walsh"]], [1, 16, 256, 4096])
        self.assertLess(sqrt(log(2 * 4 / 0.005) / (2 * self.ledger["trials"])), 0.003)
