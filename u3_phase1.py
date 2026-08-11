#!/usr/bin/env python3
"""Plan-7 Phase-1 positional quotients for the tight U3 branch.

The matching stream uses a two-level canonical augmentation.  It first
quotients the eight covered goal vertices under the verified target action,
then quotients the 105 pairings of one canonical endpoint set under that
set's stabilizer.  Thus it never materializes the 233,107,875 raw four-edge
matchings.

Concrete seed tuples are subsequently quotiented only by the setwise
stabilizer of their matching.  Enriched tuple records build the exact active
one-goal domains needed by later Plan-7 phases, but this module deliberately
does not implement a decoder or a completion search.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
import hashlib
from itertools import combinations, product
import json
from math import comb, prod
from typing import Callable, Iterable, Iterator, Sequence

from plan7_records import target_action_digest as plan7_target_action_digest
from u3_branch import goal_incidence_index, search_dictionary_digest
from u3_compiler import compile_columns, raw_dictionary, seed_pair_index
from u3_symmetry import EXPECTED_GROUP_ORDER, goal_cells, symmetry_group


MATCHING_SCHEMA_VERSION = 1
TIGHT_SEED_EDGE_COUNT = 4
TIGHT_COVERED_GOAL_COUNT = 8
TIGHT_UNCOVERED_GOAL_COUNT = 19
RAW_TIGHT_MATCHING_COUNT = 233_107_875
EXPECTED_MATCHING_ORBIT_COUNT = 182_942
EXPECTED_CONCRETE_TUPLE_ORBIT_COUNT = 12_238_382
EXPECTED_REPRESENTATIVE_TUPLE_COUNT = 13_328_166
EXPECTED_RAW_CONCRETE_CONFIGURATION_COUNT = 15_731_678_979
EXPECTED_MATCHING_MANIFEST_SHA256 = (
    "21c791f2e7f04d22d8c636c1b7aa8d46169c6f3256c020f9c7d8306488cb29e9"
)


class U3Phase1Error(ValueError):
    """Raised when a Phase-1 quotient or record is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise U3Phase1Error(message)


def _canonical_json(value: object) -> bytes:
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=True
    ).encode("ascii")


@lru_cache(maxsize=1)
def target_action_digest() -> str:
    """Return the shared Plan-7 digest for the verified target action.

    Dictionary identity is recorded separately.  Keeping these two bindings
    distinct lets later work-unit code compare the action digest directly to
    the Phase-0 artifact contract instead of depending on a module-local hash
    encoding.
    """

    return plan7_target_action_digest()


@lru_cache(maxsize=1)
def _goal_actions() -> tuple[tuple[int, ...], ...]:
    actions = tuple(element.goal_permutation() for element in symmetry_group())
    _require(len(actions) == len(set(actions)) == EXPECTED_GROUP_ORDER,
             "the declared target action is not faithful of order 1,296")
    return actions


def _ordinal_matching(
    matching: Iterable[Iterable[int]],
) -> tuple[tuple[int, int], ...]:
    """Translate concrete goal-cell pairs to canonical goal ordinals."""

    concrete = tuple(sorted(tuple(sorted(pair)) for pair in matching))
    _require(len(concrete) == TIGHT_SEED_EDGE_COUNT,
             "the tight matching must contain exactly four pairs")
    _require(all(len(pair) == 2 and pair[0] != pair[1] for pair in concrete),
             "matching edges must contain two distinct goal cells")
    ordinal = {cell: index for index, cell in enumerate(goal_cells())}
    try:
        pairs = tuple(sorted(tuple(sorted((ordinal[left], ordinal[right])))
                             for left, right in concrete))
    except KeyError as exc:
        raise U3Phase1Error("matching contains a non-goal cell") from exc
    endpoints = tuple(vertex for pair in pairs for vertex in pair)
    _require(len(set(endpoints)) == TIGHT_COVERED_GOAL_COUNT,
             "tight q_goal=0 seed pairs must be disjoint")
    return pairs


def _apply_ordinal_matching(
    action: Sequence[int], pairs: Sequence[tuple[int, int]],
) -> tuple[tuple[int, int], ...]:
    return tuple(sorted(tuple(sorted((action[left], action[right])))
                        for left, right in pairs))


def _hierarchical_matching_key(
    pairs: Sequence[tuple[int, int]],
) -> tuple[tuple[int, ...], tuple[tuple[int, int], ...]]:
    normalized = tuple(sorted(pairs))
    endpoints = tuple(sorted(vertex for pair in normalized for vertex in pair))
    return endpoints, normalized


def canonical_matching_key(
    matching: Iterable[Iterable[int]],
) -> tuple[tuple[int, int], ...]:
    """Return the canonical ordinal-pair key under the verified target action.

    Canonical order is hierarchical: the endpoint tuple is minimized first,
    then the pairing.  This is the same order used by the lazy augmentation
    stream and is invariant under all 1,296 declared target symmetries.
    """

    supplied = _ordinal_matching(matching)
    return min(
        (_hierarchical_matching_key(_apply_ordinal_matching(action, supplied))
         for action in _goal_actions()),
        key=lambda item: item,
    )[1]


