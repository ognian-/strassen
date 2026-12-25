import json
from collections import Counter
from unittest import TestCase

import numpy as np

from composition.campaign54 import ARCHIVE
from composition.fiftyfour import cmfamily as f
from composition.fiftyfour import cmswitch as s


class CM(TestCase):
    def test_synthesis_orientation(self):
        r = s.run({}, ARCHIVE)
        self.assertEqual(
            json.loads(json.dumps(r)),
            json.loads((ARCHIVE / "cmswitch.json").read_text()),
        )
        w = r["higher"]
        self.assertEqual(w["surface_steps"], [4, 4, 8, 8])
        self.assertEqual(w["read_steps"], [8, 8, 4, 4])
        rows = np.array(w["read_first"])
        cols = np.array(w["pushed"]).T
        # Both signed routes recombine through a permutation of the four slots.
        T = np.sign(cols).T @ np.sign(rows).T
        np.testing.assert_array_equal(cols @ T @ rows, 32 * np.eye(4, dtype=int))
        self.assertEqual(r["failed_C_to_D"]["map_dimension"], 0)
        self.assertEqual(r["non_permutations"][:3], [[1, 0, 0], [2, 1, 0], [3, 6, 6]])

    def test_prices(self):
        a = f.census(3, 1)
        self.assertEqual(a["installed"], {6: 6, 10: 18})
        self.assertEqual(
            f.availability()["common_actions"], Counter({3: 4, 2: 6, 1: 4, 0: 1})
        )
        self.assertEqual(f.marked()["quarter"]["price"], 8)

    def test_cover(self):
        z = json.loads((ARCHIVE / "cmfamily.json").read_text())["least"]["4"]
        a, b = [[(tuple(t), u) for t, u in v] for v in z["seeds"]]
        self.assertEqual(sum(z["routings"].values()), 13728)
        for p in (4, 5, 6):
            f.check(a, p)
            f.check(b, p)
            self.assertFalse({x for x, _ in a} & {x for x, _ in b})
            a, b = f.extend(a, b, p)
