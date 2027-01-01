"""Independent checks for repair witnesses, physical lists and successive losses."""

import json
import math
import unittest
from itertools import combinations
from pathlib import Path

import sympy as sp

from composition.sixtyone.triples import ADVANCED, FIRST, dimensions, jones, readings
from composition.sixtyone.triples_menu import FIXED, MENU, ROLES, STOCK


def archive(name=""):
    return json.loads(
        (Path(__file__).parent / f"artifacts/campaign61/triples{name}.json").read_text()
    )


class Repair(unittest.TestCase):
    def test_binary(self):
        for result in archive().values():
            panel = result["panels"]
            self.assertEqual(result["search"]["stages"][-1], 0)
            H = panel["checks"]
            n = len(H[0])
            self.assertEqual(sum(panel["minor_tests"].values()), math.comb(n, 3))
            bits = [
                sum((x & 1) << j for j, x in enumerate(v)) for v in zip(*H, strict=True)
            ]
            self.assertEqual(len(set(bits)), n)
            self.assertFalse(set(bits) & {0})
            self.assertFalse(set(bits) & {x ^ y for x, y in combinations(bits, 2)})
            for k, v in panel["retirement"].items():
                self.assertIn(int(k), v)
                self.assertEqual(len(set(v)), 4)
                a, b, c, d = v
                self.assertEqual(bits[a] ^ bits[b], bits[c] ^ bits[d])

    def test_integral(self):
        o = dimensions()
        for key, ws in (("first", FIRST), ("advanced", ADVANCED)):
            panel = archive()[key]["panels"]
            old = jones([w[1:] for w in ws]).col_join(o[[0, -1], :])
            extra = readings(panel["final"].split(), o)
            H = sp.Matrix(panel["checks"])
            self.assertEqual(H * old.col_join(extra), sp.zeros(H.rows, 70))
            self.assertEqual(H[:, 72:][2:, :], -sp.eye(H.rows - 2))
            self.assertEqual(panel["peak"], max(map(abs, H)))
            self.assertGreater(panel["height"], panel["peak"])
            for i, j, k, g in panel["failures"]:
                short = H[:10, [i, j, k]]
                self.assertEqual(
                    math.gcd(
                        *(
                            int(short[list(c), :].det())
                            for c in combinations(range(10), 3)
                        )
                    ),
                    g,
                )
                self.assertEqual(
                    math.gcd(
                        *(
                            int(H[list(c), [i, j, k]].det())
                            for c in combinations(range(H.rows), 3)
                        )
                    ),
                    1,
                )

    def test_menu(self):
        R = archive("_menu")
        self.assertEqual(sum(R["changes"].values()), 753)
        self.assertEqual(sum(x != y for x, y in zip(FIXED, STOCK, strict=True)), 6)
        self.assertTrue(set(STOCK + MENU) <= set(ROLES))
        W = [set(r["positions"]) for r in R["bank"]]
        self.assertEqual(len(W), 6)
        self.assertEqual(set.union(*W), set(range(91)))
        for i in range(len(W)):
            self.assertTrue(W[i] - set.union(*(W[:i] + W[i + 1 :])))

    def test_gallery(self):
        for row in archive("_gallery"):
            total = 0
            self.assertEqual(len(row["proofs"]), 16)
            for cell in row["proofs"]:
                C = cell["cert"]
                self.assertEqual(C["patterns"], 108)
                self.assertLess(C["gain_milli"], 100000)
                self.assertEqual(len(set(C["peak_gain_loss"])), 3)
                total += C["patterns"]
            self.assertEqual(total, 12**3)
