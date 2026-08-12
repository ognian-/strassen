#!/usr/bin/env python3
"""Exact diagnosis of Plan 14's non-equivariant signed-lift section.

The inherited U2 atom table is a complete support-level relation catalog, but
``signed_lift_certificate`` chooses one deterministic point of each affine
signing fibre.  Plan 14 discovered that this section is not equivariant under
the exact signed-anchor stabilizer.  This module proves that the missing
stabilizer images need no new support atom: they are alternative exact
signings of already-declared weight-three atoms.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from functools import lru_cache
from typing import Sequence

from gadget_universe import build_universe
from plan14_records import SparseEntries, add_sparse, negate_sparse
from transition_presentation import _atom_sign_system, load_primary_atoms
from u3_branch import stable_digest
from u3_deficit_atlas import exact_anchor_stabilizer
from u3_moves import embedded_move
from u3_plan14_atoms import (
    ExactPresentationTerm,
    PresentationNode,
    _atom_terms,
    compile_atom_shell,
)
from u3_compiler import compile_columns
from u3_plan14_molecules import (
    exact_endpoint_index,
    open_seed_molecules,
    support_endpoint_index,
)


class Plan14SigningError(ValueError):
    """A symmetry image or affine signing-fibre identity changed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan14SigningError(message)


def _transformed_sparse(
    entries: SparseEntries, permutation: Sequence[int],
) -> SparseEntries:
    return tuple(sorted((permutation[cell], coefficient)
                        for cell, coefficient in entries))


def _exact_presentation_key(
    node: PresentationNode, permutation: Sequence[int] | None = None,
) -> tuple[tuple[int, int], tuple[SparseEntries, ...]]:
    action = tuple(range(729)) if permutation is None else tuple(permutation)
    _require(len(action) == len(set(action)) == 729,
             "exact presentation action is not a 729-cell permutation")
    return (
        tuple(sorted(action[goal] for goal in node.goal_pair)),
        tuple(sorted(_transformed_sparse(term.signed_entries, action)
                     for term in node.terms)),
    )


def _support_presentation_key(
    node: PresentationNode, element: object | None = None, *, signed: bool,
) -> tuple[tuple[int, int], tuple[object, ...]]:
    if element is None:
        goals = tuple(sorted(node.goal_pair))
        rows = tuple(sorted(
            ((term.presentation_sign, term.column_index)
             if signed else term.column_index)
            for term in node.terms
        ))
        return goals, rows
    cell_permutation = element.cell_permutation()
    goals = tuple(sorted(cell_permutation[goal] for goal in node.goal_pair))
    rows = tuple(sorted(
        ((term.presentation_sign, element.column_image(term.column_index))
         if signed else element.column_image(term.column_index))
        for term in node.terms
    ))
    return goals, rows


def _atom_exact_key(
    terms: Sequence[ExactPresentationTerm],
    permutation: Sequence[int] | None = None,
) -> tuple[SparseEntries, ...]:
    action = tuple(range(729)) if permutation is None else tuple(permutation)
    return tuple(sorted(_transformed_sparse(term.signed_entries, action)
                        for term in terms))


def _reversed_atom_key(
    key: Sequence[SparseEntries],
) -> tuple[SparseEntries, ...]:
    return tuple(sorted(negate_sparse(entries) for entries in key))


def _gf2_rank(rows: Sequence[tuple[int, int]]) -> int:
    basis: dict[int, int] = {}
    for supplied, _ in rows:
        row = supplied
        while row:
            pivot = row.bit_length() - 1
            if pivot not in basis:
                basis[pivot] = row
                break
            row ^= basis[pivot]
    return len(basis)


def _canonical_support_rows(
    rows: Sequence[tuple[int, int]],
) -> tuple[tuple[int, int], ...]:
    """Cancel opposite coefficients on the same support column."""

    counts = Counter(rows)
    for column in {column for _, column in rows}:
        cancellation = min(counts[(1, column)], counts[(-1, column)])
        counts[(1, column)] -= cancellation
        counts[(-1, column)] -= cancellation
    return tuple(sorted(
        row for row, count in counts.items() for _ in range(count)
    ))


