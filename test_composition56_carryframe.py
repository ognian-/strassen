"""Reconstruct fixed schedules from the documented response model."""

import json
import unittest
from itertools import combinations, pairwise

from composition.campaign56 import ARCHIVE
from composition.fiftysix.carryframe import columns, parity
from composition.lvi_pilot import pentagon as pent
from composition.lvi_pilot.guardlength import WORDS


class TestFrames(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ARCHIVE / "carryframe.json").read_text())

    def test_schedules(self):
        bits = pent.code(pent.table(), 1, 2, 4)
        for states, programs in self.data["cases"]:
            for d, starts in enumerate(programs, 1):
                for v, group in enumerate(starts):
                    for mode, plan in enumerate(group):
                        if not plan:
                            continue
                        p, n, paid, T = plan
                        self.assertEqual(len(states), len(T))
                        self.assertEqual(len(paid), p)
                        self.assertEqual(sum(bool(x) for x in T), n)
                        r = [self.data["routes"][d - 1][v][0]] + [
                            -x - 1 for x in T if x < 0
                        ]
                        if v == 2:
                            self.assertEqual(r[0], r[-1])
                        path = []
                        for i, j in pairwise(r):
                            self.assertIn((i - j) % 5, [1, 4])
                            path.append(i if (j - i) % 5 == 1 else j)
                        self.assertGreaterEqual(
                            min(
                                sum(a[j] != b[j] for j in path)
                                for a, b in combinations(bits, 2)
                            ),
                            d,
                        )
                        if mode:
                            self.assertGreaterEqual(
                                min(
                                    sum(parity(x, g) for x in T if x > 0)
                                    for g in range(1, 8)
                                ),
                                d,
                            )
                        for j, z in enumerate(T):
                            if j in paid:
                                continue
                            if z < 0:
                                self.assertTrue(states[j][0])
                            if z > 0:
                                self.assertTrue(
                                    states[j][2]
                                    if mode == 3
                                    else states[j][1] & (1 << (z - 1))
                                )

    def test_fold(self):
        h, k = [columns(w, 1)[-1] for w in WORDS]
        self.assertEqual(
            [i for i, (u, v) in enumerate(zip(h, k, strict=True), 1) if u == -v],
            [2, 3, 4, 5],
        )
        self.assertEqual(self.data["cases"][0][1][0][2][1][:2], [1, 8])
        self.assertEqual(self.data["cases"][1][1][2][2][1][:2], [0, 14])
        self.assertEqual(self.data["cases"][1][1][2][2][3][:2], [3, 14])
