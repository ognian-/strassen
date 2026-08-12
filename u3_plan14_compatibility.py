#!/usr/bin/env python3
"""Strict streamed pair atlas for Plan 14's coordinate-block arrows.

The 8,319 one-step presentations are a useful abstract boundary atlas, but
only 309 of them can actually be oriented inside the coordinate block-26
context.  This module pairs those 309 rows with the 531 primitive arrows.  It
streams every unordered pair in lexicographic node-ID order, stores exact
histograms and graph degrees, and retains only a small replay sample rather
than materializing hundreds of thousands of edges.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations
from typing import Iterable, Mapping, Sequence

from plan14_records import SparseEntries, add_sparse, sparse_digest
from u3_anchor import spatial_class
from u3_branch import stable_digest
from u3_compiler import PROFILE_ORDER, compile_columns
from u3_plan14_atoms import (
    ExactPresentationTerm,
    PresentationNode,
    compile_atom_shell,
)


MAX_GENERATED_PAIR_CHECKS = 5_000_000
MAX_RETAINED_COMPATIBLE_PAIRS = 250_000
# A deterministic replay sample is sufficient because the full edge stream is
# counted and reconstructible from the 840 persisted node IDs.
RETAINED_PAIR_WITNESS_LIMIT = 96


class Plan14CompatibilityError(ValueError):
    """A pair, graph summary, or junction diagnostic is inconsistent."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan14CompatibilityError(message)


def _pair_type(left: PresentationNode, right: PresentationNode) -> str:
    return "/".join(sorted((left.origin, right.origin)))


def _pair_spatial_inventory(
    left: PresentationNode, right: PresentationNode,
) -> tuple[int, int, int]:
    counts = Counter(
        spatial_class(compile_columns()[term.column_index])
        for node in (left, right) for term in node.terms
    )
    return counts["pure"], counts["junction"], counts["margin"]


def _pair_profile_inventory(
    left: PresentationNode, right: PresentationNode,
) -> tuple[int, ...]:
    counts = Counter(
        compile_columns()[term.column_index].profile
        for node in (left, right) for term in node.terms
    )
    return tuple(counts[profile] for profile in PROFILE_ORDER)


def _incidence_shape(
    terms: Sequence[ExactPresentationTerm],
) -> tuple[int, int, int, int]:
    """Return components, maximum term/cell degree, and shared-cell count."""

    parent = list(range(len(terms)))

    def find(value: int) -> int:
        while parent[value] != value:
            parent[value] = parent[parent[value]]
            value = parent[value]
        return value

    def union(left: int, right: int) -> None:
        left_root, right_root = find(left), find(right)
        if left_root != right_root:
            parent[right_root] = left_root

    by_cell: dict[int, list[int]] = {}
    maximum_term_degree = 0
    for ordinal, term in enumerate(terms):
        cells = tuple(cell for cell, _ in term.unsigned_entries)
        maximum_term_degree = max(maximum_term_degree, len(cells))
        for cell in cells:
            by_cell.setdefault(cell, []).append(ordinal)
    for incidences in by_cell.values():
        for other in incidences[1:]:
            union(incidences[0], other)
    components = len({find(ordinal) for ordinal in range(len(terms))})
    maximum_cell_degree = max(map(len, by_cell.values()), default=0)
    shared_cell_count = sum(len(values) > 1 for values in by_cell.values())
    return components, maximum_term_degree, maximum_cell_degree, shared_cell_count


def _pair_is_compatible(
    left: PresentationNode, right: PresentationNode,
) -> bool:
    """Apply the exact distinct-column coordinate-block pair contract."""

    _require(left.node_id < right.node_id,
             "compatibility pair is not in lexicographic order")
    _require(left.coordinate_block_applicable and right.coordinate_block_applicable,
             "abstract-only presentation reached the coordinate pair layer")
    if set(left.goal_pair) & set(right.goal_pair):
        return False
    active = left.active_columns + right.active_columns
    if len(active) != len(set(active)):
        return False
    # Each row was already checked against the fixed anchor and untouched
    # coordinate block.  Disjoint active columns make those context checks
    # simultaneous: neither arrow removes or creates a support used by the
    # other arrow.
    combined_boundary = add_sparse(left.boundary_entries, right.boundary_entries)
    combined_terms = add_sparse(*(
        term.signed_entries
        for node in (left, right) for term in node.terms
    ))
    _require(combined_terms == combined_boundary,
             "compatible pair does not replay its exact summed boundary")
    return True


