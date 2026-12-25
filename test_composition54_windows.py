"""Independent finite LP bounds and rotation witnesses."""

from fractions import Fraction as Q
from itertools import pairwise, product
from unittest import TestCase

from composition.campaign54 import ARCHIVE
from composition.fiftyfour._window import grouped, menu, schedule
from composition.fiftyfour.common import past


def decode(v):
    nums, d = v
    return [Q(int(x), int(d)) for x in nums]


def rat(v):
    return Q(*map(int, v))


class TestWindows(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.B, cls.G = [dict(t) for t in grouped(ARCHIVE)]
        cls.price = past(54, "pricebook")["book"]

    def test_calendar(self):
        for rec in self.price:
            d, s, M, C, Z, T = rec
            price = {
                (i, c): (k, int(T[i], 16) >> j & 1)
                for i, row in enumerate(Z)
                for j, (c, k) in enumerate(zip(C, row))
            }
            hi = 9_000_000 if d == 4 else 200_000_000
            for fee in (0, 8):
                V = schedule(rec, fee)[2]
                for n, Y in enumerate(menu(M)):
                    i = (17 * n + s + 2 * d) % 512
                    w = fee
                    amount = 0
                    for a in Y[i:] + Y[:i]:
                        k, v = price[a]
                        w += k
                        amount += v * max(0, hi - max(w, 3 * hi // 4))
                    self.assertEqual(amount, V[n][i])

    def test_duality(self):
        for panel in ("margin", "retrofit"):
            R = past(54, panel)
            W = R["vertices"]
            self.assertEqual(len(W), len(R["pivots"]) + 1)
            self.assertEqual(len({t[0] for t in W}), 53 if panel == "margin" else 28)
            for i, (a, b) in enumerate(pairwise(W)):
                self.assertGreaterEqual(b[0], a[0])
                self.assertAlmostEqual(b[1] - a[1], b[0] * (a[2] - b[2]))
                self.assertEqual(b[0], R["pivots"][i][2])
            for tag, A in R["certificates"].items():
                s = rat(A["value"])
                w = decode(A["weights"])
                g, h = w[-2:]
                self.assertEqual(sum(w[:15]), 1)
                self.assertGreaterEqual(min(w), 0)
                c = decode(A["dual"])
                self.assertGreaterEqual(min(c), 0)
                coeff = [Q(0)] * 17
                for a, (kind, *k) in zip(c, A["rows"], strict=True):
                    if kind == 2:
                        coeff[k[0]] -= a
                    else:
                        v = (self.G, self.B)[kind][tuple(k)]
                        for j, x in enumerate(v):
                            coeff[j] += a * x
                        coeff[15 + kind] += a
                        if a:
                            self.assertEqual(
                                sum(x * y for x, y in zip(v, w)), (g, h)[kind]
                            )
                self.assertEqual(coeff[:15], [s] * 15)
                if tag == "individual":
                    self.assertEqual(coeff[-2:], [0, 1])
                    self.assertEqual(s, h)
                else:
                    t = rat(A["slope"])
                    self.assertEqual(coeff[-2:], [1, t])
                    self.assertEqual(s, g + t * h)
                    if tag == "constrained":
                        self.assertEqual(h, Q(4, 5))
                groups = dict(dict(R["windows"])[tag])
                if panel == "margin":
                    self.assertEqual([rat(r[1]) for r in groups[3952]], [g, h])
                else:
                    self.assertEqual(
                        [max(rat(r[1]) for r in L) for L in zip(*groups.values())],
                        [g, h],
                    )

    def test_first_failure(self):
        for binary, Z in enumerate(past(54, "firstcap")):
            self.assertEqual(
                [z[0] for z in Z], [[5104, 5136, 5712], [5232, 5264, 5712]][binary]
            )
            for i, (end, _, val, P, J, U, active) in enumerate(Z):
                v = rat(val)
                w = decode(P)
                b = decode(U)
                self.assertEqual(sum(w), 1)
                self.assertEqual(sum(b), 1)
                self.assertTrue(min(w + b) >= 0)
                lower = [Q(0)] * 15
                for a, t in zip(J, b, strict=True):
                    self.assertTrue((5232 if i == 2 else 3952) <= a[1] <= end)
                    x = self.B[tuple(a)]
                    if binary:
                        x = [int(r == 1) for r in x]
                    for j, r in enumerate(x):
                        lower[j] += t * r
                    if t:
                        self.assertEqual(sum(p * q for p, q in zip(x, w)), v)
                self.assertEqual(min(lower), v)
                if i < 2:
                    self.assertEqual(v <= Q(4, 5), i == 0)
            self.assertEqual(Z[1][0] - Z[0][0], 32)

    def test_masks(self):
        S = past(54, "baskets")
        A = past(54, "repurchases")
        X = S["tests"][-2][2][0][1]
        self.assertEqual(X[3], [[5, 5232, 483], [5, 5232, 484]])
        for d, k, C, L in S["windows"]:
            self.assertEqual(len(L), 512)
            for j, m in enumerate(L):
                self.assertEqual(
                    m, sum(1 << i for i, x in enumerate(self.B[d, k, j]) if x == 1)
                )
        D = [set(t[0]) for t in A["core"]]
        self.assertEqual(len(set.union(*D[:6])), sum(map(len, D[:6])))
        for v, (E, a) in zip(D, A["core"]):
            self.assertEqual(v, {j for j, x in enumerate(self.B[tuple(a)]) if x < 1})
        expected = {
            tuple(sorted([*p, j, k, 5, 14]))
            for p, j, k in product([(0, 13), (4, 12)], (6, 9), (8, 11))
        }
        self.assertEqual(expected, set(map(tuple, S["tests"][-1][3][2])))
        self.assertEqual(
            [r[1:3] for r in A["decisions"]], [[0, 2], [9, 8], [4, 26], [1, 0]]
        )
        for mode, fee, strikes, log in A["decisions"]:
            total = log[0][2]
            for k, old, paid, failures, H, new, changed, fixed in log:
                total += len(set(new) ^ set(old))
                self.assertEqual(
                    set(map(tuple, failures)),
                    {
                        (d, k, i)
                        for d in (4, 5)
                        for i in range(512)
                        if all(self.B[d, k, i][j] == 1 for j in old)
                    },
                )
            self.assertEqual(total, fee)
        self.assertEqual([z[0][:2] for z in A["cases"]], [[9, 8], [1, 2]])
