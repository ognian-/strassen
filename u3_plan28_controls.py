"""Genuine rectangular shear families and exact Plan 28 controls."""

from __future__ import annotations

from fractions import Fraction
from functools import lru_cache
from itertools import product
from pathlib import Path
from typing import Mapping, Sequence

from brent import (
    check_brent, matrix_multiplication_target, naive_decomposition,
    strassen_decomposition,
)
from exact_linalg import Q
from plan28_port_records import (
    GaugeSlice, PortAddress, PortFamily, RationalFunction, SparsePolynomial,
    SymbolicRankOneTerm, rf_variable,
)
from tensor_scheme import Decomposition, MatrixFormat, RankOneTerm
from u3_compiler import compile_columns
from u3_plan14_blocks import (
    coordinate_block26_control, sheared_block26_control,
)
from u3_plan28_decoder import (
    aggregate_erases_decoder, decode_observation, grouped_two_block,
    scalar_decoder, tagged_observation,
)


AXIS_PARTS = ((0, 1), (2,))
NONCORNER_NONSCALE_SECTORS = (
    (0, 0, 1), (0, 1, 0), (0, 1, 1),
    (1, 0, 0), (1, 0, 1), (1, 1, 0),
)
EXPECTED_PIVOT_CELLS = {
    (0, 0, 1): 263,
    (0, 1, 0): 459,
    (0, 1, 1): 479,
    (1, 0, 0): 519,
    (1, 0, 1): 539,
    (1, 1, 0): 709,
}


