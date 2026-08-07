#!/usr/bin/env python3
"""Optimization-safe gates for the finite Phase-5 ENG/EXP instruments."""

from __future__ import annotations

import ast
from dataclasses import fields, replace
from fractions import Fraction
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

from brent import matrix_multiplication_target, strassen_decomposition
from equivalence import GaugeWitness, SandwichWitness
from exact_linalg import BaseRing, Q, Z
from intrinsic import ColoredMatroidTriple, FactorMatroid
from operations import (
    ExactTensorPresentation,
    FactorRestriction,
    RestrictionCertificate,
    index_factor_restriction,
    matrix_presentation,
)
from realization import ProjectiveChart
from relations import (
    IsotropyEquivalenceWitness,
    PresentationGaugeWitness,
    RestrictionWitness,
)
from substitution_checker import (
    SubstitutionError,
    SubstitutionStepCertificate,
    encode_substitution_step,
    verify_substitution_step,
)
from support_filtration import (
    FiltrationInconclusive,
    SupportFiltrationError,
    SupportFiltrationRecord,
    support_filtration_query,
    verify_support_filtration_record,
)
from tensor_scheme import (
    AnalysisContext,
    Decomposition,
    MatrixFormat,
    RankOneTerm,
    Tensor,
)
from u2_classification import (
    BrentScalarCompatibilityCertificate,
    ClassificationError,
    ClassificationCoverage,
    FactorMatroidCaseRecord,
    FactorMatroidEnumerationCertificate,
    FirstOrderRigidityRecord,
    MAX_CLASSIFICATION_METADATA_LENGTH,
    MAX_U2_CASES,
    RealizationCircuitEquation,
    RealizationEquationCertificate,
    ResidualEquivalenceCertificate,
    classification_coverage,
    encode_brent_scalar_compatibility,
    encode_factor_matroid_case,
    encode_factor_matroid_enumeration,
    encode_realization_equations,
    encode_residual_equivalence,
    strassen_first_order_rigidity_record,
    verify_brent_scalar_compatibility,
    verify_factor_matroid_case,
    verify_factor_matroid_enumeration,
    verify_realization_equations,
    verify_residual_equivalence,
    verify_strassen_first_order_rigidity,
)
from u2_lower_bound import (
    BrentPolynomialConstraint,
    LowerBoundCoverage,
    LowerBoundError,
    U2ConstraintAssignment,
    U2ConstraintSystem,
    encode_u2_constraint_system,
    lower_bound_coverage,
    verify_u2_constraint_assignment,
    verify_u2_constraint_system,
)
from verification import VerificationError, require, require_rejected


ROOT = Path(__file__).resolve().parent
FORMAT_222 = MatrixFormat(2, 2, 2)
FORMAT_111 = MatrixFormat(1, 1, 1)
GF2 = BaseRing.prime_field(2)


def require_equal(actual: object, expected: object, label: str) -> None:
    require(actual == expected, f"{label}: got {actual!r}, expected {expected!r}")


def bypass_dataclass(value: object, **changes: object) -> object:
    """Copy a frozen dataclass without invoking its constructor."""

    output = object.__new__(type(value))
    for field in fields(value):
        object.__setattr__(
            output,
            field.name,
            changes[field.name] if field.name in changes else getattr(value, field.name),
        )
    return output


def subclass_shell(value: object, name: str) -> object:
    derived = type(name, (type(value),), {})
    output = object.__new__(derived)
    for field in fields(value):
        object.__setattr__(output, field.name, getattr(value, field.name))
    return output


def tensor_subclass_shell(value: Tensor, name: str) -> Tensor:
    derived = type(name, (Tensor,), {})
    output = object.__new__(derived)
    object.__setattr__(output, "space", value.space)
    object.__setattr__(output, "_entries", value.entries)
    return output


class EqualityImpostor:
    def __eq__(self, other: object) -> bool:
        raise RuntimeError("attacker-controlled equality was invoked")

    def __hash__(self) -> int:
        raise RuntimeError("attacker-controlled hashing was invoked")


class MapCellVisitSentinel:
    def __init__(self) -> None:
        self.visited = False

    def _visit(self) -> None:
        self.visited = True
        raise RuntimeError("restriction map storage was visited before preflight")

    def __iter__(self):
        self._visit()

    def __len__(self) -> int:
        self._visit()
        return 0

    def __getitem__(self, key: object) -> object:
        self._visit()
        raise KeyError(key)


def require_analysis_context(
    data: object,
    *,
    label: str,
    expected: dict[str, object],
) -> AnalysisContext:
    require(type(data) is dict, f"{label} serializer did not return an exact object")
    raw = data.get("analysis_context")
    require(type(raw) is dict, f"{label} omitted its nested analysis context")
    require_equal(
        set(raw), set(AnalysisContext._KEYS), f"{label} analysis-context keys"
    )
    require_equal(
        set(expected), set(AnalysisContext._KEYS),
        f"{label} expected analysis-context contract",
    )
    context = AnalysisContext.from_json(raw)
    require_equal(context.to_json(), raw, f"{label} analysis-context round trip")
    for key, value in expected.items():
        require_equal(getattr(context, key), value, f"{label} context {key}")
    return context


def require_unserializable(value: object, label: str, error: type[Exception]) -> None:
    require_rejected(
        lambda: value.to_data(),  # type: ignore[attr-defined]
        label=f"{label} affirmative serialization gate",
        error=error,
    )


