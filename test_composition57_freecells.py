from collections import Counter
from fractions import Fraction as Q
from itertools import product
from unittest import TestCase

from composition.fiftyseven._central import check
from composition.fiftyseven._oneaxis import setup
from composition.fiftyseven._singlecell import dot, group, sign
from composition.fiftyseven.fourcells import dual
from composition.fiftyseven.rings import prepare
from composition.fortyseven.common import past


class Projections(TestCase):
    def test_duality(self):
        for M in group():
            N = dual(M)
            for x, y in product(range(16), repeat=2):
                self.assertEqual(dot(M[x], N[y]), dot(x, y))

    def test_signed(self):
        for s, t in [(3, 2), (1, 0), (0, -2), (Q(3, 5), Q(1, 5)), (Q(2, 5), Q(4, 5))]:
            A = [(0, 1), (2, 3), (4, 9)]
            a, b = (s + t) * Q(1, 2), (s - t) * Q(1, 2)
            for (x, z), (v, g, f, u) in zip(A, setup(A, s, t), strict=True):
                self.assertEqual(g[1] * a + g[2] * b, v)
                self.assertEqual(f[1] * b - f[2] * a, u)
                self.assertEqual(g[0], v)
                X = 1 - sign(x, 1) * a - sign(x, 2) * b
                Z = 1 - sign(z, 1) * a - sign(z, 2) * b
                self.assertEqual(v, X - Z)
                for k in range(16):
                    self.assertEqual(g[k], -Z * sign(x, k) + X * sign(z, k))
                    self.assertEqual(f[k], X * sign(x, k) + Z * sign(z, k))

    def test_loci(self):
        cases = past(57, "freecells")
        self.assertEqual((len(cases), sum(r["orbit"] for r in cases)), (47, 62016))
        self.assertEqual(sum(bool(t["next"]) for t in cases), 10)
        self.assertEqual(sum(len(t["next"]) for t in cases), 44)
        self.assertEqual(Counter(len(t["two"]) for t in cases), {0: 45, 1: 1, 108: 1})
        pairs = past(57, "fourcells")
        self.assertEqual(pairs["restrictions"], 39936)
        self.assertEqual(
            [(t["compatible"], len(t["surviving"])) for t in pairs["extensions"]],
            [(28, 10), (0, 0)],
        )
        self.assertEqual([r["remaining"] for r in past(57, "rings")], [[[], []]] * 10)

    def test_degenerate(self):
        cases = past(57, "unitcells")
        self.assertEqual(len(cases), 141)
        self.assertEqual(sum(t["checked"] for t in cases), 674)
        self.assertFalse(any(t["family"] for t in cases))
        self.assertEqual(sum(len(t["points"]) for t in cases), 6)
        for t in cases:
            for x, rows in t["points"]:
                s, u = (Q(x if t[k] == "c" else t[k]) for k in ("s", "t"))
                self.assertEqual(sorted([abs(s), abs(u)]), [0, 2])
                Y, v, choices = rows[0]
                self.assertEqual(len(rows), 1)
                self.assertEqual(v, "zero")
                self.assertEqual(len(choices), 1)
                A = tuple(map(tuple, t["pairs"]))
                self.assertEqual(
                    check(t["kind"], A, s, u, bool),
                    [(tuple(Y), v, [tuple(map(tuple, w)) for w in choices])],
                )
        self.assertIsNone(prepare(((0, 1), (2, 3)), 1, 0, 1, bool))

    def test_six(self):
        for r in past(57, "sixcells"):

            def weight(p, x):
                return sum(Q(w) * sign(i, x) for w, i in p)

            p = tuple(zip(r["first"], [1, 2], strict=True))
            q = tuple(zip(r["second"], r["Y"], strict=True))
            U = []
            for x, z in r["X"]:
                a, b = 1 - weight(p, z), weight(p, x) - 1
                self.assertTrue(a * b * (a + b))
                self.assertEqual(a * weight(q, x) + b * weight(q, z), a + b)
                f = [(b * sign(x, i) - a * sign(z, i)) for i in range(16)]
                U.append([f[l[1]] * Q(h[0]) - f[h[1]] * Q(l[0]) for l, h in [p, q]])
            self.assertTrue(any(x for u in U for x in u))
            self.assertFalse(
                any(a * d != b * c for (a, b), (c, d) in product(U, repeat=2))
            )
            self.assertFalse(r["more"])
