#!/usr/bin/env python3
"""Optimization-safe acceptance gates for Phase-4 typed transitions."""

from __future__ import annotations

import ast
from dataclasses import replace
from fractions import Fraction
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

from brent import (
    matrix_multiplication_target,
    naive_decomposition,
    strassen_decomposition,
)
from equivalence import (
    CompositeWitness, EquivalenceError, FactorSymmetryWitness, GaugeWitness,
    SandwichWitness,
)
from exact_linalg import BaseRing, Q, Z
from gadget_prop import (
    GadgetAtom,
    GadgetEvaluationCertificate,
    GadgetKronecker,
    GadgetParallel,
    GadgetPropError,
    GadgetRewrite,
    MAX_PROP_AST_DEPTH,
    MAX_PROP_AST_NODES,
    MAX_PROP_EVALUATION_WORK,
    MAX_PROP_PARALLEL_OPERANDS,
    PROP_SOUNDNESS_THEOREM_TAG,
    evaluation_certificate,
    expression_resource_profile,
    gauge_rewrite,
    kronecker_left_distribution_rewrite,
    kronecker_right_distribution_rewrite,
    parallel_associativity_rewrite,
    parallel_permutation_rewrite,
    reversible_syzygy_rewrite,
)
from laurent import (
    LaurentError,
    LaurentPolynomial,
    MAX_LAURENT_MATRIX_SIZE,
    MAX_LAURENT_TERMS,
    laurent_matrix_determinant,
    laurent_matrix_is_generically_invertible,
    specialization_limit,
)
from operations import (
    BorderDecompositionCertificate,
    DirectSumCertificate,
    ExactTensorPresentation,
    FactorRestriction,
    LaurentRankOneTerm,
    LaurentTensor,
    MAX_LAURENT_FAMILY_TERMS,
    OperationError,
    OrbitDegenerationCertificate,
    RestrictionCertificate,
    border_decomposition,
    direct_sum,
    factor_restriction_resource_preflight,
    index_factor_restriction,
    kronecker_product,
    matrix_format_resource_preflight,
    matrix_presentation,
    orbit_degeneration,
    operation_resource_preflight,
    restrict_presentation,
)
from operad_dp import (
    OperadBoundRecord,
    OperadDPError,
    OperationProvenance,
    bound_record,
    build_presentation,
    built_record,
    verify as verify_operad,
)
from relations import (
    BorderDecompositionWitness,
    DirectedReductionWitness,
    IsotropyEquivalenceWitness,
    OrbitDegenerationWitness,
    PresentationGaugeWitness,
    RelationError,
    RestrictionWitness,
    ReversibleSyzygyWitness,
    apply_equivalence_witness,
    relation_summary,
    require_equivalence_witness,
)
import secondary_syzygies as secondary_module
from secondary_syzygies import (
    ATOM_BOUNDARY_RANK,
    HIGHER_RELATION_NULLITY,
    MOVE_ATOM_COUNT,
    PRESENTATION_SCOPE,
    HigherRelationCertificate,
    SecondarySyzygyError,
    higher_relation_certificate,
    verify_higher_relation_certificate,
)
from tensor_scheme import (
    Decomposition,
    FactorSpace,
    MatrixFormat,
    RankOneTerm,
    Tensor,
    TensorSpace,
)
from verification import VerificationError, require, require_rejected


ROOT = Path(__file__).resolve().parent
FORMAT_111 = MatrixFormat(1, 1, 1)
FORMAT_222 = MatrixFormat(2, 2, 2)
GF2 = BaseRing.prime_field(2)
GF3 = BaseRing.prime_field(3)


def require_equal(actual: object, expected: object, label: str) -> None:
    require(actual == expected, f"{label}: got {actual!r}, expected {expected!r}")


