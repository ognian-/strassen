#!/usr/bin/env python3
"""Exact fixed-locus closure and coefficient cursors for Plan 18.

The exchange search supplies a literal discovery presentation.  Its signed
terms still sum to an open tensor and are therefore *not* a coefficient
solution.  This module independently partitions every surviving occurrence,
computes the complete ``U0/U1`` residual trace, and only invokes the permanent
flexible adapter when its if-and-only-if hypotheses hold.

Positive results retain the complete :class:`FlexibleLiftResult` and a
separate target-point record.  A support with ``V = empty`` but nonempty
``U0/U1`` is serialized as a nonlinear-fiber handoff, never as UNSAT.  Query
caps use an inclusive first-unvisited cursor whose literal processed prefix is
validated on resume; its digest is only an authentication aid.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Iterable, Sequence

from brent import check_brent, matrix_multiplication_target
from exact_linalg import Q
from plan17_records import TermWitness
from tensor_scheme import Decomposition, MatrixFormat, RankOneTerm
from u3_branch import stable_digest
from u3_compiler import compile_columns, raw_dictionary
from u3_flexible_lift import (
    FLEXIBLE_PROFILES,
    FlexibleLiftError,
    FlexibleLiftResult,
    flexible_lift,
    verify_flexible_lift,
)


MAX_COEFFICIENT_QUERIES = 10_000


class Plan18CoefficientError(ValueError):
    """A discovery point, coefficient request, or cursor is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan18CoefficientError(message)


def _fraction_data(value: Fraction) -> list[int]:
    rational = Fraction(value)
    return [rational.numerator, rational.denominator]


def _factor_data(term: RankOneTerm) -> list[list[list[int]]]:
    return [[_fraction_data(Fraction(value)) for value in factor]
            for factor in term.factors]


def _analysis_payload(
    discovery_id: str, support_indices: Sequence[int],
    nonlinear_indices: Sequence[int], flexible_indices: Sequence[int],
    v_cells: Sequence[int], u0_cells: Sequence[int], u1_cells: Sequence[int],
    residual_trace: Sequence["FixedLocusCell"],
) -> dict[str, object]:
    return {
        "schema": "plan18_fixed_locus_analysis_v1",
        "discovery_id": discovery_id,
        "support_indices": list(support_indices),
        "nonlinear_indices": list(nonlinear_indices),
        "flexible_indices": list(flexible_indices),
        "v_cells": list(v_cells),
        "u0_cells": list(u0_cells),
        "u1_cells": list(u1_cells),
        "residual_trace": [row.to_data() for row in residual_trace],
    }


def _cell_from_coordinate(coordinate: Sequence[int]) -> int:
    _require(len(coordinate) == 3
             and all(type(value) is int and 0 <= value < 9
                     for value in coordinate),
             "expanded U3 tensor coordinate is malformed")
    return (coordinate[0] * 9 + coordinate[1]) * 9 + coordinate[2]


def _rank_one(term: TermWitness) -> RankOneTerm:
    _require(type(term) is TermWitness,
             "coefficient discovery requires literal TermWitness factors")
    return RankOneTerm(
        MatrixFormat(3, 3, 3).tensor_space(Q),
        tuple(tuple(Fraction(value) for value in factor)
              for factor in term.factors),
    )


def _support_masks(term: RankOneTerm) -> tuple[int, int, int]:
    output = tuple(
        sum(1 << position for position, value in enumerate(factor)
            if Fraction(value) != 0)
        for factor in term.factors
    )
    _require(len(output) == 3, "rank-one support has the wrong arity")
    return output  # type: ignore[return-value]


def _canonical_goal_pairs(values: object) -> tuple[tuple[int, int], ...]:
    if values is None:
        return ()
    _require(type(values) in {tuple, list},
             "discovery goal pairs are not a finite sequence")
    pairs = tuple(tuple(pair) for pair in values)
    _require(
        all(len(pair) == 2 and all(type(cell) is int and 0 <= cell < 729
                                   for cell in pair)
            and pair[0] < pair[1] for pair in pairs)
        and pairs == tuple(sorted(set(pairs)))
        and len({cell for pair in pairs for cell in pair}) == 2 * len(pairs),
        "discovery goal pairs are not disjoint canonical pairs",
    )
    return pairs  # type: ignore[return-value]


@dataclass(frozen=True, slots=True)
class CoefficientDiscoveryPoint:
    """Literal rooted exchange endpoint proposed only as a support chart."""

    discovery_id: str
    terms: tuple[TermWitness, ...]
    rooted_context_id: str
    goal_pairs: tuple[tuple[int, int], ...] = ()
    path_ids: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        _require(type(self.discovery_id) is str and self.discovery_id
                 and type(self.rooted_context_id) is str
                 and self.rooted_context_id,
                 "coefficient discovery identity or rooted context is empty")
        _require(
            type(self.terms) is tuple and self.terms
            and all(type(term) is TermWitness for term in self.terms)
            and self.terms == tuple(sorted(
                self.terms, key=lambda term: term.term_key,
            ))
            and len({term.term_key for term in self.terms}) == len(self.terms)
            and len({term.column for term in self.terms}) == len(self.terms),
            "discovery terms are not a canonical distinct-support presentation",
        )
        _require(self.goal_pairs == _canonical_goal_pairs(self.goal_pairs),
                 "discovery goal pairs changed during normalization")
        _require(type(self.path_ids) is tuple
                 and all(type(value) is str and value for value in self.path_ids),
                 "discovery path IDs are malformed")

    @property
    def support_indices(self) -> tuple[int, ...]:
        return tuple(sorted(term.column for term in self.terms))

    def to_data(self, *, include_terms: bool = True) -> dict[str, object]:
        return {
            "kind": "plan18_support_discovery_point",
            "discovery_id": self.discovery_id,
            "rooted_context_id": self.rooted_context_id,
            "goal_pairs": [list(pair) for pair in self.goal_pairs],
            "path_ids": list(self.path_ids),
            "support_indices": list(self.support_indices),
            "terms": ([term.to_data() for term in self.terms]
                      if include_terms else []),
            "target_point_claimed": False,
        }


