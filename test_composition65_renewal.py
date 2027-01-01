"""LXV private calendars and direct gain conflicts."""

import json
from fractions import Fraction
from itertools import combinations, pairwise
from pathlib import Path
from unittest import TestCase


def data():
    return json.loads(
        (Path(__file__).parent / "artifacts/campaign65/renewal.json").read_text()
    )


class TestRenewal(TestCase):
    def test_early(self):
        D = data()
        self.assertEqual(
            [a[:3] for a in D["calendar"]],
            [[1, 1, 8580], [2, 2, 23478], [2, 3, 3822], [2, 4, 2730]],
        )
        for _, early, options, states, k, bought in D["proof"]:
            self.assertEqual(k, 42 if early else 128)
            self.assertFalse({x for _, x in options} & set(bought))
            for response in states:
                for (i, u), (j, v) in combinations(response, 2):
                    self.assertGreater(len(bought) * ((k >> i ^ k >> j) & 1), u + v)

    def test_calibration(self):
        D = data()
        pairs, plans, receipts = D["early"]
        self.assertEqual(pairs, [21, 386, 4])
        self.assertEqual(plans[:2], [29, 947])
        self.assertEqual(receipts, [108] * 16)
        x = [Fraction(1)]
        for _ in range(29):
            x.append(min(Fraction(2), x[-1] * 41 / 40))
        table = plans[-1]
        for i, j, lo, hi in D["intervals"]:
            for r, (a, b) in enumerate(pairwise(x)):
                for s, (c, d) in enumerate(pairwise(x)):
                    if table[i][r] == table[j][s]:
                        self.assertTrue(c / b > Fraction(hi) or d / a < Fraction(lo))
