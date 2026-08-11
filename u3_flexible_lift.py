"""Exact rational lifting after all non-flexible U3 terms are fixed.

Profiles 111, 112, 121, and 211 have no local rectangle relation.  Their
occurrence values can therefore be assigned independently cell by cell and
then placed on the unique varying factor.  This module implements that
construction directly and checks the resulting 729 coefficients.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from typing import Mapping, Sequence

from brent import check_brent, matrix_multiplication_target
from exact_linalg import Q
from tensor_scheme import Decomposition, MatrixFormat, RankOneTerm
from u3_branch import stable_digest
from u3_compiler import ColumnRecord, cell_index, compile_columns, raw_dictionary


FLEXIBLE_PROFILES = frozenset(("111", "112", "121", "211"))


class FlexibleLiftError(ValueError):
    """A fixed known point cannot be completed by the declared flexible terms."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise FlexibleLiftError(message)


def split_nonzero(total: int | Fraction, count: int) -> tuple[Fraction, ...]:
    """Deterministically write ``total`` as ``count`` nonzero rationals."""

    _require(type(count) is int and count >= 0,
             "flexible multiplicity must be a nonnegative integer")
    value = Fraction(total)
    if count == 0:
        _require(value == 0, "zero flexible occurrences cannot absorb a residual")
        return ()
    if count == 1:
        _require(value != 0, "one exact-support occurrence cannot receive zero")
        return (value,)
    tail = value - (count - 1)
    if tail != 0:
        return (Fraction(1),) * (count - 1) + (tail,)
    # 2 + (count-2)*1 - 1 = count-1, with every summand nonzero.
    return (Fraction(2),) + (Fraction(1),) * (count - 2) + (Fraction(-1),)


def _cell_from_tensor_coordinate(coordinate: Sequence[int]) -> int:
    _require(len(coordinate) == 3
             and all(type(value) is int and 0 <= value < 9 for value in coordinate),
             "expanded tensor coordinate is malformed")
    return (coordinate[0] * 9 + coordinate[1]) * 9 + coordinate[2]


def _term_support_key(term: RankOneTerm) -> tuple[int, int, int]:
    _require(type(term) is RankOneTerm and len(term.factors) == 3,
             "known term is not a ternary rank-one term")
    output = []
    for factor in term.factors:
        mask = 0
        for position, value in enumerate(factor):
            if value != 0:
                mask |= 1 << position
        output.append(mask)
    return tuple(output)  # type: ignore[return-value]


def _flexible_term(
    record: ColumnRecord,
    values: Mapping[int, Fraction],
) -> RankOneTerm:
    """Factor one independently assigned flexible occurrence table."""

    _require(record.profile in FLEXIBLE_PROFILES,
             "non-flexible column reached the flexible factor constructor")
    _require(set(values) == set(record.box_cells)
             and all(Fraction(value) != 0 for value in values.values()),
             "flexible occurrence assignment changes exact support")
    supports = record.factor_supports
    varying = tuple(axis for axis, support in enumerate(supports) if len(support) == 2)
    _require(len(varying) <= 1, "flexible profile has more than one varying factor")
    space = MatrixFormat(3, 3, 3).tensor_space(Q)
    factors = [[Fraction(0)] * 9 for _ in range(3)]
    if not varying:
        only_cell = record.box_cells[0]
        first = supports[0][0]
        factors[0][first[0] * 3 + first[1]] = Fraction(values[only_cell])
        for axis in (1, 2):
            row, column = supports[axis][0]
            factors[axis][row * 3 + column] = Fraction(1)
    else:
        active = varying[0]
        for axis in range(3):
            if axis == active:
                continue
            row, column = supports[axis][0]
            factors[axis][row * 3 + column] = Fraction(1)
        for active_entry in supports[active]:
            entries = [supports[axis][0] for axis in range(3)]
            entries[active] = active_entry
            cell = cell_index(entries[0], entries[1], entries[2])
            factors[active][active_entry[0] * 3 + active_entry[1]] = Fraction(
                values[cell]
            )
    term = RankOneTerm(space, tuple(tuple(factor) for factor in factors))
    _require(_term_support_key(term) == record.factor_support_masks,
             "flexible factor reconstruction changed its dictionary support")
    actual = {
        _cell_from_tensor_coordinate(coordinate): Fraction(value)
        for coordinate, value in term.iter_expanded_entries()
    }
    _require(actual == {cell: Fraction(value) for cell, value in values.items()},
             "flexible factor reconstruction changed occurrence values")
    return term


