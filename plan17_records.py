#!/usr/bin/env python3
"""Strict exact records for Plan 17's rooted seed-factorization atlas.

Every live term carries literal factors whose tensor product expands to its
stored sparse contribution.  Digests index these witnesses; they never stand
in for coefficientwise equality or rooted derivation replay.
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


PLAN17_SCHEMA_VERSION = 1
TermKey = tuple[int, SparseEntries]


class Plan17RecordError(ValueError):
    """A literal term, rooted replay, or factorization record is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan17RecordError(message)


def _valid_id(value: object) -> bool:
    return (type(value) is str and len(value) == 64
            and all(character in "0123456789abcdef" for character in value))


def _canonical_sparse(value: object, label: str) -> SparseEntries:
    _require(type(value) in {tuple, list}, f"{label} is not a sparse array")
    rows = tuple(tuple(row) for row in value)
    _require(rows == tuple(sorted(rows))
             and len({row[0] for row in rows}) == len(rows)
             and all(type(cell) is int and 0 <= cell < 729
                     and type(coefficient) is int and coefficient
                     for cell, coefficient in rows),
             f"{label} is noncanonical")
    return rows  # type: ignore[return-value]


def _canonical_terms(
    values: Sequence["TermWitness"], *, count: int | None = None,
) -> tuple["TermWitness", ...]:
    rows = tuple(values)
    _require(rows == tuple(sorted(rows, key=lambda row: row.term_key))
             and len({row.term_key for row in rows}) == len(rows)
             and len({row.column for row in rows}) == len(rows),
             "term witness multiset is duplicated or noncanonical")
    if count is not None:
        _require(len(rows) == count, "term witness count changed")
    return rows


def term_sum(values: Sequence["TermWitness"]) -> SparseEntries:
    """Add literal term contributions exactly."""

    return add_sparse(*(row.entries for row in values))


def term_columns(values: Sequence["TermWitness"]) -> tuple[int, ...]:
    return tuple(row.column for row in values)


@dataclass(frozen=True, slots=True)
class TermWitness:
    """One signed live rank-one contribution with explicit factors."""

    column: int
    entries: SparseEntries
    factors: FactorVectors
    spatial_class: str
    profile: str
    flexible: bool
    term_sha256: str

    def __post_init__(self) -> None:
        _require(type(self.column) is int and 0 <= self.column < 91_125,
                 "term column is outside the U3 dictionary")
        entries = _canonical_sparse(self.entries, "term entries")
        _require(type(self.factors) is tuple and len(self.factors) == 3
                 and all(type(row) is tuple and len(row) == 9 and any(row)
                         and all(type(value) is int for value in row)
                         for row in self.factors),
                 "term factors are malformed")
        expanded = flatten_tensor_entries(RankOneTerm(
            MatrixFormat(3, 3, 3).tensor_space(Z), self.factors,
        ).expand())
        _require(expanded == entries,
                 "term factors do not expand to the literal contribution")
        from u3_anchor import spatial_class
        from u3_compiler import compile_columns
        from u3_flexible_lift import FLEXIBLE_PROFILES

        record = compile_columns()[self.column]
        support_masks = tuple(
            sum(1 << index for index, value in enumerate(factor) if value)
            for factor in self.factors
        )
        _require(support_masks == record.factor_support_masks
                 and self.spatial_class == spatial_class(record)
                 and self.profile == record.profile
                 and self.flexible == (record.profile in FLEXIBLE_PROFILES),
                 "term typing or dictionary support is malformed")
        expected = stable_digest({
            "schema": "plan17_literal_term_witness_v1",
            "column": self.column,
            "entries": [list(row) for row in entries],
            "factors": [list(row) for row in self.factors],
            "spatial_class": self.spatial_class,
            "profile": self.profile,
            "flexible": self.flexible,
        })
        _require(self.term_sha256 == expected,
                 "term digest does not bind its literal witness")

    @property
    def term_key(self) -> TermKey:
        return self.column, self.entries

    @property
    def term(self) -> TermKey:
        """Compatibility alias for consumers treating witnesses as endpoints."""

        return self.term_key

    @property
    def support_masks(self) -> tuple[int, int, int]:
        return tuple(sum(1 << index for index, value in enumerate(factor)
                         if value) for factor in self.factors)  # type: ignore[return-value]

    def to_data(self) -> dict[str, object]:
        return {
            "column": self.column,
            "entries": [list(row) for row in self.entries],
            "factors": [list(row) for row in self.factors],
            "spatial_class": self.spatial_class,
            "profile": self.profile,
            "flexible": self.flexible,
            "term_sha256": self.term_sha256,
        }


