import unittest

from u3_plan14_calibration import (
    chart_flow_record,
    chart_flow_report,
    compare_plan13_metric,
    plan13_distance14_control,
)


class Plan14CalibrationTests(unittest.TestCase):
    def test_six_symbolic_families_are_exact_corner_pure_controls(self):
        report = chart_flow_report()
        self.assertEqual(report["family_count"], 6)
        self.assertTrue(report["all_corner_pure"])
        self.assertFalse(report["rounded_points_used"])
        self.assertEqual(report["parameter_field"], "Q")
        self.assertEqual(report["coefficientwise_identity_ring"], "Z[t]")
        self.assertEqual(report["generic_cap_two_count"], 0)
        self.assertFalse(report["junction_generator_claimed"])

    def test_support_walls_are_exact_and_specialize_back_to_strassen(self):
        for operand in ("P", "Q", "R"):
            for position in ((0, 1), (1, 0)):
                with self.subTest(operand=operand, position=position):
                    record = chart_flow_record(operand, position)
                    self.assertEqual(record.exceptional_parameters, (-1, 0))
                    self.assertEqual(record.exceptional_cap_two_rows[-1], (0, True))
                    self.assertFalse(record.generic_cap_two)
                    self.assertEqual(len(record.record_sha256), 64)

    def test_plan13_witness_is_negative_and_metric_requires_a_map(self):
        control = plan13_distance14_control()
        self.assertEqual((control["distance"], control["residual_weight"],
                          control["candidate_weight"], control["overlap"]),
                         (14, 12, 2, 0))
        self.assertFalse(control["near_molecule_claimed"])
        residual = int(control["residual_mask"], 16)
        candidate = int(control["candidate_mask"], 16)
        self.assertEqual(tuple(index for index in range(729)
                               if (residual >> index) & 1),
                         tuple(control["residual_cells"]))
        self.assertEqual(tuple(index for index in range(729)
                               if (candidate >> index) & 1),
                         tuple(control["candidate_cells"]))
        self.assertEqual((residual ^ candidate).bit_count(), 14)
        self.assertEqual(residual & candidate, 0)
        self.assertEqual(compare_plan13_metric(object())["status"],
                         "metric_inapplicable")
        mapped = compare_plan13_metric(
            object(), lambda _: ((1 << 12) - 1, (1 << 12) | (1 << 13)),
        )
        self.assertEqual(mapped["status"], "comparable")
        self.assertEqual(mapped["distance"], 14)


if __name__ == "__main__":
    unittest.main()
