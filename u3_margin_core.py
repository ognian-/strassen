"""Exact Plan-9 Phase-1 compiler for widened exterior margin domains.

This module deliberately stops at the six-port projection.  It compiles the
literal cover-one domains, retains every exact junk-mask preimage, and derives
the complete bivariate port polynomial for every one of the 7,633 Plan-8
roots.  It does not enumerate full-mask completions or solve coefficients.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations, permutations, product
from types import MappingProxyType
from typing import Mapping

from u3_anchor import (
    AnchoredRoot,
    anchored_roots,
    base_corner_cells,
    flexible_margin_domains,
    low_edges,
    residual_goals,
    spatial_class,
)
from u3_branch import stable_digest
from u3_compiler import ColumnRecord, compile_columns
from u3_flexible_lift import FLEXIBLE_PROFILES
from u3_symmetry import goal_cells


NONLINEAR_PROFILES = frozenset(("122", "212", "221", "222"))
CURVATURE = {"111": 0, "112": 0, "121": 0, "211": 0,
             "122": 1, "212": 1, "221": 1, "222": 4}
EXPECTED_PROJECTED_INPUT_SHA256 = (
    "613b3e16905fe81891eb044ef7e666fa2aa5add5b7d3c32b4b61c3cf9b805403"
)
EXPECTED_WITNESS_SHA256 = (
    "a73461eb250ca530a545a39cdcd776aab247e21557ab9a67e247ba4c3cc1a690"
)
EXPECTED_SPECTRUM_ATLAS_SHA256 = (
    "33582fa8ab610546347835b932b51802134f284abc3d5a4adf931b57cad8139e"
)
EXPECTED_MASK_PREIMAGE_SHA256 = (
    "7fbe0dff1128095598c893f602609a7f7c37a8714f1ce1137f947231227fd408"
)
EXPECTED_STRUCTURAL_SUMMARY_SHA256 = (
    "2c9e00aee473b54d708395c9430303fa55dd94f870be8426c1f9a8f64abd276f"
)

# Every concrete count is at most 599**13, whose bit length is 120.  Packing
# coefficients into 128-bit lanes therefore turns shifts and additions into
# an exact, carry-free bivariate polynomial implementation.
_COEFFICIENT_BITS = 128
_COEFFICIENT_MASK = (1 << _COEFFICIENT_BITS) - 1
_NU_STRIDE = 14
_T_SHIFT = _NU_STRIDE * _COEFFICIENT_BITS
_TS_SHIFT = (_NU_STRIDE + 1) * _COEFFICIENT_BITS
_PORT_PERMUTATIONS = tuple(permutations(range(6)))


class MarginCoreError(ValueError):
    """A widened domain, projection, spectrum, or independent replay failed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise MarginCoreError(message)


def _bits(cells: tuple[int, ...] | list[int]) -> int:
    value = 0
    for cell in cells:
        value |= 1 << cell
    return value


def _mask_cells(mask: int) -> tuple[int, ...]:
    output = []
    while mask:
        bit = mask & -mask
        output.append(bit.bit_length() - 1)
        mask ^= bit
    return tuple(output)


@lru_cache(maxsize=1)
def _corner_mask() -> int:
    return _bits(base_corner_cells())


@lru_cache(maxsize=1)
def _goal_layers() -> Mapping[int, int]:
    result = {
        goal: sum(value == 2 for value in coordinate)
        for goal, coordinate in zip(goal_cells(), product(range(3), repeat=3))
    }
    _require(Counter(result[goal] for goal in residual_goals())
             == Counter({1: 12, 2: 6, 3: 1}),
             "residual goal layers changed")
    return MappingProxyType(result)


@dataclass(frozen=True, slots=True)
class MarginChoice:
    """One literal cover-one column, reduced only by its pinned goal."""

    column: int
    profile: str
    junk_mask: int
    junk_cells: tuple[int, ...]
    curvature: int

    def __post_init__(self) -> None:
        _require(type(self.column) is int and 0 <= self.column < 91_125,
                 "margin column index is malformed")
        _require(self.profile in FLEXIBLE_PROFILES | NONLINEAR_PROFILES,
                 "margin choice has an unsupported profile")
        _require(self.junk_cells == tuple(sorted(set(self.junk_cells)))
                 and self.junk_mask == _bits(self.junk_cells),
                 "margin choice junk mask and cells disagree")
        _require(self.curvature == CURVATURE[self.profile],
                 "margin choice curvature changed")

    @property
    def is_flexible(self) -> bool:
        return self.profile in FLEXIBLE_PROFILES

    @property
    def is_nonlinear(self) -> bool:
        return self.profile in NONLINEAR_PROFILES

    @property
    def is_222(self) -> bool:
        return self.profile == "222"


@dataclass(frozen=True, slots=True)
class ExactMaskPreimage:
    """The complete canonical column fiber over one exact 729-bit junk mask."""

    junk_mask: int
    columns: tuple[int, ...]

    def __post_init__(self) -> None:
        _require(type(self.junk_mask) is int and self.junk_mask >= 0,
                 "exact preimage mask is malformed")
        _require(self.columns == tuple(sorted(set(self.columns)))
                 and bool(self.columns),
                 "exact preimage columns are empty, repeated, or unsorted")


