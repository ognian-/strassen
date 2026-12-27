"""Public membership history and physically stored tie charges."""

from collections import Counter
from unittest import TestCase

from composition.fiftyfour.boxmenu import panel
from composition.fiftyfour.common import past


class LastColumn(TestCase):
    def test_identity(self):
        a = past(55, "lastcolumn")
        h = a["rows"][-1]
        self.assertEqual(h["first"], a["rows"][1]["first"])
        q = Counter(tuple(k) for k, m in h["exceptional"][0])
        self.assertEqual(sorted(q.values()), [3] * 8)
        m = a["both"]
        self.assertEqual(
            m["storage"],
            len(m["addresses"]) * (13 + 2092 * 208) + 193 * m["exceptions"],
        )
        for t in a["policies"]:
            self.assertEqual(
                t["private"] - t["public"], 4 * sum(z["visits"] for z in t["bills"])
            )

    def test_two_prices(self):
        # Triangle of obligations forces two purchases. Every pair suffices.
        costs = [8, 0, 1] + [0] * 427
        r = panel((3, 5, 6), costs)
        self.assertEqual(r["packing"], 1)
        self.assertEqual(r["minimum"], 2)
        self.assertEqual(r["addresses"], [1, 2])
