"""Integral Brent schemas and exact matrix-multiplication fixtures."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from exact_linalg import BaseRing, Scalar, Z
from tensor_scheme import (
    Decomposition,
    MatrixFormat,
    MatrixMultiplicationTarget,
    RankOneTerm,
    Tensor,
    TensorTypeError,
)


class BrentError(ValueError):
    """Invalid Brent fixture, target, or certificate operation."""


@dataclass(frozen=True)
class BrentEquation:
    coordinate: tuple[int, int, int]
    labels: tuple[str, str, str]
    target_coefficient: int


@dataclass(frozen=True)
class BrentSchema:
    """The integral coefficient equations for one matrix format."""

    matrix_format: MatrixFormat
    equations: tuple[BrentEquation, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.matrix_format, MatrixFormat):
            raise BrentError("Brent schema requires a MatrixFormat")
        target = matrix_multiplication_target(self.matrix_format, Z)
        space = target.tensor.space
        expected = tuple(
            BrentEquation(
                coordinate,
                tuple(space.factors[factor].basis[index]
                      for factor, index in enumerate(coordinate)),
                int(target.tensor.coefficient(coordinate)),
            )
            for coordinate in space.coordinates()
        )
        if not isinstance(self.equations, tuple) or self.equations != expected:
            raise BrentError(
                "Brent schema is not the exact canonical coordinate/label/target table"
            )

    @classmethod
    def for_format(cls, matrix_format: MatrixFormat) -> "BrentSchema":
        target = matrix_multiplication_target(matrix_format, Z)
        space = target.tensor.space
        equations = tuple(
            BrentEquation(
                coordinate,
                tuple(space.factors[factor].basis[index]
                      for factor, index in enumerate(coordinate)),
                int(target.tensor.coefficient(coordinate)),
            )
            for coordinate in space.coordinates()
        )
        return cls(matrix_format, equations)

    @property
    def equation_count(self) -> int:
        return len(self.equations)


@dataclass(frozen=True)
class BrentCheck:
    valid: bool
    residual: Tensor
    failing_coordinates: tuple[tuple[int, int, int], ...]
    failing_labels: tuple[tuple[str, str, str], ...]

    @property
    def first_failure(self) -> tuple[str, str, str] | None:
        return self.failing_labels[0] if self.failing_labels else None


def matrix_multiplication_target(
    matrix_format: MatrixFormat,
    ring: BaseRing = Z,
) -> MatrixMultiplicationTarget:
    return MatrixMultiplicationTarget(
        matrix_format, matrix_format.canonical_target_tensor(ring)
    )


def brent_residual(
    decomposition: Decomposition,
    target: MatrixMultiplicationTarget,
) -> Tensor:
    if decomposition.space != target.tensor.space:
        raise BrentError("decomposition and target inhabit different tensor spaces")
    return decomposition.expand() - target.tensor


def check_brent(
    decomposition: Decomposition,
    target: MatrixMultiplicationTarget,
) -> BrentCheck:
    residual = brent_residual(decomposition, target)
    failures = tuple(coordinate for coordinate, _ in residual.entries)
    labels = tuple(tuple(target.tensor.space.factors[factor].basis[index]
                         for factor, index in enumerate(coordinate))
                   for coordinate in failures)
    return BrentCheck(not failures, residual, failures, labels)  # type: ignore[arg-type]


def require_nonzero_term_locus(decomposition: Decomposition) -> None:
    try:
        decomposition.require_nonzero_presentation()
    except TensorTypeError as exc:
        raise BrentError(str(exc)) from exc


def naive_decomposition(
    matrix_format: MatrixFormat,
    ring: BaseRing = Z,
) -> Decomposition:
    space = matrix_format.tensor_space(ring)
    terms = []
    for i in range(matrix_format.m):
        for j in range(matrix_format.n):
            for k in range(matrix_format.p):
                factors = []
                for factor_index, coordinate in enumerate(((i, j), (j, k), (i, k))):
                    vector = [ring.zero] * space.factors[factor_index].dimension
                    vector[matrix_format.flat_index(factor_index, *coordinate)] = ring.one
                    factors.append(tuple(vector))
                terms.append(RankOneTerm(space, tuple(factors)))
    return Decomposition(space, tuple(terms))


def _form_vector(
    matrix_format: MatrixFormat,
    factor: int,
    coefficients: dict[tuple[int, int], int],
    ring: BaseRing,
) -> tuple[Scalar, ...]:
    vector = [ring.zero] * matrix_format.factor_dimensions[factor]
    for (row, column), value in coefficients.items():
        vector[matrix_format.flat_index(factor, row, column)] = ring.coerce(value)
    return tuple(vector)


def strassen_decomposition(ring: BaseRing = Z) -> Decomposition:
    matrix_format = MatrixFormat(2, 2, 2)
    space = matrix_format.tensor_space(ring)
    raw = (
        ({(0, 0): 1, (1, 1): 1}, {(0, 0): 1, (1, 1): 1}, {(0, 0): 1, (1, 1): 1}),
        ({(1, 0): 1, (1, 1): 1}, {(0, 0): 1}, {(1, 0): 1, (1, 1): -1}),
        ({(0, 0): 1}, {(0, 1): 1, (1, 1): -1}, {(0, 1): 1, (1, 1): 1}),
        ({(1, 1): 1}, {(1, 0): 1, (0, 0): -1}, {(0, 0): 1, (1, 0): 1}),
        ({(0, 0): 1, (0, 1): 1}, {(1, 1): 1}, {(0, 0): -1, (0, 1): 1}),
        ({(1, 0): 1, (0, 0): -1}, {(0, 0): 1, (0, 1): 1}, {(1, 1): 1}),
        ({(0, 1): 1, (1, 1): -1}, {(1, 0): 1, (1, 1): 1}, {(0, 0): 1}),
    )
    terms = tuple(RankOneTerm(space, tuple(
        _form_vector(matrix_format, factor, raw_term[factor], ring)
        for factor in range(3)
    )) for raw_term in raw)
    return Decomposition(space, terms)


def mutate_factor_coefficient(
    decomposition: Decomposition,
    term_index: int,
    factor_index: int,
    coefficient_index: int,
    delta: Scalar,
) -> Decomposition:
    if (not isinstance(term_index, int) or isinstance(term_index, bool)
            or not 0 <= term_index < decomposition.slot_count):
        raise BrentError("term index out of range")
    term = decomposition.terms[term_index]
    if (not isinstance(factor_index, int) or isinstance(factor_index, bool)
            or not 0 <= factor_index < len(term.factors)):
        raise BrentError("factor index out of range")
    factor = list(term.factors[factor_index])
    if (not isinstance(coefficient_index, int) or isinstance(coefficient_index, bool)
            or not 0 <= coefficient_index < len(factor)):
        raise BrentError("coefficient index out of range")
    factor[coefficient_index] = decomposition.space.ring.add(
        factor[coefficient_index], delta
    )
    factors = list(term.factors)
    factors[factor_index] = tuple(factor)
    return decomposition.replace_term(
        term_index, RankOneTerm(decomposition.space, tuple(factors))
    )


@dataclass(frozen=True)
class LowerBoundCertificate:
    """Opaque hook; construction alone does not certify a lower bound."""

    claimed_lower_bound: int
    verifier_id: str
    payload: object

    def __post_init__(self) -> None:
        if (not isinstance(self.claimed_lower_bound, int)
                or isinstance(self.claimed_lower_bound, bool)
                or self.claimed_lower_bound < 0):
            raise BrentError("claimed lower bound must be a nonnegative integer")
        if not isinstance(self.verifier_id, str) or not self.verifier_id.strip():
            raise BrentError("certificate verifier ID must be nonempty")


@dataclass(frozen=True)
class PresentationAssessment:
    slot_count: int
    nonzero_terms: bool
    satisfies_target: bool
    certified_lower_bound: int | None

    @property
    def certified_exact_rank(self) -> int | None:
        if (self.satisfies_target and self.nonzero_terms
                and self.certified_lower_bound == self.slot_count):
            return self.slot_count
        return None


def assess_presentation(
    decomposition: Decomposition,
    target: MatrixMultiplicationTarget,
    certificate: LowerBoundCertificate | None = None,
    verifier: Callable[[LowerBoundCertificate, MatrixMultiplicationTarget], bool] | None = None,
) -> PresentationAssessment:
    certified: int | None = None
    if certificate is not None:
        if verifier is None:
            raise BrentError("a lower-bound certificate requires an explicit verifier")
        if verifier(certificate, target):
            certified = certificate.claimed_lower_bound
        else:
            raise BrentError("lower-bound certificate was rejected")
    return PresentationAssessment(
        decomposition.slot_count,
        decomposition.is_nonzero_presentation,
        check_brent(decomposition, target).valid,
        certified,
    )


__all__ = [
    "BrentCheck", "BrentEquation", "BrentError", "BrentSchema",
    "LowerBoundCertificate", "PresentationAssessment", "assess_presentation",
    "brent_residual", "check_brent", "matrix_multiplication_target",
    "mutate_factor_coefficient", "naive_decomposition",
    "require_nonzero_term_locus", "strassen_decomposition",
]
