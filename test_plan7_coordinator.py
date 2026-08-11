"""Plan-7 coordinator, mode-audit, and widening-order controls."""

from __future__ import annotations

import unittest
from types import SimpleNamespace
from unittest.mock import patch

from plan7_records import resource_envelope, scientific_domain
from u3_benchmark import ProductionViability, VIABILITY_CHECK_NAMES
from u3_plan7 import (
    current_status,
    execute_lane_a_production_stage,
    execute_lane_b_production_interval,
    lane_a_production_plan,
    widening_schedule,
)
from u3_plan7_controls import run_matched_mode_audit


class CoordinatorTests(unittest.TestCase):
    @staticmethod
    def _authorized(configuration_digest: str = "4" * 64) -> ProductionViability:
        return ProductionViability(
            tuple((name, True) for name in VIABILITY_CHECK_NAMES),
            True, "dictionary-index", 1.0, 1.0, 1,
            configuration_digest, "5" * 64, 1, 1,
            "2" * 64,
            "3" * 64,
            str(resource_envelope()["envelope_id"]),
            str(scientific_domain()["domain_id"]),
            "all checks passed",
        )

    def test_widening_order_is_locked_and_not_production_authorized(self) -> None:
        schedule = widening_schedule()
        self.assertEqual(tuple(stage.ordinal for stage in schedule.stages),
                         (1, 2, 3, 4, 5, 6))
        self.assertEqual(schedule.stages[0].branch_rows,
                         ((23, 0, 0, 19, 4),))
        self.assertEqual(len(schedule.stages[1].branch_rows), 9)
        self.assertEqual(schedule.stages[4].mode, "gf2-complete")
        self.assertFalse(schedule.to_data()["current_production_authorization"])
        self.assertIn("below weight 19", schedule.below_weight19_pause_rule)

    def test_lane_a_widening_and_naive27_are_prepared_but_gate_locked(self) -> None:
        plan = lane_a_production_plan()
        self.assertEqual(tuple(stage.start_name for stage in plan.stages),
                         ("block-26", "block-26", "naive-27"))
        self.assertEqual(plan.stages[1].caps.to_data(), {
            "atom_depth_cap": 2,
            "maximum_word_weight_along_path": 28,
            "start_relative_insertion_buffer_cap": 4,
            "insertion_buffer_definition": "cardinality(current_support_minus_start)",
            "maximum_zero_goal_columns": None,
            "maximum_dirty_cells": None,
            "dirty_cell_definition": (
                "goal_multiplicity_not_one_or_junk_multiplicity_not_zero_or_two"
            ),
            "widening_ordinal": 1,
        })
        self.assertFalse(plan.to_data()["production_execution_authorized"])
        denied = ProductionViability(
            tuple((name, False) for name in VIABILITY_CHECK_NAMES),
            False, None, None, None, None, None, None,
            0, 1,
            "2" * 64,
            "3" * 64,
            str(resource_envelope()["envelope_id"]),
            str(scientific_domain()["domain_id"]),
            "production withheld",
        )
        with self.assertRaisesRegex(ValueError, "passed production gate"):
            execute_lane_a_production_stage(1, denied)
        with self.assertRaisesRegex(ValueError, "passed viability record"):
            execute_lane_b_production_interval(  # type: ignore[arg-type]
                None, None, denied, max_nodes=1,
            )

    def test_authorized_lane_a_record_includes_os_resource_measurement(self) -> None:
        fake_outcome = SimpleNamespace(to_data=lambda: {"kind": "fake-outcome"})
        with (
            patch("u3_plan7.bounded_move_descent", return_value=fake_outcome),
            patch("u3_plan7.time.perf_counter", side_effect=(10.0, 12.5)),
            patch("u3_plan7.time.process_time", side_effect=(3.0, 4.25)),
            patch("u3_plan7.peak_process_rss_bytes", return_value=123_456),
        ):
            record = execute_lane_a_production_stage(1, self._authorized())
        self.assertEqual(record["resource_measurement"], {
            "elapsed_seconds": 2.5,
            "cpu_seconds": 1.25,
            "peak_rss_bytes": 123_456,
            "rss_scope": "process_high_water_mark_at_work_interval_completion",
        })
        self.assertEqual(len(record["record_sha256"]), 64)

    def test_current_status_does_not_promote_infrastructure_to_science(self) -> None:
        status = current_status()
        self.assertEqual(status["phase1_exact_census"]["matching_orbits"], 182_942)
        self.assertEqual(status["phase1_exact_census"]["seed_tuple_orbits"],
                         12_238_382)
        self.assertFalse(status["phase5"]["large_production_run_started"])
        self.assertEqual(status["phase5"]["lane_a_naive27"], "prepared_not_run")
        self.assertFalse(status["scientific_success_criterion_met"])
        self.assertTrue(status["conditional_lp"]
                        ["counter_witness_survives_palindromy"])

    def test_matched_clean_modes_complete_the_identical_vertical_slice(self) -> None:
        audit = run_matched_mode_audit()
        self.assertTrue(audit.accepted)
        self.assertTrue(audit.identical_supports)
        self.assertEqual(audit.clean_complete_sign_prunes, 0)


if __name__ == "__main__":
    unittest.main()
