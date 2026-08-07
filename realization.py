"""Bounded chart-declared projective and Pluecker realization fingerprints.

These fingerprints are exact descriptors inside explicitly recorded coordinate
charts.  They are useful for bucketing and filtering candidates, but they are
not complete normal forms, global realization-stratum classifiers, or
equivalence witnesses.
"""

from __future__ import annotations

from collections.abc import Sequence as SequenceABC
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations
from math import comb
from typing import Sequence

from exact_linalg import BaseRing, Scalar, determinant, rank, transpose
from intrinsic import validate_ground_labels
from tensor_scheme import Decomposition


MAX_REALIZATION_GROUND_SIZE = 12
MAX_REALIZATION_FACTOR_DIMENSION = 81
MAX_REALIZATION_PROJECTIVE_CELLS = 10_000
MAX_REALIZATION_PLUCKER_COORDINATES = 5_000
MAX_REALIZATION_MINOR_WORK = 1_000_000

PROJECTIVE_SCOPE = "labeled_declared_nonvanishing_coordinate_chart_filter_only"
PLUCKER_SCOPE = "normalized_projective_chart_Pluecker_filter_only"


class RealizationError(ValueError):
    """A realization chart/fingerprint is malformed, unsupported, or too large."""


def _bounded_sequence(
    value: object,
    label: str,
    *,
    maximum_length: int,
    exact_length: int | None = None,
    minimum_length: int = 0,
) -> SequenceABC[object]:
    """Validate concrete, non-text sequence shape before materialization."""

    if isinstance(value, (str, bytes)) or not isinstance(value, SequenceABC):
        raise RealizationError(f"{label} must be a concrete non-text sequence")
    try:
        size = len(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise RealizationError(f"{label} has no bounded length") from exc
    if size < minimum_length or size > maximum_length:
        raise RealizationError(f"{label} length is outside its hard bound")
    if exact_length is not None and size != exact_length:
        raise RealizationError(f"{label} has the wrong length")
    return value


def _scalar_data(value: Scalar) -> object:
    fraction = Fraction(value)
    if fraction.denominator == 1:
        return fraction.numerator
    return {"numerator": fraction.numerator, "denominator": fraction.denominator}


def realization_resource_preflight(
    factor_dimensions: Sequence[int],
    ground_size: int,
) -> dict[str, int]:
    """Bound projective cells and worst-case maximal-minor enumeration."""

    bounded_dimensions = _bounded_sequence(
        factor_dimensions,
        "realization factor dimensions",
        maximum_length=3,
        exact_length=3,
    )
    dimensions = tuple(bounded_dimensions)
    if (len(dimensions) != 3
            or any(not isinstance(value, int) or isinstance(value, bool) or value <= 0
                   for value in dimensions)):
        raise RealizationError("realization fingerprints require three positive dimensions")
    if (not isinstance(ground_size, int) or isinstance(ground_size, bool)
            or ground_size < 0):
        raise RealizationError("realization ground size must be nonnegative")
    if ground_size > MAX_REALIZATION_GROUND_SIZE:
        raise RealizationError(
            "realization ground size exceeds the hard library ceiling "
            f"{MAX_REALIZATION_GROUND_SIZE}"
        )
    if any(value > MAX_REALIZATION_FACTOR_DIMENSION for value in dimensions):
        raise RealizationError(
            "realization factor dimension exceeds the hard library ceiling "
            f"{MAX_REALIZATION_FACTOR_DIMENSION}"
        )
    projective_cells = ground_size * sum(dimensions)
    if projective_cells > MAX_REALIZATION_PROJECTIVE_CELLS:
        raise RealizationError("projective chart allocation exceeds its hard ceiling")
    maximum_rank = min(max(dimensions), ground_size)
    maximum_subset_count = (
        comb(ground_size, ground_size // 2) if ground_size else 1
    )
    plucker_coordinates = len(dimensions) * maximum_subset_count
    if plucker_coordinates > MAX_REALIZATION_PLUCKER_COORDINATES:
        raise RealizationError("Pluecker coordinate count exceeds its hard ceiling")
    minor_work = plucker_coordinates * max(1, maximum_rank ** 3)
    if minor_work > MAX_REALIZATION_MINOR_WORK:
        raise RealizationError("Pluecker minor work exceeds its hard ceiling")
    return {
        "ground_size": ground_size,
        "ground_size_ceiling": MAX_REALIZATION_GROUND_SIZE,
        "maximum_factor_dimension": max(dimensions),
        "factor_dimension_ceiling": MAX_REALIZATION_FACTOR_DIMENSION,
        "projective_cells": projective_cells,
        "projective_cell_ceiling": MAX_REALIZATION_PROJECTIVE_CELLS,
        "worst_case_Pluecker_coordinates": plucker_coordinates,
        "Pluecker_coordinate_ceiling": MAX_REALIZATION_PLUCKER_COORDINATES,
        "worst_case_minor_work": minor_work,
        "minor_work_ceiling": MAX_REALIZATION_MINOR_WORK,
    }


def _require_field(ring: BaseRing) -> None:
    if not isinstance(ring, BaseRing) or ring.kind not in {"Q", "GF"}:
        raise RealizationError(
            "projective normalization requires Q or GF(p); integral data must base-change to Q"
        )


@dataclass(frozen=True)
class ProjectiveChart:
    coefficient_field: BaseRing
    ground_labels: tuple[str, ...]
    factor_basis_labels: tuple[tuple[str, ...], tuple[str, ...], tuple[str, ...]]
    pivot_coordinates: tuple[tuple[int, int, int], ...]
    selection_rule: str

    def __post_init__(self) -> None:
        _require_field(self.coefficient_field)
        ground_source = _bounded_sequence(
            self.ground_labels,
            "projective ground labels",
            maximum_length=MAX_REALIZATION_GROUND_SIZE,
        )
        basis_source = _bounded_sequence(
            self.factor_basis_labels,
            "projective factor bases",
            maximum_length=3,
            exact_length=3,
        )
        bounded_bases = tuple(
            _bounded_sequence(
                labels,
                f"projective factor basis {factor}",
                maximum_length=MAX_REALIZATION_FACTOR_DIMENSION,
                minimum_length=1,
            )
            for factor, labels in enumerate(basis_source)
        )
        pivot_source = _bounded_sequence(
            self.pivot_coordinates,
            "projective pivot rows",
            maximum_length=MAX_REALIZATION_GROUND_SIZE,
            exact_length=len(ground_source),
        )
        bounded_pivots = tuple(
            _bounded_sequence(
                row,
                f"projective pivot row {index}",
                maximum_length=3,
                exact_length=3,
            )
            for index, row in enumerate(pivot_source)
        )
        raw_ground = tuple(ground_source)
        raw_bases = tuple(tuple(labels) for labels in bounded_bases)
        raw_pivots = tuple(tuple(row) for row in bounded_pivots)
        try:
            ground = validate_ground_labels(raw_ground, len(raw_ground))
            bases = tuple(validate_ground_labels(labels, len(labels)) for labels in raw_bases)
        except ValueError as exc:
            raise RealizationError(str(exc)) from exc
        realization_resource_preflight(tuple(len(labels) for labels in bases), len(ground))
        if (len(raw_pivots) != len(ground)
                or any(len(row) != 3 for row in raw_pivots)
                or any(not isinstance(pivot, int) or isinstance(pivot, bool)
                       or not 0 <= pivot < len(bases[factor])
                       for row in raw_pivots
                       for factor, pivot in enumerate(row))):
            raise RealizationError("projective chart pivots are malformed")
        if not isinstance(self.selection_rule, str) or not self.selection_rule.strip():
            raise RealizationError("projective chart selection rule must be nonempty")
        object.__setattr__(self, "ground_labels", ground)
        object.__setattr__(self, "factor_basis_labels", bases)
        object.__setattr__(self, "pivot_coordinates", raw_pivots)

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "declared_projective_coordinate_chart",
            "coefficient_field": self.coefficient_field.label,
            "ground_labels": list(self.ground_labels),
            "factor_basis_labels": [list(labels) for labels in self.factor_basis_labels],
            "pivot_coordinates": [list(row) for row in self.pivot_coordinates],
            "selection_rule": self.selection_rule,
            "scope": PROJECTIVE_SCOPE,
            "chart_only": True,
        }


def declared_projective_chart(
    decomposition: Decomposition,
    *,
    ground_labels: Sequence[str] | None = None,
    pivot_coordinates: Sequence[Sequence[int]] | None = None,
) -> ProjectiveChart:
    if not isinstance(decomposition, Decomposition):
        raise RealizationError("projective chart declaration requires a Decomposition")
    ring = decomposition.space.ring
    _require_field(ring)
    dimensions = decomposition.space.dimensions
    realization_resource_preflight(dimensions, decomposition.slot_count)
    if ground_labels is not None:
        _bounded_sequence(
            ground_labels,
            "declared projective ground labels",
            maximum_length=MAX_REALIZATION_GROUND_SIZE,
            exact_length=decomposition.slot_count,
        )
    try:
        labels = validate_ground_labels(ground_labels, decomposition.slot_count)
    except ValueError as exc:
        raise RealizationError(str(exc)) from exc
    if len(dimensions) != 3:
        raise RealizationError("projective chart requires a three-factor decomposition")
    if pivot_coordinates is None:
        pivots = []
        for term in decomposition.terms:
            row = []
            for factor in term.factors:
                pivot = next((index for index, value in enumerate(factor)
                              if not ring.is_zero(value)), None)
                if pivot is None:
                    raise RealizationError(
                        "projective chart is undefined on a zero factor"
                    )
                row.append(pivot)
            pivots.append(tuple(row))
        selection_rule = "first_nonzero_in_the_declared_factor_basis"
    else:
        pivot_source = _bounded_sequence(
            pivot_coordinates,
            "declared projective pivot rows",
            maximum_length=MAX_REALIZATION_GROUND_SIZE,
            exact_length=decomposition.slot_count,
        )
        pivots = [tuple(_bounded_sequence(
            row,
            f"declared projective pivot row {index}",
            maximum_length=3,
            exact_length=3,
        )) for index, row in enumerate(pivot_source)]
        selection_rule = "caller_supplied_nonvanishing_pivots"
    chart = ProjectiveChart(
        ring,
        labels,
        tuple(factor.basis for factor in decomposition.space.factors),  # type: ignore[arg-type]
        tuple(pivots),  # type: ignore[arg-type]
        selection_rule,
    )
    for term, row in zip(decomposition.terms, chart.pivot_coordinates):
        if any(ring.is_zero(term.factors[factor][pivot])
               for factor, pivot in enumerate(row)):
            raise RealizationError("declared projective pivot vanishes on the source")
    return chart


def _require_projective_source_chart(
    decomposition: Decomposition,
    chart: ProjectiveChart,
) -> None:
    if not isinstance(decomposition, Decomposition) \
            or not isinstance(chart, ProjectiveChart):
        raise RealizationError("projective data requires a typed source/chart")
    if decomposition.space.ring != chart.coefficient_field:
        raise RealizationError("projective chart field disagrees with its source")
    if tuple(factor.basis for factor in decomposition.space.factors) \
            != chart.factor_basis_labels:
        raise RealizationError("projective chart basis disagrees with its source")
    if decomposition.slot_count != len(chart.ground_labels):
        raise RealizationError("projective chart ground size disagrees with its source")


def _normalized_projective_rows(
    decomposition: Decomposition,
    chart: ProjectiveChart,
) -> tuple[tuple[tuple[Scalar, ...], tuple[Scalar, ...], tuple[Scalar, ...]], ...]:
    _require_projective_source_chart(decomposition, chart)
    ring = decomposition.space.ring
    output = []
    for term, pivots in zip(decomposition.terms, chart.pivot_coordinates):
        factors = []
        for factor_index, (factor, pivot) in enumerate(zip(term.factors, pivots)):
            pivot_value = factor[pivot]
            if ring.is_zero(pivot_value):
                raise RealizationError(
                    f"declared projective pivot vanishes in factor {factor_index}"
                )
            inverse = ring.inverse(pivot_value)
            factors.append(tuple(ring.mul(inverse, value) for value in factor))
        output.append(tuple(factors))
    return tuple(output)  # type: ignore[return-value]


@dataclass(frozen=True)
class ProjectiveFingerprint:
    source: Decomposition
    chart: ProjectiveChart
    normalized_rows: tuple[
        tuple[tuple[Scalar, ...], tuple[Scalar, ...], tuple[Scalar, ...]], ...
    ]

    def __post_init__(self) -> None:
        _require_projective_source_chart(self.source, self.chart)
        expected = _normalized_projective_rows(self.source, self.chart)
        ring = self.source.space.ring
        row_source = _bounded_sequence(
            self.normalized_rows,
            "projective fingerprint rows",
            maximum_length=MAX_REALIZATION_GROUND_SIZE,
            exact_length=self.source.slot_count,
        )
        try:
            rows = tuple(
                tuple(
                    tuple(ring.coerce(value) for value in _bounded_sequence(
                        factor,
                        f"projective fingerprint term {term_index} factor {factor_index}",
                        maximum_length=MAX_REALIZATION_FACTOR_DIMENSION,
                        exact_length=self.source.space.dimensions[factor_index],
                    ))
                    for factor_index, factor in enumerate(_bounded_sequence(
                        term,
                        f"projective fingerprint term {term_index}",
                        maximum_length=3,
                        exact_length=3,
                    ))
                )
                for term_index, term in enumerate(row_source)
            )
        except (TypeError, ValueError) as exc:
            raise RealizationError("projective fingerprint rows are malformed") from exc
        if rows != expected:
            raise RealizationError("projective fingerprint does not match its declared chart")
        object.__setattr__(self, "normalized_rows", rows)

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "projective_realization_fingerprint",
            "scope": PROJECTIVE_SCOPE,
            "chart": self.chart.to_data(),
            "normalized_rows": [
                [[_scalar_data(value) for value in factor] for factor in term]
                for term in self.normalized_rows
            ],
            "filter_only": True,
            "complete_normal_form": False,
            "ambient_basis_change_invariant": False,
            "term_gauge_invariant_while_pivots_remain_nonzero": True,
            "global_realization_classifier": False,
            "rational_equivalence_witness": False,
        }


