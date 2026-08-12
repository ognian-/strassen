"""Strict attrition atlas and terminal steering for Plan 11.

The atlas has six logical levels.  It never promotes a capacity core to a
pair alignment, an aligned XOR to flexible reachability, a GF(2) word to a
rational point, or an unfinished prefix to a family miss.  Detailed entries
are replayable samples/provenance for exact aggregate counters stored by the
Plan-11 result records; they are not silently substituted for those counts.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from typing import Iterable, Sequence

from plan11_records import (
    PLAN11_REPRESENTATIVE_COUNT,
    PLAN11_REPRESENTATIVE_ROOTS_SHA256,
    PLAN11_ROOT_COUNT,
    PLAN11_ROOT_TRANSPORT_SHA256,
    Plan11Attrition,
    Plan11CoefficientStatus,
    Plan11Manifest,
    Plan11RecordError,
    Plan11SteeringRecord,
    Plan11SupportResult,
    Plan11SupportWitnessAddress,
    verify_plan11_result_association,
)
from u3_anchor import anchored_roots
from u3_branch import stable_digest
from u3_j1m6 import problem_from_root, transversal_count
from u3_j1m7_buffers import root_buffer_catalog
from u3_j1m8_factors import (
    BufferPairBucket,
    FlexibleSyndromeBucket,
    root_flexible_catalog_sha256,
)
from u3_plan10_transport import anchor_root_transports
from u3_plan11_core import Plan11CoreBucket


ATLAS_LEVELS = (
    "six_core_capacity",
    "pair_goal_compatible",
    "pair_xor_aligned",
    "flexible_reachable",
    "GF2_support",
    "rational_positive",
)


class Plan11AtlasError(ValueError):
    """A Plan-11 atlas entry, promotion, or steering choice is invalid."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan11AtlasError(message)


