#!/usr/bin/env python3
"""Focused producer-free and steering tests for the Plan-21 coordinator."""

from __future__ import annotations

import os
import sys
import unittest
from unittest.mock import patch

import u3_plan21 as coordinator


class Plan21CoordinatorTests(unittest.TestCase):
    def test_manifest_binds_named_finite_contract(self) -> None:
        row = coordinator.manifest_report()
        self.assertEqual(row["status"], "frozen_finite_contract")
        self.assertFalse(row["producer_started"])
        self.assertEqual(
            row["named_locus"]["source_future_id"],
            coordinator.SOURCE_FUTURE_ID,
        )
        self.assertEqual(row["expected"]["z2_total_zero_relation_count"],
                         30_980)
        self.assertEqual(row["expected"]["foundation_exact_directed_scc_size"],
                         38)
        self.assertEqual(
            row["expected"][
                "foundation_exact_directed_scc_grounded_term_count"
            ],
            16,
        )
        self.assertEqual(row["expected"]["foundation_and_closure_term_count"],
                         66)
        self.assertEqual(row["expected"]["target_boundary_presentation_count"],
                         35)
        self.assertEqual(row["expected"]["same_boundary_pair_count"], 595)
        self.assertEqual(
            row["expected"]["constructor_nonalias_abstract_count"], 681,
        )
        self.assertEqual(
            row["expected"]["next_context_action"],
            "materialize_owner_valid_repair_compatible_X_at_pinned_k4_interface",
        )
        self.assertEqual(
            row["expected"]["next_context_inverse_pair_count"], 4,
        )
        self.assertEqual(
            row["expected"]["next_context_signed_k4_face_family_count"], 16,
        )
        supplied = row["manifest_sha256"]
        payload = {key: value for key, value in row.items()
                   if key != "manifest_sha256"}
        self.assertEqual(supplied, coordinator.stable_digest(payload))

    def test_status_does_not_import_producers(self) -> None:
        names = (
            "u3_plan21_grammar", "u3_plan21_context",
            "u3_plan21_boundary", "u3_plan21_search",
            "plan21_apoly_check",
        )
        before = {name: sys.modules.get(name) for name in names}
        row = coordinator.status_report()
        self.assertEqual(row["status"], "ready_frozen_contract")
        self.assertFalse(row["producer_started"])
        for name in names:
            self.assertIs(sys.modules.get(name), before[name])

    def test_report_rejects_wrong_environment_before_producer_import(self) -> None:
        coordinator.steering_report.cache_clear()
        with patch.dict(os.environ, {
            "CONDA_DEFAULT_ENV": "not-apoly", "CONDA_PREFIX": "/tmp/not-apoly",
        }, clear=False):
            with self.assertRaisesRegex(
                coordinator.Plan21CoordinatorError, "read-only apoly",
            ):
                coordinator.steering_report()

    def test_decision_prefers_cursor_and_complete_cut(self) -> None:
        base = {
            "effect": None,
            "chart": {
                "status": "unknown_frontier", "cursor": {"ordinal": 7},
                "nonalias_abstract_count": 0,
                "applicable_item_count": 0,
                "selection_status": "chart_capped",
            },
            "microclosure": None,
            "zero_closures": {"first_grounding_tier": None},
        }
        self.assertEqual(
            coordinator._decision(base),
            "plan22_resume_exact_constructor_or_microclosure_cursor",
        )
        base["chart"] = {
            "status": "complete", "cursor": None,
            "nonalias_abstract_count": 0,
            "applicable_item_count": 0,
            "selection_status": "no_nonalias_coordinate_applicable",
        }
        self.assertEqual(
            coordinator._decision(base),
            "plan22_target_restricted_relative_S2_shell_for_A_cut",
        )

    def test_decision_lifts_a_complete_abstract_context_obstruction(self) -> None:
        report = {
            "effect": None,
            "chart": {
                "status": "complete", "cursor": None,
                "nonalias_abstract_count": 17,
                "applicable_item_count": 0,
                "selection_status": "no_nonalias_coordinate_applicable",
            },
            "microclosure": None,
            "zero_closures": {"first_grounding_tier": None},
        }
        self.assertEqual(
            coordinator._decision(report),
            "plan22_lift_named_constructor_context_obstruction",
        )

    def test_positive_effect_summary_routes_by_final_weight(self) -> None:
        base = {
            "chart": {
                "status": "complete", "cursor": None,
                "nonalias_abstract_count": 1,
                "applicable_item_count": 1,
                "selection_status": "selected_replay_complete",
            },
            "microclosure": None,
            "zero_closures": {"first_grounding_tier": None},
        }
        base["effect"] = {
            "closed_target": True, "result_weight": 23,
            "strict_old_V_repair": True,
        }
        self.assertEqual(
            coordinator._decision(base),
            "plan22_validate_and_classify_exact_rank_le_23_hit",
        )
        base["effect"] = {
            "closed_target": False, "result_weight": 25,
            "strict_old_V_repair": True,
        }
        self.assertEqual(
            coordinator._decision(base),
            "plan22_develop_owner_preserving_repair_family",
        )
        base["effect"]["result_weight"] = 26
        self.assertEqual(
            coordinator._decision(base),
            "plan22_find_economy_edge_paying_repair_price",
        )

    def test_raw_open_or_alias_guards_are_false(self) -> None:
        guards = coordinator.manifest_report()["scope_guards"]
        self.assertFalse(guards["raw_open_presentation_is_coordinate_operation"])
        self.assertFalse(guards["termkey_without_factor_witness_is_application"])
        self.assertFalse(guards["projected_scc_is_grounded_derivation"])
        self.assertFalse(guards["known_external_alias_is_new_family"])


if __name__ == "__main__":
    unittest.main()
