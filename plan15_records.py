"""Strict compact records for Plan 15's signed overlay and parser boundary.

The records bind literal exact tensors.  Digests are stable identifiers and
transport aids; they never replace factor expansion or sparse equality.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from plan14_records import SparseEntries, add_sparse, negate_sparse
from u3_branch import stable_digest
from u3_plan14_atoms import ExactPresentationTerm


PLAN15_SCHEMA_VERSION = 1


class Plan15RecordError(ValueError):
    """A signed lift, transport, census, or chart record is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan15RecordError(message)


def relation_key(
    terms: Sequence[ExactPresentationTerm], *, modulo_reversal: bool = False,
) -> tuple[SparseEntries, ...]:
    """Canonical literal relation key, optionally modulo whole reversal."""

    _require(terms and all(type(term) is ExactPresentationTerm for term in terms),
             "relation key requires exact presentation terms")
    direct = tuple(sorted(term.signed_entries for term in terms))
    if not modulo_reversal:
        return direct
    reverse = tuple(sorted(negate_sparse(entries) for entries in direct))
    return min(direct, reverse)


def relation_digest(
    terms: Sequence[ExactPresentationTerm], *, modulo_reversal: bool = False,
) -> str:
    return stable_digest({
        "schema": "plan15_exact_relation_v1",
        "modulo_reversal": modulo_reversal,
        "terms": [[list(row) for row in entries]
                  for entries in relation_key(terms, modulo_reversal=modulo_reversal)],
    })


@dataclass(frozen=True, slots=True, order=True)
class SigningActionProvenance:
    seed_node_id: str
    group_index: int
    source_corner_ordinal: int
    source_atom_index: int

    def __post_init__(self) -> None:
        _require(type(self.seed_node_id) is str and self.seed_node_id,
                 "signing action seed ID must be nonempty")
        _require(type(self.group_index) is int and 0 <= self.group_index < 6,
                 "signing action group index is invalid")
        _require(type(self.source_corner_ordinal) is int
                 and 0 <= self.source_corner_ordinal < 7,
                 "signing action source corner is invalid")
        _require(type(self.source_atom_index) is int
                 and 0 <= self.source_atom_index < 3_000,
                 "signing action source atom is invalid")

    def to_data(self) -> dict[str, object]:
        return {
            "seed_node_id": self.seed_node_id,
            "group_index": self.group_index,
            "source_corner_ordinal": self.source_corner_ordinal,
            "source_atom_index": self.source_atom_index,
        }


@dataclass(frozen=True, slots=True)
class LocalLiftClass:
    local_atom_index: int
    class_id: str
    relation_entries: tuple[SparseEntries, SparseEntries, SparseEntries]
    sign_variables: int
    sign_rank: int
    sign_nullity: int
    inherited_selected: bool

    def __post_init__(self) -> None:
        _require(type(self.local_atom_index) is int
                 and 0 <= self.local_atom_index < 3_000,
                 "local lift atom is outside the weight-three table")
        _require(type(self.class_id) is str and len(self.class_id) == 64,
                 "local lift class ID is malformed")
        _require(type(self.relation_entries) is tuple
                 and len(self.relation_entries) == 3
                 and not add_sparse(*self.relation_entries),
                 "local lift class is not a three-term zero relation")
        _require(
            (self.sign_variables, self.sign_rank, self.sign_nullity)
            == (12, 7, 5),
            "local lift sign-system shape changed",
        )
        _require(type(self.inherited_selected) is bool,
                 "local lift inherited flag must be Boolean")
        expected = stable_digest({
            "schema": "plan15_local_lift_class_v1",
            "local_atom_index": self.local_atom_index,
            "relation_entries": [[list(row) for row in entries]
                                 for entries in self.relation_entries],
        })
        _require(self.class_id == expected,
                 "local lift class ID does not bind its exact relation")

    def to_data(self) -> dict[str, object]:
        return {
            "local_atom_index": self.local_atom_index,
            "class_id": self.class_id,
            "relation_entries": [[list(row) for row in entries]
                                 for entries in self.relation_entries],
            "sign_system": {
                "variables": self.sign_variables,
                "rank": self.sign_rank,
                "nullity": self.sign_nullity,
            },
            "inherited_selected": self.inherited_selected,
        }


