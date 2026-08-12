"""Exact precursor-distance compiler for Plan 12's ``J.1m8-2B`` fiber.

For a six-port core with off-port XOR ``rho`` and an unused-goal zero-port
buffer ``b``, the precursor is ``p = rho ^ b``.  Any genuine two-buffer
completion has *both* buffer precursors of weight at most eleven.  This module
compiles that literal relation before constructing buffer pairs or flexible
factors.

The production index uses Python-integer bitsets over canonical root-local
buffer IDs.  A direct full-mask scan and a combination/subset route remain
independent controls.  Plan-11 profile buckets are merged only for the query;
every source refinement and concrete multiplicity remains replayable.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations
from math import ceil
from typing import Iterable, Sequence

from u3_anchor import AnchoredRoot, anchored_roots
from u3_branch import stable_digest
from u3_j1m6 import J1M6Problem, core_at, problem_from_root
from u3_j1m7_buffers import (
    RootBufferCatalog,
    SeedBoundaryZeroBuffer,
    root_buffer_catalog,
)
from u3_plan11_core import (
    PLAN11_ACCEPTED_WEIGHTS,
    PLAN11_RESIDUAL_THRESHOLD,
    Plan11CoreBucket,
    Plan11CoreCensus,
    aggregate_six_port_cores,
    verify_core_census,
)


PLAN12_PRECURSOR_RADIUS = 11
PLAN12_DISTANCE_BANDS = (1, 3, 5, 7, 9, 11)
PLAN12_FLEXIBLE_DEMAND_WEIGHTS = (0, 2, 4)
PLAN12_BUFFER_SIZES = (3, 7)


class Plan12PrecursorError(ValueError):
    """A precursor theorem input, shadow, index, or witness is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan12PrecursorError(message)