@dataclass(frozen=True, slots=True)
class FlexibleLiftResult:
    """A directly replayable exact rational realization."""

    indices: tuple[int, ...]
    known_indices: tuple[int, ...]
    flexible_indices: tuple[int, ...]
    decomposition: Decomposition
    occurrence_values: tuple[tuple[int, int, Fraction], ...]
    unit_coefficients: bool
    equations_verified: int = 729

    def __post_init__(self) -> None:
        _require(type(self.indices) is tuple
                 and self.indices == tuple(sorted(set(self.indices)))
                 and all(type(index) is int and 0 <= index < 91_125
                         for index in self.indices),
                 "lift indices are not canonical distinct columns")
        _require(type(self.known_indices) is tuple
                 and type(self.flexible_indices) is tuple
                 and self.known_indices == tuple(sorted(set(self.known_indices)))
                 and self.flexible_indices == tuple(sorted(set(self.flexible_indices)))
                 and set(self.known_indices) | set(self.flexible_indices) == set(self.indices)
                 and not (set(self.known_indices) & set(self.flexible_indices)),
                 "known/flexible partition does not cover the support word")
        _require(type(self.decomposition) is Decomposition
                 and self.decomposition.slot_count == len(self.indices),
                 "lift result has the wrong decomposition size")
        _require(type(self.occurrence_values) is tuple
                 and self.occurrence_values == tuple(sorted(self.occurrence_values))
                 and all(type(row) is tuple and len(row) == 3
                         and type(row[0]) is int and type(row[1]) is int
                         and type(row[2]) is Fraction and row[2] != 0
                         for row in self.occurrence_values),
                 "stored flexible occurrences are malformed")
        _require(type(self.unit_coefficients) is bool,
                 "unit-coefficient summary must be Boolean")
        _require(type(self.equations_verified) is int
                 and self.equations_verified == 729,
                 "flexible lift did not verify all Brent coordinates")

    @property
    def lift_sha256(self) -> str:
        return stable_digest(self.to_data(include_digest=False))

    def to_data(self, *, include_digest: bool = True) -> dict[str, object]:
        data: dict[str, object] = {
            "kind": "u3_flexible_lift",
            "indices": list(self.indices),
            "known_indices": list(self.known_indices),
            "flexible_indices": list(self.flexible_indices),
            "occurrence_values": [
                {
                    "column": column,
                    "cell": cell,
                    "numerator": value.numerator,
                    "denominator": value.denominator,
                }
                for column, cell, value in self.occurrence_values
            ],
            "unit_coefficients": self.unit_coefficients,
            "equations_verified": self.equations_verified,
            "factor_coefficients": [
                [
                    [[Fraction(value).numerator, Fraction(value).denominator]
                     for value in factor]
                    for factor in term.factors
                ]
                for term in self.decomposition.terms
            ],
            "claim_scope": "this fixed known coefficient point and support word",
        }
        if include_digest:
            data["lift_sha256"] = self.lift_sha256
        return data


def flexible_lift(
    indices: Sequence[int],
    *,
    known_terms: Mapping[int, RankOneTerm] | None = None,
) -> FlexibleLiftResult:
    """Lift a fixed known-core word by exact cellwise flexible absorption.

    ``known_terms`` supplies a coefficient point for every term not delegated
    to the flexible adapter.  Failure is about this fixed point only; it is not
    an UNSAT claim for the whole support chart.
    """

    selected = tuple(indices)
    _require(selected == tuple(sorted(set(selected)))
             and all(type(index) is int and 0 <= index < 91_125 for index in selected),
             "flexible-lift indices must be sorted distinct dictionary columns")
    supplied = {} if known_terms is None else dict(known_terms)
    _require(set(supplied) <= set(selected),
             "known term is outside the selected support word")
    records = compile_columns()
    known: dict[int, RankOneTerm] = {}
    for index, term in supplied.items():
        _require(type(index) is int and type(term) is RankOneTerm,
                 "known-term map is malformed")
        rational = term if term.space.ring == Q else term.base_change(Q)
        _require(_term_support_key(rational) == records[index].factor_support_masks,
                 f"known term {index} changes its dictionary support")
        known[index] = rational

    flexible = tuple(index for index in selected if index not in known)
    _require(all(records[index].profile in FLEXIBLE_PROFILES for index in flexible),
             "a non-flexible term has no supplied coefficient point")

    core_sum = [Fraction(0)] * 729
    for term in known.values():
        for coordinate, value in term.iter_expanded_entries():
            core_sum[_cell_from_tensor_coordinate(coordinate)] += Fraction(value)

    incidences: dict[int, list[int]] = defaultdict(list)
    for index in flexible:
        for cell in records[index].box_cells:
            incidences[cell].append(index)
    _, _, target, _ = raw_dictionary()
    assigned: dict[tuple[int, int], Fraction] = {}
    for cell in range(729):
        residual = Fraction((target >> cell) & 1) - core_sum[cell]
        occurrences = tuple(sorted(incidences.get(cell, ())))
        values = split_nonzero(residual, len(occurrences))
        for index, value in zip(occurrences, values):
            assigned[(index, cell)] = value

    terms_by_index: dict[int, RankOneTerm] = dict(known)
    for index in flexible:
        values = {
            cell: assigned[(index, cell)] for cell in records[index].box_cells
        }
        terms_by_index[index] = _flexible_term(records[index], values)

    decomposition = Decomposition(
        MatrixFormat(3, 3, 3).tensor_space(Q),
        tuple(terms_by_index[index] for index in selected),
    )
    check = check_brent(
        decomposition, matrix_multiplication_target(MatrixFormat(3, 3, 3), Q)
    )
    _require(decomposition.is_nonzero_presentation
             and check.valid and not check.failing_coordinates,
             "flexible reconstruction failed exact rational Brent verification")
    unit = all(
        value in (Fraction(-1), Fraction(0), Fraction(1))
        for term in decomposition.terms for factor in term.factors for value in factor
    )
    result = FlexibleLiftResult(
        selected,
        tuple(sorted(known)),
        flexible,
        decomposition,
        tuple((index, cell, value)
              for (index, cell), value in sorted(assigned.items())),
        unit,
    )
    return verify_flexible_lift(
        result, requested_indices=selected, known_terms=known
    )


