#!/usr/bin/env python3
"""Producer-free and hostile-boundary tests for the Plan-20 coordinator."""

from __future__ import annotations

from copy import deepcopy
import json
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from u3_branch import stable_digest
from u3_plan20 import (
    APOLY_REPORT_COMMAND, MAX_CAUSAL_CLOSERS, MAX_RELATION_ATTEMPTS,
    MAX_RETAINED_STATES, MAX_SELECTED_FAMILY_USES, MAX_TRANSIENT_WEIGHT,
    Plan20CoordinatorError, _decision, _outer_status,
    _validate_component, _validate_effects, _validate_independent,
    _validate_search, check_report, main,
    manifest_report, status_report, steering_report,
)


def _id(label: str) -> str:
    return stable_digest({"synthetic_plan20_coordinator": label})


def _ids(label: str, count: int) -> list[str]:
    return [_id(f"{label}:{index}") for index in range(count)]


def _component_data() -> dict[str, object]:
    return {
        "schema": "plan20_component_campaign_v1",
        "fixture_sha256": (
            "ab1278535431c6de4c79277cb131ce417db8386d276f2672521c43458c59a79d"
        ),
        "local_replay": {
            "schema": "plan20_local_component_replay_v1",
            "entrance_count": 32,
            "retained_state_count": 352,
            "indexed_attempt_count": 2_992,
            "accepted_edge_count": 656,
        },
        "global_replay": {
            "schema": "plan20_global_component_replay_v1",
            "state_count": 864, "edge_count": 576,
            "endpoint_count": 288,
        },
        "tied_endpoint_count": 288,
        "tied_endpoint_sha256": _id("tied-endpoints"),
        "local_reverse_dags": [],
        "hroot_dag_closures": [],
        "global_reverse_dag_count": 288,
        "global_reverse_dag_sha256": _id("global-dags"),
        "global_component_closures": [
            {"closure_sha256": _id(f"closure:{index}")}
            for index in range(48)
        ],
        "tied_components": [
            {"component_id": _id(f"component:{index}")}
            for index in range(48)
        ],
        "source_component_memberships": [
            {"source_future_id": _id(f"global-state:{index}"),
             "component_ids": [_id(f"component:{index % 48}")]}
            for index in range(864)
        ],
        "h_root_order": 6,
        "orbit_count": 48,
        "component_count": 48,
        "campaign_sha256": _id("component-campaign"),
    }


def _effects_data() -> dict[str, object]:
    return {
        "schema": "plan20_exact_effect_atlas_v1",
        "atlas_sha256": _id("effect-atlas"),
        "tied_state_ids": _ids("tied", 288),
        "ancestry_state_ids": _ids("ancestry", 576),
        "component_ids": _ids("component", 48),
        "source_component_membership_sha256": _id("memberships"),
        "tier1_composite_census_complete": True,
        "eligibility_rule": "exact_nonempty_old_V_repair",
        "companion_annotations_promoted": 0,
        "reverse_terminal_macros_added": 0,
        "cell_effect_traces": [],
        "candidate_families": [],
        "best_endpoint_regression": {
            "source": _id("best"),
            "full_results_identical_V": 12,
        },
    }


def _search_data() -> dict[str, object]:
    return {
        "schema": "plan20_selected_family_microclosure_v1",
        "status": "complete_no_eligible_family",
        "selected_component_id": None,
        "selected_family_id": None,
        "family_certificate": None,
        "critical_pairs": [],
        "retained_rows": [],
        "attempt_count": 0,
        "disposition_histogram": [],
        "tradeoff_frontier": None,
        "support_feasible_hooks": [],
        "smallest_missing_interface": {
            "disposition_kind": "registered_direction_source_gap",
            "source_future_id": _id("missing-source"),
            "operation_id": _id("missing-direction"),
            "transport_id": _id("missing-transport"),
            "producer_id": None,
            "missing_term_ids": [_id("missing-term")],
            "missing_terms": [[9, [[9, 1]]]],
            "support_shadow_cells": [],
            "reason": "no_frozen_producer_supplies_missing_sources",
            "source_disposition_id": _id("coverage-summary"),
            "coverage_summary_id": _id("coverage-summary"),
            "interface_id": _id("missing-interface"),
        },
        "cursor": None,
        "selected_family_uses_allowed": 1,
        "causally_linked_closers_allowed": 2,
        "pareto_pruning": False,
        "open_target_label": "M3+B_C",
        "input_binding_sha256": _id("microclosure-input"),
        "campaign_sha256": _id("microclosure-campaign"),
    }


