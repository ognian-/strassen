#!/usr/bin/env python3
"""Optimization-safe acceptance gates for the Phase-2 intrinsic layer."""

from __future__ import annotations

import ast
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys

from brent import (
    check_brent,
    matrix_multiplication_target,
    naive_decomposition,
    strassen_decomposition,
)
from chart_statistics import (
    MAX_CHART_GROUND_SIZE,
    MAX_CHART_PAIR_WORK,
    ChartStatisticsError,
    chart_resource_preflight,
    chart_statistics,
)
from equivalence import (
    FactorSymmetryWitness,
    GaugeWitness,
    PermutationWitness,
    SandwichWitness,
)
from exact_linalg import BaseRing, Q, Z, matrix_vector_multiply
from intrinsic import (
    GF2_TIGHT_COVER_LEADER_SUPPORTS,
    MAX_AUTOMORPHISM_GROUND_SIZE,
    MAX_QUIVER_PER_TERM_WORK,
    MAX_QUIVER_TOTAL_WORK,
    MAX_QUIVER_VERTEX_DIMENSION,
    RESEARCH_BOUNDARIES,
    STRASSEN_MATCHINGS,
    SUPPORTED_ORIENTED_FIELD,
    ColoredMatroidTriple,
    IntrinsicError,
    MatroidEquivalenceWitness,
    OrientedCircuitTriple,
    OrientedEquivalenceWitness,
    OrientedFactorData,
    SignedCircuit,
    StabilizerEquations,
    characteristic_polynomial,
    colored_matroid_equivalence_witness,
    equal_matroid_different_realization_fixture,
    factor_matroid_triple,
    factor_subset_rank,
    generalized_theta_matroid,
    gf2_tight_cover_leaders,
    labeled_strassen_k33,
    legal_factor_orders,
    oriented_circuit_triple,
    oriented_equivalence_witness,
    oriented_quotient_contract,
    quiver_data,
    quiver_equivalence_signature,
    quiver_resource_preflight,
    small_ground_automorphisms,
    verified_rational_tight_cover_lift,
)
from intrinsic_report import (
    CHART_SECTION,
    INTRINSIC_SECTION_PREFIX,
    INTRINSIC_SECTION_SUFFIX,
    IntrinsicReport,
    IntrinsicReportError,
    build_intrinsic_report,
)
from scheme_io import (
    LiftMetadata,
    SchemeDocument,
    SourceMetadata,
    source_sha256,
    verified_analysis_context,
)
from tensor_scheme import Decomposition, MatrixFormat, RankOneTerm
from verification import VerificationError, require, require_rejected


ROOT = Path(__file__).resolve().parent
FORMAT_222 = MatrixFormat(2, 2, 2)
IDENTITY_ORDER_7 = tuple(range(7))


def require_equal(actual: object, expected: object, label: str) -> None:
    require(actual == expected, f"{label}: got {actual!r}, expected {expected!r}")


def _mask(elements: tuple[int, ...] | list[int]) -> int:
    output = 0
    for element in elements:
        output |= 1 << element
    return output


def _expected_strassen_circuits(
    matching: tuple[tuple[int, int], ...]
) -> set[int]:
    triples = {_mask([0, *pair]) for pair in matching}
    paths = tuple(set(pair) for pair in matching)
    fours = {_mask(sorted(left | right))
             for index, left in enumerate(paths) for right in paths[index + 1:]}
    return triples | fours


