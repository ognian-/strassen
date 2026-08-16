#!/usr/bin/env python3
"""Bounded synthetic tests for the measured Plan-24 coordinator."""

from __future__ import annotations

from types import SimpleNamespace
import unittest
from unittest.mock import patch

from u3_branch import stable_digest
from u3_plan24 import (
    CampaignDependencies, Plan24CoordinatorError, measured_report_extract,
    provider_dispositions, run_campaign, static_manifest,
)
from u3_plan24_analysis import DirectMeasurements, DirectSuffixSuccess


def _id(label: str) -> str:
    return stable_digest({"plan24-coordinator-test": label})


class _DataObject(SimpleNamespace):
    def to_data(self, **_kwargs):
        return {"object_id": self.object_id}


class _Manifest(SimpleNamespace):
    def to_data(self):
        return {
            "manifest_id": self.manifest_id,
            "total_rows": getattr(self, "total_rows", 0),
        }


def _snapshot(label: str) -> dict[str, object]:
    return {
        "kind": "synthetic_environment_snapshot",
        "setup_sha256": _id("setup"),
        "worktree_setup_sha256": _id("setup"),
        "apoly_explicit_sha256": _id("apoly"),
        "access_mode": "read_only",
        "status_sha256": _id(f"status:{label}"),
    }