@dataclass(frozen=True, slots=True)
class MatchingOrbitRecord:
    """One exact orbit representative of a tight four-pair goal matching."""

    canonical_key: tuple[tuple[int, int], ...]
    goal_pairs: tuple[tuple[int, int], ...]
    orbit_size: int
    stabilizer_indices: tuple[int, ...]
    pair_seed_multiplicities: tuple[int, ...]
    action_sha256: str

    def __post_init__(self) -> None:
        _require(len(self.canonical_key) == len(self.goal_pairs)
                 == TIGHT_SEED_EDGE_COUNT,
                 "matching record does not contain four pairs")
        endpoints = tuple(vertex for pair in self.canonical_key for vertex in pair)
        _require(self.canonical_key == tuple(sorted(self.canonical_key))
                 and len(set(endpoints)) == TIGHT_COVERED_GOAL_COUNT,
                 "matching canonical key is malformed")
        _require(self.goal_pairs == tuple(
            tuple(sorted((goal_cells()[left], goal_cells()[right])))
            for left, right in self.canonical_key
        ), "matching concrete goal pairs disagree with its canonical key")
        _require(self.stabilizer_indices
                 == tuple(sorted(set(self.stabilizer_indices)))
                 and all(0 <= index < EXPECTED_GROUP_ORDER
                         for index in self.stabilizer_indices),
                 "matching stabilizer identifiers are malformed")
        _require(self.orbit_size * len(self.stabilizer_indices)
                 == EXPECTED_GROUP_ORDER,
                 "matching orbit-stabilizer product is not 1,296")
        _require(len(self.pair_seed_multiplicities) == TIGHT_SEED_EDGE_COUNT
                 and all(value in (1, 9)
                         for value in self.pair_seed_multiplicities),
                 "matching seed-pair multiplicities changed")
        _require(self.action_sha256 == target_action_digest(),
                 "matching record is bound to a different target action")

    @property
    def stabilizer_order(self) -> int:
        return len(self.stabilizer_indices)

    @property
    def raw_seed_tuple_count(self) -> int:
        return prod(self.pair_seed_multiplicities)

    def to_data(self) -> dict[str, object]:
        return {
            "schema_version": MATCHING_SCHEMA_VERSION,
            "kind": "u3_tight_goal_matching_orbit",
            "canonical_key": [list(pair) for pair in self.canonical_key],
            "goal_pairs": [list(pair) for pair in self.goal_pairs],
            "orbit_size": self.orbit_size,
            "stabilizer_order": self.stabilizer_order,
            "stabilizer_indices": list(self.stabilizer_indices),
            "pair_seed_multiplicities": list(self.pair_seed_multiplicities),
            "raw_seed_tuple_count": self.raw_seed_tuple_count,
            "dictionary_sha256": search_dictionary_digest(),
            "action_sha256": self.action_sha256,
        }


def _matching_record_from_ordinals(
    canonical_pairs: tuple[tuple[int, int], ...],
    stabilizer_indices: tuple[int, ...] | None = None,
) -> MatchingOrbitRecord:
    actions = _goal_actions()
    stabilizer = stabilizer_indices
    if stabilizer is None:
        stabilizer = tuple(
            index for index, action in enumerate(actions)
            if _apply_ordinal_matching(action, canonical_pairs) == canonical_pairs
        )
    concrete = tuple(
        tuple(sorted((goal_cells()[left], goal_cells()[right])))
        for left, right in canonical_pairs
    )
    pair_index = seed_pair_index()
    multiplicities = tuple(len(pair_index[pair]) for pair in concrete)
    return MatchingOrbitRecord(
        canonical_pairs,
        concrete,
        EXPECTED_GROUP_ORDER // len(stabilizer),
        stabilizer,
        multiplicities,
        target_action_digest(),
    )


def matching_orbit_record(
    matching: Iterable[Iterable[int]],
) -> MatchingOrbitRecord:
    """Canonicalize an arbitrary tight concrete matching and record its orbit."""

    key = canonical_matching_key(matching)
    return _matching_record_from_ordinals(key)


def _colex_rank(values: Sequence[int]) -> int:
    return sum(comb(value, position + 1)
               for position, value in enumerate(values))


def _vertex_mask(values: Iterable[int]) -> int:
    output = 0
    for value in values:
        output |= 1 << value
    return output


def _perfect_pairings(
    values: tuple[int, ...],
) -> Iterator[tuple[tuple[int, int], ...]]:
    if not values:
        yield ()
        return
    first = values[0]
    for partner_position in range(1, len(values)):
        partner = values[partner_position]
        remainder = values[1:partner_position] + values[partner_position + 1:]
        for suffix in _perfect_pairings(remainder):
            yield ((first, partner),) + suffix


def iter_matching_orbits() -> Iterator[MatchingOrbitRecord]:
    """Lazily yield all canonical tight matching representatives.

    A 2,220,075-byte rank bitmap marks endpoint-subset orbits.  At no point is
    either the 233-million-object raw matching layer or the 182,942-record
    result manifest retained in memory.
    """

    _require(len(seed_pair_index()) == comb(27, 2),
             "the two-goal seed graph is no longer complete on 27 goals")
    actions = _goal_actions()
    seen_subsets = bytearray(comb(27, TIGHT_COVERED_GOAL_COUNT))
    for endpoints in combinations(range(27), TIGHT_COVERED_GOAL_COUNT):
        if seen_subsets[_colex_rank(endpoints)]:
            continue
        endpoint_mask = _vertex_mask(endpoints)
        subset_stabilizer: list[int] = []
        for index, action in enumerate(actions):
            image = tuple(sorted(action[vertex] for vertex in endpoints))
            seen_subsets[_colex_rank(image)] = 1
            if _vertex_mask(image) == endpoint_mask:
                subset_stabilizer.append(index)

        for pairing in _perfect_pairings(endpoints):
            images = tuple(_apply_ordinal_matching(actions[index], pairing)
                           for index in subset_stabilizer)
            if pairing != min(images):
                continue
            matching_stabilizer = tuple(
                index for index, image in zip(subset_stabilizer, images)
                if image == pairing
            )
            yield _matching_record_from_ordinals(pairing, matching_stabilizer)


def _cycle_type(permutation: Sequence[int]) -> tuple[int, ...]:
    seen: set[int] = set()
    lengths: list[int] = []
    for start in range(len(permutation)):
        if start in seen:
            continue
        current = start
        length = 0
        while current not in seen:
            seen.add(current)
            length += 1
            current = permutation[current]
        lengths.append(length)
    return tuple(sorted(lengths))


def _fixed_four_matchings(permutation: Sequence[int]) -> int:
    """Count invariant four-matchings independently via edge-orbit packing."""

    if all(source == target for source, target in enumerate(permutation)):
        # Choose eight endpoints and one of the 7!! pairings.
        return comb(27, 8) * 105

    edges = tuple(combinations(range(27), 2))
    unseen = set(edges)
    eligible_orbits: list[tuple[int, int]] = []
    for edge in edges:
        if edge not in unseen:
            continue
        orbit: list[tuple[int, int]] = []
        current = edge
        while current not in orbit:
            orbit.append(current)
            unseen.discard(current)
            current = tuple(sorted((permutation[current[0]],
                                    permutation[current[1]])))
        if len(orbit) > TIGHT_SEED_EDGE_COUNT:
            continue
        vertices = 0
        disjoint = True
        for left, right in orbit:
            edge_vertices = (1 << left) | (1 << right)
            if vertices & edge_vertices:
                disjoint = False
                break
            vertices |= edge_vertices
        if disjoint:
            eligible_orbits.append((len(orbit), vertices))

    # A fixed matching is a unique disjoint union of eligible edge orbits.
    states: dict[tuple[int, int], int] = {(0, 0): 1}
    for edge_count, vertices in eligible_orbits:
        for (used_edges, used_vertices), count in tuple(states.items()):
            if (used_edges + edge_count <= TIGHT_SEED_EDGE_COUNT
                    and not (used_vertices & vertices)):
                key = (used_edges + edge_count, used_vertices | vertices)
                states[key] = states.get(key, 0) + count
    return sum(count for (edge_count, _), count in states.items()
               if edge_count == TIGHT_SEED_EDGE_COUNT)


