import json
import unittest
from math import comb
from pathlib import Path

import numpy as np

from composition.fiftysix.waveblind import lv, waves


class TestBlind(unittest.TestCase):
    def test_mask_and_score(self):
        data = json.loads(Path("artifacts/campaign56/wavekeys.json").read_text())
        trial = json.loads(Path("artifacts/campaign56/waveblind.json").read_text())
        passed = []
        for band in trial["results"].values():
            for case in band.values():
                for v in case.values():
                    r = v["reverse"]
                    wins = sum(
                        row[perm.index(0)] == max(row) and row.count(max(row)) == 1
                        for row, perm in zip(
                            r["blind_scores"], data["hidden"], strict=True
                        )
                    )
                    self.assertEqual(wins, r["wins"])
                    tail = min(
                        1,
                        80
                        * sum(comb(8, i) * 3 ** (8 - i) for i in range(wins, 9))
                        / 4**8,
                    )
                    self.assertEqual(tail, r["corrected_tail"])
                    y, c, e, g = v["primary"]
                    np.testing.assert_allclose(
                        (2 * np.array(c) - e) / y, g, rtol=1e-8, atol=1e-15
                    )
                    passed.append(tail < 0.05 and g[0] > max(0, *g[1:]))
        self.assertEqual(len(passed), 80)
        self.assertEqual(sum(passed), 0)

    def test_alternate(self):
        order = np.random.default_rng(349).permuted(
            np.tile(np.arange(4), (8, 1)), axis=1
        )
        vals = np.arange(1, 33, dtype=float).reshape(8, 4)
        g = np.r_[np.take_along_axis(vals, order, axis=1).ravel(), np.arange(33, 49)]
        z, step = waves(399, 16, g, order)
        x = 399.5 + np.arange(18)
        for i in range(4):
            q = 0.5 + 1j * vals[:, i, None]
            raw = -2 * (x[None, :] ** q / q).real.sum(axis=0)
            np.testing.assert_allclose(z[32 + i], raw / np.sqrt(x), atol=1e-12)
            np.testing.assert_allclose(step[32 + i], np.diff(raw), atol=1e-11)
        labels = np.arange(5000, 5352)
        sides = lv.arc(44)
        perm = lv.permutation(labels, sides, np.random.default_rng(128))
        np.testing.assert_array_equal(np.sort(perm), np.arange(len(labels)))
        np.testing.assert_array_equal(sides, sides[perm])
        np.testing.assert_array_equal(labels % 30, labels[perm] % 30)
