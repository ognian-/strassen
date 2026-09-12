"""Small exact records for Plan 28's parameterized port families.

The representation is deliberately elementary: bounded sparse multivariate
polynomials over ``Q`` and quotients of two such polynomials.  It is sufficient
for the Segre charts and unipotent rectangular-block slices used by Plan 28,
and its serialized form contains no parser-dependent symbolic expressions.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from math import prod
from typing import Iterable, Mapping, Sequence

from exact_linalg import Q
from tensor_scheme import RankOneTerm, MatrixFormat
from u3_branch import stable_digest


MAX_PARAMETERS = 16
MAX_POLYNOMIAL_TERMS = 4096
MAX_TOTAL_DEGREE = 16


class Plan28PortRecordError(ValueError):
    """A polynomial, family, port, or decoder record is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan28PortRecordError(message)


def _fraction_data(value: Fraction) -> list[int]:
    value = Fraction(value)
    return [value.numerator, value.denominator]


@dataclass(frozen=True, slots=True)
class SparsePolynomial:
    """Canonical bounded polynomial in a fixed ordered variable list."""

    variable_count: int
    terms: tuple[tuple[tuple[int, ...], Fraction], ...]

    def __post_init__(self) -> None:
        _require(type(self.variable_count) is int
                 and 0 <= self.variable_count <= MAX_PARAMETERS,
                 "polynomial variable count is out of bounds")
        accumulated: dict[tuple[int, ...], Fraction] = {}
        for exponent, coefficient in tuple(self.terms):
            exponent = tuple(exponent)
            _require(len(exponent) == self.variable_count
                     and all(type(value) is int and value >= 0
                             for value in exponent)
                     and sum(exponent) <= MAX_TOTAL_DEGREE,
                     "polynomial exponent is malformed or too large")
            accumulated[exponent] = (
                accumulated.get(exponent, Fraction(0)) + Fraction(coefficient)
            )
        normalized = tuple(sorted(
            (exponent, coefficient)
            for exponent, coefficient in accumulated.items() if coefficient
        ))
        _require(len(normalized) <= MAX_POLYNOMIAL_TERMS,
                 "polynomial support exceeds its hard bound")
        object.__setattr__(self, "terms", normalized)

    @classmethod
    def zero(cls, variable_count: int) -> "SparsePolynomial":
        return cls(variable_count, ())

    @classmethod
    def constant(
        cls, variable_count: int, value: int | Fraction,
    ) -> "SparsePolynomial":
        coefficient = Fraction(value)
        return cls(variable_count, () if not coefficient else (
            ((0,) * variable_count, coefficient),
        ))

    @classmethod
    def variable(cls, variable_count: int, ordinal: int) -> "SparsePolynomial":
        _require(type(ordinal) is int and 0 <= ordinal < variable_count,
                 "polynomial variable ordinal is out of range")
        exponent = [0] * variable_count
        exponent[ordinal] = 1
        return cls(variable_count, ((tuple(exponent), Fraction(1)),))

    @property
    def is_zero(self) -> bool:
        return not self.terms

    @property
    def is_constant(self) -> bool:
        return all(not any(exponent) for exponent, _ in self.terms)

    @property
    def dependencies(self) -> tuple[int, ...]:
        return tuple(ordinal for ordinal in range(self.variable_count)
                     if any(exponent[ordinal] for exponent, _ in self.terms))

    def __add__(self, other: "SparsePolynomial") -> "SparsePolynomial":
        _require(type(other) is SparsePolynomial
                 and self.variable_count == other.variable_count,
                 "polynomial addition changed the variable ring")
        return SparsePolynomial(self.variable_count, self.terms + other.terms)

    def __neg__(self) -> "SparsePolynomial":
        return SparsePolynomial(self.variable_count, tuple(
            (exponent, -coefficient) for exponent, coefficient in self.terms
        ))

    def __sub__(self, other: "SparsePolynomial") -> "SparsePolynomial":
        return self + (-other)

    def __mul__(self, other: "SparsePolynomial") -> "SparsePolynomial":
        _require(type(other) is SparsePolynomial
                 and self.variable_count == other.variable_count,
                 "polynomial multiplication changed the variable ring")
        _require(len(self.terms) * len(other.terms)
                 <= MAX_POLYNOMIAL_TERMS * 4,
                 "polynomial product exceeds its work bound")
        return SparsePolynomial(self.variable_count, tuple(
            (tuple(left + right for left, right in zip(e1, e2)), c1 * c2)
            for e1, c1 in self.terms for e2, c2 in other.terms
        ))

    def scale(self, value: int | Fraction) -> "SparsePolynomial":
        coefficient = Fraction(value)
        return SparsePolynomial(self.variable_count, tuple(
            (exponent, coefficient * old) for exponent, old in self.terms
        ))

    def evaluate(self, values: Sequence[int | Fraction]) -> Fraction:
        point = tuple(Fraction(value) for value in values)
        _require(len(point) == self.variable_count,
                 "polynomial point has the wrong dimension")
        return sum((coefficient * prod(
            (point[index] ** power for index, power in enumerate(exponent)),
            start=Fraction(1),
        ) for exponent, coefficient in self.terms), start=Fraction(0))

    def to_data(self) -> dict[str, object]:
        return {
            "variable_count": self.variable_count,
            "terms": [[list(exponent), _fraction_data(coefficient)]
                      for exponent, coefficient in self.terms],
        }


