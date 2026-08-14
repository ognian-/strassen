#!/usr/bin/env python3
"""Exact one-boundary atlas and signed three-leaf skeleton for Plan 21."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
import hashlib
import json
from typing import Iterable, Mapping, Sequence

from plan14_records import SparseEntries, add_sparse, negate_sparse
from plan21_fixture_data import (
    SOURCE_FUTURE_ID,
    TARGET_BOUNDARY,
    TARGET_GRAMMAR_ROW_PREFIX,
    T_COLUMN,
    replay_named_source,
)
from plan21_records import (
    BoundaryClassRow,
    BoundaryComparison,
    BoundaryPresentation,
    ExternalNormalForm,
    Plan21RecordError,
    SignedBoundaryCensus,
    SignedBoundaryEquation,
    TermKey,
    WitnessOperand,
    canonical_term_multiset,
    term_data,
    valid_id,
)
from u3_branch import stable_digest
from u3_plan15_grammar import GrammarProduction, compile_grammar


EXPECTED_OPEN_PRESENTATIONS = 8_946
EXPECTED_BOUNDARY_CLASSES = 531
EXPECTED_TARGET_PRESENTATIONS = 35
EXPECTED_TARGET_COMPARISONS = 595
EXPECTED_TARGET_RELATIVE_COMPARISONS = 34
EXPECTED_TARGET_GOAL_PAIR = (266, 374)
TARGET_GRAMMAR_ROW_ID = (
    "14319a4d7e937394759ce545facf617093f9d7f527f18179c6f85b6ce2969c14"
)
PRIMITIVE_GRAMMAR_ROW_ID = (
    "05a782bc96a1db947971daa68f82a9ea99b55100e3703183e048539a2d62bad1"
)


class Plan21BoundaryError(ValueError):
    """The inherited open fiber or its exact differences changed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan21BoundaryError(message)


def _operand(term: object) -> WitnessOperand:
    """Resolve one inherited canonical factor gauge to an exact operand."""

    from u3_plan15_grammar import actual_term_key

    key = actual_term_key(term)  # type: ignore[arg-type]
    factors = tuple(tuple(row) for row in getattr(term, "factors"))
    return WitnessOperand.create(key, factors)  # type: ignore[arg-type]


def _presentation(row: GrammarProduction) -> BoundaryPresentation:
    required = tuple(sorted(
        (_operand(term) for term in row.terms
         if term.presentation_sign == -1),
        key=lambda value: (value.term_key, value.witness_id),
    ))
    produced = tuple(sorted(
        (_operand(term) for term in row.terms
         if term.presentation_sign == 1),
        key=lambda value: (value.term_key, value.witness_id),
    ))
    _require(row.goal_pair is not None,
             "an open grammar row lost its exact goal pair")
    return BoundaryPresentation.create(
        row.production_id, row.kind, row.boundary_entries, row.goal_pair,
        required, produced, tuple(sorted(set(row.provenance_ids))),
    )


def _cancel_external(
    required: Iterable[WitnessOperand], produced: Iterable[WitnessOperand],
) -> tuple[tuple[WitnessOperand, ...], tuple[WitnessOperand, ...]]:
    """Cancel identical resolved operands with full multiset semantics."""

    left: dict[WitnessOperand, int] = Counter(required)
    right: dict[WitnessOperand, int] = Counter(produced)
    for operand in sorted(set(left) & set(right), key=lambda row: (
        row.term_key, row.witness_id,
    )):
        count = min(left[operand], right[operand])
        left[operand] -= count
        right[operand] -= count
        if not left[operand]:
            del left[operand]
        if not right[operand]:
            del right[operand]
    left_rows = tuple(sorted(
        (row for row, count in left.items() for _ in range(count)),
        key=lambda row: (row.term_key, row.witness_id),
    ))
    right_rows = tuple(sorted(
        (row for row, count in right.items() for _ in range(count)),
        key=lambda row: (row.term_key, row.witness_id),
    ))
    return left_rows, right_rows


