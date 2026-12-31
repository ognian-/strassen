"""Independent checks for the LIX galleries, bills, activations and register bounds."""

import unittest
from fractions import Fraction
from itertools import combinations, product

from composition.fiftynine import gocstep as g
from composition.fiftyseven.choicesbase import past


def archive(name=""):
    return past(59, "gocstep" + name)


class GalleryTests(unittest.TestCase):
    def test_payments(self):
        for m, views, budget in archive()["walks"]:
            for j, row in enumerate(budget, 2):
                for t, n in enumerate(row):
                    self.assertEqual(n, j if m % 2 else max(1, min(j, m - 1 - t)))
            for _, *panel in views:
                for path in panel:
                    for (_, _, _, n, p, r), d in zip(
                        path, [0] + [z[3] for z in path[:-1]], strict=True
                    ):
                        self.assertEqual(n, d + len(p))
                        self.assertIn(len(r), (3, 4))
                        if n == 13:
                            self.assertEqual(len(r), 3)
            # Directly reduce the untransported skew rows at an extra marked frame.
            if m in (3, 4):
                _, a, b, c = views[-1]
                for j, walk in enumerate((a, b, c)):
                    v = g.I
                    M = {}
                    S = g.gallery(m)
                    for k, row in enumerate(walk):
                        if k:
                            if j == 2 and k == 2:
                                v = g.mm(g.mm(v, S[0]), S[1]) if m == 3 else g.neg(g.I)
                            else:
                                v = g.mm(v, S[(k - 1 + int(j != 0)) % 2])
                        Z = g.purchase(v, g.U)
                        M, _ = g.basis(Z, M)
                        r = [g.apply(q, g.neg(g.J)) for q in g.V]
                        self.assertEqual(g.basis(r, M)[1], row[-1])
                        self.assertEqual(len(g.basis(r, g.basis(Z)[0])[1]), row[0])

    def test_prices(self):
        tab = archive()["metric"]
        for t, gain, error, A, N, large in tab["prices"]:
            self.assertLess(Fraction(gain), 100)
            self.assertEqual(Fraction(error), 3 * Fraction(t) ** 2)
            if large:
                self.assertLess(Fraction(N), 1000000)
            else:
                self.assertLessEqual(Fraction(error), Fraction(1, 1000000))
        self.assertEqual(tab["misplaced"], [10, 9])

    def test_laws(self):
        rows = archive()["phases"]
        saved = [q for q in rows if not q[1] and not q[2]]
        self.assertEqual({q[0][1] for q in saved}, {1, 3})
        self.assertFalse(any(q[3] or q[4] for q in saved))
        self.assertEqual(
            [
                len(q[2])
                for q in rows
                if not q[1] and q[3] and all(x % 2 == 0 for x in q[0])
            ],
            [6, 6],
        )

    def test_actual_commutations(self):
        for _i, _a, _c, p, q, r, prices in archive("orders")["physical"]:
            self.assertEqual((q, r), (56, 84))
            self.assertEqual(prices, [p, p + 1, p + 1, p + 1])
        self.assertEqual(
            archive("orders")["boards"]["stats"],
            [[2, 2, 2, 206], [2, 3, 3, 6], [2, 3, 4, 8], [2, 3, 5, 4]],
        )

    def test_pentagon(self):
        from composition.fiftynine.pentagon import H, R, S, legs

        Z = archive("phi")
        self.assertEqual(Z["matrix"][:2], [79, 15])
        self.assertTrue(all(v[2][0] > 0 for v in Z["controls"]))
        for G, scale in ((Z["whole"], 5), (Z["rational"], 10)):
            U = [a for f in (R, S) for a in legs(f)]
            # Re-evaluate the physical map at each signed address separately.
            T = {}
            for c, *forms in G:

                def pieces(Q, t):
                    for i, row in enumerate(Q):
                        for j, z in enumerate(row):
                            a, b = z.pair()
                            if x := a * t[0] + b * t[1]:
                                yield (i, j, x)

                A, B, C, D = [list(pieces(q, t)) for q, t in zip(U, forms, strict=True)]
                P = [
                    (i, j, x, g * h) for (i, x, g), (j, y, h) in product(A, B) if x == y
                ]
                L = [
                    (i, j, x, g * h) for (i, x, g), (j, y, h) in product(C, D) if x == y
                ]
                for (i, j, x, r), (k, h, y, s) in product(P, L):
                    key = i, j, k, h
                    T[key] = T.get(key, 0) + c * H(x, y) * r * s
            self.assertEqual(
                {k: v for k, v in T.items() if v},
                {(i, i, j, j): scale for i, j in product(range(7), repeat=2)},
            )


