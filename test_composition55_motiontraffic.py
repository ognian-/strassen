"""Direct small Euler, energy, and last-exit checks on the LV patch theorem."""

import json
from collections import Counter, defaultdict
from math import log, sqrt
from unittest import TestCase

import numpy as np

from composition.campaign55 import ARCHIVE
from composition.fiftyfive import motiontraffic as p
from composition.liv_pilot.punctures import balanced, spatial


class Costs(TestCase):
    def test_complete_order_classes(self):
        report = json.loads((ARCHIVE / "motiontraffic.json").read_text())["origin"]
        for n in (2, 3, 4):
            classes = defaultdict(list)
            for w in balanced(n):
                edges = spatial(w)
                # Only rotate the direction word at actual visits to zero.
                u = min(w[i:] + w[:i] for i, (x, _) in enumerate(edges) if x == (0, 0))
                classes[tuple(sorted(edges))].append(u)
            histogram = Counter()
            for edges, words in classes.items():
                a, b = len(words), len(set(words))
                histogram[a, b] += 1
                if n <= 3:
                    prices = p.prices(Counter(edges), True)
                    visits = sum(x == (0, 0) for x, y in edges)
                    self.assertEqual(
                        visits * int(prices["based"]), a * prices["root_visits"]
                    )
                    self.assertEqual(
                        p.orbit_sizes(Counter(edges)), (a, b, b * visits > a)
                    )
            if n > 2:
                self.assertEqual(
                    sorted([a, b, q] for (a, b), q in histogram.items()),
                    report[str(3 * n)]["joint"],
                )
                self.assertEqual(
                    (max(a for a, b in histogram), max(b for a, b in histogram)),
                    (6, 3) if n == 3 else (24, 7),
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