def _is_digest(value: object) -> bool:
    return (
        type(value) is str
        and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _mask_cells(mask: int) -> tuple[int, ...]:
    _require(type(mask) is int and mask >= 0,
             "atlas mask is not a nonnegative integer")
    output = []
    value = mask
    while value:
        bit = value & -value
        output.append(bit.bit_length() - 1)
        value ^= bit
    return tuple(output)


def _overlap_components(
    columns: tuple[int, ...], masks: tuple[int, ...],
) -> tuple[tuple[int, ...], ...]:
    _require(len(columns) == len(masks)
             and len(columns) == len(set(columns)),
             "interaction fingerprint has repeated/missing terms")
    remaining = set(range(len(columns)))
    components = []
    while remaining:
        start = min(remaining)
        remaining.remove(start)
        component = {start}
        frontier = [start]
        while frontier:
            left = frontier.pop()
            neighbours = tuple(
                right for right in remaining if masks[left] & masks[right]
            )
            for right in neighbours:
                remaining.remove(right)
                component.add(right)
                frontier.append(right)
        components.append(tuple(sorted(columns[index] for index in component)))
    return tuple(sorted(components))


def _min_fill_width(masks: tuple[int, ...]) -> int:
    adjacency = {
        left: {right for right in range(len(masks))
               if right != left and masks[left] & masks[right]}
        for left in range(len(masks))
    }
    width = 0
    while adjacency:
        def score(vertex: int) -> tuple[int, int, int]:
            neighbours = sorted(adjacency[vertex])
            missing = sum(
                right not in adjacency[left]
                for position, left in enumerate(neighbours)
                for right in neighbours[position + 1:]
            )
            return missing, len(neighbours), vertex

        vertex = min(adjacency, key=score)
        neighbours = tuple(adjacency[vertex])
        width = max(width, len(neighbours))
        for position, left in enumerate(neighbours):
            for right in neighbours[position + 1:]:
                adjacency[left].add(right)
                adjacency[right].add(left)
        for neighbour in neighbours:
            adjacency[neighbour].discard(vertex)
        del adjacency[vertex]
    return width


def _fingerprint(
    columns: tuple[int, ...], masks: tuple[int, ...],
) -> tuple[tuple[tuple[int, ...], ...], int]:
    return _overlap_components(columns, masks), _min_fill_width(masks)


@lru_cache(maxsize=None)
def _root_orbit_metadata(root_ordinal: int) -> tuple[int, int, int]:
    """Return leader, orbit size, and stabilizer order in the anchor group."""

    transports = anchor_root_transports()
    _require(type(root_ordinal) is int and 0 <= root_ordinal < len(transports),
             "atlas root ordinal is outside the transport cover")
    representative = transports[root_ordinal].representative_ordinal
    orbit_size = sum(
        item.representative_ordinal == representative for item in transports
    )
    stabilizer_order, remainder = divmod(12, orbit_size)
    _require(remainder == 0 and stabilizer_order > 0,
             "root orbit does not divide the fixed-anchor stabilizer")
    return representative, orbit_size, stabilizer_order


def _orbit_data(root_ordinal: int) -> dict[str, int]:
    representative, orbit_size, stabilizer_order = _root_orbit_metadata(
        root_ordinal
    )
    return {
        "root_orbit_representative": representative,
        "root_orbit_size": orbit_size,
        "root_stabilizer_order": stabilizer_order,
        "fixed_anchor_support_stabilizer_order": 12,
    }


def _sum_attrition(results: tuple[Plan11SupportResult, ...]) -> Plan11Attrition:
    _require(bool(results), "Plan-11 atlas requires at least one result")
    total = results[0].attrition
    for result in results[1:]:
        total = total + result.attrition
    return total


@dataclass(frozen=True, slots=True)
class SixCoreCapacityEntry:
    """One exact coefficient of the threshold-18 six-core factor."""

    bucket: Plan11CoreBucket
    pre_components: tuple[tuple[int, ...], ...]
    pre_interaction_width: int

    def __post_init__(self) -> None:
        _require(type(self.bucket) is Plan11CoreBucket,
                 "capacity entry needs a typed core bucket")
        problem = problem_from_root(anchored_roots()[self.bucket.root_ordinal])
        core = self.bucket.replay_first(problem)
        masks = tuple(choice.off_port_mask for choice in core.choices)
        expected = _fingerprint(core.columns, masks)
        _require((self.pre_components, self.pre_interaction_width) == expected,
                 "capacity entry interaction fingerprint changed")

    @classmethod
    def from_bucket(cls, bucket: Plan11CoreBucket) -> "SixCoreCapacityEntry":
        _require(type(bucket) is Plan11CoreBucket,
                 "capacity compiler needs a core bucket")
        problem = problem_from_root(anchored_roots()[bucket.root_ordinal])
        core = bucket.replay_first(problem)
        return cls(bucket, *_fingerprint(
            core.columns, tuple(choice.off_port_mask for choice in core.choices)
        ))

    def to_data(self) -> dict[str, object]:
        bucket = self.bucket
        return {
            "root_ordinal": bucket.root_ordinal,
            **_orbit_data(bucket.root_ordinal),
            "core_bucket_sha256": bucket.bucket_sha256,
            "U": list(bucket.used_goals),
            "rho_cells": list(_mask_cells(bucket.rho_mask)),
            "residual_weight": bucket.residual_weight,
            "nu_c": bucket.nu_c,
            "core_profiles": list(bucket.profiles),
            "core_multiplicity": bucket.multiplicity,
            "first_core_ordinal": bucket.first_ordinal,
            "first_core_columns": list(bucket.first_columns),
            "pre_components": [list(row) for row in self.pre_components],
            "pre_interaction_width": self.pre_interaction_width,
        }


@dataclass(frozen=True, slots=True)
class PairGoalCompatibleEntry:
    """One size-compatible C/Z bucket, with later levels explicitly typed."""

    core: SixCoreCapacityEntry
    pair: BufferPairBucket
    W: tuple[int, ...]
    post_components: tuple[tuple[int, ...], ...]
    post_interaction_width: int
    flexible: FlexibleSyndromeBucket | None = None
    witness: Plan11SupportWitnessAddress | None = None
    coefficient: Plan11CoefficientStatus | None = None

    def __post_init__(self) -> None:
        _require(type(self.core) is SixCoreCapacityEntry
                 and type(self.pair) is BufferPairBucket,
                 "pair atlas entry needs typed C/Z buckets")
        bucket = self.core.bucket
        left, right = self.pair.first_pair
        _require(left.root_ordinal == right.root_ordinal == bucket.root_ordinal,
                 "pair entry mixes roots")
        catalog = root_buffer_catalog(bucket.root_ordinal)
        literal_buffers = {
            (domain.goal, item.column): item
            for domain in catalog.domains for item in domain.buffers
        }
        _require(
            literal_buffers.get((left.goal, left.column)) == left
            and literal_buffers.get((right.goal, right.column)) == right,
            "pair entry contains a buffer outside the root-local catalog",
        )
        U = bucket.used_goals
        V = self.pair.key.goals
        problem = problem_from_root(anchored_roots()[bucket.root_ordinal])
        expected_W = tuple(sorted(
            set(problem.unmatched_goals) - set(U) - set(V)
        ))
        _require(set(U).isdisjoint(V) and len(expected_W) == 5
                 and self.W == expected_W,
                 "pair entry U/V/W roles do not partition thirteen goals")
        sizes = (left.junk_mask.bit_count(), right.junk_mask.bit_count())
        _require(all(size in (3, 7) for size in sizes)
                 and bucket.residual_weight <= sum(sizes) + 4,
                 "pair entry violates the exact precursor capacity bound")
        _require(self.pair.key.xor_mask == left.junk_mask ^ right.junk_mask,
                 "pair entry lost literal buffer XOR")
        core_literal = bucket.replay_first(problem)
        core_masks = tuple(choice.off_port_mask for choice in core_literal.choices)
        expected_post = _fingerprint(
            core_literal.columns + (left.column, right.column),
            core_masks + (left.junk_mask, right.junk_mask),
        )
        _require((self.post_components, self.post_interaction_width)
                 == expected_post,
                 "pair entry post-interaction fingerprint changed")
        aligned = self.pair_residual_weight in (0, 2, 4)
        if self.flexible is not None:
            _require(aligned
                     and type(self.flexible) is FlexibleSyndromeBucket
                     and self.flexible.syndrome == self.flexible_demand,
                     "flexible promotion is not attached to an aligned demand")
        if self.witness is not None:
            witness = self.witness
            _require(self.flexible is not None
                     and type(witness) is Plan11SupportWitnessAddress
                     and witness.root_ordinal == bucket.root_ordinal
                     and witness.problem_sha256 == bucket.problem_sha256
                     and tuple(sorted(witness.port_goals)) == U
                     and witness.buffer_goals == V
                     and witness.flexible_goals == self.W
                     and witness.rho_mask == bucket.rho_mask
                     and witness.pair_xor_mask == self.pair.key.xor_mask
                     and witness.flexible_syndrome_mask == self.flexible.syndrome,
                     "GF(2) witness is foreign to its C/Z/F bucket")
        if self.coefficient is not None:
            status = self.coefficient
            _require(self.witness is not None
                     and type(status) is Plan11CoefficientStatus
                     and status.witness_id == self.witness.witness_id
                     and status.support_word_sha256
                     == self.witness.support_word_sha256,
                     "coefficient state is bound to another support witness")
        _require(self.witness is not None or self.coefficient is None,
                 "coefficient state cannot precede GF(2) support")

    @classmethod
    def from_buckets(
        cls,
        core: SixCoreCapacityEntry,
        pair: BufferPairBucket,
        *,
        flexible: FlexibleSyndromeBucket | None = None,
        witness: Plan11SupportWitnessAddress | None = None,
        coefficient: Plan11CoefficientStatus | None = None,
    ) -> "PairGoalCompatibleEntry":
        _require(type(core) is SixCoreCapacityEntry
                 and type(pair) is BufferPairBucket,
                 "pair atlas compiler needs typed C/Z buckets")
        problem = problem_from_root(anchored_roots()[core.bucket.root_ordinal])
        W = tuple(sorted(
            set(problem.unmatched_goals)
            - set(core.bucket.used_goals)
            - set(pair.key.goals)
        ))
        literal = core.bucket.replay_first(problem)
        left, right = pair.first_pair
        post = _fingerprint(
            literal.columns + (left.column, right.column),
            tuple(choice.off_port_mask for choice in literal.choices)
            + (left.junk_mask, right.junk_mask),
        )
        return cls(core, pair, W, *post, flexible, witness, coefficient)

    @property
    def nu_c(self) -> int:
        return self.core.bucket.nu_c

    @property
    def nu_b(self) -> int:
        return self.pair.key.nu_222

    @property
    def buffer_masks(self) -> tuple[int, int]:
        return tuple(item.junk_mask for item in self.pair.first_pair)  # type: ignore[return-value]

    @property
    def pair_xor(self) -> int:
        return self.pair.key.xor_mask

    @property
    def flexible_demand(self) -> int:
        return self.core.bucket.rho_mask ^ self.pair_xor

    @property
    def pair_residual_weight(self) -> int:
        return self.flexible_demand.bit_count()

    @property
    def rho_pair_overlap(self) -> int:
        return (self.core.bucket.rho_mask & self.pair_xor).bit_count()

    @property
    def cancellation_gain(self) -> int:
        return self.core.bucket.residual_weight - self.pair_residual_weight

    @property
    def pair_xor_aligned(self) -> bool:
        return self.pair_residual_weight in (0, 2, 4)

    @property
    def decorated_multiplicity(self) -> int:
        if self.flexible is None:
            return 0
        return (self.core.bucket.multiplicity * self.pair.multiplicity
                * self.flexible.solution_count)

    def to_data(self) -> dict[str, object]:
        left, right = self.pair.first_pair
        return {
            "root_ordinal": self.core.bucket.root_ordinal,
            **_orbit_data(self.core.bucket.root_ordinal),
            "core_bucket_sha256": self.core.bucket.bucket_sha256,
            "pair_bucket_sha256": stable_digest({
                "schema": "plan11_pair_bucket_address_v1",
                "bucket": self.pair.to_data(),
            }),
            "U": list(self.core.bucket.used_goals),
            "V": list(self.pair.key.goals),
            "W": list(self.W),
            "rho_cells": list(_mask_cells(self.core.bucket.rho_mask)),
            "buffer_columns": [left.column, right.column],
            "buffer_masks": [list(_mask_cells(mask))
                             for mask in self.buffer_masks],
            "pair_xor_cells": list(_mask_cells(self.pair_xor)),
            "flexible_demand_cells": list(_mask_cells(self.flexible_demand)),
            "nu_c": self.nu_c,
            "nu_b": self.nu_b,
            "nu_total": self.nu_c + self.nu_b,
            "buffer_profile_multiset": list(self.pair.key.profiles),
            "buffer_mutual_overlap": self.pair.mutual_overlap,
            "rho_pair_overlap": self.rho_pair_overlap,
            "cancellation_gain": self.cancellation_gain,
            "post_pair_residual_weight": self.pair_residual_weight,
            "core_multiplicity": self.core.bucket.multiplicity,
            "pair_multiplicity": self.pair.multiplicity,
            "flexible_multiplicity": (
                0 if self.flexible is None else self.flexible.solution_count
            ),
            "decorated_multiplicity": self.decorated_multiplicity,
            "pre_components": [list(row) for row in self.core.pre_components],
            "pre_interaction_width": self.core.pre_interaction_width,
            "post_components": [list(row) for row in self.post_components],
            "post_interaction_width": self.post_interaction_width,
            "pair_goal_compatible": True,
            "pair_xor_aligned": self.pair_xor_aligned,
            "flexible_reachable": self.flexible is not None,
            "GF2_support": self.witness is not None,
            "support_witness_id": (
                None if self.witness is None else self.witness.witness_id
            ),
            "coefficient_status": (
                None if self.coefficient is None else self.coefficient.to_data()
            ),
            "rational_positive": (
                self.coefficient is not None
                and self.coefficient.outcome == "positive"
            ),
            "molecule_claimed": False,
        }


@dataclass(frozen=True, slots=True)
class Plan11Atlas:
    """Typed six-level atlas over exact aggregate result ledgers."""

    results: tuple[Plan11SupportResult, ...]
    core_entries: tuple[SixCoreCapacityEntry, ...]
    pair_entries: tuple[PairGoalCompatibleEntry, ...]
    coefficient_statuses: tuple[Plan11CoefficientStatus, ...]
    aggregate_attrition: Plan11Attrition
    level_counts: tuple[tuple[str, int], ...]
    first_nonempty_level: str | None
    first_empty_level_after_nonempty: str | None

    def __post_init__(self) -> None:
        _require(type(self.results) is tuple and self.results
                 and all(type(item) is Plan11SupportResult for item in self.results),
                 "atlas results are empty or untyped")
        _require(len({item.result_id for item in self.results}) == len(self.results),
                 "atlas repeats a support result")
        _require(type(self.core_entries) is tuple
                 and all(type(item) is SixCoreCapacityEntry
                         for item in self.core_entries),
                 "atlas core entries are untyped")
        _require(type(self.pair_entries) is tuple
                 and all(type(item) is PairGoalCompatibleEntry
                         for item in self.pair_entries),
                 "atlas pair entries are untyped")
        _require(type(self.coefficient_statuses) is tuple
                 and all(type(item) is Plan11CoefficientStatus
                         for item in self.coefficient_statuses),
                 "atlas coefficient statuses are untyped")
        _require(self.aggregate_attrition == _sum_attrition(self.results),
                 "atlas attrition differs from its literal results")
        expected_levels = _level_counts(
            self.aggregate_attrition, self.coefficient_statuses
        )
        _require(self.level_counts == expected_levels,
                 "atlas level counts differ from exact ledgers")
        expected_nonempty, expected_empty = _first_levels(expected_levels)
        _require((self.first_nonempty_level, self.first_empty_level_after_nonempty)
                 == (expected_nonempty, expected_empty),
                 "atlas first-level annotations changed")
        by_core = {item.bucket.bucket_sha256: item for item in self.core_entries}
        _require(len(by_core) == len(self.core_entries),
                 "atlas repeats a core bucket")
        _require(all(item.core.bucket.bucket_sha256 in by_core
                     for item in self.pair_entries),
                 "pair atlas entry lacks its capacity parent")
        committed: dict[tuple[int, str], list[tuple[int, int]]] = {}
        for result in self.results:
            key = (result.work_unit.root_ordinal,
                   result.work_unit.problem_sha256)
            stop = (result.work_unit.interval_stop if result.completed
                    else result.frontier.first_unvisited_core_ordinal)  # type: ignore[union-attr]
            committed.setdefault(key, []).append(
                (result.work_unit.interval_start, stop)
            )
        for intervals in committed.values():
            ordered = sorted(intervals)
            _require(all(left[1] <= right[0]
                         for left, right in zip(ordered, ordered[1:])),
                     "atlas has overlapping committed result prefixes")
        for entry in self.core_entries:
            bucket = entry.bucket
            intervals = committed.get(
                (bucket.root_ordinal, bucket.problem_sha256), ()
            )
            _require(bool(intervals),
                     "core entry lies outside the atlas result set")
            _require(sum(start <= bucket.first_ordinal < stop
                         for start, stop in intervals) == 1,
                     "core entry lies outside the committed prefix")
        retained_witnesses = {
            witness.witness_id: witness
            for result in self.results for witness in result.witness_addresses
        }
        statuses = {item.status_id: item for item in self.coefficient_statuses}
        _require(len(statuses) == len(self.coefficient_statuses),
                 "atlas repeats a coefficient status")
        for status in self.coefficient_statuses:
            witness = retained_witnesses.get(status.witness_id)
            _require(witness is not None
                     and witness.support_word_sha256 == status.support_word_sha256
                     and witness.concrete_preimage_sha256
                     == status.concrete_preimage_sha256,
                     "coefficient status is foreign to retained support")
        for entry in self.pair_entries:
            if entry.witness is not None:
                _require(entry.witness.witness_id in retained_witnesses,
                         "pair entry support witness is absent from results")
            if entry.coefficient is not None:
                _require(entry.coefficient.status_id in statuses,
                         "pair entry coefficient status is absent from atlas")
        counts = dict(self.level_counts)
        _require(len(self.core_entries) <= counts["six_core_capacity"]
                 and len(self.pair_entries) <= counts["pair_goal_compatible"]
                 and sum(item.pair_xor_aligned for item in self.pair_entries)
                 <= counts["pair_xor_aligned"]
                 and sum(item.flexible is not None for item in self.pair_entries)
                 <= counts["flexible_reachable"],
                 "retained atlas details exceed exact aggregate levels")

    @property
    def atlas_sha256(self) -> str:
        return stable_digest(self._payload())

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan11_two_buffer_attrition_atlas_v1",
            "levels": list(ATLAS_LEVELS),
            "coverage": [{
                "result_id": result.result_id,
                "root_ordinal": result.work_unit.root_ordinal,
                "interval": [result.work_unit.interval_start,
                             result.work_unit.interval_stop],
                "completed": result.completed,
                "frontier": (None if result.frontier is None
                             else result.frontier.first_unvisited_core_ordinal),
            } for result in self.results],
            "level_counts": dict(self.level_counts),
            "level_count_units": {
                "six_core_capacity": "concrete_six_cores",
                "pair_goal_compatible": "logical_core_pair_combinations",
                "pair_xor_aligned": "logical_core_pair_combinations",
                "flexible_reachable": "logical_core_pair_combinations",
                "GF2_support": "root_local_canonical_words",
                "rational_positive": "canonical_words_with_verified_positive",
            },
            "first_nonempty_level": self.first_nonempty_level,
            "first_empty_level_after_nonempty": self.first_empty_level_after_nonempty,
            "aggregate_attrition": self.aggregate_attrition.to_data(),
            "core_entries": [item.to_data() for item in self.core_entries],
            "pair_entries": [item.to_data() for item in self.pair_entries],
            "coefficient_statuses": [item.to_data()
                                     for item in self.coefficient_statuses],
            "projected_population_is_support_count": False,
            "width_used_for_pruning": False,
            "molecule_claimed": False,
            "generation_inferred": False,
        }

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "plan11_two_buffer_attrition_atlas",
            **self._payload(),
            "atlas_sha256": self.atlas_sha256,
        }