def external_difference(
    positive: BoundaryPresentation,
    negative: BoundaryPresentation,
    *, zero_step_ids: tuple[str, ...] = (),
) -> ExternalNormalForm:
    """Return ``positive - negative`` as one reduced external equality."""

    _require(positive.boundary_entries == negative.boundary_entries,
             "same-boundary subtraction received unequal boundaries")
    required, produced = _cancel_external(
        positive.required_operands + negative.produced_operands,
        positive.produced_operands + negative.required_operands,
    )
    leaves = tuple(sorted((
        (positive.presentation_id, 1),
        (negative.presentation_id, -1),
    )))
    payload = {
        "schema": "plan21_external_normal_form_v1",
        "boundary": [],
        "required": [row.to_data() for row in required],
        "produced": [row.to_data() for row in produced],
        "leaf_orientations": [[row, sign] for row, sign in leaves],
        "zero_step_ids": list(zero_step_ids),
    }
    return ExternalNormalForm(
        (), required, produced, leaves, zero_step_ids, stable_digest(payload),
    )


def reverse_normal_form(value: ExternalNormalForm) -> ExternalNormalForm:
    leaves = tuple(sorted((row, -sign)
                          for row, sign in value.leaf_orientations))
    payload = {
        "schema": "plan21_external_normal_form_v1",
        "boundary": [list(row) for row in negate_sparse(value.boundary_entries)],
        "required": [row.to_data() for row in value.produced_operands],
        "produced": [row.to_data() for row in value.required_operands],
        "leaf_orientations": [[row, sign] for row, sign in leaves],
        "zero_step_ids": list(value.zero_step_ids),
    }
    return ExternalNormalForm(
        negate_sparse(value.boundary_entries), value.produced_operands,
        value.required_operands, leaves, value.zero_step_ids,
        stable_digest(payload),
    )


OperandSideKey = tuple[
    tuple[WitnessOperand, ...], tuple[WitnessOperand, ...]
]


def _operand_side_key(
    required: Sequence[WitnessOperand],
    produced: Sequence[WitnessOperand],
) -> OperandSideKey:
    """Key an arrow by resolved factors, not merely by its tensor sum.

    Two different factor gauges can expand to the same ``TermKey``.  Such
    presentations are equal as tensors but are not interchangeable literal
    chart substitutions.  Alias lookup therefore retains the full resolved
    operand witnesses all the way to the novelty disposition.
    """

    order = lambda row: (row.term_key, row.witness_id)
    return tuple(sorted(required, key=order)), tuple(sorted(produced, key=order))


def _resolved_operand(value: object) -> WitnessOperand:
    if type(value) is WitnessOperand:
        return value  # type: ignore[return-value]
    if hasattr(value, "presentation_sign"):
        return _operand(value)
    term_key = getattr(value, "term_key", None)
    factors = getattr(value, "factors", None)
    _require(term_key is not None and factors is not None,
             "alias operation omitted a resolved factor witness")
    return WitnessOperand.create(
        term_key, tuple(tuple(row) for row in factors),
    )


def _base_alias_index(
    grammar_rows: Sequence[GrammarProduction],
    extra_alias_operations: Sequence[object],
) -> Mapping[OperandSideKey, tuple[str, ...]]:
    aliases: dict[OperandSideKey, set[str]] = defaultdict(set)
    for row in grammar_rows:
        if row.boundary_entries:
            continue
        required = tuple(_operand(term) for term in row.terms
                         if term.presentation_sign == -1)
        produced = tuple(_operand(term) for term in row.terms
                         if term.presentation_sign == 1)
        aliases[_operand_side_key(required, produced)].add(row.production_id)

    # The compact Plan-18 fixture is a fast literal source for all 516
    # directed relations and all 138 mathematical forward terminal arrows.
    from u3_plan18_terminals import compile_terminal_atlas

    terminal_atlas = compile_terminal_atlas()
    for row in terminal_atlas.directed_relations:
        aliases[_operand_side_key(
            tuple(_resolved_operand(term) for term in row.required_terms),
            tuple(_resolved_operand(term) for term in row.produced_terms),
        )].add(row.directed_id)
    for row in terminal_atlas.terminals:
        aliases[_operand_side_key(
            (_resolved_operand(row.seed_term),),
            tuple(_resolved_operand(term) for term in row.endpoint_terms),
        )].add(row.terminal_id)

    for row in extra_alias_operations:
        operation_id = getattr(
            row, "production_id",
            getattr(row, "operation_id", getattr(row, "directed_id", None)),
        )
        required = tuple(getattr(row, "required_terms"))
        produced = tuple(getattr(row, "produced_terms"))
        _require(valid_id(operation_id),
                 "extra alias operation has no stable exact ID")
        aliases[_operand_side_key(
            tuple(_resolved_operand(term) for term in required),
            tuple(_resolved_operand(term) for term in produced),
        )].add(operation_id)
    return {key: tuple(sorted(value)) for key, value in aliases.items()}


