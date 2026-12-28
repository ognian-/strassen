"""Independent checks for the dyadic switch chart and the two-axis probes."""

import unittest
from collections import Counter
from itertools import product

from composition.lvi_pilot import calibration as c


class CalibrationTests(unittest.TestCase):
    def test_from_recurrence(self):
        a = [0, 3, 9]
        for _ in range(3, 81):
            a.append(a[-1] - 4 * a[-2])
        for n in range(1, 81):
            q = 1 << n
            root = 0
            for j in range(1, n):
                if (2 * root**2 - root + 2) % (2 << j):
                    root += 1 << j
            self.assertEqual((2 * root**2 - root + 2) % q, 0)
            for j in range(n):
                self.assertEqual(pow(root, j, q) * a[n] % q, (a[n - j] << j) % q)
            if n <= 10:
                f = c.gain(n)
                for j in range(n):
                    self.assertEqual(f[1 << j], pow(root, j, q))

    def test_two_coordinates(self):
        # Direct point counts of the intersections, including degenerate slopes.
        for n in range(1, 7):
            q = 1 << n
            f = c.gain(n)
            for a, b in product(range(q), repeat=2):
                ray = [(u, (f[a] * u) % q) for u in range(q)]
                p = f[a * b % q]
                m = sum((f[b] * v - p * u) % q == 0 for u, v in ray)
                self.assertEqual(m, 1 << c.valuation(p - f[b] * f[a], n))
                self.assertEqual(
                    sum(v == f[b] * u % q for u, v in ray), 1 << c.valuation(a - b, n)
                )

    def test_rotation_and_odd_lattice(self):
        words = c.prime_masks()
        self.assertEqual(words, [714, 331, 211, 678, 361, 601])
        left, right = [
            [x for w in group for x in c.rotations(w)]
            for group in (words[:3], words[3:])
        ]
        for n in (10, 11):
            f = c.gain(n)

            def probes(x, f=f, n=n):
                return tuple(
                    c.valuation(f[x * m % len(f)] - f[x] * f[m], n) for m in (3, 9)
                )

            a, b = (Counter(map(probes, g)) for g in (left, right))
            self.assertEqual(a == b, n == 10)
            if n == 11:
                self.assertEqual(a[10, 7] - b[10, 7], -1)
        self.assertEqual([p["index"] for p in c.witness()["panels"]], [1, 2, 1])

    def test_substitution_recovery(self):
        for k in range(2, 9):
            f = c.gain(k + 3)
            for x in range(1 << k):
                output = c.support(f, x, k)
                self.assertEqual(output, x if x.bit_count() > 1 else 0)
        self.assertEqual(c.defects(5)["multiply_failures"], 64)
