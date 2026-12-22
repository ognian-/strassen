"""Small independent checks on the geometric scope experiments."""

import json
from itertools import combinations_with_replacement, product
from math import asinh, sinh
from pathlib import Path
import unittest

from composition import geometry_pilot as gp
from composition.piecewise_rdic_pilot import Profile


class GeometryPilot(unittest.TestCase):
    def test_completable_pairs_without_cube(self):
        # The three results still need x,y for later additions. A fourth,
        # independent operation can free a slot before any third result.
        plan = dict(
            ops=[
                ["+", 1, 2],
                ["+", 1, -2],
                ["*", 1, 2],
                ["+", 3, 4],
                ["+", 19, 20],
                ["+", 21, 22],
                ["+", 1, 23],
                ["+", 2, 24],
            ],
            outputs=[25, 26],
        )
        counts, witness, local = gp.links(26, plan, cap=6)
        self.assertEqual((counts["full_boundary_3"], counts["missing_3"]), (4, 1))
        self.assertEqual(witness["group"], (19, 20, 21))
        self.assertEqual(local["loads"], [[4], [5] * 3, [6] * 3, [7]])
        for path in witness["paths"]:
            self.assertEqual(sorted(path), list(range(19, 27)))
            for first in (path[:2], path[:2][::-1]):
                order = first + path[2:]
                done = {1, 2, 3, 4}
                for i, j in enumerate(order):
                    self.assertTrue({abs(x) for x in plan["ops"][j - 19][1:]} <= done)
                    done.add(j)
                    needed = {
                        abs(x) for k in order[i + 1 :] for x in plan["ops"][k - 19][1:]
                    }
                    self.assertLessEqual(len(done & (needed | set(plan["outputs"]))), 6)
        self.assertIsNone(gp.links(26, plan, cap=7)[1])

    def test_price_extrema(self):
        profiles = [
            Profile(t, c) for c, t in combinations_with_replacement(range(6), 2)
        ]
        for p, q in product(profiles, repeat=2):
            for zs in ((0, 1, 2, 3, 4, 5), (2, 3, 6, 8), (2,), (0, 3, 9)):
                diffs = [p.at(z) - q.at(z) for z in zs]
                self.assertEqual(max(diffs), max(diffs[0], diffs[-1]))
                self.assertEqual(min(diffs), min(diffs[0], diffs[-1]))
        for z in range(6):
            x, y = 4**7 + 4**5, 4 ** (3 + z)
            self.assertAlmostEqual(1 / (1 + sinh(asinh(x / y))), y / (x + y))

    def test_pascal_area(self):
        data = json.loads(
            (
                Path(__file__).parent / "artifacts/campaign33/geometry_pilot.json"
            ).read_text()
        )
        result = gp.pascal()
        for key, vals in result.items():
            for value, archived in zip(vals, data["pascal"][key], strict=True):
                self.assertAlmostEqual(value, archived, places=12)
        # Direct 2D midpoint quadrature of the metric determinant.
        n = 200
        xy = [0.5 + (i + 0.5) / n for i in range(n)]
        area = (
            sum(0.25 / (x * y * (1 + x + y)) ** 0.5 for x, y in product(xy, repeat=2))
            / n**2
        )
        self.assertAlmostEqual(area, result["right_midpoint_left_65536"][1], delta=2e-6)
