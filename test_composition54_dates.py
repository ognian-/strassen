"""Independent execution checks, including negative price certificates."""

import itertools
from functools import cache
from unittest import TestCase

from composition.fiftyfour.common import old, past
from composition.fiftyfour.dateadvice import D, huffman
from composition.fiftyfour.strides import PRE


class TestDate(TestCase):
    def test_strides(self):
        T = past(54, "strides")
        H = past(54, "latepilot")
        self.assertEqual(len(T), 5)
        distinct = set()
        sums = {}
        for (start, h), (s, A, B), (t, data) in zip(PRE, T, H, strict=True):
            self.assertEqual(s, t)
            self.assertEqual(h, s)
            self.assertEqual(
                [x["seed"] for x in A], list(range(start, start + h * 24, h))
            )
            for x, y in zip(A, B, strict=True):
                distinct.add(x["seed"])
                self.assertEqual(x["seed"], y[0])
            for name, gain, worst, bad, trace in data["scores"]:
                self.assertEqual(sum(r[4] for r in trace), gain)
                self.assertEqual(max(r[5] for r in trace), worst)
                self.assertEqual([r for r in trace if r[5] > 3], bad)
                self.assertEqual(
                    sum(r[2] for r in trace),
                    sum(
                        a != b
                        for a, b in itertools.pairwise([15] + [w[1] for w in trace])
                    ),
                )
                if name == "flag" and bad:
                    self.assertEqual(bad[0][0], 66376)
                summed = sums.setdefault(name, [0, 0, 0])
                summed[0] += gain
                summed[1] = max(summed[1], worst)
                summed[2] += len(bad)
        self.assertEqual(len(distinct), 120)
        self.assertEqual(sums["last"], [30241, 2, 0])
        self.assertEqual(sums["first"], [30092, 42, 4])
        self.assertEqual(sums["duplicate"], [-197673, 207453, 11])
        self.assertEqual(sums["flag"], [-175558, 205790, 1])

    def test_timing(self):
        data = past(54, "dateadvice")
        self.assertEqual(old("dates")["regret"], [r[-1] for r in data["instances"]])
        for j, L, R, q, r, _, _ in data["dates"]:
            self.assertEqual(q, max(len(L), len(R)))
            # Maximum matching on distinguished pairs retaining timing.
            possible = {
                (a, b)
                for a, b in itertools.combinations(D, 2)
                if a in L and b in R and j <= a
            }
            self.assertEqual(13 - r, int(bool(possible)))
            self.assertLessEqual(len({a for a, _ in possible}), 1)
        self.assertEqual(min(z[4] for z in data["dates"]), 12)
        self.assertEqual(min(z[3] for z in data["dates"]), 7)
        for j, G in data["conditional"]:
            if j:
                self.assertEqual(j, min(G))
                self.assertEqual(
                    len({data["instances"][d - 6][1][j] for d in G}), len(G)
                )

    def test_cost(self):
        # Ordered arbitrary binary splits by count of double and single leaves.
        @cache
        def rec(a, b):
            if a + b <= 1:
                return 0
            return (
                2 * a
                + b
                + min(
                    rec(i, j) + rec(a - i, b - j)
                    for i in range(a + 1)
                    for j in range(b + 1)
                    if 0 < i + j < a + b
                )
            )

        for n in range(1, 18):
            for m in range(n // 2 + 1):
                self.assertEqual(
                    rec(m, n - 2 * m), huffman([1] * (n - 2 * m) + [2] * m)[0]
                )
        for q, G, bits, p, u, v, x, y in past(54, "dateadvice")["advice"]:
            self.assertEqual(p, rec(13 - q, 2 * q - 13))
            self.assertEqual(u, 49)
            self.assertEqual(v, p + 13)
            self.assertEqual(y, 64 * x)
            self.assertEqual(sum(len(g) * len(b) for g, b in zip(G, bits)), p)

    def test_profiles(self):
        W = old("dates")["regret"]
        H = past(54, "datefront")["protocols"]
        for name, results in H.items():
            causal = name in ("causal", "right_now", "public_now")
            tariff = name not in ("free", "none", "causal")
            fees = 64 if name == "all" else int(tariff and name != "bit")
            menu = (
                []
                if name == "none"
                else [11]
                if name.startswith("public")
                else range(6, 18)
            )

            def value(j, a, d, name=name, tariff=tariff, fees=fees):
                extra = (
                    0
                    if not j
                    else 1
                    if name == "bit"
                    else fees * (8 if d <= j else 55) * int(a > j)
                )
                return W[d - 6][a - 6] + int(tariff and a != 15) + extra

            for q, cost, _, program in results:
                self.assertLessEqual(len(program), q)
                self.assertEqual(sorted(d for _, g in program for d in g), list(D))
                for (j, a, b), g in program:
                    self.assertTrue(j in menu or (j == 0 and a == b))
                    if causal:
                        self.assertGreaterEqual(min(a, b), j)
                    for d in g:
                        self.assertLessEqual(value(j, a if d <= j else b, d), cost)
                if cost == 0:
                    continue
                # Independent infeasibility below price. Take unions of feasible
                # masks separately on each side of each threshold.
                M = {sum(1 << (d - 6) for d in D if value(0, a, d) < cost) for a in D}
                for j in menu:
                    R = [a for a in D if not causal or a >= j]
                    U, V = [
                        {
                            sum(
                                1 << (d - 6)
                                for d in D
                                if (d <= j) == f and value(j, a, d) < cost
                            )
                            for a in R
                        }
                        for f in (True, False)
                    ]
                    M.update(x | y for x in U for y in V)
                M = {x for x in M if not any(x != y and x | y == y for y in M)}
                L = {0}
                for _ in range(q):
                    L = {x | y for x in M for y in L}
                self.assertNotIn(8191, L)