@dataclass(frozen=True, slots=True)
class OperationWitness:
    """One complete oriented operation on an inherited rooted derivation."""

    production_id: str
    kind: str
    required_terms: tuple[TermWitness, ...]
    produced_terms: tuple[TermWitness, ...]
    boundary_entries: SparseEntries
    goal_pair: tuple[int, int] | None
    molecule_leaf_count: int
    provenance_ids: tuple[str, ...]

    def __post_init__(self) -> None:
        _require(_valid_id(self.production_id)
                 and self.kind in {
                     "primitive_open", "targeted_zero_relation",
                 }, "operation identity is malformed")
        required = _canonical_terms(self.required_terms)
        produced = _canonical_terms(self.produced_terms)
        _require(required and produced, "operation side is empty")
        expected = add_sparse(
            *(row.entries for row in produced),
            *(negate_sparse(row.entries) for row in required),
        )
        _require(self.boundary_entries == expected,
                 "operation boundary does not replay")
        _require((self.goal_pair is None
                  and type(self.molecule_leaf_count) is int
                  and self.molecule_leaf_count == 0)
                 or (type(self.goal_pair) is tuple
                     and len(self.goal_pair) == 2
                     and all(type(value) is int and 0 <= value < 729
                             for value in self.goal_pair)
                     and self.goal_pair[0] < self.goal_pair[1]
                     and type(self.molecule_leaf_count) is int
                     and self.molecule_leaf_count == 1),
                 "operation goal ledger is malformed")
        _require(type(self.provenance_ids) is tuple and self.provenance_ids
                 and all(type(value) is str and value
                         for value in self.provenance_ids)
                 and self.provenance_ids
                 == tuple(sorted(set(self.provenance_ids))),
                 "operation provenance is noncanonical")

    @property
    def resource_columns(self) -> tuple[int, ...]:
        return tuple(sorted(set(term_columns(
            self.required_terms + self.produced_terms
        ))))


@dataclass(frozen=True, slots=True)
class Plan17EntryFixture:
    profile_set_sha256: str
    term_witnesses: tuple[TermWitness, ...]
    operations: tuple[OperationWitness, ...]
    fixture_sha256: str

    def __post_init__(self) -> None:
        _require(_valid_id(self.profile_set_sha256)
                 and _valid_id(self.fixture_sha256),
                 "fixture digest is malformed")
        _require(self.term_witnesses == tuple(sorted(
                     self.term_witnesses, key=lambda row: row.term_key,
                 ))
                 and len(self.term_witnesses) == 53
                 and len({row.term_key for row in self.term_witnesses}) == 53,
                 "compact fixture lost a factor witness")
        _require(self.operations == tuple(sorted(
                     self.operations, key=lambda row: row.production_id,
                 ))
                 and len(self.operations) == 16
                 and len({row.production_id for row in self.operations}) == 16,
                 "compact fixture lost a rooted operation")
        endpoint_keys = {
            term.term_key
            for operation in self.operations
            for term in operation.required_terms + operation.produced_terms
        }
        _require(endpoint_keys <= {
            row.term_key for row in self.term_witnesses
        }, "compact fixture is not closed under operation endpoints")

    @property
    def term_by_key(self) -> Mapping[TermKey, TermWitness]:
        return {row.term_key: row for row in self.term_witnesses}

    @property
    def operation_by_id(self) -> Mapping[str, OperationWitness]:
        return {row.production_id: row for row in self.operations}


