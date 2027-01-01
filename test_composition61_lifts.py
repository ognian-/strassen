"""Independent geometric and rectangular-bank checks."""

import json
import unittest
from pathlib import Path

import numpy as np

from composition.sixty.lieorders import cd
from composition.sixtyone.lifts import HALVES, D, E, I, U


class Lifts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(
            (Path(__file__).parent / "artifacts/campaign61/lifts.json").read_text()
        )

    def test_supports(self):
        h = cd(4)
        self.assertTrue(np.array_equal(HALVES[0][:4, :4], h[:, 1, :].T))
        self.assertTrue(np.array_equal(HALVES[1][4:, 4:], h[1].T))
        for n in range(8):
            self.assertTrue(np.array_equal(U @ E[n] @ U.T, D[n, n] * E[n]))
        counts = self.data["octaves"]["chart"]
        self.assertEqual(counts, {"1,1": 64, "2,1": 64, "3,1": 64})
        self.assertEqual(len(self.data["double"]["chart"]), 9)

    def test_equality(self):
        T = cd(8)

        def m(x, y):
            return np.einsum("i,j,ijk->k", x, y, T)

        a = I[1] + I[2] + I[3]
        b = m(-a, I[4])
        self.assertTrue(np.array_equal(m(a, b), 3 * I[4]))
        self.assertTrue(np.array_equal(m(D @ a, U @ b), 3 * U[:, 4]))
        self.assertFalse(np.all(m(D @ a, D @ b) % 3 == 0))
        for name, size in zip(
            ("graves", "double", "octaves"), (16, 48, 240), strict=True
        ):
            table = self.data[name]["moves"]
            self.assertEqual(sum(v["count"] for v in table["classes"].values()), size)
            self.assertEqual(table["intermediates"], [2, 2])
            self.assertTrue(all(k[5:7] == "00" for k in table["classes"]))
            self.assertEqual(table["naive_twice"], list(2 * m(D @ a, D @ b)))

    def test_pentagon(self):
        for k, r in enumerate(self.data["pentagon"]["early_charges"]):
            s, t = map(max, zip(*r, strict=True))
            self.assertEqual(s, max(k, (k + 5) // 2))
            self.assertEqual(t, (k + 9) // 2)