@dataclass(frozen=True, slots=True)
class WidenedMarginDomain:
    """All flexible and nonlinear margin cover-one choices at one goal."""

    goal: int
    layer: int
    choices: tuple[MarginChoice, ...]
    mask_preimages: tuple[ExactMaskPreimage, ...]

    def __post_init__(self) -> None:
        _require(self.goal in residual_goals() and self.layer in (1, 2, 3),
                 "widened domain goal or layer is malformed")
        _require(tuple(choice.column for choice in self.choices)
                 == tuple(sorted({choice.column for choice in self.choices})),
                 "widened choices are repeated or noncanonical")
        _require(tuple(item.junk_mask for item in self.mask_preimages)
                 == tuple(sorted({item.junk_mask for item in self.mask_preimages})),
                 "exact mask fibers are repeated or noncanonical")
        by_column = {choice.column: choice for choice in self.choices}
        flattened = []
        for item in self.mask_preimages:
            for column in item.columns:
                _require(column in by_column
                         and by_column[column].junk_mask == item.junk_mask,
                         "exact mask fiber contains a foreign column")
                flattened.append(column)
        _require(tuple(sorted(flattened)) == tuple(sorted(by_column)),
                 "exact mask fibers omit or duplicate concrete columns")

    @property
    def flexible_choices(self) -> tuple[MarginChoice, ...]:
        return tuple(choice for choice in self.choices if choice.is_flexible)

    @property
    def nonlinear_choices(self) -> tuple[MarginChoice, ...]:
        return tuple(choice for choice in self.choices if choice.is_nonlinear)

    @property
    def profile_inventory(self) -> Counter[str]:
        return Counter(choice.profile for choice in self.choices)


@dataclass(frozen=True, slots=True)
class ProjectedDomain:
    """One goal domain projected onto a root's six ordered boundary ports."""

    goal: int
    nonlinear_count: int
    zero_counts: tuple[int, int]
    port_counts: tuple[tuple[int, int], ...]
    port_min_columns: tuple[int | None, ...]

    def __post_init__(self) -> None:
        _require(self.goal in residual_goals()
                 and type(self.nonlinear_count) is int
                 and self.nonlinear_count > 0,
                 "projected domain goal or width is malformed")
        _require(len(self.zero_counts) == 2
                 and len(self.port_counts) == 6
                 and len(self.port_min_columns) == 6
                 and all(len(pair) == 2 for pair in self.port_counts),
                 "projected domain does not have six bicolored ports")
        totals = tuple(sum(pair) for pair in self.port_counts)
        _require(sum(self.zero_counts) + sum(totals) == self.nonlinear_count,
                 "projected nonlinear counts do not conserve the domain")
        _require(all((count == 0) == (column is None)
                     for count, column in zip(totals, self.port_min_columns)),
                 "projected port representative disagrees with its count")

    @property
    def zero_count(self) -> int:
        return sum(self.zero_counts)

    @property
    def reachability_mask_count(self) -> int:
        # Mask zero is always realized by every flexible domain.
        return 1 + sum(sum(pair) > 0 for pair in self.port_counts)

    @property
    def nonzero_incidences(self) -> int:
        return sum(sum(pair) for pair in self.port_counts)

    def projected_input_row(self) -> list[int]:
        return [self.goal, self.zero_count,
                *(sum(pair) for pair in self.port_counts)]

    def factor_row(self) -> tuple[int, int, tuple[tuple[int, int], ...]]:
        return self.zero_counts[0], self.zero_counts[1], self.port_counts


@dataclass(frozen=True, order=True, slots=True)
class PortWitnessChoice:
    """One concrete nonlinear column assigned to one physical seed port."""

    boundary_cell: int
    goal: int
    column: int

    def to_data(self) -> list[int]:
        return [self.boundary_cell, self.goal, self.column]


SpectrumSignature = tuple[
    tuple[int, int, tuple[tuple[int, int], ...]], ...
]


@dataclass(frozen=True, slots=True)
class RootPortSpectrum:
    """The complete exact six-port spectrum and canonical minimum witness."""

    edge_ordinals: tuple[int, int, int]
    boundary_cells: tuple[int, ...]
    projections: tuple[ProjectedDomain, ...]
    canonical_signature: SpectrumSignature
    packed_polynomial: int
    h_min: int
    min_nu222: int
    witness: tuple[PortWitnessChoice, ...]

    def __post_init__(self) -> None:
        _require(len(self.edge_ordinals) == 3
                 and self.edge_ordinals == tuple(sorted(set(self.edge_ordinals))),
                 "spectrum edge key is malformed")
        _require(len(self.boundary_cells) == 6
                 and self.boundary_cells == tuple(sorted(set(self.boundary_cells))),
                 "spectrum boundary is not six distinct cells")
        _require(len(self.projections) == 13
                 and tuple(item.goal for item in self.projections)
                 == tuple(sorted(item.goal for item in self.projections)),
                 "spectrum domains are not thirteen canonical goals")
        _require(self.h_min == 6 and 0 <= self.min_nu222 <= self.h_min,
                 "spectrum minimum grading is malformed")
        _require(len(self.witness) == 6
                 and tuple(sorted(self.witness)) == self.witness
                 and len({item.goal for item in self.witness}) == 6
                 and tuple(item.boundary_cell for item in self.witness)
                 == self.boundary_cells,
                 "minimum witness is not a six-port/six-goal transversal")
        _require(self.coefficient(self.h_min, self.min_nu222) > 0,
                 "reported minimum bidegree has zero coefficient")

    def coefficient(self, h: int, nu222: int) -> int:
        _require(type(h) is int and type(nu222) is int
                 and 0 <= nu222 <= h <= 13,
                 "port-spectrum bidegree is outside the frozen family")
        lane = h * _NU_STRIDE + nu222
        return (self.packed_polynomial
                >> (lane * _COEFFICIENT_BITS)) & _COEFFICIENT_MASK

    @property
    def terms(self) -> tuple[tuple[int, int, int], ...]:
        return tuple(
            (h, nu222, count)
            for h in range(14)
            for nu222 in range(h + 1)
            if (count := self.coefficient(h, nu222))
        )

    def projected_input_data(self) -> list[object]:
        return [
            list(self.edge_ordinals),
            list(self.boundary_cells),
            [projection.projected_input_row() for projection in self.projections],
            self.h_min,
        ]

    def witness_data(self) -> list[object]:
        return [list(self.edge_ordinals),
                [choice.to_data() for choice in self.witness]]


