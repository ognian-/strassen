"""The physical cube window and the overlap inequality, checked independently."""

import json
import unittest
from itertools import product

from composition.campaign55 import ARCHIVE
from composition.fiftyfive.pairwindow import gaps
from composition.fiftythree.barriers import loads


class TestPairWindow(unittest.TestCase):
    def test_overlap(self):
        for P, x, y, F in product(range(8), repeat=4):
            _, u, v, w, _ = loads([P, x, y, F])
            _, _, z, _, _ = loads([P, y, x, F])
            shared = (x & y).bit_count() + (x & y & ~(P | F)).bit_count()
            self.assertLessEqual(v + z - u - w, shared)

    def test_order(self):
        s = json.loads((ARCHIVE / "pairwindow.json").read_text())
        self.assertEqual(gaps(s["hardest"])[-1], (0, 777))
        for row in s["policies"]:
            self.assertEqual(row["overlap"], [4, 6])
            w = row["witness"]["window"]
            self.assertEqual(len({tuple(t[0]) for t in w}), 24)
            best = min(x[2] for x in w)
            grouped = []
            for order, profile, bill, _ in w:
                self.assertEqual(
                    max(v + t for v, t in zip(profile, [4, 3, 2, 1, 4], strict=True)),
                    bill,
                )
                if set(order[:2]) in [{0, 3}, {1, 2}]:
                    grouped.append(bill)
            self.assertEqual(len(grouped), 8)
            self.assertEqual(min(grouped), best + 1)
