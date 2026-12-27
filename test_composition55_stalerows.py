"""Enumerate raw transcripts and binary hint distance independently."""

import json
from collections import defaultdict
from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path
from unittest import TestCase

from composition.fiftyfive.stalerows import G, roots
from composition.fiftyfour._refresh import curves


def data():
    archive = Path(__file__).parent / "artifacts"
    return json.loads((archive / "campaign55/stalerows.json").read_text())


class FirstRefresh(TestCase):
    def test_histories(self):
        for S in (1, 3, 7, 15):
            for counts in product(range(3), repeat=2):
                counts = (*counts, 0, 1)
                got = defaultdict(set)
                for g in G:
                    for m in (0, 1, 2, 4, 8):
                        if m & ~S:
                            continue
                        replies = tuple(
                            g >> i & 1 for i, c in enumerate(counts) for _ in range(c)
                        )
                        for loss in range(-1, len(replies)):
                            word = tuple(z ^ (i == loss) for i, z in enumerate(replies))
                            got[g ^ m, word].add((g, loss == -1))
                wanted = {
                    (
                        sum({1 << g for g, _ in states}),
                        sum({1 << g for g, b in states if b}),
                    )
                    for states in got.values()
                }
                self.assertEqual(roots(S, counts, True), wanted)

    def test_three_or_five(self):
        for n in range(5):
            menu = [z for z in range(2**n) if z.bit_count() >= 3]
            self.assertFalse(
                any((a ^ b).bit_count() >= 3 for a, b in combinations(menu, 2))
            )
        code = (0, 28, 19, 15)
        self.assertTrue(all((a ^ b).bit_count() >= 3 for a, b in combinations(code, 2)))

    def test_decisions(self):
        for row in data()["curves"]:
            adaptive = curves(row["verified"], row["unit"])
            for p in (
                Q(0),
                Q(1, 4),
                Q(1, 2),
                Q(3, 4),
                Q(1),
                Q(4, 3),
                Q(3, 2),
                Q(7, 4),
                2,
                3,
                4,
            ):
                a, b = [(v, w) for z, v, w in adaptive if z <= p][-1]
                for command in ("one", "batch"):
                    valid = set()
                    for S, points in row["costs"].items():
                        if any(
                            v + p * n <= a + p * b
                            for n, v, _ in points
                            if command == "batch" or n <= 1
                        ):
                            valid.add(int(S))
                    label = [record for record in row[command] if Q(record[0]) <= p][-1]
                    size, noisy, cut = label[1 if Q(label[0]) == p else 2]
                    if not size:
                        self.assertIn(15, valid)
                    if size == 1:
                        self.assertTrue(
                            cut in valid and 15 - cut in valid and 15 not in valid
                        )
                    if size == 2:
                        self.assertEqual(valid, {1, 2, 4, 8})
                    if size < 0:
                        self.assertFalse(valid)
                    self.assertEqual(
                        noisy,
                        {-1: -1, 0: 0, 1: 2 if {7, 11, 13, 14} <= valid else 3, 2: 5}[
                            size
                        ],
                    )