def projective_fingerprint(
    decomposition: Decomposition,
    chart: ProjectiveChart | None = None,
    *,
    ground_labels: Sequence[str] | None = None,
) -> ProjectiveFingerprint:
    if not isinstance(decomposition, Decomposition):
        raise RealizationError("projective fingerprint requires a Decomposition")
    _require_field(decomposition.space.ring)
    realization_resource_preflight(
        decomposition.space.dimensions, decomposition.slot_count
    )
    declared = (declared_projective_chart(decomposition, ground_labels=ground_labels)
                if chart is None else chart)
    return ProjectiveFingerprint(
        decomposition, declared, _normalized_projective_rows(decomposition, declared)
    )


def _coordinate_rows(
    projective: ProjectiveFingerprint,
    factor_index: int,
) -> tuple[tuple[Scalar, ...], ...]:
    vectors = tuple(term[factor_index] for term in projective.normalized_rows)
    return tuple(tuple(row) for row in transpose(vectors))


def _independent_coordinate_rows(
    rows: Sequence[Sequence[Scalar]],
    factor_rank: int,
    ring: BaseRing,
) -> tuple[int, ...]:
    selected: list[int] = []
    selected_rows: list[Sequence[Scalar]] = []
    for index, row in enumerate(rows):
        if rank(selected_rows + [row], ring) > len(selected_rows):
            selected.append(index)
            selected_rows.append(row)
            if len(selected) == factor_rank:
                break
    if len(selected) != factor_rank:
        raise RealizationError("failed to choose an independent ambient coordinate basis")
    return tuple(selected)