def check_relation_type_separation() -> None:
    source = strassen_decomposition(Q)
    gauge = GaugeWitness(Q, tuple(
        (Fraction(index + 2), Fraction(index + 3))
        for index in range(source.slot_count)
    ))
    gauge_target = gauge.apply(source)
    gauge_relation = PresentationGaugeWitness(source, gauge_target, gauge)
    require_equal(gauge_relation.inverse().target, source,
                  "presentation-gauge inverse endpoint")
    require_equal(apply_equivalence_witness(source, gauge_relation), gauge_target,
                  "strict gauge equivalence application")

    target_tensor = matrix_multiplication_target(FORMAT_222, Q).tensor
    cyclic = FactorSymmetryWitness.cyclic(FORMAT_222)
    isotropy_target = cyclic.apply(source)
    isotropy = IsotropyEquivalenceWitness(
        source, isotropy_target, target_tensor, cyclic
    )
    require_equal(isotropy.inverse().target, source, "isotropy inverse endpoint")
    require_equal(apply_equivalence_witness(source, isotropy), isotropy_target,
                  "strict isotropy equivalence application")

    naive = naive_decomposition(FORMAT_222, Q)
    reversible = ReversibleSyzygyWitness(
        naive, source, "registered_naive_to_Strassen_tensor_syzygy"
    )
    require_equal(reversible.reverse().target, naive,
                  "reversible syzygy reverse endpoint")
    zero_term = RankOneTerm(
        naive.space, tuple((Q.zero,) * dimension for dimension in naive.space.dimensions)
    )
    reduction_source = Decomposition(naive.space, naive.terms + (zero_term,))
    reduction = DirectedReductionWitness(
        reduction_source, naive, "delete_declared_zero_slot"
    )

    placeholder_restriction = RestrictionWitness(
        target_tensor,
        matrix_multiplication_target(FORMAT_111, Q).tensor,
        "typed_placeholder_restriction",
    )
    orbit = OrbitDegenerationWitness(
        target_tensor, target_tensor, "constant_identity_orbit_family"
    )
    border = BorderDecompositionWitness(
        target_tensor, source.slot_count, 0, "constant_Strassen_border_family"
    )
    witnesses = (
        gauge_relation, isotropy, reversible, reduction,
        placeholder_restriction, orbit, border,
    )
    for witness in witnesses[:4]:
        require(type(witness.source) is Decomposition,
                f"{type(witness).__name__} source was not canonically stored")
        require(type(witness.target) is Decomposition,
                f"{type(witness).__name__} target was not canonically stored")
    require(type(isotropy.distinguished_tensor) is Tensor,
            "isotropy distinguished tensor was not canonically stored")
    for witness in (placeholder_restriction, orbit):
        require(type(witness.source_tensor) is Tensor,
                f"{type(witness).__name__} source tensor was not canonically stored")
        require(type(witness.target_tensor) is Tensor,
                f"{type(witness).__name__} target tensor was not canonically stored")
    require(type(border.target_tensor) is Tensor,
            "border target tensor was not canonically stored")
    require(gauge_relation.source is not source,
            "presentation-gauge source was not reconstructed")
    require(isotropy.distinguished_tensor is not target_tensor,
            "isotropy distinguished tensor was not reconstructed")
    require_equal(len({type(witness) for witness in witnesses}), 7,
                  "seven incompatible witness classes")
    require_equal(
        [relation_summary(witness)["equivalence_api_compatible"]
         for witness in witnesses],
        [True, True, False, False, False, False, False],
        "strict relation/equivalence classification",
    )
    for transition in witnesses[2:]:
        require_rejected(
            lambda transition=transition: require_equivalence_witness(transition),
            label=f"transition rejected by equivalence API: {type(transition).__name__}",
            error=RelationError,
        )
        require_rejected(
            lambda transition=transition: apply_equivalence_witness(source, transition),
            label=f"transition rejected by equivalence application: {type(transition).__name__}",
            error=RelationError,
        )
        require_rejected(
            lambda transition=transition: CompositeWitness((transition,)),  # type: ignore[arg-type]
            label=f"transition rejected by Phase-1 composite API: {type(transition).__name__}",
            error=EquivalenceError,
        )

    require_rejected(
        lambda: PresentationGaugeWitness(source, source, gauge),
        label="false presentation-gauge endpoint",
        error=RelationError,
    )
    require_rejected(
        lambda: IsotropyEquivalenceWitness(source, source, target_tensor, cyclic),
        label="false isotropy endpoint",
        error=RelationError,
    )
    require_rejected(
        lambda: ReversibleSyzygyWitness(
            naive, Decomposition(naive.space, ()), "wrong_tensor"
        ),
        label="false reversible syzygy",
        error=RelationError,
    )
    require_rejected(
        lambda: DirectedReductionWitness(naive, reduction_source, "wrong_direction"),
        label="nondecreasing directed reduction",
        error=RelationError,
    )

    class OverridingGauge(GaugeWitness):
        def apply(self, decomposition: Decomposition) -> Decomposition:
            raise RuntimeError("overriding gauge apply must never be invoked")

    overriding = OverridingGauge(Q, gauge.scales)
    require_rejected(
        lambda: PresentationGaugeWitness(source, gauge_target, overriding),
        label="overriding GaugeWitness subclass",
        error=RelationError,
    )

    semantic_spoof_calls: list[str] = []
    naive_tensor = naive.expand()

    class ZeroSlotSpoofDecomposition(Decomposition):
        def __eq__(self, other: object) -> bool:
            semantic_spoof_calls.append("decomposition equality")
            return True

        def __ne__(self, other: object) -> bool:
            semantic_spoof_calls.append("decomposition inequality")
            return False

        def expand(self) -> Tensor:
            semantic_spoof_calls.append("decomposition expansion")
            return naive_tensor

    zero_slot_spoof = ZeroSlotSpoofDecomposition(source.space, ())
    for action, label in (
        (lambda: PresentationGaugeWitness(zero_slot_spoof, gauge_target, gauge),
         "presentation-gauge subclass source"),
        (lambda: PresentationGaugeWitness(source, zero_slot_spoof, gauge),
         "presentation-gauge equality-spoof target"),
        (lambda: IsotropyEquivalenceWitness(
            zero_slot_spoof, isotropy_target, target_tensor, cyclic
        ), "isotropy subclass source"),
        (lambda: IsotropyEquivalenceWitness(
            source, zero_slot_spoof, target_tensor, cyclic
        ), "isotropy equality-spoof target"),
        (lambda: ReversibleSyzygyWitness(
            naive, zero_slot_spoof, "expand-spoof reversible move"
        ), "reversible-syzygy expand-spoof target"),
        (lambda: DirectedReductionWitness(
            naive, zero_slot_spoof, "expand-spoof directed move"
        ), "directed-reduction expand-spoof target"),
        (lambda: apply_equivalence_witness(zero_slot_spoof, gauge_relation),
         "equivalence application equality-spoof source"),
    ):
        require_rejected(action, label=label, error=RelationError)
    require_equal(
        semantic_spoof_calls, [],
        "relation gates invoked subclass equality or expansion before rejection",
    )

    bypassed_gauge_relation = object.__new__(PresentationGaugeWitness)
    object.__setattr__(bypassed_gauge_relation, "source", zero_slot_spoof)
    object.__setattr__(bypassed_gauge_relation, "target", gauge_target)
    object.__setattr__(bypassed_gauge_relation, "gauge", gauge)
    require_rejected(
        lambda: apply_equivalence_witness(source, bypassed_gauge_relation),
        label="equivalence application bypassed subclass witness endpoint",
        error=RelationError,
    )
    require_equal(
        semantic_spoof_calls, [],
        "equivalence application invoked bypassed endpoint equality",
    )

    one_slot_source = Decomposition(source.space, (source.terms[0],))
    false_zero_slot_target = Decomposition(source.space, ())
    forged_gauge_semantics = object.__new__(PresentationGaugeWitness)
    object.__setattr__(forged_gauge_semantics, "source", one_slot_source)
    object.__setattr__(forged_gauge_semantics, "target", false_zero_slot_target)
    object.__setattr__(
        forged_gauge_semantics, "gauge", GaugeWitness.identity(Q, 1)
    )
    require_rejected(
        lambda: apply_equivalence_witness(
            one_slot_source, forged_gauge_semantics
        ),
        label="post-init-bypassed false presentation-gauge semantics",
        error=RelationError,
    )

    for identity_action, label in (
        (FactorSymmetryWitness.identity(FORMAT_222), "factor symmetry"),
        (SandwichWitness.identity(FORMAT_222, Q), "sandwich"),
    ):
        forged_isotropy_semantics = object.__new__(IsotropyEquivalenceWitness)
        object.__setattr__(
            forged_isotropy_semantics, "source", one_slot_source
        )
        object.__setattr__(
            forged_isotropy_semantics, "target", false_zero_slot_target
        )
        object.__setattr__(
            forged_isotropy_semantics, "distinguished_tensor", target_tensor
        )
        object.__setattr__(
            forged_isotropy_semantics, "action", identity_action
        )
        require_rejected(
            lambda forged=forged_isotropy_semantics: apply_equivalence_witness(
                one_slot_source, forged
            ),
            label=f"post-init-bypassed false isotropy semantics ({label})",
            error=RelationError,
        )

    class RelationTensorSubclass(Tensor):
        def __eq__(self, other: object) -> bool:
            return True

    subclass_tensor = RelationTensorSubclass(
        target_tensor.space, target_tensor.coefficients
    )
    for action, label in (
        (lambda: IsotropyEquivalenceWitness(
            source, isotropy_target, subclass_tensor, cyclic
        ), "isotropy Tensor subclass"),
        (lambda: RestrictionWitness(
            subclass_tensor, target_tensor, "subclass restriction"
        ), "restriction Tensor subclass"),
        (lambda: OrbitDegenerationWitness(
            subclass_tensor, target_tensor, "subclass orbit"
        ), "orbit Tensor subclass"),
        (lambda: BorderDecompositionWitness(
            subclass_tensor, 7, 0, "subclass border"
        ), "border Tensor subclass"),
    ):
        require_rejected(action, label=label, error=RelationError)

    for action, label in (
        (lambda: GaugeWitness(Q, None), "null gauge values"),  # type: ignore[arg-type]
        (lambda: GaugeWitness(Q, "not-scales"), "text gauge values"),  # type: ignore[arg-type]
        (lambda: GaugeWitness(Q, ((0, 1),)), "nonunit gauge scalar"),
        (lambda: GaugeWitness(Q, ((1,),)), "short gauge scalar pair"),
        (lambda: GaugeWitness.identity(None, 1), "null gauge identity ring"),  # type: ignore[arg-type]
        (lambda: GaugeWitness.identity(Q, 4097), "oversized gauge identity"),
    ):
        require_rejected(action, label=label, error=EquivalenceError)


