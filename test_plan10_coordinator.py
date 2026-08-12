"""Bounded integration tests for the Plan-10 coordinator surface."""

from __future__ import annotations

import unittest
from unittest.mock import patch
from types import SimpleNamespace

from plan10_records import Plan10Manifest
from u3_h8_projection import (
    EXPECTED_H8_INVENTORY_SHA256,
    EXPECTED_H8_SPECIAL_PROFILE_SHA256,
)
from u3_j1m7_buffers import (
    EXPECTED_ALL_ROOT_CATALOG_SHA256,
    EXPECTED_LITERAL_DICTIONARY_SHA256,
    EXPECTED_ZERO_INCIDENCES,
)
from u3_plan10 import (
    INHERITED_PLAN9_CAMPAIGN_SHA256,
    INHERITED_PLAN9_MANIFEST_ID,
    PLAN10_ELIGIBLE_RESIDUAL_WEIGHTS,
    Plan10CoordinatorError,
    atlas_report,
    buffers_report,
    campaign_summary_report,
    check_report,
    coefficient_report,
    current_manifest,
    h8_inventory_report,
    inherited_configuration_sha256,
    manifest_report,
    near_core_report,
    phase0_report,
    pilot_report,
    status_report,
    steering_report,
)


class Plan10CoordinatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.buffers = buffers_report()
        cls.coefficients = coefficient_report()
        cls.near300 = near_core_report(300, 301)
        cls.pilot300 = pilot_report(300, 301)
        cls.atlas300 = atlas_report(300, 301)

    def test_manifest_binds_plan9_buffers_ordering_and_frozen_caps(self) -> None:
        manifest = current_manifest()
        self.assertEqual(Plan10Manifest.from_data(manifest.to_data()), manifest)
        self.assertEqual(manifest.inherited_plan9_manifest_id,
                         INHERITED_PLAN9_MANIFEST_ID)
        self.assertEqual(manifest.inherited_plan9_campaign_sha256,
                         INHERITED_PLAN9_CAMPAIGN_SHA256)
        self.assertEqual(manifest.buffer_catalog_sha256,
                         EXPECTED_ALL_ROOT_CATALOG_SHA256)
        report = manifest_report()
        self.assertEqual(report["status"], "frozen")
        self.assertFalse(report["live_inherited_replay_performed"])
        self.assertEqual(len(report["campaign_configuration_sha256"]), 64)

    def test_phase0_replays_the_exact_inherited_boundary(self) -> None:
        fake_check = {
            "integration_root": {
                "ordinal": 300,
                "concrete_nonlinear_cores": 31_474_080,
                "support_word_count": 0,
            }
        }
        fake_status = {
            "manifest_id": INHERITED_PLAN9_MANIFEST_ID,
            "status": "complete",
            "result": "fixed_anchor_J1m6_family_exactly_empty",
            "root_count": 7_633,
            "support_word_count": 0,
            "active_h": 6,
            "higher_h_started": False,
            "campaign_shard_manifest_sha256": (
                INHERITED_PLAN9_CAMPAIGN_SHA256
            ),
            "total_concrete_nonlinear_cores": 2_569_538_429_152,
        }
        fake_manifest = SimpleNamespace(
            manifest_id=INHERITED_PLAN9_MANIFEST_ID,
            to_data=lambda: {"manifest_id": INHERITED_PLAN9_MANIFEST_ID},
        )
        with (
            patch("u3_plan10.plan9_check_report", return_value=fake_check),
            patch("u3_plan10.plan9_status_report", return_value=fake_status),
            patch("u3_plan10.live_plan9_manifest", return_value=fake_manifest),
        ):
            report = phase0_report()
        self.assertEqual(report["status"], "complete")
        self.assertEqual(report["active_family"], "J.1m_7")
        self.assertEqual(report["active_h"], 7)
        self.assertEqual(report["plan9_terminal"]["root_count"], 7_633)
        self.assertEqual(report["plan9_terminal"]["support_word_count"], 0)
        self.assertEqual(
            report["plan9_terminal"]["campaign_shard_manifest_sha256"],
            INHERITED_PLAN9_CAMPAIGN_SHA256,
        )
        self.assertFalse(report["h8_full_mask_started"])
        self.assertFalse(report["apoly"]["neighbour_repository_writes_allowed"])

    def test_buffer_command_replays_small_dictionary_not_all_roots(self) -> None:
        report = self.buffers
        self.assertTrue(report["literal_dictionary_replayed_this_call"])
        self.assertFalse(report["all_root_two_route_replayed_this_call"])
        self.assertEqual(
            report["literal_dictionary"]["literal_dictionary_sha256"],
            EXPECTED_LITERAL_DICTIONARY_SHA256,
        )
        self.assertEqual(report["all_root"]["zero_incidences"],
                         EXPECTED_ZERO_INCIDENCES)
        self.assertEqual(report["all_root"]["literal_catalog_sha256"],
                         EXPECTED_ALL_ROOT_CATALOG_SHA256)
        self.assertTrue(report["all_root"]["independent_equal"])

    def test_root300_near_core_and_support_commands_are_exact_controls(self) -> None:
        near = self.near300
        self.assertEqual(near["root_interval"], [300, 301])
        self.assertEqual(near["completed_root_count"], 1)
        self.assertEqual(near["frontier_root_ordinals"], [])
        self.assertEqual(near["rows"][0]["total_core_count"], 31_474_080)
        self.assertEqual(near["rows"][0]["near_core_count"], 0)
        self.assertFalse(near["join_or_flexible_solver_started"])

        pilot = self.pilot300
        self.assertEqual(pilot["kind"], "plan10_j1m7_pilot")
        self.assertEqual(pilot["root_interval"], [300, 301])
        self.assertEqual(pilot["completed_root_count"], 1)
        self.assertEqual(pilot["frontier_root_ordinals"], [])
        self.assertEqual(pilot["aggregates"]["near_core_count"], 0)
        self.assertEqual(pilot["aggregates"]["support_word_count"], 0)
        self.assertFalse(pilot["all_root_claimed"])

    def test_coefficient_command_keeps_control_and_real_attempts_separate(self) -> None:
        report = self.coefficients
        self.assertEqual(report["completion_partition"], [7, 6])
        self.assertEqual(report["ratio_count"], 21)
        self.assertFalse(report["support_verified_control"])
        self.assertEqual(
            tuple(row["route"] for row in report["ordered_control_routes"]),
            ("affine_separator",),
        )
        self.assertEqual(report["ordered_control_routes"][0]["outcome"],
                         "negative")
        self.assertTrue(report["control_attempt"]["unsupported_control"])
        self.assertFalse(
            report["control_attempt"]["general_rational_unsat_claimed"]
        )
        self.assertEqual(report["real_coefficient_attempt_count"], 0)
        self.assertEqual(
            report["real_attempt_status"],
            "zero_after_terminal_empty_support_campaign",
        )
        self.assertFalse(
            report["finite_miss_implies_general_rational_empty"]
        )

        terminal_empty = coefficient_report({
            "exact_j1m7_miss": True,
            "support_word_count": 0,
        })
        self.assertEqual(terminal_empty["real_coefficient_attempt_count"], 0)
        self.assertEqual(
            terminal_empty["real_attempt_status"],
            "zero_after_terminal_empty_support_campaign",
        )

    def test_atlas_command_accepts_a_real_empty_control_without_promotion(self) -> None:
        report = self.atlas300
        self.assertEqual(report["root_interval"], [300, 301])
        self.assertEqual(report["completed_root_count"], 1)
        self.assertEqual(report["frontier_root_ordinals"], [])
        atlas = report["atlas"]
        self.assertEqual(atlas["level_counts"], {
            "six_core_low_band": 0,
            "buffer_aligned": 0,
            "flex_capacity": 0,
            "support": 0,
            "algorithmic": 0,
        })
        self.assertFalse(atlas["molecule_claimed"])
        self.assertTrue(atlas["teacher"]["full_729_target_replay"])
        self.assertFalse(atlas["teacher"]["active_search_term"])

    def test_h8_command_uses_frozen_projection_and_never_full_masks(self) -> None:
        report = h8_inventory_report()
        self.assertEqual(report["status"],
                         "complete_frozen_projected_inventory")
        self.assertEqual(report["root_count"], 7_633)
        self.assertEqual(report["root_rows_sha256"],
                         EXPECTED_H8_INVENTORY_SHA256)
        self.assertEqual(report["special_profile_rows_sha256"],
                         EXPECTED_H8_SPECIAL_PROFILE_SHA256)
        self.assertFalse(report["producer_replay_performed_this_call"])
        self.assertFalse(report["h8_full_mask_solver_launched"])
        self.assertEqual(report["full_mask_words_constructed"], 0)
        self.assertFalse(
            report["capacity_sidecar"]["capacity_exclusion_authorized"]
        )

    def test_campaign_summary_status_and_report_bind_exact_outcome(self) -> None:
        campaign = campaign_summary_report()
        self.assertEqual(campaign["status"],
                         "complete_exact_orbit_campaign")
        self.assertEqual(campaign["completed_root_count"], 7_633)
        self.assertEqual(campaign["frontier_root_ordinals"], [])
        self.assertEqual(campaign["support_word_count"], 0)
        self.assertTrue(campaign["exact_j1m7_miss"])
        self.assertEqual(
            campaign["expanded_mathematical_counts"]["near_core_count"],
            1_576_056,
        )
        self.assertEqual(
            campaign["expanded_mathematical_counts"]["overlap_pair_count"],
            0,
        )
        self.assertFalse(campaign["caps_are_mathematical_misses"])
        self.assertFalse(campaign["final_campaign_constants_guessed"])
        self.assertTrue(
            campaign["representative_pair_oracle"]["two_exact_routes_agree"]
        )
        bridge = campaign["near_core_port_spectrum_identity"]
        self.assertEqual(bridge["normalized_total"], 1_576_056)
        self.assertTrue(bridge["positive_iff_min_nu222_zero"])

        status = status_report()
        self.assertEqual(status["status"], "complete")
        self.assertEqual(status["result"],
                         "fixed_anchor_J1m7_family_exactly_empty")
        self.assertEqual(tuple(status["eligible_residual_weights"]),
                         PLAN10_ELIGIBLE_RESIDUAL_WEIGHTS)
        self.assertTrue(status["support_campaign_started"])
        self.assertTrue(status["support_campaign_complete"])
        self.assertTrue(status["h8_projection_preview_started"])
        self.assertFalse(status["h8_full_mask_started"])
        self.assertEqual(status["steering_decision"], "prefer_two_buffer_h8")
        self.assertEqual(len(inherited_configuration_sha256()), 64)

        report = steering_report()
        self.assertEqual(report["status"], "complete")
        self.assertEqual(report["steering"]["decision"],
                         "prefer_two_buffer_h8")
        self.assertFalse(report["h8_full_mask_started"])
        self.assertTrue(report["campaign"]["exact_j1m7_miss"])
        self.assertEqual(report["atlas"]["first_empty_level_after_nonempty"],
                         "buffer_aligned")
        self.assertEqual(len(report["steering_sha256"]), 64)

    def test_check_is_bounded_and_names_every_skipped_extended_pass(self) -> None:
        with patch("u3_plan10.phase0_report",
                   return_value={"kind": "checked_phase0"}):
            report = check_report()
        self.assertEqual(report["status"], "passed")
        self.assertEqual(report["root300"]["near_core_count"], 0)
        self.assertEqual(report["root300"]["support_word_count"], 0)
        self.assertFalse(report["extended_buffer_replay_performed"])
        self.assertFalse(report["all_root_spectrum_bridge_replay_performed"])
        self.assertFalse(report["all_root_campaign_performed"])
        self.assertFalse(report["h8_producer_replay_performed"])
        self.assertFalse(report["h8_full_mask_started"])

    def test_invalid_ranges_fail_before_solver_work(self) -> None:
        for start, stop in ((0, 0), (-1, 1), (7_633, 7_634), (2, 1)):
            with self.assertRaises(Plan10CoordinatorError):
                near_core_report(start, stop)
            with self.assertRaises(Plan10CoordinatorError):
                pilot_report(start, stop)
            with self.assertRaises(Plan10CoordinatorError):
                atlas_report(start, stop)


if __name__ == "__main__":
    unittest.main()
