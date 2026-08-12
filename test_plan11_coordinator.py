"""Focused integration tests for the Plan-11 coordinator surface."""

from __future__ import annotations

from types import SimpleNamespace
import sys
import unittest
from unittest.mock import patch

from plan11_records import (
    INHERITED_PLAN10_CAMPAIGN_SHA256,
    INHERITED_PLAN10_CONFIGURATION_SHA256,
    INHERITED_PLAN10_MANIFEST_ID,
    PLAN11_FAMILY,
    Plan11Manifest,
)
from u3_plan11 import (
    PLAN10_NEAR_CORE_COUNT,
    PLAN10_TWO_BUFFER_AUGMENTATION,
    Plan11CoordinatorError,
    coefficient_report,
    campaign_summary_report,
    conservation_report,
    core_census_report,
    current_manifest,
    flexible_compiler_report,
    manifest_report,
    pair_compiler_report,
    phase0_report,
    pilot_report,
    status_report,
    steering_report,
)


class Plan11CoordinatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        # Real bounded controls: root 300 is completely pruned at threshold
        # 18, and the compilers are query-based rather than global products.
        cls.core300 = core_census_report(300, 301)
        cls.pairs0 = pair_compiler_report(0)
        cls.flex0 = flexible_compiler_report(0)
        cls.coefficients = coefficient_report()

    def test_manifest_freezes_only_the_strict_two_buffer_component(self) -> None:
        manifest = current_manifest()
        self.assertEqual(Plan11Manifest.from_data(manifest.to_data()), manifest)
        report = manifest_report()
        self.assertEqual(report["active_family"], PLAN11_FAMILY)
        self.assertEqual(report["weight"], 23)
        self.assertEqual(report["h"], 8)
        self.assertEqual(report["residual_threshold"], 18)
        self.assertEqual(report["repeated_port_h8"], "not_started")
        self.assertFalse(report["live_inherited_replay_performed"])
        self.assertFalse(report["producer_started"])

    def test_phase0_replays_live_plan10_manifest_campaign_and_config(self) -> None:
        fake_manifest = SimpleNamespace(
            manifest_id=INHERITED_PLAN10_MANIFEST_ID,
        )
        fake_campaign = {
            "campaign_id": INHERITED_PLAN10_CAMPAIGN_SHA256,
            "exact_j1m7_miss": True,
            "support_word_count": 0,
            "expanded_mathematical_counts": {
                "near_core_count": PLAN10_NEAR_CORE_COUNT,
            },
            "maximum_near_core_root": {"root_ordinal": 5_866},
        }
        fake_h8 = {
            "mode_population": {
                "two_buffer": PLAN10_TWO_BUFFER_AUGMENTATION,
                "repeated_port": 586_040_942_026_368,
            },
            "two_buffer_by_zero_profile_multiset": [
                PLAN10_TWO_BUFFER_AUGMENTATION,
            ] + [0] * 9,
            "h8_full_mask_solver_launched": False,
            "root_rows_sha256": "a" * 64,
            "special_profile_rows_sha256": "b" * 64,
        }
        fake_transport = {
            "root_count": 7_633,
            "complete_decorated_states_transportable": True,
            "partial_core_intervals_transportable": False,
            "execution_counters_transportable": False,
        }
        with (
            patch("u3_plan11.plan10_check_report",
                  return_value={"status": "passed"}),
            patch("u3_plan11.plan10_status_report", return_value={
                "status": "complete",
                "result": "fixed_anchor_J1m7_family_exactly_empty",
            }),
            patch("u3_plan11.live_plan10_manifest",
                  return_value=fake_manifest),
            patch("u3_plan11.plan10_campaign_summary_report",
                  return_value=fake_campaign),
            patch("u3_plan11.live_plan10_configuration_sha256",
                  return_value=INHERITED_PLAN10_CONFIGURATION_SHA256),
            patch("u3_plan11.plan10_h8_inventory_report",
                  return_value=fake_h8),
            patch("u3_plan11.plan11_transport_report",
                  return_value=fake_transport),
        ):
            report = phase0_report()
        self.assertEqual(report["status"], "complete")
        self.assertEqual(report["plan10"]["near_core_count"], 1_576_056)
        self.assertEqual(
            report["h8_projection"]["two_buffer_augmentation"],
            PLAN10_TWO_BUFFER_AUGMENTATION,
        )
        self.assertFalse(
            report["apoly"]["neighbour_repository_writes_allowed"]
        )

    def test_root300_is_a_complete_real_threshold18_empty_control(self) -> None:
        report = self.core300
        self.assertEqual(report["root_interval"], [300, 301])
        self.assertEqual(report["completed_root_count"], 1)
        row = report["rows"][0]
        self.assertEqual(row["total_core_count"], 31_474_080)
        self.assertEqual(row["processed_core_count"], 31_474_080)
        self.assertEqual(row["permanent_pruned_core_count"], 31_474_080)
        self.assertEqual(row["visited_leaf_count"], 0)
        self.assertEqual(row["retained_core_count"], 0)
        self.assertEqual(row["bucket_count"], 0)
        self.assertFalse(report["pair_or_flexible_solver_started"])

    def test_pair_compiler_owns_a_new_pair_only_digest(self) -> None:
        report = self.pairs0
        self.assertEqual(report["goal_pair_count"], 78)
        self.assertEqual(len(report["pair_compiler_sha256"]), 64)
        self.assertEqual(len(report["first_pair_only_sha256"]), 64)
        self.assertTrue(report["direct_indexed_zero_xor_agree"])
        self.assertEqual(
            sum(report["pair_size_histogram"].values()),
            report["pair_augmentation"],
        )
        self.assertIn("3+3", report["pair_size_histogram"])
        self.assertFalse(report["joint_C_times_Z_augmentation_claimed"])

    def test_explicit_conservation_command_binds_new_and_inherited_routes(self):
        report = conservation_report()
        self.assertEqual(report["status"], "passed")
        self.assertEqual(report["all_root"]["two_buffer_augmentation"],
                         PLAN10_TWO_BUFFER_AUGMENTATION)
        self.assertEqual(report["all_root"]["projected_signature_count"], 241)
        self.assertEqual(
            [row["root_ordinal"] for row in report["literal_controls"]["rows"]],
            [0, 300],
        )
        self.assertFalse(report["support_claimed"])

    def test_flexible_compiler_keeps_full_factor_and_even_demand_view_apart(self) -> None:
        report = self.flex0
        self.assertEqual(report["augmentation"], 25**5)
        self.assertEqual(report["full_syndrome_weight_range"], list(range(6)))
        self.assertEqual(report["demanded_even_weights"], [0, 2, 4])
        self.assertEqual(
            [row["weight"] for row in report["positive_query_controls"]],
            list(range(6)),
        )
        self.assertTrue(report["full_factor_not_replaced_by_even_view"])
        self.assertFalse(report["full_materialization_performed"])

    def test_coefficient_control_is_8_plus_5_and_never_promoted(self) -> None:
        report = self.coefficients
        self.assertEqual(report["completion_partition"], [8, 5])
        self.assertEqual(report["ratio_count"], 24)
        self.assertEqual(report["control"]["attempt"]["outcome"], "negative")
        self.assertTrue(report["control"]["attempt"]["unsupported_control"])
        self.assertFalse(report["control"]["family_negative_claimed"])
        self.assertEqual(report["real_coefficient_attempt_count"], 0)
        self.assertTrue(report["real_attempts_require_verified_GF2_support"])
        self.assertFalse(report["finite_miss_implies_general_rational_empty"])

    def test_status_and_report_consume_read_only_evidence_only(self) -> None:
        atlas = SimpleNamespace(
            level_counts=(("six_core_capacity", 0),),
            to_data=lambda: {"kind": "fake-atlas"},
        )
        steering = SimpleNamespace(
            decision="continue_two_buffer_coverage",
            coverage_kind="pilot",
            to_data=lambda: {
                "kind": "plan11_single_steering_record",
                "decision": "continue_two_buffer_coverage",
            },
        )
        evidence = ({"kind": "measured-root300"}, atlas, steering)
        with patch("u3_plan11._current_read_only_evidence",
                   return_value=evidence):
            status = status_report()
        self.assertEqual(status["status"], "pilot_complete_campaign_pending")
        self.assertEqual(status["steering_decision"],
                         "continue_two_buffer_coverage")
        self.assertFalse(status["producer_started_by_status"])
        self.assertIsNone(status["GF2_support_word_count_on_complete_family"])

        with (
            patch("u3_plan11._current_read_only_evidence",
                  return_value=evidence),
            patch("u3_plan11_atlas.atlas_summary",
                  return_value={"kind": "fake-summary"}),
        ):
            report = steering_report()
        self.assertEqual(report["decision_count"], 1)
        self.assertEqual(report["steering"]["decision"],
                         "continue_two_buffer_coverage")
        self.assertFalse(report["producer_started_by_report"])
        self.assertFalse(report["scientific_miss_claimed"])

    def test_pilot_and_current_summary_keep_producers_explicit(self) -> None:
        partial = SimpleNamespace(root_ordinal=0, complete=False)
        measured = SimpleNamespace(root_ordinal=300, complete=True)
        calls = []

        def run_root(root):
            calls.append(root)
            return partial

        fake_campaign = SimpleNamespace(
            run_root_pilot=run_root,
            documented_root300_pilot=lambda: measured,
            campaign_summary_report=lambda result: {
                "root_ordinal": result.root_ordinal,
                "complete": result.complete,
            },
        )
        with patch.dict(sys.modules, {
            "u3_plan11_campaign": fake_campaign,
        }):
            pilot = pilot_report(0, 1)
            current = campaign_summary_report()
        self.assertEqual(calls, [0])
        self.assertEqual(pilot["frontier_root_ordinals"], [0])
        self.assertFalse(pilot["all_root_claimed"])
        self.assertEqual(current["documented_pilot"]["root_ordinal"], 300)
        self.assertFalse(current["representative_campaign_started"])
        self.assertFalse(current["final_campaign_constants_guessed"])

    def test_invalid_ranges_and_roots_fail_before_producer_work(self) -> None:
        for start, stop in ((0, 0), (-1, 1), (7_633, 7_634), (2, 1)):
            with self.assertRaises(Plan11CoordinatorError):
                core_census_report(start, stop)
        for root in (-1, 7_633, True):
            with self.assertRaises(Plan11CoordinatorError):
                pair_compiler_report(root)
            with self.assertRaises(Plan11CoordinatorError):
                flexible_compiler_report(root)


if __name__ == "__main__":
    unittest.main()