def check_factor_matroid_case_certificates() -> None:
    strassen = strassen_decomposition(Q)
    case = encode_factor_matroid_case("registered_Strassen_Q", strassen)
    verification = verify_factor_matroid_case(case)
    require(verification.valid, "Strassen factor-matroid case failed verification")
    require_equal(verification.factor_total_ranks, (4, 4, 4),
                  "Strassen factor-matroid total ranks")
    require(verification.brent_compatible, "Strassen case lost Brent compatibility")
    require(verification.global_case_exhaustion_proved is False,
            "finite case record claimed global exhaustion")
    require_analysis_context(
        case.to_data(),
        label="factor-matroid case",
        expected={
            "base_ring": "Q",
            "characteristic": 0,
            "rank_kind": "exact rank-7 presentation",
            "matrix_format": "<2,2,2>",
            "coefficient_locus": "exact coefficients in Q",
            "term_locus": "nonzero rank-one terms",
            "support_locus": "unrestricted coordinate support",
            "equivalence_group": (
                "simultaneous slot permutation; K* per-slot gauge with product one; "
                "GL2^3 matrix-multiplication sandwiching; square cyclic/transpose "
                "symmetries"
            ),
            "relation_kind": "verified finite supplied factor-matroid case",
        },
    )

    enumeration = encode_factor_matroid_enumeration(
        (("registered_Strassen_Q", strassen),),
        candidate_generation_scope="one_registered_exact_fixture",
    )
    enumeration_check = verify_factor_matroid_enumeration(enumeration)
    require(enumeration_check.valid, "finite factor-matroid enumeration failed")
    require(enumeration_check.exhaustive is False,
            "finite factor-matroid enumeration became exhaustive")
    require(enumeration.coverage.to_data()["global_classification"] == "OPEN",
            "case coverage closed the global classification")
    require_analysis_context(
        enumeration.to_data(),
        label="factor-matroid enumeration",
        expected={
            "base_ring": "Q",
            "characteristic": 0,
            "matrix_format": "<2,2,2>",
            "rank_kind": "exact rank-7 presentations",
            "coefficient_locus": "exact coefficients in Q",
            "support_locus": "unrestricted coordinate support",
            "term_locus": "nonzero rank-one terms",
            "equivalence_group": (
                "simultaneous slot permutation; K* per-slot gauge with product one; "
                "GL2^3 matrix-multiplication sandwiching; square cyclic/transpose "
                "symmetries"
            ),
            "relation_kind": "verified bounded supplied enumeration; non-exhaustive",
        },
    )
    require_analysis_context(
        enumeration.coverage.to_data(),
        label="classification coverage",
        expected={
            "base_ring": "Q",
            "characteristic": 0,
            "matrix_format": "<2,2,2>",
            "rank_kind": "requested exact rank 7",
            "coefficient_locus": "exact coefficients in Q",
            "support_locus": "unrestricted coordinate support",
            "term_locus": "nonzero rank-one terms",
            "equivalence_group": (
                "simultaneous slot permutation; K* per-slot gauge with product one; "
                "GL2^3 matrix-multiplication sandwiching; square cyclic/transpose "
                "symmetries"
            ),
            "relation_kind": "finite supplied candidate coverage; non-exhaustive",
        },
    )

    gf2_case = encode_factor_matroid_case(
        "registered_Strassen_GF2", strassen_decomposition(GF2)
    )
    require(verify_factor_matroid_case(gf2_case).valid,
            "GF(2) factor-matroid case failed field-relative verification")

    mutated_case = replace(case, factor_total_ranks=(3, 4, 4))
    require(not verify_factor_matroid_case(mutated_case).valid,
            "mutated factor-rank summary passed independent verification")
    require_unserializable(mutated_case, "mutated factor case", ClassificationError)
    mutated_enumeration = replace(enumeration, cases=(mutated_case,))
    require(not verify_factor_matroid_enumeration(mutated_enumeration).valid,
            "enumeration accepted a mutated nested case")
    require_unserializable(
        mutated_enumeration, "mutated enumeration", ClassificationError
    )

    inconsistent_coverage = replace(
        enumeration.coverage,
        status="incomplete",
        reason="only finite rank-seven candidate records are preregistered",
    )
    require_unserializable(
        inconsistent_coverage, "semantically inconsistent coverage", ClassificationError
    )
    for changes, label in (
        ({"requested_rank": -1}, "negative classification coverage rank"),
        ({"requested_rank": True}, "boolean classification coverage rank"),
        ({"cases_checked": -1}, "negative classification coverage case count"),
        ({"cases_checked": MAX_U2_CASES + 1},
         "over-cap classification coverage case count"),
        ({"coefficient_field": ""}, "empty classification coverage field"),
        ({"coefficient_field": "GF(02)"},
         "noncanonical classification coverage field"),
        ({"status": EqualityImpostor()}, "forged classification coverage status"),
        ({"reason": ""}, "empty classification coverage reason"),
        ({"reason": EqualityImpostor()}, "forged classification coverage reason"),
        ({"exhaustive": True}, "affirmative classification coverage exhaustion"),
    ):
        require_unserializable(
            bypass_dataclass(enumeration.coverage, **changes),
            label,
            ClassificationError,
        )

    scaled = GaugeWitness(
        Q,
        ((Fraction(2), Fraction(1)),)
        + tuple((Fraction(1), Fraction(1)) for _ in range(6)),
    ).apply(strassen)
    for candidates, label in (
        ((('duplicate_source_a', strassen), ('duplicate_source_b', strassen)),
         "duplicate enumeration source"),
        ((('duplicate_id', strassen), ('duplicate_id', scaled)),
         "duplicate enumeration ID"),
        ((('Q_case', strassen), ('GF2_case', strassen_decomposition(GF2))),
         "mixed-field enumeration"),
    ):
        require_rejected(
            lambda candidates=candidates: encode_factor_matroid_enumeration(
                candidates, candidate_generation_scope="adversarial_enumeration"
            ),
            label=label,
            error=ClassificationError,
        )

    rank_six = Decomposition(strassen.space, strassen.terms[:6])
    require_rejected(
        lambda: encode_factor_matroid_case("rank_six", rank_six),
        label="rank-six object in rank-seven case encoder",
        error=ClassificationError,
    )
    require_equal(classification_coverage(Q, 6).status, "incomplete",
                  "classification out-of-rank coverage")
    unsupported_classification = classification_coverage(Z, 7)
    require_equal(unsupported_classification.status, "inconclusive",
                  "classification unsupported-field coverage")
    require_analysis_context(
        unsupported_classification.to_data(),
        label="unsupported classification coverage",
        expected={
            "base_ring": "Z",
            "characteristic": 0,
            "rank_kind": "requested exact rank 7",
            "matrix_format": "<2,2,2>",
            "coefficient_locus": (
                "computation unsupported over Z; preregistered fields are Q and GF(p)"
            ),
            "support_locus": "unrestricted coordinate support",
            "term_locus": "nonzero rank-one terms",
            "equivalence_group": (
                "simultaneous slot permutation; K* per-slot gauge with product one; "
                "GL2^3 matrix-multiplication sandwiching; square cyclic/transpose "
                "symmetries"
            ),
            "relation_kind": "finite supplied candidate coverage; non-exhaustive",
        },
    )
    for status in (EqualityImpostor(), 7, True):
        require_rejected(
            lambda status=status: ClassificationCoverage(
                "Q", 7, (7,), 0, status, False,
                "the supplied cases were checked; enumeration exhaustiveness is not claimed",
            ),
            label="classification status exact-string domain",
            error=ClassificationError,
        )

    finite_labels = (f"L{index}" for index in range(7))
    labeled = encode_factor_matroid_case(
        "finite_label_iterator", strassen, ground_labels=finite_labels
    )
    require_equal(labeled.ground_labels, tuple(f"L{index}" for index in range(7)),
                  "finite ground-label iterator")
    for labels, label in (
        ("ABCDEFG", "text ground-label shell"),
        ({f"L{index}": index for index in range(7)}, "mapping ground-label shell"),
    ):
        require_rejected(
            lambda labels=labels: encode_factor_matroid_case(
                "bad_labels", strassen, ground_labels=labels  # type: ignore[arg-type]
            ),
            label=label,
            error=ClassificationError,
        )

    def failing_labels():
        yield "L0"
        raise RuntimeError("ground-label iterator failure")

    require_rejected(
        lambda: encode_factor_matroid_case(
            "failing_labels", strassen, ground_labels=failing_labels()
        ),
        label="failing ground-label iterator",
        error=ClassificationError,
    )

    label_reads = {"count": 0}

    def overflowing_labels():
        for index in range(9):
            label_reads["count"] += 1
            yield f"L{index}"

    with patch(
        "u2_classification.factor_matroid_triple",
        side_effect=RuntimeError("matroid extraction reached after label overflow"),
    ) as extractor:
        require_rejected(
            lambda: encode_factor_matroid_case(
                "overflowing_labels", strassen, ground_labels=overflowing_labels()
            ),
            label="ground-label cap-plus-one preflight",
            error=ClassificationError,
        )
        require_equal(label_reads["count"], 8, "ground-label iterator read ceiling")
        require_equal(extractor.call_count, 0, "overcap ground-label extractor calls")

    def overflowing_candidates():
        for index in range(MAX_U2_CASES + 1):
            yield (f"case_{index}", strassen)
        raise RuntimeError("factor-matroid candidate cap+2 was consumed")

    require_rejected(
        lambda: encode_factor_matroid_enumeration(
            overflowing_candidates(),
            candidate_generation_scope="hostile_shell",
        ),
        label="factor-matroid candidate item ceiling",
        error=ClassificationError,
    )
    require_rejected(
        lambda: encode_factor_matroid_enumeration(
            {"case": strassen}, candidate_generation_scope="mapping_shell"
        ),
        label="mapping factor-matroid candidate shell",
        error=ClassificationError,
    )

    def scope_preflight_sentinel():
        raise RuntimeError("candidate iterator consumed before metadata preflight")
        yield ("unreachable", strassen)

    require_rejected(
        lambda: encode_factor_matroid_enumeration(
            scope_preflight_sentinel(),
            candidate_generation_scope="x" * (MAX_CLASSIFICATION_METADATA_LENGTH + 1),
        ),
        label="candidate-generation metadata ceiling",
        error=ClassificationError,
    )

    over_rank = Decomposition(strassen.space, strassen.terms + (strassen.terms[0],))
    with patch(
        "u2_classification.factor_matroid_triple",
        side_effect=RuntimeError("matroid construction reached after rank preflight"),
    ) as extractor:
        require_rejected(
            lambda: encode_factor_matroid_case("over_rank", over_rank),
            label="classification rank preflight",
            error=ClassificationError,
        )
        require_equal(extractor.call_count, 0, "classification preflight extractor calls")

    first_matroid = case.factor_matroids.factors[0]
    forged_factor = bypass_dataclass(
        first_matroid,
        ground_labels=(EqualityImpostor(),) + first_matroid.ground_labels[1:],
    )
    forged_triple = bypass_dataclass(
        case.factor_matroids,
        factors=(forged_factor,) + case.factor_matroids.factors[1:],
    )
    forged_case = bypass_dataclass(case, factor_matroids=forged_triple)
    require(not verify_factor_matroid_case(forged_case).valid,
            "forged nested matroid passed verification")
    require_unserializable(forged_case, "forged nested matroid", ClassificationError)
    subclassed_factor = subclass_shell(first_matroid, "FactorMatroidSubclass")
    subclassed_triple = bypass_dataclass(
        case.factor_matroids,
        factors=(subclassed_factor,) + case.factor_matroids.factors[1:],
    )
    require(not verify_factor_matroid_case(
        bypass_dataclass(case, factor_matroids=subclassed_triple)
    ).valid, "factor-matroid subclass passed nested verification")

    first_term = strassen.terms[0]
    malformed_factor = list(first_term.factors[0])
    malformed_factor[0] = 1  # Q storage must be Fraction, even for integral values.
    forged_term = bypass_dataclass(
        first_term,
        factors=(tuple(malformed_factor),) + first_term.factors[1:],
    )
    forged_source = bypass_dataclass(
        strassen, terms=(forged_term,) + strassen.terms[1:]
    )
    forged_scalar_case = bypass_dataclass(case, source=forged_source)
    require(not verify_factor_matroid_case(forged_scalar_case).valid,
            "noncanonical Q scalar storage passed case verification")

    wrong_field_source = bypass_dataclass(
        strassen,
        terms=(strassen_decomposition(GF2).terms[0],) + strassen.terms[1:],
    )
    wrong_field_case = bypass_dataclass(case, source=wrong_field_source)
    require(not verify_factor_matroid_case(wrong_field_case).valid,
            "mixed-field nested term passed case verification")
    require(not verify_factor_matroid_case(
        bypass_dataclass(
            case, source=subclass_shell(strassen, "DecompositionSubclass")
        )
    ).valid, "decomposition subclass passed case verification")

    gf2_first = gf2_case.source.terms[0]
    gf2_factor = list(gf2_first.factors[0])
    gf2_factor[0] = 2
    noncanonical_gf2_term = bypass_dataclass(
        gf2_first, factors=(tuple(gf2_factor),) + gf2_first.factors[1:]
    )
    noncanonical_gf2_source = bypass_dataclass(
        gf2_case.source,
        terms=(noncanonical_gf2_term,) + gf2_case.source.terms[1:],
    )
    require(not verify_factor_matroid_case(
        bypass_dataclass(gf2_case, source=noncanonical_gf2_source)
    ).valid, "noncanonical GF(2) scalar storage passed case verification")

    for verifier, value, label in (
        (verify_factor_matroid_case, case, "FactorCaseSubclass"),
        (verify_factor_matroid_enumeration, enumeration, "EnumerationSubclass"),
    ):
        require_rejected(
            lambda verifier=verifier, value=value, label=label: verifier(
                subclass_shell(value, label)
            ),
            label=f"{label} verifier boundary",
            error=ClassificationError,
        )
    require(not verify_factor_matroid_case(
        object.__new__(FactorMatroidCaseRecord)
    ).valid, "empty exact factor-case shell passed verification")
    require(not verify_factor_matroid_enumeration(
        object.__new__(FactorMatroidEnumerationCertificate)
    ).valid, "empty exact enumeration shell passed verification")


