"""Reconcile every residual inventory and the common placement controls."""

from unittest import TestCase

from composition.fiftyseven.rightsets import read
from composition.sixty.movement_trials import exact


class FourStarts(TestCase):
    def test_inventory(self):
        data = read("movement_fours", 61)
        prior = [
            r
            for i in range(3)
            for r in read(f"movement_bids{i}", 60)
            if r[1:3] == [3, 4]
        ]
        self.assertEqual(sum(r[3] for r in prior[:6]), 36033)
        self.assertEqual(sum(r[3] for r in prior), 48699)
        for q, p in zip(data["palettes"], prior[:6], strict=True):
            r = q["record"]
            self.assertEqual(r[:4], p[:4])
            self.assertEqual(r[4], p[5])
            self.assertEqual(r[3], r[5])
            self.assertLessEqual(r[6], 400000000)
            self.assertEqual(r[8], len(q["solutions"]))
            self.assertEqual(r[8], sum(r[-2:]))
            self.assertLessEqual(q["starts"][5], r[5])
            for core, price, lift in q["solutions"]:
                self.assertEqual(list(map(len, core)), [18, 3, 4])
                if price > 1:
                    self.assertTrue(lift["forced"])
                else:
                    self.assertEqual(sum(lift["verified"][-2:]), 163306)

    def test_controls(self):
        data = read("movement_fours", 61)
        self.assertEqual(data["placement"], read("movement_physical", 60))
        for (calls, n), (w, s, p, _, o) in zip(
            data["trials"], read("movement_trials", 60), strict=True
        ):
            self.assertGreater(calls, 0)
            self.assertEqual(n, len(o))
            self.assertEqual(sorted(map(list, exact(w, s, p))), o)