@dataclass(frozen=True, slots=True)
class RationalFunction:
    """An explicit element of a declared localization of ``Q[x]``."""

    numerator: SparsePolynomial
    denominator: SparsePolynomial

    def __post_init__(self) -> None:
        _require(type(self.numerator) is SparsePolynomial
                 and type(self.denominator) is SparsePolynomial
                 and self.numerator.variable_count
                 == self.denominator.variable_count
                 and not self.denominator.is_zero,
                 "rational function has incompatible or zero denominator")

    @classmethod
    def polynomial(cls, value: SparsePolynomial) -> "RationalFunction":
        return cls(value, SparsePolynomial.constant(value.variable_count, 1))

    @classmethod
    def constant(
        cls, variable_count: int, value: int | Fraction,
    ) -> "RationalFunction":
        return cls.polynomial(SparsePolynomial.constant(variable_count, value))

    @property
    def variable_count(self) -> int:
        return self.numerator.variable_count

    @property
    def is_zero(self) -> bool:
        return self.numerator.is_zero

    @property
    def dependencies(self) -> tuple[int, ...]:
        return tuple(sorted(set(
            self.numerator.dependencies + self.denominator.dependencies
        )))

    def __add__(self, other: "RationalFunction") -> "RationalFunction":
        _require(type(other) is RationalFunction
                 and self.variable_count == other.variable_count,
                 "rational addition changed the variable ring")
        return RationalFunction(
            self.numerator * other.denominator
            + other.numerator * self.denominator,
            self.denominator * other.denominator,
        )

    def __neg__(self) -> "RationalFunction":
        return RationalFunction(-self.numerator, self.denominator)

    def __sub__(self, other: "RationalFunction") -> "RationalFunction":
        return self + (-other)

    def __mul__(self, other: "RationalFunction") -> "RationalFunction":
        _require(type(other) is RationalFunction
                 and self.variable_count == other.variable_count,
                 "rational multiplication changed the variable ring")
        return RationalFunction(
            self.numerator * other.numerator,
            self.denominator * other.denominator,
        )

    def scale(self, value: int | Fraction) -> "RationalFunction":
        return RationalFunction(self.numerator.scale(value), self.denominator)

    def evaluate(self, values: Sequence[int | Fraction]) -> Fraction:
        denominator = self.denominator.evaluate(values)
        _require(bool(denominator), "rational specialization meets a pole")
        return self.numerator.evaluate(values) / denominator

    def equivalent(self, other: "RationalFunction") -> bool:
        return (
            type(other) is RationalFunction
            and self.variable_count == other.variable_count
            and self.numerator * other.denominator
            == other.numerator * self.denominator
        )

    def to_data(self) -> dict[str, object]:
        return {
            "numerator": self.numerator.to_data(),
            "denominator": self.denominator.to_data(),
        }


