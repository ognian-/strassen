"""Independent counts for partial chart tests and paid order policies."""

from fractions import Fraction
from itertools import combinations, permutations
from unittest import TestCase

from composition.fiftyfour.chartlearn import mix, signature
from composition.fiftyfour.chartmasks import physical
from composition.fiftyfour.common import past
from composition.fiftyfour.orderflips import patterns
from composition.fiftythree._frames import basis, direct
from composition.fiftythree.pencils import solve


class PartialPanels(TestCase):
    def test_histogram(self):
        D = past(54, "chartmasks")
        H = D["exact"]
        self.assertEqual(sum(H), 1 << 36)
        self.assertEqual(H[-1], 71793)
        self.assertEqual(
            [x for x, c in enumerate(H) if not c],
            [x for x in range(128) if x.bit_count() == 6],
        )
        for P, n in enumerate(D["allPass"]):
            self.assertEqual(n, sum(c for m, c in enumerate(H) if m & P == P))
        for m, U in D["blockers"]:
            X = mix(physical(U))
            self.assertFalse(direct(basis(X)))
            self.assertIsNone(solve(X)[0])
            self.assertEqual(signature(X), m ^ 127)

    def test_shortest(self):
        D = past(54, "chartmasks")
        N = D["allPass"]

        def cost(L):
            p = n = 0
            for i in L:
                n += N[p]
                p |= 1 << (i - 1)
            return n

        i, j, *_ = past(54, "chartlearn")["all"]["best"]
        self.assertEqual(
            (i, tuple(j)), min((cost(L), L) for L in permutations(range(1, 8), 6))
        )
        w = past(54, "chartfresh")
        self.assertEqual(w["addedPositive"], 256)
        self.assertEqual(w["randomPositive"], 0)
        self.assertEqual(w["previous"], 132944)
        for k, r in w["prices"].items():
            self.assertEqual(r["frozen"][0] - r["refit"]["best"][0], 27, k)

    def test_reversal(self):
        def hit(V, cap):
            count = 0
            for j, k in enumerate(V):
                if k in V[:j]:
                    i = max(i for i in range(j) if V[i] == k)
                    count += len(set(V[i + 1 : j])) < cap
            return count

        def gain(V):
            return (
                hit([i for i in V if i < 24], 24)
                + hit([i for i in V if i >= 24], 72)
                - hit(V, 96)
            )

        S = past(54, "orderflips")
        for k, (u, v) in patterns().items():
            self.assertEqual(sorted(u), sorted(v))
            self.assertEqual(gain(u) * gain(v), -1)
            n, _, R = S["replays"][k]
            self.assertEqual(n, len(u))
            self.assertEqual((R[0][1][1], R[0][2][1]), (gain(u), gain(v)))
            self.assertTrue(all(x[1] * y[1] >= 0 for q, x, y in R[1:]))
        self.assertEqual([len(v[0]) for v in patterns().values()], [99, 171, 194])

    def test_live(self):
        for name, count in (("chartstream", 210), ("chartalternating", 208)):
            x = past(54, name)
            self.assertEqual(len(x["rows"]), count)
            for k, raw, ns in x["rows"]:
                F = dict(zip(x["fields"], raw, strict=True))
                self.assertEqual(len(ns), 3)
                self.assertGreater(min(ns), 0)
                if k[2]:
                    self.assertLessEqual(F["peak"], k[2])
                    self.assertEqual(
                        F["queries"], F["bypass"] + F["hits"] + F["misses"]
                    )
                    self.assertEqual(F["misses"], F["evictions"] + F["discarded"])
                    self.assertGreaterEqual(F["linkWrites"], 2 * F["misses"])
        D = past(54, "chartbillcheck")
        self.assertEqual(D["checks"], [195, 15])
        self.assertEqual(D["cold"][0][1][1][3:5], [215934, 29683])
        self.assertEqual(D["cold"][1][1][1][-1][-1][1:3], [126, 360])

    def test_thresholds(self):
        for cap, x in past(54, "chartlimits")["byCapacity"]:
            for f, _ in x:
                self.assertLess(Fraction(f[0][1]), 1)
                self.assertEqual(Fraction(f[-1][1]), 0)
                for a, b in combinations(f, 2):
                    self.assertLess(Fraction(a[0]), Fraction(b[0]))
                    self.assertGreater(Fraction(a[2]), Fraction(b[2]))
        a = past(54, "charttariff")["byCapacity"]
        self.assertEqual(a[1][2][1][1][0], ["0", "24125"])
        for c, groups, _ in a:
            for alpha, choices in (g[0] for g in groups):
                self.assertEqual(alpha, 1)
                self.assertEqual(len(choices[0][0]), 1)
                self.assertEqual(choices[0][1][3], 2)
