"""Small exhaustive codes and independent cell and register audits."""

import json
import unittest
from itertools import combinations_with_replacement
from pathlib import Path

from composition.fiftyfive._peakcheck import dag, tables
from composition.fiftyfive._sixlabels import goal, words


def read():
    return json.loads(
        (Path(__file__).parent / "artifacts/campaign55/sixpairs.json").read_text()
    )


class SixPairs(unittest.TestCase):
    def test_code_multisets(self):
        for low in ([1, 1, 1], [1, 1, 2, 2, 2, 1, 1], [1, 2, 3, 2, 2, 1, 2]):
            direct = [
                list(v)
                for v in combinations_with_replacement(range(1, len(low) + 1), 5)
                if all(
                    sum((u & j).bit_count() % 2 for u in v) >= k
                    for j, k in enumerate(low, 1)
                )
            ]
            self.assertEqual(sorted(words(low, 5)), direct)

    def test_gates(self):
        self.assertEqual(len(list(tables([7], 1))), 3)
        # Either pair can also be formed from 7 after the other pair.
        self.assertEqual(len(list(tables([3, 5, 7], 0))), 4)

    def test_cells(self):
        for _, _, _, w, _ in read()["words"]:
            for j, q in enumerate(goal):
                for k in range(81):
                    c = sum(
                        (a >> j & 1) * (b >> (k // 9) & 1) * (z >> (k % 9) & 1)
                        for a, b, z in w
                    )
                    self.assertEqual(c % 2, q >> k & 1)

    def test_registers(self):
        obj = read()
        self.assertEqual(sum(a * b for _, a, b, c in obj["excluded"] if not c), 992000)
        for i, _, peak, scripts, path, assigned in obj["physical"]:
            graph, _ = dag(obj["words"][i][3], scripts)
            live = {}
            self.assertEqual(max(assigned), peak)
            for gate, register in zip(path, assigned, strict=True):
                k = list(graph)[gate]
                for v in graph[k]:
                    self.assertIn(v, live.values())
                live[register] = k