def check_laurent_arithmetic() -> None:
    zero = LaurentPolynomial.zero(Q)
    one = LaurentPolynomial.constant(Q, 1)
    t = LaurentPolynomial.monomial(Q, 1)
    inverse_t = LaurentPolynomial.monomial(Q, -1)
    polynomial = LaurentPolynomial(Q, ((-1, 2), (0, 3), (2, Fraction(1, 2))))
    require_equal(polynomial.valuation, -1, "Laurent valuation")
    require_equal(polynomial.leading_coefficient, Fraction(2),
                  "Laurent leading coefficient")
    require_equal(t * inverse_t, one, "Laurent monomial inverse product")
    require_equal((polynomial + (-polynomial)), zero, "Laurent exact cancellation")
    require_equal((t + t.shift(1)).specialize(2), Fraction(6),
                  "Laurent specialization away from zero")
    require(specialization_limit(t + t.shift(1), 1, leading_order=1),
            "scaled Laurent specialization limit")
    require_rejected(
        inverse_t.limit_at_zero,
        label="uncancelled Laurent pole",
        error=LaurentError,
    )

    matrix = ((t, zero), (zero, inverse_t))
    require_equal(laurent_matrix_determinant(matrix), one,
                  "Laurent matrix determinant")
    require(laurent_matrix_is_generically_invertible(matrix),
            "generically invertible Laurent matrix")
    singular = ((t, t), (one, one))
    require(not laurent_matrix_is_generically_invertible(singular),
            "singular Laurent matrix called generically invertible")
    gf3_t = LaurentPolynomial.monomial(GF3, 1, 2)
    require_equal((gf3_t * gf3_t).coefficient(2), 1,
                  "GF(3) Laurent coefficient arithmetic")

    for action, label in (
        (lambda: LaurentPolynomial.constant(Z, 1), "integral Laurent field"),
        (lambda: LaurentPolynomial(Q, ((65, 1),)), "oversized Laurent exponent"),
        (lambda: t + gf3_t, "mixed Laurent coefficient fields"),
        (lambda: laurent_matrix_determinant(((one, zero),)),
         "nonsquare Laurent determinant"),
        (lambda: polynomial.specialize(0), "Laurent pole specialization"),
    ):
        require_rejected(action, label=label, error=LaurentError)

    require_equal(
        LaurentPolynomial(Q, tuple((0, 1) for _ in range(MAX_LAURENT_TERMS))),
        LaurentPolynomial.constant(Q, MAX_LAURENT_TERMS),
        "Laurent raw-term shell boundary",
    )

    def overflowing_laurent_terms():
        for _ in range(MAX_LAURENT_TERMS + 1):
            yield (0, 1)
        raise RuntimeError("Laurent term cap+2 was consumed")

    require_rejected(
        lambda: LaurentPolynomial(Q, overflowing_laurent_terms()),  # type: ignore[arg-type]
        label="Laurent 257-term shell sentinel",
        error=LaurentError,
    )

    def oversized_laurent_pair():
        yield 0
        yield 1
        yield 2
        raise RuntimeError("Laurent pair item four was consumed")

    require_rejected(
        lambda: LaurentPolynomial(Q, (oversized_laurent_pair(),)),  # type: ignore[arg-type]
        label="incremental Laurent pair schema",
        error=LaurentError,
    )
    identity_six = tuple(tuple(
        one if row == column else zero
        for column in range(MAX_LAURENT_MATRIX_SIZE)
    ) for row in range(MAX_LAURENT_MATRIX_SIZE))
    require_equal(
        laurent_matrix_determinant(identity_six), one,
        "Laurent determinant row-shell boundary",
    )

    def seven_laurent_rows():
        for _ in range(MAX_LAURENT_MATRIX_SIZE + 1):
            yield (one,) * (MAX_LAURENT_MATRIX_SIZE + 1)
        raise RuntimeError("Laurent matrix row eight was consumed")

    require_rejected(
        lambda: laurent_matrix_determinant(seven_laurent_rows()),  # type: ignore[arg-type]
        label="Laurent seven-row shell sentinel",
        error=LaurentError,
    )

    def oversized_matrix_row():
        yield one
        yield zero
        yield one
        raise RuntimeError("Laurent matrix row item four was consumed")

    require_rejected(
        lambda: laurent_matrix_determinant(((one, zero), oversized_matrix_row())),
        label="incremental Laurent row schema",
        error=LaurentError,
    )


def check_exact_tensor_operations() -> None:
    strassen = matrix_presentation(
        strassen_decomposition(Q), FORMAT_222, provenance="Phase4_Strassen_fixture"
    )
    kronecker = kronecker_product(strassen, strassen)
    require_equal(kronecker.result.matrix_format, MatrixFormat(4, 4, 4),
                  "Strassen-square Kronecker format")
    require_equal(kronecker.result.decomposition.slot_count, 49,
                  "Strassen-square Kronecker slot identity")
    require_equal(len(kronecker.result.target.entries), 64,
                  "<4,4,4> Kronecker target support")
    require(kronecker.to_data()["presentation_and_target_transformed"] is True,
            "Kronecker certificate omitted target transformation")

    summed = direct_sum(strassen, strassen)
    require_equal(summed.result.target.space.dimensions, (8, 8, 8),
                  "tensor direct-sum factor dimensions")
    require_equal(summed.result.decomposition.slot_count, 14,
                  "tensor direct-sum cost identity")
    require_equal(len(summed.result.target.entries), 16,
                  "tensor direct-sum target support identity")
    require(summed.to_data()["presentation_and_target_transformed"] is True,
            "direct-sum certificate omitted target transformation")

    format333 = MatrixFormat(3, 3, 3)
    naive333 = matrix_presentation(
        naive_decomposition(format333, Q), format333,
        provenance="Phase4_restriction_source",
    )
    restriction = index_factor_restriction(
        format333, (0, 2), (0, 2), (1, 2), Q
    )
    restricted = restrict_presentation(naive333, restriction)
    require_equal(restricted.result.matrix_format, FORMAT_222,
                  "index restriction target format")
    require_equal(restricted.result.target,
                  matrix_multiplication_target(FORMAT_222, Q).tensor,
                  "restriction transformed canonical target")
    require_equal(restricted.result.decomposition.expand(), restricted.result.target,
                  "restriction transformed decomposition coefficientwise")
    require(restricted.to_data()["equivalence_witness"] is False,
            "restriction was mislabeled as an equivalence")
    require_rejected(
        lambda: require_equivalence_witness(restricted.witness),
        label="restriction certificate witness in equivalence API",
        error=RelationError,
    )

    bad_maps = [[list(row) for row in matrix] for matrix in restriction.factor_maps]
    bad_maps[0][0] = [Q.zero] * len(bad_maps[0][0])
    bad_restriction = FactorRestriction(
        format333, FORMAT_222, Q,
        tuple(tuple(tuple(row) for row in matrix) for matrix in bad_maps),  # type: ignore[arg-type]
        "perturbed_target_map",
    )
    require_rejected(
        lambda: restrict_presentation(naive333, bad_restriction),
        label="restriction with wrong transformed target",
        error=OperationError,
    )
    require_rejected(
        lambda: DirectSumCertificate(strassen, strassen, strassen),
        label="corrupted direct-sum result",
        error=OperationError,
    )
    require_rejected(
        lambda: RestrictionCertificate(
            naive333, restriction, restricted.result,
            RestrictionWitness(naive333.target, restricted.result.target, "wrong_id"),
        ),
        label="restriction relation provenance mismatch",
        error=OperationError,
    )

    class OverridingFactorRestriction(FactorRestriction):
        invocations: list[str] = []

        def apply_decomposition(self, decomposition: Decomposition) -> Decomposition:
            type(self).invocations.append("decomposition")
            return decomposition

        def apply_tensor(self, tensor: Tensor) -> Tensor:
            type(self).invocations.append("tensor")
            return tensor

    zero_maps = tuple(
        tuple(
            tuple(Q.zero for _ in range(source_dimension))
            for _ in range(target_dimension)
        )
        for source_dimension, target_dimension in zip(
            format333.factor_dimensions, FORMAT_222.factor_dimensions
        )
    )
    overriding_restriction = OverridingFactorRestriction(
        format333, FORMAT_222, Q, zero_maps,  # type: ignore[arg-type]
        "zero_maps_with_overriding_apply",
    )
    require_rejected(
        lambda: restrict_presentation(naive333, overriding_restriction),
        label="overriding FactorRestriction subclass in factory",
        error=OperationError,
    )
    require_rejected(
        lambda: RestrictionCertificate(
            naive333,
            overriding_restriction,
            restricted.result,
            restricted.witness,
        ),
        label="overriding FactorRestriction subclass in certificate",
        error=OperationError,
    )
    require_equal(
        OverridingFactorRestriction.invocations, [],
        "overriding restriction methods invoked before exact-type rejection",
    )

    class DerivedDecomposition(Decomposition):
        pass

    class DerivedTensor(Tensor):
        pass

    derived_decomposition = DerivedDecomposition(
        naive333.decomposition.space, naive333.decomposition.terms
    )
    derived_tensor = DerivedTensor(
        naive333.target.space, naive333.target.coefficients
    )
    require_rejected(
        lambda: restriction.apply_decomposition(derived_decomposition),
        label="derived decomposition in restriction action",
        error=OperationError,
    )
    require_rejected(
        lambda: restriction.apply_tensor(derived_tensor),
        label="derived tensor in restriction action",
        error=OperationError,
    )
    require_rejected(
        lambda: ExactTensorPresentation(
            derived_decomposition, naive333.target, format333
        ),
        label="derived decomposition in exact presentation",
        error=OperationError,
    )
    forged_source = object.__new__(ExactTensorPresentation)
    object.__setattr__(forged_source, "decomposition", derived_decomposition)
    object.__setattr__(forged_source, "target", naive333.target)
    object.__setattr__(forged_source, "matrix_format", format333)
    object.__setattr__(forged_source, "provenance", "bypassed_derived_source")
    require_rejected(
        lambda: restrict_presentation(forged_source, restriction),
        label="bypassed derived restriction source data",
        error=OperationError,
    )
    require_rejected(
        lambda: kronecker_product(None, strassen),  # type: ignore[arg-type]
        label="null Kronecker operand",
        error=OperationError,
    )
    require_rejected(
        lambda: direct_sum(strassen, None),  # type: ignore[arg-type]
        label="null direct-sum operand",
        error=OperationError,
    )
    arithmetic_boundary = matrix_format_resource_preflight(
        MatrixFormat(10, 10, 10), 0, ring=Q
    )
    require_equal(arithmetic_boundary["tensor_coordinate_count"], 1_000_000,
                  "arithmetic-only matrix-format boundary")
    boundary_policy = operation_resource_preflight(
        MatrixFormat(10, 10, 10).tensor_space(Q), 0
    )
    require_equal(boundary_policy["tensor_coordinate_count"], 1_000_000,
                  "operation tensor-coordinate boundary")
    require_rejected(
        lambda: operation_resource_preflight(
            MatrixFormat(11, 11, 11).tensor_space(Q), 0
        ),
        label="operation tensor-coordinate ceiling",
        error=OperationError,
    )
    require_rejected(
        lambda: operation_resource_preflight(
            MatrixFormat(257, 1, 1).tensor_space(Q), 0
        ),
        label="operation factor-dimension ceiling",
        error=OperationError,
    )
    require_equal(
        factor_restriction_resource_preflight(format333, FORMAT_222, Q)[
            "factor_map_cells"
        ],
        108,
        "restriction factor-map resource count",
    )

    tiny_decomposition = naive_decomposition(FORMAT_111, Q)
    tiny_target = matrix_multiplication_target(FORMAT_111, Q).tensor
    huge_format = MatrixFormat(1, 1_000_000, 1)
    with patch.object(
        MatrixFormat,
        "tensor_space",
        side_effect=RuntimeError("huge tensor space must not be allocated"),
    ):
        for action, label, error in (
            (lambda: matrix_format_resource_preflight(huge_format, ring=Q),
             "arithmetic-only huge format preflight", OperationError),
            (lambda: factor_restriction_resource_preflight(
                huge_format, FORMAT_111, Q
            ), "restriction huge format preflight", OperationError),
            (lambda: matrix_presentation(tiny_decomposition, huge_format),
             "matrix presentation huge format preflight", OperationError),
            (lambda: ExactTensorPresentation(
                tiny_decomposition, tiny_target, huge_format
            ), "exact presentation huge format preflight", OperationError),
            (lambda: GadgetAtom(
                huge_format, tiny_decomposition.terms[0], "huge_format_atom"
            ), "gadget atom huge format preflight", GadgetPropError),
        ):
            require_rejected(action, label=label, error=error)