def check_factor_matroids_and_labeled_fixture() -> None:
    decomposition = strassen_decomposition(Z)
    triple = factor_matroid_triple(decomposition)
    require_equal(triple.ground_labels, tuple(f"M{i}" for i in range(1, 8)),
                  "shared ground labels")
    require_equal(len(triple.to_data()["factors"]), 3, "colored factor count")  # type: ignore[arg-type]
    require(triple.to_data()["simultaneous_ground_order"] is True,
            "colored serialization lost simultaneous order")
    require(triple.to_data()["independent_factor_normalization"] is False,
            "colored serialization admitted independent normalization")
    require(triple.to_data()["quotient"]["independent_factor_relabeling"] is False,  # type: ignore[index]
            "colored serialization admitted independent factor relabeling")
    require_equal(triple.dumps(indent=None), triple.dumps(indent=None),
                  "deterministic colored serialization")
    require_equal(
        ColoredMatroidTriple.loads(triple.dumps(indent=None)),
        triple,
        "strict colored triple serialization round trip",
    )
    mutated_serialization = triple.to_data()
    mutated_serialization["factors"][0]["rank_function_by_subset_mask"][1] = 2  # type: ignore[index]
    require_rejected(
        lambda: ColoredMatroidTriple.from_data(mutated_serialization),
        label="invalid serialized matroid rank table",
        error=IntrinsicError,
    )
    require_rejected(
        lambda: ColoredMatroidTriple.loads('{"x":1,"x":2}'),
        label="duplicate colored-triple JSON key",
        error=IntrinsicError,
    )

    for factor_index, matching in enumerate(STRASSEN_MATCHINGS):
        factor = triple.factors[factor_index]
        require_equal(factor.total_rank, 4, f"factor {factor_index} total rank")
        require_equal(set(factor.circuits), _expected_strassen_circuits(matching),
                      f"factor {factor_index} complete circuit list")
        require(all(mask.bit_count() >= 3 for mask in factor.circuits),
                f"factor {factor_index} acquired a loop or parallel pair")
        theta = generalized_theta_matroid(
            matching, color=factor.color, ground_labels=triple.ground_labels
        )
        require_equal(
            factor.rank_function,
            theta.rank_function,
            f"factor {factor_index} generalized-theta ranks on all 128 subsets",
        )
        for subset_mask in range(128):
            require_equal(
                factor.rank_of_mask(subset_mask),
                theta.rank_of_mask(subset_mask),
                f"factor {factor_index} theta subset mask {subset_mask}",
            )

    automorphisms = small_ground_automorphisms(triple)
    require_equal(len(automorphisms), 6,
                  "color-preserving simultaneous triple automorphism count")
    require(IDENTITY_ORDER_7 in automorphisms, "identity triple automorphism missing")
    require(all(tuple(sorted(image)) == IDENTITY_ORDER_7 for image in automorphisms),
            "automorphism output is not image_of_old permutation data")
    require_equal(
        small_ground_automorphisms(
            triple, max_ground_size=MAX_AUTOMORPHISM_GROUND_SIZE
        ),
        automorphisms,
        "automorphism hard-ceiling boundary",
    )
    require_rejected(
        lambda: small_ground_automorphisms(triple, max_ground_size=6),
        label="automorphism enumeration above explicit ground bound",
        error=IntrinsicError,
    )
    for invalid_bound in (True, False, "8", -1,
                          MAX_AUTOMORPHISM_GROUND_SIZE + 1):
        require_rejected(
            lambda invalid_bound=invalid_bound: small_ground_automorphisms(
                triple, max_ground_size=invalid_bound  # type: ignore[arg-type]
            ),
            label=f"invalid automorphism max_ground_size {invalid_bound!r}",
            error=IntrinsicError,
        )

    fixture = labeled_strassen_k33(triple)
    require_equal(fixture.scope, "labeled_strassen_fixture_only", "K3,3 fixture scope")
    require_equal(fixture.unlabeled_reconstruction, "OPEN",
                  "unlabeled K3,3 reconstruction boundary")
    colored_union = {
        tuple(sorted(edge)) for color_edges in fixture.colored_edges for edge in color_edges
    }
    left, right = fixture.bipartition
    expected_cross = {tuple(sorted((a, b))) for a in left for b in right}
    require_equal(colored_union, expected_cross, "labeled colored K3,3 edge set")
    rim_edges = {
        tuple(sorted(edge))
        for edge in zip(fixture.hamiltonian_rim, fixture.hamiltonian_rim[1:])
    }
    require_equal(len(rim_edges), 6, "labeled K3,3 Hamiltonian rim length")
    require(rim_edges <= colored_union, "labeled Hamiltonian rim left K3,3")
    require(fixture.to_data()["is_complete_intrinsic_classifier"] is False,
            "labeled fixture falsely claimed classifier completeness")
    require_rejected(
        lambda: type(fixture)(
            "", fixture.distinguished_label, fixture.colors,
            fixture.colored_edges, fixture.bipartition,
            fixture.hamiltonian_rim, fixture.unlabeled_reconstruction,
        ),
        label="empty labeled-fixture certificate scope",
        error=IntrinsicError,
    )
    require_rejected(
        lambda: MatroidEquivalenceWitness((0, True, 2), IDENTITY_ORDER_7),
        label="boolean in matroid witness factor permutation",
        error=IntrinsicError,
    )

    mutated_terms = list(decomposition.terms)
    first = mutated_terms[0]
    mutated_terms[0] = type(first)(
        first.space,
        ((0, 0, 0, 0), first.factors[1], first.factors[2]),
    )
    mutated = factor_matroid_triple(Decomposition(decomposition.space, tuple(mutated_terms)))
    require(mutated.factors[0].rank_function != triple.factors[0].rank_function,
            "zero-vector mutation did not change the factor rank table")
    repeated = Decomposition(
        decomposition.space,
        decomposition.terms + decomposition.terms[:6],
    )
    require_equal(factor_subset_rank(repeated, 0, tuple(range(13))), 4,
                  "single exact rank query above exhaustive-table bound")
    require_rejected(
        lambda: factor_matroid_triple(repeated),
        label="complete rank table above declared exhaustive bound",
        error=IntrinsicError,
    )


def _reorient_one_factor_element(
    oriented: OrientedCircuitTriple, factor_index: int, element: int
) -> OrientedCircuitTriple:
    factors = list(oriented.factors)
    circuits = []
    for circuit in factors[factor_index].circuits:
        signs = list(circuit.signs)
        if element in circuit.support:
            signs[circuit.support.index(element)] *= -1
        if signs[0] < 0:
            signs = [-value for value in signs]
        circuits.append(SignedCircuit(circuit.support, tuple(signs)))
    factors[factor_index] = OrientedFactorData(
        factors[factor_index].color, tuple(circuits)
    )
    return OrientedCircuitTriple(
        oriented.ground_labels,
        tuple(factors),  # type: ignore[arg-type]
        oriented.ordered_field,
    )


def _rank_tables_by_witness(
    source: ColoredMatroidTriple,
    target: ColoredMatroidTriple,
    factor_order: tuple[int, int, int],
    simultaneous_order: tuple[int, ...],
) -> None:
    for target_factor, source_factor in enumerate(factor_order):
        reordered = source.factors[source_factor].reordered(simultaneous_order)
        require_equal(
            reordered.rank_function,
            target.factors[target_factor].rank_function,
            f"action-regression factor rank table {source_factor}->{target_factor}",
        )