def _coerce_discovery(value: object) -> CoefficientDiscoveryPoint:
    if type(value) is CoefficientDiscoveryPoint:
        return value
    _require(hasattr(value, "discovery_id") and hasattr(value, "terms")
             and hasattr(value, "rooted_context_id"),
             "coefficient input lacks discovery_id, terms, or rooted_context_id")
    return CoefficientDiscoveryPoint(
        getattr(value, "discovery_id"), tuple(getattr(value, "terms")),
        getattr(value, "rooted_context_id"),
        _canonical_goal_pairs(getattr(value, "goal_pairs", ())),
        tuple(getattr(value, "path_ids", ())),
    )


@dataclass(frozen=True, slots=True)
class FixedLocusCell:
    """One exact cell of the fixed-nonlinear/flexible residual trace."""

    cell: int
    target: int
    nonlinear_sum: Fraction
    residual: Fraction
    flexible_multiplicity: int
    disposition: str

    def __post_init__(self) -> None:
        _require(type(self.cell) is int and 0 <= self.cell < 729
                 and type(self.target) is int and self.target in {0, 1}
                 and type(self.nonlinear_sum) is Fraction
                 and type(self.residual) is Fraction
                 and self.residual == self.target - self.nonlinear_sum
                 and type(self.flexible_multiplicity) is int
                 and self.flexible_multiplicity >= 0,
                 "fixed-locus residual row is malformed")
        expected = (
            "u0" if self.flexible_multiplicity == 0 and self.residual != 0
            else "u1" if self.flexible_multiplicity == 1 and self.residual == 0
            else "feasible"
        )
        _require(self.disposition == expected,
                 "fixed-locus residual disposition changed")

    def to_data(self) -> dict[str, object]:
        return {
            "cell": self.cell,
            "target": self.target,
            "nonlinear_sum": _fraction_data(self.nonlinear_sum),
            "residual": _fraction_data(self.residual),
            "flexible_multiplicity": self.flexible_multiplicity,
            "disposition": self.disposition,
        }


@dataclass(frozen=True, slots=True)
class FixedLocusAnalysis:
    """All 729 exact residual and elementary-support dispositions."""

    discovery_id: str
    support_indices: tuple[int, ...]
    nonlinear_indices: tuple[int, ...]
    flexible_indices: tuple[int, ...]
    residual_trace: tuple[FixedLocusCell, ...]
    v_cells: tuple[int, ...]
    u0_cells: tuple[int, ...]
    u1_cells: tuple[int, ...]
    analysis_id: str

    def __post_init__(self) -> None:
        _require(type(self.discovery_id) is str and self.discovery_id
                 and self.support_indices == tuple(sorted(set(
                     self.support_indices
                 ))) and self.nonlinear_indices == tuple(sorted(set(
                     self.nonlinear_indices
                 ))) and self.flexible_indices == tuple(sorted(set(
                     self.flexible_indices
                 )))
                 and set(self.nonlinear_indices).isdisjoint(
                     self.flexible_indices
                 ) and set(self.nonlinear_indices) | set(self.flexible_indices)
                 == set(self.support_indices),
                 "fixed-locus support partition is malformed")
        _require(len(self.residual_trace) == 729
                 and tuple(row.cell for row in self.residual_trace)
                 == tuple(range(729)),
                 "fixed-locus trace does not cover all 729 cells")
        expected_u0 = tuple(row.cell for row in self.residual_trace
                            if row.disposition == "u0")
        expected_u1 = tuple(row.cell for row in self.residual_trace
                            if row.disposition == "u1")
        _require(self.u0_cells == expected_u0 and self.u1_cells == expected_u1
                 and self.v_cells == tuple(sorted(set(self.v_cells)))
                 and type(self.analysis_id) is str
                 and self.analysis_id == stable_digest(_analysis_payload(
                     self.discovery_id, self.support_indices,
                     self.nonlinear_indices, self.flexible_indices,
                     self.v_cells, self.u0_cells, self.u1_cells,
                     self.residual_trace,
                 )),
                 "fixed-locus obstruction masks or digest are malformed")

    @property
    def fixed_locus_feasible(self) -> bool:
        return not self.u0_cells and not self.u1_cells

    @property
    def elementary_support_feasible(self) -> bool:
        return not self.v_cells

    def to_data(self, *, include_trace: bool = True) -> dict[str, object]:
        return {
            "kind": "plan18_fixed_locus_analysis",
            "discovery_id": self.discovery_id,
            "support_indices": list(self.support_indices),
            "nonlinear_indices": list(self.nonlinear_indices),
            "flexible_indices": list(self.flexible_indices),
            "v_cells": list(self.v_cells),
            "u0_cells": list(self.u0_cells),
            "u1_cells": list(self.u1_cells),
            "fixed_locus_feasible": self.fixed_locus_feasible,
            "elementary_support_feasible": self.elementary_support_feasible,
            "residual_trace": ([row.to_data() for row in self.residual_trace]
                               if include_trace else []),
            "equations_analyzed": 729,
            "analysis_id": self.analysis_id,
        }


