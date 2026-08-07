#!/usr/bin/env python3
"""Optimization-safe acceptance gates for the Phase-3 quotient layer."""

from __future__ import annotations

import ast
from collections.abc import Sequence as SequenceABC
from fractions import Fraction
from itertools import product
from pathlib import Path
import subprocess
import sys

import deformation as deformation_module
import finite_normal_form as finite_module
from brent import check_brent, matrix_multiplication_target, mutate_factor_coefficient
from deformation import (
    BrentJacobian,
    DeformationError,
    DirectionalDerivativeCertificate,
    OrbitTangentData,
    StabilizerLieAlgebra,
    TangentComplexReport,
    brent_jacobian,
    deformation_resource_preflight,
    directional_coefficient_derivative,
    directional_derivative_certificate,
    jacobian_directional_derivative,
    orbit_tangent_data,
    stabilizer_lie_algebra,
    tangent_complex_report,
)
from equivalence import FactorSymmetryWitness, GaugeWitness, SandwichWitness
from exact_linalg import BaseRing, Q, Z, determinant, rank
from finite_normal_form import (
    DECLARED_FINITE_GROUP_ELEMENTS,
    FORMAT_222,
    FiniteNormalFormCertificate,
    FiniteNormalFormError,
    StrassenCap2IntersectionReport,
    declared_orbit_rows,
    finite_normal_form,
    finite_normal_form_preflight,
    gl2_2_matrices,
    strassen_cap2_orbit_intersection,
)
from realization import (
    PluckerChart,
    PluckerFingerprint,
    ProjectiveChart,
    ProjectiveFingerprint,
    RealizationError,
    RealizationFingerprint,
    declared_plucker_chart,
    declared_projective_chart,
    plucker_fingerprint,
    projective_fingerprint,
    realization_fingerprint,
    realization_resource_preflight,
    same_declared_chart_fingerprint,
)
from tensor_scheme import Decomposition, MatrixFormat, RankOneTerm
from verification import VerificationError, require, require_rejected


ROOT = Path(__file__).resolve().parent
GF2 = BaseRing.prime_field(2)
GF3 = BaseRing.prime_field(3)


class _ExplodingOversizedSequence(SequenceABC[object]):
    """A length-only fixture that fails if a rejected value is materialized."""

    def __init__(self, size: int) -> None:
        self.size = size

    def __len__(self) -> int:
        return self.size

    def __getitem__(self, index: int) -> object:
        raise VerificationError(
            f"oversized hostile sequence was materialized at index {index}"
        )


def require_equal(actual: object, expected: object, label: str) -> None:
    require(actual == expected, f"{label}: got {actual!r}, expected {expected!r}")


def _mask_vector(mask: int) -> tuple[int, int, int, int]:
    return tuple((mask >> index) & 1 for index in range(4))  # type: ignore[return-value]


def _factor_mask(factor: tuple[object, ...]) -> int:
    output = 0
    for index, value in enumerate(factor):
        if GF2.coerce(value):  # type: ignore[arg-type]
            output |= 1 << index
    return output


def _gf2_rows(decomposition: Decomposition) -> tuple[tuple[int, int, int], ...]:
    return tuple(sorted(tuple(_factor_mask(factor) for factor in term.factors)
                        for term in decomposition.terms))  # type: ignore[return-value]


def _gf2_decomposition(
    rows: tuple[tuple[int, int, int], ...],
) -> Decomposition:
    space = FORMAT_222.tensor_space(GF2)
    return Decomposition(space, tuple(
        RankOneTerm(space, tuple(_mask_vector(mask) for mask in row))
        for row in rows
    ))


def _independent_witness_orbit(
    decomposition: Decomposition,
) -> tuple[tuple[tuple[int, int, int], ...], ...]:
    """Enumerate with Phase-1 witnesses, independently of the mask action table."""

    rows = set()
    matrices = gl2_2_matrices()
    for P, Q_matrix, R in product(matrices, repeat=3):
        sandwiched = SandwichWitness(
            FORMAT_222, GF2, P, Q_matrix, R
        ).apply(decomposition)
        for rotation in range(3):
            for reflected in (False, True):
                transformed = FactorSymmetryWitness(
                    FORMAT_222, rotation, reflected
                ).apply(sandwiched)
                rows.add(_gf2_rows(transformed))
    return tuple(sorted(rows))