def check_oriented_quotient_and_generator_regressions() -> None:
    decomposition = strassen_decomposition(Q)
    target = matrix_multiplication_target(FORMAT_222, Q)
    base_matroids = factor_matroid_triple(decomposition)
    base_oriented = oriented_circuit_triple(decomposition)
    require_equal(
        base_oriented.ordered_field,
        SUPPORTED_ORIENTED_FIELD,
        "oriented extractor supported-field identifier",
    )
    require_equal(
        base_oriented.to_data()["ordered_field"],
        SUPPORTED_ORIENTED_FIELD,
        "oriented serialization supported-field identifier",
    )
    contract = oriented_quotient_contract()
    require(contract["simultaneous_ground_relabeling"] is True,
            "oriented quotient lost simultaneous relabeling")
    require(contract["independent_factor_reorientation"] is False,
            "oriented quotient admitted independent factor reorientation")
    require(contract["independent_factor_normalization"] is False,
            "oriented quotient admitted independent factor normalization")
    require("epsilon_A" in str(contract["correlated_term_reorientation"]),
            "oriented quotient omitted correlated term signs")
    require("ambient" in base_oriented.to_data()["quotient"][  # type: ignore[index]
        "ambient_orientation_reversal"],
        "oriented serialization omitted ambient orientation convention")

    gauge = GaugeWitness(Q, tuple(
        (Fraction(index + 2), Fraction(-(index + 3) if index % 2 else index + 3))
        for index in range(7)
    ))
    permutation_order = (6, 0, 5, 1, 4, 2, 3)
    permutation = PermutationWitness(permutation_order)
    sandwich = SandwichWitness(
        FORMAT_222,
        Q,
        ((-3, -1), (3, 2)),
        ((-2, -1), (-1, 2)),
        ((-2, 1), (1, 1)),
    )
    cyclic = FactorSymmetryWitness.cyclic(FORMAT_222)
    reflection = FactorSymmetryWitness.transpose_symmetry(FORMAT_222)
    regressions = (
        ("gauge", gauge.apply(decomposition), IDENTITY_ORDER_7, ((0, 1, 2),)),
        ("summand permutation", permutation.apply(decomposition), permutation_order,
         ((0, 1, 2),)),
        ("sandwich", sandwich.apply(decomposition), IDENTITY_ORDER_7, ((0, 1, 2),)),
        ("cyclic factor symmetry", cyclic.apply(decomposition), IDENTITY_ORDER_7,
         legal_factor_orders(FORMAT_222)),
        ("transpose factor symmetry", reflection.apply(decomposition), IDENTITY_ORDER_7,
         legal_factor_orders(FORMAT_222)),
    )
    base_quiver_signature = quiver_equivalence_signature(
        quiver_data(decomposition, FORMAT_222)
    )
    for label, transformed, order, factor_orders in regressions:
        require(check_brent(transformed, target).valid,
                f"{label} regression left the Brent target")
        transformed_oriented = oriented_circuit_triple(transformed)
        witness = oriented_equivalence_witness(
            base_oriented,
            transformed_oriented,
            matrix_format=FORMAT_222,
            simultaneous_order=order,
            factor_orders=factor_orders,
        )
        require(witness is not None, f"{label} lost joint oriented equivalence")
        if witness is None:
            raise VerificationError(f"{label} witness unexpectedly absent")
        require(all(a * b * c == 1 for a, b, c in witness.correlated_term_signs),
                f"{label} witness used uncorrelated signs")
        transformed_matroids = factor_matroid_triple(transformed)
        matroid_witness = colored_matroid_equivalence_witness(
            base_matroids,
            transformed_matroids,
            matrix_format=FORMAT_222,
            simultaneous_order=order,
            factor_orders=factor_orders,
        )
        require(matroid_witness is not None,
                f"{label} lost simultaneous colored-matroid equivalence")
        if matroid_witness is None:
            raise VerificationError(f"{label} matroid witness unexpectedly absent")
        _rank_tables_by_witness(
            base_matroids, transformed_matroids,
            matroid_witness.factor_order, matroid_witness.simultaneous_order,
        )
        require_equal(
            quiver_equivalence_signature(quiver_data(transformed, FORMAT_222)),
            base_quiver_signature,
            f"{label} quiver signature",
        )

    independently_reoriented = _reorient_one_factor_element(base_oriented, 0, 0)
    require_equal(
        oriented_equivalence_witness(
            base_oriented,
            independently_reoriented,
            matrix_format=FORMAT_222,
            simultaneous_order=IDENTITY_ORDER_7,
            factor_orders=((0, 1, 2),),
        ),
        None,
        "independent one-factor element reorientation rejection",
    )
    gf2 = BaseRing.prime_field(2)
    require_rejected(
        lambda: oriented_circuit_triple(strassen_decomposition(gf2)),
        label="oriented signs over unordered finite field",
        error=IntrinsicError,
    )
    require_rejected(
        lambda: oriented_circuit_triple(object()),
        label="wrong oriented-circuit extractor input type",
        error=IntrinsicError,
    )
    require_rejected(
        lambda: oriented_equivalence_witness(
            base_oriented, base_oriented, matrix_format=FORMAT_222,
            simultaneous_order=IDENTITY_ORDER_7, factor_orders=((0, 2, 1),)
        ) if False else oriented_equivalence_witness(
            base_oriented, base_oriented,
            matrix_format=MatrixFormat(2, 3, 2),
            simultaneous_order=IDENTITY_ORDER_7,
            factor_orders=((0, 2, 1),),
        ),
        label="illegal rectangular factor permutation",
        error=IntrinsicError,
    )

    factors = base_oriented.factors
    for bad_labels, mutation_label in (
        (("M1", "M1", *base_oriented.ground_labels[2:]),
         "duplicate oriented ground label"),
        (("", *base_oriented.ground_labels[1:]),
         "empty oriented ground label"),
        ((1, *base_oriented.ground_labels[1:]),
         "non-string oriented ground label"),
        ("ABCDEFG", "text used as oriented ground-label sequence"),
    ):
        require_rejected(
            lambda bad_labels=bad_labels: OrientedCircuitTriple(
                bad_labels, factors, SUPPORTED_ORIENTED_FIELD  # type: ignore[arg-type]
            ),
            label=mutation_label,
            error=IntrinsicError,
        )
    require_rejected(
        lambda: OrientedFactorData("", factors[0].circuits),
        label="empty oriented factor color",
        error=IntrinsicError,
    )
    require_rejected(
        lambda: OrientedFactorData(1, factors[0].circuits),  # type: ignore[arg-type]
        label="non-string oriented factor color",
        error=IntrinsicError,
    )
    duplicate_color = OrientedFactorData(factors[0].color, factors[1].circuits)
    require_rejected(
        lambda: OrientedCircuitTriple(
            base_oriented.ground_labels,
            (factors[0], duplicate_color, factors[2]),
            SUPPORTED_ORIENTED_FIELD,
        ),
        label="repeated oriented factor color",
        error=IntrinsicError,
    )
    require_rejected(
        lambda: OrientedCircuitTriple(
            base_oriented.ground_labels,
            factors[:2],  # type: ignore[arg-type]
            SUPPORTED_ORIENTED_FIELD,
        ),
        label="wrong oriented factor count",
        error=IntrinsicError,
    )
    for bad_field in ("", "   ", "GF(2)", "not-a-field", 1):
        require_rejected(
            lambda bad_field=bad_field: OrientedCircuitTriple(
                base_oriented.ground_labels, factors, bad_field  # type: ignore[arg-type]
            ),
            label=f"invalid ordered-field label {bad_field!r}",
            error=IntrinsicError,
        )
    out_of_range_factor = OrientedFactorData(
        "mutated_color", (SignedCircuit((7,), (1,)),)
    )
    require_rejected(
        lambda: OrientedCircuitTriple(
            base_oriented.ground_labels,
            (out_of_range_factor, factors[1], factors[2]),
            SUPPORTED_ORIENTED_FIELD,
        ),
        label="oriented circuit support outside shared ground",
        error=IntrinsicError,
    )
    require_rejected(
        lambda: SignedCircuit((True,), (1,)),
        label="boolean signed-circuit support",
        error=IntrinsicError,
    )
    require_rejected(
        lambda: OrientedFactorData("valid_color", (object(),)),  # type: ignore[arg-type]
        label="untyped oriented circuit certificate",
        error=IntrinsicError,
    )

    valid_small_witness = OrientedEquivalenceWitness(
        (0, 1, 2), (0, 1), ((1, 1, 1), (1, -1, -1))
    )
    require_equal(len(valid_small_witness.correlated_term_signs), 2,
                  "oriented witness sign row count")
    witness_mutations = (
        ((0, True, 2), (0, 1), ((1, 1, 1), (1, 1, 1)),
         "boolean factor permutation"),
        ((0, 1, 2), (0, 0), ((1, 1, 1), (1, 1, 1)),
         "non-permutation simultaneous order"),
        ((0, 1, 2), (0, True), ((1, 1, 1), (1, 1, 1)),
         "boolean simultaneous order"),
        ((0, 1, 2), (0, 1), ((1, 1, 1),),
         "missing correlated sign row"),
        ((0, 1, 2), (0, 1), ((1, 1, 1), (1, 1, 1), (1, 1, 1)),
         "extra correlated sign row"),
        ((0, 1, 2), (0, 1), ((1, 1), (1, 1, 1)),
         "short correlated sign row"),
        ((0, 1, 2), (0, 1), ((-1, 1, 1), (1, 1, 1)),
         "uncorrelated sign product"),
        ((0, 1, 2), (0, 1), ((True, 1, 1), (1, 1, 1)),
         "boolean correlated sign"),
    )
    for factor_order, order, signs, mutation_label in witness_mutations:
        require_rejected(
            lambda factor_order=factor_order, order=order, signs=signs:
                OrientedEquivalenceWitness(
                    factor_order, order, signs  # type: ignore[arg-type]
                ),
            label=mutation_label,
            error=IntrinsicError,
        )


