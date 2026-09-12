#!/usr/bin/env python3
"""Exact closed relations induced by Plan 14's selected open fibers.

An open molecule is deliberately *not* an executable bridge operation.  If
``P`` and ``V`` are the primitive and a one-step presentation of the same
boundary ``B``, however, then

``P_target - P_source = B = V_target - V_source``

and hence ``P_source + V_target = P_target + V_source``.  This module expands
that subtraction literally, cancels equal rank-one occurrences, and only then
constructs a :class:`~plan28_bridge_records.BridgeNode`.  Thus a sparse tensor
defect is never mislabeled as an observational byproduct or a physical
cooutput.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Mapping, Sequence

from exact_linalg import Z
from plan14_records import (
    SparseEntries, add_sparse, negate_sparse, sparse_digest,
)
from plan17_records import TermWitness, term_sum
from plan28_bridge_records import (
    BridgeNode, canonical_terms, valid_id, witness_counter,
)
from tensor_scheme import MatrixFormat, RankOneTerm
from u3_branch import stable_digest
from u3_plan14_atoms import (
    AtomShell, ExactPresentationTerm, PresentationNode,
    SubstitutionProvenance, compile_atom_shell,
)
from u3_plan14_molecules import open_seed_molecules
from u3_plan18_cover import witness_from_rank_one


EXPECTED_SELECTED_MOLECULE_COUNT = 4
EXPECTED_SELECTED_VARIANT_COUNT = 143
EXPECTED_APPLICABLE_VARIANT_COUNT = 18
EXPECTED_JUNCTION_VARIANT_COUNT = 1
EXPECTED_NATURAL_DIRECTED_RELATION_COUNT = 104
EXPECTED_UNDIRECTED_RELATION_COUNT = 103
EXPECTED_REVERSIBLE_NODE_COUNT = 206
EXPECTED_DIRECTED_DERIVATION_COUNT = 286


class Plan28RelativeError(ValueError):
    """The selected relative shelf or one of its exact closures is invalid."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan28RelativeError(message)


def _field(row: object, name: str, default: object = None) -> object:
    return row.get(name, default) if isinstance(row, Mapping) else getattr(
        row, name, default,
    )


def _term_payload(terms: Sequence[TermWitness]) -> list[dict[str, object]]:
    return [row.to_data() for row in canonical_terms(terms)]


def _counter_payload(
    terms: Sequence[TermWitness],
) -> list[list[object]]:
    return [list(row) for row in witness_counter(terms)]


@lru_cache(maxsize=None)
def _witness(term: ExactPresentationTerm) -> TermWitness:
    space = MatrixFormat(3, 3, 3).tensor_space(Z)
    return witness_from_rank_one(
        term.column_index, RankOneTerm(space, term.factors),
    )


def _side(terms: Sequence[ExactPresentationTerm]) -> tuple[TermWitness, ...]:
    return canonical_terms(_witness(row) for row in terms)


def _cancel_common(
    required: Sequence[TermWitness], produced: Sequence[TermWitness],
) -> tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    left, right = Counter(required), Counter(produced)
    common = left & right
    left.subtract(common)
    right.subtract(common)
    return canonical_terms(left.elements()), canonical_terms(right.elements())


def selected_relative_molecules(
    molecules: Sequence[object] | None = None,
) -> tuple[object, ...]:
    """Select the same four profile/interface teachers as the port catalog."""

    rows = tuple(open_seed_molecules() if molecules is None else molecules)
    selected: dict[tuple[str, str], object] = {}
    for row in rows:
        key = (str(_field(row, "profile")), str(_field(row, "spatial_class")))
        selected.setdefault(key, row)
    result = tuple(selected[key] for key in sorted(selected))
    if molecules is None:
        _require(len(result) == EXPECTED_SELECTED_MOLECULE_COUNT,
                 "live selected molecule population changed")
    return result


def close_relative_presentations(
    primitive: PresentationNode, variant: PresentationNode,
) -> tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    """Return the reduced natural orientation of ``primitive - variant``.

    The function is intentionally public and small so a checker can mutate a
    boundary or inner factor and observe semantic rejection before any bridge
    record is built.
    """

    _require(
        _field(primitive, "origin") == "primitive"
        and _field(variant, "origin") == "one_step"
        and _field(primitive, "molecule_id") == _field(variant, "molecule_id"),
        "relative closure needs one primitive and one variant in one fiber",
    )
    primitive_boundary = tuple(_field(primitive, "boundary_entries", ()))
    variant_boundary = tuple(_field(variant, "boundary_entries", ()))
    _require(
        bool(primitive_boundary)
        and primitive_boundary == variant_boundary
        and not add_sparse(primitive_boundary, negate_sparse(variant_boundary)),
        "relative closure did not cancel one exact nonzero boundary",
    )
    p_source = _side(tuple(_field(primitive, "source_terms", ())))
    p_target = _side(tuple(_field(primitive, "target_terms", ())))
    v_source = _side(tuple(_field(variant, "source_terms", ())))
    v_target = _side(tuple(_field(variant, "target_terms", ())))
    required, produced = _cancel_common(
        p_source + v_target, p_target + v_source,
    )
    _require(
        bool(required) and bool(produced)
        and term_sum(required) == term_sum(produced),
        "primitive-minus-variant did not yield a nontrivial exact equality",
    )
    return required, produced


