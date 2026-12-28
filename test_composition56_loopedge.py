import unittest
from fractions import Fraction as Q
from math import cos, pi, sin

import numpy as np

from composition.fiftysix import loopedge as le


class EdgeTest(unittest.TestCase):
    def test_graph(self):
        for j in range(1, 26):
            angle = 2 * pi * j / 25
            h = np.array([[cos(angle), -sin(angle)], [sin(angle), cos(angle)]])
            I = np.eye(2)
            D = np.block([[-I, I], [-h, I]])
            s = np.linalg.svd(D, compute_uv=False)
            self.assertAlmostEqual(min(s) ** 2, 2 - 2 * abs(cos(angle / 2)))
        self.assertEqual(le.samples()[0][-2:], [8, 0])

    def test_collar(self):
        # At five loops the first and last components can be measured by a grid.
        for n in (1, 4, 5, 6, 9, 10, 15):
            N = 100000
            t = (np.arange(N) + 0.5) / N
            phase = n * t * (2 - t) / 5
            for j in (2, 6, 12):
                for stop in (Q(7, 8), Q(1)):
                    got = np.sum(
                        (t < float(stop)) & (abs(phase - np.rint(phase)) <= 2 ** (-j))
                    )
                    a, b = le.mass(n, j, stop)
                    self.assertLessEqual(abs(got - N * (a + b) / (2**91)), 5)
        self.assertEqual(le.crossings(5, Q(1, 8))["extra_kernel_fraction"], "1/8")

    def test_transition(self):
        records = le.triples()["basis_triples"]
        self.assertEqual(sum(r[-1] for r in records), 28)
        self.assertEqual(records[0], [1, 2, 3, 1, 0])
        for a in range(65):
            x = Q(a, 64)
            self.assertEqual(x**3 + (1 - x) ** 3, Q(1, 4) + 3 * (x - Q(1, 2)) ** 2)