def _level_counts(
    attrition: Plan11Attrition,
    statuses: tuple[Plan11CoefficientStatus, ...],
) -> tuple[tuple[str, int], ...]:
    positive_words = {
        item.support_word_sha256 for item in statuses
        if item.outcome == "positive"
    }
    counts = {
        "six_core_capacity": attrition.six_core_band_count,
        "pair_goal_compatible": attrition.pair_size_compatible_count,
        "pair_xor_aligned": attrition.pair_xor_low_band_count,
        "flexible_reachable": attrition.pinned_flexible_reachable_count,
        "GF2_support": attrition.root_local_support_word_count,
        "rational_positive": len(positive_words),
    }
    _require(counts["pair_xor_aligned"] <= counts["pair_goal_compatible"]
             and counts["flexible_reachable"] <= counts["pair_xor_aligned"]
             and ((counts["GF2_support"] == 0)
                  == (counts["flexible_reachable"] == 0))
             and counts["rational_positive"] <= counts["GF2_support"],
             "atlas aggregate levels are not logical implications")
    return tuple((level, counts[level]) for level in ATLAS_LEVELS)


def _first_levels(
    level_counts: tuple[tuple[str, int], ...],
) -> tuple[str | None, str | None]:
    counts = dict(level_counts)
    first = next((level for level in ATLAS_LEVELS if counts[level] > 0), None)
    if first is None:
        return None, None
    start = ATLAS_LEVELS.index(first)
    empty = next(
        (level for level in ATLAS_LEVELS[start + 1:] if counts[level] == 0),
        None,
    )
    return first, empty