def _undirected_id(
    left: Sequence[TermWitness], right: Sequence[TermWitness],
) -> str:
    sides = sorted((_counter_payload(left), _counter_payload(right)))
    return stable_digest({
        "schema": "plan28_relative_undirected_relation_v1",
        "sides": sides,
    })


def _directed_operation_id(
    required: Sequence[TermWitness], produced: Sequence[TermWitness],
) -> str:
    return stable_digest({
        "schema": "plan28_relative_directed_relation_v1",
        "required": _counter_payload(required),
        "produced": _counter_payload(produced),
    })


def _substitution_id(row: SubstitutionProvenance) -> str:
    return stable_digest({
        "schema": "plan28_relative_substitution_provenance_v1",
        "provenance": row.to_data(),
    })


@dataclass(frozen=True, slots=True)
class RelativeBoundaryFiber:
    fiber_id: str
    molecule_ordinal: int
    molecule_id: str
    profile: str
    spatial_class: str
    boundary_entries: SparseEntries = field(compare=False, repr=False)
    boundary_sha256: str
    primitive_node_id: str
    primitive_presentation_sha256: str
    variant_node_ids: tuple[str, ...]
    variant_presentation_sha256s: tuple[str, ...]
    applicable_variant_count: int
    junction_variant_count: int

    def __post_init__(self) -> None:
        _require(
            valid_id(self.fiber_id)
            and type(self.molecule_ordinal) is int
            and self.molecule_ordinal >= 0
            and self.molecule_id
            and self.profile and self.spatial_class
            and bool(self.boundary_entries)
            and self.boundary_sha256 == sparse_digest(self.boundary_entries)
            and valid_id(self.primitive_presentation_sha256)
            and self.variant_node_ids == tuple(sorted(set(
                self.variant_node_ids
            )))
            and self.variant_presentation_sha256s == tuple(sorted(set(
                self.variant_presentation_sha256s
            )))
            and len(self.variant_node_ids)
            == len(self.variant_presentation_sha256s)
            and 0 <= self.applicable_variant_count <= len(self.variant_node_ids)
            and 0 <= self.junction_variant_count <= len(self.variant_node_ids)
            and self.fiber_id == stable_digest(self._payload()),
            "relative boundary fiber lost a primitive, variant, or boundary",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan28_relative_boundary_fiber_v1",
            "molecule_ordinal": self.molecule_ordinal,
            "molecule_id": self.molecule_id,
            "profile": self.profile,
            "spatial_class": self.spatial_class,
            "boundary_sha256": self.boundary_sha256,
            "primitive_node_id": self.primitive_node_id,
            "primitive_presentation_sha256": (
                self.primitive_presentation_sha256
            ),
            "variant_node_ids": list(self.variant_node_ids),
            "variant_presentation_sha256s": list(
                self.variant_presentation_sha256s
            ),
            "applicable_variant_count": self.applicable_variant_count,
            "junction_variant_count": self.junction_variant_count,
        }

    def to_data(self) -> dict[str, object]:
        return {
            **self._payload(), "fiber_id": self.fiber_id,
            "boundary_entries": [list(row) for row in self.boundary_entries],
            "variant_count": len(self.variant_node_ids),
        }