@dataclass(frozen=True, slots=True)
class CompatiblePairWitness:
    left_node_id: str
    right_node_id: str
    pair_type: str
    source_cost: int
    target_cost: int
    summed_boundary_entries: SparseEntries
    summed_boundary_sha256: str
    boundary_cancellation_l1: int
    spatial_inventory: tuple[int, int, int]
    profile_inventory: tuple[int, ...]
    incidence_shape: tuple[int, int, int, int]

    def __post_init__(self) -> None:
        _require(self.left_node_id < self.right_node_id,
                 "pair witness IDs are not lexicographic")
        _require(self.pair_type in {
            "primitive/primitive", "one_step/primitive", "one_step/one_step",
        }, "pair witness has an unknown node type")
        _require(self.source_cost >= 0 and self.target_cost >= 0,
                 "pair witness has a negative cost")
        _require(self.summed_boundary_sha256
                 == sparse_digest(self.summed_boundary_entries),
                 "pair witness digest does not bind its summed boundary")
        _require(self.boundary_cancellation_l1 >= 0,
                 "pair witness has negative boundary cancellation")
        _require(len(self.spatial_inventory) == 3
                 and len(self.profile_inventory) == len(PROFILE_ORDER)
                 and len(self.incidence_shape) == 4,
                 "pair witness inventory is malformed")

    def to_data(self) -> dict[str, object]:
        return {
            "left_node_id": self.left_node_id,
            "right_node_id": self.right_node_id,
            "pair_type": self.pair_type,
            "source_cost": self.source_cost,
            "target_cost": self.target_cost,
            "net_deficit": self.source_cost - self.target_cost,
            "summed_boundary_entries": [list(item)
                                        for item in self.summed_boundary_entries],
            "summed_boundary_sha256": self.summed_boundary_sha256,
            "boundary_cancellation_l1": self.boundary_cancellation_l1,
            "spatial_inventory": list(self.spatial_inventory),
            "profile_inventory": list(self.profile_inventory),
            "incidence_shape": list(self.incidence_shape),
        }


def _pair_witness(
    left: PresentationNode, right: PresentationNode,
) -> CompatiblePairWitness:
    boundary = add_sparse(left.boundary_entries, right.boundary_entries)
    separate_l1 = sum(abs(value) for _, value in left.boundary_entries) + sum(
        abs(value) for _, value in right.boundary_entries
    )
    combined_l1 = sum(abs(value) for _, value in boundary)
    _require(combined_l1 <= separate_l1,
             "summed boundary increased its separate l1 mass")
    terms = left.terms + right.terms
    return CompatiblePairWitness(
        left.node_id,
        right.node_id,
        _pair_type(left, right),
        left.source_cost + right.source_cost,
        left.target_cost + right.target_cost,
        boundary,
        sparse_digest(boundary),
        separate_l1 - combined_l1,
        _pair_spatial_inventory(left, right),
        _pair_profile_inventory(left, right),
        _incidence_shape(terms),
    )


def _counter_rows(counter: Counter[object]) -> tuple[tuple[object, int], ...]:
    return tuple(sorted(counter.items(), key=lambda item: repr(item[0])))


