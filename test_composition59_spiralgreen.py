"""Independent finite angular and cutoff checks."""

import json
from fractions import Fraction as Q
from pathlib import Path
from unittest import TestCase

import numpy as np

from composition.fiftynine.spiralgreen import axial, receiver

DATA = json.loads(
    (Path(__file__).parent / "artifacts/campaign59/spiralgreen.json").read_text()
)


class GreenTests(TestCase):
    def test_signed(self):
        for j in (3, 4, 6, 7):
            H = [1 / 16, 1 / 32, 1 / 64, 0.01, 0, 0]
            actual = np.mean(receiver(100, H, 0.025, j))
            other = np.mean(receiver(100, [-h for h in H], 0.025, j))
            self.assertEqual(abs(actual - other) > 1e-12, j == 3)

    def test_center(self):
        R = Q(1, 20)
        self.assertEqual(axial(81, [0] * 6, R), [(Q(80, 81) - R**2) ** 2 - R**4] * 3)

    def test_mismatch(self):
        p = DATA["geometry"]["pairs"]
        self.assertTrue(
            p["ellipse"][2] > 0 and p["shift_1"][2] > 0 and p["shift_3"][2] < 0
        )
        for t in DATA["platforms"].values():
            for x, y, z in t["cutoff"][:2]:
                self.assertGreater(abs(x - y), 1e-4)
                self.assertGreater(abs(x - z), 1e-4)
            self.assertEqual(t["cutoff"][2][:2], [0, 0])
            for row in t["clean"]:
                u, v = row[-1]
                self.assertLess(v, 0.25)
                self.assertLess(u, 0.6)