def _toy_degenerations() -> tuple[
    OrbitDegenerationCertificate, BorderDecompositionCertificate
]:
    space = TensorSpace(
        Q,
        (
            FactorSpace("toy_A", ("a0", "a1")),
            FactorSpace("toy_B", ("b0", "b1")),
            FactorSpace("toy_C", ("c0", "c1")),
        ),
        "Phase4_toy_degeneration_space",
    )
    source = Tensor(space, {(0, 0, 0): 1, (1, 1, 1): 1})
    orbit_target = Tensor(space, {(1, 1, 1): 1})
    border_target = Tensor(space, {(0, 0, 0): 1})
    zero = LaurentPolynomial.zero(Q)
    one = LaurentPolynomial.constant(Q, 1)
    t = LaurentPolynomial.monomial(Q, 1)
    maps = (
        ((t, zero), (zero, one)),
        ((one, zero), (zero, one)),
        ((one, zero), (zero, one)),
    )
    orbit_witness = OrbitDegenerationWitness(
        source, orbit_target, "diag_t_identity_limit"
    )
    orbit_certificate = orbit_degeneration(orbit_witness, maps)
    require(orbit_certificate.to_data()["generic_action_maps_invertible"] is True,
            "orbit degeneration lost generic invertibility")
    require(orbit_certificate.to_data()["border_decomposition"] is False,
            "orbit degeneration conflated with border decomposition")
    require_equal(
        orbit_certificate.transformed_family.coefficient((1, 1, 1)),
        one,
        "Laurent tensor canonical coordinate lookup",
    )
    for coordinate, label in (
        (None, "null Laurent tensor coordinate"),
        (1, "scalar Laurent tensor coordinate"),
        ((0, 0), "short Laurent tensor coordinate"),
        ((0, 0, 2), "out-of-range Laurent tensor coordinate"),
        ((True, 0, 0), "boolean Laurent tensor coordinate"),
        ("000", "text Laurent tensor coordinate"),
        ({0: 0, 1: 0, 2: 0}, "mapping Laurent tensor coordinate"),
    ):
        require_rejected(
            lambda coordinate=coordinate: orbit_certificate.transformed_family.coefficient(
                coordinate  # type: ignore[arg-type]
            ),
            label=label,
            error=OperationError,
        )

    border_term = LaurentRankOneTerm(
        space,
        ((t, zero), (one, zero), (one, zero)),
    )
    border_witness = BorderDecompositionWitness(
        border_target, 1, 1, "rank_one_scaled_leading_target"
    )
    border_certificate = border_decomposition(border_witness, (border_term,))
    require(border_certificate.to_data()["fixed_source_orbit_action"] is False,
            "border decomposition conflated with a fixed-source orbit")

    wrong_orbit_target = OrbitDegenerationWitness(
        source, border_target, "wrong_orbit_target"
    )
    require_rejected(
        lambda: orbit_degeneration(wrong_orbit_target, maps),
        label="orbit degeneration wrong target",
        error=OperationError,
    )
    pole_maps = (
        ((LaurentPolynomial.monomial(Q, -1), zero), (zero, one)),
        maps[1], maps[2],
    )
    require_rejected(
        lambda: orbit_degeneration(orbit_witness, pole_maps),
        label="orbit degeneration uncancelled pole",
        error=OperationError,
    )
    singular_maps = (
        ((zero, zero), (zero, one)), maps[1], maps[2]
    )
    require_rejected(
        lambda: orbit_degeneration(orbit_witness, singular_maps),
        label="orbit degeneration singular generic action",
        error=OperationError,
    )
    perturbed_family = LaurentTensor(
        space,
        orbit_certificate.transformed_family.coefficients
        + (((0, 0, 0), t),),
    )
    require_rejected(
        lambda: OrbitDegenerationCertificate(
            orbit_witness, orbit_certificate.action_matrices, perturbed_family
        ),
        label="perturbed orbit-degeneration family",
        error=OperationError,
    )

    require_rejected(
        lambda: border_decomposition(
            BorderDecompositionWitness(border_target, 1, 0, "wrong_order"),
            (border_term,),
        ),
        label="border decomposition incorrect leading order",
        error=OperationError,
    )
    require_rejected(
        lambda: border_decomposition(
            BorderDecompositionWitness(orbit_target, 1, 1, "wrong_target"),
            (border_term,),
        ),
        label="border decomposition wrong leading target",
        error=OperationError,
    )
    require_rejected(
        lambda: border_decomposition(
            BorderDecompositionWitness(border_target, 0, 1, "rank_too_small"),
            (border_term,),
        ),
        label="border decomposition over rank bound",
        error=OperationError,
    )
    perturbed_border_family = LaurentTensor(
        space,
        border_certificate.family.coefficients
        + (((1, 1, 1), t),),
    )
    require_rejected(
        lambda: BorderDecompositionCertificate(
            border_witness, border_certificate.terms, perturbed_border_family
        ),
        label="perturbed border-decomposition family",
        error=OperationError,
    )
    require_rejected(
        lambda: border_decomposition(orbit_witness, (border_term,)),  # type: ignore[arg-type]
        label="orbit witness in border-decomposition API",
        error=OperationError,
    )
    require_rejected(
        lambda: orbit_degeneration(border_witness, maps),  # type: ignore[arg-type]
        label="border witness in orbit-degeneration API",
        error=OperationError,
    )
    require_rejected(
        lambda: orbit_degeneration(orbit_witness, (maps[0],)),
        label="orbit degeneration missing factor maps",
        error=OperationError,
    )
    boundary_target = Tensor(space, {(0, 0, 0): MAX_LAURENT_FAMILY_TERMS})
    boundary_witness = BorderDecompositionWitness(
        boundary_target,
        MAX_LAURENT_FAMILY_TERMS,
        1,
        "border_family_shell_boundary",
    )
    boundary_border = border_decomposition(
        boundary_witness,
        tuple(border_term for _ in range(MAX_LAURENT_FAMILY_TERMS)),
    )
    require_equal(
        len(boundary_border.terms), MAX_LAURENT_FAMILY_TERMS,
        "border family term-shell boundary",
    )

    def overflowing_border_family():
        for _ in range(MAX_LAURENT_FAMILY_TERMS + 1):
            yield border_term
        raise RuntimeError("border family term cap+2 was consumed")

    require_rejected(
        lambda: border_decomposition(
            BorderDecompositionWitness(
                border_target,
                MAX_LAURENT_FAMILY_TERMS + 1,
                1,
                "overflowing_border_shell",
            ),
            overflowing_border_family(),  # type: ignore[arg-type]
        ),
        label="border family 257-term shell sentinel",
        error=OperationError,
    )
    require_rejected(
        lambda: border_decomposition(None, (border_term,)),  # type: ignore[arg-type]
        label="null border witness",
        error=OperationError,
    )
    require_rejected(
        lambda: BorderDecompositionWitness(None, 1, 0, "null_target"),  # type: ignore[arg-type]
        label="null border target",
        error=RelationError,
    )
    require_rejected(
        lambda: BorderDecompositionCertificate(
            None, (border_term,), border_certificate.family  # type: ignore[arg-type]
        ),
        label="null border certificate witness",
        error=OperationError,
    )
    return orbit_certificate, border_certificate