def analyze_fixed_locus(discovery: object) -> FixedLocusAnalysis:
    """Recompute ``V``, all nonlinear residuals, and exact ``U0/U1``."""

    point = _coerce_discovery(discovery)
    records = compile_columns()
    _, _, target_mask, _ = raw_dictionary()
    nonlinear = tuple(term for term in point.terms
                      if records[term.column].profile not in FLEXIBLE_PROFILES)
    flexible = tuple(term for term in point.terms
                     if records[term.column].profile in FLEXIBLE_PROFILES)
    _require(all(term.flexible
                 == (records[term.column].profile in FLEXIBLE_PROFILES)
                 for term in point.terms),
             "discovery flexible labels disagree with the dictionary")

    nonlinear_sum = [Fraction(0)] * 729
    for witness in nonlinear:
        term = _rank_one(witness)
        _require(_support_masks(term)
                 == records[witness.column].factor_support_masks,
                 "nonlinear factor binding changed dictionary support")
        expanded = []
        for coordinate, value in term.iter_expanded_entries():
            cell = _cell_from_coordinate(coordinate)
            rational = Fraction(value)
            nonlinear_sum[cell] += rational
            _require(rational.denominator == 1,
                     "integral discovery witness became nonintegral")
            expanded.append((cell, int(rational)))
        _require(tuple(sorted(expanded)) == witness.entries,
                 "nonlinear factors do not replay the discovery witness")

    flexible_multiplicity = [0] * 729
    incidence = [0] * 729
    for witness in point.terms:
        for cell in records[witness.column].box_cells:
            incidence[cell] += 1
    for witness in flexible:
        for cell in records[witness.column].box_cells:
            flexible_multiplicity[cell] += 1

    trace = []
    v_cells = []
    for cell in range(729):
        target = (target_mask >> cell) & 1
        if (target and incidence[cell] == 0) \
                or (not target and incidence[cell] == 1):
            v_cells.append(cell)
        residual = Fraction(target) - nonlinear_sum[cell]
        count = flexible_multiplicity[cell]
        disposition = (
            "u0" if count == 0 and residual != 0
            else "u1" if count == 1 and residual == 0
            else "feasible"
        )
        trace.append(FixedLocusCell(
            cell, target, nonlinear_sum[cell], residual, count, disposition,
        ))
    u0 = tuple(row.cell for row in trace if row.disposition == "u0")
    u1 = tuple(row.cell for row in trace if row.disposition == "u1")
    nonlinear_indices = tuple(sorted(term.column for term in nonlinear))
    flexible_indices = tuple(sorted(term.column for term in flexible))
    payload = _analysis_payload(
        point.discovery_id, point.support_indices, nonlinear_indices,
        flexible_indices, v_cells, u0, u1, trace,
    )
    return FixedLocusAnalysis(
        point.discovery_id, point.support_indices,
        nonlinear_indices, flexible_indices, tuple(trace),
        tuple(v_cells), u0, u1, stable_digest(payload),
    )


@dataclass(frozen=True, slots=True)
class Plan18CoefficientRequest:
    """An automatically closable discovery point with every fixed term bound."""

    request_id: str
    discovery: CoefficientDiscoveryPoint
    analysis: FixedLocusAnalysis
    known_indices: tuple[int, ...]
    known_terms: tuple[RankOneTerm, ...]
    maximum_weight: int

    def __post_init__(self) -> None:
        _require(type(self.request_id) is str and len(self.request_id) == 64
                 and type(self.discovery) is CoefficientDiscoveryPoint
                 and type(self.analysis) is FixedLocusAnalysis
                 and self.analysis.discovery_id == self.discovery.discovery_id
                 and self.analysis.support_indices
                 == self.discovery.support_indices,
                 "coefficient request is not bound to its discovery analysis")
        _require(self.analysis.elementary_support_feasible
                 and self.analysis.fixed_locus_feasible,
                 "automatic coefficient request retains a V, U0, or U1 defect")
        _require(type(self.maximum_weight) is int and self.maximum_weight > 0
                 and len(self.discovery.terms) <= self.maximum_weight,
                 "coefficient request exceeds its declared weight limit")
        _require(self.known_indices == self.analysis.nonlinear_indices
                 and len(self.known_indices) == len(self.known_terms)
                 and all(type(term) is RankOneTerm for term in self.known_terms),
                 "coefficient request omitted a surviving nonlinear factor")
        witnesses = {term.column: term for term in self.discovery.terms}
        _require(all(
            term.factors == _rank_one(witnesses[index]).factors
            for index, term in zip(self.known_indices, self.known_terms)
        ), "coefficient request changed a surviving nonlinear factor")
        expected = stable_digest({
            "schema": "plan18_coefficient_request_v1",
            "discovery_id": self.discovery.discovery_id,
            "rooted_context_id": self.discovery.rooted_context_id,
            "support_indices": list(self.discovery.support_indices),
            "known_indices": list(self.known_indices),
            "known_factors": [_factor_data(term) for term in self.known_terms],
            "analysis_id": self.analysis.analysis_id,
            "maximum_weight": self.maximum_weight,
        })
        _require(self.request_id == expected,
                 "coefficient request digest does not bind its literal point")

    @property
    def known_term_map(self) -> dict[int, RankOneTerm]:
        return dict(zip(self.known_indices, self.known_terms))

    def to_data(self, *, include_factors: bool = True) -> dict[str, object]:
        return {
            "kind": "plan18_coefficient_request",
            "request_id": self.request_id,
            "discovery_id": self.discovery.discovery_id,
            "rooted_context_id": self.discovery.rooted_context_id,
            "support_indices": list(self.discovery.support_indices),
            "known_indices": list(self.known_indices),
            "flexible_indices": list(self.analysis.flexible_indices),
            "maximum_weight": self.maximum_weight,
            "analysis_id": self.analysis.analysis_id,
            "known_factors": ([_factor_data(term) for term in self.known_terms]
                              if include_factors else []),
        }


