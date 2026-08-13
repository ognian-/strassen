"""Focused portability and negative-calibration tests for Plan 17."""

from __future__ import annotations

import ast
from pathlib import Path
import unittest

from u3_plan17_calibration import (
    _primitive_route_disposition,
    block_portability_report,
    chart_normal_control_report,
)


class Plan17ChartNormalCalibrationTests(unittest.TestCase):
    def test_six_symbolic_families_remain_annotations(self) -> None:
        report = chart_normal_control_report()
        self.assertEqual(report["status"], "complete_annotations_only")
        self.assertEqual(report["family_count"], 6)
        self.assertEqual(report["exceptional_parameter_set"], [-1, 0])
        self.assertTrue(report["all_corner_pure"])
        self.assertEqual(report["generic_cap_two_count"], 0)
        self.assertFalse(report["rounded_points_used"])
        self.assertFalse(report["dictionary_generator_claimed"])
        self.assertFalse(report["junction_generator_claimed"])

    def test_missing_signed_singleton_precedes_support_resemblance(self) -> None:
        source = (1, ((3, 1),))
        wrong_sign = (1, ((3, -1),))
        seed = (2, ((4, 1),))
        status, missing = _primitive_route_disposition(
            (source,), (wrong_sign,), seed,
        )
        self.assertEqual(status, "missing_exact_singleton_source")
        self.assertEqual(missing, (wrong_sign,))

    def test_target_collision_is_distinct_from_missing_source(self) -> None:
        source = (1, ((3, 1),))
        seed = (2, ((4, 1),))
        status, missing = _primitive_route_disposition(
            (source, seed), (source,), seed,
        )
        self.assertEqual(status, "primitive_seed_exact_target_collision")
        self.assertEqual(missing, ())


class Plan17BlockPortabilityIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.report = block_portability_report()

    def test_coordinate_routes_replay_but_sheared_sources_are_absent(self) -> None:
        report = self.report
        self.assertEqual(report["route_check_count"], 10)
        self.assertEqual(report["coordinate_primitive_success_count"], 5)
        self.assertEqual(report["coordinate_long_success_count"], 5)
        self.assertEqual(report["sheared_primitive_success_count"], 0)
        self.assertEqual(report["sheared_long_success_count"], 0)
        sheared = [row for row in report["rows"]
                   if row["block_name"] == "sheared-block-26"]
        self.assertEqual(len(sheared), 5)
        self.assertTrue(all(
            row["primitive_route_status"] == "missing_exact_singleton_source"
            and row["long_rooted_route_status"]
            == "required_exact_source_absent"
            and row["long_rooted_first_failed_step"] == 0
            for row in sheared
        ))
        self.assertFalse(report["support_resemblance_promoted"])
        self.assertFalse(report["portable_identity_implies_rooted_derivation"])

    def test_runtime_module_has_no_broad_plan16_producer_import(self) -> None:
        tree = ast.parse(Path(__file__).with_name(
            "u3_plan17_calibration.py"
        ).read_text())
        modules = {
            node.module for node in ast.walk(tree)
            if isinstance(node, ast.ImportFrom)
        } | {
            alias.name for node in ast.walk(tree)
            if isinstance(node, ast.Import) for alias in node.names
        }
        self.assertNotIn("u3_plan16_resume", modules)


if __name__ == "__main__":
    unittest.main()
