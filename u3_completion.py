"""Deterministic bounded completion and residual decoding for the U3 chart.

Two APIs are intentionally separate:

* :func:`bounded_q_goal_zero_search` walks the structural incidence tree from
  :mod:`u3_branch` and returns a compact replay cursor.
* :func:`decode_residual` exhausts an explicitly ranked interval of fixed-size
  subsets of a supplied pool.

Neither API turns a work bound into an exclusion claim.  Their frontier data
states exactly what remains unvisited.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import comb
from typing import Iterable, Mapping, Sequence

from gadget_universe import pop
from u3_branch import (
    BranchSpec,
    PartialBranchState,
    QGoalZeroCompiler,
    U3BranchError,
    candidate_domain_digest,
    stable_digest,
)


MAX_WORK_BOUND = 1_000_000
MAX_HITS = 10_000
MAX_RESIDUAL_POOL = 100_000
COMPLETION_SCHEMA_VERSION = 1
CURSOR_SEMANTICS = (
    "deterministic depth-first stack; all earlier branches were visited or "
    "soundly pruned in the recorded mode"
)


class U3CompletionError(ValueError):
    """A bounded search request, cursor, or returned hit is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise U3CompletionError(message)


def _strict_bound(value: int, label: str, *, maximum: int) -> int:
    _require(type(value) is int and 0 <= value <= maximum,
             f"{label} must be an exact integer in [0,{maximum}]")
    return value


@dataclass(frozen=True)
class SearchCursor:
    """Compact first-unvisited DFS stack for one exact compiler/domain pair."""

    branch_id: str
    candidate_domain_sha256: str
    path: tuple[int, ...]
    next_choices: tuple[int, ...]
    schema_version: int = COMPLETION_SCHEMA_VERSION

    def __post_init__(self) -> None:
        _require(self.schema_version == COMPLETION_SCHEMA_VERSION,
                 "search cursor schema version changed")
        _require(type(self.branch_id) is str and self.branch_id,
                 "search cursor branch ID must be nonempty")
        _require(type(self.candidate_domain_sha256) is str
                 and len(self.candidate_domain_sha256) == 64
                 and all(character in "0123456789abcdef"
                         for character in self.candidate_domain_sha256),
                 "search cursor domain digest is malformed")
        _require(type(self.path) is tuple
                 and all(type(value) is int and 0 <= value < 91_125
                         for value in self.path),
                 "search cursor path is malformed")
        _require(type(self.next_choices) is tuple
                 and len(self.next_choices) == len(self.path) + 1
                 and all(type(value) is int and value >= 0
                         for value in self.next_choices),
                 "search cursor next-choice stack is malformed")

    @property
    def cursor_id(self) -> str:
        return stable_digest(self.to_data(include_id=False))

    def to_data(self, *, include_id: bool = True) -> dict[str, object]:
        data: dict[str, object] = {
            "schema_version": self.schema_version,
            "kind": "u3_q_goal_zero_dfs_cursor",
            "branch_id": self.branch_id,
            "candidate_domain_sha256": self.candidate_domain_sha256,
            "path": list(self.path),
            "next_choices": list(self.next_choices),
            "semantics": CURSOR_SEMANTICS,
        }
        if include_id:
            data["cursor_id"] = self.cursor_id
        return data

    @classmethod
    def from_data(cls, value: object) -> "SearchCursor":
        _require(type(value) is dict, "search cursor JSON must be an object")
        required = {
            "schema_version", "kind", "branch_id", "candidate_domain_sha256",
            "path", "next_choices", "semantics",
        }
        allowed = required | {"cursor_id"}
        _require(set(value) <= allowed and required <= set(value),
                 "search cursor has missing or extra fields")
        _require(value["kind"] == "u3_q_goal_zero_dfs_cursor",
                 "search cursor kind changed")
        _require(value["semantics"] == CURSOR_SEMANTICS,
                 "search cursor semantics changed")
        try:
            cursor = cls(
                value["branch_id"],
                value["candidate_domain_sha256"],
                tuple(value["path"]),
                tuple(value["next_choices"]),
                value["schema_version"],
            )
        except (TypeError, ValueError) as exc:
            if isinstance(exc, U3CompletionError):
                raise
            raise U3CompletionError("search cursor fields are malformed") from exc
        if "cursor_id" in value:
            _require(value["cursor_id"] == cursor.cursor_id,
                     "search cursor content digest changed")
        return cursor


@dataclass
class _Frame:
    state: PartialBranchState
    choices: tuple[int, ...]
    next_choice: int


def _initial_cursor(compiler: QGoalZeroCompiler) -> SearchCursor:
    return SearchCursor(compiler.spec.branch_id, compiler.domain_sha256, (), (0,))


