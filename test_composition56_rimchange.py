"""Reconstruct responses using physical radii and compare the old and new books."""

import json
import unittest
from fractions import Fraction as Q
from itertools import product

from composition.campaign56 import ARCHIVE
from composition.fiftyfour._support import template
from test_composition55_trianglejoint import response


def entry(h):
    return sum(h) / (2 * 10**24)


class TestRim(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ARCHIVE / "rimchange.json").read_text())

    def test_isolated(self):
        for event, fixed in self.data["contacts"]:
            self.assertLess(event["contraction"], 10**12)
            self.assertLess(event["dg"][1], 0)
            self.assertGreater(event["dt"][0], 0)
            self.assertLess(event["dt_dbirth"][1], 0)
            self.assertGreater(event["quadratic"][0], 0)
            c = entry(event["scale"]) ** 2 * entry(event["dg"])
            c /= 2 * entry(event["dt_dbirth"]) * entry(event["support"])
            self.assertAlmostEqual(c, entry(event["quadratic"]))
            self.assertTrue(3.12 < entry(event["R"]) < 3.17)
            self.assertGreater(fixed["gap"][0], 0)
            for rec in event, fixed:
                self.assertGreater(rec["derivatives"][0][0], 0)
                self.assertLess(rec["derivatives"][1][1], 0)
                self.assertTrue(all(x > 0 for p in rec["pivots"] for x in p))

    def test_entries(self):
        for event, fixed in self.data["contacts"]:
            target = template(Q(event["template"]))
            for rec in event, fixed:
                x, y, c, d, e, t, u, v, w = map(entry, rec["variables"][:9])
                a = [x, y, x, y]
                columns = [
                    response([i, 2 - i, j, 4 - j], [t, c, d, e])
                    for i, j in product((0, 2), (1, 3))
                ]

                def confirm(terms, scale, masses, raw=False, target=target):
                    r = list(map(entry, masses))
                    if raw:
                        r = [m * entry(scale) for m in r]
                    self.assertTrue(min(r) > 0)
                    self.assertAlmostEqual(sum(r), 1)
                    for desired, row in zip(
                        target, zip(*terms, strict=True), strict=True
                    ):
                        self.assertAlmostEqual(
                            sum(x * y for x, y in zip(row, r, strict=True)),
                            desired.a.l / 10**78 * entry(scale),
                            places=11,
                        )

                confirm(
                    [response([0, 1, 2, 3], a), *columns], rec["scale"], rec["masses"]
                )
                if rec is fixed:
                    i, h, gain, price, weights, delta = rec["improvement"]
                    a[i] += float(Q(h))
                    self.assertGreater(gain[0], 0)
                    self.assertGreater(delta[0], 0)
                    self.assertGreater(price[0], rec["scale"][1])
                    confirm(
                        [
                            response([0, 1, 2, 3], a),
                            *columns,
                            response([0, 2, 1, 3], [1e-12, u, v, w]),
                        ],
                        price,
                        weights,
                        raw=True,
                    )

    def test_tube(self):
        tube = self.data["tube"]
        self.assertEqual(tube["minimum_cap"], 131071)
        self.assertLess(max(tube["contractions"]), 10**12)
        self.assertGreater(min(t[0] for t in tube["masses"]), 0)