def _independent_data() -> dict[str, object]:
    payload: dict[str, object] = {
        "kind": "plan20_apoly_independent_report",
        "status": "passed",
        "environment": "apoly_read_only",
        "neighbor_repository_writes": False,
        "environment_install_or_upgrade_performed": False,
        "environment_baseline": {
            "setup_binding_source": (
                "git_object:eb2d93be4b5a2fbcdcb3268913307048b7aba5e5:"
                "SETUP.md"
            ),
            "setup_sha256": (
                "477ec49d8a6576f75c4df70f4a80d4d5c2bf3f3993cc575c13d390d6d07eb956"
            ),
            "worktree_setup_sha256": _id("worktree-setup"),
            "worktree_setup_matches_binding": False,
            "status_rows": [" M SETUP.md"],
            "status_sha256": _id("status"),
            "tracked_diff_sha256": _id("tracked-diff"),
            "staged_diff_sha256": _id("staged-diff"),
            "untracked_list_sha256": _id("untracked"),
            "apoly_explicit_sha256": _id("apoly-packages"),
            "access_mode": "read_only",
        },
        "environment_comparison": {
            "setup_binding_unchanged": True,
            "apoly_environment_unchanged": True,
            "plan20_access_mode": "read_only",
        },
        "component": {"status": "passed"},
        "foundation": {"status": "passed"},
        "effects": {"status": "passed"},
        "search": {"status": "passed"},
    }
    payload["report_sha256"] = stable_digest(payload)
    return payload


class _FakeComponentCampaign:
    def __init__(self) -> None:
        self.tied_endpoints = tuple(
            SimpleNamespace(state=SimpleNamespace(future_id=_id(f"state:{i}")))
            for i in range(288)
        )
        ancestors = tuple(
            SimpleNamespace(future_id=_id(f"ancestor:{index}"))
            for index in range(576)
        )
        self.global_replay = SimpleNamespace(
            retained_states=tuple(row.state for row in self.tied_endpoints)
            + ancestors,
        )
        self.tied_components = tuple(
            SimpleNamespace(component_id=_id(f"component:{index}"))
            for index in range(48)
        )
        component_ids = tuple(row.component_id for row in self.tied_components)
        self.source_component_memberships = tuple(
            (row.future_id, (component_ids[index % 48],))
            for index, row in enumerate(self.global_replay.retained_states)
        )

    def to_data(self, *, include_endpoints: bool) -> dict[str, object]:
        if include_endpoints:
            raise AssertionError("coordinator requested bulky endpoints")
        return deepcopy(_component_data())


class _FakeEffectAtlas:
    def __init__(self) -> None:
        summary = {
            "schema": "plan20_tier1_static_coverage_summary_v1",
            "source": _id("missing-source"),
            "scope": "tied",
            "transport": _id("missing-transport"),
            "transport_direction": _id("missing-direction"),
            "missing_transport_sources": [[9, [[9, 1]]]],
            "missing_transport_V_hits": [],
            "producer_shelf_count": 39,
            "covering_producer_ids": [],
            "coverage_payload_sha256": _id("coverage-payload"),
            "summary_id": _id("coverage-summary"),
        }
        self.tier1_coverage_summaries = (
            SimpleNamespace(
                summary_id=_id("coverage-summary"),
                to_data=lambda: deepcopy(summary),
            ),
        )

    def to_data(self, *, include_dispositions: bool,
                include_effects: bool) -> dict[str, object]:
        if include_dispositions or include_effects:
            raise AssertionError("coordinator requested bulky effect rows")
        return deepcopy(_effects_data())


class _FakeMicroclosure:
    def __init__(self) -> None:
        self.smallest_missing_interface = SimpleNamespace(
            coverage_summary_id=_id("coverage-summary"),
        )

    def to_data(self, *, include_states: bool) -> dict[str, object]:
        if include_states:
            raise AssertionError("coordinator requested bulky retained states")
        return deepcopy(_search_data())


