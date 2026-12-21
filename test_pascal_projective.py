"""Exact polygon areas from the Pascal subdivision of the Work2 and gadget graphs."""

import unittest
from fractions import Fraction as F
from itertools import combinations, product
from math import prod

from composition.pascal_routes import (
    contract,
    flow,
    gadget_triangles,
    pairing,
    rising,
    work2_loops,
)


def project(mass, weights, letters=()):
    v = [
        x + w * letters.count(i)
        for i, (x, w) in enumerate(zip(mass, weights, strict=True))
    ]
    s = sum(v)
    return tuple(F(x, s) for x in v)


def polygon(loop, mass, weights):
    """Shoelace calculation on every coordinate plane of the actual subdivision."""
    points = []
    for i, j in zip(loop, loop[1:] + loop[:1], strict=True):
        if i != j:
            points.append(project(mass, weights, (i,)))
            points.append(project(mass, weights, (i, j)))
    sides = list(zip(points, points[1:] + points[:1], strict=True))
    area = {}
    for i, j in combinations(range(len(mass)), 2):
        x = sum(u[i] * v[j] - v[i] * u[j] for u, v in sides) / 2
        if x:
            area[i, j] = x
    return area


def edge_factor(s, u, v):
    return F(u * v, 2 * (s + u + v)) * (F(1, s + u) + F(1, s + v))


def reduced_pivots(rows):
    """Exact elimination, returning the successive positive pivots."""
    rows = [list(row) for row in rows]
    for j, pivot in enumerate(rows):
        yield pivot[j]
        for i in range(j + 1, len(rows)):
            ratio = rows[i][j] / pivot[j]
            rows[i] = [x - ratio * y for x, y in zip(rows[i], pivot, strict=True)]


class ProjectivePascal(unittest.TestCase):
    def test_angular_moments_and_mass(self):
        shapes = (F(1, 2),) * 3

        def moment(alpha):
            numerator = prod(rising(a, n) for a, n in zip(shapes, alpha, strict=True))
            return F(numerator, rising(sum(shapes), sum(alpha)))

        for alpha in product(range(5), repeat=3):
            u = tuple(a + n for a, n in zip(shapes, alpha, strict=True))
            for i, p in enumerate(project(u, (1,) * 3)):
                child = tuple(n + (i == j) for j, n in enumerate(alpha))
                self.assertEqual(p, moment(child) / moment(alpha))
        first = shapes
        later = tuple(a + 1 for a in shapes)
        w = (1,) * 3
        self.assertEqual(project(first, w), project(later, w))
        self.assertEqual(project(first, w, (0,))[0], F(3, 5))
        self.assertEqual(project(later, w, (0,))[0], F(5, 11))

    def test_triangle(self):
        t = (0, 1, 2)
        h = (F(1, 2),) * 3
        w = (1,) * 3
        area = polygon(t, h, w)
        self.assertEqual(area, {e: F(4, 35) * z for e, z in flow(t).items()})
        self.assertEqual(polygon(t[::-1], h, w), {e: -v for e, v in area.items()})

    def test_limit_of_additive_readings(self):
        first, second = (0, 1, 2), (0, 3, 4)
        backwards = (0, 2, 1), (0, 4, 3)
        word = first + second + backwards[0] + backwards[1]
        weights = (1, 2, 3, 4, 1)
        mass = tuple(F(x, 2) for x in weights)
        area = polygon(first, mass, weights)
        self.assertTrue(area)
        self.assertEqual(
            polygon(first + first, mass, weights), {e: 2 * a for e, a in area.items()}
        )
        # A nonempty reduced commutator has zero circulation and zero area.
        self.assertTrue(
            all(word[i - 1] != word[(i + 1) % len(word)] for i in range(len(word)))
        )
        self.assertEqual(flow(word), {})
        self.assertEqual(polygon(word, mass, weights), {})

    def test_work2_and_gadgets(self):
        loops = list(work2_loops().values())
        # Contract the tree to index zero and discard the duplicate corner.
        quotient = [(0, *contract(loop)[1:3]) for loop in loops]
        gadgets = [t.vertices for t in gadget_triangles()]
        for k, panel in ((41, loops), (29, quotient), (4, gadgets)):
            self.assertEqual(len(panel), 14)
            for weights in ((1,) * k, tuple(1 + i % 4 for i in range(k))):
                with self.subTest(k=k, unit=max(weights) == 1):
                    mass = tuple(w * (F(1, 2) + i % 3) for i, w in enumerate(weights))
                    p = project(mass, weights)
                    s = sum(mass)
                    cycles = [flow(loop) for loop in panel]
                    areas = [polygon(loop, mass, weights) for loop in panel]
                    if max(weights) == 1:
                        for area, z in zip(areas, cycles, strict=True):
                            self.assertEqual(
                                area, {e: v / ((s + 1) * (s + 2)) for e, v in z.items()}
                            )
                    # The 14 gadget triangles belong to separate outputs.
                    groups = [[i] for i in range(len(panel))] if k == 4 else [range(14)]
                    for indices in groups:
                        gram = []
                        for a in indices:
                            row = []
                            for b in indices:
                                measured = sum(
                                    areas[a].get((i, j), 0) * v / (p[i] * p[j])
                                    for (i, j), v in cycles[b].items()
                                )
                                predicted = sum(
                                    edge_factor(s, weights[i], weights[j])
                                    * cycles[a].get((i, j), 0)
                                    * v
                                    / (p[i] * p[j])
                                    for (i, j), v in cycles[b].items()
                                )
                                self.assertEqual(measured, predicted)
                                row.append(measured)
                            gram.append(row)
                        self.assertTrue(all(x > 0 for x in reduced_pivots(gram)))
                    if k != 4 and max(weights) == 1:
                        cross = pairing(areas[0], areas[1])
                        norm = pairing(areas[0], areas[0])
                        self.assertEqual(cross / norm, F(1, 4) if k == 41 else 0)


if __name__ == "__main__":
    unittest.main()