def check_finite_normal_form() -> None:
    matrices = gl2_2_matrices()
    require_equal(len(matrices), 6, "GL(2,2) order")
    require_equal(len(set(matrices)), 6, "distinct GL(2,2) matrices")
    require(all(determinant(matrix, GF2) == GF2.one for matrix in matrices),
            "GL(2,2) enumeration contains a singular matrix")
    policy = finite_normal_form_preflight(FORMAT_222, GF2, 7)
    require_equal(policy["group_elements"], DECLARED_FINITE_GROUP_ELEMENTS,
                  "declared finite group element count")
    require_equal(DECLARED_FINITE_GROUP_ELEMENTS, 1296,
                  "GL(2,2)^3 times D6 order")

    from brent import strassen_decomposition

    source = strassen_decomposition(GF2)
    certificate = finite_normal_form(source)
    expected_rows = (
        (1, 1, 1),
        (2, 4, 15),
        (4, 15, 4),
        (10, 10, 12),
        (12, 12, 10),
        (14, 14, 14),
        (15, 2, 2),
    )
    require_equal(certificate.canonical_rows, expected_rows,
                  "Strassen declared-action normal form")
    require_equal(certificate.group_elements_enumerated, 1296,
                  "exhaustive finite group count")
    require_equal(certificate.orbit_size, 36, "Strassen declared orbit size")
    data = certificate.to_data()
    require(data["canonical"] is True and data["cutoff_used"] is False,
            "finite certificate lost exact-canonical scope")
    require(data["full_tensor_stabilizer_claimed"] is False,
            "finite certificate overclaimed the full tensor stabilizer")
    require(data["rational_equivalence_witness"] is False,
            "finite certificate became a rational witness")

    idempotent = finite_normal_form(certificate.canonical_decomposition)
    require_equal(idempotent.canonical_rows, certificate.canonical_rows,
                  "finite normal-form idempotence")
    orbit = declared_orbit_rows(source)
    require_equal(len(orbit), 36, "exhaustive unique Strassen orbit")
    for index, rows in enumerate(orbit):
        require_equal(
            finite_normal_form(_gf2_decomposition(rows)).canonical_rows,
            certificate.canonical_rows,
            f"normal form on Strassen orbit member {index}",
        )

    tiny = _gf2_decomposition(((1, 2, 4), (3, 5, 9)))
    independently_enumerated = _independent_witness_orbit(tiny)
    table_enumerated = declared_orbit_rows(tiny)
    require_equal(table_enumerated, independently_enumerated,
                  "tiny witness-based brute-force orbit")
    require_equal(finite_normal_form(tiny).canonical_rows,
                  independently_enumerated[0], "tiny brute-force orbit minimum")

    cap2 = strassen_cap2_orbit_intersection()
    require_equal(len(cap2.orbit_rows), 36, "cap-2 report orbit size")
    require_equal(len(cap2.cap2_rows), 4, "cap-2 orbit intersection size")
    require_equal(len(cap2.registered_leader_rows), 4,
                  "registered tight-cover leader count")
    require_equal(cap2.cap2_rows, cap2.registered_leader_rows,
                  "cap-2 intersection equals four registered leaders")
    cap_data = cap2.to_data()
    require(cap_data["full_tensor_stabilizer_claimed"] is False,
            "cap-2 report overclaimed full-stabilizer completeness")
    require(cap_data["rational_equivalence_witness"] is False,
            "cap-2 report became a rational witness")

    require_rejected(
        lambda: FiniteNormalFormCertificate(
            certificate.source,
            certificate.matrix_format,
            certificate.canonical_decomposition,
            certificate.canonical_rows,
            certificate.orbit_size,
            certificate.group_elements_enumerated - 1,
        ),
        label="truncated finite normal-form certificate",
        error=FiniteNormalFormError,
    )
    empty_certificate = finite_normal_form(
        Decomposition(FORMAT_222.tensor_space(GF2), ())
    )
    for field, orbit_size, group_count in (
        ("orbit", True, empty_certificate.group_elements_enumerated),
        ("group", empty_certificate.orbit_size, True),
    ):
        require_rejected(
            lambda orbit_size=orbit_size, group_count=group_count:
                FiniteNormalFormCertificate(
                    empty_certificate.source,
                    empty_certificate.matrix_format,
                    empty_certificate.canonical_decomposition,
                    empty_certificate.canonical_rows,
                    orbit_size,  # type: ignore[arg-type]
                    group_count,  # type: ignore[arg-type]
                ),
            label=f"boolean finite normal-form {field} count",
            error=FiniteNormalFormError,
        )
    require_rejected(
        lambda: StrassenCap2IntersectionReport(
            cap2.orbit_rows, cap2.cap2_rows[:-1], cap2.registered_leader_rows
        ),
        label="truncated cap-2 intersection certificate",
        error=FiniteNormalFormError,
    )
    require_rejected(
        lambda: StrassenCap2IntersectionReport(
            None, cap2.cap2_rows, cap2.registered_leader_rows  # type: ignore[arg-type]
        ),
        label="malformed cap-2 report sequence",
        error=FiniteNormalFormError,
    )

    for ring in (Q, Z, GF3):
        require_rejected(
            lambda ring=ring: finite_normal_form_preflight(FORMAT_222, ring, 7),
            label=f"unsupported finite normal-form ring {ring.label}",
            error=FiniteNormalFormError,
        )
    for matrix_format in (MatrixFormat(2, 2, 3), MatrixFormat(3, 3, 3)):
        require_rejected(
            lambda matrix_format=matrix_format: finite_normal_form_preflight(
                matrix_format, GF2, 7
            ),
            label=f"unsupported finite normal-form format {matrix_format.to_json()}",
            error=FiniteNormalFormError,
        )
    for slot_count in (True, -1, 65):
        require_rejected(
            lambda slot_count=slot_count: finite_normal_form_preflight(
                FORMAT_222, GF2, slot_count  # type: ignore[arg-type]
            ),
            label=f"invalid finite normal-form slot count {slot_count!r}",
            error=FiniteNormalFormError,
        )
    for cutoff in (0, 1, 1295, 1296, 2000):
        require_rejected(
            lambda cutoff=cutoff: finite_normal_form(
                source, group_element_cutoff=cutoff
            ),
            label=f"cutoff finite normal-form request {cutoff}",
            error=FiniteNormalFormError,
        )

    oversized = Decomposition(source.space, (source.terms[0],) * 65)
    original_enumerator = finite_module._sandwich_mask_actions

    def enumeration_must_not_start() -> object:
        raise VerificationError("finite enumeration started before hostile preflight")

    finite_module._sandwich_mask_actions = enumeration_must_not_start  # type: ignore[assignment]
    try:
        require_rejected(
            lambda: finite_module.finite_normal_form(oversized),
            label="oversized finite orbit before enumeration",
            error=FiniteNormalFormError,
        )
        require_rejected(
            lambda: finite_module.finite_normal_form(source, group_element_cutoff=1),
            label="cutoff finite orbit before enumeration",
            error=FiniteNormalFormError,
        )
    finally:
        finite_module._sandwich_mask_actions = original_enumerator  # type: ignore[assignment]


