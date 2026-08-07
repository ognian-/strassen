"""Exact typed tensor operations and one-parameter certificates.

Kronecker product, direct sum, and factor restriction transform both a
presentation and its distinguished target.  Laurent orbit degenerations and
border decompositions use different witness and certificate classes.
"""

from __future__ import annotations

from collections.abc import Mapping as MappingABC
from dataclasses import dataclass
from itertools import islice, product
from typing import Sequence

from brent import matrix_multiplication_target
from exact_linalg import (
    BaseRing,
    ExactArithmeticError,
    Scalar,
    matrix_vector_multiply,
)
from laurent import (
    LaurentError,
    LaurentPolynomial,
    MAX_LAURENT_MATRIX_SIZE,
    laurent_matrix_determinant,
    laurent_product,
)
from relations import (
    BorderDecompositionWitness,
    OrbitDegenerationWitness,
    RestrictionWitness,
)
from tensor_scheme import (
    Decomposition,
    FactorSpace,
    MatrixFormat,
    RankOneTerm,
    Tensor,
    TensorSpace,
    vector_to_matrix,
)


MAX_OPERATION_FACTOR_DIMENSION = 256
MAX_OPERATION_TERMS = 4096
MAX_OPERATION_TENSOR_CELLS = 1_000_000
MAX_OPERATION_FACTOR_MAP_CELLS = 100_000
MAX_LAURENT_FAMILY_TERMS = 256
MAX_LAURENT_TENSOR_WORK = 1_000_000


class OperationError(ValueError):
    """A typed tensor operation or certificate is malformed or false."""


def _bounded_items(values: object, cap: int, label: str) -> tuple[object, ...]:
    """Materialize at most ``cap + 1`` nontext iterable items.

    Public certificate constructors deliberately accept generators as well as
    concrete sequences, but never exhaust an untrusted iterable before
    enforcing its declared shell bound.
    """

    if isinstance(values, (str, bytes, bytearray, MappingABC)):
        raise OperationError(f"{label} must be a nontext sequence")
    try:
        iterator = iter(values)  # type: ignore[arg-type]
        result = tuple(islice(iterator, cap + 1))
    except Exception as exc:
        raise OperationError(f"{label} must be a finite iterable") from exc
    if len(result) > cap:
        raise OperationError(f"{label} exceeds its hard item ceiling")
    return result


def _arithmetic_resource_preflight(
    dimensions: Sequence[int], term_count: int, ring_label: str
) -> dict[str, object]:
    """Check dimensions using integers only, before allocating tensor bases."""

    if (not isinstance(term_count, int) or isinstance(term_count, bool)
            or term_count < 0 or term_count > MAX_OPERATION_TERMS):
        raise OperationError("operation term count exceeds its hard supported range")
    raw_dimensions = tuple(dimensions)
    if (not raw_dimensions
            or any(not isinstance(dimension, int) or isinstance(dimension, bool)
                   or dimension < 1 for dimension in raw_dimensions)):
        raise OperationError("operation factor dimensions must be positive integers")
    if any(dimension > MAX_OPERATION_FACTOR_DIMENSION
           for dimension in raw_dimensions):
        raise OperationError("operation factor dimension exceeds its hard ceiling")
    coordinate_count = 1
    for dimension in raw_dimensions:
        coordinate_count *= dimension
        if coordinate_count > MAX_OPERATION_TENSOR_CELLS:
            raise OperationError("operation tensor space exceeds its hard cell ceiling")
    return {
        "coefficient_ring": ring_label,
        "factor_dimensions": list(raw_dimensions),
        "maximum_factor_dimension": max(raw_dimensions),
        "factor_dimension_ceiling": MAX_OPERATION_FACTOR_DIMENSION,
        "tensor_coordinate_count": coordinate_count,
        "tensor_coordinate_ceiling": MAX_OPERATION_TENSOR_CELLS,
        "term_count": term_count,
        "term_count_ceiling": MAX_OPERATION_TERMS,
    }


def matrix_format_resource_preflight(
    matrix_format: MatrixFormat,
    term_count: int = 0,
    *,
    ring: BaseRing | None = None,
) -> dict[str, object]:
    """Arithmetic-only resource gate for a matrix-multiplication format."""

    if type(matrix_format) is not MatrixFormat:
        raise OperationError("matrix-format preflight requires an exact MatrixFormat")
    if ring is not None and not isinstance(ring, BaseRing):
        raise OperationError("matrix-format preflight ring is malformed")
    result = _arithmetic_resource_preflight(
        matrix_format.factor_dimensions,
        term_count,
        ring.label if ring is not None else "undeclared",
    )
    result["matrix_format"] = matrix_format.to_json()
    return result


def operation_resource_preflight(
    space: TensorSpace, term_count: int
) -> dict[str, object]:
    if not isinstance(space, TensorSpace):
        raise OperationError("operation requires a typed tensor space")
    return _arithmetic_resource_preflight(space.dimensions, term_count, space.ring.label)


def _operation_preflight(space: TensorSpace, term_count: int) -> None:
    operation_resource_preflight(space, term_count)


