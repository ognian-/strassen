"""Exact causal pivot discovery and replay for Plan 28 port families."""

from __future__ import annotations

from fractions import Fraction
from functools import lru_cache
from itertools import permutations
from typing import Mapping, Sequence

from plan28_port_records import (
    CausalDecoder, PivotBlock, PortAddress, PortFamily, RationalFunction,
    SparsePolynomial, rf_variable,
)


class Plan28DecoderError(ValueError):
    """A proposed decoder identity or exact replay is invalid."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan28DecoderError(message)


def _determinant(matrix: Sequence[Sequence[Fraction]]) -> Fraction:
    size = len(matrix)
    _require(size and all(len(row) == size for row in matrix),
             "pivot determinant requires a nonempty square matrix")
    total = Fraction(0)
    for order in permutations(range(size)):
        inversions = sum(order[left] > order[right]
                         for left in range(size)
                         for right in range(left + 1, size))
        product = Fraction(-1 if inversions & 1 else 1)
        for row in range(size):
            product *= Fraction(matrix[row][order[row]])
        total += product
    return total


def _solve(
    matrix: Sequence[Sequence[Fraction]], rhs: Sequence[Fraction],
) -> tuple[Fraction, ...]:
    size = len(matrix)
    _require(size == len(rhs) and _determinant(matrix),
             "pivot solve requires an invertible square matrix")
    rows = [list(map(Fraction, row)) + [Fraction(value)]
            for row, value in zip(matrix, rhs)]
    for column in range(size):
        pivot = next((row for row in range(column, size)
                      if rows[row][column]), None)
        _require(pivot is not None, "pivot matrix became singular")
        rows[column], rows[pivot] = rows[pivot], rows[column]
        scale = rows[column][column]
        rows[column] = [value / scale for value in rows[column]]
        for row in range(size):
            if row == column or not rows[row][column]:
                continue
            scale = rows[row][column]
            rows[row] = [left - scale * right
                         for left, right in zip(rows[row], rows[column])]
    return tuple(rows[index][-1] for index in range(size))


def _visible_function(
    family: PortFamily,
    row: Sequence[tuple[PortAddress, Fraction]],
) -> RationalFunction:
    tagged = family.tagged_occurrences()
    value = RationalFunction.constant(len(family.parameter_names), 0)
    for address, coefficient in row:
        _require(address in tagged,
                 "decoder references an absent tagged occurrence")
        value = value + tagged[address].scale(coefficient)
    return value


def verify_decoder(family: PortFamily, decoder: CausalDecoder) -> bool:
    """Prove every displayed triangular identity coefficientwise."""

    _require(type(family) is PortFamily and type(decoder) is CausalDecoder
             and family.family_id == decoder.family_id
             and family.verify_symbolic_sum(),
             "decoder does not name its exact family")
    parameter_count = len(family.parameter_names)
    covered = tuple(index for block in decoder.blocks
                    for index in block.parameter_indices)
    _require(covered == tuple(range(parameter_count)),
             "decoder does not cover every parameter exactly once")
    if family.gauge_slice.requires_localization:
        _require(decoder.decoder_strength == "localized",
                 "localized family was mislabeled as a global decoder")
    decoded: set[int] = set()
    for block in decoder.blocks:
        _require(set(block.already_decoded) <= decoded,
                 "decoder block claims unavailable side parameters")
        determinant = _determinant(block.matrix)
        _require(bool(determinant), "decoder pivot block is singular")
        if block.strength == "unimodular":
            _require(abs(determinant) == 1,
                     "unimodular decoder has a nonunit determinant")
        for row_ordinal, visible_row in enumerate(block.visible_rows):
            actual = _visible_function(family, visible_row)
            expected = block.corrections[row_ordinal]
            for coefficient, parameter in zip(
                block.matrix[row_ordinal], block.parameter_indices,
            ):
                expected = expected + rf_variable(
                    parameter_count, parameter,
                ).scale(coefficient)
            _require(actual.equivalent(expected),
                     "causal pivot identity does not hold symbolically")
            _require(set(block.corrections[row_ordinal].dependencies)
                     <= set(block.already_decoded),
                     "pivot correction uses an unresolved parameter")
        decoded.update(block.parameter_indices)
    return True


def tagged_observation(
    family: PortFamily, values: Sequence[int | Fraction],
) -> Mapping[PortAddress, Fraction]:
    point = tuple(Fraction(value) for value in values)
    _require(len(point) == len(family.parameter_names),
             "observation point has the wrong dimension")
    return {address: function.evaluate(point)
            for address, function in family.tagged_occurrences().items()}


def decode_observation(
    family: PortFamily, decoder: CausalDecoder,
    observation: Mapping[PortAddress, int | Fraction],
) -> tuple[Fraction, ...]:
    """Run the proved descending decoder on literal tagged values.

    A regular-looking pivot observation does not extend a localized factor
    reconstruction through its exceptional divisor.  Exact boundary-stratum
    controls therefore use their own non-localized family rather than this
    routine silently treating a pole as a valid torus point.
    """

    verify_decoder(family, decoder)
    values: list[Fraction | None] = [None] * len(family.parameter_names)
    for block in decoder.blocks:
        visible = []
        for row in block.visible_rows:
            total = Fraction(0)
            for address, coefficient in row:
                _require(address in observation,
                         "observation omits a decoder port")
                total += Fraction(coefficient) * Fraction(observation[address])
            visible.append(total)
        evaluation_point = tuple(
            Fraction(0) if value is None else value for value in values
        )
        rhs = tuple(value - correction.evaluate(evaluation_point)
                    for value, correction in zip(visible, block.corrections))
        solved = _solve(block.matrix, rhs)
        for parameter, value in zip(block.parameter_indices, solved):
            _require(values[parameter] is None,
                     "decoder assigned a parameter twice")
            values[parameter] = value
    _require(all(value is not None for value in values),
             "decoder left an unresolved parameter")
    point = tuple(value for value in values if value is not None)
    _require(all(divisor.evaluate(point) != 0
                 for divisor in family.gauge_slice.localization_divisors),
             "decoded point lies on a declared localization exceptional divisor")
    return point


@lru_cache(maxsize=64)
def scalar_decoder(family: PortFamily) -> CausalDecoder:
    """Find literal +/-parameter tagged ports and compile scalar pivots."""

    parameter_count = len(family.parameter_names)
    tagged = family.tagged_occurrences()
    blocks = []
    strength = ("localized" if family.gauge_slice.requires_localization
                else "unimodular")
    for parameter in range(parameter_count):
        variable = rf_variable(parameter_count, parameter)
        candidates = []
        for address, value in tagged.items():
            if value.equivalent(variable):
                candidates.append((address, Fraction(1)))
            elif value.equivalent(variable.scale(-1)):
                candidates.append((address, Fraction(-1)))
        _require(candidates,
                 f"no literal scalar pivot for parameter {parameter}")
        address, coefficient = sorted(candidates, key=lambda row: row[0])[0]
        blocks.append(PivotBlock(
            (parameter,), (((address, Fraction(1)),),),
            ((coefficient,),),
            (RationalFunction.constant(parameter_count, 0),), (),
            strength, False,
        ))
    decoder = CausalDecoder(family.family_id, tuple(blocks),
                            1 if parameter_count else 0)
    verify_decoder(family, decoder)
    return decoder


def grouped_two_block(
    family: PortFamily, scalar: CausalDecoder,
) -> CausalDecoder:
    """Group the first two genuine scalar rows without claiming width two."""

    verify_decoder(family, scalar)
    _require(len(scalar.blocks) >= 2
             and all(len(block.parameter_indices) == 1
                     and not block.corrections[0].dependencies
                     for block in scalar.blocks[:2]),
             "two-block grouping needs two independent scalar pivots")
    first, second = scalar.blocks[:2]
    zero = RationalFunction.constant(len(family.parameter_names), 0)
    grouped_strength = ("localized" if "localized" in {
        first.strength, second.strength,
    } else "unimodular")
    grouped = PivotBlock(
        first.parameter_indices + second.parameter_indices,
        first.visible_rows + second.visible_rows,
        ((first.matrix[0][0], Fraction(0)),
         (Fraction(0), second.matrix[0][0])),
        (zero, zero), (), grouped_strength, True,
    )
    decoder = CausalDecoder(
        family.family_id, (grouped,) + scalar.blocks[2:], 1,
    )
    verify_decoder(family, decoder)
    return decoder


def aggregate_dependencies(family: PortFamily) -> tuple[int, ...]:
    return tuple(sorted({dependency for value in family.aggregate_entries().values()
                         for dependency in value.dependencies}))


def aggregate_erases_decoder(family: PortFamily) -> bool:
    """Whether every family parameter disappears after slot aggregation."""

    return bool(family.parameter_names) and not aggregate_dependencies(family)


__all__ = [
    "Plan28DecoderError", "aggregate_dependencies",
    "aggregate_erases_decoder", "decode_observation", "grouped_two_block",
    "scalar_decoder", "tagged_observation", "verify_decoder",
]
