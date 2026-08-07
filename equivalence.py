"""Composable witnesses for the declared matrix-multiplication action.

Sandwich convention
===================

For ``<m,n,p>`` the ambient tensor is ``A* tensor B* tensor C``.  A witness
``(P,Q,R)`` acts on operand matrices by

    A -> P A Q^-1,       B -> Q B R^-1,

and on output matrices by ``C -> P C R^-1``.  Consequently coefficient forms
and output factors in a rank-one term transform as

    U -> P^-T U Q^T,
    V -> Q^-T V R^T,
    W -> P W R^-1.

Thus the first two transformed forms pull back the transformed operands to the
same scalar evaluations, while the third factor is pushed forward exactly like
the matrix product.  This action is also implemented on arbitrary ambient
tensors, making residual equivariance a coefficientwise test rather than an
assumption that invalid residual coordinates stay numerically unchanged.
"""

from __future__ import annotations

from collections.abc import Mapping as MappingABC
from dataclasses import dataclass
from itertools import islice
from typing import Protocol, Sequence

from exact_linalg import (
    BaseRing,
    ExactArithmeticError,
    Matrix,
    Scalar,
    identity_matrix,
    inverse_matrix,
    matrix_multiply,
    matrix_vector_multiply,
    transpose,
)
from tensor_scheme import (
    Decomposition,
    MatrixFormat,
    RankOneTerm,
    Tensor,
    TensorSpace,
    matrix_to_vector,
    vector_to_matrix,
)


class EquivalenceError(ValueError):
    """An action witness is ill-typed, singular, or outside the declared ring."""


MAX_GAUGE_SLOTS = 4096


def _bounded_items(values: object, cap: int, label: str) -> tuple[object, ...]:
    if isinstance(values, (str, bytes, bytearray, MappingABC)):
        raise EquivalenceError(f"{label} must be a nontext sequence")
    try:
        iterator = iter(values)  # type: ignore[arg-type]
        items = tuple(islice(iterator, cap + 1))
    except Exception as exc:
        raise EquivalenceError(f"{label} must be a finite iterable") from exc
    if len(items) > cap:
        raise EquivalenceError(f"{label} exceeds its hard item ceiling")
    return items


def _matrix_tuple(matrix: Sequence[Sequence[Scalar]]) -> tuple[tuple[Scalar, ...], ...]:
    try:
        rows = tuple(tuple(row) for row in matrix)
    except TypeError as exc:
        raise EquivalenceError("action matrix must be a sequence of rows") from exc
    if not rows or any(len(row) != len(rows) for row in rows):
        raise EquivalenceError("action matrices must be nonempty and square")
    return rows


def _coerce_matrix(
    matrix: Sequence[Sequence[Scalar]], size: int, ring: BaseRing, label: str
) -> tuple[tuple[Scalar, ...], ...]:
    normalized = _matrix_tuple(matrix)
    if len(normalized) != size:
        raise EquivalenceError(f"{label} has size {len(normalized)}, expected {size}")
    try:
        coerced = tuple(tuple(ring.coerce(value) for value in row) for row in normalized)
        inverse_matrix(coerced, ring)
    except ExactArithmeticError as exc:
        raise EquivalenceError(f"{label} is not invertible over {ring.label}: {exc}") from exc
    return coerced


def _two_sided_factor_map(
    left: Sequence[Sequence[Scalar]],
    right: Sequence[Sequence[Scalar]],
    rows: int,
    columns: int,
    ring: BaseRing,
) -> Matrix:
    """Matrix of ``X -> left*X*right`` in row-major vector coordinates."""

    result: Matrix = [[ring.zero for _ in range(rows * columns)]
                      for _ in range(rows * columns)]
    for output_row in range(rows):
        for output_column in range(columns):
            output_index = output_row * columns + output_column
            for input_row in range(rows):
                for input_column in range(columns):
                    input_index = input_row * columns + input_column
                    result[output_index][input_index] = ring.mul(
                        left[output_row][input_row], right[input_column][output_column]
                    )
    return result


def _apply_factor_maps(tensor: Tensor, maps: Sequence[Sequence[Sequence[Scalar]]]) -> Tensor:
    if len(maps) != tensor.space.arity:
        raise EquivalenceError("wrong number of ambient factor maps")
    ring = tensor.space.ring
    output: dict[tuple[int, ...], Scalar] = {}
    for input_coordinate, coefficient in tensor.entries:
        for output_coordinate in tensor.space.coordinates():
            value = coefficient
            for factor, (source, target) in enumerate(zip(input_coordinate, output_coordinate)):
                value = ring.mul(value, maps[factor][target][source])
                if ring.is_zero(value):
                    break
            if not ring.is_zero(value):
                output[output_coordinate] = ring.add(
                    output.get(output_coordinate, ring.zero), value
                )
    return Tensor(tensor.space, output)