def build_plan11_atlas(
    results: Sequence[Plan11SupportResult],
    *,
    core_entries: Iterable[SixCoreCapacityEntry] = (),
    pair_entries: Iterable[PairGoalCompatibleEntry] = (),
    coefficient_statuses: Iterable[Plan11CoefficientStatus] = (),
) -> Plan11Atlas:
    """Build the typed atlas from exact/prefix result ledgers and details."""

    typed_results = tuple(results)
    typed_core = tuple(core_entries)
    typed_pair = tuple(pair_entries)
    typed_statuses = tuple(sorted(
        coefficient_statuses, key=lambda item: item.status_id
    ))
    attrition = _sum_attrition(typed_results)
    levels = _level_counts(attrition, typed_statuses)
    first, empty = _first_levels(levels)
    return Plan11Atlas(
        typed_results, typed_core, typed_pair, typed_statuses,
        attrition, levels, first, empty,
    )


def _is_live_complete_root_result(
    manifest: Plan11Manifest,
    result: Plan11SupportResult,
) -> bool:
    """Check a terminal result against every live root-local source binding."""

    if not result.completed:
        return False
    work = result.work_unit
    root = anchored_roots()[work.root_ordinal]
    problem = problem_from_root(root)
    return (
        verify_plan11_result_association(manifest, result)
        and work.root_sha256 == root.root_sha256
        and work.problem_sha256 == problem.problem_sha256
        and work.pair_catalog_sha256
        == root_buffer_catalog(root.ordinal).literal_catalog_sha256
        and work.flexible_catalog_sha256
        == root_flexible_catalog_sha256(problem)
        and work.interval_start == 0
        and work.interval_stop == transversal_count(problem)
    )


