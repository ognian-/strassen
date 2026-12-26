"""Independent exact checks of the running-sum price and physical expiry schedules."""

from fractions import Fraction as F
from random import Random
from unittest import TestCase

from composition.fiftyfour._renewal import first, prefix, surcharge
from composition.fiftyfour.common import past


class RotationPrices(TestCase):
    def test_running_contact(self):
        r = Random(2241)
        for c in range(3):
            for _ in range(12):
                seq = [F(r.randrange(21), 21) for _ in range(41)]
                X = [0] + [11] * 12
                T = 0
                prompts = list(prefix(seq, 12, 1))
                for h, S, K in prompts:
                    if h > 1:
                        a = seq[h - 2]
                        T += a
                        X = [0] + [
                            min(
                                (c - u) * a + max(X[j], X[j - 1] + 11 + u)
                                for u in range(c + 1)
                            )
                            for j in range(1, len(X))
                        ]
                    self.assertEqual(T, S)
                    self.assertEqual(
                        X, [surcharge(h, S, K, 1, b, c) for b in range(13)]
                    )

    def test_large_period_count(self):
        b = 10**30 + 3
        for Q in (1, 12, 35, 1024):
            self.assertEqual(first(b, Q, 2, (1,)), 1 + b * Q + Q // 2)
            self.assertEqual(first(b, Q, 1, (1,)), 1 + b * Q)
            self.assertEqual(first(b, Q, 2, (0, 0)), (b + 1) // 2)
        D = past(54, "rationalwrap")
        self.assertEqual(sum(r[2] for r in D["periods"]), 10386)
        self.assertEqual(D["order"][:2], [4, 2])
        self.assertEqual([r[2][5][-1] for r in D["order"][2]], [104, 103])
        for q, c, H in D["tight"]:
            for b, h in enumerate(H[1:], 1):
                self.assertEqual(h, 1 + b * q + (q // 2 if c == 2 else 0))

    def test_identity(self):
        L = past(54, "sparekeys")
        self.assertEqual(sum(r["comparisons"] for r in L["result"]), 87192)
        self.assertEqual(
            sum(n for r in L["result"] for k, n in r["counts"] if k[-1]), 13680
        )
        for R in L["result"]:
            for S in R["histories"]:
                for C, T in zip(L["cycles"], S, strict=True):
                    for i, (A, B, D) in enumerate(zip(*T, strict=True), 1):
                        self.assertEqual(len({A[0], B[0], D[0]}), 1)
                        H = (C * i)[:-1]
                        for b in range(7):
                            if len(R["roots"]) == 2:
                                self.assertEqual(
                                    B[b + 1], min(4 * b, sum(min(2 * a, 4) for a in H))
                                )
                                self.assertEqual(D[b + 1], min(4 * b, 2 * sum(H)))
                            else:
                                self.assertEqual(B, D)
                                self.assertEqual(
                                    A[b + 1] - D[b + 1], 44 * min(b, len(H) + 1)
                                )
                self.assertEqual([S[j][0][1][3] for j in (0, 1)], [104, 103])
                self.assertEqual(S[0][0][0][2], 51)

    def test_zeros_and_kinks(self):
        L = past(54, "earlyroot")
        samples = 0
        for _, D in L["data"]:
            for shape, V in D:
                for a, r, cont, _, late, extra in V:
                    self.assertEqual(late, 132 + cont * max(0, min(24, 2 * a)))
                    self.assertEqual(
                        extra, 72 + max(0, min(24, 2 * r)) if shape[6] else 132
                    )
                    samples += 1
        self.assertEqual(samples, 2592)
