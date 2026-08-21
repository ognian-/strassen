#!/usr/bin/env python3
"""Straightforward coordinator for the bounded Plan-26 grounding campaign."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
from typing import Callable, Mapping

from plan26_fixture_data import (
    EXPECTED_CONTEXT_COUNT, EXPECTED_SERVICE_COUNT, MAX_INHERITED_CONNECTORS,
    MAX_NEW_ATOMS, MINIMUM_OVERLAP_WORD, TARGET_COLUMN, TARGET_WITNESS_ID,
)


APOLY_COMMAND = (
    "PLAN26_RUN_LIVE_APOLY=1 /home/ogi/miniforge3/bin/conda run "
    "--no-capture-output -n apoly "
    "python -B -m unittest -v test_plan26_apoly.py"
)


class Plan26CoordinatorError(ValueError):
    """A phase changed the frozen domain or total decision."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan26CoordinatorError(message)


def _data(value: object, **options: object) -> object:
    method = getattr(value, "to_data", None)
    if method is None:
        return value
    try:
        return method(**options)
    except TypeError:
        return method()


def _mapping(value: object, label: str) -> Mapping[str, object]:
    _require(isinstance(value, Mapping), f"{label} is not a mapping")
    return value


def static_manifest() -> dict[str, object]:
    return {
        "schema": "plan26_literal_grounding_manifest_v1",
        "target_witness_id": TARGET_WITNESS_ID,
        "target_column": TARGET_COLUMN,
        "minimum_overlap_word": MINIMUM_OVERLAP_WORD,
        "expected": {
            "contexts": EXPECTED_CONTEXT_COUNT,
            "directed_services": EXPECTED_SERVICE_COUNT,
        },
        "grammar": {
            "maximum_new_weight3_atoms": MAX_NEW_ATOMS,
            "maximum_inherited_connectors": MAX_INHERITED_CONNECTORS,
            "committed_target_checkpoint_before_k4": True,
            "atomic_connector_pair_audit_required": True,
            "atomic_pair_must_retain_target_from_G": True,
            "atomic_pair_must_have_external_owner_source": True,
            "connector_after_k4": False,
            "expanded_k4_is_control_only": True,
        },
        "excluded": [
            "posthoc_formal_target", "gauge_only_target", "second_new_atom",
            "second_connector", "weight4", "next_overlap",
            "supplier_k4_fusion", "recursive_grammar", "owner_transfer",
            "generic_search",
        ],
    }


@dataclass(frozen=True)
class CampaignDependencies:
    compile_handoff: Callable[[], object]
    compile_shell: Callable[[object], object]
    compile_connectors: Callable[[object, object], object]
    compile_replay: Callable[[object, object, object], object]
    compile_analysis: Callable[[object, object, object], object]
    independent_check: Callable[
        [object, object, object, object, object], Mapping[str, object]
    ]
    snapshot_environment: Callable[[], dict[str, object]]
    compare_environment: Callable[
        [dict[str, object], dict[str, object]], dict[str, object]
    ]


def default_campaign_dependencies() -> CampaignDependencies:
    from plan26_apoly_check import check_plan26_atlases
    from plan26_environment import (
        compare_environment_snapshots, environment_snapshot,
    )
    from u3_plan26_analysis import compile_analysis_atlas
    from u3_plan26_connectors import compile_connector_atlas
    from u3_plan26_handoff import compile_grounding_handoff
    from u3_plan26_replay import compile_grounding_replay_atlas
    from u3_plan26_shell import compile_literal_shell

    return CampaignDependencies(
        compile_handoff=compile_grounding_handoff,
        compile_shell=compile_literal_shell,
        compile_connectors=compile_connector_atlas,
        compile_replay=compile_grounding_replay_atlas,
        compile_analysis=compile_analysis_atlas,
        independent_check=check_plan26_atlases,
        snapshot_environment=environment_snapshot,
        compare_environment=compare_environment_snapshots,
    )


def manifest_report() -> dict[str, object]:
    return {
        "kind": "plan26_manifest_report", "status": "frozen_bounded_scope",
        "manifest": static_manifest(), "producer_started": False,
        "environment": {
            "kind": "Environment A/apoly", "neighbor_access": "read_only",
            "test_command": APOLY_COMMAND,
        },
    }