def _live_term_set(live_terms: Sequence[TermKey] | None) -> tuple[TermKey, ...]:
    if live_terms is None:
        state = replay_named_source()
        live_terms = tuple(row.term_key for row in state.terms)
    return canonical_term_multiset(tuple(sorted(live_terms)))


def _boundary_id(boundary: SparseEntries) -> str:
    return stable_digest({
        "schema": "plan21_boundary_class_key_v1",
        "boundary": [list(row) for row in boundary],
    })


def _boundary_class(
    boundary: SparseEntries, presentation_ids: Sequence[str],
) -> BoundaryClassRow:
    boundary_id = _boundary_id(boundary)
    ids = tuple(sorted(set(presentation_ids)))
    payload = {
        "schema": "plan21_boundary_class_row_v1",
        "boundary_id": boundary_id,
        "boundary": [list(row) for row in boundary],
        "presentation_ids": list(ids),
    }
    return BoundaryClassRow(
        boundary_id, boundary, ids, stable_digest(payload),
    )


def _comparison(
    left: BoundaryPresentation,
    right: BoundaryPresentation,
    *, target: BoundaryPresentation,
    live: set[TermKey],
    aliases: Mapping[OperandSideKey, tuple[str, ...]],
) -> BoundaryComparison:
    _require(left.presentation_id < right.presentation_id,
             "comparison pair is not in canonical order")
    normal = external_difference(left, right)
    target_relative = target.presentation_id in {
        left.presentation_id, right.presentation_id,
    }
    target_normal = None
    missing: tuple[TermKey, ...] = ()
    alias_ids: tuple[str, ...] = ()
    disposition = "not_target_relative"
    if target_relative:
        other = right if left.presentation_id == target.presentation_id else left
        target_normal = external_difference(target, other)
        missing = tuple(sorted(set(target_normal.required_terms) - live))
        alias_ids = aliases.get(_operand_side_key(
            target_normal.required_operands, target_normal.produced_operands,
        ), ())
        if target_normal.identity:
            disposition = "identity"
        elif not missing:
            disposition = "source_ready"
        elif len(missing) == 1:
            disposition = "one_source_hole"
        else:
            disposition = "multiple_source_holes"
    payload = {
        "schema": "plan21_same_boundary_comparison_v1",
        "left": left.presentation_id,
        "right": right.presentation_id,
        "normal_form": normal.to_data(),
        "target_relative": target_relative,
        "target_normal_form": (
            None if target_normal is None else target_normal.to_data()
        ),
        "missing_required_terms": [term_data(row) for row in missing],
        "alias_operation_ids": list(alias_ids),
        "disposition": disposition,
    }
    return BoundaryComparison(
        left.presentation_id, right.presentation_id, normal,
        target_relative, target_normal, missing, alias_ids, disposition,
        stable_digest(payload),
    )


