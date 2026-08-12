#!/usr/bin/env python3
"""Exact coefficient gates for fixed-corner nonlinear cores.

This module keeps three levels deliberately separate:

* an affine system in *tagged occurrence coordinates*;
* the literal nonzero rank-one tori of the selected nonlinear columns; and
* the exact flexible lift back to all 729 Brent coordinates.

The GF(2) rectangle rows compiled in :mod:`u3_compiler` are never consumed
here.  A nonlinear term is instead normalized at its unique goal occurrence
and represented by two (profiles 122/212/221) or three (profile 222) literal
factor ratios.  Finite signs and bounded rational probes are assignments to
those same factor ratios, not solutions of a surrogate parity system.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from itertools import product
from math import prod
from types import MappingProxyType
from typing import Iterable, Mapping, Sequence

from exact_linalg import Q
from tensor_scheme import RankOneTerm, MatrixFormat
from u3_anchor import fixed_anchor, spatial_class
from u3_branch import stable_digest
from u3_compiler import ColumnRecord, compile_columns, raw_dictionary
from u3_flexible_lift import (
    FLEXIBLE_PROFILES,
    FlexibleLiftResult,
    flexible_lift,
    verify_flexible_lift,
)
from u3_search import decomposition_from_indices


NONLINEAR_PROFILES = frozenset(("122", "212", "221", "222"))
COMPLETION_GOAL_COUNT = 13
PLAN9_NONLINEAR_COUNT = 6
PLAN9_FLEXIBLE_COUNT = 7
SIGN_RATIO_GRID = (Fraction(1), Fraction(-1))
RATIONAL_RATIO_GRID = (
    Fraction(1),
    Fraction(-1),
    Fraction(2),
    Fraction(-2),
    Fraction(1, 2),
    Fraction(-1, 2),
)


class CoreCoefficientError(ValueError):
    """A fixed-corner coefficient chart, point, or replay is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise CoreCoefficientError(message)


def _canonical_columns(
    values: Iterable[int], *, length: int | None = None, label: str
) -> tuple[int, ...]:
    result = tuple(values)
    _require(
        result == tuple(sorted(set(result)))
        and all(type(index) is int and 0 <= index < 91_125 for index in result),
        f"{label} must be sorted, distinct canonical columns",
    )
    if length is not None:
        _require(len(result) == length, f"{label} must contain {length} columns")
    return result


def _canonicalize_columns(
    values: Iterable[int], *, length: int | None = None, label: str
) -> tuple[int, ...]:
    supplied = tuple(values)
    _require(
        len(set(supplied)) == len(supplied)
        and all(type(index) is int and 0 <= index < 91_125 for index in supplied),
        f"{label} contain a repeated or noncanonical column",
    )
    if length is not None:
        _require(len(supplied) == length,
                 f"{label} must contain {length} columns")
    return tuple(sorted(supplied))


def _cell_entries(cell: int) -> tuple[tuple[int, int], ...]:
    _require(type(cell) is int and 0 <= cell < 729, "cell is outside U3")
    first, remainder = divmod(cell, 81)
    second, third = divmod(remainder, 9)
    return (divmod(first, 3), divmod(second, 3), divmod(third, 3))


def _cell_from_coordinate(coordinate: Sequence[int]) -> int:
    _require(
        len(coordinate) == 3
        and all(type(value) is int and 0 <= value < 9 for value in coordinate),
        "expanded tensor coordinate is malformed",
    )
    return (coordinate[0] * 9 + coordinate[1]) * 9 + coordinate[2]


def _term_support_masks(term: RankOneTerm) -> tuple[int, int, int]:
    _require(type(term) is RankOneTerm, "coefficient point contains a non-term")
    masks = []
    for factor in term.factors:
        mask = 0
        for position, value in enumerate(factor):
            if Fraction(value):
                mask |= 1 << position
        masks.append(mask)
    return tuple(masks)  # type: ignore[return-value]


def _term_occurrences(term: RankOneTerm) -> dict[int, Fraction]:
    return {
        _cell_from_coordinate(coordinate): Fraction(value)
        for coordinate, value in term.iter_expanded_entries()
    }


@dataclass(frozen=True, slots=True)
class RatioVariable:
    """One non-goal literal factor entry in a normalized nonlinear term."""

    ordinal: int
    column: int
    factor: int
    entry: tuple[int, int]
    goal_entry: tuple[int, int]

    def __post_init__(self) -> None:
        _require(type(self.ordinal) is int and self.ordinal >= 0,
                 "ratio ordinal is malformed")
        _require(type(self.column) is int and 0 <= self.column < 91_125,
                 "ratio column is malformed")
        _require(type(self.factor) is int and 0 <= self.factor < 3,
                 "ratio factor is malformed")
        for label, entry in (("entry", self.entry), ("goal entry", self.goal_entry)):
            _require(
                type(entry) is tuple
                and len(entry) == 2
                and all(type(value) is int and 0 <= value < 3 for value in entry),
                f"ratio {label} is malformed",
            )
        _require(self.entry != self.goal_entry,
                 "a ratio variable cannot be its normalized goal entry")

    @property
    def tag(self) -> tuple[int, int, int, int]:
        return self.column, self.factor, self.entry[0], self.entry[1]


@dataclass(frozen=True, slots=True)
class OccurrenceMonomial:
    """A literal occurrence and the normalized factor ratios in its monomial."""

    local_ordinal: int
    cell: int
    ratio_ordinals: tuple[int, ...]

    def __post_init__(self) -> None:
        _require(type(self.local_ordinal) is int and self.local_ordinal >= 0,
                 "local occurrence ordinal is malformed")
        _require(type(self.cell) is int and 0 <= self.cell < 729,
                 "occurrence cell is malformed")
        _require(
            type(self.ratio_ordinals) is tuple
            and self.ratio_ordinals == tuple(sorted(set(self.ratio_ordinals)))
            and all(type(value) is int and value >= 0
                    for value in self.ratio_ordinals),
            "occurrence monomial variables are malformed",
        )

    def evaluate(self, ratios: Sequence[Fraction]) -> Fraction:
        return prod((Fraction(ratios[index]) for index in self.ratio_ordinals),
                    start=Fraction(1))