def factor_restriction_resource_preflight(
    source_format: MatrixFormat,
    target_format: MatrixFormat,
    ring: BaseRing,
) -> dict[str, object]:
    if (not isinstance(source_format, MatrixFormat)
            or not isinstance(target_format, MatrixFormat)
            or not isinstance(ring, BaseRing)):
        raise OperationError("restriction preflight requires two formats and a ring")
    matrix_format_resource_preflight(source_format, ring=ring)
    matrix_format_resource_preflight(target_format, ring=ring)
    map_cells = sum(
        source_dimension * target_dimension
        for source_dimension, target_dimension in zip(
            source_format.factor_dimensions, target_format.factor_dimensions
        )
    )
    if map_cells > MAX_OPERATION_FACTOR_MAP_CELLS:
        raise OperationError("restriction maps exceed their hard cell ceiling")
    return {
        "source_format": source_format.to_json(),
        "target_format": target_format.to_json(),
        "coefficient_ring": ring.label,
        "factor_map_cells": map_cells,
        "factor_map_cell_ceiling": MAX_OPERATION_FACTOR_MAP_CELLS,
    }


@dataclass(frozen=True)
class ExactTensorPresentation:
    decomposition: Decomposition
    target: Tensor
    matrix_format: MatrixFormat | None = None
    provenance: str = "declared_exact_presentation"

    def __post_init__(self) -> None:
        if type(self.decomposition) is not Decomposition or type(self.target) is not Tensor:
            raise OperationError("exact presentation requires a decomposition and tensor")
        if self.matrix_format is not None:
            matrix_format_resource_preflight(
                self.matrix_format,
                self.decomposition.slot_count,
                ring=self.target.space.ring,
            )
        _operation_preflight(self.decomposition.space, self.decomposition.slot_count)
        if self.decomposition.space != self.target.space:
            raise OperationError("presentation and target inhabit different tensor spaces")
        if self.decomposition.expand() != self.target:
            raise OperationError("presentation does not evaluate to its declared target")
        if self.matrix_format is not None:
            if self.target.space != self.matrix_format.tensor_space(self.target.space.ring):
                raise OperationError("matrix presentation has an incompatible format")
        if not isinstance(self.provenance, str) or not self.provenance.strip():
            raise OperationError("presentation provenance must be nonempty")

    @property
    def ring(self) -> BaseRing:
        return self.target.space.ring

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "exact_tensor_presentation",
            "coefficient_ring": self.ring.label,
            "factor_dimensions": list(self.target.space.dimensions),
            "matrix_format": (self.matrix_format.to_json()
                              if self.matrix_format is not None else None),
            "slot_count": self.decomposition.slot_count,
            "provenance": self.provenance,
            "coefficientwise_verified": True,
        }


def _require_exact_presentation(
    value: object, label: str
) -> ExactTensorPresentation:
    if type(value) is not ExactTensorPresentation:
        raise OperationError(f"{label} requires an exact presentation")
    try:
        decomposition = value.decomposition
        target = value.target
        matrix_format = value.matrix_format
        provenance = value.provenance
    except AttributeError as exc:
        raise OperationError(f"{label} presentation fields are missing") from exc
    if (type(decomposition) is not Decomposition
            or type(target) is not Tensor
            or matrix_format is not None and type(matrix_format) is not MatrixFormat
            or type(provenance) is not str or not provenance.strip()):
        raise OperationError(f"{label} requires canonical presentation data")
    return value


def matrix_presentation(
    decomposition: Decomposition,
    matrix_format: MatrixFormat,
    *,
    provenance: str = "matrix_multiplication_presentation",
) -> ExactTensorPresentation:
    if type(decomposition) is not Decomposition or type(matrix_format) is not MatrixFormat:
        raise OperationError("matrix presentation requires typed source and format")
    matrix_format_resource_preflight(
        matrix_format, decomposition.slot_count, ring=decomposition.space.ring
    )
    if decomposition.space != matrix_format.tensor_space(decomposition.space.ring):
        raise OperationError("matrix presentation source has the wrong format")
    target = matrix_multiplication_target(matrix_format, decomposition.space.ring).tensor
    return ExactTensorPresentation(decomposition, target, matrix_format, provenance)


def _matrix_factor_kronecker(
    left: Sequence[Scalar],
    right: Sequence[Scalar],
    left_format: MatrixFormat,
    right_format: MatrixFormat,
    result_format: MatrixFormat,
    factor: int,
    ring: BaseRing,
) -> tuple[Scalar, ...]:
    left_matrix = vector_to_matrix(left_format, factor, left)
    right_matrix = vector_to_matrix(right_format, factor, right)
    left_shape = (
        (left_format.m, left_format.n),
        (left_format.n, left_format.p),
        (left_format.m, left_format.p),
    )[factor]
    right_shape = (
        (right_format.m, right_format.n),
        (right_format.n, right_format.p),
        (right_format.m, right_format.p),
    )[factor]
    output = [ring.zero] * result_format.factor_dimensions[factor]
    for left_row in range(left_shape[0]):
        for right_row in range(right_shape[0]):
            output_row = left_row * right_shape[0] + right_row
            for left_column in range(left_shape[1]):
                for right_column in range(right_shape[1]):
                    output_column = left_column * right_shape[1] + right_column
                    output[result_format.flat_index(factor, output_row, output_column)] = (
                        ring.mul(
                            left_matrix[left_row][left_column],
                            right_matrix[right_row][right_column],
                        )
                    )
    return tuple(output)


