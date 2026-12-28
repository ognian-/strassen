"""Independent checks for the two full dimension-sum families."""

import itertools
import json
from math import comb
from pathlib import Path
from unittest import TestCase

import sympy as sp

from composition.fiftysix import _crosspairs as pair
from composition.fiftysix import _positivehalf as half
from composition.fiftysix import twohalves as prep

ARCHIVE = Path(__file__).parent / "artifacts/campaign56/fullspan.json"


def orbits(reps, d):
    # Generate by reversible bit gates, counting masks of fixed cardinality.
    def mask(B):
        return sum(1 << j for j in B)

    generators = []
    for i in range(d):
        for j in range(4):
            if i == j:
                continue
            if (i, j) not in [(0, 1), (1, 2), (2, 0), (2, 3), (3, 0)]:
                continue
            generators.append([x ^ (((x >> i) & 1) << j) for x in range(16)])
    moves = [
        {
            mask(b): mask(v[x] for x in b)
            for b in itertools.combinations(range(1, 16), len(reps[0][0]))
        }
        for v in generators
    ]
    found = set()
    for R in reps:
        q = [(mask(R[0]),) + tuple(sorted(mask(B) for B in R[1:]))]
        while q:
            p = q.pop()
            if p in found:
                continue
            found.add(p)
            for D in moves:
                if len(p) == 1:
                    q.append((D[p[0]],))
                else:
                    q.append((D[p[0]], min(D[p[1]], D[p[2]]), max(D[p[1]], D[p[2]])))
    return len(found)


def gram(x, y):
    return (-1) ** ((x & y).bit_count())


class Full(TestCase):
    def test_partition_coverage(self):
        data = json.loads(ARCHIVE.read_text())
        self.assertEqual(
            orbits([B for B, _, _ in data["three"]], 4), comb(15, 5) * comb(10, 5) // 2
        )
        for k in (5, 6, 7):
            self.assertEqual(
                orbits([[B] for B, _, _ in data["unequal"] if len(B) == k], 3),
                comb(14, k),
            )

    def test_cross_equations(self):
        # Directly expand the two cross products with polynomial symbols.
        t, u = sp.symbols("t u")
        A, D = (0, 5), (2, 7)
        for B in ([1, 2, 4, 8, 15], [1, 3, 7, 10, 12, 14], [1, 3, 5, 8, 9, 10, 12]):

            def readings(pair, x, B=B):
                a, b = (sp.Matrix([gram(z, j) for j in B]) for z in pair)
                return a + b + x * (a - b), a - b - x * (a + b)

            g, f = readings(A, t)
            h, r = readings(D, u)
            rows = []
            for e in [f.dot(h - g), r.dot(g - h)]:
                P = sp.Poly(e, t, u)
                rows.append([P.coeff_monomial(q) for q in (1, t, u, t * u)])
            W = sp.Matrix(rows)
            codes = [[sum(gram(y, j) for j in B) for y in range(16)]]
            Z = pair.compatible(A, D, codes)
            e = sp.Matrix([[1, 0, 0, 0]])
            if Z is False:
                self.assertEqual(W.col_join(e).rank(), W.rank())
            else:
                self.assertEqual(
                    W.col_join(sp.Matrix(Z) if Z else sp.zeros(0, 4)).rank(), len(Z)
                )
                self.assertEqual(W.rank(), len(Z))

    def test_feasible_lifts(self):
        # tu=2 and t=u is geometrically viable but has no rational point.
        R = ((0, 1, -1, 0), (2, 0, 0, -1))
        self.assertFalse(pair.viable(R))
        self.assertTrue(pair.viable(((0, 1, -1, 0), (4, 0, 0, -1))))
        self.assertTrue(pair.OK(((0, 0, 1, 0), (0, 1, 0, 0)), 1, 1))
        self.assertFalse(pair.OK(((0, 0, 1, 0), (0, 1, 0, 0)), 0, 1))

    def test_triple_relations(self):
        for k in (1, 2):
            A, _, _, _ = prep.layouts(k)
            for group in A[0]:
                i, j, z, (a, b), (c, d), _ = group
                for t in (3, 4):
                    w = sp.Rational(a + b * t, c + d * t)
                    r = {i: 1, j: w, z: -w}
                    for v in half.annihil(group):
                        self.assertEqual(sum(r[x] * (a + b * t) for x, (a, b) in v), 0)
                    for y in range(16):
                        g = sum(p * gram(x, y) for x, p in r.items())
                        u, v = half.defect(group, y)
                        self.assertEqual((1 - g) * (c + d * t), u + v * t)

    def test_surviving_supports(self):
        data = json.loads(ARCHIVE.read_text())
        self.assertEqual(sum(v[2] for B, v, w in data["three"]), 24)
        self.assertFalse(any(w[2] for B, v, w in data["three"]))
        for B, _, n in data["unequal"]:
            if n:
                base = [x for x in B if not x & 8]
                F = sp.Matrix([[gram(i, x) for x in base] for i in range(8)])
                for G in itertools.combinations(range(8), 5):
                    self.assertTrue(
                        any(F[list(t), :].det() for t in itertools.combinations(G, 3))
                    )
