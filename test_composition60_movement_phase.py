"""Independent checks for the loss and recovery of a phase reference."""

import json
from itertools import combinations, pairwise
from pathlib import Path
from unittest import TestCase

from composition.sixty import movement_phase as p


class Marked(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(
            Path("artifacts/campaign60/movement_phase.json").read_text()
        )

    def test_zero(self):
        for w, sets in self.data["fresh"]["regular"]:
            for M, expected in zip(p.quartet(), sets, strict=True):
                a, b, c, d = p.times(M, p.matrix(w))
                self.assertEqual(
                    expected,
                    [
                        j
                        for j, (u, v) in enumerate(p.DIRS)
                        if (c * u * u + (d - a) * u * v - b * v * v) % 13 == 0
                    ],
                )
        self.assertEqual(self.data["fresh"]["queries"], [3 * e + 2 for e in range(7)])
        self.assertEqual(self.data["fresh"]["crossings"], [8 * e + 6 for e in range(7)])

    def test_candidates(self):
        b = p.ratio(p.quartet())
        for i, j in combinations([0, 1, 2, 4, 11], 2):
            self.assertEqual(len(set(b[i][j])), 4)
        self.assertEqual(p.large_lies(p.quartet())["open"], [(4, 11)])
        for _, _, won, _ in p.four_lies(p.quartet())["order"]:
            self.assertFalse(won)
        self.assertEqual([v["states"] for v in self.data["closures"]], [1987, 9280])

    def test_real_cuts(self):
        R = p.records()
        for field, item in enumerate(self.data["eight"]):
            self.assertEqual([v["cost"] for v in item["feedback"]], [3, 4, 5])
            self.assertEqual(
                [v["cost"] for v in item["fixed"]], [3, 5, 5 + field, 4 + field]
            )
            for w, (s, t) in zip(
                item["fixed"], [(0, 0), (1, 0), (0, 2), (0, 1)], strict=True
            ):
                for a, b in combinations(R, 2):
                    if a[field] == b[field]:
                        continue
                    for cols in combinations(w["word"], len(w["word"]) - t):
                        scores = [(a[-1][j], b[-1][j]) for j in cols]
                        if any(bool(x) != bool(y) for x, y in scores):
                            continue
                        q = [x * pow(y, -1, 17) % 17 for x, y in scores if x * y]
                        self.assertGreater(sum(x != y for x, y in pairwise(q)), 2 * s)