def _is_digest(value: object) -> bool:
    return (
        type(value) is str
        and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _mask_cells(mask: int) -> tuple[int, ...]:
    _require(type(mask) is int and mask >= 0, "cell mask is malformed")
    output = []
    value = mask
    while value:
        bit = value & -value
        output.append(bit.bit_length() - 1)
        value ^= bit
    return tuple(output)


def precursor_overlap_floor(
    residual_weight: int,
    buffer_size: int,
    *,
    radius: int = PLAN12_PRECURSOR_RADIUS,
) -> int:
    """Return the exact overlap floor for ``|rho XOR b| <= radius``.

    A result greater than ``min(residual_weight, buffer_size)`` denotes an
    impossible lane.  The function is intentionally generic so the inherited
    empty residual-8/10 bands remain covered by the implementation theorem.
    """

    _require(
        type(residual_weight) is int
        and residual_weight >= 0
        and type(buffer_size) is int
        and buffer_size >= 0
        and type(radius) is int
        and radius >= 0,
        "overlap-floor coordinates must be nonnegative integers",
    )
    return max(0, ceil((residual_weight + buffer_size - radius) / 2))


def precursor_distance(residual_mask: int, buffer_mask: int) -> int:
    _require(
        type(residual_mask) is int
        and residual_mask >= 0
        and type(buffer_mask) is int
        and buffer_mask >= 0,
        "precursor distance needs two literal masks",
    )
    return (residual_mask ^ buffer_mask).bit_count()


def two_sided_precursor_distances(
    residual_mask: int,
    first_buffer_mask: int,
    second_buffer_mask: int,
    flexible_mask: int,
) -> tuple[int, int]:
    """Verify one support equation and return its two bounded distances."""

    masks = (
        residual_mask, first_buffer_mask, second_buffer_mask, flexible_mask,
    )
    _require(
        all(type(mask) is int and mask >= 0 for mask in masks),
        "two-sided precursor equation contains a malformed mask",
    )
    _require(
        residual_mask.bit_count() % 2 == 0
        and first_buffer_mask.bit_count() in PLAN12_BUFFER_SIZES
        and second_buffer_mask.bit_count() in PLAN12_BUFFER_SIZES
        and flexible_mask.bit_count() in PLAN12_FLEXIBLE_DEMAND_WEIGHTS,
        "two-sided precursor equation violates its parity/size contract",
    )
    _require(
        residual_mask ^ first_buffer_mask ^ second_buffer_mask ^ flexible_mask
        == 0,
        "two-sided precursor masks do not close",
    )
    distances = (
        precursor_distance(residual_mask, first_buffer_mask),
        precursor_distance(residual_mask, second_buffer_mask),
    )
    _require(
        max(distances) <= PLAN12_PRECURSOR_RADIUS,
        "a closed two-buffer equation escaped the radius-eleven theorem",
    )
    return distances


def threshold18_is_complete_for_radius11(
    residual_weight: int,
    *,
    maximum_buffer_size: int = 7,
) -> bool:
    """Whether a residual band can possibly contain a radius-11 precursor."""

    _require(
        type(residual_weight) is int
        and residual_weight >= 0
        and type(maximum_buffer_size) is int
        and maximum_buffer_size >= 0,
        "threshold-completeness coordinates are malformed",
    )
    return residual_weight - maximum_buffer_size <= PLAN12_PRECURSOR_RADIUS


@dataclass(frozen=True, slots=True)
class PrecursorSourceRef:
    """Lossless reference from a geometric shadow to one Plan-11 bucket."""

    bucket_sha256: str
    profiles: tuple[str, ...]
    nu_c: int
    multiplicity: int
    first_ordinal: int
    first_columns: tuple[int, ...]
    first_goal_assignment: tuple[int, ...]
    first_core_sha256: str

    def __post_init__(self) -> None:
        _require(
            _is_digest(self.bucket_sha256)
            and _is_digest(self.first_core_sha256)
            and type(self.profiles) is tuple
            and len(self.profiles) == 6
            and self.nu_c == self.profiles.count("222")
            and type(self.multiplicity) is int
            and self.multiplicity > 0
            and type(self.first_ordinal) is int
            and self.first_ordinal >= 0
            and len(self.first_columns) == len(set(self.first_columns)) == 6
            and len(self.first_goal_assignment) == 6,
            "precursor source refinement is malformed",
        )

    @classmethod
    def from_bucket(cls, bucket: Plan11CoreBucket) -> "PrecursorSourceRef":
        _require(type(bucket) is Plan11CoreBucket, "source bucket is untyped")
        return cls(
            bucket.bucket_sha256,
            bucket.profiles,
            bucket.nu_c,
            bucket.multiplicity,
            bucket.first_ordinal,
            bucket.first_columns,
            bucket.first_goal_assignment,
            bucket.first_core_sha256,
        )

    def matches_bucket(self, bucket: Plan11CoreBucket) -> bool:
        return (
            type(bucket) is Plan11CoreBucket
            and self == PrecursorSourceRef.from_bucket(bucket)
        )

    def to_data(self) -> dict[str, object]:
        return {
            "bucket_sha256": self.bucket_sha256,
            "profiles": list(self.profiles),
            "nu_c": self.nu_c,
            "multiplicity": self.multiplicity,
            "first_ordinal": self.first_ordinal,
            "first_columns": list(self.first_columns),
            "first_goal_assignment": list(self.first_goal_assignment),
            "first_core_sha256": self.first_core_sha256,
        }


@dataclass(frozen=True, slots=True)
class PrecursorShadow:
    """The exact query quotient ``(root,U,rho,weight)``."""

    problem_sha256: str
    root_ordinal: int
    used_goals: tuple[int, ...]
    rho_mask: int
    residual_weight: int
    sources: tuple[PrecursorSourceRef, ...]

    def __post_init__(self) -> None:
        _require(
            _is_digest(self.problem_sha256)
            and type(self.root_ordinal) is int
            and self.root_ordinal >= 0
            and self.used_goals == tuple(sorted(set(self.used_goals)))
            and len(self.used_goals) == 6
            and type(self.rho_mask) is int
            and self.rho_mask >= 0
            and self.residual_weight == self.rho_mask.bit_count()
            and self.residual_weight in PLAN11_ACCEPTED_WEIGHTS
            and type(self.sources) is tuple
            and bool(self.sources)
            and all(type(source) is PrecursorSourceRef for source in self.sources)
            and self.sources == tuple(sorted(
                self.sources,
                key=lambda source: (
                    source.profiles, source.nu_c, source.bucket_sha256,
                ),
            ))
            and len({source.bucket_sha256 for source in self.sources})
            == len(self.sources),
            "precursor shadow or its source refinement is malformed",
        )
        _require(
            all(
                tuple(sorted(source.first_goal_assignment)) == self.used_goals
                for source in self.sources
            ),
            "precursor source refinement changed its used-goal set",
        )

    @property
    def multiplicity(self) -> int:
        return sum(source.multiplicity for source in self.sources)

    @property
    def shadow_sha256(self) -> str:
        return stable_digest(self.to_data())

    @property
    def key(self) -> tuple[object, ...]:
        return self.used_goals, self.rho_mask, self.residual_weight

    def to_data(self) -> dict[str, object]:
        return {
            "schema": "plan12_precursor_shadow_v1",
            "problem_sha256": self.problem_sha256,
            "root_ordinal": self.root_ordinal,
            "used_goals": list(self.used_goals),
            "rho_cells": list(_mask_cells(self.rho_mask)),
            "residual_weight": self.residual_weight,
            "multiplicity": self.multiplicity,
            "sources": [source.to_data() for source in self.sources],
        }


def precursor_shadows(
    census: Plan11CoreCensus,
    *,
    verify: bool = True,
) -> tuple[PrecursorShadow, ...]:
    """Merge only the profile decoration of exact Plan-11 buckets."""

    _require(type(census) is Plan11CoreCensus, "shadow compiler needs a census")
    _require(type(verify) is bool, "shadow verification flag is malformed")
    if verify:
        verify_core_census(census.root_ordinal, census)
    grouped: dict[
        tuple[tuple[int, ...], int, int], list[PrecursorSourceRef]
    ] = defaultdict(list)
    for bucket in census.buckets:
        grouped[
            (bucket.used_goals, bucket.rho_mask, bucket.residual_weight)
        ].append(PrecursorSourceRef.from_bucket(bucket))
    shadows = tuple(sorted((
        PrecursorShadow(
            census.problem_sha256,
            census.root_ordinal,
            used,
            rho,
            weight,
            tuple(sorted(sources, key=lambda source: (
                source.profiles, source.nu_c, source.bucket_sha256,
            ))),
        )
        for (used, rho, weight), sources in grouped.items()
    ), key=lambda shadow: shadow.key))
    _require(
        sum(shadow.multiplicity for shadow in shadows)
        == census.retained_core_count
        and sum(len(shadow.sources) for shadow in shadows)
        == census.bucket_count,
        "precursor shadow quotient lost source buckets or multiplicity",
    )
    return shadows


class RootBufferIncidenceIndex:
    """Root-local size/goal/cell postings over canonical literal buffers."""

    __slots__ = (
        "root_ordinal", "catalog_sha256", "buffers", "_by_size",
        "_by_goal", "_by_cell", "_universe",
    )

    def __init__(self, catalog: RootBufferCatalog):
        _require(type(catalog) is RootBufferCatalog, "incidence index needs a catalog")
        buffers = tuple(sorted(catalog.buffers, key=lambda item: (
            item.goal, item.column,
        )))
        _require(
            len({(item.goal, item.column) for item in buffers}) == len(buffers),
            "incidence index repeats a root-local buffer identity",
        )
        self.root_ordinal = catalog.root_ordinal
        self.catalog_sha256 = catalog.literal_catalog_sha256
        self.buffers = buffers
        by_size: dict[int, int] = defaultdict(int)
        by_goal: dict[int, int] = defaultdict(int)
        by_cell: dict[tuple[int, int], int] = defaultdict(int)
        for identifier, buffer in enumerate(buffers):
            bit = 1 << identifier
            by_size[buffer.mask_size] |= bit
            by_goal[buffer.goal] |= bit
            for cell in buffer.junk_cells:
                by_cell[(buffer.mask_size, cell)] |= bit
        _require(set(by_size) == set(PLAN12_BUFFER_SIZES),
                 "root buffer sizes changed")
        self._by_size = dict(by_size)
        self._by_goal = dict(by_goal)
        self._by_cell = dict(by_cell)
        self._universe = (1 << len(buffers)) - 1

    @property
    def index_sha256(self) -> str:
        return stable_digest({
            "schema": "plan12_root_buffer_incidence_index_v1",
            "root_ordinal": self.root_ordinal,
            "catalog_sha256": self.catalog_sha256,
            "rows": [[item.goal, item.column, item.mask_size,
                      list(item.junk_cells)] for item in self.buffers],
        })

    def _goal_filter(self, allowed_goals: Iterable[int] | None) -> int:
        if allowed_goals is None:
            return self._universe
        goals = tuple(allowed_goals)
        _require(
            goals == tuple(sorted(set(goals)))
            and all(type(goal) is int for goal in goals),
            "incidence goal filter is noncanonical",
        )
        output = 0
        for goal in goals:
            output |= self._by_goal.get(goal, 0)
        return output

    def overlap_layers(
        self,
        residual_mask: int,
        buffer_size: int,
        *,
        allowed_goals: Iterable[int] | None = None,
    ) -> tuple[int, ...]:
        """Return nested bitsets: layer ``j`` means overlap at least ``j``."""

        _require(
            type(residual_mask) is int
            and residual_mask >= 0
            and buffer_size in PLAN12_BUFFER_SIZES,
            "overlap-layer query is malformed",
        )
        maximum = min(residual_mask.bit_count(), buffer_size)
        size_universe = self._by_size[buffer_size] & self._goal_filter(allowed_goals)
        layers = [size_universe] + [0] * (maximum + 1)
        for cell in _mask_cells(residual_mask):
            posting = self._by_cell.get((buffer_size, cell), 0) & size_universe
            for overlap in range(maximum, 0, -1):
                layers[overlap] |= layers[overlap - 1] & posting
        _require(
            all((layers[index + 1] & ~layers[index]) == 0
                for index in range(len(layers) - 1)),
            "overlap threshold layers are not nested",
        )
        return tuple(layers)

    def decode(self, bitset: int) -> tuple[SeedBoundaryZeroBuffer, ...]:
        _require(type(bitset) is int and bitset >= 0
                 and not (bitset & ~self._universe),
                 "incidence bitset lies outside its root catalog")
        output = []
        value = bitset
        while value:
            bit = value & -value
            output.append(self.buffers[bit.bit_length() - 1])
            value ^= bit
        return tuple(output)

    def at_least_k_buffers(
        self,
        residual_mask: int,
        buffer_size: int,
        minimum_overlap: int,
        *,
        allowed_goals: Iterable[int] | None = None,
    ) -> tuple[SeedBoundaryZeroBuffer, ...]:
        _require(type(minimum_overlap) is int and minimum_overlap >= 0,
                 "minimum overlap is malformed")
        layers = self.overlap_layers(
            residual_mask, buffer_size, allowed_goals=allowed_goals,
        )
        return () if minimum_overlap >= len(layers) else self.decode(
            layers[minimum_overlap]
        )

    def exact_overlap_buffers(
        self,
        residual_mask: int,
        buffer_size: int,
        overlap: int,
        *,
        allowed_goals: Iterable[int] | None = None,
    ) -> tuple[SeedBoundaryZeroBuffer, ...]:
        _require(type(overlap) is int and overlap >= 0,
                 "exact overlap is malformed")
        layers = self.overlap_layers(
            residual_mask, buffer_size, allowed_goals=allowed_goals,
        )
        if overlap >= len(layers):
            return ()
        exact = layers[overlap]
        if overlap + 1 < len(layers):
            exact &= ~layers[overlap + 1]
        return self.decode(exact)

    def hamming_shell_buffers(
        self,
        residual_mask: int,
        buffer_size: int,
        distance: int,
        *,
        allowed_goals: Iterable[int] | None = None,
    ) -> tuple[SeedBoundaryZeroBuffer, ...]:
        _require(type(distance) is int and distance >= 0,
                 "Hamming-shell distance is malformed")
        numerator = residual_mask.bit_count() + buffer_size - distance
        if numerator < 0 or numerator % 2:
            return ()
        overlap = numerator // 2
        return self.exact_overlap_buffers(
            residual_mask, buffer_size, overlap, allowed_goals=allowed_goals,
        )


def root_buffer_incidence_index(
    root_or_catalog: int | RootBufferCatalog,
) -> RootBufferIncidenceIndex:
    if type(root_or_catalog) is int:
        roots = anchored_roots()
        _require(0 <= root_or_catalog < len(roots), "index root is out of range")
        catalog = root_buffer_catalog(root_or_catalog)
    else:
        _require(type(root_or_catalog) is RootBufferCatalog,
                 "index needs a root ordinal or catalog")
        catalog = root_or_catalog
        canonical = root_buffer_catalog(catalog.root_ordinal)
        _require(catalog == canonical, "incidence index rejected a forged catalog")
    return RootBufferIncidenceIndex(catalog)


def _allowed_goals(index: RootBufferIncidenceIndex, used_goals: Sequence[int]) -> tuple[int, ...]:
    catalog = root_buffer_catalog(index.root_ordinal)
    used = tuple(used_goals)
    _require(used == tuple(sorted(set(used))) and len(used) == 6,
             "precursor used-goal set is malformed")
    _require(set(used) <= set(catalog.unmatched_goals),
             "precursor used-goal set is foreign to its root")
    return tuple(goal for goal in catalog.unmatched_goals if goal not in used)


def indexed_precursor_buffers(
    index: RootBufferIncidenceIndex,
    used_goals: Sequence[int],
    residual_mask: int,
    *,
    radius: int = PLAN12_PRECURSOR_RADIUS,
) -> tuple[SeedBoundaryZeroBuffer, ...]:
    """Production radius query using exact threshold bitsets."""

    allowed = _allowed_goals(index, used_goals)
    output = []
    weight = residual_mask.bit_count()
    for size in PLAN12_BUFFER_SIZES:
        floor = precursor_overlap_floor(weight, size, radius=radius)
        output.extend(index.at_least_k_buffers(
            residual_mask, size, floor, allowed_goals=allowed,
        ))
    typed = tuple(sorted(output, key=lambda item: (item.goal, item.column)))
    _require(
        len({(item.goal, item.column) for item in typed}) == len(typed)
        and all(precursor_distance(residual_mask, item.junk_mask) <= radius
                for item in typed),
        "indexed precursor query duplicated or falsely admitted a buffer",
    )
    return typed


def direct_precursor_buffers(
    index: RootBufferIncidenceIndex,
    used_goals: Sequence[int],
    residual_mask: int,
    *,
    radius: int = PLAN12_PRECURSOR_RADIUS,
) -> tuple[SeedBoundaryZeroBuffer, ...]:
    """Independent literal full-mask scan."""

    allowed = set(_allowed_goals(index, used_goals))
    return tuple(
        item for item in index.buffers
        if item.goal in allowed
        and precursor_distance(residual_mask, item.junk_mask) <= radius
    )


def subset_precursor_buffers(
    index: RootBufferIncidenceIndex,
    used_goals: Sequence[int],
    residual_mask: int,
    *,
    radius: int = PLAN12_PRECURSOR_RADIUS,
) -> tuple[SeedBoundaryZeroBuffer, ...]:
    """Combination/subset reference route, deduplicated by literal ID."""

    allowed = _allowed_goals(index, used_goals)
    allowed_bits = index._goal_filter(allowed)
    residual_cells = _mask_cells(residual_mask)
    selected = 0
    for size in PLAN12_BUFFER_SIZES:
        floor = precursor_overlap_floor(len(residual_cells), size, radius=radius)
        if floor > min(size, len(residual_cells)):
            continue
        size_bits = index._by_size[size] & allowed_bits
        if floor == 0:
            selected |= size_bits
            continue
        for cells in combinations(residual_cells, floor):
            hits = size_bits
            for cell in cells:
                hits &= index._by_cell.get((size, cell), 0)
                if not hits:
                    break
            selected |= hits
    output = index.decode(selected)
    _require(
        all(precursor_distance(residual_mask, item.junk_mask) <= radius
            for item in output),
        "subset precursor route emitted a false literal",
    )
    return output


@dataclass(frozen=True, slots=True)
class PrecursorWitness:
    """Literal first core/buffer address for one distance observation."""

    root_ordinal: int
    problem_sha256: str
    shadow_sha256: str
    source_bucket_sha256: str
    core_ordinal: int
    core_columns: tuple[int, ...]
    used_goals: tuple[int, ...]
    rho_mask: int
    buffer_goal: int
    buffer_column: int
    buffer_mask: int
    overlap: int
    precursor_mask: int
    distance: int

    def __post_init__(self) -> None:
        _require(
            type(self.root_ordinal) is int
            and self.root_ordinal >= 0
            and _is_digest(self.problem_sha256)
            and _is_digest(self.shadow_sha256)
            and _is_digest(self.source_bucket_sha256)
            and type(self.core_ordinal) is int
            and self.core_ordinal >= 0
            and len(self.core_columns) == len(set(self.core_columns)) == 6
            and self.used_goals == tuple(sorted(set(self.used_goals)))
            and len(self.used_goals) == 6
            and type(self.buffer_goal) is int
            and self.buffer_goal not in self.used_goals
            and type(self.buffer_column) is int
            and self.buffer_column >= 0
            and self.overlap == (self.rho_mask & self.buffer_mask).bit_count()
            and self.precursor_mask == self.rho_mask ^ self.buffer_mask
            and self.distance == self.precursor_mask.bit_count(),
            "precursor witness is malformed",
        )

    @property
    def witness_sha256(self) -> str:
        return stable_digest(self.to_data())

    def to_data(self) -> dict[str, object]:
        return {
            "schema": "plan12_precursor_witness_v1",
            "root_ordinal": self.root_ordinal,
            "problem_sha256": self.problem_sha256,
            "shadow_sha256": self.shadow_sha256,
            "source_bucket_sha256": self.source_bucket_sha256,
            "core_ordinal": self.core_ordinal,
            "core_columns": list(self.core_columns),
            "used_goals": list(self.used_goals),
            "rho_cells": list(_mask_cells(self.rho_mask)),
            "buffer_goal": self.buffer_goal,
            "buffer_column": self.buffer_column,
            "buffer_cells": list(_mask_cells(self.buffer_mask)),
            "overlap": self.overlap,
            "precursor_cells": list(_mask_cells(self.precursor_mask)),
            "distance": self.distance,
        }


def replay_precursor_witness(
    witness: PrecursorWitness,
    census: Plan11CoreCensus | None = None,
) -> bool:
    """Reconstruct a witness from live core and buffer dictionaries."""

    _require(type(witness) is PrecursorWitness, "precursor witness is untyped")
    roots = anchored_roots()
    _require(0 <= witness.root_ordinal < len(roots), "witness root is out of range")
    problem = problem_from_root(roots[witness.root_ordinal])
    _require(problem.problem_sha256 == witness.problem_sha256,
             "witness problem digest is foreign")
    core = core_at(problem, witness.core_ordinal)
    _require(
        core.columns == witness.core_columns
        and tuple(sorted(core.goals)) == witness.used_goals
        and core.rho_mask == witness.rho_mask,
        "witness core does not replay",
    )
    catalog = root_buffer_catalog(witness.root_ordinal)
    buffer = next((item for item in catalog.buffers
                   if item.column == witness.buffer_column), None)
    _require(
        buffer is not None
        and buffer.goal == witness.buffer_goal
        and buffer.junk_mask == witness.buffer_mask
        and buffer.goal not in witness.used_goals,
        "witness buffer does not replay",
    )
    if census is not None:
        _require(
            type(census) is Plan11CoreCensus
            and census.root_ordinal == witness.root_ordinal,
            "witness census is foreign",
        )
        shadows = {shadow.shadow_sha256: shadow
                   for shadow in precursor_shadows(census)}
        shadow = shadows.get(witness.shadow_sha256)
        _require(
            shadow is not None
            and any(source.bucket_sha256 == witness.source_bucket_sha256
                    for source in shadow.sources),
            "witness shadow/source refinement is absent",
        )
    return True


@dataclass(frozen=True, slots=True)
class PrecursorIncidence:
    """One exact radius-11 shadow/buffer incidence."""

    root_ordinal: int
    shadow_sha256: str
    used_goals: tuple[int, ...]
    rho_mask: int
    shadow_multiplicity: int
    source_bucket_count: int
    buffer_goal: int
    buffer_column: int
    buffer_profile: str
    buffer_mask: int
    buffer_size: int
    overlap: int
    precursor_mask: int
    distance: int
    witness: PrecursorWitness

    def __post_init__(self) -> None:
        _require(
            type(self.root_ordinal) is int
            and self.root_ordinal >= 0
            and _is_digest(self.shadow_sha256)
            and self.used_goals == tuple(sorted(set(self.used_goals)))
            and len(self.used_goals) == 6
            and type(self.shadow_multiplicity) is int
            and self.shadow_multiplicity > 0
            and type(self.source_bucket_count) is int
            and self.source_bucket_count > 0
            and self.buffer_goal not in self.used_goals
            and self.buffer_size == self.buffer_mask.bit_count()
            and self.buffer_size in PLAN12_BUFFER_SIZES
            and self.overlap == (self.rho_mask & self.buffer_mask).bit_count()
            and self.precursor_mask == self.rho_mask ^ self.buffer_mask
            and self.distance == self.precursor_mask.bit_count()
            and self.distance in PLAN12_DISTANCE_BANDS
            and type(self.witness) is PrecursorWitness
            and self.witness.shadow_sha256 == self.shadow_sha256
            and self.witness.buffer_column == self.buffer_column,
            "precursor incidence is malformed",
        )

    def to_data(self) -> dict[str, object]:
        return {
            "shadow_sha256": self.shadow_sha256,
            "used_goals": list(self.used_goals),
            "rho_cells": list(_mask_cells(self.rho_mask)),
            "shadow_multiplicity": self.shadow_multiplicity,
            "source_bucket_count": self.source_bucket_count,
            "buffer_goal": self.buffer_goal,
            "buffer_column": self.buffer_column,
            "buffer_profile": self.buffer_profile,
            "buffer_cells": list(_mask_cells(self.buffer_mask)),
            "buffer_size": self.buffer_size,
            "overlap": self.overlap,
            "precursor_cells": list(_mask_cells(self.precursor_mask)),
            "distance": self.distance,
            "witness": self.witness.to_data(),
        }


@dataclass(frozen=True, slots=True)
class RootPrecursorReport:
    """Exact complete-root precursor census plus literal diagnostics."""

    root_ordinal: int
    problem_sha256: str
    catalog_sha256: str
    census_sha256: str
    complete_root: bool
    total_core_count: int
    processed_core_count: int
    permanent_pruned_core_count: int
    visited_leaf_count: int
    retained_core_count: int
    source_bucket_count: int
    shadow_count: int
    residual_weight_histogram: tuple[tuple[int, int], ...]
    weight_nu_c_histogram: tuple[tuple[int, int, int], ...]
    radius11_enumerator: tuple[int, int, int, int, int, int]
    radius11_shadow_buffer_incidence_count: int
    radius11_concrete_incidence_count: int
    incidences: tuple[PrecursorIncidence, ...]
    distance_histogram: tuple[tuple[int, int, int], ...]
    overlap_histogram: tuple[tuple[int, int, int, int, int, int], ...]
    threshold18_minimum_distance: int | None
    minimum_witness: PrecursorWitness | None
    index_sha256: str
    core_transitions: int
    index_query_count: int

    def __post_init__(self) -> None:
        _require(
            type(self.root_ordinal) is int
            and self.root_ordinal >= 0
            and all(_is_digest(value) for value in (
                self.problem_sha256, self.catalog_sha256,
                self.census_sha256, self.index_sha256,
            ))
            and type(self.complete_root) is bool
            and all(type(value) is int and value >= 0 for value in (
                self.total_core_count, self.processed_core_count,
                self.permanent_pruned_core_count, self.visited_leaf_count,
                self.retained_core_count, self.source_bucket_count,
                self.shadow_count, self.radius11_shadow_buffer_incidence_count,
                self.radius11_concrete_incidence_count,
                self.core_transitions, self.index_query_count,
            ))
            and self.visited_leaf_count + self.permanent_pruned_core_count
            == self.processed_core_count
            and self.residual_weight_histogram
            == tuple(sorted(self.residual_weight_histogram))
            and self.weight_nu_c_histogram
            == tuple(sorted(self.weight_nu_c_histogram))
            and sum(count for _, count in self.residual_weight_histogram)
            == self.retained_core_count
            and sum(count for _, _, count in self.weight_nu_c_histogram)
            == self.retained_core_count
            and len(self.radius11_enumerator) == len(PLAN12_DISTANCE_BANDS)
            and all(type(value) is int and value >= 0
                    for value in self.radius11_enumerator)
            and type(self.incidences) is tuple
            and all(type(item) is PrecursorIncidence for item in self.incidences)
            and len(self.incidences)
            == self.radius11_shadow_buffer_incidence_count
            and sum(self.radius11_enumerator)
            == self.radius11_concrete_incidence_count
            and sum(item.shadow_multiplicity for item in self.incidences)
            == self.radius11_concrete_incidence_count,
            "root precursor report identity or radius ledger is malformed",
        )
        _require(
            self.distance_histogram
            == tuple(sorted(self.distance_histogram))
            and sum(row[1] for row in self.distance_histogram)
            >= self.radius11_shadow_buffer_incidence_count
            and sum(row[2] for row in self.distance_histogram)
            >= self.radius11_concrete_incidence_count
            and self.overlap_histogram == tuple(sorted(self.overlap_histogram)),
            "root precursor diagnostic histograms are noncanonical",
        )
        if self.threshold18_minimum_distance is None:
            _require(self.retained_core_count == 0 and self.minimum_witness is None,
                     "empty threshold diagnostic contains a witness")
        else:
            _require(
                type(self.threshold18_minimum_distance) is int
                and self.threshold18_minimum_distance % 2 == 1
                and type(self.minimum_witness) is PrecursorWitness
                and self.minimum_witness.distance
                == self.threshold18_minimum_distance,
                "threshold minimum and attaining witness disagree",
            )

    @property
    def radius11_empty(self) -> bool:
        return self.radius11_concrete_incidence_count == 0

    @property
    def exact_root_lower_bound(self) -> int | None:
        return 13 if self.complete_root and self.radius11_empty else None

    @property
    def report_sha256(self) -> str:
        return stable_digest(self.to_data())

    def to_data(self) -> dict[str, object]:
        return {
            "schema": "plan12_root_precursor_report_v1",
            "root_ordinal": self.root_ordinal,
            "problem_sha256": self.problem_sha256,
            "catalog_sha256": self.catalog_sha256,
            "census_sha256": self.census_sha256,
            "complete_root": self.complete_root,
            "total_core_count": self.total_core_count,
            "processed_core_count": self.processed_core_count,
            "permanent_pruned_core_count": self.permanent_pruned_core_count,
            "visited_leaf_count": self.visited_leaf_count,
            "retained_core_count": self.retained_core_count,
            "source_bucket_count": self.source_bucket_count,
            "shadow_count": self.shadow_count,
            "residual_weight_histogram": [
                list(row) for row in self.residual_weight_histogram
            ],
            "weight_nu_c_histogram": [
                list(row) for row in self.weight_nu_c_histogram
            ],
            "radius": PLAN12_PRECURSOR_RADIUS,
            "distance_bands": list(PLAN12_DISTANCE_BANDS),
            "radius11_enumerator": list(self.radius11_enumerator),
            "radius11_shadow_buffer_incidence_count": (
                self.radius11_shadow_buffer_incidence_count
            ),
            "radius11_concrete_incidence_count": (
                self.radius11_concrete_incidence_count
            ),
            "incidences": [item.to_data() for item in self.incidences],
            "distance_histogram": [list(row) for row in self.distance_histogram],
            "overlap_histogram": [list(row) for row in self.overlap_histogram],
            "threshold18_minimum_distance": self.threshold18_minimum_distance,
            "minimum_witness": (
                None if self.minimum_witness is None
                else self.minimum_witness.to_data()
            ),
            "exact_root_lower_bound": self.exact_root_lower_bound,
            "exact_root_minimum": (
                13 if self.exact_root_lower_bound == 13
                and self.minimum_witness is not None
                and self.minimum_witness.distance == 13 else None
            ),
            "index_sha256": self.index_sha256,
            "core_transitions": self.core_transitions,
            "index_query_count": self.index_query_count,
            "index_queries_are_mathematical_population": False,
        }


def _minimum_witness(
    shadow: PrecursorShadow,
    buffer: SeedBoundaryZeroBuffer,
    *,
    shadow_sha256: str | None = None,
) -> PrecursorWitness:
    source = shadow.sources[0]
    precursor = shadow.rho_mask ^ buffer.junk_mask
    return PrecursorWitness(
        shadow.root_ordinal,
        shadow.problem_sha256,
        shadow.shadow_sha256 if shadow_sha256 is None else shadow_sha256,
        source.bucket_sha256,
        source.first_ordinal,
        source.first_columns,
        shadow.used_goals,
        shadow.rho_mask,
        buffer.goal,
        buffer.column,
        buffer.junk_mask,
        (shadow.rho_mask & buffer.junk_mask).bit_count(),
        precursor,
        precursor.bit_count(),
    )


def root_precursor_report(
    root_or_census: int | AnchoredRoot | Plan11CoreCensus,
    *,
    verify_routes: bool = False,
    verify_census: bool = True,
) -> RootPrecursorReport:
    """Compile one exact threshold-18 root into the precursor code.

    Passing a root runs the uncached Plan-11 DFS, which is the intended
    streaming-campaign path.  A supplied census is consumed in place.
    """

    if type(root_or_census) is Plan11CoreCensus:
        census = root_or_census
        _require(type(verify_census) is bool,
                 "precursor census verification flag is malformed")
        if verify_census:
            verify_core_census(census.root_ordinal, census)
    else:
        if type(root_or_census) is AnchoredRoot:
            roots = anchored_roots()
            _require(
                roots[root_or_census.ordinal] == root_or_census,
                "precursor report rejected a forged anchored root",
            )
            ordinal = root_or_census.ordinal
        else:
            _require(type(root_or_census) is int,
                     "precursor report needs a root or census")
            ordinal = root_or_census
        census = aggregate_six_port_cores(
            ordinal,
            residual_threshold=PLAN11_RESIDUAL_THRESHOLD,
            accepted_weights=PLAN11_ACCEPTED_WEIGHTS,
        )
    # The supplied census was verified above; a census built in this call is
    # the canonical producer output.  Avoid replaying thousands of first-core
    # cursors merely to form the lossless quotient.
    shadows = precursor_shadows(census, verify=False)
    index = root_buffer_incidence_index(census.root_ordinal)
    catalog = root_buffer_catalog(census.root_ordinal)
    distance_counts: Counter[int] = Counter()
    distance_concrete: Counter[int] = Counter()
    overlap_counts: Counter[tuple[int, int, int, int]] = Counter()
    overlap_concrete: Counter[tuple[int, int, int, int]] = Counter()
    enumerator: Counter[int] = Counter()
    incidences = []
    minimum: tuple[object, ...] | None = None
    minimum_witness: PrecursorWitness | None = None
    query_count = 0

    for shadow in shadows:
        shadow_sha256 = shadow.shadow_sha256
        allowed = tuple(goal for goal in catalog.unmatched_goals
                        if goal not in shadow.used_goals)
        if verify_routes:
            indexed = indexed_precursor_buffers(
                index, shadow.used_goals, shadow.rho_mask,
            )
            direct = direct_precursor_buffers(
                index, shadow.used_goals, shadow.rho_mask,
            )
            subset = subset_precursor_buffers(
                index, shadow.used_goals, shadow.rho_mask,
            )
            _require(indexed == direct == subset,
                     "three precursor query routes disagree")
        for size in PLAN12_BUFFER_SIZES:
            layers = index.overlap_layers(
                shadow.rho_mask, size, allowed_goals=allowed,
            )
            query_count += 1
            for overlap in range(len(layers)):
                exact = layers[overlap]
                if overlap + 1 < len(layers):
                    exact &= ~layers[overlap + 1]
                count = exact.bit_count()
                if not count:
                    continue
                distance = shadow.residual_weight + size - 2 * overlap
                concrete = shadow.multiplicity * count
                distance_counts[distance] += count
                distance_concrete[distance] += concrete
                key = (shadow.residual_weight, size, overlap, distance)
                overlap_counts[key] += count
                overlap_concrete[key] += concrete
                first_identifier = (exact & -exact).bit_length() - 1
                first_buffer = index.buffers[first_identifier]
                witness = _minimum_witness(
                    shadow, first_buffer, shadow_sha256=shadow_sha256,
                )
                candidate_key = (
                    witness.distance,
                    shadow.used_goals,
                    shadow.rho_mask,
                    first_buffer.goal,
                    first_buffer.column,
                )
                if minimum is None or candidate_key < minimum:
                    minimum = candidate_key
                    minimum_witness = witness
                if distance <= PLAN12_PRECURSOR_RADIUS:
                    # Candidate rows are expected to be tiny (and currently
                    # empty); only this theorem-relevant shell is decoded.
                    for buffer in index.decode(exact):
                        witness = _minimum_witness(
                            shadow, buffer, shadow_sha256=shadow_sha256,
                        )
                        enumerator[distance] += shadow.multiplicity
                        incidences.append(PrecursorIncidence(
                            shadow.root_ordinal,
                            shadow_sha256,
                            shadow.used_goals,
                            shadow.rho_mask,
                            shadow.multiplicity,
                            len(shadow.sources),
                            buffer.goal,
                            buffer.column,
                            buffer.profile,
                            buffer.junk_mask,
                            buffer.mask_size,
                            overlap,
                            shadow.rho_mask ^ buffer.junk_mask,
                            distance,
                            witness,
                        ))

    typed_incidences = tuple(sorted(incidences, key=lambda item: (
        item.shadow_sha256, item.buffer_goal, item.buffer_column,
    )))
    for item in typed_incidences:
        replay_precursor_witness(item.witness)
    if minimum_witness is not None:
        replay_precursor_witness(minimum_witness)
    distance_histogram = tuple(
        (distance, distance_counts[distance], distance_concrete[distance])
        for distance in sorted(distance_counts)
    )
    overlap_histogram = tuple(
        (*key, overlap_counts[key], overlap_concrete[key])
        for key in sorted(overlap_counts)
    )
    return RootPrecursorReport(
        census.root_ordinal,
        census.problem_sha256,
        catalog.literal_catalog_sha256,
        census.census_sha256,
        census.complete_root,
        census.total_core_count,
        census.processed_core_count,
        census.permanent_pruned_core_count,
        census.visited_leaf_count,
        census.retained_core_count,
        census.bucket_count,
        len(shadows),
        census.residual_weight_histogram,
        census.weight_nu_c_histogram,
        tuple(enumerator[distance]
              for distance in PLAN12_DISTANCE_BANDS),  # type: ignore[arg-type]
        len(typed_incidences),
        sum(enumerator.values()),
        typed_incidences,
        distance_histogram,
        overlap_histogram,
        None if minimum is None else int(minimum[0]),
        minimum_witness,
        index.index_sha256,
        census.transitions,
        query_count,
    )


__all__ = [
    "PLAN12_BUFFER_SIZES",
    "PLAN12_DISTANCE_BANDS",
    "PLAN12_FLEXIBLE_DEMAND_WEIGHTS",
    "PLAN12_PRECURSOR_RADIUS",
    "Plan12PrecursorError",
    "PrecursorIncidence",
    "PrecursorShadow",
    "PrecursorSourceRef",
    "PrecursorWitness",
    "RootBufferIncidenceIndex",
    "RootPrecursorReport",
    "direct_precursor_buffers",
    "indexed_precursor_buffers",
    "precursor_distance",
    "precursor_overlap_floor",
    "precursor_shadows",
    "replay_precursor_witness",
    "root_buffer_incidence_index",
    "root_precursor_report",
    "subset_precursor_buffers",
    "threshold18_is_complete_for_radius11",
    "two_sided_precursor_distances",
]
