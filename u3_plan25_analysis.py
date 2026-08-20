#!/usr/bin/env python3
"""Semantic frontier and the single Plan-26 decision for Plan 25.

This module deliberately has no per-attempt address or certificate layer.
It consumes the literal outcomes of :mod:`u3_plan25_attempts`, compares only
outcomes in the same exact semantic fiber, preserves every tie, and evaluates
the P--F ladder in the order frozen by ``plan-25.md``.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, fields, is_dataclass
from typing import Iterable, Mapping, Sequence


DECISIONS = ("P", "A", "B", "C", "D", "E", "F")

PLAN26_RECOMMENDATIONS = {
    "P": (
        "Resume at the inclusive first-unvisited semantic attempt without "
        "changing the alphabet or replay rules."
    ),
    "A": (
        "Ground only the complete co-minimal conditional suffix family, "
        "keeping the original entrance hole formal."
    ),
    "B": (
        "Audit owner decoration on exactly the new signed-K4 span while "
        "preserving tensor equations, protected ports, and causal lineage."
    ),
    "C": (
        "Solve the complete tied finite continuation interface without "
        "adding an entrance or service layer."
    ),
    "D": (
        "Classify the complete finite noncausal protected-port obstruction "
        "family before adding services or changing decorations."
    ),
    "E": (
        "Target the one complete tied exact effect-complement charge with a "
        "bounded interface extension."
    ),
    "F": (
        "Plan 26 -- Ground the fixed d602 formal boundary and replay the "
        "collapsed native K4 face. Exit the exact-service complement alphabet; "
        "freeze the literal d602 witness, 12 native chart/mode contexts, R2, "
        "charts, repair, owners/resources, and both K4 faces. Enumerate every "
        "affine signing class and orientation in the already-sized minimum "
        "target-incident embedded-U2 weight-three shell for d602, with at most "
        "one inherited connector for its companions or R2. Retain all inputs, "
        "cooutputs, owners, resources, collisions, and causal edges. For each "
        "source-ready grounding, replay T+R2 -> X -> chart -> repair while "
        "leaving protected m untouched; keep the expanded face only as its "
        "tensor-equality and owner-no-go control. Stop with a coordinate-valid "
        "collapsed normal form, the complete smallest supplier residual, or a "
        "proof that the fixed minimum shell has no applicable grounding. Add "
        "no post-hoc witness, second new atom, weight-four/overlap widening, "
        "owner transfer, recursive grammar, or generic search."
    ),
}

KNOWN_K4_ALIASES = frozenset({
    "known_relation", "signed_inverse", "known_k4_whiskering",
    "known_k4_expanded", "absorbed_known_alias",
})
NEW_PRESENTATIONS = frozenset({
    "same_tensor_new_typed_presentation",
    "new_external_normal_form_candidate",
})
CONTINUATION_FAILURES = frozenset({"suffix", "repair", "continuation"})
NONCAUSAL_FAILURES = frozenset({
    "exact_witness", "protected_multiplicity", "earliest_restoration",
    "lineage",
})
BOUNDED_FAILURES = frozenset({
    "source", "context", "collision", "resource", "capacity",
})


class Plan25AnalysisError(ValueError):
    """The semantic frontier or P--F decision is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan25AnalysisError(message)


def _field(value: object, name: str, default: object = None) -> object:
    if isinstance(value, Mapping):
        return value.get(name, default)
    return getattr(value, name, default)


def _root(value: object) -> tuple[object, object, object]:
    root = _field(value, "root", value)
    return (
        _field(root, "consumer_operation_id"),
        _field(root, "chart_operation_id"),
        _field(root, "mode"),
    )


def _freeze(value: object) -> object:
    """Make a semantic value hashable without inventing an opaque identity."""

    if value is None or isinstance(value, (str, int, bool, float, bytes)):
        return value
    if isinstance(value, Mapping):
        return tuple(sorted((str(key), _freeze(item))
                            for key, item in value.items()))
    if isinstance(value, (tuple, list, set, frozenset)):
        rows = tuple(_freeze(row) for row in value)
        return tuple(sorted(rows, key=repr)) if isinstance(
            value, (set, frozenset)
        ) else rows
    if hasattr(value, "term_sha256"):
        return (
            _field(value, "term_sha256"), _field(value, "column"),
            _freeze(_field(value, "entries")),
            _freeze(_field(value, "factors")),
        )
    if (hasattr(value, "consumer_operation_id")
            and hasattr(value, "chart_operation_id")
            and hasattr(value, "mode")):
        return _root(value)
    if is_dataclass(value):
        return tuple(
            (row.name, _freeze(getattr(value, row.name)))
            for row in fields(value)
            if row.compare
        )
    method = getattr(value, "to_data", None)
    if method is not None:
        return _freeze(method())
    _require(False, f"semantic value {type(value).__name__} is not frozen")
    raise AssertionError