class Plan24CoordinatorTests(unittest.TestCase):
    def test_static_manifest_freezes_every_declared_population(self) -> None:
        counts = dict(static_manifest().structural_counts)
        required = {
            "star_edges": 21,
            "cocycle_identities": 35,
            "pair_arm_comparison_cells": 84,
            "raw_service_objects": 33_010,
            "executable_service_adaptations": 65_882,
            "blocked_service_adaptations": 138,
            "surviving_cooutput_occurrences": 96,
            "noninverse_failures": 84,
            "inverse_failures": 28,
            "inverse_atomic_slots": 4,
            "coordinate_applicable_inverse_controls": 72,
            "algebraic_only_inverse_controls": 12,
        }
        self.assertEqual(
            {name: counts.get(name) for name in required}, required,
        )

    def test_measured_extract_is_pure_and_retains_all_scientific_ties(self):
        entrance_ids = (_id("entrance:z"), _id("entrance:a"))
        pair_ids = (_id("pair:z"), _id("pair:a"))
        outcome_ids = (_id("outcome:z"), _id("outcome:a"))
        residual_ids = (_id("residual:z"), _id("residual:a"))
        service_join_ids = (_id("join:z"), _id("join:a"))
        witness = {
            "column": 1, "entries": [[0, 1]],
            "factors": [[1], [1], [1]],
            "spatial_class": "synthetic", "profile": "synthetic",
            "flexible": False, "term_sha256": _id("extract-witness"),
        }
        entrances = [{
            "cut_id": entrance_id,
            "operation_id": _id(f"operation:{entrance_id}"),
            "required_terms": [witness], "produced_terms": [witness],
            "source_present": [], "missing_witness": witness,
            "a_plus_witness": witness, "visible_cooutput_terms": [],
            "provenance_ids": [entrance_id],
        } for entrance_id in entrance_ids]
        prefix_rows = [{
            "arm_id": entrance_id,
            "admissibility_id": _id(f"admissibility:{entrance_id}"),
            "status": "admissible", "reason": "ready",
        } for entrance_id in entrance_ids]
        pairs = [{
            "pair_id": pair_id,
            "consumer_operation_id": _id(f"consumer:{pair_id}"),
            "chart_operation_id": _id(f"chart:{pair_id}"),
            "raw_required_class_counts": [],
            "raw_produced_class_counts": [],
            "required_class_counts": [], "produced_class_counts": [],
            "canceled_class_counts": [],
            "literal_cancellation_matching_count": 1,
            "variants": [{"variant_id": _id(f"variant:{pair_id}")}],
        } for pair_id in pair_ids]
        outcomes = [{
            "outcome_id": outcome_id, "pair_id": pair_ids[index],
            "arm_id": entrance_ids[index], "mode": "atomic",
            "status": "conditional_suffix", "failing_stage": None,
            "failure_reason": None, "frontier_peak": 4,
            "cooutput_fates": [],
            "prefix_admissibility_status": "admissible",
            "prefix_admissibility_reason": "ready",
            "replay": {"literal_trace": outcome_id},
        } for index, outcome_id in enumerate(outcome_ids)]
        residual_rows = [{
            "residual_id": residual_id, "mode": "atomic",
            "failing_stage": "X_chart", "failure_reason": "blocked",
            "provider_readiness": "no_provider",
        } for residual_id in residual_ids]
        join_rows = [{
            "join_id": join_id, "seam": "before_atomic",
            "status": "conditional_suffix", "reason": "closed",
            "suffix_trace": join_id,
        } for join_id in service_join_ids]
        evidence = {
            "raw_handoff": {
                "raw_A_producer_count": 2, "entrance_count": 2,
                "cooutput_count_histogram": {"0": 2},
                "pair_count": 2, "abstract_mode_count": 6,
                "direct_arm_trial_count": 12,
                "mode_expanded_inverse_control_count": 6,
                "entrances": entrances,
                "prefix_admissibilities": prefix_rows,
                "prefix_admissibility_count": 2,
                "admissible_prefix_count": 2,
                "blocked_prefix_count": 0,
                "prefix_admissibility_digest": _id("prefix-ledger"),
                "expansion_equation": {
                    "operation_id": _id("expansion"),
                    "required_terms": [witness],
                    "produced_terms": [witness],
                    "provenance_ids": [_id("expansion")],
                },
                "consumer_equations": [{
                    "operation_id": _id("consumer-equation:1"),
                    "operand_kind": "R1_consumer",
                    "required_terms": [witness],
                    "produced_terms": [witness],
                    "distinguished_required_class_id": _id("r1-class"),
                    "provenance_ids": [_id("consumer-equation:1")],
                }, {
                    "operation_id": _id("consumer-equation:0"),
                    "operand_kind": "R1_consumer",
                    "required_terms": [witness],
                    "produced_terms": [witness],
                    "distinguished_required_class_id": _id("r1-class"),
                    "provenance_ids": [_id("consumer-equation:0")],
                }],
                "inverse_equation": {
                    "operation_id": _id("inverse-equation"),
                    "operand_kind": "R1_inverse",
                    "required_terms": [witness],
                    "produced_terms": [witness],
                    "distinguished_required_class_id": _id("r1-class"),
                    "provenance_ids": [_id("inverse-equation")],
                },
                "chart_equations": [{
                    "operation_id": _id("chart-equation"),
                    "operand_kind": "X_chart",
                    "required_terms": [witness],
                    "produced_terms": [witness],
                    "distinguished_required_class_id": _id("x-class"),
                    "provenance_ids": [_id("chart-equation")],
                }],
                "repair_operation_id": _id("repair"),
                "repair_required_terms": [witness],
                "repair_produced_terms": [witness],
                "handoff_id": _id("handoff"),
            },
            "inherited_contract_rows": {"counts": {"contract_count": 2}},
            "raw_direct_algebra": {
                "atomic_pair_count": 2,
                "literal_cancellation_matching_count": 2,
                "ordered_mode_count": 4, "atomic_mode_count": 2,
                "abstract_mode_count": 6,
                "sequential_direct_trial_count": 8,
                "atomic_direct_trial_count": 4,
                "direct_logical_trial_count": 12,
                "mode_expanded_inverse_control_count": 6,
            },
            "raw_service_quotient": {
                "raw_source_count": 2, "oriented_adaptation_count": 4,
                "coordinate_executable_adaptation_count": 4,
                "coordinate_blocked_adaptation_count": 0,
                "service_count": 2, "raw_shape_histogram": {},
                "reduced_shape_histogram": {},
                "quotient_id": _id("quotient"),
            },
            "inverse_controls": {"counts": {
                "descriptor_count": 84,
                "replay_count": 84,
                "coordinate_applicable_replay_count": 72,
                "algebraic_only_replay_count": 12,
            }},
            "diagnostics": {"counts": {"cell_count": 2}},
            "direct": {
                "counts": {"success_outcome_count": 2},
                "pairs": pairs, "outcomes": outcomes,
            },
            "residual": {
                "counts": {"scientific_frontier_count": 2},
                "rows": residual_rows,
                "scientific_frontier_ids": list(residual_ids),
                "strict_improvement_ids": list(residual_ids),
                "interface_maps": [{"map_id": _id("map:z")},
                                   {"map_id": _id("map:a")}],
            },
            "schedule": {
                "manifest": {"total_rows": 2},
                "counts": {"success_rows": 2}, "complete": True,
                "cursor": None,
                "candidate_sets": [
                    {"residual_id": row, "matches": []}
                    for row in residual_ids
                ],
                "causal_seams": [{
                    "mode": "atomic", "seam": "before_atomic",
                    "reachability": "reachable", "failure_reason": None,
                }],
                "result_runs": [{
                    "start": 1, "stop": 2,
                    "status": "source_prerequisite_absent",
                }, {
                    "start": 0, "stop": 1,
                    "status": "conditional_suffix",
                }],
                "join_results": join_rows, "digest": _id("schedule"),
            },
            "evidence_sha256": _id("evidence"),
        }
        producer = {
            "kind": "plan24_steering_report", "status": "complete",
            "static_manifest": {"manifest_id": _id("static")},
            "atomic_variant_manifest": {"manifest_id": _id("atomic")},
            "measurements": {
                "direct": {
                    "successes": [{"route_id": row}
                                  for row in outcome_ids],
                    "strict_improvement_ids": list(residual_ids),
                },
                "service": {
                    "successes": [{"result_id": row}
                                  for row in service_join_ids],
                },
            },
            "decision": {
                "decision": "C", "trigger_ids": list(residual_ids),
                "retained_route_ids": list(outcome_ids),
                "retained_residual_ids": list(residual_ids),
            },
            "independent_evidence": evidence,
            "environment_before": {"status": "before"},
            "environment_after": {"status": "after"},
            "environment_comparison": {"identical": True},
            "neighbor_repository_writes": False,
            "environment_install_or_upgrade_performed": False,
            "report_sha256": _id("producer-report"),
        }
        checked = {
            "producer_report_sha256": producer["report_sha256"],
            "independent": {"acceptance_sha256": _id("acceptance")},
            "check_sha256": _id("checked"),
        }
        with patch("u3_plan24.run_campaign") as campaign, \
                patch("u3_plan24.steering_report") as steering, \
                patch("u3_plan24.check_report") as check:
            extract = measured_report_extract(producer, checked)
        campaign.assert_not_called()
        steering.assert_not_called()
        check.assert_not_called()
        self.assertEqual(
            {row["cut_id"] for row in extract["equation_ledger"]["entrances"]},
            set(entrance_ids),
        )
        self.assertEqual(
            extract["equation_ledger"]["prefix_admissibilities"],
            prefix_rows,
        )
        self.assertEqual(
            {row["pair_id"]
             for row in extract["equation_ledger"]["atomic_pairs"]},
            set(pair_ids),
        )
        self.assertEqual(
            extract["equation_ledger"]["fixed_A_expansion"]["operation_id"],
            _id("expansion"),
        )
        self.assertEqual(
            [row["operation_id"] for row in extract[
                "equation_ledger"
            ]["consumers"]],
            [_id("consumer-equation:1"), _id("consumer-equation:0")],
        )
        self.assertEqual(
            [row["operation_id"] for row in extract[
                "equation_ledger"
            ]["charts"]],
            [_id("chart-equation")],
        )
        self.assertEqual(
            extract["equation_ledger"]["inverse_control"]["operation_id"],
            _id("inverse-equation"),
        )
        self.assertEqual(
            extract["populations"]["inverse_controls"],
            evidence["inverse_controls"]["counts"],
        )
        self.assertEqual(
            {row["outcome_id"] for row in extract[
                "equation_ledger"
            ]["successful_direct_traces"]},
            set(outcome_ids),
        )
        self.assertEqual(
            {row["join_id"] for row in extract[
                "equation_ledger"
            ]["successful_service_traces"]},
            set(service_join_ids),
        )
        self.assertEqual(
            [row["start"] for row in extract[
                "service_science"
            ]["result_runs"]],
            [1, 0],
        )
        self.assertEqual(
            extract["service_science"]["causal_seams"],
            evidence["schedule"]["causal_seams"],
        )
        self.assertEqual(
            {row["residual_id"]
             for row in extract["residual_science"]["scientific_frontier"]},
            set(residual_ids),
        )
        self.assertEqual(extract["decision"], producer["decision"])
        self.assertEqual(
            extract["identities"]["independent_acceptance_sha256"],
            checked["independent"]["acceptance_sha256"],
        )
        hostile = dict(checked)
        hostile["producer_report_sha256"] = _id("other-producer")
        with self.assertRaisesRegex(
            Plan24CoordinatorError, "another producer campaign",
        ):
            measured_report_extract(producer, hostile)

    def dependencies(
        self, *, cursor: bool = False, service_success: bool = False,
    ):
        calls = []
        snapshots = iter((_snapshot("before"), _snapshot("after")))
        interface = _DataObject(
            object_id=_id("interface"), cut_atlas_id=_id("cut"),
            contract_atlas_id=_id("contract"),
        )
        composition = _DataObject(object_id=_id("composition"))
        atomic = _Manifest(manifest_id=_id("atomic"))
        residual = SimpleNamespace(
            residual_id=_id("residual"), missing_terms=(object(),),
        )
        direct = _DataObject(
            object_id=_id("direct"), atlas_id=_id("direct-atlas"),
            residuals=(residual,) if cursor or service_success else (),
            operational_residual_ids=(residual.residual_id,)
            if cursor or service_success else (),
            operational_antichain=(),
        )
        ingress = SimpleNamespace(
            foundation_id=_id("ingress-foundation"), endpoint_index=object(),
        )
        success = DirectSuffixSuccess.create(
            route_id=_id("direct-success"), arm_id=_id("clean-arm"),
            arm_kind="clean", mode="R_then_X",
        )
        direct_measurement = DirectMeasurements.create(
            successes=() if cursor or service_success else (success,),
        )
        service_atlas = SimpleNamespace(
            operational_positive_residual_ids=(residual.residual_id,),
            contexts=(),
        )
        schedule_manifest = _Manifest(
            manifest_id=_id("schedule"), total_rows=1,
        )
        schedule = SimpleNamespace(
            manifest=schedule_manifest,
            descriptor_at=lambda _ordinal: {
                "residual_id": residual.residual_id,
            },
        )
        service_join = SimpleNamespace(
            schedule_ordinal=0, status="conditional_suffix",
            after_state_id=_id("service-closed-state"),
            join_id=_id("service-success-join"),
            service_id=_id("service-success-service"),
        )
        execution = SimpleNamespace(
            joins=(service_join,) if service_success else (),
            complete=service_success,
            cursor=(None if service_success else
                    SimpleNamespace(cursor_id=_id("cursor"))),
            result_id=_id("execution"),
        )

        def mark(name, value):
            def call(*_args, **_kwargs):
                calls.append(name)
                return value
            return call

        def evidence(**kwargs):
            calls.append("evidence")
            self.assertIs(
                kwargs["service_atlas"] is not None,
                cursor or service_success,
            )
            return {
                "schema": "synthetic_plan24_evidence",
                "evidence_sha256": _id("evidence"),
                "inverse_controls": {
                    "schema": (
                        "plan24_independent_inverse_control_evidence_v1"
                    ),
                    "counts": {
                        "replay_count": 84,
                        "coordinate_applicable_replay_count": 72,
                        "algebraic_only_replay_count": 12,
                    },
                    "digest": _id("inverse-controls"),
                },
            }

        deps = CampaignDependencies(
            snapshot_environment=lambda: next(snapshots),
            compare_environment=lambda before, after: {
                "identical": before["setup_sha256"] == after["setup_sha256"],
            },
            compile_interface=mark("interface", interface),
            compile_composition=mark("composition", composition),
            freeze_atomic_manifest=mark("atomic_manifest", atomic),
            compile_direct=mark("direct", direct),
            compile_diagnostics=mark(
                "diagnostics", _DataObject(object_id=_id("diagnostics")),
            ),
            compile_ingress=mark("ingress", ingress),
            adapt_direct=mark("adapt_direct", direct_measurement),
            compile_service_contexts=mark("service_context", service_atlas),
            compile_schedule=mark("schedule", schedule),
            bind_replay=mark("bind_replay", object()),
            execute_schedule=mark("execute", execution),
            compile_maps=lambda _direct: self.fail(
                "cursor/direct-success branch must not compile a frontier"
            ),
            compile_frontier=lambda *_args, **_kwargs: self.fail(
                "cursor/direct-success branch must not compile a frontier"
            ),
            build_evidence=evidence,
        )
        return deps, calls

    def test_direct_success_still_compiles_inventory_and_skips_service(self):
        deps, calls = self.dependencies(cursor=False)
        report = run_campaign(dependencies=deps)
        self.assertEqual(report["decision"]["decision"], "A")
        self.assertEqual(report["status"], "complete")
        self.assertIn("ingress", calls)
        self.assertNotIn("service_context", calls)
        self.assertEqual(calls[:7], [
            "interface", "composition", "atomic_manifest", "direct",
            "diagnostics", "ingress", "adapt_direct",
        ])
        self.assertTrue(report["environment_comparison"]["identical"])

    def test_cursor_suppresses_negative_frontier_and_is_decision_D(self):
        deps, calls = self.dependencies(cursor=True)
        report = run_campaign(dependencies=deps)
        self.assertEqual(report["decision"]["decision"], "D")
        self.assertEqual(report["status"], "cursored")
        residual = next(iter(report["provider_dispositions"].values()))
        self.assertEqual(residual["provider_readiness"], "pending_cursor")
        self.assertEqual(report["interface_map_ids"], [])
        self.assertIn("execute", calls)

    def test_service_success_preempts_maps_and_negative_frontier(self):
        deps, calls = self.dependencies(service_success=True)
        with patch(
            "u3_plan24_ingress.endpoint_candidates",
            return_value=((object(),), object()),
        ):
            report = run_campaign(dependencies=deps)
        self.assertEqual(report["decision"]["decision"], "C")
        self.assertEqual(report["interface_map_ids"], [])
        self.assertIsNone(report["artifacts"]["scientific_frontier"])
        self.assertNotIn("maps", calls)

    def test_successful_provider_is_retained_without_fake_failure(self):
        residual_id = _id("successful-provider-residual")
        residual = SimpleNamespace(
            residual_id=residual_id, missing_terms=(object(),),
        )
        direct = SimpleNamespace(
            residuals=(residual,),
            operational_residual_ids=(residual_id,),
            operational_antichain=(),
        )
        join = SimpleNamespace(
            schedule_ordinal=0, status="conditional_suffix",
            after_state_id=_id("closed-state"), join_id=_id("successful-join"),
        )
        schedule = SimpleNamespace(
            descriptor_at=lambda _ordinal: {"residual_id": residual_id},
        )
        execution = SimpleNamespace(joins=(join,), complete=True)
        foundation = SimpleNamespace(endpoint_index=object())
        with patch(
            "u3_plan24_ingress.endpoint_candidates",
            return_value=((object(),), object()),
        ):
            rows = provider_dispositions(
                direct, foundation, direct_success=False,
                schedule=schedule, execution=execution,
            )
        self.assertEqual(rows[residual_id]["provider_readiness"],
                         "source_ready")
        self.assertEqual(rows[residual_id]["provider_route_ids"],
                         (join.join_id,))
        self.assertEqual(rows[residual_id]["provider_first_failures"], ())


if __name__ == "__main__":
    unittest.main()