@dataclass(frozen=True, slots=True)
class NormalizedTermChart:
    """Literal torus chart for one margin cover-one nonlinear column."""

    column: int
    profile: str
    goal_cell: int
    goal_entries: tuple[tuple[int, int], ...]
    variables: tuple[RatioVariable, ...]
    occurrences: tuple[OccurrenceMonomial, ...]

    def __post_init__(self) -> None:
        _require(self.profile in NONLINEAR_PROFILES,
                 "normalized chart is not nonlinear")
        _require(len(self.goal_entries) == 3,
                 "normalized chart lost a factor goal entry")
        expected = 3 if self.profile == "222" else 2
        _require(len(self.variables) == expected,
                 f"profile {self.profile} must expose {expected} ratios")
        _require(
            tuple(variable.ordinal for variable in self.variables)
            == tuple(range(expected)),
            "normalized ratio order is not local and canonical",
        )
        _require(
            tuple(item.local_ordinal for item in self.occurrences)
            == tuple(range(len(self.occurrences)))
            and tuple(item.cell for item in self.occurrences)
            == tuple(sorted(item.cell for item in self.occurrences)),
            "normalized occurrence order is not canonical",
        )
        goal = next((item for item in self.occurrences
                     if item.cell == self.goal_cell), None)
        _require(goal is not None and not goal.ratio_ordinals,
                 "goal occurrence is not normalized to one")

    @property
    def ratio_count(self) -> int:
        return len(self.variables)

    def occurrence_values(
        self, ratios: Sequence[int | Fraction]
    ) -> tuple[tuple[int, Fraction], ...]:
        values = tuple(Fraction(value) for value in ratios)
        _require(len(values) == self.ratio_count and all(values),
                 "a normalized ratio point has wrong arity or a zero entry")
        return tuple((item.cell, item.evaluate(values)) for item in self.occurrences)

    def term(self, ratios: Sequence[int | Fraction]) -> RankOneTerm:
        """Reconstruct the literal nonzero rank-one term at ``ratios``."""

        values = tuple(Fraction(value) for value in ratios)
        _require(len(values) == self.ratio_count and all(values),
                 "a normalized ratio point has wrong arity or a zero entry")
        record = compile_columns()[self.column]
        factors = [[Fraction(0)] * 9 for _ in range(3)]
        by_factor = {variable.factor: variable for variable in self.variables}
        for factor, support in enumerate(record.factor_supports):
            goal = self.goal_entries[factor]
            factors[factor][goal[0] * 3 + goal[1]] = Fraction(1)
            if len(support) == 2:
                variable = by_factor[factor]
                factors[factor][variable.entry[0] * 3 + variable.entry[1]] = values[
                    variable.ordinal
                ]
        term = RankOneTerm(
            MatrixFormat(3, 3, 3).tensor_space(Q),
            tuple(tuple(factor) for factor in factors),
        )
        _require(_term_support_masks(term) == record.factor_support_masks,
                 "ratio reconstruction changed the dictionary support")
        expected = dict(self.occurrence_values(values))
        _require(_term_occurrences(term) == expected,
                 "ratio reconstruction changed a literal occurrence monomial")
        _require(expected[self.goal_cell] == 1,
                 "ratio reconstruction changed the pinned goal coefficient")
        return term


@lru_cache(maxsize=None)
def normalized_term_chart(column: int) -> NormalizedTermChart:
    """Compile the normalized literal factor chart of one nonlinear column."""

    _require(type(column) is int and 0 <= column < 91_125,
             "normalized chart column is malformed")
    record = compile_columns()[column]
    _require(record.goal_bucket == 1 and record.profile in NONLINEAR_PROFILES,
             "normalized charts require a nonlinear cover-one column")
    _require(spatial_class(record) == "margin",
             "Plan-9 normalized charts exclude junction and corner columns")
    goal_cell = record.goal_pins[0]
    goal_entries = _cell_entries(goal_cell)
    variables: list[RatioVariable] = []
    variable_by_entry: dict[tuple[int, tuple[int, int]], int] = {}
    for factor, support in enumerate(record.factor_supports):
        goal_entry = goal_entries[factor]
        _require(goal_entry in support,
                 "pinned goal entry is outside a literal factor support")
        for entry in support:
            if entry == goal_entry:
                continue
            ordinal = len(variables)
            variables.append(RatioVariable(
                ordinal, column, factor, entry, goal_entry
            ))
            variable_by_entry[(factor, entry)] = ordinal

    occurrences = []
    for local_ordinal, cell in enumerate(record.box_cells):
        entries = _cell_entries(cell)
        ratio_ordinals = tuple(sorted(
            variable_by_entry[(factor, entry)]
            for factor, entry in enumerate(entries)
            if entry != goal_entries[factor]
        ))
        occurrences.append(OccurrenceMonomial(
            local_ordinal, cell, ratio_ordinals
        ))
    chart = NormalizedTermChart(
        column,
        record.profile,
        goal_cell,
        goal_entries,
        tuple(variables),
        tuple(occurrences),
    )
    # This is the only dimension fact used from support sizes.  Rectangle RREF
    # rows are intentionally absent: rational equations use factor monomials.
    _require(chart.ratio_count == sum(map(int, record.profile)) - 3,
             "normalized literal torus dimension changed")
    return chart


@dataclass(frozen=True, slots=True)
class FixedKnownPoint:
    """The exact embedded anchor plus three all-one low-seed sections."""

    anchor_indices: tuple[int, ...]
    seed_indices: tuple[int, ...]
    terms: tuple[tuple[int, RankOneTerm], ...]

    def __post_init__(self) -> None:
        _canonical_columns(self.anchor_indices, length=7, label="anchor indices")
        _canonical_columns(self.seed_indices, length=3, label="seed indices")
        expected = tuple(sorted(self.anchor_indices + self.seed_indices))
        _require(tuple(index for index, _ in self.terms) == expected,
                 "fixed point does not cover exactly anchor plus seeds")
        records = compile_columns()
        for index, term in self.terms:
            _require(term.space.ring == Q
                     and _term_support_masks(term) == records[index].factor_support_masks,
                     "fixed point changed a literal support or coefficient ring")

    @property
    def term_map(self) -> Mapping[int, RankOneTerm]:
        return MappingProxyType(dict(self.terms))


def fixed_known_point(seed_indices: Iterable[int]) -> FixedKnownPoint:
    """Build seven exact anchor terms and three canonical all-one seed terms."""

    seeds = _canonicalize_columns(seed_indices, length=3, label="seed indices")
    records = compile_columns()
    _require(
        all(records[index].goal_bucket == 2
            and records[index].profile in ("122", "212", "221")
            and spatial_class(records[index]) == "margin"
            for index in seeds),
        "fixed seed point requires three low nonlinear margin seeds",
    )
    anchor = fixed_anchor()
    anchor_terms = {
        index: term.base_change(Q)
        for index, term in zip(anchor.indices, anchor.decomposition.terms)
    }
    seed_decomposition = decomposition_from_indices(seeds, ring=Q)
    seed_terms = dict(zip(seeds, seed_decomposition.terms))
    terms = tuple(sorted((anchor_terms | seed_terms).items()))
    result = FixedKnownPoint(anchor.indices, seeds, terms)
    # The seed adapter has +1 at every literal factor support entry.
    for index in seeds:
        for factor in result.term_map[index].factors:
            _require(all(Fraction(value) in (0, 1) for value in factor),
                     "seed section is not the canonical all-one point")
    return result


@dataclass(frozen=True, slots=True)
class AffineSolution:
    """Exact solution data or a charged left separator for ``A x = b``."""

    particular: tuple[Fraction, ...] | None
    kernel: tuple[tuple[Fraction, ...], ...]
    separator: tuple[Fraction, ...] | None
    rank: int
    pivots: tuple[int, ...]

    @property
    def consistent(self) -> bool:
        return self.particular is not None


def _fraction_matrix(
    rows: Sequence[Sequence[int | Fraction]],
) -> tuple[tuple[Fraction, ...], ...]:
    output = tuple(tuple(Fraction(value) for value in row) for row in rows)
    if output:
        width = len(output[0])
        _require(all(len(row) == width for row in output),
                 "affine matrix has inconsistent row widths")
    return output


