from collections import Counter
from fractions import Fraction as Q
from itertools import product
from unittest import TestCase

import gmpy2 as g

from composition.fiftyfour import metric, perturb, portraits
from composition.fiftyfour.common import old, past
from composition.fiftythree.spaced import heights


class AnalyticTests(TestCase):
    def test_marker(self):
        M = metric.MARK
        self.assertEqual(heights(M)[0], Q(17600, 243))
        pad = "1" * 18 + M + "1" * 18
        for seq in product("01", repeat=10):
            w = "".join(seq)
            if heights(w)[1] > 70:
                continue
            s = w + pad
            self.assertEqual(s.find(M), len(w) + 18)
            self.assertLess(heights(s + s + s)[1], 94)

    def test_degree(self):
        for codes, k in ((metric.A, 4), (metric.B, 31)):
            graph, stats = metric.contexts(codes)
            for x, choice in graph.items():
                m = 0
                while len(choice) == 1:
                    m += 1
                    self.assertLess(m, k)
                    x = next(iter(choice)) + x[:-1]
                    choice = graph[x]
                self.assertEqual(set(choice), {"0", "1"})
            self.assertEqual(stats[-1], k - 1)

    def test_strips(self):
        records = past(54, "perturb")
        with g.context(precision=340):
            pi = g.const_pi()
            for row in records:
                for word, l, r, lo, hi in row["boxes"][-1]:
                    for i in (l, r, (l + r) // 2):
                        x = g.mpfr(i) / perturb.R
                        s, c = g.sin(pi * x), g.cos(pi * x)
                        u = 1 - c / 2 + (x / 2 + 0.25) * pi * s
                        d = u + row["sign"] * pi * s**7 * (8 * c**2 - s**2) / 2
                        self.assertTrue(lo < abs(d) * perturb.M < hi)
                        self.assertEqual(d < 0, word[0] == "1")
        for j in (0, 1):
            a, b, c = (row["dimensions"][j] for row in records)
            self.assertLess(a[2]["bound"], b[1]["bound"])
            self.assertLess(b[2]["bound"], c[1]["bound"])

    def test_squares(self):
        x = past(54, "portraits")
        previous = old("disks")["records"]
        for (window, name, tally, cells), z in zip(
            x["subdivide"], previous, strict=True
        ):
            self.assertEqual([window, name], z[:2])
            self.assertEqual(Counter("".join(c[-1] for c in cells)), tally)
            for (i, j, h), q in zip(cells, z[5], strict=True):
                self.assertEqual([i, j], q[:2])
                for a, label in enumerate(h):
                    self.assertIn(
                        q[3][-1][2][8 * (a // 32) + (a % 16) // 2], ["u", label]
                    )
        for _, c, h in x["growth"]:
            for m, t, _, records in h:
                self.assertEqual(len(c), len(records))
                a, b = portraits.center(portraits.U // 2, 0, m, t)
                self.assertLessEqual(abs(a.x - portraits.U // 2), a.r)
                self.assertLessEqual(abs(b.x - t * portraits.U), b.r)
