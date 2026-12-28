"""Brute-force the first fifteen-step triple of hidden faces."""

import json
import unittest
from itertools import combinations
from pathlib import Path

from composition.fiftyfive._motionmenus import faces
from composition.fiftysix.jointreader import SHARED
from composition.fiftysix.trianglebank import THREE
from composition.liv_pilot.punctures import spatial
from test_composition56_trianglebank import histories, readings


def edges(word):
    return spatial(tuple({"E": 1, "N": 3, "D": 6}[c] for c in word))


class TestBoth(unittest.TestCase):
    def test_face(self):
        E = edges("DDDDNNEEDNENNEE")
        X = list(histories(E))
        self.assertEqual(len(X), 2)
        F = sorted(
            sorted(i for i in range(1, 151) if x >> (i - 1) & 1) for x in faces(5, E)
        )
        self.assertEqual(F, [[126, 127, 128, 129], [130], [135, 136, 137]])
        for i in range(4):
            for groups in combinations(F, i):
                self.assertEqual(readings(X, [q[0] for q in groups], True), i == 3)
        self.assertFalse(any(readings(X, M, True) for M in THREE))
        self.assertTrue(all(readings(X, SHARED[1], f) for f in [False, True]))

    def test_both(self):
        table = json.loads(
            (
                Path(__file__).parent / "artifacts/campaign56/jointreader.json"
            ).read_text()
        )
        self.assertEqual(table["triple"], SHARED)
        a = table["fifteen"]
        self.assertEqual(a["based"], [498414, 106947, 151395, 0])
        self.assertEqual(a["free"], [502308, 104130, 150318, 0])
        self.assertEqual(a["joint"], a["based"])
        for k, shift in [("nine", 2), ("twelve", 182), ("fifteen", 0)]:
            control = table[k]
            self.assertEqual(control["failures"], 0)
            self.assertEqual(control["based"][0] - control["joint"][0], shift)