def coefficient_request(
    discovery: object, *, maximum_weight: int = 23,
) -> Plan18CoefficientRequest:
    """Create an automatic-lift request only after all exact gates pass."""

    point = _coerce_discovery(discovery)
    _require(type(maximum_weight) is int and maximum_weight > 0,
             "coefficient request weight limit is invalid")
    _require(len(point.terms) <= maximum_weight,
             "discovery support exceeds the coefficient-lane weight limit")
    analysis = analyze_fixed_locus(point)
    _require(not analysis.v_cells,
             "elementary support defect must be repaired before coefficients")
    _require(not analysis.u0_cells and not analysis.u1_cells,
             "nonempty U0/U1 requires nonlinear_fiber_handoff, not automatic lift")
    by_column = {term.column: term for term in point.terms}
    known_indices = analysis.nonlinear_indices
    known_terms = tuple(_rank_one(by_column[index]) for index in known_indices)
    payload = {
        "schema": "plan18_coefficient_request_v1",
        "discovery_id": point.discovery_id,
        "rooted_context_id": point.rooted_context_id,
        "support_indices": list(point.support_indices),
        "known_indices": list(known_indices),
        "known_factors": [_factor_data(term) for term in known_terms],
        "analysis_id": analysis.analysis_id,
        "maximum_weight": maximum_weight,
    }
    return Plan18CoefficientRequest(
        stable_digest(payload), point, analysis, known_indices, known_terms,
        maximum_weight,
    )


@dataclass(frozen=True, slots=True)
class TargetCoefficientPoint:
    """New reconstructed point on the discovered support over ``Q``."""

    target_point_id: str
    request_id: str
    discovery_id: str
    rooted_context_id: str
    support_indices: tuple[int, ...]
    known_indices: tuple[int, ...]
    flexible_indices: tuple[int, ...]
    lift: FlexibleLiftResult
    equations_verified: int = 729

    def __post_init__(self) -> None:
        _require(type(self.target_point_id) is str
                 and len(self.target_point_id) == 64
                 and type(self.request_id) is str and len(self.request_id) == 64
                 and type(self.discovery_id) is str and self.discovery_id
                 and type(self.rooted_context_id) is str
                 and self.rooted_context_id,
                 "target coefficient identity is malformed")
        _require(type(self.lift) is FlexibleLiftResult
                 and self.support_indices == self.lift.indices
                 and self.known_indices == self.lift.known_indices
                 and self.flexible_indices == self.lift.flexible_indices
                 and self.equations_verified == 729,
                 "target point differs from its complete flexible-lift result")
        expected = stable_digest({
            "schema": "plan18_target_coefficient_point_v1",
            "request_id": self.request_id,
            "discovery_id": self.discovery_id,
            "rooted_context_id": self.rooted_context_id,
            "support_indices": list(self.lift.indices),
            "factor_coefficients": [_factor_data(term)
                                    for term in self.lift.decomposition.terms],
            "equations_verified": self.lift.equations_verified,
        })
        _require(self.target_point_id == expected,
                 "target point digest does not bind its reconstructed factors")

    @property
    def decomposition(self) -> Decomposition:
        return self.lift.decomposition

    @property
    def rank_le_23(self) -> bool:
        return len(self.support_indices) <= 23

    def to_data(self, *, include_lift: bool = True) -> dict[str, object]:
        return {
            "kind": "plan18_target_coefficient_point",
            "target_point_id": self.target_point_id,
            "request_id": self.request_id,
            "discovery_id": self.discovery_id,
            "rooted_context_id": self.rooted_context_id,
            "support_indices": list(self.support_indices),
            "known_indices": list(self.known_indices),
            "flexible_indices": list(self.flexible_indices),
            "equations_verified": self.equations_verified,
            "rank_le_23": self.rank_le_23,
            "lift": self.lift.to_data() if include_lift else {},
            "discovery_point_reused_as_target": False,
        }


