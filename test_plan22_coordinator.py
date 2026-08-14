"""Producer-free and decision tests for the Plan-22 coordinator."""

from __future__ import annotations

import os
import sys
import unittest
from unittest.mock import patch

import u3_plan22 as coordinator


def _base_report() -> dict[str, object]:
    return {
        "effect": None,
        "interface_atlas": {"bypass_T_R2_count": 1},
        "action_census": {"minimum_damage_count": 1},
        "route_campaign": {
            "complete": True, "cursor": None, "strict_repair_count": 0,
            "selected_cut": {"kind": "T_minus_entrance"},
        },
    }


class Plan22CoordinatorTests(unittest.TestCase):
    def test_manifest_binds_bounded_contract(self) -> None:
        row = coordinator.manifest_report()
        self.assertEqual(row["status"], "frozen_finite_contract")
        self.assertFalse(row["producer_started"])
        self.assertEqual(row["expected"]["two_hole_item_count"], 27)
        self.assertEqual(row["expected"]["joint_X_R1_item_count"], 0)
        self.assertEqual(row["expected"]["T_R2_bypass_item_count"], 1)
        self.assertEqual(row["expected"]["clean_R2_supplier_count"], 14)
        self.assertEqual(
            row["expected"]["noncoemitting_R2_supplier_count"], 14,
        )
        self.assertEqual(row["expected"]["raw_diagonal_action_count"], 512)
        self.assertEqual(row["expected"]["desired_middle_switch_count"], 128)
        self.assertEqual(row["expected"]["co_minimal_literal_cut_count"], 17)
        self.assertEqual(row["expected"]["co_minimal_A_plus_cut_count"], 7)
        supplied = row["manifest_sha256"]
        payload = {key: value for key, value in row.items()
                   if key != "manifest_sha256"}
        self.assertEqual(supplied, coordinator.stable_digest(payload))

    def test_status_does_not_import_producers(self) -> None:
        names = (
            "u3_plan22_interfaces", "u3_plan22_actions",
            "u3_plan22_context", "u3_plan22_search", "plan22_apoly_check",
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
            "CONDA_DEFAULT_ENV": "not-apoly", "CONDA_PREFIX": "/tmp/no",
        }, clear=False):
            with self.assertRaisesRegex(
                coordinator.Plan22CoordinatorError, "read-only apoly",
            ):
                coordinator.steering_report()

    def test_decision_prefers_positive_results_then_cursor(self) -> None:
        report = _base_report()
        report["effect"] = {
            "closed_target": True, "result_weight": 23,
            "strict_old_V_repair": True,
        }
        self.assertEqual(
            coordinator._decision(report),
            "plan23_rigidity_orbit_and_independent_hit_finalization",
        )
        report["effect"] = {
            "closed_target": False, "result_weight": 25,
            "strict_old_V_repair": True,
        }
        self.assertEqual(
            coordinator._decision(report),
            "plan23_saturate_strict_repair_critical_pair_family",
        )
        report["effect"]["result_weight"] = 26
        self.assertEqual(
            coordinator._decision(report),
            "plan23_pay_strict_repair_cost_with_economy_compositions",
        )
        report["effect"] = None
        report["route_campaign"]["complete"] = False
        report["route_campaign"]["cursor"] = {"ordinal": 4}
        self.assertEqual(
            coordinator._decision(report),
            "plan23_resume_repair_compatible_context_cursor",
        )

    def test_local_cut_decisions_remain_distinct(self) -> None:
        report = _base_report()
        decisions = {
            "A_plus_entrance": "plan23_synthesize_exact_A_plus_entrance_cut",
            "T_minus_entrance": (
                "plan23_synthesize_unique_T_minus_R2_plus_bypass_cut"
            ),
            "clean_R2_plus_supplier": (
                "plan23_synthesize_unique_T_minus_R2_plus_bypass_cut"
            ),
            "outside_k4_action_damage": (
                "plan23_synthesize_minimum_relative_action_damage_cut"
            ),
        }
        for kind, expected in decisions.items():
            report["route_campaign"]["decision"] = "unclassified"
            report["route_campaign"]["selected_cut"] = {"kind": kind}
            self.assertEqual(coordinator._decision(report), expected)

    def test_measured_campaign_decisions_are_mapped_directly(self) -> None:
        report = _base_report()
        report["route_campaign"]["selected_cut"] = None
        rows = {
            "E_T_or_clean_R2_prerequisite_cut": (
                "plan23_synthesize_unique_T_minus_R2_plus_bypass_cut"
            ),
            "G_target_restricted_corner_relative_222": (
                "plan23_open_target_restricted_corner_relative_222_shell"
            ),
        }
        for measured, expected in rows.items():
            report["route_campaign"]["decision"] = measured
            self.assertEqual(coordinator._decision(report), expected)

        report["route_campaign"]["decision"] = (
            "D_A_or_R1_absorption_prerequisite_cut"
        )
        report["route_campaign"]["selected_cut"] = {
            "kind": "T_minus_entrance",
        }
        report["route_campaign"]["co_minimal_literal_cuts"] = (
            [{"kind": "A_plus_entrance"} for _ in range(7)]
            + [{"kind": "T_minus_entrance"} for _ in range(2)]
            + [{"kind": "clean_R2_plus_supplier"} for _ in range(8)]
        )
        self.assertEqual(
            coordinator._decision(report),
            "plan23_classify_and_synthesize_seven_exact_A_plus_entrance_cuts",
        )

        report["route_campaign"]["co_minimal_literal_cuts"] = (
            [{"kind": "A_plus_entrance"} for _ in range(6)]
            + [{"kind": "T_minus_entrance"} for _ in range(11)]
        )
        self.assertEqual(
            coordinator._decision(report),
            "plan23_synthesize_joint_or_direct_A_context_cut",
        )

    def test_scope_guards_disallow_shortcuts(self) -> None:
        guards = coordinator.manifest_report()["scope_guards"]
        self.assertFalse(guards["raw_open_presentation_promoted"])
        self.assertFalse(guards["termkey_only_match_promoted"])
        self.assertFalse(guards["middle_support_action_promoted"])
        self.assertFalse(guards["live_R1_at_repair_allowed"])

    def test_post_hit_handoff_is_explicit_on_both_branches(self) -> None:
        no_hit = coordinator._post_hit_handoff(None)
        self.assertEqual(no_hit["status"], "not_run_no_passing_constructor")
        strict = type("StrictRoute", (), {
            "strict_old_v_repair": True,
        })()
        with self.assertRaisesRegex(
            coordinator.Plan22CoordinatorError,
            "literal H_root transform/replay callbacks",
        ):
            coordinator._post_hit_handoff(strict)


if __name__ == "__main__":
    unittest.main()