def rf_variable(variable_count: int, ordinal: int) -> RationalFunction:
    return RationalFunction.polynomial(
        SparsePolynomial.variable(variable_count, ordinal)
    )


@dataclass(frozen=True, slots=True, order=True)
class PortAddress:
    """One tagged physical occurrence; tags are never aggregated away."""

    slot_id: str
    cell: int

    def __post_init__(self) -> None:
        _require(type(self.slot_id) is str and self.slot_id
                 and type(self.cell) is int and 0 <= self.cell < 729,
                 "port address is malformed")

    def to_data(self) -> dict[str, object]:
        return {"slot_id": self.slot_id, "cell": self.cell}


@dataclass(frozen=True, slots=True)
class SymbolicRankOneTerm:
    """One stable presentation slot with exact rational-function factors."""

    slot_id: str
    factors: tuple[tuple[RationalFunction, ...], ...]
    dictionary_column: int | None = None

    def __post_init__(self) -> None:
        _require(type(self.slot_id) is str and self.slot_id
                 and type(self.factors) is tuple and len(self.factors) == 3
                 and all(type(factor) is tuple and len(factor) == 9
                         for factor in self.factors)
                 and all(type(value) is RationalFunction
                         for factor in self.factors for value in factor),
                 "symbolic rank-one term is malformed")
        counts = {value.variable_count for factor in self.factors for value in factor}
        _require(len(counts) == 1
                 and (self.dictionary_column is None
                      or type(self.dictionary_column) is int
                      and 0 <= self.dictionary_column < 91_125),
                 "symbolic term changed rings or has an invalid column")

    @property
    def variable_count(self) -> int:
        return self.factors[0][0].variable_count

    @property
    def generic_support_masks(self) -> tuple[int, int, int]:
        return tuple(sum(1 << index for index, value in enumerate(factor)
                         if not value.is_zero) for factor in self.factors)  # type: ignore[return-value]

    @property
    def generic_support_profile(self) -> str:
        return "".join(str(mask.bit_count()) for mask in self.generic_support_masks)

    def occurrence_map(self) -> Mapping[PortAddress, RationalFunction]:
        result: dict[PortAddress, RationalFunction] = {}
        for first, second, third in product(range(9), repeat=3):
            value = (self.factors[0][first] * self.factors[1][second]
                     * self.factors[2][third])
            if not value.is_zero:
                result[PortAddress(
                    self.slot_id, (first * 9 + second) * 9 + third,
                )] = value
        return result

    def specialize(self, values: Sequence[int | Fraction]) -> RankOneTerm:
        point = tuple(Fraction(value) for value in values)
        _require(len(point) == self.variable_count,
                 "term specialization has the wrong dimension")
        return RankOneTerm(
            MatrixFormat(3, 3, 3).tensor_space(Q),
            tuple(tuple(value.evaluate(point) for value in factor)
                  for factor in self.factors),
        )

    def to_data(self) -> dict[str, object]:
        return {
            "slot_id": self.slot_id,
            "dictionary_column": self.dictionary_column,
            "generic_support_profile": self.generic_support_profile,
            "factors": [[value.to_data() for value in factor]
                        for factor in self.factors],
        }


@dataclass(frozen=True, slots=True)
class GaugeSlice:
    parameter_names: tuple[str, ...]
    normalized_factor_entries: tuple[tuple[str, int, int, Fraction], ...]
    nonzero_conditions: tuple[SparsePolynomial, ...]
    claim: str
    localization_divisors: tuple[SparsePolynomial, ...] = ()

    def __post_init__(self) -> None:
        _require(self.parameter_names == tuple(dict.fromkeys(self.parameter_names))
                 and all(type(name) is str and name for name in self.parameter_names)
                 and all(poly.variable_count == len(self.parameter_names)
                         and not poly.is_zero for poly in self.nonzero_conditions)
                 and all(poly.variable_count == len(self.parameter_names)
                         and not poly.is_zero and not poly.is_constant
                         for poly in self.localization_divisors)
                 and set(self.localization_divisors)
                 <= set(self.nonzero_conditions)
                 and type(self.claim) is str and self.claim,
                 "gauge slice is malformed")

    @property
    def requires_localization(self) -> bool:
        return bool(self.localization_divisors)

    def contains(self, values: Sequence[int | Fraction]) -> bool:
        point = tuple(Fraction(value) for value in values)
        return (len(point) == len(self.parameter_names)
                and all(poly.evaluate(point) for poly in self.nonzero_conditions))

    def to_data(self) -> dict[str, object]:
        return {
            "parameter_names": list(self.parameter_names),
            "normalized_factor_entries": [
                [slot, factor, entry, _fraction_data(value)]
                for slot, factor, entry, value in self.normalized_factor_entries
            ],
            "nonzero_conditions": [row.to_data()
                                   for row in self.nonzero_conditions],
            "localization_divisors": [row.to_data()
                                       for row in self.localization_divisors],
            "claim": self.claim,
        }


