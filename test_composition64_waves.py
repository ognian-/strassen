"""Independent arithmetic and exchanged jump checks, without rebuilding a spectrum."""

import json
import unittest
from fractions import Fraction as Q
from itertools import combinations
from math import gcd, lcm

from composition.sixtyfour import waves_labels as v


class Spectra(unittest.TestCase):
    def test_return(self):
        old = v.read("waves_placement", 64)["primitive"]
        for h, delta, rows in old:
            H = {i: sum(gcd(i, j) == 1 for j in range(1, i + 1)) for i in range(1, 181)}
            H[h] += delta
            c, t = {}, {}
            # Differentiate at the valuation of the first prime of each n.
            for n, delta_H in H.items():
                c[n] = delta_H - sum(c[k] * (n // k) for k in c if n % k == 0)
            for p in (2, 3, 5, 7, 11, 13, 17, 19):
                t = {}
                for n, y in H.items():
                    a = n
                    b = 0
                    while a % p == 0:
                        a //= p
                        b += 1
                    t[n] = y * b - sum(
                        H[n // k] * z for k, z in t.items() if n % k == 0
                    )
                    if n % h or not b:
                        continue
                    k, _w, z = rows[n // h - 1]
                    self.assertEqual(n, k)
                    self.assertEqual(t[n], Q(z) * b + (n - 1 if a == 1 else 0))
            self.assertEqual(
                c[h],
                delta
                + (
                    -1
                    if h in (5, 7, 11)
                    else 1
                    if h in (6, 10, 15)
                    else -1
                    if h == 30
                    else 0
                ),
            )
        self.assertEqual(old[0][-1][-1], [180, 0, "2"])
        self.assertEqual(old[1][-1][5], [36, 24, "0"])

    def test_timing(self):
        data = v.read("waves_cut", 63)
        signs = [g["codes"] for g in v.read("waves_exact", 61)["groups"][0]]
        B = v.read("waves_product", 62)["cuts"][1]
        hits = []
        for j, x in ((1, 1), (2, 2), (5, 3)):

            def value(t, r, j=j):
                return "1" in signs[r][t][:j] + signs[B[r]][t][j:]

            hits.append({t for t in range(243) if value(t, x) != value(t, x + 4)})
        self.assertEqual(list(map(len, hits)), [14, 10, 22])
        self.assertTrue(all(a & b for a, b in combinations(hits, 2)))
        self.assertFalse(set.intersection(*hits))
        self.assertEqual(data["edges"], 116)
        for i, j in ((2, 5), (6, 3)):
            self.assertTrue({i, 8 - i}.isdisjoint({j, 8 - j}))

    def test_displaced(self):
        r = v.read("waves_labels", 64)
        self.assertEqual(r["step"], lcm(30, 144))
        self.assertEqual(v.frames(), r["frames"])
        self.assertEqual(len(r["selections"]), 88)
        for j, t in enumerate(r["selections"]):
            s = 15655 + j // 8
            start = (2 * s - 1) ** 2 + s * (j % 8)
            for stride, pairs in zip((720, 30), t, strict=True):
                for a, b in pairs:
                    self.assertNotEqual(a, b)
                    self.assertEqual((a - b) % stride, 0)
                    self.assertTrue(start + 2 < min(a, b) < max(a, b) <= start + s - 2)
                    self.assertEqual(gcd(a, 30), 1)
        self.assertGreater(min(r["movement"][1]), 0.00048)
        self.assertLess(max(r["movement"][0]), -0.00048)

    def test_rounding(self):
        r = v.read("waves_labels", 64)
        for a, b in zip(r["unchanged"], r["archive"], strict=True):
            for x, y in zip(a, b, strict=True):
                self.assertLess(abs(x - y), 1e-8)
            self.assertLess(a[1], -1e-6)
        center = 4 * 15660**2 + 1
        F = json.loads(v.f.KEY.read_text())["6400"]["panels"]["zero"]
        p = v.poly(center, F)
        import cmath

        for offset in (-62500, 0, 62500):
            x = center + offset
            actual = -2 * sum(
                (x**-0.5)
                * cmath.exp(1j * u * cmath.log(x))
                * (1 + (0.75 - u**2 - 2j * u) / (24 * x * x))
                for u in map(float, F)
            )
            estimate = sum(z * (offset / 65536) ** j for j, z in enumerate(p))
            # Direct float phase evaluation has much larger error.
            self.assertLess(abs(estimate - actual.real), 2e-13)