@dataclass(frozen=True, slots=True)
class RootStructuralSummary:
    """Cheap full-mask incidence and projected-width data for one root.

    The full-mask graph is the bipartite graph whose left vertices are the
    thirteen unmatched goal domains and whose right vertices are physical
    junk labels occurring in any option of those domains.  This is a union
    incidence summary, not a claim about one completed support word.
    """

    edge_ordinals: tuple[int, int, int]
    full_mask_label_count: int
    full_mask_domain_label_incidences: int
    full_mask_component_count: int
    projected_transversal_count: int
    predicted_width_bit_length: int

    def __post_init__(self) -> None:
        _require(len(self.edge_ordinals) == 3
                 and self.full_mask_label_count > 0
                 and self.full_mask_domain_label_incidences > 0
                 and self.full_mask_component_count > 0
                 and self.projected_transversal_count > 0
                 and self.predicted_width_bit_length
                 == self.projected_transversal_count.bit_length(),
                 "root structural summary is malformed")

    @property
    def predicted_width_band(self) -> tuple[int, int]:
        """Return ``(a,b)`` for the exact band ``2**a <= width < 2**b``."""

        return (self.predicted_width_bit_length - 1,
                self.predicted_width_bit_length)

    def to_data(self) -> list[object]:
        return [
            list(self.edge_ordinals),
            self.full_mask_label_count,
            self.full_mask_domain_label_incidences,
            self.full_mask_component_count,
            self.projected_transversal_count,
            self.predicted_width_bit_length,
        ]


def _choice(record: ColumnRecord) -> MarginChoice:
    return MarginChoice(
        record.index,
        record.profile,
        _bits(record.junk_cells),
        record.junk_cells,
        record.local_rectangle_codimension,
    )


@lru_cache(maxsize=1)
def widened_margin_domains() -> Mapping[int, WidenedMarginDomain]:
    """Compile all nineteen widened domains with complete mask preimages."""

    records = compile_columns()
    grouped: dict[int, list[MarginChoice]] = {
        goal: [] for goal in residual_goals()
    }
    for record in records:
        if (record.goal_bucket == 1
                and record.goal_pins[0] in grouped
                and spatial_class(record) == "margin"):
            _require(record.profile in FLEXIBLE_PROFILES | NONLINEAR_PROFILES,
                     "margin cover-one column escaped the eight profiles")
            _require(record.expansion_mask
                     == (1 << record.goal_pins[0]) ^ _bits(record.junk_cells),
                     "cover-one reduction differs from the literal column")
            grouped[record.goal_pins[0]].append(_choice(record))

    output = {}
    for goal, choices_list in grouped.items():
        choices = tuple(sorted(choices_list, key=lambda item: item.column))
        fibers: dict[int, list[int]] = defaultdict(list)
        for choice in choices:
            fibers[choice.junk_mask].append(choice.column)
        preimages = tuple(
            ExactMaskPreimage(mask, tuple(columns))
            for mask, columns in sorted(fibers.items())
        )
        domain = WidenedMarginDomain(
            goal, _goal_layers()[goal], choices, preimages
        )
        inventory = domain.profile_inventory
        _require(sum(inventory[profile] for profile in FLEXIBLE_PROFILES) == 25
                 and inventory["111"] == 1
                 and all(inventory[profile] == 8
                         for profile in ("112", "121", "211")),
                 f"goal {goal} lost its flexible 25-domain")
        nonlinear = tuple(inventory[profile] for profile in
                          ("122", "212", "221", "222"))
        if domain.layer == 1:
            _require(len(choices) == 535
                     and sorted(nonlinear[:3]) == [48, 62, 62]
                     and nonlinear[3] == 338,
                     f"layer-one domain {goal} changed")
        else:
            _require(len(choices) == 599
                     and nonlinear == (62, 62, 62, 388),
                     f"layer-two/three domain {goal} changed")
        output[goal] = domain
    _require(len(output) == 19, "widened domain compiler lost residual goals")
    return MappingProxyType(dict(sorted(output.items())))


def _project_domain(
    domain: WidenedMarginDomain, boundary_cells: tuple[int, ...]
) -> ProjectedDomain:
    boundary = _bits(boundary_cells)
    port_ordinal = {cell: ordinal for ordinal, cell in enumerate(boundary_cells)}
    zero = [0, 0]
    counts = [[0, 0] for _ in boundary_cells]
    columns: list[int | None] = [None] * len(boundary_cells)
    for choice in domain.choices:
        overlap = choice.junk_mask & boundary
        if choice.is_flexible:
            _require(overlap == 0,
                     "a flexible choice unexpectedly reaches a seed port")
            continue
        _require(overlap.bit_count() <= 1,
                 "a nonlinear margin choice reaches several seed ports")
        color = int(choice.is_222)
        if overlap == 0:
            zero[color] += 1
            continue
        cell = (overlap & -overlap).bit_length() - 1
        port = port_ordinal[cell]
        counts[port][color] += 1
        if columns[port] is None or choice.column < columns[port]:
            columns[port] = choice.column
    return ProjectedDomain(
        domain.goal,
        len(domain.nonlinear_choices),
        tuple(zero),  # type: ignore[arg-type]
        tuple(tuple(pair) for pair in counts),  # type: ignore[arg-type]
        tuple(columns),
    )


