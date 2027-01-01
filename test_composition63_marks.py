"""Independent exact controls on the LXIII price and boundary claims."""

from fractions import Fraction as Q
from itertools import combinations
from math import comb
from unittest import TestCase

from sympy import ZZ, Matrix
from sympy.matrices.normalforms import smith_normal_form

from composition.sixtythree import markcost, nodes, rootlaw
from composition.sixtytwo.atc import kernel


def integer_rank(mat):
    pivots = {}
    for row in mat:
        for i in range(len(row)):
            k = row[i]
            if k:
                if i not in pivots:
                    pivots[i] = row
                    break
                x = pivots[i]
                row = [v * x[i] - k * w for v, w in zip(row, x, strict=True)]
    return len(pivots)


class MarksTests(TestCase):
    def test_alignment(self):
        rows = [
            [1, 0, 1],
            [4, 1, 0],
            [0, 1, 0],
            [2, 0, 1],
            [0, 1, 0],
            [3, 1, 0],
            [0, 0, 1],
        ]
        costs = [sum(i * v for i, v in enumerate(row, 1)) for row in rows]
        self.assertEqual((max(costs), sum(costs)), (6, 27))
        for a in combinations(rows, 5):
            self.assertEqual(integer_rank(a), 3)
            for b in combinations(rows, 5):
                paired = [x + y for x, y in zip(a, b, strict=True)]
                delta = [[v[i] - v[i + 3] for i in range(3)] for v in paired]
                self.assertEqual(integer_rank(paired), 3 + integer_rank(delta))

    def test_cheapest(self):
        for cap in range(4, 10):
            weights = [(1, 0, 0), (0, 1, 0)] + [
                (0, 0, 2 ** (cap - i)) for i in range(3, cap + 1)
            ]
            spans = {(0, 0, 0): 0}
            for cost, v in enumerate(weights, 1):
                for _ in range(cap // cost):
                    for row, price in list(spans.items()):
                        if price + cost <= cap:
                            new = tuple(x + y for x, y in zip(row, v, strict=True))
                            spans[new] = min(spans.get(new, cap + 1), price + cost)
            del spans[0, 0, 0]
            self.assertEqual(spans, {v: b for b, v in markcost.family(cap)})

    def test_correction(self):
        for h in range(1, 8):
            for s in [Q(1, 9), Q(1, 2), Q(1, 4)]:
                x = rootlaw.ratio(h, s, 3)
                c = (
                    2 * h * h + 5 * h + (4 * h + 6) * s + 3 * s * s
                    if h > 1
                    else 6 + 9 * s + 3 * s * s
                )
                self.assertEqual(x, [s, s * (2 * h + 1 + 2 * s), s * c])

    def test_spacing(self):
        for b in [2, 3]:
            for ell in [1, 2, 3, 4]:
                d = 4
                g = Matrix(kernel(ell * d + 1, Q(1, b)))[::ell, ::ell]
                w = sum(b ** (2 * i) for i in range(ell))
                for mat, targets in [
                    (b ** (2 * ell * d) * g, [w * b ** (2 * ell * d + 2)] * d),
                    (
                        Matrix.diag(*(b ** (ell * (d + i)) for i in range(d + 1))) * g,
                        [w * b ** (ell * (d + i) + 2) for i in range(d)],
                    ),
                ]:
                    self.assertEqual(
                        [abs(i) for i in smith_normal_form(mat, domain=ZZ).diagonal()],
                        [1, *targets],
                    )

    def test_contact(self):
        result = nodes.test(457)
        self.assertEqual(result["counts"], [72, 78])
        self.assertEqual(result["ranks"], [45, 46])
        self.assertEqual(2 * comb(8, 2) - 2 - result["ranks"][-1], 8)
