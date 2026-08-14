#!/usr/bin/env python3
"""Strict records for Plan 21's one-boundary constructor chart.

The records deliberately distinguish an exact relative presentation from a
zero-boundary external equality and from an equality which has passed the
named coordinate context.  Digests index literal payloads; they never replace
the factors, signed terms, schedule, or cursor checkpoint that they bind.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Sequence

from exact_linalg import Z
from plan14_records import (
    FactorVectors,
    SparseEntries,
    add_sparse,
    flatten_tensor_entries,
    negate_sparse,
)
from tensor_scheme import MatrixFormat, RankOneTerm
from u3_branch import stable_digest


TermKey = tuple[int, SparseEntries]
PLAN21_RECORD_SCHEMA_VERSION = 1


class Plan21RecordError(ValueError):
    """A Plan-21 witness, chart item, or cursor is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan21RecordError(message)


def valid_id(value: object) -> bool:
    return (
        type(value) is str
        and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def canonical_expanding_factors(factors: FactorVectors) -> FactorVectors:
    """Choose one gauge representative which still expands to the tensor.

    Positive-leading normalization extracts the product of the three old
    leading signs.  When that product is negative, we put the sign back on
    the first factor.  Thus equal gauge classes acquire one literal factor
    triple without changing the signed tensor represented by the operand.
    """

    _require(
        type(factors) is tuple
        and len(factors) == 3
        and all(type(row) is tuple and len(row) == 9 and any(row)
                and all(type(value) is int for value in row)
                for row in factors),
        "factor witness is malformed",
    )
    leading_signs = []
    for row in factors:
        leading = next(value for value in row if value)
        _require(leading in {-1, 1},
                 "factor witness has a non-unit leading coefficient")
        leading_signs.append(leading)
    rows = tuple(
        tuple(sign * value for value in row)
        for sign, row in zip(leading_signs, factors)
    )
    if leading_signs[0] * leading_signs[1] * leading_signs[2] == -1:
        rows = (tuple(-value for value in rows[0]), rows[1], rows[2])
    return rows  # type: ignore[return-value]


def canonical_sparse(value: object, label: str = "sparse entries") -> SparseEntries:
    _require(type(value) in {tuple, list}, f"{label} is not an array")
    rows = tuple(tuple(row) for row in value)
    _require(
        rows == tuple(sorted(rows))
        and len({row[0] for row in rows}) == len(rows)
        and all(
            type(cell) is int
            and 0 <= cell < 729
            and type(coefficient) is int
            and coefficient != 0
            for cell, coefficient in rows
        ),
        f"{label} is noncanonical",
    )
    return rows  # type: ignore[return-value]


def canonical_term(value: object, label: str = "term") -> TermKey:
    _require(type(value) in {tuple, list} and len(value) == 2,
             f"{label} is malformed")
    column, entries = value
    _require(type(column) is int and 0 <= column < 91_125,
             f"{label} column is outside the U3 dictionary")
    return column, canonical_sparse(entries, f"{label} entries")


def canonical_term_multiset(
    values: Sequence[TermKey], *, allow_empty: bool = False,
) -> tuple[TermKey, ...]:
    rows = tuple(canonical_term(row) for row in values)
    _require((allow_empty or bool(rows)) and rows == tuple(sorted(rows)),
             "term multiset is empty or noncanonical")
    return rows


def term_data(value: TermKey) -> list[object]:
    return [value[0], [list(row) for row in value[1]]]


def term_sum(values: Sequence[TermKey]) -> SparseEntries:
    return add_sparse(*(row[1] for row in values))


def side_boundary(
    required: Sequence[TermKey], produced: Sequence[TermKey],
) -> SparseEntries:
    return add_sparse(term_sum(produced), negate_sparse(term_sum(required)))


@dataclass(frozen=True, slots=True)
class WitnessOperand:
    """One resolved exact rank-one operand, independent of arrow side."""

    term_key: TermKey
    factors: FactorVectors
    witness_id: str

    def __post_init__(self) -> None:
        key = canonical_term(self.term_key)
        _require(
            type(self.factors) is tuple
            and len(self.factors) == 3
            and all(
                type(factor) is tuple
                and len(factor) == 9
                and any(factor)
                and all(type(value) is int for value in factor)
                for factor in self.factors
            ),
            "factor witness is malformed",
        )
        _require(self.factors == canonical_expanding_factors(self.factors),
                 "factor witness is outside the resolved gauge class")
        expanded = flatten_tensor_entries(RankOneTerm(
            MatrixFormat(3, 3, 3).tensor_space(Z), self.factors,
        ).expand())
        _require(expanded == key[1],
                 "factor witness does not expand to its exact TermKey")
        payload = {
            "schema": "plan21_witness_operand_v1",
            "term": term_data(key),
            "factors": [list(row) for row in self.factors],
        }
        _require(valid_id(self.witness_id)
                 and self.witness_id == stable_digest(payload),
                 "witness ID does not bind its literal factors")

    @property
    def column(self) -> int:
        return self.term_key[0]

    @classmethod
    def create(cls, term_key: TermKey, factors: FactorVectors) -> "WitnessOperand":
        key = canonical_term(term_key)
        factors = canonical_expanding_factors(factors)
        payload = {
            "schema": "plan21_witness_operand_v1",
            "term": term_data(key),
            "factors": [list(row) for row in factors],
        }
        return cls(key, factors, stable_digest(payload))

    def to_data(self, *, include_factors: bool = True) -> dict[str, object]:
        return {
            "term": term_data(self.term_key),
            "factors": ([list(row) for row in self.factors]
                        if include_factors else []),
            "witness_id": self.witness_id,
        }


def _canonical_operands(
    values: Sequence[WitnessOperand], *, allow_empty: bool = False,
) -> tuple[WitnessOperand, ...]:
    rows = tuple(values)
    _require(
        all(type(row) is WitnessOperand for row in rows)
        and (allow_empty or bool(rows))
        and rows == tuple(sorted(rows, key=lambda row: (
            row.term_key, row.witness_id,
        ))),
        "witness operand multiset is empty or noncanonical",
    )
    by_term: dict[TermKey, str] = {}
    for row in rows:
        old = by_term.setdefault(row.term_key, row.witness_id)
        _require(old == row.witness_id,
                 "one TermKey acquired unresolved factor gauges")
    return rows


@dataclass(frozen=True, slots=True)
class BoundaryPresentation:
    """One inherited open presentation with all literal factor operands."""

    presentation_id: str
    kind: str
    boundary_entries: SparseEntries
    goal_pair: tuple[int, int]
    required_operands: tuple[WitnessOperand, ...]
    produced_operands: tuple[WitnessOperand, ...]
    provenance_ids: tuple[str, ...]
    record_id: str

    def __post_init__(self) -> None:
        boundary = canonical_sparse(self.boundary_entries, "open boundary")
        required = _canonical_operands(self.required_operands)
        produced = _canonical_operands(self.produced_operands)
        _require(
            valid_id(self.presentation_id)
            and self.kind in {
                "primitive_open", "plan14_open_variant",
                "junction_transport",
            }
            and type(self.goal_pair) is tuple
            and len(self.goal_pair) == 2
            and self.goal_pair[0] < self.goal_pair[1]
            and self.provenance_ids
            and self.provenance_ids == tuple(sorted(set(self.provenance_ids))),
            "boundary presentation metadata is malformed",
        )
        _require(
            side_boundary(
                tuple(row.term_key for row in required),
                tuple(row.term_key for row in produced),
            ) == boundary and bool(boundary),
            "boundary presentation does not replay its nonzero boundary",
        )
        _require(valid_id(self.record_id)
                 and self.record_id == stable_digest(self._payload()),
                 "boundary-presentation record ID is stale")

    @property
    def required_terms(self) -> tuple[TermKey, ...]:
        return tuple(row.term_key for row in self.required_operands)

    @property
    def produced_terms(self) -> tuple[TermKey, ...]:
        return tuple(row.term_key for row in self.produced_operands)

    @property
    def source_cost(self) -> int:
        return len(self.required_operands)

    @property
    def target_cost(self) -> int:
        return len(self.produced_operands)

    @property
    def active_columns(self) -> tuple[int, ...]:
        return tuple(sorted({
            row.column
            for row in self.required_operands + self.produced_operands
        }))

    @property
    def context_resource_ids(self) -> tuple[str, ...]:
        """Historical resource/provenance handles for context replay."""

        return self.provenance_ids

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan21_boundary_presentation_v1",
            "presentation_id": self.presentation_id,
            "kind": self.kind,
            "boundary": [list(row) for row in self.boundary_entries],
            "goal_pair": list(self.goal_pair),
            "required": [row.to_data() for row in self.required_operands],
            "produced": [row.to_data() for row in self.produced_operands],
            "provenance_ids": list(self.provenance_ids),
        }

    @classmethod
    def create(
        cls, presentation_id: str, kind: str, boundary_entries: SparseEntries,
        goal_pair: tuple[int, int],
        required_operands: tuple[WitnessOperand, ...],
        produced_operands: tuple[WitnessOperand, ...],
        provenance_ids: tuple[str, ...],
    ) -> "BoundaryPresentation":
        temporary = {
            "schema": "plan21_boundary_presentation_v1",
            "presentation_id": presentation_id,
            "kind": kind,
            "boundary": [list(row) for row in boundary_entries],
            "goal_pair": list(goal_pair),
            "required": [row.to_data() for row in required_operands],
            "produced": [row.to_data() for row in produced_operands],
            "provenance_ids": list(provenance_ids),
        }
        return cls(
            presentation_id, kind, boundary_entries, goal_pair,
            required_operands, produced_operands, provenance_ids,
            stable_digest(temporary),
        )

    def to_data(self, *, include_operands: bool = True) -> dict[str, object]:
        payload = self._payload()
        if not include_operands:
            payload["required"] = [term_data(row.term_key)
                                   for row in self.required_operands]
            payload["produced"] = [term_data(row.term_key)
                                   for row in self.produced_operands]
        return {
            **payload,
            "active_columns": list(self.active_columns),
            "context_resource_ids": list(self.context_resource_ids),
            "record_id": self.record_id,
        }


