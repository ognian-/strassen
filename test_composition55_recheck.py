"""Reconstruct the last quartet of slots and the extra form equations."""

import unittest
from collections import Counter
from itertools import product

import sympy as sp

from composition.fiftyfive import lastmarks
from composition.fiftyfive import recheck as check
from composition.fortyseven.common import past


def signs(rows, columns):
    return sp.Matrix([[(-1) ** ((i & j).bit_count()) for j in columns] for i in rows])


def response(matrix, target):
    # All coefficients need to be nonzero on the declared scalar support.
    solution, free = matrix.gauss_jordan_solve(target)
    assert not free.rows and all(solution)
    return solution


class TestIndependentCentres(unittest.TestCase):
    def test_two_forms(self):
        # Crossing with the first two axes can produce the same line twice.
        for point in product(range(-2, 3), repeat=3):
            if not any(point):
                continue
            R = sp.Matrix(check.through(check.normalize(point)))
            self.assertEqual(R.rank(), 2)
            self.assertEqual(R * sp.Matrix(point), sp.zeros(2, 1))

    def test_isolated_specializations(self):
        # First a rational rank drop, then a single difference becoming zero.
        for L, R, U in [
            (((1, 0), (2, 0), (1, 0)), ((2, 0), (3, 0), (0, 3)), {sp.Rational(2, 3)}),
            (((1, 0), (1, 0)), ((2, 0), (3, 1)), {-1}),
            (((1, 0), (0, 1)), ((1, 0), (0, 1)), {1}),
        ]:
            self.assertEqual(check.candidates(L, R), U)
            for x in {sp.Rational(n, d) for n, d in product(range(-3, 4), range(1, 5))}:
                A = sp.Matrix(
                    [
                        [a + b * x, c + d * x]
                        for (a, b), (c, d) in zip(L, R, strict=True)
                    ]
                )
                E = sp.ones(len(L), 1)
                try:
                    v = A.gauss_jordan_solve(E)[0]
                    self.assertEqual(all(v), x in U)
                except ValueError:
                    self.assertNotIn(x, U)

    def test_augment(self):
        # Reading the common scalar alone makes this pair admissible.
        # The extra form would force u+v=0 although the scalar requires one.
        row = ((1, 0), (1, 0))
        args = ([row, row], [(0, 1)])
        freq = [(1, 0, 0), (1, 0, 0)]
        self.assertIsNone(check.trial(*args, (), freq, set()))
        self.assertEqual(check.trial(*args, ((1, 0, 0),), freq, set()), [])
        self.assertIsNone(check.trial(*args, ((0, 1, 0),), freq, set()))

    def test_geometric_sets(self):
        # A basis change acts on annihilators and on points by dual maps.
        # Compare actual loci for every geometric matching on every support.
        supports = Counter(B for *_, B in check.representatives(Counter()))
        total = 0
        for B, count in supports.items():
            direct = dict(lastmarks.raw(B))
            alt = check.catalogue(B)
            self.assertEqual(len(direct), len(alt))
            total += count * len(alt)
            if not alt:
                continue
            N = sp.Matrix(lastmarks.project(B)[0])
            S = sp.Matrix(check.directions(B)[0][::-1])
            R = N.gauss_jordan_solve(S)[0]
            self.assertTrue(R.det())

            def act(A):
                k = sp.ilcm(*(v.q for v in A))
                V = tuple(tuple(map(int, r)) for r in (k * A).tolist())
                return lambda v: check.normalize(tuple(check.dot(r, v) for r in V))

            line = act(R.inv())
            point = act(R.T)
            for edges, forms in alt:
                d, locus = direct[edges]
                self.assertEqual(len(forms), d)
                if d == 1:
                    self.assertEqual(forms[0], line(locus))
                if d == 2:
                    self.assertEqual(check.normalize(check.cross(*forms)), point(locus))
        self.assertEqual(total, 24537)

    def test_intersection(self):
        a, b = past(55, "recheck"), past(55, "lastmarks")
        self.assertEqual(a["layouts"], [sum(v[k] for v in b["counts"]) for k in (2, 3)])
        self.assertEqual(sum(r[0] for r in a["graphs"]), sum(v[5] for v in b["counts"]))
        base = {(tuple(x["B"]), tuple(map(tuple, x["matching"]))) for x in b["last"]}
        more = {
            (tuple(r["support"]), tuple(map(tuple, e)))
            for r, V in a["terminal"]
            for e, _, _ in V
        }
        self.assertEqual((len(base), len(more), len(base & more)), (16, 38, 8))

    def test_terminal(self):
        marks = (0, 1, 2, 4)
        counts = Counter()
        t = sp.Symbol("t")
        for r, rows in past(55, "recheck")["terminal"]:
            X = r["reserve"]
            cols = [*r["scalars"], r["support"], X]
            self.assertEqual(sorted(x for c in cols for x in c), list(range(16)))
            A = signs(marks, X)
            target = sp.Matrix([a + b * t for a, b in r["marked"]])
            for edges, forms, _ in rows:
                self.assertEqual(sorted(x for e in edges for x in e), list(check.FREE))
                if forms:
                    # Each fixed form must vanish on the span of a matched
                    # independent pair constraining the centre to a line.
                    B = r["support"][::-1]
                    V = sp.Matrix.hstack(*signs(marks, B).nullspace())
                    Z = signs(range(16), B) * V
                    self.assertEqual(len(forms), 1)
                    self.assertTrue(
                        any(
                            Z[e, :].rank() == 2
                            and Z[e, :] * sp.Matrix(forms[0]) == sp.zeros(2, 1)
                            for e in edges
                        )
                    )
            counts[r["reject"]] += len(rows)
            if r["reject"] == "inconsistent":
                u = sp.Matrix(list(map(sp.Rational, r["witness"])))
                self.assertEqual(A.T * u, sp.zeros(4, 1))
                self.assertEqual(u.dot(target), 2)
                continue
            self.assertEqual(A.rank(), 4)
            weights = A.inv() * target
            self.assertEqual(list(map(str, weights)), r["weights"])
            if r["reject"] == "zero":
                self.assertIn(0, weights)
                continue
            self.assertTrue(all(r["edge"] in e for e, w, q in rows))
            F = sp.Matrix.hstack(
                *(
                    signs([0, *r["edge"]], U) * response(signs(marks, U), target)
                    for U in [*r["scalars"], X]
                )
            )
            self.assertEqual((F.det(), r["det"]), (8, 8))
            self.assertEqual([[str(v) for v in z] for z in F.tolist()], r["matrix"])
        self.assertEqual(counts, {"inconsistent": 28, "zero": 8, "pair": 2})