@dataclass(frozen=True)
class PluckerChart:
    ground_size: int
    factor_ranks: tuple[int, int, int]
    ambient_coordinate_rows: tuple[tuple[int, ...], tuple[int, ...], tuple[int, ...]]
    reference_ground_subsets: tuple[tuple[int, ...], tuple[int, ...], tuple[int, ...]]

    def __post_init__(self) -> None:
        if (not isinstance(self.ground_size, int) or isinstance(self.ground_size, bool)
                or not 0 <= self.ground_size <= MAX_REALIZATION_GROUND_SIZE):
            raise RealizationError("Pluecker chart ground size is invalid")
        rank_source = _bounded_sequence(
            self.factor_ranks,
            "Pluecker factor ranks",
            maximum_length=3,
            exact_length=3,
        )
        ambient_source = _bounded_sequence(
            self.ambient_coordinate_rows,
            "Pluecker ambient-row families",
            maximum_length=3,
            exact_length=3,
        )
        reference_source = _bounded_sequence(
            self.reference_ground_subsets,
            "Pluecker reference subsets",
            maximum_length=3,
            exact_length=3,
        )
        ranks = tuple(rank_source)
        if any(not isinstance(value, int) or isinstance(value, bool)
               or not 0 <= value <= self.ground_size for value in ranks):
            raise RealizationError("Pluecker chart ranks are malformed")
        bounded_ambient = tuple(
            _bounded_sequence(
                row,
                f"Pluecker ambient rows for factor {factor}",
                maximum_length=self.ground_size,
                exact_length=ranks[factor],  # type: ignore[arg-type]
            )
            for factor, row in enumerate(ambient_source)
        )
        bounded_references = tuple(
            _bounded_sequence(
                row,
                f"Pluecker reference subset for factor {factor}",
                maximum_length=self.ground_size,
                exact_length=ranks[factor],  # type: ignore[arg-type]
            )
            for factor, row in enumerate(reference_source)
        )
        ambient = tuple(tuple(row) for row in bounded_ambient)
        references = tuple(tuple(row) for row in bounded_references)
        for factor_rank, coordinate_rows, reference in zip(ranks, ambient, references):
            if (tuple(sorted(set(coordinate_rows))) != coordinate_rows
                    or tuple(sorted(set(reference))) != reference
                    or any(not isinstance(value, int) or isinstance(value, bool)
                           or value < 0 for value in coordinate_rows)
                    or any(not 0 <= value < self.ground_size for value in reference)):
                raise RealizationError("Pluecker chart basis/reference data is malformed")
        object.__setattr__(self, "factor_ranks", ranks)
        object.__setattr__(self, "ambient_coordinate_rows", ambient)
        object.__setattr__(self, "reference_ground_subsets", references)

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "declared_affine_Pluecker_chart",
            "ground_size": self.ground_size,
            "factor_ranks": list(self.factor_ranks),
            "ambient_coordinate_rows": [list(row) for row in self.ambient_coordinate_rows],
            "reference_ground_subsets": [list(row) for row in self.reference_ground_subsets],
            "normalization": "the declared reference minor equals one",
            "scope": PLUCKER_SCOPE,
        }