@dataclass(frozen=True, slots=True)
class BurnsideTerm:
    cycle_type: tuple[tuple[int, int], ...]
    action_count: int
    fixed_matchings: int

    @property
    def contribution(self) -> int:
        return self.action_count * self.fixed_matchings

    def to_data(self) -> dict[str, object]:
        return {
            "cycle_type": [[length, count] for length, count in self.cycle_type],
            "action_count": self.action_count,
            "fixed_matchings": self.fixed_matchings,
            "contribution": self.contribution,
        }


@dataclass(frozen=True, slots=True)
class BurnsideCensus:
    terms: tuple[BurnsideTerm, ...]
    fixed_point_sum: int
    orbit_count: int
    action_sha256: str

    def to_data(self) -> dict[str, object]:
        return {
            "schema_version": MATCHING_SCHEMA_VERSION,
            "kind": "u3_tight_matching_burnside_census",
            "terms": [term.to_data() for term in self.terms],
            "fixed_point_sum": self.fixed_point_sum,
            "group_order": EXPECTED_GROUP_ORDER,
            "orbit_count": self.orbit_count,
            "action_sha256": self.action_sha256,
        }


@lru_cache(maxsize=1)
def matching_burnside_census() -> BurnsideCensus:
    """Return the independent exact Burnside census for four-matchings."""

    type_counts = Counter(_cycle_type(action) for action in _goal_actions())
    representative: dict[tuple[int, ...], tuple[int, ...]] = {}
    for action in _goal_actions():
        representative.setdefault(_cycle_type(action), action)
    terms: list[BurnsideTerm] = []
    for cycle_type in sorted(type_counts):
        compact = tuple(sorted(Counter(cycle_type).items()))
        terms.append(BurnsideTerm(
            compact,
            type_counts[cycle_type],
            _fixed_four_matchings(representative[cycle_type]),
        ))
    fixed_sum = sum(term.contribution for term in terms)
    _require(fixed_sum % EXPECTED_GROUP_ORDER == 0,
             "matching Burnside average is not integral")
    orbit_count = fixed_sum // EXPECTED_GROUP_ORDER
    _require(orbit_count == EXPECTED_MATCHING_ORBIT_COUNT,
             "tight matching Burnside census changed")
    return BurnsideCensus(
        tuple(terms), fixed_sum, orbit_count, target_action_digest()
    )


@dataclass(frozen=True, slots=True)
class MatchingCensusSummary:
    orbit_count: int
    raw_matching_count: int
    stabilizer_histogram: tuple[tuple[int, int], ...]
    manifest_sha256: str
    burnside_orbit_count: int
    action_sha256: str
    exhausted: bool = True

    def to_data(self) -> dict[str, object]:
        return {
            "schema_version": MATCHING_SCHEMA_VERSION,
            "kind": "u3_tight_matching_stream_census",
            "exhausted": self.exhausted,
            "orbit_count": self.orbit_count,
            "raw_matching_count": self.raw_matching_count,
            "expected_raw_matching_count": RAW_TIGHT_MATCHING_COUNT,
            "stabilizer_histogram": {
                str(order): count for order, count in self.stabilizer_histogram
            },
            "orbit_stabilizer_checked_per_record": True,
            "manifest_sha256": self.manifest_sha256,
            "burnside_orbit_count": self.burnside_orbit_count,
            "independent_counts_agree": self.orbit_count
            == self.burnside_orbit_count,
            "dictionary_sha256": search_dictionary_digest(),
            "action_sha256": self.action_sha256,
        }


def exhaust_matching_census(
    record_sink: Callable[[MatchingOrbitRecord], None] | None = None,
) -> MatchingCensusSummary:
    """Exhaust and check the lazy stream without retaining its manifest."""

    count = 0
    raw_sum = 0
    stabilizers: Counter[int] = Counter()
    digest = hashlib.sha256(b"u3-plan7-matching-manifest-v1\0")
    for record in iter_matching_orbits():
        _require(record.orbit_size * record.stabilizer_order
                 == EXPECTED_GROUP_ORDER,
                 "matching orbit-stabilizer check failed during exhaustion")
        count += 1
        raw_sum += record.orbit_size
        stabilizers[record.stabilizer_order] += 1
        digest.update(_canonical_json(record.to_data()))
        digest.update(b"\n")
        if record_sink is not None:
            record_sink(record)
    burnside = matching_burnside_census()
    _require(count == burnside.orbit_count == EXPECTED_MATCHING_ORBIT_COUNT,
             "lazy matching generator disagrees with Burnside")
    _require(raw_sum == RAW_TIGHT_MATCHING_COUNT,
             "matching orbit sizes do not sum to the raw tight count")
    manifest_sha256 = digest.hexdigest()
    _require(manifest_sha256 == EXPECTED_MATCHING_MANIFEST_SHA256,
             "matching manifest digest changed")
    return MatchingCensusSummary(
        count,
        raw_sum,
        tuple(sorted(stabilizers.items())),
        manifest_sha256,
        burnside.orbit_count,
        target_action_digest(),
    )


@lru_cache(maxsize=200_000)
def _column_image(group_index: int, column_index: int) -> int:
    return symmetry_group()[group_index].column_image(column_index)


def _apply_seed_tuple(
    group_index: int, seed_indices: Sequence[int]
) -> tuple[int, ...]:
    return tuple(sorted(_column_image(group_index, index)
                        for index in seed_indices))