def check_realization_residual_scalar_and_first_order() -> None:
    strassen = strassen_decomposition(Q)
    equations = encode_realization_equations(strassen)
    equation_check = verify_realization_equations(equations)
    require(equation_check.valid, "Strassen realization equations failed verification")
    require_equal(equation_check.equation_block_count, 18,
                  "Strassen realization circuit blocks")
    require_equal(equation_check.scalar_equation_count, 72,
                  "Strassen realization scalar equations")
    require(equation_check.all_residuals_zero,
            "a reconstructed realization dependence is nonzero")
    require(equation_check.projective_rigidity_proved is False,
            "realization equations were mislabeled as rigidity")
    require_analysis_context(
        equations.to_data(),
        label="realization equations",
        expected={
            "base_ring": "Q",
            "characteristic": 0,
            "matrix_format": "<2,2,2>",
            "rank_kind": "exact rank-7 presentation",
            "coefficient_locus": "exact coefficients in Q",
            "support_locus": "one declared nonvanishing projective coordinate chart",
            "term_locus": "nonzero rank-one terms",
            "equivalence_group": "none; fixed labeled projective chart",
            "relation_kind": (
                "verified circuit-dependence equations in one chart; "
                "not a rigidity certificate"
            ),
        },
    )

    first = equations.equations[0]
    bad_residual = (Q.one,) + first.residual_vector[1:]
    mutated_equation = RealizationCircuitEquation(
        first.factor_index,
        first.circuit_mask,
        first.ground_indices,
        first.dependence_coefficients,
        bad_residual,
    )
    mutated_equations = replace(
        equations, equations=(mutated_equation,) + equations.equations[1:]
    )
    require(not verify_realization_equations(mutated_equations).valid,
            "mutated realization equation passed independent verification")
    require_unserializable(
        mutated_equations, "mutated realization equations", ClassificationError
    )

    forged_chart = bypass_dataclass(
        equations.chart,
        pivot_coordinates=(
            (EqualityImpostor(),) + equations.chart.pivot_coordinates[0][1:],
        ) + equations.chart.pivot_coordinates[1:],
    )
    forged_chart_certificate = bypass_dataclass(equations, chart=forged_chart)
    require(not verify_realization_equations(forged_chart_certificate).valid,
            "forged projective chart passed realization verification")
    require(not verify_realization_equations(
        bypass_dataclass(
            equations, chart=subclass_shell(equations.chart, "ChartSubclass")
        )
    ).valid, "projective-chart subclass passed realization verification")
    forged_equation = bypass_dataclass(
        first,
        ground_indices=(EqualityImpostor(),) + first.ground_indices[1:],
    )
    forged_equation_certificate = bypass_dataclass(
        equations, equations=(forged_equation,) + equations.equations[1:]
    )
    require(not verify_realization_equations(forged_equation_certificate).valid,
            "forged realization equation passed verification")

    gauge = GaugeWitness.identity(Q, strassen.slot_count)
    witness = PresentationGaugeWitness(strassen, strassen, gauge)
    residual = encode_residual_equivalence(strassen, strassen, witness)
    residual_check = verify_residual_equivalence(residual)
    require(residual_check.valid and residual_check.residual_zero,
            "identity residual-equivalence certificate failed")
    require_analysis_context(
        residual.to_data(),
        label="presentation-gauge residual",
        expected={
            "base_ring": "Q",
            "characteristic": 0,
            "matrix_format": "<2,2,2>",
            "rank_kind": "exact rank-7 presentations",
            "coefficient_locus": "exact coefficients in Q",
            "support_locus": "unrestricted coordinate support",
            "term_locus": "nonzero rank-one terms",
            "equivalence_group": "K* per-slot presentation gauge with fixed slot order",
            "relation_kind": "presentation_gauge_equivalence",
        },
    )
    mutated_values = list(residual.residual_vector)
    mutated_values[0] = Q.one
    mutated_residual = replace(residual, residual_vector=tuple(mutated_values))
    require(not verify_residual_equivalence(mutated_residual).valid,
            "mutated strict-equivalence residual passed verification")
    require_unserializable(
        mutated_residual, "mutated residual equivalence", ClassificationError
    )

    sandwich = SandwichWitness.identity(FORMAT_222, Q)
    isotropy = IsotropyEquivalenceWitness(
        strassen,
        strassen,
        matrix_multiplication_target(FORMAT_222, Q).tensor,
        sandwich,
    )
    isotropy_residual = encode_residual_equivalence(strassen, strassen, isotropy)
    require(verify_residual_equivalence(isotropy_residual).valid,
            "identity sandwich-isotropy residual failed verification")
    require_analysis_context(
        isotropy_residual.to_data(),
        label="sandwich-isotropy residual",
        expected={
            "base_ring": "Q",
            "characteristic": 0,
            "matrix_format": "<2,2,2>",
            "rank_kind": "exact rank-7 presentations",
            "coefficient_locus": "exact coefficients in Q",
            "support_locus": "unrestricted coordinate support",
            "term_locus": "nonzero rank-one terms",
            "equivalence_group": (
                "declared GL2^3 matrix-multiplication sandwich target isotropy"
            ),
            "relation_kind": "isotropy_equivalence",
        },
    )

    forged_gauge = bypass_dataclass(
        gauge,
        scales=((EqualityImpostor(), Fraction(1)),) + gauge.scales[1:],
    )
    forged_witness = bypass_dataclass(witness, gauge=forged_gauge)
    forged_residual = bypass_dataclass(residual, witness=forged_witness)
    require(not verify_residual_equivalence(forged_residual).valid,
            "forged gauge witness passed residual verification")
    subclassed_gauge_witness = bypass_dataclass(
        witness, gauge=subclass_shell(gauge, "GaugeSubclass")
    )
    require(not verify_residual_equivalence(
        bypass_dataclass(residual, witness=subclassed_gauge_witness)
    ).valid, "gauge subclass passed residual verification")

    scalar = encode_brent_scalar_compatibility(strassen)
    scalar_check = verify_brent_scalar_compatibility(scalar)
    require(scalar_check.valid and scalar_check.compatible
            and scalar_check.solution_verified,
            "Strassen Brent-scalar system failed exact verification")
    require(scalar.affine_consistent
            and scalar.recovered_weights_all_nonzero
            and scalar.compatible,
            "Strassen scalar result did not separate affine/nonzero compatibility")
    require_equal((scalar.coefficient_rank, scalar.augmented_rank), (7, 7),
                  "Strassen Brent-scalar ranks")
    require(scalar.to_data()["realization_classification_proved"] is False,
            "fixed scalar system claimed realization classification")
    require_equal(
        scalar.to_data()["projective_compatibility_status"],
        "compatible_unique_nonzero_weights",
        "unique Strassen projective compatibility status",
    )
    require_analysis_context(
        scalar.to_data(),
        label="Brent-scalar compatibility",
        expected={
            "base_ring": "Q",
            "characteristic": 0,
            "matrix_format": "<2,2,2>",
            "rank_kind": "exact rank-7 projective presentation with recovered weights",
            "coefficient_locus": "exact coefficients in Q",
            "support_locus": "one fixed normalized projective coordinate chart",
            "term_locus": "nonzero rank-one terms",
            "equivalence_group": (
                "fixed chart; K* requires every recovered slot weight nonzero"
            ),
            "relation_kind": (
                "fixed-chart affine scalar consistency and nonzero-weight "
                "projective compatibility"
            ),
        },
    )
    require(scalar.solution is not None, "compatible scalar system omitted its solution")
    changed_solution = list(scalar.solution)
    changed_solution[0] = Q.add(changed_solution[0], Q.one)
    mutated_scalar = replace(scalar, solution=tuple(changed_solution))
    require(not verify_brent_scalar_compatibility(mutated_scalar).valid,
            "mutated scalar solution passed independent verification")
    require_unserializable(
        mutated_scalar, "mutated scalar solution", ClassificationError
    )
    require_rejected(
        lambda: replace(
            scalar,
            solution=(object(),) + scalar.solution[1:],  # type: ignore[index]
        ),
        label="malformed scalar solution local error translation",
        error=ClassificationError,
    )
    forged_scalar = bypass_dataclass(
        scalar,
        solution=(EqualityImpostor(),) + scalar.solution[1:],  # type: ignore[index]
    )
    require(not verify_brent_scalar_compatibility(forged_scalar).valid,
            "forged scalar solution passed verification")
    zero_weight_candidate = replace(
        scalar,
        solution=(Q.zero,) + scalar.solution[1:],  # type: ignore[index]
        affine_consistent=True,
        recovered_weights_all_nonzero=False,
        compatible=False,
    )
    require(not verify_brent_scalar_compatibility(zero_weight_candidate).valid,
            "zero recovered weight passed fixed-chart scalar verification")
    require_unserializable(
        zero_weight_candidate, "zero-weight scalar candidate", ClassificationError
    )

    nonunique_matrix = ((Q.zero,) * 7,)
    nonunique_right = (Q.zero,)
    with patch(
        "u2_classification._scalar_system",
        return_value=(nonunique_matrix, nonunique_right),
    ):
        nonunique = encode_brent_scalar_compatibility(strassen)
        nonunique_check = verify_brent_scalar_compatibility(nonunique)
        require(nonunique_check.valid and nonunique.affine_consistent,
                "synthetic nonunique affine scalar family failed verification")
        require(not nonunique.solution_unique and not nonunique.compatible,
                "nonunique affine scalar family was certified projectively compatible")
        nonunique_data = nonunique.to_data()
        require_equal(
            nonunique_data["projective_compatibility_status"],
            "inconclusive_nonunique_affine_family",
            "nonunique affine-family projective status",
        )
        require(nonunique_data["nonunique_affine_family_inconclusive"] is True,
                "nonunique affine family was serialized as incompatible")

    gf2_scalar = encode_brent_scalar_compatibility(strassen_decomposition(GF2))
    require(verify_brent_scalar_compatibility(gf2_scalar).valid,
            "GF(2) Brent-scalar certificate failed field-relative verification")

    first_order = strassen_first_order_rigidity_record()
    require(verify_strassen_first_order_rigidity(first_order),
            "Strassen first-order record failed recomputation")
    require_equal(
        (
            first_order.equation_count,
            first_order.variable_count,
            first_order.jacobian_rank,
            first_order.jacobian_nullity,
            first_order.orbit_tangent_rank,
            first_order.stabilizer_dimension,
            first_order.quotient_tangent_dimension,
        ),
        (64, 84, 61, 23, 23, 3, 0),
        "Strassen exact first-order profile over Q",
    )
    require(first_order.global_rigidity_proved is False,
            "zero quotient tangent was promoted to global rigidity")
    require_analysis_context(
        first_order.to_data(),
        label="first-order Strassen record",
        expected={
            "base_ring": "Q",
            "characteristic": 0,
            "matrix_format": "<2,2,2>",
            "rank_kind": "exact rank-7 presentation",
            "coefficient_locus": "exact coefficients in Q",
            "support_locus": "unrestricted coordinate support",
            "term_locus": "nonzero rank-one terms",
            "equivalence_group": (
                "infinitesimal K* per-term gauge plus GL2^3 sandwich tangent "
                "action at the fixed Strassen presentation"
            ),
            "relation_kind": (
                "exact first-order tangent-complex experiment; "
                "no local or global rigidity claim"
            ),
        },
    )
    mutated_first_order = replace(first_order, quotient_tangent_dimension=1)
    require(not verify_strassen_first_order_rigidity(mutated_first_order),
            "mutated first-order record passed recomputation")
    require_unserializable(
        mutated_first_order, "mutated first-order record", ClassificationError
    )
    require_rejected(
        lambda: FirstOrderRigidityRecord(
            first_order.coefficient_field,
            first_order.equation_count,
            first_order.variable_count,
            first_order.jacobian_rank,
            first_order.jacobian_nullity,
            first_order.orbit_tangent_rank,
            first_order.stabilizer_dimension,
            first_order.quotient_tangent_dimension,
            EqualityImpostor(),  # type: ignore[arg-type]
            False,
        ),
        label="first-order status exact-string domain",
        error=ClassificationError,
    )

    for verifier, value, label in (
        (verify_realization_equations, equations, "RealizationSubclass"),
        (verify_residual_equivalence, residual, "ResidualSubclass"),
        (verify_brent_scalar_compatibility, scalar, "ScalarSubclass"),
        (verify_strassen_first_order_rigidity, first_order, "FirstOrderSubclass"),
    ):
        require_rejected(
            lambda verifier=verifier, value=value, label=label: verifier(
                subclass_shell(value, label)
            ),
            label=f"{label} verifier boundary",
            error=ClassificationError,
        )
    require(not verify_realization_equations(
        object.__new__(RealizationEquationCertificate)
    ).valid, "empty exact realization shell passed verification")
    require(not verify_residual_equivalence(
        object.__new__(ResidualEquivalenceCertificate)
    ).valid, "empty exact residual shell passed verification")
    require(not verify_brent_scalar_compatibility(
        object.__new__(BrentScalarCompatibilityCertificate)
    ).valid, "empty exact scalar shell passed verification")
    require(not verify_strassen_first_order_rigidity(
        object.__new__(FirstOrderRigidityRecord)
    ), "empty exact first-order shell passed verification")


