"""Independent request-level and local incidence checks for the LIX triangles."""

import json
import unittest
from itertools import combinations, product

from composition.campaign59 import ARCHIVE
from test_composition58_first import faces, plans


class Triangle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        u = frozenset("abcdef")
        L = list(map(frozenset, ("abc", "ade", "bdf")))
        cls.replies = {}
        req = [plans(u, L, c) for i in range(7) for c in faces(u, i)]
        for t in faces(u, 3):
            cls.replies["".join(sorted(t))] = [
                i for i, x in enumerate(req) if any(f.isdisjoint(t) for f in x)
            ]
        cls.planes = json.loads((ARCHIVE / "planes.json").read_text())

    def test_paths(self):
        for key in ("triangles", "triangle_reverse"):
            for record in json.loads((ARCHIVE / (key + ".json")).read_text()):
                self.replay(record)
        for record in self.planes["planes"] + self.planes["odd"]:
            if record["copies"] <= 3:
                self.replay(record)

    def replay(self, r):
        assert len(r["paths"]) == r["leaves"]
        self.assertEqual(len({tuple(p) for p, q in r["paths"]}), r["parents"])
        # Fix every first request and recursively intersect the eligible history masks.
        masks = [[0] * 64 for a in r["paths"][0][0]]
        for j, (p, q) in enumerate(r["paths"]):
            for i, (a, b) in enumerate(zip(p, q, strict=True)):
                self.assertTrue(len(set(a)) == 2 and set(a) < set(b))
                for u in self.replies[b]:
                    masks[i][u] |= 1 << j

        def visit(i, m):
            if not m:
                raise AssertionError
            if i == len(masks):
                return 1
            return sum(visit(i + 1, m & v) for v in masks[i])

        self.assertEqual(visit(0, (1 << r["leaves"]) - 1), 64 ** len(masks))

    def test_local(self):
        r, c = map(set, self.planes["partitions"])
        for t in r | c:
            self.assertEqual(
                sum(len(set(t) & set(s)) >= 2 for s in (c if t in r else r)), 2
            )
        self.assertEqual(sum(row[-1] for row in self.planes["exceptional"]), 68)
        # A disjoint pair of edges, one between regular letters, one including a defect.
        self.assertEqual(len(set("acd") & set("adf")), 2)
        self.assertEqual(len(set("abe") & set("bce")), 2)
        self.assertNotIn("bce", c | r)

    def test_active(self):
        for group in [self.planes["planes"], self.planes["odd"]]:
            for row in group:
                n = row["copies"]
                self.assertEqual(row["leaves"], 3**n + 1)
                self.assertEqual(row["parents"], row["leaves"] - row["assigned_pairs"])
        self.assertAlmostEqual(self.planes["excess_base"], 2.9567915434)

    def test_pure_private(self):
        # Minimum boxes on the A-exclusive ternary letters by direct transversal failure
        # and a five-word witness search fixing the first omitted vertex.
        raw = list(product(range(3), repeat=3))
        masks = [
            sum(
                1 << j
                for j, y in enumerate(raw)
                if all(u != v for u, v in zip(x, y, strict=True))
            )
            for x in raw
        ]

        def cover(c):
            z = 0
            for i in c:
                z |= masks[i]
            return z == (1 << 27) - 1

        self.assertFalse(any(cover((0,) + s) for s in combinations(range(1, 27), 3)))
        self.assertTrue(any(cover((0,) + s) for s in combinations(range(1, 27), 4)))