@dataclass(frozen=True, slots=True)
class SeedTupleOrbit:
    """A lightweight concrete seed-tuple orbit under one matching stabilizer."""

    matching_key: tuple[tuple[int, int], ...]
    seed_indices: tuple[int, ...]
    matching_orbit_size: int
    matching_stabilizer_order: int
    tuple_orbit_size: int
    tuple_stabilizer_indices: tuple[int, ...]
    action_sha256: str

    def __post_init__(self) -> None:
        _require(len(self.seed_indices) == len(set(self.seed_indices))
                 == TIGHT_SEED_EDGE_COUNT
                 and self.seed_indices == tuple(sorted(self.seed_indices)),
                 "seed tuple must contain four canonical distinct columns")
        _require(self.tuple_stabilizer_indices
                 == tuple(sorted(set(self.tuple_stabilizer_indices))),
                 "tuple stabilizer identifiers are malformed")
        _require(self.tuple_orbit_size * len(self.tuple_stabilizer_indices)
                 == self.matching_stabilizer_order,
                 "tuple quotient did not use the matching stabilizer")
        _require(self.matching_orbit_size * self.matching_stabilizer_order
                 == EXPECTED_GROUP_ORDER,
                 "parent matching orbit-stabilizer product changed")
        _require(self.action_sha256 == target_action_digest(),
                 "tuple orbit is bound to a different action")

    @property
    def full_orbit_size(self) -> int:
        return self.matching_orbit_size * self.tuple_orbit_size

    @property
    def tuple_stabilizer_order(self) -> int:
        return len(self.tuple_stabilizer_indices)

    def to_data(self) -> dict[str, object]:
        return {
            "schema_version": MATCHING_SCHEMA_VERSION,
            "kind": "u3_tight_concrete_seed_tuple_orbit",
            "matching_key": [list(pair) for pair in self.matching_key],
            "seed_indices": list(self.seed_indices),
            "matching_orbit_size": self.matching_orbit_size,
            "matching_stabilizer_order": self.matching_stabilizer_order,
            "tuple_orbit_size_under_matching_stabilizer": self.tuple_orbit_size,
            "tuple_stabilizer_order": self.tuple_stabilizer_order,
            "tuple_stabilizer_indices": list(self.tuple_stabilizer_indices),
            "full_orbit_size": self.full_orbit_size,
            "dictionary_sha256": search_dictionary_digest(),
            "action_sha256": self.action_sha256,
        }


def iter_seed_tuple_orbits(
    matching: MatchingOrbitRecord,
) -> Iterator[SeedTupleOrbit]:
    """Yield concrete seed tuples modulo exactly the matching stabilizer."""

    _require(type(matching) is MatchingOrbitRecord,
             "seed tuple stream requires a matching orbit record")
    pair_index = seed_pair_index()
    domains = tuple(pair_index[pair] for pair in matching.goal_pairs)
    stabilizer = matching.stabilizer_indices
    if len(stabilizer) == 1:
        # The overwhelmingly common case: every raw tuple is already an orbit.
        identity = stabilizer[0]
        for choices in product(*domains):
            seeds = tuple(sorted(choices))
            yield SeedTupleOrbit(
                matching.canonical_key,
                seeds,
                matching.orbit_size,
                1,
                1,
                (identity,),
                target_action_digest(),
            )
        return

    for choices in product(*domains):
        seeds = tuple(sorted(choices))
        images = tuple(_apply_seed_tuple(index, seeds) for index in stabilizer)
        if seeds != min(images):
            continue
        tuple_stabilizer = tuple(
            index for index, image in zip(stabilizer, images) if image == seeds
        )
        yield SeedTupleOrbit(
            matching.canonical_key,
            seeds,
            matching.orbit_size,
            matching.stabilizer_order,
            matching.stabilizer_order // len(tuple_stabilizer),
            tuple_stabilizer,
            target_action_digest(),
        )


@dataclass(frozen=True, slots=True)
class TypedGoalDomain:
    goal_ordinal: int
    goal_cell: int
    candidate_indices: tuple[int, ...]
    original_pool_size: int
    removed_by_clean_saturation: int

    def to_data(self) -> dict[str, object]:
        return {
            "goal_ordinal": self.goal_ordinal,
            "goal_cell": self.goal_cell,
            "candidate_indices": list(self.candidate_indices),
            "original_pool_size": self.original_pool_size,
            "active_size": len(self.candidate_indices),
            "removed_by_clean_saturation": self.removed_by_clean_saturation,
        }


@dataclass(frozen=True, slots=True)
class PortDomainMetric:
    goal_ordinal: int
    pool_size: int
    touching_seed_junk: int
    footprint_histogram: tuple[tuple[int, int], ...]
    active_size: int
    removed_by_clean_saturation: int

    def to_data(self) -> dict[str, object]:
        return {
            "goal_ordinal": self.goal_ordinal,
            "pool_size": self.pool_size,
            "touching_seed_junk": self.touching_seed_junk,
            "footprint_histogram": {
                str(size): count for size, count in self.footprint_histogram
            },
            "active_size": self.active_size,
            "removed_by_clean_saturation": self.removed_by_clean_saturation,
        }


@dataclass(frozen=True, slots=True)
class PositionalWorkEstimate:
    exact_active_cartesian_size: int
    proved_completion_lower_bound: int
    proved_completion_upper_bound: int
    proof: str = "independent_typed_domain_product_upper_bound"

    def to_data(self) -> dict[str, object]:
        return {
            "exact_active_cartesian_size": self.exact_active_cartesian_size,
            "proved_completion_lower_bound": self.proved_completion_lower_bound,
            "proved_completion_upper_bound": self.proved_completion_upper_bound,
            "proof": self.proof,
        }


