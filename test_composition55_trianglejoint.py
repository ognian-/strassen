"""Contacts on a continued sheet and six labelled wheel responses."""

import json
import unittest
from fractions import Fraction as Q
from itertools import combinations, product
from math import sqrt

from composition.campaign55 import ARCHIVE
from composition.fiftyfive import endpointcurve, radiuscap, trianglejoint
from composition.fiftyfour import widthproof
from composition.fiftyfour._support import R, template
from composition.fiftyfour.common import past


def response(order, u):
    """Use physical radii, triangular incidences, then the Schur complement."""
    x = {k: v / (1 - v) for k, v in zip(order, u, strict=True)}
    g = [[0.0] * 4 for _ in range(4)]
    d = [0.0] * 4
    for i, j in zip(order, order[1:] + order[:1], strict=True):
        t = sqrt(x[i] * x[j] / (1 + x[i] + x[j]))
        d[i] += t / (1 + x[i])
        d[j] += t / (1 + x[j])
        g[i][j] = g[j][i] = t / (x[i] + x[j])
    return [g[i][j] + d[i] * d[j] / sum(d) for i, j in combinations(range(4), 2)]


class JointTriangle(unittest.TestCase):
    def test_widths(self):
        for row, cert in zip(
            past(54, "widthguards"), past(54, "widthproof"), strict=True
        ):
            self.assertEqual(widthproof.height(*cert[:3]), cert[3])
            self.assertEqual(widthproof.validate(row, cert[3][0], cert[4]), cert[5])
            self.assertEqual(widthproof.conjugates(row), cert[6])

    def test_events(self):
        old = json.loads((ARCHIVE / "trianglejoint.json").read_text())
        for data, row in zip(trianglejoint.ORIGINS, old["centers"], strict=True):
            self.assertEqual(trianglejoint.certify_event(*data), row)
        # Identify the local zero with the point on the longer contact curve.
        center = old["centers"][0]["center"]
        m, d = Q(10) + Q(103, 512), Q(1, 512)
        self.assertIsNotNone(endpointcurve.check(m, d))
        for (lo, hi), z in zip(center, (m, *endpointcurve.proposal(m)), strict=True):
            self.assertLess(z - d, Q(lo, 10**36))
            self.assertLess(Q(hi, 10**36), z + d)

    def test_radii(self):
        archive = json.loads((ARCHIVE / "radiuscap.json").read_text())
        self.assertEqual(radiuscap.tube(), archive["tube"])
        D = radiuscap.DEN
        r = radiuscap.point(3 * D)
        lo, hi = [z[2]["scale"] for z in archive["points"][1:]]
        self.assertTrue(lo[1] < r[2]["scale"][0] < r[2]["scale"][1] < hi[0])
        for denom, _, a in [r, *archive["points"][:2]]:
            x, y, c, d, e = [v[0] / 10**40 for v in a["variables"][:5]]
            t = 1 - 1 / denom
            masses = [v[0] / 10**40 for v in a["masses"]]
            self.assertAlmostEqual(sum(masses), 1.0)
            P = [response([0, 1, 2, 3], [x, y, x, y])]
            for i, j in product((0, 2), (1, 3)):
                P.append(response([i, 2 - i, j, 4 - j], [t, c, d, e]))
            for v, w in zip(template(R), zip(*P, strict=True), strict=True):
                value = v.a.l / radiuscap.D * (a["scale"][0] / 10**40)
                self.assertAlmostEqual(
                    value, sum(z * p for z, p in zip(masses, w, strict=True)), places=12
                )
