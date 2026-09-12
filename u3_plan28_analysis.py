#!/usr/bin/env python3
"""Measured Plan-28 populations and the total Plan-29 decision ladder."""

from __future__ import annotations

from collections import Counter
from collections.abc import Mapping, Sequence
from typing import Iterable

from plan28_analysis_records import Plan28Measurements, Plan29Decision
from plan28_fixture_data import EXPECTED_SELECTOR_COUNT


RECOMMENDATIONS = {
    "P": "plan29_finish_causal_port_pilot",
    "A": "plan29_finalize_and_generalize_causal_bridge_route",
    "B": "plan29_solve_first_post_bridge_endpoint_frontier",
    "C": "plan29_extend_one_causal_bridge_interface_shell",
    "D": "plan29_solve_causal_decoder_exceptional_divisor",
    "E": "plan29_add_one_cokernel_hitting_molecule_family",
    "F": "plan29_build_tree_bag_parser_for_smallest_junction_core",
    "G": "plan29_optimize_or_retarget_bounded_causal_port_search",
    "H": "plan29_leave_d602_lane_and_select_another_plan8_constellation",
}


class Plan28AnalysisError(ValueError):
    """The bounded outcome population is malformed or decision is ambiguous."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan28AnalysisError(message)


def _field(row: object, name: str, default: object = None) -> object:
    return row.get(name, default) if isinstance(row, Mapping) else getattr(
        row, name, default,
    )


def _identifier(row: object) -> str:
    for name in ("outcome_id", "selector_id", "lift_id", "bridge_id", "replay_id"):
        value = _field(row, name)
        if type(value) is str and value:
            return value
    raise Plan28AnalysisError("selector outcome lacks a stable identity")


def _decoder_strength(row: object) -> str:
    return str(_field(row, "decoder_strength", _field(row, "strength", "fixed_point")))


def measure_plan28(
    *, families: Sequence[object], outcomes: Sequence[object],
    decoders: Sequence[object] | None = None,
    bridges: Sequence[object] = (), replays: Sequence[object] = (),
    ambiguities: Sequence[object] = (),
    chart: object | None = None,
) -> Plan28Measurements:
    """Count only literal bounded artifacts, never inferred Plan-27 rows."""

    decoder_rows = tuple(families if decoders is None else decoders)
    strengths = Counter(_decoder_strength(row) for row in decoder_rows)
    dispositions = Counter(str(_field(row, "disposition", "")) for row in outcomes)
    # Fixed points have no decoded bag, and a generic outcome width is not a
    # measured failed bag unless the outcome actually exits on interface
    # width.  W ranges only over proved successful decoders and explicit
    # failed-width exits.
    successful_widths = tuple(
        int(value) for row in decoder_rows
        if _decoder_strength(row) in {
            "globally_unit", "unimodular", "constant-unit", "localized",
        }
        and (value := _field(row, "interface_width", _field(row, "width")))
        is not None
    )
    failed_widths = tuple(
        int(value) for row in outcomes
        if str(_field(row, "disposition", "")) == "interface_width_exit"
        and (value := _field(row, "interface_width", _field(row, "width")))
        is not None
    )
    widths = successful_widths + failed_widths
    source_ready = sum(bool(_field(
        row, "applicable", _field(row, "source_ready", False),
    )) for row in bridges)

    # One retained bridge can have several occurrence-level prefix branches
    # and twelve unchanged continuation contexts.  M and Z are bridge
    # populations, not branch/context populations, so count each bridge at
    # most once.  Keeping this normalization here also preserves the required
    # Z <= M <= S <= B nesting when a replay contains several valid contexts.
    def replay_has_materialization(row: object) -> bool:
        prefixes = _field(row, "prefixes", None)
        if prefixes is None:
            return bool(_field(row, "materialized", False))
        return any(bool(_field(prefix, "materialized", False))
                   for prefix in prefixes)

    def replay_has_complete_route(row: object) -> bool:
        continuations = _field(row, "continuations", None)
        if continuations is None:
            return bool(_field(
                row, "coordinate_success", _field(
                    row, "complete_route", False,
                ),
            ))
        return any(bool(_field(continuation, "coordinate_success", False))
                   for continuation in continuations)

    materialized = sum(replay_has_materialization(row) for row in replays)
    complete_routes = sum(replay_has_complete_route(row) for row in replays)
    ambiguity_rows = tuple(ambiguities)
    return Plan28Measurements.create(
        families=len(families),
        unit_decoded=(strengths["globally_unit"] + strengths["unimodular"]
                      + strengths["constant-unit"]),
        localized=strengths["localized"],
        deficient=strengths["rank_deficient"] + strengths["diagnostic"],
        minimum_width=min(widths) if widths else None,
        maximum_width=max(widths) if widths else None,
        bridges=len(bridges), source_ready=source_ready,
        materialized=materialized, complete_routes=complete_routes,
        ambiguity_total=len(ambiguity_rows),
        ambiguities=sum(
            str(_field(row, "classification", ""))
            == "nontrivial_critical_pair" for row in ambiguity_rows
        ),
        replay_exhausted=sum(bool(_field(
            row, "branch_exhausted", False,
        )) for row in replays),
        chart_exhausted=bool(_field(chart, "budget_exhausted", False)),
        exhausted_selectors=dispositions["budget_exhausted"],
        selector_outcomes=len(outcomes),
        strict_full_strata=sum(bool(_field(
            row, "strictly_improves_entire_stratum", False,
        )) for row in outcomes),
        exceptional_target_hits=sum(bool(_field(
            row, "target_on_exceptional_divisor", False,
        )) for row in outcomes),
        family_separator_count=sum(bool(_field(
            row, "family_wide_cokernel_separator", False,
        )) for row in outcomes),
        width_exit_count=dispositions["interface_width_exit"],
        useful_compression_count=sum(
            int(_field(row, "represented_or_improved_count", 0)) > 0
            for row in (*families, *outcomes)
        ),
    )


def decide_plan29(
    measurements: Plan28Measurements, outcomes: Iterable[object], *,
    controls_complete: bool, decoders_complete: bool,
    checker_complete: bool,
) -> Plan29Decision:
    """Apply the Plan-28 ladder once and emit exactly one recommendation."""

    rows = tuple(outcomes)
    ids = tuple(sorted({_identifier(row) for row in rows}))
    complete = (
        controls_complete and decoders_complete and checker_complete
        and measurements.selector_outcomes == EXPECTED_SELECTOR_COUNT
        and len(ids) == EXPECTED_SELECTOR_COUNT
    )
    if not complete:
        code = "P"
        reason = "a required control, decoder, selector outcome, or checker is incomplete"
    elif measurements.complete_routes:
        code = "A"
        reason = "an exact bridge reaches a complete coordinate-valid continuation"
    elif measurements.replay_exhausted:
        code = "G"
        reason = "literal endpoint replay reached its declared branch boundary"
    elif measurements.source_ready:
        code = "B"
        reason = "a source-ready bridge reaches the post-bridge endpoint frontier"
    elif (measurements.strict_full_strata
          or measurements.useful_compression_count):
        code = "C"
        reason = (
            "a unit-decoded family strictly improves an entire selector stratum"
            if measurements.strict_full_strata else
            "the bounded decoder alphabet gives useful partial compression"
        )
    elif measurements.exceptional_target_hits:
        code = "D"
        reason = "the best localized decoder meets the target on its exceptional divisor"
    elif measurements.family_separator_count:
        code = "E"
        reason = "an exact family-wide cokernel separates a declared demand direction"
    elif measurements.width_exit_count:
        code = "F"
        reason = "the smallest measured unresolved junction exceeds pivot width four"
    elif measurements.exhausted_selectors or measurements.chart_exhausted:
        code = "G"
        reason = (
            "declared resource exits leave at least one selected class unresolved"
            if measurements.exhausted_selectors else
            "the filtered parser reached its declared chart boundary"
        )
    else:
        code = "H"
        reason = "controls pass but the declared d602 alphabet yields no useful bounded steering signal"
    return Plan29Decision.create(
        code=code, recommendation=RECOMMENDATIONS[code], complete=complete,
        reason=reason, measurement_id=measurements.measurement_id,
        outcome_ids=ids,
    )


__all__ = [
    "Plan28AnalysisError", "RECOMMENDATIONS", "decide_plan29",
    "measure_plan28",
]
