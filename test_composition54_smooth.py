"""Independent scheduling and naming tests for Campaign LIV."""

from collections import Counter
from functools import cache
from itertools import permutations
from math import factorial
from unittest import TestCase

from composition.fiftyfour.common import past
from composition.fiftyfour.renamed import transform
from composition.fiftyfour.smoothcuts import keys, unpack
from composition.fiftythree.radii import physical
from composition.fortysix.compiler import graph


class TestLater(TestCase):
    def test_decisions(self):
        z = past(54, "later")
        self.assertEqual(z["control"], [1114, 2450800, 20390])
        self.assertEqual(z["first"], 18)
        self.assertEqual(z["by_time"][18][0], 3940)
        self.assertEqual(z["peak"][18][0], 22)
        V = past(54, "smoothcuts")
        self.assertEqual(sum(V["by_step"]), 2128069)
        self.assertEqual(V["by_step"].index(max(V["by_step"])), 11)
        self.assertEqual(V["lower_bounds"][0][-1], [40, 60])
        # Plain recursion, no forced retirement, on two extremal trees.
        F = unpack(V)
        K = keys()
        for row in V["extrema"][:2]:
            k = row[0]
            m, L, E, D = graph(transform(k, list(range(50, 67))))
            a, b, c = D(m)
            self.assertEqual([c, a, b], row[3:6])
            self.assertEqual([a, b], F[K.searchsorted(k)].tolist())
            for fn in (L, E, D):
                fn.cache_clear()

    def test_physical(self):
        z = past(54, "renamed")
        self.assertEqual(sum(g["all"]["complete"] for g in z["groups"][1:]), 934560)
        self.assertEqual(
            sum(g["all"]["sold"]["loss"][0] for g in z["groups"][1:]), 11801092
        )
        for k, j, cases in z["examples"]:
            t = transform(k, z["groups"][j]["names"])
            ref = cases[0][1]
            for (bill, path, l, r), prefix in zip(cases, (48, 18, 19, 1), strict=True):
                b, q, s = physical(t, tuple(path))
                self.assertEqual([list(b), q, s], [bill, l, r])
                self.assertEqual(ref[:prefix], path[:prefix])
                self.assertLessEqual(
                    max(abs(i - ref.index(g)) for i, g in enumerate(path)), 4
                )
                self.assertTrue(all(not y & ~x for x, y in zip(l, r, strict=True)))
            if k != 543409:
                continue
            # Recompute the best cost without the C++ deadline shortcut.
            m, L, E, D = graph(t)

            @cache
            def price(m, L=L, E=E, ref=ref):
                if not m:
                    return 0
                i = 48 - m.bit_count()
                h = len(L(m))
                return (
                    max(h - 14, 0)
                    + max(h - 15, 0)
                    + min(
                        (price(u) for g, u in E(m) if abs(ref.index(g) - i) <= 4),
                        default=1000,
                    )
                )

            paid = 0
            for i, g in enumerate(ref[:20]):
                if i in (1, 18, 19):
                    b = cases[{1: 3, 18: 1, 19: 2}[i]][0]
                    self.assertEqual(paid + price(m), sum(b[:2]))
                paid += max(len(L(m)) - 14, 0) + max(len(L(m)) - 15, 0)
                m ^= 1 << g
            self.assertEqual(sum(cases[2][0][:2]) - sum(cases[1][0][:2]), 4)
            for fn in (L, E, D, price):
                fn.cache_clear()

    def test_all_permutations(self):
        z = past(54, "allnames")
        self.assertEqual(z["words"], 116820 * factorial(10))
        self.assertEqual(z["depth_seven"][:2], [2700, 0])
        self.assertEqual(z["depth_eight"][0], 0)
        self.assertEqual(z["uniform_totals"][-1], 0)
        self.assertEqual(len(z["varying"]), 1642)
        self.assertEqual(z["ranges"][1][-1], [8, 47])
        self.assertEqual(z["stop"]["canonical"][1], 14324342)
        self.assertEqual(z["stop"]["over"], 0)
        h = past(54, "namepolicies")
        self.assertEqual(h["best"], [150, 60480, 1, 241920])
        rules = [dict(zip(r[::2], r[1::2], strict=True)) for r in h["rules"]]
        mobile = (50, 51, 52, 54, 56, 57, 58, 60, 62, 63)
        relevant = sorted(set.union(*(set(r) for r in rules)) & set(mobile))
        self.assertEqual(relevant, [50, 51, 52, 62, 63])
        H = Counter()
        for perm in permutations(mobile, len(relevant)):
            p = dict(zip(relevant, perm, strict=True))
            p.update({53: 53, 61: 61})
            H[tuple(r[min(r, key=p.__getitem__)] for r in rules)] += factorial(5)
        self.assertEqual(H, {tuple(r[11:]): r[0] for r in h["profiles"]})
        good = [a for a in h["subsets"] if not a[3]]
        self.assertEqual([a[1] for a in good], [[37, 41, 64]])
        self.assertEqual(h["switches"], [91770, 8145])
        self.assertEqual(sum(h["physical"][2][2][:2]), z["best_and_worst"][0])
