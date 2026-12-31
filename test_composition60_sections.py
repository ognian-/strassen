"""Literal check of the minimal incompatible Jones families."""

import json
import unittest
from itertools import combinations
from math import comb
from pathlib import Path

from composition.sixty import sections as s


class JonesSections(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.experiment = json.loads(
            (Path(__file__).parent / "artifacts/campaign60/sections.json").read_text()
        )

    def test_suppressed(self):
        for p in (3, 4):
            self.assertEqual(self.experiment["initial"][p - 3], s.initial(p))
            Q = [set(T) for T in combinations(range(2 * p - 1), p - 1)]
            for state in combinations(range(2 * p), p):
                self.assertTrue(any(T <= set(state) for T in Q))
            for i, T in enumerate(Q):
                w = T | {2 * p - 1}
                self.assertEqual(sum(Z <= w for Z in Q), 1)
                self.assertEqual(
                    self.experiment["full"][p - 3][str(i)], s.state_mask(w)
                )

    def verify(self, p, roles, positive):
        private = set()
        for S in combinations(range(2 * p), p):
            replies = []
            for row in roles:
                a, b, c, d = (*([-1] if p == 3 else []), *row)
                replies.append((a == -1 or a in S) and (b in S or c in S and d in S))
            self.assertIn(not positive, replies)
            if replies.count(not positive) == 1:
                private.add(replies.index(not positive))
        self.assertEqual(private, set(range(len(roles))))

    def test_unions(self):
        eight = self.experiment["union_eight"]
        self.verify(4, eight["negative_21"], False)
        self.verify(
            3, [role for role, _ in self.experiment["union_six"]["positive_8"]], True
        )
        edges = [{0, 1}, {1, 2}, {3, 4}]
        alternate = []
        for t in combinations(range(7), 3):
            if any(z <= set(t) for z in edges):
                continue
            a, b = next((x, y) for x in t for y in range(7) if {x, y} in edges)
            alternate.append([a, b, *sorted(set(t) - {a})])
        self.assertEqual(len(alternate), 21)
        self.verify(4, alternate, False)

    def test_endpoints(self):
        self.assertEqual(self.experiment["union_six"], json.loads(json.dumps(s.six())))
        self.assertEqual(len(s.four_graphs()), 11)
        counts = self.experiment["union_eight"]["graph_counts"]
        self.assertEqual(sum(counts.values()), 11 * comb(19, 4))
        self.assertEqual(
            max(int(k.split("_")[-1]) for k in counts if k.startswith("touched_")), 21
        )

    def test_triangle_recurrence(self):
        t = {0: 0, 1: 0}
        for n in range(3, 7):
            t = {
                e: max(
                    t[e - d] + comb(d, 2) for d in range(2 * e // n + 1) if e - d in t
                )
                for e in range(comb(n, 2) + 1)
            }
        self.assertEqual(
            [t[15 - h + (2 * h) // 7] for h in range(9)],
            [20, 16, 13, 11, 11, 10, 10, 10, 7],
        )