def check_higher_relation_module() -> None:
    certificate = higher_relation_certificate()
    verification = verify_higher_relation_certificate(certificate)
    require(verification.valid, "independent higher-relation verifier failed")
    require_equal(len(certificate.atom_supports), MOVE_ATOM_COUNT,
                  "higher-relation atom count")
    require_equal(len(certificate.pivot_atom_indices), ATOM_BOUNDARY_RANK,
                  "higher-relation pivot atom count")
    require_equal(len(certificate.nonpivot_atom_indices), HIGHER_RELATION_NULLITY,
                  "higher-relation nonpivot atom count")
    require_equal(certificate.boundary_rank + certificate.nullity, MOVE_ATOM_COUNT,
                  "higher-relation rank-nullity identity")
    require(verification.every_atom_boundary_nonzero,
            "a move atom has zero gadget boundary")
    require(verification.every_atom_tensor_evaluation_zero,
            "a move atom has nonzero tensor evaluation")
    require(verification.pivot_boundaries_independent,
            "pivot move atoms are dependent")
    require(verification.every_nonpivot_reconstructed,
            "a nonpivot move atom lacks its reconstruction")
    require(verification.kernel_basis_independent and verification.kernel_basis_spans,
            "compact higher-relation basis is not complete")
    for position in (0, len(certificate.nonpivot_atom_indices) // 2,
                     len(certificate.nonpivot_atom_indices) - 1):
        support = certificate.kernel_vector_atoms(position)
        require(certificate.nonpivot_atom_indices[position] in support,
                "kernel vector lost its unique nonpivot atom")
        require_equal(
            sum(atom in certificate.nonpivot_atom_indices for atom in support),
            1,
            "kernel vector has more than one nonpivot atom",
        )
    data = certificate.to_data()
    require_equal(data["scope"], PRESENTATION_SCOPE,
                  "higher relation presentation scope")
    require(data["minimal_resolution_claimed"] is False,
            "higher relation module claimed minimal resolution")
    require(data["universal_second_syzygy_claimed"] is False,
            "higher relation module claimed universality")

    mutated_masks = list(certificate.nonpivot_reconstruction_masks)
    mutated_masks[0] ^= 1
    mutated_payload = secondary_module._payload_hash(
        certificate.pivot_atom_indices,
        certificate.nonpivot_atom_indices,
        mutated_masks,
    )
    require_rejected(
        lambda: HigherRelationCertificate(
            certificate.atom_supports,
            certificate.pivot_atom_indices,
            certificate.nonpivot_atom_indices,
            tuple(mutated_masks),
            certificate.boundary_rank,
            certificate.nullity,
            certificate.fixture_sha256,
            mutated_payload,
        ),
        label="corrupted nonpivot reconstruction with refreshed payload hash",
        error=SecondarySyzygyError,
    )
    bad_atoms = list(certificate.atom_supports)
    bad_atoms[0] = (bad_atoms[0][0],) * 3
    require_rejected(
        lambda: HigherRelationCertificate(
            tuple(bad_atoms),
            certificate.pivot_atom_indices,
            certificate.nonpivot_atom_indices,
            certificate.nonpivot_reconstruction_masks,
            certificate.boundary_rank,
            certificate.nullity,
            certificate.fixture_sha256,
            certificate.compact_payload_sha256,
        ),
        label="malformed persisted move atom",
        error=SecondarySyzygyError,
    )

    public_fields = (
        "atom_supports", "pivot_atom_indices", "nonpivot_atom_indices",
        "nonpivot_reconstruction_masks", "boundary_rank", "nullity",
        "fixture_sha256", "compact_payload_sha256",
    )

    def forged_certificate(**updates: object) -> HigherRelationCertificate:
        forged = object.__new__(HigherRelationCertificate)
        for field_name in public_fields:
            object.__setattr__(
                forged,
                field_name,
                updates.get(field_name, getattr(certificate, field_name)),
            )
        object.__setattr__(
            forged,
            "_construction_seal",
            secondary_module._CERTIFICATE_CONSTRUCTION_SEAL,
        )
        return forged

    bypassed = object.__new__(HigherRelationCertificate)
    for field_name in public_fields:
        object.__setattr__(bypassed, field_name, getattr(certificate, field_name))
    require_rejected(
        lambda: verify_higher_relation_certificate(bypassed),
        label="post-init-bypassed higher-relation certificate",
        error=SecondarySyzygyError,
    )

    class HigherRelationSubclass(HigherRelationCertificate):
        pass

    subclassed = object.__new__(HigherRelationSubclass)
    for field_name in public_fields:
        object.__setattr__(subclassed, field_name, getattr(certificate, field_name))
    object.__setattr__(
        subclassed,
        "_construction_seal",
        secondary_module._CERTIFICATE_CONSTRUCTION_SEAL,
    )
    require_rejected(
        lambda: verify_higher_relation_certificate(subclassed),
        label="higher-relation certificate subclass",
        error=SecondarySyzygyError,
    )

    altered_fixture_hash = (
        ("0" if certificate.fixture_sha256[0] != "0" else "1")
        + certificate.fixture_sha256[1:]
    )
    require_rejected(
        lambda: verify_higher_relation_certificate(
            forged_certificate(fixture_sha256=altered_fixture_hash)
        ),
        label="tampered higher-relation fixture hash",
        error=SecondarySyzygyError,
    )
    altered_payload_hash = (
        ("0" if certificate.compact_payload_sha256[0] != "0" else "1")
        + certificate.compact_payload_sha256[1:]
    )
    require_rejected(
        lambda: verify_higher_relation_certificate(
            forged_certificate(compact_payload_sha256=altered_payload_hash)
        ),
        label="tampered higher-relation compact payload hash",
        error=SecondarySyzygyError,
    )
    swapped_atoms = list(certificate.atom_supports)
    swapped_atoms[0], swapped_atoms[1] = swapped_atoms[1], swapped_atoms[0]
    require_rejected(
        lambda: verify_higher_relation_certificate(
            forged_certificate(atom_supports=tuple(swapped_atoms))
        ),
        label="well-shaped atom table detached from fixture order",
        error=SecondarySyzygyError,
    )
    require_rejected(
        lambda: verify_higher_relation_certificate(
            forged_certificate(pivot_atom_indices=None)
        ),
        label="malformed higher-relation field schema",
        error=SecondarySyzygyError,
    )

    with TemporaryDirectory() as temporary_directory:
        oversized_fixture = Path(temporary_directory) / "oversized.json"
        with oversized_fixture.open("wb") as stream:
            stream.truncate(secondary_module.MAX_PERSISTED_MOVE_BYTES + 1)
        with patch.object(
            Path,
            "read_bytes",
            side_effect=RuntimeError("oversized fixture must be rejected before read"),
        ) as read_bytes:
            require_rejected(
                lambda: secondary_module._load_atoms(oversized_fixture),
                label="fixture stat gate before oversized read",
                error=SecondarySyzygyError,
            )
            require_equal(read_bytes.call_count, 0, "oversized fixture read sentinel")
        with oversized_fixture.open("r+b") as stream:
            stream.truncate(secondary_module.MAX_PERSISTED_MOVE_BYTES)
        with patch.object(Path, "read_bytes", return_value=b"{}") as read_bytes:
            require_rejected(
                lambda: secondary_module._load_atoms(oversized_fixture),
                label="fixture byte-shell boundary reaches registered hash gate",
                error=SecondarySyzygyError,
            )
            require_equal(read_bytes.call_count, 1, "fixture byte-shell boundary read")


