"""Check the first parity gap without relying on the dual-row search."""

from itertools import combinations, product
from unittest import TestCase

import numpy as np
from sympy import Matrix

from composition.fiftyfour._heights import expand
from composition.fiftyfour._paired import (
    canonical,
    check,
    factors,
    groups,
    height,
    pack,
)
from composition.fiftyfour.common import past
from composition.fiftyfour.fourcolumns import C, setup
from composition.fiftyfour.mixedbases import lift_sets
from composition.fiftythree.rigidboxes import evaluation


class TestSquare(TestCase):
    def test_strip(self):
        # A bit outside a one-bit short support is duplicated on the
        # intact component or zero. The edited bit can also be restricted.
        E = canonical(C)
        for s, ix in groups(E).items():
            for r in (1, 2):
                use = {(i % 2 if r == 1 else i // 2) for i in range(4) if s >> i & 1}
                if len(use) == 2:
                    continue
                i = next(iter(use))
                A = np.array([E[t][r] for t in ix]).reshape(len(ix), 2, 2, 4)
                row = A[:, i, 1]
                extra = A[:, 1 - i, 1]
                self.assertTrue(not extra.any() or np.array_equal(extra, row))
                for P, Q in zip(A[:, i, 0], A[:, 1 - i, 0], strict=True):
                    self.assertTrue(not Q.any() or np.array_equal(P, Q))

    def test_census(self):
        L = past(54, "mixedheight")["rows"]
        self.assertTrue(all(r["parts"][2] == 0 for r in L))
        self.assertEqual(L[-1]["parts"], [63504, 0, 0, 0])
        self.assertEqual(L[-2]["parts"], [16012416, 9216, 0, 574080])
        S = past(54, "foursquare")
        self.assertEqual(sum(S["totals"]), 840**2 * 3**8)
        self.assertEqual(S["totals"], [4235177988, 332424, 349841268, 44089920])
        self.assertEqual(sum((y - x) * n for x, y, n in S["by_frame"]), 332424)
        self.assertEqual(S["by_number"][1][2], 56)
        self.assertEqual(len(past(54, "doubleheight")["rows"]), 840)

    def test_small_signatures(self):
        # Compute bounded columns at an odd minor independently of the C++ routine.
        D = past(54, "fourcolumns")
        ids = list(combinations((1, 2, 3), 2))
        for (u, v), row in zip(D["signatures"], D["rows"], strict=True):
            if len(u[0]) != 2:
                continue
            sets, solutions = lift_sets(np.array(u), np.array(v).T)
            self.assertEqual(
                [
                    len(solutions),
                    *[hex(sum(1 << ids.index(x) for x in S)) for S in sets],
                ],
                row,
            )

    def test_short_gap(self):
        D = past(54, "signgap")
        Z = expand(D["modular"], 4)
        F = expand(D["lift"], 4)
        self.assertEqual(factors(Z), factors(F))
        self.assertEqual((height(Z), height(F)), (1, 2))
        check(C, F)
        gap = evaluation(Z) - evaluation(F)
        self.assertFalse((gap % 4).any())
        self.assertEqual(np.count_nonzero(gap), 36)
        self.assertEqual(np.max(abs(gap)), 4)
        # Reconstruct the exact column domains without assuming the eight forms.
        X = np.array([[1, 0, 0, 0], [0, 1, 1, 0], [0, 1, 0, 1], [1, 1, 1, 1]])
        Y = np.array(Matrix(X).inv(), dtype=int)
        _, W, B = next(t for t in setup(canonical(C), X, Y) if t[0] == 15)
        sets = []
        for i in [2, 11, 13, 14]:
            sets.append(
                [
                    a
                    for a in product((0, -1, 1), repeat=4)
                    if pack(a) == i
                    and next(q for q in a if q) == 1
                    and max(abs(W @ a)) == 1
                ]
            )
        peaks = []
        for cols in product(*sets):
            T = Matrix(cols).T
            self.assertEqual(abs(T.det()), 1)
            peaks.append(np.max(abs(np.array(T.inv(), dtype=int) @ B)))
        self.assertEqual(sorted(peaks), [2, 2, 2, 2, 3, 3, 3, 4])
