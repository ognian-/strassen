#!/usr/bin/env python3
"""Reusable compiler for the support-at-most-two ``U3`` column chart.

The compiler deliberately records column-specific data.  Support profiles and
their local state tables are useful annotations, but they are never treated as
proofs that two concrete columns have the same junk or pin behaviour.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations, product
from types import MappingProxyType
from typing import Iterable, Iterator, Mapping, Sequence

from gadget_universe import build_universe, gf2_rank, pop


PROFILE_ORDER = ("111", "112", "121", "122", "211", "212", "221", "222")
EXPECTED_INCIDENCE = (72_441, 17_685, 999)
EXPECTED_PROFILES = (729, 2916, 2916, 11664, 2916, 11664, 11664, 46656)
EXPECTED_JOINT_CAPACITY = (
    (702, 2700, 2700, 9963, 2700, 9963, 9963, 33750),
    (27, 216, 216, 1674, 216, 1674, 1674, 11988),
    (0, 0, 0, 27, 0, 27, 27, 918),
)
U3_COLUMN_COUNT = 91_125
U3_CELL_COUNT = 729
U3_GOAL_COUNT = 27


class U3CompilerError(ValueError):
    """Raised when the canonical chart or a compiler input is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise U3CompilerError(message)


def cell_index(
    a: tuple[int, int], b: tuple[int, int], c: tuple[int, int], *, n: int = 3
) -> int:
    """Return the row-major tensor-cell coordinate used by ``build_universe``."""

    ia = a[0] * n + a[1]
    ib = b[0] * n + b[1]
    ic = c[0] * n + c[1]
    return (ia * n * n + ib) * n * n + ic


def entry_index(factor: int, entry: tuple[int, int], *, n: int = 3) -> int:
    """Return a row-major coordinate in the three-factor entry-sign space."""

    _require(type(factor) is int and 0 <= factor < 3, "factor must be 0, 1, or 2")
    row, column = entry
    _require(0 <= row < n and 0 <= column < n, "entry is outside the matrix factor")
    return factor * n * n + row * n + column


def support_mask(support: Iterable[tuple[int, int]], *, n: int = 3) -> int:
    """Encode one factor support as an ``n*n``-bit row-major mask."""

    output = 0
    for row, column in support:
        _require(0 <= row < n and 0 <= column < n, "support entry is out of range")
        output |= 1 << (row * n + column)
    return output