@dataclass(frozen=True, slots=True)
class SeedTupleRecord:
    """One tuple orbit with exact seed-conditioned active-domain data."""

    matching_key: tuple[tuple[int, int], ...]
    seed_indices: tuple[int, ...]
    matching_orbit_size: int
    tuple_orbit_size: int
    tuple_stabilizer_indices: tuple[int, ...]
    residual: int
    cell_multiplicities: tuple[tuple[int, int], ...]
    seed_junk_multiplicities: tuple[tuple[int, int], ...]
    uncovered_goal_ordinals: tuple[int, ...]
    one_goal_domains: tuple[TypedGoalDomain, ...]
    active_domain_sha256: str
    residual_span_rank: int
    residual_in_active_span: bool
    open_seed_cells: tuple[int, ...]
    closed_seed_cells: tuple[int, ...]
    odd_seed_cell_touch_counts: tuple[tuple[int, int], ...]
    forced_candidates: tuple[tuple[int, int], ...]
    port_metrics: tuple[PortDomainMetric, ...]
    work_estimate: PositionalWorkEstimate
    root_status: str
    action_sha256: str

    @property
    def tuple_stabilizer_order(self) -> int:
        return len(self.tuple_stabilizer_indices)

    @property
    def raw_configuration_weight(self) -> int:
        return self.matching_orbit_size * self.tuple_orbit_size

    def to_data(self) -> dict[str, object]:
        return {
            "schema_version": MATCHING_SCHEMA_VERSION,
            "kind": "u3_tight_seed_tuple_active_domain",
            "matching_key": [list(pair) for pair in self.matching_key],
            "seed_indices": list(self.seed_indices),
            "matching_orbit_size": self.matching_orbit_size,
            "tuple_orbit_size_under_matching_stabilizer": self.tuple_orbit_size,
            "tuple_stabilizer_order": self.tuple_stabilizer_order,
            "tuple_stabilizer_indices": list(self.tuple_stabilizer_indices),
            "raw_configuration_weight": self.raw_configuration_weight,
            "residual_hex": hex(self.residual),
            "cell_multiplicities": [list(item) for item in self.cell_multiplicities],
            "zero_multiplicity_cells_implicit": True,
            "seed_junk_multiplicities": [
                list(item) for item in self.seed_junk_multiplicities
            ],
            "uncovered_goal_ordinals": list(self.uncovered_goal_ordinals),
            "one_goal_domains": [domain.to_data()
                                 for domain in self.one_goal_domains],
            "active_domain_sha256": self.active_domain_sha256,
            "residual_span_rank": self.residual_span_rank,
            "residual_in_active_span": self.residual_in_active_span,
            "open_seed_cells": list(self.open_seed_cells),
            "closed_seed_cells": list(self.closed_seed_cells),
            "odd_seed_cell_touch_counts": [
                list(item) for item in self.odd_seed_cell_touch_counts
            ],
            "forced_candidates": [list(item) for item in self.forced_candidates],
            "port_metrics": [metric.to_data() for metric in self.port_metrics],
            "work_estimate": self.work_estimate.to_data(),
            "root_status": self.root_status,
            "dictionary_sha256": search_dictionary_digest(),
            "action_sha256": self.action_sha256,
        }


def active_domain_digest(domains: Sequence[TypedGoalDomain]) -> str:
    """Digest an ordered set of exact Phase-1 typed candidate domains."""

    digest = hashlib.sha256(b"u3-plan7-active-one-goal-domains-v1\0")
    digest.update(search_dictionary_digest().encode("ascii"))
    for domain in domains:
        digest.update(domain.goal_ordinal.to_bytes(1, "little"))
        digest.update(len(domain.candidate_indices).to_bytes(2, "little"))
        for index in domain.candidate_indices:
            digest.update(index.to_bytes(4, "little"))
    return digest.hexdigest()


def _span_rank_and_membership(
    masks: Iterable[int], residual: int,
) -> tuple[int, bool]:
    basis: dict[int, int] = {}
    for supplied in masks:
        value = supplied
        while value:
            pivot = value.bit_length() - 1
            if pivot in basis:
                value ^= basis[pivot]
            else:
                basis[pivot] = value
                break
    value = residual
    while value:
        pivot = value.bit_length() - 1
        if pivot not in basis:
            return len(basis), False
        value ^= basis[pivot]
    return len(basis), True