def check_lower_bound_constraint_encoder() -> None:
    rank_one = encode_u2_constraint_system(1, Q)
    rank_six = encode_u2_constraint_system(6, Q)
    require(verify_u2_constraint_system(rank_one).valid,
            "rank-one U2 constraint system failed verification")
    rank_six_check = verify_u2_constraint_system(rank_six)
    require(rank_six_check.valid, "rank-six U2 constraint system failed verification")
    require_equal(rank_six_check.variable_count, 72, "rank-six variable count")
    require_equal(rank_six_check.equation_count, 64, "rank-six Brent equation count")
    require(rank_six_check.rank_le_6_excluded is False
            and rank_six_check.exhaustive is False,
            "constraint encoder claimed an infeasibility theorem")
    require_analysis_context(
        rank_six.to_data(),
        label="U2 lower-bound constraint system",
        expected={
            "base_ring": "Q",
            "characteristic": 0,
            "matrix_format": "<2,2,2>",
            "rank_kind": "ordinary tensor rank feasibility for declared rank bound",
            "coefficient_locus": "exact coefficients in Q",
            "support_locus": "unrestricted coordinate support",
            "term_locus": "nonzero rank-one terms",
            "equivalence_group": "none; feasibility is tested in fixed U2 coordinates",
            "relation_kind": (
                "Brent coefficient equality with nonzero-term and full factor-span "
                "constraints"
            ),
        },
    )
    require_analysis_context(
        rank_six.coverage.to_data(),
        label="U2 lower-bound coverage",
        expected={
            "base_ring": "Q",
            "characteristic": 0,
            "matrix_format": "<2,2,2>",
            "rank_kind": "ordinary tensor rank feasibility for declared rank bound",
            "coefficient_locus": "exact coefficients in Q",
            "support_locus": "unrestricted coordinate support",
            "term_locus": "nonzero rank-one terms",
            "equivalence_group": "none; feasibility is tested in fixed U2 coordinates",
            "relation_kind": (
                "Brent coefficient equality with nonzero-term and full factor-span "
                "constraints"
            ),
        },
    )
    require(verify_u2_constraint_system(
        encode_u2_constraint_system(6, GF2)
    ).valid, "GF(2) rank-six constraint system failed verification")

    first = rank_six.brent_equations[0]
    mutated_constraint = BrentPolynomialConstraint(
        first.coordinate,
        first.monomials,
        Q.add(first.target_coefficient, Q.one),
    )
    mutated_system = replace(
        rank_six,
        brent_equations=(mutated_constraint,) + rank_six.brent_equations[1:],
    )
    require(not verify_u2_constraint_system(mutated_system).valid,
            "mutated Brent constraint passed independent verification")
    require_unserializable(
        mutated_system, "mutated U2 constraint system", LowerBoundError
    )
    contradictory_coverage = LowerBoundCoverage(
        "Q",
        7,
        tuple(range(1, 7)),
        "encoded_not_solved",
        False,
        False,
        "the exact finite constraint system is encoded but not exhaustively solved",
    )
    require_unserializable(
        contradictory_coverage,
        "rank-seven encoded lower-bound coverage contradiction",
        LowerBoundError,
    )

    zero_assignment = U2ConstraintAssignment(
        rank_six, (Q.zero,) * len(rank_six.variables)
    )
    zero_check = verify_u2_constraint_assignment(zero_assignment)
    require(not zero_check.satisfies_all_encoded_constraints,
            "zero assignment satisfied the U2 rank-six system")
    require(zero_check.rank_le_6_exclusion_proved is False,
            "one rejected assignment was promoted to rank-six exclusion")
    require_equal(zero_check.factor_span_ranks, (0, 0, 0),
                  "zero-assignment factor ranks")

    forged_constraint = bypass_dataclass(
        first, target_coefficient=EqualityImpostor()
    )
    forged_system = bypass_dataclass(
        rank_six,
        brent_equations=(forged_constraint,) + rank_six.brent_equations[1:],
    )
    require_rejected(
        lambda: verify_u2_constraint_system(forged_system),
        label="forged nested Brent equation",
        error=LowerBoundError,
    )
    require_unserializable(
        forged_system, "forged constraint system", LowerBoundError
    )

    require_rejected(
        lambda: U2ConstraintAssignment(
            rank_six, (0,) * len(rank_six.variables)
        ),
        label="noncanonical Q assignment scalars",
        error=LowerBoundError,
    )
    gf2_system = encode_u2_constraint_system(1, GF2)
    require_rejected(
        lambda: U2ConstraintAssignment(
            gf2_system, (2,) + (0,) * (len(gf2_system.variables) - 1)
        ),
        label="noncanonical GF(2) assignment residue",
        error=LowerBoundError,
    )
    forged_assignment = bypass_dataclass(
        zero_assignment,
        values=(EqualityImpostor(),) + zero_assignment.values[1:],
    )
    require_rejected(
        lambda: verify_u2_constraint_assignment(forged_assignment),
        label="forged constraint assignment scalar",
        error=LowerBoundError,
    )

    for status in (EqualityImpostor(), 7, True):
        require_rejected(
            lambda status=status: LowerBoundCoverage(
                "Q", 6, tuple(range(1, 7)), status, False, False,
                "the exact finite constraint system is encoded but not exhaustively solved",
            ),
            label="lower-bound status exact-string domain",
            error=LowerBoundError,
        )
    require_rejected(
        lambda: LowerBoundCoverage(
            "Q", 6,
            (EqualityImpostor(), 2, 3, 4, 5, 6),
            "encoded_not_solved", False, False, "hostile ranks",
        ),
        label="lower-bound hostile encoded-rank equality",
        error=LowerBoundError,
    )

    for action, label in (
        (lambda: encode_u2_constraint_system(0, Q), "rank-zero constraint domain"),
        (lambda: encode_u2_constraint_system(7, Q), "rank-seven constraint domain"),
        (lambda: encode_u2_constraint_system(True, Q), "boolean constraint rank"),
        (lambda: encode_u2_constraint_system(6, Z), "integral constraint field"),
        (lambda: encode_u2_constraint_system(
            6, subclass_shell(Q, "BaseRingSubclass")
        ), "BaseRing subclass constraint field"),
    ):
        require_rejected(action, label=label, error=LowerBoundError)
    require_equal(lower_bound_coverage(Q, 7).status, "outside_domain",
                  "lower-bound outside-domain coverage")
    unsupported_lower_bound = lower_bound_coverage(Z, 6)
    require_equal(unsupported_lower_bound.status, "inconclusive",
                  "lower-bound unsupported-field coverage")
    require_analysis_context(
        unsupported_lower_bound.to_data(),
        label="unsupported lower-bound coverage",
        expected={
            "base_ring": "Z",
            "characteristic": 0,
            "rank_kind": "ordinary tensor rank feasibility for declared rank bound",
            "matrix_format": "<2,2,2>",
            "coefficient_locus": (
                "computation unsupported over Z; preregistered fields are Q and GF(p)"
            ),
            "support_locus": "unrestricted coordinate support",
            "term_locus": "nonzero rank-one terms",
            "equivalence_group": "none; feasibility is tested in fixed U2 coordinates",
            "relation_kind": (
                "Brent coefficient equality with nonzero-term and full factor-span "
                "constraints"
            ),
        },
    )
    with patch(
        "u2_lower_bound.matrix_multiplication_target",
        side_effect=RuntimeError("target construction reached after rank preflight"),
    ) as target:
        require_rejected(
            lambda: encode_u2_constraint_system(7, Q),
            label="lower-bound arithmetic rank preflight",
            error=LowerBoundError,
        )
        require_equal(target.call_count, 0, "lower-bound preflight target calls")

    for verifier, value, label in (
        (verify_u2_constraint_system, rank_six, "constraint-system subclass"),
        (verify_u2_constraint_assignment, zero_assignment, "assignment subclass"),
    ):
        require_rejected(
            lambda verifier=verifier, value=value, label=label: verifier(
                subclass_shell(value, label.replace("-", "_").replace(" ", "_"))
            ),
            label=label,
            error=LowerBoundError,
        )
    require_rejected(
        lambda: verify_u2_constraint_system(object.__new__(U2ConstraintSystem)),
        label="empty exact constraint-system shell",
        error=LowerBoundError,
    )
    require_rejected(
        lambda: verify_u2_constraint_assignment(object.__new__(U2ConstraintAssignment)),
        label="empty exact assignment shell",
        error=LowerBoundError,
    )


