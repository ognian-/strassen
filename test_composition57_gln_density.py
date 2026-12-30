from unittest import TestCase

from composition.lvii_pilot.gln import density as d
from composition.lvii_pilot.gln.__main__ import ARCHIVE


class SmoothCorrection(TestCase):
    def test_nodes(self):
        for f, g, a, b in (
            (d.cubic(1), d.cubic(2), (-2, 15, 1), (1, -6, 4)),
            ((1, 0, -2, 0, -2, 0, 1), d.quartic(), (-4, 18, 4), (0, -10, 8)),
        ):
            u, v = d.counts(f, 7), d.counts(g, 7)
            self.assertEqual((*u[:2], d.fixed(u[2], 1)), a)
            self.assertEqual((*v[:2], d.fixed(v[2], 1)), b)
            self.assertEqual(list(d.powers(u, 7, 12)), list(d.powers(v, 7, 12)))

    def test_orbits(self):
        table = d.permutations_check()
        self.assertEqual(len(table), 11)
        self.assertEqual({x["fixed"] for x in table}, {1, 2, 4, 8, 16})
        self.assertEqual(d.orbits((-1, 0, 0, 0, 0, 0, 1), 7), (1,) * 6)
        self.assertEqual(d.orbits((0, -12, 0, -20, 0, -3, 0), 7), (1,) * 6)
        with self.assertRaises(ValueError):
            d.orbits((0, 0, 0, 0, 0, 0, 1), 7)

    def test_conditions(self):
        import json

        rows = d.run()
        self.assertEqual(
            json.loads(json.dumps(rows)),
            json.loads((ARCHIVE / "gln_density.json").read_text()),
        )
        by_p = {x["p"]: x for x in rows["places"]}
        self.assertEqual(len(by_p), 28)
        a, b = by_p[13]["seven_eighths"]
        self.assertNotEqual(a[1], b[1])
        a, b = by_p[73]["fifteen_sixteenths"]
        self.assertEqual(a[1], b[1])
        self.assertEqual(a[0], -b[0])
        self.assertNotEqual(a[0], 0)
