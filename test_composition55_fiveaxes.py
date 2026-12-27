import json
import unittest
from itertools import combinations
from pathlib import Path

import sympy as sp

from composition.fiftyfive import fiveaxes as f
from composition.fiftyfive import wirecheck as w


class FiveAxes(unittest.TestCase):
    def test_cube(self):
        V = [sp.Matrix([f.s(x, y) for y in (0, 1, 2, 4)]) for x in range(8)]
        planes = set()
        for g in combinations(V, 3):
            M = sp.Matrix.hstack(*g)
            self.assertEqual(M.rank(), 3)
            n = M.T.nullspace()[0]
            N = tuple(n / next(x for x in n if x))
            self.assertEqual(set(map(abs, N)) - {0}, {1})
            planes.add((N, sum(v.dot(n) == 0 for v in V)))
        self.assertEqual([4 for n, k in planes if k == 4], 12 * [4])
        self.assertEqual(sum(k == 3 for n, k in planes), 8)
        self.assertEqual(len(planes), 20)
        for k in (3, 4, 5):
            r = list(f.rep((1, 1, 1, k)))
            T = {tuple(x % 8 for x in X) for X, _ in r if len(X) == 3}
            self.assertEqual(
                {q for q in T if not {0, 4}.intersection(q)},
                {(1, 2, 7)} if k == 3 else set(),
            )

    def test_edges(self):
        for v in ((1, 1, 1, 3), (1, 1, 1, 1), (1, 1, sp.Symbol("t"), sp.Symbol("t"))):
            T = [f.linear(F) for _, F in f.rep(v)]
            for n in range(0, len(T) - 6, 7):
                G = T[n : n + 5]
                for i, j in combinations(range(4, 16), 2):
                    A, B = (tuple(F[y] for F in G) for y in (i, j))
                    z = f.edge(A, B)
                    if z is None:
                        continue
                    for t in (1, 2, -3):
                        V = [[x + t * y for x, y in U] for U in (A, B)]
                        self.assertEqual(
                            t in z, f.fit(tuple(tuple(row) for row in V), 1, 1)
                        )

    def test_multiple_large_marks(self):
        for k in (2, 3, 4):
            L = list(f.rep((1,) * (5 - k) + (3,) * k))
            pairs = [g for g in L if len(g[0]) == 2]
            triples = [g for g in L if len(g[0]) == 3]
            self.assertEqual(len(pairs), 1)
            self.assertFalse(list(f.groups(triples, 2, tuple(pairs))))
            self.assertFalse(list(f.groups(triples, 4)))

    def test_column_profiles(self):
        reference = w.profiles(10)
        for s in (5, 6):
            expected = {
                (tuple(a[s:]), tuple(b), d) for d, a, b in reference if a.count(1) == s
            }
            got = {
                (
                    tuple(n for n, r, d in L if r == 1),
                    tuple(n for n, r, d in L if r > 1),
                    s + sum(d for n, r, d in L),
                )
                for L in f.profiles(s)
            }
            self.assertEqual(expected, got)

    def test_counts(self):
        artifact = Path(__file__).parent / "artifacts/campaign55/fiveaxes.json"
        A = json.loads(artifact.read_text())
        self.assertEqual(A["unit"]["last_row"], 90)
        self.assertEqual(A["ratio"], {"5/2": 3, "5/4": 6})
        self.assertEqual(
            sum(A["four"]["unit"][f"moving_{i}"] for i in range(3)),
            A["four"]["unit"]["four"],
        )