def _derive_root_coverage(
    manifest: Plan11Manifest,
    atlas: Plan11Atlas,
) -> tuple[tuple[int, ...], int, str | None, bool]:
    """Derive raw-root coverage from literal full-root results and transport."""

    ordered = tuple(sorted(
        atlas.results, key=lambda item: item.work_unit.root_ordinal
    ))
    roots = tuple(item.work_unit.root_ordinal for item in ordered)
    _require(roots == tuple(sorted(set(roots))),
             "root coverage repeats or reorders a result")
    live_terminal = all(
        _is_live_complete_root_result(manifest, item) for item in ordered
    )
    if not live_terminal:
        return roots, len(roots), None, False
    if roots == tuple(range(PLAN11_ROOT_COUNT)):
        return roots, PLAN11_ROOT_COUNT, None, True

    transports = anchor_root_transports()
    representatives = tuple(sorted({
        item.representative_ordinal for item in transports
    }))
    _require(
        len(representatives) == PLAN11_REPRESENTATIVE_COUNT
        and stable_digest({
            "schema": "plan11_representative_roots_v1",
            "root_ordinals": list(representatives),
        }) == PLAN11_REPRESENTATIVE_ROOTS_SHA256,
        "canonical representative-root list changed",
    )
    if roots != representatives:
        return roots, len(roots), None, False
    from u3_plan11_transport import plan11_transport_report

    report = plan11_transport_report()
    _require(
        report["root_count"] == PLAN11_ROOT_COUNT
        and report["orbit_count"] == PLAN11_REPRESENTATIVE_COUNT
        and report["root_transport_sha256"]
        == PLAN11_ROOT_TRANSPORT_SHA256
        and report["complete_decorated_states_transportable"] is True,
        "decorated representative transport cover changed",
    )
    return roots, PLAN11_ROOT_COUNT, PLAN11_ROOT_TRANSPORT_SHA256, True