def _rank(rows: Sequence[Sequence[Fraction]], width: int) -> int:
    matrix = [list(row) for row in rows]
    pivot_row = 0
    for column in range(width):
        pivot = next((row for row in range(pivot_row, len(matrix))
                      if matrix[row][column]), None)
        if pivot is None:
            continue
        matrix[pivot_row], matrix[pivot] = matrix[pivot], matrix[pivot_row]
        scale = matrix[pivot_row][column]
        matrix[pivot_row] = [value / scale for value in matrix[pivot_row]]
        for row in range(len(matrix)):
            if row == pivot_row or not matrix[row][column]:
                continue
            multiple = matrix[row][column]
            matrix[row] = [left - multiple * right
                           for left, right in zip(matrix[row], matrix[pivot_row])]
        pivot_row += 1
        if pivot_row == len(matrix):
            break
    return pivot_row


def solve_affine_system(
    rows: Sequence[Sequence[int | Fraction]],
    rhs: Sequence[int | Fraction],
    *,
    width: int | None = None,
) -> AffineSolution:
    """Solve exactly and retain a complete kernel or a checked separator.

    Row operations carry sparse coordinates in the original equation basis.
    Therefore an inconsistent reduced row supplies a literal ``lambda`` with
    ``lambda*A = 0`` and ``lambda*b != 0`` rather than a Boolean status alone.
    """

    matrix_tuple = _fraction_matrix(rows)
    values = tuple(Fraction(value) for value in rhs)
    _require(len(matrix_tuple) == len(values),
             "affine RHS length differs from its matrix")
    if width is None:
        column_count = len(matrix_tuple[0]) if matrix_tuple else 0
    else:
        _require(type(width) is int and width >= 0,
                 "explicit affine width is malformed")
        column_count = width
    _require(all(len(row) == column_count for row in matrix_tuple),
             "affine row width differs from the declared occurrence order")

    matrix = [list(row) for row in matrix_tuple]
    reduced_rhs = list(values)
    transforms: list[dict[int, Fraction]] = [
        {row: Fraction(1)} for row in range(len(matrix))
    ]
    pivot_row = 0
    pivots: list[int] = []
    for column in range(column_count):
        pivot = next((row for row in range(pivot_row, len(matrix))
                      if matrix[row][column]), None)
        if pivot is None:
            continue
        matrix[pivot_row], matrix[pivot] = matrix[pivot], matrix[pivot_row]
        reduced_rhs[pivot_row], reduced_rhs[pivot] = (
            reduced_rhs[pivot], reduced_rhs[pivot_row]
        )
        transforms[pivot_row], transforms[pivot] = (
            transforms[pivot], transforms[pivot_row]
        )
        scale = matrix[pivot_row][column]
        matrix[pivot_row] = [value / scale for value in matrix[pivot_row]]
        reduced_rhs[pivot_row] /= scale
        transforms[pivot_row] = {
            key: value / scale for key, value in transforms[pivot_row].items()
        }
        for row in range(len(matrix)):
            if row == pivot_row or not matrix[row][column]:
                continue
            multiple = matrix[row][column]
            matrix[row] = [left - multiple * right
                           for left, right in zip(matrix[row], matrix[pivot_row])]
            reduced_rhs[row] -= multiple * reduced_rhs[pivot_row]
            changed = dict(transforms[row])
            for key, value in transforms[pivot_row].items():
                changed[key] = changed.get(key, Fraction(0)) - multiple * value
                if not changed[key]:
                    del changed[key]
            transforms[row] = changed
        pivots.append(column)
        pivot_row += 1
        if pivot_row == len(matrix):
            break

    inconsistent = next((row for row in range(len(matrix))
                         if not any(matrix[row]) and reduced_rhs[row]), None)
    if inconsistent is not None:
        separator = tuple(
            transforms[inconsistent].get(row, Fraction(0))
            for row in range(len(matrix))
        )
        result = AffineSolution(None, (), separator, len(pivots), tuple(pivots))
        verify_affine_solution(matrix_tuple, values, result, width=column_count)
        return result

    particular = [Fraction(0)] * column_count
    for row, pivot in enumerate(pivots):
        particular[pivot] = reduced_rhs[row]
    free = tuple(column for column in range(column_count) if column not in pivots)
    kernel = []
    for free_column in free:
        vector = [Fraction(0)] * column_count
        vector[free_column] = Fraction(1)
        for row, pivot in enumerate(pivots):
            vector[pivot] = -matrix[row][free_column]
        kernel.append(tuple(vector))
    result = AffineSolution(
        tuple(particular), tuple(kernel), None, len(pivots), tuple(pivots)
    )
    verify_affine_solution(matrix_tuple, values, result, width=column_count)
    return result


def verify_affine_solution(
    rows: Sequence[Sequence[int | Fraction]],
    rhs: Sequence[int | Fraction],
    solution: AffineSolution,
    *,
    width: int | None = None,
) -> AffineSolution:
    """Independently replay an affine particular/kernel or left separator."""

    matrix = _fraction_matrix(rows)
    values = tuple(Fraction(value) for value in rhs)
    _require(len(matrix) == len(values), "affine replay RHS length changed")
    column_count = (len(matrix[0]) if matrix else 0) if width is None else width
    _require(type(column_count) is int and column_count >= 0
             and all(len(row) == column_count for row in matrix),
             "affine replay width changed")
    rank = _rank(matrix, column_count)
    _require(type(solution) is AffineSolution and solution.rank == rank,
             "affine rank witness changed")
    _require(len(solution.pivots) == rank
             and solution.pivots == tuple(sorted(set(solution.pivots)))
             and all(0 <= pivot < column_count for pivot in solution.pivots),
             "affine pivots are malformed")
    if solution.particular is None:
        _require(not solution.kernel and solution.separator is not None,
                 "inconsistent system lacks its charged separator")
        separator = solution.separator
        _require(len(separator) == len(matrix),
                 "affine separator length changed")
        annihilator = tuple(
            sum((separator[row] * matrix[row][column]
                 for row in range(len(matrix))), Fraction(0))
            for column in range(column_count)
        )
        charge = sum((separator[row] * values[row]
                      for row in range(len(matrix))), Fraction(0))
        _require(not any(annihilator) and charge,
                 "affine separator does not replay lambda*A=0, lambda*b!=0")
        return solution

    _require(solution.separator is None
             and len(solution.particular) == column_count,
             "consistent affine solution has malformed particular data")
    _require(all(
        sum((coefficient * solution.particular[column]
             for column, coefficient in enumerate(row)), Fraction(0)) == value
        for row, value in zip(matrix, values)
    ), "affine particular point no longer satisfies its RHS")
    _require(len(solution.kernel) == column_count - rank
             and all(len(vector) == column_count for vector in solution.kernel)
             and _rank(solution.kernel, column_count) == len(solution.kernel),
             "affine kernel is not a complete independent basis")
    _require(all(
        sum((coefficient * vector[column]
             for column, coefficient in enumerate(row)), Fraction(0)) == 0
        for vector in solution.kernel for row in matrix
    ), "affine kernel vector does not annihilate the matrix")
    return solution