@dataclass(frozen=True, slots=True)
class ExternalNormalForm:
    """A reduced external presentation after exact internal cancellation."""

    boundary_entries: SparseEntries
    required_operands: tuple[WitnessOperand, ...]
    produced_operands: tuple[WitnessOperand, ...]
    leaf_orientations: tuple[tuple[str, int], ...]
    zero_step_ids: tuple[str, ...]
    normal_form_id: str

    def __post_init__(self) -> None:
        boundary = canonical_sparse(self.boundary_entries, "normal-form boundary")
        required = _canonical_operands(self.required_operands, allow_empty=True)
        produced = _canonical_operands(self.produced_operands, allow_empty=True)
        _require(
            self.leaf_orientations
            and len(self.leaf_orientations) <= 3
            and self.leaf_orientations == tuple(sorted(self.leaf_orientations))
            and all(valid_id(row) and sign in {-1, 1}
                    for row, sign in self.leaf_orientations)
            and len(self.zero_step_ids) <= 2
            and all(valid_id(row) for row in self.zero_step_ids),
            "external normal-form derivation metadata is malformed",
        )
        _require(side_boundary(
            tuple(row.term_key for row in required),
            tuple(row.term_key for row in produced),
        ) == boundary, "external normal form does not replay its boundary")
        common = set(required) & set(produced)
        _require(not common,
                 "external normal form retained an exactly canceling operand")
        _require(
            (bool(required) and bool(produced))
            or (not required and not produced and not boundary
                and len(self.leaf_orientations) >= 2),
            "an external side may be empty only for the identity control",
        )
        _require(valid_id(self.normal_form_id)
                 and self.normal_form_id == stable_digest(self._payload()),
                 "external normal-form ID is stale")

    @property
    def required_terms(self) -> tuple[TermKey, ...]:
        return tuple(row.term_key for row in self.required_operands)

    @property
    def produced_terms(self) -> tuple[TermKey, ...]:
        return tuple(row.term_key for row in self.produced_operands)

    @property
    def identity(self) -> bool:
        return not self.required_operands and not self.produced_operands

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan21_external_normal_form_v1",
            "boundary": [list(row) for row in self.boundary_entries],
            "required": [row.to_data() for row in self.required_operands],
            "produced": [row.to_data() for row in self.produced_operands],
            "leaf_orientations": [[row, sign]
                                  for row, sign in self.leaf_orientations],
            "zero_step_ids": list(self.zero_step_ids),
        }

    @classmethod
    def create(
        cls, boundary_entries: SparseEntries,
        required_operands: tuple[WitnessOperand, ...],
        produced_operands: tuple[WitnessOperand, ...],
        leaf_orientations: tuple[tuple[str, int], ...],
        zero_step_ids: tuple[str, ...] = (),
    ) -> "ExternalNormalForm":
        payload = {
            "schema": "plan21_external_normal_form_v1",
            "boundary": [list(row) for row in boundary_entries],
            "required": [row.to_data() for row in required_operands],
            "produced": [row.to_data() for row in produced_operands],
            "leaf_orientations": [[row, sign]
                                  for row, sign in leaf_orientations],
            "zero_step_ids": list(zero_step_ids),
        }
        return cls(
            boundary_entries, required_operands, produced_operands,
            leaf_orientations, zero_step_ids, stable_digest(payload),
        )

    def to_data(self, *, include_factors: bool = True) -> dict[str, object]:
        payload = self._payload()
        if not include_factors:
            payload["required"] = [row.to_data(include_factors=False)
                                   for row in self.required_operands]
            payload["produced"] = [row.to_data(include_factors=False)
                                   for row in self.produced_operands]
        return {**payload, "normal_form_id": self.normal_form_id}