def build_seed_tuple_record(
    matching: MatchingOrbitRecord,
    tuple_orbit: SeedTupleOrbit,
) -> SeedTupleRecord:
    """Build exact residual, multiplicity, domain, port, and rank fields."""

    _require(type(matching) is MatchingOrbitRecord
             and type(tuple_orbit) is SeedTupleOrbit,
             "tuple enrichment requires matching and tuple orbit records")
    _require(tuple_orbit.matching_key == matching.canonical_key,
             "seed tuple belongs to a different matching")
    _require(tuple_orbit.matching_orbit_size == matching.orbit_size
             and tuple_orbit.matching_stabilizer_order
             == matching.stabilizer_order,
             "seed tuple parent orbit metadata disagrees with its matching")
    _require(set(tuple_orbit.tuple_stabilizer_indices)
             <= set(matching.stabilizer_indices),
             "tuple stabilizer is not contained in the matching stabilizer")
    records = compile_columns()
    incidence = goal_incidence_index()
    _require(tuple(incidence.goal_coordinates) == goal_cells(),
             "compiler and symmetry goal orders disagree")
    _, _, target, _ = raw_dictionary()

    multiplicities: Counter[int] = Counter()
    residual = target
    seed_junk: Counter[int] = Counter()
    covered_goals: set[int] = set()
    for index in tuple_orbit.seed_indices:
        record = records[index]
        _require(record.goal_bucket == 2,
                 "concrete seed tuple contains a non-two-goal column")
        residual ^= record.expansion_mask
        multiplicities.update(record.box_cells)
        seed_junk.update(record.junk_cells)
        covered_goals.update(goal_cells().index(cell) for cell in record.goal_pins)
    realized_pairs = tuple(sorted(
        records[index].goal_pins for index in tuple_orbit.seed_indices
    ))
    _require(realized_pairs == matching.goal_pairs,
             "concrete seeds do not realize the matching's four pairs")
    expected_covered = {vertex for pair in matching.canonical_key for vertex in pair}
    _require(covered_goals == expected_covered,
             "concrete seeds do not realize their matching")
    uncovered = tuple(vertex for vertex in range(27)
                      if vertex not in covered_goals)
    _require(len(uncovered) == TIGHT_UNCOVERED_GOAL_COUNT,
             "tight seed tuple does not leave 19 goals")

    tuple_images = tuple(
        _apply_seed_tuple(index, tuple_orbit.seed_indices)
        for index in matching.stabilizer_indices
    )
    _require(tuple_orbit.seed_indices == min(tuple_images),
             "seed tuple is not canonical under the matching stabilizer")
    exact_tuple_stabilizer = tuple(
        index for index, image in zip(matching.stabilizer_indices, tuple_images)
        if image == tuple_orbit.seed_indices
    )
    _require(tuple_orbit.tuple_stabilizer_indices == exact_tuple_stabilizer
             and tuple_orbit.tuple_orbit_size == len(set(tuple_images)),
             "seed tuple stabilizer/orbit evidence does not replay")

    saturated = frozenset(cell for cell, count in seed_junk.items() if count >= 2)
    seed_cells = frozenset(seed_junk)
    typed_domains: list[TypedGoalDomain] = []
    port_metrics: list[PortDomainMetric] = []
    all_active: list[int] = []
    touching_candidates: dict[int, set[int]] = {
        cell: set() for cell in seed_cells
    }
    for goal in uncovered:
        pool = incidence.one_goal[goal]
        _require(len(pool) == 655, "one-goal pool size changed")
        active: list[int] = []
        footprints: Counter[int] = Counter()
        touching = 0
        for candidate in pool:
            junk = records[candidate].junk_cells
            footprint = sum(cell in seed_cells for cell in junk)
            footprints[footprint] += 1
            if footprint:
                touching += 1
            if any(cell in saturated for cell in junk):
                continue
            active.append(candidate)
            for cell in junk:
                if cell in touching_candidates:
                    touching_candidates[cell].add(candidate)
        domain = TypedGoalDomain(
            goal,
            goal_cells()[goal],
            tuple(active),
            len(pool),
            len(pool) - len(active),
        )
        typed_domains.append(domain)
        all_active.extend(active)
        port_metrics.append(PortDomainMetric(
            goal,
            len(pool),
            touching,
            tuple(sorted(footprints.items())),
            len(active),
            len(pool) - len(active),
        ))

    odd_cells = tuple(sorted(cell for cell, count in seed_junk.items()
                             if count & 1))
    odd_touch_counts = tuple(
        (cell, len(touching_candidates[cell])) for cell in odd_cells
    )
    forced = tuple(
        (cell, next(iter(touching_candidates[cell])))
        for cell in odd_cells if len(touching_candidates[cell]) == 1
    )
    open_cells = tuple(sorted(cell for cell in seed_cells
                              if touching_candidates[cell]))
    closed_cells = tuple(sorted(seed_cells - set(open_cells)))

    active_domains = tuple(typed_domains)
    domain_digest = active_domain_digest(active_domains)
    rank, contains = _span_rank_and_membership(
        (records[index].expansion_mask for index in all_active), residual
    )
    cartesian_size = prod(len(domain.candidate_indices)
                          for domain in active_domains)
    work = PositionalWorkEstimate(
        cartesian_size,
        0,
        cartesian_size,
    )
    if any(count > 2 for count in seed_junk.values()):
        root_status = "rejected_clean_multiplicity_overflow"
    elif any(not domain.candidate_indices for domain in active_domains):
        root_status = "rejected_empty_typed_domain"
    elif any(count == 0 for _, count in odd_touch_counts):
        root_status = "rejected_closed_odd_seed_cell"
    elif not contains:
        root_status = "rejected_residual_outside_active_span"
    else:
        root_status = "active"

    return SeedTupleRecord(
        matching.canonical_key,
        tuple_orbit.seed_indices,
        matching.orbit_size,
        tuple_orbit.tuple_orbit_size,
        tuple_orbit.tuple_stabilizer_indices,
        residual,
        tuple(sorted(multiplicities.items())),
        tuple(sorted(seed_junk.items())),
        uncovered,
        active_domains,
        domain_digest,
        rank,
        contains,
        open_cells,
        closed_cells,
        odd_touch_counts,
        forced,
        tuple(port_metrics),
        work,
        root_status,
        target_action_digest(),
    )


def iter_seed_tuple_records(
    matching: MatchingOrbitRecord,
) -> Iterator[SeedTupleRecord]:
    """Lazily enrich every concrete tuple orbit for one matching."""

    for tuple_orbit in iter_seed_tuple_orbits(matching):
        yield build_seed_tuple_record(matching, tuple_orbit)


@dataclass(frozen=True, slots=True)
class SeedTupleCensusSummary:
    matching_orbit_count: int
    tuple_orbit_count: int
    representative_raw_tuple_count: int
    raw_configuration_count: int
    tuple_stabilizer_histogram: tuple[tuple[int, int], ...]
    action_sha256: str
    exact: bool = True

    def to_data(self) -> dict[str, object]:
        return {
            "schema_version": MATCHING_SCHEMA_VERSION,
            "kind": "u3_tight_concrete_seed_tuple_census",
            "exact": self.exact,
            "matching_orbit_count": self.matching_orbit_count,
            "tuple_orbit_count": self.tuple_orbit_count,
            "representative_raw_tuple_count": self.representative_raw_tuple_count,
            "raw_configuration_count": self.raw_configuration_count,
            "tuple_stabilizer_histogram": {
                str(order): count
                for order, count in self.tuple_stabilizer_histogram
            },
            "tuple_orbit_stabilizer_checked": True,
            "trivial_matching_stabilizer_blocks_counted_by_exact_product": True,
            "nontrivial_matching_stabilizer_tuples_enumerated": True,
            "enriched_record_stream": "iter_seed_tuple_records(matching)",
            "dictionary_sha256": search_dictionary_digest(),
            "action_sha256": self.action_sha256,
        }