@lru_cache(maxsize=None)
def support_from_mask(mask: int, *, n: int = 3) -> tuple[tuple[int, int], ...]:
    """Decode a nonzero factor-support mask in canonical row-major order."""

    _require(type(mask) is int and 0 < mask < (1 << (n * n)), "invalid support mask")
    return tuple((position // n, position % n)
                 for position in range(n * n) if (mask >> position) & 1)


def _mask_cells(mask: int) -> tuple[int, ...]:
    output: list[int] = []
    value = mask
    while value:
        bit = value & -value
        output.append(bit.bit_length() - 1)
        value ^= bit
    return tuple(output)


@lru_cache(maxsize=1)
def raw_dictionary() -> tuple[
    tuple[tuple[frozenset[tuple[int, int]], ...], ...],
    tuple[int, ...],
    int,
    tuple[int, ...],
]:
    """Return the canonical U3 dictionary shared by all Phase-2 modules."""

    gadgets, masks, goal, naive, *_ = build_universe(3, cap=2)
    _require(len(gadgets) == len(masks) == U3_COLUMN_COUNT,
             "canonical U3 dictionary size changed")
    _require(pop(goal) == len(naive) == U3_GOAL_COUNT,
             "canonical U3 target changed")
    return tuple(gadgets), tuple(masks), goal, tuple(naive)


@dataclass(frozen=True, slots=True)
class LocalOccurrenceState:
    """One gauge-quotiented occurrence state and all entry-weight witnesses."""

    occurrence_mask: int
    minimum_entry_weight: int
    cost_polynomial: tuple[int, ...]

    def __post_init__(self) -> None:
        _require(type(self.occurrence_mask) is int and self.occurrence_mask >= 0,
                 "local occurrence mask is malformed")
        _require(type(self.minimum_entry_weight) is int
                 and self.minimum_entry_weight >= 0,
                 "local minimum cost is malformed")
        _require(type(self.cost_polynomial) is tuple
                 and all(type(value) is int and value >= 0
                         for value in self.cost_polynomial),
                 "local cost polynomial is malformed")
        _require(self.minimum_entry_weight < len(self.cost_polynomial)
                 and self.cost_polynomial[self.minimum_entry_weight] > 0,
                 "local minimum cost does not occur in its polynomial")


@dataclass(frozen=True, slots=True)
class LocalStateTable:
    """Complete local flat-state table for one of the eight support profiles."""

    profile: str
    side_sizes: tuple[int, int, int]
    entry_variable_count: int
    occurrence_count: int
    rectangle_rows: tuple[int, ...]
    rectangle_codimension: int
    states: tuple[LocalOccurrenceState, ...]

    def __post_init__(self) -> None:
        _require(self.profile in PROFILE_ORDER, "unknown local support profile")
        _require(self.side_sizes == tuple(map(int, self.profile)),
                 "local table sizes disagree with its profile")
        _require(self.entry_variable_count == sum(self.side_sizes),
                 "local entry-variable count changed")
        _require(self.occurrence_count == self.side_sizes[0]
                 * self.side_sizes[1] * self.side_sizes[2],
                 "local occurrence count changed")
        _require(self.rectangle_codimension == len(self.rectangle_rows),
                 "rectangle rows are not stored as an independent basis")
        _require(len(self.states) == 1 << (self.entry_variable_count - 2),
                 "gauge-quotiented local-state cardinality changed")
        _require(tuple(sorted(state.occurrence_mask for state in self.states))
                 == tuple(state.occurrence_mask for state in self.states),
                 "local states are not canonical")

    @property
    def state_by_mask(self) -> Mapping[int, LocalOccurrenceState]:
        return {state.occurrence_mask: state for state in self.states}


def _independent_rows(rows: Iterable[int]) -> tuple[int, ...]:
    basis: dict[int, int] = {}
    for supplied in sorted(set(rows)):
        value = supplied
        while value:
            pivot = value.bit_length() - 1
            if pivot in basis:
                value ^= basis[pivot]
            else:
                basis[pivot] = value
                break
    # Reduced row-echelon form makes the returned table independent of the
    # order in which the geometrically redundant face rectangles were found.
    for pivot in sorted(basis):
        for other in tuple(basis):
            if other != pivot and ((basis[other] >> pivot) & 1):
                basis[other] ^= basis[pivot]
    return tuple(sorted(basis.values()))


def _rectangle_rows(sizes: tuple[int, int, int]) -> tuple[int, ...]:
    def occurrence_index(indices: tuple[int, int, int]) -> int:
        return (indices[0] * sizes[1] + indices[1]) * sizes[2] + indices[2]

    rows: list[int] = []
    for first, second in combinations(range(3), 2):
        if sizes[first] < 2 or sizes[second] < 2:
            continue
        remaining = next(axis for axis in range(3) if axis not in (first, second))
        for fixed in range(sizes[remaining]):
            indices = [0, 0, 0]
            indices[remaining] = fixed
            row = 0
            for left, right in product(range(2), repeat=2):
                indices[first] = left
                indices[second] = right
                row ^= 1 << occurrence_index(tuple(indices))
            rows.append(row)
    return _independent_rows(rows)


def _build_local_state_table(profile: str) -> LocalStateTable:
    _require(profile in PROFILE_ORDER, "unknown local support profile")
    sizes = tuple(map(int, profile))
    offsets = (0, sizes[0], sizes[0] + sizes[1])
    variable_count = sum(sizes)
    occurrence_count = sizes[0] * sizes[1] * sizes[2]
    polynomials: dict[int, Counter[int]] = defaultdict(Counter)
    for assignment in range(1 << variable_count):
        occurrence_mask = 0
        occurrence = 0
        for a, b, c in product(*(range(size) for size in sizes)):
            sign = ((assignment >> (offsets[0] + a))
                    ^ (assignment >> (offsets[1] + b))
                    ^ (assignment >> (offsets[2] + c))) & 1
            occurrence_mask |= sign << occurrence
            occurrence += 1
        polynomials[occurrence_mask][pop(assignment)] += 1

    states = []
    for occurrence_mask in sorted(polynomials):
        counter = polynomials[occurrence_mask]
        polynomial = tuple(counter[weight] for weight in range(variable_count + 1))
        states.append(LocalOccurrenceState(
            occurrence_mask,
            min(weight for weight, count in counter.items() if count),
            polynomial,
        ))
    rows = _rectangle_rows(sizes)
    expected_codimension = occurrence_count - (variable_count - 2)
    _require(len(rows) == expected_codimension,
             f"rectangle codimension changed for profile {profile}")
    _require(all(not (pop(row & state.occurrence_mask) & 1)
                 for row in rows for state in states),
             f"rectangle row does not annihilate profile {profile}")
    _require(sum(sum(state.cost_polynomial) for state in states)
             == 1 << variable_count,
             f"local cost polynomials do not cover profile {profile}")
    return LocalStateTable(
        profile, sizes, variable_count, occurrence_count, rows,
        expected_codimension, tuple(states),
    )


@lru_cache(maxsize=1)
def local_state_tables() -> tuple[LocalStateTable, ...]:
    """Return the complete eight-profile flat-state tables."""

    tables = tuple(_build_local_state_table(profile) for profile in PROFILE_ORDER)
    _require(tuple(table.rectangle_codimension for table in tables)
             == (0, 0, 0, 1, 0, 1, 1, 4),
             "profile curvature codimensions changed")
    return tables


def local_state_table(profile: str) -> LocalStateTable:
    """Return one memoized table by profile name."""

    _require(profile in PROFILE_ORDER, "unknown local support profile")
    return local_state_tables()[PROFILE_ORDER.index(profile)]


@dataclass(frozen=True, slots=True)
class ColumnRecord:
    """Compact immutable annotation record for one canonical U3 column."""

    index: int
    factor_support_masks: tuple[int, int, int]
    expansion_mask: int
    box_cells: tuple[int, ...]
    goal_bucket: int
    goal_pins: tuple[int, ...]
    junk_cells: tuple[int, ...]
    profile_index: int
    local_state_reference: int

    def __post_init__(self) -> None:
        _require(type(self.index) is int and 0 <= self.index < U3_COLUMN_COUNT,
                 "column index is outside the U3 chart")
        _require(type(self.factor_support_masks) is tuple
                 and len(self.factor_support_masks) == 3,
                 "column factor supports are malformed")
        _require(all(pop(mask) in (1, 2) for mask in self.factor_support_masks),
                 "column support exceeds the cap-two chart")
        _require(type(self.expansion_mask) is int and self.expansion_mask > 0,
                 "column expansion mask is malformed")
        _require(self.box_cells == tuple(sorted(self.box_cells))
                 and len(self.box_cells) == pop(self.expansion_mask),
                 "column box-cell list disagrees with its expansion mask")
        _require(self.goal_bucket == len(self.goal_pins) in (0, 1, 2),
                 "column goal bucket disagrees with its pins")
        _require(not (set(self.goal_pins) & set(self.junk_cells))
                 and tuple(sorted(self.goal_pins + self.junk_cells)) == self.box_cells,
                 "column goal/junk partition is malformed")
        _require(0 <= self.profile_index < len(PROFILE_ORDER)
                 and self.local_state_reference == self.profile_index,
                 "column profile/local-state reference is malformed")

    @property
    def factor_supports(self) -> tuple[tuple[tuple[int, int], ...], ...]:
        return tuple(support_from_mask(mask) for mask in self.factor_support_masks)

    @property
    def profile(self) -> str:
        return PROFILE_ORDER[self.profile_index]

    @property
    def local_rectangle_rows(self) -> tuple[int, ...]:
        return local_state_tables()[self.local_state_reference].rectangle_rows

    @property
    def local_rectangle_codimension(self) -> int:
        return local_state_tables()[self.local_state_reference].rectangle_codimension

    @property
    def local_states(self) -> tuple[LocalOccurrenceState, ...]:
        return local_state_tables()[self.local_state_reference].states

    @property
    def goal_pair_key(self) -> tuple[int, int] | None:
        return self.goal_pins if self.goal_bucket == 2 else None  # type: ignore[return-value]

    @property
    def port_cells(self) -> tuple[int, ...]:
        """Return the concrete seed ports; empty for non-seed columns."""

        return self.junk_cells if self.goal_bucket == 2 else ()


@lru_cache(maxsize=1)
def compile_columns() -> tuple[ColumnRecord, ...]:
    """Compile and verify all 91,125 canonical U3 column records once."""

    gadgets, masks, goal, _ = raw_dictionary()
    tables = local_state_tables()
    records: list[ColumnRecord] = []
    incidence = Counter()
    profiles = Counter()
    joint = Counter()
    for index, (gadget, mask) in enumerate(zip(gadgets, masks)):
        cells = _mask_cells(mask)
        goal_pins = tuple(cell for cell in cells if (goal >> cell) & 1)
        junk_cells = tuple(cell for cell in cells if not ((goal >> cell) & 1))
        profile = "".join(str(len(side)) for side in gadget)
        profile_index = PROFILE_ORDER.index(profile)
        factor_masks = tuple(support_mask(side) for side in gadget)
        record = ColumnRecord(
            index,
            factor_masks,  # type: ignore[arg-type]
            mask,
            cells,
            len(goal_pins),
            goal_pins,
            junk_cells,
            profile_index,
            profile_index,
        )
        _require(len(record.box_cells) == tables[profile_index].occurrence_count,
                 "column box size disagrees with its local table")
        records.append(record)
        incidence[record.goal_bucket] += 1
        profiles[profile] += 1
        joint[(record.goal_bucket, profile_index)] += 1

    _require(tuple(incidence[index] for index in range(3)) == EXPECTED_INCIDENCE,
             "compiled incidence buckets changed")
    _require(tuple(profiles[profile] for profile in PROFILE_ORDER) == EXPECTED_PROFILES,
             "compiled support-profile totals changed")
    _require(tuple(tuple(joint[(bucket, profile)] for profile in range(8))
                   for bucket in range(3)) == EXPECTED_JOINT_CAPACITY,
             "compiled joint incidence/profile capacities changed")
    return tuple(records)


@lru_cache(maxsize=1)
def seed_pair_index() -> Mapping[tuple[int, int], tuple[int, ...]]:
    """Map each concrete two-goal pin pair to its canonical seed columns."""

    by_pair: dict[tuple[int, int], list[int]] = defaultdict(list)
    for record in compile_columns():
        if record.goal_bucket == 2:
            by_pair[record.goal_pins].append(record.index)  # type: ignore[arg-type]
    return MappingProxyType({
        pair: tuple(indices) for pair, indices in sorted(by_pair.items())
    })


@lru_cache(maxsize=1)
def cell_to_columns() -> tuple[int, ...]:
    """Return 729 bitsets of all canonical columns touching each tensor cell."""

    inverted = [0] * U3_CELL_COUNT
    for record in compile_columns():
        bit = 1 << record.index
        for cell in record.box_cells:
            inverted[cell] |= bit
    return tuple(inverted)


def iter_profile_histograms(
    counts: Sequence[int], *, total: int | None = None
) -> Iterator[tuple[int, ...]]:
    """Stream bounded eight-profile histograms without attaching false semantics.

    This generic helper is intentionally only a coarse inventory primitive.  It
    knows profile capacities and a requested slot total; it does not know goal
    positions, junk compatibility, or sign-row dependencies.
    """

    capacities = tuple(counts)
    _require(len(capacities) == len(PROFILE_ORDER)
             and all(type(value) is int and value >= 0 for value in capacities),
             "profile capacities must be eight nonnegative integers")
    requested = sum(capacities) if total is None else total
    _require(type(requested) is int and 0 <= requested <= sum(capacities),
             "histogram total is outside its capacities")

    prefix = [0] * len(capacities)

    def visit(position: int, remaining: int) -> Iterator[tuple[int, ...]]:
        if position == len(capacities) - 1:
            if remaining <= capacities[position]:
                prefix[position] = remaining
                yield tuple(prefix)
            return
        lower = max(0, remaining - sum(capacities[position + 1:]))
        upper = min(capacities[position], remaining)
        for value in range(lower, upper + 1):
            prefix[position] = value
            yield from visit(position + 1, remaining - value)

    yield from visit(0, requested)


def compiler_summary(*, include_rank: bool = True) -> dict[str, object]:
    """Return exact compiler counts and local-table annotations."""

    records = compile_columns()
    _, masks, goal, naive = raw_dictionary()
    pair_index = seed_pair_index()
    profile_counts = Counter(record.profile for record in records)
    incidence = Counter(record.goal_bucket for record in records)
    joint = tuple(tuple(sum(record.goal_bucket == bucket
                            and record.profile_index == profile
                            for record in records)
                        for profile in range(8)) for bucket in range(3))
    result: dict[str, object] = {
        "schema": "U3-COMPILER-V1",
        "column_count": len(records),
        "cell_count": U3_CELL_COUNT,
        "target_weight": pop(goal),
        "naive_column_count": len(naive),
        "incidence_buckets": [incidence[index] for index in range(3)],
        "profile_order": list(PROFILE_ORDER),
        "profile_sizes": [profile_counts[profile] for profile in PROFILE_ORDER],
        "joint_capacity": [list(row) for row in joint],
        "local_tables": [{
            "profile": table.profile,
            "entry_variables": table.entry_variable_count,
            "occurrences": table.occurrence_count,
            "rectangle_codimension": table.rectangle_codimension,
            "flat_state_count": len(table.states),
        } for table in local_state_tables()],
        "seed_column_count": sum(map(len, pair_index.values())),
        "seed_goal_pair_count": len(pair_index),
        "seed_pair_multiplicity_histogram": {
            str(size): count
            for size, count in sorted(Counter(map(len, pair_index.values())).items())
        },
        "claims": {
            "profiles_are_annotations_only": True,
            "ports_are_not_a_completeness_filter": True,
        },
    }
    if include_rank:
        rank = gf2_rank(masks)
        _require(rank == U3_CELL_COUNT, "compiled expansion map is not surjective")
        result["syndrome_rank"] = rank
        result["kernel_dimension"] = len(masks) - rank
    return result


__all__ = [
    "ColumnRecord", "LocalOccurrenceState", "LocalStateTable", "PROFILE_ORDER",
    "U3CompilerError", "cell_index", "cell_to_columns", "compile_columns",
    "compiler_summary", "entry_index", "iter_profile_histograms",
    "local_state_table", "local_state_tables", "raw_dictionary",
    "seed_pair_index", "support_from_mask", "support_mask",
]