@dataclass(frozen=True, slots=True)
class BoundaryClassRow:
    boundary_id: str
    boundary_entries: SparseEntries
    presentation_ids: tuple[str, ...]
    row_id: str

    def __post_init__(self) -> None:
        boundary = canonical_sparse(self.boundary_entries, "boundary class")
        _require(
            bool(boundary)
            and valid_id(self.boundary_id)
            and self.boundary_id == stable_digest({
                "schema": "plan21_boundary_class_key_v1",
                "boundary": [list(row) for row in boundary],
            })
            and self.presentation_ids
            and self.presentation_ids == tuple(sorted(set(
                self.presentation_ids
            )))
            and all(valid_id(row) for row in self.presentation_ids),
            "boundary class is malformed",
        )
        _require(valid_id(self.row_id)
                 and self.row_id == stable_digest(self._payload()),
                 "boundary-class row ID is stale")

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan21_boundary_class_row_v1",
            "boundary_id": self.boundary_id,
            "boundary": [list(row) for row in self.boundary_entries],
            "presentation_ids": list(self.presentation_ids),
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "row_id": self.row_id}


@dataclass(frozen=True, slots=True)
class BoundaryComparison:
    """One unordered same-boundary pair and its literal oriented difference."""

    left_presentation_id: str
    right_presentation_id: str
    normal_form: ExternalNormalForm
    target_relative: bool
    target_normal_form: ExternalNormalForm | None
    missing_required_terms: tuple[TermKey, ...]
    alias_operation_ids: tuple[str, ...]
    disposition: str
    comparison_id: str

    def __post_init__(self) -> None:
        _require(
            valid_id(self.left_presentation_id)
            and valid_id(self.right_presentation_id)
            and self.left_presentation_id < self.right_presentation_id
            and type(self.normal_form) is ExternalNormalForm
            and self.normal_form.boundary_entries == (),
            "boundary comparison pair or equality is malformed",
        )
        _require(
            self.target_relative == (self.target_normal_form is not None)
            and (self.target_normal_form is None
                 or self.target_normal_form.boundary_entries == ())
            and self.missing_required_terms == tuple(sorted(set(
                canonical_term(row) for row in self.missing_required_terms
            )))
            and self.alias_operation_ids == tuple(sorted(set(
                self.alias_operation_ids
            )))
            and all(valid_id(row) for row in self.alias_operation_ids)
            and self.disposition in {
                "not_target_relative", "identity", "source_ready",
                "one_source_hole", "multiple_source_holes",
            },
            "boundary comparison target disposition is malformed",
        )
        _require(
            (not self.target_relative
             and self.disposition == "not_target_relative"
             and not self.missing_required_terms)
            or self.target_relative,
            "non-target comparison acquired a source-gap claim",
        )
        _require(valid_id(self.comparison_id)
                 and self.comparison_id == stable_digest(self._payload()),
                 "boundary comparison ID is stale")

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan21_same_boundary_comparison_v1",
            "left": self.left_presentation_id,
            "right": self.right_presentation_id,
            "normal_form": self.normal_form.to_data(),
            "target_relative": self.target_relative,
            "target_normal_form": (
                None if self.target_normal_form is None
                else self.target_normal_form.to_data()
            ),
            "missing_required_terms": [term_data(row)
                                       for row in self.missing_required_terms],
            "alias_operation_ids": list(self.alias_operation_ids),
            "disposition": self.disposition,
        }

    def to_data(self, *, include_factors: bool = True) -> dict[str, object]:
        payload = self._payload()
        if not include_factors:
            payload["normal_form"] = self.normal_form.to_data(
                include_factors=False
            )
            payload["target_normal_form"] = (
                None if self.target_normal_form is None
                else self.target_normal_form.to_data(include_factors=False)
            )
        return {**payload, "comparison_id": self.comparison_id}


