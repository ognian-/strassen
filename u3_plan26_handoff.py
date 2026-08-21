#!/usr/bin/env python3
"""Reconstruct Plan 26's exact literal-grounding boundary."""

from __future__ import annotations

from functools import lru_cache

from plan22_fixture_data import REPAIR_DIRECTION_ID
from plan26_fixture_data import (
    DIRECT_A_EXPANSION_OPERATION_ID,
    EXCEPTIONAL_ARM_ID,
    EXCEPTIONAL_ENTRANCE_OPERATION_ID,
    EXPECTED_CHART_COUNT,
    EXPECTED_CONTEXT_COUNT,
    EXPECTED_SERVICE_COUNT,
    MINIMUM_OVERLAP_WORD,
    NATIVE_M_CONSUMER_OPERATION_ID,
    PROTECTED_M_OWNER,
    PROTECTED_M_WITNESS_ID,
    R2_WITNESS_ID,
    SIGNED_K4_RIGHT_FACE_OPERATION_ID,
    TARGET_COLUMN,
    TARGET_WITNESS_ID,
    X_WITNESS_ID,
)
from plan26_records import GroundingHandoff, NativeContext
from u3_plan23_synthesis import overlap_word


class Plan26HandoffError(ValueError):
    """The live Plan-25/23 boundary no longer matches Plan 26."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan26HandoffError(message)


def _operation_id(row: object) -> str:
    return str(getattr(row, "operation_id"))


def _compile(alias: object, ingress: object) -> GroundingHandoff:
    interface = getattr(alias, "source_interface")
    cut = getattr(alias, "exceptional_cut")
    target = getattr(cut, "missing_witness")
    _require(
        getattr(cut, "cut_id") == EXCEPTIONAL_ARM_ID
        and _operation_id(getattr(cut, "operation"))
        == EXCEPTIONAL_ENTRANCE_OPERATION_ID
        and target.term_sha256 == TARGET_WITNESS_ID
        and target.column == TARGET_COLUMN,
        "exceptional cut no longer exposes literal d602@61348",
    )
    selected_corners = tuple(sorted(
        corner for corner in getattr(cut, "supporting_corners")
        if overlap_word(corner) == MINIMUM_OVERLAP_WORD
    ))
    _require(selected_corners,
             "exceptional target has no minimum 221 supporting corner")

    prefixes = tuple(getattr(interface, "prefixes"))
    prefix = next((row for row in prefixes
                   if getattr(row, "arm_id") == EXCEPTIONAL_ARM_ID), None)
    _require(prefix is not None, "exceptional relative prefix is absent")
    formal = getattr(prefix, "formal_obligation")
    _require(
        getattr(formal, "witness") == target
        and getattr(formal, "formal_owner_id")
        == f"formal-hole:{EXCEPTIONAL_ARM_ID}",
        "relative prefix changed the formal d602 obligation",
    )

    source_atlas = getattr(interface, "source_cut_atlas")
    source_bindings = tuple(getattr(source_atlas, "source_owner_bindings"))
    source_state = getattr(foundation := getattr(interface, "foundation"),
                           "source_state")
    source_view = getattr(source_state, "view")
    protected_rows = tuple(
        row for row in source_bindings
        if row.witness.term_sha256 == PROTECTED_M_WITNESS_ID
    )
    _require(
        len(protected_rows) == 1
        and protected_rows[0].owners == (PROTECTED_M_OWNER,),
        "source lost its unique singleton-owned protected m",
    )

    collapsed = getattr(alias, "operation")(
        SIGNED_K4_RIGHT_FACE_OPERATION_ID
    )
    collapsed_required = tuple(getattr(collapsed, "required_terms"))
    collapsed_produced = tuple(getattr(collapsed, "produced_terms"))
    r2 = tuple(row for row in collapsed_required
               if row.term_sha256 == R2_WITNESS_ID)
    x = tuple(row for row in collapsed_produced
              if row.term_sha256 == X_WITNESS_ID)
    _require(
        len(r2) == len(x) == 1
        and sum(row == target for row in collapsed_required) == 1,
        "collapsed signed-K4 relation changed d602/R2/X endpoints",
    )

    entrance = getattr(alias, "operation")(EXCEPTIONAL_ENTRANCE_OPERATION_ID)
    expansion = getattr(alias, "operation")(DIRECT_A_EXPANSION_OPERATION_ID)
    consumer = getattr(alias, "operation")(NATIVE_M_CONSUMER_OPERATION_ID)
    native_roots = tuple(
        row for row in getattr(alias, "roots") if getattr(row, "native")
    )
    contexts = tuple(sorted(
        (NativeContext.create(row) for row in native_roots),
        key=lambda row: row.context_id,
    ))
    chart_ids = tuple(sorted({row.chart_operation_id for row in contexts}))
    charts = tuple(getattr(alias, "operation")(row) for row in chart_ids)
    _require(
        len(charts) == EXPECTED_CHART_COUNT
        and len(contexts) == EXPECTED_CONTEXT_COUNT,
        "native chart/mode population changed",
    )
    repair = getattr(alias, "operation")(
        getattr(foundation, "repair_operation_id")
    )
    _require(_operation_id(repair) == REPAIR_DIRECTION_ID,
             "fixed repair direction changed")
    q_rows = []
    for chart in charts:
        matches = tuple(
            row for row in getattr(chart, "produced_terms")
            if row.column == TARGET_COLUMN and row != target
        )
        _require(len(matches) == 1,
                 "one X chart lost its distinct column-61348 repair output")
        q_rows.append(matches[0])
    _require(
        len(set(q_rows)) == 1
        and sum(row == q_rows[0]
                for row in getattr(repair, "required_terms")) == 1,
        "charts and repair no longer share one exact Q witness",
    )

    services = tuple(sorted(
        tuple(getattr(ingress, "services")),
        key=lambda row: str(getattr(row, "service_id")),
    ))
    _require(len(services) == EXPECTED_SERVICE_COUNT,
             "inherited directed service shelf changed size")
    formal_controls = tuple(sorted((
        row for row in getattr(alias, "controls")
        if getattr(row, "expected_failure")
        == "required_exact_source_absent"
    ), key=lambda row: str(getattr(row, "control_id"))))
    _require(len(formal_controls) == 144,
             "Plan-25 non-atomic absence controls changed size")
    control_operation_ids = tuple(sorted({
        str(getattr(row, name)) for row in formal_controls
        for name in ("consumer_operation_id", "chart_operation_id")
    }))
    control_operations = tuple(
        getattr(alias, "operation")(identifier)
        for identifier in control_operation_ids
    )
    control_arm_ids = {str(getattr(row, "arm_id"))
                       for row in formal_controls}
    control_prefixes = tuple(sorted((
        row for row in prefixes
        if str(getattr(row, "arm_id")) in control_arm_ids
    ), key=lambda row: str(getattr(row, "arm_id"))))
    _require(len(control_prefixes) == len(control_arm_ids) == 6,
             "Plan-25 formal controls lost their six arm prefixes")
    reclassification_roots = tuple(sorted((
        row for row in getattr(alias, "roots")
        if getattr(row, "mode") in {"R_then_X", "X_then_R"}
    ), key=lambda row: str(getattr(row, "root_id"))))
    _require(len(reclassification_roots) == 24,
             "exceptional Plan-25 context locus lost 24 ordered roots")
    return GroundingHandoff.create(
        alias_atlas_id=str(getattr(alias, "atlas_id")),
        ingress_foundation_id=str(getattr(ingress, "foundation_id")),
        cut_id=str(getattr(cut, "cut_id")),
        target_witness=target,
        formal_obligation_id=str(getattr(formal, "obligation_id")),
        formal_owner_id=str(getattr(formal, "formal_owner_id")),
        minimum_overlap_word=MINIMUM_OVERLAP_WORD,
        supporting_corners=selected_corners,
        source_owner_bindings=source_bindings,
        protected_m_witness=protected_rows[0].witness,
        protected_m_owner=PROTECTED_M_OWNER,
        protected_source_occurrence_id=str(getattr(
            getattr(alias, "protected_source_occurrence"), "occurrence_id",
        )),
        source_future_id=str(getattr(source_view, "source_future_id")),
        source_state_id=str(getattr(source_view, "source_state_id")),
        source_core_id=str(getattr(source_view, "core_id")),
        source_lane=str(getattr(source_view, "lane")),
        source_boundary_entries=tuple(getattr(source_view, "boundary_entries")),
        source_goal_pairs=tuple(getattr(source_view, "goal_pairs")),
        source_peak_weight=int(getattr(source_view, "peak_weight")),
        plan25_formal_control_ids=tuple(
            str(getattr(row, "control_id")) for row in formal_controls
        ),
        plan25_control_operation_ids=control_operation_ids,
        plan25_control_prefix_ids=tuple(
            (str(getattr(row, "arm_id")), str(getattr(row, "state_id")))
            for row in control_prefixes
        ),
        plan25_reclassification_root_ids=tuple(
            str(getattr(row, "root_id")) for row in reclassification_roots
        ),
        collapsed_operation_id=_operation_id(collapsed),
        expanded_operation_ids=tuple(_operation_id(row) for row in (
            entrance, expansion, consumer,
        )),
        chart_operation_ids=chart_ids,
        repair_operation_id=_operation_id(repair),
        contexts=contexts,
        service_ids=tuple(str(getattr(row, "service_id")) for row in services),
        repair_input_witness=q_rows[0],
        cut=cut,
        formal_obligation=formal,
        source_state=getattr(foundation, "source_state"),
        collapsed_operation=collapsed,
        expanded_operations=(entrance, expansion, consumer),
        chart_operations=charts,
        repair_operation=repair,
        services=services,
        chart_operands=tuple(getattr(interface, "chart_operands")),
        owner_no_go=getattr(alias, "owner_no_go"),
        protected_source_occurrence=getattr(
            alias, "protected_source_occurrence",
        ),
        plan25_formal_controls=formal_controls,
        plan25_control_operations=control_operations,
        plan25_control_prefixes=control_prefixes,
        plan25_reclassification_roots=reclassification_roots,
    )


@lru_cache(maxsize=1)
def _compile_default() -> GroundingHandoff:
    from u3_plan24_ingress import compile_ingress_foundation
    from u3_plan25_alias import compile_alias_atlas

    # Both compilers reconstruct their exact live domains.  Neither mutates
    # the neighboring poly_complex checkout or the apoly environment.
    return _compile(compile_alias_atlas(), compile_ingress_foundation())


def compile_grounding_handoff(
    alias: object | None = None, ingress: object | None = None,
) -> GroundingHandoff:
    if alias is None and ingress is None:
        return _compile_default()
    if alias is None:
        from u3_plan25_alias import compile_alias_atlas

        alias = compile_alias_atlas()
    if ingress is None:
        from u3_plan24_ingress import compile_ingress_foundation

        ingress = compile_ingress_foundation()
    return _compile(alias, ingress)


compile_handoff = compile_grounding_handoff


__all__ = [
    "Plan26HandoffError", "compile_grounding_handoff", "compile_handoff",
]
