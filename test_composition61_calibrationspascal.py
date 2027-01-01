"""Independent price boundaries, sealed calls and dormant witnesses."""

from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations
from unittest import TestCase

import numpy as np

from composition.sixtyone.calibrations import old
from test_composition59_sharedlengths import packwords, rankword


def interval(Z):
    bounds = [(Z[4] - u) / (j - 4) for j, u in enumerate(Z) if j != 4]
    return max(bounds[4:]), min(bounds[:4])


class Pascal(TestCase):
    def test_packed(self):
        D = old(61, "calibrationsweight")
        H = {(i, l): v for i, l, k, v in D["digests"] if k == 2}
        P = list(combinations(old(59, "sharedlengths")["widths"], 2))
        bodies = old(54, "pascaldata")
        costs = {}
        for i, l, B, R in D["physical"]:
            a, b = P[l]
            self.assertEqual(rankword(B, a, b), R)
            arr = (
                np.frombuffer(bytes.fromhex(bodies[i][3]), dtype="<i2")
                .astype(np.int64)
                .reshape(-1, 2)
            )
            X, y, _ = packwords(arr, a, b, B, R[2])
            self.assertEqual(sha256(X).hexdigest(), H[i, l])
            costs[i, l] = (len(X), y + 1 + (R[1] + 4) // 5)
        for B, W, n, plan, _ in D["plans"][2][1][3:6]:
            self.assertEqual(len(set(plan)), n)
            self.assertEqual(
                [B, W],
                list(
                    map(
                        sum,
                        zip(*(costs[i, l] for i, l in enumerate(plan)), strict=True),
                    )
                ),
            )
        self.assertEqual(len(costs), 17)

    def test_prices(self):
        P = old(61, "calibrationsweight")["plans"]
        V = [[(b, w) for b, w, *_ in m] for x, m, y in P]

        def fee(i, p):
            return [Q(b) + w * p for b, w in V[i]]

        self.assertEqual(V[0], V[4])
        for p in (Q(0), Q(1, 16)):
            self.assertEqual(interval(fee(0, p)), (76 - 42 * p, 72 + 98 * p))
        self.assertEqual(interval(fee(0, Q(1, 35))), (Q(374, 5),) * 2)
        self.assertEqual(interval(fee(0, Q(3, 98)))[1], 75)
        # Compare the five-entry witness with linear lower bounds for every rival.
        a, b = Q(1, 16), Q(1, 8)
        for p in (a, Q(1, 15), b):
            v = [
                (u * (b - p) + w * (p - a)) / (b - a)
                for u, w in zip(fee(4, a), fee(5, b), strict=True)
            ]
            v[4] = min(fee(4, p)[4], fee(5, p)[4])
            l, h = interval(v)
            self.assertLess(l, 75)
            self.assertGreater(h, 75)
        self.assertEqual(interval(fee(-2, 2)), (88, 76))
        self.assertEqual(
            max(y - x + 2 for x, y in zip(fee(-2, 2), fee(-1, 2), strict=True)), 46564
        )
        self.assertEqual(interval(fee(-1, 46564)), (5 * 46564 - 764, 5 * 46564 - 76))
        self.assertEqual(interval([Q(w) for b, w in V[-1]]), (5, 5))

    def test_reveals(self):
        D = old(61, "calibrationsorder")
        self.assertEqual(len(D["items"]), 240)
        peaks = []
        for j in (0, 1):
            ratios = [Q(B[j][1], 32 * d * d) for i, q, n, d, p, u, B, v in D["items"]]
            self.assertEqual(sum(r > 0 for r in ratios), 33)
            self.assertLess(max(ratios), Q(1, 8))
            peaks.append(max(ratios))
        self.assertLess(peaks[0], peaks[1])
        self.assertEqual(sum(p == 3 for i, q, n, d, p, u, B, v in D["items"]), 13)
        for (t, c), expected in zip(
            ((0, 0), (0, 1), (1, 0), (1, 1)),
            (25078, 20724, -85680, -32336),
            strict=True,
        ):
            self.assertEqual(
                sum(
                    u[v[t][-2][c]] - (3, 1)[c] * 32
                    for i, q, n, d, p, u, B, v in D["items"]
                ),
                expected,
            )
        for i, q, n, d, p, u, B, v in D["items"]:
            self.assertEqual(u[v[0][-1][0]], max(u))

    def test_dormant(self):
        D = old(61, "calibrationsdual")
        M = dict(D["prices"])
        self.assertEqual([x[-1] for x in D["receipts"]], [[]] * 16)
        G = old(59, "sharedlengths")["grid"]
        for B, R, W, _ in D["receipts"]:
            P = W["plan"]
            self.assertEqual(sum(G[z][j] for j, z in enumerate(P)), B)
            V = [set(P[i::3]) for i in range(3)]
            k = len(set(P))
            self.assertEqual(
                R,
                [
                    k,
                    *map(len, V),
                    *(k + len((V[i - 1] & V[(i + 1) % 3]) - V[i]) for i in range(3)),
                ],
            )
        A = M["independent"]
        self.assertEqual(A["fixed"]["load"], A["late"]["load"])
        self.assertEqual(A["fixed"]["fees"][7], [9, 1266296, "74", "82", True])
        self.assertEqual(
            [M[f"shift{i}"]["late"]["load"][6] for i in range(3)],
            [1266356, 1266344, 1266344],
        )
        for i in (1, 2):
            self.assertEqual(M[f"shift{i}"]["late"]["load"], A["two"]["load"])