def declared_plucker_chart(projective: ProjectiveFingerprint) -> PluckerChart:
    if not isinstance(projective, ProjectiveFingerprint):
        raise RealizationError("Pluecker chart declaration requires projective data")
    ring = projective.source.space.ring
    ground_size = projective.source.slot_count
    realization_resource_preflight(projective.source.space.dimensions, ground_size)
    ranks = []
    ambient_rows = []
    references = []
    for factor in range(3):
        coordinate_rows = _coordinate_rows(projective, factor)
        factor_rank = rank(coordinate_rows, ring)
        selected = _independent_coordinate_rows(coordinate_rows, factor_rank, ring)
        reduced_rows = tuple(coordinate_rows[index] for index in selected)
        reference = next((subset for subset in combinations(range(ground_size), factor_rank)
                          if not ring.is_zero(determinant(
                              tuple(tuple(row[column] for column in subset)
                                    for row in reduced_rows), ring
                          ))), None)
        if reference is None:
            raise RealizationError("no nonzero Pluecker reference minor exists")
        ranks.append(factor_rank)
        ambient_rows.append(selected)
        references.append(tuple(reference))
    return PluckerChart(
        ground_size,
        tuple(ranks),  # type: ignore[arg-type]
        tuple(ambient_rows),  # type: ignore[arg-type]
        tuple(references),  # type: ignore[arg-type]
    )


