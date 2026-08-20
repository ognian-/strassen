#!/usr/bin/env python3
"""Focused tests for the thin semantic Plan-25 coordinator."""

from __future__ import annotations

from dataclasses import replace
import unittest

from plan25_fixture_data import (
    EXPECTED_CONTROL_ROW_COUNT, EXPECTED_EXCEPTIONAL_ROOT_COUNT,
    EXPECTED_LOGICAL_ROW_COUNT, EXPECTED_SERVICE_COUNT,
)
from u3_plan25 import (
    CampaignDependencies, Plan25CoordinatorError, manifest_report,
    run_campaign, static_manifest,
)


class _Data:
    def __init__(self, payload):
        self.payload = payload

    def to_data(self, **_options):
        return dict(self.payload)


class Plan25CoordinatorTests(unittest.TestCase):
    def _dependencies(self):
        calls = []
        alias = _Data({"kind": "alias"})
        foundation = object()
        seams = _Data({
            "root_count": EXPECTED_EXCEPTIONAL_ROOT_COUNT,
            "service_count": EXPECTED_SERVICE_COUNT,
        })
        attempts = _Data({
            "logical_row_count": EXPECTED_LOGICAL_ROW_COUNT,
            "paired_collapsed_outcome_count": 1_093,
            "complete": True,
        })
        phase5 = _Data({
            "global_effect_census": {
                "consumer_count": 3,
                "service_count": EXPECTED_SERVICE_COUNT,
                "row_count": 3 * EXPECTED_SERVICE_COUNT,
                "strict_full_complement_service_ids_by_consumer": {
                    "native": [], "wrong": [], "absent": [],
                },
                "formal_port_relative_complement_service_ids_by_consumer": {
                    "native": [], "wrong": [], "absent": [],
                },
            },
            "macro_atlas": {
                "paired_k4_control_count": 1_093,
                "ambiguity_difference_count": 0,
            },
        })
        analysis = _Data({
            "decision": {
                "decision": "F", "recommendation": "bounded",
                "exactly_one_recommendation": True,
            },
        })
        snapshots = iter((
            {"setup": "before"}, {"setup": "after"},
        ))

        def record(name, value):
            def function(*_args):
                calls.append(name)
                return value
            return function

        dependencies = CampaignDependencies(
            compile_alias=record("alias", alias),
            compile_foundation=record("foundation", foundation),
            compile_seams=record("seams", seams),
            compile_attempts=record("attempts", attempts),
            compile_phase5=record("phase5", phase5),
            compile_analysis=record("analysis", analysis),
            independent_check=record("checker", {
                "complete": True, "decision": "F",
                "seams": {"control_count": EXPECTED_CONTROL_ROW_COUNT},
                "phase5": {
                    "effect_row_count": 3 * EXPECTED_SERVICE_COUNT,
                    "paired_k4_control_count": 1_093,
                    "strict_complement_count": 0,
                    "relative_complement_count": 0,
                    "ambiguity_count": 0,
                },
            }),
            snapshot_environment=lambda: next(snapshots),
            compare_environment=lambda _left, _right: {
                "setup_binding_unchanged": True,
                "apoly_environment_unchanged": True,
                "identical": True,
            },
        )
        return dependencies, calls, attempts, analysis

    def test_manifest_is_side_effect_free_and_separates_cut_from_operation(self):
        report = manifest_report()
        self.assertFalse(report["producer_started"])
        manifest = report["manifest"]
        self.assertNotEqual(
            manifest["exceptional_arm_id"],
            manifest["exceptional_entrance_operation_id"],
        )
        self.assertEqual(manifest["expected"]["logical_rows"], 1_333_116)

    def test_campaign_runs_phases_once_in_scientific_order(self):
        dependencies, calls, _attempts, _analysis = self._dependencies()
        report = run_campaign(dependencies=dependencies)
        self.assertEqual(calls, [
            "alias", "foundation", "seams", "attempts", "phase5",
            "analysis", "checker",
        ])
        self.assertEqual(
            report["phase5"]["global_effect_census"]["row_count"],
            3 * EXPECTED_SERVICE_COUNT,
        )
        self.assertEqual(report["analysis"]["decision"]["decision"], "F")
        self.assertTrue(report["exactly_one_plan26_recommendation"])

    def test_incomplete_attempts_cannot_publish_a_negative_decision(self):
        dependencies, _calls, attempts, _analysis = self._dependencies()
        attempts.payload["complete"] = False
        with self.assertRaises(Plan25CoordinatorError):
            run_campaign(dependencies=dependencies)

    def test_incomplete_phase5_product_cannot_publish_a_decision(self):
        dependencies, _calls, _attempts, _analysis = self._dependencies()
        original = dependencies.compile_phase5

        def incomplete(*args):
            value = original(*args)
            value.payload["global_effect_census"]["row_count"] -= 1
            return value

        dependencies = replace(dependencies, compile_phase5=incomplete)
        with self.assertRaises(Plan25CoordinatorError):
            run_campaign(dependencies=dependencies)

    def test_grounding_scope_requires_no_complement_or_ambiguity(self):
        dependencies, _calls, _attempts, _analysis = self._dependencies()
        original = dependencies.compile_phase5

        def contradicted(*args):
            value = original(*args)
            value.payload["global_effect_census"][
                "formal_port_relative_complement_service_ids_by_consumer"
            ]["native"] = ["service"]
            return value

        dependencies = replace(dependencies, compile_phase5=contradicted)
        with self.assertRaises(Plan25CoordinatorError):
            run_campaign(dependencies=dependencies)

    def test_independent_decision_must_match(self):
        dependencies, _calls, _attempts, _analysis = self._dependencies()
        dependencies = replace(
            dependencies,
            independent_check=lambda _seams, _attempts, _phase5: {
                "complete": True, "decision": "E",
                "seams": {"control_count": EXPECTED_CONTROL_ROW_COUNT},
                "phase5": {
                    "effect_row_count": 3 * EXPECTED_SERVICE_COUNT,
                    "paired_k4_control_count": 1_093,
                    "strict_complement_count": 0,
                    "relative_complement_count": 0,
                    "ambiguity_count": 0,
                },
            },
        )
        with self.assertRaises(Plan25CoordinatorError):
            run_campaign(dependencies=dependencies)

    def test_independent_checker_must_replay_every_control(self):
        dependencies, _calls, _attempts, _analysis = self._dependencies()
        dependencies = replace(
            dependencies,
            independent_check=lambda _seams, _attempts, _phase5: {
                "complete": True, "decision": "F",
                "seams": {"control_count": EXPECTED_CONTROL_ROW_COUNT - 1},
                "phase5": {
                    "effect_row_count": 3 * EXPECTED_SERVICE_COUNT,
                    "paired_k4_control_count": 1_093,
                    "strict_complement_count": 0,
                    "relative_complement_count": 0,
                    "ambiguity_count": 0,
                },
            },
        )
        with self.assertRaises(Plan25CoordinatorError):
            run_campaign(dependencies=dependencies)

    def test_environment_is_sampled_after_a_phase_failure(self):
        snapshots = []

        def snapshot():
            snapshots.append(len(snapshots))
            return {"ordinal": len(snapshots)}

        dependencies = CampaignDependencies(
            compile_alias=lambda: (_ for _ in ()).throw(RuntimeError("boom")),
            compile_foundation=lambda: object(),
            compile_seams=lambda _a, _b: object(),
            compile_attempts=lambda _s: object(),
            compile_phase5=lambda _a: object(),
            compile_analysis=lambda _a: object(),
            independent_check=lambda _s, _a, _p: {},
            snapshot_environment=snapshot,
            compare_environment=lambda _a, _b: {},
        )
        with self.assertRaises(RuntimeError):
            run_campaign(dependencies=dependencies)
        self.assertEqual(len(snapshots), 2)


if __name__ == "__main__":
    unittest.main()
