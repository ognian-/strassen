"""Independent LXV arithmetic controls."""

import json
import unittest
from fractions import Fraction
from itertools import product
from math import gcd
from pathlib import Path

from composition.sixtyfive import strata

DATA = Path(__file__).parent / "artifacts"
RECORD = json.loads((DATA / "campaign65/strata.json").read_text())


class TestStrata(unittest.TestCase):
    def test_traces(self):
        # Evaluate the formal cycle identity on independent integer functionals.
        for h, u, a, b, x, v, r, s in [
            (4, 9, 7, -4, 1, -1, 5, 11),
            (1, 3, 7, 9, 2, 4, 0, 1),
        ]:
            p = [a, b, h - u - a, h + u - b]
            q = [r, s, x - v - r, x + v - s]
            for j, k in product(range(4), repeat=2):
                got = sum(
                    c * y * z
                    for c, (y, z) in zip(
                        strata.orbit(j, k),
                        product((h, u, a, b), (x, v, r, s)),
                        strict=True,
                    )
                )
                t = h * x
                for d in (0, 2):
                    t -= p[(j + d) % 4] * q[(k + d) % 4] + (h - p[(d - j) % 4]) * (
                        x - q[(d - k) % 4]
                    )
                self.assertEqual(t, got)
                if (j - k) % 2:
                    self.assertEqual(got, u * v)

    def test_brackets(self):
        old = json.loads((DATA / "campaign64/strata.json").read_text())["holomorphic"]
        raw = RECORD["period"]
        q0 = Fraction(old["approx_times_10to60"], 10**60)
        delta = Fraction(6, 10**56)
        for tag, k in [("even", 2), ("integer", 1)]:
            a, b, c, d, limit = raw[tag]
            self.assertEqual(b * c - a * d, 1)
            self.assertLess(k * Fraction(a, b), q0 - delta)
            self.assertGreater(k * Fraction(c, d), q0 + delta)
            self.assertEqual(limit, b + d - 1)
            self.assertGreater(limit, 40 * old["excluded_through"])

    def test_height(self):
        r = RECORD["period"]
        for i, j, row in r["odd"]:
            a, b, c, d, m, n = row
            self.assertEqual((b * c - a * d, m, n, n % 2), (1, a + c, b + d, 1))
            tol = Fraction(i, 10**j)
            for step in (-1, 2):
                value = Fraction(r["angle_times_10to48"] + step, 10**48)
                self.assertGreater(b * value - a, tol * (b % 2))
                self.assertGreater(c - d * value, tol * (d % 2))
                self.assertLess(abs(n * value - m), tol)
        a, b, c, d, m, n = r["odd"][0][2]
        val = r["angle_times_10to48"]
        scale = 10**48
        self.assertEqual(
            next(
                k
                for k in range(1, 1500, 2)
                if min(k * val % scale, -k * val % scale) < scale // 1000
            ),
            n,
        )

    def test_graph(self):
        row = RECORD["degree_seven"][-1]
        self.assertEqual(set(row[1]), {pow(j, -1, 709) for j in (113, 596)})
        for a, b in product(range(-7, 8), repeat=2):
            if gcd(a, b) != 1:
                continue
            self.assertEqual(gcd(a, 7 * b, 7 * a), gcd(a, 7))
            x, y = 7 * b, 7 * a
            self.assertEqual(a * y - 7 * b * x, 7 * (a * a - 7 * b * b))


if __name__ == "__main__":
    unittest.main()
