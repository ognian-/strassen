"""Independent feasibility and coverage checks on the two Pascal continuations."""

import json
from fractions import Fraction
from math import comb
from pathlib import Path
from unittest import TestCase

HERE = Path(__file__).parent / "artifacts/campaign66/pascal.json"


class TestPascalRecords(TestCase):
    def test_constants(self):
        y_min, power_min, bound, first, second = map(
            Fraction, json.loads(HERE.read_text())["certificates"]
        )
        self.assertGreater(min(y_min, power_min), Fraction(1, 2))
        self.assertGreater(bound, 1)
        self.assertLess(first, Fraction(195 * 73, 10_000))
        self.assertLess(second, 1)

    def test_timing(self):
        tape = json.loads(HERE.read_text())["tapes"]
        # Positions of three X, two A, two highs. The probability of X
        # first completing all three is 1/10 by symmetry of X vs highs.
        count = comb(7, 3) * comb(4, 2) * 4
        self.assertEqual(tape["split_highs"] * 10, count)
        for t in ("U", "W"):
            self.assertEqual(tape["repeat_corner_" + t] * 20, 9 * count)
        # Two X, then two or three A, two or three highs and maybe a slack.
        split = comb(7, 2) * (comb(5, 2) * (3 * 4 + 8) + comb(5, 3) * 4)
        self.assertEqual(tape["split_lows"], split)
        self.assertEqual(sum(tape.values()), 5**7)

    def test_positive_measures(self):
        records = json.loads(HERE.read_text())["laws"]
        self.assertEqual(len(records), 28)
        for row in records:
            self.check_row(row)

    def check_row(self, row):
        k, low, d, v = row["k"], row["variable_low"], row["delta"], row["target_error"]
        a, b = row["original"]
        move = row["moved"]
        j = row["first"]
        self.assertIn(j, [k - 1, k])
        for law in [a, b, move]:
            for mass, t in law:
                self.assertGreater(mass, 0)
                self.assertTrue(0 <= t <= 1)

        def size(law):
            return sum(mass / (1 + t) for mass, t in law)

        def okay(law, i, value):
            residual = sum(mass * t**i for mass, t in law) - value
            return abs(residual) <= d * size(law) + 5e-14

        vals = {
            0: row["low0"],
            1: row["low1"],
            k - 1: row["high"][0],
            k: row["high"][1],
        }
        second = 2 * k - 1 - j

        accepted = [(a, b), (a, move) if j == k - 1 else (move, b)]
        for p, q in accepted:
            self.assertGreater((1 - v) * size(p) - (1 + v) * size(q), 1e-11)

        # Third variable low, both high orders. There must be a conflicting
        # pair even allowing just one changed honest address in each law.
        for other in (j, second):
            history = [(i, vals[i]) for i in [1 - low, 1 - low, j, other, low, low]]
            history.append((low, row["opposite"]))
            for law in (a, b):
                self.assertLessEqual(sum(not okay(law, i, z) for i, z in history), 1)
        # Two variable lows. The moved pair independently fits every
        # possible repetition of either high, using only a single low excuse.
        for law in accepted[1]:
            for i, z in vals.items():
                if i != low:
                    self.assertTrue(okay(law, i, z))
            self.assertTrue(
                okay(law, low, vals[low]) or okay(law, low, row["opposite"])
            )
        self.assertFalse(okay(a if j == k else b, second, vals[second]))
