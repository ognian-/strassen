"""Independent finite tests for the arithmetic tensor curve transfers."""

from fractions import Fraction as Q
from itertools import combinations, permutations
from math import gcd
from unittest import TestCase

from sympy import ZZ, Matrix
from sympy.matrices.normalforms import smith_normal_form

from composition.sixtytwo import atc


class CurveTests(TestCase):
    def test_common_half(self):
        def add(p, q):
            x, y = p
            u, v = q
            if x == u and (y + v) % 13 == 0:
                return None
            num, den = (3 * x * x - 25, 2 * y) if p == q else (y - v, x - u)
            slope = num * pow(den, -1, 13) % 13
            w = (slope * slope - x - u) % 13
            return (w, (slope * (x - w) - y) % 13)

        one, two = [((-10 + 5 * i) % 13, (25 + 25 * i) % 13) for i in [5, -5]]
        for p in (one, two):
            x, y = p
            self.assertEqual((y * y - x**3 + 25 * x) % 13, 0)
            self.assertEqual(add(p, p), (9, 6))
        delta = add(one, (two[0], -two[1]))
        self.assertEqual(delta, (8, 0))
        self.assertIsNone(add(delta, delta))

    def test_section(self):
        for p in [2, 3, 5, 7]:
            for a in range(1, 5):
                n = p**a
                units = [u for u in range(n) if u % p]
                for c in range(n):
                    count = c - c // p
                    # The count of units below n-c is independent of the next digit.
                    self.assertEqual(len(units) - (n - c - 1 - (n - c - 1) // p), count)
                    if p == 2 and a >= 2:
                        high = [(-1) ** ((u + c) // n) for u in units]
                        signed = sum(
                            x * (-1) ** (2 * u // n) for u, x in zip(units, high)
                        )
                        self.assertEqual(
                            abs(signed), 2 * min(count, len(units) - count)
                        )
                        self.assertGreaterEqual(
                            2 * max(abs(sum(high)), abs(signed)), len(units)
                        )

    def test_building(self):
        # Even moments of the two loops depend only on r squared.
        for sign, expected in [(0, 75), (1, 79), (-1, 79)]:
            # Remove square roots by scaling all steps by sqrt(2).
            # A downward edge now accounts for the scaling of both steps.
            v = [1, 0, 0]
            for _ in range(6):
                a, b, c = v
                v = [sign * a + (2 if sign else 3) * b, a + 2 * c, b]
            self.assertEqual(v[0], expected)
        self.assertEqual(75 + 3 * 2**2, 87)
        self.assertEqual(
            atc.tree(2, Q(1, 2))[0], str(Q(5, 4) ** 3 + 2 * Q(5, 4) ** 2 + 2 * Q(5, 4))
        )

    def test_timing_and_lattice(self):
        self.assertEqual(atc.delays()["three"][0], ["1/2", "1/2", "1/4", "-3/4"])
        for d in range(6):
            b = 3
            g = Matrix(atc.kernel(d + 1, Q(1, b)))
            self.assertEqual(g.det(), 1)
            for powers, expected in [
                ([2 * d] * (d + 1), [1] + [b ** (2 * d + 2)] * d),
                (range(d, 2 * d + 1), atc.lattice(d, b)),
            ]:
                a = Matrix.diag(*(b**i for i in powers)) * g
                s = smith_normal_form(a, domain=ZZ)
                self.assertEqual([abs(k) for k in s.diagonal()], expected)
            big = Matrix(atc.kernel(d + 4, Q(1, b)))
            self.assertEqual(big[::2, : d + 1].rank(), d + 1 - d // 2)

    def test_two_hidden(self):
        for r in (Q(1, 2), Q(1, 3), Q(1, 7)):
            by_ratio = {}
            for x, y, z in combinations([r, 0, r * r, 0, 1], 3):
                self.assertFalse(x == y == z)
                key = None if z == x else (y - x) / (z - x)
                self.assertEqual(by_ratio.setdefault(key, (x, y, z)), (x, y, z))
            self.assertEqual(len(by_ratio), 9)

    def test_orientation(self):
        def weights(pair):
            a, b = pair
            return [((x + 1) % 3) - 1 for x in (a, b, a + b, a - b)]

        def sign(a, b):
            p = 9
            for x, y in zip(weights(a), weights(b)):
                p *= x + 2 * y
            return p

        labels = [(1, 0), (0, 1), (2, 2)]
        for i, a in enumerate(labels):
            self.assertEqual(sign(a, labels[(i + 1) % 3]), -54)
        for word in permutations(labels):
            self.assertEqual({sign(x, y) for x, y in combinations(word, 2)}, {-54, 54})

    def test_guarded_words(self):
        m = {"g": Matrix([[34, 21], [21, 13]]), "h": Matrix([[97, -231], [21, -50]])}
        m.update({x.upper(): y.inv() for x, y in m.items()})

        def matrix(word):
            a = Matrix.eye(2)
            for x in word:
                a *= m[x]
            return a

        words = [
            "ggggh",
            "ggghh",
            "gghgh",
            "gghGh",
            "gghhh",
            "ggHgh",
            "ggHGh",
            "ghggh",
            "ghghh",
        ]
        rows = []
        for word in words:
            a, b, c, d = matrix(word)
            rows.append(
                [
                    a * a,
                    a * b,
                    b * b,
                    2 * a * c,
                    a * d + b * c,
                    2 * b * d,
                    c * c,
                    c * d,
                    d * d,
                ]
            )
        self.assertEqual(Matrix(rows).det() % 29, 1)
        self.assertEqual(
            [matrix(x).trace() for x in words[1:3]], [-183060817, 146001035]
        )

    def test_square(self):
        def angular(n):
            return sum(
                2 * Q(n**4 - 6 * n * n * t * t + t**4, (n * n + t * t) ** 2) ** 2 - 1
                for t in range(1, n + 1)
                if gcd(n, t) == 1
            )

        self.assertNotEqual(angular(2) * angular(3), angular(6))
        for r in [*range(1, 41), 180]:
            slopes = {Q(t, r) for t in range(-r + 1, r + 1)}
            pairs = [
                (x, (x - 1) / (x + 1))
                for x in slopes
                if x > 0 and (x - 1) / (x + 1) in slopes
            ]
            predicted = [
                (a, b)
                for a in range(2, r + 1)
                for b in range(a + 1, 2 * a)
                if b % 2 and gcd(a, b) == 1 and r % (a * b) == 0
            ]
            self.assertEqual(len(pairs), 1 + 2 * len(predicted))
            self.assertEqual(sum(a.denominator == b.denominator for a, b in pairs), 1)
        self.assertEqual(len(pairs), 9)
