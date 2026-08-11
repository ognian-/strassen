"""Deterministic Plan-7 search over propagated orbit-first work units.

The DFS in this module stops before the final two decisions.  At that exact
boundary :func:`decode_live_fringe` transfers ownership to the typed hash
decoder in :mod:`u3_completion`; recursion below the boundary does not exist.
Every decoder hit is replayed through the live state transitions and then the
independent fixed-support candidate gate.
"""

from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter_ns
from typing import Mapping, Sequence

from u3_branch import stable_digest
from u3_completion import (
    CellCapState,
    ResidualDecodeOutcome,
    TypedActiveDomain,
    TypedFringeProblem,
    decode_typed_fringe,
    verify_typed_fringe_hit,
)
from u3_live import (
    LiveCompletionKernel,
    LiveRejection,
    LiveRuleMetrics,
    LiveSearchConfig,
    LiveState,
    LiveWorkUnit,
    U3LiveError,
    live_runtime_artifact_digest,
)
from u3_results import CandidateGate, gate_candidate


LIVE_SEARCH_SCHEMA_VERSION = 1
MAX_LIVE_NODES = 1_000_000
MAX_LIVE_HITS = 10_000
FULL_FRINGE_WORK_BOUND = 1_000_000


class U3LiveSearchError(ValueError):
    """A live cursor, fringe transfer, or bounded interval is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise U3LiveSearchError(message)


def live_backend_owner(state: LiveState, threshold: int = 2) -> str:
    _require(type(state) is LiveState and type(threshold) is int
             and threshold == 2,
             "live backend ownership requires the mandatory threshold two")
    return (
        "typed_hash_fringe_decoder"
        if state.remaining_weight <= threshold
        else "orbit_first_structural_search"
    )


def live_fringe_problem(
    kernel: LiveCompletionKernel, state: LiveState
) -> TypedFringeProblem:
    """Translate the exact active domains at a <=2 state for hash decoding."""

    _require(type(kernel) is LiveCompletionKernel and type(state) is LiveState,
             "live fringe adapter requires exact kernel and state values")
    _require(state.work_unit_key == kernel.work_unit.work_unit_key
             and state.configuration_digest == kernel.config.digest,
             "live fringe state belongs to a different kernel")
    _require(state.remaining_weight <= kernel.config.fringe_threshold,
             "structural search still owns this state above the fringe threshold")
    domains = []
    if state.remaining_z:
        indices = state.zero_goal_candidates
        masks = tuple(kernel.records[index].expansion_mask for index in indices)
        domains.append(TypedActiveDomain(0, indices, masks, masks))
    if state.one_goal_domains:
        indices = tuple(sorted(
            candidate for domain in state.one_goal_domains
            for candidate in domain.candidates
        ))
        _require(len(indices) == len(set(indices)),
                 "one candidate occurs in two live goal domains")
        masks = tuple(kernel.records[index].expansion_mask for index in indices)
        domains.append(TypedActiveDomain(1, indices, masks, masks))
    cap_state = None
    if kernel.config.mode in ("clean-complete", "clean-signable"):
        counts = state.multiplicity_map
        cap_state = CellCapState(
            tuple(counts.get(cell, 0) for cell in range(729)),
            tuple(1 if (kernel.goal_mask >> cell) & 1 else 2
                  for cell in range(729)),
        )
    return TypedFringeProblem(
        tuple(domains),
        (state.remaining_z, len(state.one_goal_domains), 0),
        state.residual,
        kernel.goal_mask,
        state.selected,
        cap_state,
    )


@dataclass(frozen=True, slots=True)
class LiveFringeOutcome:
    state_key: str
    problem: TypedFringeProblem
    decoder: ResidualDecodeOutcome
    terminal_states: tuple[LiveState, ...]
    gates: tuple[CandidateGate, ...]
    replay_rejections: tuple[LiveRejection, ...]

    def __post_init__(self) -> None:
        _require(self.decoder.completed_full_pool,
                 "live fringe outcome must exhaust its full typed interval")
        _require(len(self.terminal_states) == len(self.gates),
                 "live fringe terminal/gate counts differ")
        _require(all(state.terminal and state.residual == 0
                     for state in self.terminal_states),
                 "live fringe retained a nonterminal replay")

    def to_data(self) -> dict[str, object]:
        return {
            "schema_version": LIVE_SEARCH_SCHEMA_VERSION,
            "kind": "u3_live_fringe_takeover",
            "source_state_key": self.state_key,
            "problem_sha256": self.problem.problem_sha256,
            "decoder": self.decoder.to_data(),
            "terminal_supports": [list(state.selected)
                                  for state in self.terminal_states],
            "candidate_gates": [gate.to_data() for gate in self.gates],
            "replay_rejections": [reason.to_data()
                                  for reason in self.replay_rejections],
            "fringe_owner": "typed_hash_fringe_decoder",
            "dfs_below_fringe": False,
        }


def _replay_live_hit(
    kernel: LiveCompletionKernel,
    state: LiveState,
    problem: TypedFringeProblem,
    hit: tuple[int, ...],
) -> LiveState | LiveRejection:
    verify_typed_fringe_hit(problem, hit)
    expected = tuple(sorted((*state.selected, *hit)))
    current = state
    for candidate in hit:
        if candidate in current.selected:
            continue
        transition = kernel.apply(current, candidate)
        if transition.rejection is not None:
            return transition.rejection
        _require(transition.state is not None,
                 "accepted live fringe replay lost its successor state")
        current = transition.state
    if current.selected != expected or not current.terminal or current.residual:
        # This should be unreachable for a verified typed hit.  Retain a typed
        # rejection instead of promoting decoder bookkeeping to a certificate.
        return LiveRejection(
            "fringe-hit-live-replay-mismatch",
            "one returned decoder subset",
            current.state_key,
            current.active_domain_digest,
            (
                ("decoder_hit", list(hit)),
                ("expected_support", list(expected)),
                ("actual_support", list(current.selected)),
                ("terminal", current.terminal),
                ("residual_hex", hex(current.residual)),
            ),
            current.selected,
            current.explicit_path,
        )
    syndrome = kernel.goal_mask
    for index in current.selected:
        syndrome ^= kernel.records[index].expansion_mask
    _require(syndrome == 0,
             "live fringe support failed independent dictionary re-XOR")
    return current


def decode_live_fringe(
    kernel: LiveCompletionKernel,
    state: LiveState,
    *,
    work_bound: int = FULL_FRINGE_WORK_BOUND,
) -> LiveFringeOutcome:
    """Exhaust and independently replay the complete <=2 typed fringe."""

    _require(live_backend_owner(state, kernel.config.fringe_threshold)
             == "typed_hash_fringe_decoder",
             "live decoder was called while structural search still owns the state")
    problem = live_fringe_problem(kernel, state)
    decoded = decode_typed_fringe(problem, work_bound)
    _require(decoded.completed_full_pool,
             "live search requires a completed hash interval; resume it before DFS")
    terminal = []
    gates = []
    rejections = []
    for hit in decoded.hits:
        replayed = _replay_live_hit(kernel, state, problem, hit)
        if isinstance(replayed, LiveRejection):
            rejections.append(replayed)
            continue
        terminal.append(replayed)
        gates.append(gate_candidate(replayed.selected))
    return LiveFringeOutcome(
        state.state_key,
        problem,
        decoded,
        tuple(terminal),
        tuple(gates),
        tuple(rejections),
    )


@dataclass(frozen=True, slots=True)
class LiveSearchCursor:
    """First-unvisited orbit-reduced DFS edge above the hash fringe."""

    work_unit_key: str
    configuration_digest: str
    runtime_artifact_digest: str
    path: tuple[int, ...]
    next_choices: tuple[int, ...]
    schema_version: int = LIVE_SEARCH_SCHEMA_VERSION

    def __post_init__(self) -> None:
        _require(self.schema_version == LIVE_SEARCH_SCHEMA_VERSION,
                 "live search cursor schema version changed")
        _require(type(self.work_unit_key) is str and len(self.work_unit_key) == 64
                 and type(self.configuration_digest) is str
                 and len(self.configuration_digest) == 64
                 and type(self.runtime_artifact_digest) is str
                 and len(self.runtime_artifact_digest) == 64,
                 "live cursor digests are malformed")
        _require(self.runtime_artifact_digest == live_runtime_artifact_digest(),
                 "live cursor runtime artifact bindings have drifted")
        _require(type(self.path) is tuple
                 and all(type(value) is int and 0 <= value < 91_125
                         for value in self.path),
                 "live cursor path is malformed")
        _require(type(self.next_choices) is tuple
                 and len(self.next_choices) == len(self.path) + 1
                 and all(type(value) is int and value >= 0
                         for value in self.next_choices),
                 "live cursor next-choice stack is malformed")

    @property
    def cursor_id(self) -> str:
        return stable_digest(self.to_data(include_id=False))

    @property
    def starts_at_root(self) -> bool:
        return self.path == () and self.next_choices == (0,)

    def to_data(self, *, include_id: bool = True) -> dict[str, object]:
        data: dict[str, object] = {
            "schema_version": self.schema_version,
            "kind": "u3_live_orbit_first_search_cursor",
            "work_unit_key": self.work_unit_key,
            "configuration_sha256": self.configuration_digest,
            "runtime_artifact_sha256": self.runtime_artifact_digest,
            "path": list(self.path),
            "next_choices": list(self.next_choices),
            "semantics": (
                "first unvisited orbit-representative edge above the mandatory "
                "typed hash fringe"
            ),
        }
        if include_id:
            data["cursor_id"] = self.cursor_id
        return data

    @classmethod
    def from_data(cls, value: Mapping[str, object]) -> "LiveSearchCursor":
        """Strictly restore one serialized first-unvisited live frontier."""

        _require(isinstance(value, Mapping),
                 "live cursor record must be a mapping")
        required = {
            "schema_version", "kind", "work_unit_key",
            "configuration_sha256", "runtime_artifact_sha256", "path",
            "next_choices", "semantics",
        }
        allowed = required | {"cursor_id"}
        _require(required <= set(value) and set(value) <= allowed,
                 "live cursor record has missing or extra fields")
        _require(value["kind"] == "u3_live_orbit_first_search_cursor"
                 and value["semantics"] == (
                     "first unvisited orbit-representative edge above the "
                     "mandatory typed hash fringe"
                 ), "live cursor record kind or semantics changed")
        _require(type(value["path"]) is list
                 and type(value["next_choices"]) is list,
                 "live cursor path stacks must be JSON arrays")
        try:
            cursor = cls(
                value["work_unit_key"],
                value["configuration_sha256"],
                value["runtime_artifact_sha256"],
                tuple(value["path"]),
                tuple(value["next_choices"]),
                value["schema_version"],
            )
        except (TypeError, ValueError) as exc:
            if isinstance(exc, U3LiveSearchError):
                raise
            raise U3LiveSearchError("live cursor fields are malformed") from exc
        if "cursor_id" in value:
            _require(value["cursor_id"] == cursor.cursor_id,
                     "live cursor content digest changed")
        return cursor


@dataclass(slots=True)
class _Frame:
    state: LiveState
    representatives: tuple[int, ...]
    orbit_sizes: tuple[int, ...]
    next_choice: int


def _choices(
    kernel: LiveCompletionKernel, state: LiveState
) -> tuple[tuple[int, ...], tuple[int, ...]]:
    orbits = kernel.candidate_orbits(state)
    return (tuple(representative for representative, _ in orbits),
            tuple(len(orbit) for _, orbit in orbits))


def _projected_factor_width_estimate(state: LiveState) -> int:
    """Return a deterministic min-fill upper bound for the projected primal graph."""

    projected = state.projected_sign
    if projected is None or projected.retained_variable_count == 0:
        return 0
    width = projected.retained_variable_count
    adjacency = [0] * width
    for row in projected.projected_rows:
        variables = row
        while variables:
            bit = variables & -variables
            vertex = bit.bit_length() - 1
            adjacency[vertex] |= row ^ bit
            variables ^= bit
    active = (1 << width) - 1
    elimination_width = 0
    while active:
        candidates = []
        remaining = active
        while remaining:
            bit = remaining & -remaining
            vertex = bit.bit_length() - 1
            neighbors = adjacency[vertex] & active
            neighbor_vertices = []
            scan = neighbors
            while scan:
                neighbor_bit = scan & -scan
                neighbor_vertices.append(neighbor_bit.bit_length() - 1)
                scan ^= neighbor_bit
            missing = 0
            for left_position, left in enumerate(neighbor_vertices):
                for right in neighbor_vertices[left_position + 1:]:
                    if not ((adjacency[left] >> right) & 1):
                        missing += 1
            candidates.append((missing, len(neighbor_vertices), vertex, neighbors))
            remaining ^= bit
        _, degree, vertex, neighbors = min(candidates)
        elimination_width = max(elimination_width, degree)
        scan = neighbors
        while scan:
            bit = scan & -scan
            neighbor = bit.bit_length() - 1
            adjacency[neighbor] |= neighbors ^ bit
            adjacency[neighbor] &= ~(1 << vertex)
            scan ^= bit
        active &= ~(1 << vertex)
    return elimination_width


def _initial_cursor(kernel: LiveCompletionKernel) -> LiveSearchCursor:
    return LiveSearchCursor(
        kernel.work_unit.work_unit_key,
        kernel.config.digest,
        live_runtime_artifact_digest(),
        (),
        (0,),
    )


def _restore_stack(
    kernel: LiveCompletionKernel,
    cursor: LiveSearchCursor | None,
    root_state: LiveState | None = None,
) -> tuple[list[_Frame], LiveSearchCursor, LiveRejection | None]:
    source = _initial_cursor(kernel) if cursor is None else cursor
    _require(type(source) is LiveSearchCursor
             and source.work_unit_key == kernel.work_unit.work_unit_key
             and source.configuration_digest == kernel.config.digest,
             "live resume cursor belongs to a different work unit/configuration")
    if root_state is None:
        root = kernel.root()
        if root.rejection is not None:
            _require(source.starts_at_root,
                     "a rejected root has no resumable suffix cursor")
            return [], source, root.rejection
        _require(root.state is not None,
                 "accepted live root lost its propagated state")
        state = root.state
    else:
        _require(type(root_state) is LiveState,
                 "restored live root has the wrong concrete type")
        state = root_state
    _require(live_backend_owner(state, kernel.config.fringe_threshold)
             == "orbit_first_structural_search",
             "a root already owned by the fringe has no DFS stack")
    frames = []
    for depth, next_choice in enumerate(source.next_choices):
        representatives, orbit_sizes = _choices(kernel, state)
        _require(next_choice <= len(representatives),
                 "live cursor choice ordinal exceeds its reconstructed domain")
        frames.append(_Frame(state, representatives, orbit_sizes, next_choice))
        if depth == len(source.path):
            break
        _require(next_choice > 0,
                 "live cursor child cannot follow an unconsumed parent edge")
        chosen = representatives[next_choice - 1]
        _require(chosen == source.path[depth],
                 "live cursor path differs from deterministic orbit ordering")
        transition = kernel.apply(state, chosen)
        _require(transition.state is not None,
                 "live cursor follows an edge now rejected by propagation")
        state = transition.state
        _require(live_backend_owner(state, kernel.config.fringe_threshold)
                 == "orbit_first_structural_search",
                 "live cursor illegally descends below the decoder fringe")
    _require(len(frames) == len(source.next_choices),
             "live cursor stack reconstruction is incomplete")
    return frames, source, None


def _cursor_from_stack(
    kernel: LiveCompletionKernel, frames: Sequence[_Frame]
) -> LiveSearchCursor | None:
    if not frames:
        return None
    path = frames[-1].state.explicit_path
    _require(len(frames) == len(path) + 1,
             "live DFS frame depth differs from its explicit path")
    return LiveSearchCursor(
        kernel.work_unit.work_unit_key,
        kernel.config.digest,
        live_runtime_artifact_digest(),
        path,
        tuple(frame.next_choice for frame in frames),
    )


@dataclass(frozen=True, slots=True)
class LiveSearchOutcome:
    work_unit: LiveWorkUnit
    configuration: LiveSearchConfig
    start_cursor: LiveSearchCursor
    end_cursor: LiveSearchCursor | None
    nodes_visited: int
    orbit_weighted_edges: int
    fringe_outcomes: tuple[LiveFringeOutcome, ...]
    depth_metrics: tuple["LiveDepthMetrics", ...]
    rule_metrics: tuple[LiveRuleMetrics, ...]
    structural_rejections: tuple[LiveRejection, ...]
    root_rejection: LiveRejection | None
    root_active_domain_digest: str
    root_projected_sign_digest: str | None
    root_rank_basis_digest: str | None
    pruning_counts: tuple[tuple[str, int], ...]
    stop_reason: str

    def __post_init__(self) -> None:
        _require(type(self.rule_metrics) is tuple
                 and all(type(item) is LiveRuleMetrics
                         for item in self.rule_metrics),
                 "live outcome rule metrics are malformed")
        names = tuple(item.rule for item in self.rule_metrics)
        _require(len(names) == len(set(names))
                 and "fringe-takeover" in names,
                 "live outcome rule metrics are duplicated or omit the fringe")
        _require(type(self.structural_rejections) is tuple
                 and all(type(item) is LiveRejection
                         for item in self.structural_rejections),
                 "live outcome structural rejection records are malformed")
        _require(type(self.root_active_domain_digest) is str
                 and len(self.root_active_domain_digest) == 64
                 and (self.root_projected_sign_digest is None
                      or (type(self.root_projected_sign_digest) is str
                          and len(self.root_projected_sign_digest) == 64))
                 and (self.root_rank_basis_digest is None
                      or (type(self.root_rank_basis_digest) is str
                          and len(self.root_rank_basis_digest) == 64)),
                 "live outcome root artifact bindings are malformed")

    @property
    def hits(self) -> tuple[CandidateGate, ...]:
        return tuple(gate for fringe in self.fringe_outcomes for gate in fringe.gates)

    @property
    def completed_suffix(self) -> bool:
        return self.end_cursor is None

    @property
    def completed_work_unit(self) -> bool:
        return self.start_cursor.starts_at_root and self.completed_suffix

    def to_data(self) -> dict[str, object]:
        return {
            "schema_version": LIVE_SEARCH_SCHEMA_VERSION,
            "kind": "u3_bounded_orbit_first_live_search",
            "work_unit": self.work_unit.to_data(
                include_domains=not self.work_unit.full_compiled_domains
            ),
            "configuration": self.configuration.to_data(),
            "work_interval": {
                "start_cursor": self.start_cursor.to_data(),
                "end_cursor": (None if self.end_cursor is None
                               else self.end_cursor.to_data()),
                "nodes_visited": self.nodes_visited,
                "orbit_weighted_edges": self.orbit_weighted_edges,
                "stop_reason": self.stop_reason,
            },
            "pruning_counts": dict(self.pruning_counts),
            "depth_metrics": [item.to_data() for item in self.depth_metrics],
            "rule_metrics": [item.to_data() for item in self.rule_metrics],
            "root_state_bindings": {
                "active_domain_sha256": self.root_active_domain_digest,
                "projected_sign_sha256": self.root_projected_sign_digest,
                "rank_basis_sha256": self.root_rank_basis_digest,
            },
            "structural_rejections": [
                item.to_data() for item in self.structural_rejections
            ],
            "fringe_calls": len(self.fringe_outcomes),
            "decoder_build_entries": sum(
                item.decoder.build_entries_visited for item in self.fringe_outcomes
            ),
            "decoder_probe_locations": sum(
                item.decoder.probe_locations_visited for item in self.fringe_outcomes
            ),
            "hits": [gate.to_data() for gate in self.hits],
            "root_rejection": (None if self.root_rejection is None
                               else self.root_rejection.to_data()),
            "completed_remaining_suffix": self.completed_suffix,
            "completed_canonical_work_unit": self.completed_work_unit,
            "unvisited_frontier": (None if self.end_cursor is None
                                   else self.end_cursor.to_data()),
            "claim_scope": (
                "this exact matching/seed-tuple work unit and its deterministic "
                "completion intervals"
            ),
            "out_of_mode_continuations": (
                "enumerated_within_the_declared_q_goal_zero_gf2_scope"
                if self.configuration.mode == "gf2-complete" else
                "unsearched_outside_the_clean_scope;_no_gf2_transfer_queue_"
                "is_attached_to_this_work_unit"
            ),
            "scientifically_significant_domain_exclusion_claimed": False,
        }


@dataclass(frozen=True, slots=True)
class LiveDepthMetrics:
    """Deterministic structural/decoder counters for one explicit depth."""

    depth: int
    states_expanded: int
    child_edges_visited: int
    active_branching_sum: int
    maximum_active_branching: int
    forced_columns: int
    closed_cells_observed: int
    closed_unpinned_components_observed: int
    component_reductions: int
    maximum_open_boundary_occurrences: int
    maximum_projected_variables: int
    maximum_projected_factor_width_estimate: int
    fringe_calls: int
    decoder_build_entries: int
    decoder_probe_locations: int
    terminal_hits: int
    rejections: tuple[tuple[str, int], ...]

    def to_data(self) -> dict[str, object]:
        return {
            "depth": self.depth,
            "states_expanded": self.states_expanded,
            "child_edges_visited": self.child_edges_visited,
            "active_branching_sum": self.active_branching_sum,
            "maximum_active_branching": self.maximum_active_branching,
            "forced_columns": self.forced_columns,
            "closed_cells_observed": self.closed_cells_observed,
            "closed_unpinned_components_observed": (
                self.closed_unpinned_components_observed
            ),
            # Exact-weight Plan-7 work retains these states; observing a
            # component is deliberately distinct from applying a reduction.
            "component_reductions": self.component_reductions,
            "maximum_open_boundary_occurrences": (
                self.maximum_open_boundary_occurrences
            ),
            "maximum_projected_variables": self.maximum_projected_variables,
            "maximum_projected_factor_width_estimate": (
                self.maximum_projected_factor_width_estimate
            ),
            "fringe_calls": self.fringe_calls,
            "decoder_build_entries": self.decoder_build_entries,
            "decoder_probe_locations": self.decoder_probe_locations,
            "terminal_hits": self.terminal_hits,
            "rejections": dict(self.rejections),
        }


def _freeze_depth_metrics(
    counters: Mapping[int, dict[str, object]]
) -> tuple[LiveDepthMetrics, ...]:
    output = []
    for depth, values in sorted(counters.items()):
        rejections = values.get("rejections", {})
        _require(isinstance(rejections, dict),
                 "live depth rejection counters are malformed")
        output.append(LiveDepthMetrics(
            depth,
            int(values.get("states_expanded", 0)),
            int(values.get("child_edges_visited", 0)),
            int(values.get("active_branching_sum", 0)),
            int(values.get("maximum_active_branching", 0)),
            int(values.get("forced_columns", 0)),
            int(values.get("closed_cells_observed", 0)),
            int(values.get("closed_unpinned_components_observed", 0)),
            int(values.get("component_reductions", 0)),
            int(values.get("maximum_open_boundary_occurrences", 0)),
            int(values.get("maximum_projected_variables", 0)),
            int(values.get("maximum_projected_factor_width_estimate", 0)),
            int(values.get("fringe_calls", 0)),
            int(values.get("decoder_build_entries", 0)),
            int(values.get("decoder_probe_locations", 0)),
            int(values.get("terminal_hits", 0)),
            tuple(sorted((str(key), int(value))
                         for key, value in rejections.items())),
        ))
    return tuple(output)


def _interval_rule_metrics(
    kernel: LiveCompletionKernel,
    fringe_calls: int,
    fringe_elapsed_ns: int,
) -> tuple[LiveRuleMetrics, ...]:
    return (*kernel.rule_metrics(), LiveRuleMetrics(
        "fringe-takeover", True, fringe_calls, 0, fringe_elapsed_ns
    ))


def bounded_live_search(
    work_unit: LiveWorkUnit,
    configuration: LiveSearchConfig,
    *,
    max_nodes: int = 10_000,
    max_hits: int = 1,
    cursor: LiveSearchCursor | None = None,
) -> LiveSearchOutcome:
    """Traverse one deterministic interval, handing every <=2 state to hash."""

    _require(type(max_nodes) is int and 0 <= max_nodes <= MAX_LIVE_NODES,
             "live node bound is outside its hard limit")
    _require(type(max_hits) is int and 0 <= max_hits <= MAX_LIVE_HITS,
             "live hit bound is outside its hard limit")
    kernel = LiveCompletionKernel(work_unit, configuration)
    root = kernel.root()
    start = _initial_cursor(kernel) if cursor is None else cursor
    if root.rejection is not None:
        _require(cursor is None, "a rejected root cannot be resumed")
        depth = _freeze_depth_metrics({0: {
            "rejections": {root.rejection.rule: 1},
        }})
        return LiveSearchOutcome(
            work_unit, configuration, start, None, 0, 0, (), depth,
            _interval_rule_metrics(kernel, 0, 0),
            (), root.rejection, root.rejection.active_domain_digest, None, None,
            ((root.rejection.rule, 1),), "root_soundly_rejected",
        )
    _require(root.state is not None,
             "accepted live root lost its propagated state")
    if live_backend_owner(root.state, configuration.fringe_threshold) \
            == "typed_hash_fringe_decoder":
        _require(cursor is None, "a fringe-owned root has no DFS resume cursor")
        fringe_started = perf_counter_ns()
        fringe = decode_live_fringe(kernel, root.state)
        fringe_elapsed_ns = max(0, perf_counter_ns() - fringe_started)
        counts: dict[str, int] = {}
        for rejection in fringe.replay_rejections:
            counts[rejection.rule] = counts.get(rejection.rule, 0) + 1
        depth = _freeze_depth_metrics({0: {
            "forced_columns": len(root.state.forced_columns),
            "closed_cells_observed": len(root.state.closed_cells),
            "closed_unpinned_components_observed": len(
                root.state.incidence.closed_unpinned_components
            ),
            "component_reductions": 0,
            "maximum_open_boundary_occurrences": len(
                root.state.incidence.open_boundary_occurrences
            ),
            "maximum_projected_variables": (
                0 if root.state.projected_sign is None
                else root.state.projected_sign.retained_variable_count
            ),
            "maximum_projected_factor_width_estimate": (
                _projected_factor_width_estimate(root.state)
            ),
            "fringe_calls": 1,
            "decoder_build_entries": fringe.decoder.build_entries_visited,
            "decoder_probe_locations": fringe.decoder.probe_locations_visited,
            "terminal_hits": len(fringe.gates),
            "rejections": counts,
        }})
        return LiveSearchOutcome(
            work_unit, configuration, start, None, 0, 0, (fringe,), depth,
            _interval_rule_metrics(kernel, 1, fringe_elapsed_ns), (), None,
            root.state.active_domain_digest,
            (None if root.state.projected_sign is None
             else root.state.projected_sign.system_digest),
            (None if root.state.residual_span is None
             else root.state.residual_span.basis_digest),
            tuple(sorted(counts.items())), "root_fringe_completed",
        )

    stack, start, restored_rejection = _restore_stack(kernel, cursor, root.state)
    _require(restored_rejection is None,
             "live root rejection changed between identical replays")
    nodes = 0
    weighted_edges = 0
    fringes = []
    prunes: dict[str, int] = {}
    rejection_records: list[LiveRejection] = []
    depth_counters: dict[int, dict[str, object]] = {}
    expanded_states: set[str] = set()
    fringe_elapsed_ns = 0

    def depth_values(depth: int) -> dict[str, object]:
        values = depth_counters.setdefault(depth, {})
        values.setdefault("rejections", {})
        return values

    def add(depth: int, key: str, amount: int = 1) -> None:
        values = depth_values(depth)
        values[key] = int(values.get(key, 0)) + amount

    def maximum(depth: int, key: str, value: int) -> None:
        values = depth_values(depth)
        values[key] = max(int(values.get(key, 0)), value)

    def reject(depth: int, rule: str) -> None:
        values = depth_values(depth)
        mapping = values["rejections"]
        _require(isinstance(mapping, dict),
                 "live depth rejection counter is malformed")
        mapping[rule] = int(mapping.get(rule, 0)) + 1

    root_depth = len(root.state.explicit_path)
    add(root_depth, "forced_columns", len(root.state.forced_columns))
    add(root_depth, "closed_cells_observed", len(root.state.closed_cells))
    add(root_depth, "closed_unpinned_components_observed",
        len(root.state.incidence.closed_unpinned_components))

    stop_reason = "node_bound_reached"
    while stack and nodes < max_nodes \
            and (max_hits == 0 or sum(len(item.gates) for item in fringes) < max_hits):
        frame = stack[-1]
        if frame.next_choice >= len(frame.representatives):
            stack.pop()
            continue
        parent_depth = len(frame.state.explicit_path)
        if frame.state.state_key not in expanded_states:
            expanded_states.add(frame.state.state_key)
            add(parent_depth, "states_expanded")
            add(parent_depth, "active_branching_sum", len(frame.representatives))
            maximum(parent_depth, "maximum_active_branching",
                    len(frame.representatives))
            maximum(parent_depth, "maximum_open_boundary_occurrences",
                    len(frame.state.incidence.open_boundary_occurrences))
            maximum(parent_depth, "maximum_projected_variables",
                    0 if frame.state.projected_sign is None
                    else frame.state.projected_sign.retained_variable_count)
            maximum(parent_depth, "maximum_projected_factor_width_estimate",
                    _projected_factor_width_estimate(frame.state))
        choice_ordinal = frame.next_choice
        candidate = frame.representatives[choice_ordinal]
        frame.next_choice += 1
        nodes += 1
        add(parent_depth, "child_edges_visited")
        weighted_edges += frame.orbit_sizes[choice_ordinal]
        transition = kernel.apply(frame.state, candidate)
        if transition.rejection is not None:
            rule = transition.rejection.rule
            prunes[rule] = prunes.get(rule, 0) + 1
            rejection_records.append(transition.rejection)
            reject(parent_depth + 1, rule)
            continue
        _require(transition.state is not None,
                 "accepted live edge lost its propagated successor")
        child = transition.state
        child_depth = len(child.explicit_path)
        add(child_depth, "forced_columns", len(transition.newly_forced))
        add(child_depth, "closed_cells_observed", len(child.closed_cells))
        add(child_depth, "closed_unpinned_components_observed",
            len(child.incidence.closed_unpinned_components))
        maximum(child_depth, "maximum_open_boundary_occurrences",
                len(child.incidence.open_boundary_occurrences))
        maximum(child_depth, "maximum_projected_variables",
                0 if child.projected_sign is None
                else child.projected_sign.retained_variable_count)
        maximum(child_depth, "maximum_projected_factor_width_estimate",
                _projected_factor_width_estimate(child))
        if live_backend_owner(child, configuration.fringe_threshold) \
                == "typed_hash_fringe_decoder":
            fringe_started = perf_counter_ns()
            fringe = decode_live_fringe(kernel, child)
            fringe_elapsed_ns += max(0, perf_counter_ns() - fringe_started)
            fringes.append(fringe)
            add(child_depth, "fringe_calls")
            add(child_depth, "decoder_build_entries",
                fringe.decoder.build_entries_visited)
            add(child_depth, "decoder_probe_locations",
                fringe.decoder.probe_locations_visited)
            add(child_depth, "terminal_hits", len(fringe.gates))
            for rejection in fringe.replay_rejections:
                prunes[rejection.rule] = prunes.get(rejection.rule, 0) + 1
                reject(child_depth, rejection.rule)
            continue
        representatives, orbit_sizes = _choices(kernel, child)
        _require(representatives,
                 "a nonterminal propagated state has no ordered candidate")
        stack.append(_Frame(child, representatives, orbit_sizes, 0))

    while stack and stack[-1].next_choice >= len(stack[-1].representatives):
        stack.pop()
    if not stack:
        stop_reason = "canonical_work_unit_completed"
    elif max_hits and sum(len(item.gates) for item in fringes) >= max_hits:
        stop_reason = "hit_bound_reached_after_atomic_fringe"
    elif nodes >= max_nodes:
        stop_reason = "node_bound_reached"
    end = _cursor_from_stack(kernel, stack)
    return LiveSearchOutcome(
        work_unit, configuration, start, end, nodes, weighted_edges,
        tuple(fringes), _freeze_depth_metrics(depth_counters),
        _interval_rule_metrics(kernel, len(fringes), fringe_elapsed_ns),
        tuple(rejection_records), None, root.state.active_domain_digest,
        (None if root.state.projected_sign is None
         else root.state.projected_sign.system_digest),
        (None if root.state.residual_span is None
         else root.state.residual_span.basis_digest),
        tuple(sorted(prunes.items())), stop_reason,
    )


__all__ = [
    "FULL_FRINGE_WORK_BOUND",
    "LIVE_SEARCH_SCHEMA_VERSION",
    "LiveFringeOutcome",
    "LiveDepthMetrics",
    "LiveSearchCursor",
    "LiveSearchOutcome",
    "U3LiveSearchError",
    "bounded_live_search",
    "decode_live_fringe",
    "live_backend_owner",
    "live_fringe_problem",
]
