"""Independent controls for the Campaign XVII scope assessment."""

import json
from itertools import combinations, permutations
from string import ascii_lowercase
from unittest import TestCase

from composition import schedule_pilot as pilot
from composition.parsimony import clades, graph as legal_graph
from composition.residuals import constraints, graph, replay
from composition.six.steiner import tree


class ScheduleTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.saved = json.loads((pilot.ARCHIVE / "campaign17/schedule_pilot.json").read_text())

    def test_archive(self):
        self.assertEqual(self.saved, json.loads(pilot.report_json(pilot.run())))
        self.assertEqual([v["core"] for v in self.saved["balanced"]], [20, 22])
        self.assertEqual([v["restored"] for v in self.saved["balanced"]], [28, 30])

    def test_synthetic(self):
        a, b = self.saved["synthetic"]
        for key in ["histogram", "through_pairs", "prices"]:
            self.assertEqual(a[key], b[key])
        self.assertEqual(a["prices"], {"14": 6, "15": 18})
        self.assertEqual((a["triple"], b["triple"]), ([2, -8, 12], [1, 0, 6]))
        self.assertFalse(any(order in b["orders"] for order in a["orders"]))

    def test_jones(self):
        a, b = pilot.populations()
        db = self.saved["jones"]
        self.assertEqual((db["groups"], db["projected_cells"]), (35, 159400))
        g, roots, output = graph()
        for rows in (a, b):
            self.assertEqual(len(set(rows)), 7)
            for row in rows:
                vals = g.run(dict(zip(ascii_lowercase, row)))
                self.assertEqual(tuple(vals[i] for i in roots), constraints(row))
                self.assertLessEqual(vals[output], 0)
        x, y, z = db["batches"]
        self.assertEqual(x["through_pairs"], y["through_pairs"])
        self.assertEqual(x["histogram"], y["histogram"])
        self.assertEqual((x["triple"], y["triple"]), ([1, -5, 6], [0, 3, 0]))
        self.assertEqual([w["best"] for w in (x, y, z)], [11, 11, 23])
        self.assertEqual([w["nodes"] for w in (x, y, z)], [103, 113, 228])
        # Moving an always-passing test behind all rejections can only save work.
        for batch, record in zip((a, b, a + b), (x, y, z), strict=True):
            scores = {}
            for order in permutations(pilot.ACTIVE):
                ids = [i - 1 for i in order]
                scores[order] = sum(
                    replay(g, roots, dict(zip(ascii_lowercase, r)), ids)[1] for r in batch
                )
            self.assertEqual(min(scores.values()), record["nodes"])
            self.assertEqual(
                [list(o) for o, c in scores.items() if c == record["nodes"]],
                record["orders"] if record != z else [[8, 4, 5, 11]],
            )

    def test_weights(self):
        for field in ("width", "calibrated"):
            a, b, c, d = [v[field] for v in self.saved["widths"]]
            self.assertLess(a, b)
            self.assertEqual(b, d)
            self.assertLess(d, c)
        # Three private nodes and one common node. Include a passing tuple.
        self.assertEqual(
            pilot.projected(([2, 4, 2], [9, 10, 12], [[1, 2, 3, 4], [2, 4, 6, 8], [1, 3, 5, 7]])),
            (4, 13),
        )

    def test_messages(self):
        t = self.saved["trees"]
        self.assertEqual(
            (t["placements"], t["classes"], t["pairs"]), (11040, {"2": 206, "4": 12}, 278)
        )
        m = t["measurements"]
        ds = m["differences"]
        self.assertEqual(len(ds), 20)
        for i, j in combinations(range(56), 2):
            self.assertTrue(any(not d & (1 << i | 1 << j) for d in ds))
        self.assertEqual(len(m["raw"]), 3)
        self.assertEqual(len(m["parity"]), 2)
        for d in ds:
            self.assertTrue(any(d >> i & 1 for i in m["raw"]))
            self.assertTrue(any(sum(d >> i & 1 for i in group) % 2 for group in m["parity"]))

    def test_connected_search(self):
        edges = legal_graph(4, clades(((0, 1), (2, 3)))[:-1])
        for mask in range(128):
            ts = [i + 1 for i in range(7) if mask >> i & 1]
            price = len(tree(edges, ts))
            self.assertTrue(pilot.fits(edges, ts, price))
            self.assertFalse(pilot.fits(edges, ts, price - 1))

    def test_common_example(self):
        # Exhaust the two extra vertices directly, independently of the frontier search.
        shape = ((0, 1), ((2, 3), (4, (5, (6, 7)))))
        edges = legal_graph(8, clades(shape)[:-1])
        a, b = self.saved["trees"]["examples"]
        terminals = {0, *a["targets"], *b["targets"]}
        self.assertEqual(len(terminals), 13)
        self.assertEqual([len(x["changes"]) for x in (a, b)], [14, 14])
        for i, j in combinations(set(range(128)) - terminals, 2):
            allowed = terminals | {i, j}
            seen = {0}
            todo = [0]
            while todo:
                for y in edges[todo.pop()]:
                    if y in allowed and y not in seen:
                        seen.add(y)
                        todo.append(y)
            self.assertFalse(terminals <= seen)
