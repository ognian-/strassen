"""Reproduce the short-path inventories and physical seam costs."""

import json
import unittest
from collections import Counter
from pathlib import Path

from composition.fiftynine._jacobitails import critical, minimum
from composition.fiftynine.jacobiforest import cases


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(
            (
                Path(__file__).parent / "artifacts/campaign59/jacobiforest.json"
            ).read_text()
        )

    def test_inventory(self):
        D = self.data["records"]
        for k in (3, 4):
            counted = Counter(i for i, *_ in cases(3, k))
            self.assertEqual(
                [counted[i] for i in range(9)], [v[3] for v in D if v[:2] == [3, k]]
            )
        prev = [v for v in D if v[:2] == [3, 3]]
        self.assertEqual(
            [sum(v[i] for v in prev) for i in range(3, 9)],
            [115, 115, 381958, 0, 463, 29371],
        )
        self.assertEqual([v[0] for v in self.data["prefixes"]], [1005, 375, 9])
        for _, raw, price, second, kept in self.data["prefixes"]:
            self.assertEqual(raw, price + second + kept)
        for v in D:
            self.assertGreaterEqual(v[3], v[4])
            self.assertEqual(v[6], 0)

    def test_seams(self):
        controls = self.data["controls"]
        self.assertEqual([v[1] for v in controls["extremes"]], [1, 2])
        self.assertEqual(len(controls["split"]), 12)
        self.assertEqual(critical(572, [[200, 85, 1], [190, 70]]), (1, 1))
        self.assertEqual(critical(572, [[110, 85, 90, 8], [194, 79]]), (0, 1))
        self.assertEqual(critical(572, [[110, 85, 91], [196, 88]]), (1, 0))
        # A full length of 285 creates two distinct neighboring contacts.
        self.assertEqual(critical(572, [[200, 85]]), (0, 2))
        self.assertGreaterEqual(minimum(572, [[200, 85]], [[1, 283]])[0], 2)

    def test_short_window_bounds(self):
        from composition.fiftysix.tailguard import palettes

        for b in (1, 2, 3):
            for degree, sums in palettes(b):
                ends = [i for i, d in enumerate(degree, 1) if d == 1]
                lived = [i for i, d in enumerate(degree, 1) if d > 0]
                self.assertGreater(sum(sums[:14]) + sum(lived[:2]), 2 * 286)
                self.assertLess(sum(sums[-10:]) + ends[-1] + lived[-1], 2 * 285)
                self.assertLess(sum(sums[-9:]) + sum(lived[-2:]), 2 * 286)
                if b == 3:
                    self.assertLessEqual(sum(sums[-10:]) + sum(lived[-2:]), 2 * 286)
