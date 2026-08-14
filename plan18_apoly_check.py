#!/usr/bin/env python3
"""Independent Environment-A coefficient controls for Plan 18.

This checker expands literal factors, reconstructs the flexible residual
partition and Phase-A proposal boundary, and verifies positive target points
without importing the producer's analysis, lift verifier, disposition
booleans, or coordinator report.
"""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
from itertools import product
from typing import Iterable, Mapping, Sequence

try:  # optional in the ordinary project interpreter
    import networkx as nx
    import sympy as sp
except ModuleNotFoundError:  # pragma: no cover
    nx = None
    sp = None

from plan18_environment import (
    compare_environment_snapshots, environment_snapshot,
)
from tensor_scheme import RankOneTerm
from u3_branch import stable_digest
from u3_compiler import compile_columns, raw_dictionary
from u3_plan18_coefficients import (
    CoefficientCampaign, CoefficientCursor, CoefficientDiscoveryPoint,
    CoefficientDisposition, NonlinearFiberHandoff,
    Plan18CoefficientRequest, TargetCoefficientPoint,
)


INDEPENDENT_FLEXIBLE_PROFILES = frozenset(("111", "112", "121", "211"))


class Plan18ApolyCheckError(RuntimeError):
    """An independent Plan-18 coefficient reconstruction disagreed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan18ApolyCheckError(message)


def _require_apoly() -> None:
    _require(sp is not None and nx is not None,
             "run this checker in the existing read-only apoly environment")


def _rational(value: object) -> object:
    _require_apoly()
    fraction = Fraction(value)  # type: ignore[arg-type]
    return sp.Rational(fraction.numerator, fraction.denominator)


def _fraction_data(value: object) -> list[int]:
    _require_apoly()
    rational = sp.Rational(value)
    return [int(rational.p), int(rational.q)]


def _expanded_factors(
    factors: Sequence[Sequence[object]],
) -> dict[int, object]:
    """Expand one rank-one factor triple without tensor_scheme helpers."""

    _require_apoly()
    _require(len(factors) == 3 and all(len(factor) == 9
                                      for factor in factors),
             "independent factor triple has the wrong dimensions")
    supports = tuple(tuple(
        (index, _rational(value)) for index, value in enumerate(factor)
        if _rational(value) != 0
    ) for factor in factors)
    _require(all(supports), "independent target contains a zero factor")
    output: dict[int, object] = {}
    for selected in product(*supports):
        indices = tuple(item[0] for item in selected)
        coefficient = sp.prod(item[1] for item in selected)
        cell = (indices[0] * 9 + indices[1]) * 9 + indices[2]
        _require(coefficient != 0 and cell not in output,
                 "rank-one expansion is zero or duplicated")
        output[cell] = coefficient
    return output


def _support_masks(factors: Sequence[Sequence[object]]) -> tuple[int, ...]:
    return tuple(sum(1 << index for index, value in enumerate(factor)
                     if _rational(value) != 0) for factor in factors)


def independent_residual_report(
    discovery: CoefficientDiscoveryPoint,
    request: Plan18CoefficientRequest | None = None,
) -> dict[str, object]:
    """Recompute support incidence and every fixed-locus residual cell."""

    _require_apoly()
    _require(type(discovery) is CoefficientDiscoveryPoint,
             "independent residual check requires a typed discovery point")
    records = compile_columns()
    _, _, target_mask, _ = raw_dictionary()
    nonlinear_columns = []
    flexible_columns = []
    nonlinear_sum = [sp.Integer(0)] * 729
    incidence = [0] * 729
    flexible_multiplicity = [0] * 729
    expanded_by_column: dict[int, dict[int, object]] = {}
    for witness in discovery.terms:
        record = records[witness.column]
        expanded = _expanded_factors(witness.factors)
        expanded_by_column[witness.column] = expanded
        expected_entries = tuple(sorted(
            (cell, int(value)) for cell, value in expanded.items()
            if value != 0
        ))
        _require(all(sp.denom(value) == 1 for value in expanded.values())
                 and expected_entries == witness.entries,
                 "independent discovery expansion differs from TermWitness")
        _require(_support_masks(witness.factors)
                 == record.factor_support_masks,
                 "independent discovery support differs from dictionary")
        for cell in record.box_cells:
            incidence[cell] += 1
        if record.profile in INDEPENDENT_FLEXIBLE_PROFILES:
            flexible_columns.append(witness.column)
            for cell in record.box_cells:
                flexible_multiplicity[cell] += 1
        else:
            nonlinear_columns.append(witness.column)
            for cell, value in expanded.items():
                nonlinear_sum[cell] += value

    trace = []
    v_cells = []
    u0_cells = []
    u1_cells = []
    for cell in range(729):
        target = (target_mask >> cell) & 1
        if (target and incidence[cell] == 0) \
                or (not target and incidence[cell] == 1):
            v_cells.append(cell)
        residual = sp.Integer(target) - nonlinear_sum[cell]
        multiplicity = flexible_multiplicity[cell]
        disposition = (
            "u0" if multiplicity == 0 and residual != 0
            else "u1" if multiplicity == 1 and residual == 0
            else "feasible"
        )
        if disposition == "u0":
            u0_cells.append(cell)
        elif disposition == "u1":
            u1_cells.append(cell)
        trace.append({
            "cell": cell,
            "target": target,
            "nonlinear_sum": _fraction_data(nonlinear_sum[cell]),
            "residual": _fraction_data(residual),
            "flexible_multiplicity": multiplicity,
            "disposition": disposition,
        })

    nonlinear_indices = tuple(sorted(nonlinear_columns))
    flexible_indices = tuple(sorted(flexible_columns))
    if request is not None:
        _require(type(request) is Plan18CoefficientRequest
                 and request.discovery.discovery_id == discovery.discovery_id
                 and request.known_indices == nonlinear_indices
                 and request.analysis.nonlinear_indices == nonlinear_indices
                 and request.analysis.flexible_indices == flexible_indices
                 and request.analysis.v_cells == tuple(v_cells)
                 and request.analysis.u0_cells == tuple(u0_cells)
                 and request.analysis.u1_cells == tuple(u1_cells),
                 "producer request or residual masks disagree independently")
        for index, term in zip(request.known_indices, request.known_terms):
            actual = _expanded_factors(term.factors)
            _require(actual == expanded_by_column[index],
                     "producer omitted or changed a fixed nonlinear factor")

    payload = {
        "kind": "plan18_apoly_independent_residual",
        "discovery_id": discovery.discovery_id,
        "support_indices": list(discovery.support_indices),
        "nonlinear_indices": list(nonlinear_indices),
        "flexible_indices": list(flexible_indices),
        "v_cells": v_cells,
        "u0_cells": u0_cells,
        "u1_cells": u1_cells,
        "residual_trace": trace,
        "equations_recomputed": 729,
        "producer_analysis_called": False,
        "status": "passed",
    }
    payload["control_sha256"] = stable_digest(payload)
    return payload


def independent_target_report(
    point: TargetCoefficientPoint,
    request: Plan18CoefficientRequest | None = None,
) -> dict[str, object]:
    """Expand a positive point and compare all 729 cells to ``M3``."""

    _require_apoly()
    _require(type(point) is TargetCoefficientPoint,
             "independent positive check requires a target-point record")
    records = compile_columns()
    _, _, target_mask, _ = raw_dictionary()
    _require(point.decomposition.slot_count == len(point.support_indices)
             and point.support_indices == tuple(sorted(set(
                 point.support_indices
             ))), "independent target support is malformed")
    tensor_sum = [sp.Integer(0)] * 729
    expanded_by_column = {}
    occurrence_rows = []
    for index, term in zip(point.support_indices,
                           point.decomposition.terms):
        _require(type(term) is RankOneTerm
                 and _support_masks(term.factors)
                 == records[index].factor_support_masks,
                 "independent target factor changed dictionary support")
        expanded = _expanded_factors(term.factors)
        expanded_by_column[index] = expanded
        for cell, value in expanded.items():
            tensor_sum[cell] += value
        if index in point.flexible_indices:
            occurrence_rows.extend(
                (index, cell, _fraction_data(value))
                for cell, value in sorted(expanded.items())
            )
    failures = tuple(
        cell for cell in range(729)
        if tensor_sum[cell] != ((target_mask >> cell) & 1)
    )
    _require(not failures,
             "independent target expansion fails a Brent coordinate")
    expected_occurrences = tuple(
        (column, cell, _fraction_data(value))
        for column, cell, value in point.lift.occurrence_values
    )
    _require(tuple(occurrence_rows) == expected_occurrences,
             "independent target occurrences differ from retained lift")
    actual_unit = all(
        _rational(value) in {-1, 0, 1}
        for term in point.decomposition.terms
        for factor in term.factors for value in factor
    )
    _require(actual_unit == point.lift.unit_coefficients
             and point.lift.equations_verified == 729
             and point.equations_verified == 729,
             "retained target summary differs from literal factors")
    if request is not None:
        _require(type(request) is Plan18CoefficientRequest
                 and point.request_id == request.request_id
                 and point.discovery_id == request.discovery.discovery_id
                 and point.rooted_context_id
                 == request.discovery.rooted_context_id
                 and point.support_indices
                 == request.discovery.support_indices
                 and point.known_indices == request.known_indices,
                 "positive target is not bound to its discovery request")
        _require(point.flexible_indices == request.analysis.flexible_indices
                 and len(point.support_indices) <= request.maximum_weight,
                 "positive target changed its requested partition or weight")
        for index, term in zip(request.known_indices, request.known_terms):
            _require(_expanded_factors(term.factors)
                     == expanded_by_column[index],
                     "positive target changed a fixed nonlinear factor")
    payload = {
        "kind": "plan18_apoly_independent_target",
        "target_point_id": point.target_point_id,
        "request_id": point.request_id,
        "discovery_id": point.discovery_id,
        "support_indices": list(point.support_indices),
        "term_count": len(point.support_indices),
        "brent_equations_recomputed": 729,
        "failing_coordinates": [],
        "nonzero_exact_supports": True,
        "producer_positive_boolean_imported": False,
        "status": "passed",
    }
    payload["control_sha256"] = stable_digest(payload)
    return payload


def independent_nonlinear_handoff_report(
    handoff: NonlinearFiberHandoff,
) -> dict[str, object]:
    """Rebuild a nonlinear handoff from its literal discovery point."""

    _require_apoly()
    _require(type(handoff) is NonlinearFiberHandoff,
             "independent handoff check requires the strict handoff record")
    residual = independent_residual_report(handoff.discovery)
    analysis = handoff.analysis
    _require(not residual["v_cells"]
             and bool(residual["u0_cells"] or residual["u1_cells"]),
             "independent handoff is not a support-only fixed-locus failure")
    _require(
        analysis.discovery_id == handoff.discovery.discovery_id
        and analysis.support_indices == handoff.discovery.support_indices
        and list(analysis.nonlinear_indices) == residual["nonlinear_indices"]
        and list(analysis.flexible_indices) == residual["flexible_indices"]
        and list(analysis.v_cells) == residual["v_cells"]
        and list(analysis.u0_cells) == residual["u0_cells"]
        and list(analysis.u1_cells) == residual["u1_cells"]
        and [row.to_data() for row in analysis.residual_trace]
        == residual["residual_trace"],
        "nonlinear handoff analysis differs from independent reconstruction",
    )
    records = compile_columns()
    witnesses = {row.column: row for row in handoff.discovery.terms}
    _require(tuple(row.column for row in handoff.nonlinear_slots)
             == analysis.nonlinear_indices,
             "nonlinear handoff omitted or reordered a nonlinear slot")
    for row in handoff.nonlinear_slots:
        record = records[row.column]
        witness = witnesses[row.column]
        _require(
            row.profile == record.profile
            and row.factors == witness.factors
            and row.factor_support_masks == record.factor_support_masks
            and row.rectangle_rows == record.local_rectangle_rows
            and _support_masks(row.factors) == row.factor_support_masks,
            "nonlinear handoff slot differs from literal discovery geometry",
        )
        _require(_expanded_factors(row.factors)
                 == _expanded_factors(witness.factors),
                 "nonlinear handoff changed a fixed factor expansion")
    failures = tuple(
        sorted((cell, "u0") for cell in analysis.u0_cells)
    ) + tuple(sorted((cell, "u1") for cell in analysis.u1_cells))
    first_cell, first_kind = min(failures)
    variables = sum(
        mask.bit_count() for row in handoff.nonlinear_slots
        for mask in row.factor_support_masks
    )
    relations = sum(len(row.rectangle_rows)
                    for row in handoff.nonlinear_slots)
    _require(
        handoff.first_failed_condition == (first_kind, first_cell)
        and handoff.raw_factor_variable_count == variables
        and handoff.local_segre_relation_count == relations
        and handoff.residual_equation_count == 729,
        "nonlinear handoff diagnostics differ independently",
    )
    expected_id = stable_digest({
        "schema": "plan18_nonlinear_fiber_handoff_v2",
        "discovery_id": handoff.discovery.discovery_id,
        "rooted_context_id": handoff.discovery.rooted_context_id,
        "analysis_id": analysis.analysis_id,
        "nonlinear_slots": [row.to_data() for row in handoff.nonlinear_slots],
        "first_failed_condition": list(handoff.first_failed_condition),
        "raw_factor_variable_count": variables,
        "local_segre_relation_count": relations,
        "residual_equation_count": 729,
    })
    _require(handoff.handoff_id == expected_id,
             "nonlinear handoff identity is not independently bound")
    payload = {
        "kind": "plan18_apoly_independent_nonlinear_handoff",
        "handoff_id": handoff.handoff_id,
        "discovery_id": handoff.discovery.discovery_id,
        "nonlinear_slot_count": len(handoff.nonlinear_slots),
        "raw_factor_variable_count": variables,
        "local_segre_relation_count": relations,
        "residual_equations_recomputed": 729,
        "first_failed_condition": list(handoff.first_failed_condition),
        "chart_unsat_claimed": False,
        "producer_handoff_verifier_called": False,
        "status": "passed",
    }
    payload["control_sha256"] = stable_digest(payload)
    return payload


def _validate_disposition_identity(
    row: CoefficientDisposition, request: Plan18CoefficientRequest,
) -> None:
    _require(
        row.request_id == request.request_id
        and row.discovery_id == request.discovery.discovery_id
        and row.analysis_id == request.analysis.analysis_id,
        "coefficient disposition is not bound to its exact request",
    )
    if row.target_point is not None:
        independent_target_report(row.target_point, request)
    else:
        _require(row.status == "input_drift" and bool(row.reason),
                 "nonpositive coefficient disposition is not input drift")


def independent_coefficient_cursor_report(
    cursor: CoefficientCursor,
    requests: Iterable[Plan18CoefficientRequest], *,
    processed_dispositions: Iterable[CoefficientDisposition],
) -> dict[str, object]:
    """Validate a coefficient cursor against literal processed witnesses."""

    _require_apoly()
    request_rows = tuple(sorted(tuple(requests),
                                key=lambda row: row.request_id))
    _require(type(cursor) is CoefficientCursor
             and all(type(row) is Plan18CoefficientRequest
                     for row in request_rows)
             and len({row.request_id for row in request_rows})
             == len(request_rows),
             "independent coefficient cursor inputs are malformed")
    order = tuple(row.request_id for row in request_rows)
    prefix = tuple(processed_dispositions)
    _require(
        cursor.convention == "inclusive_first_unvisited_zero_based"
        and cursor.ordered_request_ids == order
        and 0 <= cursor.next_index < len(order)
        and cursor.processed_request_ids == order[:cursor.next_index]
        and cursor.next_request_id == order[cursor.next_index]
        and cursor.processed_prefix_sha256
        == stable_digest(list(order[:cursor.next_index]))
        and cursor.request_order_sha256 == stable_digest(list(order))
        and len(prefix) == cursor.next_index
        and tuple(row.request_id for row in prefix)
        == order[:cursor.next_index]
        and cursor.processed_disposition_sha256
        == stable_digest([row.to_data() for row in prefix]),
        "coefficient cursor does not match its literal request/result prefix",
    )
    by_id = {row.request_id: row for row in request_rows}
    for row in prefix:
        _require(type(row) is CoefficientDisposition,
                 "coefficient cursor prefix contains an untyped result")
        _validate_disposition_identity(row, by_id[row.request_id])
    payload = {
        "kind": "plan18_apoly_independent_coefficient_cursor",
        "status": "passed",
        "convention": cursor.convention,
        "request_count": len(order),
        "processed_count": len(prefix),
        "next_index": cursor.next_index,
        "next_request_id": cursor.next_request_id,
        "literal_disposition_witnesses_replayed": True,
        "digest_only_prefix_authority_used": False,
    }
    payload["control_sha256"] = stable_digest(payload)
    return payload


def independent_coefficient_split_resume_report(
    requests: Iterable[Plan18CoefficientRequest],
    campaigns: Iterable[CoefficientCampaign], *,
    full_campaign: CoefficientCampaign | None = None,
) -> dict[str, object]:
    """Check contiguous split/resume tranches and optional full-run equality."""

    _require_apoly()
    request_rows = tuple(sorted(tuple(requests),
                                key=lambda row: row.request_id))
    order = tuple(row.request_id for row in request_rows)
    _require(len(order) == len(set(order))
             and all(type(row) is Plan18CoefficientRequest
                     for row in request_rows),
             "split/resume request order is malformed")
    rows = tuple(campaigns)
    _require(rows and all(type(row) is CoefficientCampaign for row in rows),
             "split/resume check requires typed campaign tranches")
    by_id = {row.request_id: row for row in request_rows}
    cumulative: list[CoefficientDisposition] = []
    expected_start = 0
    cursor_reports = []
    for position, campaign in enumerate(rows):
        _require(
            campaign.ordered_request_ids == order
            and campaign.start_index == expected_start
            and campaign.processed_request_ids
            == order[expected_start:
                     expected_start + len(campaign.dispositions)],
            "coefficient split/resume campaigns have a gap or changed order",
        )
        for disposition in campaign.dispositions:
            _validate_disposition_identity(
                disposition, by_id[disposition.request_id],
            )
        cumulative.extend(campaign.dispositions)
        expected_start += len(campaign.dispositions)
        if campaign.cursor is not None:
            cursor_reports.append(independent_coefficient_cursor_report(
                campaign.cursor, request_rows,
                processed_dispositions=tuple(cumulative),
            ))
            if position + 1 < len(rows):
                _require(
                    rows[position + 1].start_index
                    == campaign.cursor.next_index,
                    "coefficient cursor is not followed by its exact resume",
                )
            else:
                _require(position + 1 == len(rows),
                         "unfinished coefficient tranche is not final")
        else:
            _require(expected_start == len(order)
                     and position + 1 == len(rows),
                     "complete coefficient tranche is not the final tranche")
    _require(len({row.request_id for row in cumulative}) == len(cumulative),
             "coefficient split/resume processed a request twice")
    full_match = None
    if full_campaign is not None:
        _require(type(full_campaign) is CoefficientCampaign
                 and full_campaign.ordered_request_ids == order
                 and full_campaign.start_index == 0
                 and full_campaign.cursor is None,
                 "full coefficient comparison run is malformed")
        expected = tuple(row.to_data() for row in full_campaign.dispositions)
        actual = tuple(row.to_data() for row in cumulative)
        _require(actual == expected[:len(actual)],
                 "split/resume dispositions differ from the full run")
        full_match = len(actual) == len(expected)
    payload = {
        "kind": "plan18_apoly_independent_coefficient_split_resume",
        "status": "passed",
        "tranche_count": len(rows),
        "processed_count": len(cumulative),
        "complete": expected_start == len(order),
        "inclusive_frontier_retained": bool(
            rows[-1].cursor is not None
        ),
        "cursor_reports": cursor_reports,
        "full_run_prefix_match": full_match,
        "duplicate_request_visits": 0,
    }
    payload["control_sha256"] = stable_digest(payload)
    return payload


def independent_search_cursor_report(cursor: object) -> dict[str, object]:
    """Regenerate the deterministic proposal boundary behind a cursor.

    The dedicated regeneration path rebuilds the frozen terminal/core order;
    it does not accept an ordering, prefix, or next row supplied by the
    coordinator report.
    """

    _require_apoly()
    from u3_plan18_search import regenerate_cursor_boundary

    data = (getattr(cursor, "to_data")()
            if callable(getattr(cursor, "to_data", None)) else cursor)
    _require(isinstance(data, Mapping),
             "search cursor is not data-addressable")
    regenerated = regenerate_cursor_boundary(cursor)
    _require(isinstance(regenerated, Mapping)
             and regenerated.get("validated") is True,
             "search cursor boundary was not independently regenerated")
    regenerated_count = regenerated.get("processed_count")
    next_data = regenerated.get("next_proposal")
    _require(type(regenerated_count) is int and regenerated_count >= 0
             and isinstance(next_data, Mapping),
             "regenerated search boundary lacks its next proposal")
    _require(
        data.get("convention") == "inclusive_first_unvisited_zero_based"
        and data.get("stage") in {
            "independent_terminal_product", "independent_route_context",
            "raw_core_replay", "exact_relation_placement",
            "route_retained_state_cap", "placement_retained_state_cap",
            "coupled_context_cut",
        }
        and data.get("processed_prefix_sha256")
        == regenerated.get("processed_prefix_sha256")
        and data.get("ordering_sha256")
        == regenerated.get("ordering_sha256")
        and data.get("processed_count") == regenerated_count
        and data.get("next_index") == regenerated_count
        and data.get("next_proposal") == dict(next_data),
        "search cursor differs from regenerated order/prefix/next boundary",
    )
    payload = {
        "kind": "plan18_apoly_independent_search_cursor",
        "status": "passed",
        "stage": data["stage"],
        "processed_count": regenerated_count,
        "next_index": data["next_index"],
        "literal_prefix_regenerated_independently": True,
        "producer_ordering_or_next_row_supplied": False,
    }
    payload["control_sha256"] = stable_digest(payload)
    return payload


def independent_phase_a_report(
    campaign_summary: Mapping[str, object],
) -> dict[str, object]:
    """Rebuild the complete direct endpoint census outside the coordinator."""

    _require_apoly()
    from u3_plan18_search import regenerate_phase_a_census

    regenerated = regenerate_phase_a_census()
    _require(isinstance(campaign_summary, Mapping)
             and regenerated.get("proposal_count")
             == campaign_summary.get("independent_proposal_count")
             and regenerated.get("accepted_endpoint_count")
             == campaign_summary.get("abstract_endpoint_count")
             and regenerated.get("rejection_histogram")
             == campaign_summary.get("abstract_endpoint_rejection_histogram")
             and regenerated.get("score_histogram")
             == campaign_summary.get("abstract_score_histogram")
             and regenerated.get("v_histogram")
             == campaign_summary.get("abstract_v_histogram")
             and regenerated.get("weight_histogram")
             == campaign_summary.get("abstract_weight_histogram")
             and campaign_summary.get("mathematical_independent_complete")
             is True,
             "measured Phase-A summary differs from independent regeneration")
    payload = {
        "kind": "plan18_apoly_independent_phase_a",
        "status": "passed",
        "census_sha256": regenerated["census_sha256"],
        "proposal_count": regenerated["proposal_count"],
        "accepted_endpoint_count": regenerated["accepted_endpoint_count"],
        "support_feasible_count": regenerated["support_feasible_count"],
        "fixed_locus_feasible_count": regenerated[
            "fixed_locus_feasible_count"
        ],
        "producer_summary_used_as_regeneration_input": False,
    }
    payload["control_sha256"] = stable_digest(payload)
    return payload


def independent_rooted_route_context_report(
    campaign_summary: Mapping[str, object],
) -> dict[str, object]:
    """Rebuild every future-distinct rooted terminal-history context."""

    _require_apoly()
    from u3_plan18_search import regenerate_rooted_route_context_summary

    regenerated = regenerate_rooted_route_context_summary()
    _require(
        campaign_summary.get("independent_route_context_complete") is True
        and regenerated.get("proposal_count")
        == campaign_summary.get("independent_route_context_count")
        == campaign_summary.get("rooted_route_context_attempt_count")
        and regenerated.get("applied_count")
        == campaign_summary.get("rooted_route_context_applied_count")
        == campaign_summary.get("independent_state_count")
        and regenerated.get("rejection_histogram")
        == campaign_summary.get("rooted_route_context_rejection_histogram")
        and regenerated.get("lane_histogram")
        == campaign_summary.get("rooted_route_context_lane_histogram")
        and regenerated.get("ordering_sha256")
        == campaign_summary.get("rooted_route_context_ordering_sha256")
        and regenerated.get("state_sha256")
        == campaign_summary.get("rooted_route_context_state_sha256")
        and regenerated.get("future_key_includes_local_depth") is True,
        "measured rooted route contexts differ from independent regeneration",
    )
    payload = {
        "kind": "plan18_apoly_independent_rooted_route_contexts",
        "status": "passed",
        "proposal_count": regenerated["proposal_count"],
        "applied_count": regenerated["applied_count"],
        "rejection_histogram": regenerated["rejection_histogram"],
        "lane_histogram": regenerated["lane_histogram"],
        "ordering_sha256": regenerated["ordering_sha256"],
        "state_sha256": regenerated["state_sha256"],
        "summary_sha256": regenerated["summary_sha256"],
        "future_key_includes_local_depth": True,
        "producer_summary_used_as_regeneration_input": False,
    }
    payload["control_sha256"] = stable_digest(payload)
    return payload


def independent_rooted_phase_b_report(
    campaign_summary: Mapping[str, object],
) -> dict[str, object]:
    """Rebuild the rooted one-exchange shell and coupled trigger cut."""

    _require_apoly()
    from u3_plan18_search import regenerate_rooted_phase_b_summary

    regenerated = regenerate_rooted_phase_b_summary()
    stages = campaign_summary.get("stage_histogram")
    rejections = campaign_summary.get("rejection_histogram")
    dispositions = regenerated.get("disposition_histogram")
    _require(
        isinstance(stages, Mapping)
        and isinstance(rejections, Mapping)
        and isinstance(dispositions, Mapping),
        "rooted Phase-B disposition records are malformed",
    )
    expected_rejections = {
        key: value for key, value in dispositions.items()
        if key != "retained" and value
    }
    retained = dispositions.get("retained")
    _require(
        type(retained) is int and retained >= 0
        and campaign_summary.get("declared_shell_complete") is True
        and campaign_summary.get("rooted_depth_one_complete") is True
        and regenerated.get("candidate_count")
        == campaign_summary.get("rooted_depth_one_candidate_count")
        == campaign_summary.get("placement_attempt_count")
        and regenerated.get("cartesian_count")
        == campaign_summary.get("rooted_depth_one_cartesian_count")
        and regenerated.get("all_source_absent_count")
        == campaign_summary.get("rooted_depth_one_all_source_absent_count")
        and regenerated.get("full_source_count")
        == campaign_summary.get("rooted_depth_one_full_source_count")
        and regenerated.get("partial_source_count")
        == campaign_summary.get("rooted_depth_one_partial_source_count")
        and regenerated.get("applied_count")
        == stages.get("one_exchange_applied")
        and expected_rejections == dict(rejections)
        and campaign_summary.get("exact_state_count")
        == campaign_summary.get("independent_state_count") + retained
        and regenerated.get("ordering_sha256")
        == campaign_summary.get("rooted_depth_one_ordering_sha256")
        and regenerated.get("cross_applied_count")
        == campaign_summary.get("rooted_cross_applied_count") == 0
        and regenerated.get("cross_source_count")
        == campaign_summary.get("rooted_cross_source_count") == 0
        and regenerated.get("coupled_teacher_count")
        == campaign_summary.get("coupled_teacher_count") == 24
        and regenerated.get("coupled_eligible_teacher_count")
        == campaign_summary.get("coupled_eligible_teacher_count") == 0
        and regenerated.get("coupled_context_blocked_teacher_count")
        == campaign_summary.get("coupled_context_blocked_teacher_count") == 24
        and regenerated.get("coupled_rooted_route_availability_histogram")
        == campaign_summary.get(
            "coupled_rooted_route_availability_histogram"
        ) == {
            "0,0": 16, "0,31": 4, "31,0": 2,
            "0,18": 1, "18,0": 1,
        }
        and regenerated.get("coupled_context_sha256")
        == campaign_summary.get("coupled_context_sha256")
        and regenerated.get("coupled_trigger_port_count")
        == campaign_summary.get("coupled_trigger_port_count") == 0
        and regenerated.get("coupled_triggered")
        == campaign_summary.get("coupled_triggered") is False
        and regenerated.get(
            "eligible_teacher_result_and_companion_ports_checked"
        ) is True
        and regenerated.get("depth_two_frontier_empty") is True
        and regenerated.get("depth_three_frontier_empty_by_predecessor")
        is True
        and campaign_summary.get("rooted_depth_two_status")
        == "empty_cross_ancestry_frontier"
        and campaign_summary.get("rooted_depth_three_status")
        == "empty_cross_ancestry_frontier"
        and campaign_summary.get("mathematical_context_blocked_count") == 368,
        "measured rooted Phase-B/coupled cut differs from regeneration",
    )
    payload = {
        "kind": "plan18_apoly_independent_rooted_phase_b",
        "status": "passed",
        "candidate_count": regenerated["candidate_count"],
        "cartesian_count": regenerated["cartesian_count"],
        "all_source_absent_count": regenerated["all_source_absent_count"],
        "full_source_count": regenerated["full_source_count"],
        "partial_source_count": regenerated["partial_source_count"],
        "applied_count": regenerated["applied_count"],
        "cross_applied_count": 0,
        "cross_source_count": 0,
        "disposition_histogram": dict(dispositions),
        "ordering_sha256": regenerated["ordering_sha256"],
        "result_state_sha256": regenerated["result_state_sha256"],
        "coupled_eligible_teacher_count": 0,
        "coupled_context_blocked_teacher_count": 24,
        "coupled_rooted_route_availability_histogram": regenerated[
            "coupled_rooted_route_availability_histogram"
        ],
        "coupled_context_sha256": regenerated["coupled_context_sha256"],
        "coupled_trigger_port_count": 0,
        "eligible_teacher_result_and_companion_ports_checked": True,
        "depth_two_frontier_empty": True,
        "depth_three_frontier_empty_by_predecessor": True,
        "summary_sha256": regenerated["summary_sha256"],
        "producer_summary_used_as_regeneration_input": False,
    }
    payload["control_sha256"] = stable_digest(payload)
    return payload


def independent_raw_replay_report(
    campaign_summary: Mapping[str, object],
) -> dict[str, object]:
    """Regenerate every promoted raw endpoint and both distinct digests."""

    _require_apoly()
    from u3_plan18_search import regenerate_raw_replay_summary

    regenerated = regenerate_raw_replay_summary()
    _require(
        campaign_summary.get("raw_replay_complete") is True
        and regenerated.get("proposal_count")
        == campaign_summary.get("raw_replay_proposal_count")
        == campaign_summary.get("raw_replay_count")
        and regenerated.get("ordering_sha256")
        == campaign_summary.get("raw_replay_ordering_sha256")
        and regenerated.get("replay_sha256")
        == campaign_summary.get("raw_replay_sha256")
        and regenerated.get("raw_lane_histogram")
        == campaign_summary.get("raw_lane_histogram")
        and regenerated.get("disposition_histogram")
        == campaign_summary.get("raw_replay_disposition_histogram")
        and regenerated.get("exact_h_root_transport") is True,
        "measured raw replay differs from independent regeneration",
    )
    payload = {
        "kind": "plan18_apoly_independent_raw_replay",
        "status": "passed",
        "proposal_count": regenerated["proposal_count"],
        "ordering_sha256": regenerated["ordering_sha256"],
        "replay_sha256": regenerated["replay_sha256"],
        "disposition_histogram": regenerated["disposition_histogram"],
        "exact_h_root_transport": True,
        "producer_summary_used_as_regeneration_input": False,
    }
    payload["control_sha256"] = stable_digest(payload)
    return payload


def independent_abstract_one_exchange_report(
    campaign_summary: Mapping[str, object],
) -> dict[str, object]:
    """Regenerate the complete inverted-index cross-owner exchange census."""

    _require_apoly()
    from u3_plan18_search import regenerate_abstract_one_exchange_summary

    regenerated = regenerate_abstract_one_exchange_summary()
    bindings = {
        "candidate_count": "abstract_one_exchange_candidate_count",
        "cartesian_count": "abstract_one_exchange_cartesian_count",
        "all_source_absent_count": (
            "abstract_one_exchange_all_source_absent_count"
        ),
        "full_source_count": "abstract_one_exchange_full_source_count",
        "partial_source_count": "abstract_one_exchange_partial_source_count",
        "cross_exchange_count": "abstract_cross_exchange_count",
        "cross_weight_histogram": "abstract_cross_exchange_weight_histogram",
        "cross_lane_histogram": "abstract_cross_exchange_lane_histogram",
        "cancellation_count": (
            "abstract_cross_exchange_cancellation_count"
        ),
        "summary_sha256": "abstract_one_exchange_sha256",
    }
    regenerated_scores = regenerated.get("cross_score_histogram")
    _require(isinstance(regenerated_scores, Mapping),
             "regenerated abstract score histogram is malformed")
    normalized_scores = {
        f"{key[0]},{key[1]},{key[2]}": value
        for key, value in regenerated_scores.items()
        if isinstance(key, tuple) and len(key) == 3
    }
    _require(
        campaign_summary.get("abstract_one_exchange_complete") is True
        and all(regenerated.get(source) == campaign_summary.get(target)
                for source, target in bindings.items())
        and len(normalized_scores) == len(regenerated_scores)
        and normalized_scores
        == campaign_summary.get("abstract_cross_exchange_score_histogram"),
        "measured abstract one-exchange census differs from regeneration",
    )
    payload = {
        "kind": "plan18_apoly_independent_abstract_one_exchange",
        "status": "passed",
        "candidate_count": regenerated["candidate_count"],
        "cartesian_count": regenerated["cartesian_count"],
        "all_source_absent_count": regenerated["all_source_absent_count"],
        "full_source_count": regenerated["full_source_count"],
        "cross_exchange_count": regenerated["cross_exchange_count"],
        "cross_exchange_sha256": regenerated["cross_exchange_sha256"],
        "summary_sha256": regenerated["summary_sha256"],
        "producer_summary_used_as_regeneration_input": False,
    }
    payload["control_sha256"] = stable_digest(payload)
    return payload


def _term_sum_independent(terms: Sequence[object]) -> tuple[tuple[int, int], ...]:
    total: Counter[int] = Counter()
    for term in terms:
        total.update(dict(getattr(term, "entries")))
    return tuple(sorted((cell, coefficient)
                        for cell, coefficient in total.items() if coefficient))


def terminal_independent_report() -> dict[str, object]:
    """Authenticate the compact fixture and replay every literal equality."""

    _require_apoly()
    from plan18_fixture_data import load_literal_fixture
    from plan18_records import (
        EXPECTED_TERMINAL_FIXTURE_SHA256, Plan18TerminalFixture,
    )

    fixture = Plan18TerminalFixture.from_data(load_literal_fixture())
    _require(fixture.fixture_sha256 == EXPECTED_TERMINAL_FIXTURE_SHA256,
             "compact terminal fixture is not the accepted literal payload")
    routes = tuple(route for terminal in fixture.terminals
                   for route in terminal.routes)
    directions = tuple(direction for relation in fixture.relations
                       for direction in relation.directions)
    move_index = {move_id: direction for direction in directions
                  for move_id in direction.move_ids}
    route_ids = {row.route_id for row in routes}
    state_ids = {row.application_state_id for row in routes}
    _require(
        (len(fixture.terminals), len(routes), len(fixture.relations),
         len(directions), len(fixture.coupled_applications), len(move_index))
        == (138, 2_526, 258, 516, 24, 624),
        "compact terminal fixture populations changed independently",
    )
    unique_terms = {}
    for terminal in fixture.terminals:
        _require(_term_sum_independent(terminal.endpoint_terms)
                 == terminal.seed_term.entries,
                 "independent terminal equality failed")
        for term in (terminal.seed_term, *terminal.endpoint_terms):
            unique_terms[term.term_sha256] = term
        for route in terminal.routes:
            _require(route.state_path_ids[-1] == route.application_state_id
                     and len(route.steps) == route.local_depth,
                     "independent terminal route path is malformed")
            for step in route.steps:
                direction = move_index.get(step.move_id)
                _require(direction is not None
                         and step.required_terms == tuple(
                             row.term_key for row in direction.required_terms
                         ) and step.produced_terms == tuple(
                             row.term_key for row in direction.produced_terms
                         ), "independent route step changed exact relation sides")
    for direction in directions:
        _require(_term_sum_independent(direction.required_terms)
                 == _term_sum_independent(direction.produced_terms),
                 "independent compact relation is not a zero relation")
        for term in (*direction.required_terms, *direction.produced_terms):
            unique_terms[term.term_sha256] = term
    for coupled in fixture.coupled_applications:
        _require(all(value in route_ids for value in coupled.source_route_ids)
                 and all(value in state_ids for value in coupled.source_state_ids)
                 and _term_sum_independent(coupled.source_terms)
                 == _term_sum_independent(coupled.result_terms),
                 "independent coupled teacher equality or provenance failed")
        for term in (*coupled.source_terms, *coupled.result_terms):
            unique_terms[term.term_sha256] = term
    records = compile_columns()
    for term in unique_terms.values():
        expanded = _expanded_factors(term.factors)
        expected = {cell: sp.Integer(coefficient)
                    for cell, coefficient in term.entries}
        _require(expanded == expected
                 and _support_masks(term.factors)
                 == records[term.column].factor_support_masks,
                 "independent terminal factor witness failed expansion")
    equality_count = len(fixture.terminals) + len(directions) \
        + len(fixture.coupled_applications)
    payload = {
        "kind": "plan18_apoly_independent_terminal_foundation",
        "status": "passed",
        "fixture_sha256": fixture.fixture_sha256,
        "literal_fixture_authenticated": True,
        "terminal_count": len(fixture.terminals),
        "route_count": len(routes),
        "unoriented_relation_count": len(fixture.relations),
        "directed_relation_count": len(directions),
        "relation_move_count": len(move_index),
        "coupled_application_count": len(fixture.coupled_applications),
        "unique_factor_witness_count": len(unique_terms),
        "coefficientwise_equalities_replayed": equality_count,
        "coefficient_coordinates_replayed": 729 * equality_count,
        "producer_terminal_acceptance_boolean_imported": False,
    }
    payload["control_sha256"] = stable_digest(payload)
    return payload


def coefficient_independent_report(
    discoveries: Iterable[CoefficientDiscoveryPoint] = (), *,
    requests: Iterable[Plan18CoefficientRequest] = (),
    dispositions: Iterable[CoefficientDisposition] = (),
    nonlinear_handoffs: Iterable[NonlinearFiberHandoff] = (),
    campaigns: Iterable[CoefficientCampaign] = (),
    full_campaign: CoefficientCampaign | None = None,
) -> dict[str, object]:
    """Independently replay supplied residual analyses and positive targets."""

    _require_apoly()
    discovery_rows = tuple(discoveries)
    request_rows = tuple(requests)
    disposition_rows = tuple(dispositions)
    handoff_rows = tuple(nonlinear_handoffs)
    campaign_rows = tuple(campaigns)
    _require(all(type(row) is CoefficientDiscoveryPoint
                 for row in discovery_rows)
             and all(type(row) is Plan18CoefficientRequest
                     for row in request_rows)
             and all(type(row) is CoefficientDisposition
                     for row in disposition_rows)
             and all(type(row) is NonlinearFiberHandoff
                     for row in handoff_rows)
             and all(type(row) is CoefficientCampaign
                     for row in campaign_rows),
             "independent coefficient inputs are untyped")
    discovery_by_id = {row.discovery_id: row for row in discovery_rows}
    request_by_id = {row.request_id: row for row in request_rows}
    request_by_discovery = {
        row.discovery.discovery_id: row for row in request_rows
    }
    _require(len(discovery_by_id) == len(discovery_rows)
             and len(request_by_id) == len(request_rows)
             and len(request_by_discovery) == len(request_rows)
             and len({row.request_id for row in disposition_rows})
             == len(disposition_rows),
             "independent coefficient inputs contain duplicate IDs")
    _require(all(
        row.discovery.discovery_id in discovery_by_id
        and row.discovery == discovery_by_id[row.discovery.discovery_id]
        for row in request_rows
    ), "coefficient request is not the supplied literal discovery object")
    residuals = tuple(independent_residual_report(
        row, request_by_discovery.get(row.discovery_id),
    ) for row in discovery_rows)
    targets = []
    drift_count = 0
    for row in disposition_rows:
        request = request_by_id.get(row.request_id)
        _require(request is not None,
                 "coefficient disposition has no independently supplied request")
        _validate_disposition_identity(row, request)
        if row.target_point is not None:
            targets.append(independent_target_report(row.target_point, request))
        else:
            _require(row.status == "input_drift",
                     "nonpositive disposition was promoted to scientific negative")
            drift_count += 1
    handoffs = tuple(independent_nonlinear_handoff_report(row)
                     for row in handoff_rows)
    split_resume = (
        independent_coefficient_split_resume_report(
            request_rows, campaign_rows, full_campaign=full_campaign,
        ) if campaign_rows else None
    )
    payload = {
        "kind": "plan18_apoly_independent_coefficient_report",
        "status": "passed",
        "discovery_count": len(discovery_rows),
        "request_count": len(request_rows),
        "disposition_count": len(disposition_rows),
        "positive_target_count": len(targets),
        "input_drift_count": drift_count,
        "nonlinear_handoff_count": len(handoffs),
        "residuals": list(residuals),
        "targets": targets,
        "nonlinear_handoffs": list(handoffs),
        "split_resume": split_resume,
        "producer_report_dictionaries_imported": False,
        "producer_analysis_or_success_flags_imported": False,
    }
    payload["control_sha256"] = stable_digest(payload)
    return payload


def apoly_report(
    discoveries: Iterable[CoefficientDiscoveryPoint] = (), *,
    requests: Iterable[Plan18CoefficientRequest] = (),
    dispositions: Iterable[CoefficientDisposition] = (),
    nonlinear_handoffs: Iterable[NonlinearFiberHandoff] = (),
    coefficient_campaigns: Iterable[CoefficientCampaign] = (),
    full_coefficient_campaign: CoefficientCampaign | None = None,
    search_cursor: object | None = None,
    search_campaign_summary: Mapping[str, object] | None = None,
) -> dict[str, object]:
    """Run coefficient controls between read-only environment snapshots."""

    _require_apoly()
    before = environment_snapshot()
    from plan17_apoly_check import (
        composition_independent_report, orbit_independent_report,
    )

    baseline = {
        "terminals": terminal_independent_report(),
        "orbits": orbit_independent_report(),
        "composition": composition_independent_report(),
    }
    coefficient = coefficient_independent_report(
        discoveries, requests=requests, dispositions=dispositions,
        nonlinear_handoffs=nonlinear_handoffs,
        campaigns=coefficient_campaigns,
        full_campaign=full_coefficient_campaign,
    )
    phase_a = (
        independent_phase_a_report(search_campaign_summary)
        if search_campaign_summary is not None else None
    )
    rooted_routes = (
        independent_rooted_route_context_report(search_campaign_summary)
        if search_campaign_summary is not None
        and search_campaign_summary.get("independent_route_context_complete")
        is True else None
    )
    rooted_phase_b = (
        independent_rooted_phase_b_report(search_campaign_summary)
        if search_campaign_summary is not None
        and search_campaign_summary.get("declared_shell_complete") is True
        else None
    )
    raw_replay = (
        independent_raw_replay_report(search_campaign_summary)
        if search_campaign_summary is not None
        and search_campaign_summary.get("raw_replay_complete") is True
        else None
    )
    one_exchange = (
        independent_abstract_one_exchange_report(search_campaign_summary)
        if search_campaign_summary is not None
        and search_campaign_summary.get("abstract_one_exchange_complete")
        is True else None
    )
    cursor = None
    if search_cursor is not None:
        cursor = independent_search_cursor_report(search_cursor)
    after = environment_snapshot()
    comparison = compare_environment_snapshots(before, after)
    _require(comparison["apoly_environment_unchanged"],
             "shared apoly package inventory changed during Plan 18 check")
    payload = {
        "kind": "plan18_apoly_independent_report",
        "status": "passed",
        "environment": "apoly_read_only",
        "baseline": baseline,
        "coefficient": coefficient,
        "phase_a": phase_a,
        "rooted_route_contexts": rooted_routes,
        "rooted_phase_b": rooted_phase_b,
        "raw_replay": raw_replay,
        "abstract_one_exchange": one_exchange,
        "search_cursor": cursor,
        "environment_before": before,
        "environment_after": after,
        "environment_comparison": comparison,
        "neighbor_repository_writes": False,
        "environment_install_or_upgrade_performed": False,
        "producer_report_dictionaries_imported": False,
    }
    payload["report_sha256"] = stable_digest(payload)
    return payload


if __name__ == "__main__":
    import json
    print(json.dumps(apoly_report(), indent=2, sort_keys=True))


__all__ = [
    "Plan18ApolyCheckError", "apoly_report", "coefficient_independent_report",
    "independent_coefficient_cursor_report",
    "independent_coefficient_split_resume_report",
    "independent_phase_a_report",
    "independent_rooted_phase_b_report",
    "independent_rooted_route_context_report",
    "independent_raw_replay_report",
    "independent_abstract_one_exchange_report",
    "independent_nonlinear_handoff_report", "independent_residual_report",
    "independent_search_cursor_report", "independent_target_report",
    "terminal_independent_report", "nx", "sp",
]