def project_root_domains(
    root: AnchoredRoot,
) -> tuple[ProjectedDomain, ...]:
    """Project one verified Plan-8 root without altering full junk masks."""

    _require(type(root) is AnchoredRoot,
             "root projection needs a literal AnchoredRoot record")
    boundary_cells = _mask_cells(root.boundary_mask)
    _require(len(boundary_cells) == 6, "root boundary changed from six ports")
    domains = widened_margin_domains()
    return tuple(_project_domain(domains[goal], boundary_cells)
                 for goal in root.unmatched_goals)


def _minimum_witness(
    boundary_cells: tuple[int, ...],
    projections: tuple[ProjectedDomain, ...],
) -> tuple[int, tuple[PortWitnessChoice, ...]]:
    # The lexicographic second coordinate makes the backpointer canonical.
    # Witness tuples remain in goal-processing order during the recurrence;
    # serialization sorts the final six entries by physical port.
    infinity = 99
    dp: list[tuple[int, tuple[tuple[int, int, int], ...]]] = [
        (infinity, ()) for _ in range(64)
    ]
    dp[0] = (0, ())
    for projection in projections:
        next_dp = []
        for state in range(64):
            best = dp[state]
            for port, column in enumerate(projection.port_min_columns):
                if column is None:
                    continue
                previous = dp[state ^ (1 << port)]
                candidate = (
                    previous[0] + 1,
                    previous[1] + ((boundary_cells[port], projection.goal, column),),
                )
                if candidate < best:
                    best = candidate
            next_dp.append(best)
        dp = next_dp
    cost, raw_witness = dp[63]
    _require(cost < infinity, "six-port parity target is unreachable")
    witness = tuple(sorted(PortWitnessChoice(*entry) for entry in raw_witness))
    return cost, witness


def _minimum_bigraded_cost(
    projections: tuple[ProjectedDomain, ...]
) -> tuple[int, int]:
    infinity = (99, 99)
    dp = [infinity] * 64
    dp[0] = (0, 0)
    for projection in projections:
        next_dp = [infinity] * 64
        available = [(0, 0, 0)]
        if projection.zero_counts[0]:
            available.append((0, 1, 0))
        if projection.zero_counts[1]:
            available.append((0, 1, 1))
        for port, pair in enumerate(projection.port_counts):
            if pair[0]:
                available.append((1 << port, 1, 0))
            if pair[1]:
                available.append((1 << port, 1, 1))
        for state, old in enumerate(dp):
            if old == infinity:
                continue
            for toggle, h, nu222 in available:
                candidate = (old[0] + h, old[1] + nu222)
                target = state ^ toggle
                if candidate < next_dp[target]:
                    next_dp[target] = candidate
        dp = next_dp
    _require(dp[63] != infinity, "bigraded port target is unreachable")
    return dp[63]


@lru_cache(maxsize=None)
def _canonicalize_signature(signature: SpectrumSignature) -> SpectrumSignature:
    """Forget harmless goal order and globally permute the six parity bits."""

    return min(
        tuple(sorted(
            (zero_low, zero_222, tuple(port_counts[p] for p in permutation))
            for zero_low, zero_222, port_counts in signature
        ))
        for permutation in _PORT_PERMUTATIONS
    )


def _spectrum_signature(
    projections: tuple[ProjectedDomain, ...]
) -> SpectrumSignature:
    raw = tuple(sorted(projection.factor_row() for projection in projections))
    return _canonicalize_signature(raw)


@lru_cache(maxsize=None)
def _packed_spectrum(signature: SpectrumSignature) -> int:
    """Multiply the thirteen exact group-algebra factors at parity 63."""

    _require(len(signature) == 13 and 599 ** 13 < (1 << _COEFFICIENT_BITS),
             "packed spectrum coefficient bound is unsafe")
    dp = [0] * 64
    dp[0] = 1
    for zero_low, zero_222, port_counts in signature:
        next_dp = []
        for state in range(64):
            value = (25 * dp[state]
                     + zero_low * (dp[state] << _T_SHIFT)
                     + zero_222 * (dp[state] << _TS_SHIFT))
            for port, (count_low, count_222) in enumerate(port_counts):
                previous = dp[state ^ (1 << port)]
                value += (count_low * (previous << _T_SHIFT)
                          + count_222 * (previous << _TS_SHIFT))
            next_dp.append(value)
        dp = next_dp
    packed = dp[63]
    _require(packed > 0, "port polynomial vanished at target parity")
    return packed


def _root_spectrum(root: AnchoredRoot) -> RootPortSpectrum:
    boundary_cells = _mask_cells(root.boundary_mask)
    projections = project_root_domains(root)
    h_min, witness = _minimum_witness(boundary_cells, projections)
    bigraded_min = _minimum_bigraded_cost(projections)
    _require(bigraded_min[0] == h_min,
             "min-plus and bigraded recurrences disagree")
    signature = _spectrum_signature(projections)
    packed = _packed_spectrum(signature)
    return RootPortSpectrum(
        root.edge_ordinals,
        boundary_cells,
        projections,
        signature,
        packed,
        h_min,
        bigraded_min[1],
        witness,
    )


def root_port_spectrum(root: AnchoredRoot) -> RootPortSpectrum:
    """Compile one root's exact Phase-1 spectrum without building the atlas."""

    return _root_spectrum(root)


@lru_cache(maxsize=1)
def all_root_port_spectra() -> tuple[RootPortSpectrum, ...]:
    """Return the exact bivariate six-port polynomial for every raw root."""

    result = tuple(_root_spectrum(root) for root in anchored_roots())
    _require(len(result) == 7_633
             and len({item.edge_ordinals for item in result}) == 7_633,
             "all-root spectrum atlas lost or repeated roots")
    return result


@lru_cache(maxsize=1)
def _domain_label_sets() -> Mapping[int, frozenset[int]]:
    return MappingProxyType({
        goal: frozenset(cell for choice in domain.choices
                        for cell in choice.junk_cells)
        for goal, domain in widened_margin_domains().items()
    })