def _junction_transition_diagnostic(
    nodes: Sequence[PresentationNode],
) -> dict[str, object]:
    junction_nodes = tuple(
        node for node in compile_atom_shell().variant_nodes
        if node.junction_term_count
    )
    sources: set[tuple[tuple[int, int], ...]] = set()
    targets: set[tuple[tuple[int, int], ...]] = set()
    edges = []
    provenance_count = 0
    records = compile_columns()
    for node in junction_nodes:
        source_junction = tuple(
            term for term in node.source_terms
            if spatial_class(records[term.column_index]) == "junction"
        )
        target_junction = tuple(
            term for term in node.target_terms
            if spatial_class(records[term.column_index]) == "junction"
        )
        source_margin = tuple(
            term for term in node.source_terms
            if spatial_class(records[term.column_index]) == "margin"
        )
        _require((node.source_cost, node.target_cost) == (3, 1)
                 and len(source_junction) == len(target_junction) == 1
                 and len(source_margin) == 2
                 and all(records[term.column_index].profile == "111"
                         for term in source_margin),
                 "junction transition is not two singletons plus J -> J")
        source_key = source_junction[0].unsigned_entries
        target_key = target_junction[0].unsigned_entries
        sources.add(source_key)
        targets.add(target_key)
        edges.append((sparse_digest(source_key), sparse_digest(target_key)))
        provenance_count += len(node.provenances)
    edge_set = tuple(sorted(set(edges)))
    _require(len(junction_nodes) == len(edge_set) == 24
             and len(sources) == len(targets) == 24
             and not (sources & targets),
             "abstract junction transition graph changed")

    # Exact precursor-unlock diagnostic.  The key includes both the column and
    # literal tensor, so no support-only addition can make a source present.
    base_source_keys = {
        (term.column_index, term.unsigned_entries)
        for node in nodes if node.origin == "primitive"
        for term in node.source_terms
    }
    _require(len(base_source_keys) == 19,
             "coordinate block residual singleton context changed")
    missing_by_junction = tuple(
        frozenset(
            (term.column_index, term.unsigned_entries)
            for term in node.source_terms
        ) - base_source_keys
        for node in junction_nodes
    )
    added_by_node = {
        node.node_id: frozenset(
            (term.column_index, term.unsigned_entries)
            for term in node.target_terms
        )
        for node in nodes
    }
    unlocked_by_one = tuple(sorted(
        (junction_nodes[junction_ordinal].node_id, node.node_id)
        for junction_ordinal, missing in enumerate(missing_by_junction)
        for node in nodes
        if missing <= added_by_node[node.node_id]
    ))
    return {
        "junction_variant_count": len(junction_nodes),
        "cost_and_shape": "3_to_1_two_margin_singletons_plus_J_source_to_J_target",
        "distinct_exact_junction_endpoint_count": len(sources | targets),
        "distinct_directed_edge_count": len(edge_set),
        "source_target_overlap_count": len(sources & targets),
        "one_step_chain_count": 0,
        "variant_provenance_count": provenance_count,
        "directed_edges": [list(edge) for edge in edge_set],
        "single_applicable_node_unlock_count": len(unlocked_by_one),
        "single_applicable_node_unlocks": [list(row) for row in unlocked_by_one],
        # Filled after the compatible pair stream by compatibility_atlas().
        "compatible_pair_unlock_count": 0,
        "exact_tensor_keys_used": True,
        "support_only_unlocks_used": False,
    }


