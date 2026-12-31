"""Independent checks for changing calibrations on the four-dimensional bands."""

from fractions import Fraction
from math import log
from unittest import TestCase

from composition.sixty import receive as r
from composition.sixty import receive_timing as timing


class TestBands(TestCase):
    def test_population(self):
        rows = r.archive()
        self.assertEqual(len(rows), 27)
        self.assertLess(
            max(abs(a["four_64"] - a["four_96"]) for a in rows if "four_96" in a),
            2.4e-6,
        )
        for a in rows:
            self.assertLess(abs(a["0.00390625"] - a["1.0"]), 1e-6)
            if a["k"] == 16 and "four_96" in a:
                self.assertEqual(r.best(a["four_96"]), a["law"])
            if "actuator_96" in a:
                self.assertLess(a["actuator_96"], a["raw"])
                self.assertEqual(r.best(a["raw"]), "weight")
                self.assertEqual(r.best(a["corrected"]), "time")
                self.assertAlmostEqual(a["ppm_1"], 8.268988, places=4)
                self.assertAlmostEqual(a["ppm_-1"], -8.783425, places=4)

    def test_thresholds(self):
        rows = r.local()
        self.assertEqual(len(rows), 27)
        for _, name, n, y in rows:
            if n == 20:
                self.assertLess(abs(y - r.LIMITS[name]), 0.0013)
        for row in r.clock():
            b = row["d"] / 2
            u, v = r.A / 2, b - r.A / 2
            d = log(2)
            predicted = 2 ** (-u) * (
                (1 + u * d) * 2 ** (-u)
                if u == v
                else (v * 2 ** (-u) - u * 2 ** (-v)) / (v - u)
            )
            self.assertAlmostEqual(predicted, row["full"])
            self.assertLess(predicted + 0.03, row["clock"])
            self.assertLess(0.5, row["conversion"])
            self.assertGreater(1.0, row["conversion"])

    def test_perturbation(self):
        # The corner checkerboard changes the response by x(1-x)y(1-y)/400.
        for k, g in enumerate(r.examples()):
            x, y = [Fraction([1, 5, 11, 15][j], 16) for j in divmod(k, 4)]
            base = x * (1 - x**5) / (1 - x) * y * (1 - y**5) / (1 - y) / 25
            delta = x * (1 - x) * y * (1 - y) / 400
            self.assertEqual(Fraction(g) * (base + delta), Fraction(3, 4) * base)


class TestTiming(TestCase):
    def test_lower_game(self):
        self.assertFalse(timing.game(5)["can"])
        self.assertTrue(timing.game(6)["can"])
        self.assertFalse(timing.game(9, 1)["can"])
        self.assertTrue(timing.game(10, 1)["can"])

    def test_branch_certificate(self):
        for w, missing in [("0120120212", 2), ("0120120102", 0), ("012012012", None)]:
            candidates = timing.possible(w)
            expected = [
                [int(a), j, 1 if j in (1, len(w)) else 2]
                for j, a in enumerate(w, 1)
                if int(a) != missing
            ]
            self.assertEqual(candidates, sorted(expected))