@dataclass(frozen=True, slots=True)
class SignedBoundaryEquation:
    first_boundary_id: str
    first_sign: int
    second_boundary_id: str
    second_sign: int
    equation_id: str

    def __post_init__(self) -> None:
        _require(
            valid_id(self.first_boundary_id)
            and valid_id(self.second_boundary_id)
            and self.first_boundary_id <= self.second_boundary_id
            and self.first_sign in {-1, 1}
            and self.second_sign in {-1, 1},
            "signed boundary equation is malformed",
        )
        _require(valid_id(self.equation_id)
                 and self.equation_id == stable_digest(self._payload()),
                 "signed-boundary equation ID is stale")

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan21_signed_three_leaf_equation_v1",
            "first": [self.first_boundary_id, self.first_sign],
            "second": [self.second_boundary_id, self.second_sign],
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "equation_id": self.equation_id}


@dataclass(frozen=True, slots=True)
class SignedBoundaryCensus:
    boundary_class_count: int
    scheduled_equation_count: int
    algebraic_solution_count: int
    trivial_inverse_padding_count: int
    solutions: tuple[SignedBoundaryEquation, ...]
    processed_ledger_sha256: str
    census_id: str

    def __post_init__(self) -> None:
        _require(
            self.boundary_class_count == 531
            and self.scheduled_equation_count > 0
            and 0 <= self.trivial_inverse_padding_count
            <= self.algebraic_solution_count
            and len(self.solutions)
            == self.algebraic_solution_count - self.trivial_inverse_padding_count
            and self.solutions == tuple(sorted(
                self.solutions, key=lambda row: row.equation_id
            ))
            and valid_id(self.processed_ledger_sha256),
            "signed-boundary census accounting is malformed",
        )
        _require(valid_id(self.census_id)
                 and self.census_id == stable_digest(self._payload()),
                 "signed-boundary census ID is stale")

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan21_signed_boundary_census_v1",
            "boundary_class_count": self.boundary_class_count,
            "scheduled_equation_count": self.scheduled_equation_count,
            "algebraic_solution_count": self.algebraic_solution_count,
            "trivial_inverse_padding_count": self.trivial_inverse_padding_count,
            "solutions": [row.to_data() for row in self.solutions],
            "processed_ledger_sha256": self.processed_ledger_sha256,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "census_id": self.census_id}


