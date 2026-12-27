"""Independent path, integer, and reconnection checks for LV."""

import json
import unittest
from collections import Counter
from itertools import combinations, permutations

from sympy import Matrix
from sympy.matrices.normalforms import hermite_normal_form

from composition.campaign55 import ARCHIVE
from composition.fiftyfive import squares
from composition.fiftyfour import slides


def table(case, waived=()):
    codes = "".join(a * b for a, b in zip("XYZ", case["shape"]))
    ban = set(case["forbid"]) - set(waived)
    paths = {}
    for letters in sorted(set(permutations(codes))):
        w = "".join(letters)
        steps = [
            "".join(str(w[:i].count(c)) for c in "XYZ") + a for i, a in enumerate(w)
        ]
        if all(e not in ban and e[:3] not in ban for e in steps):
            paths[w] = steps
    return paths


def bfs(paths, w):
    d = {w: 0}
    q = [w]
    for v in q:
        for u in paths.keys() - d.keys():
            if sum(x != y for x, y in zip(u, v)) == 2:
                at = [i for i in range(len(u)) if u[i] != v[i]]
                if at[0] + 1 == at[1]:
                    d[u] = d[v] + 1
                    q.append(u)
    return d


def direct(paths):
    # Work in the original free abelian group on directed steps.
    labels = sorted(set().union(*paths.values()))
    vectors = {w: Matrix([int(a in p) for a in labels]) for w, p in paths.items()}
    sides = set()
    for u, v in combinations(paths, 2):
        change = [i for i in range(len(u)) if u[i] != v[i]]
        if len(change) == 2 and change[1] - change[0] == 1:
            sides.add(tuple(vectors[u] - vectors[v]))
    rows = hermite_normal_form(Matrix(list(sides)).T)
    return rows, vectors


class Squares(unittest.TestCase):
    def setUp(self):
        self.obs = json.loads((ARCHIVE / "squares.json").read_text())

    def test_components_and_fillings(self):
        for name in ("minimal", "arc", "capacity"):
            case = self.obs[name]
            W = table(case)
            H, V = direct(W)
            groups = case["classes"]
            self.assertEqual(set(W), set().union(*groups))
            u, v = case["words"]
            self.assertNotIn(v, bfs(W, u))
            for c in groups:
                self.assertEqual(set(c), set(bfs(W, c[0])))
            self.assertEqual(hermite_normal_form(H.row_join(V[u] - V[v])), H)
            irred = []
            for g in groups:
                q = V[g[0]]
                for j in reversed(range(H.cols)):
                    i = max(i for i in range(H.rows) if H[i, j])
                    q -= H[:, j] * (q[i] // H[i, j])
                irred.append(tuple(q))
            self.assertEqual(
                len(set(irred)), case["class_count_additive_count_torsion"][1]
            )
            for r in case["relaxations"]:
                legal = table(case, r["allowed"])
                self.assertEqual(bfs(legal, u).get(v, -1), len(r["route"]) - 1)
                for x, y in zip(r["route"], r["route"][1:]):
                    self.assertEqual(bfs(legal, x)[y], 1)

    def test_gates(self):
        g = json.loads((ARCHIVE / "gatesquare.json").read_text())
        _, m, idx, moves, _ = slides.graph(6)
        dist, ways = slides.bfs(moves, 122)
        self.assertEqual((dist[68], ways[68]), (6, 525))
        for guards, want in [(g["four_tests"], self.obs["arc"]["forbid"])] + [
            (k, v) for v, k in g["minimal_guards"]
        ]:
            seen = set()
            for word, acts in g["gates"].items():
                D = list(m[122])
                for i, a in enumerate(acts):
                    self.assertNotEqual(D[a], a + 1)
                    if any(
                        a == b and all(D[u] == v for u, v in items)
                        for b, items in guards
                    ):
                        seen.add(
                            "".join(str(word[:i].count(c)) for c in "XYZ") + word[i]
                        )
                    j, k = D[a : a + 2]
                    D[a], D[a + 1], D[j], D[k] = a + 1, a, k, j
                self.assertEqual(idx[tuple(D)], 68)
            self.assertEqual(seen, set(want))

    def test_two_arcs_exhaustively(self):
        for desc in self.obs["double_arc_census"]:
            paths = squares.edges(tuple(desc["shape"]))
            exceptional = set()
            q = {w: set(p) for w, p in paths.items()}
            for a, b in combinations(sorted(set().union(*q.values())), 2):
                live = {w for w, s in q.items() if a not in s and b not in s}
                if len(Counter(squares.parts(live).values())) == 1:
                    continue
                count, r, _ = squares.classify({w: paths[w] for w in live})
                if count > r:
                    exceptional.add((a, b))
            self.assertEqual(exceptional, {tuple(x[0]) for x in desc["live"]})