def _target_id(request: Plan18CoefficientRequest,
               lift: FlexibleLiftResult) -> str:
    return stable_digest({
        "schema": "plan18_target_coefficient_point_v1",
        "request_id": request.request_id,
        "discovery_id": request.discovery.discovery_id,
        "rooted_context_id": request.discovery.rooted_context_id,
        "support_indices": list(lift.indices),
        "factor_coefficients": [_factor_data(term)
                                for term in lift.decomposition.terms],
        "equations_verified": lift.equations_verified,
    })


def verify_target_point(
    point: TargetCoefficientPoint,
    request: Plan18CoefficientRequest | None = None,
) -> TargetCoefficientPoint:
    """Replay supports, fixed bindings, and all 729 Brent equations."""

    _require(type(point) is TargetCoefficientPoint,
             "target verifier requires the distinct target record")
    supplied = None if request is None else request.known_term_map
    verify_flexible_lift(
        point.lift, requested_indices=point.support_indices,
        known_terms=supplied,
    )
    records = compile_columns()
    for index, term in zip(point.support_indices,
                           point.decomposition.terms):
        _require(_support_masks(term) == records[index].factor_support_masks,
                 "target factor changed the discovered support")
    check = check_brent(
        point.decomposition,
        matrix_multiplication_target(MatrixFormat(3, 3, 3), Q),
    )
    _require(point.decomposition.is_nonzero_presentation
             and check.valid and not check.failing_coordinates,
             "target coefficient point fails exact Brent replay")
    if request is not None:
        _require(point.request_id == request.request_id
                 and point.discovery_id == request.discovery.discovery_id
                 and point.rooted_context_id
                 == request.discovery.rooted_context_id
                 and point.support_indices
                 == request.discovery.support_indices
                 and point.known_indices == request.known_indices
                 and point.flexible_indices
                 == request.analysis.flexible_indices
                 and len(point.support_indices) <= request.maximum_weight
                 and point.target_point_id == _target_id(request, point.lift),
                 "target point is not bound to its coefficient request")
    return point


@dataclass(frozen=True, slots=True)
class CoefficientDisposition:
    """Result of one eligible automatic coefficient request."""

    request_id: str
    discovery_id: str
    analysis_id: str
    status: str
    reason: str | None
    target_point: TargetCoefficientPoint | None

    def __post_init__(self) -> None:
        _require(type(self.request_id) is str and len(self.request_id) == 64
                 and type(self.discovery_id) is str and self.discovery_id
                 and type(self.analysis_id) is str and len(self.analysis_id) == 64
                 and self.status in {"exact_rational_closure", "input_drift"},
                 "coefficient disposition identity or status is malformed")
        if self.status == "exact_rational_closure":
            _require(self.reason is None
                     and type(self.target_point) is TargetCoefficientPoint
                     and self.target_point.request_id == self.request_id
                     and self.target_point.discovery_id == self.discovery_id,
                     "positive coefficient disposition lost its target point")
        else:
            _require(type(self.reason) is str and self.reason
                     and self.target_point is None,
                     "input drift requires a reason and no target point")

    @property
    def rank_le_23(self) -> bool:
        return bool(self.target_point is not None
                    and self.target_point.rank_le_23)

    def to_data(self, *, include_target: bool = True) -> dict[str, object]:
        return {
            "kind": "plan18_coefficient_disposition",
            "request_id": self.request_id,
            "discovery_id": self.discovery_id,
            "analysis_id": self.analysis_id,
            "status": self.status,
            "reason": self.reason,
            "rank_le_23": self.rank_le_23,
            "target_point": (
                self.target_point.to_data() if include_target
                and self.target_point is not None else None
            ),
            "fixed_point_negative_claimed": False,
        }


def attempt_coefficient_closure(
    request: Plan18CoefficientRequest,
) -> CoefficientDisposition:
    """Reconstruct a target point or flag violation of an iff premise."""

    _require(type(request) is Plan18CoefficientRequest,
             "coefficient closure requires a typed request")
    current = analyze_fixed_locus(request.discovery)
    _require(current.analysis_id == request.analysis.analysis_id
             and current.v_cells == request.analysis.v_cells
             and current.u0_cells == request.analysis.u0_cells
             and current.u1_cells == request.analysis.u1_cells,
             "coefficient request discovery point changed after admission")
    try:
        lift = flexible_lift(
            request.discovery.support_indices,
            known_terms=request.known_term_map,
        )
    except FlexibleLiftError as exc:
        # U0/U1 emptiness is an iff theorem.  Failure here is drift or a bug,
        # not a scientific negative for this fixed point.
        return CoefficientDisposition(
            request.request_id, request.discovery.discovery_id,
            request.analysis.analysis_id, "input_drift", str(exc), None,
        )
    point = TargetCoefficientPoint(
        _target_id(request, lift), request.request_id,
        request.discovery.discovery_id, request.discovery.rooted_context_id,
        lift.indices, lift.known_indices, lift.flexible_indices, lift,
    )
    verify_target_point(point, request)
    return CoefficientDisposition(
        request.request_id, request.discovery.discovery_id,
        request.analysis.analysis_id, "exact_rational_closure", None, point,
    )