@dataclass(frozen=True, slots=True)
class AbstractConstructorItem:
    normal_form: ExternalNormalForm
    open_leaf_ids: tuple[str, ...]
    zero_step_descriptors: tuple[str, ...]
    junction_witness_count: int
    depth: int
    derivation_ids: tuple[str, ...]
    item_id: str

    def __post_init__(self) -> None:
        _require(
            type(self.normal_form) is ExternalNormalForm
            and 1 <= len(self.open_leaf_ids) <= 3
            and self.open_leaf_ids == tuple(sorted(self.open_leaf_ids))
            and all(valid_id(row) for row in self.open_leaf_ids)
            and len(self.zero_step_descriptors) <= 2
            and all(valid_id(row) for row in self.zero_step_descriptors)
            and 0 <= self.junction_witness_count <= 8
            and self.depth == len(self.zero_step_descriptors)
            and self.derivation_ids
            and self.derivation_ids == tuple(sorted(set(self.derivation_ids)))
            and all(valid_id(row) for row in self.derivation_ids),
            "abstract constructor item is malformed",
        )
        _require(valid_id(self.item_id)
                 and self.item_id == stable_digest(self._payload()),
                 "abstract constructor item ID is stale")

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan21_abstract_constructor_item_v1",
            "normal_form": self.normal_form.to_data(),
            "open_leaf_ids": list(self.open_leaf_ids),
            "zero_step_descriptors": list(self.zero_step_descriptors),
            "junction_witness_count": self.junction_witness_count,
            "depth": self.depth,
            "derivation_ids": list(self.derivation_ids),
        }

    @classmethod
    def create(
        cls, normal_form: ExternalNormalForm, open_leaf_ids: tuple[str, ...],
        zero_step_descriptors: tuple[str, ...], junction_witness_count: int,
        depth: int, derivation_ids: tuple[str, ...],
    ) -> "AbstractConstructorItem":
        payload = {
            "schema": "plan21_abstract_constructor_item_v1",
            "normal_form": normal_form.to_data(),
            "open_leaf_ids": list(open_leaf_ids),
            "zero_step_descriptors": list(zero_step_descriptors),
            "junction_witness_count": junction_witness_count,
            "depth": depth,
            "derivation_ids": list(derivation_ids),
        }
        return cls(
            normal_form, open_leaf_ids, zero_step_descriptors,
            junction_witness_count, depth, derivation_ids,
            stable_digest(payload),
        )

    def to_data(self, *, include_factors: bool = True) -> dict[str, object]:
        payload = self._payload()
        if not include_factors:
            payload["normal_form"] = self.normal_form.to_data(
                include_factors=False
            )
        return {**payload, "item_id": self.item_id}