@dataclass(frozen=True, slots=True)
class CompatibilityAtlas:
    node_ids: tuple[str, ...]
    generated_pair_check_count: int
    compatible_pair_count: int
    pair_type_counts: tuple[tuple[object, int], ...]
    cost_pair_counts: tuple[tuple[object, int], ...]
    boundary_shape_counts: tuple[tuple[object, int], ...]
    spatial_inventory_counts: tuple[tuple[object, int], ...]
    profile_inventory_counts: tuple[tuple[object, int], ...]
    incidence_shape_counts: tuple[tuple[object, int], ...]
    node_degrees: tuple[int, ...]
    component_sizes: tuple[int, ...]
    retained_pair_witnesses: tuple[CompatiblePairWitness, ...]
    status: str
    first_unvisited_pair: tuple[str, str] | None
    junction_transition_diagnostic: Mapping[str, object]

    def __post_init__(self) -> None:
        _require(len(self.node_ids) == len(set(self.node_ids)) == 840
                 and self.node_ids == tuple(sorted(self.node_ids)),
                 "compatibility atlas node population changed")
        expected_checks = len(self.node_ids) * (len(self.node_ids) - 1) // 2
        _require(self.generated_pair_check_count == expected_checks
                 and expected_checks <= MAX_GENERATED_PAIR_CHECKS,
                 "compatibility pair traversal is incomplete or over cap")
        _require(self.compatible_pair_count == sum(self.node_degrees) // 2,
                 "compatibility graph handshake identity failed")
        _require(sum(self.component_sizes) == len(self.node_ids),
                 "compatibility graph components do not cover its nodes")
        _require(len(self.retained_pair_witnesses)
                 <= RETAINED_PAIR_WITNESS_LIMIT
                 <= MAX_RETAINED_COMPATIBLE_PAIRS,
                 "too many compatible pair witnesses were retained")
        _require(self.status == "complete_streamed_summary"
                 and self.first_unvisited_pair is None,
                 "complete pair traversal has a frontier")
        _require(self.junction_transition_diagnostic[
            "compatible_pair_unlock_count"
        ] == 0, "compatible pair unexpectedly unlocks a junction source")

    @property
    def atlas_sha256(self) -> str:
        return stable_digest(self.to_data())

    def to_data(self) -> dict[str, object]:
        def rows(values: tuple[tuple[object, int], ...]) -> list[list[object]]:
            return [[key, count] for key, count in values]

        return {
            "kind": "plan14_coordinate_block_pair_compatibility_atlas",
            "node_count": len(self.node_ids),
            "node_ids_sha256": stable_digest({"node_ids": list(self.node_ids)}),
            "generated_pair_check_count": self.generated_pair_check_count,
            "compatible_pair_count": self.compatible_pair_count,
            "pair_type_counts": rows(self.pair_type_counts),
            "cost_pair_counts": rows(self.cost_pair_counts),
            "boundary_shape_counts": rows(self.boundary_shape_counts),
            "spatial_inventory_counts": rows(self.spatial_inventory_counts),
            "profile_inventory_counts": rows(self.profile_inventory_counts),
            "incidence_shape_counts": rows(self.incidence_shape_counts),
            "degree_histogram": rows(_counter_rows(Counter(self.node_degrees))),
            "component_sizes": list(self.component_sizes),
            "retained_pair_witness_count": len(self.retained_pair_witnesses),
            "retained_pair_witnesses": [row.to_data()
                                        for row in self.retained_pair_witnesses],
            "retained_edge_cap": MAX_RETAINED_COMPATIBLE_PAIRS,
            "full_edge_population_materialized": False,
            "status": self.status,
            "first_unvisited_pair": self.first_unvisited_pair,
            "junction_transition_diagnostic": dict(
                self.junction_transition_diagnostic
            ),
            "triple_enumeration_performed": False,
            "generation_or_confluence_claimed": False,
        }


class _DisjointSet:
    def __init__(self, size: int) -> None:
        self.parent = list(range(size))
        self.size = [1] * size

    def find(self, value: int) -> int:
        while self.parent[value] != value:
            self.parent[value] = self.parent[self.parent[value]]
            value = self.parent[value]
        return value

    def union(self, left: int, right: int) -> None:
        left, right = self.find(left), self.find(right)
        if left == right:
            return
        if self.size[left] < self.size[right]:
            left, right = right, left
        self.parent[right] = left
        self.size[left] += self.size[right]

    def component_sizes(self) -> tuple[int, ...]:
        return tuple(sorted(Counter(
            self.find(value) for value in range(len(self.parent))
        ).values(), reverse=True))


