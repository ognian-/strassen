"""Cross-check every prefix tariff and a post-announcement revision."""

import json
import unittest
from fractions import Fraction as Q
from pathlib import Path

from composition.fiftysix import motionswitch as m


class TestSensor(unittest.TestCase):
    def test_receipts(self):
        D = json.loads(
            (
                Path(__file__).parent / "artifacts/campaign56/motionswitch.json"
            ).read_text()
        )
        for label, (rows, (late, n, offers)) in D.items():
            prices = {(k, r): V for k, r, V, s in rows}
            self.assertEqual(
                prices["early", 0], [[144, 93556 if label == "based" else 61642]]
            )
            for mode, r, V, s in rows:
                if mode == "both":
                    self.assertLessEqual(V[-1][1], prices["change", r][-1][1])
                    value = offers[0][1] - sum(
                        max(0, (Q(a) - r) * count) for a, b, count in offers[0][4]
                    )
                    self.assertEqual(value, V[-1][1])
                    self.assertEqual(prices["late", r][-1][1], late + n * r)
            for price, c, lo, hi, changes in offers:

                def tariff(u, changes=changes, c=c):
                    return c - sum(
                        max(0, (Q(a) - u) * count) for a, b, count in changes
                    )

                self.assertEqual(tariff(Q(lo)), late + n * Q(lo))
                self.assertEqual(tariff(Q(hi)), offers[-1][1])
                for a, b, _ in changes:
                    self.assertEqual(tariff(Q(a)), Q(b))

    def test_group(self):
        # The same action must work for both histories of the first class.
        T = [
            (2, [[30, 55, 1]], [[20, 40, 2]], [[24, 35, 3], [20, 40, 2]]),
            (1, [[16, 16, 0]], [[16, 16, 0]], [[16, 16, 0]]),
        ]
        self.assertEqual(m.envelope(T, "both", 2)[0], [[24, 66], [28, 61]])