class Plan28ControlError(ValueError):
    """A symbolic block slice or one of its exact controls failed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan28ControlError(message)


def _constant(count: int, value: int | Fraction) -> RationalFunction:
    return RationalFunction.constant(count, value)


def _identity(size: int, count: int) -> tuple[tuple[RationalFunction, ...], ...]:
    return tuple(tuple(_constant(count, int(row == column))
                       for column in range(size)) for row in range(size))


def _transpose(matrix: Sequence[Sequence[RationalFunction]]):
    return tuple(tuple(matrix[row][column] for row in range(len(matrix)))
                 for column in range(len(matrix[0])))


def _matmul(
    left: Sequence[Sequence[RationalFunction]],
    right: Sequence[Sequence[RationalFunction]],
) -> tuple[tuple[RationalFunction, ...], ...]:
    _require(left and right and len(left[0]) == len(right),
             "symbolic matrix dimensions disagree")
    count = left[0][0].variable_count
    return tuple(tuple(sum(
        (left[row][inner] * right[inner][column]
         for inner in range(len(right))),
        start=_constant(count, 0),
    ) for column in range(len(right[0]))) for row in range(len(left)))


def _unipotent(
    size: int, count: int, variable: int, *, inverse: bool,
) -> tuple[tuple[RationalFunction, ...], ...]:
    _require(size == 2, "the Plan-28 shear slice requires a two-dimensional axis")
    rows = [list(row) for row in _identity(size, count)]
    rows[0][1] = rf_variable(count, variable).scale(-1 if inverse else 1)
    return tuple(tuple(row) for row in rows)


def _factor_matrix(
    values: Sequence[int | Fraction], rows: int, columns: int, count: int,
) -> tuple[tuple[RationalFunction, ...], ...]:
    _require(len(values) == rows * columns,
             "local factor has the wrong matrix dimensions")
    return tuple(tuple(_constant(count, values[row * columns + column])
                       for column in range(columns))
                 for row in range(rows))


def _flatten(matrix: Sequence[Sequence[RationalFunction]]):
    return tuple(value for row in matrix for value in row)


def _transform_local_term(
    term: RankOneTerm, dimensions: tuple[int, int, int],
    parameter_count: int, parameter: int,
) -> tuple[tuple[RationalFunction, ...], ...]:
    m, n, p = dimensions
    active = next(axis for axis, size in enumerate(dimensions) if size == 2)
    sizes = (m, n, p)
    matrices = [list(map(tuple, _identity(size, parameter_count)))
                for size in sizes]
    inverses = [list(map(tuple, _identity(size, parameter_count)))
                for size in sizes]
    matrices[active] = list(map(tuple, _unipotent(
        2, parameter_count, parameter, inverse=False,
    )))
    inverses[active] = list(map(tuple, _unipotent(
        2, parameter_count, parameter, inverse=True,
    )))
    P, Qm, R = tuple(matrices)
    Pi, Qi, Ri = tuple(inverses)
    U = _factor_matrix(term.factors[0], m, n, parameter_count)
    V = _factor_matrix(term.factors[1], n, p, parameter_count)
    W = _factor_matrix(term.factors[2], m, p, parameter_count)
    return (
        _flatten(_matmul(_matmul(_transpose(Pi), U), _transpose(Qm))),
        _flatten(_matmul(_matmul(_transpose(Qi), V), _transpose(R))),
        _flatten(_matmul(_matmul(P, W), Ri)),
    )


def _constant_local_term(
    term: RankOneTerm, count: int,
) -> tuple[tuple[RationalFunction, ...], ...]:
    return tuple(tuple(_constant(count, value) for value in factor)
                 for factor in term.factors)


def _embed_factors(
    local_factors: Sequence[Sequence[RationalFunction]],
    dimensions: tuple[int, int, int], sector: tuple[int, int, int],
) -> tuple[tuple[RationalFunction, ...], ...]:
    axes = tuple(AXIS_PARTS[part] for part in sector)
    m, n, p = dimensions
    shapes = ((m, n), (n, p), (m, p))
    coordinate_axes = ((axes[0], axes[1]), (axes[1], axes[2]),
                       (axes[0], axes[2]))
    count = local_factors[0][0].variable_count
    output = []
    for factor, values in enumerate(local_factors):
        rows, columns = shapes[factor]
        row_axis, column_axis = coordinate_axes[factor]
        vector = [_constant(count, 0) for _ in range(9)]
        for index, value in enumerate(values):
            row, column = divmod(index, columns)
            global_index = MatrixFormat(3, 3, 3).flat_index(
                factor, row_axis[row], column_axis[column]
            )
            vector[global_index] = value
        output.append(tuple(vector))
    return tuple(output)  # type: ignore[return-value]


def _sector_target(
    sector: tuple[int, int, int], parameter_count: int,
) -> tuple[tuple[int, RationalFunction], ...]:
    axes = tuple(AXIS_PARTS[part] for part in sector)
    rows = []
    for i, j, k in product(*axes):
        first = 3 * i + j
        second = 3 * j + k
        third = 3 * i + k
        rows.append(((first * 9 + second) * 9 + third,
                     _constant(parameter_count, 1)))
    return tuple(sorted(rows))


def _sector_terms(
    sector: tuple[int, int, int], parameter_count: int,
    parameter: int | None,
) -> tuple[SymbolicRankOneTerm, ...]:
    dimensions = tuple(len(AXIS_PARTS[part]) for part in sector)
    local_format = MatrixFormat(*dimensions)
    if dimensions == (2, 2, 2):
        decomposition = strassen_decomposition(Q)
    else:
        decomposition = naive_decomposition(local_format, Q)
    output = []
    for ordinal, term in enumerate(decomposition.terms):
        local = (_transform_local_term(
            term, dimensions, parameter_count, int(parameter),
        ) if parameter is not None else _constant_local_term(
            term, parameter_count,
        ))
        output.append(SymbolicRankOneTerm(
            f"sector:{''.join(map(str, sector))}:slot:{ordinal}",
            _embed_factors(local, dimensions, sector), None,
        ))
    return tuple(output)


@lru_cache(maxsize=6)
def rectangular_sector_family(sector: tuple[int, int, int]) -> PortFamily:
    """One true rank-4/rank-2 rectangular family with a tagged scalar pivot."""

    _require(sector in NONCORNER_NONSCALE_SECTORS,
             "sector is not a nonscalar noncorner rectangular block")
    dimensions = tuple(len(AXIS_PARTS[part]) for part in sector)
    terms = _sector_terms(sector, 1, 0)
    oriented = tuple((term.slot_id, 1) for term in terms)
    parameter = SparsePolynomial.variable(1, 0)
    # These are the physical rank-one presentation slots.  The decoder reads
    # tagged coefficient occurrences on them; those readouts are not extra
    # observational byproduct objects or evaporating cooutputs.
    family = PortFamily(
        f"rectangular-shear-{''.join(map(str, sector))}",
        "rectangular_shear", ("t",), terms, oriented,
        GaugeSlice(
            ("t",), (), (parameter,),
            "unipotent action slice; D(t) is the generic exact-support stratum",
        ),
        "".join(map(str, dimensions)), None,
        _sector_target(sector, 1),
        (), (),
    )
    _require(family.verify_symbolic_sum(),
             "rectangular shear does not sum to its fixed block target")
    decoder = scalar_decoder(family)
    address = decoder.blocks[0].visible_rows[0][0][0]
    _require(address.cell == EXPECTED_PIVOT_CELLS[sector],
             "rectangular shear pivot cell changed")
    return family


@lru_cache(maxsize=1)
def block26_shear_family() -> PortFamily:
    """Six independent sector shears over the fixed Strassen block root."""

    count = len(NONCORNER_NONSCALE_SECTORS)
    terms = []
    for sector in product(range(2), repeat=3):
        parameter = (NONCORNER_NONSCALE_SECTORS.index(sector)
                     if sector in NONCORNER_NONSCALE_SECTORS else None)
        terms.extend(_sector_terms(sector, count, parameter))
    terms = tuple(terms)
    oriented = tuple((term.slot_id, 1) for term in terms)
    names = tuple(f"t{''.join(map(str, sector))}"
                  for sector in NONCORNER_NONSCALE_SECTORS)
    conditions = tuple(SparsePolynomial.variable(count, index)
                       for index in range(count))
    expected = tuple((cell, _constant(count, 1))
                     for cell, _value in _target_sparse_q())
    # As above, all 26 terms are the presentation itself.  JointNode/DAG code
    # may later classify actual extra outputs; this algebraic family declares
    # neither kind of byproduct.
    family = PortFamily(
        "block26-six-independent-sector-shears", "block26_shear_product",
        names, terms, oriented,
        GaugeSlice(
            names, (), conditions,
            "product of six unipotent slices; all-nonzero is the common sheared-support stratum",
        ),
        "333", None, expected,
        (), (),
    )
    _require(len(terms) == 26 and family.verify_symbolic_sum(),
             "symbolic block family is not the exact 26-term M3 presentation")
    return family


def _target_sparse_q() -> tuple[tuple[int, Fraction], ...]:
    target = matrix_multiplication_target(MatrixFormat(3, 3, 3), Q)
    return tuple((((a * 9 + b) * 9 + c), Fraction(value))
                 for (a, b, c), value in target.tensor.entries)


def _term_sparse(term: RankOneTerm) -> tuple[tuple[int, Fraction], ...]:
    return tuple((((a * 9 + b) * 9 + c), Fraction(value))
                 for (a, b, c), value in term.expand().entries)


def verify_specialization(
    family: PortFamily, values: Sequence[int | Fraction],
) -> bool:
    terms = family.specialize_terms(values)
    signed = dict(family.oriented_slots)
    actual: dict[int, Fraction] = {}
    for symbolic, term in zip(family.terms, terms):
        for cell, coefficient in _term_sparse(term):
            actual[cell] = actual.get(cell, Fraction(0)) + (
                signed[symbolic.slot_id] * coefficient
            )
            if not actual[cell]:
                del actual[cell]
    expected = {cell: value.evaluate(values)
                for cell, value in family.expected_entries}
    expected = {cell: value for cell, value in expected.items() if value}
    return actual == expected


def _column_by_support() -> Mapping[tuple[int, int, int], int]:
    return {record.factor_support_masks: record.index
            for record in compile_columns()}


def specialization_by_column(
    family: PortFamily, values: Sequence[int | Fraction],
) -> Mapping[int, RankOneTerm]:
    output = {}
    lookup = _column_by_support()
    for term in family.specialize_terms(values):
        masks = tuple(sum(1 << index for index, value in enumerate(factor)
                          if value) for factor in term.factors)
        _require(all(mask.bit_count() <= 2 for mask in masks)
                 and masks in lookup,
                 "block specialization left the cap-two dictionary")
        column = lookup[masks]
        _require(column not in output,
                 "block specialization repeats a dictionary support")
        output[column] = term
    return output


def _control_by_column(control: object) -> Mapping[int, RankOneTerm]:
    return {column: term.base_change(Q) for column, term in zip(
        getattr(control, "indices"), getattr(control, "decomposition").terms,
    )}


def block26_control_report() -> dict[str, object]:
    family = block26_shear_family()
    scalar = scalar_decoder(family)
    grouped = grouped_two_block(family, scalar)
    zero = (0,) * 6
    one = (1,) * 6
    mixed = (-2, -1, 1, 2, 3, -3)
    coordinate = specialization_by_column(family, zero)
    sheared = specialization_by_column(family, one)
    _require(coordinate == _control_by_column(coordinate_block26_control())
             and sheared == _control_by_column(sheared_block26_control()),
             "symbolic endpoints differ from the Plan-14 block fixtures")
    _require(verify_specialization(family, mixed)
             and check_brent(Decomposition(
                 MatrixFormat(3, 3, 3).tensor_space(Q),
                 tuple(specialization_by_column(family, mixed).values()),
             ), matrix_multiplication_target(MatrixFormat(3, 3, 3), Q)).valid,
             "mixed block specialization failed exact 729 replay")
    decoded = decode_observation(
        family, grouped, tagged_observation(family, mixed),
    )
    _require(decoded == tuple(map(Fraction, mixed))
             and aggregate_erases_decoder(family),
             "tagged decoder or aggregate-erasure control failed")
    return {
        "family_id": family.family_id,
        "parameter_count": 6,
        "slot_count": 26,
        "scalar_pivot_cells": [
            block.visible_rows[0][0][0].cell for block in scalar.blocks
        ],
        "grouped_block_width": len(grouped.blocks[0].parameter_indices),
        "grouped_block_scalar_refinable": grouped.blocks[0].scalar_refinable,
        "minimum_decoder_width": grouped.minimum_width,
        "interface_width": grouped.interface_width,
        "decoder_strength": grouped.decoder_strength,
        "coordinate_specialization_matches": True,
        "sheared_specialization_matches": True,
        "mixed_specialization": list(mixed),
        "mixed_equations_checked": 729,
        "aggregate_parameter_dependencies": [],
        "tagged_observation_kind": "coefficient readout on physical slots",
        "observational_byproducts": [],
        "physical_cooutput_slots": [],
        "tagged_parameters_recovered": True,
    }


def corpus_fixed_point_control(
    cache_dir: str | Path = "/tmp/n3-cache",
) -> dict[str, object]:
    """Select and replay one real seven-active leakage teacher."""

    from u3_plan14_corpus import corpus_teacher_report

    report = corpus_teacher_report(cache_dir, require_complete_corpus=True)
    rows = tuple(row for row in report["rows"] if row["seven_active"])
    preferred = next((row for row in rows
                      if row["entry_id"] == "courtois-bard-hulme"
                      and row["corner_ordinal"] == 20), rows[0])
    active = tuple(row for row in preferred["slots"]
                   if row["role"] != "vanishing")
    terms = tuple(SymbolicRankOneTerm(
        f"corpus:{preferred['entry_id']}:{preferred['corner_ordinal']}:{row['slot']}",
        tuple(tuple(_constant(0, value) for value in factor)
              for factor in row["global_factors"]),
        row["cap_two_column"],
    ) for row in active)
    oriented = tuple((term.slot_id, 1) for term in terms)
    # The full seven-term aggregate includes genuine exterior leakage.  It is
    # retained as a fixed presentation, while the independently checked M2
    # claim remains the corner restriction in the corpus report.
    expected: dict[int, RationalFunction] = {}
    for term in terms:
        for address, value in term.occurrence_map().items():
            expected[address.cell] = expected.get(
                address.cell, _constant(0, 0)
            ) + value
    family = PortFamily(
        f"corpus-fixed:{preferred['entry_id']}:{preferred['corner_ordinal']}",
        "corpus_fixed_point", (), terms, oriented,
        GaugeSlice((), (), (), "fixed checksum-verified corpus presentation"),
        "333", None,
        tuple(sorted((cell, value) for cell, value in expected.items()
                     if not value.is_zero)),
        (), (),
    )
    _require(family.verify_symbolic_sum()
             and preferred["canonical_m2_target_verified"],
             "corpus fixed-point teacher did not replay")
    return {
        "family": family,
        "entry_id": preferred["entry_id"],
        "corner_ordinal": preferred["corner_ordinal"],
        "active_slot_count": len(active),
        "pure_slot_count": preferred["pure_slot_count"],
        "leaking_slot_count": preferred["leaking_slot_count"],
        "decoder_strength": "fixed-point",
        "canonical_m2_target_verified": True,
        "parent_corpus_payload_sha256": report["payload_sha256"],
    }


__all__ = [
    "EXPECTED_PIVOT_CELLS", "NONCORNER_NONSCALE_SECTORS",
    "Plan28ControlError", "block26_control_report", "block26_shear_family",
    "corpus_fixed_point_control", "rectangular_sector_family",
    "specialization_by_column", "verify_specialization",
]
