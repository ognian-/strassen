#!/usr/bin/env python3
"""Optimization-safe acceptance checks for the Phase 1 exact action core."""

from __future__ import annotations

import ast
from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from brent import (
    BrentEquation,
    BrentError,
    BrentSchema,
    LowerBoundCertificate,
    assess_presentation,
    brent_residual,
    check_brent,
    matrix_multiplication_target,
    mutate_factor_coefficient,
    naive_decomposition,
    require_nonzero_term_locus,
    strassen_decomposition,
)
from equivalence import (
    CompositeWitness,
    EquivalenceError,
    FactorSymmetryWitness,
    GaugeWitness,
    PermutationWitness,
    SandwichWitness,
    evaluate_form,
)
from exact_linalg import (
    BaseRing,
    ExactArithmeticError,
    MAX_PRIME_MODULUS,
    Q,
    Z,
    determinant,
    identity_matrix,
    integral_kernel,
    inverse_matrix,
    matrix_multiply,
    matrix_vector_multiply,
    nullspace,
    rank,
    rational_nullspace,
    rational_rank,
    transpose,
)
from scheme_io import (
    LiftMetadata,
    MAX_CANONICAL_TARGET_COEFFICIENTS,
    MAX_FACTOR_DIMENSION,
    MAX_INTEGER_DIGITS,
    MAX_JSON_BYTES,
    MAX_SCALAR_BITS,
    MAX_SOURCE_BYTES,
    RANK_KIND_PRESENTATION,
    RELATION_CANDIDATE,
    RELATION_VERIFIED,
    SchemeDocument,
    SchemeIOError,
    SourceMetadata,
    TERM_LOCUS_NONZERO,
    TERM_LOCUS_SLOTS,
    default_analysis_context,
    dumps_scheme,
    import_published_expression,
    load_scheme,
    loads_scheme,
    parse_published_expression,
    save_scheme,
    scheme_from_data,
    scheme_to_data,
    source_sha256,
    verified_analysis_context,
    verify_source_hash,
)
from tensor_scheme import (
    AnalysisContext,
    Decomposition,
    FactorSpace,
    MatrixFormat,
    MatrixMultiplicationTarget,
    RankOneTerm,
    Tensor,
    TensorSpace,
    TensorTypeError,
    matrix_to_vector,
    vector_to_matrix,
)
from verification import VerificationError, require, require_rejected


ROOT = Path(__file__).resolve().parent
FORMAT_222 = MatrixFormat(2, 2, 2)


def require_equal(actual: object, expected: object, label: str) -> None:
    require(actual == expected, f"{label}: got {actual!r}, expected {expected!r}")


def require_matrix_equal(actual: object, expected: object, label: str) -> None:
    require_equal(actual, expected, label)


def support_gram(decomposition: Decomposition) -> list[list[int]]:
    supports = [term.expand().support for term in decomposition.terms]
    return [[len(left & right) for right in supports] for left in supports]


def check_exact_linalg() -> None:
    gf2 = BaseRing.prime_field(2)
    gf5 = BaseRing.prime_field(5)
    require_equal(Z.label, "Z", "integer-ring label")
    require_equal(Q.label, "Q", "rational-ring label")
    require_equal(gf5.label, "GF(5)", "finite-field label")
    require_equal((Z.characteristic, Q.characteristic, gf5.characteristic),
                  (0, 0, 5), "ring characteristics")
    require_equal(Q.coerce(Fraction(6, 8)), Fraction(3, 4), "rational coercion")
    require_equal(gf5.coerce(Fraction(3, 2)), 4, "rational reduction modulo five")
    require_equal(gf5.coerce_from(Fraction(3, 2), Q), 4,
                  "declared rational reduction modulo five")
    require_equal(gf5.inverse(2), 3, "finite-field inverse")
    require_equal(gf5.add(4, 4), 3, "finite-field addition")
    require(Z.is_unit(-1) and not Z.is_unit(2), "Z must have only +/-1 scalar units")
    require_rejected(lambda: BaseRing.prime_field(4), label="composite modulus",
                     error=ExactArithmeticError)
    require_rejected(lambda: BaseRing.from_json({"kind": [], "modulus": None}),
                     label="non-string base-ring kind", error=ExactArithmeticError)
    require_rejected(lambda: gf2.coerce(Fraction(1, 2)),
                     label="denominator zero modulo p", error=ExactArithmeticError)
    require_rejected(lambda: Z.coerce(Fraction(1, 2)),
                     label="implicit fraction over Z", error=ExactArithmeticError)
    require_rejected(lambda: Q.coerce_from(1, gf2),
                     label="unwitnessed finite-field lift", error=ExactArithmeticError)
    require_rejected(lambda: Z.coerce_from(Fraction(1), Q),
                     label="implicit rational-to-integral base change",
                     error=ExactArithmeticError)
    require_rejected(lambda: gf5.coerce_from(1, gf2),
                     label="base change between unrelated prime fields",
                     error=ExactArithmeticError)
    require_rejected(lambda: Q.coerce_from(Fraction(1, 2), Z),
                     label="nonmember rational falsely declared over Z to Q",
                     error=ExactArithmeticError)
    require_rejected(lambda: gf5.coerce_from(Fraction(1, 2), Z),
                     label="nonmember rational falsely declared over Z to GF(p)",
                     error=ExactArithmeticError)
    require_equal(MAX_PRIME_MODULUS, (1 << 64) - 1,
                  "documented finite-field modulus range")
    require_equal(BaseRing.prime_field(18_446_744_073_709_551_557).characteristic,
                  18_446_744_073_709_551_557,
                  "deterministic 64-bit primality fixture")
    require_rejected(lambda: BaseRing.prime_field(1 << 200_000),
                     label="hostile huge finite-field modulus",
                     error=ExactArithmeticError)

    left = [[2, 3], [5, 7]]
    right = [[11, 13], [17, 19]]
    require_matrix_equal(matrix_multiply(left, right, Z), [[73, 83], [174, 198]],
                         "integer matrix product")
    require_equal(determinant(left, Z), -1, "Bareiss integer determinant")
    require_equal(determinant(left, Q), Fraction(-1), "rational determinant")
    require_equal(determinant([[1, 1], [1, 0]], gf2), 1,
                  "finite-field determinant")
    require_equal(rank([[1, 1], [1, 1]], gf2), 1, "finite-field rank")
    require_equal(rational_rank([[2, 1, 1]]), 1, "rational rank of integer input")
    rational_basis = rational_nullspace([[2, 1, 1]])
    require_equal(rational_basis,
                  ((Fraction(-1, 2), Fraction(1), Fraction(0)),
                   (Fraction(-1, 2), Fraction(0), Fraction(1))),
                  "rational nullspace")
    for vector in rational_basis:
        require_equal(matrix_vector_multiply([[2, 1, 1]], vector, Q), [Fraction(0)],
                      "rational nullspace vector")
    require_equal(nullspace([[1, 1, 0]], gf2), ((1, 1, 0), (0, 0, 1)),
                  "finite-field nullspace")

    lattice_basis = integral_kernel([[2, 1, 1]])
    require_equal(len(lattice_basis), 2, "integral-kernel rank")
    for vector in lattice_basis:
        require_equal(matrix_vector_multiply([[2, 1, 1]], vector, Z), [0],
                      "integral-kernel vector")
    target = (-1, 1, 1)
    represented = any(
        tuple(a * lattice_basis[0][index] + b * lattice_basis[1][index]
              for index in range(3)) == target
        for a in range(-4, 5) for b in range(-4, 5)
    )
    require(represented,
            "integral kernel is not saturated: it missed (-1,1,1)")
    cleared_rational_basis = ((-1, 2, 0), (-1, 0, 2))
    missed_by_naive_clearing = not any(
        tuple(a * cleared_rational_basis[0][index]
              + b * cleared_rational_basis[1][index]
              for index in range(3)) == target
        for a in range(-4, 5) for b in range(-4, 5)
    )
    require(missed_by_naive_clearing,
            "integral/rational kernel distinction fixture stopped distinguishing")
    require_equal(rational_rank(transpose(lattice_basis)), 2,
                  "integral-kernel basis independence")

    unimodular = [[1, 2], [3, 5]]
    require_matrix_equal(
        matrix_multiply(unimodular, inverse_matrix(unimodular, Z), Z),
        identity_matrix(2, Z), "unimodular integer inverse",
    )
    require_rejected(lambda: inverse_matrix([[2, 0], [0, 1]], Z),
                     label="non-unimodular integer inverse", error=ExactArithmeticError)
    require_matrix_equal(inverse_matrix([[2, 0], [0, 1]], Q),
                         [[Fraction(1, 2), Fraction(0)],
                          [Fraction(0), Fraction(1)]],
                         "explicit rational inverse")