def verify_flexible_lift(
    result: FlexibleLiftResult,
    *,
    requested_indices: Sequence[int] | None = None,
    known_terms: Mapping[int, RankOneTerm] | None = None,
) -> FlexibleLiftResult:
    """Rebuild the partition, fixed point, exact supports, and all equations."""

    _require(type(result) is FlexibleLiftResult,
             "flexible-lift verifier requires the typed result")
    request = result.indices if requested_indices is None else tuple(requested_indices)
    _require(request == tuple(sorted(set(request)))
             and all(type(index) is int and 0 <= index < 91_125 for index in request)
             and request == result.indices,
             "flexible lift is bound to another support request")
    _require(result.known_indices == tuple(sorted(set(result.known_indices)))
             and result.flexible_indices == tuple(sorted(set(result.flexible_indices)))
             and set(result.known_indices).isdisjoint(result.flexible_indices)
             and set(result.known_indices) | set(result.flexible_indices)
             == set(result.indices),
             "verified known/flexible partition is not exact")
    records = compile_columns()
    _require(result.decomposition.space.ring == Q
             and result.decomposition.slot_count == len(result.indices),
             "flexible lift is not a rational decomposition of the declared size")
    for index, term in zip(result.indices, result.decomposition.terms):
        _require(_term_support_key(term) == records[index].factor_support_masks,
                 f"verified term {index} changes its dictionary support")
    _require(all(records[index].profile in FLEXIBLE_PROFILES
                 for index in result.flexible_indices),
             "verified flexible partition contains a curvature term")
    by_index = dict(zip(result.indices, result.decomposition.terms))
    if known_terms is not None:
        supplied = dict(known_terms)
        _require(set(supplied) == set(result.known_indices)
                 and all(type(index) is int and type(term) is RankOneTerm
                         for index, term in supplied.items()),
                 "verified known point has another index domain")
        for index, term in supplied.items():
            rational = term if term.space.ring == Q else term.base_change(Q)
            _require(rational.factors == by_index[index].factors,
                     f"verified known coefficient point changed at term {index}")
    rebuilt_occurrences = []
    for index in result.flexible_indices:
        expanded = {
            _cell_from_tensor_coordinate(coordinate): Fraction(value)
            for coordinate, value in by_index[index].iter_expanded_entries()
        }
        _require(set(expanded) == set(records[index].box_cells),
                 "verified flexible term changed its occurrence set")
        rebuilt_occurrences.extend(
            (index, cell, expanded[cell]) for cell in records[index].box_cells
        )
    _require(tuple(sorted(rebuilt_occurrences)) == result.occurrence_values,
             "stored flexible occurrences differ from returned factors")
    _require(all(column in set(result.flexible_indices)
                 and cell in records[column].box_cells and value != 0
                 for column, cell, value in result.occurrence_values),
             "stored occurrence lies outside the declared flexible partition")
    check = check_brent(
        result.decomposition,
        matrix_multiplication_target(MatrixFormat(3, 3, 3), Q),
    )
    _require(result.decomposition.is_nonzero_presentation
             and check.valid and not check.failing_coordinates,
             "returned flexible lift fails independent 729-equation replay")
    actual_unit = all(
        value in (Fraction(-1), Fraction(0), Fraction(1))
        for term in result.decomposition.terms
        for factor in term.factors for value in factor
    )
    _require(actual_unit == result.unit_coefficients
             and result.equations_verified == 729,
             "returned flexible-lift summary differs from its factors")
    return result


def all_flexible_lift(indices: Sequence[int]) -> FlexibleLiftResult:
    """Convenience wrapper for the all-flexible theorem."""

    return flexible_lift(indices, known_terms={})


__all__ = [
    "FLEXIBLE_PROFILES", "FlexibleLiftError", "FlexibleLiftResult",
    "all_flexible_lift", "flexible_lift", "split_nonzero",
    "verify_flexible_lift",
]
