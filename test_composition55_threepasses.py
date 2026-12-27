"""The joint-only service, positive tie interval and priced parallel family."""

import json
import unittest
from collections import Counter
from itertools import pairwise

import numpy as np

from composition.campaign55 import ARCHIVE
from composition.fiftyfive.threepasses import counter
from composition.fiftyfour.common import past


class ThreeLicenses(unittest.TestCase):
    def test_limit(self):
        U, x, _, _ = counter("series", 0)
        V, y, _, _ = counter("series", 6)
        self.assertEqual(U, V)
        np.testing.assert_array_equal(x.argmax(axis=1), y.argmax(axis=1))
        self.assertTrue(
            ((x == x.max(axis=1)[:, None]) != (y == y.max(axis=1)[:, None])).any()
        )
        for n in (0, 5, 6):
            U, x, _, _ = counter("series", n)
            i = U.index((0, 0, 0, 0, 0, 5))
            self.assertEqual(x[i].argmax(), 0 if n == 5 else 7)

    def test_routes(self):
        for row in json.loads((ARCHIVE / "threepasses.json").read_text()):
            i = row["mode"]
            family = row["family"]
            old = past(53, "tolls")[i]
            base = [old["sites"].index(v) for v in old["base"]]
            B = {"series": [(11, 9), (11, 0)], "parallel": [(4, 12), (2, 11)]}[family][
                i
            ]
            C = tuple(row["census"]["third"])
            for word, t, charges, fees, stock, repeat, bests, path in row["paths"]:
                self.assertEqual(base + [3], path[: len(base) + 1])
                self.assertGreaterEqual(path[-1], 214)
                self.assertLess(max(path[:-1]), 214)
                seq = path[len(base) + int(repeat) : -1]
                for r in word:
                    j = seq.index(r)
                    seq = seq[j + int(repeat) :]
                H = Counter(pairwise(path))
                self.assertEqual(H[(11, 3)], 1)
                m = len({tuple(old["sites"][h][1]) for h in path[:-1]}) - 1
                bill = (
                    t * (len(path) - 1)
                    + m * stock
                    + sum(
                        H[e] * z + f * bool(H[e])
                        for e, z, f in zip([(3, 11), B, C], charges, fees)
                    )
                )
                self.assertEqual(bill, bests[-1])
            if family == "series":
                self.assertEqual(
                    row["paths"][0][-2],
                    ([105] * 7 + [103]) if not i else [85] * 7 + [83],
                )
            else:
                for n, _, a, b in row["states"][2:]:
                    self.assertEqual(a[:3], b[:3])
                    self.assertEqual(a[1], 120 * n + 188 if i else 204 * n + 323)