@dataclass(frozen=True, slots=True)
class AffineOccurrenceSystem:
    """Literal ``f=0`` equations and ``f=1`` localizations for one word."""

    occurrence_order: tuple[tuple[int, int, int], ...]
    equation_cells: tuple[int, ...]
    rows: tuple[tuple[Fraction, ...], ...]
    rhs: tuple[Fraction, ...]
    f1_cells: tuple[int, ...]
    flexible_multiplicities: tuple[int, ...]
    fixed_sums: tuple[Fraction, ...]
    target_coefficients: tuple[Fraction, ...]
    solution: AffineSolution

    def __post_init__(self) -> None:
        width = len(self.occurrence_order)
        _require(
            self.occurrence_order == tuple(sorted(set(self.occurrence_order)))
            and self.occurrence_order
            and all(len(item) == 3 and 0 <= item[0] < 91_125
                    and item[1] >= 0 and 0 <= item[2] < 729
                    for item in self.occurrence_order),
            "tagged occurrence reconstruction order is malformed",
        )
        _require(self.equation_cells == tuple(sorted(set(self.equation_cells)))
                 and len(self.equation_cells) == len(self.rows) == len(self.rhs),
                 "affine equation cells/rows/RHS disagree")
        _require(all(len(row) == width for row in self.rows),
                 "affine occurrence row width changed")
        _require(self.f1_cells == tuple(sorted(set(self.f1_cells))),
                 "f=1 localization cells are not canonical")
        _require(len(self.flexible_multiplicities) == 729
                 and len(self.fixed_sums) == 729
                 and len(self.target_coefficients) == 729,
                 "affine cell tables do not cover all 729 coordinates")
        _require(
            self.equation_cells
            == tuple(cell for cell, count in enumerate(self.flexible_multiplicities)
                     if count == 0)
            and self.f1_cells
            == tuple(cell for cell, count in enumerate(self.flexible_multiplicities)
                     if count == 1),
            "affine equations/localizations do not implement the absorption table",
        )
        verify_affine_solution(self.rows, self.rhs, self.solution, width=width)

    @property
    def localization_rows(self) -> tuple[tuple[Fraction, ...], ...]:
        by_cell: dict[int, list[int]] = {}
        for position, (_, _, cell) in enumerate(self.occurrence_order):
            by_cell.setdefault(cell, []).append(position)
        return tuple(tuple(
            Fraction(1) if position in by_cell.get(cell, ()) else Fraction(0)
            for position in range(len(self.occurrence_order))
        ) for cell in self.f1_cells)

    @property
    def localization_rhs(self) -> tuple[Fraction, ...]:
        return tuple(self.target_coefficients[cell] - self.fixed_sums[cell]
                     for cell in self.f1_cells)

    def evaluate(
        self, occurrence_vector: Sequence[int | Fraction]
    ) -> tuple[tuple[int, ...], tuple[int, ...]]:
        """Return failed equality cells and failed localization cells."""

        values = tuple(Fraction(value) for value in occurrence_vector)
        _require(len(values) == len(self.occurrence_order),
                 "occurrence vector has the wrong reconstruction width")
        equality_failures = tuple(
            cell for cell, row, rhs in zip(
                self.equation_cells, self.rows, self.rhs
            )
            if sum((coefficient * values[position]
                    for position, coefficient in enumerate(row)), Fraction(0))
            != rhs
        )
        localization_failures = tuple(
            cell for cell, row, rhs in zip(
                self.f1_cells, self.localization_rows, self.localization_rhs
            )
            if sum((coefficient * values[position]
                    for position, coefficient in enumerate(row)), Fraction(0))
            == rhs
        )
        return equality_failures, localization_failures


@dataclass(frozen=True, slots=True)
class CoreCoefficientProblem:
    """One strict fixed-anchor coefficient work item.

    The seven anchor and three seed terms are fixed.  ``nonlinear_indices``
    and ``flexible_indices`` are the canonical profile partition of the
    remaining thirteen goal-pinned terms.  Plan 9 uses the 6+7 partition;
    Plan 10 uses 7+6.  The literal compiler below is deliberately independent
    of that campaign-level grading.
    """

    word: tuple[int, ...]
    fixed: FixedKnownPoint
    nonlinear_indices: tuple[int, ...]
    flexible_indices: tuple[int, ...]
    charts: tuple[NormalizedTermChart, ...]
    affine: AffineOccurrenceSystem
    support_verified: bool

    def __post_init__(self) -> None:
        _canonical_columns(self.word, length=23, label="coefficient word")
        _canonical_columns(self.nonlinear_indices, label="nonlinear core")
        _canonical_columns(self.flexible_indices, label="flexible fringe")
        _require(
            self.nonlinear_indices
            and self.flexible_indices
            and len(self.nonlinear_indices) + len(self.flexible_indices)
            == COMPLETION_GOAL_COUNT,
            "coefficient completion must split thirteen terms into nonempty "
            "nonlinear and flexible parts",
        )
        fixed_indices = set(self.fixed.anchor_indices + self.fixed.seed_indices)
        _require(
            fixed_indices.isdisjoint(self.nonlinear_indices)
            and fixed_indices.isdisjoint(self.flexible_indices)
            and set(self.nonlinear_indices).isdisjoint(self.flexible_indices)
            and fixed_indices | set(self.nonlinear_indices) | set(self.flexible_indices)
            == set(self.word),
            "fixed/core/fringe columns do not partition the word",
        )
        _require(tuple(chart.column for chart in self.charts)
                 == self.nonlinear_indices,
                 "normalized charts do not cover the nonlinear core")
        _require(type(self.support_verified) is bool,
                 "support verification flag is malformed")

    @property
    def ratio_variables(self) -> tuple[RatioVariable, ...]:
        return tuple(variable for chart in self.charts for variable in chart.variables)

    @property
    def ratio_count(self) -> int:
        return sum(chart.ratio_count for chart in self.charts)

    @property
    def completion_partition(self) -> tuple[int, int]:
        """Return ``(nonlinear, flexible)`` without campaign assumptions."""

        return len(self.nonlinear_indices), len(self.flexible_indices)


def _known_cell_sums(terms: Mapping[int, RankOneTerm]) -> tuple[Fraction, ...]:
    sums = [Fraction(0)] * 729
    for term in terms.values():
        for cell, value in _term_occurrences(term).items():
            sums[cell] += value
    return tuple(sums)


def _compile_affine_system(
    fixed: FixedKnownPoint,
    charts: Sequence[NormalizedTermChart],
    flexible_indices: Sequence[int],
) -> AffineOccurrenceSystem:
    records = compile_columns()
    occurrences = tuple(sorted(
        (chart.column, item.local_ordinal, item.cell)
        for chart in charts for item in chart.occurrences
    ))
    by_cell: dict[int, list[int]] = {}
    for position, (_, _, cell) in enumerate(occurrences):
        by_cell.setdefault(cell, []).append(position)
    flexible_multiplicities = [0] * 729
    for index in flexible_indices:
        for cell in records[index].box_cells:
            flexible_multiplicities[cell] += 1
    fixed_sums = _known_cell_sums(fixed.term_map)
    _, _, target_mask, _ = raw_dictionary()
    targets = tuple(Fraction((target_mask >> cell) & 1) for cell in range(729))
    equation_cells = tuple(cell for cell, count in enumerate(flexible_multiplicities)
                           if count == 0)
    rows = []
    rhs = []
    width = len(occurrences)
    for cell in equation_cells:
        positions = set(by_cell.get(cell, ()))
        rows.append(tuple(Fraction(1) if position in positions else Fraction(0)
                          for position in range(width)))
        rhs.append(targets[cell] - fixed_sums[cell])
    f1_cells = tuple(cell for cell, count in enumerate(flexible_multiplicities)
                     if count == 1)
    row_tuple = tuple(rows)
    rhs_tuple = tuple(rhs)
    solution = solve_affine_system(row_tuple, rhs_tuple, width=width)
    return AffineOccurrenceSystem(
        occurrences,
        equation_cells,
        row_tuple,
        rhs_tuple,
        f1_cells,
        tuple(flexible_multiplicities),
        fixed_sums,
        targets,
        solution,
    )