def _domain_incidence_components(
    goals: tuple[int, ...]
) -> tuple[int, int, int]:
    """Return label count, domain-label edges, and bipartite components."""

    labels = _domain_label_sets()
    union = frozenset().union(*(labels[goal] for goal in goals))
    incidence_count = sum(len(labels[goal]) for goal in goals)
    # Every label is incident to a domain, so bipartite components equal the
    # components of the domain-intersection graph.
    parent = list(range(len(goals)))

    def find(value: int) -> int:
        while parent[value] != value:
            parent[value] = parent[parent[value]]
            value = parent[value]
        return value

    for left, right in combinations(range(len(goals)), 2):
        if labels[goals[left]] & labels[goals[right]]:
            a, b = find(left), find(right)
            if a != b:
                parent[b] = a
    components = len({find(index) for index in range(len(goals))})
    return len(union), incidence_count, components


@lru_cache(maxsize=1)
def root_structural_summaries() -> tuple[RootStructuralSummary, ...]:
    """Return bounded structural workload descriptors for every raw root."""

    result = tuple(root_structural_summary(spectrum)
                   for spectrum in all_root_port_spectra())
    _require(Counter(item.full_mask_component_count for item in result)
             == Counter({1: 7_633})
             and Counter(item.full_mask_label_count for item in result)
             == Counter({646: 7_633}),
             "full-mask domain/label incidence structure changed")
    return result


def root_structural_summary(
    spectrum: RootPortSpectrum,
) -> RootStructuralSummary:
    """Build one cheap full-mask/projected-width workload descriptor."""

    _require(type(spectrum) is RootPortSpectrum,
             "structural summary needs a root port spectrum")
    goals = tuple(projection.goal for projection in spectrum.projections)
    labels, incidences, components = _domain_incidence_components(goals)
    projected_count_with_flexible = sum(
        spectrum.coefficient(6, nu222) for nu222 in range(7)
    )
    quotient, remainder = divmod(projected_count_with_flexible, 25 ** 7)
    _require(remainder == 0,
             "minimum port coefficient lost its seven flexible factors")
    return RootStructuralSummary(
        spectrum.edge_ordinals,
        labels,
        incidences,
        components,
        quotient,
        quotient.bit_length(),
    )


@lru_cache(maxsize=1)
def root_structural_summary_report() -> dict[str, object]:
    """Aggregate exact projected populations and full-mask union structure."""

    summaries = root_structural_summaries()
    components = Counter(item.full_mask_component_count for item in summaries)
    labels = Counter(item.full_mask_label_count for item in summaries)
    incidences = Counter(item.full_mask_domain_label_incidences
                         for item in summaries)
    width_bits = Counter(item.predicted_width_bit_length for item in summaries)
    populations = tuple(item.projected_transversal_count for item in summaries)
    summary_digest = stable_digest({
        "schema": "plan9_root_structural_summary_v1",
        "rows": [item.to_data() for item in summaries],
    })
    _require(min(populations) == 31_474_080
             and max(populations) == 2_302_094_912
             and width_bits == Counter({
                 25: 12, 26: 108, 27: 606, 28: 2_100,
                 29: 4_088, 30: 682, 31: 36, 32: 1,
             })
             and summary_digest == EXPECTED_STRUCTURAL_SUMMARY_SHA256,
             "root structural workload census changed")
    return {
        "kind": "plan9_root_structural_summaries",
        "root_count": len(summaries),
        "full_mask_component_count_histogram": dict(sorted(components.items())),
        "full_mask_label_count_histogram": dict(sorted(labels.items())),
        "full_mask_domain_label_incidence_histogram": dict(sorted(
            incidences.items()
        )),
        "projected_transversal_population_minimum": min(populations),
        "projected_transversal_population_maximum": max(populations),
        "predicted_width_bit_length_histogram": dict(sorted(width_bits.items())),
        "predicted_width_band_semantics": "2**(b-1) <= population < 2**b",
        "summary_sha256": summary_digest,
    }


def _projected_digest(spectra: tuple[RootPortSpectrum, ...]) -> str:
    return stable_digest({
        "schema": "plan9_projected_nonlinear_domain_input_v1",
        "rows": [spectrum.projected_input_data() for spectrum in spectra],
    })


def _witness_digest(spectra: tuple[RootPortSpectrum, ...]) -> str:
    return stable_digest({
        "schema": "plan9_minimal_port_witness_v1",
        "rows": [spectrum.witness_data() for spectrum in spectra],
    })


def _spectrum_atlas_digest(spectra: tuple[RootPortSpectrum, ...]) -> tuple[int, str]:
    types = tuple(sorted({spectrum.terms for spectrum in spectra}))
    ordinal = {terms: index for index, terms in enumerate(types)}
    payload = {
        "schema": "plan9_exact_port_spectrum_atlas_v1",
        "types": [[list(term) for term in terms] for terms in types],
        "roots": [[list(spectrum.edge_ordinals), ordinal[spectrum.terms]]
                  for spectrum in spectra],
    }
    return len(types), stable_digest(payload)