def check_tensor_and_brent() -> None:
    general_space = TensorSpace(
        Z,
        (
            FactorSpace("F0", ("x0", "x1")),
            FactorSpace("F1", ("y0",)),
            FactorSpace("F2", ("z0", "z1")),
            FactorSpace("F3", ("w0", "w1")),
        ),
        "four_factor_fixture",
    )
    general_term = RankOneTerm(general_space, (
        (1, 2), (3,), (-1, 1), (2, 0),
    ))
    require_equal(general_space.arity, 4, "arbitrary tensor arity")
    require_equal(general_space.coordinate_count, 8, "arbitrary tensor coordinates")
    require_equal(general_term.expand().coefficient((1, 0, 1, 0)), 12,
                  "four-factor rank-one expansion")
    require_equal((general_term.expand() - general_term.expand()), Tensor.zero(general_space),
                  "general tensor subtraction")
    require_equal(general_term.base_change(Q).expand(), general_term.expand().base_change(Q),
                  "general tensor base change")
    require_rejected(lambda: Tensor(general_space, {(2, 0, 0, 0): 1}),
                     label="out-of-range tensor coordinate", error=TensorTypeError)
    require_rejected(lambda: RankOneTerm(general_space, ((1, 0), (1,), (1, 0))),
                     label="wrong tensor arity", error=TensorTypeError)
    require_rejected(lambda: GaugeWitness(Z, ((1, 1),)).apply(
        Decomposition(general_space, (general_term,))),
        label="three-factor gauge on arbitrary arity", error=EquivalenceError)

    context = default_analysis_context(FORMAT_222, Z)
    require_equal(set(context.to_json()), set(AnalysisContext._KEYS),
                  "nine-field analysis context")
    require_equal(AnalysisContext.from_json(context.to_json()), context,
                  "analysis-context round trip")
    require_rejected(lambda: AnalysisContext.from_json({"base_ring": "Z"}),
                     label="partial analysis context", error=TensorTypeError)

    schema_222 = BrentSchema.for_format(FORMAT_222)
    schema_333 = BrentSchema.for_format(MatrixFormat(3, 3, 3))
    require_equal(schema_222.equation_count, 64, "2x2 Brent equation count")
    require_equal(schema_333.equation_count, 729, "3x3 Brent equation count")
    require_equal(len({equation.coordinate for equation in schema_222.equations}), 64,
                  "Brent coordinate uniqueness")
    require_equal(sum(equation.target_coefficient for equation in schema_222.equations),
                  8, "integral target coefficients")
    canonical_target = matrix_multiplication_target(FORMAT_222, Z)
    require_rejected(lambda: MatrixMultiplicationTarget(
        FORMAT_222, Tensor.zero(canonical_target.tensor.space)),
        label="zero distinguished matrix-multiplication target",
        error=TensorTypeError)
    corrupted_target_tensor = canonical_target.tensor + Tensor(
        canonical_target.tensor.space, {(0, 0, 0): 1}
    )
    require_rejected(lambda: MatrixMultiplicationTarget(
        FORMAT_222, corrupted_target_tensor),
        label="one-coordinate-corrupted distinguished target",
        error=TensorTypeError)
    require_rejected(lambda: BrentSchema(FORMAT_222, ()),
                     label="empty Brent schema", error=BrentError)
    first_equation = schema_222.equations[0]
    mutated_equations = list(schema_222.equations)
    mutated_equations[0] = BrentEquation(
        first_equation.coordinate,
        first_equation.labels,
        first_equation.target_coefficient + 1,
    )
    require_rejected(lambda: BrentSchema(FORMAT_222, tuple(mutated_equations)),
                     label="mutated Brent target table", error=BrentError)
    relabeled_equations = list(schema_222.equations)
    relabeled_equations[0] = BrentEquation(
        first_equation.coordinate,
        ("a12", first_equation.labels[1], first_equation.labels[2]),
        first_equation.target_coefficient,
    )
    require_rejected(lambda: BrentSchema(FORMAT_222, tuple(relabeled_equations)),
                     label="mutated Brent label table", error=BrentError)

    format_11 = MatrixFormat(11, 11, 11)
    space_11 = format_11.tensor_space(Z)
    a_labels = space_11.factors[0].basis
    require_equal(len(a_labels), 121, "11x11 factor dimension")
    require_equal(len(set(a_labels)), 121, "11x11 basis-label injectivity")
    require_equal(a_labels[format_11.flat_index(0, 0, 10)], "a1_11",
                  "multidigit column label")
    require_equal(a_labels[format_11.flat_index(0, 10, 0)], "a11_1",
                  "multidigit row label")
    require(a_labels[format_11.flat_index(0, 0, 10)]
            != a_labels[format_11.flat_index(0, 10, 0)],
            "multidigit basis labels collided")

    for ring in (Z, Q, BaseRing.prime_field(2)):
        target = matrix_multiplication_target(FORMAT_222, ring)
        naive = naive_decomposition(FORMAT_222, ring)
        strassen = strassen_decomposition(ring)
        for label, decomposition, slots in (
            ("naive", naive, 8), ("Strassen", strassen, 7),
        ):
            result = check_brent(decomposition, target)
            require(result.valid, f"{label} failed over {ring.label}")
            require_equal(result.residual, Tensor.zero(target.tensor.space),
                          f"{label} zero residual over {ring.label}")
            require_equal(decomposition.slot_count, slots,
                          f"{label} slot count over {ring.label}")
            require(decomposition.is_nonzero_presentation,
                    f"{label} left nonzero locus over {ring.label}")
        mutated = mutate_factor_coefficient(naive, 0, 0, 0, ring.one)
        mutation_result = check_brent(mutated, target)
        require(not mutation_result.valid, f"mutation accepted over {ring.label}")
        require_equal(len(mutation_result.failing_coordinates), 1,
                      f"mutation failing-coordinate count over {ring.label}")
        require_equal(mutation_result.first_failure, ("a11", "b11", "c11"),
                      f"mutation coordinate report over {ring.label}")

    strassen_z = strassen_decomposition(Z)
    for target_ring in (Q, BaseRing.prime_field(2)):
        require_equal(strassen_z.expand().base_change(target_ring),
                      strassen_z.base_change(target_ring).expand(),
                      f"expansion/base-change commutation to {target_ring.label}")
    require_rejected(lambda: strassen_z.base_change(BaseRing.prime_field(2)).base_change(Q),
                     label="unverified GF(2)-to-Q lift", error=TensorTypeError)
    gf2_space = FORMAT_222.tensor_space(BaseRing.prime_field(2))
    require_rejected(lambda: Tensor.zero(gf2_space).base_change(Q),
                     label="unverified zero-tensor GF(2)-to-Q lift",
                     error=TensorTypeError)
    rational_bad_space = FORMAT_222.tensor_space(Q)
    rational_bad_term = RankOneTerm(
        rational_bad_space,
        ((Fraction(1, 2), 0, 0, 0), (1, 0, 0, 0), (1, 0, 0, 0)),
    )
    require_rejected(lambda: rational_bad_term.base_change(BaseRing.prime_field(2)),
                     label="rational denominator divisible by p", error=TensorTypeError)

    first = strassen_z.terms[0]
    zero_term = RankOneTerm(first.space, ((0, 0, 0, 0), first.factors[1], first.factors[2]))
    slots = Decomposition(first.space, (zero_term,))
    require_equal(slots.slot_count, 1, "Brent slot count outside nonzero locus")
    require(not slots.is_nonzero_presentation,
            "zero-factor slot was mislabeled a nonzero term")
    require_equal(zero_term.expand(), Tensor.zero(first.space),
                  "zero-factor term sparse early return")
    require_equal(slots.expand(), Tensor.zero(first.space),
                  "zero-only decomposition expansion")
    require_equal(Decomposition(first.space, ()).expand(), Tensor.zero(first.space),
                  "empty decomposition expansion")
    cancelling_z = Decomposition(
        first.space, (first, first.scale_factor(0, -1), zero_term)
    )
    require_equal(cancelling_z.expand(), Tensor.zero(first.space),
                  "one-pass integral coefficient cancellation")
    first_gf2 = first.base_change(BaseRing.prime_field(2))
    cancelling_gf2 = Decomposition(first_gf2.space, (first_gf2, first_gf2))
    require_equal(cancelling_gf2.expand(), Tensor.zero(first_gf2.space),
                  "one-pass finite-field coefficient cancellation")
    require_rejected(lambda: require_nonzero_term_locus(slots),
                     label="zero-factor nonzero-locus check", error=BrentError)
    assessment = assess_presentation(strassen_z, matrix_multiplication_target(FORMAT_222))
    require(assessment.satisfies_target and assessment.nonzero_terms,
            "presentation assessment lost direct facts")
    require_equal(assessment.certified_exact_rank, None,
                  "presentation alone must not claim exact tensor rank")
    certificate = LowerBoundCertificate(7, "test-only-hook", object())
    require_rejected(lambda: assess_presentation(
        strassen_z, matrix_multiplication_target(FORMAT_222), certificate),
        label="certificate without verifier", error=BrentError)
    require_rejected(lambda: assess_presentation(
        strassen_z, matrix_multiplication_target(FORMAT_222), certificate,
        lambda _certificate, _target: False),
        label="rejected lower-bound certificate", error=BrentError)


