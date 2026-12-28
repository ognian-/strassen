"""Recompute both unrestricted prices and feedback bills on the smaller examples."""

import itertools
from fractions import Fraction as Q
from unittest import TestCase

from composition.fiftyfour.common import past
from composition.fiftysix.onesignal import Held, Price, model, pools, read


class Returns(TestCase):
    def test_positions(self):
        for n in (3, 5):
            for c in (3, 5):
                A = Price(n, c, pools(n))
                B = Held(A, pools(n, 56102, "inside"))
                C = Price(n, c, B.G)
                self.assertEqual((B.pair, B.oracle), (C.pair, C.oracle))
                for fixed in (0, 1):
                    for y in model(None, A)(Q(1), fixed):
                        if y:
                            self.assertEqual(
                                read(B, y, fixed, True), read(C, y, fixed, True)
                            )

    def test_totals(self):
        data = past(56, "onesignal")
        self.assertEqual(len(data), 20)
        for v in data:
            self.assertEqual(len(v["held"]), 8)
            A, B = v["tables"]
            for H in A, B:
                charge = [p and sum(p[:2]) for p in H["unit"]]
                self.assertEqual(charge[5], min(p for p in charge[:3] if p))
                if charge[3]:
                    self.assertLessEqual(charge[3], charge[4])
                for p in H["unit"]:
                    if not p:
                        continue
                    traffic, base, setup, _kind, (hits, sends, reply), ledger = p
                    self.assertEqual(
                        traffic + base, hits + sends + reply + setup + sum(ledger)
                    )
                    self.assertGreaterEqual(sum(ledger), v["pair"])
            self.assertEqual(
                [p and sum(p[:2]) for p in A["unit"]],
                [p and sum(p[:2]) for p in B["unit"]],
            )
            for seed, mode, oracle, pair, bills in v["held"]:
                self.assertEqual(oracle, v["oracle"])
                for m, r in zip((A, B), bills, strict=True):
                    for p, z in zip(m["unit"], r, strict=True):
                        if p:
                            self.assertEqual(z[1] + pair, z[2] + oracle)
                            self.assertEqual(z[0] - z[1] - pair, sum(p[4]) + p[2])

    def test_strict_at_unit(self):
        for v in past(56, "onesignal"):
            for t in v["tables"]:
                charges = [sum(y[:2]) if y else None for y in t["unit"]]
                if not charges[3]:
                    continue
                q = charges[5] - charges[3]
                assert t["unit"][3][4][0] > 0
                n = v["size"][0]
                packets = len(pools(n)) * n * (n - 1) // 2
                self.assertEqual(max(0, charges[5] - charges[4]), max(0, q - packets))
                for i in (0, 1):
                    if charges[3 + i] >= charges[5]:
                        continue
                    P = t["plans"][3 + i]
                    self.assertEqual(P[0][0], "back")
                    active = [
                        u[0][1] for u in P[1:] if type(u) is list and u[0][0] == "send"
                    ]
                    self.assertTrue(active)
                    if len(active) == 2:
                        mode = t["unit"][3 + i][3]
                        from itertools import combinations

                        E = list(combinations(range(n), 2))
                        U = [j for j, e in enumerate(E) if P[0][1] in e]

                        def dist(j, n=n, mode=mode, E=E):
                            a, b = E[j]
                            return b - a if mode == "line" else min(b - a, n - b + a)

                        found = set()
                        for i1 in U:
                            for i2 in range(len(E)):
                                if i2 not in U and dist(i1) == dist(i2):
                                    found.add(
                                        ((active[0] >> i1) ^ (active[1] >> i2)) & 1
                                    )
                        self.assertEqual(found, {0, 1})

    def test_exact_prices(self):
        # The line lists by themselves certify all comparisons between offers.
        for r in past(56, "onesignal"):
            n, _t = r["size"]
            if n == 2:
                continue
            M = len(pools(n)) * n * (n - 1) // 2
            for fixed, report in enumerate(r["tables"]):

                def price(lines, x):
                    return min(a * x + b for p, a, b, s, c in lines)

                C, F, P = map(report["curves"].__getitem__, (5, 3, 4))
                self.assertFalse(report["gain"][1])
                X = {Q(row[0]) for H in (C, F, P) for row in H}
                X.update(Q(p) for u, v, *_ in report["gain"][0] for p in (u, v))
                X.add(max(X) + 1)
                Y = sorted(X)
                for x in X | {(a + b) / 2 for a, b in itertools.pairwise(Y)}:
                    best, free, paid = [price(H, x) for H in (C, F, P)]
                    self.assertLessEqual(best, paid)
                    self.assertLessEqual(paid, free + M * (1 if fixed else x))
                    self.assertLessEqual(free, paid)
                    win = any(
                        (Q(u) < x or (lo and Q(u) == x))
                        and (x < Q(v) or (hi and x == Q(v)))
                        for u, v, lo, hi in report["gain"][0]
                    )
                    self.assertEqual(win, free < best)