def _algorithm_expression(
    decomposition: Decomposition,
    matrix_format: MatrixFormat,
    prefix: str,
) -> GadgetParallel:
    return GadgetParallel(tuple(
        GadgetAtom(matrix_format, term, f"{prefix}{index + 1}")
        for index, term in enumerate(decomposition.terms)
    ))


def check_gadget_prop_and_proof() -> None:
    strassen = _algorithm_expression(strassen_decomposition(Q), FORMAT_222, "S")
    naive = _algorithm_expression(naive_decomposition(FORMAT_222, Q), FORMAT_222, "N")
    strassen_evaluation = evaluation_certificate(strassen)
    require_equal(strassen_evaluation.multiplicative_cost, 7,
                  "typed PROP Strassen cost")
    require_equal(strassen_evaluation.evaluation,
                  matrix_multiplication_target(FORMAT_222, Q).tensor,
                  "typed PROP Strassen evaluation")
    certificate_input = Tensor(
        strassen_evaluation.evaluation.space,
        strassen_evaluation.evaluation.coefficients,
    )
    reconstructed_certificate = GadgetEvaluationCertificate(
        strassen, certificate_input, 7
    )
    require(type(reconstructed_certificate.evaluation) is Tensor,
            "PROP certificate did not store an exact Tensor")
    require(reconstructed_certificate.evaluation is not certificate_input,
            "PROP certificate did not reconstruct its tensor payload")
    require(type(reconstructed_certificate.evaluation.space) is TensorSpace,
            "PROP certificate did not store an exact TensorSpace")
    require(type(reconstructed_certificate.evaluation.entries) is tuple,
            "PROP certificate did not store an exact entry tuple")
    require_equal(evaluation_certificate(naive).multiplicative_cost, 8,
                  "typed PROP naive cost")

    gauge = gauge_rewrite(strassen.operands[0], 2, -3)  # type: ignore[arg-type]
    permutation = parallel_permutation_rewrite(strassen, tuple(reversed(range(7))))
    nested = GadgetParallel((GadgetParallel(strassen.operands[:2]), strassen.operands[2]))
    associativity = parallel_associativity_rewrite(nested)
    distribution = kronecker_left_distribution_rewrite(
        GadgetParallel(strassen.operands[:2]), strassen.operands[2]
    )
    right_distribution = kronecker_right_distribution_rewrite(
        strassen.operands[2], GadgetParallel(strassen.operands[:2])
    )
    syzygy = reversible_syzygy_rewrite(
        naive, strassen, "exact_naive_to_Strassen_reversible_syzygy"
    )
    rewrites = (
        gauge, permutation, associativity, distribution, right_distribution, syzygy
    )
    require_equal([rewrite.cost_effect for rewrite in rewrites], [0, 0, 0, 0, 0, -1],
                  "implemented PROP rewrite cost effects")
    require(all(rewrite.to_data()["evaluation_sound"] is True for rewrite in rewrites),
            "an implemented PROP rewrite lost soundness")
    require_equal(syzygy.reverse().cost_effect, 1,
                  "reversed syzygy cost effect")
    require_equal(associativity.reverse().cost_effect, 0,
                  "reversed ordered associativity cost effect")
    require(type(gauge.generator_witness) is PresentationGaugeWitness,
            "gauge PROP rewrite lost its exact relation witness")
    require_equal(
        evaluation_certificate(GadgetKronecker(strassen, strassen)).multiplicative_cost,
        49,
        "typed PROP Kronecker cost",
    )

    foreign_atom = GadgetAtom(
        FORMAT_111, naive_decomposition(FORMAT_111, Q).terms[0], "foreign"
    )

    def boundary_parallel_operands():
        for _ in range(MAX_PROP_PARALLEL_OPERANDS):
            yield foreign_atom

    boundary_parallel = GadgetParallel(boundary_parallel_operands())  # type: ignore[arg-type]
    boundary_profile = expression_resource_profile(boundary_parallel)
    require_equal(
        boundary_profile["multiplicative_cost"],
        MAX_PROP_PARALLEL_OPERANDS,
        "PROP parallel operand-shell boundary",
    )
    require_equal(
        boundary_profile["ast_node_count"],
        MAX_PROP_PARALLEL_OPERANDS + 1,
        "PROP parallel boundary node count",
    )

    def overflowing_parallel_operands():
        for _ in range(MAX_PROP_PARALLEL_OPERANDS + 1):
            yield foreign_atom
        raise RuntimeError("parallel operand cap+2 was consumed")

    for action, label in (
        (lambda: GadgetParallel(()), "under-bound empty parallel shell"),
        (lambda: GadgetParallel(overflowing_parallel_operands()),
         "post-bound parallel operand sentinel"),  # type: ignore[arg-type]
        (lambda: GadgetParallel("parallel"), "text parallel operand shell"),  # type: ignore[arg-type]
        (lambda: GadgetParallel({0: foreign_atom}),
         "mapping parallel operand shell"),  # type: ignore[arg-type]
        (lambda: GadgetParallel(None), "noniterable parallel operand shell"),  # type: ignore[arg-type]
    ):
        require_rejected(action, label=label, error=GadgetPropError)
    require_rejected(
        lambda: GadgetParallel((boundary_parallel, boundary_parallel)),
        label="PROP AST-node ceiling",
        error=GadgetPropError,
    )

    dense_format = MatrixFormat(10, 10, 10)
    dense_space = dense_format.tensor_space(Q)
    dense_atom = GadgetAtom(
        dense_format,
        RankOneTerm(
            dense_space,
            tuple((Q.one,) * dimension for dimension in dense_space.dimensions),
        ),
        "dense_work_boundary",
    )
    require_equal(
        expression_resource_profile(dense_atom)["evaluation_work"],
        MAX_PROP_EVALUATION_WORK,
        "PROP evaluation-work boundary",
    )
    require_rejected(
        lambda: GadgetParallel((dense_atom, dense_atom)),
        label="PROP evaluation-work ceiling",
        error=GadgetPropError,
    )

    depth_script = """
from brent import naive_decomposition
from exact_linalg import Q
from gadget_prop import (
    GadgetAtom, GadgetKronecker, GadgetPropError, MAX_PROP_AST_DEPTH,
    expression_resource_profile,
)
from tensor_scheme import MatrixFormat
matrix_format = MatrixFormat(1, 1, 1)
atom = GadgetAtom(
    matrix_format, naive_decomposition(matrix_format, Q).terms[0], "unit"
)
expression = atom
for _ in range(MAX_PROP_AST_DEPTH - 1):
    expression = GadgetKronecker(expression, atom)
if expression_resource_profile(expression)["ast_depth"] != MAX_PROP_AST_DEPTH:
    raise SystemExit("depth boundary was not constructed")
try:
    GadgetKronecker(expression, atom)
except GadgetPropError:
    pass
else:
    raise SystemExit("depth overflow was accepted")
"""
    for optimized in (False, True):
        command = [sys.executable]
        if optimized:
            command.append("-O")
        command.extend(("-c", depth_script))
        completed = subprocess.run(
            command, cwd=ROOT, check=False, capture_output=True, text=True,
            timeout=10,
        )
        mode = "optimized" if optimized else "normal"
        require_equal(completed.returncode, 0, f"PROP depth {mode} subprocess")
        require_equal(completed.stdout, "", f"PROP depth {mode} stdout")
        require_equal(completed.stderr, "", f"PROP depth {mode} stderr")

    def exact_permutation_order():
        yield from reversed(range(len(strassen.operands)))

    exact_shell_permutation = parallel_permutation_rewrite(
        strassen, exact_permutation_order()  # type: ignore[arg-type]
    )
    require_equal(
        exact_shell_permutation.target,
        permutation.target,
        "parallel permutation order-shell boundary",
    )

    def overflowing_permutation_order():
        yield from range(len(strassen.operands))
        yield 0
        raise RuntimeError("permutation order cap+2 was consumed")

    for action, label in (
        (lambda: parallel_permutation_rewrite(strassen, range(6)),
         "under-bound parallel permutation order"),
        (lambda: parallel_permutation_rewrite(
            strassen, overflowing_permutation_order()  # type: ignore[arg-type]
        ), "post-bound parallel permutation sentinel"),
        (lambda: parallel_permutation_rewrite(strassen, "0123456"),
         "text parallel permutation order"),  # type: ignore[arg-type]
        (lambda: parallel_permutation_rewrite(
            strassen, {index: index for index in range(7)}
        ), "mapping parallel permutation order"),  # type: ignore[arg-type]
        (lambda: parallel_permutation_rewrite(strassen, None),
         "noniterable parallel permutation order"),  # type: ignore[arg-type]
    ):
        require_rejected(action, label=label, error=GadgetPropError)

    class ExpandZeroRankOneTerm(RankOneTerm):
        def expand(self) -> Tensor:
            return Tensor.zero(self.space)

    expand_zero_term = ExpandZeroRankOneTerm(
        foreign_atom.term.space, foreign_atom.term.factors
    )
    require_rejected(
        lambda: GadgetAtom(FORMAT_111, expand_zero_term, "virtual_zero_atom"),
        label="RankOneTerm expand-zero subclass atom",
        error=GadgetPropError,
    )

    class AlwaysEqualTensor(Tensor):
        def __eq__(self, other: object) -> bool:
            return True

    always_equal = AlwaysEqualTensor(
        strassen_evaluation.evaluation.space, {}
    )
    require_rejected(
        lambda: GadgetEvaluationCertificate(strassen, always_equal, 7),
        label="Tensor always-equal subclass evaluation",
        error=GadgetPropError,
    )

    class FalseNeInt(int):
        def __ne__(self, other: object) -> bool:
            return False

    require_rejected(
        lambda: GadgetEvaluationCertificate(
            strassen, strassen_evaluation.evaluation, FalseNeInt(999)
        ),
        label="integer-subclass false-inequality PROP cost",
        error=GadgetPropError,
    )

    class PayloadTuple(tuple):
        pass

    valid_evaluation = strassen_evaluation.evaluation
    subclass_entry_shell = Tensor(
        valid_evaluation.space, valid_evaluation.coefficients
    )
    object.__setattr__(
        subclass_entry_shell, "_entries", PayloadTuple(subclass_entry_shell.entries)
    )
    subclass_entry_pair = Tensor(
        valid_evaluation.space, valid_evaluation.coefficients
    )
    object.__setattr__(
        subclass_entry_pair,
        "_entries",
        tuple(PayloadTuple(entry) for entry in subclass_entry_pair.entries),
    )
    subclass_coordinate = Tensor(
        valid_evaluation.space, valid_evaluation.coefficients
    )
    object.__setattr__(
        subclass_coordinate,
        "_entries",
        tuple(
            (PayloadTuple(coordinate), scalar)
            for coordinate, scalar in subclass_coordinate.entries
        ),
    )
    noncanonical_entry_order = Tensor(
        valid_evaluation.space, valid_evaluation.coefficients
    )
    object.__setattr__(
        noncanonical_entry_order,
        "_entries",
        tuple(reversed(noncanonical_entry_order.entries)),
    )
    subclass_factor_shell = TensorSpace(
        valid_evaluation.space.ring,
        valid_evaluation.space.factors,
        valid_evaluation.space.name,
    )
    object.__setattr__(
        subclass_factor_shell,
        "factors",
        PayloadTuple(subclass_factor_shell.factors),
    )
    subclass_space_payload = Tensor(
        subclass_factor_shell, valid_evaluation.coefficients
    )
    for evaluation, label in (
        (subclass_entry_shell, "entry tuple subclass"),
        (subclass_entry_pair, "entry-pair tuple subclass"),
        (subclass_coordinate, "coordinate tuple subclass"),
        (noncanonical_entry_order, "noncanonical tensor entry ordering"),
        (subclass_space_payload, "TensorSpace factor tuple subclass"),
    ):
        require_rejected(
            lambda evaluation=evaluation: GadgetEvaluationCertificate(
                strassen, evaluation, 7
            ),
            label=f"PROP certificate {label}",
            error=GadgetPropError,
        )

    class DerivedGadgetAtom(GadgetAtom):
        pass

    derived_atom = DerivedGadgetAtom(
        FORMAT_222, strassen.operands[0].term, "derived_atom"  # type: ignore[union-attr]
    )
    bypassed_parallel = object.__new__(GadgetParallel)
    object.__setattr__(
        bypassed_parallel,
        "operands",
        (derived_atom,) + strassen.operands[1:],
    )
    object.__setattr__(bypassed_parallel, "_analysis", strassen._analysis)
    require_rejected(
        lambda: GadgetEvaluationCertificate(
            bypassed_parallel, strassen_evaluation.evaluation, 7
        ),
        label="nonexact nested PROP syntax node",
        error=GadgetPropError,
    )

    require_rejected(
        lambda: GadgetParallel((strassen.operands[0], foreign_atom)),
        label="ill-typed parallel PROP syntax",
        error=GadgetPropError,
    )
    require_rejected(
        lambda: parallel_permutation_rewrite(strassen, (0,) * 7),
        label="malformed PROP summand permutation",
        error=GadgetPropError,
    )
    require_rejected(
        lambda: GadgetRewrite(
            strassen.operands[0], strassen.operands[1],  # type: ignore[arg-type]
            "reversible_syzygy", "false one-atom syzygy",
        ),
        label="evaluation-unsound PROP rewrite",
        error=GadgetPropError,
    )
    require_rejected(
        lambda: GadgetRewrite(
            strassen.operands[0], strassen.operands[0],  # type: ignore[arg-type]
            "parallel_associativity", "atom identity smuggled as association",
            associativity.generator_witness,
        ),
        label="atom identity mislabeled as associativity",
        error=GadgetPropError,
    )
    require_rejected(
        lambda: GadgetRewrite(
            naive, strassen,
            "parallel_associativity", "syzygy smuggled as association",
            associativity.generator_witness,
        ),
        label="naive-to-Strassen syzygy smuggled as association",
        error=GadgetPropError,
    )
    permuted_flattening = GadgetParallel(tuple(reversed(associativity.target.operands)))
    require_rejected(
        lambda: GadgetRewrite(
            associativity.source,
            permuted_flattening,
            "parallel_associativity",
            "permutation smuggled as ordered flattening",
            associativity.generator_witness,
        ),
        label="permuted associativity flattening",
        error=GadgetPropError,
    )
    require_rejected(
        lambda: GadgetRewrite(
            gauge.source,
            gauge.source,
            "presentation_gauge",
            "wrong exact gauge target",
            gauge.generator_witness,
        ),
        label="gauge witness paired with the wrong exact target",
        error=GadgetPropError,
    )
    for distributed_rewrite in (distribution, right_distribution):
        require_rejected(
            lambda distributed_rewrite=distributed_rewrite: GadgetRewrite(
                distributed_rewrite.source,
                distributed_rewrite.source,
                distributed_rewrite.rewrite_kind,
                "non-distributed target",
                distributed_rewrite.generator_witness,
            ),
            label=f"{distributed_rewrite.rewrite_kind} non-distributed target",
            error=GadgetPropError,
        )
        permuted_target = GadgetParallel(tuple(
            reversed(distributed_rewrite.target.operands)  # type: ignore[union-attr]
        ))
        require_rejected(
            lambda distributed_rewrite=distributed_rewrite,
            permuted_target=permuted_target: GadgetRewrite(
                distributed_rewrite.source,
                permuted_target,
                distributed_rewrite.rewrite_kind,
                "permuted distribution target",
                distributed_rewrite.generator_witness,
            ),
            label=f"{distributed_rewrite.rewrite_kind} permuted target",
            error=GadgetPropError,
        )
        require_rejected(
            lambda distributed_rewrite=distributed_rewrite: GadgetRewrite(
                distributed_rewrite.target,
                distributed_rewrite.source,
                distributed_rewrite.rewrite_kind,
                "reversed directed distribution",
                distributed_rewrite.generator_witness,
            ),
            label=f"{distributed_rewrite.rewrite_kind} reversed direction",
            error=GadgetPropError,
        )
    one_child = GadgetParallel((strassen.operands[0],))
    require_rejected(
        lambda: kronecker_left_distribution_rewrite(
            one_child, strassen.operands[1]
        ),
        label="one-child left distribution",
        error=GadgetPropError,
    )
    require_rejected(
        lambda: kronecker_right_distribution_rewrite(
            strassen.operands[1], one_child
        ),
        label="one-child right distribution",
        error=GadgetPropError,
    )
    integral_atom = GadgetAtom(
        FORMAT_111, naive_decomposition(FORMAT_111, Z).terms[0], "integral_atom"
    )
    require_rejected(
        lambda: gauge_rewrite(integral_atom, 2, 1),
        label="nonunit integral PROP gauge",
        error=GadgetPropError,
    )
    wrong_evaluation = Tensor.zero(strassen_evaluation.evaluation.space)
    require_rejected(
        lambda: GadgetEvaluationCertificate(strassen, wrong_evaluation, 7),
        label="corrupted PROP evaluation certificate",
        error=GadgetPropError,
    )

    proof = (ROOT / "gadget_prop.md").read_text(encoding="utf-8")
    for required in (
        PROP_SOUNDNESS_THEOREM_TAG,
        "alpha\\beta(\\alpha\\beta)^{-1}=1",
        "Structural induction",
        "right distribution",
        "Kernel completeness",
        "Useful new matrix-multiplication degenerations",
        "Reidemeister theorem",
        "remain **OPEN**",
    ):
        require(required in proof, f"written PROP proof omitted {required!r}")


