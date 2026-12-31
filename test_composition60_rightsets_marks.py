"""Remeasure every live sibling including both branches at disclosure."""

import unittest
from collections import Counter

from composition.fiftyseven.rightsets import read
from composition.fiftyseven.rightsets_marks import branch, cash, instance, options


class Marks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.D = read("rightsets_marks", 60)

    def test_routes(self):
        D = self.D["lower"]
        self.assertEqual(len(D["live"]), 31)
        self.assertEqual(D["paths"], 2588)
        rows = {tuple(k): v for k, v, count in D["budget"]}
        self.assertEqual(
            [rows[y, 0, h][0] for y in (596, 636) for h in range(3)],
            [18, 16, 16, 20, 18, 18],
        )
        self.assertEqual(rows[636, 1, 2][0], 17)
        for y, n in [(596, 4), (636, 14)]:
            choices = self.D["fresh"][str(y)]
            self.assertEqual(len(choices), n)
            for price, Q, g in choices:
                self.assertEqual(g.bit_count(), 7)
                self.assertEqual(price, sum(x.bit_count() for x in Q))
                self.assertEqual(price, 6)
                burden = sum(bool(x & 768) for x in Q) + int(any(x & 256 for x in Q))
                self.assertGreaterEqual(burden, 1 + (y == 636))

    def test_siblings(self):
        S, b, done, _ = instance(1)
        V = self.D["seven"]
        costs = {}

        def check(D):
            bill = Counter()
            G = D["arrival"]
            L = D["writes"]

            def visit(g, i, T, P, used, reg, reset, h, w, c, due, on):
                if i == 2 and (done(g, 2) or done(g, 3)):
                    self.assertEqual(T[0], -2)
                    self.assertEqual(len(T), 3)
                    for k in (0, 1):
                        visit(g, k, T[k + 1], P, used, reg, reset, h, w, c, due, on)
                    return
                if i < 2 and done(g, i):
                    self.assertEqual(T, [0])
                    bill["leaves"] += 1
                    bill["peak"] = max(bill["peak"], h)
                    return
                z, k, *arms = T
                j = len(P) + 1
                self.assertLessEqual(j, 5)
                live, Y = branch(S, g, z, b)
                r = bool(z & used)
                self.assertTrue(not r or j >= 3)
                fee, m, e, f, nc, nd = options(z, w, c, due, r, 6 - j, b, k, 0)
                bill["marks"] += m.bit_count()
                bill["edits"] += e
                bill["reads"] += 1
                bill["release"] += f & 1
                bill["waive"] += f >> 1 & 1
                if on:
                    u = L[j - 4] if j >= 4 else 0
                    if u:
                        self.assertTrue(reg == u and r and reset)
                        x = P[reg - 1]
                        self.assertTrue(cash(z, x, live, b))
                        self.assertEqual(
                            len(
                                {
                                    (v & x).bit_count()
                                    for l, v in enumerate(S)
                                    if g >> l & 1
                                }
                            ),
                            1,
                        )
                        self.assertEqual(
                            branch(S, g, z ^ x, b)[1], Y if z > x else Y[::-1]
                        )
                        fee += (z ^ x).bit_count() - z.bit_count()
                    self.assertEqual(D["route"][j - 1], [z, k, h + fee, m, e, u])
                    if j == 5:
                        self.assertEqual(G, g)
                for q, v in zip(Y, arms, strict=True):
                    is_target = on and j < 5 and q & G == G
                    after = j if is_target and j in L else reg
                    bill["writes"] += int(after != reg)
                    visit(
                        q,
                        i,
                        v,
                        (*P, z),
                        z if r else used | z,
                        after,
                        r,
                        h + fee,
                        k,
                        nc,
                        nd,
                        is_target,
                    )

            visit((1 << len(S)) - 1, 2, D["tree"], (), 0, 0, False, 0, 1, 0, 3, True)
            self.assertEqual(dict(bill), D["bill"])
            self.assertLessEqual(bill["edits"], D["before"])
            return bill

        for D in self.D["examples"]:
            B = check(D)
            self.assertEqual(D["arrival"].bit_count(), 7)
            k = D["route"][-1][0], D["arrival"] == V, B["marks"], B["writes"]
            costs[k] = min(costs.get(k, 100), B["peak"])
        for y, h, target, paid in [(596, 13, 18, 16), (636, 16, 20, 18)]:
            self.assertEqual(costs[y, False, 0, 0], h)
            self.assertEqual(costs[y, True, 0, 0], target)
            self.assertEqual(costs[y, True, 0, 1], paid)
        self.assertEqual(costs[636, True, 1, 2], 17)
