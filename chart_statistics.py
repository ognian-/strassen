"""Representative-level support diagnostics, explicitly marked chart-only.

None of the quantities in this module is an algorithm invariant under the full
sandwich action.  The separate API and the mandatory ``chart_only=True`` field
make that limitation machine-visible to report consumers.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from math import log
from typing import Sequence

from exact_linalg import Scalar, Z, determinant
from intrinsic import IntrinsicError, validate_ground_labels
from tensor_scheme import Decomposition


MAX_CHART_EXPANSION_PRODUCTS = 1_000_000
MAX_CHART_GROUND_SIZE = 256
MAX_CHART_PAIR_WORK = 65_536


class ChartStatisticsError(ValueError):
    """A chart diagnostic is unsupported or exceeds its explicit bound."""


def chart_resource_preflight(slot_count: int) -> dict[str, int]:
    """Enforce chart ground and quadratic pair-work ceilings before expansion."""

    if (not isinstance(slot_count, int) or isinstance(slot_count, bool)
            or slot_count < 0):
        raise ChartStatisticsError("chart slot count must be a nonnegative integer")
    if slot_count > MAX_CHART_GROUND_SIZE:
        raise ChartStatisticsError(
            "chart ground size exceeds the hard library ceiling "
            f"{MAX_CHART_GROUND_SIZE}"
        )
    pair_work = slot_count * slot_count
    if pair_work > MAX_CHART_PAIR_WORK:
        raise ChartStatisticsError(
            "chart quadratic pair work exceeds the hard library ceiling "
            f"{MAX_CHART_PAIR_WORK}"
        )
    return {
        "ground_size": slot_count,
        "ground_size_ceiling": MAX_CHART_GROUND_SIZE,
        "pair_work": pair_work,
        "pair_work_ceiling": MAX_CHART_PAIR_WORK,
        "expansion_product_ceiling": MAX_CHART_EXPANSION_PRODUCTS,
    }


def _scalar_data(value: Scalar) -> object:
    fraction = Fraction(value)
    if fraction.denominator == 1:
        return fraction.numerator
    return {"numerator": fraction.numerator, "denominator": fraction.denominator}


@dataclass(frozen=True)
class SupportType:
    ground_label: str
    factor_support_labels: tuple[tuple[str, ...], ...]
    factor_support_sizes: tuple[int, ...]
    expanded_support_size: int

    def __post_init__(self) -> None:
        try:
            ground_label = validate_ground_labels((self.ground_label,), 1)[0]
        except IntrinsicError as exc:
            raise ChartStatisticsError(str(exc)) from exc
        try:
            raw_factor_labels = tuple(self.factor_support_labels)
            factor_sizes = tuple(self.factor_support_sizes)
        except TypeError as exc:
            raise ChartStatisticsError("support-type fields must be sequences") from exc
        if any(isinstance(labels, (str, bytes)) for labels in raw_factor_labels):
            raise ChartStatisticsError("factor supports must be sequences of labels")
        factor_labels = tuple(tuple(labels) for labels in raw_factor_labels)
        if not factor_labels:
            raise ChartStatisticsError("support type requires at least one factor")
        try:
            factor_labels = tuple(validate_ground_labels(labels, len(labels))
                                  for labels in factor_labels)
        except IntrinsicError as exc:
            raise ChartStatisticsError(str(exc)) from exc
        if (len(factor_sizes) != len(factor_labels)
                or any(not isinstance(size, int) or isinstance(size, bool) or size < 0
                       for size in factor_sizes)
                or factor_sizes != tuple(len(labels) for labels in factor_labels)):
            raise ChartStatisticsError("support sizes disagree with support labels")
        product_size = 1
        for size in factor_sizes:
            product_size *= size
        if (not isinstance(self.expanded_support_size, int)
                or isinstance(self.expanded_support_size, bool)
                or self.expanded_support_size != product_size):
            raise ChartStatisticsError("expanded support size is inconsistent")
        object.__setattr__(self, "ground_label", ground_label)
        object.__setattr__(self, "factor_support_labels", factor_labels)
        object.__setattr__(self, "factor_support_sizes", factor_sizes)

    def to_data(self) -> dict[str, object]:
        return {
            "ground_label": self.ground_label,
            "factor_support_labels": [list(labels) for labels in self.factor_support_labels],
            "factor_support_sizes": list(self.factor_support_sizes),
            "expanded_support_size": self.expanded_support_size,
        }


@dataclass(frozen=True)
class WheelW7Statistic:
    detected: bool
    hub: str | None
    rim_cycle: tuple[str, ...] | None
    degree_sequence: tuple[int, ...]
    interpretation: str = "positive-overlap graph of this labeled chart"

    def __post_init__(self) -> None:
        if not isinstance(self.detected, bool):
            raise ChartStatisticsError("W7 detection flag must be boolean")
        try:
            degrees = tuple(self.degree_sequence)
        except TypeError as exc:
            raise ChartStatisticsError("W7 degree sequence must be a sequence") from exc
        if any(not isinstance(value, int) or isinstance(value, bool) or value < 0
               for value in degrees):
            raise ChartStatisticsError("W7 degrees must be nonnegative integers")
        if not isinstance(self.interpretation, str) or not self.interpretation.strip():
            raise ChartStatisticsError("W7 interpretation must be nonempty")
        if self.detected:
            if not isinstance(self.hub, str) or not self.hub.strip():
                raise ChartStatisticsError("detected W7 requires a hub label")
            if self.rim_cycle is None:
                raise ChartStatisticsError("detected W7 requires a rim cycle")
            if isinstance(self.rim_cycle, (str, bytes)):
                raise ChartStatisticsError("W7 rim must be a label sequence")
            try:
                rim = tuple(self.rim_cycle)
            except TypeError as exc:
                raise ChartStatisticsError("W7 rim must be a sequence") from exc
            if (len(rim) != 7 or rim[0] != rim[-1]
                    or any(not isinstance(label, str) or not label.strip() for label in rim)):
                raise ChartStatisticsError("detected W7 rim is malformed")
            object.__setattr__(self, "rim_cycle", rim)
        elif self.hub is not None or self.rim_cycle is not None:
            raise ChartStatisticsError("undetected W7 cannot carry hub/rim data")
        object.__setattr__(self, "degree_sequence", degrees)

    def to_data(self) -> dict[str, object]:
        return {
            "detected": self.detected,
            "hub": self.hub,
            "rim_cycle": None if self.rim_cycle is None else list(self.rim_cycle),
            "degree_sequence": list(self.degree_sequence),
            "interpretation": self.interpretation,
        }


@dataclass(frozen=True)
class ChartRate:
    definition: str
    log_argument: int
    divisor: int
    approximate_value: float

    def __post_init__(self) -> None:
        if not isinstance(self.definition, str) or not self.definition.strip():
            raise ChartStatisticsError("chart-rate definition must be nonempty")
        if (not isinstance(self.log_argument, int) or isinstance(self.log_argument, bool)
                or self.log_argument <= 0):
            raise ChartStatisticsError("chart-rate logarithm argument must be positive")
        if (not isinstance(self.divisor, int) or isinstance(self.divisor, bool)
                or self.divisor <= 0):
            raise ChartStatisticsError("chart-rate divisor must be positive")
        if not isinstance(self.approximate_value, float):
            raise ChartStatisticsError("chart-rate approximation must be a float")

    def to_data(self) -> dict[str, object]:
        return {
            "definition": self.definition,
            "log_argument": self.log_argument,
            "divisor": self.divisor,
            "approximate_value": self.approximate_value,
        }


@dataclass(frozen=True)
class ChartStatistics:
    ground_labels: tuple[str, ...]
    support_types: tuple[SupportType, ...]
    coverage_multiplicity_profile: tuple[int, ...]
    support_gram: tuple[tuple[int, ...], ...]
    support_gram_determinant: int
    positive_overlap_edges: tuple[tuple[str, str], ...]
    wheel_w7: WheelW7Statistic
    signed_coefficient_gram: tuple[tuple[Scalar, ...], ...]
    signed_coefficient_gram_determinant: Scalar
    signed_coefficient_ring: str
    rho: ChartRate | None
    rho_unavailable_reason: str | None
    chart_only: bool = True

    def __post_init__(self) -> None:
        if self.chart_only is not True:
            raise ChartStatisticsError("chart statistics must carry chart_only=true")
        if isinstance(self.ground_labels, (str, bytes)):
            raise ChartStatisticsError("chart ground labels must be a label sequence")
        try:
            raw_labels = tuple(self.ground_labels)
            support_types = tuple(self.support_types)
            coverage_profile = tuple(self.coverage_multiplicity_profile)
            support_gram = tuple(tuple(row) for row in self.support_gram)
            edges = tuple(tuple(edge) for edge in self.positive_overlap_edges)
            signed_gram = tuple(tuple(row) for row in self.signed_coefficient_gram)
        except TypeError as exc:
            raise ChartStatisticsError("chart certificate fields must be sequences") from exc
        try:
            labels = validate_ground_labels(raw_labels, len(raw_labels))
        except IntrinsicError as exc:
            raise ChartStatisticsError(str(exc)) from exc
        chart_resource_preflight(len(labels))
        if (len(labels) != len(support_types)
                or any(not isinstance(item, SupportType) for item in support_types)):
            raise ChartStatisticsError("support statistics do not match the ground labels")
        if tuple(item.ground_label for item in support_types) != labels:
            raise ChartStatisticsError("support-type labels disagree with chart ground order")
        if (len(support_gram) != len(labels)
                or any(len(row) != len(labels) for row in support_gram)
                or len(signed_gram) != len(labels)
                or any(len(row) != len(labels) for row in signed_gram)):
            raise ChartStatisticsError("chart Gram matrices must be square on the ground set")
        if any(not isinstance(value, int) or isinstance(value, bool) or value < 0
               for row in support_gram for value in row):
            raise ChartStatisticsError("support Gram entries must be nonnegative integers")
        if any(support_gram[i][j] != support_gram[j][i]
               for i in range(len(labels)) for j in range(len(labels))):
            raise ChartStatisticsError("support Gram matrix must be symmetric")
        if any(not isinstance(value, int) or isinstance(value, bool) or value <= 0
               for value in coverage_profile):
            raise ChartStatisticsError("coverage multiplicities must be positive integers")
        label_set = set(labels)
        if (any(len(edge) != 2 or edge[0] == edge[1]
                or edge[0] not in label_set or edge[1] not in label_set for edge in edges)
                or len(set(edges)) != len(edges)):
            raise ChartStatisticsError("positive-overlap edges are malformed")
        if any(signed_gram[i][j] != signed_gram[j][i]
               for i in range(len(labels)) for j in range(len(labels))):
            raise ChartStatisticsError("signed coefficient Gram matrix must be symmetric")
        if any(isinstance(value, bool) or not isinstance(value, (int, Fraction))
               for row in signed_gram for value in row):
            raise ChartStatisticsError("signed Gram entries must be exact scalars")
        if (not isinstance(self.support_gram_determinant, int)
                or isinstance(self.support_gram_determinant, bool)):
            raise ChartStatisticsError("support-Gram determinant must be an integer")
        if (isinstance(self.signed_coefficient_gram_determinant, bool)
                or not isinstance(self.signed_coefficient_gram_determinant, (int, Fraction))):
            raise ChartStatisticsError("signed Gram determinant must be exact")
        if not isinstance(self.wheel_w7, WheelW7Statistic):
            raise ChartStatisticsError("chart certificate requires W7 statistic data")
        if len(self.wheel_w7.degree_sequence) != len(labels):
            raise ChartStatisticsError("W7 degree sequence disagrees with ground size")
        if not isinstance(self.signed_coefficient_ring, str) \
                or not self.signed_coefficient_ring.strip():
            raise ChartStatisticsError("signed coefficient-ring label must be nonempty")
        if self.rho is not None and not isinstance(self.rho, ChartRate):
            raise ChartStatisticsError("rho must be ChartRate data or unavailable")
        if self.rho is None:
            if (not isinstance(self.rho_unavailable_reason, str)
                    or not self.rho_unavailable_reason.strip()):
                raise ChartStatisticsError("unavailable rho requires a reason")
        elif self.rho_unavailable_reason is not None:
            raise ChartStatisticsError("available rho cannot carry an unavailable reason")
        object.__setattr__(self, "ground_labels", labels)
        object.__setattr__(self, "support_types", support_types)
        object.__setattr__(self, "coverage_multiplicity_profile", coverage_profile)
        object.__setattr__(self, "support_gram", support_gram)
        object.__setattr__(self, "positive_overlap_edges", edges)
        object.__setattr__(self, "signed_coefficient_gram", signed_gram)

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "coordinate_chart_statistics",
            "chart_only": True,
            "descends_to_algorithm_equivalence": False,
            "warning": (
                "Support, Gram, W7, signed support, and rho data depend on the "
                "chosen coefficient chart."
            ),
            "resource_policy": chart_resource_preflight(len(self.ground_labels)),
            "ground_labels": list(self.ground_labels),
            "support_types": [item.to_data() for item in self.support_types],
            "coverage_multiplicity_profile": list(self.coverage_multiplicity_profile),
            "support_gram": [list(row) for row in self.support_gram],
            "support_gram_determinant": self.support_gram_determinant,
            "positive_overlap_edges": [list(edge) for edge in self.positive_overlap_edges],
            "wheel_W7": self.wheel_w7.to_data(),
            "signed_coefficient_gram": [
                [_scalar_data(value) for value in row]
                for row in self.signed_coefficient_gram
            ],
            "signed_coefficient_gram_determinant":
                _scalar_data(self.signed_coefficient_gram_determinant),
            "signed_coefficient_ring": self.signed_coefficient_ring,
            "rho": None if self.rho is None else self.rho.to_data(),
            "rho_unavailable_reason": self.rho_unavailable_reason,
        }


def _wheel_w7(
    gram: Sequence[Sequence[int]], ground_labels: Sequence[str]
) -> WheelW7Statistic:
    size = len(gram)
    adjacency = tuple(
        frozenset(j for j in range(size) if i != j and gram[i][j] > 0)
        for i in range(size)
    )
    degrees = tuple(sorted(len(neighbors) for neighbors in adjacency))
    if size != 7:
        return WheelW7Statistic(False, None, None, degrees)
    hubs = [index for index, neighbors in enumerate(adjacency) if len(neighbors) == 6]
    if len(hubs) != 1:
        return WheelW7Statistic(False, None, None, degrees)
    hub = hubs[0]
    rim_vertices = tuple(index for index in range(size) if index != hub)
    if any(len(adjacency[index] & set(rim_vertices)) != 2 for index in rim_vertices):
        return WheelW7Statistic(False, None, None, degrees)
    start = min(rim_vertices, key=lambda index: ground_labels[index])
    start_neighbors = sorted(adjacency[start] & set(rim_vertices),
                             key=lambda index: ground_labels[index])
    if len(start_neighbors) != 2:
        return WheelW7Statistic(False, None, None, degrees)
    cycle = [start]
    previous = start
    current = start_neighbors[0]
    while current != start and len(cycle) <= len(rim_vertices):
        cycle.append(current)
        candidates = sorted((adjacency[current] & set(rim_vertices)) - {previous},
                            key=lambda index: ground_labels[index])
        if len(candidates) != 1:
            return WheelW7Statistic(False, None, None, degrees)
        previous, current = current, candidates[0]
    if current != start or set(cycle) != set(rim_vertices) or len(cycle) != 6:
        return WheelW7Statistic(False, None, None, degrees)
    rim_labels = tuple(ground_labels[index] for index in cycle) + (ground_labels[start],)
    return WheelW7Statistic(True, ground_labels[hub], rim_labels, degrees)


def chart_statistics(
    decomposition: Decomposition,
    *,
    ground_labels: Sequence[str] | None = None,
) -> ChartStatistics:
    """Compute bounded representative support and coefficient-overlap data."""

    if not isinstance(decomposition, Decomposition):
        raise ChartStatisticsError("chart statistics require a typed decomposition")
    # This check is deliberately before label allocation, term expansion, or
    # either r-by-r Gram construction.  Zero-factor slots still count toward r.
    chart_resource_preflight(decomposition.slot_count)
    try:
        labels = validate_ground_labels(ground_labels, decomposition.slot_count)
    except IntrinsicError as exc:
        raise ChartStatisticsError(str(exc)) from exc
    ring = decomposition.space.ring
    expansion_products = 0
    support_types = []
    expanded_terms = []
    for label, term in zip(labels, decomposition.terms):
        factor_indices = tuple(
            tuple(index for index, value in enumerate(factor) if not ring.is_zero(value))
            for factor in term.factors
        )
        sizes = tuple(len(support) for support in factor_indices)
        product_size = 1
        for size in sizes:
            product_size *= size
        expansion_products += product_size
        if expansion_products > MAX_CHART_EXPANSION_PRODUCTS:
            raise ChartStatisticsError(
                "representative support expansion exceeds the declared chart bound"
            )
        factor_labels = tuple(
            tuple(factor_space.basis[index] for index in indices)
            for factor_space, indices in zip(decomposition.space.factors, factor_indices)
        )
        support_types.append(SupportType(label, factor_labels, sizes, product_size))
        expanded_terms.append(term.expand())

    supports = tuple(item.support for item in expanded_terms)
    support_gram = tuple(
        tuple(len(left & right) for right in supports) for left in supports
    )
    unsigned_determinant = int(determinant(support_gram, Z))
    edges = tuple(
        (labels[left], labels[right])
        for left in range(len(labels)) for right in range(left + 1, len(labels))
        if support_gram[left][right] > 0
    )
    coverage: dict[tuple[int, ...], int] = {}
    for support in supports:
        for coordinate in support:
            coverage[coordinate] = coverage.get(coordinate, 0) + 1
    coverage_profile = tuple(sorted(coverage.values()))

    coefficient_maps = tuple(item.coefficients for item in expanded_terms)
    signed_rows = []
    for left in range(len(labels)):
        row = []
        for right in range(len(labels)):
            total = ring.zero
            common = coefficient_maps[left].keys() & coefficient_maps[right].keys()
            for coordinate in common:
                total = ring.add(total, ring.mul(
                    coefficient_maps[left][coordinate], coefficient_maps[right][coordinate]
                ))
            row.append(total)
        signed_rows.append(tuple(row))
    signed_gram = tuple(signed_rows)
    signed_determinant = determinant(signed_gram, ring)

    if decomposition.slot_count == 0:
        rate = None
        rate_reason = "rho is undefined for a zero-slot presentation"
    elif unsigned_determinant <= 0:
        rate = None
        rate_reason = "rho=log(det L)/r requires positive support-Gram determinant"
    else:
        rate = ChartRate(
            "log(det(support_gram))/ordered_presentation_slot_count",
            unsigned_determinant,
            decomposition.slot_count,
            log(unsigned_determinant) / decomposition.slot_count,
        )
        rate_reason = None
    return ChartStatistics(
        labels,
        tuple(support_types),
        coverage_profile,
        support_gram,
        unsigned_determinant,
        edges,
        _wheel_w7(support_gram, labels),
        signed_gram,
        signed_determinant,
        ring.label,
        rate,
        rate_reason,
    )


__all__ = [
    "ChartRate", "ChartStatistics", "ChartStatisticsError",
    "MAX_CHART_EXPANSION_PRODUCTS", "MAX_CHART_GROUND_SIZE", "MAX_CHART_PAIR_WORK",
    "SupportType", "WheelW7Statistic", "chart_resource_preflight",
    "chart_statistics",
]