def concrete_seed_tuple_census() -> SeedTupleCensusSummary:
    """Exhaust the exact global concrete-tuple quotient census.

    For a trivial matching stabilizer each Cartesian tuple is provably its own
    orbit, so that block is counted by its exact product.  Every nontrivial
    block is explicitly orbit-enumerated.  Enriched active-domain records stay
    lazy because retaining more than twelve million such records would defeat
    the work-unit design.
    """

    matching_count = 0
    tuple_orbits = 0
    representative_raw = 0
    raw_configurations = 0
    stabilizers: Counter[int] = Counter()
    for matching in iter_matching_orbits():
        matching_count += 1
        raw_block = matching.raw_seed_tuple_count
        representative_raw += raw_block
        raw_configurations += matching.orbit_size * raw_block
        if matching.stabilizer_order == 1:
            tuple_orbits += raw_block
            stabilizers[1] += raw_block
            continue
        relative_sum = 0
        for tuple_orbit in iter_seed_tuple_orbits(matching):
            tuple_orbits += 1
            relative_sum += tuple_orbit.tuple_orbit_size
            stabilizers[tuple_orbit.tuple_stabilizer_order] += 1
        _require(relative_sum == raw_block,
                 "tuple orbit sizes do not cover a matching's Cartesian block")
    _require(matching_count == EXPECTED_MATCHING_ORBIT_COUNT,
             "tuple census did not cover every matching orbit")
    _require(tuple_orbits == EXPECTED_CONCRETE_TUPLE_ORBIT_COUNT,
             "global concrete tuple orbit count changed")
    _require(representative_raw == EXPECTED_REPRESENTATIVE_TUPLE_COUNT,
             "representative matching tuple-product sum changed")
    _require(raw_configurations == EXPECTED_RAW_CONCRETE_CONFIGURATION_COUNT,
             "raw concrete matching/tuple configuration count changed")
    _require(sum((EXPECTED_GROUP_ORDER // order) * count
                 for order, count in stabilizers.items()) == raw_configurations,
             "global concrete tuple orbit sizes do not cover the raw layer")
    return SeedTupleCensusSummary(
        matching_count,
        tuple_orbits,
        representative_raw,
        raw_configurations,
        tuple(sorted(stabilizers.items())),
        target_action_digest(),
    )


@dataclass(frozen=True, slots=True)
class MatchingPilotSample:
    records: tuple[MatchingOrbitRecord, ...]
    stratum_populations: tuple[tuple[str, int], ...]
    source_records_seen: int
    source_exhausted_for_sampling: bool
    sample_sha256: str
    production_exhaustion: bool = False

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "u3_phase1_deterministic_matching_pilot_sample",
            "scope": "deterministic_stratified_pilot",
            "record_keys": [[list(pair) for pair in record.canonical_key]
                            for record in self.records],
            "stratum_populations": dict(self.stratum_populations),
            "source_records_seen": self.source_records_seen,
            "source_exhausted_for_sampling": self.source_exhausted_for_sampling,
            "production_exhaustion": self.production_exhaustion,
            "proof_claim": "none_measurement_only",
            "sample_sha256": self.sample_sha256,
            "dictionary_sha256": search_dictionary_digest(),
            "action_sha256": target_action_digest(),
        }


def _matching_stratum(record: MatchingOrbitRecord) -> str:
    histogram = Counter(record.pair_seed_multiplicities)
    return (
        f"matching-stabilizer-{record.stabilizer_order}:"
        f"pair-pools-1x{histogram[1]}-9x{histogram[9]}"
    )


def deterministic_matching_sample(
    *,
    per_stratum: int = 1,
    max_records: int | None = None,
    salt: str = "plan7-phase1-v1",
) -> MatchingPilotSample:
    """Choose stable lowest-hash representatives in observed cost strata."""

    _require(type(per_stratum) is int and per_stratum > 0,
             "per_stratum must be a positive integer")
    _require(max_records is None
             or (type(max_records) is int and max_records > 0),
             "max_records must be None or a positive integer")
    populations: Counter[str] = Counter()
    buckets: dict[str, list[tuple[str, MatchingOrbitRecord]]] = defaultdict(list)
    seen = 0
    source_exhausted = True
    for record in iter_matching_orbits():
        if max_records is not None and seen >= max_records:
            # Fetching this one-record lookahead proves that the selection
            # prefix, rather than the mathematical source, ended the scan.
            source_exhausted = False
            break
        seen += 1
        stratum = _matching_stratum(record)
        populations[stratum] += 1
        score = hashlib.sha256(
            salt.encode("utf8") + b"\0" + _canonical_json(record.canonical_key)
        ).hexdigest()
        bucket = buckets[stratum]
        bucket.append((score, record))
        bucket.sort(key=lambda item: (item[0], item[1].canonical_key))
        del bucket[per_stratum:]
    selected = tuple(sorted(
        (record for bucket in buckets.values() for _, record in bucket),
        key=lambda record: record.canonical_key,
    ))
    payload = {
        "salt": salt,
        "per_stratum": per_stratum,
        "max_records": max_records,
        "keys": [[list(pair) for pair in record.canonical_key]
                 for record in selected],
    }
    return MatchingPilotSample(
        selected,
        tuple(sorted(populations.items())),
        seen,
        source_exhausted,
        hashlib.sha256(_canonical_json(payload)).hexdigest(),
        False,
    )


def _tuple_footprint_stratum(
    matching: MatchingOrbitRecord, tuple_orbit: SeedTupleOrbit,
) -> str:
    records = compile_columns()
    multiplicities: Counter[int] = Counter()
    for index in tuple_orbit.seed_indices:
        multiplicities.update(records[index].junk_cells)
    count_histogram = Counter(multiplicities.values())
    return (
        f"matching-stabilizer-{matching.stabilizer_order}:"
        f"seed-junk-{len(multiplicities)}:"
        f"m1-{count_histogram[1]}-m2-{count_histogram[2]}-"
        f"overflow-{sum(count for value, count in count_histogram.items() if value > 2)}"
    )


def deterministic_tuple_sample(
    matching: MatchingOrbitRecord,
    *,
    per_stratum: int = 1,
    max_tuple_orbits: int | None = None,
    salt: str = "plan7-phase1-v1",
) -> tuple[tuple[SeedTupleOrbit, ...], dict[str, object]]:
    """Choose deterministic seed-footprint representatives for one matching."""

    _require(type(per_stratum) is int and per_stratum > 0,
             "per_stratum must be a positive integer")
    _require(max_tuple_orbits is None
             or (type(max_tuple_orbits) is int and max_tuple_orbits > 0),
             "max_tuple_orbits must be None or a positive integer")
    populations: Counter[str] = Counter()
    buckets: dict[str, list[tuple[str, SeedTupleOrbit]]] = defaultdict(list)
    seen = 0
    source_exhausted = True
    for item in iter_seed_tuple_orbits(matching):
        if max_tuple_orbits is not None and seen >= max_tuple_orbits:
            source_exhausted = False
            break
        seen += 1
        stratum = _tuple_footprint_stratum(matching, item)
        populations[stratum] += 1
        score = hashlib.sha256(
            salt.encode("utf8") + b"\0" + _canonical_json(item.seed_indices)
        ).hexdigest()
        bucket = buckets[stratum]
        bucket.append((score, item))
        bucket.sort(key=lambda pair: (pair[0], pair[1].seed_indices))
        del bucket[per_stratum:]
    selected = tuple(sorted(
        (item for bucket in buckets.values() for _, item in bucket),
        key=lambda item: item.seed_indices,
    ))
    metadata: dict[str, object] = {
        "scope": "deterministic_stratified_pilot",
        "matching_key": [list(pair) for pair in matching.canonical_key],
        "stratum_populations": dict(sorted(populations.items())),
        "source_tuple_orbits_seen": seen,
        "source_exhausted_for_sampling": source_exhausted,
        "production_exhaustion": False,
        "proof_claim": "none_measurement_only",
        "dictionary_sha256": search_dictionary_digest(),
        "action_sha256": target_action_digest(),
        "sample_sha256": hashlib.sha256(_canonical_json({
            "salt": salt,
            "per_stratum": per_stratum,
            "max_tuple_orbits": max_tuple_orbits,
            "seeds": [list(item.seed_indices) for item in selected],
        })).hexdigest(),
    }
    return selected, metadata