@dataclass(frozen=True, slots=True)
class NonlinearSlotFiber:
    """One fixed nonlinear occurrence exposed to a future coefficient solve."""

    column: int
    profile: str
    factors: tuple[tuple[int, ...], ...]
    factor_support_masks: tuple[int, int, int]
    rectangle_rows: tuple[int, ...]

    def __post_init__(self) -> None:
        _require(type(self.column) is int and 0 <= self.column < 91_125
                 and type(self.profile) is str
                 and self.profile not in FLEXIBLE_PROFILES
                 and type(self.factors) is tuple and len(self.factors) == 3
                 and all(type(row) is tuple and len(row) == 9 and any(row)
                         and all(type(value) is int for value in row)
                         for row in self.factors)
                 and type(self.factor_support_masks) is tuple
                 and len(self.factor_support_masks) == 3
                 and all(type(value) is int and value > 0
                         for value in self.factor_support_masks)
                 and type(self.rectangle_rows) is tuple
                 and all(type(value) is int and value >= 0
                         for value in self.rectangle_rows),
                 "nonlinear slot fiber is malformed")

    def to_data(self) -> dict[str, object]:
        return {
            "column": self.column,
            "profile": self.profile,
            "factors": [list(row) for row in self.factors],
            "factor_support_masks": list(self.factor_support_masks),
            "rectangle_rows": list(self.rectangle_rows),
        }


@dataclass(frozen=True, slots=True)
class NonlinearFiberHandoff:
    """Scoped nonlinear chart suggested by a failed fixed discovery point."""

    handoff_id: str
    discovery: CoefficientDiscoveryPoint
    analysis: FixedLocusAnalysis
    nonlinear_slots: tuple[NonlinearSlotFiber, ...]
    first_failed_condition: tuple[str, int]
    raw_factor_variable_count: int
    local_segre_relation_count: int
    residual_equation_count: int

    def __post_init__(self) -> None:
        _require(type(self.handoff_id) is str and len(self.handoff_id) == 64
                 and self.analysis.discovery_id == self.discovery.discovery_id
                 and not self.analysis.v_cells
                 and bool(self.analysis.u0_cells or self.analysis.u1_cells),
                 "nonlinear handoff does not represent a support-only pass")
        failures = tuple(("u0", cell) for cell in self.analysis.u0_cells) \
            + tuple(("u1", cell) for cell in self.analysis.u1_cells)
        expected_first = min(failures, key=lambda row: (row[1], row[0]))
        _require(self.first_failed_condition == expected_first
                 and self.residual_equation_count == 729,
                 "nonlinear handoff diagnostics changed")
        actual = analyze_fixed_locus(self.discovery)
        _require(actual == self.analysis,
                 "nonlinear handoff analysis does not replay its discovery")
        records = compile_columns()
        witnesses = {term.column: term for term in self.discovery.terms}
        _require(
            tuple(row.column for row in self.nonlinear_slots)
            == self.analysis.nonlinear_indices
            and all(
                row.profile == records[row.column].profile
                and row.factors == witnesses[row.column].factors
                and row.factor_support_masks
                == records[row.column].factor_support_masks
                and row.rectangle_rows
                == records[row.column].local_rectangle_rows
                for row in self.nonlinear_slots
            ), "nonlinear handoff slots differ from the discovery point",
        )
        expected_variable_count = sum(
            mask.bit_count() for row in self.nonlinear_slots
            for mask in row.factor_support_masks
        )
        expected_relation_count = sum(
            len(row.rectangle_rows) for row in self.nonlinear_slots
        )
        _require(
            self.raw_factor_variable_count == expected_variable_count
            and self.local_segre_relation_count == expected_relation_count,
            "nonlinear handoff tangent or Segre diagnostics changed",
        )
        expected_id = stable_digest({
            "schema": "plan18_nonlinear_fiber_handoff_v2",
            "discovery_id": self.discovery.discovery_id,
            "rooted_context_id": self.discovery.rooted_context_id,
            "analysis_id": self.analysis.analysis_id,
            "nonlinear_slots": [row.to_data()
                                for row in self.nonlinear_slots],
            "first_failed_condition": list(self.first_failed_condition),
            "raw_factor_variable_count": self.raw_factor_variable_count,
            "local_segre_relation_count": self.local_segre_relation_count,
            "residual_equation_count": self.residual_equation_count,
        })
        _require(self.handoff_id == expected_id,
                 "nonlinear handoff digest does not bind its literal fiber")

    def to_data(self, *, include_trace: bool = True) -> dict[str, object]:
        return {
            "kind": "plan18_nonlinear_fiber_handoff",
            "handoff_id": self.handoff_id,
            "discovery_id": self.discovery.discovery_id,
            "rooted_context_id": self.discovery.rooted_context_id,
            "support_indices": list(self.analysis.support_indices),
            "nonlinear_indices": list(self.analysis.nonlinear_indices),
            "flexible_indices": list(self.analysis.flexible_indices),
            "u0_cells": list(self.analysis.u0_cells),
            "u1_cells": list(self.analysis.u1_cells),
            "first_failed_condition": list(self.first_failed_condition),
            "nonlinear_slots": [row.to_data() for row in self.nonlinear_slots],
            "raw_factor_variable_count": self.raw_factor_variable_count,
            "local_segre_relation_count": self.local_segre_relation_count,
            "residual_equation_count": self.residual_equation_count,
            "residual_trace": (
                [row.to_data() for row in self.analysis.residual_trace]
                if include_trace else []
            ),
            "localization": "every declared factor-support entry remains nonzero",
            "claim_scope": "this support and exact nonlinear discovery point",
            "chart_unsat_claimed": False,
        }