@dataclass(frozen=True, slots=True)
class EmbeddedLift:
    lift_id: str
    source_corner_ordinal: int
    source_corner: tuple[tuple[int, int], tuple[int, int], tuple[int, int]]
    local_atom_index: int
    local_class_id: str
    orientation_to_local_class: int
    support_columns: tuple[int, int, int]
    terms: tuple[ExactPresentationTerm, ExactPresentationTerm,
                 ExactPresentationTerm]
    inherited_agreement: bool
    provenances: tuple[SigningActionProvenance, ...]

    def __post_init__(self) -> None:
        _require(type(self.lift_id) is str and len(self.lift_id) == 64,
                 "embedded lift ID is malformed")
        _require(type(self.source_corner_ordinal) is int
                 and 0 <= self.source_corner_ordinal < 7,
                 "embedded lift corner ordinal is invalid")
        _require(type(self.source_corner) is tuple and len(self.source_corner) == 3,
                 "embedded lift corner is malformed")
        _require(type(self.local_atom_index) is int
                 and 0 <= self.local_atom_index < 3_000,
                 "embedded lift local atom is invalid")
        _require(type(self.local_class_id) is str and len(self.local_class_id) == 64,
                 "embedded lift local class ID is malformed")
        _require(self.orientation_to_local_class in (-1, 1),
                 "embedded lift orientation must be plus or minus one")
        _require(self.support_columns == tuple(sorted(set(self.support_columns)))
                 and len(self.support_columns) == 3
                 and tuple(sorted(term.column_index for term in self.terms))
                 == self.support_columns,
                 "embedded lift support and terms disagree")
        _require(not add_sparse(*(term.signed_entries for term in self.terms)),
                 "embedded lift relation does not sum to zero")
        _require(type(self.inherited_agreement) is bool,
                 "embedded lift agreement flag must be Boolean")
        _require(type(self.provenances) is tuple and self.provenances
                 and self.provenances == tuple(sorted(set(self.provenances))),
                 "embedded lift provenance is empty, duplicated, or unordered")
        expected = stable_digest({
            "schema": "plan15_embedded_lift_v1",
            "corner": [list(pair) for pair in self.source_corner],
            "local_atom_index": self.local_atom_index,
            "local_class_id": self.local_class_id,
            "orientation_to_local_class": self.orientation_to_local_class,
            "support_columns": list(self.support_columns),
            "relation": [[list(row) for row in entries]
                         for entries in relation_key(self.terms)],
        })
        _require(self.lift_id == expected,
                 "embedded lift ID does not bind its literal relation")

    def to_data(self, *, include_terms: bool = True) -> dict[str, object]:
        return {
            "lift_id": self.lift_id,
            "source_corner_ordinal": self.source_corner_ordinal,
            "source_corner": [list(pair) for pair in self.source_corner],
            "local_atom_index": self.local_atom_index,
            "local_class_id": self.local_class_id,
            "orientation_to_local_class": self.orientation_to_local_class,
            "support_columns": list(self.support_columns),
            "terms": ([term.to_data() for term in self.terms]
                      if include_terms else []),
            "inherited_agreement": self.inherited_agreement,
            "provenance_count": len(self.provenances),
            "provenances": [row.to_data() for row in self.provenances],
        }