def _mocked_steering_report() -> tuple[dict[str, object], object, object, object]:
    """Run the real coordinator around compact fake producer objects."""

    component = _FakeComponentCampaign()
    effects = _FakeEffectAtlas()
    microclosure = _FakeMicroclosure()
    independent = _independent_data()
    environment_before = {
        "kind": "plan20_read_only_environment_snapshot",
        "setup_binding_source": (
            "git_object:eb2d93be4b5a2fbcdcb3268913307048b7aba5e5:SETUP.md"
        ),
        "setup_sha256": (
            "477ec49d8a6576f75c4df70f4a80d4d5c2bf3f3993cc575c13d390d6d07eb956"
        ),
        "worktree_setup_sha256": _id("worktree-setup"),
        "worktree_setup_matches_binding": False,
        "apoly_explicit_sha256": _id("apoly-packages"),
        "neighbor_writes_performed": False,
        "environment_install_or_upgrade_performed": False,
        "access_mode": "read_only",
    }

    def reporter(**kwargs: object) -> dict[str, object]:
        if kwargs != {
            "component_campaign": component,
            "effect_atlas": effects,
            "microclosure": microclosure,
            "environment_before": environment_before,
        }:
            raise AssertionError("independent reporter got the wrong objects")
        return deepcopy(independent)

    steering_report.cache_clear()
    with patch("u3_plan20._apoly_reporter", return_value=reporter), patch(
        "plan20_environment.environment_snapshot",
        return_value=environment_before,
    ), patch(
        "u3_plan20_component.compile_component_campaign",
        return_value=component,
    ) as component_producer, patch(
        "u3_plan20_ports.compile_effect_atlas", return_value=effects,
    ) as effect_producer, patch(
        "u3_plan20_search.compile_microclosure", return_value=microclosure,
    ) as search_producer:
        report = steering_report()
    steering_report.cache_clear()
    return report, component_producer, effect_producer, search_producer


def _decision_base() -> dict[str, object]:
    return {
        "status": "complete_no_eligible_family",
        "selected_family_id": None,
        "cursor": None,
        "support_feasible_hooks": [],
        "tradeoff_frontier": None,
    }