@dataclass(frozen=True, slots=True)
class PortFamily:
    """A bounded exact family and its jointly realized presentation slots."""

    family_id: str
    family_kind: str
    parameter_names: tuple[str, ...]
    terms: tuple[SymbolicRankOneTerm, ...]
    oriented_slots: tuple[tuple[str, int], ...]
    gauge_slice: GaugeSlice
    matrix_format_word: str | None
    support_profile: str | None
    expected_entries: tuple[tuple[int, RationalFunction], ...]
    observational_byproducts: tuple[str, ...] = ()
    physical_cooutput_slots: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        slot_ids = tuple(term.slot_id for term in self.terms)
        _require(type(self.family_id) is str and self.family_id
                 and type(self.family_kind) is str and self.family_kind
                 and self.parameter_names == self.gauge_slice.parameter_names
                 and slot_ids == tuple(dict.fromkeys(slot_ids)) and slot_ids
                 and all(term.variable_count == len(self.parameter_names)
                         for term in self.terms)
                 and tuple(slot for slot, _ in self.oriented_slots) == slot_ids
                 and all(sign in (-1, 1) for _, sign in self.oriented_slots)
                 and all(value.variable_count == len(self.parameter_names)
                         for _, value in self.expected_entries)
                 and tuple(cell for cell, _ in self.expected_entries)
                 == tuple(sorted({cell for cell, _ in self.expected_entries}))
                 and set(self.physical_cooutput_slots) <= set(slot_ids)
                 and not (set(self.observational_byproducts)
                          & set(self.physical_cooutput_slots)),
                 "port family has malformed slots, ring, or byproducts")
        _require(not (self.matrix_format_word is not None
                      and self.support_profile is not None
                      and self.matrix_format_word == self.support_profile),
                 "rectangular format and term support profile were conflated")

    @property
    def term_by_slot(self) -> Mapping[str, SymbolicRankOneTerm]:
        return {term.slot_id: term for term in self.terms}

    def tagged_occurrences(self) -> Mapping[PortAddress, RationalFunction]:
        result: dict[PortAddress, RationalFunction] = {}
        for term in self.terms:
            for address, value in term.occurrence_map().items():
                _require(address not in result, "tagged occurrence repeated")
                result[address] = value
        return result

    def aggregate_entries(self) -> Mapping[int, RationalFunction]:
        count = len(self.parameter_names)
        result: dict[int, RationalFunction] = {}
        signs = dict(self.oriented_slots)
        for address, value in self.tagged_occurrences().items():
            signed = value.scale(signs[address.slot_id])
            result[address.cell] = result.get(
                address.cell, RationalFunction.constant(count, 0)
            ) + signed
        return {cell: value for cell, value in result.items() if not value.is_zero}

    def expected_map(self) -> Mapping[int, RationalFunction]:
        return dict(self.expected_entries)

    def verify_symbolic_sum(self) -> bool:
        actual = self.aggregate_entries()
        expected = self.expected_map()
        return set(actual) == set(expected) and all(
            actual[cell].equivalent(expected[cell]) for cell in actual
        )

    def specialize_terms(
        self, values: Sequence[int | Fraction], *, require_exact_stratum: bool = False,
    ) -> tuple[RankOneTerm, ...]:
        if require_exact_stratum:
            _require(self.gauge_slice.contains(values),
                     "point lies outside the declared exact-support stratum")
        return tuple(term.specialize(values) for term in self.terms)

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan28_port_family_v1",
            "family_id": self.family_id,
            "family_kind": self.family_kind,
            "parameter_names": list(self.parameter_names),
            "terms": [term.to_data() for term in self.terms],
            "oriented_slots": [[slot, sign]
                               for slot, sign in self.oriented_slots],
            "gauge_slice": self.gauge_slice.to_data(),
            "matrix_format_word": self.matrix_format_word,
            "support_profile": self.support_profile,
            "expected_entries": [
                [cell, value.to_data()] for cell, value in self.expected_entries
            ],
            "observational_byproducts": list(self.observational_byproducts),
            "physical_cooutput_slots": list(self.physical_cooutput_slots),
        }

    @property
    def family_sha256(self) -> str:
        return stable_digest(self._payload())

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "family_sha256": self.family_sha256}