def _plucker_coordinates(
    projective: ProjectiveFingerprint,
    chart: PluckerChart,
) -> tuple[tuple[tuple[tuple[int, ...], Scalar], ...], ...]:
    if not isinstance(projective, ProjectiveFingerprint) \
            or not isinstance(chart, PluckerChart):
        raise RealizationError("Pluecker coordinates require typed projective/chart data")
    ring = projective.source.space.ring
    if chart.ground_size != projective.source.slot_count:
        raise RealizationError("Pluecker chart ground size disagrees with projective data")
    output = []
    for factor in range(3):
        coordinate_rows = _coordinate_rows(projective, factor)
        selected = chart.ambient_coordinate_rows[factor]
        if any(not 0 <= row < len(coordinate_rows) for row in selected):
            raise RealizationError("Pluecker ambient coordinate row is out of range")
        reduced = tuple(coordinate_rows[row] for row in selected)
        factor_rank = chart.factor_ranks[factor]
        if rank(coordinate_rows, ring) != factor_rank:
            raise RealizationError(
                "declared Pluecker rank disagrees with the projective configuration"
            )
        if rank(reduced, ring) != factor_rank:
            raise RealizationError(
                "declared Pluecker ambient coordinate rows are not independent"
            )
        values = []
        for subset in combinations(range(chart.ground_size), factor_rank):
            minor = determinant(
                tuple(tuple(row[column] for column in subset) for row in reduced), ring
            )
            values.append((tuple(subset), minor))
        value_map = dict(values)
        reference = chart.reference_ground_subsets[factor]
        if reference not in value_map or ring.is_zero(value_map[reference]):
            raise RealizationError("declared Pluecker reference minor vanishes")
        inverse = ring.inverse(value_map[reference])
        output.append(tuple(
            (subset, ring.mul(inverse, value)) for subset, value in values
        ))
    return tuple(output)


