#!/usr/bin/env python3
"""Symmetry-complete signing overlay and targeted affine sign census.

The inherited U2 certificate remains immutable.  This module materializes a
corner-relative overlay on the 96 exact supports forced by Plan 14, then
enumerates the complete unit-signing fibres only on weight-three supports
incident to the resulting junction-source demand.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from typing import Iterable, Mapping, Sequence

from gadget_universe import build_universe
from plan14_records import SparseEntries, add_sparse, negate_sparse
from plan15_records import (
    EmbeddedLift,
    JunctionTransport,
    LocalLiftClass,
    SigningActionProvenance,
    TargetedSignedRelation,
    TargetedSigningIncidence,
    relation_key,
)
from transition_presentation import _atom_sign_system, load_primary_atoms
from u3_branch import stable_digest
from u3_compiler import compile_columns
from u3_anchor import spatial_class
from u3_deficit_atlas import exact_anchor_stabilizer
from u3_moves import corner_embedding, embedded_move
from u3_plan14_atoms import (
    DECLARED_CORNERS,
    ExactPresentationTerm,
    _atom_terms,
    _canonical_terms,
    _primitive_terms,
    _substitute,
    compile_atom_shell,
)
from u3_plan14_molecules import open_seed_molecules
from u3_plan14_signing import (
    _local_lift_class,
    _pullback_sparse_to_u2,
)


MAX_TARGETED_SIGNING_CLASSES = 12_672


class Plan15SigningError(ValueError):
    """The coherent overlay or targeted affine census changed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan15SigningError(message)


@lru_cache(maxsize=1)
def _literal_coordinate_root_entries() -> Mapping[int, SparseEntries]:
    """Bind each coordinate-root column to its signed fixture tensor."""

    from plan6_fixtures import block26_u3_fixture

    fixture = block26_u3_fixture()
    output = {
        column: ExactPresentationTerm.from_factors(
            1, column, term.factors,
        ).signed_entries
        for column, term in zip(
            fixture.indices, fixture.decomposition.terms,
        )
    }
    _require(len(output) == 26,
             "literal coordinate root changed")
    return output


def _literal_coordinate_applicability(
    terms: Sequence[ExactPresentationTerm],
) -> tuple[bool, str]:
    """Apply an exact arrow to the signed block-26 decomposition literally."""

    root = _literal_coordinate_root_entries()
    source = tuple(term for term in terms if term.presentation_sign == -1)
    target = tuple(term for term in terms if term.presentation_sign == 1)
    if len({term.column_index for term in source}) != len(source):
        return False, "duplicate_source_column"
    if len({term.column_index for term in target}) != len(target):
        return False, "duplicate_target_column"
    records = compile_columns()
    for term in source:
        if root.get(term.column_index) != term.unsigned_entries:
            return False, "oriented_source_absent_from_signed_coordinate_block"
        if spatial_class(records[term.column_index]) == "pure":
            return False, "fixed_anchor_source_forbidden"
    untouched = set(root) - {term.column_index for term in source}
    if any(term.column_index in untouched for term in target):
        return False, "target_collision_with_untouched_block"
    return True, "applicable"


def _transform_sparse(
    entries: SparseEntries, permutation: Sequence[int],
) -> SparseEntries:
    return tuple(sorted((permutation[cell], coefficient)
                        for cell, coefficient in entries))


