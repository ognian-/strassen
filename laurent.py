"""Bounded exact Laurent polynomials over declared coefficient fields.

The variable is named ``t`` and exponents may be negative.  All arithmetic is
coefficientwise in either ``Q`` or a prime field ``GF(p)``.  The bounds are
hard library limits: exceeding one is rejected before a product or determinant
is expanded.
"""

from __future__ import annotations

from collections.abc import Mapping as MappingABC
from dataclasses import dataclass
from itertools import islice, permutations
from math import factorial
from typing import Iterable, Sequence

from exact_linalg import BaseRing, ExactArithmeticError, Scalar


MAX_LAURENT_ABS_EXPONENT = 64
MAX_LAURENT_TERMS = 256
MAX_LAURENT_PRODUCT_PAIRS = 65_536
MAX_LAURENT_MATRIX_SIZE = 6
MAX_LAURENT_DETERMINANT_TERMS = factorial(MAX_LAURENT_MATRIX_SIZE)


class LaurentError(ValueError):
    """A Laurent polynomial or exact limiting operation is invalid."""


def _bounded_items(values: object, cap: int, label: str) -> tuple[object, ...]:
    """Consume no more than ``cap + 1`` items from an untrusted iterable."""

    if isinstance(values, (str, bytes, bytearray, MappingABC)):
        raise LaurentError(f"{label} must be a nontext sequence")
    try:
        iterator = iter(values)  # type: ignore[arg-type]
        items = tuple(islice(iterator, cap + 1))
    except Exception as exc:
        raise LaurentError(f"{label} must be a finite iterable") from exc
    if len(items) > cap:
        raise LaurentError(f"{label} exceeds its hard item ceiling")
    return items


def _require_field(ring: BaseRing) -> None:
    if not isinstance(ring, BaseRing) or ring.kind not in {"Q", "GF"}:
        raise LaurentError("Laurent arithmetic requires the declared field Q or GF(p)")