def build_plan11_steering(
    manifest: Plan11Manifest,
    atlas: Plan11Atlas,
) -> Plan11SteeringRecord:
    """Derive coverage, then apply Plan 11's terminal precedence once."""

    _require(type(manifest) is Plan11Manifest and type(atlas) is Plan11Atlas,
             "steering builder needs a manifest and typed atlas")
    roots, covered_raw_root_count, transport_sha256, complete = (
        _derive_root_coverage(manifest, atlas)
    )
    _require(len(roots) == len(atlas.results),
             "steering roots do not address every result")
    for result, root in zip(
        sorted(atlas.results, key=lambda item: item.work_unit.root_ordinal), roots
    ):
        _require(result.work_unit.root_ordinal == root
                 and result.work_unit.manifest_id == manifest.manifest_id,
                 "steering result belongs to another root or manifest")
    all_terminal = all(result.completed for result in atlas.results)
    statuses = atlas.coefficient_statuses
    outcomes = tuple(item.outcome for item in statuses)
    counts = dict(atlas.level_counts)
    witness_universe = tuple(sorted({
        witness.witness_id
        for result in atlas.results for witness in result.witness_addresses
    }))
    status_witnesses = tuple(sorted(item.witness_id for item in statuses))
    coefficient_coverage_complete = (
        roots == tuple(range(PLAN11_ROOT_COUNT))
        and counts["GF2_support"] > 0
        and len(witness_universe) == counts["GF2_support"]
        and status_witnesses == witness_universe
        and len(status_witnesses) == len(set(status_witnesses))
        and all(
            item.outcome == "negative"
            and item.concrete_preimage_scope_complete
            and item.localization_cover_complete
            for item in statuses
        )
    )

    # A verified hit is intentionally allowed to stop before later roots.
    if "positive" in outcomes:
        decision = "verified_rational_two_buffer_hit"
        reason = "a concrete two-buffer 23-term lift replayed all 729 equations"
    elif not all_terminal:
        decision = "continue_two_buffer_backend"
        reason = "an atomic first-unvisited core frontier remains"
    elif counts["GF2_support"] > 0:
        if complete and coefficient_coverage_complete:
            decision = "verified_rational_two_buffer_miss"
            reason = (
                "the exact support/preimage universe is completely covered "
                "by algebraic negatives"
            )
        else:
            decision = "coefficient_geometry_followup"
            reason = (
                "GF(2) support exists but family or rational-fiber coverage "
                "is incomplete"
            )
    elif not complete:
        decision = "continue_two_buffer_coverage"
        reason = "completed prefixes do not yet cover all 7,633 roots"
    elif counts["pair_xor_aligned"] > 0:
        _require(counts["flexible_reachable"] == 0,
                 "aligned/flexible/support ledger is inconsistent")
        decision = "pinned_absorption_followup"
        reason = "literal pairs align but the five pinned flexible domains do not"
    else:
        decision = "prefer_repeated_port_h8"
        reason = "complete two-buffer coverage has no literal pair-XOR alignment"

    result_ids = tuple(sorted(result.result_id for result in atlas.results))
    completed_ids = tuple(sorted(
        result.result_id for result in atlas.results if result.completed
    ))
    frontier_ids = tuple(sorted(
        result.result_id for result in atlas.results if not result.completed
    ))
    coverage_kind = "complete_j1m8_2b" if complete else "pilot"
    try:
        return Plan11SteeringRecord(
            manifest.manifest_id,
            coverage_kind,
            result_ids,
            completed_ids,
            frontier_ids,
            roots,
            covered_raw_root_count,
            transport_sha256,
            atlas.aggregate_attrition,
            witness_universe,
            statuses,
            coefficient_coverage_complete,
            decision,
            reason,
        )
    except Plan11RecordError as exc:
        raise Plan11AtlasError(
            "terminal steering record rejected the atlas evidence"
        ) from exc


