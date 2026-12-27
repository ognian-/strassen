"""Audit fourth-report prices and the matching dual without a matching solver."""

import unittest
from collections import Counter, defaultdict

from composition.fiftyfive.fourthlight import extend, name
from composition.fiftyfour.common import past


class TestLight(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g = extend()
        cls.R = past(55, "fourthlight")

    def test_incoming(self):
        g = self.g
        self.assertEqual(self.R["classes"][-1], [3094, 166, 690, 49, 117])
        old = past(54, "sixtyfour")["codes"]
        for Z, peak in [(self.R["fixed"]["twenty"], 20), (self.R["new"], 19)]:
            C = Z["codes"]
            new = self.R["lexical"]
            U, V = Z["dual"]
            self.assertEqual(len(set(C.values())), 126)
            spare = sorted(set(range(128)) - {C[k] for k in old})
            self.assertTrue(all(v <= 0 for v in V))
            arrivals = defaultdict(list)
            flips = 0
            for H, B in zip(g.H[1:], g.dates[1:], strict=True):
                count = Counter(name(g, x) for x in B)
                for s, w, x in H:
                    key = name(g, x)
                    m = g.seed[s]
                    f = 0
                    p = 0
                    for i in w:
                        m ^= 1 << i
                        q = C[name(g, m)]
                        if m == x and key in new:
                            arrivals[key].append((f, p, 8 * (count[key] - 1)))
                        f += (p ^ q).bit_count()
                        p = q
                    flips += f
                    self.assertLessEqual(f + 7 + 8 * (count[key] - 1), peak)
            self.assertEqual(flips, Z["total"])
            self.assertEqual(sum(U) + sum(V) + Z["constant"], flips)
            for i, k in enumerate(new):
                self.assertTrue(arrivals[k])
                for j, v in enumerate(spare):
                    if all(
                        f + (p ^ v).bit_count() + b + 7 <= peak
                        for f, p, b in arrivals[k]
                    ):
                        self.assertLessEqual(
                            U[i] + V[j],
                            sum((p ^ v).bit_count() for f, p, b in arrivals[k]),
                        )

    def test_closure(self):
        g = self.g
        Z = self.R["new"]

        def color(x):
            k = name(g, x)
            if k not in Z["codes"]:
                k = k.replace("k", "")
            return Z["codes"].get(k, Z["sink"])

        table = {}
        for x, j, y in g.edges:
            self.assertEqual(table.setdefault((color(x), j), color(y)), color(y))
        self.assertEqual(len(table), 937)
        self.assertEqual(Z["total"], 14165)
        self.assertEqual(sum(v for n, v in Z["perturbations"]), 62 * 65 + 62 * 61 // 2)
        self.assertEqual(self.R["fixed"]["twenty"]["total"], 18328)
        self.assertEqual([x[0] for x in self.R["raw"]["best"]], [30, 27])
        self.assertEqual(
            {i for i, h, *_ in self.R["raw"]["forced"] if h == 64}, {25, 30, 32, 35}
        )
