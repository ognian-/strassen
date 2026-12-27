"""Independent checks for the seven-address matching obstruction."""

import json
from collections import Counter
from fractions import Fraction
from itertools import combinations as choose
from pathlib import Path
from unittest import TestCase

import sympy as sp

from composition.fiftyfive import lastmarks as a

ARCHIVE = Path(__file__).parent / "artifacts/campaign55/lastmarks.json"


def matchings(J):
    if not J:
        yield ()
        return
    x = J[0]
    for j in range(1, len(J)):
        for t in matchings(J[1:j] + J[j + 1 :]):
            yield ((x, J[j]), *t)


def cross(u, v):
    x, y, z = u
    r, s, t = v
    return (y * t - z * s, z * r - x * t, x * s - y * r)


def literal(B):
    # Choose a basis independently and generate every matching before
    # imposing any incidences. Use rank of the full linear system.
    def signs(y):
        return [(-1) ** ((x & y).bit_count()) for x in reversed(B)]

    V = sp.Matrix([signs(y) for y in (0, 1, 2, 4)])
    Q = sp.Matrix.hstack(*V.nullspace()) * 2
    S = [tuple(map(int, x)) for x in Q.tolist()]
    Z = [tuple(map(int, sp.Matrix([signs(y)]) * Q)) for y in range(16)]
    axes = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
    by = {}
    for i, j in choose(a.Y, 2):
        u, v = Z[i], Z[j]
        c = cross(u, v)
        if any(c):
            by[i, j] = ([c], [u, v])
        elif bool(any(u)) != bool(any(v)):
            X = u if any(u) else v
            by[i, j] = ([cross(x, X) for x in axes], [])
        else:
            by[i, j] = ([], [])
    for M in matchings(a.Y):
        eq = [x for e in M for x in by[e][0] if any(x)]
        if not eq:
            yield M
            continue
        w = next((x for v in eq if any(x := cross(eq[0], v))), None)
        if w is None:
            yield M
            continue
        if any(sum(x * y for x, y in zip(w, v, strict=True)) for v in eq):
            continue
        if any(not any(cross(w, x)) for e in M for x in by[e][1]):
            continue
        if any(not any(cross(w, x)) for x in S):
            continue
        classes = Counter()
        for x in S:
            z = cross(w, x)
            r = next(k for k in z if k)
            classes[tuple(Fraction(k, r) for k in z)] += 1
        if sum(min(2, z) for z in classes.values()) >= 5:
            yield M


class FinalMarks(TestCase):
    def test_complete_matchings(self):
        records = json.loads(ARCHIVE.read_text())["last"]
        supports = {tuple(r["B"]) for r in records}
        self.assertEqual(len(supports), 4)
        self.assertEqual(sum(1 for _ in matchings(a.Y)), 10395)
        for B in sorted(supports):
            self.assertEqual(set(literal(B)), {v for v, _ in a.raw(B)})

    def test_direct_quad(self):
        records = json.loads(ARCHIVE.read_text())["last"]
        self.assertEqual(len(records), 16)
        for r in records:
            t = sp.Rational(r["t"])
            e = sp.Matrix([1, 1, t, t])
            columns = []
            for g in [*r["scalar"], r["remaining"]]:
                H = sp.Matrix(
                    [[(-1) ** ((x & y).bit_count()) for x in g] for y in range(16)]
                )
                b = H[[0, 1, 2, 4], :].gauss_jordan_solve(e)[0]
                columns.append(H * b)
            self.assertEqual(list(map(str, b)), r["weights"])
            self.assertEqual(list(b).count(0), 1)
            M = sp.Matrix.hstack(*columns)
            self.assertEqual(
                [edge for edge in r["matching"] if M[[*edge, 0], :].rank() == 3],
                r["failures"],
            )
            self.assertTrue(r["failures"])

    def test_rational_specialization(self):
        # Both scalar equations give weight ratio 1:2. An isolated
        # specialization is essential since the two edges vary differently.
        F = [((1, 0), (3, 0)), ((1, 0), (0, 0)), ((1, 0), (3, 0)), ((1, 0), (-2, 1))]
        G = [(0, 1), (2, 3)]
        N = [(1, 0, 0), (0, 1, 0), (1, 2, -2), (0, 0, 1)]
        S = [(0, 0, 1), (1, 0, 0), (0, 1, 0)]
        r = a.restrict(a.params(F, G, set()), F, G, 2, (1, 2, 0), N, S)
        self.assertEqual(r, {Fraction(2)})

    def test_projection_isometries(self):
        lifts = list(a.transforms(((1, 0), (1, 0), (0, 1), (0, 1))))
        self.assertEqual(len(lifts), 64)

        def character(x, y):
            return (-1) ** ((x & y).bit_count())

        for T in lifts:
            self.assertEqual(sorted(T), list(range(16)))
            images = []
            for j in range(16):
                images.append(tuple(character(x, j) for x in T))
            self.assertEqual(
                {images[0], images[1]},
                {tuple(character(x, y) for x in range(16)) for y in (0, 1)},
            )
            # The old sign correction is the previous value at the
            # permuted first mark. It must carry the other two readings
            # onto the preserved signed class in one of the two orders.
            self.assertTrue(
                any(
                    {
                        tuple(character(x, v) * images[y][x] for x in range(16))
                        for y in (2, 4)
                    }
                    == {tuple(character(x, z) for x in range(16)) for z in (2, 4)}
                    for v in (0, 1)
                )
            )
