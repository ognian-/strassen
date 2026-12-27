"""Direct small Euler, energy, and last-exit checks on the LV patch theorem."""

from collections import Counter
from itertools import permutations
from math import log, sqrt
from unittest import TestCase

import numpy as np

from composition.fiftyfive import motiontraffic as p


class Costs(TestCase):
    def test_complete_order_classes(self):
        # Every directed multiset, translated to its most visited root.
        classes = Counter()
        for w in set(permutations((1, 1j, -1 - 1j) * 2)):
            x = 0
            edges = []
            for d in w:
                edges.append(
                    ((int(x.real), int(x.imag)), (int((x + d).real), int((x + d).imag)))
                )
                x += d
            classes[tuple(sorted(edges))] += 1
        for edges, total in classes.items():
            prices = p.prices(Counter(edges), True)
            visits = sum(x == (0, 0) for x, y in edges)
            self.assertEqual(
                visits * int(prices["based"]), total * prices["root_visits"]
            )

    def test_entropy_identity(self):
        for shape in ("disk", "square"):
            for both in (True, False):
                edges = p.traffic(500, 6, shape, both)
                v = Counter()
                for (u, _), q in edges.items():
                    v[u] += q
                self.assertEqual(sum(v.values()), 1500)
                relative = 0
                total = 0
                for (u, t), q in edges.items():
                    total += q * log(3 * q / v[u])
                    relative += q * log(3 * q / sqrt(v[u] * v[t])) - q
                energy = 0
                for i, j in [(0, 1), (1, 0), (-1, -1)]:
                    for x, y in set(v) | {(x - i, y - j) for x, y in v}:
                        a, b = sqrt(v[x, y]), sqrt(v[x + i, y + j])
                        relative += a * b / 3
                        energy += (a - b) ** 2
                self.assertAlmostEqual(total, relative + energy / 6, places=9)
                self.assertGreaterEqual(relative, 0)

    def test_pairing_triangle_cost(self):
        # E,N,D sample offsets from each vertex for END and NED.
        u = np.array([[0.5, 0.5], [-0.5, 0.5], [-0.5, -0.5]])
        v = np.array([[0.5, -0.5], [0.5, 0.5], [-0.5, -0.5]])
        both = (u + v) * 0.5
        single = u - u.mean(axis=0)
        A = np.array([[2, 1], [1, 2]])
        self.assertTrue(np.allclose(4 * both.T @ both, A))
        self.assertTrue(np.allclose(3 * single.T @ single, A))