@dataclass(frozen=True, slots=True)
class RootedEntryReplay:
    entry_id: str
    result_state_id: str
    source_state_id: str
    cone_id: str
    obligation_id: str
    application_production_id: str
    source_derivation_ids: tuple[str, ...]
    result_derivation_ids: tuple[str, ...]
    demand_term: TermWitness
    source_terms: tuple[TermWitness, ...]
    source_boundary_entries: SparseEntries
    source_goal_pairs: tuple[tuple[int, int], ...]
    source_resource_columns: tuple[int, ...]
    result_terms: tuple[TermWitness, ...]
    root_target_entries: SparseEntries
    relative_boundary: SparseEntries
    goal_pair: tuple[int, int]
    resource_columns: tuple[int, ...]
    source_replayed: bool
    application_replayed: bool
    relative_equations_checked: int
    replay_sha256: str

    def __post_init__(self) -> None:
        _require(all(_valid_id(value) for value in (
            self.entry_id, self.result_state_id, self.source_state_id,
            self.cone_id, self.obligation_id,
            self.application_production_id, self.replay_sha256,
        )), "entry replay identity is malformed")
        _require(len(self.source_derivation_ids) == 3
                 and len(self.result_derivation_ids) == 4
                 and self.result_derivation_ids[:-1]
                 == self.source_derivation_ids
                 and self.result_derivation_ids[-1]
                 == self.application_production_id
                 and all(_valid_id(row) for row in self.result_derivation_ids),
                 "entry source/application split is malformed")
        _canonical_terms(self.source_terms, count=27)
        _canonical_terms(self.result_terms, count=28)
        _canonical_sparse(self.root_target_entries, "root target")
        _canonical_sparse(self.source_boundary_entries, "source boundary")
        _canonical_sparse(self.relative_boundary, "relative boundary")
        _require(self.demand_term in self.result_terms
                 and self.demand_term not in self.source_terms,
                 "entry demand is not created by its final application")
        _require(self.source_boundary_entries == add_sparse(
                     term_sum(self.source_terms),
                     negate_sparse(self.root_target_entries),
                 )
                 and self.source_goal_pairs
                 == tuple(sorted(set(self.source_goal_pairs)))
                 and all(type(pair) is tuple and len(pair) == 2
                         and all(type(value) is int and 0 <= value < 729
                                 for value in pair)
                         and pair[0] < pair[1]
                         for pair in self.source_goal_pairs)
                 and len({goal for pair in self.source_goal_pairs
                          for goal in pair}) == 2 * len(self.source_goal_pairs)
                 and self.source_resource_columns
                 == tuple(sorted(set(self.source_resource_columns)))
                 and all(type(value) is int and 0 <= value < 91_125
                         for value in self.source_resource_columns)
                 and set(self.source_resource_columns)
                 <= set(self.resource_columns)
                 and bool(self.relative_boundary)
                 and self.relative_boundary == add_sparse(
                     term_sum(self.result_terms),
                     negate_sparse(self.root_target_entries),
                 )
                 and type(self.goal_pair) is tuple
                 and len(self.goal_pair) == 2
                 and all(type(value) is int and 0 <= value < 729
                         for value in self.goal_pair)
                 and self.goal_pair[0] < self.goal_pair[1]
                 and self.resource_columns
                 == tuple(sorted(set(self.resource_columns)))
                 and all(type(value) is int and 0 <= value < 91_125
                         for value in self.resource_columns)
                 and self.source_replayed is True
                 and self.application_replayed is True
                 and self.relative_equations_checked == 729,
                 "entry relative replay ledger is malformed")