@lru_cache(maxsize=1)
def compatibility_atlas() -> CompatibilityAtlas:
    """Stream all 352,380 declared pairs and build exact graph summaries."""

    nodes = tuple(sorted(
        compile_atom_shell().coordinate_applicable_nodes,
        key=lambda row: row.node_id,
    ))
    _require(len(nodes) == 840, "coordinate-applicable node count changed")
    node_by_id = {node.node_id: node for node in nodes}
    node_ordinal = {node.node_id: ordinal for ordinal, node in enumerate(nodes)}
    graph = _DisjointSet(len(nodes))
    degrees = [0] * len(nodes)
    pair_type: Counter[object] = Counter()
    costs: Counter[object] = Counter()
    boundaries: Counter[object] = Counter()
    spatial: Counter[object] = Counter()
    profiles: Counter[object] = Counter()
    incidence: Counter[object] = Counter()
    retained: list[CompatiblePairWitness] = []
    checks = 0
    compatible = 0

    junction_diagnostic = _junction_transition_diagnostic(nodes)
    junction_nodes = tuple(
        node for node in compile_atom_shell().variant_nodes
        if node.junction_term_count
    )
    base_keys = {
        (term.column_index, term.unsigned_entries)
        for node in nodes if node.origin == "primitive"
        for term in node.source_terms
    }
    missing_junction_sources = tuple(
        frozenset((term.column_index, term.unsigned_entries)
                  for term in node.source_terms) - base_keys
        for node in junction_nodes
    )
    added_by_node = {
        node.node_id: frozenset((term.column_index, term.unsigned_entries)
                                for term in node.target_terms)
        for node in nodes
    }
    pair_unlocks = 0

    for left, right in combinations(nodes, 2):
        checks += 1
        _require(checks <= MAX_GENERATED_PAIR_CHECKS,
                 "compatibility pair-check ceiling was exceeded")
        if not _pair_is_compatible(left, right):
            continue
        compatible += 1
        left_ordinal = node_ordinal[left.node_id]
        right_ordinal = node_ordinal[right.node_id]
        graph.union(left_ordinal, right_ordinal)
        degrees[left_ordinal] += 1
        degrees[right_ordinal] += 1
        witness = _pair_witness(left, right)
        pair_type[witness.pair_type] += 1
        costs[(witness.source_cost, witness.target_cost)] += 1
        boundary_l1 = sum(abs(value)
                          for _, value in witness.summed_boundary_entries)
        boundaries[(len(witness.summed_boundary_entries), boundary_l1,
                    witness.boundary_cancellation_l1)] += 1
        spatial[witness.spatial_inventory] += 1
        profiles[witness.profile_inventory] += 1
        incidence[witness.incidence_shape] += 1
        # Retain an exact stratified replay sample instead of letting the
        # lexicographic P-before-V order fill the sample with primitive pairs.
        retained_of_type = sum(
            row.pair_type == witness.pair_type for row in retained
        )
        if retained_of_type < RETAINED_PAIR_WITNESS_LIMIT // 3:
            retained.append(witness)

        added = added_by_node[left.node_id] | added_by_node[right.node_id]
        pair_unlocks += sum(missing <= added for missing in missing_junction_sources)

    _require(checks == len(nodes) * (len(nodes) - 1) // 2,
             "compatibility pair stream ended early")
    _require(compatible == sum(pair_type.values()),
             "compatibility pair-type accounting changed")
    _require(pair_unlocks == 0,
             "one compatible pair unlocks an abstract junction source")
    junction_diagnostic["compatible_pair_unlock_count"] = pair_unlocks

    return CompatibilityAtlas(
        node_ids=tuple(node.node_id for node in nodes),
        generated_pair_check_count=checks,
        compatible_pair_count=compatible,
        pair_type_counts=_counter_rows(pair_type),
        cost_pair_counts=_counter_rows(costs),
        boundary_shape_counts=_counter_rows(boundaries),
        spatial_inventory_counts=_counter_rows(spatial),
        profile_inventory_counts=_counter_rows(profiles),
        incidence_shape_counts=_counter_rows(incidence),
        node_degrees=tuple(degrees),
        component_sizes=graph.component_sizes(),
        retained_pair_witnesses=tuple(retained),
        status="complete_streamed_summary",
        first_unvisited_pair=None,
        junction_transition_diagnostic=junction_diagnostic,
    )


def compatibility_report() -> dict[str, object]:
    atlas = compatibility_atlas()
    return {**atlas.to_data(), "atlas_sha256": atlas.atlas_sha256}


__all__ = [
    "MAX_GENERATED_PAIR_CHECKS", "MAX_RETAINED_COMPATIBLE_PAIRS",
    "RETAINED_PAIR_WITNESS_LIMIT", "CompatibilityAtlas",
    "CompatiblePairWitness", "Plan14CompatibilityError",
    "compatibility_atlas", "compatibility_report",
]