def _matrix_kronecker_decomposition(
    left: ExactTensorPresentation,
    right: ExactTensorPresentation,
) -> tuple[MatrixFormat, Decomposition]:
    _require_exact_presentation(left, "left Kronecker operand")
    _require_exact_presentation(right, "right Kronecker operand")
    if left.matrix_format is None or right.matrix_format is None:
        raise OperationError("matrix Kronecker product requires two matrix formats")
    if left.ring != right.ring:
        raise OperationError("Kronecker factors use different coefficient rings")
    matrix_format_resource_preflight(
        left.matrix_format, left.decomposition.slot_count, ring=left.ring
    )
    matrix_format_resource_preflight(
        right.matrix_format, right.decomposition.slot_count, ring=right.ring
    )
    if (left.target != matrix_multiplication_target(left.matrix_format, left.ring).tensor
            or right.target
            != matrix_multiplication_target(right.matrix_format, right.ring).tensor):
        raise OperationError(
            "matrix Kronecker certificate requires canonical multiplication targets"
        )
    result_format = MatrixFormat(
        left.matrix_format.m * right.matrix_format.m,
        left.matrix_format.n * right.matrix_format.n,
        left.matrix_format.p * right.matrix_format.p,
    )
    matrix_format_resource_preflight(
        result_format,
        left.decomposition.slot_count * right.decomposition.slot_count,
        ring=left.ring,
    )
    space = result_format.tensor_space(left.ring)
    terms = []
    for left_term in left.decomposition.terms:
        for right_term in right.decomposition.terms:
            terms.append(RankOneTerm(space, tuple(
                _matrix_factor_kronecker(
                    left_term.factors[factor], right_term.factors[factor],
                    left.matrix_format, right.matrix_format, result_format,
                    factor, left.ring,
                )
                for factor in range(3)
            )))
    return result_format, Decomposition(space, tuple(terms))


@dataclass(frozen=True)
class KroneckerProductCertificate:
    left: ExactTensorPresentation
    right: ExactTensorPresentation
    result: ExactTensorPresentation

    def __post_init__(self) -> None:
        _require_exact_presentation(self.left, "left Kronecker certificate operand")
        _require_exact_presentation(self.right, "right Kronecker certificate operand")
        _require_exact_presentation(self.result, "Kronecker certificate result")
        result_format, decomposition = _matrix_kronecker_decomposition(self.left, self.right)
        expected_target = matrix_multiplication_target(result_format, self.left.ring).tensor
        if (self.result.matrix_format != result_format
                or self.result.decomposition != decomposition
                or self.result.target != expected_target):
            raise OperationError("Kronecker certificate disagrees coefficientwise")

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "exact_matrix_Kronecker_product",
            "coefficient_ring": self.result.ring.label,
            "left_format": self.left.matrix_format.to_json(),  # type: ignore[union-attr]
            "right_format": self.right.matrix_format.to_json(),  # type: ignore[union-attr]
            "result_format": self.result.matrix_format.to_json(),  # type: ignore[union-attr]
            "slot_identity": (
                f"{self.left.decomposition.slot_count}*"
                f"{self.right.decomposition.slot_count}="
                f"{self.result.decomposition.slot_count}"
            ),
            "presentation_and_target_transformed": True,
        }


def kronecker_product(
    left: ExactTensorPresentation,
    right: ExactTensorPresentation,
) -> KroneckerProductCertificate:
    _require_exact_presentation(left, "left Kronecker factory operand")
    _require_exact_presentation(right, "right Kronecker factory operand")
    result_format, decomposition = _matrix_kronecker_decomposition(left, right)
    result = ExactTensorPresentation(
        decomposition,
        matrix_multiplication_target(result_format, left.ring).tensor,
        result_format,
        "Kronecker_product_of_exact_presentations",
    )
    return KroneckerProductCertificate(left, right, result)


def _direct_sum_space(left: TensorSpace, right: TensorSpace) -> TensorSpace:
    if left.ring != right.ring or left.arity != right.arity:
        raise OperationError("direct sum requires equal rings and tensor arities")
    factors = tuple(
        FactorSpace(
            left_factor.name,
            tuple(f"L:{label}" for label in left_factor.basis)
            + tuple(f"R:{label}" for label in right_factor.basis),
        )
        for left_factor, right_factor in zip(left.factors, right.factors)
    )
    return TensorSpace(left.ring, factors, f"direct_sum({left.name},{right.name})")


def _embed_direct_sum_term(
    term: RankOneTerm,
    result_space: TensorSpace,
    other_dimensions: Sequence[int],
    *,
    right: bool,
) -> RankOneTerm:
    ring = term.space.ring
    factors = []
    for factor, other_dimension in zip(term.factors, other_dimensions):
        zeros = (ring.zero,) * other_dimension
        factors.append(zeros + tuple(factor) if right else tuple(factor) + zeros)
    return RankOneTerm(result_space, tuple(factors))