def _restore_stack(
    compiler: QGoalZeroCompiler,
    cursor: SearchCursor | None,
) -> tuple[list[_Frame], SearchCursor]:
    source = _initial_cursor(compiler) if cursor is None else cursor
    _require(type(source) is SearchCursor, "resume cursor requires SearchCursor")
    _require(source.branch_id == compiler.spec.branch_id,
             "resume cursor belongs to a different branch")
    _require(source.candidate_domain_sha256 == compiler.domain_sha256,
             "resume cursor belongs to a different candidate domain")
    state = compiler.root()
    frames: list[_Frame] = []
    for depth, next_choice in enumerate(source.next_choices):
        choices = compiler.choices(state)
        _require(next_choice <= len(choices),
                 "resume cursor next-choice ordinal exceeds its reconstructed domain")
        frames.append(_Frame(state, choices, next_choice))
        if depth == len(source.path):
            break
        _require(next_choice > 0,
                 "a cursor child cannot follow an unconsumed parent choice")
        chosen = choices[next_choice - 1]
        _require(chosen == source.path[depth],
                 "resume cursor path disagrees with deterministic choice order")
        state = compiler.apply(state, chosen)
        _require(not state.terminal,
                 "resume cursor cannot retain a terminal state as a DFS frame")
    _require(len(frames) == len(source.next_choices),
             "resume cursor stack reconstruction is incomplete")
    return frames, source


def _cursor_from_stack(
    compiler: QGoalZeroCompiler, frames: Sequence[_Frame]
) -> SearchCursor | None:
    if not frames:
        return None
    path = frames[-1].state.selected
    _require(len(frames) == len(path) + 1,
             "internal DFS stack depth no longer matches its path")
    return SearchCursor(
        compiler.spec.branch_id,
        compiler.domain_sha256,
        path,
        tuple(frame.next_choice for frame in frames),
    )


def _has_clean_overflow(state: PartialBranchState) -> bool:
    return any(count > 2 for _, count in state.multiplicities)


def _verify_dictionary_hit(
    compiler: QGoalZeroCompiler, selected: Sequence[int]
) -> tuple[int, ...]:
    """Re-XOR a terminal hit from the immutable dictionary masks."""

    indices = tuple(sorted(selected))
    _require(len(indices) == compiler.spec.weight
             and len(indices) == len(set(indices)),
             "terminal hit has the wrong number of distinct columns")
    syndrome = 0
    for index in indices:
        syndrome ^= compiler.masks[index]
    _require(syndrome == compiler.goal,
             "terminal hit failed independent dictionary-mask reconstruction")
    return indices


@dataclass(frozen=True)
class BoundedSearchOutcome:
    """One deterministic DFS interval and its exact unvisited frontier."""

    branch: BranchSpec
    domain: Mapping[str, object]
    start_cursor: SearchCursor
    end_cursor: SearchCursor | None
    nodes_visited: int
    terminal_candidates_checked: int
    hits: tuple[tuple[int, ...], ...]
    pruning_counts: tuple[tuple[str, int], ...]
    stop_reason: str

    @property
    def completed(self) -> bool:
        """Whether this interval consumed everything after its start cursor."""

        return self.end_cursor is None

    @property
    def starts_at_root(self) -> bool:
        """Whether the interval starts before the first branch choice."""

        return self.start_cursor.path == () and self.start_cursor.next_choices == (0,)

    @property
    def completed_declared_branch_and_domain(self) -> bool:
        """Whether this one outcome covers the whole declared branch/domain."""

        return self.starts_at_root and self.completed

    def to_data(self) -> dict[str, object]:
        pruning = dict(self.pruning_counts)
        return {
            "schema_version": COMPLETION_SCHEMA_VERSION,
            "kind": "u3_bounded_q_goal_zero_search_outcome",
            "branch": self.branch.to_data(),
            "candidate_domain": dict(self.domain),
            "work_interval": {
                "start_cursor": self.start_cursor.to_data(),
                "end_cursor": None if self.end_cursor is None else self.end_cursor.to_data(),
                "nodes_visited": self.nodes_visited,
                "terminal_candidates_checked": self.terminal_candidates_checked,
                "stop_reason": self.stop_reason,
                "starts_at_root": self.starts_at_root,
                "completed_remaining_suffix_from_start_cursor": self.completed,
            },
            "pruning_counts": pruning,
            "pruning_scope": {
                "clean_multiplicity_overflow": "clean_locus_only",
                "residual_hamming_lower_bound": "all_modes_gf2_sound",
                "empty_active_domain": "declared_candidate_domain_only",
                "terminal_syndrome_mismatch": "one_concrete_word",
                "sign_inconsistency": (
                    "no_incremental_sign_pruning_enabled_in_this_backend"
                ),
            },
            "hits": [list(hit) for hit in self.hits],
            "completed_declared_branch_and_domain": (
                self.completed_declared_branch_and_domain
            ),
            "unvisited_frontier": (
                None if self.end_cursor is None else self.end_cursor.to_data()
            ),
            "global_weight_exclusion_claimed": False,
            "unrestricted_rank_lower_bound_claimed": False,
        }