def check_substitution_translation() -> None:
    source = matrix_presentation(
        strassen_decomposition(Q), FORMAT_222,
        provenance="Phase5_Strassen_substitution_source",
    )
    restriction = index_factor_restriction(
        FORMAT_222, (0,), (0,), (0,), Q
    )
    step = encode_substitution_step(source, restriction)
    verification = verify_substitution_step(step)
    require(verification.valid and verification.restricted_target_verified,
            "typed substitution step failed independent verification")
    require_equal(
        (
            verification.source_slot_count,
            verification.killed_slot_count,
            verification.surviving_slot_count,
        ),
        (7, 6, 1),
        "typed substitution term accounting",
    )
    require(verification.universal_elimination_lemma_proved is False
            and verification.source_lower_bound_proved is False,
            "single substitution step was promoted to a universal lower bound")
    require_analysis_context(
        step.to_data(),
        label="typed substitution step",
        expected={
            "base_ring": "Q",
            "characteristic": 0,
            "matrix_format": "<1,1,1>",
            "rank_kind": "ordinary tensor-rank upper-bound under one restriction step",
            "coefficient_locus": "exact coefficients in Q",
            "support_locus": (
                "unrestricted source support; zero restriction images removed"
            ),
            "term_locus": "nonzero source rank-one terms",
            "equivalence_group": (
                "none; a declared factor restriction is directional and is not an equivalence"
            ),
            "relation_kind": "typed_factor_restriction <2,2,2> -> <1,1,1>",
        },
    )
    step_data = step.to_data()
    require_equal(step_data["source_format"], FORMAT_222.to_json(),
                  "substitution serialized source format")
    require_equal(step_data["target_format"], FORMAT_111.to_json(),
                  "substitution serialized target format")

    mutated_step = replace(
        step,
        killed_slot_indices=(1, 2, 3, 4, 5),
        surviving_slot_indices=(0, 6),
    )
    require(not verify_substitution_step(mutated_step).valid,
            "mutated substitution term partition passed verification")
    require_unserializable(
        mutated_step, "mutated substitution step", SubstitutionError
    )

    zero_term = RankOneTerm(
        source.decomposition.space,
        tuple((Q.zero,) * dimension for dimension in source.decomposition.space.dimensions),
    )
    oversized_decomposition = Decomposition(
        source.decomposition.space,
        source.decomposition.terms + (zero_term,) * 58,
    )
    oversized_source = ExactTensorPresentation(
        oversized_decomposition, source.target, FORMAT_222,
        "oversized_substitution_source",
    )
    require_rejected(
        lambda: encode_substitution_step(oversized_source, restriction),
        label="substitution source slot ceiling",
        error=SubstitutionError,
    )

    padded_decomposition = Decomposition(
        source.decomposition.space,
        source.decomposition.terms + (zero_term,),
    )
    padded_source = ExactTensorPresentation(
        padded_decomposition,
        source.target,
        FORMAT_222,
        "Strassen_plus_one_zero_padding",
    )
    with patch(
        "substitution_checker.restrict_presentation",
        side_effect=RuntimeError("restriction reached after padded-zero source"),
    ) as restrict:
        require_rejected(
            lambda: encode_substitution_step(padded_source, restriction),
            label="Strassen plus zero padding substitution source",
            error=SubstitutionError,
        )
        require_equal(restrict.call_count, 0, "padded-source restriction calls")

    map_sentinel = MapCellVisitSentinel()
    over_cap_restriction = bypass_dataclass(
        restriction,
        target_format=MatrixFormat(257, 1, 1),
        factor_maps=map_sentinel,
    )
    require_rejected(
        lambda: encode_substitution_step(source, over_cap_restriction),
        label="over-cap restriction resource preflight",
        error=SubstitutionError,
    )
    require(map_sentinel.visited is False,
            "over-cap restriction visited map storage before resource preflight")

    forged_target = object.__new__(Tensor)
    object.__setattr__(forged_target, "space", source.target.space)
    object.__setattr__(
        forged_target,
        "_entries",
        ((source.target.entries[0][0], EqualityImpostor()),),
    )
    forged_source = bypass_dataclass(source, target=forged_target)
    forged_step = bypass_dataclass(step, source=forged_source)
    require_rejected(
        lambda: verify_substitution_step(forged_step),
        label="forged substitution source tensor payload",
        error=SubstitutionError,
    )
    require_unserializable(
        forged_step, "forged substitution source tensor", SubstitutionError
    )

    unsorted_target = object.__new__(Tensor)
    object.__setattr__(unsorted_target, "space", source.target.space)
    object.__setattr__(unsorted_target, "_entries", tuple(reversed(source.target.entries)))
    unsorted_source = bypass_dataclass(source, target=unsorted_target)
    require_rejected(
        lambda: verify_substitution_step(
            bypass_dataclass(step, source=unsorted_source)
        ),
        label="unsorted forged substitution tensor entries",
        error=SubstitutionError,
    )

    forged_maps = [list(map(list, matrix)) for matrix in restriction.factor_maps]
    forged_maps[0][0][0] = 1  # Q restriction entries require Fraction storage.
    forged_restriction = bypass_dataclass(
        restriction,
        factor_maps=tuple(tuple(tuple(row) for row in matrix) for matrix in forged_maps),
    )
    require_rejected(
        lambda: verify_substitution_step(
            bypass_dataclass(step, restriction=forged_restriction)
        ),
        label="noncanonical substitution restriction scalar",
        error=SubstitutionError,
    )

    nested_subclass = bypass_dataclass(
        step, source=subclass_shell(source, "PresentationSubclass")
    )
    require_rejected(
        lambda: verify_substitution_step(nested_subclass),
        label="subclassed substitution presentation",
        error=SubstitutionError,
    )
    decomposition_subclass_source = bypass_dataclass(
        source,
        decomposition=subclass_shell(
            source.decomposition, "SubstitutionDecompositionSubclass"
        ),
    )
    require_rejected(
        lambda: verify_substitution_step(
            bypass_dataclass(step, source=decomposition_subclass_source)
        ),
        label="subclassed substitution decomposition",
        error=SubstitutionError,
    )
    tensor_subclass_source = bypass_dataclass(
        source, target=tensor_subclass_shell(source.target, "TensorSubclass")
    )
    require_rejected(
        lambda: verify_substitution_step(
            bypass_dataclass(step, source=tensor_subclass_source)
        ),
        label="subclassed substitution tensor",
        error=SubstitutionError,
    )
    require_rejected(
        lambda: verify_substitution_step(
            bypass_dataclass(
                step,
                restriction=subclass_shell(
                    restriction, "FactorRestrictionSubclass"
                ),
            )
        ),
        label="subclassed factor restriction",
        error=SubstitutionError,
    )
    require_rejected(
        lambda: verify_substitution_step(
            subclass_shell(step, "SubstitutionStepSubclass")
        ),
        label="substitution-step subclass",
        error=SubstitutionError,
    )
    require_rejected(
        lambda: verify_substitution_step(object.__new__(SubstitutionStepCertificate)),
        label="empty exact substitution-step shell",
        error=SubstitutionError,
    )


