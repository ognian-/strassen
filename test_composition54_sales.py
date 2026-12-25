"""Promised omissions and physical price ledgers."""

from fractions import Fraction as F
from itertools import combinations, product
from unittest import TestCase

from composition.fiftyfour.common import past
from composition.fiftyfour.freepairs import simple
from composition.fiftyfour.resale import value


class TestPromises(TestCase):
    def setUp(self):
        self.H = past(54, "offers")

    def test_physical(self):
        self.assertEqual(self.H["requirements"], [[4], [5], [4], [2, 5]])
        for i, (S, A) in enumerate(self.H["served"]):
            T = self.H["targets"][i % 2]
            for R, W in A[1]:
                self.assertEqual(set(R) | {t for t, _, _ in W}, set(range(15)))
                self.assertEqual(len({j for _, j, _ in W}), 13)
                self.assertTrue(all(T[t] ^ S[j] == k and k in [0, 11] for t, j, k in W))

    def test_external(self):
        W = past(54, "resale")["two_registers"]
        data = past(54, "branchsales")
        self.assertEqual(len(data["refused"]), 78)
        for P, m, methods in data["half"]:
            for (name, cells), rows in zip(self.H["groups"], methods):
                for price, x, out in rows:
                    fees = []
                    for (fee, Q, A), C in zip(out, cells):
                        self.assertEqual(fee, max(k[0] for k in A))
                        for i, (cost, R, _, _, _, _) in zip(C, A):
                            mid = set(P) & set(Q) & set(R)
                            self.assertTrue(mid and (x < 0 or x in mid))
                            self.assertTrue(set(self.H["requirements"][i]) <= set(R))
                            fees.append(cost)
                    self.assertEqual(max(fees), price)
                    self.assertEqual(
                        F(price, m),
                        value(
                            self.H,
                            tuple(P),
                            F(1, 2),
                            F(1, 2),
                            W,
                            x >= 0,
                            name == 1,
                            True,
                        ),
                    )

    def test_gap(self):
        p = past(54, "resale")["orientations"]
        self.assertEqual(max(F(q[3]) for q in p), F(2, 3))
        self.assertEqual(sum(bool(F(q[3])) for q in p), 26)
        self.assertEqual(max(F(q[9][0]) for q in p), F(22, 13))
        self.assertEqual(past(54, "freepairs")["exception"], [[0, 11, 13, 6, 272, 266]])
        self.assertTrue(all(F(z[3][2]) == 5 for z in past(54, "survivor")))

    def test_prices(self):
        for W, t, s in product(
            [self.H["w"], past(54, "resale")["two_registers"]],
            [F(0), F(27, 91), F(4, 13), F(7, 12), F(1), F(11)],
            [F(0), F(3, 7), F(1, 2), F(7, 5), F(31)],
        ):
            for b, (known, sale) in enumerate([(0, 0), (0, 1), (1, 1)]):
                v = [
                    value(self.H, P, t, s, W, False, known, sale)
                    for P in combinations(range(15), 2)
                    if set(P) & {2, 5}
                ]
                self.assertEqual(min(v), min(simple(W, t, s)[b]))