def _signed_boundary_census(
    classes: Sequence[BoundaryClassRow],
) -> SignedBoundaryCensus:
    """Exhaust ``b+s1*b1+s2*b2=0`` before expanding variants."""

    target = TARGET_BOUNDARY
    hasher = hashlib.sha256()
    solutions: list[SignedBoundaryEquation] = []
    algebraic = 0
    trivial = 0
    scheduled = 0
    ordered = tuple(sorted(classes, key=lambda row: row.boundary_id))
    for first_index, first in enumerate(ordered):
        for second in ordered[first_index:]:
            for first_sign in (-1, 1):
                for second_sign in (-1, 1):
                    payload = (
                        first.boundary_id, first_sign,
                        second.boundary_id, second_sign,
                    )
                    encoded = json.dumps(
                        payload, separators=(",", ":"), sort_keys=False,
                    ).encode("utf-8")
                    hasher.update(len(encoded).to_bytes(4, "big"))
                    hasher.update(encoded)
                    scheduled += 1
                    value = add_sparse(
                        target,
                        first.boundary_entries if first_sign == 1
                        else negate_sparse(first.boundary_entries),
                        second.boundary_entries if second_sign == 1
                        else negate_sparse(second.boundary_entries),
                    )
                    if value:
                        continue
                    algebraic += 1
                    padded = (
                        first.boundary_id == second.boundary_id
                        and first_sign == -second_sign
                    )
                    if padded:
                        trivial += 1
                        continue
                    equation_payload = {
                        "schema": "plan21_signed_three_leaf_equation_v1",
                        "first": [first.boundary_id, first_sign],
                        "second": [second.boundary_id, second_sign],
                    }
                    solutions.append(SignedBoundaryEquation(
                        first.boundary_id, first_sign,
                        second.boundary_id, second_sign,
                        stable_digest(equation_payload),
                    ))
    solution_tuple = tuple(sorted(solutions, key=lambda row: row.equation_id))
    census_payload = {
        "schema": "plan21_signed_boundary_census_v1",
        "boundary_class_count": len(classes),
        "scheduled_equation_count": scheduled,
        "algebraic_solution_count": algebraic,
        "trivial_inverse_padding_count": trivial,
        "solutions": [row.to_data() for row in solution_tuple],
        "processed_ledger_sha256": hasher.hexdigest(),
    }
    return SignedBoundaryCensus(
        len(classes), scheduled, algebraic, trivial, solution_tuple,
        hasher.hexdigest(), stable_digest(census_payload),
    )