def compile_coefficient_problem(
    seed_indices: Iterable[int],
    nonlinear_indices: Iterable[int],
    flexible_indices: Iterable[int],
    *,
    require_support: bool = True,
) -> CoreCoefficientProblem:
    """Compile one strict fixed-corner problem from literal columns.

    ``require_support=False`` exists only for negative/mutation controls.  No
    positive route will lift such a problem unless its full 729-bit syndrome
    independently equals the target anyway.
    """

    seeds = _canonicalize_columns(seed_indices, length=3, label="seed indices")
    nonlinear = _canonicalize_columns(nonlinear_indices,
                                      label="nonlinear core")
    flexible = _canonicalize_columns(flexible_indices,
                                     label="flexible fringe")
    _require(
        nonlinear
        and flexible
        and len(nonlinear) + len(flexible) == COMPLETION_GOAL_COUNT,
        "coefficient completion must split thirteen terms into nonempty "
        "nonlinear and flexible parts",
    )
    records = compile_columns()
    _require(all(records[index].goal_bucket == 1
                 and records[index].profile in NONLINEAR_PROFILES
                 and spatial_class(records[index]) == "margin"
                 for index in nonlinear),
             "nonlinear core contains a flexible, junction, or non-cover-one column")
    _require(all(records[index].goal_bucket == 1
                 and records[index].profile in FLEXIBLE_PROFILES
                 and spatial_class(records[index]) == "margin"
                 for index in flexible),
             "flexible fringe contains a nonlinear, junction, or non-cover-one column")
    goal_pins = tuple(records[index].goal_pins[0] for index in nonlinear + flexible)
    seed_goals = tuple(goal for index in seeds for goal in records[index].goal_pins)
    seed_boxes = tuple(set(records[index].box_cells) for index in seeds)
    _require(len(set(seed_goals)) == 6
             and all(seed_boxes[left].isdisjoint(seed_boxes[right])
                     for left in range(3) for right in range(left + 1, 3))
             and len(set(goal_pins)) == COMPLETION_GOAL_COUNT
             and set(goal_pins).isdisjoint(seed_goals),
             "seeds/completions do not form the strict disjoint "
             "seed-boundary plus thirteen-goal split")
    fixed = fixed_known_point(seeds)
    word = tuple(sorted(fixed.anchor_indices + seeds + nonlinear + flexible))
    _require(len(word) == 23, "coefficient word repeats a fixed or completion term")
    syndrome = 0
    for index in word:
        syndrome ^= records[index].expansion_mask
    _, _, target, _ = raw_dictionary()
    support_verified = syndrome == target
    if require_support:
        _require(support_verified,
                 "coefficient work requires a literal 729-bit GF(2) support hit")
    charts = tuple(normalized_term_chart(index) for index in nonlinear)
    _require(sum(chart.ratio_count for chart in charts)
             == 2 * len(charts)
             + sum(chart.profile == "222" for chart in charts)
             <= 3 * len(charts),
             "normalized nonlinear torus dimension changed")
    affine = _compile_affine_system(fixed, charts, flexible)
    result = CoreCoefficientProblem(
        word, fixed, nonlinear, flexible, charts, affine, support_verified
    )
    return verify_coefficient_problem(result)


def compile_word_coefficient_problem(
    seed_indices: Iterable[int],
    word: Iterable[int],
    *,
    require_support: bool = True,
) -> CoreCoefficientProblem:
    """Derive the canonical nonlinear/flexible partition of a concrete word."""

    selected = _canonicalize_columns(word, length=23, label="coefficient word")
    seeds = _canonicalize_columns(seed_indices, length=3, label="seed indices")
    anchor = fixed_anchor().indices
    _require(set(anchor + seeds) <= set(selected),
             "coefficient word omits a fixed anchor or seed column")
    records = compile_columns()
    completion = tuple(index for index in selected
                       if index not in set(anchor + seeds))
    nonlinear = tuple(index for index in completion
                      if records[index].profile in NONLINEAR_PROFILES)
    flexible = tuple(index for index in completion
                     if records[index].profile in FLEXIBLE_PROFILES)
    _require(
        nonlinear
        and flexible
        and len(nonlinear) + len(flexible) == COMPLETION_GOAL_COUNT,
        "word does not have a complete nonempty nonlinear/flexible "
        "partition of its thirteen completion terms",
    )
    result = compile_coefficient_problem(
        seeds, nonlinear, flexible, require_support=require_support
    )
    _require(result.word == selected,
             "derived coefficient partition changed the concrete word")
    return result


def verify_coefficient_problem(problem: CoreCoefficientProblem) -> CoreCoefficientProblem:
    """Rebuild literal occurrence equations and the affine RHS independently."""

    _require(type(problem) is CoreCoefficientProblem,
             "coefficient verifier requires the typed problem")
    rebuilt_fixed = fixed_known_point(problem.fixed.seed_indices)
    _require(rebuilt_fixed.anchor_indices == problem.fixed.anchor_indices,
             "fixed anchor identity changed")
    for index in rebuilt_fixed.term_map:
        _require(_term_occurrences(rebuilt_fixed.term_map[index])
                 == _term_occurrences(problem.fixed.term_map[index]),
                 "fixed anchor/seed coefficient point changed")
    rebuilt_charts = tuple(normalized_term_chart(index)
                           for index in problem.nonlinear_indices)
    rebuilt_affine = _compile_affine_system(
        rebuilt_fixed, rebuilt_charts, problem.flexible_indices
    )
    _require(rebuilt_affine == problem.affine,
             "stored affine occurrence projection differs from literal replay")
    records = compile_columns()
    syndrome = 0
    for index in problem.word:
        syndrome ^= records[index].expansion_mask
    _, _, target, _ = raw_dictionary()
    _require(problem.support_verified == (syndrome == target),
             "stored support status differs from full 729-bit replay")
    return problem


def normalized_terms(
    problem: CoreCoefficientProblem,
    ratios: Sequence[int | Fraction],
) -> Mapping[int, RankOneTerm]:
    """Reconstruct every nonlinear term from one concatenated ratio point."""

    values = tuple(Fraction(value) for value in ratios)
    _require(len(values) == problem.ratio_count and all(values),
             "global core ratio point has wrong arity or a zero coordinate")
    cursor = 0
    terms: dict[int, RankOneTerm] = {}
    for chart in problem.charts:
        local = values[cursor:cursor + chart.ratio_count]
        cursor += chart.ratio_count
        terms[chart.column] = chart.term(local)
    _require(cursor == len(values), "unused normalized core ratios")
    return MappingProxyType(terms)