def check_equivalence_actions() -> None:
    strassen_z = strassen_decomposition(Z)
    target_z = matrix_multiplication_target(FORMAT_222, Z)
    slot_count = strassen_z.slot_count

    gauge1 = GaugeWitness(Z, tuple(
        (-1, 1) if index % 2 else (1, -1) for index in range(slot_count)
    ))
    gauge2 = GaugeWitness(Z, tuple(
        (-1, -1) if index % 3 else (1, 1) for index in range(slot_count)
    ))
    require_equal(GaugeWitness.identity(Z, slot_count).apply(strassen_z), strassen_z,
                  "gauge identity")
    require_equal(gauge1.inverse().apply(gauge1.apply(strassen_z)), strassen_z,
                  "gauge inverse")
    require_equal(gauge1.then(gauge2).apply(strassen_z),
                  gauge2.apply(gauge1.apply(strassen_z)), "gauge composition")
    require_equal(gauge1.apply(strassen_z).expand(), strassen_z.expand(),
                  "gauge preserves expansion")
    rational_gauge = GaugeWitness(
        Q, tuple((Fraction(1, 2), Fraction(3)) for _ in range(slot_count))
    )
    strassen_q = strassen_z.base_change(Q)
    require_equal(rational_gauge.apply(strassen_q).expand(), strassen_q.expand(),
                  "rational unit gauge")
    gf5 = BaseRing.prime_field(5)
    strassen_gf5 = strassen_decomposition(gf5)
    finite_gauge = GaugeWitness(gf5, tuple((2, 3) for _ in range(slot_count)))
    require_equal(finite_gauge.inverse().apply(finite_gauge.apply(strassen_gf5)),
                  strassen_gf5, "finite-field gauge inverse")
    require_rejected(lambda: GaugeWitness(Z, ((2, 1),)),
                     label="nonunit integer gauge", error=EquivalenceError)
    require_rejected(lambda: GaugeWitness(Q, ((0, 1),)),
                     label="zero rational gauge", error=EquivalenceError)

    reverse = PermutationWitness(tuple(reversed(range(slot_count))))
    rotate = PermutationWitness(tuple(range(1, slot_count)) + (0,))
    require_equal(PermutationWitness.identity(slot_count).apply(strassen_z), strassen_z,
                  "permutation identity")
    require_equal(reverse.inverse().apply(reverse.apply(strassen_z)), strassen_z,
                  "permutation inverse")
    require_equal(reverse.then(rotate).apply(strassen_z),
                  rotate.apply(reverse.apply(strassen_z)), "permutation composition")
    require_equal(reverse.apply(strassen_z).expand(), strassen_z.expand(),
                  "summand permutation preserves expansion")
    require_rejected(lambda: PermutationWitness((0, 0)),
                     label="non-permutation slot order", error=EquivalenceError)

    p1 = ((1, 1), (0, 1))
    q1 = ((1, 0), (1, 1))
    r1 = ((0, 1), (-1, 0))
    p2 = ((1, 0), (-1, 1))
    q2 = ((0, -1), (1, 0))
    r2 = ((1, 2), (0, 1))
    sandwich1 = SandwichWitness(FORMAT_222, Z, p1, q1, r1)
    sandwich2 = SandwichWitness(FORMAT_222, Z, p2, q2, r2)
    require_equal(SandwichWitness.identity(FORMAT_222, Z).apply(strassen_z), strassen_z,
                  "sandwich identity")
    require_equal(sandwich1.inverse().apply(sandwich1.apply(strassen_z)), strassen_z,
                  "sandwich inverse")
    require_equal(sandwich1.then(sandwich2).apply(strassen_z),
                  sandwich2.apply(sandwich1.apply(strassen_z)),
                  "sandwich composition")
    transformed = sandwich1.apply(strassen_z)
    require_equal(transformed.expand(), sandwich1.apply_tensor(strassen_z.expand()),
                  "sandwich commutes with expansion")
    require_equal(sandwich1.apply_tensor(target_z.tensor), target_z.tensor,
                  "sandwich fixes matrix-multiplication target")
    require(check_brent(transformed, target_z).valid,
            "valid decomposition failed after integral sandwich")
    require_rejected(lambda: SandwichWitness(
        FORMAT_222, Z, ((2, 0), (0, 1)), q1, r1),
        label="non-unimodular integer sandwich", error=EquivalenceError)
    rational_nonunimodular = SandwichWitness(
        FORMAT_222, Q,
        ((2, 0), (0, 1)),
        tuple(tuple(Fraction(value) for value in row) for row in q1),
        tuple(tuple(Fraction(value) for value in row) for row in r1),
    )
    require(check_brent(rational_nonunimodular.apply(strassen_q),
                        matrix_multiplication_target(FORMAT_222, Q)).valid,
            "explicit Q base change rejected a rational sandwich")
    finite_sandwich1 = SandwichWitness(FORMAT_222, gf5, p1, q1, r1)
    finite_sandwich2 = SandwichWitness(FORMAT_222, gf5, p2, q2, r2)
    require_equal(finite_sandwich1.then(finite_sandwich2).apply(strassen_gf5),
                  finite_sandwich2.apply(finite_sandwich1.apply(strassen_gf5)),
                  "finite-field sandwich composition")
    require_equal(finite_sandwich1.inverse().apply(
        finite_sandwich1.apply(strassen_gf5)), strassen_gf5,
        "finite-field sandwich inverse")
    require(check_brent(finite_sandwich1.apply(strassen_gf5),
                        matrix_multiplication_target(FORMAT_222, gf5)).valid,
            "finite-field sandwich broke a valid decomposition")

    rectangular_format = MatrixFormat(2, 3, 2)
    rectangular = naive_decomposition(rectangular_format, Z)
    rectangular_witness = SandwichWitness(
        rectangular_format, Z,
        ((1, 1), (0, 1)),
        ((1, 1, 0), (0, 1, 1), (0, 0, 1)),
        ((0, 1), (-1, 0)),
    )
    require(check_brent(rectangular_witness.apply(rectangular),
                        matrix_multiplication_target(rectangular_format, Z)).valid,
            "legal rectangular sandwich broke matrix multiplication")

    A = [[2, 3], [5, 7]]
    B = [[11, 13], [17, 19]]
    C = matrix_multiply(A, B, Z)
    A_image, B_image, C_image = sandwich1.operand_action(A, B, C)
    require_matrix_equal(matrix_multiply(A_image, B_image, Z), C_image,
                         "sandwich operand/product action")
    term = strassen_z.terms[0]
    term_image = sandwich1.apply_term(term)
    require_equal(evaluate_form(A_image, term_image.factors[0], Z),
                  evaluate_form(A, term.factors[0], Z),
                  "first-factor pullback")
    require_equal(evaluate_form(B_image, term_image.factors[1], Z),
                  evaluate_form(B, term.factors[1], Z),
                  "second-factor pullback")
    W = vector_to_matrix(FORMAT_222, 2, term.factors[2])
    _, _, W_image = sandwich1.operand_action(A, B, W)
    require_equal(term_image.factors[2], matrix_to_vector(W_image),
                  "output-factor pushforward")

    bad = mutate_factor_coefficient(strassen_z, 0, 0, 2, 1)
    residual = brent_residual(bad, target_z)
    transformed_residual = brent_residual(sandwich1.apply(bad), target_z)
    require_equal(transformed_residual, sandwich1.apply_tensor(residual),
                  "invalid residual equivariance")
    require(transformed_residual != residual,
            "nontrivial residual was incorrectly required to stay coordinatewise fixed")

    cyclic = FactorSymmetryWitness.cyclic(FORMAT_222)
    reflection = FactorSymmetryWitness.transpose_symmetry(FORMAT_222)
    symmetries = tuple(FactorSymmetryWitness(FORMAT_222, rotation, reflected)
                       for rotation in range(3) for reflected in (False, True))
    generic_tensor = Tensor(
        FORMAT_222.tensor_space(Z),
        {coordinate: index + 1
         for index, coordinate in enumerate(FORMAT_222.tensor_space(Z).coordinates())},
    )
    require_equal(cyclic.then(cyclic).then(cyclic).apply(strassen_z), strassen_z,
                  "cyclic order three")
    require_equal(reflection.then(reflection).apply(strassen_z), strassen_z,
                  "transpose symmetry order two")
    for symmetry in symmetries:
        require_equal(symmetry.inverse().apply(symmetry.apply(strassen_z)), strassen_z,
                      "factor-symmetry inverse")
        require_equal(symmetry.apply(strassen_z).expand(),
                      symmetry.apply_tensor(strassen_z.expand()),
                      "factor symmetry commutes with expansion")
        require_equal(symmetry.apply_tensor(target_z.tensor), target_z.tensor,
                      "factor symmetry fixes target")
        require_equal(symmetry.inverse().apply_tensor(
            symmetry.apply_tensor(generic_tensor)), generic_tensor,
            "generic-tensor factor-symmetry inverse")
        for other in symmetries:
            require_equal(symmetry.then(other).apply(strassen_z),
                          other.apply(symmetry.apply(strassen_z)),
                          "factor-symmetry composition")
            require_equal(symmetry.then(other).apply_tensor(generic_tensor),
                          other.apply_tensor(symmetry.apply_tensor(generic_tensor)),
                          "generic-tensor factor-symmetry composition")
    cyclic_gf5 = FactorSymmetryWitness.cyclic(FORMAT_222)
    require_equal(cyclic_gf5.inverse().apply(cyclic_gf5.apply(strassen_gf5)),
                  strassen_gf5, "finite-field factor-symmetry inverse")
    require_rejected(lambda: FactorSymmetryWitness.cyclic(MatrixFormat(2, 2, 3)),
                     label="rectangular cyclic symmetry", error=EquivalenceError)
    impostor_space = TensorSpace(
        Z,
        (FactorSpace("X", ("x0", "x1", "x2", "x3")),
         FactorSpace("Y", ("y0", "y1", "y2", "y3")),
         FactorSpace("Zout", ("z0", "z1", "z2", "z3"))),
        "same_dimensions_wrong_type",
    )
    impostor = Tensor(impostor_space, {(0, 0, 0): 1})
    require_rejected(lambda: cyclic.apply_tensor(impostor),
                     label="symmetry on same-size wrong typed space", error=EquivalenceError)

    composite = CompositeWitness((gauge1, reverse, sandwich1, cyclic))
    require_equal(composite.inverse().apply(composite.apply(strassen_z)), strassen_z,
                  "composite witness inverse")
    require_equal(CompositeWitness.identity().apply(strassen_z), strassen_z,
                  "composite identity")
    left_composite = CompositeWitness((gauge1, reverse))
    right_composite = CompositeWitness((sandwich1, cyclic))
    require_equal(left_composite.then(right_composite).apply(strassen_z),
                  right_composite.apply(left_composite.apply(strassen_z)),
                  "composite witness composition")

    support_witness = SandwichWitness(
        FORMAT_222, Z,
        ((1, 0), (0, 1)),
        ((1, 0), (1, 1)),
        ((1, 0), (0, 1)),
    )
    naive_z = naive_decomposition(FORMAT_222, Z)
    support_image = support_witness.apply(naive_z)
    before_support = sum(not Z.is_zero(value) for value in naive_z.terms[0].factors[0])
    after_support = sum(not Z.is_zero(value) for value in support_image.terms[0].factors[0])
    require_equal((before_support, after_support), (1, 2),
                  "same-orbit support 1-to-2 witness")
    require(check_brent(support_image, target_z).valid,
            "support 1-to-2 witness left the algorithm orbit")

    sparse_gram = support_gram(strassen_z)
    require_equal(determinant(sparse_gram, Z), 18900,
                  "sparse support-Gram determinant")
    dense_witness = SandwichWitness(
        FORMAT_222, Q,
        ((-3, -1), (3, 2)),
        ((-2, -1), (-1, 2)),
        ((-2, 1), (1, 1)),
    )
    dense = dense_witness.apply(strassen_q)
    require(all(not Q.is_zero(value)
                for dense_term in dense.terms
                for factor in dense_term.factors for value in factor),
            "rational witness did not densify all 21 factor forms")
    require(check_brent(dense, matrix_multiplication_target(FORMAT_222, Q)).valid,
            "dense same-orbit image failed Brent equations")
    dense_gram = support_gram(dense)
    require_equal(dense_gram, [[64] * 7 for _ in range(7)],
                  "dense support Gram 64 J_7")
    require_equal(determinant(dense_gram, Z), 0,
                  "same-orbit dense support-Gram determinant")