@dataclass(frozen=True, slots=True)
class RootedPatch:
    patch_id: str
    entry_id: str
    k21_terms: tuple[TermWitness, ...]
    patch_terms: tuple[TermWitness, ...]
    missing_singletons: tuple[TermWitness, ...]
    seed_term: TermWitness
    demand_term: TermWitness
    spatial_inventory: tuple[tuple[str, int], ...]
    flexibility_inventory: tuple[tuple[str, int], ...]
    patch_sha256: str

    def __post_init__(self) -> None:
        _require(all(_valid_id(value) for value in (
            self.patch_id, self.entry_id, self.patch_sha256,
        )), "rooted patch identity is malformed")
        _canonical_terms(self.k21_terms, count=21)
        _canonical_terms(self.patch_terms, count=7)
        _canonical_terms(self.missing_singletons, count=2)
        _require(self.demand_term in self.patch_terms
                 and self.spatial_inventory
                 == (("junction", 3), ("margin", 4))
                 and self.flexibility_inventory
                 == (("core", 4), ("flexible", 3)),
                 "rooted patch lost its demanded summand")


@dataclass(frozen=True, slots=True)
class SeedFactorization:
    factorization_id: str
    entry_id: str
    goal_pair: tuple[int, int]
    source_singletons: tuple[TermWitness, ...]
    seed_term: TermWitness
    refinement_terms: tuple[TermWitness, ...]
    boundary_entries: SparseEntries
    refinement_rank: int
    relation_rank: int
    minimal_circuit: bool
    equations_checked: int
    factorization_sha256: str

    def __post_init__(self) -> None:
        _require(all(_valid_id(value) for value in (
            self.factorization_id, self.entry_id,
            self.factorization_sha256,
        )), "seed-factorization identity is malformed")
        _canonical_terms(self.source_singletons, count=2)
        _canonical_terms(self.refinement_terms, count=4)
        _require(type(self.goal_pair) is tuple and len(self.goal_pair) == 2
                 and all(type(value) is int and 0 <= value < 729
                         for value in self.goal_pair)
                 and self.goal_pair[0] < self.goal_pair[1]
                 and self.seed_term not in self.refinement_terms
                 and bool(self.boundary_entries)
                 and term_sum(self.refinement_terms) == self.seed_term.entries
                 and self.boundary_entries == add_sparse(
                     self.seed_term.entries,
                     *(negate_sparse(row.entries)
                       for row in self.source_singletons),
                 ) and self.refinement_rank in range(1, 5)
                 and self.relation_rank in range(1, 5)
                 and type(self.minimal_circuit) is bool
                 and self.equations_checked == 729,
                 "seed factorization does not replay exactly")


@dataclass(frozen=True, slots=True)
class FactorizationFlip:
    flip_id: str
    left_entry_id: str
    right_entry_id: str
    common_terms: tuple[TermWitness, ...]
    left_terms: tuple[TermWitness, ...]
    right_terms: tuple[TermWitness, ...]
    relation_rank: int
    minimal_circuit: bool
    equations_checked: int
    flip_sha256: str

    def __post_init__(self) -> None:
        _require(all(_valid_id(value) for value in (
            self.flip_id, self.left_entry_id, self.right_entry_id,
            self.flip_sha256,
        )), "factorization flip identity is malformed")
        _canonical_terms(self.common_terms, count=2)
        _canonical_terms(self.left_terms, count=2)
        _canonical_terms(self.right_terms, count=2)
        _require(self.left_entry_id != self.right_entry_id
                 and not ({row.term_key for row in self.left_terms}
                          & {row.term_key for row in self.right_terms})
                 and term_sum(self.left_terms) == term_sum(self.right_terms)
                 and self.relation_rank in range(1, 4)
                 and type(self.minimal_circuit) is bool
                 and self.equations_checked == 729,
                 "factorization flip does not replay exactly")


