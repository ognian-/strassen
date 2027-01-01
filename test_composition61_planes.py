"""Independent shell characters, incidence weighting and a frame witness."""

import json
import unittest
from fractions import Fraction as Q
from pathlib import Path

import numpy as np

from composition.sixty.lieorders import Order, cd
from composition.sixtyone.planes import model


class Angles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(
            (Path(__file__).parent / "artifacts/campaign61/planes.json").read_text()
        )

    def test_increments(self):
        for p, (x, y) in {13: (-119, 253), 37: (1081, -44603)}.items():
            for d in self.data.values():
                for kind in ("planes", "incidences"):
                    panel = d[str(p)][kind]
                    c = Q(panel["decoded"])
                    self.assertEqual(Q(panel["increments"]["4"]), Q(x, 105 * p**2) * c)
                    self.assertEqual(
                        Q(panel["increments"].get("6", "0")), Q(y, 252 * p**3) * (1 - c)
                    )

    def test_marked(self):
        for d in self.data.values():
            a, b = d["square"], d["hex"]
            w = Q(a["with_identity"], a["with_identity"] + b["with_identity"])
            self.assertEqual(w, Q(2 * a["count"], 2 * a["count"] + 3 * b["count"]))
            for p in (13, 37):
                self.assertEqual(Q(d[str(p)]["incidences"]["decoded"]), w)
        for p in (61, 73, 97):
            for d in (0, 1):
                points, _ = model(d, p)
                self.assertEqual(len(points), 2 * (4 + 2 * d))
                self.assertEqual(
                    set(map(tuple, points)), {(-j, i + d * j) for i, j in points}
                )

    def test_frame(self):
        o = Order("octaves")
        frames = self.data["octaves"]["frames"]
        self.assertEqual(set(frames["axes"]), {"123", "132"})
        r = np.array(frames["moving_example"])
        self.assertEqual(np.count_nonzero(r[4]), 4)
        self.assertFalse(np.any((o.V @ r.T @ o.U) % 4))
        for i in range(8):
            for j in range(8):
                table = cd(8)
                y = np.tensordot(r[i], table, 1)
                self.assertTrue(np.array_equal(2 * table[i, j] @ r, r[j] @ y))