class Witness(Protocol):
    def apply(self, decomposition: Decomposition) -> Decomposition: ...
    def inverse(self) -> "Witness": ...


@dataclass(frozen=True)
class GaugeWitness:
    ring: BaseRing
    scales: tuple[tuple[Scalar, Scalar], ...]

    def __post_init__(self) -> None:
        if not isinstance(self.ring, BaseRing):
            raise EquivalenceError("gauge witness requires a declared base ring")
        normalized = []
        scales = _bounded_items(self.scales, MAX_GAUGE_SLOTS, "gauge scales")
        for index, raw_pair in enumerate(scales):
            pair = _bounded_items(raw_pair, 2, f"gauge slot {index}")
            if len(pair) != 2:
                raise EquivalenceError(f"gauge slot {index} must carry two scalars")
            try:
                left, middle = (self.ring.coerce(pair[0]), self.ring.coerce(pair[1]))
            except ExactArithmeticError as exc:
                raise EquivalenceError(str(exc)) from exc
            if not self.ring.is_unit(left) or not self.ring.is_unit(middle):
                raise EquivalenceError(
                    f"gauge scalars must be units of {self.ring.label}"
                )
            normalized.append((left, middle))
        object.__setattr__(self, "scales", tuple(normalized))

    @classmethod
    def identity(cls, ring: BaseRing, slot_count: int) -> "GaugeWitness":
        if not isinstance(ring, BaseRing):
            raise EquivalenceError("gauge identity requires a declared base ring")
        if (not isinstance(slot_count, int) or isinstance(slot_count, bool)
                or slot_count < 0 or slot_count > MAX_GAUGE_SLOTS):
            raise EquivalenceError("gauge slot count exceeds its supported range")
        return cls(ring, tuple((ring.one, ring.one) for _ in range(slot_count)))

    def apply(self, decomposition: Decomposition) -> Decomposition:
        if not isinstance(decomposition, Decomposition):
            raise EquivalenceError("gauge action requires a decomposition")
        if decomposition.space.ring != self.ring or decomposition.slot_count != len(self.scales):
            raise EquivalenceError("gauge witness does not match the decomposition")
        if decomposition.space.arity != 3:
            raise EquivalenceError("this matrix-multiplication gauge requires three factors")
        terms = []
        for term, (left, middle) in zip(decomposition.terms, self.scales):
            output = self.ring.inverse(self.ring.mul(left, middle))
            terms.append(RankOneTerm(term.space, (
                tuple(self.ring.mul(left, value) for value in term.factors[0]),
                tuple(self.ring.mul(middle, value) for value in term.factors[1]),
                tuple(self.ring.mul(output, value) for value in term.factors[2]),
            )))
        return Decomposition(decomposition.space, tuple(terms))

    def then(self, other: "GaugeWitness") -> "GaugeWitness":
        if (type(other) is not GaugeWitness or self.ring != other.ring
                or len(self.scales) != len(other.scales)):
            raise EquivalenceError("cannot compose incompatible gauge witnesses")
        return GaugeWitness(self.ring, tuple(
            (self.ring.mul(left1, left2), self.ring.mul(middle1, middle2))
            for (left1, middle1), (left2, middle2) in zip(self.scales, other.scales)
        ))

    def inverse(self) -> "GaugeWitness":
        return GaugeWitness(self.ring, tuple(
            (self.ring.inverse(left), self.ring.inverse(middle))
            for left, middle in self.scales
        ))


