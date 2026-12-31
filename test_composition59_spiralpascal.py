"""Replay the two contacts directly in floating-point projective coordinates."""

import json
from fractions import Fraction
from pathlib import Path
from unittest import TestCase

from composition.fiftynine.spiralpascal import chart
from composition.fiftynine.spiralpascal import test as incidence


class PascalTests(TestCase):
    def test_slack(self):
        def midpoint(x):
            return sum(x) / 2e20

        tab = json.loads(
            (
                Path(__file__).parent / "artifacts/campaign59/spiralpascal.json"
            ).read_text()
        )
        for s, _, v, loss, row in tab["sections"]:
            n, w, z = map(midpoint, v)
            m = float(Fraction(s))
            self.assertGreater(w, z)
            self.assertAlmostEqual(w - z, midpoint(loss), 13)
            (g, h, _a), (x, t, c), (Z, P, _R, _S, L, _K) = chart(m, n, z)
            self.assertGreater(h, 0)
            for u in (g, incidence(x, c, Z), incidence(x, c, P), incidence(x, t, L)):
                self.assertAlmostEqual(u, 0, 13)
            self.assertAlmostEqual(h, midpoint(row["slack"]), 13)
            self.assertLess(chart(m, n, w)[0][0], 0)
