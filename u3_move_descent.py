"""Deterministic, exact-support Lane-A descent through verified U3 null moves.

This is a known-start discovery lane, not a kernel classifier.  It scans the
complete embedded-U2 source family from :mod:`u3_moves`, whose catalog is an
explicitly incomplete subcatalog of the native U3 kernel.  Fixed-start states
are canonicalized only under the start stabilizer and are always memoized by
their complete support.
"""

from __future__ import annotations

from dataclasses import dataclass
import heapq
from typing import Iterable, Mapping, Sequence

from gadget_universe import pop
from plan7_records import ArtifactBindings, current_artifact_bindings
from u3_branch import stable_digest
from u3_moves import (
    EMBEDDED_CATALOG_SHA256,
    EMBEDDED_SOURCE_COUNT,
    EmbeddedNullMove,
    canonical_embedded_move,
    iter_embedded_moves,
    verify_embedded_move,
)
from u3_symmetry import U3Symmetry, apply_word, word_stabilizer


MOVE_DESCENT_SCHEMA_VERSION = 1
QUEUE_POLICY = (
    "atom_depth_then_weight_then_start_relative_insertion_buffer_then_"
    "dirty_cells_then_full_support_lexicographic"
)
VISITED_KEY_POLICY = (
    "lexicographically_minimal_complete_support_under_the_fixed_start_stabilizer"
)
BLOCK26_START_SHA256 = (
    "e136e5306c22a70e03caa72e67ad990679f30f877cd9eb53146d43e94d346ae6"
)
NAIVE27_START_SHA256 = (
    "63371f901fdc3582a9909083f7cdc71c4e3317563d4c17c33e292e63ba3e5db0"
)