def _direct_sum_expected(
    left: ExactTensorPresentation,
    right: ExactTensorPresentation,
) -> ExactTensorPresentation:
    _require_exact_presentation(left, "left direct-sum operand")
    _require_exact_presentation(right, "right direct-sum operand")
    term_count = left.decomposition.slot_count + right.decomposition.slot_count
    _arithmetic_resource_preflight(
        tuple(
            left_dimension + right_dimension
            for left_dimension, right_dimension in zip(
                left.target.space.dimensions, right.target.space.dimensions
            )
        ),
        term_count,
        left.ring.label,
    )
    result_space = _direct_sum_space(left.target.space, right.target.space)
    terms = tuple(
        _embed_direct_sum_term(
            term, result_space, right.target.space.dimensions, right=False
        ) for term in left.decomposition.terms
    ) + tuple(
        _embed_direct_sum_term(
            term, result_space, left.target.space.dimensions, right=True
        ) for term in right.decomposition.terms
    )
    decomposition = Decomposition(result_space, terms)
    return ExactTensorPresentation(
        decomposition, decomposition.expand(), None,
        "direct_sum_of_exact_presentations",
    )


@dataclass(frozen=True)
class DirectSumCertificate:
    left: ExactTensorPresentation
    right: ExactTensorPresentation
    result: ExactTensorPresentation

    def __post_init__(self) -> None:
        _require_exact_presentation(self.left, "left direct-sum certificate operand")
        _require_exact_presentation(self.right, "right direct-sum certificate operand")
        _require_exact_presentation(self.result, "direct-sum certificate result")
        expected = _direct_sum_expected(self.left, self.right)
        if self.result != expected:
            raise OperationError("direct-sum certificate disagrees coefficientwise")

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "exact_tensor_direct_sum",
            "coefficient_ring": self.result.ring.label,
            "source_factor_dimensions": [
                list(self.left.target.space.dimensions),
                list(self.right.target.space.dimensions),
            ],
            "target_factor_dimensions": list(self.result.target.space.dimensions),
            "cost_identity": (
                f"{self.left.decomposition.slot_count}+"
                f"{self.right.decomposition.slot_count}="
                f"{self.result.decomposition.slot_count}"
            ),
            "presentation_and_target_transformed": True,
        }


def direct_sum(
    left: ExactTensorPresentation,
    right: ExactTensorPresentation,
) -> DirectSumCertificate:
    _require_exact_presentation(left, "left direct-sum factory operand")
    _require_exact_presentation(right, "right direct-sum factory operand")
    return DirectSumCertificate(left, right, _direct_sum_expected(left, right))


def _coerce_factor_map(
    matrix: Sequence[Sequence[Scalar]],
    rows: int,
    columns: int,
    ring: BaseRing,
) -> tuple[tuple[Scalar, ...], ...]:
    raw_rows = _bounded_items(matrix, rows, "factor restriction matrix rows")
    raw = tuple(
        _bounded_items(row, columns, "factor restriction matrix row")
        for row in raw_rows
    )
    if len(raw) != rows or any(len(row) != columns for row in raw):
        raise OperationError("factor restriction map has the wrong shape")
    try:
        return tuple(tuple(ring.coerce(value) for value in row) for row in raw)
    except ExactArithmeticError as exc:
        raise OperationError(str(exc)) from exc


@dataclass(frozen=True)
class FactorRestriction:
    source_format: MatrixFormat
    target_format: MatrixFormat
    ring: BaseRing
    factor_maps: tuple[
        tuple[tuple[Scalar, ...], ...],
        tuple[tuple[Scalar, ...], ...],
        tuple[tuple[Scalar, ...], ...],
    ]
    operation_id: str

    def __post_init__(self) -> None:
        if (type(self.source_format) is not MatrixFormat
                or type(self.target_format) is not MatrixFormat
                or not isinstance(self.ring, BaseRing)):
            raise OperationError("factor restriction requires formats and a ring")
        if self.ring.kind not in {"Z", "Q", "GF"}:
            raise OperationError("factor restriction uses an unsupported ring")
        if not isinstance(self.operation_id, str) or not self.operation_id.strip():
            raise OperationError("factor restriction operation ID must be nonempty")
        factor_restriction_resource_preflight(
            self.source_format, self.target_format, self.ring
        )
        maps = _bounded_items(self.factor_maps, 3, "factor restriction maps")
        if len(maps) != 3:
            raise OperationError("factor restriction requires exactly three maps")
        coerced = tuple(
            _coerce_factor_map(
                maps[factor], self.target_format.factor_dimensions[factor],
                self.source_format.factor_dimensions[factor], self.ring,
            )
            for factor in range(3)
        )
        object.__setattr__(self, "factor_maps", coerced)

    def apply_decomposition(self, decomposition: Decomposition) -> Decomposition:
        if type(decomposition) is not Decomposition:
            raise OperationError("restriction source must be a decomposition")
        factor_restriction_resource_preflight(
            self.source_format, self.target_format, self.ring
        )
        if decomposition.space != self.source_format.tensor_space(self.ring):
            raise OperationError("restriction source decomposition has the wrong type")
        space = self.target_format.tensor_space(self.ring)
        _operation_preflight(space, decomposition.slot_count)
        terms = tuple(RankOneTerm(space, tuple(
            tuple(matrix_vector_multiply(
                self.factor_maps[factor], term.factors[factor], self.ring
            )) for factor in range(3)
        )) for term in decomposition.terms)
        return Decomposition(space, terms)

    def apply_tensor(self, tensor: Tensor) -> Tensor:
        if type(tensor) is not Tensor:
            raise OperationError("restriction source must be a tensor")
        factor_restriction_resource_preflight(
            self.source_format, self.target_format, self.ring
        )
        if tensor.space != self.source_format.tensor_space(self.ring):
            raise OperationError("restriction source tensor has the wrong type")
        target_space = self.target_format.tensor_space(self.ring)
        work = len(tensor.entries) * target_space.coordinate_count * 3
        if work > MAX_OPERATION_TENSOR_CELLS:
            raise OperationError("restriction tensor action exceeds its hard work ceiling")
        output: dict[tuple[int, ...], Scalar] = {}
        for source_coordinate, coefficient in tensor.entries:
            for target_coordinate in target_space.coordinates():
                value = coefficient
                for factor in range(3):
                    value = self.ring.mul(
                        value,
                        self.factor_maps[factor][target_coordinate[factor]][
                            source_coordinate[factor]
                        ],
                    )
                    if self.ring.is_zero(value):
                        break
                if not self.ring.is_zero(value):
                    output[target_coordinate] = self.ring.add(
                        output.get(target_coordinate, self.ring.zero), value
                    )
        return Tensor(target_space, output)


