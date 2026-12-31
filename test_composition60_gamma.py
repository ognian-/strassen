"""Independent exact controls on the LX block and end-gap bounds."""

import json
import unittest
from fractions import Fraction as Q
from math import comb, isqrt
from pathlib import Path

from composition.sixty import cap, gamma

ROOT = Path(__file__).parent / "artifacts" / "campaign60"


class Calendar(unittest.TestCase):
    def test_examples(self):
        for u in (Q(1, 8), Q(1, 4), 2, 3, 4, 5):
            for m in range(10):
                for i in range(12):
                    s = m * gamma.SLOPE / 10
                    q = Q(i, 40)
                    r, t = gamma.answer(u, s, q)
                    k = (1 - gamma.H) * r
                    a = min(gamma.G, max(0, k - s) / u)
                    local = gamma.G + 5 * (gamma.G - a) + max(0, a * u - q)
                    self.assertEqual(min(local, 1), r)
                    if local != 1:
                        self.assertEqual(t, 0)
        self.assertEqual(gamma.answer(5, 0, gamma.A), (1, 1))
        self.assertEqual(gamma.answer(3, Q(1, 16), Q(1, 20))[0], Q(144082, 164605))

    def test_claimed_owners(self):
        data = json.loads((ROOT / "gamma.json").read_text())
        for n in range(3, 7):
            self.assertEqual(sum(data["banks"][str(n)]), n * 4 * 5 ** (n - 3))
        self.assertEqual(gamma.graph(6, [3, 1, 1, 0, 4, 0]), 1)


class Terminal(unittest.TestCase):
    def test_quartic_certificate(self):
        table = json.loads((ROOT / "cap.json").read_text())
        for start, key, j, bound in [
            (Q(81, 755), "pieces", Q(256, 81), Q(227, 200)),
            (Q(1, 7), "without_time", Q(2), Q(1)),
        ]:
            x = start
            for row in table[key]:
                a, b, m = map(Q, row)
                self.assertEqual(a, x)
                self.assertLessEqual(m, bound)
                # Reconstruct Bernstein coefficients via polynomial coefficients.
                from sympy import Poly, symbols

                z = symbols("z")
                s = a + (b - a) * z
                V = Poly(
                    (1 - s) ** 4
                    + ((1 + j) * 4 * s * (1 - s) - 2 * (1 - s) ** 2) ** 2 / (4 * j),
                    z,
                )
                self.assertEqual(
                    max(
                        sum(V.nth(i) * Q(comb(k, i), comb(4, i)) for i in range(k + 1))
                        for k in range(5)
                    ),
                    m,
                )
                x = b
            self.assertEqual(x, 1)
        self.assertEqual(cap.ball(Q(2)), 1)

    def test_upper_sum(self):
        # Independent integer denominator, including downward square root.
        n = 64
        weight = 0
        total = 0
        for i in range(1, 2 * n + 1):
            # Clear 12800*n^10 in the radial cdf by an integer lcm.
            def mass(p):
                return (
                    12800 * p**5 * n**5
                    - 10000 * p**6 * n**4
                    + 1250 * p**8 * n**2
                    - 75 * p**10
                )

            for j in range(2 * n):
                d = (mass(i) - mass(i - 1)) * min(2 * j + 1, 4 * n - 2 * j - 1)
                self.assertGreater(d, 0)
                den = 200 * 81 * (2 * n + j) ** 2 * 11499**2
                diff = den - (227 * 81 * (2 * n + j) ** 2 + 64 * 200 * i * i) * 10000**2
                v = isqrt(max(0, diff) * 10**12 // den)
                score = (
                    66 * 10**18
                    if diff <= 0
                    else 33 * 10**18 - 42 * v * 10**12 + 14 * v**3
                )
                total += d * score
                weight += d
        self.assertEqual(weight, 12800 * n**10 * 2 * n * n)
        self.assertEqual(total // (weight * 66 * 10**12), 493638)