@dataclass(frozen=True)
class PermutationWitness:
    """``order[i]`` is the old slot placed in new slot ``i``."""

    order: tuple[int, ...]

    def __post_init__(self) -> None:
        try:
            normalized = tuple(self.order)
        except TypeError as exc:
            raise EquivalenceError("summand order must be a sequence") from exc
        if (any(not isinstance(index, int) or isinstance(index, bool)
                for index in normalized)
                or tuple(sorted(normalized)) != tuple(range(len(normalized)))):
            raise EquivalenceError("summand order is not a permutation")
        object.__setattr__(self, "order", normalized)

    @classmethod
    def identity(cls, slot_count: int) -> "PermutationWitness":
        if (not isinstance(slot_count, int) or isinstance(slot_count, bool)
                or slot_count < 0):
            raise EquivalenceError("permutation slot count must be a nonnegative integer")
        return cls(tuple(range(slot_count)))

    def apply(self, decomposition: Decomposition) -> Decomposition:
        if decomposition.slot_count != len(self.order):
            raise EquivalenceError("permutation has the wrong slot count")
        return Decomposition(decomposition.space,
                             tuple(decomposition.terms[index] for index in self.order))

    def then(self, other: "PermutationWitness") -> "PermutationWitness":
        if len(self.order) != len(other.order):
            raise EquivalenceError("cannot compose permutations of different sizes")
        return PermutationWitness(tuple(self.order[index] for index in other.order))

    def inverse(self) -> "PermutationWitness":
        inverse = [0] * len(self.order)
        for new_index, old_index in enumerate(self.order):
            inverse[old_index] = new_index
        return PermutationWitness(tuple(inverse))


@dataclass(frozen=True)
class SandwichWitness:
    matrix_format: MatrixFormat
    ring: BaseRing
    P: tuple[tuple[Scalar, ...], ...]
    Q: tuple[tuple[Scalar, ...], ...]
    R: tuple[tuple[Scalar, ...], ...]

    def __post_init__(self) -> None:
        if not isinstance(self.matrix_format, MatrixFormat):
            raise EquivalenceError("sandwich witness requires a MatrixFormat")
        if not isinstance(self.ring, BaseRing):
            raise EquivalenceError("sandwich witness requires a BaseRing")
        object.__setattr__(self, "P", _coerce_matrix(self.P, self.matrix_format.m,
                                                     self.ring, "P"))
        object.__setattr__(self, "Q", _coerce_matrix(self.Q, self.matrix_format.n,
                                                     self.ring, "Q"))
        object.__setattr__(self, "R", _coerce_matrix(self.R, self.matrix_format.p,
                                                     self.ring, "R"))

    @classmethod
    def identity(cls, matrix_format: MatrixFormat, ring: BaseRing) -> "SandwichWitness":
        return cls(
            matrix_format,
            ring,
            tuple(map(tuple, identity_matrix(matrix_format.m, ring))),
            tuple(map(tuple, identity_matrix(matrix_format.n, ring))),
            tuple(map(tuple, identity_matrix(matrix_format.p, ring))),
        )

    def _inverse_matrices(self) -> tuple[Matrix, Matrix, Matrix]:
        try:
            return (inverse_matrix(self.P, self.ring),
                    inverse_matrix(self.Q, self.ring),
                    inverse_matrix(self.R, self.ring))
        except ExactArithmeticError as exc:
            raise EquivalenceError(str(exc)) from exc

    def factor_maps(self) -> tuple[Matrix, Matrix, Matrix]:
        p_inverse, q_inverse, r_inverse = self._inverse_matrices()
        return (
            _two_sided_factor_map(
                transpose(p_inverse), transpose(self.Q),
                self.matrix_format.m, self.matrix_format.n, self.ring,
            ),
            _two_sided_factor_map(
                transpose(q_inverse), transpose(self.R),
                self.matrix_format.n, self.matrix_format.p, self.ring,
            ),
            _two_sided_factor_map(
                self.P, r_inverse,
                self.matrix_format.m, self.matrix_format.p, self.ring,
            ),
        )

    def _check_space(self, decomposition: Decomposition) -> None:
        if decomposition.space != self.matrix_format.tensor_space(self.ring):
            raise EquivalenceError(
                "sandwich witness requires its declared format and ring; base-change explicitly"
            )

    def apply_term(self, term: RankOneTerm) -> RankOneTerm:
        if term.space != self.matrix_format.tensor_space(self.ring):
            raise EquivalenceError("sandwich term has the wrong ambient type")
        maps = self.factor_maps()
        return RankOneTerm(term.space, tuple(
            tuple(matrix_vector_multiply(factor_map, factor, self.ring))
            for factor_map, factor in zip(maps, term.factors)
        ))

    def apply(self, decomposition: Decomposition) -> Decomposition:
        self._check_space(decomposition)
        return Decomposition(decomposition.space,
                             tuple(self.apply_term(term) for term in decomposition.terms))

    def apply_tensor(self, tensor: Tensor) -> Tensor:
        if tensor.space != self.matrix_format.tensor_space(self.ring):
            raise EquivalenceError("sandwich tensor has the wrong ambient type")
        return _apply_factor_maps(tensor, self.factor_maps())

    def operand_action(
        self,
        A: Sequence[Sequence[Scalar]],
        B: Sequence[Sequence[Scalar]],
        C: Sequence[Sequence[Scalar]],
    ) -> tuple[Matrix, Matrix, Matrix]:
        """Act on two input operands and one output matrix."""

        _, q_inverse, r_inverse = self._inverse_matrices()
        return (
            matrix_multiply(matrix_multiply(self.P, A, self.ring), q_inverse, self.ring),
            matrix_multiply(matrix_multiply(self.Q, B, self.ring), r_inverse, self.ring),
            matrix_multiply(matrix_multiply(self.P, C, self.ring), r_inverse, self.ring),
        )

    def then(self, other: "SandwichWitness") -> "SandwichWitness":
        if self.matrix_format != other.matrix_format or self.ring != other.ring:
            raise EquivalenceError("cannot compose incompatible sandwich witnesses")
        return SandwichWitness(
            self.matrix_format,
            self.ring,
            tuple(map(tuple, matrix_multiply(other.P, self.P, self.ring))),
            tuple(map(tuple, matrix_multiply(other.Q, self.Q, self.ring))),
            tuple(map(tuple, matrix_multiply(other.R, self.R, self.ring))),
        )

    def inverse(self) -> "SandwichWitness":
        p_inverse, q_inverse, r_inverse = self._inverse_matrices()
        return SandwichWitness(
            self.matrix_format,
            self.ring,
            tuple(map(tuple, p_inverse)),
            tuple(map(tuple, q_inverse)),
            tuple(map(tuple, r_inverse)),
        )


