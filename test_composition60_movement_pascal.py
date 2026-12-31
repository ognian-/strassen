"""Verify corners in unprojected coordinates and the independent slope ranges."""

from itertools import product
from math import sqrt
from unittest import TestCase

from composition.fiftyseven.movement import read


class Contacts(TestCase):
    def test_vertices(self):
        for i, event in enumerate(read("movement_pascal", 60)["events"]):
            m, n, *_, u = [sum(q) / 2e20 for q in event["coordinates"]]
            q = m + u

            def site(a, b):
                return sqrt((a + 0.5) / (2 + a + b)), sqrt((b + 0.5) / (2 + a + b))

            def project(w):
                X, Y = w
                return Y / (1 + X), (1 - X) / (1 + X)

            z, b = project(site(q + n + u, 0))
            p, v = project(site(m, n + u))
            h = (v - b) / (p - z)
            c = (h + sqrt(h * h - 4 * (z * h - b))) / 2
            x = h - c
            l, j = project(site(m, 0))
            t = (j - l * x) / (l - x)

            def slack(a, b, P):
                X, Y = P
                return 1 + a * b - (1 - a * b) * X - (a + b) * Y

            for d, e, f, k in product([0, 1], repeat=4):
                W = site(m + d * u + e * (n + f * u), k * (n + f * u))
                self.assertGreaterEqual(slack(x, t, W), -1e-12)
                self.assertGreaterEqual(slack(t, c, W), -1e-12)
                self.assertLessEqual(slack(x, c, W), 1e-12)
            self.assertAlmostEqual(slack(t, c, site(q, n)), 0, 12)
            if not i:
                self.assertAlmostEqual(t, (5 + 2 * sqrt(6)) * x, 12)
            else:
                self.assertAlmostEqual(slack(t, c, site(m + n + u, n + u)), 0, 12)
            if i == 3:
                left, right, _ = event["slopes"]
                self.assertLess(right[1], 0)
                self.assertGreater(left[0], 0)

    def test_cover(self):
        c = read("movement_pascal", 60)
        for q in c["cover"]:
            self.assertLess(q["bound"], 10**8)
            self.assertGreater(min(q["guards"]), 0)
            self.assertLess(q["rates"][2][1], 0)
        box = c["rectangle"]
        self.assertEqual(box["tiles"], 176 * 28)
        a, b, d, e, r = box["partial_and_peak"]
        self.assertGreater(a[0], 0)
        self.assertLess(d[1], 0)
        self.assertLess(e[1], b[0])
        self.assertLess(r[1], 0)