@dataclass(frozen=True)
class PluckerFingerprint:
    projective: ProjectiveFingerprint
    chart: PluckerChart
    coordinates: tuple[tuple[tuple[tuple[int, ...], Scalar], ...], ...]

    def __post_init__(self) -> None:
        if not isinstance(self.projective, ProjectiveFingerprint) \
                or not isinstance(self.chart, PluckerChart):
            raise RealizationError("Pluecker fingerprint requires typed projective/chart data")
        expected = _plucker_coordinates(self.projective, self.chart)
        ring = self.projective.source.space.ring
        coordinate_source = _bounded_sequence(
            self.coordinates,
            "Pluecker fingerprint factor coordinates",
            maximum_length=3,
            exact_length=3,
        )
        try:
            coordinates = []
            for factor_index, factor in enumerate(coordinate_source):
                factor_source = _bounded_sequence(
                    factor,
                    f"Pluecker coordinates for factor {factor_index}",
                    maximum_length=MAX_REALIZATION_PLUCKER_COORDINATES,
                    exact_length=len(expected[factor_index]),
                )
                normalized_factor = []
                for coordinate_index, entry in enumerate(factor_source):
                    pair = _bounded_sequence(
                        entry,
                        (f"Pluecker coordinate pair {factor_index}/"
                         f"{coordinate_index}"),
                        maximum_length=2,
                        exact_length=2,
                    )
                    subset = tuple(_bounded_sequence(
                        pair[0],
                        (f"Pluecker coordinate subset {factor_index}/"
                         f"{coordinate_index}"),
                        maximum_length=self.chart.ground_size,
                        exact_length=self.chart.factor_ranks[factor_index],
                    ))
                    normalized_factor.append((subset, ring.coerce(pair[1])))
                coordinates.append(tuple(normalized_factor))
            normalized_coordinates = tuple(coordinates)
        except (TypeError, ValueError) as exc:
            raise RealizationError("Pluecker fingerprint coordinates are malformed") from exc
        if normalized_coordinates != expected:
            raise RealizationError("Pluecker fingerprint disagrees with its declared chart")
        object.__setattr__(self, "coordinates", normalized_coordinates)

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "affine_Pluecker_fingerprint",
            "scope": PLUCKER_SCOPE,
            "projective_chart": self.projective.chart.to_data(),
            "Pluecker_chart": self.chart.to_data(),
            "coordinates": [
                [{"ground_subset": list(subset), "value": _scalar_data(value)}
                 for subset, value in factor]
                for factor in self.coordinates
            ],
            "filter_only": True,
            "complete_normal_form": False,
            "global_realization_classifier": False,
            "rational_equivalence_witness": False,
        }