def check_support_filtration() -> None:
    cap_one = support_filtration_query(Q, 1)
    cap_two = support_filtration_query(Q, 2)
    require(type(cap_one) is SupportFiltrationRecord
            and type(cap_two) is SupportFiltrationRecord,
            "preregistered support caps became inconclusive")
    one_check = verify_support_filtration_record(cap_one)
    two_check = verify_support_filtration_record(cap_two)
    require(one_check.valid and two_check.valid,
            "support-filtration intervals failed verification")
    require_equal((one_check.lower_bound, one_check.upper_bound), (4, 8),
                  "cap-one support-filtration interval")
    require_equal((two_check.lower_bound, two_check.upper_bound), (4, 7),
                  "cap-two support-filtration interval")
    for record in (cap_one, cap_two):
        require(record.certified_exact is False and record.exact_value is None,
                "upper witness was promoted to an exact filtration value")
        require(record.to_data()["rank_7_lower_bound_used"] is False,
                "filtration interval silently imported rank-seven lower bound")
        require_analysis_context(
            record.to_data(),
            label=f"support filtration cap {record.support_cap}",
            expected={
                "base_ring": "Q",
                "characteristic": 0,
                "matrix_format": "<2,2,2>",
                "rank_kind": "coordinate-support-filtered ordinary tensor rank bounds",
                "coefficient_locus": "exact coefficients in Q",
                "support_locus": (
                    "nonzero_rank_one_factors_with_per_factor_coordinate_support_cap; "
                    f"per-factor cap {record.support_cap}"
                ),
                "term_locus": "nonzero rank-one terms",
                "equivalence_group": (
                    "fixed declared U2 coordinate bases; no quotient action"
                ),
                "relation_kind": (
                    "exact presentation upper bound and exact target-flattening "
                    "lower bound"
                ),
            },
        )

    gf2_cap_two = support_filtration_query(GF2, 2)
    require(type(gf2_cap_two) is SupportFiltrationRecord
            and verify_support_filtration_record(gf2_cap_two).valid,
            "GF(2) cap-two filtration interval failed")
    outside = support_filtration_query(Q, 3)
    unsupported = support_filtration_query(Z, 2)
    require(type(outside) is FiltrationInconclusive
            and outside.status == "incomplete",
            "outside support cap lacks explicit incomplete coverage")
    require(type(unsupported) is FiltrationInconclusive
            and unsupported.status == "inconclusive",
            "unsupported filtration field lacks inconclusive coverage")
    supported_cap_inconclusive = FiltrationInconclusive(
        "Q",
        2,
        (1, 2),
        "incomplete",
        "forged inconclusive report inside a supported preregistered domain",
    )
    require_unserializable(
        supported_cap_inconclusive,
        "supported Q cap-two inconclusive report",
        SupportFiltrationError,
    )
    require_analysis_context(
        outside.to_data(),
        label="outside-cap filtration",
        expected={
            "base_ring": "Q",
            "characteristic": 0,
            "matrix_format": "<2,2,2>",
            "rank_kind": "coordinate-support-filtered ordinary tensor rank bounds",
            "coefficient_locus": "exact coefficients in Q",
            "support_locus": (
                "nonzero_rank_one_factors_with_per_factor_coordinate_support_cap; "
                "per-factor cap 3"
            ),
            "term_locus": "nonzero rank-one terms",
            "equivalence_group": (
                "fixed declared U2 coordinate bases; no quotient action"
            ),
            "relation_kind": (
                "exact presentation upper bound and exact target-flattening lower bound"
            ),
        },
    )
    require_analysis_context(
        unsupported.to_data(),
        label="unsupported-field filtration",
        expected={
            "base_ring": "Z",
            "characteristic": 0,
            "matrix_format": "<2,2,2>",
            "rank_kind": "coordinate-support-filtered ordinary tensor rank bounds",
            "coefficient_locus": (
                "computation unsupported over Z; preregistered fields are Q and GF(p)"
            ),
            "support_locus": (
                "nonzero_rank_one_factors_with_per_factor_coordinate_support_cap; "
                "per-factor cap 2"
            ),
            "term_locus": "nonzero rank-one terms",
            "equivalence_group": (
                "fixed declared U2 coordinate bases; no quotient action"
            ),
            "relation_kind": (
                "exact presentation upper bound and exact target-flattening lower bound"
            ),
        },
    )

    require_rejected(
        lambda: replace(cap_two, certified_exact=True, exact_value=7),
        label="filtration exact value without lower-bound certificate",
        error=SupportFiltrationError,
    )
    mutated_filtration = replace(cap_two, upper_bound=6)
    require(not verify_support_filtration_record(mutated_filtration).valid,
            "mutated filtration upper bound passed verification")
    require_unserializable(
        mutated_filtration, "mutated support filtration", SupportFiltrationError
    )

    for cap in (True, Fraction(2), EqualityImpostor()):
        require_rejected(
            lambda cap=cap: support_filtration_query(Q, cap),
            label="support cap exact-integer domain",
            error=SupportFiltrationError,
        )
    for status in (EqualityImpostor(), 7, True):
        require_rejected(
            lambda status=status: FiltrationInconclusive(
                "Q", 3, (1, 2), status, "outside preregistered caps"
            ),
            label="filtration status exact-string domain",
            error=SupportFiltrationError,
        )
    require_rejected(
        lambda: FiltrationInconclusive(
            "Q", 3, (EqualityImpostor(), 2), "incomplete", "hostile caps"
        ),
        label="filtration hostile preregistered-cap equality",
        error=SupportFiltrationError,
    )

    witness = cap_two.upper_witness
    first_term = witness.decomposition.terms[0]
    factor = list(first_term.factors[0])
    factor[0] = 1  # Q witness entries require Fraction storage.
    forged_term = bypass_dataclass(
        first_term, factors=(tuple(factor),) + first_term.factors[1:]
    )
    forged_decomposition = bypass_dataclass(
        witness.decomposition,
        terms=(forged_term,) + witness.decomposition.terms[1:],
    )
    forged_witness = bypass_dataclass(witness, decomposition=forged_decomposition)
    forged_record = bypass_dataclass(cap_two, upper_witness=forged_witness)
    require_rejected(
        lambda: verify_support_filtration_record(forged_record),
        label="noncanonical support-witness scalar",
        error=SupportFiltrationError,
    )
    require_unserializable(
        forged_record, "forged support witness", SupportFiltrationError
    )

    forged_target = object.__new__(Tensor)
    object.__setattr__(forged_target, "space", witness.target.space)
    object.__setattr__(
        forged_target,
        "_entries",
        witness.target.entries + ((witness.target.entries[0][0], Q.zero),),
    )
    forged_target_witness = bypass_dataclass(witness, target=forged_target)
    require_rejected(
        lambda: verify_support_filtration_record(
            bypass_dataclass(cap_two, upper_witness=forged_target_witness)
        ),
        label="explicit-zero forged support target",
        error=SupportFiltrationError,
    )
    require_rejected(
        lambda: verify_support_filtration_record(
            bypass_dataclass(
                cap_two,
                upper_witness=bypass_dataclass(
                    witness,
                    target=tensor_subclass_shell(
                        witness.target, "SupportTensorSubclass"
                    ),
                ),
            )
        ),
        label="subclassed support target tensor",
        error=SupportFiltrationError,
    )

    require_rejected(
        lambda: verify_support_filtration_record(
            subclass_shell(cap_two, "SupportFiltrationSubclass")
        ),
        label="support-filtration record subclass",
        error=SupportFiltrationError,
    )
    require_rejected(
        lambda: verify_support_filtration_record(
            object.__new__(SupportFiltrationRecord)
        ),
        label="empty exact support-filtration shell",
        error=SupportFiltrationError,
    )