@dataclass(frozen=True, slots=True)
class ApplicableConstructorItem:
    abstract_item_id: str
    source_future_id: str
    owner_assignments: tuple[tuple[TermKey, tuple[str, ...]], ...]
    protected_consumed: tuple[TermKey, ...]
    protected_restored: tuple[TermKey, ...]
    context_result_id: str
    item_id: str

    def __post_init__(self) -> None:
        _require(
            valid_id(self.abstract_item_id)
            and valid_id(self.source_future_id)
            and valid_id(self.context_result_id)
            and self.owner_assignments == tuple(sorted(self.owner_assignments))
            and all(
                owners and owners == tuple(sorted(set(owners)))
                for _, owners in self.owner_assignments
            )
            and self.protected_consumed == tuple(sorted(set(
                canonical_term(row) for row in self.protected_consumed
            )))
            and self.protected_restored == tuple(sorted(set(
                canonical_term(row) for row in self.protected_restored
            ))),
            "coordinate-applicable constructor item is malformed",
        )
        _require(valid_id(self.item_id)
                 and self.item_id == stable_digest(self._payload()),
                 "applicable constructor item ID is stale")

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan21_applicable_constructor_item_v1",
            "abstract_item_id": self.abstract_item_id,
            "source_future_id": self.source_future_id,
            "owner_assignments": [
                [term_data(term), list(owners)]
                for term, owners in self.owner_assignments
            ],
            "protected_consumed": [term_data(row)
                                   for row in self.protected_consumed],
            "protected_restored": [term_data(row)
                                   for row in self.protected_restored],
            "context_result_id": self.context_result_id,
        }

    @classmethod
    def create(
        cls, abstract_item_id: str, source_future_id: str,
        owner_assignments: tuple[tuple[TermKey, tuple[str, ...]], ...],
        protected_consumed: tuple[TermKey, ...],
        protected_restored: tuple[TermKey, ...], context_result_id: str,
    ) -> "ApplicableConstructorItem":
        payload = {
            "schema": "plan21_applicable_constructor_item_v1",
            "abstract_item_id": abstract_item_id,
            "source_future_id": source_future_id,
            "owner_assignments": [
                [term_data(term), list(owners)]
                for term, owners in owner_assignments
            ],
            "protected_consumed": [term_data(row)
                                   for row in protected_consumed],
            "protected_restored": [term_data(row)
                                   for row in protected_restored],
            "context_result_id": context_result_id,
        }
        return cls(
            abstract_item_id, source_future_id, owner_assignments,
            protected_consumed, protected_restored, context_result_id,
            stable_digest(payload),
        )

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "item_id": self.item_id}