@dataclass(frozen=True, slots=True)
class BoundaryAtlas:
    presentations: tuple[BoundaryPresentation, ...]
    boundary_classes: tuple[BoundaryClassRow, ...]
    target_boundary_id: str
    target_presentation_id: str
    target_presentations: tuple[BoundaryPresentation, ...]
    comparisons: tuple[BoundaryComparison, ...]
    signed_boundary_census: SignedBoundaryCensus
    source_future_id: str
    live_terms: tuple[TermKey, ...]
    atlas_id: str

    def __post_init__(self) -> None:
        _require(
            len(self.presentations) == EXPECTED_OPEN_PRESENTATIONS
            and self.presentations == tuple(sorted(
                self.presentations, key=lambda row: row.presentation_id
            ))
            and len({row.presentation_id for row in self.presentations})
            == EXPECTED_OPEN_PRESENTATIONS,
            "boundary atlas omitted or duplicated an open presentation",
        )
        _require(
            len(self.boundary_classes) == EXPECTED_BOUNDARY_CLASSES
            and self.boundary_classes == tuple(sorted(
                self.boundary_classes, key=lambda row: row.boundary_id
            ))
            and sum(len(row.presentation_ids)
                    for row in self.boundary_classes)
            == EXPECTED_OPEN_PRESENTATIONS,
            "boundary class partition is incomplete",
        )
        _require(
            self.target_boundary_id == _boundary_id(TARGET_BOUNDARY)
            and self.target_presentation_id == TARGET_GRAMMAR_ROW_ID
            and len(self.target_presentations)
            == EXPECTED_TARGET_PRESENTATIONS
            and Counter(row.kind for row in self.target_presentations) == {
                "primitive_open": 1,
                "plan14_open_variant": 32,
                "junction_transport": 2,
            }
            and {row.goal_pair for row in self.target_presentations}
            == {EXPECTED_TARGET_GOAL_PAIR},
            "target boundary fiber changed",
        )
        _require(
            len(self.comparisons) == EXPECTED_TARGET_COMPARISONS
            and len({row.comparison_id for row in self.comparisons})
            == EXPECTED_TARGET_COMPARISONS
            and sum(row.target_relative for row in self.comparisons)
            == EXPECTED_TARGET_RELATIVE_COMPARISONS,
            "target comparison population changed",
        )
        _require(
            type(self.signed_boundary_census) is SignedBoundaryCensus
            and self.source_future_id == SOURCE_FUTURE_ID
            and self.live_terms == tuple(sorted(set(self.live_terms)))
            and len(self.live_terms) == 25,
            "boundary atlas source or signed census is malformed",
        )
        _require(valid_id(self.atlas_id)
                 and self.atlas_id == stable_digest(self._payload()),
                 "boundary atlas ID is stale")

    @property
    def target_relative_comparisons(self) -> tuple[BoundaryComparison, ...]:
        return tuple(row for row in self.comparisons if row.target_relative)

    @property
    def presentation_by_id(self) -> Mapping[str, BoundaryPresentation]:
        return {row.presentation_id: row for row in self.presentations}

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan21_boundary_atlas_v1",
            "presentation_ids": [row.record_id for row in self.presentations],
            "boundary_classes": [row.to_data() for row in self.boundary_classes],
            "target_boundary_id": self.target_boundary_id,
            "target_presentation_id": self.target_presentation_id,
            "target_presentations": [row.record_id
                                     for row in self.target_presentations],
            "comparisons": [row.comparison_id for row in self.comparisons],
            "signed_boundary_census": self.signed_boundary_census.to_data(),
            "source_future_id": self.source_future_id,
            "live_terms": [term_data(row) for row in self.live_terms],
        }

    def to_data(
        self, *, include_open_rows: bool = False,
        include_comparisons: bool = True,
    ) -> dict[str, object]:
        kinds = Counter(row.kind for row in self.presentations)
        dispositions = Counter(
            row.disposition for row in self.target_relative_comparisons
        )
        return {
            "kind": "plan21_exact_target_boundary_atlas",
            "status": "complete",
            "open_presentation_count": len(self.presentations),
            "open_kind_counts": dict(sorted(kinds.items())),
            "boundary_class_count": len(self.boundary_classes),
            "target_boundary_id": self.target_boundary_id,
            "target_presentation_id": self.target_presentation_id,
            "target_presentation_count": len(self.target_presentations),
            "target_kind_counts": dict(sorted(Counter(
                row.kind for row in self.target_presentations
            ).items())),
            "target_goal_pair_histogram": {
                f"{left},{right}": count
                for (left, right), count in sorted(Counter(
                    row.goal_pair for row in self.target_presentations
                ).items())
            },
            "comparison_count": len(self.comparisons),
            "target_relative_comparison_count": len(
                self.target_relative_comparisons
            ),
            "target_disposition_counts": dict(sorted(dispositions.items())),
            "signed_boundary_census": self.signed_boundary_census.to_data(),
            "source_future_id": self.source_future_id,
            "open_rows": ([row.to_data() for row in self.presentations]
                          if include_open_rows else []),
            "boundary_classes": [row.to_data() for row in self.boundary_classes],
            "target_presentations": [row.to_data()
                                     for row in self.target_presentations],
            "comparisons": ([row.to_data() for row in self.comparisons]
                            if include_comparisons else []),
            "atlas_id": self.atlas_id,
        }


