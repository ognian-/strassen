"""LVI. Recompute the local price on physical endpoints and audit loose caps."""

from collections import Counter
from unittest import TestCase

import numpy as np

from composition.fiftyfive.threeframes import common, dist, panels
from composition.fiftyfour.common import past
from composition.fiftysix.commonmove import DOT, R, buildprofile, pareto


class EveryFrame(TestCase):
    def test_endpoint(self):
        D = past(56, "commonmove")["bills"]
        self.assertEqual(Counter(e["best"] for e in D), {-12: 2, -8: 8, -6: 10})
        for i in (0, 1, 7):
            e = D[i]
            X = R[e["frame"]]
            Y = R[(X @ R.T % 2).T.tolist().index([1, 0, 0, 0, 0, 0])]
            J = np.eye(6, dtype=int)
            U = np.array([R[(X @ R.T % 2).T.tolist().index(v.tolist())] for v in J])
            self.assertTrue(np.array_equal(Y, U[0]))
            g = 0
            for (A, B), (k, a, b, c) in zip(
                panels(e["triple"]), e["witness"], strict=True
            ):
                V, N = A @ X.T % 2, B @ U.T % 2
                t, P, Q = common(V, N, 0, 1)
                self.assertEqual((dist(V, N)[k], dist(P, Q)[k], t[k]), (a, b, c))
                self.assertEqual(
                    c, np.count_nonzero(P[k] ^ V[k]) + np.count_nonzero(Q[k] ^ N[k])
                )
                g += a - b - c
            self.assertEqual(g, e["best"])

    def test_strict_on_all_source_ties(self):
        for a in ((0, 1, 5), (2, 3, 4)):
            tables = buildprofile(a)
            D = sum(
                ((f - c)[0, :, :, None] + (f - c)[1, :, None, :]).max(0)
                for _, c, f in tables
            )
            ties = np.argwhere((DOT[1:, 1:] == 0) & (D[1:, 1:] >= 0)) + 1
            self.assertEqual(len(ties), 4)
            for x, y in ties:
                v, w = np.where(
                    (DOT[:, y, None] == 1) & (DOT[x, None, :] == 1) & (DOT == 0)
                )
                B = sum(
                    (
                        f[0][:, v]
                        + f[1][:, w]
                        - f[0][:, v ^ x]
                        - f[1][:, w ^ y]
                        - c[0, :, x, None]
                        - c[1, :, y, None]
                    ).max(0)
                    for _, c, f in tables
                )
                self.assertEqual(B.max(), -4)

    def test_physical(self):
        # Re-evaluate the Pareto price against shortest paths for all states
        # on one frame, each of its 30 neighbours, and both multiplicity patterns.
        for a in ((0, 1, 5), (1, 2, 5)):
            groups = list(panels(a))
            K = buildprofile(a)
            A, B = 1 << np.arange(6), 1 << np.arange(6)
            moves = [(A, B)]
            for i, j in np.argwhere(~np.eye(6, dtype=bool)):
                X, Y = A.copy(), B.copy()
                X[i] ^= A[j]
                Y[j] ^= B[i]
                moves.append((X, Y))
            for X, Y in moves:
                for (W, N), (p, c, F) in zip(groups, K, strict=True):
                    self.assertEqual(p, pareto(W.shape[1])[0])
                    cost = F[0][:, X].sum(1) + F[1][:, Y].sum(1)
                    exact = [cost[np.array(p) == i].min() for i in range(len(W))]
                    self.assertEqual(
                        exact, dist(W @ R[X].T % 2, N @ R[Y].T % 2).tolist()
                    )