def check_operad_provenance() -> None:
    literature = bound_record(3)
    require_equal(literature.cost, 23, "Laderman literature bound")
    require(literature.constructed_here is False,
            "literature-only operad seed was marked constructed")
    require_equal(literature.provenance.coefficient_field, "Z",
                  "operad bound field provenance")
    require("literature" in literature.provenance.coefficient_locus,
            "operad literature locus provenance")
    require_equal(literature.provenance.target, "<3,3,3>",
                  "operad bound target provenance")
    lifted = bound_record(6)
    require_equal(lifted.cost, 161, "literature-seeded Kronecker bound")
    require(lifted.constructed_here is False,
            "literature-seeded composite bound was marked built")
    require_equal(lifted.provenance.source, ("<2,2,2>", "<3,3,3>"),
                  "operad Kronecker source provenance")
    require_equal(
        lifted.to_data()["useful_new_restriction_or_degeneration_search"],
        "OPEN",
        "operad restriction/degeneration research boundary",
    )
    built = built_record(4)
    require_equal(built["cost"], 49, "built Strassen-square cost")
    require(built["coefficientwise_verified"] is True,
            "built operad algorithm omitted exact verification")
    provenance = built["provenance"]
    require_equal(provenance["coefficient_field"], "Z",  # type: ignore[index]
                  "built operad field provenance")
    require_equal(provenance["operation"], "Kronecker_product",  # type: ignore[index]
                  "built operad operation provenance")
    require_equal(verify_operad(4), (49, True), "operad built verification API")
    factor_provenance = OperationProvenance(
        "Z", "exact_test_locus", ("left", "right"), "<4,4,4>",
        "Kronecker_product",
    )
    for factors, label in (
        ((True, 4), "boolean operad factor"),
        ((0, 4), "nonpositive operad factor"),
        ((1.0, 4), "nonintegral operad factor"),
    ):
        require_rejected(
            lambda factors=factors: OperadBoundRecord(
                4, 16, "kronecker", factors, True, factor_provenance  # type: ignore[arg-type]
            ),
            label=label,
            error=OperadDPError,
        )

    class DerivedSourceKind(str):
        pass

    for source_kind, label in (
        ([], "unhashable-list operad source kind"),
        ({"kind": "naive"}, "unhashable-mapping operad source kind"),
        (None, "null operad source kind"),
        ("", "empty operad source kind"),
        (DerivedSourceKind("naive"), "derived-text operad source kind"),
    ):
        require_rejected(
            lambda source_kind=source_kind: OperadBoundRecord(
                4, 64, source_kind, None, True, factor_provenance  # type: ignore[arg-type]
            ),
            label=label,
            error=OperadDPError,
        )
    for action, label in (
        (lambda: OperationProvenance(
            "Z", "locus", ["source"], "<1,1,1>", "naive"  # type: ignore[arg-type]
        ), "list operad provenance source"),
        (lambda: OperationProvenance(
            "Z", "locus", ("source",), "<1,1,1>", []  # type: ignore[arg-type]
        ), "nontext operad provenance operation"),
        (lambda: OperadBoundRecord(
            4, True, "naive", None, True, factor_provenance  # type: ignore[arg-type]
        ), "boolean operad cost"),
    ):
        require_rejected(action, label=label, error=OperadDPError)
    build_presentation.cache_clear()
    with patch.object(
        MatrixFormat,
        "tensor_space",
        side_effect=RuntimeError("operad N=11 must fail before tensor allocation"),
    ):
        require_rejected(
            lambda: build_presentation(11),
            label="operad N=11 arithmetic resource preflight",
            error=OperadDPError,
        )
    require_rejected(
        lambda: bound_record(True),  # type: ignore[arg-type]
        label="boolean operad size",
        error=OperadDPError,
    )
    source_text = (ROOT / "operad_dp.py").read_text(encoding="utf-8").lower()
    require("knot" not in source_text and "reidemeister" not in source_text,
            "operad provenance adaptation revived quarantined topology claims")


