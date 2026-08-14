#!/usr/bin/env python3
"""Coordinator for Plan 20's defect-facing economy experiment.

``manifest`` and ``status`` are deliberately producer-free.  ``report`` and
``check`` run only in the documented, read-only ``apoly`` environment and
compose the exact component, effect-atlas, and bounded-microclosure layers.
"""

from __future__ import annotations

import argparse
from functools import lru_cache
import json
import os
from pathlib import Path
from typing import Callable, Mapping

from u3_branch import stable_digest


PLAN20_SCHEMA_VERSION = 1
MAX_RELATION_ATTEMPTS = 250_000
MAX_RETAINED_STATES = 50_000
MAX_TRANSIENT_WEIGHT = 32
MAX_SELECTED_FAMILY_USES = 1
MAX_CAUSAL_CLOSERS = 2
MAX_SERIALIZED_OUTPUT_BYTES = 1 << 30

APOLY_COMMAND = (
    "/home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly "
    "python -B -m unittest -v test_plan20_apoly.py"
)
APOLY_REPORT_COMMAND = (
    "/home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly "
    "python -B u3_plan20.py report"
)


class Plan20CoordinatorError(ValueError):
    """A frozen input, exact layer, or steering boundary changed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan20CoordinatorError(message)


def _mapping(value: object, label: str) -> Mapping[str, object]:
    _require(isinstance(value, Mapping), f"{label} is not a mapping")
    return value


def _integer(value: object, label: str) -> int:
    _require(type(value) is int and value >= 0,
             f"{label} is not a nonnegative integer")
    return value


def _digest(value: object, label: str) -> str:
    _require(
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value),
        f"{label} is not a SHA-256 digest",
    )
    return value


def _bound_digest(value: Mapping[str, object], key: str, label: str) -> None:
    supplied = _digest(value.get(key), f"{label} digest")
    payload = {name: item for name, item in value.items() if name != key}
    _require(supplied == stable_digest(payload),
             f"{label} digest does not bind its payload")


def manifest_report() -> dict[str, object]:
    """Return the frozen finite contract without importing a producer."""

    payload: dict[str, object] = {
        "kind": "plan20_manifest",
        "schema_version": PLAN20_SCHEMA_VERSION,
        "status": "frozen_finite_contract",
        "active_family": "defect_facing_critical_pairs_at_weight_25",
        "expected": {
            "component_fixture_sha256": (
                "ab1278535431c6de4c79277cb131ce417db8386d276f2672521c43458c59a79d"
            ),
            "setup_sha256": (
                "477ec49d8a6576f75c4df70f4a80d4d5c2bf3f3993cc575c13d390d6d07eb956"
            ),
            "tied_endpoint_count": 288,
            "tied_weight": 25,
            "tied_V_count": 18,
            "tied_U0_count": 18,
            "tied_U1_count": 0,
            "targeted_parent_count": 288,
            "targeted_edge_count": 2_016,
            "targeted_new_edge_count": 576,
            "targeted_duplicate_edge_count": 1_440,
            "global_ancestry_state_count": 864,
            "global_distinct_edge_count": 576,
            "local_entrance_count": 32,
            "local_state_count": 352,
            "local_indexed_attempt_count": 2_992,
            "local_accepted_edge_count": 656,
            "local_duplicate_future_count": 336,
            "local_tied_endpoint_count": 4,
            "root_stabilizer_order": 6,
            "directed_relation_count": 516,
            "active_forward_macro_count": 99,
            "terminal_shelf_count": 138,
            "inactive_forward_macro_count": 39,
            "open_transport_count": 96,
            "registered_transport_direction_count": 192,
            "transport_direction_histogram": {0: 60, 4: 12, 6: 24},
            "equations_per_exact_replay": 729,
            "inactive_macro_order_sha256": (
                "891f16e25b3fa2610aaee2148afdc30a9988316e1e8cd1df66379139e716dfee"
            ),
            "inactive_macro_payload_sha256": (
                "8e8fc7115a3b189da3282530021b9f7755356cf54b72d42598af94e6059f40ae"
            ),
        },
        "caps": {
            "transient_weight": MAX_TRANSIENT_WEIGHT,
            "relation_attempts": MAX_RELATION_ATTEMPTS,
            "retained_states": MAX_RETAINED_STATES,
            "selected_family_uses": MAX_SELECTED_FAMILY_USES,
            "causally_linked_closers": MAX_CAUSAL_CLOSERS,
        },
        "authority": {
            "raw_open_transport_is_coordinate_equality": False,
            "companion_annotation_is_producer": False,
            "reverse_macro_invented": False,
            "open_M3_plus_BC_is_M3": False,
            "global_completeness_claimed": False,
            "neighbor_access": "read_only",
            "install_fetch_or_upgrade_allowed": False,
        },
        "commands": {
            "independent_tests": APOLY_COMMAND,
            "measured_report": APOLY_REPORT_COMMAND,
        },
        "producer_started": False,
    }
    payload["manifest_sha256"] = stable_digest(payload)
    return payload


def status_report() -> dict[str, object]:
    """Return cheap readiness without importing component/search producers."""

    manifest = manifest_report()
    return {
        "kind": "plan20_status",
        "status": "ready_frozen_contract",
        "manifest_sha256": manifest["manifest_sha256"],
        "producer_started": False,
    }


def _inside_apoly() -> bool:
    name = os.environ.get("CONDA_DEFAULT_ENV")
    prefix = Path(os.environ.get("CONDA_PREFIX", ""))
    return name == "apoly" or (prefix.name == "apoly" and prefix.exists())


def _apoly_reporter() -> Callable[..., dict[str, object]]:
    """Fail before importing a producer outside Environment A."""

    _require(
        _inside_apoly(),
        "Plan-20 report/check requires the documented read-only apoly "
        f"runtime; run: {APOLY_REPORT_COMMAND}",
    )
    import plan20_apoly_check as checker

    return checker.apoly_report


def _decision(search: Mapping[str, object]) -> str:
    """Choose exactly one Plan-21 scope in plan-20.md priority order."""

    hooks_raw = search.get("support_feasible_hooks", ())
    _require(type(hooks_raw) is list, "support-feasible hooks are malformed")
    hooks = tuple(_mapping(row, "support-feasible hook") for row in hooks_raw)

    exact_targets = tuple(
        row for row in hooks
        if row.get("target_kind") == "M3"
        and row.get("route") == "coefficient_brent_finalizer"
    )
    if any(_integer(row.get("weight"), "target weight") <= 23
           for row in exact_targets):
        return "plan21_validate_and_classify_exact_rank_le_23_hit"

    if search.get("cursor") is not None:
        return "plan21_resume_exact_selected_family_microclosure"

    residual = tuple(
        row for row in hooks
        if row.get("route") in {
            "open_support_feasible_only", "absorption_candidate",
            "bounded_nonlinear_handoff",
        }
    )
    if residual:
        return "plan21_smallest_measured_support_feasible_fiber"

    if any(24 <= _integer(row.get("weight"), "target weight") <= 25
           for row in exact_targets):
        return "plan21_smallest_deficit_edge_from_rank_24_or_25_point"

    selected = search.get("selected_family_id")
    if selected is None:
        _require(search.get("status") == "complete_no_eligible_family",
                 "missing family was not established by a complete census")
        return "plan21_construct_named_smallest_missing_interface"

    frontier = _mapping(search.get("tradeoff_frontier"), "tradeoff frontier")
    rows_raw = frontier.get("minimum_weight_by_V", ())
    _require(type(rows_raw) is list, "minimum-weight frontier is malformed")
    improved = []
    for row in rows_raw:
        _require(type(row) is list and len(row) == 2,
                 "minimum-weight frontier row is malformed")
        v_count = _integer(row[0], "frontier V count")
        weight = _integer(row[1], "frontier weight")
        if v_count < 18:
            improved.append((v_count, weight))
    if improved and min(weight for _, weight in improved) <= 25:
        return "plan21_develop_measured_repair_economy_gadget"
    if improved:
        return "plan21_find_economy_edge_paying_measured_repair_price"
    return "plan21_close_named_failed_repair_critical_pair"


def _outer_status(search: Mapping[str, object]) -> str:
    if search.get("cursor") is not None:
        return "unknown_frontier"
    status = search.get("status")
    _require(status in {
        "complete_no_eligible_family", "complete_selected_family",
    }, "cursor-free microclosure did not complete")
    return str(status)


def _validate_component(component: Mapping[str, object]) -> None:
    expected = _mapping(manifest_report()["expected"], "manifest expected")
    local = _mapping(component.get("local_replay"), "local replay")
    global_replay = _mapping(component.get("global_replay"), "global replay")
    _require(
        component.get("fixture_sha256") == expected["component_fixture_sha256"]
        and component.get("tied_endpoint_count") == 288
        and component.get("h_root_order") == 6
        and component.get("orbit_count") is not None
        and component.get("component_count") is not None
        and local.get("entrance_count") == 32
        and local.get("retained_state_count") == 352
        and local.get("indexed_attempt_count") == 2_992
        and local.get("accepted_edge_count") == 656,
        "component campaign populations or immutable fixture changed",
    )
    _require(
        global_replay.get("state_count")
        == expected["global_ancestry_state_count"]
        and global_replay.get("edge_count")
        == expected["global_distinct_edge_count"]
        and global_replay.get("endpoint_count") == 288
        and component.get("global_reverse_dag_count") == 288
        and len(component.get("tied_components", ()))
        == component.get("component_count")
        and len(component.get("global_component_closures", ()))
        == component.get("component_count")
        and len(component.get("source_component_memberships", ()))
        == expected["global_ancestry_state_count"],
        "global literal edge/component ledger is incomplete",
    )
    _digest(component.get("campaign_sha256"), "component campaign")


def _validate_effects(effects: Mapping[str, object]) -> None:
    expected = _mapping(manifest_report()["expected"], "manifest expected")
    _digest(effects.get("atlas_sha256"), "effect atlas")
    _require(
        effects.get("tier1_composite_census_complete") is True
        and effects.get("eligibility_rule") == "exact_nonempty_old_V_repair"
        and effects.get("companion_annotations_promoted") == 0
        and effects.get("reverse_terminal_macros_added") == 0
        and effects.get("tied_state_ids") is not None
        and len(effects.get("tied_state_ids", ()))
        == expected["tied_endpoint_count"]
        and len(effects.get("ancestry_state_ids", ()))
        == (expected["global_ancestry_state_count"]
            - expected["tied_endpoint_count"])
        and effects.get("component_ids")
        and effects.get("source_component_membership_sha256") is not None,
        "effect census is incomplete or promoted a non-operation",
    )
    regression = _mapping(effects.get("best_endpoint_regression"),
                          "best-endpoint regression")
    _require(regression.get("full_results_identical_V") == 12,
             "recorded best endpoint port regression changed")


def _validate_search(search: Mapping[str, object]) -> None:
    _digest(search.get("campaign_sha256"), "microclosure campaign")
    _digest(search.get("input_binding_sha256"), "microclosure input binding")
    _require(
        search.get("selected_family_uses_allowed") == 1
        and search.get("causally_linked_closers_allowed") == 2
        and search.get("pareto_pruning") is False
        and search.get("open_target_label") == "M3+B_C"
        and _integer(search.get("attempt_count"), "microclosure attempts")
        <= MAX_RELATION_ATTEMPTS,
        "microclosure exceeded its grammar or scientific authority",
    )
    if search.get("status") == "complete_no_eligible_family":
        interface = _mapping(search.get("smallest_missing_interface"),
                             "smallest missing interface")
        if interface.get("disposition_kind") \
                == "registered_direction_source_gap":
            terms = interface.get("missing_terms")
            term_ids = interface.get("missing_term_ids")
            _require(
                type(terms) is list and bool(terms)
                and type(term_ids) is list and len(term_ids) == len(terms)
                and all(type(row) is str and len(row) == 64
                        for row in term_ids)
                and interface.get("coverage_summary_id") is not None,
                "registered missing interface lost its literal signed terms",
            )


def _validate_independent(independent: Mapping[str, object]) -> None:
    _bound_digest(independent, "report_sha256", "independent report")
    _require(
        independent.get("kind") == "plan20_apoly_independent_report"
        and independent.get("status") == "passed"
        and independent.get("environment") == "apoly_read_only"
        and independent.get("neighbor_repository_writes") is False
        and independent.get("environment_install_or_upgrade_performed")
        is False,
        "independent read-only apoly replay is absent or failed",
    )
    comparison = _mapping(independent.get("environment_comparison"),
                          "environment comparison")
    baseline = _mapping(independent.get("environment_baseline"),
                        "environment baseline")
    _require(
        comparison.get("setup_binding_unchanged") is True
        and comparison.get("apoly_environment_unchanged") is True
        and comparison.get("plan20_access_mode") == "read_only",
        "shared apoly environment binding changed",
    )
    _require(
        baseline.get("setup_binding_source")
        == ("git_object:eb2d93be4b5a2fbcdcb3268913307048b7aba5e5:"
            "SETUP.md")
        and baseline.get("setup_sha256")
        == "477ec49d8a6576f75c4df70f4a80d4d5c2bf3f3993cc575c13d390d6d07eb956"
        and type(baseline.get("worktree_setup_matches_binding")) is bool
        and type(baseline.get("status_rows")) is list
        and baseline.get("access_mode") == "read_only",
        "independent environment baseline is absent or malformed",
    )
    for key in (
        "worktree_setup_sha256", "status_sha256", "tracked_diff_sha256",
        "staged_diff_sha256", "untracked_list_sha256",
        "apoly_explicit_sha256",
    ):
        _digest(baseline.get(key), f"environment baseline {key}")
    for name in ("component", "foundation", "effects", "search"):
        row = _mapping(independent.get(name), f"independent {name}")
        _require(row.get("status") == "passed",
                 f"independent {name} replay failed")


@lru_cache(maxsize=1)
def steering_report() -> dict[str, object]:
    """Run every finite Plan-20 layer and derive one evidence-led scope."""

    reporter = _apoly_reporter()
    from plan20_environment import environment_snapshot

    # This baseline must precede every producer import/run.  The independent
    # checker takes the matching after-snapshot, so its comparison covers the
    # production campaign as well as the checker itself.
    environment_before = environment_snapshot()
    from u3_plan20_component import compile_component_campaign
    from u3_plan20_ports import compile_effect_atlas
    from u3_plan20_search import compile_microclosure

    component_campaign = compile_component_campaign()
    tied_states = tuple(row.state for row in component_campaign.tied_endpoints)
    ancestry_states = tuple(component_campaign.global_replay.retained_states)
    effect_atlas = compile_effect_atlas(
        tied_states, ancestry_states=ancestry_states,
        components=component_campaign.tied_components,
        source_component_memberships=(
            component_campaign.source_component_memberships
        ),
    )
    microclosure = compile_microclosure(
        component_campaign, effect_atlas,
        maximum_attempts=MAX_RELATION_ATTEMPTS,
        maximum_states=MAX_RETAINED_STATES,
        maximum_weight=MAX_TRANSIENT_WEIGHT,
    )

    selected_coverage_summary = None
    missing_interface = microclosure.smallest_missing_interface
    if (missing_interface is not None
            and missing_interface.coverage_summary_id is not None):
        matching_summaries = tuple(
            row for row in effect_atlas.tier1_coverage_summaries
            if row.summary_id == missing_interface.coverage_summary_id
        )
        _require(len(matching_summaries) == 1,
                 "smallest interface lost its exact coverage summary")
        selected_coverage_summary = matching_summaries[0].to_data()

    component = component_campaign.to_data(include_endpoints=False)
    effects = effect_atlas.to_data(
        include_dispositions=False, include_effects=False,
    )
    search = microclosure.to_data(include_states=False)
    _validate_component(component)
    _validate_effects(effects)
    _validate_search(search)

    independent = reporter(
        component_campaign=component_campaign,
        effect_atlas=effect_atlas,
        microclosure=microclosure,
        environment_before=environment_before,
    )
    _validate_independent(independent)

    witness_payload: dict[str, object] = {
        "tied_endpoint_rows_sha256": component["tied_endpoint_sha256"],
        "local_reverse_dags": component["local_reverse_dags"],
        "hroot_dag_closures": component["hroot_dag_closures"],
        "global_component_closures": component[
            "global_component_closures"
        ],
        "tied_components": component["tied_components"],
        "cell_effect_traces": effects["cell_effect_traces"],
        "candidate_families": effects["candidate_families"],
        "best_endpoint_regression": effects["best_endpoint_regression"],
        "critical_pairs": search["critical_pairs"],
        "tradeoff_frontier": search["tradeoff_frontier"],
        "support_feasible_hooks": search["support_feasible_hooks"],
        "smallest_missing_interface": search["smallest_missing_interface"],
        "selected_missing_interface_coverage_summary": (
            selected_coverage_summary
        ),
    }
    witnesses = {
        **witness_payload,
        "witness_sha256": stable_digest(witness_payload),
    }
    decision = _decision(search)
    payload: dict[str, object] = {
        "kind": "plan20_defect_facing_economy_campaign",
        "status": _outer_status(search),
        "manifest_sha256": manifest_report()["manifest_sha256"],
        "component": component,
        "effects": effects,
        "microclosure": search,
        "scientific_witnesses": witnesses,
        "independent_acceptance": independent,
        "decision": decision,
        "decision_count": 1,
        "raw_open_transport_promoted": False,
        "companion_annotation_promoted": False,
        "open_target_promoted_to_M3": False,
        "global_rank23_absence_claimed": False,
        "global_generation_or_completeness_claimed": False,
        "producer_started": True,
    }
    payload["report_sha256"] = stable_digest(payload)
    return payload


def check_report(
    report: Mapping[str, object] | None = None,
) -> dict[str, object]:
    """Freshly regenerate and strictly compare the measured report."""

    _apoly_reporter()  # fail before clearing/starting producers
    steering_report.cache_clear()
    regenerated = steering_report()
    if report is not None:
        _require(dict(report) == regenerated,
                 "supplied Plan-20 report differs from live replay")
    complete = dict(regenerated)
    _bound_digest(complete, "report_sha256", "Plan-20 report")
    _require(
        complete.get("kind") == "plan20_defect_facing_economy_campaign"
        and complete.get("manifest_sha256")
        == manifest_report()["manifest_sha256"],
        "Plan-20 check received another campaign or manifest",
    )
    component = _mapping(complete.get("component"), "component")
    effects = _mapping(complete.get("effects"), "effects")
    search = _mapping(complete.get("microclosure"), "microclosure")
    independent = _mapping(complete.get("independent_acceptance"),
                           "independent acceptance")
    _validate_component(component)
    _validate_effects(effects)
    _validate_search(search)
    _validate_independent(independent)
    witnesses = _mapping(complete.get("scientific_witnesses"),
                         "scientific witnesses")
    witness_payload = {key: value for key, value in witnesses.items()
                       if key != "witness_sha256"}
    _require(witnesses.get("witness_sha256") == stable_digest(witness_payload),
             "scientific witness digest changed")
    _require(
        complete.get("status") == _outer_status(search)
        and complete.get("decision_count") == 1
        and complete.get("decision") == _decision(search)
        and complete.get("raw_open_transport_promoted") is False
        and complete.get("companion_annotation_promoted") is False
        and complete.get("open_target_promoted_to_M3") is False
        and complete.get("global_rank23_absence_claimed") is False
        and complete.get("global_generation_or_completeness_claimed") is False
        and complete.get("producer_started") is True,
        "outer result or scientific authority changed",
    )
    return complete


def _commands() -> dict[str, Callable[[], dict[str, object]]]:
    return {
        "manifest": manifest_report,
        "status": status_report,
        "report": steering_report,
        "check": check_report,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=tuple(_commands()), nargs="?",
                        default="status")
    parser.add_argument("--indent", type=int, default=2)
    args = parser.parse_args(argv)
    rendered = json.dumps(_commands()[args.command](), sort_keys=True,
                          indent=args.indent)
    _require(len(rendered.encode("utf-8")) <= MAX_SERIALIZED_OUTPUT_BYTES,
             "serialized Plan-20 report exceeded the frozen bound")
    print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


__all__ = [
    "APOLY_COMMAND", "APOLY_REPORT_COMMAND", "MAX_CAUSAL_CLOSERS",
    "MAX_RELATION_ATTEMPTS", "MAX_RETAINED_STATES",
    "MAX_SELECTED_FAMILY_USES", "MAX_TRANSIENT_WEIGHT",
    "PLAN20_SCHEMA_VERSION", "Plan20CoordinatorError", "check_report",
    "manifest_report", "status_report", "steering_report",
]
