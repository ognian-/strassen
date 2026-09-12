"""Exact gauge slices and fixed adapters for Plan 28 port families."""

from __future__ import annotations

from fractions import Fraction
from functools import lru_cache
from typing import Iterable, Mapping, Sequence

from plan28_port_records import (
    GaugeSlice, PortFamily, RationalFunction, SparsePolynomial,
    SymbolicRankOneTerm, rf_variable,
)
from u3_compiler import compile_columns


class Plan28PortError(ValueError):
    """A requested literal port family cannot be constructed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan28PortError(message)


def _constant(variable_count: int, value: int | Fraction) -> RationalFunction:
    return RationalFunction.constant(variable_count, value)


def _zero_factors(variable_count: int) -> list[list[RationalFunction]]:
    return [[_constant(variable_count, 0) for _ in range(9)] for _ in range(3)]


def _expected_from_terms(
    terms: Sequence[SymbolicRankOneTerm],
    oriented_slots: Sequence[tuple[str, int]],
) -> tuple[tuple[int, RationalFunction], ...]:
    count = terms[0].variable_count
    signs = dict(oriented_slots)
    output: dict[int, RationalFunction] = {}
    for term in terms:
        for address, value in term.occurrence_map().items():
            output[address.cell] = output.get(
                address.cell, _constant(count, 0)
            ) + value.scale(signs[term.slot_id])
    return tuple(sorted((cell, value) for cell, value in output.items()
                        if not value.is_zero))


@lru_cache(maxsize=256)
def term_torus_family(column: int) -> PortFamily:
    """Return the full gauge-quotiented torus of one 111/one-axis/221 box.

    ``221`` here means a *term support profile*, not the rectangular matrix
    format ``<2,2,1>`` used by the block controls.
    """

    _require(type(column) is int and 0 <= column < len(compile_columns()),
             "term-torus column is outside the U3 dictionary")
    record = compile_columns()[column]
    sizes = tuple(len(support) for support in record.factor_supports)
    doubled = tuple(axis for axis, size in enumerate(sizes) if size == 2)
    _require(record.profile == "111" or len(doubled) == 1
             or sorted(sizes) == [1, 2, 2],
             "Plan-28 pilot supports only 111, one-axis, and 221-type tori")

    parameter_count = 1 + len(doubled)
    parameter_names = (
        ("a",) if parameter_count == 1
        else ("a", "b") if parameter_count == 2
        else ("a", "b", "c")
    )
    variables = tuple(rf_variable(parameter_count, index)
                      for index in range(parameter_count))
    factors = _zero_factors(parameter_count)
    normalized: list[tuple[str, int, int, Fraction]] = []

    support_positions = tuple(tuple(row * 3 + column
                                    for row, column in support)
                              for support in record.factor_supports)
    if not doubled:
        factors[0][support_positions[0][0]] = variables[0]
        for axis in (1, 2):
            factors[axis][support_positions[axis][0]] = _constant(
                parameter_count, 1
            )
            normalized.append(("term", axis, support_positions[axis][0],
                               Fraction(1)))
    elif len(doubled) == 1:
        active = doubled[0]
        factors[active][support_positions[active][0]] = variables[0]
        factors[active][support_positions[active][1]] = variables[1]
        for axis in range(3):
            if axis == active:
                continue
            factors[axis][support_positions[axis][0]] = _constant(
                parameter_count, 1
            )
            normalized.append(("term", axis, support_positions[axis][0],
                               Fraction(1)))
    else:
        first, second = doubled
        a, b, c = variables
        factors[first][support_positions[first][0]] = a
        factors[first][support_positions[first][1]] = b
        factors[second][support_positions[second][0]] = _constant(
            parameter_count, 1
        )
        factors[second][support_positions[second][1]] = RationalFunction(
            c.numerator, a.numerator,
        )
        remaining = next(axis for axis in range(3) if axis not in doubled)
        factors[remaining][support_positions[remaining][0]] = _constant(
            parameter_count, 1
        )
        normalized.extend((
            ("term", second, support_positions[second][0], Fraction(1)),
            ("term", remaining, support_positions[remaining][0], Fraction(1)),
        ))

    symbolic = SymbolicRankOneTerm(
        "term", tuple(tuple(factor) for factor in factors), column,
    )
    conditions = tuple(
        SparsePolynomial.variable(parameter_count, index)
        for index in range(parameter_count)
    )
    # In the two-doubled-axis chart the fourth occurrence is ``bc/a``.
    # Although a, b, and c themselves have unit tagged pivots, reconstructing
    # the displayed rank-one factors is therefore only valid on D(a).
    localization = ((SparsePolynomial.variable(parameter_count, 0),)
                    if len(doubled) == 2 else ())
    gauge = GaugeSlice(
        parameter_names, tuple(normalized), conditions,
        "two harmless term gauges are fixed by the recorded unit entries",
        localization,
    )
    oriented = (("term", 1),)
    expected = _expected_from_terms((symbolic,), oriented)
    family = PortFamily(
        f"term-torus-c{column}-{record.profile}", "term_torus",
        parameter_names, (symbolic,), oriented, gauge, None, record.profile,
        expected,
    )
    _require(family.verify_symbolic_sum()
             and symbolic.generic_support_masks == record.factor_support_masks,
             "term torus changed its symbolic boundary or generic support")
    return family


def _constant_term(
    slot_id: str, factors: Sequence[Sequence[int]], *,
    column: int | None,
) -> SymbolicRankOneTerm:
    return SymbolicRankOneTerm(
        slot_id,
        tuple(tuple(_constant(0, value) for value in factor)
              for factor in factors),
        column,
    )


def fixed_service_family(service: object) -> PortFamily:
    """Adapt one existing exact Plan-27 service as a zero-parameter family."""

    operation = getattr(service, "operation", service)
    required = tuple(getattr(operation, "required_terms", ()))
    produced = tuple(getattr(operation, "produced_terms", ()))
    _require(required and produced
             and all(hasattr(row, "factors") and hasattr(row, "column")
                     for row in required + produced),
             "fixed service lacks literal term-witness sides")
    service_id = str(getattr(service, "service_id", getattr(
        operation, "operation_id", getattr(operation, "relation_id", "service")
    )))
    terms = []
    oriented = []
    for side, sign, rows in (("required", -1, required),
                             ("produced", 1, produced)):
        for ordinal, row in enumerate(rows):
            slot = f"{side}:{ordinal}:{getattr(row, 'term_sha256', ordinal)}"
            terms.append(_constant_term(
                slot, getattr(row, "factors"), column=int(getattr(row, "column")),
            ))
            oriented.append((slot, sign))
    family = PortFamily(
        f"fixed-service:{service_id}", "fixed_service", (), tuple(terms),
        tuple(oriented), GaugeSlice((), (), (), "zero-parameter exact service"),
        None, None, (),
    )
    _require(family.verify_symbolic_sum(),
             "fixed service sides do not replay coefficientwise")
    return family


def fixed_molecule_family(molecule: object) -> PortFamily:
    """Adapt one exact delta-one open seed molecule as a fixed-point family."""

    endpoints = tuple(getattr(molecule, "endpoints", ()))
    boundary = tuple(getattr(molecule, "boundary_entries", ()))
    _require(len(endpoints) == 3 and boundary,
             "fixed molecule lacks its three endpoints or boundary")
    terms = []
    oriented = []
    for ordinal, endpoint in enumerate(endpoints):
        slot = f"endpoint:{ordinal}:{getattr(endpoint, 'role', ordinal)}"
        terms.append(_constant_term(
            slot, getattr(endpoint, "factors"),
            column=int(getattr(endpoint, "column_index")),
        ))
        oriented.append((slot, int(getattr(endpoint, "presentation_sign"))))
    expected = tuple((int(cell), _constant(0, int(value)))
                     for cell, value in boundary)
    family = PortFamily(
        f"fixed-molecule:{getattr(molecule, 'molecule_id', 'unknown')}",
        "delta1_fixed_point", (), tuple(terms), tuple(oriented),
        GaugeSlice((), (), (), "zero-parameter exact open molecule"),
        None, None, expected,
    )
    _require(family.verify_symbolic_sum(),
             "fixed molecule boundary does not replay")
    return family


@lru_cache(maxsize=8)
def find_profile_column(profile: str) -> int:
    """Deterministically select a literal margin representative for tests."""

    from u3_anchor import spatial_class

    match = next((record.index for record in compile_columns()
                  if record.profile == profile
                  and spatial_class(record) == "margin"), None)
    _require(match is not None, f"no margin representative for profile {profile}")
    return int(match)


def verify_port_family(family: PortFamily) -> bool:
    """Replay the common semantic invariants behind a serialized family."""

    _require(type(family) is PortFamily and family.verify_symbolic_sum(),
             "port family does not reproduce its declared exact boundary")
    records = compile_columns()
    for term in family.terms:
        _require(all(term.generic_support_masks),
                 "port family contains a generically zero factor")
        if term.dictionary_column is not None:
            _require(term.generic_support_masks
                     == records[term.dictionary_column].factor_support_masks,
                     "port family dictionary column differs from its factors")
    if family.support_profile is not None:
        _require(len(family.terms) == 1
                 and family.terms[0].generic_support_profile
                 == family.support_profile,
                 "term-family support profile is stale")
    # Recomputing the digest from the semantic payload makes it suitable as
    # the compact interchange binding; it is never used instead of replay.
    _require(len(family.family_sha256) == 64,
             "port family payload digest is malformed")
    return True


__all__ = [
    "Plan28PortError", "find_profile_column", "fixed_molecule_family",
    "fixed_service_family", "term_torus_family", "verify_port_family",
]