@dataclass(frozen=True, slots=True)
class AbsorptionCheck:
    """Literal replay of the ``f=0/1/>=2`` residual table."""

    f0_failures: tuple[tuple[int, Fraction], ...]
    f1_failures: tuple[int, ...]
    core_occurrence_vector: tuple[Fraction, ...]

    @property
    def feasible(self) -> bool:
        return not self.f0_failures and not self.f1_failures


def absorption_check(
    problem: CoreCoefficientProblem,
    core_terms: Mapping[int, RankOneTerm],
) -> AbsorptionCheck:
    """Test a literal nonlinear point against every absorption condition."""

    supplied = dict(core_terms)
    _require(set(supplied) == set(problem.nonlinear_indices),
             "core point does not cover exactly the nonlinear columns")
    records = compile_columns()
    core_sums = [Fraction(0)] * 729
    tagged: dict[tuple[int, int], Fraction] = {}
    for index in problem.nonlinear_indices:
        term = supplied[index]
        _require(term.space.ring == Q
                 and _term_support_masks(term) == records[index].factor_support_masks,
                 "core point changed a literal support or coefficient ring")
        actual = _term_occurrences(term)
        chart = normalized_term_chart(index)
        _require(actual.get(chart.goal_cell) == 1,
                 "core point is outside the pinned-goal normalization")
        for occurrence in chart.occurrences:
            _require(occurrence.cell in actual,
                     "core point lost a declared occurrence")
            tagged[(index, occurrence.local_ordinal)] = actual[occurrence.cell]
            core_sums[occurrence.cell] += actual[occurrence.cell]

    occurrence_vector = tuple(
        tagged[(column, local)]
        for column, local, _ in problem.affine.occurrence_order
    )
    # Replay each affine equality directly, in addition to the residual table.
    for cell, row, rhs in zip(
        problem.affine.equation_cells, problem.affine.rows, problem.affine.rhs
    ):
        row_holds = (
            sum((coefficient * occurrence_vector[position]
                 for position, coefficient in enumerate(row)), Fraction(0))
            == rhs
        )
        residual_holds = (
            problem.affine.target_coefficients[cell]
            - problem.affine.fixed_sums[cell] - core_sums[cell] == 0
        )
        _require(row_holds == residual_holds,
                 "affine occurrence row differs from literal residual replay")

    f0_failures = []
    f1_failures = []
    for cell, count in enumerate(problem.affine.flexible_multiplicities):
        residual = (problem.affine.target_coefficients[cell]
                    - problem.affine.fixed_sums[cell] - core_sums[cell])
        if count == 0 and residual:
            f0_failures.append((cell, residual))
        elif count == 1 and not residual:
            f1_failures.append(cell)
    return AbsorptionCheck(
        tuple(f0_failures), tuple(f1_failures), occurrence_vector
    )


def lift_known_core(
    indices: Sequence[int],
    known_terms: Mapping[int, RankOneTerm],
) -> FlexibleLiftResult:
    """The sole positive exit: exact flexible lift plus independent 729 replay."""

    result = flexible_lift(indices, known_terms=known_terms)
    return verify_flexible_lift(
        result, requested_indices=tuple(indices), known_terms=known_terms
    )


@dataclass(frozen=True, slots=True)
class CoefficientProbeResult:
    """One scoped coefficient route; misses outside exact affine UNSAT are unknown."""

    route: str
    outcome: str
    reason: str | None
    core_terms: tuple[tuple[int, RankOneTerm], ...]
    lift: FlexibleLiftResult | None
    assignments_tested: int
    component_state_counts: tuple[int, ...] = ()
    grid_exhausted: bool = False

    def __post_init__(self) -> None:
        _require(self.route in {"all_one", "finite_sign", "rational_probe",
                                "affine_separator"},
                 "unknown coefficient route")
        _require(self.outcome in {"positive", "negative", "unknown"},
                 "unknown coefficient outcome")
        _require(type(self.assignments_tested) is int
                 and self.assignments_tested >= 0,
                 "coefficient assignment count is malformed")
        _require(
            type(self.core_terms) is tuple
            and tuple(column for column, _ in self.core_terms)
            == tuple(sorted(set(column for column, _ in self.core_terms)))
            and all(
                type(column) is int
                and 0 <= column < 91_125
                and type(term) is RankOneTerm
                for column, term in self.core_terms
            ),
            "coefficient core point is malformed or noncanonical",
        )
        if self.outcome == "positive":
            _require(self.route != "affine_separator" and self.reason is None
                     and self.lift is not None
                     and self.lift.equations_verified == 729
                     and len(self.lift.indices) == 23
                     and len(self.lift.known_indices)
                     == 10 + len(self.core_terms)
                     and len(self.lift.flexible_indices)
                     == COMPLETION_GOAL_COUNT - len(self.core_terms)
                     and set(column for column, _ in self.core_terms)
                     <= set(self.lift.known_indices),
                     "positive coefficient result lacks its 729-equation lift")
        elif self.outcome == "negative":
            _require(self.route == "affine_separator" and self.reason
                     and self.lift is None and not self.core_terms,
                     "only an exact affine separator may be negative here")
        else:
            _require(type(self.reason) is str and bool(self.reason)
                     and self.lift is None,
                     "unknown coefficient result needs a scoped reason")


def affine_separator_gate(problem: CoreCoefficientProblem) -> CoefficientProbeResult:
    """Return exact affine UNSAT, or unknown when the occurrence system passes."""

    if problem.affine.solution.consistent:
        return CoefficientProbeResult(
            "affine_separator", "unknown",
            "affine_occurrence_projection_consistent_rank_one_torus_unresolved",
            (), None, 0,
        )
    verify_affine_solution(
        problem.affine.rows, problem.affine.rhs, problem.affine.solution,
        width=len(problem.affine.occurrence_order),
    )
    return CoefficientProbeResult(
        "affine_separator", "negative",
        "charged_left_separator_proves_this_affine_occurrence_branch_empty",
        (), None, 0,
    )


def _positive_result(
    problem: CoreCoefficientProblem,
    route: str,
    core_terms: Mapping[int, RankOneTerm],
    assignments_tested: int,
    *,
    component_state_counts: tuple[int, ...] = (),
    grid_exhausted: bool = False,
) -> CoefficientProbeResult:
    _require(problem.support_verified,
             "a coefficient positive cannot bypass the 729-bit support gate")
    check = absorption_check(problem, core_terms)
    _require(check.feasible,
             "positive coefficient route does not satisfy the absorption table")
    known = dict(problem.fixed.term_map)
    known.update(core_terms)
    lift = lift_known_core(problem.word, known)
    return CoefficientProbeResult(
        route,
        "positive",
        None,
        tuple(sorted(core_terms.items())),
        lift,
        assignments_tested,
        component_state_counts,
        grid_exhausted,
    )


