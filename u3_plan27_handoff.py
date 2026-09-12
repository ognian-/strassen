#!/usr/bin/env python3
"""Rebuild and bind the complete Plan-26 Decision-E handoff for Plan 27."""

from __future__ import annotations

from functools import lru_cache

from plan27_fixture_data import (
    EXPECTED_EXACT_DEMAND_COUNT,
    EXPECTED_FIRST_STAGE_SEAM_PAIR_COUNT,
    EXPECTED_FIRST_STAGE_VARIANT_COUNT,
    EXPECTED_FIRST_STAGE_VIABLE_COUNT,
    EXPECTED_INCIDENT_SUPPORTS_PER_CORNER,
    EXPECTED_ONE_SERVICE_LOGICAL_ROWS,
    EXPECTED_SELECTOR_LIFT_COUNT,
    EXPECTED_SERVICE_COUNT,
    EXPECTED_SIGNED_RELATION_COUNT,
    EXPECTED_SUPPORT_SCHEDULE_COUNT,
    MAX_PREFIX_PEAK_WEIGHT,
    PLAN26_ANALYSIS_ID,
    PLAN26_CONNECTOR_ATLAS_ID,
    PLAN26_DECISION_ID,
    PLAN26_HANDOFF_ID,
    PLAN26_POPULATIONS,
    PLAN26_RECOMMENDATION,
    PLAN26_REPLAY_ATLAS_ID,
    PLAN26_SHELL_RESULT_ID,
)
from plan27_records import Plan27Handoff, valid_id


