"""Independent power coefficients, dyadic positivity, and folded directions."""

import json
import unittest
from fractions import Fraction as Q
from itertools import combinations
from math import comb, lcm
from pathlib import Path

from composition.sixtyone.diagonal import expected


def weights(d, h, imag):
    x = Q(1, d)
    for k in range(1, h + 1):
        x *= Q(k, k + d)
        yield x if imag else x * k


def sign_controls(coeff, leaf):
    # Homogeneous substitution t=(b+(b+1)x)/(2^k(1+x)).
    b = int(leaf or "0", 2)
    a = 1 << len(leaf)
    q = [coeff[-1]]
    for i, c in enumerate(reversed(coeff[:-1]), 1):
        c *= a**i
        q = [
            c * comb(i, j)
            + (q[j] * b if j < i else 0)
            + (q[j - 1] * (b + 1) if j else 0)
            for j in range(i + 1)
        ]
    return q


class Heights(unittest.TestCase):
    def test_orders(self):
        data = json.loads(Path("artifacts/campaign61/diagonal.json").read_text())
        for d in range(2, 7):
            imag = d == 2
            panel = data["imaginary"] if imag else data["real"][str(d)]
            self.assertEqual(
                list(map(int, panel["negative"])),
                list(range(2, {2: 0, 3: 37, 4: 7, 5: 3, 6: 0}[d], 2)),
            )
            x, y, z, t = map(Q, panel["tail"])
            self.assertTrue(x > y > 0 and z > t > 0)
            for h in range(1, 60):
                a = list(weights(d, h, imag))
                den = lcm(*(x.denominator for x in a))
                coeff = [
                    4**j
                    * sum(
                        (-1) ** (i - j) * int(a[i] * den) * comb(i + j + 1, 2 * j + 1)
                        for i in range(j, h)
                    )
                    for j in range(h)
                ]
                if str(h) in panel["negative"]:
                    self.assertEqual(Q(coeff[0], den), Q(panel["negative"][str(h)]))
                    self.assertTrue(coeff[0] < 0 < sum(coeff))
                    continue
                leaves = panel["leaves"][str(h)]
                end = Q(0)
                for leaf in leaves:
                    self.assertEqual(end, Q(int(leaf or "0", 2), 2 ** len(leaf)))
                    end += Q(1, 2 ** len(leaf))
                    vals = sign_controls(coeff, leaf)
                    self.assertGreaterEqual(min(vals), 0)
                    self.assertGreater(vals[-1], 0)
                    if leaf.startswith("1"):
                        self.assertGreater(vals[0], 0)
                self.assertEqual(end, 1)

    def test_series(self):
        H = Q(1)
        for n in range(4, 2048):
            H += Q(1, n - 2)
            v = (2 * H + Q(1, n - 1) + Q(9, n) - Q(11, 2)) * (1 << (n.bit_length() - 1))
            self.assertEqual(v.denominator % 2, 1)
            self.assertEqual(v.numerator & -v.numerator, 2 ** expected(n))

    def test_angular(self):
        cs = []
        for x, y in [(2, 1), (3, 2), (4, 1), (5, 2), (6, 1), (5, 4)]:
            p = x * x + y * y
            a, b = 1, 0
            for j in range(1, 4):
                for _ in range(8):
                    a, b = a * x - b * y, a * y + b * x
                c = Q(a, p ** (4 * j))
                self.assertEqual(c.denominator, p ** (4 * j))
                self.assertEqual((c - 1).numerator % 128, 0)
                cs.append(c)
        for d in range(1, 8):
            for h in (1, 2, 4, 6, 9, 10, 21):
                values = []
                for c in cs:
                    u, v = 1, c
                    val = Q(1, d)
                    for w in weights(d, h, True):
                        val += w * v
                        u, v = v, 2 * c * v - u
                    values.append(val)
                self.assertEqual(len(set(values)), len(cs))
                if d <= 3:
                    derivative = sum(
                        (i + 1) * w for i, w in enumerate(weights(d, h, False))
                    )
                    for i, j in combinations(range(len(cs)), 2):
                        residual = (values[i] - values[j]) / (
                            (cs[i] - cs[j]) * derivative
                        )
                        self.assertTrue(
                            residual.denominator % 2 and residual.numerator % 2
                        )