def _check_bounded_deformation_subprocess() -> None:
    code = r'''
import resource

memory = 256 * 1024 * 1024
resource.setrlimit(resource.RLIMIT_AS, (memory, memory))
resource.setrlimit(resource.RLIMIT_CPU, (5, 5))

from deformation import (
    DeformationError,
    brent_jacobian,
    deformation_resource_preflight,
    orbit_tangent_data,
    stabilizer_lie_algebra,
)
from exact_linalg import BaseRing
from tensor_scheme import Decomposition, MatrixFormat, RankOneTerm

gf2 = BaseRing.prime_field(2)
fmt = MatrixFormat(2, 2, 2)
policy = deformation_resource_preflight(fmt, gf2, 30)
if policy["slot_count"] != 30:
    raise SystemExit("accepted boundary policy changed")
space = fmt.tensor_space(gf2)
zero_term = RankOneTerm(space, ((0, 0, 0, 0),) * 3)
boundary = Decomposition(space, (zero_term,) * 30)
jacobian = brent_jacobian(boundary, fmt)
tangents = orbit_tangent_data(boundary, fmt)
stabilizer = stabilizer_lie_algebra(tangents)
if jacobian.variable_count != 360 or tangents.tangent_rank != 0 \
        or stabilizer.dimension != 72:
    raise SystemExit("accepted dense boundary certificate changed")
try:
    deformation_resource_preflight(fmt, gf2, 31)
except DeformationError:
    pass
else:
    raise SystemExit("over-bound 31-slot dense action was accepted")

fmt333 = MatrixFormat(3, 3, 3)
space333 = fmt333.tensor_space(gf2)
zero333 = RankOneTerm(space333, ((0,) * 9,) * 3)
hostile = Decomposition(space333, (zero333,) * 101)
try:
    brent_jacobian(hostile, fmt333)
except DeformationError as exc:
    if "elimination" not in str(exc):
        raise SystemExit("3x3 hostile case missed the elimination-work gate")
else:
    raise SystemExit("3x3 101-slot hostile dense Jacobian was accepted")
print("bounded dense deformation probes pass")
'''
    command = [sys.executable]
    if sys.flags.optimize:
        command.append("-O")
    command.extend(("-c", code))
    try:
        completed = subprocess.run(
            command,
            cwd=ROOT,
            check=False,
            capture_output=True,
            text=True,
            timeout=10,
        )
    except subprocess.TimeoutExpired as exc:
        raise VerificationError(
            "bounded deformation resource subprocess exceeded 10 seconds"
        ) from exc
    require_equal(completed.returncode, 0,
                  "bounded deformation resource subprocess return code")
    require_equal(completed.stdout, "bounded dense deformation probes pass\n",
                  "bounded deformation resource subprocess stdout")
    require_equal(completed.stderr, "",
                  "bounded deformation resource subprocess stderr")