def run_stratified_pilot(
    *,
    matching_per_stratum: int = 1,
    tuple_per_stratum: int = 1,
    max_matching_records: int | None = 100,
    max_tuple_orbits_per_matching: int | None = 100,
    salt: str = "plan7-phase1-v1",
) -> dict[str, object]:
    """Measure seed-conditioned Phase-1 fields on a labelled pilot sample."""

    matching_sample = deterministic_matching_sample(
        per_stratum=matching_per_stratum,
        max_records=max_matching_records,
        salt=salt,
    )
    enriched: list[SeedTupleRecord] = []
    tuple_metadata: list[dict[str, object]] = []
    for matching in matching_sample.records:
        choices, metadata = deterministic_tuple_sample(
            matching,
            per_stratum=tuple_per_stratum,
            max_tuple_orbits=max_tuple_orbits_per_matching,
            salt=salt,
        )
        tuple_metadata.append(metadata)
        enriched.extend(build_seed_tuple_record(matching, choice)
                        for choice in choices)

    status_weight: Counter[str] = Counter()
    rank_weight: Counter[int] = Counter()
    footprint_weight: Counter[int] = Counter()
    span_outside_weight = 0
    pool_observations = 0
    port_touches = 0
    saturation_removals = 0
    forced_odd_cells = 0
    raw_weight = 0
    for record in enriched:
        weight = record.raw_configuration_weight
        raw_weight += weight
        status_weight[record.root_status] += weight
        rank_weight[record.residual_span_rank] += weight
        if not record.residual_in_active_span:
            span_outside_weight += weight
        forced_odd_cells += len(record.forced_candidates) * weight
        for metric in record.port_metrics:
            pool_observations += metric.pool_size * weight
            port_touches += metric.touching_seed_junk * weight
            saturation_removals += metric.removed_by_clean_saturation * weight
            for footprint, count in metric.footprint_histogram:
                footprint_weight[footprint] += count * weight

    return {
        "schema_version": MATCHING_SCHEMA_VERSION,
        "kind": "u3_phase1_seed_conditioned_pilot",
        "scope": "deterministic_stratified_pilot",
        "production_exhaustion": False,
        "proof_claim": "none_measurement_only",
        "matching_sample": matching_sample.to_data(),
        "tuple_samples": tuple_metadata,
        "enriched_tuple_record_count": len(enriched),
        "sample_raw_orbit_weight": raw_weight,
        "root_status_weight": dict(sorted(status_weight.items())),
        "residual_span_rank_weight": {
            str(rank): count for rank, count in sorted(rank_weight.items())
        },
        "residual_outside_span_weight": span_outside_weight,
        "port_pool_observations_weight": pool_observations,
        "port_touching_observations_weight": port_touches,
        "port_footprint_histogram_weight": {
            str(size): count for size, count in sorted(footprint_weight.items())
        },
        "clean_saturation_removals_weight": saturation_removals,
        "forced_odd_seed_cells_weight": forced_odd_cells,
        "unavailable_in_phase1": [
            "decoder_hit_or_empty_rates",
            "projected_sign_rows",
            "reduced_factor_graph_width",
        ],
        "dictionary_sha256": search_dictionary_digest(),
        "action_sha256": target_action_digest(),
    }


def _main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("burnside")
    subparsers.add_parser("matching-census")
    subparsers.add_parser("tuple-census")
    pilot = subparsers.add_parser("pilot")
    pilot.add_argument("--max-matching-records", type=int, default=100)
    pilot.add_argument("--max-tuple-orbits", type=int, default=100)
    pilot.add_argument("--matching-per-stratum", type=int, default=1)
    pilot.add_argument("--tuple-per-stratum", type=int, default=1)
    args = parser.parse_args()
    if args.command == "burnside":
        result: object = matching_burnside_census().to_data()
    elif args.command == "matching-census":
        result = exhaust_matching_census().to_data()
    elif args.command == "tuple-census":
        result = concrete_seed_tuple_census().to_data()
    else:
        result = run_stratified_pilot(
            matching_per_stratum=args.matching_per_stratum,
            tuple_per_stratum=args.tuple_per_stratum,
            max_matching_records=args.max_matching_records,
            max_tuple_orbits_per_matching=args.max_tuple_orbits,
        )
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    _main()


__all__ = [
    "BurnsideCensus", "BurnsideTerm", "EXPECTED_CONCRETE_TUPLE_ORBIT_COUNT",
    "EXPECTED_MATCHING_MANIFEST_SHA256", "EXPECTED_MATCHING_ORBIT_COUNT",
    "EXPECTED_RAW_CONCRETE_CONFIGURATION_COUNT",
    "EXPECTED_REPRESENTATIVE_TUPLE_COUNT", "MATCHING_SCHEMA_VERSION",
    "MatchingCensusSummary", "MatchingOrbitRecord", "MatchingPilotSample",
    "PortDomainMetric", "PositionalWorkEstimate", "RAW_TIGHT_MATCHING_COUNT",
    "SeedTupleCensusSummary", "SeedTupleOrbit", "SeedTupleRecord",
    "TypedGoalDomain", "U3Phase1Error", "active_domain_digest",
    "build_seed_tuple_record",
    "canonical_matching_key", "concrete_seed_tuple_census",
    "deterministic_matching_sample", "deterministic_tuple_sample",
    "exhaust_matching_census", "iter_matching_orbits", "iter_seed_tuple_orbits",
    "iter_seed_tuple_records", "matching_burnside_census", "matching_orbit_record",
    "run_stratified_pilot", "target_action_digest",
]