def _cost(value: object) -> tuple[int, ...] | None:
    raw = _field(value, "cost7", _field(value, "cost_vector"))
    if not isinstance(raw, (tuple, list)):
        return None
    result = tuple(raw)
    if len(result) != 7 or not all(type(row) is int and row >= 0
                                    for row in result):
        return None
    return result


def _charge(value: object) -> object | None:
    row = _field(value, "failure_charge")
    return None if row is None else _freeze(row)


def semantic_type_key(value: object) -> tuple[object, ...] | None:
    """Return the exact fiber in which Pareto comparison is meaningful."""

    effect = _field(value, "typed_effect")
    cost = _cost(value)
    failure = _field(value, "failure_class")
    charge = _charge(value)
    if effect is None or cost is None or (failure is not None and charge is None):
        return None
    return (
        _root(value), _freeze(effect), failure, charge,
        bool(_field(value, "effect_compatible", False)),
        bool(_field(value, "algebraic_complement", False)),
        bool(_field(value, "exact_witness_restored", False)),
        bool(_field(value, "directed_lineage_valid", False)),
        bool(_field(value, "nonowner_context_tail_repair_valid", False)),
        bool(_field(value, "inherited_owner_tuple_equal", False)),
        bool(_field(value, "coordinate_success", False)),
        tuple(_field(value, "excess_owners", ())),
        _field(value, "presentation_kind", "paired_collapsed_k4"
               if _field(value, "classification") == "known_k4_collapsed"
               else "nonnative"),
        _field(value, "alias_class", _field(value, "classification",
                                             "not_compared")),
        _freeze(_field(value, "expanded_terminal_owner_counter")),
        _freeze(_field(value, "collapsed_terminal_owner_counter")),
        _field(value, "inherited_owner_agreement"),
    )


def typed_co_minimal_frontier(values: Sequence[object]) -> tuple[object, ...]:
    """Keep every undominated semantic row; unknown types remain incomparable."""

    rows = tuple(values)
    # The live atlas has thousands of literal realizations but only small
    # exact comparison fibers.  Freeze each semantic type once and solve the
    # seven-coordinate Pareto problem inside that fiber; a global quadratic
    # comparison would repeatedly traverse full witness/charge payloads.
    typed: dict[tuple[object, ...], list[tuple[int, ...]]] = {}
    row_types: list[tuple[object, ...] | None] = []
    row_costs: list[tuple[int, ...] | None] = []
    for row in rows:
        key, cost = semantic_type_key(row), _cost(row)
        row_types.append(key)
        row_costs.append(cost)
        if key is not None and cost is not None:
            typed.setdefault(key, []).append(cost)

    minimal: dict[tuple[object, ...], frozenset[tuple[int, ...]]] = {}
    for key, costs in typed.items():
        frontier: list[tuple[int, ...]] = []
        for cost in dict.fromkeys(costs):
            if any(
                all(left <= right for left, right in zip(other, cost))
                and any(left < right for left, right in zip(other, cost))
                for other in frontier
            ):
                continue
            frontier = [
                other for other in frontier
                if not (
                    all(left <= right
                        for left, right in zip(cost, other))
                    and any(left < right
                            for left, right in zip(cost, other))
                )
            ]
            frontier.append(cost)
        minimal[key] = frozenset(frontier)

    return tuple(
        row for row, key, cost in zip(rows, row_types, row_costs, strict=True)
        if key is None or cost is None or cost in minimal[key]
    )


def _coordinate(value: object) -> bool:
    return bool(
        _field(value, "coordinate_success", False)
        or (
            _field(value, "exact_witness_restored", False)
            and _field(value, "directed_lineage_valid", False)
            and _field(value, "nonowner_context_tail_repair_valid", False)
            and _field(value, "inherited_owner_tuple_equal", False)
        )
    )