def bounded_q_goal_zero_search(
    spec: BranchSpec,
    *,
    candidate_indices: Iterable[int] | None = None,
    max_nodes: int = 10_000,
    max_hits: int = 1,
    cursor: SearchCursor | None = None,
) -> BoundedSearchOutcome:
    """Traverse a deterministic bounded interval of one q_goal=0 branch.

    ``max_nodes`` counts concrete child states consumed from the DFS stack.
    The returned cursor is the exact stack after that interval, so the run can
    resume without treating a wall-clock boundary as mathematical coverage.
    Clean modes soundly remove partial words whose monotone cell multiplicity
    already exceeds two.  No partial signability pruning is currently used.
    """

    _strict_bound(max_nodes, "node work bound", maximum=MAX_WORK_BOUND)
    _strict_bound(max_hits, "hit bound", maximum=MAX_HITS)
    compiler = QGoalZeroCompiler(spec, candidate_indices)
    stack, start_cursor = _restore_stack(compiler, cursor)
    counters = {
        "clean_multiplicity_overflow": 0,
        "residual_hamming_lower_bound": 0,
        "empty_active_domain": 0,
        "terminal_syndrome_mismatch": 0,
        "sign_inconsistency": 0,
    }
    nodes = 0
    terminals = 0
    hits: list[tuple[int, ...]] = []
    stop_reason = "work_bound_reached"

    while stack and nodes < max_nodes and (max_hits == 0 or len(hits) < max_hits):
        frame = stack[-1]
        if frame.next_choice >= len(frame.choices):
            stack.pop()
            continue
        candidate = frame.choices[frame.next_choice]
        frame.next_choice += 1
        child = compiler.apply(frame.state, candidate)
        nodes += 1

        if spec.mode in {"clean-complete", "clean-signable"} and _has_clean_overflow(child):
            counters["clean_multiplicity_overflow"] += 1
            continue
        # Every remaining cap-two column changes at most eight tensor cells.
        # Therefore no completion can realize this residual if it has more
        # than 8*k set bits.  This is a syndrome bound, not a sign heuristic.
        if pop(child.residual) > 8 * child.remaining_weight:
            counters["residual_hamming_lower_bound"] += 1
            continue

        if child.terminal:
            terminals += 1
            if child.residual:
                counters["terminal_syndrome_mismatch"] += 1
                continue
            hits.append(_verify_dictionary_hit(compiler, child.selected))
            continue

        choices = compiler.choices(child)
        if not choices:
            counters["empty_active_domain"] += 1
            continue
        stack.append(_Frame(child, choices, 0))

    # Remove frames whose domains were completely consumed.  This makes the
    # serialized cursor the actual first unvisited edge, not a no-op resume.
    while stack and stack[-1].next_choice >= len(stack[-1].choices):
        stack.pop()
    if not stack:
        stop_reason = "declared_branch_and_domain_completed"
    elif max_hits and len(hits) >= max_hits:
        stop_reason = "hit_bound_reached"
    elif nodes >= max_nodes:
        stop_reason = "work_bound_reached"
    else:
        stop_reason = "bounded_run_stopped"
    end = _cursor_from_stack(compiler, stack)
    return BoundedSearchOutcome(
        spec,
        compiler.domain_data(),
        start_cursor,
        end,
        nodes,
        terminals,
        tuple(hits),
        tuple(sorted(counters.items())),
        stop_reason,
    )


def _canonical_pool(
    candidate_indices: Sequence[int], candidate_masks: Sequence[int]
) -> tuple[tuple[int, ...], tuple[int, ...]]:
    _require(type(candidate_indices) in (tuple, list)
             and type(candidate_masks) in (tuple, list),
             "residual decoder pool and masks must be concrete sequences")
    _require(len(candidate_indices) == len(candidate_masks) <= MAX_RESIDUAL_POOL,
             "residual decoder pool exceeds its hard bound")
    indices = tuple(candidate_indices)
    masks = tuple(candidate_masks)
    _require(indices == tuple(sorted(set(indices)))
             and all(type(value) is int and value >= 0 for value in indices),
             "residual decoder indices must be sorted distinct nonnegative integers")
    _require(all(type(value) is int and value >= 0 for value in masks),
             "residual decoder masks must be nonnegative exact integers")
    return indices, masks