class U3MoveDescentError(ValueError):
    """A move-descent cap, state, edge, or replay invariant failed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise U3MoveDescentError(message)


def _canonical_support(indices: Iterable[int]) -> tuple[int, ...]:
    values = tuple(indices)
    _require(values == tuple(sorted(set(values)))
             and all(type(value) is int and 0 <= value < 91_125 for value in values),
             "move-descent support must be sorted, distinct U3 indices")
    return values


def _is_sha256(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


@dataclass(frozen=True, slots=True)
class MoveCapVector:
    """Independent path caps; resource/work bounds are intentionally absent."""

    atom_depth: int
    maximum_word_weight: int
    insertion_buffer: int
    maximum_zero_goal_columns: int | None = None
    maximum_dirty_cells: int | None = None
    widening_ordinal: int = 0

    def __post_init__(self) -> None:
        _require(type(self.atom_depth) is int and 0 <= self.atom_depth <= 16,
                 "atom-depth cap must be an exact integer in [0,16]")
        _require(type(self.maximum_word_weight) is int
                 and 0 <= self.maximum_word_weight <= 64,
                 "word-weight cap must be an exact integer in [0,64]")
        _require(type(self.insertion_buffer) is int
                 and 0 <= self.insertion_buffer <= 64,
                 "insertion-buffer cap must be an exact integer in [0,64]")
        for value, label in (
            (self.maximum_zero_goal_columns, "zero-goal"),
            (self.maximum_dirty_cells, "dirty-cell"),
        ):
            _require(value is None or (type(value) is int and value >= 0),
                     f"{label} cap must be absent or a nonnegative exact integer")
        _require(type(self.widening_ordinal) is int and self.widening_ordinal >= 0,
                 "widening ordinal must be nonnegative")

    def to_data(self) -> dict[str, object]:
        return {
            "atom_depth_cap": self.atom_depth,
            "maximum_word_weight_along_path": self.maximum_word_weight,
            "start_relative_insertion_buffer_cap": self.insertion_buffer,
            "insertion_buffer_definition": "cardinality(current_support_minus_start)",
            "maximum_zero_goal_columns": self.maximum_zero_goal_columns,
            "maximum_dirty_cells": self.maximum_dirty_cells,
            "dirty_cell_definition": (
                "goal_multiplicity_not_one_or_junk_multiplicity_not_zero_or_two"
            ),
            "widening_ordinal": self.widening_ordinal,
        }

    @property
    def cap_id(self) -> str:
        return stable_digest({
            "schema_version": MOVE_DESCENT_SCHEMA_VERSION,
            "kind": "u3_move_descent_cap_vector",
            **self.to_data(),
        })


@dataclass(frozen=True, slots=True)
class _SupportMetrics:
    zero_goal_columns: int
    dirty_cells: int
    goal_clean: bool
    junk_clean: bool


def _support_metrics(support: Sequence[int]) -> _SupportMetrics:
    from u3_search import dictionary

    _, masks, goal, _ = dictionary()
    counts = [0] * 729
    zero_goal = 0
    for index in support:
        mask = masks[index]
        if not mask & goal:
            zero_goal += 1
        value = mask
        while value:
            bit = value & -value
            counts[bit.bit_length() - 1] += 1
            value ^= bit
    goal_clean = all(counts[cell] == 1 for cell in range(729)
                     if (goal >> cell) & 1)
    junk_clean = all(counts[cell] in (0, 2) for cell in range(729)
                     if not ((goal >> cell) & 1))
    dirty = sum(
        counts[cell] != 1 if (goal >> cell) & 1 else counts[cell] not in (0, 2)
        for cell in range(729)
    )
    return _SupportMetrics(zero_goal, dirty, goal_clean, junk_clean)


def _verify_target_support(support: Sequence[int]) -> None:
    """Require a known start to be an exact GF(2) presentation of Phi_3."""

    from u3_search import dictionary

    _, masks, goal, _ = dictionary()
    residual = 0
    for index in support:
        residual ^= masks[index]
    _require(residual == goal,
             "move descent requires a verified Phi_3 start support")


def _start_name(start_sha256: str) -> str:
    if start_sha256 == BLOCK26_START_SHA256:
        return "block-26"
    if start_sha256 == NAIVE27_START_SHA256:
        return "naive-27"
    return "fixed-support"


def _start_scope(start_sha256: str) -> str:
    if start_sha256 == BLOCK26_START_SHA256:
        return "this_exact_fixed_block26_support"
    if start_sha256 == NAIVE27_START_SHA256:
        return "this_exact_fixed_naive27_support"
    return "this_exact_fixed_start_support"


@dataclass(frozen=True, slots=True)
class MoveDescentState:
    """One full-support fixed-start orbit representative."""

    start_sha256: str
    support: tuple[int, ...]
    atom_depth: int
    maximum_word_weight_on_path: int
    start_relative_insertion_buffer: int
    zero_goal_columns: int
    dirty_cells: int
    parent_edge_id: str | None
    schema_version: int = MOVE_DESCENT_SCHEMA_VERSION

    def __post_init__(self) -> None:
        _require(self.schema_version == MOVE_DESCENT_SCHEMA_VERSION,
                 "move-descent state schema changed")
        _require(_is_sha256(self.start_sha256), "state start digest is malformed")
        _canonical_support(self.support)
        _require(type(self.atom_depth) is int and self.atom_depth >= 0,
                 "state atom depth is malformed")
        _require(type(self.maximum_word_weight_on_path) is int
                 and self.maximum_word_weight_on_path >= len(self.support),
                 "state path barrier is malformed")
        _require(type(self.start_relative_insertion_buffer) is int
                 and self.start_relative_insertion_buffer >= 0,
                 "state insertion buffer is malformed")
        _require(type(self.zero_goal_columns) is int and self.zero_goal_columns >= 0
                 and type(self.dirty_cells) is int and self.dirty_cells >= 0,
                 "state zero-goal/dirty telemetry is malformed")
        _require(self.parent_edge_id is None or _is_sha256(self.parent_edge_id),
                 "state parent edge ID is malformed")

    @property
    def state_id(self) -> str:
        return stable_digest(self.to_data(include_id=False))

    @property
    def visited_key(self) -> tuple[int, ...]:
        return self.support

    def to_data(self, *, include_id: bool = True) -> dict[str, object]:
        data: dict[str, object] = {
            "schema_version": self.schema_version,
            "kind": "move_descent_state",
            "start_sha256": self.start_sha256,
            "canonical_full_support_visited_key": list(self.support),
            "visited_key_policy": VISITED_KEY_POLICY,
            "weight": len(self.support),
            "atom_depth": self.atom_depth,
            "maximum_word_weight_on_path": self.maximum_word_weight_on_path,
            "start_relative_insertion_buffer": self.start_relative_insertion_buffer,
            "zero_goal_columns": self.zero_goal_columns,
            "dirty_cells": self.dirty_cells,
            "parent_edge_id": self.parent_edge_id,
        }
        if include_id:
            data["state_id"] = self.state_id
        return data


@dataclass(frozen=True, slots=True)
class MoveDescentParentEdge:
    """Exact null-word transition from a concrete parent orbit image."""

    parent_visited_key: tuple[int, ...]
    concrete_parent_support: tuple[int, ...]
    child_visited_key: tuple[int, ...]
    applied_move_support: tuple[int, ...]
    source_corner: tuple[tuple[int, int], tuple[int, int], tuple[int, int]]
    source_atom_index: int
    start_stabilizer_action_ordinal: int
    embedded_catalog_key: tuple[int, ...]
    exact_729_coordinate_boundary_replayed: bool = True
    signed_transport_used: bool = False
    schema_version: int = MOVE_DESCENT_SCHEMA_VERSION

    def __post_init__(self) -> None:
        _require(self.schema_version == MOVE_DESCENT_SCHEMA_VERSION,
                 "move parent-edge schema changed")
        parent_key = _canonical_support(self.parent_visited_key)
        concrete_parent = _canonical_support(self.concrete_parent_support)
        child = _canonical_support(self.child_visited_key)
        move = _canonical_support(self.applied_move_support)
        _canonical_support(self.embedded_catalog_key)
        _require(tuple(sorted(set(concrete_parent).symmetric_difference(move))) == child,
                 "move parent edge does not reconstruct its child support")
        _require(type(self.source_corner) is tuple and len(self.source_corner) == 3
                 and all(type(pair) is tuple and len(pair) == 2 for pair in self.source_corner),
                 "move source corner is malformed")
        _require(type(self.source_atom_index) is int and self.source_atom_index >= 0
                 and type(self.start_stabilizer_action_ordinal) is int
                 and self.start_stabilizer_action_ordinal >= 0,
                 "move source/action ordinal is malformed")
        _require(self.exact_729_coordinate_boundary_replayed is True,
                 "a parent edge must replay the exact GF(2) boundary")
        _require(self.signed_transport_used is False,
                 "Phase-0 descent must not infer signed transport")
        _require(bool(parent_key), "move parent edge cannot have an empty parent")

    @property
    def edge_id(self) -> str:
        return stable_digest(self.to_data(include_id=False))

    def to_data(self, *, include_id: bool = True) -> dict[str, object]:
        data: dict[str, object] = {
            "schema_version": self.schema_version,
            "kind": "move_descent_parent_edge",
            "parent_visited_key": list(self.parent_visited_key),
            "concrete_parent_support": list(self.concrete_parent_support),
            "child_visited_key": list(self.child_visited_key),
            "applied_move_support": list(self.applied_move_support),
            "source_corner": [list(pair) for pair in self.source_corner],
            "source_atom_index": self.source_atom_index,
            "start_stabilizer_action_ordinal": self.start_stabilizer_action_ordinal,
            "embedded_catalog_key": list(self.embedded_catalog_key),
            "exact_729_coordinate_boundary_replayed": (
                self.exact_729_coordinate_boundary_replayed
            ),
            "signed_transport_used": self.signed_transport_used,
            "support_transition_requires_signed_antimatch": False,
        }
        if include_id:
            data["edge_id"] = self.edge_id
        return data


def _state_priority(state: MoveDescentState) -> tuple[object, ...]:
    return (
        state.atom_depth,
        len(state.support),
        state.start_relative_insertion_buffer,
        state.dirty_cells,
        state.support,
    )


def _canonicalize_transition(
    parent: tuple[int, ...], move: tuple[int, ...],
    stabilizer: Sequence[U3Symmetry],
) -> tuple[tuple[int, ...], tuple[int, ...], tuple[int, ...], int]:
    raw_child = tuple(sorted(set(parent).symmetric_difference(move)))
    images = tuple(
        (apply_word(element, raw_child), ordinal)
        for ordinal, element in enumerate(stabilizer)
    )
    child, ordinal = min(images)
    action = stabilizer[ordinal]
    concrete_parent = apply_word(action, parent)
    applied_move = apply_word(action, move)
    _require(tuple(sorted(set(concrete_parent).symmetric_difference(applied_move))) == child,
             "fixed-start canonicalization broke a move transition")
    return child, concrete_parent, applied_move, ordinal


def _verify_null_support(move: tuple[int, ...]) -> None:
    from u3_search import dictionary

    _, masks, _, _ = dictionary()
    residual = 0
    for index in move:
        residual ^= masks[index]
    _require(residual == 0, "admitted move failed independent 729-cell XOR replay")


@dataclass(frozen=True, slots=True)
class MoveDescentOutcome:
    """One bounded queue interval plus its exact retained frontier."""

    start_support: tuple[int, ...]
    start_sha256: str
    start_stabilizer_order: int
    start_stabilizer_sha256: str
    caps: MoveCapVector
    bindings: ArtifactBindings
    maximum_state_expansions: int
    states_expanded: tuple[tuple[int, ...], ...]
    states: tuple[MoveDescentState, ...]
    parent_edges: tuple[MoveDescentParentEdge, ...]
    exact_queue_frontier: tuple[MoveDescentState, ...]
    counters: tuple[tuple[str, int], ...]
    candidate_gate_records: tuple[Mapping[str, object], ...]
    completed_declared_cap_from_root: bool
    schema_version: int = MOVE_DESCENT_SCHEMA_VERSION

    def __post_init__(self) -> None:
        _require(self.schema_version == MOVE_DESCENT_SCHEMA_VERSION,
                 "move-descent outcome schema changed")
        _canonical_support(self.start_support)
        _require(self.start_sha256 == stable_digest({
            "kind": "u3_move_descent_start_support",
            "indices": list(self.start_support),
        }), "move-descent start digest changed")
        _require(type(self.start_stabilizer_order) is int
                 and self.start_stabilizer_order > 0
                 and _is_sha256(self.start_stabilizer_sha256),
                 "move-descent stabilizer binding is malformed")
        _require(type(self.caps) is MoveCapVector
                 and type(self.bindings) is ArtifactBindings,
                 "move-descent outcome omitted caps or artifact bindings")
        _require(type(self.maximum_state_expansions) is int
                 and self.maximum_state_expansions >= 0,
                 "move-descent work bound is malformed")
        _require(all(_canonical_support(key) == key for key in self.states_expanded),
                 "expanded-state keys are malformed")
        _require(len({state.visited_key for state in self.states}) == len(self.states),
                 "move-descent states duplicate a full-support visited key")
        edge_ids = {edge.edge_id for edge in self.parent_edges}
        _require(all(state.atom_depth == 0 or state.parent_edge_id in edge_ids
                     for state in self.states),
                 "an admitted non-root state has no parent certificate")
        _require(all(state in self.states for state in self.exact_queue_frontier),
                 "retained frontier contains an unknown state")
        _require(type(self.completed_declared_cap_from_root) is bool,
                 "move-descent completion scope is malformed")

    @property
    def record_id(self) -> str:
        return stable_digest(self.to_data(include_id=False))

    def to_data(self, *, include_id: bool = True) -> dict[str, object]:
        counters = dict(self.counters)
        widening_frontier = tuple(
            state for state in self.exact_queue_frontier
            if state.atom_depth == self.caps.atom_depth
        )
        unfinished = tuple(
            state for state in self.exact_queue_frontier
            if state.atom_depth < self.caps.atom_depth
        )
        data: dict[str, object] = {
            "schema_version": self.schema_version,
            "kind": "u3_bounded_move_descent_outcome",
            "mode": "move-descent",
            "target": "phi",
            "start": {
                "name": _start_name(self.start_sha256),
                "indices": list(self.start_support),
                "start_sha256": self.start_sha256,
                "setwise_stabilizer_order": self.start_stabilizer_order,
                "setwise_stabilizer_sha256": self.start_stabilizer_sha256,
                "canonicalization_scope": "fixed_start_setwise_stabilizer",
            },
            "caps": self.caps.to_data(),
            "cap_id": self.caps.cap_id,
            "queue_policy": QUEUE_POLICY,
            "visited_key_policy": VISITED_KEY_POLICY,
            "dominance_rule": "exact_fixed_start_orbit_equality_only",
            "bindings": self.bindings.to_data(),
            "work_interval": {
                "starts_at_root": True,
                "maximum_state_expansions": self.maximum_state_expansions,
                "states_expanded": [list(key) for key in self.states_expanded],
                "completed_declared_cap_from_root": self.completed_declared_cap_from_root,
                "first_unvisited_within_cap_state_id": (
                    None if not unfinished else unfinished[0].state_id
                ),
                "exact_unvisited_queue_snapshot": [
                    state.to_data() for state in self.exact_queue_frontier
                ],
                "retained_widening_frontier_state_ids": [
                    state.state_id for state in widening_frontier
                ],
            },
            "visited_states": [state.to_data() for state in self.states],
            "parent_edges": [edge.to_data() for edge in self.parent_edges],
            "counters": counters,
            "candidate_gate_records": [dict(record)
                                       for record in self.candidate_gate_records],
            "scope": {
                "move_catalog": "complete_embedded_u2_source_family_only",
                "embedded_source_move_count": EMBEDDED_SOURCE_COUNT,
                "native_u3_kernel_complete": False,
                "start_scope": _start_scope(self.start_sha256),
                "barrier_scope": "the_exact_recorded_cap_vector",
                "catalog_start_barrier_scoped_measurement": True,
                "chart_branch_exclusion": False,
                "weight_exclusion": False,
                "rational_path_claimed": False,
                "clean_endpoints_solved_independently": bool(
                    self.candidate_gate_records
                ),
                "signed_atom_transport_used": False,
            },
        }
        if include_id:
            data["record_id"] = self.record_id
        return data


def bounded_move_descent(
    start_support: Iterable[int],
    caps: MoveCapVector,
    *,
    maximum_state_expansions: int,
    verify_clean_endpoints: bool = True,
) -> MoveDescentOutcome:
    """Traverse a deterministic atomic-expansion interval from one fixed start.

    One state expansion scans the entire declared embedded source family.  The
    work bound may stop between states, never halfway through a move catalog,
    so the retained queue is an exact continuation point.
    """

    start = _canonical_support(start_support)
    _require(type(caps) is MoveCapVector, "move descent requires a cap vector")
    _require(type(maximum_state_expansions) is int
             and 0 <= maximum_state_expansions <= 10_000,
             "state-expansion work bound must lie in [0,10000]")
    _require(type(verify_clean_endpoints) is bool,
             "clean endpoint gate flag must be an exact boolean")
    _require(len(start) <= caps.maximum_word_weight,
             "the start already exceeds the path weight cap")
    _verify_target_support(start)
    start_metrics = _support_metrics(start)
    _require(caps.maximum_zero_goal_columns is None
             or start_metrics.zero_goal_columns <= caps.maximum_zero_goal_columns,
             "the start already exceeds the zero-goal cap")
    _require(caps.maximum_dirty_cells is None
             or start_metrics.dirty_cells <= caps.maximum_dirty_cells,
             "the start already exceeds the dirty-cell cap")
    start_sha = stable_digest({
        "kind": "u3_move_descent_start_support", "indices": list(start),
    })
    stabilizer = word_stabilizer(start)
    stabilizer_sha = stable_digest({
        "kind": "u3_fixed_start_stabilizer",
        "start_sha256": start_sha,
        "elements": [{
            "value_permutations": [list(row) for row in element.value_permutations],
            "color_permutation": list(element.color_permutation),
        } for element in stabilizer],
    })
    active_domain_sha = stable_digest({
        "kind": "u3_embedded_move_descent_active_domain",
        "start_sha256": start_sha,
        "move_catalog_sha256": EMBEDDED_CATALOG_SHA256,
        "source_move_count": EMBEDDED_SOURCE_COUNT,
        "cap_id": caps.cap_id,
    })
    ordering = {
        "schema_version": 1,
        "policy": QUEUE_POLICY,
        "move_source_order": "corner_then_certified_u2_atom_index",
        "visited_key_policy": VISITED_KEY_POLICY,
    }
    configuration = {
        "schema_version": 1,
        "mode": "move-descent",
        "target": "phi",
        "active_domain_sha256": active_domain_sha,
        "cap_id": caps.cap_id,
        "clean_endpoint_gate": verify_clean_endpoints,
        "signed_transport": False,
    }
    bindings = current_artifact_bindings(
        active_domain_sha256=active_domain_sha,
        ordering=ordering,
        configuration=configuration,
    )

    root = MoveDescentState(
        start_sha, start, 0, len(start), 0, start_metrics.zero_goal_columns,
        start_metrics.dirty_cells, None,
    )
    states: dict[tuple[int, ...], MoveDescentState] = {start: root}
    edges: dict[tuple[int, ...], MoveDescentParentEdge] = {}
    queue: list[tuple[tuple[object, ...], MoveDescentState]] = [
        (_state_priority(root), root)
    ]
    heapq.heapify(queue)
    expanded: list[tuple[int, ...]] = []
    counters = {
        "source_move_embeddings_scanned": 0,
        "source_duplicates_after_caps": 0,
        "weight_cap_rejections": 0,
        "insertion_buffer_cap_rejections": 0,
        "zero_goal_cap_rejections": 0,
        "dirty_cell_cap_rejections": 0,
        "unique_admissible_moves": 0,
        "fixed_start_symmetry_or_exact_duplicate_states": 0,
        "new_states_admitted": 0,
        "clean_endpoints_independently_gated": 0,
        "clean_signable_endpoints": 0,
        "clean_unsignable_endpoints": 0,
    }
    start_set = set(start)

    while (queue and queue[0][1].atom_depth < caps.atom_depth
           and len(expanded) < maximum_state_expansions):
        _, parent_state = heapq.heappop(queue)
        parent = parent_state.support
        parent_set = set(parent)
        expanded.append(parent)
        admitted_move_supports: set[tuple[int, ...]] = set()
        for source_move in iter_embedded_moves(include_signed=False):
            counters["source_move_embeddings_scanned"] += 1
            move = source_move.columns
            child_set = parent_set.symmetric_difference(move)
            child_weight = len(child_set)
            if max(parent_state.maximum_word_weight_on_path, child_weight) \
                    > caps.maximum_word_weight:
                counters["weight_cap_rejections"] += 1
                continue
            insertion_buffer = len(child_set - start_set)
            if insertion_buffer > caps.insertion_buffer:
                counters["insertion_buffer_cap_rejections"] += 1
                continue
            raw_child = tuple(sorted(child_set))
            metrics = _support_metrics(raw_child)
            if (caps.maximum_zero_goal_columns is not None
                    and metrics.zero_goal_columns > caps.maximum_zero_goal_columns):
                counters["zero_goal_cap_rejections"] += 1
                continue
            if (caps.maximum_dirty_cells is not None
                    and metrics.dirty_cells > caps.maximum_dirty_cells):
                counters["dirty_cell_cap_rejections"] += 1
                continue
            if move in admitted_move_supports:
                counters["source_duplicates_after_caps"] += 1
                continue
            admitted_move_supports.add(move)
            counters["unique_admissible_moves"] += 1
            verify_embedded_move(source_move, verify_signed=False)
            _verify_null_support(move)
            child, concrete_parent, applied_move, action_ordinal = (
                _canonicalize_transition(parent, move, stabilizer)
            )
            _verify_null_support(applied_move)
            embedded_key = canonical_embedded_move(applied_move)
            if child in states:
                counters["fixed_start_symmetry_or_exact_duplicate_states"] += 1
                continue
            canonical_metrics = _support_metrics(child)
            edge = MoveDescentParentEdge(
                parent, concrete_parent, child, applied_move,
                source_move.source_corner, source_move.source_atom_index,
                action_ordinal, embedded_key,
            )
            state = MoveDescentState(
                start_sha,
                child,
                parent_state.atom_depth + 1,
                max(parent_state.maximum_word_weight_on_path, len(child)),
                len(set(child) - start_set),
                canonical_metrics.zero_goal_columns,
                canonical_metrics.dirty_cells,
                edge.edge_id,
            )
            states[child] = state
            edges[child] = edge
            heapq.heappush(queue, (_state_priority(state), state))
            counters["new_states_admitted"] += 1
        _require(counters["source_move_embeddings_scanned"]
                 == len(expanded) * EMBEDDED_SOURCE_COUNT,
                 "a state expansion did not scan the full embedded source catalog")

    frontier = tuple(state for _, state in sorted(queue, key=lambda item: item[0]))
    completed_cap = not any(state.atom_depth < caps.atom_depth for state in frontier)
    gate_records: list[Mapping[str, object]] = []
    if verify_clean_endpoints:
        from u3_results import gate_candidate

        for state in sorted(states.values(), key=_state_priority):
            if state.atom_depth == 0 or state.dirty_cells:
                continue
            gate = gate_candidate(state.support).to_data()
            status = gate["realization_gate"]["status"]
            _require(status in ("verified_clean_unit_realization",
                                "verified_clean_unsignable"),
                     "clean endpoint gate returned an untyped status")
            counters["clean_endpoints_independently_gated"] += 1
            if status == "verified_clean_unit_realization":
                counters["clean_signable_endpoints"] += 1
            else:
                counters["clean_unsignable_endpoints"] += 1
            gate_records.append(gate)

    ordered_states = tuple(sorted(states.values(), key=_state_priority))
    ordered_edges = tuple(edges[key] for key in sorted(edges))
    return MoveDescentOutcome(
        start,
        start_sha,
        len(stabilizer),
        stabilizer_sha,
        caps,
        bindings,
        maximum_state_expansions,
        tuple(expanded),
        ordered_states,
        ordered_edges,
        frontier,
        tuple(sorted(counters.items())),
        tuple(gate_records),
        completed_cap,
    )


def phase0_block26_layer() -> MoveDescentOutcome:
    """Run the frozen nontrivial Phase-0 block-26 one-atom layer."""

    from plan6_fixtures import block26_u3_fixture

    outcome = bounded_move_descent(
        block26_u3_fixture().indices,
        MoveCapVector(
            atom_depth=1,
            maximum_word_weight=26,
            insertion_buffer=2,
            maximum_zero_goal_columns=None,
            maximum_dirty_cells=None,
            widening_ordinal=0,
        ),
        maximum_state_expansions=1,
        verify_clean_endpoints=True,
    )
    counters = dict(outcome.counters)
    _require(outcome.start_sha256 == BLOCK26_START_SHA256
             and outcome.completed_declared_cap_from_root
             and len(outcome.states_expanded) == 1
             and counters["source_move_embeddings_scanned"] == EMBEDDED_SOURCE_COUNT
             and counters["new_states_admitted"] > 0
             and outcome.exact_queue_frontier,
             "Phase-0 block-26 layer was not a complete nontrivial bounded traversal")
    return outcome


__all__ = [
    "BLOCK26_START_SHA256", "MOVE_DESCENT_SCHEMA_VERSION", "NAIVE27_START_SHA256",
    "QUEUE_POLICY", "VISITED_KEY_POLICY",
    "MoveCapVector", "MoveDescentOutcome", "MoveDescentParentEdge",
    "MoveDescentState", "U3MoveDescentError", "bounded_move_descent",
    "phase0_block26_layer",
]
