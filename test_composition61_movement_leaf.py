"""Recheck the comparison volumes and every full-leaf debit."""

from itertools import combinations
from unittest import TestCase

from composition.fiftyseven.rightsets import read
from composition.sixtyone import movement_guard as g


class FullLeaf(TestCase):
    def test_guard(self):
        r = read("movement_guard", 61)
        self.assertEqual(len(r["tests"]), 24)
        self.assertEqual(sum(row[0][1] for row in r["tests"]), 1368)
        self.assertEqual(sum(n for _, n in r["hist"]), 72)
        self.assertEqual(8 * r["orders"], r["pilot"])
        base = g.closure(map(tuple, g.pilot()[-2]))
        triples = g.PREFIX | {g.EXTRA}
        self.assertEqual(
            sorted(g.closure(base | triples) - base), list(map(tuple, r["edge"]))
        )
        for x in triples:
            self.assertNotIn(x, g.closure(base | (triples - {x})))
        passing = []
        for a, b in combinations(range(17), 2):
            order = g.LABELS.copy()
            order[a], order[b] = order[b], order[a]
            if all(order[i - 50] < order[j - 50] for i, j in base | triples):
                passing.append([a + 50, b + 50])
        self.assertEqual(passing, r["screen"])

    def test_bills(self):
        x = read("movement_leaf", 61)
        installed = x["prices"]
        self.assertEqual(len(installed), 13)
        total = installed[0]["bill"]
        for z in installed:
            hist = z["hist"]
            self.assertEqual(sum(n for _, n in hist), 5886)
            direct = [sum(t[i] * n for t, n in hist) for i in [0, 1]]
            self.assertEqual(z["delta"], direct)
            self.assertEqual(z["gain"], total - z["bill"])
            self.assertEqual(
                z["bill"], x["common"] + 48 + sum(z["charges"][:2]) + 1000 * sum(direct)
            )
        self.assertEqual(installed[2]["gain"], 23685)
        self.assertLessEqual(x["oracle_lower"], x["fixed"][1][0])
        for i, sizes, count, a, b in x["questions"]:
            self.assertEqual(sum(sizes), 5886)
            self.assertGreater(count, 0)
            self.assertLessEqual(a[0], b[0])
            self.assertEqual(b[-1], 1)
            for price, o, p, w, _ in (a, b):
                self.assertEqual(price, x["common"] + w + 5886 + 48 * (1 + (o != p)))

    def test_follow(self):
        data = read("movement_follow", 61)
        self.assertEqual(len(data["lower"]), 46)
        self.assertEqual(data["best"], min(data["lower"]))
        self.assertEqual(data["best"][:2], [14877, 27])
        self.assertEqual(min(data["fixed"]), 14922)
        self.assertEqual(data["margin"], 3)
        for bound, _, nodes in data["lower"]:
            self.assertEqual(sum(r[0] for r in nodes), 5886)
            self.assertEqual(bound, 5886 + sum(min(r[1:3]) for r in nodes))
            for n, constant, relaxed, _, k, yes, no in nodes:
                self.assertGreaterEqual(constant, 0)
                self.assertTrue(0 < k < n)
                self.assertEqual(relaxed, n + min(k, yes) + min(n - k, no))
