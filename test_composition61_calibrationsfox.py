"""Gain supports and booked depth controls."""

from fractions import Fraction
from itertools import islice
from unittest import TestCase

from composition.sixtyone.calibrations import old
from composition.sixtyone.calibrationsfaces import Q, bank, dot, pieces, price


class Fox(TestCase):
    def test_ceiling(self):
        D = old(61, "calibrationsfaces")
        K, A, B = bank()
        q = Q(old(60, "calibrationsgain")["ceiling"]["q"])
        P = list(islice(pieces(q), 19))
        for i, k, s, R in ((23, 18, 11, {4, 12, 18}), (35, 16, 13, {4, 12, 29})):
            H = D[f"x{i}"]
            self.assertEqual(len(H["retained"]), s)
            (r,) = H["forced"]
            a, b, l, j, h, F, upper, lower = r
            self.assertEqual((l, h, set(F)), (k, 0, R))
            v = P[k][-1][j]
            t = [abs(dot(u, v)) for u in K]
            optional = [abs(dot(u, v)) for u in A]
            # Omit each required ordinary purchase, withdraw the other
            # two and keep the whole remaining ordinary library.
            for lost in F:
                active = [
                    x
                    for j, x in enumerate(optional)
                    if B[h] >> j & 1 or j not in {15, 23, 26, 35, *F}
                ]
                Z = sorted(
                    [*t, *active, Q(a) * optional[i], Q(b) * optional[58 - i]],
                    reverse=True,
                )
                self.assertLessEqual(10**14 * Z[4] // Z[0], upper)
            self.assertLess(upper, lower)
            self.assertIn([a, b, lower], [[x, y, z] for x, y, *_, z in H["test"]])
        self.assertEqual(
            D["x23"]["test"][3][-1],
            int(Q(old(58, "calibrations_fox")["price"]) * 10**14),
        )

    def test_triangle(self):
        W = [(Q(3), Q(0), Q(0)), (Q(0), Q(4), Q(0)), (Q(0), Q(0), Q(6))]
        self.assertEqual(price(W)[0], Q(4, 3))

    def test_depth(self):
        a, b = old(61, "calibrationsloss").values()
        self.assertEqual(a["depth"], a["address"])
        self.assertEqual(
            [(t, m) for t, m, _ in b["loss"]], [(0, 339134), (2, 3463), (20, 6892)]
        )
        for k, r in zip(("A", "C"), (a, b), strict=True):
            X = old(60, "calibrationsprograms")[k]
            self.assertEqual(
                sum(m for _, m in X["prices"]), sum(m for _, m in r["depth"])
            )
            self.assertEqual(
                sum(f * m for f, m in r["depth"]) - sum(f * m for f, m in r["address"]),
                sum(d * m for d, m, _ in r["loss"]),
            )
            prev = Fraction(0)
            for fee, (s, t, q, g, d) in r["front"]:
                self.assertGreater(Fraction(q, t), prev)
                prev = Fraction(q, t)
                P = (len(s) - 2) // 9
                self.assertEqual(
                    fee, len(s) + 1 + (max(h for h, a in d) if d else 38 + P)
                )
                if d:
                    for h, V in d:
                        u = len(set(V))
                        self.assertEqual(
                            h,
                            min(
                                P + sum(map(len, V)),
                                P.bit_length()
                                + P * u.bit_length()
                                + sum(map(len, set(V))),
                            ),
                        )