@dataclass(frozen=True)
class LaurentPolynomial:
    """A normalized finite sum ``sum coefficient * t**exponent``."""

    ring: BaseRing
    coefficients: tuple[tuple[int, Scalar], ...]

    def __post_init__(self) -> None:
        _require_field(self.ring)
        raw = []
        for item in _bounded_items(
            self.coefficients, MAX_LAURENT_TERMS, "Laurent coefficient terms"
        ):
            pair = _bounded_items(item, 2, "Laurent exponent/coefficient pair")
            if len(pair) != 2:
                raise LaurentError("each Laurent term requires exponent and coefficient")
            raw.append(pair)
        accumulated: dict[int, Scalar] = {}
        try:
            for item in raw:
                if len(item) != 2:
                    raise LaurentError("each Laurent term requires exponent and coefficient")
                exponent, value = item
                if (not isinstance(exponent, int) or isinstance(exponent, bool)
                        or abs(exponent) > MAX_LAURENT_ABS_EXPONENT):
                    raise LaurentError("Laurent exponent exceeds the hard supported range")
                coefficient = self.ring.coerce(value)
                accumulated[exponent] = self.ring.add(
                    accumulated.get(exponent, self.ring.zero), coefficient
                )
        except ExactArithmeticError as exc:
            raise LaurentError(str(exc)) from exc
        normalized = tuple(
            (exponent, value) for exponent, value in sorted(accumulated.items())
            if not self.ring.is_zero(value)
        )
        if len(normalized) > MAX_LAURENT_TERMS:
            raise LaurentError("normalized Laurent support exceeds its hard ceiling")
        object.__setattr__(self, "coefficients", normalized)

    @classmethod
    def zero(cls, ring: BaseRing) -> "LaurentPolynomial":
        return cls(ring, ())

    @classmethod
    def constant(cls, ring: BaseRing, value: Scalar) -> "LaurentPolynomial":
        return cls(ring, ((0, value),))

    @classmethod
    def monomial(
        cls, ring: BaseRing, exponent: int, coefficient: Scalar = 1
    ) -> "LaurentPolynomial":
        return cls(ring, ((exponent, coefficient),))

    @property
    def is_zero(self) -> bool:
        return not self.coefficients

    @property
    def valuation(self) -> int | None:
        return self.coefficients[0][0] if self.coefficients else None

    @property
    def leading_coefficient(self) -> Scalar:
        if not self.coefficients:
            raise LaurentError("the zero Laurent polynomial has no leading coefficient")
        return self.coefficients[0][1]

    def coefficient(self, exponent: int) -> Scalar:
        if not isinstance(exponent, int) or isinstance(exponent, bool):
            raise LaurentError("Laurent coefficient exponent must be an integer")
        return dict(self.coefficients).get(exponent, self.ring.zero)

    def _same_ring(self, other: "LaurentPolynomial") -> None:
        if not isinstance(other, LaurentPolynomial) or self.ring != other.ring:
            raise LaurentError("Laurent arithmetic requires one declared coefficient field")

    def __add__(self, other: "LaurentPolynomial") -> "LaurentPolynomial":
        self._same_ring(other)
        return LaurentPolynomial(self.ring, self.coefficients + other.coefficients)

    def __neg__(self) -> "LaurentPolynomial":
        return LaurentPolynomial(
            self.ring,
            tuple((exponent, self.ring.neg(value))
                  for exponent, value in self.coefficients),
        )

    def __sub__(self, other: "LaurentPolynomial") -> "LaurentPolynomial":
        self._same_ring(other)
        return self + (-other)

    def __mul__(self, other: "LaurentPolynomial") -> "LaurentPolynomial":
        self._same_ring(other)
        work = len(self.coefficients) * len(other.coefficients)
        if work > MAX_LAURENT_PRODUCT_PAIRS:
            raise LaurentError("Laurent multiplication exceeds its hard pair-work ceiling")
        terms = []
        for left_exponent, left_value in self.coefficients:
            for right_exponent, right_value in other.coefficients:
                exponent = left_exponent + right_exponent
                if abs(exponent) > MAX_LAURENT_ABS_EXPONENT:
                    raise LaurentError("Laurent product exponent exceeds its hard range")
                terms.append((exponent, self.ring.mul(left_value, right_value)))
        return LaurentPolynomial(self.ring, tuple(terms))

    def scale(self, value: Scalar) -> "LaurentPolynomial":
        try:
            scalar = self.ring.coerce(value)
        except ExactArithmeticError as exc:
            raise LaurentError(str(exc)) from exc
        return LaurentPolynomial(
            self.ring,
            tuple((exponent, self.ring.mul(scalar, coefficient))
                  for exponent, coefficient in self.coefficients),
        )

    def shift(self, exponent: int) -> "LaurentPolynomial":
        if not isinstance(exponent, int) or isinstance(exponent, bool):
            raise LaurentError("Laurent shift must be an integer")
        shifted = []
        for old_exponent, value in self.coefficients:
            new_exponent = old_exponent + exponent
            if abs(new_exponent) > MAX_LAURENT_ABS_EXPONENT:
                raise LaurentError("Laurent shift exceeds the hard exponent range")
            shifted.append((new_exponent, value))
        return LaurentPolynomial(self.ring, tuple(shifted))

    def __pow__(self, power: int) -> "LaurentPolynomial":
        if not isinstance(power, int) or isinstance(power, bool) or power < 0:
            raise LaurentError("Laurent polynomial powers must be nonnegative integers")
        result = LaurentPolynomial.constant(self.ring, self.ring.one)
        factor = self
        remaining = power
        while remaining:
            if remaining & 1:
                result = result * factor
            remaining //= 2
            if remaining:
                factor = factor * factor
        return result

    def specialize(self, parameter: Scalar) -> Scalar:
        """Evaluate at a declared field value; poles require a nonzero value."""

        try:
            point = self.ring.coerce(parameter)
        except ExactArithmeticError as exc:
            raise LaurentError(str(exc)) from exc
        if self.ring.is_zero(point) and any(exponent < 0 for exponent, _ in self.coefficients):
            raise LaurentError("cannot specialize an uncancelled Laurent pole at t=0")
        total = self.ring.zero
        for exponent, coefficient in self.coefficients:
            if exponent < 0:
                power = self.ring.inverse(self.ring.coerce(point ** (-exponent)))
            else:
                power = self.ring.coerce(point ** exponent)
            total = self.ring.add(total, self.ring.mul(coefficient, power))
        return total

    def limit_at_zero(self) -> Scalar:
        if self.valuation is not None and self.valuation < 0:
            raise LaurentError("uncancelled negative valuation has no finite t=0 limit")
        return self.coefficient(0)

    def to_data(self) -> dict[str, object]:
        return {
            "coefficient_field": self.ring.label,
            "terms": [
                {"exponent": exponent, "coefficient": _scalar_data(value)}
                for exponent, value in self.coefficients
            ],
            "valuation": self.valuation,
        }