@dataclass(frozen=True, slots=True)
class JunctionTransport:
    transport_id: str
    lift_id: str
    molecule_ordinal: int
    molecule_id: str
    goal_pair: tuple[int, int]
    terms: tuple[ExactPresentationTerm, ...]
    boundary_entries: SparseEntries
    junction_source_entries: SparseEntries
    junction_target_entries: SparseEntries
    provenances: tuple[SigningActionProvenance, ...]

    def __post_init__(self) -> None:
        _require(type(self.transport_id) is str and len(self.transport_id) == 64,
                 "junction transport ID is malformed")
        _require(type(self.lift_id) is str and len(self.lift_id) == 64,
                 "junction transport lift binding is malformed")
        _require(type(self.molecule_ordinal) is int and self.molecule_ordinal >= 0
                 and type(self.molecule_id) is str and self.molecule_id,
                 "junction transport molecule binding is malformed")
        _require(type(self.goal_pair) is tuple and len(self.goal_pair) == 2
                 and self.goal_pair[0] < self.goal_pair[1],
                 "junction transport goal pair is malformed")
        _require(type(self.terms) is tuple and len(self.terms) == 4
                 and add_sparse(*(term.signed_entries for term in self.terms))
                 == self.boundary_entries,
                 "junction transport does not replay its open boundary")
        _require(self.junction_source_entries
                 in {term.signed_entries for term in self.terms}
                 and self.junction_target_entries
                 in {term.signed_entries for term in self.terms},
                 "junction transport endpoint is absent from its presentation")
        _require(type(self.provenances) is tuple and self.provenances,
                 "junction transport lost action provenance")
        expected = stable_digest({
            "schema": "plan15_junction_transport_v1",
            "lift_id": self.lift_id,
            "molecule_id": self.molecule_id,
            "goal_pair": list(self.goal_pair),
            "terms": [[list(row) for row in entries]
                      for entries in relation_key(self.terms)],
            "boundary": [list(row) for row in self.boundary_entries],
        })
        _require(self.transport_id == expected,
                 "junction transport ID does not bind its presentation")

    @property
    def source_terms(self) -> tuple[ExactPresentationTerm, ...]:
        return tuple(term for term in self.terms if term.presentation_sign == -1)

    @property
    def target_terms(self) -> tuple[ExactPresentationTerm, ...]:
        return tuple(term for term in self.terms if term.presentation_sign == 1)

    @property
    def source_cost(self) -> int:
        return len(self.source_terms)

    @property
    def target_cost(self) -> int:
        return len(self.target_terms)

    def to_data(self, *, include_terms: bool = True) -> dict[str, object]:
        return {
            "transport_id": self.transport_id,
            "lift_id": self.lift_id,
            "molecule_ordinal": self.molecule_ordinal,
            "molecule_id": self.molecule_id,
            "goal_pair": list(self.goal_pair),
            "source_cost": self.source_cost,
            "target_cost": self.target_cost,
            "terms": ([term.to_data() for term in self.terms]
                      if include_terms else []),
            "boundary_entries": [list(row) for row in self.boundary_entries],
            "junction_source_entries": [list(row)
                                        for row in self.junction_source_entries],
            "junction_target_entries": [list(row)
                                        for row in self.junction_target_entries],
            "provenance_count": len(self.provenances),
        }


@dataclass(frozen=True, slots=True)
class TargetedSignedRelation:
    relation_id: str
    source_corner_ordinal: int
    local_atom_index: int
    class_id: str
    support_columns: tuple[int, int, int]
    demanded_support_columns: tuple[int, ...]
    terms: tuple[ExactPresentationTerm, ExactPresentationTerm,
                 ExactPresentationTerm]

    def __post_init__(self) -> None:
        _require(type(self.relation_id) is str and len(self.relation_id) == 64,
                 "targeted relation ID is malformed")
        _require(0 <= self.source_corner_ordinal < 7
                 and 0 <= self.local_atom_index < 3_000,
                 "targeted relation source is invalid")
        _require(type(self.class_id) is str and len(self.class_id) == 64,
                 "targeted relation local class ID is malformed")
        _require(self.support_columns == tuple(sorted(set(self.support_columns)))
                 and len(self.support_columns) == 3
                 and tuple(sorted(term.column_index for term in self.terms))
                 == self.support_columns,
                 "targeted relation support binding is malformed")
        _require(self.demanded_support_columns
                 == tuple(sorted(set(self.demanded_support_columns)))
                 and set(self.demanded_support_columns) <= set(self.support_columns)
                 and self.demanded_support_columns,
                 "targeted relation has no canonical demanded support incidence")
        _require(not add_sparse(*(term.signed_entries for term in self.terms)),
                 "targeted signed relation does not sum to zero")
        expected = stable_digest({
            "schema": "plan15_targeted_signed_relation_v1",
            "corner": self.source_corner_ordinal,
            "local_atom": self.local_atom_index,
            "class_id": self.class_id,
            "support_columns": list(self.support_columns),
            "demanded_support_columns": list(
                self.demanded_support_columns
            ),
            "relation": [[list(row) for row in entries]
                         for entries in relation_key(self.terms)],
        })
        _require(self.relation_id == expected,
                 "targeted relation ID does not bind its literal relation")

    def to_data(self, *, include_terms: bool = False) -> dict[str, object]:
        return {
            "relation_id": self.relation_id,
            "source_corner_ordinal": self.source_corner_ordinal,
            "local_atom_index": self.local_atom_index,
            "class_id": self.class_id,
            "support_columns": list(self.support_columns),
            "demanded_support_columns": list(self.demanded_support_columns),
            "terms": ([term.to_data() for term in self.terms]
                      if include_terms else []),
        }