STRASSEN_PUBLICATION = """\
(a11+a22)*(b11+b22)*(c11+c22)
(a21+a22)*(b11)*(c21-c22)
(a11)*(b12-b22)*(c12+c22)
(a22)*(b21-b11)*(c11+c21)
(a11+a12)*(b22)*(-c11+c12)
(a21-a11)*(b11+b12)*(c22)
(a12-a22)*(b21+b22)*(c11)
"""


def check_scheme_io() -> None:
    candidate_document = import_published_expression(
        STRASSEN_PUBLICATION,
        FORMAT_222,
        source_label="unchecked Strassen candidate fixture",
    )
    require_equal(candidate_document.context.rank_kind, RANK_KIND_PRESENTATION,
                  "candidate presentation-rank semantics")
    require_equal(candidate_document.context.relation_kind, RELATION_CANDIDATE,
                  "candidate unchecked-relation semantics")
    require_equal(candidate_document.context.term_locus, TERM_LOCUS_SLOTS,
                  "candidate broader term-locus semantics")
    document = import_published_expression(
        STRASSEN_PUBLICATION,
        FORMAT_222,
        source_label="phase1 Strassen publication fixture",
        lift=LiftMetadata("integral source", Q, source_sha256(b"inclusion Z to Q")),
        verify_target=True,
    )
    require_equal(document.decomposition, strassen_decomposition(Z),
                  "published-expression import")
    require(check_brent(document.decomposition,
                        matrix_multiplication_target(FORMAT_222, Z)).valid,
            "imported publication failed Brent equations")
    require_equal(document.source.sha256, source_sha256(STRASSEN_PUBLICATION),
                  "published source hash")
    require_equal(document.context.base_ring, "Z", "published field metadata")
    require_equal(document.context.rank_kind, RANK_KIND_PRESENTATION,
                  "verified presentation-rank metadata")
    require_equal(document.context.term_locus, TERM_LOCUS_NONZERO,
                  "published locus metadata")
    require_equal(document.context.relation_kind, RELATION_VERIFIED,
                  "verified canonical-relation metadata")
    require_equal(document.lift.status, "integral source", "published lift metadata")
    verify_source_hash(document.source, STRASSEN_PUBLICATION)
    require_rejected(lambda: verify_source_hash(document.source,
                                                  STRASSEN_PUBLICATION + "\n"),
                     label="source hash mismatch", error=SchemeIOError)

    encoded = dumps_scheme(document)
    require_equal(loads_scheme(encoded), document, "Z JSON round trip")
    require_equal(encoded, dumps_scheme(loads_scheme(encoded)),
                  "deterministic canonical JSON")
    with tempfile.TemporaryDirectory(prefix="phase1-scheme-") as directory:
        path = Path(directory) / "strassen.json"
        save_scheme(path, document)
        require_equal(load_scheme(path), document, "file JSON round trip")

    dense_witness = SandwichWitness(
        FORMAT_222, Q,
        ((-3, -1), (3, 2)),
        ((-2, -1), (-1, 2)),
        ((-2, 1), (1, 1)),
    )
    dense_q = dense_witness.apply(strassen_decomposition(Q))
    rational_document = SchemeDocument(
        dense_q,
        FORMAT_222,
        default_analysis_context(FORMAT_222, Q),
        SourceMetadata("derived rational dense witness", source_sha256(b"dense witness")),
        LiftMetadata("not a lift", None, None),
    )
    require_equal(loads_scheme(dumps_scheme(rational_document)), rational_document,
                  "nonintegral Q JSON round trip")
    gf2 = BaseRing.prime_field(2)
    gf2_document = import_published_expression(
        STRASSEN_PUBLICATION, FORMAT_222, ring=gf2,
        source_label="integral expression reduced mod 2",
        lift=LiftMetadata("verified integral antecedent", Q,
                          source_sha256(STRASSEN_PUBLICATION)),
    )
    require_equal(loads_scheme(dumps_scheme(gf2_document)), gf2_document,
                  "GF(2) JSON round trip")

    require_equal(MAX_SCALAR_BITS, (10 ** MAX_INTEGER_DIGITS).bit_length() - 1,
                  "exact-scalar bound derivation")
    boundary_scalar = 1 << (MAX_SCALAR_BITS - 1)
    oversized_scalar = 1 << MAX_SCALAR_BITS

    def zero_scalar_carrier(value: int) -> RankOneTerm:
        space = FORMAT_222.tensor_space(Z)
        return RankOneTerm(
            space,
            ((value, 0, 0, 0), (0, 0, 0, 0), (1, 0, 0, 0)),
        )

    naive_z_for_helper = naive_decomposition(FORMAT_222, Z)
    boundary_helper_decomposition = Decomposition(
        naive_z_for_helper.space,
        naive_z_for_helper.terms + (zero_scalar_carrier(boundary_scalar),),
    )
    boundary_helper_context = verified_analysis_context(
        boundary_helper_decomposition, FORMAT_222
    )
    require_equal(boundary_helper_context.relation_kind, RELATION_VERIFIED,
                  "allowed-boundary direct verified-context helper")
    require_equal(boundary_helper_context.term_locus, TERM_LOCUS_SLOTS,
                  "allowed-boundary zero-slot helper locus")
    oversized_helper_decomposition = Decomposition(
        naive_z_for_helper.space,
        naive_z_for_helper.terms + (zero_scalar_carrier(oversized_scalar),),
    )
    require_rejected(lambda: verified_analysis_context(
        oversized_helper_decomposition, FORMAT_222),
        label="oversized zero-contribution direct verified-context helper",
        error=SchemeIOError)

    def singleton_document(ring: BaseRing, scalar: object, label: str) -> SchemeDocument:
        space = FORMAT_222.tensor_space(ring)
        term = RankOneTerm(
            space,
            ((scalar, 0, 0, 0), (1, 0, 0, 0), (1, 0, 0, 0)),  # type: ignore[arg-type]
        )
        return SchemeDocument(
            Decomposition(space, (term,)),
            FORMAT_222,
            default_analysis_context(FORMAT_222, ring),
            SourceMetadata(label, source_sha256(label)),
            LiftMetadata("not applicable"),
        )

    boundary_z_document = singleton_document(Z, boundary_scalar, "boundary Z scalar")
    require_equal(loads_scheme(dumps_scheme(boundary_z_document)), boundary_z_document,
                  "boundary Z scalar JSON round trip")
    boundary_q_value = Fraction(boundary_scalar, boundary_scalar - 1)
    boundary_q_document = singleton_document(Q, boundary_q_value, "boundary Q scalar")
    require_equal(loads_scheme(dumps_scheme(boundary_q_document)), boundary_q_document,
                  "boundary Q numerator/denominator JSON round trip")
    boundary_publication = parse_published_expression(
        f"({boundary_scalar}a11)*(b11)*(c11)", FORMAT_222
    )
    require_equal(boundary_publication.terms[0].factors[0][0], boundary_scalar,
                  "boundary publication coefficient")
    require_rejected(lambda: parse_published_expression(
        f"({oversized_scalar}a11)*(b11)*(c11)", FORMAT_222),
        label="oversized publication coefficient", error=SchemeIOError)
    require_rejected(lambda: parse_published_expression(
        f"({boundary_scalar}a11+{boundary_scalar}a11)*(b11)*(c11)",
        FORMAT_222),
        label="oversized aggregated publication coefficient", error=SchemeIOError)

    require_rejected(lambda: singleton_document(
        Z, oversized_scalar, "oversized direct Z document"),
        label="oversized direct SchemeDocument coefficient", error=SchemeIOError)
    require_rejected(lambda: singleton_document(
        Q, Fraction(oversized_scalar, 1), "oversized direct Q numerator"),
        label="oversized direct rational payload numerator", error=SchemeIOError)
    require_rejected(lambda: singleton_document(
        Q, Fraction(1, oversized_scalar), "oversized direct Q denominator"),
        label="oversized direct rational payload denominator", error=SchemeIOError)

    oversized_z_data = scheme_to_data(boundary_z_document)
    oversized_z_data["terms"][0]["factors"][0][0] = oversized_scalar  # type: ignore[index]
    require_rejected(lambda: scheme_from_data(oversized_z_data),
                     label="oversized Z data scalar", error=SchemeIOError)
    require_rejected(lambda: loads_scheme(json.dumps(oversized_z_data)),
                     label="oversized serialized Z scalar", error=SchemeIOError)
    oversized_gf_data = scheme_to_data(gf2_document)
    oversized_gf_data["terms"][0]["factors"][0][0] = oversized_scalar  # type: ignore[index]
    require_rejected(lambda: scheme_from_data(oversized_gf_data),
                     label="oversized GF JSON representative", error=SchemeIOError)

    oversized_q_numerator = scheme_to_data(boundary_q_document)
    q_numerator = oversized_q_numerator["terms"][0]["factors"][0][0]  # type: ignore[index]
    q_numerator["numerator"] = oversized_scalar  # type: ignore[index]
    q_numerator["denominator"] = 1  # type: ignore[index]
    require_rejected(lambda: scheme_from_data(oversized_q_numerator),
                     label="oversized Q JSON numerator", error=SchemeIOError)
    require_rejected(lambda: loads_scheme(json.dumps(oversized_q_numerator)),
                     label="oversized serialized Q numerator", error=SchemeIOError)
    oversized_q_denominator = scheme_to_data(boundary_q_document)
    q_denominator = oversized_q_denominator["terms"][0]["factors"][0][0]  # type: ignore[index]
    q_denominator["numerator"] = 1  # type: ignore[index]
    q_denominator["denominator"] = oversized_scalar  # type: ignore[index]
    require_rejected(lambda: scheme_from_data(oversized_q_denominator),
                     label="oversized Q JSON denominator", error=SchemeIOError)
    require_rejected(lambda: loads_scheme(json.dumps(oversized_q_denominator)),
                     label="oversized serialized Q denominator", error=SchemeIOError)
    overlong_json_integer = "9" * (MAX_INTEGER_DIGITS + 1)
    require_rejected(lambda: loads_scheme(
        '{"schema_version":' + overlong_json_integer + '}'),
        label="overlong JSON integer parse normalization", error=SchemeIOError)

    invalid_source = "(a11)*(b11)*(c11)\n"
    invalid_candidate = import_published_expression(
        invalid_source, FORMAT_222, source_label="invalid one-term Z candidate"
    )
    require(not check_brent(invalid_candidate.decomposition,
                            matrix_multiplication_target(FORMAT_222, Z)).valid,
            "invalid one-term Z probe unexpectedly passed Brent equations")
    require_equal(invalid_candidate.context.relation_kind, RELATION_CANDIDATE,
                  "invalid Z candidate relation semantics")
    require_equal(invalid_candidate.context.term_locus, TERM_LOCUS_SLOTS,
                  "invalid Z candidate broad slot locus")
    require_equal(invalid_candidate.context.rank_kind, RANK_KIND_PRESENTATION,
                  "invalid Z candidate presentation rank kind")
    require_rejected(lambda: import_published_expression(
        invalid_source, FORMAT_222, source_label="invalid verified Z probe",
        verify_target=True),
        label="invalid candidate promoted to exact equality", error=SchemeIOError)
    require_rejected(lambda: verified_analysis_context(
        invalid_candidate.decomposition, FORMAT_222),
        label="direct invalid-candidate exact context", error=SchemeIOError)

    zero_mod2_source = "(2a11)*(b11)*(c11)\n"
    zero_allowed_candidate = import_published_expression(
        zero_mod2_source,
        FORMAT_222,
        ring=gf2,
        source_label="explicit zero-allowed GF(2) candidate",
    )
    require(not zero_allowed_candidate.decomposition.is_nonzero_presentation,
            "GF(2) zero-factor probe remained on the nonzero-term locus")
    require_equal(zero_allowed_candidate.context.term_locus, TERM_LOCUS_SLOTS,
                  "zero-factor candidate did not declare the zero-allowed locus")
    require_equal(zero_allowed_candidate.context.relation_kind, RELATION_CANDIDATE,
                  "zero-factor candidate falsely claimed target equality")
    require_equal(loads_scheme(dumps_scheme(zero_allowed_candidate)),
                  zero_allowed_candidate, "zero-allowed candidate JSON fixture")
    require_rejected(lambda: import_published_expression(
        zero_mod2_source, FORMAT_222, ring=gf2,
        source_label="false verified GF(2) zero probe", verify_target=True),
        label="zero-factor GF(2) candidate promoted to equality", error=SchemeIOError)

    false_nonzero_data = default_analysis_context(FORMAT_222, gf2).to_json()
    false_nonzero_data["term_locus"] = TERM_LOCUS_NONZERO
    false_nonzero_context = AnalysisContext.from_json(false_nonzero_data)
    require_rejected(lambda: SchemeDocument(
        zero_allowed_candidate.decomposition,
        FORMAT_222,
        false_nonzero_context,
        zero_allowed_candidate.source,
        zero_allowed_candidate.lift,
    ), label="false nonzero-term context", error=SchemeIOError)
    false_equality_data = invalid_candidate.context.to_json()
    false_equality_data["relation_kind"] = RELATION_VERIFIED
    false_equality_context = AnalysisContext.from_json(false_equality_data)
    require_rejected(lambda: SchemeDocument(
        invalid_candidate.decomposition,
        FORMAT_222,
        false_equality_context,
        invalid_candidate.source,
        invalid_candidate.lift,
    ), label="false exact-equality context", error=SchemeIOError)
    false_rank_data = candidate_document.context.to_json()
    false_rank_data["rank_kind"] = "tensor rank"
    false_rank_context = AnalysisContext.from_json(false_rank_data)
    require_rejected(lambda: SchemeDocument(
        candidate_document.decomposition,
        FORMAT_222,
        false_rank_context,
        candidate_document.source,
        candidate_document.lift,
    ), label="tensor-rank claim from presentation slots", error=SchemeIOError)
    require_rejected(lambda: SchemeDocument(
        candidate_document.decomposition,
        FORMAT_222,
        candidate_document.context,
        object(),  # type: ignore[arg-type]
        candidate_document.lift,
    ), label="arbitrary source metadata object", error=SchemeIOError)
    require_rejected(lambda: SchemeDocument(
        candidate_document.decomposition,
        FORMAT_222,
        candidate_document.context,
        candidate_document.source,
        "not lift metadata",  # type: ignore[arg-type]
    ), label="string lift metadata", error=SchemeIOError)

    require_equal(MAX_CANONICAL_TARGET_COEFFICIENTS, 25_000,
                  "documented canonical-target verification bound")
    hostile_verification_code = """
from scheme_io import (
    LiftMetadata, RELATION_VERIFIED, SchemeDocument, SchemeIOError,
    SourceMetadata, default_analysis_context,
)
from tensor_scheme import AnalysisContext, Decomposition, MatrixFormat
from exact_linalg import Z

matrix_format = MatrixFormat(100, 100, 100)
decomposition = Decomposition(matrix_format.tensor_space(Z), ())
context_data = default_analysis_context(matrix_format, Z).to_json()
context_data["relation_kind"] = RELATION_VERIFIED
context = AnalysisContext.from_json(context_data)
try:
    SchemeDocument(
        decomposition,
        matrix_format,
        context,
        SourceMetadata("hostile empty verified fixture", "0" * 64),
        LiftMetadata("not applicable"),
    )
except SchemeIOError as exc:
    if "canonical target exceeds" not in str(exc):
        raise
    print("bounded canonical-target rejection")
else:
    raise SystemExit("hostile verified document was accepted")
"""
    hostile_command = [sys.executable]
    if sys.flags.optimize:
        hostile_command.append("-O")
    hostile_command.extend(("-c", hostile_verification_code))
    try:
        hostile_result = subprocess.run(
            hostile_command,
            cwd=ROOT,
            check=False,
            capture_output=True,
            text=True,
            timeout=5,
        )
    except subprocess.TimeoutExpired as exc:
        raise VerificationError(
            "hostile verified document exceeded the five-second rejection bound"
        ) from exc
    require_equal(hostile_result.returncode, 0,
                  "hostile verified-document subprocess return code")
    require_equal(hostile_result.stdout, "bounded canonical-target rejection\n",
                  "hostile verified-document subprocess result")
    require_equal(hostile_result.stderr, "",
                  "hostile verified-document subprocess stderr")

    boundary_expansion_code = """
import resource

memory_limit = 256 * 1024 * 1024
resource.setrlimit(resource.RLIMIT_AS, (memory_limit, memory_limit))
resource.setrlimit(resource.RLIMIT_CPU, (5, 5))

from exact_linalg import Z
from scheme_io import (
    LiftMetadata, RELATION_VERIFIED, SchemeDocument, SchemeIOError,
    SourceMetadata, default_analysis_context,
)
from tensor_scheme import AnalysisContext, Decomposition, MatrixFormat, RankOneTerm

matrix_format = MatrixFormat(5, 5, 10)
space = matrix_format.tensor_space(Z)
dense_term = RankOneTerm(
    space,
    ((1,) * 10 + (0,) * 15, (1,) * 50, (1,) * 50),
)
zero_term = RankOneTerm(
    space,
    ((0,) * 25, (1,) * 50, (1,) * 50),
)
decomposition = Decomposition(space, (dense_term,) + (zero_term,) * 100)
expanded = decomposition.expand()
if len(expanded.entries) != 25_000:
    raise SystemExit("boundary expansion has the wrong support size")
if expanded.coefficient((9, 49, 49)) != 1:
    raise SystemExit("boundary expansion lost a supported coefficient")
if expanded.coefficient((10, 49, 49)) != 0:
    raise SystemExit("boundary expansion created an unsupported coefficient")
context_data = default_analysis_context(matrix_format, Z).to_json()
context_data["relation_kind"] = RELATION_VERIFIED
context = AnalysisContext.from_json(context_data)
try:
    SchemeDocument(
        decomposition,
        matrix_format,
        context,
        SourceMetadata("25000-product boundary fixture", "0" * 64),
        LiftMetadata("not applicable"),
    )
except SchemeIOError as exc:
    if "does not equal the canonical" not in str(exc):
        raise
else:
    raise SystemExit("noncanonical boundary fixture was accepted")
print("sparse 25000-product boundary expansion")
"""
    boundary_command = [sys.executable]
    if sys.flags.optimize:
        boundary_command.append("-O")
    boundary_command.extend(("-c", boundary_expansion_code))
    try:
        boundary_result = subprocess.run(
            boundary_command,
            cwd=ROOT,
            check=False,
            capture_output=True,
            text=True,
            timeout=10,
        )
    except subprocess.TimeoutExpired as exc:
        raise VerificationError(
            "25000-product boundary expansion exceeded the ten-second timeout"
        ) from exc
    require_equal(boundary_result.returncode, 0,
                  "25000-product boundary subprocess return code")
    require_equal(boundary_result.stdout,
                  "sparse 25000-product boundary expansion\n",
                  "25000-product boundary subprocess result")
    require_equal(boundary_result.stderr, "",
                  "25000-product boundary subprocess stderr")

    extra = scheme_to_data(document)
    extra["unexpected"] = True
    require_rejected(lambda: scheme_from_data(extra),
                     label="extra top-level JSON field", error=SchemeIOError)
    missing = scheme_to_data(document)
    del missing["lift"]
    require_rejected(lambda: scheme_from_data(missing),
                     label="missing lift metadata", error=SchemeIOError)
    nested_extra = scheme_to_data(document)
    nested_extra["source"]["url"] = "https://invalid.example"  # type: ignore[index]
    require_rejected(lambda: scheme_from_data(nested_extra),
                     label="extra provenance field", error=SchemeIOError)
    wrong_context = scheme_to_data(document)
    wrong_context["context"]["base_ring"] = "Q"  # type: ignore[index]
    require_rejected(lambda: scheme_from_data(wrong_context),
                     label="field metadata mismatch", error=SchemeIOError)
    for invalid_version in (True, 1.0):
        bad_version = deepcopy(scheme_to_data(document))
        bad_version["schema_version"] = invalid_version
        require_rejected(lambda bad_version=bad_version: scheme_from_data(bad_version),
                         label=f"non-integer schema version {invalid_version!r}",
                         error=SchemeIOError)
    noncanonical_gf = scheme_to_data(gf2_document)
    noncanonical_gf["terms"][0]["factors"][0][0] = 2  # type: ignore[index]
    require_rejected(lambda: scheme_from_data(noncanonical_gf),
                     label="noncanonical finite-field residue", error=SchemeIOError)
    noncanonical_q = scheme_to_data(rational_document)
    scalar = noncanonical_q["terms"][0]["factors"][0][0]  # type: ignore[index]
    scalar["numerator"] *= 2  # type: ignore[index]
    scalar["denominator"] *= 2  # type: ignore[index]
    require_rejected(lambda: scheme_from_data(noncanonical_q),
                     label="unreduced rational JSON", error=SchemeIOError)
    require_rejected(lambda: loads_scheme('{"x":1,"x":2}'),
                     label="duplicate JSON key", error=SchemeIOError)
    require_rejected(lambda: loads_scheme('{"x":NaN}'),
                     label="non-finite JSON number", error=SchemeIOError)
    require_rejected(lambda: loads_scheme(b" " * (MAX_JSON_BYTES + 1)),
                     label="oversized JSON input", error=SchemeIOError)

    invalid_publications = (
        ("(b11)*(b11)*(c11)", "wrong variable family"),
        ("(1/2a11)*(b11)*(c11)", "fractional publication coefficient"),
        ("a11*(b11)*(c11)", "missing publication parentheses"),
        ("(__import__('os'))*(b11)*(c11)", "executable publication syntax"),
        ("(a11-a11)*(b11)*(c11)", "zero publication factor"),
        ("(*a11)*(b11)*(c11)", "coefficient-free multiplication sign"),
        ("", "empty publication"),
    )
    for source, label in invalid_publications:
        require_rejected(lambda source=source: parse_published_expression(
            source, FORMAT_222), label=label, error=SchemeIOError)
    require_rejected(lambda: parse_published_expression(
        b"x" * (MAX_SOURCE_BYTES + 1), FORMAT_222),
        label="oversized publication input", error=SchemeIOError)
    require_equal(MAX_FACTOR_DIMENSION, 10_000,
                  "documented per-factor interchange bound")
    hostile_format = MatrixFormat(50_000, 50_000, 1)
    require_rejected(lambda: parse_published_expression(
        "(a11)*(b11)*(c11)", hostile_format),
        label="50000x50000x1 publication pre-allocation bound",
        error=SchemeIOError)
    hostile_json = scheme_to_data(document)
    hostile_json["matrix_format"] = {"m": 50_000, "n": 50_000, "p": 1}
    require_rejected(lambda: scheme_from_data(hostile_json),
                     label="50000x50000x1 JSON pre-allocation bound",
                     error=SchemeIOError)
    hostile_modulus_json = scheme_to_data(document)
    hostile_modulus_json["ring"] = {"kind": "GF", "modulus": 1 << 200_000}
    require_rejected(lambda: scheme_from_data(hostile_modulus_json),
                     label="huge-modulus JSON finite-field probe",
                     error=SchemeIOError)
    combined = parse_published_expression(
        "(a11+a11-2*a12+a12)*(b11)*(c11)", FORMAT_222
    )
    require_equal(combined.terms[0].factors[0], (2, -1, 0, 0),
                  "integer linear-form aggregation")
    multidigit_format = MatrixFormat(11, 11, 11)
    multidigit = parse_published_expression(
        "(a1_11+a11_1)*(b1_11)*(c11_1)", multidigit_format
    )
    require_equal(multidigit.terms[0].factors[0][
        multidigit_format.flat_index(0, 0, 10)], 1,
        "multidigit publication column coordinate")
    require_equal(multidigit.terms[0].factors[0][
        multidigit_format.flat_index(0, 10, 0)], 1,
        "multidigit publication row coordinate")