@dataclass(frozen=True, slots=True)
class DerivationDiamond:
    diamond_id: str
    entry_id: str
    primitive_state_terms: tuple[TermWitness, ...]
    relative_boundary: SparseEntries
    goal_pair: tuple[int, int]
    short_operation_ids: tuple[str, ...]
    long_operation_ids: tuple[str, ...]
    short_resource_columns: tuple[int, ...]
    long_resource_columns: tuple[int, ...]
    q_eq_equal: bool
    q_app_equal: bool
    diamond_sha256: str

    def __post_init__(self) -> None:
        _require(all(_valid_id(value) for value in (
            self.diamond_id, self.entry_id, self.diamond_sha256,
        )), "derivation diamond identity is malformed")
        _canonical_terms(self.primitive_state_terms, count=25)
        _canonical_sparse(self.relative_boundary, "diamond boundary")
        _require(bool(self.relative_boundary)
                 and len(self.short_operation_ids) == 1
                 and len(self.long_operation_ids) == 5
                 and self.short_operation_ids != self.long_operation_ids
                 and all(_valid_id(row) for row in (
                     self.short_operation_ids + self.long_operation_ids
                 )) and self.short_resource_columns
                 == tuple(sorted(set(self.short_resource_columns)))
                 and self.long_resource_columns
                 == tuple(sorted(set(self.long_resource_columns)))
                 and self.short_resource_columns
                 != self.long_resource_columns
                 and type(self.goal_pair) is tuple
                 and len(self.goal_pair) == 2
                 and self.goal_pair[0] < self.goal_pair[1]
                 and self.q_eq_equal is True
                 and self.q_app_equal is False,
                 "derivation diamond erased its distinct histories")


@dataclass(frozen=True, slots=True)
class ReplayAtlas:
    root_terms: tuple[TermWitness, ...]
    k21_terms: tuple[TermWitness, ...]
    fixture: Plan17EntryFixture
    entries: tuple[RootedEntryReplay, ...]
    patches: tuple[RootedPatch, ...]
    factorizations: tuple[SeedFactorization, ...]
    flips: tuple[FactorizationFlip, ...]
    diamonds: tuple[DerivationDiamond, ...]
    atlas_sha256: str

    def __post_init__(self) -> None:
        _canonical_terms(self.root_terms, count=26)
        _canonical_terms(self.k21_terms, count=21)
        _require(self.entries == tuple(sorted(
                     self.entries, key=lambda row: row.entry_id,
                 ))
                 and self.patches == tuple(sorted(
                     self.patches, key=lambda row: row.entry_id,
                 ))
                 and self.factorizations == tuple(sorted(
                     self.factorizations, key=lambda row: row.entry_id,
                 ))
                 and self.flips == tuple(sorted(
                     self.flips, key=lambda row: row.flip_id,
                 ))
                 and self.diamonds == tuple(sorted(
                     self.diamonds, key=lambda row: row.entry_id,
                 ))
                 and len(self.entries) == len(self.patches)
                 == len(self.factorizations) == len(self.diamonds) == 5
                 and len(self.flips) == 2
                 and len({row.entry_id for row in self.entries}) == 5
                 and {row.entry_id for row in self.patches}
                 == {row.entry_id for row in self.entries}
                 and {row.entry_id for row in self.factorizations}
                 == {row.entry_id for row in self.entries}
                 and {row.entry_id for row in self.diamonds}
                 == {row.entry_id for row in self.entries}
                 and all(row.left_entry_id in {
                             entry.entry_id for entry in self.entries
                         } and row.right_entry_id in {
                             entry.entry_id for entry in self.entries
                         } for row in self.flips)
                 and _valid_id(self.atlas_sha256),
                 "replay atlas population or digest is malformed")


__all__ = [
    "PLAN17_SCHEMA_VERSION", "Plan17RecordError", "TermKey",
    "TermWitness", "OperationWitness", "Plan17EntryFixture",
    "RootedEntryReplay", "RootedPatch", "SeedFactorization",
    "FactorizationFlip", "DerivationDiamond", "ReplayAtlas",
    "term_sum", "term_columns",
]