def _act_atom_key(
    key: Sequence[SparseEntries], permutation: Sequence[int],
) -> tuple[SparseEntries, ...]:
    return tuple(sorted(_transformed_sparse(entries, permutation)
                        for entries in key))


def _pullback_sparse_to_u2(
    entries: SparseEntries,
    corner: tuple[tuple[int, int], tuple[int, int], tuple[int, int]],
) -> SparseEntries:
    """Pull one corner-supported U3 tensor back to the 4-by-4-by-4 U2 chart."""

    positions = tuple(
        {value: ordinal for ordinal, value in enumerate(axis)}
        for axis in corner
    )
    output = []
    for cell, coefficient in entries:
        first, second, third = cell // 81, (cell // 9) % 9, cell % 9
        a = (first // 3, first % 3)
        b = (second // 3, second % 3)
        c = (third // 3, third % 3)
        try:
            local_a = 2 * positions[0][a[0]] + positions[1][a[1]]
            local_b = 2 * positions[1][b[0]] + positions[2][b[1]]
            local_c = 2 * positions[0][c[0]] + positions[2][c[1]]
        except KeyError as exc:
            raise Plan14SigningError(
                "signed tensor is not supported in its declared U2 corner"
            ) from exc
        output.append(((local_a * 4 + local_b) * 4 + local_c, coefficient))
    result = tuple(sorted(output))
    _require(len(result) == len(entries),
             "corner pullback merged two distinct tensor cells")
    return result


def _local_lift_class(
    key: Sequence[SparseEntries],
    corner: tuple[tuple[int, int], tuple[int, int], tuple[int, int]],
) -> tuple[SparseEntries, ...]:
    """Return the local exact null relation modulo simultaneous reversal."""

    pulled = tuple(sorted(_pullback_sparse_to_u2(entries, corner)
                          for entries in key))
    reversed_key = _reversed_atom_key(pulled)
    return min(pulled, reversed_key)


@lru_cache(maxsize=1)
def signing_closure_report() -> dict[str, object]:
    """Explain every missing junction image at support and signing levels."""

    shell = compile_atom_shell()
    junction_nodes = tuple(
        node for node in shell.variant_nodes if node.junction_term_count
    )
    group = exact_anchor_stabilizer()
    exact_lookup = {
        _exact_presentation_key(node) for node in shell.variant_nodes
    }
    signed_support_lookup = {
        _support_presentation_key(node, signed=True)
        for node in shell.variant_nodes
    }
    unsigned_support_lookup = {
        _support_presentation_key(node, signed=False)
        for node in shell.variant_nodes
    }
    sources_by_columns = defaultdict(list)
    for source in shell.sources:
        sources_by_columns[source.columns].append(source)

    present_attempts = 0
    missing_attempts = 0
    missing_exact_keys = set()
    missing_signed_support_keys = set()
    missing_unsigned_support_keys = set()
    missing_embedded_support_atoms = set()
    missing_exact_atom_relations = set()
    local_atom_indices = set()
    underlying_source_candidate_counts: Counter[int] = Counter()
    selected_lift_hits = 0
    selected_lift_hits_up_to_reversal = 0
    transformed_zero_replays = 0
    transformed_open_molecule_replays = 0
    coherent_lifts: dict[tuple[int, ...], tuple[SparseEntries, ...]] = {}
    primitive_exact_lookup = {
        _exact_presentation_key(node) for node in shell.primitive_nodes
    }

    for node in junction_nodes:
        _require(len(node.provenances) == 1,
                 "junction presentation lost its unique source provenance")
        provenance = node.provenances[0]
        source_move = embedded_move(
            provenance.source_corner, provenance.source_atom_index,
            include_signed=True,
        )
        source_terms = _atom_terms(source_move)
        primitive = shell.primitive_nodes[node.molecule_ordinal]
        for element in group:
            permutation = element.cell_permutation()
            _require(_exact_presentation_key(primitive, permutation)
                     in primitive_exact_lookup,
                     "transported open molecule left the canonical library")
            transformed_open_molecule_replays += 1
            transformed_columns = tuple(sorted(
                element.column_image(column) for column in source_move.columns
            ))
            transformed_atom_key = _atom_exact_key(source_terms, permutation)
            _require(not add_sparse(*transformed_atom_key),
                     "transported signing is not an exact zero relation")
            if transformed_columns in coherent_lifts:
                _require(coherent_lifts[transformed_columns]
                         == transformed_atom_key,
                         "stabilizer saturation assigns two lifts to one support")
            else:
                coherent_lifts[transformed_columns] = transformed_atom_key
            exact_key = _exact_presentation_key(node, permutation)
            if exact_key in exact_lookup:
                present_attempts += 1
                continue
            missing_attempts += 1
            missing_exact_keys.add(exact_key)
            signed_support_key = _support_presentation_key(
                node, element, signed=True,
            )
            unsigned_support_key = _support_presentation_key(
                node, element, signed=False,
            )
            # The transformed presentation is absent even after forgetting
            # exact factor signs.  The reason is diagnosed one layer lower:
            # its support atom exists, but its chosen exact lift does not.
            _require(signed_support_key not in signed_support_lookup
                     and unsigned_support_key not in unsigned_support_lookup,
                     "missing exact image unexpectedly has a support presentation")
            missing_signed_support_keys.add(signed_support_key)
            missing_unsigned_support_keys.add(unsigned_support_key)

            candidates = tuple(sources_by_columns.get(transformed_columns, ()))
            underlying_source_candidate_counts[len(candidates)] += 1
            _require(len(candidates) == 1,
                     "transformed support atom is absent or non-unique")
            selected_source = candidates[0]
            selected_terms = _atom_terms(embedded_move(
                selected_source.source_corner,
                selected_source.source_atom_index,
                include_signed=True,
            ))
            transformed_zero_replays += 1
            selected_key = _atom_exact_key(selected_terms)
            if selected_key == transformed_atom_key:
                selected_lift_hits += 1
            if selected_key in {
                transformed_atom_key, _reversed_atom_key(transformed_atom_key),
            }:
                selected_lift_hits_up_to_reversal += 1
            missing_embedded_support_atoms.add(transformed_columns)
            missing_exact_atom_relations.add(transformed_atom_key)
            local_atom_indices.add(selected_source.source_atom_index)

    _require(
        len(junction_nodes) == 24
        and len(group) == 6
        and present_attempts == 40
        and missing_attempts == 104
        and len(missing_exact_keys) == 72
        and len(missing_signed_support_keys) == 72
        and len(missing_unsigned_support_keys) == 72
        and underlying_source_candidate_counts == Counter({1: 104})
        and len(missing_embedded_support_atoms) == 72
        and len(missing_exact_atom_relations) == 72
        and len(local_atom_indices) == 36
        and selected_lift_hits == selected_lift_hits_up_to_reversal == 0
        and transformed_zero_replays == 104
        and transformed_open_molecule_replays == 144
        and len(coherent_lifts) == 96,
        "Plan-14 signed-section closure diagnosis changed",
    )

    # Reconstruct exactly the 324 support-only joins deliberately excluded by
    # the exact compiler.  With the external source/target coefficients kept,
    # 24 missing images occur.  Forgetting only those orientations exposes all
    # 72, each uniquely.  This proves the missing presentation supports are
    # already present behind the exact-sign gate.
    molecules = open_seed_molecules()
    exact_index = exact_endpoint_index()
    support_index = support_endpoint_index()
    support_only_oriented = defaultdict(list)
    support_only_unoriented = defaultdict(list)
    support_only_incidence_count = 0
    for source in shell.sources:
        if not source.support_only_reference_incidence_count:
            continue
        atom_terms = _atom_terms(embedded_move(
            source.source_corner, source.source_atom_index,
            include_signed=True,
        ))
        atom_profile = "/".join(sorted(
            compile_columns()[term.column_index].profile
            for term in atom_terms
        ))
        for atom_ordinal, atom_term in enumerate(atom_terms):
            exact_reference_keys = {
                (reference.molecule_ordinal, reference.endpoint_role)
                for signature in (
                    atom_term.signed_entries,
                    negate_sparse(atom_term.signed_entries),
                )
                for reference in exact_index.get(signature, ())
            }
            for reference in support_index.get(atom_term.column_index, ()):
                reference_key = (
                    reference.molecule_ordinal, reference.endpoint_role,
                )
                if reference_key in exact_reference_keys:
                    continue
                support_only_incidence_count += 1
                molecule = molecules[reference.molecule_ordinal]
                endpoint = molecule.endpoint_by_role(reference.endpoint_role)
                match_orientation = (
                    atom_term.presentation_sign * endpoint.presentation_sign
                )
                replacement_sign = -match_orientation
                rows = [
                    (other.presentation_sign, other.column_index)
                    for other in molecule.endpoints
                    if other.role != reference.endpoint_role
                ]
                rows.extend(
                    (other.presentation_sign * replacement_sign,
                     other.column_index)
                    for other_ordinal, other in enumerate(atom_terms)
                    if other_ordinal != atom_ordinal
                )
                canonical = _canonical_support_rows(rows)
                goals = tuple(sorted(molecule.goal_pair))
                provenance = (
                    source.source_corner_ordinal, source.source_atom_index,
                    reference.endpoint_role, atom_profile,
                )
                support_only_oriented[(goals, canonical)].append(provenance)
                support_only_unoriented[(
                    goals, tuple(sorted(column for _, column in canonical)),
                )].append(provenance)

    oriented_matches = missing_signed_support_keys & set(support_only_oriented)
    unoriented_matches = (
        missing_unsigned_support_keys & set(support_only_unoriented)
    )
    relevant_provenance = tuple(
        support_only_unoriented[key][0] for key in sorted(unoriented_matches)
    )
    relevant_corner_histogram = Counter(row[0] for row in relevant_provenance)
    relevant_role_histogram = Counter(row[2] for row in relevant_provenance)
    relevant_profile_histogram = Counter(row[3] for row in relevant_provenance)
    _require(
        support_only_incidence_count == 324
        and len(support_only_oriented) == len(support_only_unoriented) == 303
        and len(oriented_matches) == 24
        and len(unoriented_matches) == 72
        and all(len(support_only_oriented[key]) == 1
                for key in oriented_matches)
        and all(len(support_only_unoriented[key]) == 1
                for key in unoriented_matches)
        and relevant_corner_histogram == Counter({
            1: 16, 2: 16, 3: 12, 4: 12, 5: 8, 6: 8,
        })
        and relevant_role_histogram == Counter({"seed_target": 72})
        and relevant_profile_histogram == Counter({"222/222/222": 72}),
        "support-only reconstruction of missing images changed",
    )

    # The transported relations themselves define a coherent local section on
    # the 96-object stabilizer saturation.  It is a union of 16 free orbits;
    # the inherited deterministic section agrees at 24 objects and differs at
    # 72.  This local statement does not claim equivariance for all 3,000 U2
    # atoms or for a larger symmetry group.
    coherent_agreement = Counter()
    saturation_local_atom_indices = set()
    saturation_corner_histogram = Counter()
    coherent_local_classes = defaultdict(set)
    selected_local_classes = {}
    for columns, coherent_key in coherent_lifts.items():
        candidates = tuple(sources_by_columns.get(columns, ()))
        _require(len(candidates) == 1,
                 "coherent saturation support has no unique catalog atom")
        selected = candidates[0]
        saturation_local_atom_indices.add(selected.source_atom_index)
        saturation_corner_histogram[selected.source_corner_ordinal] += 1
        selected_key = _atom_exact_key(_atom_terms(embedded_move(
            selected.source_corner, selected.source_atom_index,
            include_signed=True,
        )))
        coherent_agreement[
            "agree" if selected_key == coherent_key
            else "agree_only_after_global_reversal"
            if selected_key == _reversed_atom_key(coherent_key)
            else "different"
        ] += 1
        coherent_local_classes[selected.source_atom_index].add(
            _local_lift_class(coherent_key, selected.source_corner)
        )
        selected_local_classes.setdefault(
            selected.source_atom_index,
            _local_lift_class(selected_key, selected.source_corner),
        )

    equivariance_checks = 0
    equivariance_violations = 0
    for columns, coherent_key in coherent_lifts.items():
        for element in group:
            equivariance_checks += 1
            image_columns = tuple(sorted(
                element.column_image(column) for column in columns
            ))
            image_key = _act_atom_key(
                coherent_key, element.cell_permutation(),
            )
            if coherent_lifts.get(image_columns) != image_key:
                equivariance_violations += 1

    unseen = set(coherent_lifts)
    saturation_orbit_sizes = []
    while unseen:
        seed = min(unseen)
        orbit = {
            tuple(sorted(element.column_image(column) for column in seed))
            for element in group
        }
        _require(orbit <= set(coherent_lifts),
                 "coherent signing saturation is not group-closed")
        saturation_orbit_sizes.append(len(orbit))
        unseen -= orbit
    local_class_multiplicity = Counter(
        len(classes) for classes in coherent_local_classes.values()
    )
    selected_local_class_status = Counter(
        "present" if selected_local_classes[atom_index] in classes else "absent"
        for atom_index, classes in coherent_local_classes.items()
    )
    total_required_local_classes = sum(
        len(classes) for classes in coherent_local_classes.values()
    )
    minimum_nondestructive_additions = (
        total_required_local_classes - selected_local_class_status["present"]
    )
    _require(
        coherent_agreement == Counter({"agree": 24, "different": 72})
        and len(saturation_local_atom_indices) == 42
        and saturation_corner_histogram
        == Counter({ordinal: 16 for ordinal in range(1, 7)})
        and equivariance_checks == 576
        and equivariance_violations == 0
        and Counter(saturation_orbit_sizes) == Counter({6: 16})
        and local_class_multiplicity == Counter({1: 36, 2: 6})
        and selected_local_class_status
        == Counter({"absent": 30, "present": 12})
        and total_required_local_classes == 48
        and minimum_nondestructive_additions == 36,
        "coherent local signed section or its free orbit decomposition changed",
    )

    primary_atoms = load_primary_atoms()
    gadgets, *_ = build_universe(2, cap=2)
    fibre_shapes: Counter[tuple[int, int, int]] = Counter()
    for atom_index in sorted(local_atom_indices):
        equations, _, variable_count = _atom_sign_system(
            primary_atoms[atom_index], gadgets,
        )
        rank = _gf2_rank(equations)
        fibre_shapes[(variable_count, rank, variable_count - rank)] += 1
    _require(fibre_shapes == Counter({(12, 7, 5): 36}),
             "relevant affine signing-fibre dimensions changed")
    saturation_fibre_shapes: Counter[tuple[int, int, int]] = Counter()
    for atom_index in sorted(saturation_local_atom_indices):
        equations, _, variable_count = _atom_sign_system(
            primary_atoms[atom_index], gadgets,
        )
        rank = _gf2_rank(equations)
        saturation_fibre_shapes[
            (variable_count, rank, variable_count - rank)
        ] += 1
    _require(saturation_fibre_shapes == Counter({(12, 7, 5): 42}),
             "saturated affine signing-fibre dimensions changed")

    payload = {
        "kind": "plan14_exact_signing_closure_diagnostic",
        "status": "complete",
        "junction_presentation_count": len(junction_nodes),
        "exact_anchor_stabilizer_order": len(group),
        "action_attempt_count": present_attempts + missing_attempts,
        "present_exact_image_attempt_count": present_attempts,
        "missing_exact_image_attempt_count": missing_attempts,
        "distinct_missing_exact_presentation_count": len(missing_exact_keys),
        "missing_image_with_current_oriented_support_presentation_count": 0,
        "missing_image_with_current_unoriented_support_presentation_count": 0,
        "support_only_incidence_count_reconstructed": support_only_incidence_count,
        "distinct_support_only_oriented_presentation_count": len(
            support_only_oriented
        ),
        "distinct_support_only_unoriented_presentation_count": len(
            support_only_unoriented
        ),
        "missing_image_with_support_only_external_orientation_count": len(
            oriented_matches
        ),
        "missing_image_with_support_only_orientation_forgotten_count": len(
            unoriented_matches
        ),
        "relevant_support_only_match_multiplicity": 1,
        "relevant_support_only_corner_histogram": dict(
            sorted(relevant_corner_histogram.items())
        ),
        "relevant_support_only_endpoint_role_histogram": dict(
            sorted(relevant_role_histogram.items())
        ),
        "relevant_support_only_atom_profile_histogram": dict(
            sorted(relevant_profile_histogram.items())
        ),
        "underlying_support_atom_found_attempt_count": missing_attempts,
        "underlying_support_atom_candidate_histogram": dict(
            sorted(underlying_source_candidate_counts.items())
        ),
        "distinct_underlying_embedded_support_atom_count": len(
            missing_embedded_support_atoms
        ),
        "distinct_underlying_local_u2_atom_count": len(local_atom_indices),
        "distinct_missing_exact_atom_relation_count": len(
            missing_exact_atom_relations
        ),
        "transformed_exact_zero_relation_replay_count": transformed_zero_replays,
        "transported_open_molecule_exact_replay_count": (
            transformed_open_molecule_replays
        ),
        "selected_lift_exact_hit_count": selected_lift_hits,
        "selected_lift_hit_up_to_global_reversal_count": (
            selected_lift_hits_up_to_reversal
        ),
        "relevant_signing_fibre_histogram": {
            f"variables_{variables}/rank_{rank}/nullity_{nullity}": count
            for (variables, rank, nullity), count in sorted(fibre_shapes.items())
        },
        "coherent_saturation_embedded_support_atom_count": len(coherent_lifts),
        "coherent_saturation_local_u2_atom_count": len(
            saturation_local_atom_indices
        ),
        "coherent_saturation_orbit_count": len(saturation_orbit_sizes),
        "coherent_saturation_orbit_size_histogram": dict(sorted(
            Counter(saturation_orbit_sizes).items()
        )),
        "coherent_saturation_corner_histogram": dict(sorted(
            saturation_corner_histogram.items()
        )),
        "coherent_section_agreement_with_current_certificate": dict(sorted(
            coherent_agreement.items()
        )),
        "coherent_section_equivariance_checks": equivariance_checks,
        "coherent_section_equivariance_violations": equivariance_violations,
        "coherent_saturation_signing_fibre_histogram": {
            f"variables_{variables}/rank_{rank}/nullity_{nullity}": count
            for (variables, rank, nullity), count
            in sorted(saturation_fibre_shapes.items())
        },
        "coherent_local_lift_class_count": total_required_local_classes,
        "coherent_local_lift_classes_per_u2_atom_histogram": dict(sorted(
            local_class_multiplicity.items()
        )),
        "current_certificate_local_class_status": dict(sorted(
            selected_local_class_status.items()
        )),
        "minimum_nondestructive_alternative_local_lift_class_additions": (
            minimum_nondestructive_additions
        ),
        "single_universal_lift_per_u2_atom_suffices": False,
        "exact_signings_per_relevant_support_atom": 1 << 5,
        "exact_signings_mod_global_reversal": 1 << 4,
        "new_support_atoms_needed_for_stabilizer_saturation": False,
        "diagnosis": (
            "the deterministic one-lift-per-support-atom section is not "
            "equivariant; the 72 missing images are alternate exact signings "
            "of already-declared weight-three 222/222/222 support atoms, and "
            "the transported lifts supply a coherent 96-object local section"
        ),
        "full_relevant_signing_fibres_enumerated": False,
        "entry_morphism_claimed": False,
    }
    payload["diagnostic_sha256"] = stable_digest(payload)
    return payload


__all__ = ["Plan14SigningError", "signing_closure_report"]