def _require_exact_factor_restriction(
    value: object, label: str
) -> FactorRestriction:
    if type(value) is not FactorRestriction:
        raise OperationError(f"{label} requires an exact FactorRestriction")
    try:
        rebuilt = FactorRestriction(
            value.source_format,
            value.target_format,
            value.ring,
            value.factor_maps,
            value.operation_id,
        )
    except (AttributeError, OperationError) as exc:
        raise OperationError(f"{label} restriction data are malformed") from exc
    if rebuilt != value:
        raise OperationError(f"{label} restriction data are not canonical")
    return value


def _strict_indices(values: Sequence[int], bound: int, label: str) -> tuple[int, ...]:
    result = _bounded_items(values, bound, label)
    if (not result or any(not isinstance(value, int) or isinstance(value, bool)
                          or not 0 <= value < bound for value in result)
            or len(set(result)) != len(result)):
        raise OperationError(f"{label} must contain distinct in-range indices")
    return result


def index_factor_restriction(
    source_format: MatrixFormat,
    row_indices: Sequence[int],
    middle_indices: Sequence[int],
    column_indices: Sequence[int],
    ring: BaseRing,
) -> FactorRestriction:
    if not isinstance(source_format, MatrixFormat) or not isinstance(ring, BaseRing):
        raise OperationError("index restriction requires a source format and ring")
    matrix_format_resource_preflight(source_format, ring=ring)
    rows = _strict_indices(row_indices, source_format.m, "row restriction")
    middles = _strict_indices(middle_indices, source_format.n, "middle restriction")
    columns = _strict_indices(column_indices, source_format.p, "column restriction")
    target_format = MatrixFormat(len(rows), len(middles), len(columns))
    factor_restriction_resource_preflight(source_format, target_format, ring)
    selections = ((rows, middles), (middles, columns), (rows, columns))
    maps = []
    for factor, (left_indices, right_indices) in enumerate(selections):
        matrix = [
            [ring.zero] * source_format.factor_dimensions[factor]
            for _ in range(target_format.factor_dimensions[factor])
        ]
        for target_row, source_row in enumerate(left_indices):
            for target_column, source_column in enumerate(right_indices):
                matrix[target_format.flat_index(factor, target_row, target_column)][
                    source_format.flat_index(factor, source_row, source_column)
                ] = ring.one
        maps.append(tuple(tuple(row) for row in matrix))
    return FactorRestriction(
        source_format, target_format, ring, tuple(maps),  # type: ignore[arg-type]
        "coordinate_index_restriction",
    )


@dataclass(frozen=True)
class RestrictionCertificate:
    source: ExactTensorPresentation
    restriction: FactorRestriction
    result: ExactTensorPresentation
    witness: RestrictionWitness

    def __post_init__(self) -> None:
        if type(self.witness) is not RestrictionWitness:
            raise OperationError("restriction certificate fields have incompatible types")
        _require_exact_presentation(self.source, "restriction certificate source")
        _require_exact_presentation(self.result, "restriction certificate result")
        _require_exact_factor_restriction(
            self.restriction, "restriction certificate"
        )
        if (type(self.source.decomposition) is not Decomposition
                or type(self.source.target) is not Tensor
                or type(self.result.decomposition) is not Decomposition
                or type(self.result.target) is not Tensor
                or type(self.witness.source_tensor) is not Tensor
                or type(self.witness.target_tensor) is not Tensor):
            raise OperationError("restriction certificate requires canonical tensor data")
        if self.source.matrix_format != self.restriction.source_format:
            raise OperationError("restriction source format disagrees with its presentation")
        expected_decomposition = self.restriction.apply_decomposition(self.source.decomposition)
        expected_target = self.restriction.apply_tensor(self.source.target)
        canonical_target = matrix_multiplication_target(
            self.restriction.target_format, self.restriction.ring
        ).tensor
        if expected_target != canonical_target:
            raise OperationError("declared restriction does not carry target to target")
        if (self.result.decomposition != expected_decomposition
                or self.result.target != expected_target
                or self.result.matrix_format != self.restriction.target_format):
            raise OperationError("restriction result disagrees coefficientwise")
        if (self.witness.source_tensor != self.source.target
                or self.witness.target_tensor != self.result.target
                or self.witness.operation_id != self.restriction.operation_id):
            raise OperationError("restriction relation witness disagrees with certificate")

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "exact_typed_factor_restriction",
            "coefficient_ring": self.result.ring.label,
            "source_format": self.restriction.source_format.to_json(),
            "target_format": self.restriction.target_format.to_json(),
            "operation_id": self.restriction.operation_id,
            "presentation_and_target_transformed": True,
            "coefficientwise_verified": True,
            "equivalence_witness": False,
        }


