#!/usr/bin/env python3
"""Exact tangent-kernel representation of the GF(2) Strassen stabilizer.

The full 1,296-element target isotropy does not preserve the chosen seven-slot
presentation.  This module proves that obstruction explicitly and then works
only with the honest unordered-presentation stabilizer H of order 36.
"""

from __future__ import annotations

from collections import Counter
from hashlib import sha256
from itertools import product
import json
from typing import Iterable, Sequence

from brent import matrix_multiplication_target, strassen_decomposition
from deformation import brent_jacobian
from equivalence import FactorSymmetryWitness, SandwichWitness
from exact_linalg import BaseRing, nullspace, rank
from finite_normal_form import FORMAT_222, gl2_2_matrices
from tensor_scheme import RankOneTerm


GF2 = BaseRing.prime_field(2)


class TangentStabilizerError(ValueError):
    """The presentation-stabilizer tangent certificate is false or malformed."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise TangentStabilizerError(message)


def _mask(values: Sequence[object]) -> int:
    require(len(values) == 4, "GF(2) factor has the wrong dimension")
    return sum(int(value) << index for index, value in enumerate(values))


def _rows(source: object) -> tuple[tuple[int, int, int], ...]:
    return tuple(sorted(tuple(_mask(factor) for factor in term.factors)
                        for term in source.terms))  # type: ignore[attr-defined]


def _word(values: Sequence[object]) -> int:
    return sum(int(value) << index for index, value in enumerate(values))


def _vectors(word: int) -> tuple[tuple[int, ...], ...]:
    return tuple(tuple((word >> (12 * slot + 4 * factor + coordinate)) & 1
                       for coordinate in range(4))
                 for slot in range(7) for factor in range(3))


def _rank_words(words: Iterable[int]) -> int:
    basis: dict[int, int] = {}
    for supplied in words:
        value = supplied
        while value:
            pivot = value.bit_length() - 1
            if pivot in basis:
                value ^= basis[pivot]
            else:
                basis[pivot] = value
                break
    return len(basis)


def _coordinates(basis: Sequence[int], word: int) -> int:
    pivots: dict[int, tuple[int, int]] = {}
    for index, supplied in enumerate(basis):
        value, coordinate = supplied, 1 << index
        while value:
            pivot = value.bit_length() - 1
            if pivot in pivots:
                old, old_coordinate = pivots[pivot]
                value ^= old
                coordinate ^= old_coordinate
            else:
                pivots[pivot] = (value, coordinate)
                break
    value, coordinate = word, 0
    while value:
        pivot = value.bit_length() - 1
        require(pivot in pivots, "induced tangent image left the kernel")
        old, old_coordinate = pivots[pivot]
        value ^= old
        coordinate ^= old_coordinate
    recomposed = 0
    for index, vector in enumerate(basis):
        if (coordinate >> index) & 1:
            recomposed ^= vector
    require(recomposed == word, "kernel-coordinate reconstruction failed")
    return coordinate


def _apply_columns(columns: Sequence[int], vector: int) -> int:
    output = 0
    for index, column in enumerate(columns):
        if (vector >> index) & 1:
            output ^= column
    return output


def _compose(left: Sequence[int], right: Sequence[int]) -> tuple[int, ...]:
    return tuple(_apply_columns(left, column) for column in right)


def _rows_from_columns(columns: Sequence[int], dimension: int) -> tuple[int, ...]:
    return tuple(sum(((column >> row) & 1) << column_index
                     for column_index, column in enumerate(columns))
                 for row in range(dimension))


def _canonical_hash(domain: bytes, values: object) -> str:
    payload = json.dumps(values, sort_keys=True, separators=(",", ":"),
                         ensure_ascii=True).encode("ascii")
    return sha256(domain + payload).hexdigest()


def _transpose_mask(mask: int) -> int:
    return ((mask & 0b1001) | ((mask & 0b0010) << 1) | ((mask & 0b0100) >> 1))


def _factor_symmetry_masks(
    row: tuple[int, int, int], rotation: int, reflected: bool
) -> tuple[int, int, int]:
    output = row
    for _ in range(rotation):
        u, v, w = output
        output = (v, _transpose_mask(w), _transpose_mask(u))
    if reflected:
        u, v, w = output
        output = (w, _transpose_mask(v), u)
    return output


def _outer_mask(row: tuple[int, int, int]) -> int:
    output = 0
    for a in range(4):
        for b in range(4):
            for c in range(4):
                if ((row[0] >> a) & 1 and (row[1] >> b) & 1
                        and (row[2] >> c) & 1):
                    output |= 1 << (16 * a + 4 * b + c)
    return output


def _linear_apply(columns: Sequence[int], vector: int) -> int:
    output = 0
    while vector:
        bit = vector & -vector
        output ^= columns[bit.bit_length() - 1]
        vector ^= bit
    return output


def _linear_compose(left: Sequence[int], right: Sequence[int]) -> tuple[int, ...]:
    return tuple(_linear_apply(left, column) for column in right)


def _action_fingerprint(
    sandwich: SandwichWitness, rotation: int, reflected: bool
) -> tuple[int, ...]:
    maps = sandwich.factor_maps()
    factor_basis_images = []
    for factor_map in maps:
        images = []
        for source_coordinate in range(4):
            images.append(sum(int(factor_map[target_coordinate][source_coordinate])
                              << target_coordinate for target_coordinate in range(4)))
        factor_basis_images.append(tuple(images))
    return tuple(
        _outer_mask(_factor_symmetry_masks(
            (factor_basis_images[0][a], factor_basis_images[1][b],
             factor_basis_images[2][c]), rotation, reflected
        ))
        for a in range(4) for b in range(4) for c in range(4)
    )


def _typed_action_fingerprint(
    sandwich: SandwichWitness, symmetry: FactorSymmetryWitness
) -> tuple[int, ...]:
    space = FORMAT_222.tensor_space(GF2)
    maps = sandwich.factor_maps()
    basis_images = tuple(tuple(
        tuple(int(factor_map[target][source]) for target in range(4))
        for source in range(4)
    ) for factor_map in maps)
    output = []
    for a in range(4):
        for b in range(4):
            for c in range(4):
                sandwiched = RankOneTerm(space, (
                    basis_images[0][a], basis_images[1][b], basis_images[2][c],
                ))
                image = symmetry.apply_term(sandwiched)
                output.append(_outer_mask(tuple(_mask(factor) for factor in image.factors)))
    return tuple(output)


def build_report() -> dict[str, object]:
    source = strassen_decomposition(GF2)
    source_rows = _rows(source)
    source_term_rows = tuple(tuple(_mask(factor) for factor in term.factors)
                             for term in source.terms)
    jacobian = brent_jacobian(source, FORMAT_222)
    require(jacobian.coefficient_rank == 61 and jacobian.nullity == 23,
            "Strassen GF(2) Jacobian rank/nullity changed")
    jacobian_rows = tuple(_word(row) for row in jacobian.entries)
    basis_vectors = nullspace(jacobian.entries, GF2)
    basis = tuple(_word(vector) for vector in basis_vectors)
    require(len(basis) == 23 and _rank_words(basis) == 23,
            "Strassen GF(2) kernel basis is not 23-dimensional")
    require(all((row & vector).bit_count() % 2 == 0
                for row in jacobian_rows for vector in basis),
            "persisted kernel basis does not annihilate the Jacobian")

    retained = []
    all_target_images = set()
    faithful_actions = []
    faithful_descriptors = []
    target = matrix_multiplication_target(FORMAT_222, GF2).tensor
    for p_index, q_index, r_index in product(range(6), repeat=3):
        matrices = gl2_2_matrices()
        sandwich = SandwichWitness(FORMAT_222, GF2, matrices[p_index],
                                    matrices[q_index], matrices[r_index])
        target_image = sandwich.apply_tensor(target)
        require(target_image == target, "a declared sandwich fails target isotropy")
        for rotation in range(3):
            for reflected in (False, True):
                symmetry = FactorSymmetryWitness(FORMAT_222, rotation, reflected)
                require(symmetry.apply_tensor(target_image) == target,
                        "a composite declared action fails typed target isotropy")
                action_fingerprint = _action_fingerprint(sandwich, rotation, reflected)
                require(action_fingerprint == _typed_action_fingerprint(sandwich, symmetry),
                        "manual action fingerprint disagrees with all-64 typed basis images")
                faithful_actions.append(action_fingerprint)
                faithful_descriptors.append({
                    "P_index": p_index, "Q_index": q_index, "R_index": r_index,
                    "rotation": rotation, "reflected": reflected,
                    "fingerprint_sha256": _canonical_hash(
                        b"P5-GF2-faithful-action-map\0", list(action_fingerprint)
                    ),
                })
                image = symmetry.apply(sandwich.apply(source))
                all_target_images.add(_rows(image))
                if _rows(image) == source_rows:
                    retained.append((p_index, q_index, r_index, rotation, reflected,
                                     sandwich, symmetry, image))
    require(len(all_target_images) == 36,
            "faithful 1,296-element target action does not have orbit size 36")
    faithful_set = set(faithful_actions)
    require(len(faithful_actions) == len(faithful_set) == 1_296,
            "declared GF(2) target action is not 1,296 distinct linear maps")
    identity64 = tuple(1 << coordinate for coordinate in range(64))
    require(identity64 in faithful_set, "faithful action lacks the ambient identity")
    identity_matrix = ((1, 0), (0, 1))
    identity_index = gl2_2_matrices().index(identity_matrix)
    matrices = gl2_2_matrices()

    def multiply2(left: object, right: object) -> tuple[tuple[int, int], tuple[int, int]]:
        return tuple(tuple(sum(left[i][k] * right[k][j] for k in range(2)) % 2
                           for j in range(2)) for i in range(2))  # type: ignore[index,return-value]

    matrix_generators = None
    for first in range(6):
        for second in range(first + 1, 6):
            generated = {identity_matrix}
            frontier = [identity_matrix]
            while frontier:
                current = frontier.pop()
                for generator_matrix in (matrices[first], matrices[second]):
                    image = multiply2(generator_matrix, current)
                    if image not in generated:
                        generated.add(image)
                        frontier.append(image)
            if len(generated) == 6:
                matrix_generators = (first, second)
                break
        if matrix_generators is not None:
            break
    require(matrix_generators is not None, "GL(2,2) lacks the expected two-generator pair")
    wanted_descriptors = set()
    for factor_key in ("P_index", "Q_index", "R_index"):
        for generator_index in matrix_generators:
            descriptor = {
                "P_index": identity_index, "Q_index": identity_index,
                "R_index": identity_index, "rotation": 0, "reflected": False,
            }
            descriptor[factor_key] = generator_index
            wanted_descriptors.add(tuple(descriptor[key] for key in
                                         ("P_index", "Q_index", "R_index", "rotation", "reflected")))
    wanted_descriptors.add((identity_index, identity_index, identity_index, 1, False))
    wanted_descriptors.add((identity_index, identity_index, identity_index, 0, True))
    generator_indices = [index for index, descriptor in enumerate(faithful_descriptors)
                         if tuple(descriptor[key] for key in
                                  ("P_index", "Q_index", "R_index", "rotation", "reflected"))
                         in wanted_descriptors]
    generators = tuple(faithful_actions[index] for index in generator_indices)
    require(len(generators) == 8,
            "declared faithful generator family count changed")
    symmetry_set = {
        faithful_actions[index] for index, descriptor in enumerate(faithful_descriptors)
        if descriptor["P_index"] == descriptor["Q_index"] == descriptor["R_index"]
        == identity_index
    }
    symmetry_generators = tuple(
        faithful_actions[index] for index, descriptor in enumerate(faithful_descriptors)
        if descriptor["P_index"] == descriptor["Q_index"] == descriptor["R_index"]
        == identity_index
        and ((descriptor["rotation"] == 1 and descriptor["reflected"] is False)
             or (descriptor["rotation"] == 0 and descriptor["reflected"] is True))
    )
    generated_symmetries = {identity64}
    frontier = [identity64]
    while frontier:
        current = frontier.pop()
        for generator in symmetry_generators:
            image = _linear_compose(generator, current)
            if image not in generated_symmetries:
                generated_symmetries.add(image)
                frontier.append(image)
    require(len(symmetry_generators) == 2 and generated_symmetries == symmetry_set
            and len(symmetry_set) == 6,
            "rotation/reflection do not generate the exact six square symmetries")
    for generator in generators:
        for action in faithful_actions:
            require(_linear_compose(generator, action) in faithful_set,
                    "faithful action set is not closed under its declared generators")
    require(len(retained) == 36,
            "unordered Strassen-presentation stabilizer does not have order 36")
    require(all(p == q == r for p, q, r, _, _, _, _, _ in retained),
            "presentation stabilizer has an unexpected sandwich descriptor")

    maps: list[tuple[int, ...]] = []
    descriptors: list[dict[str, object]] = []
    for p_index, q_index, r_index, rotation, reflected, sandwich, symmetry, image in retained:
        image_rows = [tuple(_mask(factor) for factor in term.factors) for term in image.terms]
        destination = tuple(source_term_rows.index(row) for row in image_rows)
        require(len(set(destination)) == 7, "stabilizer slot reindex is not unique")

        columns = []
        for basis_word in basis:
            unpacked = _vectors(basis_word)
            transformed = [None] * 7
            for slot in range(7):
                perturbation = RankOneTerm(source.space, tuple(
                    unpacked[3 * slot + factor] for factor in range(3)
                ))
                image_perturbation = symmetry.apply_term(sandwich.apply_term(perturbation))
                transformed[destination[slot]] = image_perturbation.factors
            flat = tuple(value for term in transformed for factor in term for value in factor)  # type: ignore[union-attr]
            image_word = _word(flat)
            require(all((row & image_word).bit_count() % 2 == 0 for row in jacobian_rows),
                    "stabilizer tangent image does not annihilate every Jacobian row")
            columns.append(_coordinates(basis, image_word))
        maps.append(tuple(columns))
        descriptors.append({
            "P_index": p_index, "Q_index": q_index, "R_index": r_index,
            "rotation": rotation, "reflected": reflected,
            "slot_destination": list(destination),
        })

    identity = tuple(1 << index for index in range(23))
    map_set = set(maps)
    require(len(map_set) == 36 and identity in map_set,
            "kernel representation does not have 36 distinct maps and an identity")
    for left in maps:
        require(any(_compose(left, right) == identity for right in maps),
                "kernel representation lacks an inverse")
        for right in maps:
            require(_compose(left, right) in map_set,
                    "kernel representation violates the homomorphism/closure law")

    fixed_dimensions = []
    all_fixed_equations: list[int] = []
    for columns in maps:
        difference = tuple(column ^ (1 << index) for index, column in enumerate(columns))
        fixed_dimensions.append(23 - _rank_words(difference))
        all_fixed_equations.extend(_rows_from_columns(difference, 23))
    fixed_histogram = Counter(fixed_dimensions)
    expected_histogram = Counter({4: 6, 5: 10, 7: 2, 9: 2, 12: 12, 13: 3, 23: 1})
    require(fixed_histogram == expected_histogram,
            "presentation-stabilizer fixed-dimension histogram changed")
    common_invariant_dimension = 23 - _rank_words(all_fixed_equations)
    require(common_invariant_dimension == 1,
            "common presentation-stabilizer invariant dimension changed")
    common_basis = nullspace(tuple(
        tuple((row >> column) & 1 for column in range(23))
        for row in all_fixed_equations
    ), GF2)
    common_coordinate_mask = _word(common_basis[0])
    common_variable_mask = _apply_columns(basis, common_coordinate_mask)
    require(common_coordinate_mask == 0x6BB138
            and common_variable_mask == 0x6BD6DBD6DBB6DD6B6B000,
            "common invariant generator changed: "
            f"{common_coordinate_mask:#x}, {common_variable_mask:#x}")
    burnside_sum = sum(1 << dimension for dimension in fixed_dimensions)
    require(burnside_sum == 8_464_032 and burnside_sum // 36 == 235_112,
            "Burnside vector-orbit arithmetic changed")

    mover = SandwichWitness(
        FORMAT_222, GF2,
        ((1, 1), (0, 1)), ((1, 0), (0, 1)), ((1, 0), (0, 1)),
    )
    mover_rows = _rows(mover.apply(source))
    moved_source = mover.apply(source)
    moved_jacobian = brent_jacobian(moved_source, FORMAT_222)
    require(moved_jacobian.coefficient_rank == 61 and moved_jacobian.nullity == 23,
            "ambient mover changed the expected 61/23 Jacobian dimensions")
    moved_jacobian_rows = tuple(_word(row) for row in moved_jacobian.entries)
    transported_basis = []
    for basis_word in basis:
        unpacked = _vectors(basis_word)
        transformed_factors = []
        for slot in range(7):
            perturbation = RankOneTerm(source.space, tuple(
                unpacked[3 * slot + factor] for factor in range(3)
            ))
            transformed_factors.append(mover.apply_term(perturbation).factors)
        transported_word = _word(tuple(
            value for term in transformed_factors for factor in term for value in factor
        ))
        require(all((row & transported_word).bit_count() % 2 == 0
                    for row in moved_jacobian_rows),
                "ambient mover derivative does not transport ker J_X into ker J_gX")
        transported_basis.append(transported_word)
    require(_rank_words(transported_basis) == 23,
            "ambient mover derivative transported kernel basis lost rank")
    failing_original_rows = tuple(index for index, row in enumerate(jacobian_rows)
                                  if (row & transported_basis[0]).bit_count() % 2)
    expected_mover_rows = ((1, 3, 10), (2, 12, 1), (5, 10, 8), (8, 5, 4),
                           (12, 1, 15), (13, 9, 11), (15, 8, 3))
    require(mover.apply_tensor(target) == target and mover_rows == expected_mover_rows
            and mover_rows != source_rows,
            "exact ambient mover obstruction changed")
    require(transported_basis[0] == 0x9D
            and failing_original_rows == (32, 35, 44, 47),
            "ambient mover kernel non-preservation witness changed")

    encoded_maps = [[f"0x{column:06x}" for column in columns] for columns in maps]
    return {
        "schema": "P5-GF2-TANGENT-STABILIZER-V1",
        "jacobian_rank": jacobian.coefficient_rank,
        "kernel_dimension": jacobian.nullity,
        "jacobian_rows_sha256": _canonical_hash(b"P5-GF2-jacobian-rows\0", list(jacobian_rows)),
        "kernel_basis_sha256": _canonical_hash(b"P5-GF2-kernel-basis\0", list(basis)),
        "faithful_target_action_order": 1296,
        "faithful_action_distinct_linear_map_count": len(faithful_set),
        "faithful_action_generator_count": len(generators),
        "faithful_action_generator_left_closure_verified": True,
        "faithful_action_descriptors_and_fingerprints": faithful_descriptors,
        "faithful_action_fingerprint_stream_sha256": _canonical_hash(
            b"P5-GF2-faithful-action-stream\0", faithful_descriptors
        ),
        "faithful_presentation_orbit_size": len(all_target_images),
        "presentation_stabilizer_order": len(retained),
        "descriptors": descriptors,
        "kernel_maps": encoded_maps,
        "kernel_map_count": len(map_set),
        "homomorphism_law_verified": True,
        "every_image_annihilates_all_jacobian_rows": True,
        "fixed_dimension_histogram": {str(key): fixed_histogram[key]
                                      for key in sorted(fixed_histogram)},
        "common_invariant_dimension": common_invariant_dimension,
        "common_invariant_coordinate_mask_hex": f"0x{common_coordinate_mask:x}",
        "common_invariant_variable_mask_hex": f"0x{common_variable_mask:x}",
        "burnside_fixed_vector_sum": burnside_sum,
        "kernel_vector_orbit_count": burnside_sum // 36,
        "ambient_mover": {
            "P": [[1, 1], [0, 1]], "Q": [[1, 0], [0, 1]], "R": [[1, 0], [0, 1]],
            "source_rows": [list(row) for row in source_rows],
            "moved_rows": [list(row) for row in mover_rows],
            "fixes_target": True,
            "fixes_presentation": False,
            "basis_zero_derivative_image_hex": f"0x{transported_basis[0]:x}",
            "basis_zero_failing_original_jacobian_rows": list(failing_original_rows),
            "all_23_basis_images_annihilate_moved_jacobian": True,
            "moved_jacobian_rank": moved_jacobian.coefficient_rank,
            "moved_jacobian_nullity": moved_jacobian.nullity,
            "transported_basis_rank": _rank_words(transported_basis),
            "kernel_transport_is_equality": True,
            "all_23_basis_images_annihilate_original_jacobian": False,
        },
        "negative_conclusion": (
            "the full faithful 1296-element target action transports K_X to K_gX; "
            "it does not act on the single persisted kernel K_X"
        ),
    }


if __name__ == "__main__":
    report = build_report()
    print(json.dumps(report, sort_keys=True, indent=2))
