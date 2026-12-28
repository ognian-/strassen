"""Pay the recorded two-visit installations using literal scalar replies."""

from collections import Counter
from itertools import combinations
from unittest import TestCase

import numpy as np

from composition.fiftyfour.common import past
from composition.fiftysix.offsettour import data, obligations


class Offsets(TestCase):
    def test_tied(self):
        A = np.array([[0, 1, 2], [0, 2, 1], [0, 3, 2], [1, 1, 2], [1, 1, 3]])
        self.assertEqual(obligations(A, [[0, 1, 2], [3, 4]]), [2, 4])

    def test_installs(self):
        A, names, ties = data(past(56, "nocolumn"))
        rows = past(56, "offsettour")
        tests = rows["table"]
        for r in tests:
            j = r["start"]
            groups = {}
            for i, a in enumerate(A[:, j].tolist()):
                groups.setdefault(a, []).append(i)
            J = r["install"]
            self.assertIn(j, J)
            t = Counter()
            charge = len(A) * (len(groups) - 1).bit_length()
            for g in groups.values():
                if len(g) > 1:
                    k = next(i for i in J if len({A[z, i] for z in g}) == len(g))
                    t[k] += len(g)
                    charge += len(g) * (len(g) - 1).bit_length()
            self.assertEqual(sorted(t.items()), list(map(tuple, r["traffic"])))
            paid = sum(ties[k] for k in J)
            self.assertEqual(
                r["price"],
                [
                    len(J),
                    paid,
                    len(J) * (2092 * 208 + 13) + 193 * paid,
                    2092 + sum(t.values()),
                    charge,
                ],
            )
        pts = [tuple(r["price"][2:]) for r in tests]
        F = {tuple(p) for p, j in rows["frontier"]}
        self.assertTrue(
            all(
                any(all(a <= b for a, b in zip(u, v, strict=True)) for u in F)
                for v in pts
            )
        )
        for x, y in combinations(F, 2):
            self.assertTrue(any(a < b for a, b in zip(x, y, strict=True)))
            self.assertTrue(any(a > b for a, b in zip(x, y, strict=True)))
        self.assertEqual(len(names), 2092)

    def test_radius(self):
        prev = past(55, "lastcolumn")
        cost = past(56, "offsettour")
        J = prev["fixed"]["addresses"]
        self.assertEqual(cost["banks"][0], J)
        self.assertTrue(cost["existing"][0])
        for r in cost["table"]:
            self.assertGreaterEqual(r["price"][2], prev["fixed"]["storage"])
            self.assertGreaterEqual(r["groups"][2], 2)
            if r["groups"][2] == 2:
                self.assertEqual(r["survive"], [r["start"] in B for B in cost["banks"]])

    def test_frontier_lower(self):
        # For each efficient start, independent CNF exclusions for one fewer
        # address and for one fewer exceptional slot at the advertised size.
        from pysat.card import CardEnc
        from pysat.solvers import Cadical195

        A, _, ties = data(past(56, "nocolumn"))
        rows = past(56, "offsettour")
        W = A.shape[1]
        for (cost, visits, replies), first in rows["frontier"]:
            (first,) = first
            groups = {}
            for i, v in enumerate(A[:, first].tolist()):
                groups.setdefault(v, []).append(i)
            H = [[first + 1]]
            for g in groups.values():
                if len(g) > 1:
                    H.append(
                        [j + 1 for j in range(W) if len({A[z, j] for z in g}) == len(g)]
                    )
            k, e = next(t["price"][:2] for t in rows["table"] if t["start"] == first)
            for d in (0, 1):
                F = CardEnc.atmost(list(range(1, W + 1)), k - 1 + d, top_id=W)
                with Cadical195(bootstrap_with=H + F.clauses) as s:
                    if d:
                        flags = []
                        for i, q in enumerate(ties, 1):
                            for _ in range(q):
                                flags.append(F.nv + 1 + len(flags))
                                s.add_clause([-i, flags[-1]])
                        s.append_formula(CardEnc.atmost(flags, e - 1).clauses)
                    self.assertFalse(s.solve())
            feasible = [
                r["start"]
                for r in rows["table"]
                if r["price"][2] <= cost and r["price"][3] <= visits
            ]
            self.assertEqual(feasible, [first])
            self.assertGreaterEqual(replies, 11 * 2092)
