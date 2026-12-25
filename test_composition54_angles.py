"""Independent angular prices, support checks and adversarial survey controls."""

from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from unittest import TestCase

from composition.campaign54 import ARCHIVE
from composition.fiftyfour._angles import KEY, groups
from composition.fiftyfour._signs import sets
from composition.fiftyfour.anglebound import closed, dp, gap
from composition.fiftyfour.common import past
from composition.fiftyfour.signbills import uniform


class TestAngle(TestCase):
    def test_features(self):
        for j in (0, 1, 18, 20, 21, 56, 242, 276, 277, 305):
            N = m = q = 0
            for i, p, r, A, B, G, T in groups(j):
                for v in T:
                    s = tuple(
                        ((H[-1] & v).bit_count(), (G[0] & v).bit_count())
                        for H in (A, B)
                    )
                    N += 1
                    m += s == KEY
                    q += s == KEY and ((p ^ r) & v).bit_count() == 3
            row = next(
                z for k, L in past(54, "unsigned")["groups"] for z in L if z[0] == j
            )
            self.assertEqual(row[1:4], [N, m, q])

    def test_samples(self):
        for a, b, c in product(range(4), repeat=3):
            X = [-1] * a + [1] * b + [0] * c
            for s in range(min(len(X), 3) + 1):
                outcomes = []
                for A in combinations(range(len(X)), s):
                    b0 = sum(X[i] == -1 for i in A)
                    outcomes.append(
                        sum(-10 * x for i, x in enumerate(X) if i not in A)
                        if 2 * b0 > s
                        else 0
                    )
                self.assertEqual(
                    uniform(a, b, c, s), Fraction(sum(outcomes), len(outcomes))
                )

    def test_physical(self):
        expected = {}
        for j, a, b in past(54, "otherchart")["signs"]:
            expected[j] = a
            expected[j + 1] = b
        raw = Counter()
        for g, j, M in sets(ARCHIVE):
            H = [x for k, z, x in M[0] if k == KEY and z == 3]
            if j in expected:
                self.assertEqual(H, expected[j])
            if H:
                raw[g] += sum(-10 * x for x in H[1:] if H[0] == -1) - 5
        self.assertEqual([raw["exchange"], raw["ordered"]], [-305, -150])

    def test_change(self):
        D = past(54, "frequencies")
        self.assertEqual(D["replayed"], 876)
        for t, rows in D["charges"]:
            for j, L in rows:
                self.assertEqual(sum(L[-1]), L[1] - L[2] - 2 * L[3])
        self.assertEqual(
            [dict(D["charges"][0][1])[j][-2] for j in (276, 277)], [-48, 2]
        )

    def test_upper(self):
        for a, b in product(range(4), repeat=2):
            for d in (-30, -7, 0, 1, 5, 9, 16, 30):
                for r in range(a + b + 1):
                    self.assertEqual(closed(a, b, d, r, 3)[0], dp(a, b, d, r, 3))
                    good = []
                    for q in range(max(0, r - b), min(r, a) + 1):
                        z = 10 * (a - q) + 5 * (b - r + q)
                        scores = [
                            max(0, z - abs(d + sum(s)))
                            for s in product(
                                *([(-10, 0, 10)] * q + [(-5, 5)] * (r - q))
                            )
                        ]
                        good.append(max(scores))
                    self.assertEqual(gap(a, b, d, r), min(good))