def _owner_only_new(value: object) -> bool:
    alias = _field(value, "alias_class", "not_compared")
    pair = _field(value, "paired_collapsed")
    pair_class = _field(pair, "classification") if pair is not None else None
    return bool(
        _field(value, "exact_witness_restored", False)
        and _field(value, "directed_lineage_valid", False)
        and _field(value, "nonowner_context_tail_repair_valid", False)
        and not _field(value, "inherited_owner_tuple_equal", False)
        and (alias not in KNOWN_K4_ALIASES or pair_class in NEW_PRESENTATIONS)
    )


def _known_owner_shadow_disposed(value: object) -> bool:
    return bool(
        _field(value, "exact_witness_restored", False)
        and _field(value, "directed_lineage_valid", False)
        and _field(value, "nonowner_context_tail_repair_valid", False)
        and not _field(value, "inherited_owner_tuple_equal", False)
        and _field(value, "alias_class") in KNOWN_K4_ALIASES
        and _field(value, "paired_collapsed") is not None
    )


@dataclass(frozen=True, slots=True)
class Plan26Decision:
    code: str
    recommendation: str
    retained: tuple[object, ...]

    def __post_init__(self) -> None:
        _require(
            self.code in DECISIONS
            and self.recommendation == PLAN26_RECOMMENDATIONS[self.code]
            and bool(self.retained),
            "decision lost its unique recommendation or retained frontier",
        )

    def to_data(self) -> dict[str, object]:
        failures = Counter(str(_field(row, "failure_class", "none"))
                           for row in self.retained)
        presentations = Counter(str(_field(
            row, "presentation_kind", _field(row, "classification", "unknown")
        )) for row in self.retained)
        return {
            "decision": self.code,
            "recommendation": self.recommendation,
            "exactly_one_recommendation": True,
            "retained_frontier_count": len(self.retained),
            "retained_failure_histogram": dict(sorted(failures.items())),
            "retained_presentation_histogram": dict(
                sorted(presentations.items())
            ),
        }


def decide_plan26(
    outcomes: Sequence[object], *, complete: bool,
) -> Plan26Decision:
    """Evaluate the first applicable branch of the total P--F ladder."""

    rows = tuple(outcomes)
    _require(bool(rows), "decision has no scientific outcomes")
    if not complete:
        return Plan26Decision("P", PLAN26_RECOMMENDATIONS["P"], rows)

    coordinate = typed_co_minimal_frontier(tuple(
        row for row in rows if _coordinate(row)
    ))
    if coordinate:
        return Plan26Decision("A", PLAN26_RECOMMENDATIONS["A"], coordinate)

    owner = typed_co_minimal_frontier(tuple(
        row for row in rows if _owner_only_new(row)
    ))
    if owner:
        return Plan26Decision("B", PLAN26_RECOMMENDATIONS["B"], owner)

    unresolved = tuple(
        row for row in rows if not _known_owner_shadow_disposed(row)
    )
    frontier = typed_co_minimal_frontier(unresolved)
    _require(bool(frontier), "complete decision has an empty frontier")

    if (
        any(
            _field(row, "exact_witness_restored", False)
            and _field(row, "directed_lineage_valid", False)
            for row in frontier
        )
        and all(
            _field(row, "failure_class") in CONTINUATION_FAILURES
            for row in frontier
        )
    ):
        return Plan26Decision("C", PLAN26_RECOMMENDATIONS["C"], frontier)

    if all(
        _field(row, "failure_class") in NONCAUSAL_FAILURES
        and _field(row, "algebraic_complement", False)
        for row in frontier
    ):
        return Plan26Decision("D", PLAN26_RECOMMENDATIONS["D"], frontier)

    if all(
        _field(row, "failure_class") in BOUNDED_FAILURES
        and _field(row, "effect_compatible", False)
        for row in frontier
    ):
        charges = {
            (_field(row, "failure_class"), _charge(row)) for row in frontier
        }
        if len(charges) == 1 and next(iter(charges))[1] is not None:
            return Plan26Decision("E", PLAN26_RECOMMENDATIONS["E"], frontier)

    return Plan26Decision("F", PLAN26_RECOMMENDATIONS["F"], frontier)