def restrict_presentation(
    source: ExactTensorPresentation,
    restriction: FactorRestriction,
) -> RestrictionCertificate:
    _require_exact_presentation(source, "restriction factory source")
    _require_exact_factor_restriction(restriction, "restriction factory")
    if (type(source.decomposition) is not Decomposition
            or type(source.target) is not Tensor):
        raise OperationError("restriction source requires canonical tensor data")
    decomposition = restriction.apply_decomposition(source.decomposition)
    target = restriction.apply_tensor(source.target)
    result = ExactTensorPresentation(
        decomposition, target, restriction.target_format,
        f"restriction:{restriction.operation_id}",
    )
    witness = RestrictionWitness(source.target, target, restriction.operation_id)
    return RestrictionCertificate(source, restriction, result, witness)


@dataclass(frozen=True)
class LaurentTensor:
    space: TensorSpace
    coefficients: tuple[tuple[tuple[int, ...], LaurentPolynomial], ...]

    def __post_init__(self) -> None:
        if type(self.space) is not TensorSpace or self.space.ring.kind not in {"Q", "GF"}:
            raise OperationError("Laurent tensor requires a tensor space over Q or GF(p)")
        _operation_preflight(self.space, 0)
        raw = []
        for item in _bounded_items(
            self.coefficients,
            MAX_OPERATION_TENSOR_CELLS,
            "Laurent tensor coefficients",
        ):
            pair = _bounded_items(item, 2, "Laurent tensor coordinate/coefficient pair")
            if len(pair) != 2:
                raise OperationError("Laurent tensor coefficient pair has the wrong arity")
            coordinate = _bounded_items(
                pair[0], self.space.arity, "Laurent tensor coordinate"
            )
            if len(coordinate) != self.space.arity:
                raise OperationError("Laurent tensor coordinate has the wrong arity")
            raw.append((tuple(coordinate), pair[1]))
        values: dict[tuple[int, ...], LaurentPolynomial] = {}
        for coordinate, polynomial in raw:
            if not self.space.coordinate_is_valid(coordinate):
                raise OperationError("Laurent tensor coordinate is outside its space")
            if type(polynomial) is not LaurentPolynomial or polynomial.ring != self.space.ring:
                raise OperationError("Laurent tensor coefficient uses the wrong field")
            values[coordinate] = values.get(
                coordinate, LaurentPolynomial.zero(self.space.ring)
            ) + polynomial
        normalized = tuple(sorted(
            (coordinate, value) for coordinate, value in values.items() if not value.is_zero
        ))
        object.__setattr__(self, "coefficients", normalized)

    def coefficient(self, coordinate: Sequence[int]) -> LaurentPolynomial:
        key = _bounded_items(
            coordinate, self.space.arity, "Laurent tensor coordinate"
        )
        if len(key) != self.space.arity:
            raise OperationError("Laurent tensor coordinate has the wrong arity")
        if not self.space.coordinate_is_valid(key):
            raise OperationError("Laurent tensor coordinate is invalid")
        return dict(self.coefficients).get(key, LaurentPolynomial.zero(self.space.ring))

    @property
    def valuation(self) -> int | None:
        valuations = [value.valuation for _, value in self.coefficients]
        present = [value for value in valuations if value is not None]
        return min(present) if present else None

    def scaled_limit(self, leading_order: int = 0) -> Tensor:
        if not isinstance(leading_order, int) or isinstance(leading_order, bool):
            raise OperationError("Laurent tensor leading order must be an integer")
        output: dict[tuple[int, ...], Scalar] = {}
        for coordinate in self.space.coordinates():
            try:
                value = self.coefficient(coordinate).shift(-leading_order).limit_at_zero()
            except LaurentError as exc:
                raise OperationError(str(exc)) from exc
            if not self.space.ring.is_zero(value):
                output[coordinate] = value
        return Tensor(self.space, output)


def _coerce_laurent_matrix(
    matrix: Sequence[Sequence[LaurentPolynomial]],
    size: int,
    ring: BaseRing,
) -> tuple[tuple[LaurentPolynomial, ...], ...]:
    if (not isinstance(size, int) or isinstance(size, bool) or size < 1
            or size > MAX_LAURENT_MATRIX_SIZE):
        raise OperationError("Laurent action map exceeds its hard determinant size")
    raw_rows = _bounded_items(matrix, size, "Laurent action matrix rows")
    rows = tuple(
        _bounded_items(row, size, "Laurent action matrix row")
        for row in raw_rows
    )
    if len(rows) != size or any(len(row) != size for row in rows):
        raise OperationError("Laurent action map has the wrong square shape")
    if any(type(value) is not LaurentPolynomial or value.ring != ring
           for row in rows for value in row):
        raise OperationError("Laurent action map entries use the wrong field")
    return rows