@dataclass(frozen=True, slots=True)
class ConstructorCursor:
    source_atlas_id: str
    next_proposal_id: str
    next_proposal_payload: tuple[object, ...]
    processed_proposal_count: int
    processed_prefix_sha256: str
    retained_abstract_count: int
    retained_abstract_sha256: str
    retained_applicable_count: int
    retained_applicable_sha256: str
    maximum_proposals: int
    maximum_abstract_items: int
    maximum_applicable_items: int
    maximum_normal_form_replays: int
    maximum_zero_steps: int
    stop_reason: str
    cursor_id: str

    def __post_init__(self) -> None:
        _require(
            valid_id(self.source_atlas_id)
            and valid_id(self.next_proposal_id)
            and type(self.next_proposal_payload) is tuple
            and self.next_proposal_payload
            and self.processed_proposal_count >= 0
            and valid_id(self.processed_prefix_sha256)
            and self.retained_abstract_count >= 0
            and valid_id(self.retained_abstract_sha256)
            and self.retained_applicable_count >= 0
            and valid_id(self.retained_applicable_sha256)
            and self.maximum_proposals >= 0
            and self.maximum_abstract_items >= 1
            and self.maximum_applicable_items >= 0
            and self.maximum_normal_form_replays >= 0
            and self.maximum_zero_steps == 2
            and self.stop_reason in {
                "maximum_proposals", "maximum_abstract_items",
                "maximum_applicable_items", "maximum_normal_form_replays",
            },
            "constructor cursor is malformed",
        )
        _require(valid_id(self.cursor_id)
                 and self.cursor_id == stable_digest(self._payload()),
                 "constructor cursor ID is stale")

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan21_constructor_cursor_v1",
            "source_atlas_id": self.source_atlas_id,
            "next_proposal_id": self.next_proposal_id,
            "next_proposal_payload": list(self.next_proposal_payload),
            "processed_proposal_count": self.processed_proposal_count,
            "processed_prefix_sha256": self.processed_prefix_sha256,
            "retained_abstract_count": self.retained_abstract_count,
            "retained_abstract_sha256": self.retained_abstract_sha256,
            "retained_applicable_count": self.retained_applicable_count,
            "retained_applicable_sha256": self.retained_applicable_sha256,
            "maximum_proposals": self.maximum_proposals,
            "maximum_abstract_items": self.maximum_abstract_items,
            "maximum_applicable_items": self.maximum_applicable_items,
            "maximum_normal_form_replays": self.maximum_normal_form_replays,
            "maximum_zero_steps": self.maximum_zero_steps,
            "stop_reason": self.stop_reason,
        }


    @classmethod
    def create(
        cls, source_atlas_id: str, next_proposal_id: str,
        next_proposal_payload: tuple[object, ...],
        processed_proposal_count: int, processed_prefix_sha256: str,
        retained_abstract_count: int, retained_abstract_sha256: str,
        retained_applicable_count: int, retained_applicable_sha256: str,
        maximum_proposals: int, maximum_abstract_items: int,
        maximum_applicable_items: int, maximum_normal_form_replays: int,
        maximum_zero_steps: int, stop_reason: str,
    ) -> "ConstructorCursor":
        payload = {
            "schema": "plan21_constructor_cursor_v1",
            "source_atlas_id": source_atlas_id,
            "next_proposal_id": next_proposal_id,
            "next_proposal_payload": list(next_proposal_payload),
            "processed_proposal_count": processed_proposal_count,
            "processed_prefix_sha256": processed_prefix_sha256,
            "retained_abstract_count": retained_abstract_count,
            "retained_abstract_sha256": retained_abstract_sha256,
            "retained_applicable_count": retained_applicable_count,
            "retained_applicable_sha256": retained_applicable_sha256,
            "maximum_proposals": maximum_proposals,
            "maximum_abstract_items": maximum_abstract_items,
            "maximum_applicable_items": maximum_applicable_items,
            "maximum_normal_form_replays": maximum_normal_form_replays,
            "maximum_zero_steps": maximum_zero_steps,
            "stop_reason": stop_reason,
        }
        return cls(
            source_atlas_id, next_proposal_id, next_proposal_payload,
            processed_proposal_count, processed_prefix_sha256,
            retained_abstract_count, retained_abstract_sha256,
            retained_applicable_count, retained_applicable_sha256,
            maximum_proposals, maximum_abstract_items,
            maximum_applicable_items, maximum_normal_form_replays,
            maximum_zero_steps, stop_reason, stable_digest(payload),
        )

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "cursor_id": self.cursor_id}


__all__ = [
    "AbstractConstructorItem", "ApplicableConstructorItem",
    "BoundaryClassRow", "BoundaryComparison", "BoundaryPresentation",
    "ConstructorCursor", "ExternalNormalForm", "PLAN21_RECORD_SCHEMA_VERSION",
    "Plan21RecordError", "SignedBoundaryCensus", "SignedBoundaryEquation",
    "TermKey", "WitnessOperand", "canonical_sparse", "canonical_term",
    "canonical_term_multiset", "canonical_expanding_factors",
    "side_boundary", "term_data", "term_sum", "valid_id",
]
