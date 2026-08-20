#!/usr/bin/env python3
"""Straightforward coordinator for the semantic Plan-25 campaign."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
from typing import Callable, Mapping

from plan25_fixture_data import (
    EXCEPTIONAL_ARM_ID, EXCEPTIONAL_ENTRANCE_OPERATION_ID,
    EXPECTED_CONTROL_ROW_COUNT, EXPECTED_EXCEPTIONAL_ROOT_COUNT,
    EXPECTED_LOGICAL_ROW_COUNT, EXPECTED_SERVICE_COUNT,
    PROTECTED_M_WITNESS_ID,
)


APOLY_COMMAND = (
    "PLAN25_RUN_LIVE_APOLY=1 /home/ogi/miniforge3/bin/conda run "
    "--no-capture-output -n apoly python -B -m unittest -v "
    "test_plan25_apoly.py"
)


class Plan25CoordinatorError(ValueError):
    """A phase changed the frozen population or semantic decision."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan25CoordinatorError(message)


def static_manifest() -> dict[str, object]:
    """The bounded scientific domain, without a self-authenticating ID."""

    return {
        "schema": "plan25_semantic_manifest_v1",
        "exceptional_arm_id": EXCEPTIONAL_ARM_ID,
        "exceptional_entrance_operation_id": (
            EXCEPTIONAL_ENTRANCE_OPERATION_ID
        ),
        "formal_owner": f"formal-hole:{EXCEPTIONAL_ARM_ID}",
        "protected_m_witness_id": PROTECTED_M_WITNESS_ID,
        "expected": {
            "roots": EXPECTED_EXCEPTIONAL_ROOT_COUNT,
            "directed_services": EXPECTED_SERVICE_COUNT,
            "logical_rows": EXPECTED_LOGICAL_ROW_COUNT,
        },
        "grammar": {
            "maximum_inherited_services": 1,
            "atomic_service_position": "immediately_before_envelope",
            "service_dependent_atomic_variants": False,
            "paired_k4_is_comparison_not_operation": True,
        },
        "excluded": [
            "second_service", "new_relation_or_atom", "owner_rule_change",
            "service_dependent_atomic_variant", "wider_chart",
            "other_source", "generic_parser_or_BFS",
        ],
    }


@dataclass(frozen=True)
class CampaignDependencies:
    compile_alias: Callable[[], object]
    compile_foundation: Callable[[], object]
    compile_seams: Callable[[object, object], object]
    compile_attempts: Callable[[object], object]
    compile_phase5: Callable[[object], object]
    compile_analysis: Callable[[object], object]
    independent_check: Callable[
        [object, object, object], Mapping[str, object]
    ]
    snapshot_environment: Callable[[], dict[str, object]]
    compare_environment: Callable[
        [dict[str, object], dict[str, object]], dict[str, object]
    ]


def default_campaign_dependencies() -> CampaignDependencies:
    from plan25_apoly_check import check_plan25_atlases
    from plan25_environment import (
        compare_environment_snapshots, environment_snapshot,
    )
    from u3_plan24_ingress import compile_ingress_foundation
    from u3_plan25_alias import compile_alias_atlas
    from u3_plan25_analysis import compile_analysis_atlas
    from u3_plan25_attempts import compile_attempt_atlas
    from u3_plan25_phase5 import compile_phase5_atlas
    from u3_plan25_replay import compile_seam_atlas

    return CampaignDependencies(
        compile_alias=compile_alias_atlas,
        compile_foundation=compile_ingress_foundation,
        compile_seams=lambda alias, foundation: compile_seam_atlas(
            alias, foundation,
        ),
        compile_attempts=compile_attempt_atlas,
        compile_phase5=compile_phase5_atlas,
        compile_analysis=compile_analysis_atlas,
        independent_check=lambda seams, attempts, phase5: check_plan25_atlases(
            seams, attempts, phase5,
        ),
        snapshot_environment=environment_snapshot,
        compare_environment=compare_environment_snapshots,
    )


def manifest_report() -> dict[str, object]:
    return {
        "kind": "plan25_manifest_report",
        "status": "frozen_bounded_scope",
        "manifest": static_manifest(),
        "producer_started": False,
        "environment": {
            "kind": "Environment A/apoly", "neighbor_access": "read_only",
            "test_command": APOLY_COMMAND,
        },
    }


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