def _normalize_laurent_action_matrices(
    source: Tensor,
    action_matrices: Sequence[Sequence[Sequence[LaurentPolynomial]]],
) -> tuple[tuple[tuple[LaurentPolynomial, ...], ...], ...]:
    if type(source) is not Tensor:
        raise OperationError("Laurent action requires a typed source tensor")
    _operation_preflight(source.space, 0)
    raw_maps = _bounded_items(
        action_matrices, source.space.arity, "orbit action matrices"
    )
    if len(raw_maps) != source.space.arity:
        raise OperationError("orbit degeneration needs one map per tensor factor")
    return tuple(
        _coerce_laurent_matrix(
            raw_maps[factor], source.space.dimensions[factor], source.space.ring
        )
        for factor in range(source.space.arity)
    )


def _apply_laurent_action(
    source: Tensor,
    maps: Sequence[Sequence[Sequence[LaurentPolynomial]]],
) -> LaurentTensor:
    ring = source.space.ring
    work = len(source.entries) * source.space.coordinate_count * source.space.arity
    if work > MAX_LAURENT_TENSOR_WORK:
        raise OperationError("Laurent tensor action exceeds its hard work ceiling")
    output: dict[tuple[int, ...], LaurentPolynomial] = {}
    for source_coordinate, coefficient in source.entries:
        for target_coordinate in source.space.coordinates():
            value = LaurentPolynomial.constant(ring, coefficient)
            for factor in range(source.space.arity):
                value = value * maps[factor][target_coordinate[factor]][
                    source_coordinate[factor]
                ]
                if value.is_zero:
                    break
            if not value.is_zero:
                output[target_coordinate] = output.get(
                    target_coordinate, LaurentPolynomial.zero(ring)
                ) + value
    return LaurentTensor(source.space, tuple(output.items()))


@dataclass(frozen=True)
class OrbitDegenerationCertificate:
    witness: OrbitDegenerationWitness
    action_matrices: tuple[tuple[tuple[LaurentPolynomial, ...], ...], ...]
    transformed_family: LaurentTensor

    def __post_init__(self) -> None:
        if type(self.witness) is not OrbitDegenerationWitness:
            raise OperationError("orbit degeneration requires its strict witness type")
        source = self.witness.source_tensor
        if (type(source) is not Tensor
                or type(self.witness.target_tensor) is not Tensor):
            raise OperationError("orbit degeneration witness fields are malformed")
        if source.space.ring.kind not in {"Q", "GF"}:
            raise OperationError("orbit degeneration requires Q or GF(p)")
        maps = _normalize_laurent_action_matrices(source, self.action_matrices)
        try:
            determinants = tuple(laurent_matrix_determinant(matrix) for matrix in maps)
        except LaurentError as exc:
            raise OperationError(str(exc)) from exc
        if any(determinant.is_zero for determinant in determinants):
            raise OperationError("orbit action map is singular over the Laurent field")
        expected_family = _apply_laurent_action(source, maps)
        if type(self.transformed_family) is not LaurentTensor \
                or self.transformed_family != expected_family:
            raise OperationError("orbit degeneration family is not the declared action image")
        if expected_family.scaled_limit(0) != self.witness.target_tensor:
            raise OperationError("orbit degeneration has poles or the wrong declared limit")
        object.__setattr__(self, "action_matrices", maps)

    def to_data(self) -> dict[str, object]:
        determinants = tuple(laurent_matrix_determinant(matrix)
                             for matrix in self.action_matrices)
        return {
            "kind": "exact_orbit_degeneration",
            "relation_kind": self.witness.relation_kind,
            "coefficient_field": self.witness.source_tensor.space.ring.label,
            "fixed_source": True,
            "generic_action_determinant_valuations": [
                determinant.valuation for determinant in determinants
            ],
            "generic_action_maps_invertible": True,
            "finite_specialization_limit": True,
            "border_decomposition": False,
        }


def orbit_degeneration(
    witness: OrbitDegenerationWitness,
    action_matrices: Sequence[Sequence[Sequence[LaurentPolynomial]]],
) -> OrbitDegenerationCertificate:
    if type(witness) is not OrbitDegenerationWitness:
        raise OperationError("orbit degeneration factory requires its strict witness")
    if (type(witness.source_tensor) is not Tensor
            or type(witness.target_tensor) is not Tensor):
        raise OperationError("orbit degeneration witness fields are malformed")
    maps = _normalize_laurent_action_matrices(witness.source_tensor, action_matrices)
    family = _apply_laurent_action(witness.source_tensor, maps)
    return OrbitDegenerationCertificate(witness, maps, family)


