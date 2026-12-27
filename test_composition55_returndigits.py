"""Independent branch recurrence, grid test, worst errors and degree witnesses."""

import math
import unittest
from fractions import Fraction
from itertools import product

from composition.fiftyfive import returndigits as r


def coeffs(t):
    x, y = Fraction(1), Fraction(1, 4)
    for _ in range(t):
        yield int(2 ** (t + 1) * (x - y)) % (1 << t)
        x, y = y, y / 2 - x


class ReturnTests(unittest.TestCase):
    def test_return(self):
        for k in range(1, 14):
            xy = r.unit_powers(k)
            marks = [(j, j + 1) for j in range(k)]
            w = list(coeffs(k))
            self.assertEqual(w, r.grid_coefficients(k, marks, xy))
            for s in range(1 << k):
                y = sum(a for j, a in enumerate(w) if s >> j & 1) % (1 << k)
                self.assertEqual(s, r.decode(y, k, w))
            j = (sum(w) - 1) // 2
            i = r.decode(j, k, w)
            self.assertEqual((1 << k) - 1 - i, r.decode(j + 1, k, w))

    def test_arbitrary_assignments(self):
        for k in range(1, 4):
            q = 2**k
            counts = 0
            powers = r.unit_powers(k)
            for x in product(range(k + 1), repeat=2 * k):
                marks = list(zip(x[::2], x[1::2], strict=True))
                slots = {r.reading(s, k, marks, powers)[0] % (q * q) for s in range(q)}
                if len(slots) == q:
                    counts += 1
                    for i in range(q):
                        c = r.grid_coefficients(k, marks, powers)
                        w = r.decode(i, k, c)
                        self.assertEqual(
                            sum(m for t, m in enumerate(c) if w >> t & 1) % q, i
                        )
            self.assertEqual(counts, q * math.factorial(k) ** 2)

    def test_carry_witness(self):
        for t in range(5, 66, 4):
            p = r.unit_powers(t)
            for a in range(t):
                for pair in [(a, t), (t, a)]:
                    (w,) = r.grid_coefficients(t, [pair], p)
                    self.assertIn(w % 16, [3, 5, 7, 9, 11, 13, 15])
        for k in range(5, 13):
            w = list(coeffs(k))
            values = [
                sum(a for j, a in enumerate(w) if s >> j & 1) % (1 << k)
                for s in range(1 << k)
            ]
            inverse = [None] * len(values)
            for x, y in enumerate(values):
                inverse[y] = x
            for z in (values, inverse):
                if k % 2:
                    self.assertEqual(r.degree(z), k - 2)
                else:
                    self.assertGreaterEqual(r.degree(z), k - 3)
                self.assertLessEqual(r.degree(z), k - 2)

    def test_inverse_degree_with_changed_marks(self):
        for k in range(5, 11):
            n = 1 << k
            for j in range(2 * k):
                marks = [(j % t, t)[:: (-1) ** (t + j)] for t in range(1, k + 1)]
                c = r.grid_coefficients(k, marks, r.unit_powers(k))
                inverse = [r.decode(slot, k, c) for slot in range(n)]
                self.assertEqual(len(set(inverse)), n)
                self.assertGreaterEqual(r.degree(inverse), k - (k - 1) % 4 - 3)

    def test_errors(self):
        for k in range(2, 10):
            data = r.trial(k)
            self.assertEqual(data["adjacent_changes"][-1], (k, 2))
            self.assertEqual(data["repeat_classes"], 2 ** (k - 1))
            self.assertEqual(len(data["hidden_last"]), k)