class Plan27HandoffError(ValueError):
    """The live Plan-26 campaign no longer gives the frozen Decision-E cut."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan27HandoffError(message)


def _identifier(row: object, *names: str) -> str:
    for name in names:
        value = getattr(row, name, None)
        if valid_id(value):
            return str(value)
    raise Plan27HandoffError(f"{type(row).__name__} has no stable identity")


def _source_frontier(analysis: object) -> tuple[object, ...]:
    layers = tuple(getattr(analysis, "frontiers_by_layer", ()))
    matches = tuple(rows for name, rows in layers if name == "source_demand")
    _require(len(matches) == 1,
             "Plan-26 analysis lost its unique source-demand frontier")
    for name, rows in layers:
        if name != "source_demand":
            _require(not rows,
                     "Plan-26 reached a post-source frontier unexpectedly")
    return tuple(matches[0])


def _compile(
    plan26_handoff: object, shell: object, connectors: object,
    replay: object, analysis: object,
) -> Plan27Handoff:
    decision = getattr(analysis, "decision", None)
    populations = tuple(getattr(analysis, "populations", ()))
    relations = tuple(getattr(shell, "relations", ()))
    exact_relations = tuple(getattr(shell, "exact_toward_target", ()))
    demands = tuple(getattr(connectors, "demands", ()))
    services = tuple(getattr(plan26_handoff, "services", ()))
    service_ids = tuple(sorted(
        _identifier(row, "service_id") for row in services
    ))
    connector_service_ids = tuple(getattr(connectors, "service_ids", ()))
    frontier = _source_frontier(analysis)
    audits = tuple(getattr(connectors, "atomic_variant_audits", ()))
    seam_pairs = {
        (str(getattr(row, "relation_id")), str(getattr(row, "service_id")))
        for row in audits
    }
    relation_ids = tuple(sorted(
        _identifier(row, "relation_id") for row in exact_relations
    ))
    demand_by_relation = {
        str(getattr(row, "relation_id")): row for row in demands
    }
    demand_ids = tuple(sorted(
        _identifier(row, "demand_id") for row in demands
    ))
    residual_ids = tuple(sorted(
        _identifier(row, "residual_id", "replay_id") for row in frontier
    ))

    _require(
        getattr(plan26_handoff, "handoff_id", None) == PLAN26_HANDOFF_ID
        and getattr(shell, "result_id", None) == PLAN26_SHELL_RESULT_ID
        and getattr(connectors, "atlas_id", None)
        == PLAN26_CONNECTOR_ATLAS_ID
        and getattr(replay, "atlas_id", None) == PLAN26_REPLAY_ATLAS_ID
        and getattr(analysis, "analysis_id", None) == PLAN26_ANALYSIS_ID
        and getattr(decision, "decision_id", None) == PLAN26_DECISION_ID,
        "Plan-26 content identities changed before Plan 27",
    )
    _require(
        getattr(decision, "code", None) == "E"
        and getattr(decision, "recommendation", None)
        == PLAN26_RECOMMENDATION
        and getattr(decision, "complete", None) is True
        and populations == PLAN26_POPULATIONS,
        "Plan-26 no longer ends in the complete Decision-E population",
    )
    _require(
        getattr(shell, "complete", False)
        and len(tuple(getattr(shell, "support_schedule", ())))
        == EXPECTED_SUPPORT_SCHEDULE_COUNT
        and len(relations) == EXPECTED_SIGNED_RELATION_COUNT
        and len(tuple(getattr(shell, "incident_supports", ())))
        == EXPECTED_INCIDENT_SUPPORTS_PER_CORNER
        and len(exact_relations) == EXPECTED_EXACT_DEMAND_COUNT
        and len(relation_ids) == len(set(relation_ids))
        and set(demand_by_relation) == set(relation_ids)
        and len(demand_ids) == len(set(demand_ids))
        == EXPECTED_EXACT_DEMAND_COUNT,
        "Plan-26 shell no longer has 15 unique exact demands",
    )
    _require(
        len(services) == EXPECTED_SERVICE_COUNT
        and len(set(service_ids)) == EXPECTED_SERVICE_COUNT
        and service_ids == connector_service_ids
        and getattr(connectors, "service_count", None)
        == EXPECTED_SERVICE_COUNT
        and getattr(connectors, "logical_row_count", None)
        == EXPECTED_ONE_SERVICE_LOGICAL_ROWS
        and getattr(connectors, "complete", False),
        "Plan-26 service shelf or complete logical partition changed",
    )
    _require(
        len(seam_pairs) == EXPECTED_FIRST_STAGE_SEAM_PAIR_COUNT
        and len(audits) == EXPECTED_FIRST_STAGE_VARIANT_COUNT
        and getattr(connectors, "atomic_seam_pair_count", None)
        == EXPECTED_FIRST_STAGE_SEAM_PAIR_COUNT
        and getattr(connectors, "atomic_viable_variant_count", None)
        == EXPECTED_FIRST_STAGE_VIABLE_COUNT
        and not tuple(getattr(connectors, "joins", ()))
        and getattr(replay, "complete", False)
        and not tuple(getattr(replay, "replays", ())),
        "Plan-26 one-service/atomic zero changed before depth two",
    )
    _require(
        len(frontier) == EXPECTED_SELECTOR_LIFT_COUNT
        and len(residual_ids) == len(set(residual_ids))
        == EXPECTED_SELECTOR_LIFT_COUNT
        and {str(getattr(row, "relation_id")) for row in frontier}
        == set(relation_ids)
        and all(sum(str(getattr(item, "relation_id")) == relation_id
                    for item in frontier) == 5
                for relation_id in relation_ids),
        "Plan-26 source frontier is not the complete 75-to-15 lift",
    )

    return Plan27Handoff.create(
        plan26_handoff_id=PLAN26_HANDOFF_ID,
        shell_result_id=PLAN26_SHELL_RESULT_ID,
        connector_atlas_id=PLAN26_CONNECTOR_ATLAS_ID,
        replay_atlas_id=PLAN26_REPLAY_ATLAS_ID,
        analysis_id=PLAN26_ANALYSIS_ID,
        decision_id=PLAN26_DECISION_ID,
        plan26_populations=PLAN26_POPULATIONS,
        plan26_recommendation=PLAN26_RECOMMENDATION,
        support_schedule_count=EXPECTED_SUPPORT_SCHEDULE_COUNT,
        signed_relation_count=EXPECTED_SIGNED_RELATION_COUNT,
        incident_support_count=EXPECTED_INCIDENT_SUPPORTS_PER_CORNER,
        exact_relation_ids=relation_ids,
        demand_ids=demand_ids,
        service_ids=service_ids,
        one_service_logical_rows=EXPECTED_ONE_SERVICE_LOGICAL_ROWS,
        first_stage_seam_pair_count=len(seam_pairs),
        first_stage_variant_count=len(audits),
        first_stage_viable_count=int(getattr(
            connectors, "atomic_viable_variant_count",
        )),
        selector_residual_ids=residual_ids,
        peak_ceiling=MAX_PREFIX_PEAK_WEIGHT,
        plan26_handoff=plan26_handoff,
        shell=shell, connectors=connectors, replay=replay, analysis=analysis,
    )


@lru_cache(maxsize=1)
def _compile_default() -> Plan27Handoff:
    from u3_plan26_analysis import compile_analysis_atlas
    from u3_plan26_connectors import compile_connector_atlas
    from u3_plan26_handoff import compile_grounding_handoff
    from u3_plan26_replay import compile_grounding_replay_atlas
    from u3_plan26_shell import compile_literal_shell

    handoff = compile_grounding_handoff()
    shell = compile_literal_shell(handoff)
    connectors = compile_connector_atlas(handoff, shell)
    replay = compile_grounding_replay_atlas(handoff, shell, connectors)
    analysis = compile_analysis_atlas(shell, connectors, replay)
    return _compile(handoff, shell, connectors, replay, analysis)


def compile_plan27_handoff(
    plan26_handoff: object | None = None,
    shell: object | None = None,
    connectors: object | None = None,
    replay: object | None = None,
    analysis: object | None = None,
) -> Plan27Handoff:
    """Compile once from live objects, or bind a supplied complete campaign."""

    supplied = (plan26_handoff, shell, connectors, replay, analysis)
    if all(row is None for row in supplied):
        return _compile_default()
    _require(all(row is not None for row in supplied),
             "a supplied Plan-26 handoff must include all five live atlases")
    return _compile(
        plan26_handoff, shell, connectors, replay, analysis,  # type: ignore[arg-type]
    )


compile_handoff = compile_plan27_handoff


__all__ = [
    "Plan27HandoffError", "compile_handoff", "compile_plan27_handoff",
]