@lru_cache(maxsize=4)
def compile_boundary_atlas(
    *, live_terms: Sequence[TermKey] | None = None,
    extra_alias_operations: Sequence[object] = (),
) -> BoundaryAtlas:
    """Rebuild the complete 8,946/531/35/595 target-boundary atlas."""

    grammar = compile_grammar()
    open_rows = tuple(row for row in grammar.productions
                      if row.boundary_entries)
    _require(len(open_rows) == EXPECTED_OPEN_PRESENTATIONS,
             "inherited grammar open population changed")
    presentations = tuple(sorted(
        (_presentation(row) for row in open_rows),
        key=lambda row: row.presentation_id,
    ))
    groups: dict[SparseEntries, list[str]] = defaultdict(list)
    for row in presentations:
        groups[row.boundary_entries].append(row.presentation_id)
    classes = tuple(sorted(
        (_boundary_class(boundary, ids) for boundary, ids in groups.items()),
        key=lambda row: row.boundary_id,
    ))
    _require(len(classes) == EXPECTED_BOUNDARY_CLASSES,
             "inherited open rows no longer occupy 531 boundary classes")
    target_rows = tuple(row for row in presentations
                        if row.boundary_entries == TARGET_BOUNDARY)
    _require(len(target_rows) == EXPECTED_TARGET_PRESENTATIONS,
             "target boundary no longer has 35 presentations")
    target = next((row for row in target_rows
                   if row.presentation_id == TARGET_GRAMMAR_ROW_ID), None)
    _require(target is not None
             and target.presentation_id.startswith(TARGET_GRAMMAR_ROW_PREFIX)
             and any(row.column == T_COLUMN
                     for row in target.produced_operands),
             "target transport grammar row is absent or changed")
    live = _live_term_set(live_terms)
    aliases = _base_alias_index(grammar.productions, extra_alias_operations)
    comparisons = []
    for left_index, left in enumerate(target_rows):
        for right in target_rows[left_index + 1:]:
            comparisons.append(_comparison(
                left, right, target=target, live=set(live), aliases=aliases,
            ))
    comparison_tuple = tuple(sorted(
        comparisons, key=lambda row: (row.left_presentation_id,
                                      row.right_presentation_id),
    ))
    signed = _signed_boundary_census(classes)
    target_boundary_id = _boundary_id(TARGET_BOUNDARY)
    payload = {
        "schema": "plan21_boundary_atlas_v1",
        "presentation_ids": [row.record_id for row in presentations],
        "boundary_classes": [row.to_data() for row in classes],
        "target_boundary_id": target_boundary_id,
        "target_presentation_id": target.presentation_id,
        "target_presentations": [row.record_id for row in target_rows],
        "comparisons": [row.comparison_id for row in comparison_tuple],
        "signed_boundary_census": signed.to_data(),
        "source_future_id": SOURCE_FUTURE_ID,
        "live_terms": [term_data(row) for row in live],
    }
    atlas = BoundaryAtlas(
        presentations, classes, target_boundary_id, target.presentation_id,
        target_rows, comparison_tuple, signed, SOURCE_FUTURE_ID, live,
        stable_digest(payload),
    )
    target_comparisons = atlas.target_relative_comparisons
    _require(
        Counter(row.disposition for row in target_comparisons)[
            "one_source_hole"
        ] == 1
        and next(row for row in target_comparisons
                 if row.disposition == "one_source_hole")
        .missing_required_terms[0][0] == 61_213,
        "target-relative fiber lost its unique A one-source hole",
    )
    return atlas


def boundary_atlas_report() -> dict[str, object]:
    return compile_boundary_atlas().to_data(
        include_open_rows=False, include_comparisons=False,
    )


__all__ = [
    "BoundaryAtlas", "EXPECTED_BOUNDARY_CLASSES",
    "EXPECTED_OPEN_PRESENTATIONS", "EXPECTED_TARGET_COMPARISONS",
    "EXPECTED_TARGET_GOAL_PAIR",
    "EXPECTED_TARGET_PRESENTATIONS", "EXPECTED_TARGET_RELATIVE_COMPARISONS",
    "PRIMITIVE_GRAMMAR_ROW_ID", "Plan21BoundaryError",
    "TARGET_GRAMMAR_ROW_ID", "boundary_atlas_report",
    "compile_boundary_atlas", "external_difference", "reverse_normal_form",
]
