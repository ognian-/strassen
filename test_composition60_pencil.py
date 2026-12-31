"""Independent spot tests on chamber walls, calibration and integral resolution."""

import json
import unittest
from itertools import product
from math import comb
from pathlib import Path

import numpy as np

from composition.sixty import fitting, pencil

ROOT = Path(__file__).parent / "artifacts/campaign60"


class Arithmetic(unittest.TestCase):
    def test_derivation(self):
        for i, j, c in product(range(4), repeat=3):
            _, _, _, actual, formal, h = pencil.descent(i, j, c)
            self.assertEqual(formal == actual, i * j == 0)
            for k, val in enumerate(h):
                self.assertEqual(
                    val,
                    comb(i + j + c, k) - comb(i + c, k) - comb(j + c, k) + comb(c, k),
                )
        self.assertEqual(
            pencil.descent(2, 2, 0)[3:5], [[2, 4, 2, 0, 0], [2, 8, 10, 5, 1]]
        )

    def test_masks(self):
        U = pencil.table()
        self.assertEqual([pencil.modrank(sum(U[:i]), 2) for i in [2, 4]], [4, 2])
        d = json.loads((ROOT / "pencil.json").read_text())
        self.assertEqual(pencil.classes(U), d["blocks"])
        self.assertEqual(d["comparison"], [4, 4, 1])
        for a, v, ids in d["masks"]:
            z = 4 - a.bit_count()
            self.assertEqual(v, [8 + 8 * (z == 4)] + [1 + comb(z, 2) + (z == 4)] * 4)
            self.assertEqual(len(ids), 4 if z >= 3 else int(z == 2))
        self.assertEqual(d["integral"], [16, 40, 52, 44, 21, 4])
        self.assertEqual(d["linear"]["pairs"][0][1], [8, 4, 1, 0, 0])
        self.assertTrue(np.all(U[1] @ U[2] + U[2] @ U[1] == 0))

    def test_chambers(self):
        d = json.loads((ROOT / "fitting.json").read_text())
        for k, (report, h, wall) in enumerate(d["strata"], 1):
            self.assertEqual(h, fitting.embedded(k))
            self.assertEqual(sum(m for _, m in wall[2]), 72)
            self.assertEqual(len(report["marked"]), report["ranks"][1])
            self.assertEqual(
                sum(x * (-1) ** i for i, x in enumerate(report["ranks"])), 0
            )
            for i, *e, num in report["degrees"]:
                self.assertEqual(sum(e), 7 - k + i)
                self.assertGreater(num, 0)
        self.assertEqual(d["strata"][0][0]["price"], [1, 8])
        self.assertEqual(d["strata"][2][0]["price"], [2, 8])

    def test_thresholds(self):
        plans = json.loads((ROOT / "fitting.json").read_text())["contacts"]
        for n in plans:
            for t in (0, 1):
                _, _, (clean, lost) = plans[n][t][0]
                for keep in [
                    clean,
                    *[lost[:j] + lost[j + 1 :] for j in range(len(lost))],
                ]:
                    found = set()
                    for x in product((0, 3, 8, 47, 99), repeat=4):
                        obs = tuple(fitting.read(x, a, n) for a in [15, *keep])
                        if t:
                            obs += (tuple(sorted(x)),)
                        self.assertNotIn(obs, found)
                        found.add(obs)
        self.assertEqual([c[0] for c in plans["xor"][0]], [2, 3, 3])
        self.assertEqual([c[0] for c in plans["xor"][1]], [2, 2, 2])