def atlas_summary(atlas: Plan11Atlas) -> dict[str, object]:
    """Small report with profile/width distributions and exact level counts."""

    _require(type(atlas) is Plan11Atlas,
             "atlas summary needs a typed Plan-11 atlas")
    pair_profiles = Counter(
        entry.pair.key.profiles for entry in atlas.pair_entries
    )
    nu = Counter((entry.nu_c, entry.nu_b) for entry in atlas.pair_entries)
    widths = Counter(
        (entry.core.pre_interaction_width, entry.post_interaction_width)
        for entry in atlas.pair_entries
    )
    return {
        "kind": "plan11_atlas_summary",
        "atlas_sha256": atlas.atlas_sha256,
        "level_counts": dict(atlas.level_counts),
        "first_nonempty_level": atlas.first_nonempty_level,
        "first_empty_level_after_nonempty": atlas.first_empty_level_after_nonempty,
        "retained_pair_profile_histogram": {
            ":".join(map(str, key)): value
            for key, value in sorted(pair_profiles.items())
        },
        "retained_nu_c_nu_b_histogram": {
            f"{key[0]}:{key[1]}": value for key, value in sorted(nu.items())
        },
        "retained_pre_post_width_histogram": {
            f"{key[0]}:{key[1]}": value
            for key, value in sorted(widths.items())
        },
        "projected_population_is_support_count": False,
        "molecule_claimed": False,
    }


__all__ = [
    "ATLAS_LEVELS", "PairGoalCompatibleEntry", "Plan11Atlas",
    "Plan11AtlasError", "SixCoreCapacityEntry", "atlas_summary",
    "build_plan11_atlas", "build_plan11_steering",
]