class Plan20CoordinatorTests(unittest.TestCase):
    def tearDown(self) -> None:
        steering_report.cache_clear()

    def test_manifest_and_status_are_producer_free_and_digest_bound(self) -> None:
        with patch("u3_plan20._apoly_reporter") as reporter:
            manifest = manifest_report()
            status = status_report()
        reporter.assert_not_called()
        self.assertFalse(manifest["producer_started"])
        self.assertFalse(status["producer_started"])
        self.assertEqual(
            manifest["manifest_sha256"],
            stable_digest({key: value for key, value in manifest.items()
                           if key != "manifest_sha256"}),
        )
        self.assertEqual(status["manifest_sha256"],
                         manifest["manifest_sha256"])
        self.assertEqual(manifest["expected"]["tied_endpoint_count"], 288)
        self.assertEqual(manifest["expected"]["directed_relation_count"], 516)
        self.assertEqual(manifest["caps"], {
            "transient_weight": MAX_TRANSIENT_WEIGHT,
            "relation_attempts": MAX_RELATION_ATTEMPTS,
            "retained_states": MAX_RETAINED_STATES,
            "selected_family_uses": MAX_SELECTED_FAMILY_USES,
            "causally_linked_closers": MAX_CAUSAL_CLOSERS,
        })
        self.assertFalse(manifest["authority"][
            "raw_open_transport_is_coordinate_equality"
        ])
        self.assertFalse(manifest["authority"][
            "companion_annotation_is_producer"
        ])
        self.assertEqual(manifest["authority"]["neighbor_access"],
                         "read_only")

    def test_report_fails_at_environment_gate_before_producer_import(self) -> None:
        imported = []
        real_import = __import__

        def tracking_import(name: str, *args: object, **kwargs: object) -> object:
            if name in {
                "u3_plan20_component", "u3_plan20_ports",
                "u3_plan20_search", "plan20_apoly_check",
            }:
                imported.append(name)
            return real_import(name, *args, **kwargs)

        steering_report.cache_clear()
        with patch("u3_plan20._inside_apoly", return_value=False), patch(
            "builtins.__import__", side_effect=tracking_import,
        ):
            with self.assertRaisesRegex(
                Plan20CoordinatorError, "requires.*apoly",
            ):
                steering_report()
        self.assertEqual(imported, [])

    def test_check_fails_at_environment_gate_before_clearing_producer(self) -> None:
        with patch(
            "u3_plan20._apoly_reporter",
            side_effect=Plan20CoordinatorError("wrong environment sentinel"),
        ), patch("u3_plan20.steering_report") as producer:
            with self.assertRaisesRegex(Plan20CoordinatorError,
                                        "wrong environment sentinel"):
                check_report({})
        producer.cache_clear.assert_not_called()
        producer.assert_not_called()

    def test_all_A_through_H_decision_branches_and_priority(self) -> None:
        cases = {
            "A": ({
                **_decision_base(),
                "support_feasible_hooks": [{
                    "target_kind": "M3", "weight": 23,
                    "route": "coefficient_brent_finalizer",
                }],
                "cursor": {"next_index": 0},
            }, "plan21_validate_and_classify_exact_rank_le_23_hit"),
            "B": ({
                **_decision_base(), "cursor": {"next_index": 0},
                "support_feasible_hooks": [{
                    "target_kind": "M3_plus_BC", "weight": 25,
                    "route": "open_support_feasible_only",
                }],
            }, "plan21_resume_exact_selected_family_microclosure"),
            "C": ({
                **_decision_base(),
                "support_feasible_hooks": [{
                    "target_kind": "M3_plus_BC", "weight": 25,
                    "route": "bounded_nonlinear_handoff",
                }, {
                    "target_kind": "M3", "weight": 24,
                    "route": "coefficient_brent_finalizer",
                }],
            }, "plan21_smallest_measured_support_feasible_fiber"),
            "D": ({
                **_decision_base(),
                "support_feasible_hooks": [{
                    "target_kind": "M3", "weight": 25,
                    "route": "coefficient_brent_finalizer",
                }],
            }, "plan21_smallest_deficit_edge_from_rank_24_or_25_point"),
            "E": ({
                **_decision_base(), "status": "complete_selected_family",
                "selected_family_id": _id("family:E"),
                "tradeoff_frontier": {
                    "minimum_weight_by_V": [[18, 25], [17, 25]],
                },
            }, "plan21_develop_measured_repair_economy_gadget"),
            "F": ({
                **_decision_base(), "status": "complete_selected_family",
                "selected_family_id": _id("family:F"),
                "tradeoff_frontier": {
                    "minimum_weight_by_V": [[18, 25], [17, 26]],
                },
            }, "plan21_find_economy_edge_paying_measured_repair_price"),
            "G": ({
                **_decision_base(), "status": "complete_selected_family",
                "selected_family_id": _id("family:G"),
                "tradeoff_frontier": {
                    "minimum_weight_by_V": [[18, 25], [19, 24]],
                },
            }, "plan21_close_named_failed_repair_critical_pair"),
            "H": (_decision_base(),
                  "plan21_construct_named_smallest_missing_interface"),
        }
        for branch, (search, expected) in cases.items():
            with self.subTest(branch=branch):
                self.assertEqual(_decision(search), expected)

    def test_decision_rejects_unestablished_no_family_and_bad_frontier(self) -> None:
        with self.assertRaisesRegex(Plan20CoordinatorError,
                                    "complete census"):
            _decision({**_decision_base(), "status": "unknown_frontier"})
        with self.assertRaisesRegex(Plan20CoordinatorError,
                                    "frontier row"):
            _decision({
                **_decision_base(), "status": "complete_selected_family",
                "selected_family_id": _id("family"),
                "tradeoff_frontier": {"minimum_weight_by_V": [[17]]},
            })

    def test_outer_status_distinguishes_completion_and_cursor(self) -> None:
        self.assertEqual(_outer_status(_decision_base()),
                         "complete_no_eligible_family")
        self.assertEqual(_outer_status({
            **_decision_base(), "status": "unknown_frontier",
            "cursor": {"next_index": 0},
        }), "unknown_frontier")
        with self.assertRaisesRegex(Plan20CoordinatorError,
                                    "did not complete"):
            _outer_status({**_decision_base(), "status": "unfinished"})

    def test_real_steering_composes_compact_campaigns_and_reporter(self) -> None:
        report, component_call, effects_call, search_call = (
            _mocked_steering_report()
        )
        self.assertEqual(report["status"], "complete_no_eligible_family")
        self.assertEqual(
            report["decision"],
            "plan21_construct_named_smallest_missing_interface",
        )
        self.assertEqual(report["decision_count"], 1)
        self.assertTrue(report["producer_started"])
        self.assertEqual(
            report["report_sha256"],
            stable_digest({key: value for key, value in report.items()
                           if key != "report_sha256"}),
        )
        component_call.assert_called_once_with()
        effects_call.assert_called_once()
        effect_args, effect_kwargs = effects_call.call_args
        self.assertEqual(len(effect_args[0]), 288)
        self.assertEqual(len(effect_kwargs["ancestry_states"]), 864)
        self.assertEqual(len(effect_kwargs["components"]), 48)
        self.assertEqual(
            len(effect_kwargs["source_component_memberships"]), 864,
        )
        search_call.assert_called_once()
        self.assertEqual(search_call.call_args.kwargs, {
            "maximum_attempts": MAX_RELATION_ATTEMPTS,
            "maximum_states": MAX_RETAINED_STATES,
            "maximum_weight": MAX_TRANSIENT_WEIGHT,
        })
        self.assertFalse(report["raw_open_transport_promoted"])
        self.assertFalse(report["companion_annotation_promoted"])
        self.assertFalse(report["open_target_promoted_to_M3"])
        self.assertEqual(
            report["scientific_witnesses"][
                "selected_missing_interface_coverage_summary"
            ]["summary_id"],
            _id("coverage-summary"),
        )

    def test_strict_check_accepts_fresh_compact_report(self) -> None:
        report, *_ = _mocked_steering_report()
        regenerated = deepcopy(report)
        with patch("u3_plan20._apoly_reporter", return_value=lambda **_: {}), \
                patch("u3_plan20.steering_report",
                      return_value=regenerated) as replay:
            checked = check_report(report)
        replay.cache_clear.assert_called_once_with()
        self.assertEqual(checked, report)

    def test_strict_check_rejects_supplied_report_mutation_even_if_rehashed(self) -> None:
        report, *_ = _mocked_steering_report()
        regenerated = deepcopy(report)
        report["decision"] = "plan21_close_named_failed_repair_critical_pair"
        report["report_sha256"] = stable_digest({
            key: value for key, value in report.items()
            if key != "report_sha256"
        })
        with patch("u3_plan20._apoly_reporter", return_value=lambda **_: {}), \
                patch("u3_plan20.steering_report", return_value=regenerated):
            with self.assertRaisesRegex(Plan20CoordinatorError,
                                        "differs from live replay"):
                check_report(report)

    def test_check_rejects_broken_witness_digest_after_fresh_equality(self) -> None:
        report, *_ = _mocked_steering_report()
        report["scientific_witnesses"]["critical_pairs"] = [{"forged": True}]
        report["report_sha256"] = stable_digest({
            key: value for key, value in report.items()
            if key != "report_sha256"
        })
        with patch("u3_plan20._apoly_reporter", return_value=lambda **_: {}), \
                patch("u3_plan20.steering_report", return_value=report):
            with self.assertRaisesRegex(Plan20CoordinatorError,
                                        "witness digest"):
                check_report(report)

    def test_check_rejects_rebound_outer_authority_mutation(self) -> None:
        report, *_ = _mocked_steering_report()
        report["raw_open_transport_promoted"] = True
        report["report_sha256"] = stable_digest({
            key: value for key, value in report.items()
            if key != "report_sha256"
        })
        with patch("u3_plan20._apoly_reporter", return_value=lambda **_: {}), \
                patch("u3_plan20.steering_report", return_value=report):
            with self.assertRaisesRegex(Plan20CoordinatorError,
                                        "scientific authority"):
                check_report(report)

    def test_search_authority_and_digest_fields_are_hostile(self) -> None:
        search = _search_data()
        _validate_search(search)
        for name, value in (
            ("pareto_pruning", True),
            ("open_target_label", "M3"),
            ("selected_family_uses_allowed", 2),
            ("causally_linked_closers_allowed", 3),
            ("attempt_count", MAX_RELATION_ATTEMPTS + 1),
            ("campaign_sha256", "not-a-digest"),
            ("input_binding_sha256", "f" * 63),
        ):
            mutated = deepcopy(search)
            mutated[name] = value
            with self.subTest(name=name):
                with self.assertRaises(Plan20CoordinatorError):
                    _validate_search(mutated)

    def test_component_and_effect_population_authority_is_hostile(self) -> None:
        component = _component_data()
        effects = _effects_data()
        _validate_component(component)
        _validate_effects(effects)
        component_mutations = (
            ("fixture_sha256", "f" * 64),
            ("tied_endpoint_count", 287),
            ("h_root_order", 5),
            ("campaign_sha256", "f" * 63),
        )
        for name, value in component_mutations:
            with self.subTest(component=name):
                mutated = deepcopy(component)
                mutated[name] = value
                with self.assertRaises(Plan20CoordinatorError):
                    _validate_component(mutated)
        effect_mutations = (
            ("tier1_composite_census_complete", False),
            ("eligibility_rule", "support_shadow"),
            ("companion_annotations_promoted", 1),
            ("reverse_terminal_macros_added", 1),
            ("tied_state_ids", _ids("short", 287)),
            ("atlas_sha256", "not-a-digest"),
        )
        for name, value in effect_mutations:
            with self.subTest(effects=name):
                mutated = deepcopy(effects)
                mutated[name] = value
                with self.assertRaises(Plan20CoordinatorError):
                    _validate_effects(mutated)
        mutated = deepcopy(effects)
        mutated["best_endpoint_regression"]["full_results_identical_V"] = 11
        with self.assertRaisesRegex(Plan20CoordinatorError,
                                    "regression changed"):
            _validate_effects(mutated)

    def test_independent_digest_and_read_only_authority_are_hostile(self) -> None:
        report = _independent_data()
        _validate_independent(report)
        mutated = deepcopy(report)
        mutated["search"]["status"] = "failed"
        with self.assertRaisesRegex(Plan20CoordinatorError, "digest"):
            _validate_independent(mutated)
        mutated = deepcopy(report)
        mutated["neighbor_repository_writes"] = True
        mutated["report_sha256"] = stable_digest({
            key: value for key, value in mutated.items()
            if key != "report_sha256"
        })
        with self.assertRaisesRegex(Plan20CoordinatorError, "read-only"):
            _validate_independent(mutated)

    def test_cli_manifest_and_default_status_are_json_and_producer_free(self) -> None:
        for argv, expected_kind in ((["manifest", "--indent", "0"],
                                     "plan20_manifest"),
                                    ([], "plan20_status")):
            with self.subTest(argv=argv), patch("builtins.print") as output:
                self.assertEqual(main(argv), 0)
                output.assert_called_once()
                rendered = output.call_args.args[0]
                parsed = json.loads(rendered)
                self.assertEqual(parsed["kind"], expected_kind)
                self.assertFalse(parsed["producer_started"])

    def test_cli_output_bound_is_enforced_without_running_report(self) -> None:
        with patch("u3_plan20.MAX_SERIALIZED_OUTPUT_BYTES", 1), patch(
            "builtins.print",
        ) as output:
            with self.assertRaisesRegex(Plan20CoordinatorError,
                                        "serialized.*bound"):
                main(["manifest", "--indent", "0"])
        output.assert_not_called()

    def test_wrong_environment_message_names_the_exact_safe_command(self) -> None:
        with patch("u3_plan20._inside_apoly", return_value=False):
            with self.assertRaisesRegex(
                Plan20CoordinatorError,
                APOLY_REPORT_COMMAND.replace("-", r"\-"),
            ):
                steering_report()


if __name__ == "__main__":
    unittest.main()