def nonlinear_fiber_handoff(
    discovery: object, analysis: FixedLocusAnalysis | None = None,
) -> NonlinearFiberHandoff:
    """Serialize the smallest literal nonlinear locus exposed by this point."""

    point = _coerce_discovery(discovery)
    actual = analyze_fixed_locus(point)
    if analysis is not None:
        _require(type(analysis) is FixedLocusAnalysis
                 and analysis.analysis_id == actual.analysis_id,
                 "nonlinear handoff analysis does not match its discovery")
    _require(not actual.v_cells,
             "elementary support defects are not nonlinear-fiber handoffs")
    _require(bool(actual.u0_cells or actual.u1_cells),
             "U0/U1-empty discovery belongs in automatic coefficient closure")
    records = compile_columns()
    by_column = {term.column: term for term in point.terms}
    slots = tuple(
        NonlinearSlotFiber(
            index, records[index].profile, by_column[index].factors,
            records[index].factor_support_masks,
            records[index].local_rectangle_rows,
        )
        for index in actual.nonlinear_indices
    )
    failures = tuple(sorted(
        ((cell, "u0") for cell in actual.u0_cells),
    )) + tuple(sorted((cell, "u1") for cell in actual.u1_cells))
    first_cell, first_kind = min(failures)
    variable_count = sum(mask.bit_count() for row in slots
                         for mask in row.factor_support_masks)
    relation_count = sum(len(row.rectangle_rows) for row in slots)
    payload = {
        "schema": "plan18_nonlinear_fiber_handoff_v2",
        "discovery_id": point.discovery_id,
        "rooted_context_id": point.rooted_context_id,
        "analysis_id": actual.analysis_id,
        "nonlinear_slots": [row.to_data() for row in slots],
        "first_failed_condition": [first_kind, first_cell],
        "raw_factor_variable_count": variable_count,
        "local_segre_relation_count": relation_count,
        "residual_equation_count": 729,
    }
    return NonlinearFiberHandoff(
        stable_digest(payload), point, actual, slots,
        (first_kind, first_cell), variable_count, relation_count, 729,
    )


@dataclass(frozen=True, slots=True)
class CoefficientCursor:
    """Inclusive first-unvisited cursor with a replayable literal prefix."""

    convention: str
    ordered_request_ids: tuple[str, ...]
    processed_request_ids: tuple[str, ...]
    next_index: int
    next_request_id: str
    processed_prefix_sha256: str
    request_order_sha256: str
    processed_disposition_sha256: str

    def __post_init__(self) -> None:
        _require(self.convention == "inclusive_first_unvisited_zero_based"
                 and self.ordered_request_ids
                 == tuple(sorted(set(self.ordered_request_ids)))
                 and 0 <= self.next_index < len(self.ordered_request_ids)
                 and self.processed_request_ids
                 == self.ordered_request_ids[:self.next_index]
                 and self.next_request_id
                 == self.ordered_request_ids[self.next_index]
                 and self.processed_prefix_sha256
                 == stable_digest(list(self.processed_request_ids))
                 and self.request_order_sha256
                 == stable_digest(list(self.ordered_request_ids))
                 and type(self.processed_disposition_sha256) is str
                 and len(self.processed_disposition_sha256) == 64,
                 "coefficient cursor is not an exact inclusive prefix")

    @property
    def cursor_id(self) -> str:
        return stable_digest(self.to_data())

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "plan18_coefficient_cursor",
            "convention": self.convention,
            "ordered_request_ids": list(self.ordered_request_ids),
            "processed_request_ids": list(self.processed_request_ids),
            "next_index": self.next_index,
            "next_request_id": self.next_request_id,
            "processed_prefix_sha256": self.processed_prefix_sha256,
            "request_order_sha256": self.request_order_sha256,
            "processed_disposition_sha256": (
                self.processed_disposition_sha256
            ),
        }


def _cursor(
    order: tuple[str, ...], next_index: int,
    dispositions: Sequence[CoefficientDisposition],
) -> CoefficientCursor:
    rows = tuple(dispositions)
    _require(len(rows) == next_index
             and tuple(row.request_id for row in rows) == order[:next_index],
             "coefficient cursor lacks its literal disposition prefix")
    return CoefficientCursor(
        "inclusive_first_unvisited_zero_based", order, order[:next_index],
        next_index, order[next_index], stable_digest(list(order[:next_index])),
        stable_digest(list(order)), stable_digest([
            row.to_data() for row in rows
        ]),
    )


