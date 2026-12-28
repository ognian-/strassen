import json
from collections import Counter
from pathlib import Path
from unittest import TestCase

from sympy import Matrix

from composition.fiftysix import highroute as q


class Recovery(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.info = json.loads(Path("artifacts/campaign56/highroute.json").read_text())
        cls.rows = q.it.setup(8)[3]

    def test_detector(self):
        missing = self.info["repair"]["residue"]
        self.assertEqual(
            [j for j, v in enumerate(missing, 1) if v], [12, 13, 16, 19, 22, 27, 28, 29]
        )
        H = Matrix([v for _, v, _, _ in q.it.walk(8, self.rows, q.FIRST) if any(v)])
        self.assertEqual(abs(H.det()), 2)
        self.assertEqual({y % 2 for y in H * Matrix(missing)}, {0})

    def test_late(self):
        p = q.FIRST
        records = [(s, r) for s, r, _, _ in q.it.walk(8, self.rows, p)]
        choices = Counter()
        for i in range(15):
            for j in range(15):
                short = list(q.it.walk(8, self.rows, p + [i, j]))
                self.assertEqual(records, [(s, r) for s, r, _, _ in short[:-2]])
                if max(short[-2][0], short[-1][0]) > 13:
                    continue
                for d in (1, 2):
                    choices[d] += q.hit(
                        short[len(p) + d - 1][1], self.info["repair"]["residue"]
                    )
        self.assertEqual(choices[1], 0)
        self.assertGreater(choices[2], 0)
        self.assertEqual(self.info["repair"]["terminal"]["extra"], [2, 3])

    def test_redesign(self):
        k, _, _, suffix = self.info["prefix"][-1]
        self.assertEqual(k, 28)
        self.assertEqual(suffix, [4, 3, 1, 2, 10])
        W = q.FIRST[:k] + suffix
        moves = list(q.it.walk(8, self.rows, W))
        self.assertEqual(max(z[0] for z in moves), 13)
        H = Matrix([moves[t][1] for t in self.info["redesign"][1]])
        self.assertEqual(abs(H.det()), 1)

    def test_radius(self):
        self.assertEqual([len(q.UNIT[k]) for k in (12, 13, 14)], [34, 33, 32])
        for r, w in q.UNIT.items():
            seq = list(q.it.walk(8, self.rows, w))
            self.assertEqual(max(z[0] for z in seq), r)
            minor = Matrix([seq[t][1] for t in self.info["integral"][str(r)]["pivots"]])
            self.assertEqual(abs(minor.det()), 1)

    def test_seams(self):
        census = self.info["census"]
        roots = census["roots"]
        self.assertEqual(self.info["visited"], 710420)
        self.assertEqual(len(roots), 8)
        words = q.complete_orders(roots, self.rows)
        self.assertEqual(len(words), 384)
        physical = {w for u in words for w in q.rotations(u)}
        self.assertEqual(len(physical), 2688)
        self.assertIn(tuple(q.FIRST), physical)
        for word in physical:
            self.assertTrue(all(0 <= i < 15 for i in word))
        for w in roots:
            line = list(q.rotations(w))
            self.assertEqual(len(line), 7)
            H = Matrix([r for _, r, _, _ in q.it.walk(8, self.rows, line[0]) if any(r)])
            self.assertEqual(H.shape, (30, 30))
            self.assertEqual(abs(H.det(method="domain-ge")), 2)
            self.assertEqual(
                {y % 2 for y in H * Matrix(self.info["repair"]["residue"])}, {0}
            )

    def test_disclosure(self):
        x = self.info["census"]
        self.assertEqual(x["across_cuts"], [[2, 2, 2, 7, 384]])
        self.assertEqual(x["directions"], 1)
        self.assertEqual(x["line"], [[2, 2, 2688]])
        self.assertEqual(
            [v[:3] for v in x["disclosure"]],
            [[31, 14, 0], [30, 14, 0], [29, 14, 0], [28, 14, 14]],
        )
        self.assertFalse(self.info["repair"]["edits"])
        self.assertEqual(x["missing"][0][:2], [self.info["repair"]["residue"], 2688])
        self.assertEqual(x["common_count"], 49)
        self.assertEqual(x["signatures"], 1)
        self.assertEqual(self.info["repair"]["origin"][0], 6)
