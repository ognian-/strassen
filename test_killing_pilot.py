"""Independent controls for the Campaign XXXIX geometry assessment."""

import json
import unittest
from fractions import Fraction
from itertools import combinations
from math import acos, acosh, asinh, pi, sqrt
from pathlib import Path

from composition import killing_pilot as geom
from composition import shared_fold as fold


def archived(name):
    folder = Path(__file__).parent / "artifacts" / "campaign39_geometry"
    return json.loads((folder / f"{name}.json").read_text())


class GeometryAssessment(unittest.TestCase):
    def test_sites_and_price(self):
        sites = geom.four_points()
        expected = archived("killing_pilot")["sites"]
        for key in ("width", "extra_copy", "merged_width"):
            self.assertAlmostEqual(sites.pop(key), expected.pop(key), places=11)
        self.assertEqual(json.loads(json.dumps(sites)), expected)
        for i, j, lo, hi in sites["distances"]:
            p, q = sites["sites"][i], sites["sites"][j]
            c = sqrt((2 + sum(p)) * (2 + sum(q))) - sum(
                sqrt((a + 0.5) * (b + 0.5)) for a, b in zip(p, q)
            )
            self.assertLessEqual(float(Fraction(lo)), acosh(c) + 1e-14)
            self.assertGreaterEqual(float(Fraction(hi)), acosh(c) - 1e-14)
        # All six unit edges have the same normal-cone angle.
        regular = {e: (1, 1) for e in combinations(range(4), 2)}
        self.assertAlmostEqual(geom.width(regular), 3 * acos(-1 / 3) / pi)
        self.assertGreater(
            Fraction(sites["square_pair_gap_lower"]), Fraction(307, 1000)
        )
        self.assertGreater(Fraction(sites["obstruction"][2]), Fraction(1934, 100000))

    def test_rotation_and_transport(self):
        target = archived("killing_pilot")
        self.assertEqual(geom.generator(), target["generator"])
        self.assertEqual(geom.fisher(), target["folds"])
        transport = geom.transport()
        self.assertEqual((transport["words"], transport["steps"]), (44, 20))
        self.assertLess(transport["maximum_error"], 1e-12)
        self.assertAlmostEqual(transport["swap"], target["transport"]["swap"])
        # A non-unit update must compose at the changed mass.
        m = (1.5, 2.25, 4)
        self.assertAlmostEqual(
            geom.angle(m, 0, 3.5),
            geom.angle(m, 0, 1.25) + geom.angle((2.75, 2.25, 4), 0, 2.25),
        )
        R = sqrt(1 + sum(m[1:]))
        self.assertNotAlmostEqual(
            geom.angle(m, 0), asinh(sqrt(2.5) / R) - asinh(sqrt(1.5) / R)
        )

    def test_shared_lower_and_replay(self):
        result = fold.run()
        self.assertEqual(json.loads(json.dumps(result)), archived("shared_fold"))
        cert = result["certificate"]
        self.assertEqual(
            (cert["blocks"], cert["choices"], cert["lower"]), (244, 2**20, 246)
        )
        # One deterministic initializer. Recheck all reached (state,input)
        # pairs and build a static decoder by intersecting the 25 masks.
        groups = result["groups"]
        cells = fold.past(24, "dispatch")["cells"]
        init = [next(i for i, g in enumerate(groups) if v in g) for v in range(512)]
        for m in result["machines"]:
            table = m["table"]
            valid = [[-1] * 25 for _ in table]
            for x, y in fold.ORDERS:
                current = set(enumerate(init))
                for letters in ([x], [y], fold.BITS, fold.BITS, []):
                    for v, i in current:
                        for k, row in enumerate(cells):
                            valid[i][k] &= row[v]
                    current = {
                        (v | e, table[i][fold.BITS.index(e)])
                        for v, i in current
                        for e in letters
                    }
            self.assertTrue(all(x > 0 for row in valid for x in row))
            bad = [row[:] for row in table]
            for row in bad:
                row[fold.BITS.index(2)] = 0
            with self.assertRaises(AssertionError):
                fold.replay(groups, bad, cells)
            with self.assertRaises(AssertionError):
                fold.replay(groups, table, [[0] * 512] + cells[1:])