def plucker_fingerprint(
    projective: ProjectiveFingerprint,
    chart: PluckerChart | None = None,
) -> PluckerFingerprint:
    if not isinstance(projective, ProjectiveFingerprint):
        raise RealizationError("Pluecker fingerprint requires projective data")
    realization_resource_preflight(
        projective.source.space.dimensions, projective.source.slot_count
    )
    declared = declared_plucker_chart(projective) if chart is None else chart
    return PluckerFingerprint(
        projective, declared, _plucker_coordinates(projective, declared)
    )


@dataclass(frozen=True)
class RealizationFingerprint:
    projective: ProjectiveFingerprint
    plucker: PluckerFingerprint

    def __post_init__(self) -> None:
        if (not isinstance(self.projective, ProjectiveFingerprint)
                or not isinstance(self.plucker, PluckerFingerprint)
                or self.plucker.projective != self.projective):
            raise RealizationError("realization fingerprint components disagree")

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "scoped_realization_filter_fingerprint",
            "projective": self.projective.to_data(),
            "Pluecker": self.plucker.to_data(),
            "filter_only": True,
            "complete_normal_form": False,
            "canonical_chart": False,
            "global_realization_strata_classified": False,
            "rational_equivalence_witness": False,
            "research_boundaries": [
                "canonical sparse charts OPEN",
                "global realization strata OPEN",
                "rational normal forms OPEN",
            ],
        }


def realization_fingerprint(
    decomposition: Decomposition,
    *,
    ground_labels: Sequence[str] | None = None,
) -> RealizationFingerprint:
    projective = projective_fingerprint(decomposition, ground_labels=ground_labels)
    return RealizationFingerprint(projective, plucker_fingerprint(projective))


def same_declared_chart_fingerprint(
    left: RealizationFingerprint,
    right: RealizationFingerprint,
) -> bool:
    """Compare only fingerprints written in exactly the same declared charts."""

    if not isinstance(left, RealizationFingerprint) \
            or not isinstance(right, RealizationFingerprint):
        raise RealizationError("fingerprint comparison requires typed data")
    if left.projective.chart != right.projective.chart \
            or left.plucker.chart != right.plucker.chart:
        raise RealizationError("realization filters use different declared charts")
    return (left.projective.normalized_rows == right.projective.normalized_rows
            and left.plucker.coordinates == right.plucker.coordinates)


__all__ = [
    "MAX_REALIZATION_FACTOR_DIMENSION", "MAX_REALIZATION_GROUND_SIZE",
    "MAX_REALIZATION_MINOR_WORK", "MAX_REALIZATION_PLUCKER_COORDINATES",
    "MAX_REALIZATION_PROJECTIVE_CELLS", "PLUCKER_SCOPE", "PROJECTIVE_SCOPE",
    "PluckerChart", "PluckerFingerprint", "ProjectiveChart",
    "ProjectiveFingerprint", "RealizationError", "RealizationFingerprint",
    "declared_plucker_chart", "declared_projective_chart",
    "plucker_fingerprint", "projective_fingerprint", "realization_fingerprint",
    "realization_resource_preflight", "same_declared_chart_fingerprint",
]