def _transpose_square_factor(
    matrix_format: MatrixFormat, factor: int, values: Sequence[Scalar]
) -> tuple[Scalar, ...]:
    return matrix_to_vector(transpose(vector_to_matrix(matrix_format, factor, values)))


@dataclass(frozen=True)
class FactorSymmetryWitness:
    """An element ``T^reflected C^rotation`` of the declared square D6 action."""

    matrix_format: MatrixFormat
    rotation: int = 0
    reflected: bool = False

    def __post_init__(self) -> None:
        if not isinstance(self.matrix_format, MatrixFormat):
            raise EquivalenceError("factor symmetry requires a MatrixFormat")
        if not self.matrix_format.is_square:
            raise EquivalenceError("cyclic/transpose factor symmetries require m=n=p")
        if not isinstance(self.rotation, int) or isinstance(self.rotation, bool):
            raise EquivalenceError("rotation must be an integer")
        if not isinstance(self.reflected, bool):
            raise EquivalenceError("reflection flag must be boolean")
        object.__setattr__(self, "rotation", self.rotation % 3)

    @classmethod
    def identity(cls, matrix_format: MatrixFormat) -> "FactorSymmetryWitness":
        return cls(matrix_format)

    @classmethod
    def cyclic(cls, matrix_format: MatrixFormat) -> "FactorSymmetryWitness":
        return cls(matrix_format, 1, False)

    @classmethod
    def transpose_symmetry(cls, matrix_format: MatrixFormat) -> "FactorSymmetryWitness":
        return cls(matrix_format, 0, True)

    def _cyclic_term(self, term: RankOneTerm) -> RankOneTerm:
        U, V, W = term.factors
        return RankOneTerm(term.space, (
            V,
            _transpose_square_factor(self.matrix_format, 2, W),
            _transpose_square_factor(self.matrix_format, 0, U),
        ))

    def _check_space(self, space: TensorSpace) -> None:
        if not isinstance(space, TensorSpace):
            raise EquivalenceError("factor symmetry requires a typed tensor space")
        if space != self.matrix_format.tensor_space(space.ring):
            raise EquivalenceError("factor symmetry has the wrong matrix tensor space")

    def _reflect_term(self, term: RankOneTerm) -> RankOneTerm:
        U, V, W = term.factors
        return RankOneTerm(term.space, (
            W,
            _transpose_square_factor(self.matrix_format, 1, V),
            U,
        ))

    def apply_term(self, term: RankOneTerm) -> RankOneTerm:
        self._check_space(term.space)
        result = term
        for _ in range(self.rotation):
            result = self._cyclic_term(result)
        if self.reflected:
            result = self._reflect_term(result)
        return result

    def apply(self, decomposition: Decomposition) -> Decomposition:
        self._check_space(decomposition.space)
        return Decomposition(decomposition.space,
                             tuple(self.apply_term(term) for term in decomposition.terms))

    def _cyclic_coordinate(self, coordinate: tuple[int, int, int]) -> tuple[int, int, int]:
        a_row, a_col = self.matrix_format.unflatten(0, coordinate[0])
        b_row, b_col = self.matrix_format.unflatten(1, coordinate[1])
        c_row, c_col = self.matrix_format.unflatten(2, coordinate[2])
        return (
            self.matrix_format.flat_index(0, b_row, b_col),
            self.matrix_format.flat_index(1, c_col, c_row),
            self.matrix_format.flat_index(2, a_col, a_row),
        )

    def _reflect_coordinate(self, coordinate: tuple[int, int, int]) -> tuple[int, int, int]:
        a_row, a_col = self.matrix_format.unflatten(0, coordinate[0])
        b_row, b_col = self.matrix_format.unflatten(1, coordinate[1])
        c_row, c_col = self.matrix_format.unflatten(2, coordinate[2])
        return (
            self.matrix_format.flat_index(0, c_row, c_col),
            self.matrix_format.flat_index(1, b_col, b_row),
            self.matrix_format.flat_index(2, a_row, a_col),
        )

    def apply_tensor(self, tensor: Tensor) -> Tensor:
        self._check_space(tensor.space)
        output: dict[tuple[int, ...], Scalar] = {}
        ring = tensor.space.ring
        for raw_coordinate, value in tensor.entries:
            coordinate = raw_coordinate  # arity is checked by the matrix-format dimensions
            for _ in range(self.rotation):
                coordinate = self._cyclic_coordinate(coordinate)  # type: ignore[arg-type]
            if self.reflected:
                coordinate = self._reflect_coordinate(coordinate)  # type: ignore[arg-type]
            output[coordinate] = ring.add(output.get(coordinate, ring.zero), value)
        return Tensor(tensor.space, output)

    def then(self, other: "FactorSymmetryWitness") -> "FactorSymmetryWitness":
        if self.matrix_format != other.matrix_format:
            raise EquivalenceError("cannot compose symmetries of different formats")
        rotation = self.rotation + (-1 if self.reflected else 1) * other.rotation
        return FactorSymmetryWitness(
            self.matrix_format, rotation, self.reflected ^ other.reflected
        )

    def inverse(self) -> "FactorSymmetryWitness":
        rotation = self.rotation if self.reflected else -self.rotation
        return FactorSymmetryWitness(self.matrix_format, rotation, self.reflected)