def run_campaign(
    *, dependencies: CampaignDependencies | None = None,
    include_outcomes: bool = False,
) -> dict[str, object]:
    """Run all Plan-25 phases once and independently reconstruct the result."""

    deps = default_campaign_dependencies() if dependencies is None else dependencies
    before = deps.snapshot_environment()
    try:
        alias = deps.compile_alias()
        foundation = deps.compile_foundation()
        seams = deps.compile_seams(alias, foundation)
        attempts = deps.compile_attempts(seams)
        phase5 = deps.compile_phase5(attempts)
        analysis = deps.compile_analysis(attempts)
        checked = dict(deps.independent_check(seams, attempts, phase5))
    finally:
        after = deps.snapshot_environment()

    comparison = deps.compare_environment(before, after)
    seam_data = _mapping(_data(seams), "seam atlas")
    attempt_data = _mapping(
        _data(attempts, include_outcomes=include_outcomes), "attempt atlas",
    )
    phase5_data = _mapping(
        _data(phase5, include_effect_rows=include_outcomes), "Phase-5 atlas",
    )
    effect_data = _mapping(
        phase5_data.get("global_effect_census"),
        "Phase-5 global effect census",
    )
    macro_data = _mapping(
        phase5_data.get("macro_atlas"), "Phase-5 macro atlas",
    )
    analysis_data = _mapping(_data(analysis), "analysis atlas")
    decision = _mapping(analysis_data["decision"], "Plan-26 decision")

    _require(seam_data.get("root_count") == EXPECTED_EXCEPTIONAL_ROOT_COUNT,
             "seam atlas changed the 36-root domain")
    _require(seam_data.get("service_count") == EXPECTED_SERVICE_COUNT,
             "seam atlas changed the directed service shelf")
    _require(attempt_data.get("logical_row_count") == EXPECTED_LOGICAL_ROW_COUNT,
             "attempt atlas changed the 1,333,116 logical rows")
    _require(bool(attempt_data.get("complete")),
             "attempt replay is incomplete; Decision P is mandatory")
    _require(
        effect_data.get("service_count") == EXPECTED_SERVICE_COUNT
        and effect_data.get("consumer_count") == 3
        and effect_data.get("row_count") == 3 * EXPECTED_SERVICE_COUNT,
        "Phase-5 effect census is not the complete 3 x 37,030 product",
    )
    _require(
        macro_data.get("paired_k4_control_count")
        == attempt_data.get("paired_collapsed_outcome_count"),
        "Phase-5 macro atlas omitted a same-service paired K4 control",
    )
    _require(checked.get("complete") is True,
             "independent checker found incomplete attempt replay")
    checked_seams = _mapping(checked.get("seams"), "checked seam atlas")
    checked_phase5 = _mapping(
        checked.get("phase5"), "independently checked Phase-5 atlas",
    )
    _require(
        checked_seams.get("control_count") == EXPECTED_CONTROL_ROW_COUNT,
        "independent checker did not replay all 216 row-wise controls",
    )
    _require(
        checked_phase5.get("effect_row_count")
        == 3 * EXPECTED_SERVICE_COUNT
        and checked_phase5.get("paired_k4_control_count")
        == macro_data.get("paired_k4_control_count"),
        "independent checker did not rebuild the complete Phase-5 atlas",
    )
    _require(checked.get("decision") == decision.get("decision"),
             "producer and independent P--F decisions differ")
    _require(decision.get("exactly_one_recommendation") is True,
             "analysis did not publish exactly one Plan-26 recommendation")
    if decision.get("decision") == "F":
        strict_groups = _mapping(
            effect_data.get(
                "strict_full_complement_service_ids_by_consumer",
            ),
            "strict-complement population",
        )
        relative_groups = _mapping(
            effect_data.get(
                "formal_port_relative_complement_service_ids_by_consumer",
            ),
            "relative-complement population",
        )
        _require(
            all(not tuple(value) for value in strict_groups.values())
            and all(not tuple(value) for value in relative_groups.values())
            and macro_data.get("ambiguity_difference_count") == 0
            and checked_phase5.get("strict_complement_count") == 0
            and checked_phase5.get("relative_complement_count") == 0
            and checked_phase5.get("ambiguity_count") == 0,
            "Decision F grounding scope requires independently checked "
            "no-complement and no-ambiguity Phase-5 populations",
        )
    _require(comparison.get("setup_binding_unchanged") is True,
             "pinned Environment-A setup changed during Plan 25")
    _require(comparison.get("apoly_environment_unchanged") is True,
             "shared apoly package inventory changed during Plan 25")

    return {
        "kind": "plan25_semantic_campaign_report",
        "manifest": static_manifest(),
        "alias": _data(alias),
        "seams": seam_data,
        "attempts": attempt_data,
        "phase5": phase5_data,
        "analysis": analysis_data,
        "independent_check": checked,
        "environment": {
            "before": before, "after": after, "comparison": comparison,
        },
        "exactly_one_plan26_recommendation": True,
    }


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--manifest-only", action="store_true",
        help="print the frozen domain without starting expensive producers",
    )
    parser.add_argument(
        "--include-outcomes", action="store_true",
        help="include literal scientific outcomes in the JSON report",
    )
    return parser


def main() -> None:
    arguments = _parser().parse_args()
    report = manifest_report() if arguments.manifest_only else run_campaign(
        include_outcomes=arguments.include_outcomes,
    )
    print(json.dumps(report, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()


__all__ = [
    "APOLY_COMMAND", "CampaignDependencies", "Plan25CoordinatorError",
    "default_campaign_dependencies", "main", "manifest_report",
    "run_campaign", "static_manifest",
]
