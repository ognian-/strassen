"""Literal ranked clocks at switching witnesses and nearby caps."""

from itertools import combinations
from unittest import TestCase

from gmpy2 import mpq as Q

from composition.fiftyfour._drift import DEN, jobs
from composition.fiftyfour.common import past


def comparison(i, u, t, edits):
    M = []
    B = []
    for j, (x, y, z) in enumerate(jobs()[i]):
        B.append(abs(x + t * y))
        M.append(abs(x + t * (y + u * z * (1 + edits.get(j, 0)))))
    M.sort()
    B.sort()
    return M[-5] * B[-1] - M[-1] * B[-5]


def early(u, amount):
    V = jobs()[1]
    x, y, z = V[9]
    a, b, c = V[10]
    h = (a - x) / (y - b + u * ((1 + amount) * z - c))
    return comparison(1, u, h, {8: -amount, 9: amount})


class ClockPurchase(TestCase):
    def test_cells(self):
        p = past(54, "independent")
        self.assertEqual(len(p["cells"]), 134)
        self.assertEqual(sum(p["cells"]), 9850)
        self.assertEqual(len(p["exceptions"]), 18)
        for t in p["sides"]:
            self.assertEqual(t["distinct"], [1] * 20 + [5, 5])
            self.assertEqual(len(t["orders"]), 9)
            self.assertTrue(all(min(u[-1], v[-1]) > 0 for u, v in t["orders"]))

    def test_caps(self):
        r = past(54, "clockcaps")
        self.assertEqual(sum(v[1] for v in r["pairs"]), 231)
        self.assertEqual([len(t) for t in r["changes"]], [5, 6])
        self.assertEqual(r["fixed"][1][0], r["fixed"][2][0])
        self.assertNotEqual(r["pairs"][0][-1][1][0], r["pairs"][0][-1][2][0])
        for steps, N in zip(r["changes"], r["N"][1:3], strict=True):
            for after, before, cut, costs in steps:
                u, v = map(Q, (after, before))
                a, b = (Q(x, 10**38) for x in cut)
                self.assertLess(early(u, a), 0)
                self.assertGreater(early(u, b), 0)
                self.assertLess(early(v, b), 0)
                self.assertGreater(costs[0][0], costs[1][1])
                self.assertGreater(u.denominator + v.denominator, N)
                self.assertEqual(
                    u.numerator * v.denominator - u.denominator * v.numerator, 1
                )
        for n, (s, t, (a, b)) in zip(r["N"], r["fixed"], strict=True):
            u, v = map(Q, (s, t))
            self.assertLessEqual(max(u.denominator, v.denominator), n)
            self.assertGreater(u.denominator + v.denominator, n)
            self.assertEqual(
                u.denominator * v.numerator - u.numerator * v.denominator, 1
            )
            self.assertLess(early(u, Q(1, DEN)), 0)
            changes = {8: Q(-1, DEN), 12: Q(-1, DEN)}
            self.assertLess(comparison(13, u, Q(a, 10**36), changes), 0)
            self.assertGreater(comparison(13, u, Q(b, 10**36), changes), 0)

    def test_disclosure(self):
        p = past(54, "clockflags")
        self.assertEqual(p["threshold"], 473859)
        self.assertEqual(len(p["classes"]), 41)
        for h in p["classes"]:
            self.assertEqual(h["menu"].bit_count(), len(h["pack"]))
            self.assertTrue(all(w & h["menu"] for w in h["allowed"]))
            for i, j in combinations(h["pack"], 2):
                self.assertFalse(h["allowed"][i] & h["allowed"][j])
            self.assertEqual(h["start"] == 473859, h["value"] != h["blind"])
        self.assertEqual(h["flags"], [12])

    def test_small(self):
        p = past(54, "clocklow")
        lo = 2
        for row in p["successive"]:
            u = Q(row["slope"])
            self.assertEqual(u.denominator, lo)
            a, b = map(Q, row["heights"])
            changes = {i: Q(v, DEN) for i, v in row["drift"]}
            self.assertLess(comparison(13, u, a, changes), 0)
            self.assertGreater(comparison(13, u, b, changes), 0)
            for x, y in row["allowed"]:
                for d in range(1, row["last"] + 1):
                    l = -(-x * d // 10**30)
                    h = y * d // 10**30
                    if h >= l:
                        self.assertEqual(l, h)
                        self.assertEqual(Q(l, d), u)
            lo = row["last"] + 1
        self.assertEqual(lo, 4979)

    def test_private(self):
        p = past(54, "clockprivate")
        self.assertEqual(sum(p["cells"]), 9824)
        self.assertGreater(p["separations"]["gap"], 0)
        for t, z in zip(
            p["prices"][1:], past(54, "clockcaps")["pairs"][0][-1], strict=True
        ):
            u = Q(z[0])
            self.assertLess(t["late_group"][1], t["early_group"][0])
            self.assertLess(t["early_group"][1], t["rank_change"][0])
            self.assertLess(t["rank_change"][1], t["value_change"][0])
            a, b = [Q(x, 10**38) for x in t["at_limit"]]
            for j in (18, 22):
                for beta in (-1, 1):
                    drift = {20: -Q("0.26325"), 21: beta * Q("0.26325")}
                    self.assertLess(comparison(j, u, a, drift), 0)
                    self.assertGreater(comparison(j, u, b, drift), 0)
                    for k in (6, 10, 13, 15):
                        self.assertLess(comparison(k, u, b, drift), 0)