def _unrank_combination(n: int, k: int, ordinal: int) -> list[int]:
    """Unrank the lexicographic k-subset at ``ordinal``."""

    _require(0 <= k <= n and 0 <= ordinal < comb(n, k),
             "combination ordinal is outside its exact frontier")
    result: list[int] = []
    lower = 0
    remaining_rank = ordinal
    for position in range(k):
        remaining = k - position - 1
        upper = n - remaining
        for value in range(lower, upper):
            block = comb(n - value - 1, remaining)
            if remaining_rank < block:
                result.append(value)
                lower = value + 1
                break
            remaining_rank -= block
    return result


def _next_combination(values: list[int], n: int) -> bool:
    """Advance a lexicographic combination; return false at the last one."""

    k = len(values)
    for position in range(k - 1, -1, -1):
        maximum = n - k + position
        if values[position] < maximum:
            values[position] += 1
            for later in range(position + 1, k):
                values[later] = values[later - 1] + 1
            return True
    return False


@dataclass(frozen=True)
class ResidualDecodeOutcome:
    """Exact ranked subset interval returned by :func:`decode_residual`."""

    pool_sha256: str
    residual: int
    target_weight: int
    total_subsets: int
    interval_start: int
    interval_stop: int
    hits: tuple[tuple[int, ...], ...]

    @property
    def completed(self) -> bool:
        return self.interval_stop == self.total_subsets

    def to_data(self) -> dict[str, object]:
        return {
            "schema_version": COMPLETION_SCHEMA_VERSION,
            "kind": "canonical_bounded_residual_decode",
            "pool_sha256": self.pool_sha256,
            "residual_hex": hex(self.residual),
            "target_weight": self.target_weight,
            "total_subsets": self.total_subsets,
            "completed_interval": [self.interval_start, self.interval_stop],
            "subsets_checked": self.interval_stop - self.interval_start,
            "hits": [list(hit) for hit in self.hits],
            "exact_unvisited_frontier": None if self.completed else {
                "first_unvisited_ordinal": self.interval_stop,
                "remaining_interval": [self.interval_stop, self.total_subsets],
            },
            "completed_full_pool": self.completed,
            "exclusion_scope": (
                "only the completed ranked subset interval of this exact pool"
            ),
        }


def decode_residual(
    candidate_indices: Sequence[int],
    candidate_masks: Sequence[int],
    residual: int,
    target_weight: int,
    work_bound: int,
    *,
    start_ordinal: int = 0,
) -> ResidualDecodeOutcome:
    """Decode a residual on an exact deterministic combination interval.

    Every returned hit is re-XORed from the supplied immutable pool.  The
    unvisited frontier is the exact next lexicographic subset ordinal, even
    when no hit is found.
    """

    indices, masks = _canonical_pool(candidate_indices, candidate_masks)
    _require(type(residual) is int and residual >= 0,
             "residual must be a nonnegative exact integer")
    _require(type(target_weight) is int and 0 <= target_weight <= len(indices),
             "target weight is outside the candidate pool")
    _strict_bound(work_bound, "residual work bound", maximum=MAX_WORK_BOUND)
    total = comb(len(indices), target_weight)
    _require(type(start_ordinal) is int and 0 <= start_ordinal <= total,
             "residual start ordinal is outside the exact frontier")
    stop = min(total, start_ordinal + work_bound)
    pool_sha = stable_digest({
        "kind": "residual_decoder_pool",
        "indices": list(indices),
        "masks_hex": [hex(value) for value in masks],
    })
    if start_ordinal == stop:
        return ResidualDecodeOutcome(
            pool_sha, residual, target_weight, total, start_ordinal, stop, ()
        )

    positions = _unrank_combination(len(indices), target_weight, start_ordinal)
    hits: list[tuple[int, ...]] = []
    for ordinal in range(start_ordinal, stop):
        syndrome = 0
        for position in positions:
            syndrome ^= masks[position]
        if syndrome == residual:
            hit = tuple(indices[position] for position in positions)
            # Second loop is intentional: decoder bookkeeping cannot certify
            # its own returned subset.
            replay = 0
            lookup = dict(zip(indices, masks))
            for candidate in hit:
                replay ^= lookup[candidate]
            _require(replay == residual,
                     "residual decoder returned a hit that failed replay")
            hits.append(hit)
        if ordinal + 1 < stop:
            _require(_next_combination(positions, len(indices)),
                     "combination iterator ended before its exact interval")
    return ResidualDecodeOutcome(
        pool_sha, residual, target_weight, total, start_ordinal, stop, tuple(hits)
    )


__all__ = [
    "COMPLETION_SCHEMA_VERSION",
    "BoundedSearchOutcome",
    "ResidualDecodeOutcome",
    "SearchCursor",
    "U3CompletionError",
    "bounded_q_goal_zero_search",
    "decode_residual",
]