@lru_cache(maxsize=1)
def widened_domain_report() -> dict[str, object]:
    """Return the exact domain inventory and a lossless-preimage digest."""

    domains = widened_margin_domains()
    rows = []
    width = Counter()
    masks = Counter()
    layer = Counter()
    profile_by_layer: dict[int, Counter[str]] = defaultdict(Counter)
    junk_size_by_layer: dict[int, Counter[int]] = defaultdict(Counter)
    junk_size = Counter()
    preimage_multiplicity = Counter()
    for goal, domain in domains.items():
        width[len(domain.choices)] += 1
        masks[len(domain.mask_preimages)] += 1
        layer[domain.layer] += 1
        profile_by_layer[domain.layer].update(
            choice.profile for choice in domain.choices
        )
        junk_size_by_layer[domain.layer].update(
            len(choice.junk_cells) for choice in domain.choices
        )
        junk_size.update(len(choice.junk_cells) for choice in domain.choices)
        preimage_multiplicity.update(
            len(item.columns) for item in domain.mask_preimages
        )
        rows.append([
            goal,
            domain.layer,
            [[item.junk_mask, list(item.columns)] for item in domain.mask_preimages],
        ])
    flexible = flexible_margin_domains()
    flexible_subset_exact = all(
        tuple(choice.column for choice in domains[goal].flexible_choices)
        == flexible[goal]
        for goal in residual_goals()
    )
    _require(profile_by_layer == {
        1: Counter({"111": 12, "112": 96, "121": 96, "211": 96,
                    "122": 688, "212": 688, "221": 688, "222": 4_056}),
        2: Counter({"111": 6, "112": 48, "121": 48, "211": 48,
                    "122": 372, "212": 372, "221": 372, "222": 2_328}),
        3: Counter({"111": 1, "112": 8, "121": 8, "211": 8,
                    "122": 62, "212": 62, "221": 62, "222": 388}),
    }, "per-layer support-profile inventory changed")
    _require(junk_size == Counter({0: 19, 1: 456, 3: 3_366, 7: 6_772}),
             "widened-domain junk-size inventory changed")
    _require(preimage_multiplicity == Counter({1: 10_613}),
             "exact-mask preimage multiplicities changed")
    _require(flexible_subset_exact,
             "widening no longer contains the exact Plan-8 flexible domains")
    preimage_digest = stable_digest({
        "schema": "plan9_exact_margin_mask_preimages_v1", "rows": rows
    })
    _require(preimage_digest == EXPECTED_MASK_PREIMAGE_SHA256,
             "exact-mask preimage digest changed")
    return {
        "kind": "plan9_widened_margin_domains",
        "goal_count": len(domains),
        "domain_width_histogram": dict(sorted(width.items())),
        "exact_mask_count_histogram": dict(sorted(masks.items())),
        "goal_layer_histogram": dict(sorted(layer.items())),
        "profile_inventory_by_layer": {
            layer_value: dict(sorted(inventory.items()))
            for layer_value, inventory in sorted(profile_by_layer.items())
        },
        "junk_size_histogram": dict(sorted(junk_size.items())),
        "junk_size_histogram_by_layer": {
            layer_value: dict(sorted(inventory.items()))
            for layer_value, inventory in sorted(junk_size_by_layer.items())
        },
        "concrete_choice_count": sum(len(domain.choices) for domain in domains.values()),
        "distinct_exact_mask_count": sum(
            len(domain.mask_preimages) for domain in domains.values()
        ),
        "preimage_multiplicity_histogram": dict(sorted(
            preimage_multiplicity.items()
        )),
        "flexible_choice_count": sum(
            len(domain.flexible_choices) for domain in domains.values()
        ),
        "nonlinear_choice_count": sum(
            len(domain.nonlinear_choices) for domain in domains.values()
        ),
        "flexible_subset_equal_plan8": flexible_subset_exact,
        "margin_choice_count": sum(len(domain.choices) for domain in domains.values()),
        "junction_choice_count": 0,
        "spatial_guard": "literal expansion has empty intersection with base corner",
        "exact_mask_preimage_sha256": preimage_digest,
    }


@lru_cache(maxsize=1)
def low_seed_domain_incidence_report() -> dict[str, object]:
    """Census domain intersections with all 45 low-seed boundaries.

    ``root_eligible`` removes each edge's two matched endpoint domains, exactly
    the restriction imposed whenever that edge occurs in an anchored root.
    """

    domains = widened_margin_domains()
    records = compile_columns()
    all_arity = Counter()
    eligible_arity = Counter()
    all_profiles = Counter()
    eligible_profiles = Counter()
    touched_edges = set()
    touched_cells = set()
    eligible_edges = set()
    eligible_cells = set()
    for edge in low_edges():
        seed = records[edge.low_seed_index]  # type: ignore[index]
        _require(len(seed.junk_cells) == 2,
                 "low seed no longer has a two-cell boundary")
        seed_mask = _bits(seed.junk_cells)
        for goal, domain in domains.items():
            for choice in domain.choices:
                arity = (choice.junk_mask & seed_mask).bit_count()
                all_arity[arity] += 1
                if arity:
                    touched_edges.add(edge.ordinal)
                    touched_cells.update(
                        cell for cell in seed.junk_cells
                        if choice.junk_mask & (1 << cell)
                    )
                    all_profiles[(choice.profile, arity)] += 1
                if goal not in edge.endpoints:
                    eligible_arity[arity] += 1
                    if arity:
                        eligible_edges.add(edge.ordinal)
                        eligible_cells.update(
                            cell for cell in seed.junk_cells
                            if choice.junk_mask & (1 << cell)
                        )
                        eligible_profiles[(choice.profile, arity)] += 1
    _require(all_arity == Counter({0: 462_471, 1: 15_114})
             and eligible_arity == Counter({0: 422_913, 1: 3_834}),
             "low-seed/domain arity census changed")
    _require(len(touched_edges) == len(eligible_edges) == 45
             and len(touched_cells) == len(eligible_cells) == 90,
             "some low seed or physical boundary cell lost domain incidence")
    _require(eligible_profiles == Counter({
        ("122", 1): 118, ("212", 1): 118, ("221", 1): 118,
        ("222", 1): 3_480,
    }), "root-eligible low-seed/profile incidence changed")
    return {
        "kind": "plan9_low_seed_widened_domain_incidence",
        "low_seed_count": 45,
        "distinct_boundary_cell_count": 90,
        "all_low_seeds_touched": len(touched_edges) == 45,
        "all_boundary_cells_touched": len(touched_cells) == 90,
        "option_edge_arity_histogram": dict(sorted(all_arity.items())),
        "option_edge_profile_arity_histogram": {
            f"{profile}:{arity}": count
            for (profile, arity), count in sorted(all_profiles.items())
        },
        "root_eligible": {
            "option_edge_arity_histogram": dict(sorted(eligible_arity.items())),
            "nonzero_incidence_count": sum(
                count for arity, count in eligible_arity.items() if arity
            ),
            "profile_arity_histogram": {
                f"{profile}:{arity}": count
                for (profile, arity), count in sorted(eligible_profiles.items())
            },
            "multiport_violations": sum(
                count for arity, count in eligible_arity.items() if arity > 1
            ),
            "all_low_seeds_touched": len(eligible_edges) == 45,
            "all_boundary_cells_touched": len(eligible_cells) == 90,
        },
    }


