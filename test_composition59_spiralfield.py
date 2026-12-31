"""An independent check of both erased coordinates, and of closure of each band."""

import json
from itertools import combinations
from pathlib import Path
from unittest import TestCase

import numpy as np

from composition.fiftyseven.commonlist import matrices

A = json.loads(
    (Path(__file__).parent / "artifacts/campaign59/spiralfield.json").read_text()
)


class SpiralTests(TestCase):
    def test_blind(self):
        U, V = matrices()
        y = np.hstack([U, V])
        I = A["receive"]["basis"] + A["receive"]["first"][0]
        self.assertTrue(np.allclose(U[:, 5], V[:, 1]))
        self.assertEqual(len(set(I)), 20)
        for q in combinations(I, 18):
            self.assertEqual(np.linalg.matrix_rank(y[np.array(q) - 1]), 18)

    def test_bands(self):
        for r in (9675, 10575):
            t = A[str(r - 3)]
            self.assertLess(abs(t["closure"]), 1e-5)
            self.assertGreater(t["witnesses"][str(r)]["dims"][1], 0)
            for scores in t["scores"].values():
                for v, lo, hi in zip(scores[2], scores[4], scores[5], strict=True):
                    self.assertLessEqual(lo, v)
                    self.assertLessEqual(v, hi)

    def test_bill(self):
        _, a, b, c, d = A["stocks"]["insured"]
        self.assertLessEqual(max(a, b), c)
        self.assertLessEqual(c, d)

    def test_literal_cuts(self):
        for r, count in ((9675, 3), (10575, 1)):
            data = A[str(r - 3)]["witnesses"]
            self.assertTrue(all(data[str(r + s)]["dims"] == [0, 0] for s in (-2, 2)))
            rec = data[str(r)]
            pairs = rec["pairs"]
            self.assertEqual(len({x for row in pairs for x in row}), 2 * len(pairs))
            groups = {}
            for t, v in pairs:
                groups.setdefault((t <= 0, t % 30, v <= 1, (v - 1) % 30), []).append(
                    (t, v)
                )
            live = [q for q in groups.values() if len(q) > 1]
            self.assertTrue(all(len(q) == 2 for q in live))
            self.assertEqual(rec["dims"], [0, len(live)])
            self.assertEqual(len(live), count)
            self.assertIn([(r // 5, 1 - 2 * r // 3), (r, 1)], live)
            for i, marks in enumerate(rec["positive"]):
                overlap = set(marks) & {t for q in live for p in q for t in p}
                self.assertEqual(bool(overlap), i != 1)
