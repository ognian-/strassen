"""Projection prices, matching extensions, and two meanings of a unit."""

from itertools import product
from unittest import TestCase

import numpy as np

from composition.fiftyfour import editbound, opposite, unitcurve
from composition.fiftyfour.common import past
from composition.fiftythree import tradeoff as prior


class TestUnitSlack(TestCase):
    def test_bordered_centers(self):
        # A separate calculation by bordering the surviving center. Use
        # ordinary rank after projecting rows or columns of the central entry.
        def bordered(t, i):
            L, P, Q = t
            a, b, c = L[i], L[i ^ 1], L[i ^ 2]
            U = np.eye(len(a), dtype=int)

            def value(A, B):
                return editbound.binary_rank(
                    np.block([[A @ a @ B, A @ b], [c @ B, 0 * a]])
                )

            return (
                value(P, U)
                + value(U, Q)
                - value(P, Q)
                - editbound.binary_rank(b)
                - editbound.binary_rank(c)
            )

        for t in [*opposite.maps(), *editbound.tests()]:
            for i in range(4):
                self.assertEqual(bordered(t, i), prior.leaf(t, i))
        second = past(54, "opposite")["second"]
        self.assertEqual(second["total"][:15], [29 * 8] * 15)
        self.assertEqual(second["extra"], [44, 100, 140])
        self.assertEqual(second["allowance"], [40, 96])

    def test_arc_screen(self):
        first = past(54, "opposite")["first"]
        self.assertEqual(
            first["remaining"],
            [[[3], False, 8], [[3, 3], False, 224], [[3], True, 216]],
        )
        tests = editbound.tests()
        # A direct cycle evaluation using dense observations. Rotation
        # invariance also checks the position of the final wrap.
        for n in range(2, 7):
            v = tuple((n * 3 + j * j) % 16 for j in range(n))
            for M in tests:
                self.assertEqual(
                    prior.core(M, v, False), editbound.cost4(M, v[1:] + v[:1])
                )
        D = past(54, "editbound")
        self.assertEqual(max(D["loss"]), 48)
        self.assertEqual(sum(len(x["orbits"]) for x in D["cycles"]), 13)
        for t in D["cycles"]:
            for word, _, _, charge in t["orbits"]:
                self.assertGreaterEqual(charge, 8 * len(word))

    def test_ordinary_bills(self):
        a = past(54, "unitcurve")
        self.assertEqual(a["eleven"][0][:3], [18, 23, -2])
        self.assertEqual(a["eleven"][1][:3], [19, 22, 4])
        self.assertEqual(unitcurve.controls(), a["controls"])
        for m in range(1, 15):
            for k in range(4 * m + 1):
                R = prior.bound(m, k)
                if not R:
                    continue
                g = 2 * (R + 1 + k) - 7 * m
                D = 7 * (R + 1) + 6 * k - 24 * m
                self.assertLessEqual(min(32 * g, 4 * D), 96)
                if D == 8:
                    self.assertTrue(any(unitcurve.support_count(m, k, R)))

    def test_table_by_named_blocks(self):
        # Four choices of deleted or retained bit for a partial block.
        # Enumerate placements independently of the binomial formula.
        C = {}
        for m in range(1, 7):
            for blocks in product((0, 1, 3, 4), repeat=m):
                s = blocks.count(3)
                for j in (0, 1):
                    a = blocks.count(1) + 1 - j
                    if s == j and blocks.count(0) == a + 1 - j:
                        key = m, sum(blocks), 6 * a + 1
                        C.setdefault(key, [0, 0])[j] += 4 ** (s + blocks.count(1))
        A = past(54, "unitcurve")
        self.assertEqual(
            C, {tuple(r[:3]): r[3:] for r in A["support_counts"] if r[0] <= 6}
        )
        self.assertEqual(A["residual_graphs"][-1]["graphs"], 996459)
        self.assertEqual(A["residual_graphs"][-1]["extendible"], 6780)
