from itertools import combinations
from unittest import TestCase

from composition.fiftyeight._observations_six import bound, permit
from composition.fiftynine.lastcut import ball, residual
from composition.fortyseven.common import past


class Surface(TestCase):
    def test_cells(self):
        D = past(59, "lastcut")
        self.assertEqual(len(D["pieces"]), 11)
        for n, V in D["pieces"]:
            self.assertLess(n, 64)
            self.assertEqual(
                n, bound(tuple(map(max, zip(*(permit(tuple(v)) for v in V)))))
            )
        self.assertEqual(
            max(18 * i + 12 * j + 34 * k for i, j, k, c in D["audit"][2]), 100
        )
        self.assertLess(bound(permit((18, 12, 17, 100))), 64)

    def test_spares(self):
        d = past(59, "lastcut")["matching"]
        self.assertEqual(d["spectrum"], [[0, 0, 2415], [1, 0, 28], [1, 1, 7]])
        for A, B, X, Y, P, Q in d["exact"]:
            for W, Z, R in [(A, X, P), (B, Y, Q)]:
                self.assertEqual(len(R), 1)
                H = set.union(*(ball(6, j) for j in R[0]))
                self.assertTrue(set(Z) <= H)
                self.assertEqual(len(H), 28)
                self.assertTrue(all(not H & ball(6, j) for j in W))

    def test_residual(self):
        for (c, s, P), fee in zip(
            past(59, "lastcut")["samples"], [48, 51, 52, 53, 54], strict=True
        ):
            self.assertEqual(P[0], fee)
            self.assertEqual(list(residual(set(c), set(s))), P)
            if fee == 48:
                self.assertTrue(set(c + P[2]) <= ball(6, P[1]))
                self.assertEqual(len(set(c + s) - set(P[2])), 8)
        D = sorted(ball(6, 0) | ball(6, 1))
        for omit in D:
            U = set(D) - {omit}
            for C in combinations(sorted(U), 3):
                self.assertLessEqual(residual(set(C), U - set(C))[0], 51)