@dataclass(frozen=True)
class LaurentRankOneTerm:
    space: TensorSpace
    factors: tuple[tuple[LaurentPolynomial, ...], ...]

    def __post_init__(self) -> None:
        if type(self.space) is not TensorSpace or self.space.ring.kind not in {"Q", "GF"}:
            raise OperationError("Laurent rank-one term requires Q or GF(p)")
        _operation_preflight(self.space, 0)
        raw_factors = _bounded_items(
            self.factors, self.space.arity, "Laurent rank-one factors"
        )
        factors = tuple(
            _bounded_items(factor, dimension, "Laurent rank-one factor vector")
            for factor, dimension in zip(raw_factors, self.space.dimensions)
        )
        if (len(factors) != self.space.arity
                or any(len(factor) != dimension
                       for factor, dimension in zip(factors, self.space.dimensions))
                or any(type(value) is not LaurentPolynomial
                       or value.ring != self.space.ring
                       for factor in factors for value in factor)):
            raise OperationError("Laurent rank-one term has the wrong typed factors")
        object.__setattr__(self, "factors", factors)

    def expanded_coefficients(self) -> dict[tuple[int, ...], LaurentPolynomial]:
        output: dict[tuple[int, ...], LaurentPolynomial] = {}
        for coordinate in self.space.coordinates():
            value = laurent_product(
                (self.factors[factor][coordinate[factor]]
                 for factor in range(self.space.arity)),
                self.space.ring,
            )
            if not value.is_zero:
                output[coordinate] = value
        return output


def _expand_laurent_terms(
    space: TensorSpace,
    terms: object,
) -> LaurentTensor:
    normalized_terms = _bounded_items(
        terms, MAX_LAURENT_FAMILY_TERMS, "Laurent rank family"
    )
    work = len(normalized_terms) * space.coordinate_count * space.arity
    if work > MAX_LAURENT_TENSOR_WORK:
        raise OperationError("Laurent rank-family expansion exceeds its hard work ceiling")
    output: dict[tuple[int, ...], LaurentPolynomial] = {}
    for term in normalized_terms:
        if type(term) is not LaurentRankOneTerm or term.space != space:
            raise OperationError("Laurent family term has the wrong tensor space")
        for coordinate, value in term.expanded_coefficients().items():
            output[coordinate] = output.get(
                coordinate, LaurentPolynomial.zero(space.ring)
            ) + value
    return LaurentTensor(space, tuple(output.items()))


def _require_border_witness(witness: object) -> BorderDecompositionWitness:
    if type(witness) is not BorderDecompositionWitness:
        raise OperationError("border decomposition requires its strict witness type")
    if (type(witness.target_tensor) is not Tensor
            or not witness.target_tensor.entries
            or not isinstance(witness.rank_bound, int)
            or isinstance(witness.rank_bound, bool)
            or witness.rank_bound < 0
            or not isinstance(witness.leading_order, int)
            or isinstance(witness.leading_order, bool)
            or not isinstance(witness.family_id, str)
            or not witness.family_id.strip()):
        raise OperationError("border witness fields are malformed")
    return witness


@dataclass(frozen=True)
class BorderDecompositionCertificate:
    witness: BorderDecompositionWitness
    terms: tuple[LaurentRankOneTerm, ...]
    family: LaurentTensor

    def __post_init__(self) -> None:
        _require_border_witness(self.witness)
        terms = _bounded_items(
            self.terms, MAX_LAURENT_FAMILY_TERMS, "border family terms"
        )
        if len(terms) > self.witness.rank_bound:
            raise OperationError("border family exceeds its declared rank bound")
        expected = _expand_laurent_terms(self.witness.target_tensor.space, terms)
        if type(self.family) is not LaurentTensor or self.family != expected:
            raise OperationError("border family does not equal its rank-one expansion")
        if expected.valuation != self.witness.leading_order:
            raise OperationError("border family has the wrong declared leading order")
        if expected.scaled_limit(self.witness.leading_order) != self.witness.target_tensor:
            raise OperationError("scaled border leading tensor is not the declared target")
        object.__setattr__(self, "terms", terms)

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "exact_border_decomposition",
            "relation_kind": self.witness.relation_kind,
            "coefficient_field": self.witness.target_tensor.space.ring.label,
            "rank_bound": self.witness.rank_bound,
            "family_term_count": len(self.terms),
            "leading_order": self.witness.leading_order,
            "scaled_leading_target_verified": True,
            "fixed_source_orbit_action": False,
        }


def border_decomposition(
    witness: BorderDecompositionWitness,
    terms: Sequence[LaurentRankOneTerm],
) -> BorderDecompositionCertificate:
    _require_border_witness(witness)
    normalized = _bounded_items(
        terms, MAX_LAURENT_FAMILY_TERMS, "border family terms"
    )
    family = _expand_laurent_terms(witness.target_tensor.space, normalized)
    return BorderDecompositionCertificate(witness, normalized, family)


__all__ = [
    "BorderDecompositionCertificate", "DirectSumCertificate",
    "ExactTensorPresentation", "FactorRestriction", "KroneckerProductCertificate",
    "LaurentRankOneTerm", "LaurentTensor", "MAX_LAURENT_FAMILY_TERMS",
    "MAX_LAURENT_TENSOR_WORK", "MAX_OPERATION_FACTOR_DIMENSION",
    "MAX_OPERATION_FACTOR_MAP_CELLS", "MAX_OPERATION_TENSOR_CELLS",
    "MAX_OPERATION_TERMS", "OperationError",
    "OrbitDegenerationCertificate", "RestrictionCertificate",
    "border_decomposition", "direct_sum", "factor_restriction_resource_preflight",
    "index_factor_restriction", "kronecker_product", "matrix_presentation",
    "matrix_format_resource_preflight", "operation_resource_preflight",
    "orbit_degeneration", "restrict_presentation",
]