@dataclass(frozen=True, slots=True)
class CoefficientCampaign:
    ordered_request_ids: tuple[str, ...]
    start_index: int
    processed_request_ids: tuple[str, ...]
    dispositions: tuple[CoefficientDisposition, ...]
    cursor: CoefficientCursor | None

    def __post_init__(self) -> None:
        _require(self.ordered_request_ids
                 == tuple(sorted(set(self.ordered_request_ids)))
                 and type(self.start_index) is int
                 and 0 <= self.start_index <= len(self.ordered_request_ids)
                 and self.processed_request_ids
                 == self.ordered_request_ids[
                     self.start_index:self.start_index + len(self.dispositions)
                 ]
                 and len(self.processed_request_ids) == len(self.dispositions)
                 and all(type(row) is CoefficientDisposition
                         for row in self.dispositions)
                 and tuple(row.request_id for row in self.dispositions)
                 == self.processed_request_ids,
                 "coefficient campaign is not a deterministic request tranche")
        end = self.start_index + len(self.dispositions)
        if self.cursor is None:
            _require(end == len(self.ordered_request_ids),
                     "complete coefficient campaign leaves unvisited requests")
        else:
            _require(type(self.cursor) is CoefficientCursor
                     and self.cursor.ordered_request_ids
                     == self.ordered_request_ids
                     and self.cursor.next_index == end,
                     "coefficient campaign cursor does not name the next request")

    @property
    def complete(self) -> bool:
        return self.cursor is None

    @property
    def total_queries_visited(self) -> int:
        return self.start_index + len(self.dispositions)

    def to_data(self, *, include_targets: bool = True) -> dict[str, object]:
        payload = {
            "kind": "plan18_coefficient_campaign",
            "status": "complete" if self.complete else "unknown_query_cap",
            "ordered_request_ids": list(self.ordered_request_ids),
            "start_index": self.start_index,
            "queries_visited_this_run": len(self.dispositions),
            "total_queries_visited": self.total_queries_visited,
            "processed_request_ids": list(self.processed_request_ids),
            "positive_closure_count": sum(
                row.status == "exact_rational_closure"
                for row in self.dispositions
            ),
            "input_drift_count": sum(
                row.status == "input_drift" for row in self.dispositions
            ),
            "rank_le_23_count": sum(row.rank_le_23
                                    for row in self.dispositions),
            "dispositions": [row.to_data(include_target=include_targets)
                             for row in self.dispositions],
            "cursor": None if self.cursor is None else self.cursor.to_data(),
            "absence_claimed_for_empty_stream": False,
            "global_rank_claimed": False,
        }
        payload["campaign_sha256"] = stable_digest(payload)
        return payload


def coefficient_campaign(
    requests: Iterable[Plan18CoefficientRequest], *,
    maximum_queries: int = MAX_COEFFICIENT_QUERIES,
    resume_cursor: CoefficientCursor | None = None,
    processed_prefix_dispositions: Sequence[CoefficientDisposition] = (),
) -> CoefficientCampaign:
    """Process one deterministic tranche and preserve exact resume authority."""

    _require(type(maximum_queries) is int
             and 0 <= maximum_queries <= MAX_COEFFICIENT_QUERIES,
             "coefficient query cap is invalid")
    ordered = tuple(sorted(tuple(requests), key=lambda row: row.request_id))
    _require(all(type(row) is Plan18CoefficientRequest for row in ordered)
             and len({row.request_id for row in ordered}) == len(ordered),
             "coefficient requests are malformed or duplicate")
    order = tuple(row.request_id for row in ordered)
    by_id = {row.request_id: row for row in ordered}
    prefix_rows = tuple(processed_prefix_dispositions)
    if resume_cursor is None:
        _require(not prefix_rows,
                 "coefficient disposition prefix requires a resume cursor")
        start = 0
    else:
        _require(type(resume_cursor) is CoefficientCursor
                 and resume_cursor.ordered_request_ids == order
                 and resume_cursor.request_order_sha256
                 == stable_digest(list(order))
                 and resume_cursor.processed_request_ids
                 == order[:resume_cursor.next_index]
                 and resume_cursor.processed_prefix_sha256
                 == stable_digest(list(order[:resume_cursor.next_index]))
                 and len(prefix_rows) == resume_cursor.next_index
                 and all(type(row) is CoefficientDisposition
                         for row in prefix_rows)
                 and tuple(row.request_id for row in prefix_rows)
                 == order[:resume_cursor.next_index]
                 and resume_cursor.processed_disposition_sha256
                 == stable_digest([row.to_data() for row in prefix_rows]),
                 "coefficient resume cursor does not replay this request prefix")
        for row in prefix_rows:
            request = by_id[row.request_id]
            _require(row.discovery_id == request.discovery.discovery_id
                     and row.analysis_id == request.analysis.analysis_id,
                     "coefficient resume disposition changed request identity")
            if row.target_point is not None:
                verify_target_point(row.target_point, request)
            else:
                replayed = attempt_coefficient_closure(request)
                _require(replayed.to_data() == row.to_data(),
                         "coefficient input-drift disposition no longer replays")
        start = resume_cursor.next_index
    end = min(len(order), start + maximum_queries)
    visited_ids = order[start:end]
    dispositions = tuple(attempt_coefficient_closure(by_id[value])
                         for value in visited_ids)
    cumulative = prefix_rows + dispositions
    cursor = None if end == len(order) else _cursor(order, end, cumulative)
    return CoefficientCampaign(
        order, start, visited_ids, dispositions, cursor,
    )


__all__ = [
    "CoefficientCampaign", "CoefficientCursor", "CoefficientDiscoveryPoint",
    "CoefficientDisposition", "FixedLocusAnalysis", "FixedLocusCell",
    "MAX_COEFFICIENT_QUERIES", "NonlinearFiberHandoff",
    "NonlinearSlotFiber", "Plan18CoefficientError",
    "Plan18CoefficientRequest", "TargetCoefficientPoint",
    "analyze_fixed_locus", "attempt_coefficient_closure",
    "coefficient_campaign", "coefficient_request",
    "nonlinear_fiber_handoff", "verify_target_point",
]
