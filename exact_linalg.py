"""Exact rings and small-matrix linear algebra for the typed tensor core.

Only the Python standard library is used.  Finite-field elements are represented
by their canonical integer residues, with prime moduli restricted explicitly to
the unsigned 64-bit range and checked by deterministic Miller--Rabin.  Rational
answers use ``Fraction``.

The integral kernel is deliberately separate from the rational nullspace.  It
is computed as a saturated lattice kernel by successively reducing integer row
functionals with unimodular column operations; merely clearing denominators in
a rational basis would not, in general, generate the full integer lattice.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from math import gcd
from typing import Iterable, Sequence


Scalar = int | Fraction
Matrix = list[list[Scalar]]
MAX_PRIME_MODULUS = (1 << 64) - 1


class ExactArithmeticError(ValueError):
    """Invalid exact-ring or matrix operation."""


def _is_prime(value: int) -> bool:
    """Deterministic Miller--Rabin primality test on the unsigned 64-bit range."""

    if value < 2:
        return False
    small_primes = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    if value in small_primes:
        return True
    if any(value % prime == 0 for prime in small_primes):
        return False
    odd_part = value - 1
    power_of_two = 0
    while odd_part % 2 == 0:
        odd_part //= 2
        power_of_two += 1
    # This witness set is deterministic for every n < 2^64.
    for witness in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        if witness % value == 0:
            continue
        residue = pow(witness, odd_part, value)
        if residue in (1, value - 1):
            continue
        for _ in range(power_of_two - 1):
            residue = pow(residue, 2, value)
            if residue == value - 1:
                break
        else:
            return False
    return True


@dataclass(frozen=True)
class BaseRing:
    """One of ``Z``, ``Q``, or a prime field ``GF(p)``."""

    kind: str
    modulus: int | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.kind, str):
            raise ExactArithmeticError("base-ring kind must be a string")
        if self.kind not in {"Z", "Q", "GF"}:
            raise ExactArithmeticError(f"unsupported base ring {self.kind!r}")
        if self.kind == "GF":
            if not isinstance(self.modulus, int) or isinstance(self.modulus, bool):
                raise ExactArithmeticError("GF modulus must be an integer")
            if self.modulus > MAX_PRIME_MODULUS:
                raise ExactArithmeticError(
                    "GF modulus exceeds the supported unsigned 64-bit range"
                )
            if not _is_prime(self.modulus):
                raise ExactArithmeticError("GF modulus must be prime")
        elif self.modulus is not None:
            raise ExactArithmeticError(f"{self.kind} does not take a modulus")

    @classmethod
    def integers(cls) -> "BaseRing":
        return cls("Z")

    @classmethod
    def rationals(cls) -> "BaseRing":
        return cls("Q")

    @classmethod
    def prime_field(cls, prime: int) -> "BaseRing":
        return cls("GF", prime)

    @property
    def characteristic(self) -> int:
        if self.kind != "GF":
            return 0
        modulus = self.modulus
        if not isinstance(modulus, int):
            raise ExactArithmeticError("invalid finite-field construction invariant")
        return modulus

    @property
    def label(self) -> str:
        return f"GF({self.modulus})" if self.kind == "GF" else self.kind

    @property
    def zero(self) -> Scalar:
        return 0 if self.kind != "Q" else Fraction(0)

    @property
    def one(self) -> Scalar:
        return 1 if self.kind != "Q" else Fraction(1)

    def coerce(self, value: Scalar) -> Scalar:
        if isinstance(value, bool) or not isinstance(value, (int, Fraction)):
            raise ExactArithmeticError(f"cannot coerce {value!r} into {self.label}")
        fraction = Fraction(value)
        if self.kind == "Z":
            if fraction.denominator != 1:
                raise ExactArithmeticError("a nonintegral rational requires base change to Q")
            return fraction.numerator
        if self.kind == "Q":
            return fraction
        modulus = self.modulus
        if not isinstance(modulus, int):
            raise ExactArithmeticError("invalid finite-field construction invariant")
        denominator = fraction.denominator % modulus
        if denominator == 0:
            raise ExactArithmeticError(
                f"denominator {fraction.denominator} is zero modulo {modulus}"
            )
        return (fraction.numerator * pow(denominator, -1, modulus)) % modulus

    def coerce_from(self, value: Scalar, source: "BaseRing") -> Scalar:
        """Apply one of the explicitly supported coefficient base changes.

        The natural maps from ``Z`` and coefficientwise reduction from ``Q``
        to ``GF(p)`` are supported.  A finite-field residue has no canonical
        lift to characteristic zero, and an integral-looking rational is not
        silently treated as a ``Q -> Z`` base change.
        """

        if not isinstance(source, BaseRing):
            raise ExactArithmeticError("base change requires a declared source ring")
        source_value = source.coerce(value)
        if self == source:
            return self.coerce(source_value)
        if source.kind == "Z" and self.kind in {"Q", "GF"}:
            return self.coerce(source_value)
        if source.kind == "Q" and self.kind == "GF":
            return self.coerce(source_value)
        raise ExactArithmeticError(
            f"no declared coefficient base change {source.label} -> {self.label}; "
            "a lift requires explicit witness data"
        )

    def add(self, left: Scalar, right: Scalar) -> Scalar:
        return self.coerce(self.coerce(left) + self.coerce(right))

    def sub(self, left: Scalar, right: Scalar) -> Scalar:
        return self.coerce(self.coerce(left) - self.coerce(right))

    def neg(self, value: Scalar) -> Scalar:
        return self.coerce(-self.coerce(value))

    def mul(self, left: Scalar, right: Scalar) -> Scalar:
        return self.coerce(self.coerce(left) * self.coerce(right))

    def is_zero(self, value: Scalar) -> bool:
        return self.coerce(value) == self.zero

    def is_unit(self, value: Scalar) -> bool:
        coerced = self.coerce(value)
        if self.kind == "Z":
            return coerced in (-1, 1)
        return not self.is_zero(coerced)

    def inverse(self, value: Scalar) -> Scalar:
        coerced = self.coerce(value)
        if not self.is_unit(coerced):
            raise ExactArithmeticError(f"{coerced!r} is not a unit in {self.label}")
        if self.kind == "Z":
            return coerced
        if self.kind == "Q":
            return Fraction(1, 1) / coerced
        modulus = self.modulus
        if not isinstance(modulus, int):
            raise ExactArithmeticError("invalid finite-field construction invariant")
        return pow(int(coerced), -1, modulus)

    def to_json(self) -> dict[str, object]:
        return {"kind": self.kind, "modulus": self.modulus}

    @classmethod
    def from_json(cls, value: object) -> "BaseRing":
        if not isinstance(value, dict) or set(value) != {"kind", "modulus"}:
            raise ExactArithmeticError("ring JSON must have exactly kind/modulus")
        return cls(value["kind"], value["modulus"])  # type: ignore[arg-type]


Z = BaseRing.integers()
Q = BaseRing.rationals()


def _rows(matrix: Sequence[Sequence[Scalar]]) -> list[list[Scalar]]:
    rows = [list(row) for row in matrix]
    if not rows:
        return []
    width = len(rows[0])
    if any(len(row) != width for row in rows):
        raise ExactArithmeticError("matrix rows have inconsistent lengths")
    return rows


def matrix_shape(matrix: Sequence[Sequence[Scalar]]) -> tuple[int, int]:
    rows = _rows(matrix)
    return len(rows), len(rows[0]) if rows else 0


def identity_matrix(size: int, ring: BaseRing = Z) -> Matrix:
    if not isinstance(size, int) or isinstance(size, bool) or size < 0:
        raise ExactArithmeticError("identity size must be a nonnegative integer")
    return [[ring.one if row == col else ring.zero for col in range(size)]
            for row in range(size)]


def transpose(matrix: Sequence[Sequence[Scalar]]) -> Matrix:
    rows = _rows(matrix)
    if not rows:
        return []
    return [list(column) for column in zip(*rows)]


def matrix_multiply(
    left: Sequence[Sequence[Scalar]],
    right: Sequence[Sequence[Scalar]],
    ring: BaseRing = Q,
) -> Matrix:
    a = _rows(left)
    b = _rows(right)
    ar, ac = matrix_shape(a)
    br, bc = matrix_shape(b)
    if ac != br:
        raise ExactArithmeticError(f"matrix shape mismatch {(ar, ac)} x {(br, bc)}")
    return [[sum((ring.mul(a[i][k], b[k][j]) for k in range(ac)), ring.zero)
             if ring.kind != "GF"
             else ring.coerce(sum(int(ring.mul(a[i][k], b[k][j])) for k in range(ac)))
             for j in range(bc)] for i in range(ar)]


def matrix_vector_multiply(
    matrix: Sequence[Sequence[Scalar]],
    vector: Sequence[Scalar],
    ring: BaseRing = Q,
) -> list[Scalar]:
    rows = _rows(matrix)
    if rows and len(rows[0]) != len(vector):
        raise ExactArithmeticError("matrix/vector shape mismatch")
    result = []
    for row in rows:
        total = ring.zero
        for coefficient, value in zip(row, vector):
            total = ring.add(total, ring.mul(coefficient, value))
        result.append(total)
    return result


def _field_rref(
    matrix: Sequence[Sequence[Scalar]], ring: BaseRing
) -> tuple[Matrix, tuple[int, ...]]:
    if ring.kind == "Z":
        ring = Q
    rows = [[ring.coerce(value) for value in row] for row in _rows(matrix)]
    if not rows:
        return rows, ()
    row_index = 0
    pivots: list[int] = []
    for column in range(len(rows[0])):
        pivot = next((candidate for candidate in range(row_index, len(rows))
                      if not ring.is_zero(rows[candidate][column])), None)
        if pivot is None:
            continue
        rows[row_index], rows[pivot] = rows[pivot], rows[row_index]
        inverse = ring.inverse(rows[row_index][column])
        rows[row_index] = [ring.mul(inverse, value) for value in rows[row_index]]
        for candidate in range(len(rows)):
            if candidate == row_index or ring.is_zero(rows[candidate][column]):
                continue
            factor = rows[candidate][column]
            rows[candidate] = [
                ring.sub(value, ring.mul(factor, pivot_value))
                for value, pivot_value in zip(rows[candidate], rows[row_index])
            ]
        pivots.append(column)
        row_index += 1
        if row_index == len(rows):
            break
    return rows, tuple(pivots)


def rational_rank(matrix: Sequence[Sequence[Scalar]]) -> int:
    """Rank over Q, including for an integral input matrix."""

    return len(_field_rref(matrix, Q)[1])


def rank(matrix: Sequence[Sequence[Scalar]], ring: BaseRing) -> int:
    return rational_rank(matrix) if ring.kind == "Z" else len(_field_rref(matrix, ring)[1])


def rational_nullspace(matrix: Sequence[Sequence[Scalar]]) -> tuple[tuple[Fraction, ...], ...]:
    rows = _rows(matrix)
    column_count = len(rows[0]) if rows else 0
    reduced, pivots = _field_rref(rows, Q)
    free = [column for column in range(column_count) if column not in pivots]
    basis = []
    for free_column in free:
        vector = [Fraction(0) for _ in range(column_count)]
        vector[free_column] = Fraction(1)
        for row_index, pivot_column in enumerate(pivots):
            vector[pivot_column] = -Fraction(reduced[row_index][free_column])
        basis.append(tuple(vector))
    return tuple(basis)


def nullspace(
    matrix: Sequence[Sequence[Scalar]], ring: BaseRing
) -> tuple[tuple[Scalar, ...], ...]:
    if ring.kind == "Z":
        return rational_nullspace(matrix)
    rows = _rows(matrix)
    column_count = len(rows[0]) if rows else 0
    reduced, pivots = _field_rref(rows, ring)
    free = [column for column in range(column_count) if column not in pivots]
    basis: list[tuple[Scalar, ...]] = []
    for free_column in free:
        vector = [ring.zero for _ in range(column_count)]
        vector[free_column] = ring.one
        for row_index, pivot_column in enumerate(pivots):
            vector[pivot_column] = ring.neg(reduced[row_index][free_column])
        basis.append(tuple(vector))
    return tuple(basis)


def _extended_gcd(left: int, right: int) -> tuple[int, int, int]:
    """Return nonnegative g and coefficients s,t with s*left+t*right=g."""

    old_r, r = left, right
    old_s, s = 1, 0
    old_t, t = 0, 1
    while r:
        quotient = old_r // r
        old_r, r = r, old_r - quotient * r
        old_s, s = s, old_s - quotient * s
        old_t, t = t, old_t - quotient * t
    if old_r < 0:
        old_r, old_s, old_t = -old_r, -old_s, -old_t
    return old_r, old_s, old_t


def _linear_form_kernel_transform(coefficients: Sequence[int]) -> list[list[int]]:
    """Unimodular U with ``coefficients * U == (g,0,...,0)``."""

    width = len(coefficients)
    transform = [[int(row == column) for column in range(width)] for row in range(width)]
    current = list(coefficients)
    for column in range(1, width):
        left, right = current[0], current[column]
        if left == 0 and right == 0:
            continue
        common, s, t = _extended_gcd(left, right)
        old_first = [transform[row][0] for row in range(width)]
        old_column = [transform[row][column] for row in range(width)]
        for row in range(width):
            transform[row][0] = s * old_first[row] + t * old_column[row]
            transform[row][column] = (
                -(right // common) * old_first[row]
                + (left // common) * old_column[row]
            )
        current[0], current[column] = common, 0
    return transform


def integral_kernel(matrix: Sequence[Sequence[int]]) -> tuple[tuple[int, ...], ...]:
    """A saturated Z-basis of ``{x in Z^n : A*x=0}``.

    This is not the rational nullspace.  Each processed equation changes the
    current lattice basis by a unimodular coordinate transform and drops the
    single coordinate on which that equation acts.
    """

    rows = _rows(matrix)
    if any(isinstance(value, bool) or not isinstance(value, int)
           for row in rows for value in row):
        raise ExactArithmeticError("integral_kernel requires an integer matrix")
    column_count = len(rows[0]) if rows else 0
    lattice = [[int(row == column) for column in range(column_count)]
               for row in range(column_count)]  # ambient rows, lattice columns
    for equation in rows:
        width = len(lattice[0]) if lattice else 0
        if width == 0:
            break
        restricted = [sum(equation[row] * lattice[row][column]
                          for row in range(column_count))
                      for column in range(width)]
        if not any(restricted):
            continue
        transform = _linear_form_kernel_transform(restricted)
        kernel_columns = [[transform[row][column] for column in range(1, width)]
                          for row in range(width)]
        lattice = [[sum(lattice[row][k] * kernel_columns[k][column]
                        for k in range(width))
                    for column in range(width - 1)]
                   for row in range(column_count)]
    width = len(lattice[0]) if lattice else 0
    return tuple(tuple(lattice[row][column] for row in range(column_count))
                 for column in range(width))


def determinant(matrix: Sequence[Sequence[Scalar]], ring: BaseRing = Q) -> Scalar:
    rows = _rows(matrix)
    size, width = matrix_shape(rows)
    if size != width:
        raise ExactArithmeticError("determinant requires a square matrix")
    if size == 0:
        return ring.one
    if ring.kind == "Z":
        work = [[Z.coerce(value) for value in row] for row in rows]
        sign, previous = 1, 1
        for column in range(size - 1):
            pivot = next((row for row in range(column, size) if work[row][column]), None)
            if pivot is None:
                return 0
            if pivot != column:
                work[column], work[pivot] = work[pivot], work[column]
                sign = -sign
            pivot_value = work[column][column]
            for row in range(column + 1, size):
                for target in range(column + 1, size):
                    numerator = (
                        work[row][target] * pivot_value
                        - work[row][column] * work[column][target]
                    )
                    if numerator % previous:
                        raise ExactArithmeticError("fraction-free determinant lost exact divisibility")
                    work[row][target] = numerator // previous
            previous = pivot_value
        return sign * work[-1][-1]
    work = [[ring.coerce(value) for value in row] for row in rows]
    result = ring.one
    sign = 1
    for column in range(size):
        pivot = next((row for row in range(column, size)
                      if not ring.is_zero(work[row][column])), None)
        if pivot is None:
            return ring.zero
        if pivot != column:
            work[column], work[pivot] = work[pivot], work[column]
            sign = -sign
        pivot_value = work[column][column]
        result = ring.mul(result, pivot_value)
        inverse = ring.inverse(pivot_value)
        for row in range(column + 1, size):
            if ring.is_zero(work[row][column]):
                continue
            factor = ring.mul(work[row][column], inverse)
            for target in range(column, size):
                work[row][target] = ring.sub(
                    work[row][target], ring.mul(factor, work[column][target])
                )
    return ring.neg(result) if sign < 0 else result


def inverse_matrix(
    matrix: Sequence[Sequence[Scalar]], ring: BaseRing
) -> Matrix:
    rows = _rows(matrix)
    size, width = matrix_shape(rows)
    if size != width:
        raise ExactArithmeticError("matrix inverse requires a square matrix")
    if ring.kind == "Z":
        return integer_inverse(rows)
    work = [[ring.coerce(value) for value in row] + identity_matrix(size, ring)[index]
            for index, row in enumerate(rows)]
    for column in range(size):
        pivot = next((row for row in range(column, size)
                      if not ring.is_zero(work[row][column])), None)
        if pivot is None:
            raise ExactArithmeticError("matrix is singular")
        work[column], work[pivot] = work[pivot], work[column]
        scale = ring.inverse(work[column][column])
        work[column] = [ring.mul(scale, value) for value in work[column]]
        for row in range(size):
            if row == column or ring.is_zero(work[row][column]):
                continue
            factor = work[row][column]
            work[row] = [ring.sub(value, ring.mul(factor, pivot_value))
                         for value, pivot_value in zip(work[row], work[column])]
    return [row[size:] for row in work]


def integer_inverse(matrix: Sequence[Sequence[Scalar]]) -> Matrix:
    rows = _rows(matrix)
    det = determinant(rows, Z)
    if det not in (-1, 1):
        raise ExactArithmeticError("an integer inverse exists here only for unimodular matrices")
    rational = inverse_matrix(rows, Q)
    result: Matrix = []
    for row in rational:
        integral_row = []
        for value in row:
            fraction = Fraction(value)
            if fraction.denominator != 1:
                raise ExactArithmeticError("unimodular inverse unexpectedly became nonintegral")
            integral_row.append(fraction.numerator)
        result.append(integral_row)
    return result


def coerce_matrix(matrix: Sequence[Sequence[Scalar]], ring: BaseRing) -> Matrix:
    return [[ring.coerce(value) for value in row] for row in _rows(matrix)]


def primitive_integer_vector(values: Iterable[int]) -> tuple[int, ...]:
    vector = tuple(values)
    common = 0
    for value in vector:
        common = gcd(common, abs(value))
    if common == 0:
        return vector
    result = tuple(value // common for value in vector)
    first = next((value for value in result if value), 1)
    return tuple(-value for value in result) if first < 0 else result