@dataclass(frozen=True)
class CompositeWitness:
    operations: tuple[Witness, ...]

    def __post_init__(self) -> None:
        if isinstance(self.operations, (str, bytes)):
            raise EquivalenceError("composite equivalence operations must be a sequence")
        try:
            operations = tuple(self.operations)
        except TypeError as exc:
            raise EquivalenceError(
                "composite equivalence operations must be a sequence"
            ) from exc
        allowed = (
            GaugeWitness, PermutationWitness, SandwichWitness,
            FactorSymmetryWitness,
        )
        if any(type(operation) not in allowed for operation in operations):
            raise EquivalenceError(
                "composite witness accepts only declared equivalence generators"
            )
        object.__setattr__(self, "operations", operations)

    @classmethod
    def identity(cls) -> "CompositeWitness":
        return cls(())

    def apply(self, decomposition: Decomposition) -> Decomposition:
        result = decomposition
        for operation in self.operations:
            result = operation.apply(result)
        return result

    def then(self, other: "CompositeWitness") -> "CompositeWitness":
        return CompositeWitness(self.operations + other.operations)

    def inverse(self) -> "CompositeWitness":
        return CompositeWitness(tuple(operation.inverse()
                                      for operation in reversed(self.operations)))


def evaluate_form(matrix: Sequence[Sequence[Scalar]], form: Sequence[Scalar],
                  ring: BaseRing) -> Scalar:
    """Entrywise pairing of a coefficient form with an operand matrix."""

    flat = [value for row in matrix for value in row]
    if len(flat) != len(form):
        raise EquivalenceError("form/operand shape mismatch")
    total = ring.zero
    for coefficient, value in zip(form, flat):
        total = ring.add(total, ring.mul(coefficient, value))
    return total


__all__ = [
    "CompositeWitness", "EquivalenceError", "FactorSymmetryWitness",
    "GaugeWitness", "PermutationWitness", "SandwichWitness", "evaluate_form",
]
