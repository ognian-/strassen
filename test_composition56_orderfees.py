"""Enumerate six marked edits and check each fee on the original program."""

import json
import unittest
from itertools import permutations
from pathlib import Path

from composition.fiftythree._cut import check, source

DATA = json.loads(
    (Path(__file__).parent / "artifacts/campaign56/orderfees.json").read_text()
)


class TestPaid(unittest.TestCase):
    def test_graph(self):
        for row in (DATA["single"], DATA["three"]):
            legal = set()
            for order in permutations(range(6)):
                filled = set()
                peak = 0
                for a in order:
                    filled.add(a)
                    peak = max(
                        peak,
                        sum([0, 2, 1][len({i, i + 1} & filled)] for i in [0, 2, 4]),
                    )
                if peak <= 4:
                    legal.add(order)
            self.assertEqual(len(legal), 144)
            for w in legal:
                self.assertEqual(w[-1] ^ w[-2], 1)
            swaps = set()
            for w in legal:
                for k in range(5):
                    if w[:k] + w[k : k + 2][::-1] + w[k + 2 :] in legal:
                        swaps.add(tuple(sorted(w[k : k + 2])))
            self.assertEqual(len(swaps), 15)
            self.assertEqual(row["read"], row["reserve"][0])
            self.assertEqual(row["reserve"][0]["components"], [[48, 3]])

    def test_masks(self):
        S, P = next(source())[2:]
        for j, key, m in [(6, "single", 1), (7, "three", 3)]:
            row = DATA[key]
            for mask in range(64):
                x, y = [t.copy() for t in row["initial"]]
                for i, (l, a, b, u, v) in enumerate(row["moves"]):
                    if mask >> i & 1:
                        for k in range(a, b + 1):
                            (x, y)[l][k] ^= 1 << u | 1 << v
                self.assertTrue(all(not q & ~z for z, q in zip(x, y, strict=True)))
                price = sum(check(S * m, l, P[j + 1], r) for l, r in enumerate([x, y]))
                expected = sum(
                    (2, 1)[q == 3] if q else 0
                    for q in [(mask >> j) & 3 for j in (0, 2, 4)]
                )
                self.assertEqual(price - sum(row["bills"]), expected)