def check_quiver_exact_data() -> None:
    decomposition = strassen_decomposition(Z)
    data = quiver_data(decomposition, FORMAT_222)
    require_equal(data.to_data()["resource_policy"]["slot_count"], 7,  # type: ignore[index]
                  "quiver report resource policy")
    require_equal(data.terms[0].arrow_ranks, (2, 2, 2), "M1 arrow ranks")
    require_equal(data.terms[0].path_ranks, (2, 2, 2), "M1 path ranks")
    require_equal(
        data.terms[0].cyclic_characteristic_polynomials,
        ((1, -2, 1), (1, -2, 1), (1, -2, 1)),
        "M1 cyclic characteristic data",
    )
    for index, term in enumerate(data.terms[1:], start=2):
        require_equal(term.arrow_ranks, (1, 1, 1), f"M{index} arrow ranks")
        require_equal(term.path_ranks, (1, 1, 1), f"M{index} path ranks")
        require_equal(
            term.cyclic_characteristic_polynomials,
            ((0, -1, 1), (0, -1, 1), (0, -1, 1)),
            f"M{index} cyclic characteristic data",
        )
    for term in data.terms:
        stabilizer = term.stabilizer
        require_equal(len(stabilizer.variable_labels), 12,
                      f"{term.ground_label} stabilizer variable count")
        require_equal(len(stabilizer.equations), 12,
                      f"{term.ground_label} stabilizer equation count")
        require_equal(stabilizer.coefficient_rank, 8,
                      f"{term.ground_label} stabilizer coefficient rank")
        require_equal(stabilizer.nullity, 4,
                      f"{term.ground_label} stabilizer nullity")
        identity_endomorphisms = tuple(
            1 if label.split("_")[1] == label.split("_")[2] else 0
            for label in stabilizer.variable_labels
        )
        require_equal(
            matrix_vector_multiply(stabilizer.equations, identity_endomorphisms, Z),
            [0] * len(stabilizer.equations),
            f"{term.ground_label} identity solution of exact stabilizer equations",
        )
    first_term = data.terms[0]
    require_rejected(
        lambda: type(first_term)(
            "", first_term.arrows, first_term.arrow_ranks,
            first_term.path_ranks, first_term.cyclic_characteristic_polynomials,
            first_term.stabilizer,
        ),
        label="empty quiver-term certificate ground label",
        error=IntrinsicError,
    )
    first_stabilizer = first_term.stabilizer
    require_rejected(
        lambda: StabilizerEquations(
            (first_stabilizer.variable_labels[0],) * len(first_stabilizer.variable_labels),
            first_stabilizer.equations,
            first_stabilizer.equation_labels,
            first_stabilizer.coefficient_ring,
            first_stabilizer.coefficient_rank,
            first_stabilizer.nullity,
        ),
        label="duplicate stabilizer variable labels",
        error=IntrinsicError,
    )
    require_equal(
        characteristic_polynomial(((1, 2), (3, 4)), Z),
        (-2, -5, 1),
        "division-free integral characteristic polynomial",
    )
    gf2 = BaseRing.prime_field(2)
    require_equal(
        characteristic_polynomial(((1, 2), (3, 4)), gf2),
        (0, 1, 1),
        "division-free GF(2) characteristic polynomial",
    )
    require_rejected(
        lambda: characteristic_polynomial(tuple(
            tuple(1 if row == column else 0 for column in range(8))
            for row in range(8)
        ), Z),
        label="characteristic-polynomial dimension above exact bound",
        error=IntrinsicError,
    )
    boundary_format = MatrixFormat(
        MAX_QUIVER_VERTEX_DIMENSION,
        MAX_QUIVER_VERTEX_DIMENSION,
        MAX_QUIVER_VERTEX_DIMENSION,
    )
    boundary_policy = quiver_resource_preflight(boundary_format, 8)
    require_equal(boundary_policy["work_units_per_term"],
                  MAX_QUIVER_PER_TERM_WORK,
                  "quiver per-term workload boundary")
    require_equal(boundary_policy["total_work_units"], MAX_QUIVER_TOTAL_WORK,
                  "quiver total workload boundary")
    for bad_slot_count in (True, "8", -1):
        require_rejected(
            lambda bad_slot_count=bad_slot_count: quiver_resource_preflight(
                boundary_format, bad_slot_count  # type: ignore[arg-type]
            ),
            label=f"invalid quiver preflight slot count {bad_slot_count!r}",
            error=IntrinsicError,
        )
    boundary_empty = Decomposition(boundary_format.tensor_space(Z), ())
    require_equal(quiver_data(boundary_empty, boundary_format).terms, (),
                  "quiver vertex/cycle dimension boundary")
    boundary_space = boundary_format.tensor_space(Z)
    zero_boundary_term = RankOneTerm(
        boundary_space,
        tuple(tuple(0 for _ in range(dimension))
              for dimension in boundary_format.factor_dimensions),
    )
    over_total = Decomposition(boundary_space, (zero_boundary_term,) * 9)
    require_rejected(
        lambda: quiver_data(over_total, boundary_format),
        label="quiver total workload above hard ceiling before term work",
        error=IntrinsicError,
    )
    require_rejected(
        lambda: quiver_resource_preflight(boundary_format, 9),
        label="quiver preflight total workload above boundary",
        error=IntrinsicError,
    )
    huge_format = MatrixFormat(1, 10_000, 1)
    huge_empty = Decomposition(huge_format.tensor_space(Z), ())
    require_rejected(
        lambda: quiver_data(huge_empty, huge_format),
        label="quiver <1,10000,1> prompt dimension preflight",
        error=IntrinsicError,
    )
    for bad_labels, mutation_label in (
        (("M1", "M1", "M3", "M4", "M5", "M6", "M7"),
         "duplicate quiver ground label"),
        (("", "M2", "M3", "M4", "M5", "M6", "M7"),
         "empty quiver ground label"),
        ((1, "M2", "M3", "M4", "M5", "M6", "M7"),
         "non-string quiver ground label"),
        ("ABCDEFG", "text used as quiver ground-label sequence"),
    ):
        require_rejected(
            lambda bad_labels=bad_labels: quiver_data(
                decomposition, FORMAT_222, ground_labels=bad_labels  # type: ignore[arg-type]
            ),
            label=mutation_label,
            error=IntrinsicError,
        )
    rectangular_format = MatrixFormat(2, 3, 2)
    rectangular = quiver_data(
        naive_decomposition(rectangular_format, BaseRing.prime_field(3)),
        rectangular_format,
    )
    require_equal(legal_factor_orders(rectangular_format), ((0, 1, 2),),
                  "rectangular legal factor orders")
    require(all(polynomial[-1] == 1 for term in rectangular.terms
                for polynomial in term.cyclic_characteristic_polynomials),
            "rectangular cycle characteristic polynomial is not monic")


