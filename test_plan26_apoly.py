#!/usr/bin/env python3
"""Authoritative live Environment-A replay for Plan 26."""

from __future__ import annotations

from functools import lru_cache
import json
import os
import unittest


LIVE = os.environ.get("PLAN26_RUN_LIVE_APOLY") == "1"


def _compact_report(report: dict[str, object]) -> dict[str, object]:
    handoff = report["handoff"]  # type: ignore[assignment]
    shell = report["shell"]  # type: ignore[assignment]
    connectors = report["connectors"]  # type: ignore[assignment]
    replay = report["replay"]  # type: ignore[assignment]
    analysis = report["analysis"]  # type: ignore[assignment]
    checked = report["independent_check"]  # type: ignore[assignment]
    environment = report["environment"]  # type: ignore[assignment]
    controls = replay["controls"]  # type: ignore[index]
    before = environment["before"]  # type: ignore[index]
    after = environment["after"]  # type: ignore[index]
    environment_keys = (
        "setup_binding_source", "setup_sha256", "worktree_setup_sha256",
        "worktree_setup_matches_binding", "neighbor_head", "status_sha256",
        "tracked_diff_sha256", "staged_diff_sha256",
        "untracked_list_sha256", "apoly_explicit_sha256",
        "apoly_python_executable", "apoly_python_version",
        "apoly_python_implementation", "deterministic_environment",
        "apoly_runtime_sha256", "neighbor_writes_performed",
        "environment_install_or_upgrade_performed", "access_mode",
    )
    return {
        "schema": "plan26_live_compact_report_v1",
        "handoff": {key: handoff[key] for key in (
            "handoff_id", "alias_atlas_id", "ingress_foundation_id", "cut_id",
            "target_witness", "minimum_overlap_word", "supporting_corners",
            "protected_m_witness", "protected_m_owner",
            "protected_source_occurrence_id", "source_future_id",
            "source_state_id", "source_core_id", "source_lane",
            "source_peak_weight", "collapsed_operation_id",
            "expanded_operation_ids", "chart_operation_ids",
            "repair_operation_id", "source_count", "service_count",
            "context_count",
        )},
        "shell": {key: shell[key] for key in (
            "shell_id", "support_schedule_id", "total_relation_count",
            "disposition_counts", "complete", "support_schedule_count",
            "incident_support_count", "exact_toward_target_count",
            "result_id", "relation_rows_sha256",
        )},
        "connectors": {key: connectors[key] for key in (
            "complete", "service_count", "logical_row_count",
            "source_ready_count", "exclusion_counts",
            "atomic_variant_audit_count", "atomic_eligible_service_count",
            "atomic_globally_ineligible_service_count",
            "atomic_seam_pair_count", "atomic_default_no_seam_pair_count",
            "atomic_viable_variant_count", "atlas_id",
        )},
        "replay": {
            **{key: replay[key] for key in (
                "complete", "replay_count", "source_ready_count",
                "materialized_count", "k4_commit_count", "success_count",
                "route_success_count", "failure_counts",
                "discovery_difference_count", "replay_rows_sha256", "atlas_id",
            )},
            "controls": {key: controls[key] for key in (
                "expanded_control_count", "expanded_tensor_equal",
                "expanded_owner_no_go", "inverse_context_control_count",
                "inverse_is_circular", "formal_absence_control_count",
                "formal_reclassification_count",
                "formal_controls_still_absent", "control_id",
            )},
        },
        "analysis": {
            **{key: analysis[key] for key in (
                "populations", "complete", "residual_count", "frontier_count",
                "frontier_sha256", "analysis_id",
            )},
            "frontiers_by_layer": {
                name: {"count": value["count"], "sha256": value["sha256"]}
                for name, value in analysis["frontiers_by_layer"].items()
            },
            "decision": analysis["decision"],
        },
        "independent_check": {
            "passed": checked["passed"], "complete": checked["complete"],
            "populations": checked["populations"],
            "decision": checked["decision"],
            "report_sha256": checked["report_sha256"],
            "handoff_report_sha256": checked["handoff"]["report_sha256"],
            "shell_report_sha256": checked["shell"]["report_sha256"],
            "connector_report_sha256": checked["connectors"]["report_sha256"],
            "replay_report_sha256": checked["replay"]["report_sha256"],
        },
        "environment": {
            "before": {key: before[key] for key in environment_keys},
            "after": {key: after[key] for key in environment_keys},
            "comparison": environment["comparison"],
        },
        "exactly_one_plan27_recommendation": report[
            "exactly_one_plan27_recommendation"
        ],
    }


@lru_cache(maxsize=1)
def _report() -> dict[str, object]:
    from u3_plan26 import run_campaign

    return run_campaign(include_rows=False)


@unittest.skipUnless(LIVE, "set PLAN26_RUN_LIVE_APOLY=1 for full live replay")
class Plan26LiveApolyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.report = _report()

    @classmethod
    def tearDownClass(cls) -> None:
        print("PLAN26_LIVE_REPORT=" + json.dumps(
            _compact_report(cls.report),
            sort_keys=True, separators=(",", ":"),
        ))

    def test_every_phase_and_independent_check_complete(self) -> None:
        self.assertTrue(cls_bool(self.report["shell"], "complete"))
        self.assertTrue(cls_bool(self.report["connectors"], "complete"))
        self.assertEqual(
            self.report["connectors"]["atomic_viable_variant_count"], 0,
        )
        self.assertTrue(cls_bool(self.report["replay"], "complete"))
        self.assertTrue(cls_bool(self.report["independent_check"], "passed"))
        self.assertTrue(cls_bool(self.report["independent_check"], "complete"))

    def test_exactly_one_bounded_plan27_recommendation(self) -> None:
        self.assertTrue(self.report["exactly_one_plan27_recommendation"])
        decision = self.report["analysis"]["decision"]
        self.assertTrue(decision["exactly_one_recommendation"])
        self.assertIn(decision.get("decision", decision.get("code")),
                      tuple("PABCDEFG"))

    def test_neighbor_and_apoly_inventory_unchanged(self) -> None:
        comparison = self.report["environment"]["comparison"]
        self.assertTrue(comparison["setup_binding_unchanged"])
        self.assertTrue(comparison["apoly_environment_unchanged"])
        self.assertEqual(comparison["plan26_access_mode"], "read_only")


def cls_bool(value: object, name: str) -> bool:
    return bool(value[name])  # type: ignore[index]


if __name__ == "__main__":
    unittest.main()
