"""Independent integer and finite-credit comparisons on the display problem."""

import unittest
from itertools import product

from composition.fiftyseven._displaygame import MS, bands, prices, solve
from composition.fiftyseven.choices import backward
from composition.fiftyseven.validation import distance
from composition.fortyseven.common import past


class TestDisplays(unittest.TestCase):
    def test_distance(self):
        for p, q, d in product(range(-4, 9), range(-4, 9), range(6)):
            if p > q:
                continue
            actual = min(
                max(0, p - x, q - y) - min(0, p - x, q - y)
                for x in range(6)
                for y in range(6)
                if abs(x - y) <= d
            )
            self.assertEqual(distance(p, q, 0, 5, d), actual)

    def test_first_two_jobs(self):
        cal = past(57, "calibrate")
        for group, kind in (
            ("nominal", "common"),
            ("life", "observed"),
            ("concurrency", "rectangle"),
        ):
            cost = prices(bands(cal, False, group, kind))
            by_budget = backward(cost, [(35, 100)] * 9, h=2)
            for b in (0, 34, 35, 40, 70, 100, 105, 140, 180, 600):
                self.assertEqual(solve(cost, 2, b)[0], int(by_budget[b]))

    def test_readings(self):
        archive = past(57, "choices")
        for nominal, k in ((True, "posted"), (False, "reconstructed")):
            v, changes = archive[k]
            self.assertEqual(v // MS, 11462 if nominal else 12554)
            self.assertTrue(all(c >= max(a, b) for a, b, c in changes))
            if not nominal:
                self.assertFalse(any(a for a, _, _ in changes))
        for _, _, fees, _ in archive["timely"]:
            self.assertEqual([i for i, f in enumerate(fees) if f is not None], [0, 3])
            self.assertFalse(any(fees))

    def test_forecast(self):
        v = past(57, "validation")
        for letter, side in v.items():
            self.assertTrue(all(p >= q > 0 for p, q, *_ in side["old"]["pending"]))
            for common, group, kind, forced, early, sd, steps in side["changes"]:
                if sd:
                    self.assertEqual(
                        sd[0] >= sd[1], max(r[1] for r in steps) <= 600 * MS
                    )
                for posted, bill, priced, real, cap, tight, loose in steps:
                    self.assertLessEqual(tight, loose)
                    self.assertLessEqual(real, priced + tight)
                    if cap is not None:
                        self.assertLessEqual(priced + posted, cap)
                        self.assertLessEqual(real + bill, cap + tight + bill - posted)
                if (
                    letter == "b"
                    and early
                    and kind == "rectangle"
                    and group == "concurrency"
                ):
                    self.assertEqual(
                        steps[-1][1] <= 600 * MS, not forced and not common
                    )
        self.assertEqual([r[5] for r in past(57, "forecast")["advance"]], [35, 65, 70])