@dataclass(frozen=True, slots=True)
class PivotBlock:
    parameter_indices: tuple[int, ...]
    visible_rows: tuple[tuple[tuple[PortAddress, Fraction], ...], ...]
    matrix: tuple[tuple[Fraction, ...], ...]
    corrections: tuple[RationalFunction, ...]
    already_decoded: tuple[int, ...]
    strength: str
    scalar_refinable: bool = False

    def __post_init__(self) -> None:
        size = len(self.parameter_indices)
        _require(size in range(1, 5)
                 and self.parameter_indices == tuple(dict.fromkeys(
                     self.parameter_indices
                 ))
                 and len(self.visible_rows) == len(self.matrix)
                 == len(self.corrections) == size
                 and all(len(row) == size for row in self.matrix)
                 and all(row for row in self.visible_rows)
                 and self.already_decoded == tuple(sorted(set(
                     self.already_decoded
                 )))
                 and self.strength in {
                     "unimodular", "constant-unit", "localized",
                     "fixed-point", "diagnostic",
                 }, "pivot block is malformed")

    @property
    def interface_width(self) -> int:
        return len(self.parameter_indices)

    def to_data(self) -> dict[str, object]:
        return {
            "parameter_indices": list(self.parameter_indices),
            "visible_rows": [[
                [address.to_data(), _fraction_data(coefficient)]
                for address, coefficient in row
            ] for row in self.visible_rows],
            "matrix": [[_fraction_data(value) for value in row]
                       for row in self.matrix],
            "corrections": [row.to_data() for row in self.corrections],
            "already_decoded": list(self.already_decoded),
            "strength": self.strength,
            "scalar_refinable": self.scalar_refinable,
        }


@dataclass(frozen=True, slots=True)
class CausalDecoder:
    family_id: str
    blocks: tuple[PivotBlock, ...]
    minimum_width: int

    def __post_init__(self) -> None:
        covered = tuple(index for block in self.blocks
                        for index in block.parameter_indices)
        _require(type(self.family_id) is str and self.family_id
                 and covered == tuple(sorted(set(covered)))
                 and type(self.minimum_width) is int
                 and 0 <= self.minimum_width <= 4,
                 "causal decoder is malformed")

    @property
    def interface_width(self) -> int:
        return max((block.interface_width for block in self.blocks), default=0)

    @property
    def decoder_strength(self) -> str:
        if not self.blocks:
            return "fixed-point"
        priority = {
            "unimodular": 0,
            "constant-unit": 1,
            "localized": 2,
            "fixed-point": 3,
            "diagnostic": 4,
        }
        return max((block.strength for block in self.blocks),
                   key=priority.__getitem__)

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan28_causal_decoder_v1",
            "family_id": self.family_id,
            "blocks": [block.to_data() for block in self.blocks],
            "minimum_width": self.minimum_width,
            "interface_width": self.interface_width,
            "decoder_strength": self.decoder_strength,
        }

    @property
    def decoder_sha256(self) -> str:
        return stable_digest(self._payload())

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "decoder_sha256": self.decoder_sha256}


__all__ = [
    "CausalDecoder", "GaugeSlice", "PivotBlock", "Plan28PortRecordError",
    "PortAddress", "PortFamily", "RationalFunction", "SparsePolynomial",
    "SymbolicRankOneTerm", "rf_variable",
]
