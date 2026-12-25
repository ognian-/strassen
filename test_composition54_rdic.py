from collections import Counter
from itertools import combinations, product
from random import Random
from unittest import TestCase

from composition.fiftyfour._rdic import counts, improve, packed, patches
from composition.fiftyfour.common import past
from composition.fiftyfour.rdic import pay


class Addresses(TestCase):
    def test_colouring(self):
        R = Random(154)
        for _ in range(120):
            n = R.randrange(3, 8)
            m = R.randrange(2, 5)
            colors = {i: R.randrange(m) for i in range(n)}
            groups = [tuple(R.randrange(16) for _ in range(4)) for i in range(n)]
            adj = [[] for i in range(n)]
            edges = [
                (i, j)
                for i, j in combinations(range(n), 2)
                if colors[i] != colors[j] and R.randrange(3)
            ]
            for i, j in edges:
                adj[i].append(j)
                adj[j].append(i)
            c = improve(groups, adj, colors)
            self.assertTrue(all(c[i] != c[j] for i, j in edges))
            optimum = min(
                sum(counts(packed(groups, dict(enumerate(t)))))
                for t in product(range(max(colors.values()) + 1), repeat=n)
                if not t[0] and all(t[i] != t[j] for i, j in edges)
            )
            self.assertEqual(optimum, sum(counts(packed(groups, c))))
            for p in patches(adj, c):
                z = c | dict(p)
                self.assertTrue(all(z[i] != z[j] for i, j in edges))

    def test_outage_math(self):
        for charges in product(range(3), repeat=5):
            for i, j in ((0, 1), (4, 2), (1, 3)):
                r = pay({"choices": [i, j], "cut": 5}, charges)
                self.assertEqual(
                    dict(r["withdrawals"]),
                    Counter(
                        charges[j if k == i else i]
                        - min(charges[:k] + charges[k + 1 :])
                        for k in range(5)
                    ),
                )

    def test_components(self):
        d = past(54, "sourcegroups")["groups"]
        self.assertEqual(sorted(len(g["group"]) for g in d), [1] * 5 + [2, 3, 3, 6, 8])
        self.assertEqual(len(set.union(*(set(g["group"]) for g in d))), 27)
        self.assertEqual(
            sum(g["addresses"] for g in d),
            sum(x[2] for x in past(53, "addressesrd")["active"]),
        )
        rows = past(54, "shortlist")
        self.assertEqual(rows["last"], 62)
        self.assertEqual(sum(m for s, m in rows["historical_failure"]), 5)
        self.assertEqual(sum(bool(o) for s, b, r, n, m, o in rows["rankings"]), 1)
        full = past(54, "rdic")["cases"]
        self.assertEqual(sum(r["panels"][-1]["cut"] for r in full), 518272)
        for rec in full:
            masks = [
                next(
                    t
                    for t in g["cases"]
                    if set(t[0]) == set(g["group"]) & set(rec["selected"])
                )
                for g in d
            ]
            self.assertEqual(
                [sum(t[j] for t in masks) for j in (1, 2, 3)],
                [rec["panels"][0]["scan"], rec["extra"], rec["baseline"]],
            )
            self.assertEqual(
                [q["bill"] for q in rec["panels"]], [rec["baseline"] - 2] * 3
            )

    def test_actual_bills(self):
        rows = past(54, "pairpatch")
        for tag, n, b, d in rows:
            self.assertEqual(sum(k for a, k in d["all"]), n * (n - 1) // 2)
            self.assertEqual(
                sum(k for a, k in d["error"]), sum(k for a, k in d["spectrum"])
            )
            for e, (z, x, y, i, j), p, t in d["examples"]:
                self.assertEqual(e, z - x - y)
                self.assertEqual(z, sum(q[1] for q in t))
        self.assertEqual(
            past(54, "rdcheck")["actual"], [[44931, q] for q in [35, 91, 86, 108]]
        )