def check_deformation_complex() -> None:
    from brent import strassen_decomposition

    source = strassen_decomposition(Q)
    original_rank = deformation_module.rank
    jacobian_rank_calls = 0

    def counted_rank(matrix: object, ring: BaseRing) -> int:
        nonlocal jacobian_rank_calls
        jacobian_rank_calls += 1
        return original_rank(matrix, ring)  # type: ignore[arg-type]

    deformation_module.rank = counted_rank  # type: ignore[assignment]
    try:
        jacobian = brent_jacobian(source, FORMAT_222)
    finally:
        deformation_module.rank = original_rank
    require_equal(jacobian_rank_calls, 1,
                  "single Jacobian elimination in the factory/certificate path")
    require_equal(jacobian.equation_count, 64, "Q Strassen Brent equation count")
    require_equal(jacobian.variable_count, 84, "Q Strassen variable count")
    require_equal(jacobian.coefficient_rank, 61, "Q Strassen Jacobian rank")
    require_equal(jacobian.nullity, 23, "Q Strassen Jacobian nullity")
    require_equal(rank(jacobian.entries, Q), 61,
                  "independently recomputed Q Jacobian rank")

    for index in range(jacobian.variable_count):
        direction = tuple(Q.one if coordinate == index else Q.zero
                          for coordinate in range(jacobian.variable_count))
        require_equal(
            jacobian_directional_derivative(jacobian, direction),
            directional_coefficient_derivative(source, FORMAT_222, direction),
            f"coordinate directional derivative {index}",
        )
    dense_direction = tuple(
        Fraction((index % 7) - 3, (index % 5) + 1)
        for index in range(jacobian.variable_count)
    )
    derivative_certificate = directional_derivative_certificate(
        jacobian, dense_direction
    )
    require(derivative_certificate.agrees,
            "independent dense directional derivative paths disagree")

    mutated_entries = [list(row) for row in jacobian.entries]
    mutated_entries[0][0] = Q.add(mutated_entries[0][0], Q.one)
    require_rejected(
        lambda: BrentJacobian(
            jacobian.source,
            jacobian.matrix_format,
            jacobian.equation_coordinates,
            jacobian.variables,
            tuple(tuple(row) for row in mutated_entries),
            jacobian.coefficient_rank,
            jacobian.nullity,
            jacobian.construction,
        ),
        label="one-entry Jacobian corruption",
        error=DeformationError,
    )
    wrong_derivative = list(derivative_certificate.via_jacobian)
    wrong_derivative[0] = Q.add(wrong_derivative[0], Q.one)
    require_rejected(
        lambda: DirectionalDerivativeCertificate(
            jacobian,
            derivative_certificate.direction,
            tuple(wrong_derivative),
            derivative_certificate.via_directional_coefficient_rule,
        ),
        label="corrupted directional derivative certificate",
        error=DeformationError,
    )
    floating_direction = list(derivative_certificate.direction)
    floating_direction[0] = float(floating_direction[0])  # type: ignore[list-item]
    require_rejected(
        lambda: directional_derivative_certificate(jacobian, floating_direction),
        label="floating-point deformation direction",
        error=DeformationError,
    )
    floating_derivative = list(derivative_certificate.via_jacobian)
    floating_derivative[0] = float(floating_derivative[0])  # type: ignore[list-item]
    require_rejected(
        lambda: DirectionalDerivativeCertificate(
            jacobian,
            derivative_certificate.direction,
            tuple(floating_derivative),  # type: ignore[arg-type]
            derivative_certificate.via_directional_coefficient_rule,
        ),
        label="floating-point derivative certificate vector",
        error=DeformationError,
    )
    for label, action in (
        (
            "None Jacobian directional input",
            lambda: jacobian_directional_derivative(
                jacobian, None  # type: ignore[arg-type]
            ),
        ),
        (
            "None coefficient directional input",
            lambda: directional_coefficient_derivative(
                source, FORMAT_222, None  # type: ignore[arg-type]
            ),
        ),
        (
            "untyped directional certificate Jacobian",
            lambda: directional_derivative_certificate(
                None, ()  # type: ignore[arg-type]
            ),
        ),
        (
            "None supplied derivative vector",
            lambda: DirectionalDerivativeCertificate(
                jacobian,
                derivative_certificate.direction,
                None,  # type: ignore[arg-type]
                derivative_certificate.via_directional_coefficient_rule,
            ),
        ),
    ):
        require_rejected(action, label=label, error=DeformationError)

    original_action_elimination = deformation_module._action_rank_and_parameter_kernel
    action_elimination_calls = 0

    def counted_action_elimination(
        directions: object, variable_count: int, ring: BaseRing
    ) -> object:
        nonlocal action_elimination_calls
        action_elimination_calls += 1
        return original_action_elimination(
            directions, variable_count, ring  # type: ignore[arg-type]
        )

    deformation_module._action_rank_and_parameter_kernel = (  # type: ignore[assignment]
        counted_action_elimination
    )
    try:
        tangents = orbit_tangent_data(source, FORMAT_222)
        stabilizer = stabilizer_lie_algebra(tangents)
    finally:
        deformation_module._action_rank_and_parameter_kernel = (  # type: ignore[assignment]
            original_action_elimination
        )
    require_equal(action_elimination_calls, 1,
                  "single combined action-rank/kernel elimination")
    report = TangentComplexReport(
        jacobian, tangents, stabilizer, jacobian.nullity - tangents.tangent_rank
    )
    require_equal(tangents.term_gauge_generator_count, 14,
                  "term-gauge infinitesimal generator count")
    require_equal(tangents.sandwich_generator_count, 12,
                  "sandwich infinitesimal generator count")
    require_equal(len(tangents.directions), 26,
                  "total infinitesimal action generator count")
    require_equal(tangents.tangent_rank, 23, "Q orbit-tangent rank")
    require_equal(stabilizer.dimension, 3, "Q stabilizer Lie dimension")
    require_equal(report.first_order_quotient_dimension, 0,
                  "Q first-order quotient dimension")
    zero = (Q.zero,) * jacobian.equation_count
    for label, direction in zip(tangents.generator_labels, tangents.directions):
        require_equal(jacobian_directional_derivative(jacobian, direction), zero,
                      f"action generator {label} lies in ker(J)")
    report_data = report.to_data()
    require(report_data["local_dimension_inferred"] is False,
            "first-order report inferred a local dimension")
    require(report_data["coarse_moduli_dimension_inferred"] is False,
            "first-order report inferred a coarse dimension")
    require("First-order quotient" in report_data["warning"],  # type: ignore[operator]
            "first-order report lost its dimension warning")

    empty_source = Decomposition(FORMAT_222.tensor_space(Q), ())
    empty_jacobian = brent_jacobian(empty_source, FORMAT_222)
    empty_tangents = orbit_tangent_data(empty_source, FORMAT_222)
    empty_stabilizer = stabilizer_lie_algebra(empty_tangents)
    standard_parameter_basis = tuple(
        tuple(Q.one if row == column else Q.zero for column in range(12))
        for row in range(12)
    )
    require_equal(empty_jacobian.variable_count, 0,
                  "empty decomposition Jacobian variable count")
    require_equal(empty_jacobian.coefficient_rank, 0,
                  "empty decomposition Jacobian rank")
    require_equal(empty_tangents.tangent_rank, 0,
                  "empty decomposition action rank")
    require_equal(len(empty_tangents.directions), 12,  # type: ignore[arg-type]
                  "empty decomposition sandwich parameter count")
    require(all(direction == () for direction in empty_tangents.directions),  # type: ignore[union-attr]
            "empty decomposition action directions are not zero vectors")
    require_equal(empty_tangents.parameter_kernel_basis, standard_parameter_basis,
                  "empty decomposition action parameter kernel")
    require_equal(empty_stabilizer.dimension, 12,
                  "empty decomposition stabilizer dimension")
    direct_empty_tangents = OrbitTangentData(
        empty_source,
        FORMAT_222,
        empty_tangents.variables,
        empty_tangents.generator_labels,
        empty_tangents.generator_kinds,
        empty_tangents.directions,
        0,
        standard_parameter_basis,
    )
    direct_empty_stabilizer = StabilizerLieAlgebra(
        direct_empty_tangents, standard_parameter_basis, 12
    )
    require_equal(direct_empty_stabilizer, empty_stabilizer,
                  "direct/factory empty stabilizer agreement")
    require_rejected(
        lambda: TangentComplexReport(
            empty_jacobian, empty_tangents, empty_stabilizer, 0
        ),
        label="tangent complex at the non-Brent empty decomposition",
        error=DeformationError,
    )

    mismatched_format = MatrixFormat(2, 2, 3)
    original_generator_data = deformation_module._action_generator_data
    original_direction_parts = deformation_module._direction_parts

    def forbidden_action_work(*_args: object) -> object:
        raise VerificationError("action work started before source/format validation")

    def forbidden_direction_work(*_args: object) -> object:
        raise VerificationError("direction work started before source/format validation")

    deformation_module._action_generator_data = forbidden_action_work  # type: ignore[assignment]
    deformation_module._direction_parts = forbidden_direction_work  # type: ignore[assignment]
    try:
        require_rejected(
            lambda: orbit_tangent_data(source, mismatched_format),
            label="orbit tangent source/format mismatch before action work",
            error=DeformationError,
        )
        require_rejected(
            lambda: directional_coefficient_derivative(
                source, mismatched_format, None  # type: ignore[arg-type]
            ),
            label="directional source/format mismatch before direction work",
            error=DeformationError,
        )
    finally:
        deformation_module._action_generator_data = original_generator_data  # type: ignore[assignment]
        deformation_module._direction_parts = original_direction_parts  # type: ignore[assignment]

    extreme_format = MatrixFormat(1, 1_000_000, 1)
    original_tensor_space = MatrixFormat.tensor_space

    def forbidden_extreme_tensor_space(
        matrix_format: MatrixFormat, ring: BaseRing = Z
    ) -> object:
        if matrix_format == extreme_format:
            raise VerificationError(
                "extreme tensor space was built before deformation resource preflight"
            )
        return original_tensor_space(matrix_format, ring)

    MatrixFormat.tensor_space = forbidden_extreme_tensor_space  # type: ignore[assignment]
    extreme_entry_points = (
        ("extreme Brent Jacobian factory", lambda: brent_jacobian(
            source, extreme_format
        )),
        ("extreme directional derivative factory", lambda:
            directional_coefficient_derivative(
                source, extreme_format, None  # type: ignore[arg-type]
            )),
        ("extreme orbit tangent factory", lambda: orbit_tangent_data(
            source, extreme_format
        )),
        ("extreme tangent-complex factory", lambda: tangent_complex_report(
            source, extreme_format
        )),
        ("extreme direct Jacobian certificate", lambda: BrentJacobian(
            source, extreme_format, (), (), None, None, None
        )),
        ("extreme direct orbit certificate", lambda: OrbitTangentData(
            source, extreme_format
        )),
    )
    try:
        for label, action in extreme_entry_points:
            require_rejected(action, label=label, error=DeformationError)
    finally:
        MatrixFormat.tensor_space = original_tensor_space  # type: ignore[assignment]

    corrupted_directions = [list(direction) for direction in tangents.directions]
    corrupted_directions[0][0] = Q.add(corrupted_directions[0][0], Q.one)
    require_rejected(
        lambda: OrbitTangentData(
            tangents.source,
            tangents.matrix_format,
            tangents.variables,
            tangents.generator_labels,
            tangents.generator_kinds,
            tuple(tuple(direction) for direction in corrupted_directions),
            tangents.tangent_rank,
        ),
        label="corrupted infinitesimal action generator",
        error=DeformationError,
    )
    require_rejected(
        lambda: StabilizerLieAlgebra(
            tangents,
            stabilizer.parameter_kernel_basis,
            stabilizer.dimension + 1,
        ),
        label="corrupted stabilizer Lie dimension",
        error=DeformationError,
    )
    require_rejected(
        lambda: TangentComplexReport(jacobian, tangents, stabilizer, 1),
        label="corrupted first-order quotient dimension",
        error=DeformationError,
    )
    nonkernel_direction = tuple(Q.one if index == 0 else Q.zero
                                for index in range(jacobian.variable_count))
    require(jacobian_directional_derivative(jacobian, nonkernel_direction) != zero,
            "negative kernel fixture unexpectedly lies in ker(J)")

    mutated_source = mutate_factor_coefficient(source, 0, 0, 1, Q.one)
    require(not check_brent(
        mutated_source, matrix_multiplication_target(FORMAT_222, Q)
    ).valid, "mutated deformation fixture still satisfies Brent")
    require_rejected(
        lambda: tangent_complex_report(mutated_source, FORMAT_222),
        label="tangent-complex report at a non-Brent point",
        error=DeformationError,
    )

    gf2_report = tangent_complex_report(strassen_decomposition(GF2), FORMAT_222)
    gf2_data = gf2_report.to_data()
    require_equal(gf2_data["coefficient_field"], "GF(2)",
                  "positive-characteristic report field")
    require_equal(gf2_data["characteristic"], 2,
                  "positive-characteristic report characteristic")
    require_equal(
        gf2_report.jacobian.coefficient_rank,
        rank(gf2_report.jacobian.entries, GF2),
        "GF(2) Jacobian rank recomputed in GF(2)",
    )
    require("recomputed" in gf2_data["rank_scope"],  # type: ignore[operator]
            "positive-characteristic report suggests inherited ranks")

    boundary_policy = deformation_resource_preflight(FORMAT_222, Q, 30)
    require_equal(boundary_policy["jacobian_rank_elimination_work"], 1_474_560,
                  "accepted-boundary Jacobian elimination budget")
    require_equal(
        boundary_policy["action_rank_and_kernel_elimination_work"],
        1_866_240,
        "accepted-boundary action/kernel elimination budget",
    )
    require_equal(
        boundary_policy["factory_dense_eliminations"],
        {"Jacobian_rank": 1, "combined_action_rank_and_parameter_kernel": 1},
        "factory elimination-count policy",
    )
    require(boundary_policy["future_Phase6_large_sparse_path_implemented_here"] is False,
            "dense Phase-3 path claimed future Phase-6 sparse support")
    require("Phase6" in boundary_policy["scalability_scope"],  # type: ignore[operator]
            "dense resource policy lost the future Phase-6 boundary")
    require_rejected(
        lambda: deformation_resource_preflight(FORMAT_222, Q, 31),
        label="first slot above the accepted <2,2,2> dense boundary",
        error=DeformationError,
    )
    try:
        deformation_resource_preflight(MatrixFormat(3, 3, 3), GF2, 101)
    except DeformationError as exc:
        require("elimination" in str(exc),
                "<3,3,3> hostile case missed the elimination-work gate")
    else:
        raise VerificationError("<3,3,3> GF(2) 101-slot dense case was accepted")
    _check_bounded_deformation_subprocess()

    for slot_count in (True, -1, 342):
        require_rejected(
            lambda slot_count=slot_count: deformation_resource_preflight(
                FORMAT_222, Q, slot_count  # type: ignore[arg-type]
            ),
            label=f"invalid deformation slot count {slot_count!r}",
            error=DeformationError,
        )
    for matrix_format in (MatrixFormat(4, 4, 4), MatrixFormat(10, 10, 10)):
        require_rejected(
            lambda matrix_format=matrix_format: deformation_resource_preflight(
                matrix_format, Q, 1
            ),
            label=f"oversized deformation format {matrix_format.to_json()}",
            error=DeformationError,
        )
    require_rejected(
        lambda: deformation_resource_preflight(MatrixFormat(3, 3, 3), Q, 102),
        label="oversized dense Jacobian allocation",
        error=DeformationError,
    )
    require_rejected(
        lambda: deformation_resource_preflight(FORMAT_222, Z, 7),
        label="integral deformation rank without explicit base change",
        error=DeformationError,
    )
    require_rejected(
        lambda: brent_jacobian(source, MatrixFormat(2, 2, 3)),
        label="Jacobian source/format mismatch",
        error=DeformationError,
    )