def _strassen_document(ring: BaseRing) -> SchemeDocument:
    decomposition = strassen_decomposition(ring)
    source_text = f"phase2 deterministic Strassen fixture over {ring.label}"
    return SchemeDocument(
        decomposition,
        FORMAT_222,
        verified_analysis_context(
            decomposition,
            FORMAT_222,
            equivalence_group=(
                "term gauge, simultaneous summand permutation, sandwich, "
                "and legal square factor symmetries"
            ),
        ),
        SourceMetadata(source_text, source_sha256(source_text)),
        LiftMetadata("native exact fixture", ring, None),
    )


def check_chart_isolation_and_reports() -> None:
    sparse_q = strassen_decomposition(Q)
    sparse = chart_statistics(sparse_q)
    require_equal(sparse.to_data()["resource_policy"]["ground_size"], 7,  # type: ignore[index]
                  "chart report resource policy")
    require(sparse.chart_only is True, "chart API omitted chart_only=true")
    sparse_data = sparse.to_data()
    require(sparse_data["descends_to_algorithm_equivalence"] is False,
            "chart API falsely claimed descent")
    require_equal(sparse.support_gram_determinant, 18900,
                  "sparse support-Gram determinant")
    require_equal(sparse.signed_coefficient_gram_determinant, Fraction(13500),
                  "sparse signed coefficient-Gram determinant")
    require(sparse.wheel_w7.detected, "sparse positive-overlap graph is not W7")
    require_equal(sparse.wheel_w7.hub, "M1", "sparse W7 hub")
    require_equal(
        sparse.wheel_w7.rim_cycle,
        ("M2", "M4", "M7", "M5", "M3", "M6", "M2"),
        "sparse labeled W7 rim",
    )
    expected_signed = tuple(
        tuple(
            sparse.support_gram[i][i] if i == j else -sparse.support_gram[i][j]
            for j in range(7)
        )
        for i in range(7)
    )
    require_equal(sparse.signed_coefficient_gram, expected_signed,
                  "Strassen signed Gram equals diag-minus-adjacency")
    require(sparse.rho is not None and sparse.rho.log_argument == 18900,
            "sparse chart rho metadata")
    require_rejected(
        lambda: type(sparse.support_types[0])(
            "", sparse.support_types[0].factor_support_labels,
            sparse.support_types[0].factor_support_sizes,
            sparse.support_types[0].expanded_support_size,
        ),
        label="empty support-type certificate ground label",
        error=ChartStatisticsError,
    )

    boundary_policy = chart_resource_preflight(MAX_CHART_GROUND_SIZE)
    require_equal(boundary_policy["pair_work"], MAX_CHART_PAIR_WORK,
                  "chart quadratic pair-work boundary")
    for bad_slot_count in (True, "256", -1):
        require_rejected(
            lambda bad_slot_count=bad_slot_count: chart_resource_preflight(
                bad_slot_count  # type: ignore[arg-type]
            ),
            label=f"invalid chart preflight slot count {bad_slot_count!r}",
            error=ChartStatisticsError,
        )
    zero_factor = RankOneTerm(
        sparse_q.space,
        tuple(tuple(0 for _ in factor.basis) for factor in sparse_q.space.factors),
    )
    boundary_zero_slots = Decomposition(
        sparse_q.space, (zero_factor,) * MAX_CHART_GROUND_SIZE
    )
    boundary_statistics = chart_statistics(boundary_zero_slots)
    require_equal(len(boundary_statistics.support_gram), MAX_CHART_GROUND_SIZE,
                  "chart hard ground-size boundary")
    require_equal(boundary_statistics.support_gram_determinant, 0,
                  "zero-factor boundary support-Gram determinant")
    over_boundary_zero_slots = Decomposition(
        sparse_q.space, (zero_factor,) * (MAX_CHART_GROUND_SIZE + 1)
    )
    require_rejected(
        lambda: chart_statistics(over_boundary_zero_slots),
        label="zero-factor chart slots above hard ground/pair ceiling",
        error=ChartStatisticsError,
    )
    for bad_labels, mutation_label in (
        (("M1", "M1", "M3", "M4", "M5", "M6", "M7"),
         "duplicate chart ground label"),
        (("", "M2", "M3", "M4", "M5", "M6", "M7"),
         "empty chart ground label"),
        ((1, "M2", "M3", "M4", "M5", "M6", "M7"),
         "non-string chart ground label"),
        ("ABCDEFG", "text used as chart ground-label sequence"),
    ):
        require_rejected(
            lambda bad_labels=bad_labels: chart_statistics(
                sparse_q, ground_labels=bad_labels  # type: ignore[arg-type]
            ),
            label=mutation_label,
            error=ChartStatisticsError,
        )

    sandwich = SandwichWitness(
        FORMAT_222,
        Q,
        ((-3, -1), (3, 2)),
        ((-2, -1), (-1, 2)),
        ((-2, 1), (1, 1)),
    )
    dense_decomposition = sandwich.apply(sparse_q)
    require(check_brent(dense_decomposition,
                        matrix_multiplication_target(FORMAT_222, Q)).valid,
            "dense sandwich witness failed coefficientwise Brent equations")
    require(all(value != 0 for term in dense_decomposition.terms
                for factor in term.factors for value in factor),
            "fixed sandwich witness did not densify every factor")
    dense = chart_statistics(dense_decomposition)
    require_equal(dense.support_gram, tuple(tuple(64 for _ in range(7))
                                            for _ in range(7)),
                  "dense support Gram 64 J7")
    require_equal(dense.support_gram_determinant, 0, "dense support-Gram determinant")
    require(not dense.wheel_w7.detected, "dense K7 was mislabeled W7")
    require_equal(len(dense.positive_overlap_edges), 21,
                  "dense positive-overlap graph K7 edge count")
    require(dense.rho is None and dense.rho_unavailable_reason is not None,
            "singular dense chart falsely received rho")
    require_equal(
        tuple(item.factor_support_sizes for item in dense.support_types),
        ((4, 4, 4),) * 7,
        "dense chart support types",
    )
    sparse_matroids = factor_matroid_triple(sparse_q)
    dense_matroids = factor_matroid_triple(dense_decomposition)
    require_equal(
        tuple(item.rank_function for item in dense_matroids.factors),
        tuple(item.rank_function for item in sparse_matroids.factors),
        "factor rank tables survive chart densification",
    )
    require_equal(
        quiver_equivalence_signature(quiver_data(dense_decomposition, FORMAT_222)),
        quiver_equivalence_signature(quiver_data(sparse_q, FORMAT_222)),
        "quiver data survives chart densification",
    )

    document = _strassen_document(Z)
    report = build_intrinsic_report(document, include_chart_statistics=True)
    expected_order = (INTRINSIC_SECTION_PREFIX + INTRINSIC_SECTION_SUFFIX
                      + (CHART_SECTION,))
    require_equal(report.section_order, expected_order,
                  "mandatory intrinsic-first report order")
    report_data = report.to_data()
    require(report_data["intrinsic_first"] is True,
            "report omitted intrinsic_first=true")
    require(report.sections[-1].data["chart_only"] is True,
            "final chart report section is not marked chart-only")
    require_equal(report.dumps(indent=None), report.dumps(indent=None),
                  "deterministic intrinsic report serialization")
    report_without_chart = build_intrinsic_report(document)
    require(CHART_SECTION not in report_without_chart.section_order,
            "chart section appeared without opt-in")
    require_rejected(
        lambda: IntrinsicReport((report.sections[-1],) + report.sections[:-1]),
        label="chart section before intrinsic sections",
        error=IntrinsicReportError,
    )

    gf2_report = build_intrinsic_report(_strassen_document(BaseRing.prime_field(2)))
    oriented_section = next(section for section in gf2_report.sections
                            if section.name == "oriented_circuits")
    require(oriented_section.data["available"] is False,
            "GF(2) report falsely supplied ordered oriented circuits")
    require(oriented_section.data["independent_factor_normalization"] is False,
            "GF(2) unavailable section weakened the joint quotient contract")
    intrinsic_source = (ROOT / "intrinsic.py").read_text(encoding="utf-8")
    tree = ast.parse(intrinsic_source, filename="intrinsic.py")
    imported_roots = {
        alias.name.split(".")[0]
        for node in ast.walk(tree) if isinstance(node, ast.Import)
        for alias in node.names
    } | {
        (node.module or "").split(".")[0]
        for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)
    }
    require("chart_statistics" not in imported_roots,
            "intrinsic core imports chart statistics")
    require_rejected(
        lambda: type(sparse)(
            sparse.ground_labels, sparse.support_types,
            sparse.coverage_multiplicity_profile, sparse.support_gram,
            sparse.support_gram_determinant, sparse.positive_overlap_edges,
            sparse.wheel_w7, sparse.signed_coefficient_gram,
            sparse.signed_coefficient_gram_determinant,
            sparse.signed_coefficient_ring, sparse.rho,
            sparse.rho_unavailable_reason, False,
        ),
        label="chart statistics with chart_only=false",
        error=ChartStatisticsError,
    )