def all_one_gate(problem: CoreCoefficientProblem) -> CoefficientProbeResult:
    """Try the canonical +1 point on every normalized nonlinear factor."""

    core = normalized_terms(problem, (Fraction(1),) * problem.ratio_count)
    check = absorption_check(problem, core)
    if check.feasible and problem.support_verified:
        return _positive_result(problem, "all_one", core, 1)
    reason = (
        "support_not_verified_control_problem"
        if not problem.support_verified
        else "all_one_point_fails_exact_absorption_general_rational_unknown"
    )
    return CoefficientProbeResult(
        "all_one", "unknown", reason, tuple(sorted(core.items())), None, 1
    )


def nonlinear_components(problem: CoreCoefficientProblem) -> tuple[tuple[int, ...], ...]:
    """Connected components of nonlinear terms by shared physical cells."""

    records = compile_columns()
    remaining = set(problem.nonlinear_indices)
    output = []
    while remaining:
        start = min(remaining)
        component = {start}
        frontier = [start]
        remaining.remove(start)
        while frontier:
            current = frontier.pop()
            current_cells = set(records[current].box_cells)
            neighbours = tuple(index for index in remaining
                               if current_cells & set(records[index].box_cells))
            for neighbour in neighbours:
                remaining.remove(neighbour)
                component.add(neighbour)
                frontier.append(neighbour)
        output.append(tuple(sorted(component)))
    return tuple(sorted(output))


def _component_ratio_layout(
    problem: CoreCoefficientProblem, component: Sequence[int]
) -> tuple[tuple[NormalizedTermChart, int, int], ...]:
    chart_by_column = {chart.column: chart for chart in problem.charts}
    cursor = 0
    layout = []
    for column in component:
        chart = chart_by_column[column]
        layout.append((chart, cursor, cursor + chart.ratio_count))
        cursor += chart.ratio_count
    return tuple(layout)


def _component_assignment_feasible(
    problem: CoreCoefficientProblem,
    layout: Sequence[tuple[NormalizedTermChart, int, int]],
    values: Sequence[Fraction],
) -> bool:
    core_sums: dict[int, Fraction] = {}
    touched = set()
    for chart, start, stop in layout:
        for cell, value in chart.occurrence_values(values[start:stop]):
            core_sums[cell] = core_sums.get(cell, Fraction(0)) + value
            touched.add(cell)
    for cell in touched:
        residual = (problem.affine.target_coefficients[cell]
                    - problem.affine.fixed_sums[cell]
                    - core_sums.get(cell, Fraction(0)))
        count = problem.affine.flexible_multiplicities[cell]
        if count == 0 and residual:
            return False
        if count == 1 and not residual:
            return False
    return True


def finite_sign_gate(problem: CoreCoefficientProblem) -> CoefficientProbeResult:
    """Completely enumerate gauge-quotiented normalized factor-sign states."""

    # Cells touched by no nonlinear term are constant constraints and must be
    # checked once.  Component checks below then factor exactly by physical
    # overlap, not by a profile-only approximation.
    touched = {item.cell for chart in problem.charts for item in chart.occurrences}
    for cell, count in enumerate(problem.affine.flexible_multiplicities):
        if cell in touched:
            continue
        residual = (problem.affine.target_coefficients[cell]
                    - problem.affine.fixed_sums[cell])
        if (count == 0 and residual) or (count == 1 and not residual):
            return CoefficientProbeResult(
                "finite_sign", "unknown",
                "sign_slice_empty_general_rational_unknown",
                (), None, 0, (0,), True,
            )

    first_by_column: dict[int, tuple[Fraction, ...]] = {}
    counts = []
    tested = 0
    for component in nonlinear_components(problem):
        layout = _component_ratio_layout(problem, component)
        variable_count = sum(stop - start for _, start, stop in layout)
        accepted = 0
        first: tuple[Fraction, ...] | None = None
        for values in product(SIGN_RATIO_GRID, repeat=variable_count):
            tested += 1
            if _component_assignment_feasible(problem, layout, values):
                accepted += 1
                if first is None:
                    first = tuple(values)
        counts.append(accepted)
        if first is None:
            return CoefficientProbeResult(
                "finite_sign", "unknown",
                "sign_slice_empty_general_rational_unknown",
                (), None, tested, tuple(counts), True,
            )
        for chart, start, stop in layout:
            first_by_column[chart.column] = first[start:stop]

    core = {
        chart.column: chart.term(first_by_column[chart.column])
        for chart in problem.charts
    }
    check = absorption_check(problem, core)
    _require(check.feasible,
             "componentwise finite-sign witnesses do not combine globally")
    if not problem.support_verified:
        return CoefficientProbeResult(
            "finite_sign", "unknown", "support_not_verified_control_problem",
            tuple(sorted(core.items())), None, tested, tuple(counts), True,
        )
    return _positive_result(
        problem, "finite_sign", core, tested,
        component_state_counts=tuple(counts), grid_exhausted=True,
    )


def bounded_rational_probe(
    problem: CoreCoefficientProblem,
    *,
    maximum_assignments: int = 100_000,
) -> CoefficientProbeResult:
    """Search the frozen nonzero rational ratio grid with an honest cap.

    Even complete exhaustion of this finite grid is only ``unknown`` for the
    full rational torus.  The function does not accept a caller-supplied grid,
    so a persisted assignment count always refers to
    :data:`RATIONAL_RATIO_GRID`.
    """

    _require(type(maximum_assignments) is int and maximum_assignments > 0,
             "rational-probe cap must be a positive integer")
    total = len(RATIONAL_RATIO_GRID) ** problem.ratio_count
    tested = 0
    for values in product(RATIONAL_RATIO_GRID, repeat=problem.ratio_count):
        if tested == maximum_assignments:
            break
        tested += 1
        core = normalized_terms(problem, values)
        if absorption_check(problem, core).feasible:
            if not problem.support_verified:
                return CoefficientProbeResult(
                    "rational_probe", "unknown",
                    "support_not_verified_control_problem",
                    tuple(sorted(core.items())), None, tested,
                    grid_exhausted=tested == total,
                )
            return _positive_result(
                problem, "rational_probe", core, tested,
                grid_exhausted=tested == total,
            )
    exhausted = tested == total
    reason = (
        "predeclared_rational_grid_empty_general_rational_unknown"
        if exhausted
        else "rational_probe_cap_exhausted_general_rational_unknown"
    )
    return CoefficientProbeResult(
        "rational_probe", "unknown", reason, (), None, tested,
        grid_exhausted=exhausted,
    )


def _term_factor_data(term: RankOneTerm):
    return tuple(tuple((Fraction(value).numerator, Fraction(value).denominator)
                       for value in factor)
                 for factor in term.factors)


