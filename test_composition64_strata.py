"""Independent arithmetic and period controls on the LXIV graph comparisons."""

import json
import unittest
from fractions import Fraction as F
from itertools import product
from math import gcd
from pathlib import Path

from composition.sixtyfour import strata as s

DATA = json.loads(
    (Path(__file__).parent / "artifacts/campaign64/strata.json").read_text()
)


def qmul(u, v, d):
    a, b = u
    x, y = v
    return (a * x + d * b * y, a * y + b * x)


def qdot(x, y, d):
    products = [qmul(a, b, d) for a, b in zip(x, y, strict=True)]
    return tuple(map(sum, zip(*products)))


class TestStrata(unittest.TestCase):
    def test_powers(self):
        for d, frame in (
            (-2, [[1j, 1], [1, -1j]]),
            (-7, [[1j, -1, -1, -2], [1, 1j, -2, 1], [1, 2, 1j, -1], [2, -1, 1, 1j]]),
        ):
            rows = [[(int(z.real), int(z.imag)) for z in v] for v in frame]
            for i, j in product(range(len(frame)), repeat=2):
                self.assertEqual(qdot(rows[i], rows[j], d), (-int(i == j), 0))
        for v in product(range(4), repeat=4):
            if any(x % 2 for x in v):
                self.assertNotEqual(sum(x * x for x in v) % 8, 0)

    def test_farey(self):
        h = DATA["holomorphic"]
        a, b = h["left"]
        c, d = h["right"]
        q = F(h["approx_times_10to60"], 10**60)
        lo, hi = q - F(1, 10**52), q + F(1, 10**52) + F(1, 10**60)
        left, right = [F(x, 10**50) for x in h["times_10to50"]]
        self.assertTrue(left < lo < hi < right)
        self.assertEqual(b * c - a * d, 1)
        self.assertLess(F(a, b), lo)
        self.assertLess(hi, F(c, d))
        self.assertEqual(h["excluded_through"], b + d - 1)
        self.assertGreater(min(lo * b - a, c - hi * d), F(9, 10**27))
        self.assertLess(h["residual_times_10to62"], 10**5)

    def test_real_panel(self):
        p = [(x, 0) for x in (8, 0, -20, 0, 8216, 0, -12304, 0, 6150, 0, -1025)]
        for j in (0, 11, 23):
            series, imaginary, residual, size = s.approximation(p, j)
            self.assertFalse(any(imaginary))
            for x in (F(0), F(1, 2), F(1)):
                v = (x + j) / 24
                D = (2 - v * v) * (
                    v**4 * (2 - v * v) ** 2 + F(4, 1025) * (1 - v * v) ** 2
                )
                z = sum(y * x**k for k, y in enumerate(series)) / s.S
                self.assertTrue(0 < z <= size)
                self.assertLessEqual(abs(D * z * z - 1), residual)

    def test_signed_axes(self):
        for row in DATA["projections"]:
            p = row["prime"]
            for i, a, b, c, x, y in row["cuts"]:
                self.assertEqual((i * i + 1) % p, 0)
                self.assertEqual((a * (32 + i) + 32 - i) % p, 0)
                self.assertEqual((a + b - 1) % p, 0)
                self.assertEqual((c * (1 - a) + a) % p, 0)
                self.assertEqual([x, y], [int(b + 1 == p), int(c + 1 == p)])
            self.assertEqual({tuple(r[-2:]) for r in row["cuts"]}, {(1, 0), (0, 1)})
            # Direct conjugate ratio in Z[sqrt7], using the p²−1 power for both primes.
            m = p * p
            x, y = 1, 0
            u, v = -11 * pow(3, -1, m) % m, -4 * pow(3, -1, m) % m
            for b in bin(m - 1)[2:]:
                x, y = qmul((x, y), (x, y), 7)
                if b == "1":
                    x, y = qmul((x, y), (u, v), 7)
                x, y = x % m, y % m
            self.assertEqual(x, 1)
            self.assertEqual(y % p, 0)
            for root, b in row["graph"]:
                mult = 1 if root == "anti" else root
                self.assertEqual(-mult * (y // p) % p, b)
            self.assertEqual(pow(5, m - 1, m), (1 - row["five"] * p) % m)
            # A row plus its continuation fails exactly at a split eigenline.
            failed = [t for t in range(p) if (7 - 49 * t * t) % p == 0]
            self.assertEqual(len(failed), 0 if p == 13 else 2)

    def test_synchronized_residues(self):
        for d, e in ((4, 4), (8, 12), (16, 8)):
            g = gcd(d, e)

            def sign(seq, g=g):
                return sum(i * a for i, a in enumerate(seq)) % g

            self.assertEqual(sign([(-1) ** i for i in range(g)]), g // 2)
            # Every elementary rectangle generates an allowed zero-margin array.
            for i, j in product(range(1, d), range(1, e)):
                f = [0] * g
                for a, b, w in [(0, 0, 1), (i, j, 1), (i, 0, -1), (0, j, -1)]:
                    f[(a - b) % g] += w
                self.assertEqual(sign(f), 0)
            for i in range(g):
                values = [int(j == i) + int((j + i) % g == 0) for j in range(g)]
                self.assertEqual(sign(values), 0)
        # A symmetric four-step sequence contributes precisely its half-turn parity.
        for x, y, z in product(range(4), repeat=3):
            self.assertEqual((y + 2 * z + 3 * y) % 4, 2 * (z % 2))

    def test_negative_fiber(self):
        # Lines x0=i^a x1 and x2=zeta_8 i^b x3 at t=-1 over Q(sqrt(-2)).
        lines = list(product(range(4), repeat=2))

        def reading(D, x):
            return sum(-2 if x == v else int(x[0] == v[0] or x[1] == v[1]) for v in D)

        ruling = [(a, b) for a, b in lines if a % 2 and b % 2]
        B = [(1, 1), (1, 3)]
        conjugate = [(-a % 4, (1 - b) % 4) for a, b in B]
        for x in lines:
            self.assertEqual(
                reading(ruling, x) - 1, reading(B, x) - reading(conjugate, x)
            )
        self.assertEqual(sum(reading(ruling, x) - 1 for x in ruling), -4)