def check_gf2_tight_cover_leaders_and_lifts() -> None:
    gf2 = BaseRing.prime_field(2)
    leaders = gf2_tight_cover_leaders()
    require_equal(len(GF2_TIGHT_COVER_LEADER_SUPPORTS), 4,
                  "fixed tight-cover support leader count")
    require_equal(len(leaders), 4, "materialized tight-cover leader count")
    target = matrix_multiplication_target(FORMAT_222, gf2)
    serialized_supports = set()
    for index, (raw, leader) in enumerate(zip(GF2_TIGHT_COVER_LEADER_SUPPORTS, leaders)):
        require_equal(leader.slot_count, 7, f"leader {index} slot count")
        require(leader.is_nonzero_presentation,
                f"leader {index} left nonzero-term locus")
        require(check_brent(leader, target).valid,
                f"leader {index} failed GF(2) Brent equations")
        require(all(sum(value != 0 for value in factor) <= 2
                    for term in leader.terms for factor in term.factors),
                f"leader {index} left support-cap-two fixture")
        goal_intersections = tuple(
            len(term.expand().support & target.tensor.support) for term in leader.terms
        )
        require_equal(sorted(goal_intersections), [1, 1, 1, 1, 1, 1, 2],
                      f"leader {index} tight goal-incidence profile")
        require_equal(sum(goal_intersections), 8,
                      f"leader {index} total goal incidence")
        require_equal(
            tuple(sum(coordinate in term.expand().support for term in leader.terms)
                  for coordinate in sorted(target.tensor.support)),
            (1,) * 8,
            f"leader {index} covers each target coordinate exactly once",
        )
        serialized_supports.add(json.dumps(raw, sort_keys=True))
    require_equal(len(serialized_supports), 4, "distinct fixed tight-cover leaders")

    for index in (0, 2, 3):
        require_equal(verified_rational_tight_cover_lift(index), None,
                      f"leader {index} has no invented rational lift")
    lift = verified_rational_tight_cover_lift(1)
    require(lift is not None, "registered Strassen signed lift is missing")
    if lift is None:
        raise VerificationError("registered rational lift unexpectedly absent")
    require(lift.is_nonzero_presentation, "registered rational lift has a zero term")
    require(check_brent(lift, matrix_multiplication_target(FORMAT_222, Q)).valid,
            "registered rational lift failed exact Brent equations")
    require_equal(lift.base_change(gf2), leaders[1],
                  "registered rational lift does not reduce to leader 1")


