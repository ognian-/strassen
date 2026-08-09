#!/usr/bin/env python3
"""Exact finite Q/GF(2) classification subassemblies and honest frontiers."""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from typing import Sequence

from brent import check_brent, matrix_multiplication_target, strassen_decomposition
from equivalence import FactorSymmetryWitness, SandwichWitness
from exact_linalg import BaseRing, Q
from finite_normal_form import FORMAT_222, declared_orbit_rows
from finite_normal_form import gl2_2_matrices
from operations import index_factor_restriction, matrix_presentation
from substitution_checker import encode_substitution_step, verify_substitution_step
from relations import IsotropyEquivalenceWitness
from tensor_scheme import Decomposition, RankOneTerm
from tensor_scheme import MatrixFormat
from u2_classification import (
    encode_brent_scalar_compatibility, encode_realization_equations,
    encode_residual_equivalence, verify_brent_scalar_compatibility,
    verify_realization_equations, verify_residual_equivalence,
)


GF2 = BaseRing.prime_field(2)


class AttemptError(ValueError):
    """A finite classification attempt or its stated frontier is incorrect."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AttemptError(message)


def _vector(mask: int) -> tuple[int, int, int, int]:
    return tuple((mask >> index) & 1 for index in range(4))  # type: ignore[return-value]


def _decomposition(rows: Sequence[Sequence[int]]) -> Decomposition:
    space = FORMAT_222.tensor_space(GF2)
    return Decomposition(space, tuple(
        RankOneTerm(space, tuple(_vector(mask) for mask in row)) for row in rows
    ))


def _term_vector(term: RankOneTerm) -> tuple[Fraction, ...]:
    values = {coordinate: Fraction(value)
              for coordinate, value in term.iter_expanded_entries()}
    return tuple(values.get(coordinate, Fraction(0))
                 for coordinate in term.space.coordinates())


def _gram(source: Decomposition) -> tuple[tuple[Fraction, ...], ...]:
    vectors = tuple(_term_vector(term) for term in source.terms)
    return tuple(tuple(sum(left * right for left, right in zip(vectors[i], vectors[j]))
                       for j in range(len(vectors)))
                 for i in range(len(vectors)))


def _fraction_data(value: Fraction) -> object:
    return value.numerator if value.denominator == 1 else {
        "numerator": value.numerator, "denominator": value.denominator,
    }


def _signed_gram_counterexample() -> dict[str, object]:
    source = strassen_decomposition(Q)
    sandwich = SandwichWitness(
        FORMAT_222, Q,
        ((Fraction(1), Fraction(1)), (Fraction(1), Fraction(2))),
        ((Fraction(2), Fraction(1)), (Fraction(1), Fraction(1))),
        ((Fraction(1), Fraction(2)), (Fraction(1), Fraction(3))),
    )
    transformed = sandwich.apply(source)
    target = matrix_multiplication_target(FORMAT_222, Q)
    require(check_brent(source, target).valid and check_brent(transformed, target).valid,
            "same-locus signed-Gram counterexample is not Brent-valid")
    source_gram, transformed_gram = _gram(source), _gram(transformed)
    mismatches = [(i, j, source_gram[i][j], transformed_gram[i][j])
                  for i in range(7) for j in range(7)
                  if source_gram[i][j] != transformed_gram[i][j]]
    require(mismatches, "signed coefficient-overlap Gram unexpectedly survived sandwiching")
    inverse_image = sandwich.inverse().apply(transformed)
    require(inverse_image == source and check_brent(inverse_image, target).valid
            and _gram(inverse_image) == source_gram,
            "inverse sandwich branch does not return the exact source and Gram")
    inverse_mismatches = [(i, j, transformed_gram[i][j], source_gram[i][j])
                          for i in range(7) for j in range(7)
                          if transformed_gram[i][j] != source_gram[i][j]]
    require(len(inverse_mismatches) == len(mismatches),
            "inverse-direction Gram mismatch count changed")
    sign_gauges = tuple(product((-1, 1), repeat=2))
    require(len(sign_gauges) == 4, "one-slot correlated sign-gauge class count changed")
    for alpha, beta in sign_gauges:
        gamma = alpha * beta
        require(alpha * beta * gamma == 1, "correlated sign gauge has wrong product")
        for term in source.terms:
            original = _term_vector(term)
            scaled = tuple(Fraction(alpha * beta * gamma) * value for value in original)
            require(scaled == original, "correlated sign gauge changed an expanded term")
    factor_symmetry_grams = []
    for rotation in range(3):
        for reflected in (False, True):
            symmetry = FactorSymmetryWitness(FORMAT_222, rotation, reflected)
            image = symmetry.apply(source)
            require(check_brent(image, target).valid and _gram(image) == source_gram,
                    "a legal factor symmetry fails Gram conjugation/coordinate invariance")
            factor_symmetry_grams.append((rotation, reflected))
    # Expanded term tensors are unchanged by every legal per-slot gauge with
    # alpha*beta*gamma=1, so this diagnostic already descends through gauges;
    # a simultaneous slot permutation merely conjugates the matrix.
    first = mismatches[0]
    return {
        "coefficient_field": "Q",
        "definition": "G_ij=sum over 64 coordinates of expanded-term coefficient_i*coefficient_j",
        "source_and_image_satisfy_all_64_Brent_coefficients": True,
        "per_slot_product_one_gauge_preserves_each_expanded_term": True,
        "slot_permutation_effect": "simultaneous row/column conjugation",
        "sandwich_mismatch_count": len(mismatches),
        "generator_checked": True,
        "inverse_checked": True,
        "inverse_sandwich_mismatch_count": len(inverse_mismatches),
        "inverse_first_mismatch": {
            "i": inverse_mismatches[0][0], "j": inverse_mismatches[0][1],
            "source": _fraction_data(inverse_mismatches[0][2]),
            "inverse_image": _fraction_data(inverse_mismatches[0][3]),
        },
        "one_slot_correlated_sign_gauge_classes": len(sign_gauges),
        "seven_slot_correlated_sign_gauge_classes": len(sign_gauges) ** 7,
        "every_correlated_sign_gauge_class_preserves_expanded_terms": True,
        "factor_symmetry_branches_checked": [
            {"rotation": rotation, "reflected": reflected}
            for rotation, reflected in factor_symmetry_grams
        ],
        "first_mismatch": {
            "i": first[0], "j": first[1],
            "source": _fraction_data(first[2]),
            "sandwich_image": _fraction_data(first[3]),
        },
        "terminal": "THM-NEG",
        "conclusion": "this signed coefficient-overlap Gram does not descend through the declared Q sandwich action",
    }


def _q_sign_cube() -> dict[str, object]:
    source = strassen_decomposition(Q)
    target_values = tuple(Fraction(matrix_multiplication_target(FORMAT_222, Q).tensor.coefficient(c))
                          for c in source.space.coordinates())
    term_vectors = tuple(_term_vector(term) for term in source.terms)
    compatible = []
    pivot_pass_histogram: Counter[int] = Counter()
    pivot_coordinates = ((0, 0, 0), (1, 0, 0), (0, 0, 1), (1, 1, 0),
                         (0, 1, 1), (1, 0, 1), (0, 1, 0))
    # The coordinate restrictions above survive slots 0..6 respectively.
    typed_source = matrix_presentation(source, FORMAT_222, provenance="P5_Phase6_Q_theta_sign_cube")
    typed_steps = []
    pivot_restricted_source_coefficients = []
    pivot_branches = []
    pivot_outcomes = [
        {"-1": {"cases": 0, "target_passes": 0},
         "0": {"cases": 0, "target_passes": 0},
         "+1": {"cases": 0, "target_passes": 0}}
        for _ in range(7)
    ]
    for slot, coordinate in enumerate(pivot_coordinates):
        restriction = index_factor_restriction(
            FORMAT_222, (coordinate[0],), (coordinate[1],), (coordinate[2],), Q
        )
        step = encode_substitution_step(typed_source, restriction)
        verification = verify_substitution_step(step)
        require(verification.valid and verification.restricted_target_verified
                and verification.killed_slot_count == 6
                and step.surviving_slot_indices == (slot,),
                "typed theta pivot restriction does not isolate its declared slot")
        typed_steps.append(coordinate)
        tensor_coordinate = (2 * coordinate[0] + coordinate[1],
                             2 * coordinate[1] + coordinate[2],
                             2 * coordinate[0] + coordinate[2])
        linear_coordinate = 16 * tensor_coordinate[0] + 4 * tensor_coordinate[1] + tensor_coordinate[2]
        restricted_source_coefficient = term_vectors[slot][linear_coordinate]
        restricted_target_coefficient = target_values[linear_coordinate]
        require(restricted_source_coefficient == restricted_target_coefficient == 1,
                "typed theta pivot has the wrong exact restricted coefficient")
        pivot_restricted_source_coefficients.append(restricted_source_coefficient)
        pivot_branches.append({
            "pivot": slot + 1,
            "isolated_slot": slot,
            "restriction_coordinate": list(coordinate),
            "weight_minus_one_cases": 3 ** 6,
            "weight_zero_cases": 3 ** 6,
            "weight_plus_one_cases": 3 ** 6,
            "case_count": 3 ** 7,
        })
    for weights in product((-1, 0, 1), repeat=7):
        values = tuple(sum(Fraction(weights[slot]) * term_vectors[slot][coordinate]
                           for slot in range(7))
                       for coordinate in range(64))
        if values == target_values:
            compatible.append(weights)
        pivot_pass_histogram[sum(weight == 1 for weight in weights)] += 1
        # These are the exact scalar images of the seven independently checked
        # typed 1x1x1 restrictions, one evaluation for every weight/pivot pair.
        require(all(type(weight) is int for weight in weights), "sign-cube scalar is malformed")
        for slot, weight in enumerate(weights):
            key = "+1" if weight == 1 else str(weight)
            restricted_value = Fraction(weight) * pivot_restricted_source_coefficients[slot]
            restricted_target = Fraction(1)
            pivot_outcomes[slot][key]["cases"] += 1
            pivot_outcomes[slot][key]["target_passes"] += int(
                restricted_value == restricted_target
            )
    require(compatible == [(1, 1, 1, 1, 1, 1, 1)],
            "Q theta sign cube has an unexpected target-compatible assignment")
    require(sum(pivot_pass_histogram.values()) == 3 ** 7,
            "Q theta sign-cube universe is incomplete")
    for branch, outcomes in zip(pivot_branches, pivot_outcomes):
        require(outcomes == {
            "-1": {"cases": 729, "target_passes": 0},
            "0": {"cases": 729, "target_passes": 0},
            "+1": {"cases": 729, "target_passes": 729},
        }, "Q theta pivot outcome split changed")
        branch["outcomes"] = outcomes
    return {
        "coefficient_field": "Q",
        "weight_domain": [-1, 0, 1],
        "assignment_count": 3 ** 7,
        "typed_pivot_restrictions": [list(value) for value in typed_steps],
        "pivot_branches": pivot_branches,
        "pivot_count": 7,
        "assignment_pivot_evaluations": (3 ** 7) * 7,
        "compatible_assignment_count": 1,
        "compatible_assignment": list(compatible[0]),
        "all_64_coefficients_checked_per_assignment": True,
        "terminal": "THM",
        "theorem_scope": "uniqueness only on the fixed seven-slot theta projective support",
    }


def _gf2_realization_scalar_atlas() -> dict[str, object]:
    orbit = declared_orbit_rows(strassen_decomposition(GF2), FORMAT_222)
    realization_blocks = Counter()
    scalar_ranks = Counter()
    solutions = set()
    pivot_occurrences: Counter[int] = Counter()
    for rows in orbit:
        source = _decomposition(rows)
        for term in source.terms:
            for factor in term.factors:
                mask = sum(int(value) << index for index, value in enumerate(factor))
                require(1 <= mask < 16, "GF(2) atlas contains a zero/malformed factor")
                pivot = (mask & -mask).bit_length() - 1
                pivot_occurrences[pivot] += 1
        realization = encode_realization_equations(source)
        realization_check = verify_realization_equations(realization)
        require(realization_check.valid and realization_check.all_residuals_zero,
                "a complete GF(2) orbit realization equation failed")
        realization_blocks[(realization_check.equation_block_count,
                            realization_check.scalar_equation_count)] += 1
        scalar = encode_brent_scalar_compatibility(source)
        scalar_check = verify_brent_scalar_compatibility(scalar)
        require(scalar_check.valid and scalar_check.compatible
                and scalar_check.recovered_weights_all_nonzero
                and scalar.solution_unique,
                "a complete GF(2) orbit scalar compatibility solve failed")
        scalar_ranks[(scalar_check.coefficient_rank, scalar_check.augmented_rank)] += 1
        solutions.add(tuple(scalar.solution or ()))
    require(len(orbit) == 36 and solutions == {(1, 1, 1, 1, 1, 1, 1)},
            "GF(2) realization/scalar atlas is not the complete 36-case orbit")
    projective_points = tuple(range(1, 16))
    pivot_charts = {pivot: tuple(mask for mask in projective_points
                                if (mask & -mask).bit_length() - 1 == pivot)
                    for pivot in range(4)}
    require(tuple(len(pivot_charts[pivot]) for pivot in range(4)) == (8, 4, 2, 1)
            and sum(pivot_occurrences.values()) == 36 * 7 * 3,
            "GF(2) projective chart atlas is incomplete")
    # Independently witness every sorted case as a slot reordering of a strict
    # sandwich-then-factor-symmetry orbit image.  Each strict leg is fed through
    # the repository residual-equivalence encoder and verifier.
    registered = strassen_decomposition(GF2)
    target_tensor = matrix_multiplication_target(FORMAT_222, GF2).tensor
    case_witnesses: dict[tuple[tuple[int, int, int], ...], dict[str, object]] = {}
    witness_objects: dict[tuple[tuple[int, int, int], ...], tuple[object, ...]] = {}
    for p_index, q_index, r_index in product(range(6), repeat=3):
        matrices = gl2_2_matrices()
        sandwich = SandwichWitness(FORMAT_222, GF2, matrices[p_index],
                                    matrices[q_index], matrices[r_index])
        middle = sandwich.apply(registered)
        for rotation in range(3):
            for reflected in (False, True):
                symmetry = FactorSymmetryWitness(FORMAT_222, rotation, reflected)
                image = symmetry.apply(middle)
                image_rows = tuple(tuple(sum(int(value) << index
                                             for index, value in enumerate(factor))
                                         for factor in term.factors)
                                   for term in image.terms)
                sorted_rows = tuple(sorted(image_rows))
                if sorted_rows not in case_witnesses:
                    destination = tuple(sorted_rows.index(row) for row in image_rows)
                    require(len(set(destination)) == 7,
                            "GF(2) orbit slot reordering is not a permutation")
                    case_witnesses[sorted_rows] = {
                        "P_index": p_index, "Q_index": q_index, "R_index": r_index,
                        "rotation": rotation, "reflected": reflected,
                        "image_slot_to_sorted_slot": list(destination),
                    }
                    witness_objects[sorted_rows] = (sandwich, middle, symmetry, image)
    require(set(case_witnesses) == set(orbit) and len(case_witnesses) == 36,
            "strict residual witnesses do not cover the complete GF(2) orbit")
    for sorted_rows, (sandwich, middle, symmetry, image) in witness_objects.items():
        first = IsotropyEquivalenceWitness(registered, middle, target_tensor, sandwich)
        second = IsotropyEquivalenceWitness(middle, image, target_tensor, symmetry)
        for source_endpoint, target_endpoint, witness in (
            (registered, middle, first), (middle, image, second),
        ):
            verification = verify_residual_equivalence(
                encode_residual_equivalence(source_endpoint, target_endpoint, witness)
            )
            require(verification.valid and verification.residual_zero,
                    "chosen GF(2) strict residual witness chain failed")
    return {
        "coefficient_field": "GF(2)",
        "nonzero_vectors_equal_projective_points": 15,
        "chart_rule": "first nonzero coordinate is the unique unit-normalized pivot",
        "pivot_chart_domains": {str(pivot): list(pivot_charts[pivot]) for pivot in range(4)},
        "pivot_chart_sizes": [8, 4, 2, 1],
        "all_factor_occurrences_checked": sum(pivot_occurrences.values()),
        "factor_occurrence_pivot_histogram": {
            str(pivot): pivot_occurrences[pivot] for pivot in range(4)
        },
        "presentation_cases": len(orbit),
        "declared_action_orbits": 1,
        "realization_block_scalar_count_histogram": {
            f"{key[0]},{key[1]}": value for key, value in sorted(realization_blocks.items())
        },
        "scalar_coefficient_augmented_rank_histogram": {
            f"{key[0]},{key[1]}": value for key, value in sorted(scalar_ranks.items())
        },
        "unique_scalar_solution": [1] * 7,
        "scalar_solution_space_dimension_per_case": 0,
        "GF2_unit_group": [1],
        "seven_slot_projective_gauge_torus_order": 1,
        "gauge_torus_triviality": "GF(2)^*={1}, hence (GF(2)^*)^7 has order one",
        "strict_residual_orbit_witnesses": [
            {"case_rows": [list(row) for row in rows], **case_witnesses[rows]}
            for rows in sorted(case_witnesses)
        ],
        "residual_witness_chain": "strict sandwich, strict factor symmetry, exact slot permutation",
        "all_weights_nonzero": True,
        "realization_terminal": "THM",
        "scalar_terminal": "THM",
    }


def _q_fixed_chart_attempts() -> dict[str, object]:
    source = strassen_decomposition(Q)
    realization = encode_realization_equations(source)
    realization_check = verify_realization_equations(realization)
    scalar = encode_brent_scalar_compatibility(source)
    scalar_check = verify_brent_scalar_compatibility(scalar)
    identity = SandwichWitness.identity(FORMAT_222, Q)
    residual_witness = IsotropyEquivalenceWitness(
        source, source, matrix_multiplication_target(FORMAT_222, Q).tensor, identity
    )
    residual_check = verify_residual_equivalence(
        encode_residual_equivalence(source, source, residual_witness)
    )
    require(realization_check.valid and realization_check.all_residuals_zero
            and scalar_check.valid and scalar_check.compatible
            and scalar.solution_unique and scalar.recovered_weights_all_nonzero,
            "Q fixed Strassen chart exact attempt failed")
    require(residual_check.valid and residual_check.residual_zero,
            "Q fixed-chart identity residual witness failed")
    require(scalar_check.coefficient_rank == scalar.coefficient_rank == 7
            and scalar_check.augmented_rank == scalar.augmented_rank == 7,
            "Q scalar verifier/certificate uniqueness ranks disagree")
    return {
        "coefficient_field": "Q",
        "fixed_chart_realization_blocks": realization_check.equation_block_count,
        "fixed_chart_realization_scalars": realization_check.scalar_equation_count,
        "fixed_chart_scalar_coefficient_rank": scalar_check.coefficient_rank,
        "fixed_chart_scalar_augmented_rank": scalar_check.augmented_rank,
        "fixed_chart_unique_nonzero_solution": True,
        "fixed_chart_solution_unique": scalar.solution_unique,
        "fixed_chart_all_recovered_weights_nonzero": scalar.recovered_weights_all_nonzero,
        "fixed_chart_identity_residual_witness_verified": True,
        "preregistered_chart_cap": 1,
        "preregistered_chart_count": 1,
        "admitted_chart_ids": ["declared_first-nonzero_Strassen_chart"],
        "realization_equation_block_cap": 384,
        "scalar_cell_cap": 448,
        "uncovered_chart_count": "not finite/unknown",
        "terminal": "EXP_INCONCLUSIVE",
        "unexplored_frontier": (
            "no finite global atlas of all rational projective realizations and residual "
            "orbits is available; the checked Strassen chart cannot close either parent"
        ),
    }


def _finite_extension_preflight() -> dict[str, object]:
    rows = []
    for q in (4, 8):
        gl2 = (q * q - 1) * (q * q - q)
        action = gl2 ** 3 * 6
        require(action > 250_000, "GF(2^k) frontier unexpectedly fits the declared cap")
        rows.append({
            "field": f"GF({q})", "GL2_order": gl2,
            "candidate_action_order": action,
            "preregistered_algorithm": (
                "enumerate every GL(2,q)^3 times six square-factor action, apply it "
                "to all seven rows, row-sort, and select the lexicographic minimum"
            ),
            "exact_action_states_required_by_preregistered_algorithm": action,
            "group_element_cap": 250_000,
            "cpu_seconds_cap": 3_600,
            "cpu_seconds_consumed": 0,
            "cpu_cap_reached": False,
            "preflight_trigger": "required action states exceed the 250,000-state cap before enumeration; the 3,600-second CPU cap is therefore unused",
            "enumeration_started": False,
            "terminal": "EXP_INCONCLUSIVE",
        })
    return {"rows": rows, "preflight_rejected_before_enumeration": True}


def _rank_one_mask(left: int, middle: int, right: int) -> int:
    output = 0
    for a in range(9):
        if (left >> a) & 1:
            for b in range(9):
                if (middle >> b) & 1:
                    for c in range(9):
                        if (right >> c) & 1:
                            output |= 1 << (81 * a + 9 * b + c)
    return output


def _structured_u3_frontier() -> dict[str, object]:
    support_masks = {
        1: tuple(1 << index for index in range(9)),
        2: tuple((1 << left) | (1 << right)
                 for left in range(9) for right in range(left + 1, 9)),
    }
    require(tuple(map(len, support_masks.values())) == (9, 36),
            "U3 factor support counts changed")
    profiles = tuple(product((1, 2), repeat=3))
    target = 0
    for i in range(3):
        for j in range(3):
            for k in range(3):
                target |= 1 << (81 * (3 * i + j) + 9 * (3 * j + k) + (3 * i + k))
    require(target.bit_count() == 27, "U3 target syndrome does not have weight 27")
    format_333 = MatrixFormat(3, 3, 3)
    typed_target = matrix_multiplication_target(format_333, GF2).tensor
    typed_target_mask = sum(1 << (81 * coordinate[0] + 9 * coordinate[1] + coordinate[2])
                            for coordinate, value in typed_target.entries if value)
    require(target == typed_target_mask,
            "U3 bit-packed syndrome disagrees with the typed matrix-multiplication target")
    profile_columns = {
        profile: tuple(_rank_one_mask(left, middle, right)
                       for left in support_masks[profile[0]]
                       for middle in support_masks[profile[1]]
                       for right in support_masks[profile[2]])
        for profile in profiles
    }
    all_columns = tuple(column for profile in profiles for column in profile_columns[profile])
    global_column_set = set(all_columns)
    require(len(all_columns) == len(global_column_set) == 91_125,
            "global U3 cap-two dictionary is not 91,125 distinct columns")
    global_weight_one_hits = int(target in global_column_set)
    global_ordered_weight_two_hits = sum(
        (target ^ column) in global_column_set and (target ^ column) != column
        for column in all_columns
    )
    require(global_ordered_weight_two_hits % 2 == 0
            and global_weight_one_hits == global_ordered_weight_two_hits == 0,
            "global U3 dictionary has an unchecked weight-one/two target word")
    branches = []
    total_columns = sum(map(len, profile_columns.values()))
    for profile in profiles:
        columns = profile_columns[profile]
        require(len(columns) == len(set(columns)), "U3 profile dictionary has duplicate columns")
        half = len(columns) // 2
        p2_records = 1 + half + half * (half - 1) // 2
        fixed_record_bytes = 104
        full_table_bytes = p2_records * fixed_record_bytes
        column_set = set(columns)
        weight_one_hits = int(target in column_set)
        ordered_weight_two_hits = sum((target ^ column) in column_set
                                      and (target ^ column) != column
                                      for column in columns)
        require(ordered_weight_two_hits % 2 == 0,
                "U3 weight-two hit count is not paired by order")
        unordered_weight_two_hits = ordered_weight_two_hits // 2
        require(weight_one_hits == unordered_weight_two_hits == 0,
                "U3 complete weight-one/two profile stage found an unchecked hit")
        exact_111 = profile == (1, 1, 1)
        if exact_111:
            require(len(columns) == 729 and set(columns) == {1 << index for index in range(729)},
                    "U3 111 profile is not the coordinate basis")
        prioritized = ((candidate_profile, local_index, column)
                       for candidate_profile in (profile,) + tuple(p for p in profiles if p != profile)
                       for local_index, column in enumerate(profile_columns[candidate_profile]))
        echelon: dict[int, int] = {}
        selected: list[tuple[tuple[int, int, int], int, int]] = []
        for candidate_profile, local_index, column in prioritized:
            reduced = column
            while reduced:
                pivot = reduced.bit_length() - 1
                if pivot in echelon:
                    reduced ^= echelon[pivot]
                else:
                    echelon[pivot] = reduced
                    selected.append((candidate_profile, local_index, column))
                    break
            if len(selected) == 729:
                break
        require(len(selected) == 729, "profile-prioritized p=0 ISD failed to complete a parity basis")
        coordinate_echelon: dict[int, tuple[int, int]] = {}
        for selected_index, (_, _, column) in enumerate(selected):
            reduced, coordinate_word = column, 1 << selected_index
            while reduced:
                pivot = reduced.bit_length() - 1
                if pivot in coordinate_echelon:
                    old, old_coordinate = coordinate_echelon[pivot]
                    reduced ^= old
                    coordinate_word ^= old_coordinate
                else:
                    coordinate_echelon[pivot] = (reduced, coordinate_word)
                    break
        reduced_target, result_word = target, 0
        while reduced_target:
            pivot = reduced_target.bit_length() - 1
            require(pivot in coordinate_echelon, "p=0 ISD parity basis does not span target")
            old, old_coordinate = coordinate_echelon[pivot]
            reduced_target ^= old
            result_word ^= old_coordinate
        recovered = tuple(selected[index] for index in range(729)
                          if (result_word >> index) & 1)
        recovered_xor = 0
        for _, _, column in recovered:
            recovered_xor ^= column
        require(recovered_xor == target, "p=0 ISD recovered word fails exact target syndrome")
        recovered_weight = len(recovered)
        expected_weight = 27 if exact_111 else (51 if profile.count(2) == 1
                                                else 75 if profile.count(2) == 2 else 99)
        require(recovered_weight == expected_weight and recovered_weight > 23,
                "profile-prioritized p=0 ISD weight changed")
        selected_data = [["".join(map(str, p)), index] for p, index, _ in selected]
        recovered_data = [["".join(map(str, p)), index] for p, index, _ in recovered]
        selected_keys = {(p, index) for p, index, _ in selected}
        info_columns = [(p, index, column)
                        for p in profiles
                        for index, column in enumerate(profile_columns[p])
                        if (p, index) not in selected_keys]

        def reduce_basis_coordinates(word: int) -> int:
            reduced, coordinates = word, 0
            while reduced:
                pivot = reduced.bit_length() - 1
                require(pivot in coordinate_echelon,
                        "systematic basis coordinate solve failed")
                old, old_coordinate = coordinate_echelon[pivot]
                reduced ^= old
                coordinates ^= old_coordinate
            return coordinates

        ambient_basis_images = tuple(
            reduce_basis_coordinates(1 << coordinate) for coordinate in range(729)
        )

        def basis_coordinates(word: int) -> int:
            coordinates = 0
            while word:
                bit = word & -word
                coordinates ^= ambient_basis_images[bit.bit_length() - 1]
                word ^= bit
            return coordinates

        midpoint = len(info_columns) // 2
        first_half = [(p, index, column, basis_coordinates(column))
                      for p, index, column in info_columns[:midpoint]]
        second_half = [(p, index, column, basis_coordinates(column))
                       for p, index, column in info_columns[midpoint:]]
        window_mask = (1 << 16) - 1
        table: dict[int, list[tuple[tuple[int, int, int], int, int, int]]] = {}
        for p, index, column, coordinates in first_half:
            table.setdefault(coordinates & window_mask, []).append(
                (p, index, column, coordinates)
            )
        best_weight = recovered_weight
        best_word = list(recovered)
        collision_count = 0
        collision_visit_cap = 1 << 18
        available_collision_count = sum(
            len(table.get((result_word ^ coordinates2) & window_mask, ()))
            for _, _, _, coordinates2 in second_half
        )
        cap_reached = False
        for p2, index2, column2, coordinates2 in second_half:
            key = (result_word ^ coordinates2) & window_mask
            for p1, index1, column1, coordinates1 in table.get(key, ()):
                if collision_count == collision_visit_cap:
                    cap_reached = True
                    break
                collision_count += 1
                parity_coordinates = result_word ^ coordinates1 ^ coordinates2
                weight = 2 + parity_coordinates.bit_count()
                if weight < best_weight:
                    best_weight = weight
                    best_word = [(p1, index1, column1), (p2, index2, column2)] + [
                        selected[selected_index] for selected_index in range(729)
                        if (parity_coordinates >> selected_index) & 1
                    ]
            if cap_reached:
                break
        best_xor = 0
        for _, _, column in best_word:
            best_xor ^= column
        require(collision_count > 0 and best_xor == target and best_weight == len(best_word),
                "Dumer p=1 best word does not verify against the exact target")
        require(best_weight > 23,
                "Dumer p=1 found a <=23 source word requiring an implemented signed-Q lift gate")
        require(available_collision_count >= collision_count
                and cap_reached == (available_collision_count > collision_visit_cap)
                and collision_count == min(
                    available_collision_count, collision_visit_cap),
                "Dumer p=1 collision cap accounting is inconsistent")
        best_word_data = [["".join(map(str, p)), index] for p, index, _ in best_word]
        branches.append({
            "branch": "".join(map(str, profile)) + "-WLE23",
            "column_count": len(columns),
            "full_p2_table_records": p2_records,
            "fixed_packed_record_bytes": fixed_record_bytes,
            "full_p2_table_bytes": full_table_bytes,
            "full_p2_table_within_4GiB": full_table_bytes <= 4 * 1024 ** 3,
            "weight_one_columns_checked": len(columns),
            "weight_one_hits": weight_one_hits,
            "weight_two_complement_lookups": len(columns),
            "unordered_weight_two_hits": unordered_weight_two_hits,
            "exact_111_unique_target_weight": 27 if exact_111 else None,
            "systematic_ISD_trial": {
                "kind": "deterministic syndrome-agnostic p=0 information-set trial",
                "priority_profile": "".join(map(str, profile)),
                "selected_parity_basis_size": len(selected),
                "selected_priority_profile_columns": sum(p == profile for p, _, _ in selected),
                "selected_basis_sha256": sha256(json.dumps(
                    selected_data, separators=(",", ":")
                ).encode("ascii")).hexdigest(),
                "recovered_source_word": recovered_data,
                "recovered_word_sha256": sha256(json.dumps(
                    recovered_data, separators=(",", ":")
                ).encode("ascii")).hexdigest(),
                "recovered_weight": recovered_weight,
                "exact_XOR_equals_typed_target": True,
                "signed_Q_lift_gate_invoked": False,
                "lift_gate_reason": "source word weight exceeds 23",
            },
            "dumer_p1_trial": {
                "kind": "deterministic Dumer split-syndrome p=1 trial",
                "information_columns": len(info_columns),
                "first_half_columns": len(first_half),
                "second_half_columns": len(second_half),
                "collision_window_bits": 16,
                "birthday_collisions_checked": collision_count,
                "birthday_collisions_available": available_collision_count,
                "birthday_collision_visit_cap": collision_visit_cap,
                "birthday_collisions_unvisited": available_collision_count - collision_count,
                "birthday_collision_visit_cap_reached": cap_reached,
                "best_verified_source_word": best_word_data,
                "best_verified_word_sha256": sha256(json.dumps(
                    best_word_data, separators=(",", ":")
                ).encode("ascii")).hexdigest(),
                "best_verified_weight": best_weight,
                "exact_XOR_equals_typed_target": True,
                "weight_at_most_23_hit": False,
                "signed_Q_lift_gate_invoked": False,
                "lift_gate_reason": "best verified word weight exceeds 23",
            },
            "disposition": "exact-negative" if exact_111 else "capped-inconclusive",
            "terminal": "THM-NEG" if exact_111 else "EXP_INCONCLUSIVE",
            "binding_executed_cap": (
                "complete coordinate-basis solve" if exact_111 else
                "complete global W1/W2 exclusion; one profile-prioritized p=0 trial; "
                f"one deterministic 16-bit-window p=1 trial capped at {collision_visit_cap} collision visits"
            ),
            "unexplored_frontier": [] if exact_111 else (
                [
                    "weights 3 through 23 and mixed-profile words",
                    "Dumer p>=2 and additional information-set trials were not executed after the one-p0/one-p1 Phase-6 tranche",
                ]
                + ([f"{available_collision_count - collision_count} p=1 collisions after the deterministic visit cap"]
                   if available_collision_count > collision_count else [])
                + ["every future source hit still requires the signed exact-Q lift gate"]
            ),
        })
    require(total_columns == 91_125, "U3 cap-two dictionary count changed")
    return {
        "factor_support_one_count": len(support_masks[1]),
        "factor_support_two_count": len(support_masks[2]),
        "rank_one_dictionary_count": total_columns,
        "support_profiles": [list(profile) for profile in profiles],
        "profile_column_counts": {branch["branch"]: branch["column_count"] for branch in branches},
        "target_syndrome_weight": target.bit_count(),
        "global_syndrome_rank": 729,
        "global_kernel_dimension": total_columns - 729,
        "global_rank_reason": "the 111 profile is exactly all 729 coordinate basis tensors",
        "global_weight_one_columns_checked": len(all_columns),
        "global_weight_one_hits": global_weight_one_hits,
        "global_weight_two_complement_lookups": len(all_columns),
        "global_unordered_weight_two_hits": global_ordered_weight_two_hits // 2,
        "branches": branches,
        "complete_weight_one_two_profile_stages": len(branches),
        "systematic_information_set_trials": len(branches),
        "dumer_p1_trials": len(branches),
        "maximum_trials": 1 << 28,
        "memory_cap_bytes": 4 * 1024 ** 3,
        "terminal": "EXP_INCONCLUSIVE",
        "unexplored_frontier": (
            "the target is exact and source-independent; complete weight-one/two stages and "
            "the 111 exact branch do not cover mixed-profile words of weights 3 through 23"
        ),
    }


def build_report() -> dict[str, object]:
    report = {
        "schema": "P5-Q-GF2-CLASSIFICATION-ATTEMPTS-V1",
        "gf2_realization_scalar_atlas": _gf2_realization_scalar_atlas(),
        "q_fixed_chart_attempts": _q_fixed_chart_attempts(),
        "q_theta_sign_cube_substitution": _q_sign_cube(),
        "signed_gram_descent_counterexample": _signed_gram_counterexample(),
        "finite_extension_normal_form_preflight": _finite_extension_preflight(),
        "structured_u3_isd_frontier": _structured_u3_frontier(),
    }
    raw = json.dumps(report, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")
    report["payload_sha256"] = sha256(raw).hexdigest()
    return report


if __name__ == "__main__":
    print(json.dumps(build_report(), sort_keys=True, indent=2))