def _transform_term(term: ExactPresentationTerm, element: object) -> ExactPresentationTerm:
    factors = [[0] * 9 for _ in range(3)]
    for source_factor, vector in enumerate(term.factors):
        for position, coefficient in enumerate(vector):
            if not coefficient:
                continue
            target_factor, (row, column) = element.map_factor_entry(
                source_factor, (position // 3, position % 3),
            )
            _require(factors[target_factor][3 * row + column] == 0,
                     "symmetry action merged two factor entries")
            factors[target_factor][3 * row + column] = coefficient
    transformed = ExactPresentationTerm.from_factors(
        term.presentation_sign,
        element.column_image(term.column_index),
        tuple(tuple(vector) for vector in factors),
    )
    _require(
        transformed.signed_entries
        == _transform_sparse(term.signed_entries, element.cell_permutation()),
        "factor-level and cell-level symmetry actions disagree",
    )
    return transformed


def _transform_terms(
    terms: Iterable[ExactPresentationTerm], element: object,
) -> tuple[ExactPresentationTerm, ...]:
    return tuple(sorted((_transform_term(term, element) for term in terms),
                        key=lambda row: row.canonical_key))


def _lift_id(
    corner: tuple[tuple[int, int], tuple[int, int], tuple[int, int]],
    local_atom_index: int,
    support_columns: tuple[int, int, int],
    terms: Sequence[ExactPresentationTerm],
    local_class_id: str,
    orientation_to_local_class: int,
) -> str:
    return stable_digest({
        "schema": "plan15_embedded_lift_v1",
        "corner": [list(pair) for pair in corner],
        "local_atom_index": local_atom_index,
        "local_class_id": local_class_id,
        "orientation_to_local_class": orientation_to_local_class,
        "support_columns": list(support_columns),
        "relation": [[list(row) for row in entries]
                     for entries in relation_key(terms)],
    })


def _local_class_id(
    local_atom_index: int, entries: tuple[SparseEntries, ...],
) -> str:
    return stable_digest({
        "schema": "plan15_local_lift_class_v1",
        "local_atom_index": local_atom_index,
        "relation_entries": [[list(row) for row in value] for value in entries],
    })


def _local_class_entries(
    terms: Sequence[ExactPresentationTerm],
    corner: tuple[tuple[int, int], tuple[int, int], tuple[int, int]],
) -> tuple[SparseEntries, ...]:
    return _local_lift_class(
        tuple(term.signed_entries for term in terms), corner,
    )


def _transport_id(
    lift_id: str, molecule_id: str, goal_pair: tuple[int, int],
    terms: Sequence[ExactPresentationTerm], boundary: SparseEntries,
) -> str:
    return stable_digest({
        "schema": "plan15_junction_transport_v1",
        "lift_id": lift_id,
        "molecule_id": molecule_id,
        "goal_pair": list(goal_pair),
        "terms": [[list(row) for row in entries]
                  for entries in relation_key(terms)],
        "boundary": [list(row) for row in boundary],
    })


def _targeted_relation_id(
    corner_ordinal: int, atom_index: int, class_id: str,
    support_columns: tuple[int, int, int],
    terms: Sequence[ExactPresentationTerm],
    demanded_support_columns: tuple[int, ...],
) -> str:
    return stable_digest({
        "schema": "plan15_targeted_signed_relation_v1",
        "corner": corner_ordinal,
        "local_atom": atom_index,
        "class_id": class_id,
        "support_columns": list(support_columns),
        "demanded_support_columns": list(demanded_support_columns),
        "relation": [[list(row) for row in entries]
                     for entries in relation_key(terms)],
    })


def _gf2_rank(equations: Sequence[tuple[int, int]]) -> int:
    basis: dict[int, int] = {}
    for row, _ in equations:
        value = row
        while value:
            pivot = value.bit_length() - 1
            if pivot not in basis:
                basis[pivot] = value
                break
            value ^= basis[pivot]
    return len(basis)


def _solutions(
    equations: Sequence[tuple[int, int]], variable_count: int,
) -> tuple[int, ...]:
    output = tuple(
        value for value in range(1 << variable_count)
        if all(((row & value).bit_count() & 1) == rhs
               for row, rhs in equations)
    )
    _require(output, "affine signing system has no solution")
    return output


def _map_local_coordinate(
    factor: int, coordinate: tuple[int, int],
    corner: tuple[tuple[int, int], tuple[int, int], tuple[int, int]],
) -> tuple[int, int]:
    i_values, j_values, k_values = corner
    if factor == 0:
        return i_values[coordinate[0]], j_values[coordinate[1]]
    if factor == 1:
        return j_values[coordinate[0]], k_values[coordinate[1]]
    _require(factor == 2, "local factor must be A, B, or C")
    return i_values[coordinate[0]], k_values[coordinate[1]]


def _terms_for_solution(
    atom: tuple[int, ...], gadgets: Sequence[object], descriptors: Sequence[tuple],
    solution: int,
    corner: tuple[tuple[int, int], tuple[int, int], tuple[int, int]],
) -> tuple[ExactPresentationTerm, ExactPresentationTerm,
           ExactPresentationTerm]:
    embedding = corner_embedding(corner)
    terms = []
    descriptor_index = {
        (kind, slot, coordinate): index
        for index, (kind, slot, coordinate) in enumerate(descriptors)
    }
    for slot, local_column in enumerate(atom):
        gadget = gadgets[local_column]
        overall = descriptor_index[("overall", slot, None)]
        coefficient = -1 if ((solution >> overall) & 1) else 1
        factors = [[0] * 9 for _ in range(3)]
        for factor, side in enumerate(gadget):
            ordered = tuple(sorted(side))
            for ordinal, coordinate in enumerate(ordered):
                sign = 1
                if ordinal:
                    variable = descriptor_index[(factor, slot, coordinate)]
                    sign = -1 if ((solution >> variable) & 1) else 1
                row, column = _map_local_coordinate(factor, coordinate, corner)
                factors[factor][3 * row + column] = sign
        terms.append(ExactPresentationTerm.from_factors(
            coefficient, embedding[local_column],
            tuple(tuple(vector) for vector in factors),
        ))
    result = tuple(sorted(terms, key=lambda row: row.canonical_key))
    _require(len(result) == 3
             and not add_sparse(*(term.signed_entries for term in result)),
             "enumerated affine signing is not an exact weight-three relation")
    return result  # type: ignore[return-value]


@lru_cache(maxsize=None)
def _local_solution_classes(
    atom_index: int,
) -> tuple[tuple[int, tuple[tuple[int, tuple[int, ...]], ...]], ...]:
    """Return canonical solution representatives modulo exact reversal.

    The second component is a compact local occurrence description:
    `(coefficient, (factor-sign vectors))` for all three atom slots.  It is
    embedded into a declared corner only after support inversion.
    """

    atoms = load_primary_atoms()
    gadgets, *_ = build_universe(2, cap=2)
    atom = atoms[atom_index]
    equations, descriptors, variable_count = _atom_sign_system(atom, gadgets)
    rank = _gf2_rank(equations)
    nullity = variable_count - rank
    _require(nullity >= 1,
             "whole-relation reversal is absent from a signing fibre")
    # Build in the base corner solely to canonicalize exact local relations.
    by_key: dict[tuple[SparseEntries, ...], tuple[int, tuple]] = {}
    for solution in _solutions(equations, variable_count):
        terms = _terms_for_solution(
            atom, gadgets, descriptors, solution, DECLARED_CORNERS[0],
        )
        local_key = _local_class_entries(terms, DECLARED_CORNERS[0])
        compact = []
        for slot, local_column in enumerate(atom):
            overall_index = next(
                index for index, descriptor in enumerate(descriptors)
                if descriptor == ("overall", slot, None)
            )
            coefficient = -1 if ((solution >> overall_index) & 1) else 1
            local_factors = []
            gadget = gadgets[local_column]
            for factor, side in enumerate(gadget):
                vector = [0] * 4
                ordered = tuple(sorted(side))
                for ordinal, coordinate in enumerate(ordered):
                    sign = 1
                    if ordinal:
                        variable = next(
                            index for index, descriptor in enumerate(descriptors)
                            if descriptor == (factor, slot, coordinate)
                        )
                        sign = -1 if ((solution >> variable) & 1) else 1
                    vector[2 * coordinate[0] + coordinate[1]] = sign
                local_factors.append(tuple(vector))
            compact.append((coefficient, tuple(local_factors)))
        by_key.setdefault(local_key, (solution, tuple(compact)))
    _require(len(by_key) == 1 << (nullity - 1),
             "affine signing classes do not equal half the solution fibre")
    return tuple((solution, compact) for _, (solution, compact)
                 in sorted(by_key.items()))


def _terms_from_compact(
    atom: tuple[int, ...], compact: Sequence[tuple[int, Sequence[Sequence[int]]]],
    corner: tuple[tuple[int, int], tuple[int, int], tuple[int, int]],
) -> tuple[ExactPresentationTerm, ExactPresentationTerm,
           ExactPresentationTerm]:
    embedding = corner_embedding(corner)
    terms = []
    for local_column, (coefficient, local_factors) in zip(atom, compact):
        factors = [[0] * 9 for _ in range(3)]
        for factor, vector in enumerate(local_factors):
            for position, sign in enumerate(vector):
                if sign:
                    row, column = _map_local_coordinate(
                        factor, (position // 2, position % 2), corner,
                    )
                    factors[factor][3 * row + column] = sign
        terms.append(ExactPresentationTerm.from_factors(
            coefficient, embedding[local_column],
            tuple(tuple(vector) for vector in factors),
        ))
    result = tuple(sorted(terms, key=lambda row: row.canonical_key))
    _require(len(result) == 3
             and not add_sparse(*(term.signed_entries for term in result)),
             "compact local signing failed exact embedded replay")
    return result  # type: ignore[return-value]


@dataclass(frozen=True, slots=True)
class SigningOverlay:
    local_classes: tuple[LocalLiftClass, ...]
    embedded_lifts: tuple[EmbeddedLift, ...]
    transports: tuple[JunctionTransport, ...]
    equivariance_checks: int
    equivariance_violations: int
    free_orbit_count: int
    orbit_size_histogram: tuple[tuple[int, int], ...]

    def __post_init__(self) -> None:
        multiplicities = Counter(
            row.local_atom_index for row in self.local_classes
        )
        _require(
            len(self.local_classes) == 48
            and len(multiplicities) == 42
            and Counter(multiplicities.values()) == Counter({1: 36, 2: 6}),
            "coherent overlay lost a local lift class",
        )
        _require(
            len(self.embedded_lifts) == 96
            and len({row.lift_id for row in self.embedded_lifts}) == 96
            and len(self.transports) == 96
            and len({row.transport_id for row in self.transports}) == 96,
            "coherent overlay lift or transport population changed",
        )
        class_ids = {row.class_id for row in self.local_classes}
        lift_ids = {row.lift_id for row in self.embedded_lifts}
        _require(
            len(class_ids) == 48
            and all(row.local_class_id in class_ids
                    for row in self.embedded_lifts)
            and all(row.lift_id in lift_ids for row in self.transports),
            "coherent overlay contains an unbound class or lift",
        )
        _require(
            sum(len(row.provenances) for row in self.embedded_lifts) == 144
            and (self.equivariance_checks, self.equivariance_violations)
            == (576, 0),
            "coherent overlay provenance or equivariance coverage changed",
        )
        _require(
            self.free_orbit_count == 16
            and self.orbit_size_histogram == ((6, 16),),
            "coherent overlay is not sixteen free stabilizer orbits",
        )

    @property
    def overlay_sha256(self) -> str:
        return stable_digest(self.to_data(include_rows=False))

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        orbit_provenance = sum(len(row.provenances) for row in self.embedded_lifts)
        class_multiplicity = Counter(row.local_atom_index
                                     for row in self.local_classes)
        return {
            "kind": "plan15_coherent_signing_overlay",
            "status": "complete",
            "local_u2_atom_count": len(class_multiplicity),
            "local_lift_class_count": len(self.local_classes),
            "local_classes_per_atom_histogram": dict(sorted(Counter(
                class_multiplicity.values()
            ).items())),
            "inherited_selected_local_class_count": sum(
                row.inherited_selected for row in self.local_classes
            ),
            "nondestructive_additional_local_class_count": sum(
                not row.inherited_selected for row in self.local_classes
            ),
            "embedded_lift_count": len(self.embedded_lifts),
            "embedded_inherited_agreement_count": sum(
                row.inherited_agreement for row in self.embedded_lifts
            ),
            "embedded_inherited_disagreement_count": sum(
                not row.inherited_agreement for row in self.embedded_lifts
            ),
            "action_provenance_count": orbit_provenance,
            "transport_count": len(self.transports),
            "equivariance_checks": self.equivariance_checks,
            "equivariance_violations": self.equivariance_violations,
            "free_stabilizer_orbit_count": self.free_orbit_count,
            "stabilizer_orbit_size_histogram": dict(
                self.orbit_size_histogram
            ),
            "local_class_set_sha256": stable_digest(
                [row.class_id for row in self.local_classes]
            ),
            "embedded_lift_set_sha256": stable_digest(
                [row.lift_id for row in self.embedded_lifts]
            ),
            "transport_set_sha256": stable_digest(
                [row.transport_id for row in self.transports]
            ),
            "local_classes": ([row.to_data() for row in self.local_classes]
                              if include_rows else []),
            "embedded_lifts": ([row.to_data() for row in self.embedded_lifts]
                               if include_rows else []),
            "transports": ([row.to_data() for row in self.transports]
                           if include_rows else []),
        }


@lru_cache(maxsize=1)
def compile_signing_overlay() -> SigningOverlay:
    shell = compile_atom_shell()
    junction_nodes = tuple(
        node for node in shell.variant_nodes if node.junction_term_count
    )
    group = exact_anchor_stabilizer()
    _require(len(junction_nodes) == 24 and len(group) == 6,
             "Plan-14 junction seeds or exact stabilizer changed")
    sources_by_columns = defaultdict(list)
    for source in shell.sources:
        sources_by_columns[source.columns].append(source)
    molecules = open_seed_molecules()
    molecule_by_key = {
        (molecule.goal_pair, molecule.boundary_entries): (ordinal, molecule)
        for ordinal, molecule in enumerate(molecules)
    }

    actions = []
    for node in junction_nodes:
        provenance = node.provenances[0]
        source_relation = _atom_terms(embedded_move(
            provenance.source_corner, provenance.source_atom_index,
            include_signed=True,
        ))
        for group_index, element in enumerate(group):
            action_provenance = SigningActionProvenance(
                node.node_id, group_index, provenance.source_corner_ordinal,
                provenance.source_atom_index,
            )
            relation = _transform_terms(source_relation, element)
            presentation = _transform_terms(node.terms, element)
            permutation = element.cell_permutation()
            boundary = _transform_sparse(node.boundary_entries, permutation)
            goals = tuple(sorted(permutation[goal] for goal in node.goal_pair))
            _require(add_sparse(*(term.signed_entries for term in presentation))
                     == boundary,
                     "acted junction presentation changed its boundary")
            actions.append((
                tuple(sorted(term.column_index for term in relation)),
                relation, presentation, goals, boundary, action_provenance,
            ))
    _require(len(actions) == 144, "signing action attempt count changed")

    lift_actions: dict[tuple[int, int, int], list[tuple]] = defaultdict(list)
    for action in actions:
        lift_actions[action[0]].append(action)
    _require(len(lift_actions) == 96,
             "coherent support saturation is not 96 embedded objects")

    local_classes_by_key: dict[tuple[int, str], LocalLiftClass] = {}
    embedded = []
    lift_by_support = {}
    for support, rows in sorted(lift_actions.items()):
        relation = rows[0][1]
        _require(all(relation_key(row[1]) == relation_key(relation)
                     for row in rows),
                 "two action preimages assign different lifts to one support")
        candidates = tuple(sources_by_columns[support])
        _require(len(candidates) == 1,
                 "coherent support lacks a unique declared-shell atom")
        source = candidates[0]
        raw_local = tuple(sorted(
            _pullback_sparse_to_u2(term.signed_entries, source.source_corner)
            for term in relation
        ))
        reversed_local = tuple(sorted(negate_sparse(value) for value in raw_local))
        canonical_local = min(raw_local, reversed_local)
        orientation = 1 if raw_local == canonical_local else -1
        class_id = _local_class_id(source.source_atom_index, canonical_local)
        selected_relation = _atom_terms(embedded_move(
            source.source_corner, source.source_atom_index, include_signed=True,
        ))
        selected_class = _local_class_entries(
            selected_relation, source.source_corner,
        )
        selected_class_id = _local_class_id(
            source.source_atom_index, selected_class,
        )
        local_key = (source.source_atom_index, class_id)
        local_classes_by_key.setdefault(local_key, LocalLiftClass(
            source.source_atom_index, class_id, canonical_local, 12, 7, 5,
            class_id == selected_class_id,
        ))
        inherited_agreement = relation_key(relation) == relation_key(
            selected_relation
        )
        provenances = tuple(sorted({row[5] for row in rows}))
        lift_id = _lift_id(
            source.source_corner, source.source_atom_index, support, relation,
            class_id, orientation,
        )
        lift = EmbeddedLift(
            lift_id, source.source_corner_ordinal, source.source_corner,
            source.source_atom_index, class_id, orientation, support,
            relation, inherited_agreement, provenances,
        )
        embedded.append(lift)
        lift_by_support[support] = lift

    embedded_tuple = tuple(sorted(embedded, key=lambda row: row.lift_id))
    local_classes = tuple(sorted(
        local_classes_by_key.values(),
        key=lambda row: (row.local_atom_index, row.class_id),
    ))
    _require(
        len(embedded_tuple) == 96
        and len(local_classes) == 48
        and len({row.local_atom_index for row in local_classes}) == 42
        and Counter(Counter(row.local_atom_index for row in local_classes).values())
        == Counter({1: 36, 2: 6})
        and sum(row.inherited_selected for row in local_classes) == 12
        and sum(row.inherited_agreement for row in embedded_tuple) == 24
        and sum(len(row.provenances) for row in embedded_tuple) == 144,
        "coherent signing overlay quotient changed",
    )

    equivariance_checks = 0
    violations = 0
    by_support = {row.support_columns: row for row in embedded_tuple}
    for lift in embedded_tuple:
        for element in group:
            equivariance_checks += 1
            image_support = tuple(sorted(
                element.column_image(column) for column in lift.support_columns
            ))
            image_relation = _transform_terms(lift.terms, element)
            target = by_support.get(image_support)
            if target is None or relation_key(target.terms) != relation_key(image_relation):
                violations += 1
    _require(equivariance_checks == 576 and violations == 0,
             "coherent overlay failed exact equivariance")

    unseen = set(by_support)
    orbit_sizes = []
    while unseen:
        support = min(unseen)
        orbit = {
            tuple(sorted(element.column_image(column) for column in support))
            for element in group
        }
        _require(orbit <= set(by_support),
                 "stabilizer orbit left the embedded lift set")
        orbit_sizes.append(len(orbit))
        unseen -= orbit
    orbit_histogram = tuple(sorted(Counter(orbit_sizes).items()))
    _require(len(orbit_sizes) == 16 and orbit_histogram == ((6, 16),),
             "embedded lift action is not sixteen free orbits")

    # Regenerate every distinct acted presentation using its exact embedded
    # relation and seed-endpoint substitution.
    transport_groups: dict[tuple, list[tuple]] = defaultdict(list)
    for support, relation, presentation, goals, boundary, provenance in actions:
        key = (goals, boundary, relation_key(presentation))
        transport_groups[key].append((
            support, relation, presentation, provenance,
        ))
    _require(len(transport_groups) == 96,
             "acted presentation saturation is not 96 transports")
    transports = []
    for (goals, boundary, _), rows in sorted(transport_groups.items()):
        support, relation, acted_presentation, _ = rows[0]
        binding = molecule_by_key.get((goals, boundary))
        _require(binding is not None,
                 "acted open boundary did not bind a canonical molecule")
        molecule_ordinal, molecule = binding
        endpoint = molecule.endpoint_by_role("seed_target")
        old = ExactPresentationTerm.from_factors(
            endpoint.presentation_sign, endpoint.column_index, endpoint.factors,
        )
        regenerated = []
        for atom_ordinal, atom_term in enumerate(relation):
            for orientation in (1, -1):
                if atom_term.signed_entries == (
                    old.signed_entries if orientation == 1
                    else negate_sparse(old.signed_entries)
                ):
                    regenerated.append(_substitute(
                        molecule, "seed_target", relation, atom_ordinal,
                        orientation,
                    ))
        _require(len(regenerated) == 1
                 and relation_key(regenerated[0]) == relation_key(acted_presentation),
                 "independent endpoint regeneration disagrees with acted transport")
        terms = regenerated[0]
        records = compile_columns()
        junction_sources = tuple(
            term for term in terms if term.presentation_sign == -1
            and spatial_class(records[term.column_index]) == "junction"
        )
        junction_targets = tuple(
            term for term in terms if term.presentation_sign == 1
            and spatial_class(records[term.column_index]) == "junction"
        )
        _require(len(junction_sources) == len(junction_targets) == 1,
                 "regenerated transport lost its one-in/one-out junction type")
        margin_sources = tuple(
            term for term in terms if term.presentation_sign == -1
            and spatial_class(records[term.column_index]) == "margin"
            and records[term.column_index].profile == "111"
        )
        _require(len(margin_sources) == 2,
                 "regenerated transport lost its two 111 margin sources")
        provenances = tuple(sorted({row[3] for row in rows}))
        lift = lift_by_support[support]
        transport_id = _transport_id(
            lift.lift_id, molecule.molecule_id, goals, terms, boundary,
        )
        transports.append(JunctionTransport(
            transport_id, lift.lift_id, molecule_ordinal,
            molecule.molecule_id, goals, terms, boundary,
            junction_sources[0].signed_entries,
            junction_targets[0].signed_entries,
            provenances,
        ))
    transports_tuple = tuple(sorted(transports, key=lambda row: row.transport_id))
    _require(len(transports_tuple) == 96
             and len({row.lift_id for row in transports_tuple}) == 96
             and all((row.source_cost, row.target_cost) == (3, 1)
                     for row in transports_tuple),
             "regenerated transport population or costs changed")
    return SigningOverlay(
        local_classes, embedded_tuple, transports_tuple,
        equivariance_checks, violations, len(orbit_sizes), orbit_histogram,
    )


def regenerated_junction_transports() -> tuple[JunctionTransport, ...]:
    return compile_signing_overlay().transports


def demanded_junction_sources() -> tuple[tuple[str, int, SparseEntries], ...]:
    """Return `(transport_id,column,signed source contribution)` demands."""

    rows = []
    records = compile_columns()
    for transport in regenerated_junction_transports():
        candidates = tuple(
            term for term in transport.source_terms
            if spatial_class(records[term.column_index]) == "junction"
            and term.signed_entries == transport.junction_source_entries
        )
        _require(len(candidates) == 1,
                 "transport has no unique exact junction-source term")
        rows.append((transport.transport_id, candidates[0].column_index,
                     candidates[0].signed_entries))
    return tuple(sorted(rows))


@dataclass(frozen=True, slots=True)
class TargetedSigningCensus:
    relations: tuple[TargetedSignedRelation, ...]
    incidences: tuple[TargetedSigningIncidence, ...]
    incident_atom_record_count: int
    support_incidence_count: int
    one_demand_atom_count: int
    two_demand_atom_count: int
    support_endpoint_query_count: int
    exact_endpoint_incidence_count: int
    embedded_sign_shape_histogram: tuple[
        tuple[tuple[int, int, int], int], ...
    ]

    @property
    def census_sha256(self) -> str:
        return stable_digest(self.to_data(include_rows=False))

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        classes_per_support = Counter(
            (row.source_corner_ordinal, row.local_atom_index)
            for row in self.relations
        )
        classifications = Counter(row.classification for row in self.incidences)
        reasons = Counter(row.applicability_reason for row in self.incidences)
        return {
            "kind": "plan15_targeted_affine_signing_census",
            "status": "complete",
            "incident_atom_record_count": self.incident_atom_record_count,
            "support_incidence_count": self.support_incidence_count,
            "one_demand_atom_count": self.one_demand_atom_count,
            "two_demand_atom_count": self.two_demand_atom_count,
            "canonical_signing_class_count": len(self.relations),
            "classes_per_embedded_support_histogram": dict(sorted(Counter(
                classes_per_support.values()
            ).items())),
            "support_endpoint_query_count": self.support_endpoint_query_count,
            "exact_endpoint_incidence_count": self.exact_endpoint_incidence_count,
            "support_only_endpoint_query_count": (
                self.support_endpoint_query_count
                - self.exact_endpoint_incidence_count
            ),
            "entry_classification": dict(sorted(classifications.items())),
            "applicability_reasons": dict(sorted(reasons.items())),
            "direct_entry_count": classifications["direct_entry"],
            "direct_entry_census_complete": True,
            "chart_mediated_entry_claimed": False,
            "all_relations_zero_over_Z": True,
            "embedded_sign_system_shape_histogram": {
                f"variables_{variables}/rank_{rank}/nullity_{nullity}": count
                for (variables, rank, nullity), count
                in self.embedded_sign_shape_histogram
            },
            "relation_set_sha256": stable_digest(
                [row.relation_id for row in self.relations]
            ),
            "incidence_set_sha256": stable_digest(
                [row.incidence_id for row in self.incidences]
            ),
            "relations": ([row.to_data() for row in self.relations]
                          if include_rows else []),
            "incidences": ([row.to_data() for row in self.incidences]
                           if include_rows else []),
        }


@lru_cache(maxsize=1)
def compile_targeted_signings() -> TargetedSigningCensus:
    shell = compile_atom_shell()
    demands = demanded_junction_sources()
    demand_columns = {column for _, column, _ in demands}
    demands_by_column = defaultdict(list)
    for row in demands:
        demands_by_column[row[1]].append(row)
    incident_sources = tuple(
        source for source in shell.sources
        if set(source.columns) & demand_columns
    )
    hit_counts = Counter(
        len(set(source.columns) & demand_columns) for source in incident_sources
    )
    support_incidences = sum(
        len(set(source.columns) & demand_columns) for source in incident_sources
    )
    _require(
        len(incident_sources) == 792
        and support_incidences == 864
        and hit_counts == Counter({1: 720, 2: 72}),
        "demand-incident weight-three support census changed",
    )

    atoms = load_primary_atoms()
    gadgets, *_ = build_universe(2, cap=2)
    relations = []
    incidences = []
    support_queries = 0
    exact_queries = 0
    sign_shapes = Counter()
    for source in incident_sources:
        demanded_supports = tuple(sorted(
            set(source.columns) & demand_columns
        ))
        atom = atoms[source.source_atom_index]
        equations, _, variable_count = _atom_sign_system(atom, gadgets)
        rank = _gf2_rank(equations)
        sign_shapes[(variable_count, rank, variable_count - rank)] += 1
        classes = _local_solution_classes(source.source_atom_index)
        _require(len(classes) == 1 << (variable_count - rank - 1),
                 "one demand-incident support lost an affine signing class")
        for _, compact in classes:
            terms = _terms_from_compact(atom, compact, source.source_corner)
            local_entries = _local_class_entries(terms, source.source_corner)
            class_id = _local_class_id(source.source_atom_index, local_entries)
            support = tuple(sorted(term.column_index for term in terms))
            relation_id = _targeted_relation_id(
                source.source_corner_ordinal, source.source_atom_index,
                class_id, support, terms, demanded_supports,
            )
            relation = TargetedSignedRelation(
                relation_id, source.source_corner_ordinal,
                source.source_atom_index, class_id, support,
                demanded_supports, terms,
            )
            relations.append(relation)
            for demanded_column in demanded_supports:
                term = next(row for row in terms
                            if row.column_index == demanded_column)
                for transport_id, _, demand_source_entries in demands_by_column[
                    demanded_column
                ]:
                    support_queries += 1
                    desired_target = negate_sparse(demand_source_entries)
                    orientation = (
                        1 if term.signed_entries == desired_target
                        else -1 if negate_sparse(term.signed_entries) == desired_target
                        else 0
                    )
                    if not orientation:
                        continue
                    exact_queries += 1
                    oriented = tuple(sorted((
                        row if orientation == 1
                        else row.with_presentation_sign(-row.presentation_sign)
                        for row in terms
                    ), key=lambda row: row.canonical_key))
                    applicable, reason = _literal_coordinate_applicability(
                        oriented
                    )
                    classification = (
                        "direct_entry" if applicable
                        else "abstract_exact_incidence"
                    )
                    incidence_id = stable_digest({
                        "schema": "plan15_targeted_signing_incidence_v1",
                        "relation_id": relation_id,
                        "transport_id": transport_id,
                        "demanded_column": demanded_column,
                        "demanded_support_columns": list(demanded_supports),
                        "orientation": orientation,
                        "classification": classification,
                        "applicability_reason": reason,
                    })
                    incidences.append(TargetedSigningIncidence(
                        incidence_id, relation_id,
                        source.source_corner_ordinal,
                        source.source_atom_index, class_id, transport_id,
                        demanded_column, demanded_supports,
                        orientation, oriented,
                        classification, reason,
                    ))
    relation_tuple = tuple(sorted(relations, key=lambda row: row.relation_id))
    incidence_tuple = tuple(sorted(
        incidences, key=lambda row: row.incidence_id,
    ))
    _require(len(relation_tuple) == 10_368
             and len(relation_tuple) <= MAX_TARGETED_SIGNING_CLASSES
             and len({row.relation_id for row in relation_tuple})
             == len(relation_tuple),
             "targeted affine signing census is incomplete or duplicated")
    return TargetedSigningCensus(
        relation_tuple, incidence_tuple, len(incident_sources),
        support_incidences, hit_counts[1], hit_counts[2], support_queries,
        exact_queries, tuple(sorted(sign_shapes.items())),
    )


def signing_overlay_report() -> dict[str, object]:
    report = compile_signing_overlay().to_data(include_rows=False)
    transports = regenerated_junction_transports()
    source_set = {row.junction_source_entries for row in transports}
    target_set = {row.junction_target_entries for row in transports}
    report.update({
        "distinct_junction_source_count": len(source_set),
        "distinct_junction_target_count": len(target_set),
        "source_target_overlap_count": len(source_set & target_set),
        "distinct_goal_pair_count": len({row.goal_pair for row in transports}),
    })
    report["overlay_sha256"] = stable_digest(report)
    return report


def targeted_signing_report() -> dict[str, object]:
    report = compile_targeted_signings().to_data(include_rows=False)
    report["census_sha256"] = stable_digest(report)
    return report


__all__ = [
    "MAX_TARGETED_SIGNING_CLASSES", "Plan15SigningError", "SigningOverlay",
    "TargetedSigningCensus", "compile_signing_overlay",
    "compile_targeted_signings", "demanded_junction_sources",
    "regenerated_junction_transports", "signing_overlay_report",
    "targeted_signing_report",
]