def check_realization_fixture_and_research_boundary() -> None:
    fixture = equal_matroid_different_realization_fixture()
    require(fixture.same_matroid, "projective fixture matroids differ")
    require_equal(fixture.common_matroid, "labeled uniform matroid U_{2,4}",
                  "projective fixture matroid label")
    require_equal(fixture.first_labeled_cross_ratio, Fraction(1, 2),
                  "first labeled cross ratio")
    require_equal(fixture.second_labeled_cross_ratio, Fraction(1, 3),
                  "second labeled cross ratio")
    require(not fixture.projectively_equivalent_as_labeled_configurations,
            "different labeled cross ratios called projectively equivalent")
    require(fixture.brent_checked is False,
            "abstract projective fixture falsely claimed a Brent check")
    require("not_a_Brent_scheme" in fixture.scope,
            "abstract projective fixture lost non-Brent scope")
    require_rejected(
        lambda: type(fixture)(
            fixture.scope, fixture.first_configuration, fixture.second_configuration,
            fixture.common_matroid, fixture.first_labeled_cross_ratio,
            fixture.second_labeled_cross_ratio, fixture.same_matroid,
            fixture.projectively_equivalent_as_labeled_configurations,
            fixture.brent_checked, "",
        ),
        label="empty projective-fixture certificate conclusion",
        error=IntrinsicError,
    )
    expected_questions = {
        "completeness of the intrinsic tuple",
        "realization-stratum classification",
        "valuated-matroid completeness",
        "Conjecture TK",
    }
    require_equal({item["question"] for item in RESEARCH_BOUNDARIES},
                  expected_questions, "Phase-2 research boundary questions")
    require(all(item["status"] == "OPEN" for item in RESEARCH_BOUNDARIES),
            "a Phase-2 research boundary was silently closed")