@dataclass(frozen=True, slots=True)
class RelativeDerivation:
    derivation_id: str
    fiber_id: str
    molecule_id: str
    primitive_node_id: str
    primitive_presentation_sha256: str
    variant_node_id: str
    variant_presentation_sha256: str
    orientation: int
    boundary_entries: SparseEntries = field(compare=False, repr=False)
    boundary_sha256: str
    required_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    produced_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    undirected_relation_id: str
    directed_operation_id: str
    bridge_node_id: str
    substitution_provenance_ids: tuple[str, ...]
    atom_relation_sha256s: tuple[str, ...]
    substitution_provenances: tuple[SubstitutionProvenance, ...] = field(
        compare=False, repr=False,
    )
    teacher_coordinate_block_applicable: bool
    teacher_applicability_reason: str
    teacher_junction_term_count: int

    def __post_init__(self) -> None:
        _require(
            all(valid_id(row) for row in (
                self.derivation_id, self.fiber_id,
                self.primitive_presentation_sha256,
                self.variant_presentation_sha256,
                self.undirected_relation_id, self.directed_operation_id,
                self.bridge_node_id,
            ))
            and self.molecule_id and self.primitive_node_id
            and self.variant_node_id and self.orientation in (-1, 1)
            and bool(self.boundary_entries)
            and self.boundary_sha256 == sparse_digest(self.boundary_entries)
            and self.required_terms == canonical_terms(self.required_terms)
            and self.produced_terms == canonical_terms(self.produced_terms)
            and self.required_terms and self.produced_terms
            and term_sum(self.required_terms) == term_sum(self.produced_terms)
            and self.undirected_relation_id == _undirected_id(
                self.required_terms, self.produced_terms,
            )
            and self.directed_operation_id == _directed_operation_id(
                self.required_terms, self.produced_terms,
            )
            and self.substitution_provenance_ids
            == tuple(sorted(set(self.substitution_provenance_ids)))
            and self.substitution_provenance_ids == tuple(sorted(
                _substitution_id(row) for row in self.substitution_provenances
            ))
            and self.atom_relation_sha256s == tuple(sorted(set(
                self.atom_relation_sha256s
            )))
            and self.atom_relation_sha256s == tuple(sorted({
                row.atom_relation_sha256
                for row in self.substitution_provenances
            }))
            and type(self.teacher_coordinate_block_applicable) is bool
            and self.teacher_applicability_reason
            and type(self.teacher_junction_term_count) is int
            and self.teacher_junction_term_count >= 0
            and self.derivation_id == stable_digest(self._identity_payload()),
            "relative derivation lost exact sides or expanded provenance",
        )

    def _identity_payload(self) -> dict[str, object]:
        return {
            "schema": "plan28_relative_derivation_v1",
            "fiber_id": self.fiber_id, "molecule_id": self.molecule_id,
            "primitive_node_id": self.primitive_node_id,
            "primitive_presentation_sha256": (
                self.primitive_presentation_sha256
            ),
            "variant_node_id": self.variant_node_id,
            "variant_presentation_sha256": self.variant_presentation_sha256,
            "orientation": self.orientation,
            "boundary_sha256": self.boundary_sha256,
            "required_counter": _counter_payload(self.required_terms),
            "produced_counter": _counter_payload(self.produced_terms),
            "undirected_relation_id": self.undirected_relation_id,
            "directed_operation_id": self.directed_operation_id,
            "substitution_provenance_ids": list(
                self.substitution_provenance_ids
            ),
            "atom_relation_sha256s": list(self.atom_relation_sha256s),
            "teacher_coordinate_block_applicable": (
                self.teacher_coordinate_block_applicable
            ),
            "teacher_applicability_reason": self.teacher_applicability_reason,
            "teacher_junction_term_count": self.teacher_junction_term_count,
        }

    def to_data(self, *, include_terms: bool = False) -> dict[str, object]:
        result = {
            **self._identity_payload(), "derivation_id": self.derivation_id,
            "bridge_node_id": self.bridge_node_id,
        }
        if include_terms:
            result.update({
                "boundary_entries": [list(row)
                                     for row in self.boundary_entries],
                "required_terms": _term_payload(self.required_terms),
                "produced_terms": _term_payload(self.produced_terms),
                "substitution_provenances": [
                    row.to_data() for row in self.substitution_provenances
                ],
            })
        return result


@dataclass(frozen=True, slots=True)
class RelativeRelation:
    relation_id: str
    side_a_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    side_b_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    directed_node_ids: tuple[str, str]
    derivation_ids_by_node: tuple[tuple[str, tuple[str, ...]], ...]
    boundary_fiber_ids: tuple[str, ...]
    molecule_ids: tuple[str, ...]
    variant_node_ids: tuple[str, ...]

    def __post_init__(self) -> None:
        sides = tuple(sorted(
            (self.side_a_terms, self.side_b_terms), key=witness_counter,
        ))
        _require(
            self.side_a_terms == canonical_terms(self.side_a_terms)
            and self.side_b_terms == canonical_terms(self.side_b_terms)
            and self.side_a_terms and self.side_b_terms
            and term_sum(self.side_a_terms) == term_sum(self.side_b_terms)
            and (self.side_a_terms, self.side_b_terms) == sides
            and self.relation_id == _undirected_id(
                self.side_a_terms, self.side_b_terms,
            )
            and len(set(self.directed_node_ids)) == 2
            and all(valid_id(row) for row in self.directed_node_ids)
            and tuple(row for row, _ids in self.derivation_ids_by_node)
            == self.directed_node_ids
            and all(ids == tuple(sorted(set(ids))) and ids
                    and all(valid_id(value) for value in ids)
                    for _row, ids in self.derivation_ids_by_node)
            and self.boundary_fiber_ids == tuple(sorted(set(
                self.boundary_fiber_ids
            )))
            and self.molecule_ids == tuple(sorted(set(self.molecule_ids)))
            and self.variant_node_ids == tuple(sorted(set(
                self.variant_node_ids
            ))),
            "relative relation lost reversibility, sides, or preimages",
        )

    def to_data(self, *, include_terms: bool = False) -> dict[str, object]:
        result: dict[str, object] = {
            "schema": "plan28_relative_relation_v1",
            "relation_id": self.relation_id,
            "side_a_counter": _counter_payload(self.side_a_terms),
            "side_b_counter": _counter_payload(self.side_b_terms),
            "directed_node_ids": list(self.directed_node_ids),
            "derivation_ids_by_node": [
                [node_id, list(ids)]
                for node_id, ids in self.derivation_ids_by_node
            ],
            "boundary_fiber_ids": list(self.boundary_fiber_ids),
            "molecule_ids": list(self.molecule_ids),
            "variant_node_ids": list(self.variant_node_ids),
        }
        if include_terms:
            result["side_a_terms"] = _term_payload(self.side_a_terms)
            result["side_b_terms"] = _term_payload(self.side_b_terms)
        return result