def _independent_domains() -> Mapping[int, tuple[tuple[int, int, str], ...]]:
    """Recompile raw ``(column, junk_mask, profile)`` rows without Plan-8 domains."""

    grouped: dict[int, list[tuple[int, int, str]]] = {
        goal: [] for goal in residual_goals()
    }
    corner = _corner_mask()
    for record in compile_columns():
        if (record.goal_bucket == 1
                and record.goal_pins[0] in grouped
                and not (record.expansion_mask & corner)):
            grouped[record.goal_pins[0]].append(
                (record.index, _bits(record.junk_cells), record.profile)
            )
    return MappingProxyType({goal: tuple(rows)
                             for goal, rows in sorted(grouped.items())})


def _independent_edges() -> Mapping[int, tuple[tuple[int, int], int]]:
    records = compile_columns()
    by_pair: dict[tuple[int, int], list[ColumnRecord]] = defaultdict(list)
    for record in records:
        if record.goal_bucket == 2:
            by_pair[record.goal_pins].append(record)  # type: ignore[arg-type]
    coordinate = dict(zip(residual_goals(),
                          (value for value in product(range(3), repeat=3)
                           if 2 in value)))
    output = {}
    for ordinal, pair in enumerate(combinations(residual_goals(), 2)):
        distance = sum(left != right for left, right in
                       zip(coordinate[pair[0]], coordinate[pair[1]]))
        if distance != 1:
            continue
        low = tuple(record.index for record in by_pair[pair]
                    if record.local_rectangle_codimension == 1)
        _require(len(low) == 1, "independent low edge is not unique")
        output[ordinal] = (pair, low[0])
    _require(len(output) == 45, "independent low-edge count changed")
    return MappingProxyType(output)


def _pairings(vertices: tuple[int, ...]):
    if not vertices:
        yield ()
        return
    first = vertices[0]
    for position in range(1, len(vertices)):
        second = vertices[position]
        rest = vertices[1:position] + vertices[position + 1:]
        for suffix in _pairings(rest):
            yield ((min(first, second), max(first, second)),) + suffix


def _independent_root_keys(
    edges: Mapping[int, tuple[tuple[int, int], int]]
) -> tuple[tuple[int, int, int], ...]:
    by_pair = {pair: ordinal for ordinal, (pair, _) in edges.items()}
    output = set()
    for chosen in combinations(residual_goals(), 6):
        for matching in _pairings(chosen):
            try:
                key = tuple(sorted(by_pair[pair] for pair in matching))
            except KeyError:
                continue
            output.add(key)
    result = tuple(sorted(output))
    _require(len(result) == 7_633, "independent matching count changed")
    return result  # type: ignore[return-value]


def _independent_projection(
    goal: int,
    raw_choices: tuple[tuple[int, int, str], ...],
    boundary_cells: tuple[int, ...],
) -> ProjectedDomain:
    boundary = _bits(boundary_cells)
    port_ordinal = {cell: ordinal for ordinal, cell in enumerate(boundary_cells)}
    zero = [0, 0]
    counts = [[0, 0] for _ in range(6)]
    columns: list[int | None] = [None] * 6
    nonlinear_count = 0
    for column, junk_mask, profile in raw_choices:
        overlap = junk_mask & boundary
        if profile in FLEXIBLE_PROFILES:
            _require(overlap == 0,
                     "independent flexible option reaches a seed port")
            continue
        nonlinear_count += 1
        _require(profile in NONLINEAR_PROFILES and overlap.bit_count() <= 1,
                 "independent nonlinear option has invalid port arity")
        color = int(profile == "222")
        if not overlap:
            zero[color] += 1
            continue
        cell = (overlap & -overlap).bit_length() - 1
        port = port_ordinal[cell]
        counts[port][color] += 1
        if columns[port] is None or column < columns[port]:
            columns[port] = column
    return ProjectedDomain(
        goal, nonlinear_count, tuple(zero),  # type: ignore[arg-type]
        tuple(tuple(pair) for pair in counts), tuple(columns),  # type: ignore[arg-type]
    )


