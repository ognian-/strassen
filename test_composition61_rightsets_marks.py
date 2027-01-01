"""Measure every warm-register witness and the commitments on the full tree."""

import unittest
from collections import Counter

from composition.fiftyseven.rightsets import read
from composition.sixtyone.rightsets_marks import (
    Game,
    addresses,
    catalogue,
    replay,
    reshape,
)


class Arrival(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = Game()
        cls.old = read("rightsets_marks", 60)["examples"]
        cls.J = read("rightsets_marks", 61)

    def verify(self, s, g, j):
        d = self.J["runs"][j]
        edits = d["edits"]
        self.assertIn(d["address"], [0, *addresses(s)])
        self.assertEqual(len(d["trials"]), 6)
        if edits is None:
            self.assertNotIn("policy", d)
            return
        b, R = replay(self.m, s, g, d["delay"], d["address"], d["policy"])
        self.assertEqual(b, d["bill"])
        self.assertEqual(R, d["before"])
        self.assertEqual(len(R), b["reads"])
        self.assertEqual(b["edits"], edits)
        self.assertIn(b["leaves"], range(2, 325))

    def test_controls(self):
        D = []
        for e, J in zip(self.old, self.J["controls"], strict=True):
            for j in J:
                self.verify(reshape(e), e["arrival"], j)
            D.append([self.J["runs"][j]["edits"] for j in J])
        self.assertEqual(
            D,
            [
                [19, 17, 14, 13],
                [None, 4, 4, 4],
                [None, 4, 4, 4],
                [None, None, None, 4],
                [13, 10, 8, 8],
                [None, 4, 4, 4],
                [None, 4, 4, 4],
                [None, None, None, 3],
                [None, None, None, 3],
                [None] * 6 + [3],
            ],
        )

    def test_v(self):
        A = self.J["all_named"]
        self.assertEqual([x for x, _ in A], catalogue(self.m))
        self.assertEqual(len(A), 320)
        self.assertGreaterEqual(len(self.J["runs"]), 640)
        counts = Counter()
        best = {}
        for s, L in A:
            Z, _K, _V, W = s
            self.assertEqual(
                [self.J["runs"][j]["address"] for j in L], [*addresses(s), 0]
            )
            for j in L:
                self.verify(s, self.m.V, j)
                e = self.J["runs"][j]["edits"]
                if e is not None and j != L[-1]:
                    self.assertFalse(any(W))
                    self.assertEqual(Z[:4], [768, 129, 516, 40])
                    counts[Z[-1]] += 1
                    best[Z[-1]] = min(best.get(Z[-1], 100), e)
        self.assertEqual(counts, {596: 16, 636: 16})
        self.assertEqual(best, {596: 9, 636: 7})

    def test_dead(self):
        x = self.J["dead"]
        self.assertEqual(
            [(z, g.bit_count(), k, ok) for z, g, k, _n, ok in x["outside"]],
            [
                (516, 45, 507, 254),
                (516, 36, 507, 0),
                (768, 45, 511, 0),
                (768, 36, 511, 0),
            ],
        )
        for F, A in x["inside"]:
            for q in A:
                self.assertFalse(self.m.fork(q, F[3]))
                self.assertFalse(self.m.finished(q))
        self.assertEqual(len(x["inside"]), 11)

    def test_free(self):
        x, y = [self.J["runs"][self.J["controls"][k][-1]]["policy"] for k in (1, 5)]
        self.assertEqual(
            [(a, b) for a, b in zip(x, y, strict=True) if a != b], [(596, 636)]
        )
        free = {}
        old = 100
        for (Z, _K, _V, W), L in self.J["all_named"]:
            b = self.J["runs"][L[-1]]["edits"]
            self.assertIsNotNone(b)
            key = Z[-1], int(any(W))
            free[key] = min(b, free.get(key, 100))
            if Z == [768, 40, 129, 516, 596] and W == [0, 4]:
                old = min(old, b)
        self.assertEqual(old, 9)
        self.assertEqual(free, {(596, 0): 2, (636, 0): 2, (596, 1): 4, (636, 1): 3})

        def service(y):
            return next(
                self.J["runs"][L[-1]]["policy"]
                for (Z, K, _V, W), L in self.J["all_named"]
                if Z == [768, 129, 516, 40, y] and not any(W) and K == [1, 0, 1, 0, 1]
            )

        self.assertEqual(
            [(x, y) for x, y in zip(service(596), service(636), strict=True) if x != y],
            [(596, 636)],
        )