@dataclass(frozen=True, slots=True)
class RelativeMoleculeAudit:
    selected_molecule_count: int
    boundary_fiber_count: int
    primitive_count: int
    variant_count: int
    applicable_variant_count: int
    junction_variant_count: int
    raw_nonzero_boundary_count: int
    raw_bridge_node_count: int
    natural_directed_relation_count: int
    undirected_relation_count: int
    reversible_node_count: int
    directed_derivation_count: int
    variant_cost_counts: tuple[tuple[tuple[int, int], int], ...]
    node_cost_counts: tuple[tuple[tuple[int, int], int], ...]
    complete: bool
    audit_id: str = ""

    @classmethod
    def create(cls, **values: object) -> "RelativeMoleculeAudit":
        row = object.__new__(cls)
        for name in cls.__dataclass_fields__:  # type: ignore[attr-defined]
            if name != "audit_id":
                object.__setattr__(row, name, values[name])
        object.__setattr__(row, "audit_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    def __post_init__(self) -> None:
        _require(
            self.selected_molecule_count == EXPECTED_SELECTED_MOLECULE_COUNT
            and self.boundary_fiber_count == EXPECTED_SELECTED_MOLECULE_COUNT
            and self.primitive_count == EXPECTED_SELECTED_MOLECULE_COUNT
            and self.variant_count == EXPECTED_SELECTED_VARIANT_COUNT
            and self.applicable_variant_count
            == EXPECTED_APPLICABLE_VARIANT_COUNT
            and self.junction_variant_count == EXPECTED_JUNCTION_VARIANT_COUNT
            and self.raw_nonzero_boundary_count
            == EXPECTED_SELECTED_MOLECULE_COUNT
            and self.raw_bridge_node_count == 0
            and self.natural_directed_relation_count
            == EXPECTED_NATURAL_DIRECTED_RELATION_COUNT
            and self.undirected_relation_count
            == EXPECTED_UNDIRECTED_RELATION_COUNT
            and self.reversible_node_count == EXPECTED_REVERSIBLE_NODE_COUNT
            and self.directed_derivation_count
            == EXPECTED_DIRECTED_DERIVATION_COUNT
            and self.variant_cost_counts == (((2, 2), 122), ((3, 1), 21))
            and self.node_cost_counts == (((1, 2), 103), ((2, 1), 103))
            and self.complete is True and valid_id(self.audit_id)
            and self.audit_id == stable_digest(self._payload()),
            "relative molecule audit differs from the complete 4/143 shelf",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan28_relative_molecule_audit_v1",
            "selected_molecule_count": self.selected_molecule_count,
            "boundary_fiber_count": self.boundary_fiber_count,
            "primitive_count": self.primitive_count,
            "variant_count": self.variant_count,
            "applicable_variant_count": self.applicable_variant_count,
            "junction_variant_count": self.junction_variant_count,
            "raw_nonzero_boundary_count": self.raw_nonzero_boundary_count,
            "raw_bridge_node_count": self.raw_bridge_node_count,
            "natural_directed_relation_count": (
                self.natural_directed_relation_count
            ),
            "undirected_relation_count": self.undirected_relation_count,
            "reversible_node_count": self.reversible_node_count,
            "directed_derivation_count": self.directed_derivation_count,
            "variant_cost_counts": [
                [list(cost), count] for cost, count in self.variant_cost_counts
            ],
            "node_cost_counts": [
                [list(cost), count] for cost, count in self.node_cost_counts
            ],
            "complete": self.complete,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "audit_id": self.audit_id}


@dataclass(frozen=True, slots=True)
class RelativeDemandIncidence:
    demand_id: str
    bridge_node_id: str
    directed_operation_id: str
    produced_missing_terms: tuple[TermWitness, ...] = field(
        compare=False, repr=False,
    )
    required_cooutput_terms: tuple[TermWitness, ...] = field(
        compare=False, repr=False,
    )
    derivation_ids: tuple[str, ...]
    incidence_id: str = ""

    @classmethod
    def create(cls, **values: object) -> "RelativeDemandIncidence":
        row = object.__new__(cls)
        for name in cls.__dataclass_fields__:  # type: ignore[attr-defined]
            if name != "incidence_id":
                object.__setattr__(row, name, values[name])
        object.__setattr__(row, "incidence_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    def __post_init__(self) -> None:
        _require(
            valid_id(self.demand_id) and valid_id(self.bridge_node_id)
            and valid_id(self.directed_operation_id)
            and self.produced_missing_terms
            == canonical_terms(self.produced_missing_terms)
            and self.produced_missing_terms
            and self.required_cooutput_terms
            == canonical_terms(self.required_cooutput_terms)
            and self.derivation_ids == tuple(sorted(set(self.derivation_ids)))
            and self.derivation_ids
            and all(valid_id(row) for row in self.derivation_ids)
            and self.incidence_id == stable_digest(self._payload()),
            "relative demand incidence is not an exact initial producer hit",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan28_relative_initial_demand_incidence_v1",
            "demand_id": self.demand_id,
            "bridge_node_id": self.bridge_node_id,
            "directed_operation_id": self.directed_operation_id,
            "produced_missing_counter": _counter_payload(
                self.produced_missing_terms
            ),
            "required_cooutput_counter": _counter_payload(
                self.required_cooutput_terms
            ),
            "derivation_ids": list(self.derivation_ids),
        }

    def to_data(self, *, include_terms: bool = False) -> dict[str, object]:
        result = {**self._payload(), "incidence_id": self.incidence_id}
        if include_terms:
            result["produced_missing_terms"] = _term_payload(
                self.produced_missing_terms
            )
            result["required_cooutput_terms"] = _term_payload(
                self.required_cooutput_terms
            )
        return result


@dataclass(frozen=True, slots=True)
class RelativeMoleculeCatalog:
    fibers: tuple[RelativeBoundaryFiber, ...]
    primitive_nodes: tuple[PresentationNode, ...] = field(
        compare=False, repr=False,
    )
    variant_nodes: tuple[PresentationNode, ...] = field(
        compare=False, repr=False,
    )
    derivations: tuple[RelativeDerivation, ...] = field(
        compare=False, repr=False,
    )
    relations: tuple[RelativeRelation, ...] = field(compare=False, repr=False)
    bridge_nodes: tuple[BridgeNode, ...] = field(compare=False, repr=False)
    audit: RelativeMoleculeAudit
    catalog_id: str = ""

    @classmethod
    def create(cls, **values: object) -> "RelativeMoleculeCatalog":
        row = object.__new__(cls)
        for name in cls.__dataclass_fields__:  # type: ignore[attr-defined]
            if name != "catalog_id":
                object.__setattr__(row, name, values[name])
        object.__setattr__(row, "catalog_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    def __post_init__(self) -> None:
        node_ids = {row.node_id for row in self.bridge_nodes}
        derivation_ids = {row.derivation_id for row in self.derivations}
        _require(
            len(self.fibers) == self.audit.boundary_fiber_count
            and len(self.primitive_nodes) == self.audit.primitive_count
            and len(self.variant_nodes) == self.audit.variant_count
            and len(self.derivations) == self.audit.directed_derivation_count
            and len(self.relations) == self.audit.undirected_relation_count
            and len(self.bridge_nodes) == self.audit.reversible_node_count
            and len(node_ids) == len(self.bridge_nodes)
            and all(row.role == "relative_molecule"
                    and term_sum(row.required_terms)
                    == term_sum(row.produced_terms)
                    for row in self.bridge_nodes)
            and all(row.bridge_node_id in node_ids
                    for row in self.derivations)
            and {
                value for row in self.relations
                for _node, values in row.derivation_ids_by_node
                for value in values
            } == derivation_ids
            and self.catalog_id == stable_digest(self._payload()),
            "relative catalog lost a fiber, exact node, or derivation preimage",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan28_relative_molecule_catalog_v1",
            "fiber_ids": [row.fiber_id for row in self.fibers],
            "primitive_presentation_sha256s": [
                row.presentation_sha256 for row in self.primitive_nodes
            ],
            "variant_presentation_sha256s": [
                row.presentation_sha256 for row in self.variant_nodes
            ],
            "derivation_ids": [row.derivation_id for row in self.derivations],
            "relation_ids": [row.relation_id for row in self.relations],
            "bridge_node_ids": [row.node_id for row in self.bridge_nodes],
            "audit_id": self.audit.audit_id,
        }

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        return {
            **self._payload(), "catalog_id": self.catalog_id,
            "audit": self.audit.to_data(),
            "fibers": [row.to_data() for row in self.fibers],
            "relations": [row.to_data(include_terms=include_rows)
                          for row in self.relations] if include_rows else [],
            "derivations": [row.to_data(include_terms=include_rows)
                            for row in self.derivations]
            if include_rows else [],
            "bridge_nodes": [row.to_data(include_terms=include_rows)
                             for row in self.bridge_nodes]
            if include_rows else [],
        }


@dataclass(frozen=True, slots=True)
class _Draft:
    fiber_id: str
    primitive: PresentationNode
    variant: PresentationNode
    orientation: int
    boundary_sha256: str
    required: tuple[TermWitness, ...]
    produced: tuple[TermWitness, ...]
    relation_id: str
    operation_id: str
    substitution_ids: tuple[str, ...]
    atom_relation_ids: tuple[str, ...]
    derivation_id: str


def _draft(
    fiber_id: str, primitive: PresentationNode,
    variant: PresentationNode, orientation: int,
) -> _Draft:
    natural_required, natural_produced = close_relative_presentations(
        primitive, variant,
    )
    required, produced = (
        (natural_required, natural_produced) if orientation == 1
        else (natural_produced, natural_required)
    )
    relation_id = _undirected_id(required, produced)
    operation_id = _directed_operation_id(required, produced)
    substitutions = tuple(sorted(
        _substitution_id(row) for row in variant.provenances
    ))
    atom_ids = tuple(sorted({
        row.atom_relation_sha256 for row in variant.provenances
    }))
    payload = {
        "schema": "plan28_relative_derivation_v1",
        "fiber_id": fiber_id, "molecule_id": primitive.molecule_id,
        "primitive_node_id": primitive.node_id,
        "primitive_presentation_sha256": primitive.presentation_sha256,
        "variant_node_id": variant.node_id,
        "variant_presentation_sha256": variant.presentation_sha256,
        "orientation": orientation,
        "boundary_sha256": sparse_digest(primitive.boundary_entries),
        "required_counter": _counter_payload(required),
        "produced_counter": _counter_payload(produced),
        "undirected_relation_id": relation_id,
        "directed_operation_id": operation_id,
        "substitution_provenance_ids": list(substitutions),
        "atom_relation_sha256s": list(atom_ids),
        "teacher_coordinate_block_applicable": (
            variant.coordinate_block_applicable
        ),
        "teacher_applicability_reason": variant.applicability_reason,
        "teacher_junction_term_count": variant.junction_term_count,
    }
    preimage_id = stable_digest(payload)
    return _Draft(
        fiber_id, primitive, variant, orientation,
        sparse_digest(primitive.boundary_entries), required, produced,
        relation_id, operation_id, substitutions, atom_ids, preimage_id,
    )


def _bridge_node(
    operation_id: str, relation_id: str,
    required: tuple[TermWitness, ...], produced: tuple[TermWitness, ...],
    drafts: Sequence[_Draft],
) -> BridgeNode:
    columns = tuple(sorted({
        row.column for row in required + produced
    }))
    _require(1 <= len(columns) <= 4,
             "relative relation exceeds the bounded interface width")
    provenance = {
        relation_id, *(row.derivation_id for row in drafts),
        *(row.fiber_id for row in drafts),
        *(row.primitive.presentation_sha256 for row in drafts),
        *(row.variant.presentation_sha256 for row in drafts),
        *(value for row in drafts for value in row.substitution_ids),
        *(value for row in drafts for value in row.atom_relation_ids),
    }
    resource_id = stable_digest({
        "schema": "plan28_relative_relation_resource_v1",
        "relation_id": relation_id,
    })
    return BridgeNode.create(
        operation_id=operation_id, role="relative_molecule",
        required_terms=required, produced_terms=produced,
        resource_ids=(resource_id,),
        provenance_ids=tuple(sorted(provenance)),
        observational_byproducts=(),
        physical_cooutput_terms=produced,
        joint_realization_id=relation_id,
        interface_width=len(columns),
    )


def _fiber(
    molecule_ordinal: int, molecule: object, primitive: PresentationNode,
    variants: Sequence[PresentationNode],
) -> RelativeBoundaryFiber:
    boundary = tuple(_field(molecule, "boundary_entries", ()))
    boundary_sha256 = sparse_digest(boundary)
    values = {
        "molecule_ordinal": molecule_ordinal,
        "molecule_id": str(_field(molecule, "molecule_id")),
        "profile": str(_field(molecule, "profile")),
        "spatial_class": str(_field(molecule, "spatial_class")),
        "boundary_sha256": boundary_sha256,
        "primitive_node_id": primitive.node_id,
        "primitive_presentation_sha256": primitive.presentation_sha256,
        "variant_node_ids": sorted(row.node_id for row in variants),
        "variant_presentation_sha256s": sorted(
            row.presentation_sha256 for row in variants
        ),
        "applicable_variant_count": sum(
            row.coordinate_block_applicable for row in variants
        ),
        "junction_variant_count": sum(
            row.junction_term_count > 0 for row in variants
        ),
    }
    fiber_id = stable_digest({
        "schema": "plan28_relative_boundary_fiber_v1", **values,
    })
    return RelativeBoundaryFiber(
        fiber_id, molecule_ordinal, values["molecule_id"],
        values["profile"], values["spatial_class"], boundary,
        boundary_sha256, primitive.node_id, primitive.presentation_sha256,
        tuple(values["variant_node_ids"]),
        tuple(values["variant_presentation_sha256s"]),
        int(values["applicable_variant_count"]),
        int(values["junction_variant_count"]),
    )


@lru_cache(maxsize=1)
def compile_relative_molecule_catalog() -> RelativeMoleculeCatalog:
    """Compile the complete finite 4-fiber relative-operation shelf."""

    molecules = tuple(open_seed_molecules())
    selected = selected_relative_molecules(molecules)
    selected_ids = {str(_field(row, "molecule_id")) for row in selected}
    molecule_ordinal = {
        str(_field(row, "molecule_id")): ordinal
        for ordinal, row in enumerate(molecules)
    }
    shell: AtomShell = compile_atom_shell()
    _require(shell.variant_status == "complete",
             "Plan-14 one-step atom shell is incomplete")
    primitives = tuple(sorted((
        row for row in shell.primitive_nodes
        if row.molecule_id in selected_ids
    ), key=lambda row: row.molecule_id))
    variants = tuple(sorted((
        row for row in shell.variant_nodes if row.molecule_id in selected_ids
    ), key=lambda row: (row.molecule_id, row.node_id)))
    primitive_by_molecule = {row.molecule_id: row for row in primitives}
    variants_by_molecule: dict[str, list[PresentationNode]] = defaultdict(list)
    for row in variants:
        variants_by_molecule[row.molecule_id].append(row)
    molecule_by_id = {str(_field(row, "molecule_id")): row for row in selected}
    fibers = tuple(sorted((
        _fiber(
            molecule_ordinal[molecule_id], molecule_by_id[molecule_id],
            primitive_by_molecule[molecule_id],
            variants_by_molecule[molecule_id],
        )
        for molecule_id in sorted(selected_ids)
    ), key=lambda row: row.fiber_id))
    fiber_by_molecule = {row.molecule_id: row for row in fibers}

    drafts = tuple(
        _draft(
            fiber_by_molecule[variant.molecule_id].fiber_id,
            primitive_by_molecule[variant.molecule_id], variant, orientation,
        )
        for variant in variants for orientation in (1, -1)
    )
    directed_groups: dict[
        tuple[tuple[tuple[str, int], ...], tuple[tuple[str, int], ...]],
        list[_Draft],
    ] = defaultdict(list)
    for row in drafts:
        directed_groups[(
            witness_counter(row.required), witness_counter(row.produced),
        )].append(row)
    bridge_nodes = []
    node_by_operation: dict[str, BridgeNode] = {}
    for _key, rows in sorted(directed_groups.items()):
        first = rows[0]
        _require(all(
            row.required == first.required
            and row.produced == first.produced
            and row.operation_id == first.operation_id
            and row.relation_id == first.relation_id
            for row in rows
        ), "directed relative quotient merged unequal literal relations")
        node = _bridge_node(
            first.operation_id, first.relation_id,
            first.required, first.produced, rows,
        )
        bridge_nodes.append(node)
        node_by_operation[first.operation_id] = node
    bridge_node_tuple = tuple(sorted(bridge_nodes, key=lambda row: row.node_id))

    derivations = []
    for draft in drafts:
        node = node_by_operation[draft.operation_id]
        payload = {
            "schema": "plan28_relative_derivation_v1",
            "fiber_id": draft.fiber_id,
            "molecule_id": draft.primitive.molecule_id,
            "primitive_node_id": draft.primitive.node_id,
            "primitive_presentation_sha256": (
                draft.primitive.presentation_sha256
            ),
            "variant_node_id": draft.variant.node_id,
            "variant_presentation_sha256": draft.variant.presentation_sha256,
            "orientation": draft.orientation,
            "boundary_sha256": draft.boundary_sha256,
            "required_counter": _counter_payload(draft.required),
            "produced_counter": _counter_payload(draft.produced),
            "undirected_relation_id": draft.relation_id,
            "directed_operation_id": draft.operation_id,
            "substitution_provenance_ids": list(draft.substitution_ids),
            "atom_relation_sha256s": list(draft.atom_relation_ids),
            "teacher_coordinate_block_applicable": (
                draft.variant.coordinate_block_applicable
            ),
            "teacher_applicability_reason": draft.variant.applicability_reason,
            "teacher_junction_term_count": draft.variant.junction_term_count,
        }
        derivations.append(RelativeDerivation(
            stable_digest(payload), draft.fiber_id,
            draft.primitive.molecule_id, draft.primitive.node_id,
            draft.primitive.presentation_sha256, draft.variant.node_id,
            draft.variant.presentation_sha256, draft.orientation,
            draft.primitive.boundary_entries, draft.boundary_sha256,
            draft.required, draft.produced, draft.relation_id,
            draft.operation_id, node.node_id, draft.substitution_ids,
            draft.atom_relation_ids, draft.variant.provenances,
            draft.variant.coordinate_block_applicable,
            draft.variant.applicability_reason,
            draft.variant.junction_term_count,
        ))
    derivation_tuple = tuple(sorted(
        derivations, key=lambda row: row.derivation_id,
    ))

    relation_groups: dict[str, list[RelativeDerivation]] = defaultdict(list)
    for row in derivation_tuple:
        relation_groups[row.undirected_relation_id].append(row)
    node_index = {row.node_id: row for row in bridge_node_tuple}
    relations = []
    for relation_id, rows in sorted(relation_groups.items()):
        node_ids = tuple(sorted({row.bridge_node_id for row in rows}))
        _require(len(node_ids) == 2,
                 "relative relation did not retain both orientations")
        side_rows = tuple(sorted((
            node_index[node_ids[0]].required_terms,
            node_index[node_ids[0]].produced_terms,
        ), key=witness_counter))
        relations.append(RelativeRelation(
            relation_id, side_rows[0], side_rows[1], node_ids,
            tuple((node_id, tuple(sorted(
                row.derivation_id for row in rows
                if row.bridge_node_id == node_id
            ))) for node_id in node_ids),
            tuple(sorted({row.fiber_id for row in rows})),
            tuple(sorted({row.molecule_id for row in rows})),
            tuple(sorted({row.variant_node_id for row in rows})),
        ))
    relation_tuple = tuple(relations)

    natural_directed_count = len({
        (witness_counter(row.required), witness_counter(row.produced))
        for row in drafts if row.orientation == 1
    })
    audit = RelativeMoleculeAudit.create(
        selected_molecule_count=len(selected),
        boundary_fiber_count=len(fibers), primitive_count=len(primitives),
        variant_count=len(variants),
        applicable_variant_count=sum(
            row.coordinate_block_applicable for row in variants
        ),
        junction_variant_count=sum(
            row.junction_term_count > 0 for row in variants
        ),
        raw_nonzero_boundary_count=sum(
            bool(_field(row, "boundary_entries", ())) for row in selected
        ),
        raw_bridge_node_count=0,
        natural_directed_relation_count=natural_directed_count,
        undirected_relation_count=len(relation_tuple),
        reversible_node_count=len(bridge_node_tuple),
        directed_derivation_count=len(derivation_tuple),
        variant_cost_counts=tuple(sorted(Counter(
            (row.source_cost, row.target_cost) for row in variants
        ).items())),
        node_cost_counts=tuple(sorted(Counter(
            (len(row.required_terms), len(row.produced_terms))
            for row in bridge_node_tuple
        ).items())),
        complete=True,
    )
    return RelativeMoleculeCatalog.create(
        fibers=fibers, primitive_nodes=primitives, variant_nodes=variants,
        derivations=derivation_tuple, relations=relation_tuple,
        bridge_nodes=bridge_node_tuple, audit=audit,
    )


def _intersection_terms(
    left: Sequence[TermWitness], right: Sequence[TermWitness],
) -> tuple[TermWitness, ...]:
    return canonical_terms((Counter(left) & Counter(right)).elements())


def initial_demand_incidence(
    catalog: RelativeMoleculeCatalog, demands: Sequence[object],
) -> tuple[RelativeDemandIncidence, ...]:
    """Index relative nodes that can produce an initially missing port.

    Required/cooutput intersections are retained as useful second-step data,
    but a row is emitted only for a literal produced/missing hit.  This matches
    the bridge parser's initial backward-causal choice and avoids promoting a
    merely deferred consumer to an initial supplier.
    """

    derivations_by_node: dict[str, list[str]] = defaultdict(list)
    for row in catalog.derivations:
        derivations_by_node[row.bridge_node_id].append(row.derivation_id)
    output = []
    for demand in demands:
        demand_id = str(_field(demand, "demand_id", ""))
        _require(valid_id(demand_id),
                 "relative incidence demand has no stable demand ID")
        missing = tuple(_field(
            demand, "missing_companions",
            _field(demand, "missing_terms", ()),
        ))
        cooutputs = tuple(_field(demand, "cooutputs", ()))
        _require(all(type(row) is TermWitness for row in missing + cooutputs),
                 "relative incidence demand lost literal witnesses")
        for node in catalog.bridge_nodes:
            produced_hits = _intersection_terms(node.produced_terms, missing)
            if not produced_hits:
                continue
            required_hits = _intersection_terms(node.required_terms, cooutputs)
            output.append(RelativeDemandIncidence.create(
                demand_id=demand_id, bridge_node_id=node.node_id,
                directed_operation_id=node.operation_id,
                produced_missing_terms=produced_hits,
                required_cooutput_terms=required_hits,
                derivation_ids=tuple(sorted(derivations_by_node[node.node_id])),
            ))
    return tuple(sorted(
        output, key=lambda row: (row.demand_id, row.bridge_node_id),
    ))


def relative_molecule_report(*, include_rows: bool = False) -> dict[str, object]:
    return compile_relative_molecule_catalog().to_data(
        include_rows=include_rows,
    )


__all__ = [
    "EXPECTED_APPLICABLE_VARIANT_COUNT",
    "EXPECTED_DIRECTED_DERIVATION_COUNT",
    "EXPECTED_JUNCTION_VARIANT_COUNT",
    "EXPECTED_NATURAL_DIRECTED_RELATION_COUNT",
    "EXPECTED_REVERSIBLE_NODE_COUNT",
    "EXPECTED_SELECTED_MOLECULE_COUNT",
    "EXPECTED_SELECTED_VARIANT_COUNT",
    "EXPECTED_UNDIRECTED_RELATION_COUNT",
    "Plan28RelativeError", "RelativeBoundaryFiber",
    "RelativeDemandIncidence", "RelativeDerivation",
    "RelativeMoleculeAudit", "RelativeMoleculeCatalog", "RelativeRelation",
    "close_relative_presentations", "compile_relative_molecule_catalog",
    "initial_demand_incidence", "relative_molecule_report",
    "selected_relative_molecules",
]
