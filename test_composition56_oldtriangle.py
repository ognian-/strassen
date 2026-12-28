"""Independent SAT controls for the terminal-color census."""

import unittest
from itertools import product

from pysat.solvers import Cadical195

from composition.fiftyfour.common import past


def paint(edges, t=()):
    def var(i, x):
        return 3 * i + x + 1

    with Cadical195() as s:
        for i in range(15):
            s.add_clause([var(i, c) for c in range(3)])
        for i, j in edges:
            for c in range(3):
                s.add_clause([-var(i, c), -var(j, c)])
        return s.solve(assumptions=[var(i, x) for i, x in enumerate(t)])


class Old(unittest.TestCase):
    def test_saturated(self):
        missing = (
            [5, 9, 10],
            [6, 7, 11],
            [8, 12, 13],
            [5, 6, 9, 12],
            [7, 8, 10, 11],
            [13],
            [9, 10],
            [10, 12],
            [9, 11, 13],
        )
        near = [(i, j) for i, row in enumerate(missing) for j in row]
        self.assertEqual(
            {a for a in product(range(3), repeat=3) if paint(near, a)},
            {a for a in product(range(3), repeat=3) if len(set(a)) != 2},
        )
        for edge in near:
            self.assertTrue(paint([u for u in near if u != edge], (0, 1, 2)))

    def test_images(self):
        p = past(56, "oldtriangle")
        self.assertEqual(len(p["types"]), 3)
        seen = set()
        for sizes, rows in p["planted"]:
            for P, i, m in rows:
                G = p["types"][i]["answers"][0]["response"]["paid"]
                self.assertEqual(sorted(m), list(range(14)))
                self.assertEqual(sorted(m[:3]), [0, 1, 2])
                self.assertEqual(sorted(sorted((m[a], m[b])) for a, b in P), sorted(G))
                seen.add(i)
        self.assertEqual(len(seen), 3)

    def test_splits(self):
        for r in past(56, "oldtriangle")["types"]:
            P = r["answers"][0]["response"]["paid"]
            self.assertEqual(
                {a for a in product(range(3), repeat=3) if paint(P, a)},
                {(i, i, i) for i in range(3)},
            )
            for row in r["answers"]:
                x = row["response"]
                F = x["free"]
                for i, w in enumerate(x["deletions"]):
                    self.assertEqual(
                        [j for j, (a, b) in enumerate(P + F) if w[a] == w[b]], [i]
                    )
                for i, (nbr, _, bad) in enumerate(x["splits"]):
                    for m in range(1, 1 << len(nbr)):
                        edges = []
                        for a, b in P:
                            if a == i and m >> nbr.index(b) & 1:
                                a = 14
                            if b == i and m >> nbr.index(a) & 1:
                                b = 14
                            edges.append((a, b))
                        self.assertEqual(paint(edges + F), m not in bad)
                    self.assertEqual(
                        bad, [] if len(F) == 1 and i in F[0] else [(1 << len(nbr)) - 1]
                    )