@dataclass(frozen=True, slots=True)
class AnalysisAtlas:
    coverage: tuple[int, int, int, int]
    complete: bool
    outcomes: tuple[object, ...]
    frontier: tuple[object, ...]
    decision: Plan26Decision

    def __post_init__(self) -> None:
        _require(
            len(self.coverage) == 4
            and all(type(row) is int and row >= 0 for row in self.coverage)
            and self.coverage[0] + self.coverage[1] + self.coverage[2]
            == self.coverage[3]
            and type(self.complete) is bool
            and bool(self.outcomes)
            and self.frontier == typed_co_minimal_frontier(self.outcomes)
            and self.decision == decide_plan26(
                self.outcomes, complete=self.complete
            ),
            "analysis changed coverage, frontier, or decision",
        )

    def to_data(self) -> dict[str, object]:
        failures = Counter(str(_field(row, "failure_class", "none"))
                           for row in self.outcomes)
        statuses = Counter(str(_field(row, "status", "unknown"))
                          for row in self.outcomes)
        aliases = Counter(str(_field(
            row, "alias_class", _field(row, "classification", "not_compared")
        )) for row in self.outcomes)
        predicates = {
            name: sum(bool(_field(row, name, False)) for row in self.outcomes)
            for name in (
                "effect_compatible", "algebraic_complement",
                "exact_witness_restored", "directed_lineage_valid",
                "nonowner_context_tail_repair_valid",
                "inherited_owner_tuple_equal", "coordinate_success",
                "exact_729_replay", "original_protected_m_untouched",
            )
        }
        owner_agreement = Counter(str(_field(
            row, "inherited_owner_agreement", "not_applicable"
        )) for row in self.outcomes)
        frontier_failures = Counter(str(_field(
            row, "failure_class", "none"
        )) for row in self.frontier)
        frontier_statuses = Counter(str(_field(row, "status", "unknown"))
                                    for row in self.frontier)
        frontier_aliases = Counter(str(_field(
            row, "alias_class", _field(row, "classification", "not_compared")
        )) for row in self.frontier)
        return {
            "schema": "plan25_semantic_analysis_v1",
            "coverage": {
                "identity_logical_rows": self.coverage[0],
                "ready_logical_pairs": self.coverage[1],
                "all_seam_source_absence_exclusions": self.coverage[2],
                "logical_rows": self.coverage[3],
            },
            "complete": self.complete,
            "scientific_outcome_count": len(self.outcomes),
            "co_minimal_frontier_count": len(self.frontier),
            "failure_histogram": dict(sorted(failures.items())),
            "status_histogram": dict(sorted(statuses.items())),
            "alias_histogram": dict(sorted(aliases.items())),
            "predicate_counts": predicates,
            "owner_agreement_histogram": dict(sorted(owner_agreement.items())),
            "frontier_failure_histogram": dict(
                sorted(frontier_failures.items())
            ),
            "frontier_status_histogram": dict(
                sorted(frontier_statuses.items())
            ),
            "frontier_alias_histogram": dict(
                sorted(frontier_aliases.items())
            ),
            "decision": self.decision.to_data(),
        }


def compile_analysis_atlas(attempt_atlas: object) -> AnalysisAtlas:
    """Compile compact steering directly from the semantic AttemptAtlas."""

    coverage = tuple(_field(attempt_atlas, "coverage_tuple", ()))
    outcomes = tuple(_field(attempt_atlas, "scientific_outcomes", ()))
    complete = bool(_field(attempt_atlas, "complete", False))
    frontier = typed_co_minimal_frontier(outcomes)
    decision = decide_plan26(outcomes, complete=complete)
    return AnalysisAtlas(
        coverage, complete, outcomes, frontier, decision,
    )


def analysis_report(attempt_atlas: object) -> dict[str, object]:
    return compile_analysis_atlas(attempt_atlas).to_data()


__all__ = [
    "AnalysisAtlas", "BOUNDED_FAILURES", "CONTINUATION_FAILURES",
    "DECISIONS", "KNOWN_K4_ALIASES", "NONCAUSAL_FAILURES",
    "PLAN26_RECOMMENDATIONS", "Plan25AnalysisError", "Plan26Decision",
    "analysis_report", "compile_analysis_atlas", "decide_plan26",
    "semantic_type_key", "typed_co_minimal_frontier",
]