@dataclass(frozen=True, slots=True)
class TargetedSigningIncidence:
    incidence_id: str
    relation_id: str
    source_corner_ordinal: int
    local_atom_index: int
    class_id: str
    demand_transport_id: str
    demanded_column: int
    demanded_support_columns: tuple[int, ...]
    relation_orientation: int
    terms: tuple[ExactPresentationTerm, ExactPresentationTerm,
                 ExactPresentationTerm]
    classification: str
    applicability_reason: str

    def __post_init__(self) -> None:
        _require(type(self.incidence_id) is str and len(self.incidence_id) == 64,
                 "targeted incidence ID is malformed")
        _require(type(self.relation_id) is str and len(self.relation_id) == 64,
                 "targeted incidence parent relation ID is malformed")
        _require(0 <= self.source_corner_ordinal < 7
                 and 0 <= self.local_atom_index < 3_000,
                 "targeted incidence source is invalid")
        _require(type(self.class_id) is str and len(self.class_id) == 64
                 and type(self.demand_transport_id) is str
                 and len(self.demand_transport_id) == 64,
                 "targeted incidence class or demand ID is malformed")
        _require(0 <= self.demanded_column < 91_125
                 and self.relation_orientation in (-1, 1),
                 "targeted incidence endpoint or orientation is invalid")
        _require(self.demanded_column
                 in {term.column_index for term in self.terms},
                 "targeted incidence demanded column is absent")
        _require(
            self.demanded_support_columns
            == tuple(sorted(set(self.demanded_support_columns)))
            and self.demanded_column in self.demanded_support_columns
            and set(self.demanded_support_columns)
            <= {term.column_index for term in self.terms},
            "targeted incidence demanded-support binding is malformed",
        )
        _require(not add_sparse(*(term.signed_entries for term in self.terms)),
                 "targeted signing incidence is not a zero relation")
        _require(self.classification in {
            "direct_entry", "abstract_exact_incidence",
        }, "targeted incidence classification is invalid")
        _require(type(self.applicability_reason) is str
                 and self.applicability_reason,
                 "targeted incidence applicability reason is missing")
        unoriented = tuple(sorted((
            term if self.relation_orientation == 1
            else term.with_presentation_sign(-term.presentation_sign)
            for term in self.terms
        ), key=lambda row: row.canonical_key))
        support = tuple(sorted(term.column_index for term in unoriented))
        parent = stable_digest({
            "schema": "plan15_targeted_signed_relation_v1",
            "corner": self.source_corner_ordinal,
            "local_atom": self.local_atom_index,
            "class_id": self.class_id,
            "support_columns": list(support),
            "demanded_support_columns": list(self.demanded_support_columns),
            "relation": [[list(row) for row in entries]
                         for entries in relation_key(unoriented)],
        })
        _require(self.relation_id == parent,
                 "targeted incidence parent relation does not bind its terms")
        expected = stable_digest({
            "schema": "plan15_targeted_signing_incidence_v1",
            "relation_id": self.relation_id,
            "transport_id": self.demand_transport_id,
            "demanded_column": self.demanded_column,
            "demanded_support_columns": list(
                self.demanded_support_columns
            ),
            "orientation": self.relation_orientation,
            "classification": self.classification,
            "applicability_reason": self.applicability_reason,
        })
        _require(self.incidence_id == expected,
                 "targeted incidence ID does not bind its exact relation")

    def to_data(self, *, include_terms: bool = False) -> dict[str, object]:
        return {
            "incidence_id": self.incidence_id,
            "relation_id": self.relation_id,
            "source_corner_ordinal": self.source_corner_ordinal,
            "local_atom_index": self.local_atom_index,
            "class_id": self.class_id,
            "demand_transport_id": self.demand_transport_id,
            "demanded_column": self.demanded_column,
            "relation_orientation": self.relation_orientation,
            "classification": self.classification,
            "applicability_reason": self.applicability_reason,
            "terms": ([term.to_data() for term in self.terms]
                      if include_terms else []),
        }


__all__ = [
    "EmbeddedLift", "JunctionTransport", "LocalLiftClass",
    "PLAN15_SCHEMA_VERSION", "Plan15RecordError", "SigningActionProvenance",
    "TargetedSignedRelation", "TargetedSigningIncidence", "relation_digest",
    "relation_key",
]
