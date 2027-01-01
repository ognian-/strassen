"""LXII. Verify the signed lattice, CM and recovery comparisons."""

import json
import unittest
from pathlib import Path

from composition.sixtytwo import strata


class SignedGeometry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = strata.run()

    def test_ledger(self):
        path = Path(__file__).parent / "artifacts/campaign62/strata.json"
        self.assertEqual(
            json.loads(json.dumps(self.record)), json.loads(path.read_text())
        )

    def test_hidden_sign(self):
        readings = self.record["signs"]
        self.assertEqual(readings["common"], 0)
        for side in ("left", "right"):
            row = readings[side]
            self.assertEqual([x[1] for x in row["forbidden"]], [55, 495, 330, 275, 55])
            self.assertEqual((row["safe_instructions"], row["hidden_pairs"]), (165, 55))
            i, j, a, b = row["first_alias"]
            self.assertEqual([k for k in range(11) if a[k] != b[k]], [i, j])
            self.assertNotIn(b, [a[k:] + a[:k] for k in range(11)])
        self.assertEqual(self.record["points"]["coefficients"], 216)

    def test_palettes(self):
        c = self.record["cm"]
        self.assertEqual(c["13_3"]["stabilizers"], [1, 1, 3, 1])
        self.assertEqual(c["13_2"]["cancellations"], [(1, 2), (3, 4)])
        for k in ("11_3", "13_5", "17_3"):
            self.assertFalse(c[k]["cancellations"])
            self.assertEqual(c[k]["stabilizers"], [1] * 4)
        prices = self.record["palettes"]
        self.assertEqual([p["sharp_price"] for p in prices.values()], [8, 10, 14])
        self.assertEqual(prices["11"]["expectation"], [464, 840])
        self.assertEqual(prices["13"]["expectation"], [2256, 3024])
        self.assertEqual(prices["17"]["expectation"], [22122, 17160])
        tally = prices["17"]["explicit_orders"]
        self.assertEqual((sum(n for _, n in tally), tally[-1]), (802, (35, 1)))

    def test_octic_return(self):
        b = self.record["boundary"]
        self.assertEqual(
            (b["rank"], b["main_rank"], b["local_exponents"]), (24, 8, [2, 2, 6, 6])
        )
        self.assertEqual((sum(b["degrees"]), 4 * b["exceptional_unit"]), (16, 3072))
        self.assertEqual(b["signed_checks"], 80)

    def test_reduction_and_period_gap(self):
        g = self.record["reduction"]
        self.assertEqual(
            (g["labels"], g["torsion_tests"], g["smooth_affine_tests"]), (5, 6, 22)
        )
        gram = g["fixed_gram_times_three"]
        self.assertEqual(
            [A[0][0] * A[1][1] - A[0][1] ** 2 for A in gram.values()], [15, 5]
        )
        self.assertGreater(self.record["kummer"]["D"] ** 2, 2 * 25000**2)
        for m, n, z in self.record["kummer"]["samples"]:
            self.assertEqual(abs(2 * m * m - (2**17 * n) ** 2), z)
            self.assertGreater(z, 0)

    def test_signed_glue(self):
        a = self.record["moving_graphs"]
        self.assertEqual(
            (len(a["terms"]), a["primitive"], a["positive_sites"]), (8, 21, 6)
        )
        self.assertEqual(sum(f for _, f in a["moment"]), 64)
        for d, e in ((4, 4), (12, 20), (8, 16)):
            M, defect = strata.gluing(d, e)
            self.assertEqual(defect, 4 if d == 8 else 2)
            # Charge zero-sum tensors directly, without using the recurrence.
            x = [(-1) ** i for i in range(d)]
            y = [(-1) ** i for i in range(e)]
            self.assertEqual(
                sum(a * b * M[i][j] for i, a in enumerate(x) for j, b in enumerate(y)),
                d * e // 8,
            )
