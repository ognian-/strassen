"""Independent checks for six-axis probes and their physical measurements."""

from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from math import comb, prod
from unittest import TestCase

import sympy as sp

from composition.campaign54 import ARCHIVE
from composition.fiftyfour import forestfault as fault
from composition.fiftyfour import forestreads as reader
from composition.fiftyfour._multiaxis import S, eqs, obstruction, reps
from composition.fiftyfour._section import E, P, T, groups
from composition.fortyseven.common import get


def trials(s):
    return get(s, ARCHIVE)


def choices(p):
    return {e for e in E if any(e & f == e for f in p)}


class Axis(TestCase):
    def test_components(self):
        self.assertEqual(len(set(map(frozenset, P))), 81)
        self.assertEqual(
            set(map(frozenset, P)),
            {
                frozenset(x)
                for x in [
                    (),
                    *((k,) for k in E + T),
                    *((i, j) for i, j in combinations(E, 2) if i & j == 0),
                ]
            },
        )
        for row in trials("foresttree")["trees"]:
            self._tree(row)

    def _tree(self, row):
        pats = P[16:] if row["exactly_two"] else P
        questions = {(a, b, t): q for a, b, t, q in row["table"]}
        e = row["lies"]
        depth = [7, 10 if len(pats) == 65 else 11][e]
        seen = set()
        replies = {
            q: [any(f & q == f for f in choices(p)) for p in pats]
            for q in set(questions.values())
        }
        lengths = Counter()

        # Replay every binary transcript with any admissible target.
        def visit(words, t):
            if len(words) == 1:
                ((survivor, miss),) = words.items()
                self.assertIn(survivor, range(len(pats)))
                lengths[depth - t] += t + 1 if miss < e else 1
                return
            self.assertGreater(t, 0)
            key = (
                sum(1 << j for j, z in words.items() if z < e),
                sum(1 << j for j, z in words.items() if z == e),
                t,
            )
            seen.add(key)
            y = replies[questions[key]]
            for bit in (0, 1):
                w = {
                    j: z + int(bit != y[j])
                    for j, z in words.items()
                    if z + int(bit != y[j]) <= e
                }
                if w:
                    visit(w, t - 1)

        visit(dict.fromkeys(range(len(pats)), 0), depth)
        self.assertEqual(set(questions), seen)
        self.assertEqual(dict(lengths), dict(row["depth"]))
        self.assertEqual(sum(lengths.values()), len(pats) * (1 + e * depth))

    def test_upper_and_orbits(self):
        for trial, count in zip(
            trials("forestcover")["trials"], (5520, 120, 255, 1), strict=True
        ):
            pats = P[16:] if trial["exactly_two"] else P
            union = set()
            for item in trial["orbits"]:
                p = item["panel"]
                variants = {tuple(sorted(g[x] for x in p)) for g in groups}
                self.assertEqual(len(variants), item["size"])
                self.assertFalse(union & variants)
                union.update(variants)
                # Compare within-panel hit lists without the constructor's bit words.
                histories = [
                    {i for i, k in enumerate(p) if any(k & x == x for x in choices(w))}
                    for w in pats
                ]
                distances = Counter(len(u ^ v) for u, v in combinations(histories, 2))
                self.assertEqual(distances, dict(item["spectrum"]))
                self.assertGreaterEqual(min(distances), trial["distance"])
                if len(p) == 9:
                    self.assertEqual(
                        Counter(f for x in [*p, 50] for f in E if x & f == f),
                        dict.fromkeys(E, 2),
                    )
                if len(p) == 15:
                    self.assertEqual(tuple(p), S)
            self.assertEqual(len(union), count)

    def test_axis_fault_coverage(self):
        stabilizers = {}
        for r, key in ((1, "one"), (2, "two")):
            census = trials("forestfault")[key]
            self.assertEqual(fault.check(r)["cases"], list(map(tuple, census["cases"])))
            size = 0
            exceptional = []
            perms = [g for g in groups if g[1] == 1 and (r == 1 or g[2] == 2)]
            for i, j, b, d in reps(r):
                # Account for the labelled orbit of every exceptional case
                # and every rejected case through exact stabilizer sizes.
                if (i, j) not in stabilizers:
                    stabilizers[i, j] = [
                        g
                        for g in groups
                        if all(
                            tuple(sorted(g[x] for x in p)) == p for p in (P[i], P[j])
                        )
                        and g[1] == 1
                    ]
                st = sum(
                    (r == 1 or g[2] == 2) and {g[S[t]] for t in b} == {S[t] for t in b}
                    for g in stabilizers[i, j]
                )
                self.assertEqual(len(perms) % st, 0)
                size += len(perms) // st
                if obstruction(i, j, b, d) == "residual":
                    A = sp.Matrix(
                        [row for k, row in enumerate(eqs(i, j, d)) if k not in b]
                    )
                    self.assertLess(A.rank(), A.cols)
                    exceptional.append((P[i], P[j], b))
            self.assertEqual(len(exceptional), 4)
            self.assertEqual(size, len(P) ** 2 * comb(15, 2) * r)

    def test_raw_measured_values(self):
        # Start from M itself, with positive edges and strict diagonal dominance.
        for edges in ((), (3,), (3, 12), (3, 5), (10, 40)):
            M = sp.diag(4, 5, 6, 7, 8, 9)
            for x in edges:
                i, j = reader.vertices(x)
                M[i, j] = M[j, i] = 1
            L = M.det()
            C = M.inv()
            d = [F(1 + C[j, j]) for j in range(6)]
            for record in trials("forestreads")["tests"]:
                p = record["panel"]
                values = []
                for x in p:
                    B = M + sp.diag(*[int(x >> i & 1) for i in range(6)])
                    v = F(B.det(), L) / prod(d[i] for i in reader.vertices(x))
                    values.append(v)
                faults = record["distance"] // 2
                ix = reader.table(p, record["distance"])
                for pos in range(-1, len(p) if faults else 0):
                    w = values[:]
                    if pos >= 0:
                        w[pos] = F(-11, 3)
                    z, actual = reader.restore(ix, p, d, w, faults)
                    self.assertEqual(actual, set(edges))
                    self.assertEqual(
                        z,
                        {
                            e: F(abs(C[tuple(reader.vertices(e))]))
                            for e in E
                            if C[tuple(reader.vertices(e))]
                        },
                    )

    def test_five_faults(self):
        for h in range(1, 6):
            C = sp.eye(6)
            C[h, h] = sp.Rational(9, 8)
            C[0, h] = C[h, 0] = -sp.Rational(1, 2)
            M = C.inv()
            self.assertEqual(M.det(), sp.Rational(8, 7))
            for s in range(64):
                A = M + sp.diag(*[(s >> i) & 1 for i in range(6)])
                step = sp.Rational(17, 16) if (s >> h) & 1 and not s & 1 else 1
                self.assertEqual(A.det() / M.det(), step * 2 ** s.bit_count())
        rows = trials("forestfault")["five"]
        for k, r in enumerate(rows):
            self.assertEqual(len(r), 5)
            self.assertEqual(len({x[1] for x in r}), 5)
            self.assertTrue(all(len(set(x)) <= 2 for x in zip(*(v[2] for v in r))))
            for a, b in combinations(r, 2):
                self.assertTrue(
                    any(
                        a[2][E.index(x)] != b[2][E.index(x)]
                        for x in trials("forestfault")["repair"]["example"]
                    )
                )
