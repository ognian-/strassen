"""Independent residue, rank and exceptional-sign checks on the actual tables."""

import json
import unittest
from pathlib import Path

import numpy as np

from composition.sixtyone.contact import survivors
from composition.sixtyone.lifts import HALVES, E


class Contact(unittest.TestCase):
    def test_orders(self):
        W = json.loads(
            (Path(__file__).parent / "artifacts/campaign61/contact.json").read_text()
        )
        self.assertEqual(len(W["data"]), 12)
        for t in W["data"]:
            p, d, m = t["p"], t["d"], t["m"]
            M, rad, H = t["radical"]
            self.assertEqual((H * H - rad) % M, 0)
            r = p**d * pow(1009, -1, M) % M
            u = (r + 1) ** 2 % M
            q = (u * (u - 1) * (2 + u * (u - 1))) % M
            self.assertEqual(rad, (1 + 4 * q) % M)
            f = pow(r, 2 * m + 1, M)
            self.assertEqual(
                [
                    (2 * H * f + f * f) % M,
                    q * r * r * (20 - r * r) * pow(25, -1, M) % M,
                ],
                t["residue"],
            )
            for x, i in zip(t["residue"], t["physical"], strict=True):
                self.assertEqual(x % p**i, 0)
                self.assertNotEqual(x % p ** (i + 1), 0)

    def test_selected(self):
        for e, i, j, w in (
            (5, 5, 3, [0, 0, 1, 0]),
            (5, 6, 10, [1] * 4),
            (8, 6, 10, [0, 0, 0, 1]),
            (12, 11, 10, [0, 0, 1, 0]),
        ):
            self.assertEqual(survivors(2, e, i, j)["constants"], w)
            for flag, C in zip(
                w, [*HALVES, sum(HALVES), HALVES[0] - HALVES[1]], strict=True
            ):
                works = all(
                    not np.any(((C @ x - x @ C) * 2**v) % 2**e)
                    for x, v in zip(E[4:], (i, i, j, j), strict=True)
                )
                self.assertEqual(bool(flag), works)

    def test_two_units(self):
        for e in range(1, 12):
            r = survivors(2, e, 0, 0)
            self.assertEqual(
                (r["order"], r["price"], r["least_valuation"]), (1, 4, e - 1)
            )
            self.assertEqual(survivors(3, e, 0, 0)["price"], 0)