def check_operational_contract() -> None:
    modules = (
        "exact_linalg.py", "tensor_scheme.py", "brent.py", "equivalence.py",
        "scheme_io.py", "phase1_checks.py",
    )
    for name in modules:
        tree = ast.parse((ROOT / name).read_text(encoding="utf-8"), filename=name)
        require(not any(isinstance(node, ast.Assert) for node in ast.walk(tree)),
                f"{name} contains an assert-based claim gate")
    command = [sys.executable]
    if sys.flags.optimize:
        command.append("-O")
    command.extend(("-c", "import exact_linalg, tensor_scheme, brent, equivalence, scheme_io"))
    completed = subprocess.run(
        command,
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    require_equal(completed.returncode, 0, "silent import return code")
    require_equal(completed.stdout, "", "silent import stdout")
    require_equal(completed.stderr, "", "silent import stderr")


def run() -> None:
    check_exact_linalg()
    print("phase1 exact arithmetic and integral lattice gates [ok]")
    check_tensor_and_brent()
    print("phase1 typed tensors and 64/729 Brent gates [ok]")
    check_equivalence_actions()
    print("phase1 composable action and non-descent gates [ok]")
    check_scheme_io()
    print("phase1 strict interchange and provenance gates [ok]")
    check_operational_contract()
    print("phase1 optimization-safe silent-import gates [ok]")
    print("PHASE 1 CHECKS PASS")


if __name__ == "__main__":
    try:
        run()
    except VerificationError as exc:
        raise SystemExit(f"PHASE 1 CHECKS FAIL: {exc}") from exc
