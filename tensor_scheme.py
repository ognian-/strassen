"""Typed ambient tensor spaces, rank-one slots, and decompositions.

The matrix-multiplication convention is

    A* (m x n coefficient forms) tensor
    B* (n x p coefficient forms) tensor
    C  (m x p output matrices).

General ``TensorSpace`` and ``Tensor`` objects are not restricted to matrix
multiplication or to three factors.  ``RankOneTerm`` and ``Decomposition`` use
the arity of their declared ambient space.  Rank-one expansion iterates only
the Cartesian product of nonzero factor supports, and decomposition expansion
accumulates every term into one exact coefficient map before sorting once.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from typing import ClassVar, Iterator, Mapping, Sequence

from exact_linalg import BaseRing, ExactArithmeticError, Q, Scalar, Z


class TensorTypeError(ValueError):
    """A tensor, term, or decomposition violates its declared type."""


@dataclass(frozen=True)
class FactorSpace:
    name: str
    basis: tuple[str, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name.strip():
            raise TensorTypeError("factor name must be nonempty")
        if not isinstance(self.basis, (tuple, list)):
            raise TensorTypeError(f"{self.name}: basis must be a sequence of labels")
        basis = tuple(self.basis)
        if not basis or any(not isinstance(item, str) or not item.strip()
                            for item in basis):
            raise TensorTypeError(f"{self.name}: basis must contain nonempty labels")
        if len(basis) != len(set(basis)):
            raise TensorTypeError(f"{self.name}: duplicate basis label")
        object.__setattr__(self, "basis", basis)

    @property
    def dimension(self) -> int:
        return len(self.basis)


@dataclass(frozen=True)
class TensorSpace:
    ring: BaseRing
    factors: tuple[FactorSpace, ...]
    name: str = "ambient_tensor_space"

    def __post_init__(self) -> None:
        if not isinstance(self.ring, BaseRing):
            raise TensorTypeError("tensor space requires a BaseRing")
        if not isinstance(self.factors, (tuple, list)):
            raise TensorTypeError("tensor factors must be a sequence")
        factors = tuple(self.factors)
        if not factors or any(not isinstance(factor, FactorSpace)
                              for factor in factors):
            raise TensorTypeError("tensor space requires typed factors")
        if len({factor.name for factor in factors}) != len(factors):
            raise TensorTypeError("tensor factor names must be unique")
        if not isinstance(self.name, str) or not self.name.strip():
            raise TensorTypeError("tensor-space name must be nonempty")
        object.__setattr__(self, "factors", factors)

    @property
    def arity(self) -> int:
        return len(self.factors)

    @property
    def dimensions(self) -> tuple[int, ...]:
        return tuple(factor.dimension for factor in self.factors)

    @property
    def coordinate_count(self) -> int:
        count = 1
        for dimension in self.dimensions:
            count *= dimension
        return count

    def coordinate_is_valid(self, coordinate: Sequence[int]) -> bool:
        return (len(coordinate) == self.arity
                and all(isinstance(index, int) and not isinstance(index, bool)
                        and 0 <= index < dimension
                        for index, dimension in zip(coordinate, self.dimensions)))

    def coordinates(self) -> tuple[tuple[int, ...], ...]:
        return tuple(product(*(range(dimension) for dimension in self.dimensions)))

    def base_change(self, ring: BaseRing) -> "TensorSpace":
        try:
            ring.coerce_from(self.ring.zero, self.ring)
        except ExactArithmeticError as exc:
            raise TensorTypeError(str(exc)) from exc
        return TensorSpace(ring, self.factors, self.name)


class Tensor:
    """A sparse exact tensor in a declared ambient space."""

    __slots__ = ("space", "_entries")

    def __init__(
        self,
        space: TensorSpace,
        coefficients: Mapping[Sequence[int], Scalar] | None = None,
    ) -> None:
        if not isinstance(space, TensorSpace):
            raise TensorTypeError("Tensor requires a TensorSpace")
        normalized: dict[tuple[int, ...], Scalar] = {}
        for raw_coordinate, raw_value in (coefficients or {}).items():
            coordinate = tuple(raw_coordinate)
            if not space.coordinate_is_valid(coordinate):
                raise TensorTypeError(f"invalid tensor coordinate {coordinate}")
            try:
                value = space.ring.coerce(raw_value)
            except ExactArithmeticError as exc:
                raise TensorTypeError(str(exc)) from exc
            if not space.ring.is_zero(value):
                normalized[coordinate] = value
        self.space = space
        self._entries = tuple(sorted(normalized.items()))

    @classmethod
    def zero(cls, space: TensorSpace) -> "Tensor":
        return cls(space)

    @property
    def entries(self) -> tuple[tuple[tuple[int, ...], Scalar], ...]:
        return self._entries

    @property
    def coefficients(self) -> dict[tuple[int, ...], Scalar]:
        return dict(self._entries)

    @property
    def support(self) -> frozenset[tuple[int, ...]]:
        return frozenset(coordinate for coordinate, _ in self._entries)

    def coefficient(self, coordinate: Sequence[int]) -> Scalar:
        key = tuple(coordinate)
        if not self.space.coordinate_is_valid(key):
            raise TensorTypeError(f"invalid tensor coordinate {key}")
        return self.coefficients.get(key, self.space.ring.zero)

    def _same_space(self, other: "Tensor") -> None:
        if not isinstance(other, Tensor) or self.space != other.space:
            raise TensorTypeError("tensor operation requires the same ambient space")

    def __add__(self, other: "Tensor") -> "Tensor":
        self._same_space(other)
        ring = self.space.ring
        values = self.coefficients
        for coordinate, value in other.entries:
            values[coordinate] = ring.add(values.get(coordinate, ring.zero), value)
        return Tensor(self.space, values)

    def __sub__(self, other: "Tensor") -> "Tensor":
        self._same_space(other)
        ring = self.space.ring
        values = self.coefficients
        for coordinate, value in other.entries:
            values[coordinate] = ring.sub(values.get(coordinate, ring.zero), value)
        return Tensor(self.space, values)

    def scale(self, scalar: Scalar) -> "Tensor":
        ring = self.space.ring
        value = ring.coerce(scalar)
        return Tensor(self.space, {
            coordinate: ring.mul(value, coefficient)
            for coordinate, coefficient in self.entries
        })

    def base_change(self, ring: BaseRing) -> "Tensor":
        target_space = self.space.base_change(ring)
        try:
            coefficients = {
                coordinate: ring.coerce_from(value, self.space.ring)
                for coordinate, value in self.entries
            }
        except ExactArithmeticError as exc:
            raise TensorTypeError(str(exc)) from exc
        return Tensor(target_space, coefficients)

    def dense_coefficients(self) -> tuple[Scalar, ...]:
        return tuple(self.coefficient(coordinate) for coordinate in self.space.coordinates())

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Tensor) and self.space == other.space and self.entries == other.entries

    def __repr__(self) -> str:
        return f"Tensor(space={self.space.name!r}, entries={len(self.entries)})"


@dataclass(frozen=True)
class RankOneTerm:
    space: TensorSpace
    factors: tuple[tuple[Scalar, ...], ...]

    def __post_init__(self) -> None:
        if not isinstance(self.space, TensorSpace):
            raise TensorTypeError("rank-one term requires an ambient TensorSpace")
        if len(self.factors) != self.space.arity:
            raise TensorTypeError("rank-one term has the wrong number of factors")
        normalized: list[tuple[Scalar, ...]] = []
        for factor, factor_space in zip(self.factors, self.space.factors):
            if len(factor) != factor_space.dimension:
                raise TensorTypeError(
                    f"factor {factor_space.name} has length {len(factor)}, "
                    f"expected {factor_space.dimension}"
                )
            normalized.append(tuple(self.space.ring.coerce(value) for value in factor))
        object.__setattr__(self, "factors", tuple(normalized))

    @property
    def is_nonzero(self) -> bool:
        ring = self.space.ring
        return all(any(not ring.is_zero(value) for value in factor)
                   for factor in self.factors)

    def expand(self) -> Tensor:
        return Tensor(self.space, dict(self.iter_expanded_entries()))

    def iter_expanded_entries(self) -> Iterator[tuple[tuple[int, ...], Scalar]]:
        """Yield only the Cartesian product of nonzero factor coordinates."""

        ring = self.space.ring
        supports: list[tuple[tuple[int, Scalar], ...]] = []
        for factor in self.factors:
            support = tuple((index, value) for index, value in enumerate(factor)
                            if not ring.is_zero(value))
            if not support:
                return
            supports.append(support)
        for selected in product(*supports):
            coordinate = tuple(index for index, _ in selected)
            value = ring.one
            for _, factor_value in selected:
                value = ring.mul(value, factor_value)
            if not ring.is_zero(value):
                yield coordinate, value

    def scale_factor(self, factor_index: int, scalar: Scalar) -> "RankOneTerm":
        if (not isinstance(factor_index, int) or isinstance(factor_index, bool)
                or not 0 <= factor_index < len(self.factors)):
            raise TensorTypeError("factor index out of range")
        ring = self.space.ring
        scaled = list(self.factors)
        scaled[factor_index] = tuple(ring.mul(scalar, value)
                                    for value in scaled[factor_index])
        return RankOneTerm(self.space, tuple(scaled))

    def base_change(self, ring: BaseRing) -> "RankOneTerm":
        target_space = self.space.base_change(ring)
        try:
            factors = tuple(
                tuple(ring.coerce_from(value, self.space.ring) for value in factor)
                for factor in self.factors
            )
        except ExactArithmeticError as exc:
            raise TensorTypeError(str(exc)) from exc
        return RankOneTerm(target_space, factors)


@dataclass(frozen=True)
class Decomposition:
    """An ordered list of Brent slots; nonzero terms are a separate locus test."""

    space: TensorSpace
    terms: tuple[RankOneTerm, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.space, TensorSpace):
            raise TensorTypeError("decomposition requires an ambient TensorSpace")
        if not isinstance(self.terms, (tuple, list)):
            raise TensorTypeError("decomposition terms must be a sequence")
        terms = tuple(self.terms)
        if any(not isinstance(term, RankOneTerm) or term.space != self.space
               for term in terms):
            raise TensorTypeError("all decomposition terms must inhabit the declared space")
        object.__setattr__(self, "terms", terms)

    @property
    def slot_count(self) -> int:
        return len(self.terms)

    @property
    def is_nonzero_presentation(self) -> bool:
        return all(term.is_nonzero for term in self.terms)

    def require_nonzero_presentation(self) -> None:
        if not self.is_nonzero_presentation:
            raise TensorTypeError("the Brent-slot scheme is outside the nonzero-term locus")

    def expand(self) -> Tensor:
        ring = self.space.ring
        coefficients: dict[tuple[int, ...], Scalar] = {}
        for term in self.terms:
            for coordinate, value in term.iter_expanded_entries():
                total = ring.add(coefficients.get(coordinate, ring.zero), value)
                if ring.is_zero(total):
                    coefficients.pop(coordinate, None)
                else:
                    coefficients[coordinate] = total
        return Tensor(self.space, coefficients)

    def base_change(self, ring: BaseRing) -> "Decomposition":
        target_space = self.space.base_change(ring)
        return Decomposition(target_space, tuple(term.base_change(ring) for term in self.terms))

    def replace_term(self, index: int, term: RankOneTerm) -> "Decomposition":
        if (not isinstance(index, int) or isinstance(index, bool)
                or not 0 <= index < self.slot_count or term.space != self.space):
            raise TensorTypeError("invalid replacement term")
        terms = list(self.terms)
        terms[index] = term
        return Decomposition(self.space, tuple(terms))


@dataclass(frozen=True)
class MatrixFormat:
    """Matrix multiplication ``<m,n,p>``: ``(m x n)*(n x p) -> (m x p)``."""

    m: int
    n: int
    p: int

    def __post_init__(self) -> None:
        if any(not isinstance(value, int) or isinstance(value, bool) or value <= 0
               for value in (self.m, self.n, self.p)):
            raise TensorTypeError("matrix-format dimensions must be positive integers")

    @property
    def is_square(self) -> bool:
        return self.m == self.n == self.p

    @property
    def factor_dimensions(self) -> tuple[int, int, int]:
        return self.m * self.n, self.n * self.p, self.m * self.p

    @staticmethod
    def _basis(prefix: str, rows: int, columns: int) -> tuple[str, ...]:
        # Retain the traditional a11 spelling for single-digit formats.  Once
        # either index can have multiple digits, an underscore makes the pair
        # injective: a1_11 and a11_1 cannot collide.
        separated = rows >= 10 or columns >= 10
        return tuple(
            f"{prefix}{row}_{column}" if separated else f"{prefix}{row}{column}"
            for row in range(1, rows + 1)
            for column in range(1, columns + 1)
        )

    def tensor_space(self, ring: BaseRing = Z) -> TensorSpace:
        return TensorSpace(
            ring,
            (
                FactorSpace("A_dual", self._basis("a", self.m, self.n)),
                FactorSpace("B_dual", self._basis("b", self.n, self.p)),
                FactorSpace("C_output", self._basis("c", self.m, self.p)),
            ),
            name=f"matrix_multiplication_{self.m}_{self.n}_{self.p}",
        )

    def canonical_target_tensor(self, ring: BaseRing = Z) -> Tensor:
        """The coefficientwise canonical matrix-multiplication tensor."""

        space = self.tensor_space(ring)
        coefficients: dict[tuple[int, int, int], Scalar] = {}
        for i in range(self.m):
            for j in range(self.n):
                for k in range(self.p):
                    coordinate = (
                        self.flat_index(0, i, j),
                        self.flat_index(1, j, k),
                        self.flat_index(2, i, k),
                    )
                    coefficients[coordinate] = ring.one
        return Tensor(space, coefficients)

    def to_json(self) -> dict[str, int]:
        return {"m": self.m, "n": self.n, "p": self.p}

    @classmethod
    def from_json(cls, value: object) -> "MatrixFormat":
        if not isinstance(value, dict) or set(value) != {"m", "n", "p"}:
            raise TensorTypeError("matrix format JSON must have exactly m/n/p")
        return cls(value["m"], value["n"], value["p"])  # type: ignore[arg-type]

    def flat_index(self, factor: int, row: int, column: int) -> int:
        shapes = ((self.m, self.n), (self.n, self.p), (self.m, self.p))
        if (not isinstance(factor, int) or isinstance(factor, bool)
                or not 0 <= factor < 3):
            raise TensorTypeError("matrix factor index out of range")
        rows, columns = shapes[factor]
        if (not isinstance(row, int) or isinstance(row, bool)
                or not isinstance(column, int) or isinstance(column, bool)
                or not (0 <= row < rows and 0 <= column < columns)):
            raise TensorTypeError("matrix coordinate out of range")
        return row * columns + column

    def unflatten(self, factor: int, index: int) -> tuple[int, int]:
        if not isinstance(factor, int) or isinstance(factor, bool) or not 0 <= factor < 3:
            raise TensorTypeError("matrix factor index out of range")
        columns = (self.n, self.p, self.p)[factor]
        dimension = self.factor_dimensions[factor]
        if (not isinstance(index, int) or isinstance(index, bool)
                or not 0 <= index < dimension):
            raise TensorTypeError("flat matrix coordinate out of range")
        return divmod(index, columns)


@dataclass(frozen=True)
class MatrixMultiplicationTarget:
    """A distinguished matrix-multiplication target in a general tensor space."""

    matrix_format: MatrixFormat
    tensor: Tensor
    kind: str = "matrix_multiplication"

    def __post_init__(self) -> None:
        if self.tensor.space != self.matrix_format.tensor_space(self.tensor.space.ring):
            raise TensorTypeError("matrix-multiplication target has the wrong ambient space")
        if self.kind != "matrix_multiplication":
            raise TensorTypeError("invalid distinguished-target kind")
        if self.tensor != self.matrix_format.canonical_target_tensor(self.tensor.space.ring):
            raise TensorTypeError(
                "matrix-multiplication target is not the canonical coefficient table"
            )

    @property
    def ring(self) -> BaseRing:
        return self.tensor.space.ring

    def base_change(self, ring: BaseRing) -> "MatrixMultiplicationTarget":
        return MatrixMultiplicationTarget(self.matrix_format, self.tensor.base_change(ring))


@dataclass(frozen=True)
class AnalysisContext:
    base_ring: str
    characteristic: int | str
    rank_kind: str
    matrix_format: str
    coefficient_locus: str
    support_locus: str
    term_locus: str
    equivalence_group: str
    relation_kind: str

    _KEYS: ClassVar[tuple[str, ...]] = (
        "base_ring", "characteristic", "rank_kind", "matrix_format",
        "coefficient_locus", "support_locus", "term_locus",
        "equivalence_group", "relation_kind",
    )

    def __post_init__(self) -> None:
        for key in self._KEYS:
            value = getattr(self, key)
            if key == "characteristic":
                if (isinstance(value, int) and not isinstance(value, bool)
                        and value >= 0):
                    continue
                if isinstance(value, str) and value.strip():
                    continue
                raise TensorTypeError(
                    "analysis context characteristic must be nonnegative or a nonempty label"
                )
            if not isinstance(value, str) or not value.strip():
                raise TensorTypeError(f"analysis context {key} must be nonempty")

    def to_json(self) -> dict[str, object]:
        return {key: getattr(self, key) for key in self._KEYS}

    @classmethod
    def from_json(cls, value: object) -> "AnalysisContext":
        if not isinstance(value, dict) or set(value) != set(cls._KEYS):
            raise TensorTypeError("analysis context has missing or extra fields")
        return cls(**value)  # type: ignore[arg-type]


def vector_to_matrix(
    matrix_format: MatrixFormat, factor: int, vector: Sequence[Scalar]
) -> list[list[Scalar]]:
    shapes = ((matrix_format.m, matrix_format.n),
              (matrix_format.n, matrix_format.p),
              (matrix_format.m, matrix_format.p))
    if not isinstance(factor, int) or isinstance(factor, bool) or not 0 <= factor < 3:
        raise TensorTypeError("matrix factor index out of range")
    rows, columns = shapes[factor]
    if len(vector) != rows * columns:
        raise TensorTypeError("factor vector has the wrong matrix shape")
    return [list(vector[row * columns:(row + 1) * columns]) for row in range(rows)]


def matrix_to_vector(matrix: Sequence[Sequence[Scalar]]) -> tuple[Scalar, ...]:
    rows = [list(row) for row in matrix]
    if rows and any(len(row) != len(rows[0]) for row in rows):
        raise TensorTypeError("matrix rows have inconsistent lengths")
    return tuple(value for row in rows for value in row)


__all__ = [
    "AnalysisContext", "BaseRing", "Decomposition", "FactorSpace",
    "MatrixFormat", "MatrixMultiplicationTarget", "Q", "RankOneTerm",
    "Tensor", "TensorSpace", "TensorTypeError", "Z", "matrix_to_vector",
    "vector_to_matrix",
]