def _scalar_data(value: Scalar) -> object:
    from fractions import Fraction

    fraction = Fraction(value)
    if fraction.denominator == 1:
        return fraction.numerator
    return {"numerator": fraction.numerator, "denominator": fraction.denominator}


def laurent_sum(
    values: Iterable[LaurentPolynomial], ring: BaseRing
) -> LaurentPolynomial:
    _require_field(ring)
    total = LaurentPolynomial.zero(ring)
    for value in _bounded_items(values, MAX_LAURENT_TERMS, "Laurent summands"):
        if not isinstance(value, LaurentPolynomial):
            raise LaurentError("Laurent summands must be Laurent polynomials")
        total = total + value
    return total


def laurent_product(
    values: Iterable[LaurentPolynomial], ring: BaseRing
) -> LaurentPolynomial:
    _require_field(ring)
    total = LaurentPolynomial.constant(ring, ring.one)
    for value in _bounded_items(values, MAX_LAURENT_TERMS, "Laurent factors"):
        if not isinstance(value, LaurentPolynomial):
            raise LaurentError("Laurent factors must be Laurent polynomials")
        total = total * value
    return total


def laurent_matrix_determinant(
    matrix: Sequence[Sequence[LaurentPolynomial]],
) -> LaurentPolynomial:
    """Exact Leibniz determinant for a deliberately small Laurent matrix."""

    raw_rows = _bounded_items(matrix, MAX_LAURENT_MATRIX_SIZE, "Laurent matrix rows")
    if not raw_rows:
        raise LaurentError("Laurent determinant requires a nonempty square matrix")
    size = len(raw_rows)
    if size > MAX_LAURENT_MATRIX_SIZE or factorial(size) > MAX_LAURENT_DETERMINANT_TERMS:
        raise LaurentError("Laurent determinant exceeds its hard permutation ceiling")
    rows = tuple(
        _bounded_items(row, size, "Laurent matrix row") for row in raw_rows
    )
    if any(len(row) != size for row in rows):
        raise LaurentError("Laurent determinant requires a nonempty square matrix")
    if any(not isinstance(value, LaurentPolynomial) for row in rows for value in row):
        raise LaurentError("Laurent matrix entries must be LaurentPolynomial values")
    ring = rows[0][0].ring
    if any(value.ring != ring for row in rows for value in row):
        raise LaurentError("Laurent matrix entries use different coefficient fields")
    determinant = LaurentPolynomial.zero(ring)
    for order in permutations(range(size)):
        inversions = sum(order[left] > order[right]
                         for left in range(size) for right in range(left + 1, size))
        term = laurent_product((rows[row][order[row]] for row in range(size)), ring)
        determinant = determinant - term if inversions % 2 else determinant + term
    return determinant


def laurent_matrix_is_generically_invertible(
    matrix: Sequence[Sequence[LaurentPolynomial]],
) -> bool:
    return not laurent_matrix_determinant(matrix).is_zero


def specialization_limit(
    polynomial: LaurentPolynomial,
    expected: Scalar,
    *,
    leading_order: int = 0,
) -> bool:
    """Check ``lim(t^-leading_order * polynomial) == expected`` exactly."""

    if not isinstance(polynomial, LaurentPolynomial):
        raise LaurentError("specialization limit requires a Laurent polynomial")
    if not isinstance(leading_order, int) or isinstance(leading_order, bool):
        raise LaurentError("specialization leading order must be an integer")
    scaled = polynomial.shift(-leading_order)
    try:
        expected_value = polynomial.ring.coerce(expected)
    except ExactArithmeticError as exc:
        raise LaurentError(str(exc)) from exc
    return scaled.limit_at_zero() == expected_value


__all__ = [
    "LaurentError", "LaurentPolynomial", "MAX_LAURENT_ABS_EXPONENT",
    "MAX_LAURENT_DETERMINANT_TERMS", "MAX_LAURENT_MATRIX_SIZE",
    "MAX_LAURENT_PRODUCT_PAIRS", "MAX_LAURENT_TERMS",
    "laurent_matrix_determinant", "laurent_matrix_is_generically_invertible",
    "laurent_product", "laurent_sum", "specialization_limit",
]