class BillsTests(unittest.TestCase):
    def test_words(self):
        from composition.fiftyeight.choiceswindows import literal
        from composition.fiftyfour._clauses import pack, unpack_words

        D = archive("bills")["adaptive"]
        accepted = past(55, "windoworder")["decisions"]
        for x, r in zip(D["words"], D["responses"], strict=True):
            self.assertEqual(
                [
                    literal([pack(q) for q in unpack_words(accepted[i][0], 4)], x)
                    for i in [0, 5, 6]
                ],
                r,
            )
        self.assertEqual([r[2] for r in D["prices"]], [11, 11, 6, 20, 0, 0, 0])
        self.assertEqual(D["prior"][0], 162)

    def test_dispatch(self):
        D = archive("bills")["dispatch"]
        self.assertEqual(D["states"], 164)
        self.assertEqual(
            [(k, v) for k, v, _p, b, _s in D["frontier"] if b],
            [(1, 1685), (2, 1666), (3, 1648), (8, 1560), (9, 1544)],
        )
        for k, v, p, b, s in D["frontier"]:
            if b:
                gaps = sorted((r - l for l, r, x in s[-1]), reverse=True)
                self.assertEqual(v, s[3][0] - sum(gaps[:k]))
        for j, v, k in D["horizon"]:
            self.assertEqual(v, D["frontier"][k][1] + k * j)
            self.assertEqual(v, min(cost + q * j for q, cost, *_ in D["frontier"]))

    def test_couplings(self):
        for _g, _P, prices, V, _splits in archive("matrix")["policies"].values():
            self.assertEqual(prices[0], 2645120)
            self.assertEqual(len(V), 2)
            for _x, cover, _bits, C in V:
                good = [
                    (a, b)
                    for (a, _), (b, _) in combinations(C, 2)
                    if a | b == 2**32 - 1
                ]
                self.assertEqual(good, [(0x55555555, 0xAAAAAAAA)])
                self.assertEqual(good, [tuple(cover)])
        self.assertEqual(
            [
                next((v for k, v in row if k == 0), 0)
                for row in archive("matrix")["pairs"]["hist"]
            ],
            [0, 76, 196, 400],
        )

    def test_slots(self):
        bank = archive("lifts")
        self.assertEqual(
            bank["lifts"]["stats"],
            [[1, 0, 3, True, 36], [1, 1, 3, True, 90], [1, 2, 3, True, 90]],
        )
        for i, k in enumerate((44, 42, 41)):
            t, fees, bad, _ = bank["registers"][i]
            self.assertEqual((t, sum(fees.values()) - 23), (k, k))
            self.assertEqual(
                [r[1:] for r in bad], [[14, 8, 0], [14, 8, 8]] if not i else []
            )

    def test_client(self):
        H = archive("exchange")
        self.assertEqual([v for q, v in H["new"]], [26] * 4)
        checks = []
        for _lane, _rev, _p, D in H["menus"]:
            for L, (m, F, G, W) in D:
                self.assertEqual(len(L), 6)
                self.assertLess(m, 512)
                self.assertTrue(all(not q[0] and not q[1] for q in W))
                checks.append(all(all(v[0] == 0 for v in w[4]) for w in W))
        self.assertEqual(sum(checks), 2)