def check_documents_and_operational_contract() -> None:
    substitution = (ROOT / "substitution_method.md").read_text(encoding="utf-8")
    for marker in (
        "FactorRestriction", "restrict_presentation", "[ENG]", "[LIT]", "[OPEN]",
        "universal elimination", "not by itself a lower bound",
        "essential source presentation", "padded zero", "rejected before",
        "arXiv:1705.09652", "support rank",
        "coordinate-support size of every factor",
    ):
        require(marker in substitution,
                f"substitution translation omitted marker {marker!r}")

    dependency = (ROOT / "strassen_classification.md").read_text(encoding="utf-8")
    required_nodes = {
        "P5-MATROID-CASE-ENCODER": "[ENG]",
        "P5-RANK7-CASE-EXHAUSTION": "[OPEN]",
        "P5-STRASSEN-FIRST-ORDER-COMPUTATION": "[EXP]",
        "P5-PROJECTIVE-REALIZATION-RIGIDITY": "[OPEN]",
        "P5-RLE6-CONSTRAINT-ENCODER": "[ENG]",
        "P5-RLE6-EXHAUSTIVE-INFEASIBILITY": "[OPEN]",
        "P5-FLATTENING-LOWER-BOUND": "[THM]",
        "P5-CLASSICAL-U2-RANK-LOWER-BOUND": "[LIT]",
        "P5-DE-GROOTE-UNIQUENESS": "[LIT]",
        "P5-GLOBAL-STRASSEN-CLASSIFICATION": "[OPEN]",
    }
    for node, tag in required_nodes.items():
        require(f"{node} {tag}" in dependency,
                f"dependency node {node} lacks tag {tag}")
    require(
        "P5-INTRINSIC-RANK7-LOWER-BOUND [OPEN]\n"
        "        -> P5-GLOBAL-STRASSEN-CLASSIFICATION [OPEN]" in dependency,
        "global classification graph omitted its r<=6 exclusion dependency",
    )
    require("No sampling result" in dependency,
            "dependency report omitted non-exhaustive theorem gate")
    for marker in (
        "arXiv:math/0407224v3",
        "border-rank_C(M_C) = 7",
        "Q -> C",
        "no `GF(p)` transfer",
        "0024-3795(71)90009-7",
        "accessible abstract",
        "arXiv:1705.09652",
        "support rank",
        "support-cap\nfiltration",
        "seven **essential nonzero** rank-one terms",
        "0304-3975(78)90045-2",
        "Johnson–McLoughlin",
        "10.1137/0215043",
        "arbitrary field `K`",
        "simultaneous permutation",
        "per-slot gauges",
        "`GL2(K)` sandwiching",
        "cyclic symmetry and transpose-reversal symmetry",
        "`(K*)^7`",
    ):
        require(marker in dependency,
                f"classification literature ledger omitted marker {marker!r}")
    require(
        "abstract of de Groote" in dependency
        and "not all of the field and action details" in dependency
        and "attributed transparently" in dependency,
        "de Groote ledger blurred direct abstract evidence and corroboration",
    )

    modules = (
        "u2_classification.py", "u2_lower_bound.py", "substitution_checker.py",
        "support_filtration.py", "phase5_checks.py",
    )
    for name in modules:
        tree = ast.parse((ROOT / name).read_text(encoding="utf-8"), filename=name)
        require(not any(isinstance(node, ast.Assert) for node in ast.walk(tree)),
                f"{name} contains an assert-based claim gate")

    import_statement = (
        "import u2_classification, u2_lower_bound, substitution_checker, "
        "support_filtration"
    )
    for optimized in (False, True):
        command = [sys.executable]
        if optimized:
            command.append("-O")
        command.extend(("-c", import_statement))
        completed = subprocess.run(
            command, cwd=ROOT, check=False, capture_output=True, text=True, timeout=15
        )
        mode = "optimized" if optimized else "normal"
        require_equal(completed.returncode, 0, f"Phase-5 {mode} import return code")
        require_equal(completed.stdout, "", f"Phase-5 {mode} import stdout")
        require_equal(completed.stderr, "", f"Phase-5 {mode} import stderr")


def run() -> None:
    check_factor_matroid_case_certificates()
    print("phase5 bounded factor-matroid case encoders and coverage gates [ok]")
    check_realization_residual_scalar_and_first_order()
    print("phase5 realization, residual, scalar, and first-order gates [ok]")
    check_lower_bound_constraint_encoder()
    print("phase5 intrinsic r<=6 constraint encoder/verifier gates [ok]")
    check_substitution_translation()
    print("phase5 typed substitution translation gates [ok]")
    check_support_filtration()
    print("phase5 field/locus-relative support-filtration gates [ok]")
    check_documents_and_operational_contract()
    print("phase5 theorem-boundary, mutation, resource, and import gates [ok]")
    print("PHASE 5 CHECKS PASS")


if __name__ == "__main__":
    try:
        run()
    except VerificationError as exc:
        raise SystemExit(f"PHASE 5 CHECKS FAIL: {exc}") from exc