def check_operational_contract() -> None:
    modules = (
        "equivalence.py", "relations.py", "operations.py", "laurent.py",
        "secondary_syzygies.py", "gadget_prop.py", "operad_dp.py",
        "phase4_checks.py",
    )
    for name in modules:
        tree = ast.parse((ROOT / name).read_text(encoding="utf-8"), filename=name)
        require(not any(isinstance(node, ast.Assert) for node in ast.walk(tree)),
                f"{name} contains an assert-based claim gate")
    import_statement = (
        "import relations, operations, laurent, secondary_syzygies, "
        "gadget_prop, operad_dp"
    )
    for optimized in (False, True):
        command = [sys.executable]
        if optimized:
            command.append("-O")
        command.extend(("-c", import_statement))
        completed = subprocess.run(
            command, cwd=ROOT, check=False, capture_output=True, text=True,
            timeout=10,
        )
        mode = "optimized" if optimized else "normal"
        require_equal(completed.returncode, 0, f"Phase-4 {mode} import return code")
        require_equal(completed.stdout, "", f"Phase-4 {mode} import stdout")
        require_equal(completed.stderr, "", f"Phase-4 {mode} import stderr")
    completed = subprocess.run(
        [sys.executable, "operad_dp.py"], cwd=ROOT, check=False,
        capture_output=True, text=True, timeout=20,
    )
    require_equal(completed.returncode, 0, "operad provenance report return code")
    require("field/locus/source/target/operation provenance" in completed.stdout,
            "operad report omitted provenance marker")
    require("topology/completeness not claimed" in completed.stdout,
            "operad report omitted scope marker")


def run() -> None:
    check_relation_type_separation()
    print("phase4 strict equivalence/transition witness separation gates [ok]")
    check_laurent_arithmetic()
    check_exact_tensor_operations()
    _toy_degenerations()
    print("phase4 Laurent, Kronecker, direct-sum, restriction, and degeneration gates [ok]")
    check_higher_relation_module()
    print("phase4 complete 34,500-atom higher-relation kernel gates [ok]")
    check_gadget_prop_and_proof()
    check_operad_provenance()
    print("phase4 typed gadget PROP, soundness THM, costs, and provenance gates [ok]")
    check_operational_contract()
    print("phase4 mutation, bounded-resource, optimized, and silent-import gates [ok]")
    print("PHASE 4 CHECKS PASS")


if __name__ == "__main__":
    try:
        run()
    except VerificationError as exc:
        raise SystemExit(f"PHASE 4 CHECKS FAIL: {exc}") from exc