def check_written_descent_proof() -> None:
    proof = (ROOT / "intrinsic_descent.md").read_text(encoding="utf-8")
    for tag in (
        "[FOUNDATIONAL THM P2-D1]",
        "[FOUNDATIONAL THM P2-D2]",
        "[FOUNDATIONAL THM P2-D3]",
        "[FOUNDATIONAL THM P2-D4]",
        "[FOUNDATIONAL THM P2-D5]",
    ):
        require(tag in proof, f"descent proof omitted theorem tag {tag}")
    for formula in (
        "epsilon_A(i)\\epsilon_B(i)\\epsilon_C(i)=+1",
        "BX-XA=0",
        "CY-YB=0",
        "AZ-ZC=0",
        "X'=QXP^{-1}",
        "Y'=RYQ^{-1}",
        "Z'=PZR^{-1}",
        "L'=64J_7",
    ):
        require(formula in proof, f"descent proof omitted formula {formula}")
    lowered = proof.lower()
    normalized_prose = " ".join(lowered.split())
    require("regressions" in normalized_prose and "not the proof" in normalized_prose,
            "proof/regression distinction is absent")
    require("independently normalizing" in normalized_prose,
            "proof does not reject independent oriented normalization")
    require("labeled-fixture fact" in normalized_prose and "unlabeled" in normalized_prose,
            "proof overstates labeled K3,3 reconstruction")
    require("not a matrix-multiplication decomposition" in normalized_prose,
            "projective fixture is not clearly separated from Brent schemes")
    for question in (
        "completeness of the intrinsic tuple",
        "classification of realization strata",
        "completeness of valuated-matroid data",
        "conjecture tk",
    ):
        require(question in normalized_prose,
                f"written proof omitted OPEN boundary {question}")


def check_operational_contract() -> None:
    modules = (
        "intrinsic.py", "chart_statistics.py", "intrinsic_report.py", "phase2_checks.py",
    )
    for name in modules:
        tree = ast.parse((ROOT / name).read_text(encoding="utf-8"), filename=name)
        require(not any(isinstance(node, ast.Assert) for node in ast.walk(tree)),
                f"{name} contains an assert-based claim gate")
    command = [sys.executable]
    if sys.flags.optimize:
        command.append("-O")
    command.extend((
        "-c",
        "import intrinsic, chart_statistics, intrinsic_report",
    ))
    completed = subprocess.run(
        command,
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    require_equal(completed.returncode, 0, "Phase-2 silent import return code")
    require_equal(completed.stdout, "", "Phase-2 silent import stdout")
    require_equal(completed.stderr, "", "Phase-2 silent import stderr")


def run() -> None:
    check_factor_matroids_and_labeled_fixture()
    print("phase2 exact matroids, all 128 theta subsets, and labeled K3,3 gates [ok]")
    check_oriented_quotient_and_generator_regressions()
    print("phase2 joint oriented quotient and all Phase-1 generator regressions [ok]")
    check_quiver_exact_data()
    print("phase2 quiver rank/path/cycle/stabilizer gates [ok]")
    check_chart_isolation_and_reports()
    print("phase2 chart isolation, non-descent witness, and intrinsic-first reports [ok]")
    check_gf2_tight_cover_leaders_and_lifts()
    print("phase2 four GF(2) tight-cover leaders and signed-lift gate [ok]")
    check_realization_fixture_and_research_boundary()
    check_written_descent_proof()
    print("phase2 realization fixture, written THMs, and OPEN boundaries [ok]")
    check_operational_contract()
    print("phase2 optimization-safe silent-import gates [ok]")
    print("PHASE 2 CHECKS PASS")


if __name__ == "__main__":
    try:
        run()
    except VerificationError as exc:
        raise SystemExit(f"PHASE 2 CHECKS FAIL: {exc}") from exc