def _replace_projective_value(
    fingerprint: ProjectiveFingerprint,
) -> tuple[tuple[tuple[object, ...], tuple[object, ...], tuple[object, ...]], ...]:
    rows = [[list(factor) for factor in term]
            for term in fingerprint.normalized_rows]
    rows[0][0][1] = fingerprint.source.space.ring.add(rows[0][0][1], 1)
    return tuple(tuple(tuple(factor) for factor in term) for term in rows)  # type: ignore[return-value]


def _replace_plucker_value(
    fingerprint: PluckerFingerprint,
) -> tuple[tuple[tuple[tuple[int, ...], object], ...], ...]:
    coordinates = [list(factor) for factor in fingerprint.coordinates]
    subset, value = coordinates[0][0]
    coordinates[0][0] = (
        subset, fingerprint.projective.source.space.ring.add(value, 1)
    )
    return tuple(tuple(factor) for factor in coordinates)


def check_realization_filters() -> None:
    from brent import strassen_decomposition

    source = strassen_decomposition(Q)
    fingerprint = realization_fingerprint(source)
    require_equal(fingerprint.plucker.chart.factor_ranks, (4, 4, 4),
                  "Strassen projective factor ranks")
    require_equal(tuple(len(factor) for factor in fingerprint.plucker.coordinates),
                  (35, 35, 35), "Strassen affine Pluecker coordinate counts")
    data = fingerprint.to_data()
    require(data["filter_only"] is True,
            "realization fingerprint lost filter-only scope")
    require(data["complete_normal_form"] is False,
            "realization fingerprint claimed a complete normal form")
    require(data["canonical_chart"] is False,
            "realization fingerprint claimed a canonical chart")
    require(data["global_realization_strata_classified"] is False,
            "realization fingerprint claimed global strata")
    require(data["rational_equivalence_witness"] is False,
            "realization fingerprint became a rational witness")
    require_equal(fingerprint.to_data(), fingerprint.to_data(),
                  "deterministic realization serialization")

    scales = (
        (2, -3), (-1, 5), (3, 2), (4, -1),
        (-2, -5), (7, 3), (-4, 9),
    )
    gauged = GaugeWitness(Q, scales).apply(source)
    gauged_projective = projective_fingerprint(
        gauged, chart=fingerprint.projective.chart
    )
    gauged_plucker = plucker_fingerprint(
        gauged_projective, chart=fingerprint.plucker.chart
    )
    gauged_fingerprint = RealizationFingerprint(gauged_projective, gauged_plucker)
    require(same_declared_chart_fingerprint(fingerprint, gauged_fingerprint),
            "declared-chart realization filter is not term-gauge invariant")

    mutated = mutate_factor_coefficient(source, 0, 0, 1, Q.one)
    mutated_projective = projective_fingerprint(
        mutated, chart=fingerprint.projective.chart
    )
    mutated_plucker = plucker_fingerprint(
        mutated_projective, chart=fingerprint.plucker.chart
    )
    mutated_fingerprint = RealizationFingerprint(mutated_projective, mutated_plucker)
    require(not same_declared_chart_fingerprint(fingerprint, mutated_fingerprint),
            "coefficient mutation did not change the realization filter")

    alternate_pivots = [list(row)
                        for row in fingerprint.projective.chart.pivot_coordinates]
    alternate_pivots[0][0] = 3
    alternate_chart = declared_projective_chart(
        source,
        ground_labels=fingerprint.projective.chart.ground_labels,
        pivot_coordinates=alternate_pivots,
    )
    alternate_projective = projective_fingerprint(source, chart=alternate_chart)
    alternate_fingerprint = RealizationFingerprint(
        alternate_projective, plucker_fingerprint(alternate_projective)
    )
    require_rejected(
        lambda: same_declared_chart_fingerprint(
            fingerprint, alternate_fingerprint
        ),
        label="comparison across different declared realization charts",
        error=RealizationError,
    )

    require_rejected(
        lambda: ProjectiveFingerprint(
            fingerprint.projective.source,
            fingerprint.projective.chart,
            _replace_projective_value(fingerprint.projective),
        ),
        label="corrupted projective fingerprint coordinate",
        error=RealizationError,
    )
    require_rejected(
        lambda: PluckerFingerprint(
            fingerprint.plucker.projective,
            fingerprint.plucker.chart,
            _replace_plucker_value(fingerprint.plucker),
        ),
        label="corrupted Pluecker fingerprint coordinate",
        error=RealizationError,
    )
    require_rejected(
        lambda: RealizationFingerprint(
            fingerprint.projective, gauged_fingerprint.plucker
        ),
        label="realization fingerprint with mismatched components",
        error=RealizationError,
    )

    foreign_basis_chart = ProjectiveChart(
        Q,
        fingerprint.projective.chart.ground_labels,
        (
            fingerprint.projective.chart.factor_basis_labels[0] + ("a_extra",),
            fingerprint.projective.chart.factor_basis_labels[1],
            fingerprint.projective.chart.factor_basis_labels[2],
        ),
        tuple((4, row[1], row[2])
              for row in fingerprint.projective.chart.pivot_coordinates),
        "hostile_incompatible_basis_fixture",
    )
    require_rejected(
        lambda: projective_fingerprint(source, chart=foreign_basis_chart),
        label="projective chart with incompatible ambient basis",
        error=RealizationError,
    )
    require_rejected(
        lambda: projective_fingerprint(source, chart=object()),  # type: ignore[arg-type]
        label="untyped projective chart",
        error=RealizationError,
    )

    wrong_rank_chart = PluckerChart(
        fingerprint.plucker.chart.ground_size,
        (3, 4, 4),
        ((0, 1, 2),) + fingerprint.plucker.chart.ambient_coordinate_rows[1:],
        ((0, 1, 2),) + fingerprint.plucker.chart.reference_ground_subsets[1:],
    )
    require_rejected(
        lambda: plucker_fingerprint(
            fingerprint.projective, chart=wrong_rank_chart
        ),
        label="declared Pluecker rank below the actual configuration rank",
        error=RealizationError,
    )
    require_rejected(
        lambda: plucker_fingerprint(
            fingerprint.projective, chart=object()  # type: ignore[arg-type]
        ),
        label="untyped Pluecker chart",
        error=RealizationError,
    )

    bad_chart = PluckerChart(
        fingerprint.plucker.chart.ground_size,
        fingerprint.plucker.chart.factor_ranks,
        ((4, 5, 6, 7),) + fingerprint.plucker.chart.ambient_coordinate_rows[1:],
        fingerprint.plucker.chart.reference_ground_subsets,
    )
    require_rejected(
        lambda: plucker_fingerprint(fingerprint.projective, chart=bad_chart),
        label="out-of-range ambient row in declared Pluecker chart",
        error=RealizationError,
    )

    first_term = source.terms[0]
    zero_factor = RankOneTerm(
        source.space,
        ((Q.zero,) * 4, first_term.factors[1], first_term.factors[2]),
    )
    zero_source = source.replace_term(0, zero_factor)
    require_rejected(
        lambda: declared_projective_chart(zero_source),
        label="projective chart on a zero factor",
        error=RealizationError,
    )
    require_rejected(
        lambda: declared_projective_chart(
            source, ground_labels=("same",) * source.slot_count
        ),
        label="duplicate projective ground labels",
        error=RealizationError,
    )
    vanishing_pivots = [list(row)
                        for row in fingerprint.projective.chart.pivot_coordinates]
    vanishing_pivots[1][1] = 1
    require_rejected(
        lambda: declared_projective_chart(
            source, pivot_coordinates=vanishing_pivots
        ),
        label="vanishing caller-supplied projective pivot",
        error=RealizationError,
    )

    projective_chart = fingerprint.projective.chart
    for quoted in ("quoted", b"quoted"):
        projective_cases = (
            lambda quoted=quoted: ProjectiveChart(
                Q,
                quoted,  # type: ignore[arg-type]
                projective_chart.factor_basis_labels,
                projective_chart.pivot_coordinates,
                "quoted_ground",
            ),
            lambda quoted=quoted: ProjectiveChart(
                Q,
                projective_chart.ground_labels,
                quoted,  # type: ignore[arg-type]
                projective_chart.pivot_coordinates,
                "quoted_outer_bases",
            ),
            lambda quoted=quoted: ProjectiveChart(
                Q,
                projective_chart.ground_labels,
                (quoted,) + projective_chart.factor_basis_labels[1:],  # type: ignore[operator]
                projective_chart.pivot_coordinates,
                "quoted_nested_basis",
            ),
            lambda quoted=quoted: ProjectiveChart(
                Q,
                projective_chart.ground_labels,
                projective_chart.factor_basis_labels,
                quoted,  # type: ignore[arg-type]
                "quoted_outer_pivots",
            ),
            lambda quoted=quoted: ProjectiveChart(
                Q,
                projective_chart.ground_labels,
                projective_chart.factor_basis_labels,
                (quoted,) + projective_chart.pivot_coordinates[1:],  # type: ignore[operator]
                "quoted_nested_pivot",
            ),
        )
        for index, action in enumerate(projective_cases):
            require_rejected(
                action,
                label=f"quoted projective sequence boundary {quoted!r}/{index}",
                error=RealizationError,
            )
        require_rejected(
            lambda quoted=quoted: realization_resource_preflight(
                quoted, 7  # type: ignore[arg-type]
            ),
            label=f"quoted realization dimensions {quoted!r}",
            error=RealizationError,
        )

    require_rejected(
        lambda: realization_resource_preflight(
            _ExplodingOversizedSequence(4), 7  # type: ignore[arg-type]
        ),
        label="oversized factor-dimension shell before materialization",
        error=RealizationError,
    )
    require_rejected(
        lambda: ProjectiveChart(
            Q,
            _ExplodingOversizedSequence(13),  # type: ignore[arg-type]
            projective_chart.factor_basis_labels,
            projective_chart.pivot_coordinates,
            "oversized_ground_shell",
        ),
        label="oversized ground-label shell before materialization",
        error=RealizationError,
    )
    require_rejected(
        lambda: ProjectiveChart(
            Q,
            projective_chart.ground_labels,
            (
                _ExplodingOversizedSequence(82),
                projective_chart.factor_basis_labels[1],
                projective_chart.factor_basis_labels[2],
            ),  # type: ignore[arg-type]
            projective_chart.pivot_coordinates,
            "oversized_nested_basis_shell",
        ),
        label="oversized nested factor basis before materialization",
        error=RealizationError,
    )
    require_rejected(
        lambda: ProjectiveChart(
            Q,
            projective_chart.ground_labels,
            projective_chart.factor_basis_labels,
            (_ExplodingOversizedSequence(4),)
            + projective_chart.pivot_coordinates[1:],  # type: ignore[arg-type]
            "oversized_nested_pivot_shell",
        ),
        label="oversized nested pivot row before materialization",
        error=RealizationError,
    )
    require_rejected(
        lambda: declared_projective_chart(
            source,
            pivot_coordinates=_ExplodingOversizedSequence(13),  # type: ignore[arg-type]
        ),
        label="oversized declared pivot shell before materialization",
        error=RealizationError,
    )

    zero_rank_chart = PluckerChart(
        0, (0, 0, 0), ((), (), ()), ((), (), ())
    )
    require_equal(zero_rank_chart.factor_ranks, (0, 0, 0),
                  "valid zero-rank Pluecker chart")
    require_rejected(
        lambda: PluckerChart(
            0,
            (0, 0, 0),
            _ExplodingOversizedSequence(4),  # type: ignore[arg-type]
            ((), (), ()),
        ),
        label="oversized Pluecker outer shell before materialization",
        error=RealizationError,
    )
    for quoted in ("", b""):
        plucker_cases = (
            lambda quoted=quoted: PluckerChart(
                0, quoted, ((), (), ()), ((), (), ())  # type: ignore[arg-type]
            ),
            lambda quoted=quoted: PluckerChart(
                0, (0, 0, 0), quoted, ((), (), ())  # type: ignore[arg-type]
            ),
            lambda quoted=quoted: PluckerChart(
                0, (0, 0, 0), (quoted, (), ()), ((), (), ())  # type: ignore[arg-type]
            ),
            lambda quoted=quoted: PluckerChart(
                0, (0, 0, 0), ((), (), ()), quoted  # type: ignore[arg-type]
            ),
            lambda quoted=quoted: PluckerChart(
                0, (0, 0, 0), ((), (), ()), (quoted, (), ())  # type: ignore[arg-type]
            ),
        )
        for index, action in enumerate(plucker_cases):
            require_rejected(
                action,
                label=f"quoted zero-rank Pluecker boundary {quoted!r}/{index}",
                error=RealizationError,
            )

    empty_realization_source = Decomposition(FORMAT_222.tensor_space(Q), ())
    empty_realization = realization_fingerprint(empty_realization_source)
    require_equal(empty_realization.plucker.chart.factor_ranks, (0, 0, 0),
                  "empty realization factor ranks")
    require_equal(
        tuple(len(factor) for factor in empty_realization.plucker.coordinates),
        (1, 1, 1),
        "empty realization normalized zero-rank coordinates",
    )
    require_rejected(
        lambda: ProjectiveFingerprint(
            empty_realization_source,
            empty_realization.projective.chart,
            "",  # type: ignore[arg-type]
        ),
        label="quoted empty projective fingerprint rows",
        error=RealizationError,
    )
    require_rejected(
        lambda: PluckerFingerprint(
            empty_realization.projective,
            empty_realization.plucker.chart,
            "",  # type: ignore[arg-type]
        ),
        label="quoted empty Pluecker fingerprint coordinates",
        error=RealizationError,
    )
    require_rejected(
        lambda: PluckerFingerprint(
            empty_realization.projective,
            empty_realization.plucker.chart,
            ("x",) + empty_realization.plucker.coordinates[1:],  # type: ignore[arg-type]
        ),
        label="quoted nested zero-rank Pluecker coordinates",
        error=RealizationError,
    )

    gf2_fingerprint = realization_fingerprint(strassen_decomposition(GF2))
    require_equal(gf2_fingerprint.projective.chart.coefficient_field, GF2,
                  "GF(2) realization chart field")
    require(all(value in (0, 1)
                for factor in gf2_fingerprint.plucker.coordinates
                for _, value in factor),
            "GF(2) realization coordinates escaped their declared field")

    for dimensions, ground_size in (
        ((4, 4), 7), ((4, 4, 4), True), ((4, 4, 4), 13),
        ((82, 4, 4), 7), ((81, 81, 81), 12),
    ):
        require_rejected(
            lambda dimensions=dimensions, ground_size=ground_size:
                realization_resource_preflight(dimensions, ground_size),  # type: ignore[arg-type]
            label=f"invalid realization preflight {dimensions!r}/{ground_size!r}",
            error=RealizationError,
        )
    require_rejected(
        lambda: realization_fingerprint(strassen_decomposition(Z)),
        label="integral projective normalization without base change",
        error=RealizationError,
    )
    require_rejected(
        lambda: declared_plucker_chart(object()),  # type: ignore[arg-type]
        label="untyped Pluecker chart source",
        error=RealizationError,
    )


