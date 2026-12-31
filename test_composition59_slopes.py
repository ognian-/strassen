"""Independent recurrence and index checks for the slope family of Campaign LIX."""

import json
import unittest
from fractions import Fraction
from itertools import combinations
from math import gcd, lcm, prod

import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form

from composition.campaign59 import ARCHIVE


def read(name):
    return json.loads((ARCHIVE / (name + ".json")).read_text())


class Slope(unittest.TestCase):
    def test_splits(self):
        for r in read("branches"):
            weights = [Fraction(1)]
            for j, m, n, s in r["splits"]:
                self.assertIn(s, (-1, 1))
                u = weights[j] / (m + n)
                weights[j : j + 1] = [n * u, m * u]
            w = [x / q for x, q in zip(weights, r["scale"], strict=True)]
            self.assertEqual(list(map(str, w)), r["coefficients"])
            self.assertEqual(2 * lcm(*(v.denominator for v in w)), r["d"])
        self.assertEqual(read("branches")[5]["prices"], [2048, 1024, 256])

    def test_lattice(self):
        d = read("slopes")
        for r in d["examples"] + d["deletion"]:
            X = sp.Matrix(
                [[a, a * b] for a, b in zip(r["stored"], r["slopes"], strict=True)]
            ).T
            H = hermite_normal_form(X)
            self.assertEqual(r["d"], 2 * H[0, 0])
            self.assertEqual(X * sp.Matrix(r["read"]), H[:, 0])
            self.assertEqual(
                -r["reference"],
                r["sign"]
                * sum(
                    t * q * z * z
                    for t, q, z in zip(r["read"], r["stored"], r["slopes"], strict=True)
                ),
            )
        self.assertEqual(
            [len({r[2][i] for r in d["protected"]}) for i in range(3)], [128, 128, 64]
        )
        self.assertGreater(min(r["d"] for r in d["deletion"][1:]), 2)

    def test_realizations(self):
        a = read("slopes")["weights"]
        A = read("peak")
        for i, pair in enumerate(A["retained"]):
            keep = [
                1 + prod(a) // x for j, x in enumerate(a) if j < 2 or i >> (j - 2) & 1
            ]
            # For fixed constant and linear moment the quadratic moment moves
            # in multiples given by the index ratio of the two integer lattices.
            index = gcd(*(abs(x - y) for x, y in combinations(keep, 2)))
            cubic = gcd(
                *(abs((x - y) * (x - z) * (y - z)) for x, y, z in combinations(keep, 3))
            )
            for s, row in zip((1, -1), pair, strict=True):
                m = row["scale"] // 2
                self.assertEqual(row["step"] * index, cubic)
                self.assertEqual(m, index)
                for k, ((v, j), b) in enumerate(
                    zip(row["lifts"], row["residues"], strict=True)
                ):
                    self.assertEqual(sum(v), m)
                    self.assertEqual(
                        sum(x * y for x, y in zip(v, keep, strict=True)), 0
                    )
                    self.assertEqual(
                        sum(x * y * y for x, y in zip(v, keep, strict=True)), b
                    )
                    self.assertLessEqual(max(map(abs, v)), row["peak"])
                    self.assertLessEqual(abs(s * b + 2 * m * k), row["peak"])
                v, w = row["residues"]
                self.assertEqual(row["peak"], max(2 * m, abs(v), abs(s * w + 2 * m)))
        self.assertEqual(A["retained"][86][0]["lifts"][0][1], 3)

    def test_minimum(self):
        A = read("peak")
        for r in A["tariffs"]:
            s = r["orientation"]

            def dist(t):
                p = 446185740
                return min(t % p, (-t) % p)

            vals = []
            for t in range(1, 8010):
                b = max(2 * t, dist(111779340 * t), dist((s * 111779340 + 2) * t))
                if not vals or b < vals[-1][1]:
                    vals.append((2 * t, b))
            self.assertEqual(vals, [(z["scale"], z["peak"]) for z in r["frontier"]])
            self.assertEqual(vals[-1][0], 958)
            self.assertGreaterEqual(2 * r["stop"], vals[-1][1])