def run_campaign(
    *, dependencies: CampaignDependencies | None = None,
    include_rows: bool = False,
) -> dict[str, object]:
    """Run each Plan-26 phase once and independently replay the result."""

    deps = default_campaign_dependencies() if dependencies is None else dependencies
    before = deps.snapshot_environment()
    try:
        handoff = deps.compile_handoff()
        shell = deps.compile_shell(handoff)
        connectors = deps.compile_connectors(handoff, shell)
        replay = deps.compile_replay(handoff, shell, connectors)
        analysis = deps.compile_analysis(shell, connectors, replay)
        checked = dict(deps.independent_check(
            handoff, shell, connectors, replay, analysis,
        ))
    finally:
        after = deps.snapshot_environment()
    comparison = deps.compare_environment(before, after)
    handoff_data = _mapping(
        _data(handoff, include_source=include_rows), "grounding handoff",
    )
    shell_data = _mapping(
        _data(shell, include_rows=include_rows), "literal shell",
    )
    connector_data = _mapping(
        _data(connectors, include_joins=include_rows), "connector atlas",
    )
    replay_data = _mapping(
        _data(replay, include_rows=include_rows), "grounding replay atlas",
    )
    analysis_data = _mapping(
        _data(analysis, include_rows=include_rows), "grounding analysis",
    )
    decision = _mapping(analysis_data["decision"], "Plan-27 decision")
    populations = _mapping(
        analysis_data["populations"], "I/E/S/M/K/Z populations",
    )
    _require(handoff_data.get("service_count") == EXPECTED_SERVICE_COUNT,
             "handoff changed the directed service shelf")
    _require(handoff_data.get("context_count") == EXPECTED_CONTEXT_COUNT,
             "handoff changed the 12 native contexts")
    _require(shell_data.get("complete") is True,
             "literal signing shell is incomplete; Decision P is mandatory")
    _require(connector_data.get("complete") is True,
             "connector partition is incomplete")
    _require(connector_data.get("atomic_viable_variant_count") == 0,
             "a live atomic G/C pair was omitted from the connector atlas")
    atomic_eligible = int(connector_data.get(
        "atomic_eligible_service_count", -1,
    ))
    atomic_ineligible = int(connector_data.get(
        "atomic_globally_ineligible_service_count", -1,
    ))
    _require(
        atomic_eligible + atomic_ineligible == EXPECTED_SERVICE_COUNT
        and int(connector_data.get("atomic_default_no_seam_pair_count", -1))
        + int(connector_data.get("atomic_seam_pair_count", -1))
        == int(populations["E"]) * atomic_eligible,
        "atomic exact-service universe is not a complete product",
    )
    _require(replay_data.get("complete") is True,
             "grounding replay is incomplete")
    _require(
        connector_data.get("logical_row_count")
        == int(populations["E"]) * (EXPECTED_SERVICE_COUNT + 1),
        "connector atlas lost an exact-relation/service logical row",
    )
    _require(decision.get("exactly_one_recommendation") is True,
             "analysis did not publish exactly one Plan-27 recommendation")
    _require(checked.get("passed") is True and checked.get("complete") is True,
             "independent checker rejected or incompletely replayed Plan 26")
    _require(checked.get("decision") == decision.get(
        "decision", decision.get("code")
    ), "producer and independent decisions differ")
    _require(comparison.get("setup_binding_unchanged") is True,
             "pinned Environment-A setup changed during Plan 26")
    _require(comparison.get("apoly_environment_unchanged") is True,
             "shared apoly package inventory changed during Plan 26")
    return {
        "kind": "plan26_literal_grounding_campaign_report",
        "manifest": static_manifest(), "handoff": handoff_data,
        "shell": shell_data, "connectors": connector_data,
        "replay": replay_data, "analysis": analysis_data,
        "independent_check": checked,
        "environment": {
            "before": before, "after": after, "comparison": comparison,
        },
        "exactly_one_plan27_recommendation": True,
    }


def status_report() -> dict[str, object]:
    return run_campaign(include_rows=False)


def check_report() -> dict[str, object]:
    return dict(status_report()["independent_check"])


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command", nargs="?", choices=("manifest", "status", "check"),
        default="manifest",
    )
    parser.add_argument("--include-rows", action="store_true")
    return parser


def main() -> None:
    arguments = _parser().parse_args()
    if arguments.command == "manifest":
        report = manifest_report()
    elif arguments.command == "check":
        report = check_report()
    else:
        report = run_campaign(include_rows=arguments.include_rows)
    print(json.dumps(report, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
