"""Independent installed readout tests and checks of the angular price game."""

import json
import unittest
from itertools import combinations, product
from math import gcd, prod

import numpy as np

from composition.campaign59 import ARCHIVE
from composition.fiftyeight.exterior import installed
from composition.fiftynine._installed import base, twice
from composition.fiftynine._relations import products
from composition.lix_pilot.tetrahedral import denominator, readouts


def read(name):
    return json.loads((ARCHIVE / (name + ".json")).read_text())


def propagate(s):
    t = [1]
    for v in s:
        t.append(t[-1] * v)
    return t[:-1]


def angle(x, i, W):
    # Direct readout recurrence on all output columns, without using the
    # row-coverage reduction. Common denominator 4*(2**24-1).
    return [
        sum(
            (1 << j)
            * v[(i + j) % 24]
            * (-1 if (x >> i ^ x >> ((i + j) % 24)) & 1 else 1)
            for j in range(24)
        )
        for v in W
    ]


class Cyclic(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cycles = read("cyclic")
        cls.h = read("orientations")
        cls.lists = read("anchors")
        cls.W = [r[49:] for r in twice()]
        cls.sensors = [[r[j] for j in cls.h["reference"]["cycle"]] for r in cls.W]

    def test_outer(self):
        a = np.array(
            [
                [z.get(ij, 0) for x, y, z in installed()]
                for ij in product([1, 2], repeat=2)
            ]
        )
        b = np.array([[-1, 0, 0, 1], [0, 0, -1, 0], [0, -1, 0, 0], [-1, 1, -1, -1]])
        np.testing.assert_array_equal(np.kron(a, b), self.W)
        self.assertEqual(len(self.cycles), 54)
        for i, r in enumerate(self.cycles):
            w, s = r["cycle"], r["signs"]
            n = 2 + i // 2
            self.assertEqual(len(set(w)), n)
            self.assertEqual(prod(s), (-1) ** i)
            a = 2**n - prod(s)
            projected = [
                sum(
                    (v[j] * t) << k
                    for k, (j, t) in enumerate(zip(w, propagate(s), strict=True))
                )
                for v in self.W
            ]
            g = gcd(a, *projected)
            self.assertEqual((r["order"], r["loss"], r["d"]), (a, g, 4 * a // g))
            self.assertEqual(
                r["prices"], [r["d"] // gcd(r["d"], x) for x in (1, 2, 88)]
            )
        self.assertEqual(max(x["loss"] for x in self.cycles), 273)

    def test_physical(self):
        a, b = self.h["controls"]
        for r in [*a, *b, self.h["reference"], self.cycles[-1]]:
            w, s = r["cycle"], r["signs"]
            bank = [v for j, v in enumerate(base) if j - 49 not in w]
            bank += [u for pair in products(w, s) for u in pair]
            self.assertEqual(denominator(readouts(bank, True)), r["d"])
        self.assertEqual({y["d"] for y in b if sum(y["signs"]) == 1}, {12, 36})

    def test_timing(self):
        q = self.h
        counts = dict(q["counts"])
        self.assertEqual(sum(counts.values()), 2**23)
        self.assertEqual(len(q["rare"]), 32)
        self.assertEqual(counts[273], 8)
        self.assertEqual(q["directed"], [48, 46, [[11, 12, 0], [11, 0, 12]]])
        rare = dict(q["rare"])
        r = next(k for k in rare if rare[k] == 273)
        for i, j in combinations(range(1, 25), 2):
            self.assertNotIn(r ^ ((1 << j) - (1 << i)), rare)
        self.assertEqual(q["full_pairs"], [[3, 15]])
        for i, t in enumerate(self.sensors):
            self.assertEqual(q["support"][i], [j for j, x in enumerate(t) if x])

    def test_prices(self):
        rare = dict(self.h["rare"])
        for x in self.lists:
            val = {a: v for a, v, *_ in x["certificates"]}
            for m, (v, a) in enumerate(zip(x["steps"], x["masks"], strict=True)):
                self.assertEqual(len(v), m + 1)
                self.assertEqual(sorted(v), v)
                self.assertEqual(v[0], 2)
                if m <= 11:
                    self.assertEqual(v[-1], 1 << (m + 1))
                    if m:
                        self.assertEqual(a[1], 1 + (1 << m))
                        self.assertEqual(v[1], v[-1])
                for i, z in enumerate(a):
                    self.assertEqual(z.bit_count(), i + 1)
                    self.assertLessEqual(z.bit_length(), m + 1)
                    self.assertEqual(val[z], v[i])
                    if i < m:
                        self.assertGreaterEqual(v[i], x["steps"][m - 1][i])
            # For every saved anchor menu compute its specific limiting pair at
            # every paid site. These are signed sums before the price multiplier.
            w = [self.sensors[i] for i in x["columns"]]
            cache = {}
            for a, v, c, h, r, y in x["certificates"]:
                self.assertNotEqual(rare[r], rare.get(r ^ y, 1))
                self.assertEqual((y ^ (y >> 1 | ((y & 1) << 23))).bit_count(), 2)

                def direct(k, cache=cache, w=w):
                    if k not in cache:
                        cache[k] = [angle(k, i, w) for i in range(24)]
                    return cache[k]

                g = direct(r)
                d = direct(r ^ y)
                gap = max(
                    abs(p - q)
                    for i in range(24)
                    if a >> i & 1
                    for p, q in zip(g[i], d[i], strict=True)
                )
                self.assertEqual(2 * v, gap)
        self.assertEqual(self.lists[0]["steps"][-1][8:], [1486848] * 16)
        self.assertEqual(self.lists[1]["steps"][-1][-2:], [8257536] * 2)