@lru_cache(maxsize=1)
def independent_two_route_report() -> dict[str, object]:
    """Rebuild all roots, boundaries, projections, witnesses, and spectra."""

    producer = {item.edge_ordinals: item for item in all_root_port_spectra()}
    records = compile_columns()
    domains = _independent_domains()
    edges = _independent_edges()
    projected_rows = []
    witness_rows = []
    checked = 0
    for key in _independent_root_keys(edges):
        matched = {goal for ordinal in key for goal in edges[ordinal][0]}
        unmatched = tuple(goal for goal in residual_goals() if goal not in matched)
        boundary_mask = 0
        for ordinal in key:
            boundary_mask ^= _bits(records[edges[ordinal][1]].junk_cells)
        boundary_cells = _mask_cells(boundary_mask)
        _require(len(boundary_cells) == 6,
                 "independent root boundary changed from six ports")
        projections = tuple(_independent_projection(
            goal, domains[goal], boundary_cells
        ) for goal in unmatched)
        h_min, witness = _minimum_witness(boundary_cells, projections)
        signature = _spectrum_signature(projections)
        packed = _packed_spectrum(signature)
        bigraded = _minimum_bigraded_cost(projections)
        expected = producer[key]
        _require(boundary_cells == expected.boundary_cells
                 and projections == expected.projections
                 and h_min == expected.h_min
                 and witness == expected.witness
                 and bigraded[1] == expected.min_nu222
                 and packed == expected.packed_polynomial,
                 "independent route differs from the producer spectrum")
        projected_rows.append([
            list(key), list(boundary_cells),
            [item.projected_input_row() for item in projections], h_min,
        ])
        witness_rows.append([
            list(key), [item.to_data() for item in witness]
        ])
        checked += 1
    projected = stable_digest({
        "schema": "plan9_projected_nonlinear_domain_input_v1",
        "rows": projected_rows,
    })
    witness = stable_digest({
        "schema": "plan9_minimal_port_witness_v1", "rows": witness_rows,
    })
    _require(projected == EXPECTED_PROJECTED_INPUT_SHA256
             and witness == EXPECTED_WITNESS_SHA256,
             "independent digest differs from the frozen Phase-1 target")
    return {
        "kind": "plan9_independent_margin_core_replay",
        "root_count": checked,
        "all_projected_rows_equal": True,
        "all_witnesses_equal": True,
        "all_packed_spectra_equal": True,
        "projected_input_sha256": projected,
        "witness_sha256": witness,
    }


@lru_cache(maxsize=1)
def phase1_margin_core_report() -> dict[str, object]:
    """Derive and bind every frozen Plan-9 Phase-1 acceptance target."""

    spectra = all_root_port_spectra()
    projected_digest = _projected_digest(spectra)
    witness_digest = _witness_digest(spectra)
    _require(projected_digest == EXPECTED_PROJECTED_INPUT_SHA256,
             "producer projected-input digest changed")
    _require(witness_digest == EXPECTED_WITNESS_SHA256,
             "producer canonical-witness digest changed")
    width_599 = Counter()
    reachability = Counter()
    h_minimum = Counter()
    nu_minimum = Counter()
    incidence = 0
    for spectrum in spectra:
        width_599[sum(widened_margin_domains()[item.goal].layer >= 2
                      for item in spectrum.projections)] += 1
        h_minimum[spectrum.h_min] += 1
        nu_minimum[spectrum.min_nu222] += 1
        for projection in spectrum.projections:
            reachability[projection.reachability_mask_count] += 1
            incidence += projection.nonzero_incidences
    _require(width_599 == Counter({
        1: 7, 2: 168, 3: 1_368, 4: 2_768,
        5: 2_346, 6: 864, 7: 112,
    }), "width-599 root histogram changed")
    _require(reachability == Counter({
        4: 3_584, 5: 23_160, 6: 45_768, 7: 26_717,
    }), "projected reachability histogram changed")
    _require(h_minimum == Counter({6: 7_633}),
             "universal minimum-six theorem changed")
    _require(nu_minimum == Counter({0: 7_369, 1: 240, 2: 24}),
             "minimum 222-count histogram changed")
    _require(sum(len(item.projections) for item in spectra) == 99_229
             and incidence == 1_517_550,
             "root/goal or nonzero-incidence total changed")
    type_count, spectrum_digest = _spectrum_atlas_digest(spectra)
    _require(type_count == 241
             and spectrum_digest == EXPECTED_SPECTRUM_ATLAS_SHA256,
             "exact port-spectrum atlas changed")
    independent = independent_two_route_report()
    return {
        "kind": "plan9_phase1_margin_core",
        "domains": widened_domain_report(),
        "low_seed_domain_incidence": low_seed_domain_incidence_report(),
        "root_structural_summaries": root_structural_summary_report(),
        "root_count": len(spectra),
        "root_goal_rows": 99_229,
        "nonzero_root_column_port_incidences": incidence,
        "multiport_violations": 0,
        "width_599_unmatched_goal_histogram": dict(sorted(width_599.items())),
        "reachability_mask_count_histogram": dict(sorted(reachability.items())),
        "h_min_histogram": dict(sorted(h_minimum.items())),
        "minimum_nu222_histogram": dict(sorted(nu_minimum.items())),
        "projected_input_sha256": projected_digest,
        "canonical_witness_sha256": witness_digest,
        "exact_spectrum_type_count": type_count,
        "exact_spectrum_atlas_sha256": spectrum_digest,
        "two_route": independent,
    }


__all__ = [
    "CURVATURE", "EXPECTED_MASK_PREIMAGE_SHA256",
    "EXPECTED_PROJECTED_INPUT_SHA256", "EXPECTED_SPECTRUM_ATLAS_SHA256",
    "EXPECTED_STRUCTURAL_SUMMARY_SHA256", "EXPECTED_WITNESS_SHA256",
    "ExactMaskPreimage", "MarginChoice", "MarginCoreError",
    "NONLINEAR_PROFILES", "PortWitnessChoice", "ProjectedDomain",
    "RootPortSpectrum", "RootStructuralSummary", "WidenedMarginDomain",
    "all_root_port_spectra", "independent_two_route_report",
    "low_seed_domain_incidence_report", "phase1_margin_core_report",
    "project_root_domains", "root_port_spectrum", "root_structural_summaries",
    "root_structural_summary", "root_structural_summary_report",
    "widened_domain_report",
    "widened_margin_domains",
]
