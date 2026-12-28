import json
from collections import Counter
from itertools import combinations
from pathlib import Path
from unittest import TestCase

from sympy import Matrix

from composition.fiftysix import rebase as q


class Rebase(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.info = json.loads(Path("artifacts/campaign56/rebase.json").read_text())

    def test_rank(self):
        for v in (((1, 2), (0, 2), (1, 4)), ((2, 0), (0, 3), (3, 2)), ((1, 1), (3, 3))):
            a, b, c = q.invariants(v)
            self.assertEqual(Matrix(v).rank(), a)
            if a == 2:
                from math import gcd

                self.assertEqual(
                    c, gcd(*(int(Matrix(u).det()) for u in combinations(v, 2)))
                )
            else:
                self.assertIsNone(c)
            self.assertEqual(b, 1 + (c is not None and c % 2 == 1))

    def test_calendar(self):
        rank = []
        lost = []
        for trip in self.info["boards"]:
            t = trip["dates"]
            self.assertEqual(len(t), len(trip["word"]))
            self.assertEqual(len([v for v in t if v[-1] is not None]), 1)
            self.assertEqual(t[0][-1], 3 if len(rank) == 5 else 1)
            rank.append(max(v[1] for v in t[1:]))
            lost.append(sum(v[1] > v[2] for v in t))
            m = trip["m"]
            gates = set(range(2 * m)) - set(trip["word"])
            self.assertEqual(sorted(gates), trip["seams"])
            self.assertIn(2 * m - 1, gates)
        self.assertEqual(rank, [19, 19, 25, 26, 26, 23])
        self.assertEqual(lost, [4, 4, 20, 19, 18, 8])

    def test_height(self):
        for trip in self.info["boards"]:
            m = trip["m"]
            w = trip["word"]
            for i, (h, *_) in enumerate(trip["dates"]):
                a = list(range(2 * m))
                inv = [0]
                for j in w[i:] + w[:i]:
                    a[j], a[j + 1] = a[j + 1], a[j]
                    inv.append(sum(x > y for x, y in combinations(a, 2)))
                self.assertEqual(inv[-1], 0)
                self.assertEqual(max(inv), h)

    def test_moves(self):
        counts = Counter()
        for trip in self.info["boards"]:
            w = trip["word"]
            m = trip["m"]
            for kind, j, *_ in trip["edits"]:
                if kind == "braid":
                    self.assertEqual(w[j], w[j + 2])
                    self.assertEqual(abs(w[j] - w[j + 1]), 1)
                else:
                    gap = abs(w[j] - w[j + 1])
                    self.assertGreater(gap, 1)
                    self.assertEqual(gap == m, kind == "opposed")
                counts[kind] += 1
        self.assertEqual(counts, {"opposed": 30, "independent": 77, "braid": 16})

    def test_odd_index(self):
        # Exhibit a maximal minor and a matching rank drop, independently
        # of the Hermite calculation. Use just the geometric orbit columns.
        v = self.info["boards"][-1]
        z, X, _, _ = q.it.om.rows(8)
        rows = {q.it.om.mask(t): tuple(map(int, x)) for t, x in zip(z, X, strict=True)}
        H = [u for _, u, _, _ in q.it.walk(8, rows, v["word"])]
        for p, r in [(2, 30), (3, 29)]:
            basis = {}
            indices = []
            for j, u in enumerate(H):
                u = [x % p for x in u]
                while any(u):
                    k = next(i for i in range(len(u)) if u[i])
                    if k not in basis:
                        basis[k] = u
                        indices.append(j)
                        break
                    a = basis[k]
                    u = [(x * a[k] - y * u[k]) % p for x, y in zip(u, a, strict=True)]
            self.assertEqual(len(indices), r)
            if p == 2:
                self.assertEqual(
                    abs(Matrix([H[i] for i in indices]).det(method="domain-ge")), 3
                )