def check_operational_contract() -> None:
    modules = (
        "finite_normal_form.py", "deformation.py", "realization.py",
        "phase3_checks.py",
    )
    for name in modules:
        tree = ast.parse((ROOT / name).read_text(encoding="utf-8"), filename=name)
        require(not any(isinstance(node, ast.Assert) for node in ast.walk(tree)),
                f"{name} contains an assert-based claim gate")
    for optimized in (False, True):
        command = [sys.executable]
        if optimized:
            command.append("-O")
        command.extend((
            "-c",
            "import finite_normal_form, deformation, realization",
        ))
        completed = subprocess.run(
            command,
            cwd=ROOT,
            check=False,
            capture_output=True,
            text=True,
        )
        mode = "optimized" if optimized else "normal"
        require_equal(completed.returncode, 0, f"Phase-3 {mode} import return code")
        require_equal(completed.stdout, "", f"Phase-3 {mode} import stdout")
        require_equal(completed.stderr, "", f"Phase-3 {mode} import stderr")


def run() -> None:
    check_finite_normal_form()
    print("phase3 exact finite orbit, normal form, and cap-2 intersection gates [ok]")
    check_deformation_complex()
    print("phase3 exact Jacobian, derivative, and tangent-complex gates [ok]")
    check_realization_filters()
    print("phase3 declared-chart projective and Pluecker filter gates [ok]")
    check_operational_contract()
    print("phase3 mutation, resource, optimized, and silent-import gates [ok]")
    print("PHASE 3 CHECKS PASS")


if __name__ == "__main__":
    try:
        run()
    except VerificationError as exc:
        raise SystemExit(f"PHASE 3 CHECKS FAIL: {exc}") from exc
