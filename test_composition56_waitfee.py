"""Direct tape bounds test the mixed unknown-lifetime theorem without its optimizer."""

from fractions import Fraction as Q
from itertools import groupby, product
from unittest import TestCase

from composition.fiftyfour.common import past


class Wait(TestCase):
    def test_duality(self):
        D = past(56, "waitfee")
        G = [g for q in D["records"] for g in q["lines"]]
        X = D["game"]
        R = Q(X["ratio"])
        self.assertNotEqual(Q(X["determinant"]), 0)
        self.assertEqual(len(X["mix"]), 6)
        self.assertEqual(sum(Q(z) for _, z in X["mix"]), 1)
        self.assertEqual(sum(Q(z) for _, z in X["adversary"]), 1)

        def bill(g, C):
            return sum(g[c][0] + g[c][1] * len(list(group)) for c, group in groupby(C))

        def rate(g, C):
            return Q(bill(g, C), min(a + len(C) * b for a, b in g))

        tight = []
        for C in product(range(3), repeat=5):
            expected = sum(Q(p) * rate(G[i], C[:h]) for (i, h), p in X["adversary"])
            self.assertGreaterEqual(expected, R)
            if expected == R:
                tight.append(list(C))
        self.assertEqual(tight, X["tight"])
        for g in G:
            for h in range(1, 21):
                e = sum(
                    Q(p) * rate(g, ([0] * d + [c] * h)[:h]) for (c, d), p in X["mix"]
                )
                self.assertLessEqual(e, R)
            slope = sum(Q(p) * g[c][1] for (c, d), p in X["mix"])
            self.assertLessEqual(slope, R * min(b for a, b in g))

    def test_cold(self):
        live = past(55, "cachegroups")[2:]
        D = past(56, "waitfee")
        for r in D["records"]:
            for G, L in zip((live[:12], live[12:]), r["lines"], strict=True):
                for h in [1, 2, 4, 8]:
                    tape = [
                        next(
                            c for s, e, c, _ in v["expiry"] if s == h and e == r["ttl"]
                        )
                        for v in G
                    ]
                    self.assertEqual(
                        [L[i + 1][0] + h * L[i + 1][1] for i in [0, 1]],
                        [7 + sum(c[i][0] for c in tape) for i in [0, 1]],
                    )
