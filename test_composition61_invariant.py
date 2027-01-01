"""Exact controls for support via periods, and the historical plane inverse."""

import unittest
from fractions import Fraction

from composition.sixtyone import invariant as jets
from composition.sixtyone import invariant_pf as pf
from composition.sixtyone import invariant_planes as planes


class PeriodOrders(unittest.TestCase):
    def test_degree_bound(self):
        data = jets.degree_bound(2, 4)
        self.assertEqual((data["primitive"], data["test_rank"]), (21, 1))
        self.assertEqual(data["upper_order"], 133370)
        full = jets.degree_bound(4, 33)
        self.assertEqual(full["primitive"] - 2 * full["test_rank"], 18463136)

    def test_same_support_different_order(self):
        for v in [(2, 2, 1, 3), (2, 2, 3, 1)]:
            for a, delay in [((2, 1, 0, 0), 4), ((1, 1, 0, 0), 1)]:
                self.assertEqual(jets.direct(a, v, 4), delay)
                self.assertEqual(jets.order(a, [v], 4), delay)
        self.assertEqual(jets.radix(2, 5)["orders_power_reduced"], [32, 1])
        self.assertEqual(jets.radix(5, 1)["orders_power_reduced"], [5, 5])

    def test_degree_33(self):
        data = jets.control33()
        self.assertEqual(data["32"]["rational"], [2] * 5 + [12])
        self.assertEqual(data["32"]["single"], [20, 8, 14, 11, 29, 23])
        self.assertEqual(
            [data[str(i)]["rational"][-1] for i in range(29, 33)], [3, 4, 6, 12]
        )

    def test_series(self):
        coeffs = pf.expansion(32)
        self.assertEqual(coeffs, pf.connection(32))
        y, b = coeffs
        self.assertEqual(y[2], Fraction(3, 8))
        self.assertEqual(b[4], Fraction(231, 2048))
        self.assertTrue(all(not y[i] for i in range(33) if i % 4 != 2))

    def test_smith_lengths(self):
        self.assertEqual(pf.lengths(1)["remaining_lengths"], [1, 0])
        self.assertEqual(pf.lengths(4)["remaining_lengths"], list(range(7, -1, -1)))
        table = pf.table()
        self.assertEqual(table["smith"], [1, 60])
        self.assertEqual(len(table["two_step_ambient_mod3"]), 1)
        self.assertEqual(table["two_step_mod3_probe_line"], 2)


class PlaneInverse(unittest.TestCase):
    def test_tail_and_weights(self):
        self.assertEqual(planes.exterior_signs(), 720)
        self.assertEqual(
            planes.tangent_ranks(),
            {"plane": 27, "union": 47, "weighted": 47, "both": 50},
        )
        self.assertEqual(planes.binary_pair(4, 5, 1), 0)
        self.assertNotEqual(planes.binary_pair(4, 5, 2), 0)
        self.assertNotEqual(planes.binary_pair(4, 5, -1), 0)
        self.assertEqual(list(planes.mixed_ranks().values()), [1, 2, 3, 3, 2, 1])

    def test_packets(self):
        data = planes.packets()
        self.assertEqual(data["rational"], 1860)
        self.assertEqual(data["slots"] - data["rational"], 1380)

    def test_slice(self):
        self.assertEqual(planes.slice_dimensions(2), [1, 3, 1, 0])
        self.assertEqual(planes.slice_dimensions(3), [1, 6, 6, 1, 0])
        data = planes.trace_blocks(5)
        self.assertEqual(data["graded"], [1, 15, 50, 50, 15, 1])
        self.assertEqual(data["ranks"], {"2": 32, "3": 122, "29": 132})


if __name__ == "__main__":
    unittest.main()