def build_attempt_record(
    problem: CoreCoefficientProblem,
    result: CoefficientProbeResult,
    *,
    manifest_id: str,
    support_result_id: str,
    root_sha256: str,
):
    """Bind a route to :class:`plan9_records.Plan9CoefficientAttempt`."""

    from plan9_records import Plan9CoefficientAttempt

    _require(not (result.route == "affine_separator"
                  and result.outcome != "negative"),
             "a consistent affine gate is not a persisted coefficient attempt")
    _require(
        problem.completion_partition
        == (PLAN9_NONLINEAR_COUNT, PLAN9_FLEXIBLE_COUNT),
        "Plan-9 coefficient records require the frozen 6+7 partition",
    )

    fixed_point = tuple(
        (index, _term_factor_data(term)) for index, term in problem.fixed.terms
    )
    core_point = tuple(
        (index, _term_factor_data(term)) for index, term in result.core_terms
    )
    affine = problem.affine

    def pair(value: Fraction) -> tuple[int, int]:
        rational = Fraction(value)
        return rational.numerator, rational.denominator

    return Plan9CoefficientAttempt(
        manifest_id,
        support_result_id,
        root_sha256,
        problem.word,
        tuple(sorted(problem.fixed.anchor_indices + problem.fixed.seed_indices)),
        problem.nonlinear_indices,
        problem.flexible_indices,
        fixed_point,
        core_point,
        affine.occurrence_order,
        tuple(tuple(pair(value) for value in row) for row in affine.rows),
        tuple(pair(value) for value in affine.rhs),
        (None if affine.solution.particular is None else
         tuple(pair(value) for value in affine.solution.particular)),
        tuple(tuple(pair(value) for value in vector)
              for vector in affine.solution.kernel),
        (None if affine.solution.separator is None else
         tuple(pair(value) for value in affine.solution.separator)),
        affine.f1_cells,
        result.route,
        result.outcome,
        None if result.lift is None else result.lift.lift_sha256,
        0 if result.lift is None else 729,
        result.reason,
    )


def run_plan10_coefficient_routes(
    problem: CoreCoefficientProblem,
    *,
    maximum_rational_assignments: int = 100_000,
    allow_unsupported_control: bool = False,
) -> tuple[CoefficientProbeResult, ...]:
    """Run the ordered Plan-10 7+6 route bundle on one literal word.

    A charged affine separator is already terminal for its stated occurrence
    branch.  Otherwise the all-one section, complete sign slice, and bounded
    exact rational probe are retained with their three-valued outcomes.  The
    unsupported escape hatch is only for deterministic controls; scientific
    attempts must enter through a replayed GF(2) support word.
    """

    _require(type(problem) is CoreCoefficientProblem
             and problem.completion_partition == (7, 6),
             "Plan-10 coefficient routing requires the frozen 7+6 partition")
    _require(type(allow_unsupported_control) is bool
             and (problem.support_verified or allow_unsupported_control),
             "Plan-10 coefficient routing requires a 729-bit support replay")
    _require(type(maximum_rational_assignments) is int
             and maximum_rational_assignments > 0,
             "Plan-10 rational-probe cap must be positive")
    affine = affine_separator_gate(problem)
    if affine.outcome == "negative":
        return (affine,)
    return (
        affine,
        all_one_gate(problem),
        finite_sign_gate(problem),
        bounded_rational_probe(
            problem, maximum_assignments=maximum_rational_assignments,
        ),
    )


def plan10_attempt_data(
    problem: CoreCoefficientProblem,
    results: Sequence[CoefficientProbeResult],
    *,
    manifest_id: str,
    support_witness_sha256: str,
    root_sha256: str,
    allow_unsupported_control: bool = False,
) -> dict[str, object]:
    """Return a compact, rebuildable Plan-10 coefficient-attempt record.

    The concrete word is the replay address.  Exact affine equations and
    factor points are rebuilt by :func:`verify_coefficient_problem`; hashes
    authenticate that address but never replace a 729-equation positive
    replay.  This intentionally avoids cloning the much larger Plan-9 record
    schema merely to change the completion partition from 6+7 to 7+6.
    """

    _require(type(problem) is CoreCoefficientProblem
             and problem.completion_partition == (7, 6),
             "Plan-10 attempt record requires a 7+6 coefficient problem")
    verify_coefficient_problem(problem)
    _require(type(allow_unsupported_control) is bool
             and (problem.support_verified or allow_unsupported_control),
             "scientific Plan-10 attempts require verified GF(2) support")
    for label, value in (
        ("manifest", manifest_id),
        ("support witness", support_witness_sha256),
        ("root", root_sha256),
    ):
        _require(type(value) is str and len(value) == 64
                 and all(character in "0123456789abcdef"
                         for character in value),
                 f"Plan-10 {label} digest is malformed")
    typed = tuple(results)
    _require(typed
             and all(type(result) is CoefficientProbeResult
                     for result in typed)
             and typed[0].route == "affine_separator",
             "Plan-10 coefficient route bundle is untyped or reordered")
    expected_routes = (
        ("affine_separator",)
        if typed[0].outcome == "negative"
        else ("affine_separator", "all_one", "finite_sign",
              "rational_probe")
    )
    _require(tuple(result.route for result in typed) == expected_routes,
             "Plan-10 coefficient route bundle is incomplete or reordered")
    positives = tuple(result for result in typed if result.outcome == "positive")
    _require(all(result.lift is not None
                 and result.lift.equations_verified == 729
                 for result in positives),
             "Plan-10 positive lacks its 729-equation lift")

    affine = problem.affine
    payload: dict[str, object] = {
        "schema": "plan10_coefficient_attempt_v1",
        "manifest_id": manifest_id,
        "support_witness_sha256": support_witness_sha256,
        "root_sha256": root_sha256,
        "word": list(problem.word),
        "nonlinear_indices": list(problem.nonlinear_indices),
        "flexible_indices": list(problem.flexible_indices),
        "completion_partition": [7, 6],
        "ratio_count": problem.ratio_count,
        "support_verified": problem.support_verified,
        "unsupported_control": not problem.support_verified,
        "affine": {
            "row_count": len(affine.rows),
            "column_count": len(affine.occurrence_order),
            "rank": affine.solution.rank,
            "consistent": affine.solution.consistent,
            "kernel_dimension": len(affine.solution.kernel),
            "f1_cell_count": len(affine.f1_cells),
            "separator_present": affine.solution.separator is not None,
        },
        "routes": [{
            "route": result.route,
            "outcome": result.outcome,
            "reason": result.reason,
            "assignments_tested": result.assignments_tested,
            "grid_exhausted": result.grid_exhausted,
            "lift_sha256": (
                None if result.lift is None else result.lift.lift_sha256
            ),
            "equations_verified": (
                0 if result.lift is None else result.lift.equations_verified
            ),
        } for result in typed],
        "general_rational_unsat_claimed": False,
    }
    payload["attempt_id"] = stable_digest(payload)
    return payload


__all__ = [
    "AbsorptionCheck", "AffineOccurrenceSystem", "AffineSolution",
    "COMPLETION_GOAL_COUNT",
    "CoefficientProbeResult", "CoreCoefficientError", "CoreCoefficientProblem",
    "FixedKnownPoint", "NONLINEAR_PROFILES", "NormalizedTermChart",
    "OccurrenceMonomial", "PLAN9_FLEXIBLE_COUNT", "PLAN9_NONLINEAR_COUNT",
    "RATIONAL_RATIO_GRID", "RatioVariable",
    "SIGN_RATIO_GRID", "absorption_check", "affine_separator_gate",
    "all_one_gate", "bounded_rational_probe", "build_attempt_record",
    "compile_coefficient_problem", "finite_sign_gate", "fixed_known_point",
    "compile_word_coefficient_problem", "lift_known_core",
    "nonlinear_components", "normalized_term_chart",
    "plan10_attempt_data", "run_plan10_coefficient_routes",
    "normalized_terms", "solve_affine_system", "verify_affine_solution",
    "verify_coefficient_problem",
]
