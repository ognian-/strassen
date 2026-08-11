"""Deterministic bounded completion and residual decoding for the U3 chart.

Two APIs are intentionally separate:

* :func:`bounded_q_goal_zero_search` walks the structural incidence tree from
  :mod:`u3_branch` and returns a compact replay cursor.
* :func:`decode_typed_fringe` owns exact residuals of weight zero, one, or two
  by deterministic hash lookup over typed active domains.
* :func:`decode_residual` is the dimension-independent hash/MITM compatibility
  entry point, including the 42-column U2 control.

Neither API turns a work bound into an exclusion claim.  Their frontier data
states exactly what remains unvisited.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations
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
MAX_MITM_RECORDS = 1_000_000
COMPLETION_SCHEMA_VERSION = 1
HASH_DECODER_SCHEMA_VERSION = 1
FRINGE_WEIGHT_THRESHOLD = 2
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
    _require(all(type(value) is int and value >= 0 for value in indices)
             and all(left < right for left, right in zip(indices, indices[1:])),
             "residual decoder indices must be sorted distinct nonnegative integers")
    _require(all(type(value) is int and value >= 0 for value in masks),
             "residual decoder masks must be nonnegative exact integers")
    return indices, masks


def _is_sha256(value: object) -> bool:
    return (type(value) is str and len(value) == 64
            and all(character in "0123456789abcdef" for character in value))


@dataclass(frozen=True, slots=True)
class CellCapState:
    """Dense current multiplicities and per-cell caps for independent replay."""

    multiplicities: tuple[int, ...]
    caps: tuple[int, ...]

    def __post_init__(self) -> None:
        _require(type(self.multiplicities) is tuple and type(self.caps) is tuple
                 and len(self.multiplicities) == len(self.caps),
                 "cell multiplicities and caps must be equal-length tuples")
        _require(all(type(value) is int and value >= 0
                     for value in self.multiplicities)
                 and all(type(value) is int and value >= 0 for value in self.caps),
                 "cell multiplicities and caps must be nonnegative exact integers")
        _require(all(value <= cap for value, cap in zip(self.multiplicities, self.caps)),
                 "the supplied partial state already exceeds a cell cap")

    @property
    def digest(self) -> str:
        return stable_digest({
            "kind": "fringe_cell_cap_state",
            "multiplicities": list(self.multiplicities),
            "caps": list(self.caps),
        })


@dataclass(frozen=True, slots=True)
class TypedActiveDomain:
    """One canonical active candidate list for a 0/1/2-goal bucket."""

    bucket: int
    candidate_indices: tuple[int, ...]
    syndrome_masks: tuple[int, ...]
    cell_masks: tuple[int, ...] = ()

    def __post_init__(self) -> None:
        _require(type(self.bucket) is int and 0 <= self.bucket <= 2,
                 "typed decoder bucket must be 0, 1, or 2")
        _require(type(self.candidate_indices) is tuple
                 and type(self.syndrome_masks) is tuple
                 and type(self.cell_masks) is tuple,
                 "typed candidate data must use immutable tuples")
        if not self.cell_masks and self.candidate_indices:
            object.__setattr__(self, "cell_masks", self.syndrome_masks)
        _require(len(self.candidate_indices) == len(self.syndrome_masks)
                 == len(self.cell_masks) <= MAX_RESIDUAL_POOL,
                 "typed candidate arrays differ in length or exceed their bound")
        _require(all(type(value) is int and value >= 0
                     for value in self.candidate_indices)
                 and all(left < right for left, right in zip(
                     self.candidate_indices, self.candidate_indices[1:]
                 )),
                 "typed candidate indices must be sorted distinct nonnegative integers")
        _require(all(type(value) is int and value >= 0
                     for value in self.syndrome_masks + self.cell_masks),
                 "typed candidate masks must be nonnegative exact integers")

    @property
    def digest(self) -> str:
        return stable_digest({
            "kind": "typed_active_candidate_domain",
            "bucket": self.bucket,
            "indices": list(self.candidate_indices),
            "syndrome_masks_hex": [hex(value) for value in self.syndrome_masks],
            "cell_masks_hex": [hex(value) for value in self.cell_masks],
        })

    def to_data(self) -> dict[str, object]:
        return {
            "bucket": self.bucket,
            "candidate_count": len(self.candidate_indices),
            "candidate_domain_sha256": self.digest,
        }


@dataclass(frozen=True, slots=True)
class TypedFringeProblem:
    """An exact typed residual with at most two columns still to choose."""

    domains: tuple[TypedActiveDomain, ...]
    remaining_quotas: tuple[int, int, int]
    residual: int
    goal_mask: int
    forbidden_indices: tuple[int, ...] = ()
    cap_state: CellCapState | None = None

    def __post_init__(self) -> None:
        _require(type(self.domains) is tuple
                 and all(type(domain) is TypedActiveDomain for domain in self.domains),
                 "typed fringe domains must be an immutable domain tuple")
        buckets = tuple(domain.bucket for domain in self.domains)
        _require(all(left < right for left, right in zip(buckets, buckets[1:])),
                 "typed fringe domains must occur once each in bucket order")
        _require(type(self.remaining_quotas) is tuple
                 and len(self.remaining_quotas) == 3
                 and all(type(value) is int and value >= 0
                         for value in self.remaining_quotas)
                 and sum(self.remaining_quotas) <= FRINGE_WEIGHT_THRESHOLD,
                 "typed fringe quotas must be a nonnegative 0/1/2-column triple")
        _require(type(self.residual) is int and self.residual >= 0
                 and type(self.goal_mask) is int and self.goal_mask >= 0,
                 "typed fringe residual and goal mask must be nonnegative integers")
        _require(self.cap_state is None or type(self.cap_state) is CellCapState,
                 "typed fringe cap state has the wrong concrete type")
        _require(type(self.forbidden_indices) is tuple
                 and all(type(value) is int and value >= 0
                         for value in self.forbidden_indices)
                 and all(left < right for left, right in zip(
                     self.forbidden_indices, self.forbidden_indices[1:]
                 )),
                 "typed fringe forbidden indices must be sorted and distinct")
        seen: set[int] = set()
        forbidden = set(self.forbidden_indices)
        for domain in self.domains:
            _require(not (seen & set(domain.candidate_indices)),
                     "one candidate occurs in two typed active domains")
            _require(not (forbidden & set(domain.candidate_indices)),
                     "a selected/forbidden candidate remains in an active domain")
            seen.update(domain.candidate_indices)
            for mask in domain.cell_masks:
                _require(pop(mask & self.goal_mask) == domain.bucket,
                         "a typed candidate is stored in the wrong goal bucket")
                if self.cap_state is not None:
                    _require(mask >> len(self.cap_state.caps) == 0,
                             "a candidate cell mask exceeds the declared cap space")

    @property
    def target_weight(self) -> int:
        return sum(self.remaining_quotas)

    @property
    def candidate_sha256(self) -> str:
        return stable_digest({
            "kind": "typed_fringe_candidate_domains",
            "domains": [domain.digest for domain in self.domains],
        })

    @property
    def problem_sha256(self) -> str:
        return stable_digest({
            "kind": "typed_fringe_problem",
            "schema_version": HASH_DECODER_SCHEMA_VERSION,
            "candidate_sha256": self.candidate_sha256,
            "remaining_quotas": list(self.remaining_quotas),
            "residual_hex": hex(self.residual),
            "goal_mask_hex": hex(self.goal_mask),
            "forbidden_indices": list(self.forbidden_indices),
            "cap_state_sha256": (
                None if self.cap_state is None else self.cap_state.digest
            ),
        })

    @property
    def domain_by_bucket(self) -> dict[int, TypedActiveDomain]:
        return {domain.bucket: domain for domain in self.domains}


@dataclass(frozen=True, slots=True)
class _SubsetRecord:
    indices: tuple[int, ...]
    counts: tuple[int, ...]
    syndrome: int


@dataclass(frozen=True, slots=True)
class _PreparedHashDecode:
    kind: str
    candidate_sha256: str
    problem_sha256: str
    split_sha256: str
    residual: int
    target_weight: int
    target_counts: tuple[int, ...]
    table_records: tuple[_SubsetRecord, ...]
    probe_records: tuple[_SubsetRecord, ...]
    mathematical_subset_count: int
    canonical_order_rule: str
    typed_problem: TypedFringeProblem | None
    flat_lookup: tuple[tuple[int, int], ...]
    flat_cell_lookup: tuple[tuple[int, int], ...]
    flat_cap_state: CellCapState | None


def _domain_singletons(
    domain: TypedActiveDomain, count_width: int
) -> tuple[_SubsetRecord, ...]:
    records = []
    counts = tuple(int(position == domain.bucket) for position in range(count_width))
    for index, mask in zip(domain.candidate_indices, domain.syndrome_masks):
        records.append(_SubsetRecord((index,), counts, mask))
    return tuple(records)


def _prepare_typed(problem: TypedFringeProblem) -> _PreparedHashDecode:
    _require(type(problem) is TypedFringeProblem,
             "typed fringe decoding requires TypedFringeProblem")
    quotas = problem.remaining_quotas
    domains = problem.domain_by_bucket
    empty = _SubsetRecord((), (0, 0, 0), 0)
    active_buckets = tuple(
        bucket for bucket, quota in enumerate(quotas) if quota
    )
    order_rule = "typed_domains_are_distinct"
    if problem.target_weight == 0:
        table = (empty,)
        probes = (empty,)
        split_data: dict[str, object] = {
            "kind": "zero_column_exact_lookup",
            "left_bucket": None,
            "right_bucket": None,
        }
        mathematical = 1
    elif problem.target_weight == 1:
        _require(len(active_buckets) == 1 and quotas[active_buckets[0]] == 1,
                 "one-column fringe has an invalid typed quota split")
        bucket = active_buckets[0]
        domain = domains.get(bucket, TypedActiveDomain(bucket, (), (), ()))
        table = _domain_singletons(domain, 3)
        probes = (empty,)
        split_data = {
            "kind": "one_column_exact_mask_lookup",
            "left_bucket": bucket,
            "left_domain_sha256": domain.digest,
            "right_bucket": None,
        }
        mathematical = len(domain.candidate_indices)
    elif len(active_buckets) == 1:
        bucket = active_buckets[0]
        _require(quotas[bucket] == 2,
                 "same-domain two-column fringe requires quota two")
        domain = domains.get(bucket, TypedActiveDomain(bucket, (), (), ()))
        table = _domain_singletons(domain, 3)
        probes = table
        order_rule = "same_domain_probe_j_strictly_greater_than_table_i"
        split_data = {
            "kind": "two_column_same_domain_hash_lookup",
            "left_bucket": bucket,
            "right_bucket": bucket,
            "shared_domain_sha256": domain.digest,
            "canonical_order": "j>i",
        }
        mathematical = comb(len(domain.candidate_indices), 2)
    else:
        _require(len(active_buckets) == 2
                 and all(quotas[bucket] == 1 for bucket in active_buckets),
                 "two-column fringe has an invalid typed quota split")
        left_bucket, right_bucket = active_buckets
        left = domains.get(left_bucket, TypedActiveDomain(left_bucket, (), (), ()))
        right = domains.get(right_bucket, TypedActiveDomain(right_bucket, (), (), ()))
        table = _domain_singletons(left, 3)
        probes = _domain_singletons(right, 3)
        split_data = {
            "kind": "two_column_distinct_domain_hash_lookup",
            "left_bucket": left_bucket,
            "right_bucket": right_bucket,
            "left_domain_sha256": left.digest,
            "right_domain_sha256": right.digest,
            "canonical_domain_order": "increasing_goal_bucket",
        }
        mathematical = len(left.candidate_indices) * len(right.candidate_indices)
    split_sha = stable_digest({
        "schema_version": HASH_DECODER_SCHEMA_VERSION,
        "problem_sha256": problem.problem_sha256,
        "remaining_quotas": list(quotas),
        "table_record_order": "increasing_candidate_index",
        "probe_record_order": "increasing_candidate_index",
        **split_data,
    })
    return _PreparedHashDecode(
        "typed_fringe", problem.candidate_sha256, problem.problem_sha256,
        split_sha, problem.residual, problem.target_weight, quotas,
        table, probes, mathematical, order_rule, problem, (), (), None,
    )


def _xor_subset(indices: Sequence[int], lookup: Mapping[int, int]) -> int:
    value = 0
    for index in indices:
        value ^= lookup[index]
    return value


def _subset_record_count(size: int, low: int, high: int) -> int:
    return sum(comb(size, chosen) for chosen in range(low, high + 1))


def _prepare_flat_mitm(
    indices: tuple[int, ...],
    masks: tuple[int, ...],
    cell_masks: tuple[int, ...],
    residual: int,
    target_weight: int,
    cap_state: CellCapState | None,
) -> _PreparedHashDecode:
    """Prepare a deterministic middle split; used for residual weights > 2."""

    midpoint = len(indices) // 2
    left_indices, right_indices = indices[:midpoint], indices[midpoint:]
    lookup = dict(zip(indices, masks))
    left_low = max(0, target_weight - len(right_indices))
    left_high = min(target_weight, len(left_indices))
    right_low = max(0, target_weight - len(left_indices))
    right_high = min(target_weight, len(right_indices))
    record_count = (
        _subset_record_count(len(left_indices), left_low, left_high)
        + _subset_record_count(len(right_indices), right_low, right_high)
    )
    _require(record_count <= MAX_MITM_RECORDS,
             "deterministic MITM split exceeds its materialized-record bound")

    def records(pool: tuple[int, ...], low: int, high: int) -> tuple[_SubsetRecord, ...]:
        output = []
        for size in range(low, high + 1):
            for subset in combinations(pool, size):
                output.append(_SubsetRecord(subset, (size,), _xor_subset(subset, lookup)))
        return tuple(output)

    table = records(left_indices, left_low, left_high)
    probes = records(right_indices, right_low, right_high)
    candidate_sha = stable_digest({
        "schema_version": HASH_DECODER_SCHEMA_VERSION,
        "kind": "flat_residual_candidate_pool",
        "indices": list(indices),
        "masks_hex": [hex(value) for value in masks],
        "cell_masks_hex": [hex(value) for value in cell_masks],
    })
    problem_sha = stable_digest({
        "schema_version": HASH_DECODER_SCHEMA_VERSION,
        "kind": "flat_residual_mitm_problem",
        "candidate_sha256": candidate_sha,
        "residual_hex": hex(residual),
        "target_weight": target_weight,
        "cap_state_sha256": None if cap_state is None else cap_state.digest,
    })
    split_sha = stable_digest({
        "schema_version": HASH_DECODER_SCHEMA_VERSION,
        "kind": "canonical_middle_index_split",
        "problem_sha256": problem_sha,
        "left_indices": list(left_indices),
        "right_indices": list(right_indices),
        "left_subset_sizes": [left_low, left_high],
        "right_subset_sizes": [right_low, right_high],
        "table_record_order": "subset_size_then_lexicographic_indices",
        "probe_record_order": "subset_size_then_lexicographic_indices",
    })
    return _PreparedHashDecode(
        "flat_mitm", candidate_sha, problem_sha, split_sha, residual,
        target_weight, (target_weight,), table, probes,
        comb(len(indices), target_weight), "disjoint_middle_index_halves", None,
        tuple(zip(indices, masks)), tuple(zip(indices, cell_masks)), cap_state,
    )


def _prepare_flat(
    indices: tuple[int, ...],
    masks: tuple[int, ...],
    cell_masks: tuple[int, ...],
    residual: int,
    target_weight: int,
    cap_state: CellCapState | None,
) -> _PreparedHashDecode:
    # The <=2 path is deliberately linear.  It must never be routed through
    # middle-split subset enumeration or quadratic pair generation.
    if target_weight <= FRINGE_WEIGHT_THRESHOLD:
        problem = TypedFringeProblem(
            (TypedActiveDomain(0, indices, masks, cell_masks),),
            (target_weight, 0, 0), residual, 0, (), cap_state,
        )
        return _prepare_typed(problem)
    return _prepare_flat_mitm(
        indices, masks, cell_masks, residual, target_weight, cap_state
    )


def _table_key(record: _SubsetRecord) -> tuple[tuple[int, ...], int]:
    return record.counts, record.syndrome


def _canonical_table(
    prepared: _PreparedHashDecode,
    table_prefix_bits: int,
    table_prefix_value: int,
) -> tuple[
    tuple[tuple[tuple[int, ...], int], ...],
    dict[tuple[tuple[int, ...], int], tuple[_SubsetRecord, ...]],
    str,
]:
    buckets: dict[tuple[tuple[int, ...], int], list[_SubsetRecord]] = defaultdict(list)
    digest = sha256()
    digest.update(b"canonical-residual-hash-table-v3\0")
    digest.update(prepared.split_sha256.encode("ascii"))
    digest.update(b"first-canonical-record-key-order\0")
    digest.update(b"inherited-canonical-record-collision-order\0")
    for record in prepared.table_records:
        key = _table_key(record)
        digest.update(stable_digest({
            "counts": list(record.counts),
            "syndrome_hex": hex(record.syndrome),
            "indices": list(record.indices),
        }).encode("ascii"))
        if _key_prefix(key, table_prefix_bits) == table_prefix_value:
            buckets[key].append(record)
    # ``table_records`` already has the split's declared canonical order.
    # Ordering keys by their first record and collision lists by inherited
    # record order is therefore canonical without an O(n log n) comparison
    # sort.  Prefix filtering happens during materialization, so a split shard
    # retains only its own buckets while the digest still binds the full stream.
    keys = tuple(buckets)
    table = {key: tuple(buckets[key]) for key in keys}
    return keys, table, digest.hexdigest()


def _key_label(key: tuple[tuple[int, ...], int]) -> str:
    counts, syndrome = key
    return f"{','.join(map(str, counts))}:{hex(syndrome)}"


def _key_prefix(key: tuple[tuple[int, ...], int], bits: int) -> int:
    if bits == 0:
        return 0
    fingerprint = bytes.fromhex(stable_digest({
        "counts": list(key[0]), "syndrome_hex": hex(key[1]),
    }))
    return int.from_bytes(fingerprint, "big") >> (256 - bits)


@dataclass(frozen=True, slots=True)
class DecoderShard:
    """Atomic table-key-prefix/probe-interval partition."""

    table_prefix_bits: int
    table_prefix_value: int
    probe_start: int
    probe_stop: int

    def __post_init__(self) -> None:
        _require(type(self.table_prefix_bits) is int
                 and 0 <= self.table_prefix_bits <= 24,
                 "decoder table prefix width must lie in [0,24]")
        _require(type(self.table_prefix_value) is int
                 and 0 <= self.table_prefix_value < (1 << self.table_prefix_bits),
                 "decoder table prefix value is outside its declared width")
        _require(type(self.probe_start) is int and type(self.probe_stop) is int
                 and 0 <= self.probe_start <= self.probe_stop,
                 "decoder probe interval is malformed")

    def to_data(self) -> dict[str, object]:
        return {
            "table_key_fingerprint_prefix": {
                "bits": self.table_prefix_bits,
                "value": self.table_prefix_value,
            },
            "probe_interval": [self.probe_start, self.probe_stop],
        }


@dataclass(frozen=True, slots=True)
class HashDecoderCursor:
    """The precise first-unvisited hash build or probe location."""

    problem_sha256: str
    candidate_sha256: str
    split_sha256: str
    table_sha256: str
    shard_sha256: str
    table_prefix_bits: int
    table_prefix_value: int
    probe_interval: tuple[int, int]
    phase: str
    completed_table_key_prefix: int
    table_collision_offset: int
    probe_ordinal: int
    collision_offset: int
    first_unvisited_table_key: str | None
    schema_version: int = HASH_DECODER_SCHEMA_VERSION

    def __post_init__(self) -> None:
        _require(type(self.schema_version) is int
                 and self.schema_version == HASH_DECODER_SCHEMA_VERSION,
                 "hash decoder cursor schema version changed")
        _require(all(_is_sha256(value) for value in (
            self.problem_sha256, self.candidate_sha256, self.split_sha256,
            self.table_sha256, self.shard_sha256,
        )), "hash decoder cursor contains a malformed digest")
        _require(type(self.probe_interval) is tuple
                 and len(self.probe_interval) == 2
                 and all(type(value) is int for value in self.probe_interval),
                 "hash decoder cursor probe interval is malformed")
        DecoderShard(
            self.table_prefix_bits, self.table_prefix_value,
            self.probe_interval[0], self.probe_interval[1],
        )
        _require(self.phase in {"build", "probe"},
                 "hash decoder cursor has an unknown phase")
        _require(all(type(value) is int and value >= 0 for value in (
            self.completed_table_key_prefix, self.table_collision_offset,
            self.probe_ordinal, self.collision_offset,
        )), "hash decoder cursor offsets must be nonnegative integers")
        _require(self.probe_interval[0] <= self.probe_ordinal <= self.probe_interval[1],
                 "hash decoder probe ordinal is outside its atomic interval")
        _require(self.first_unvisited_table_key is None
                 or type(self.first_unvisited_table_key) is str,
                 "hash decoder first-unvisited table key is malformed")
        if self.phase == "build":
            _require(self.first_unvisited_table_key is not None
                     and self.probe_ordinal == self.probe_interval[0]
                     and self.collision_offset == 0,
                     "hash build cursor mixes build and probe locations")
        else:
            _require(self.first_unvisited_table_key is None
                     and self.table_collision_offset == 0,
                     "hash probe cursor retains an unfinished table key")

    @property
    def cursor_id(self) -> str:
        return stable_digest(self.to_data(include_id=False))

    @property
    def shard(self) -> DecoderShard:
        return DecoderShard(
            self.table_prefix_bits, self.table_prefix_value,
            self.probe_interval[0], self.probe_interval[1],
        )

    @property
    def first_unvisited_location(self) -> dict[str, object]:
        if self.phase == "build":
            return {
                "phase": "build",
                "completed_table_key_prefix": self.completed_table_key_prefix,
                "first_unvisited_table_key": self.first_unvisited_table_key,
                "collision_list_offset": self.table_collision_offset,
            }
        return {
            "phase": "probe",
            "probe_ordinal": self.probe_ordinal,
            "collision_list_offset": self.collision_offset,
        }

    def to_data(self, *, include_id: bool = True) -> dict[str, object]:
        data: dict[str, object] = {
            "schema_version": self.schema_version,
            "kind": "deterministic_hash_decoder_cursor",
            "problem_sha256": self.problem_sha256,
            "candidate_sha256": self.candidate_sha256,
            "split_sha256": self.split_sha256,
            "table_sha256": self.table_sha256,
            "shard_sha256": self.shard_sha256,
            "table_prefix_bits": self.table_prefix_bits,
            "table_prefix_value": self.table_prefix_value,
            "probe_interval": list(self.probe_interval),
            "phase": self.phase,
            "completed_table_key_prefix": self.completed_table_key_prefix,
            "table_collision_offset": self.table_collision_offset,
            "probe_ordinal": self.probe_ordinal,
            "collision_offset": self.collision_offset,
            "first_unvisited_table_key": self.first_unvisited_table_key,
            "first_unvisited_location": self.first_unvisited_location,
        }
        if include_id:
            data["cursor_id"] = self.cursor_id
        return data

    @classmethod
    def from_data(cls, value: object) -> "HashDecoderCursor":
        _require(type(value) is dict, "hash decoder cursor JSON must be an object")
        required = {
            "schema_version", "kind", "problem_sha256", "candidate_sha256",
            "split_sha256", "table_sha256", "shard_sha256",
            "table_prefix_bits", "table_prefix_value", "probe_interval", "phase",
            "completed_table_key_prefix", "table_collision_offset", "probe_ordinal",
            "collision_offset", "first_unvisited_table_key",
            "first_unvisited_location",
        }
        allowed = required | {"cursor_id"}
        _require(set(value) <= allowed and required <= set(value),
                 "hash decoder cursor has missing or extra fields")
        _require(value["kind"] == "deterministic_hash_decoder_cursor",
                 "hash decoder cursor kind changed")
        try:
            cursor = cls(
                value["problem_sha256"], value["candidate_sha256"],
                value["split_sha256"], value["table_sha256"],
                value["shard_sha256"], value["table_prefix_bits"],
                value["table_prefix_value"], tuple(value["probe_interval"]),
                value["phase"], value["completed_table_key_prefix"],
                value["table_collision_offset"], value["probe_ordinal"],
                value["collision_offset"], value["first_unvisited_table_key"],
                value["schema_version"],
            )
        except (TypeError, ValueError) as exc:
            if isinstance(exc, U3CompletionError):
                raise
            raise U3CompletionError("hash decoder cursor fields are malformed") from exc
        _require(value["first_unvisited_location"] == cursor.first_unvisited_location,
                 "hash decoder first-unvisited location changed")
        if "cursor_id" in value:
            _require(value["cursor_id"] == cursor.cursor_id,
                     "hash decoder cursor content digest changed")
        return cursor


@dataclass(frozen=True, slots=True)
class ResidualDecodeOutcome:
    """One exact deterministic hash-table/probe work interval."""

    decoder_kind: str
    candidate_sha256: str
    problem_sha256: str
    split_sha256: str
    table_sha256: str
    shard_sha256: str
    shard: DecoderShard
    residual: int
    target_weight: int
    mathematical_subset_count: int
    full_probe_count: int
    table_key_count: int
    start_cursor: HashDecoderCursor
    end_cursor: HashDecoderCursor | None
    build_entries_visited: int
    probe_locations_visited: int
    hits: tuple[tuple[int, ...], ...]
    independently_replayed_hits: int
    rejection_counts: tuple[tuple[str, int], ...]

    @property
    def completed(self) -> bool:
        """Whether the suffix beginning at ``start_cursor`` was exhausted."""

        return self.end_cursor is None

    @property
    def starts_at_shard(self) -> bool:
        """Whether this interval starts at the atomic shard's first work item."""

        cursor = self.start_cursor
        common_start = (
            cursor.completed_table_key_prefix == 0
            and cursor.table_collision_offset == 0
            and cursor.probe_ordinal == self.shard.probe_start
            and cursor.collision_offset == 0
        )
        if not common_start:
            return False
        if self.table_key_count:
            return cursor.phase == "build" \
                and cursor.first_unvisited_table_key is not None
        return cursor.phase == "probe" \
            and cursor.first_unvisited_table_key is None

    @property
    def completed_atomic_shard(self) -> bool:
        """Whether this one outcome covers its atomic shard from the start."""

        return self.starts_at_shard and self.completed

    @property
    def completed_full_pool(self) -> bool:
        return (self.completed_atomic_shard and self.shard.table_prefix_bits == 0
                and self.shard.probe_start == 0
                and self.shard.probe_stop == self.full_probe_count)

    # Compatibility aliases retained for callers that only displayed the old
    # ranked-combination fields.  They now describe the atomic probe interval;
    # resumability itself is carried only by ``HashDecoderCursor``.
    @property
    def pool_sha256(self) -> str:
        return self.candidate_sha256

    @property
    def total_subsets(self) -> int:
        return self.mathematical_subset_count

    @property
    def interval_start(self) -> int:
        return self.shard.probe_start

    @property
    def interval_stop(self) -> int:
        if self.end_cursor is None:
            return self.shard.probe_stop
        if self.end_cursor.phase == "probe":
            return self.end_cursor.probe_ordinal
        return self.shard.probe_start

    @property
    def work_visited(self) -> int:
        return self.build_entries_visited + self.probe_locations_visited

    def to_data(self) -> dict[str, object]:
        return {
            "schema_version": HASH_DECODER_SCHEMA_VERSION,
            "kind": "canonical_bounded_hash_residual_decode",
            "decoder_kind": self.decoder_kind,
            "candidate_sha256": self.candidate_sha256,
            "problem_sha256": self.problem_sha256,
            "split_sha256": self.split_sha256,
            "table_sha256": self.table_sha256,
            "shard_sha256": self.shard_sha256,
            "residual_hex": hex(self.residual),
            "target_weight": self.target_weight,
            "mathematical_subset_count": self.mathematical_subset_count,
            "full_probe_count": self.full_probe_count,
            "table_key_count": self.table_key_count,
            "atomic_shard": self.shard.to_data(),
            "work_interval": {
                "start_cursor": self.start_cursor.to_data(),
                "end_cursor": None if self.end_cursor is None else self.end_cursor.to_data(),
                "build_entries_visited": self.build_entries_visited,
                "probe_locations_visited": self.probe_locations_visited,
            },
            "hits": [list(hit) for hit in self.hits],
            "independently_replayed_hits": self.independently_replayed_hits,
            "rejection_counts": dict(self.rejection_counts),
            "exact_unvisited_frontier": (
                None if self.end_cursor is None
                else self.end_cursor.first_unvisited_location
            ),
            "starts_at_atomic_shard": self.starts_at_shard,
            "completed_remaining_suffix_from_start_cursor": self.completed,
            "completed_atomic_shard": self.completed_atomic_shard,
            "completed_full_pool": self.completed_full_pool,
            "exclusion_scope": (
                "this complete exact table-prefix/probe-interval shard"
                if self.completed_atomic_shard else
                "only work consumed after the recorded start cursor; "
                "atomic-shard completion is not claimed"
            ),
        }


def _typed_replay_lookup(
    problem: TypedFringeProblem,
) -> dict[int, tuple[int, int, int]]:
    lookup: dict[int, tuple[int, int, int]] = {}
    for domain in problem.domains:
        for index, syndrome, cells in zip(
            domain.candidate_indices, domain.syndrome_masks, domain.cell_masks
        ):
            lookup[index] = (domain.bucket, syndrome, cells)
    return lookup


def _typed_rejection(
    problem: TypedFringeProblem,
    hit: tuple[int, ...],
    lookup: Mapping[int, tuple[int, int, int]],
    forbidden: frozenset[int],
) -> str | None:
    if hit != tuple(sorted(set(hit))):
        return "distinctness_or_canonical_order"
    if any(index in forbidden for index in hit):
        return "selected_candidate_reused"
    if any(index not in lookup for index in hit):
        return "outside_typed_active_domains"
    counts = [0, 0, 0]
    syndrome = 0
    for index in hit:
        bucket, mask, _ = lookup[index]
        counts[bucket] += 1
        syndrome ^= mask
    if tuple(counts) != problem.remaining_quotas:
        return "typed_bucket_quota"
    if syndrome != problem.residual:
        return "independent_residual_rexor"
    if problem.cap_state is not None:
        multiplicities = list(problem.cap_state.multiplicities)
        for index in hit:
            value = lookup[index][2]
            while value:
                bit = value & -value
                cell = bit.bit_length() - 1
                multiplicities[cell] += 1
                if multiplicities[cell] > problem.cap_state.caps[cell]:
                    return "cell_cap_compatibility"
                value ^= bit
    return None


def verify_typed_fringe_hit(
    problem: TypedFringeProblem, hit: Sequence[int]
) -> tuple[int, ...]:
    """Independently replay domain membership, quotas, XOR, and cell caps."""

    _require(type(hit) in (tuple, list), "typed fringe hit must be a sequence")
    canonical = tuple(hit)
    rejection = _typed_rejection(
        problem, canonical, _typed_replay_lookup(problem),
        frozenset(problem.forbidden_indices),
    )
    _require(rejection is None,
             f"typed fringe hit failed independent replay: {rejection}")
    return canonical


def _flat_rejection(
    prepared: _PreparedHashDecode,
    hit: tuple[int, ...],
    lookup: Mapping[int, int],
    cell_lookup: Mapping[int, int],
) -> str | None:
    if hit != tuple(sorted(set(hit))) or len(hit) != prepared.target_weight:
        return "distinctness_or_weight"
    if any(index not in lookup for index in hit):
        return "outside_candidate_domain"
    if _xor_subset(hit, lookup) != prepared.residual:
        return "independent_residual_rexor"
    if prepared.flat_cap_state is not None:
        multiplicities = list(prepared.flat_cap_state.multiplicities)
        for index in hit:
            value = cell_lookup[index]
            while value:
                bit = value & -value
                cell = bit.bit_length() - 1
                multiplicities[cell] += 1
                if multiplicities[cell] > prepared.flat_cap_state.caps[cell]:
                    return "cell_cap_compatibility"
                value ^= bit
    return None


def _shard_digest(
    prepared: _PreparedHashDecode, table_sha256: str, shard: DecoderShard
) -> str:
    return stable_digest({
        "kind": "atomic_hash_decoder_shard",
        "problem_sha256": prepared.problem_sha256,
        "split_sha256": prepared.split_sha256,
        "table_sha256": table_sha256,
        **shard.to_data(),
    })


def _cursor_at(
    prepared: _PreparedHashDecode,
    table_sha256: str,
    shard: DecoderShard,
    shard_sha256: str,
    shard_keys: tuple[tuple[tuple[int, ...], int], ...],
    *,
    phase: str,
    table_key_ordinal: int,
    table_collision_offset: int,
    probe_ordinal: int,
    collision_offset: int,
) -> HashDecoderCursor:
    first_key = (
        _key_label(shard_keys[table_key_ordinal])
        if phase == "build" and table_key_ordinal < len(shard_keys) else None
    )
    return HashDecoderCursor(
        prepared.problem_sha256, prepared.candidate_sha256,
        prepared.split_sha256, table_sha256, shard_sha256,
        shard.table_prefix_bits, shard.table_prefix_value,
        (shard.probe_start, shard.probe_stop), phase,
        table_key_ordinal, table_collision_offset, probe_ordinal,
        collision_offset, first_key,
    )


def _decode_prepared(
    prepared: _PreparedHashDecode,
    work_bound: int,
    *,
    cursor: HashDecoderCursor | None,
    shard: DecoderShard | None,
) -> ResidualDecodeOutcome:
    _strict_bound(work_bound, "residual work bound", maximum=MAX_WORK_BOUND)
    full_probe_count = len(prepared.probe_records)
    if cursor is not None:
        _require(type(cursor) is HashDecoderCursor,
                 "hash decoder resume requires HashDecoderCursor")
        if shard is None:
            shard = cursor.shard
    if shard is None:
        shard = DecoderShard(0, 0, 0, full_probe_count)
    _require(type(shard) is DecoderShard and shard.probe_stop <= full_probe_count,
             "decoder shard probe interval exceeds the canonical probe list")
    keys, table, table_sha = _canonical_table(
        prepared, shard.table_prefix_bits, shard.table_prefix_value,
    )
    shard_sha = _shard_digest(prepared, table_sha, shard)
    shard_keys = keys
    if cursor is None:
        phase = "build" if shard_keys else "probe"
        table_key_ordinal = 0
        table_collision_offset = 0
        probe_ordinal = shard.probe_start
        collision_offset = 0
        start = _cursor_at(
            prepared, table_sha, shard, shard_sha, shard_keys,
            phase=phase, table_key_ordinal=table_key_ordinal,
            table_collision_offset=table_collision_offset,
            probe_ordinal=probe_ordinal, collision_offset=collision_offset,
        )
    else:
        expected = (
            prepared.problem_sha256, prepared.candidate_sha256,
            prepared.split_sha256, table_sha, shard_sha,
        )
        actual = (
            cursor.problem_sha256, cursor.candidate_sha256,
            cursor.split_sha256, cursor.table_sha256, cursor.shard_sha256,
        )
        _require(actual == expected,
                 "hash decoder cursor belongs to a different problem/split/table/shard")
        phase = cursor.phase
        table_key_ordinal = cursor.completed_table_key_prefix
        table_collision_offset = cursor.table_collision_offset
        probe_ordinal = cursor.probe_ordinal
        collision_offset = cursor.collision_offset
        _require(table_key_ordinal <= len(shard_keys),
                 "hash decoder completed table-key prefix exceeds its shard")
        if phase == "build":
            _require(table_key_ordinal < len(shard_keys)
                     and cursor.first_unvisited_table_key
                     == _key_label(shard_keys[table_key_ordinal])
                     and table_collision_offset
                     < len(table[shard_keys[table_key_ordinal]]),
                     "hash decoder build cursor is not its exact first-unvisited entry")
        else:
            _require(table_key_ordinal == len(shard_keys)
                     and shard.probe_start <= probe_ordinal < shard.probe_stop,
                     "hash decoder probe cursor does not follow a complete table")
            probe = prepared.probe_records[probe_ordinal]
            needed = tuple(target - used for target, used
                           in zip(prepared.target_counts, probe.counts))
            lookup_key = (needed, prepared.residual ^ probe.syndrome)
            collisions = (
                table.get(lookup_key, ())
                if min(needed, default=0) >= 0
                and _key_prefix(lookup_key, shard.table_prefix_bits)
                == shard.table_prefix_value else ()
            )
            _require(collision_offset < max(1, len(collisions)),
                     "hash decoder collision offset exceeds its exact probe location")
        start = cursor

    work = 0
    build_work = 0
    probe_work = 0
    hits: list[tuple[int, ...]] = []
    hit_set: set[tuple[int, ...]] = set()
    rejections = {
        "same_domain_distinctness_or_order": 0,
        "typed_quota_domain_xor_or_cap_replay": 0,
        "flat_domain_xor_or_cap_replay": 0,
    }
    replayed = 0
    typed_lookup: Mapping[int, tuple[int, int, int]] = {}
    typed_forbidden: frozenset[int] = frozenset()
    if prepared.typed_problem is not None:
        typed_lookup = _typed_replay_lookup(prepared.typed_problem)
        typed_forbidden = frozenset(prepared.typed_problem.forbidden_indices)
    flat_lookup = dict(prepared.flat_lookup)
    flat_cell_lookup = dict(prepared.flat_cell_lookup)

    while True:
        if phase == "build":
            if table_key_ordinal >= len(shard_keys):
                phase = "probe"
                table_collision_offset = 0
                continue
            if work >= work_bound:
                break
            collision_list = table[shard_keys[table_key_ordinal]]
            table_collision_offset += 1
            build_work += 1
            work += 1
            if table_collision_offset == len(collision_list):
                table_key_ordinal += 1
                table_collision_offset = 0
            continue

        if probe_ordinal >= shard.probe_stop:
            break
        if work >= work_bound:
            break
        probe = prepared.probe_records[probe_ordinal]
        needed = tuple(target - used for target, used
                       in zip(prepared.target_counts, probe.counts))
        lookup_key = (needed, prepared.residual ^ probe.syndrome)
        collision_list = (
            table.get(lookup_key, ())
            if min(needed, default=0) >= 0
            and _key_prefix(lookup_key, shard.table_prefix_bits)
            == shard.table_prefix_value else ()
        )
        span = max(1, len(collision_list))
        if collision_list:
            left = collision_list[collision_offset]
            if (prepared.canonical_order_rule
                    == "same_domain_probe_j_strictly_greater_than_table_i"
                    and probe.indices[0] <= left.indices[0]):
                rejections["same_domain_distinctness_or_order"] += 1
            else:
                hit = tuple(sorted(left.indices + probe.indices))
                if prepared.typed_problem is not None:
                    rejection = _typed_rejection(
                        prepared.typed_problem, hit,
                        typed_lookup, typed_forbidden,
                    )
                    if rejection is not None:
                        rejections["typed_quota_domain_xor_or_cap_replay"] += 1
                    else:
                        _require(hit not in hit_set,
                                 "hash decoder generated one typed hit twice")
                        hit_set.add(hit)
                        hits.append(hit)
                        replayed += 1
                else:
                    rejection = _flat_rejection(
                        prepared, hit, flat_lookup, flat_cell_lookup,
                    )
                    if rejection is not None:
                        rejections["flat_domain_xor_or_cap_replay"] += 1
                    else:
                        _require(hit not in hit_set,
                                 "hash decoder generated one flat hit twice")
                        hit_set.add(hit)
                        hits.append(hit)
                        replayed += 1
        collision_offset += 1
        probe_work += 1
        work += 1
        if collision_offset == span:
            probe_ordinal += 1
            collision_offset = 0

    if phase == "build" and table_key_ordinal >= len(shard_keys):
        phase = "probe"
        table_collision_offset = 0
    end = None
    if not (phase == "probe" and probe_ordinal >= shard.probe_stop):
        end = _cursor_at(
            prepared, table_sha, shard, shard_sha, shard_keys,
            phase=phase, table_key_ordinal=table_key_ordinal,
            table_collision_offset=table_collision_offset,
            probe_ordinal=probe_ordinal, collision_offset=collision_offset,
        )
    return ResidualDecodeOutcome(
        prepared.kind, prepared.candidate_sha256, prepared.problem_sha256,
        prepared.split_sha256, table_sha, shard_sha, shard,
        prepared.residual, prepared.target_weight,
        prepared.mathematical_subset_count, full_probe_count, len(shard_keys),
        start, end, build_work, probe_work, tuple(hits), replayed,
        tuple(sorted(rejections.items())),
    )


def decode_typed_fringe(
    problem: TypedFringeProblem,
    work_bound: int,
    *,
    cursor: HashDecoderCursor | None = None,
    shard: DecoderShard | None = None,
) -> ResidualDecodeOutcome:
    """Decode an exact typed zero/one/two-column residual by hash lookup."""

    return _decode_prepared(
        _prepare_typed(problem), work_bound, cursor=cursor, shard=shard
    )


def decode_residual(
    candidate_indices: Sequence[int],
    candidate_masks: Sequence[int],
    residual: int,
    target_weight: int,
    work_bound: int,
    *,
    start_ordinal: int = 0,
    cursor: HashDecoderCursor | None = None,
    shard: DecoderShard | None = None,
    candidate_cell_masks: Sequence[int] | None = None,
    cap_state: CellCapState | None = None,
) -> ResidualDecodeOutcome:
    """Dimension-independent deterministic hash/MITM residual decoder.

    Weights zero, one, and two use the same linear typed-fringe backend used by
    live U3 handoff.  Larger weights use a canonical middle split.  The legacy
    ``start_ordinal`` parameter is retained for source compatibility but now
    names a coarse probe-list interval start, not a ranked-combination
    ordinal.  Exact resumes must pass the returned :class:`HashDecoderCursor`.
    """

    indices, masks = _canonical_pool(candidate_indices, candidate_masks)
    if candidate_cell_masks is None:
        cell_masks = masks
    else:
        cell_indices, cell_masks = _canonical_pool(
            candidate_indices, candidate_cell_masks
        )
        _require(cell_indices == indices,
                 "cell-mask replay pool changed the candidate order")
    _require(type(residual) is int and residual >= 0,
             "residual must be a nonnegative exact integer")
    _require(type(target_weight) is int and 0 <= target_weight <= len(indices),
             "target weight is outside the candidate pool")
    _require(cap_state is None or type(cap_state) is CellCapState,
             "residual decoder cap state has the wrong concrete type")
    if cap_state is not None:
        _require(all(mask >> len(cap_state.caps) == 0 for mask in cell_masks),
                 "residual decoder cell mask exceeds its cap space")
    _require(type(start_ordinal) is int and start_ordinal >= 0,
             "residual probe start must be a nonnegative exact integer")
    _require(not (cursor is not None and start_ordinal),
             "use either a hash cursor or a legacy probe start, not both")
    _require(not (shard is not None and start_ordinal),
             "use either an explicit decoder shard or a legacy probe start, not both")
    prepared = _prepare_flat(
        indices, masks, cell_masks, residual, target_weight, cap_state
    )
    if shard is None and start_ordinal:
        _require(start_ordinal <= len(prepared.probe_records),
                 "residual probe start exceeds the canonical probe list")
        shard = DecoderShard(0, 0, start_ordinal, len(prepared.probe_records))
    return _decode_prepared(
        prepared, work_bound, cursor=cursor, shard=shard
    )


def concatenate_decoder_intervals(
    outcomes: Sequence[ResidualDecodeOutcome], *, require_full: bool = False
) -> tuple[tuple[int, ...], ...]:
    """Validate and concatenate completed disjoint atomic shards.

    For each fixed table-key prefix, probe intervals must meet exactly.  When
    ``require_full`` is true, every prefix of the common width and the entire
    probe interval must be present.  Duplicate hits are rejected rather than
    silently deduplicated.
    """

    _require(type(outcomes) in (tuple, list) and outcomes,
             "decoder interval concatenation requires at least one outcome")
    _require(all(type(outcome) is ResidualDecodeOutcome for outcome in outcomes),
             "decoder interval concatenation requires decoder outcomes")
    first = outcomes[0]
    binding = (first.problem_sha256, first.candidate_sha256,
               first.split_sha256, first.table_sha256, first.full_probe_count)
    _require(all(outcome.completed_atomic_shard
                 and (outcome.problem_sha256, outcome.candidate_sha256,
                      outcome.split_sha256, outcome.table_sha256,
                      outcome.full_probe_count) == binding
                 for outcome in outcomes),
             "decoder shards are incomplete or bind different problems")
    widths = {outcome.shard.table_prefix_bits for outcome in outcomes}
    _require(len(widths) == 1,
             "decoder interval concatenation requires a common prefix width")
    width = next(iter(widths))
    grouped: dict[int, list[tuple[int, int]]] = defaultdict(list)
    all_hits: list[tuple[int, ...]] = []
    shard_coordinates = tuple(
        (outcome.shard.table_prefix_value,
         outcome.shard.probe_start, outcome.shard.probe_stop)
        for outcome in outcomes
    )
    _require(len(shard_coordinates) == len(set(shard_coordinates)),
             "decoder concatenation contains a duplicate atomic shard")
    for outcome in outcomes:
        grouped[outcome.shard.table_prefix_value].append(
            (outcome.shard.probe_start, outcome.shard.probe_stop)
        )
        all_hits.extend(outcome.hits)
    for intervals in grouped.values():
        ordered = sorted(intervals)
        if first.full_probe_count:
            _require(all(start < stop for start, stop in ordered),
                     "decoder concatenation contains an empty redundant interval")
        for previous, following in zip(ordered, ordered[1:]):
            _require(previous[1] == following[0],
                     "decoder probe intervals contain a gap or overlap")
        if require_full:
            _require(ordered[0][0] == 0 and ordered[-1][1] == first.full_probe_count,
                     "decoder probe intervals do not cover the full probe list")
    if require_full:
        _require(len(grouped) == 1 << width,
                 "decoder table-key prefix partition is incomplete")
    _require(len(all_hits) == len(set(all_hits)),
             "decoder interval concatenation produced a duplicate hit")
    return tuple(sorted(all_hits))


@dataclass(frozen=True, slots=True)
class FringeOwnershipDecision:
    remaining_weight: int
    owner: str
    dfs_may_branch: bool
    threshold: int = FRINGE_WEIGHT_THRESHOLD


def completion_backend_owner(state: PartialBranchState) -> FringeOwnershipDecision:
    """Return the mandatory backend owner before a live search makes a child."""

    _require(type(state) is PartialBranchState,
             "fringe ownership requires an exact partial branch state")
    owned = state.remaining_weight <= FRINGE_WEIGHT_THRESHOLD
    return FringeOwnershipDecision(
        state.remaining_weight,
        "typed_hash_fringe_decoder" if owned else "structural_completion_search",
        not owned,
    )


def _mask_fits_cap(mask: int, state: CellCapState) -> bool:
    value = mask
    while value:
        bit = value & -value
        cell = bit.bit_length() - 1
        if state.multiplicities[cell] + 1 > state.caps[cell]:
            return False
        value ^= bit
    return True


def branch_fringe_problem(
    compiler: QGoalZeroCompiler, state: PartialBranchState
) -> TypedFringeProblem:
    """Project one live q_goal=0 state to its exact typed active fringe."""

    _require(type(compiler) is QGoalZeroCompiler,
             "branch fringe handoff requires QGoalZeroCompiler")
    compiler.validate_state(state)
    decision = completion_backend_owner(state)
    _require(not decision.dfs_may_branch,
             "structural search still owns states above the fringe threshold")
    quotas = (state.remaining_z, state.remaining_u, state.remaining_s)
    multiplicities = [0] * 729
    for cell, count in state.multiplicities:
        multiplicities[cell] = count
    cap_state = None
    if compiler.spec.mode in {"clean-complete", "clean-signable"}:
        caps = tuple(1 if (compiler.goal >> cell) & 1 else 2 for cell in range(729))
        cap_state = CellCapState(tuple(multiplicities), caps)
    selected = set(state.selected)
    goal_ordinal = {
        coordinate: ordinal
        for ordinal, coordinate in enumerate(compiler.goal_coordinates)
    }
    by_bucket: list[list[tuple[int, int]]] = [[], [], []]
    for candidate in compiler.candidate_indices:
        if candidate in selected:
            continue
        mask = compiler.masks[candidate]
        goal_part = mask & compiler.goal
        bucket = pop(goal_part)
        if bucket > 2 or quotas[bucket] == 0:
            continue
        if bucket:
            ordinal_bits = 0
            value = goal_part
            while value:
                bit = value & -value
                ordinal_bits |= 1 << goal_ordinal[bit.bit_length() - 1]
                value ^= bit
            if ordinal_bits & state.uncovered_goals != ordinal_bits:
                continue
        elif not state.uncovered_goals and candidate <= state.last_zero_index:
            continue
        if cap_state is not None and not _mask_fits_cap(mask, cap_state):
            continue
        by_bucket[bucket].append((candidate, mask))
    domains = tuple(
        TypedActiveDomain(
            bucket,
            tuple(candidate for candidate, _ in values),
            tuple(mask for _, mask in values),
            tuple(mask for _, mask in values),
        )
        for bucket, values in enumerate(by_bucket)
        if values or quotas[bucket]
    )
    return TypedFringeProblem(
        domains, quotas, state.residual, compiler.goal,
        tuple(sorted(selected)), cap_state,
    )


def replay_branch_fringe_hit(
    compiler: QGoalZeroCompiler,
    state: PartialBranchState,
    problem: TypedFringeProblem,
    hit: Sequence[int],
) -> tuple[int, ...]:
    """Independently replay a fringe subset through the structural compiler."""

    verified = verify_typed_fringe_hit(problem, hit)
    remaining = set(verified)
    replay = state
    while remaining:
        legal = tuple(candidate for candidate in compiler.choices(replay)
                      if candidate in remaining)
        _require(legal, "decoder hit has no canonical structural replay order")
        candidate = legal[0]
        replay = compiler.apply(replay, candidate)
        remaining.remove(candidate)
    _require(replay.terminal and replay.residual == 0,
             "decoder hit did not replay to a terminal branch state")
    if compiler.spec.mode in {"clean-complete", "clean-signable"}:
        _require(not _has_clean_overflow(replay),
                 "decoder hit violates a clean cell cap after replay")
    return _verify_dictionary_hit(compiler, replay.selected)


@dataclass(frozen=True, slots=True)
class BranchFringeOutcome:
    ownership: FringeOwnershipDecision
    problem: TypedFringeProblem
    decoder: ResidualDecodeOutcome
    terminal_hits: tuple[tuple[int, ...], ...]


def decode_branch_fringe(
    compiler: QGoalZeroCompiler,
    state: PartialBranchState,
    work_bound: int,
    *,
    cursor: HashDecoderCursor | None = None,
    shard: DecoderShard | None = None,
) -> BranchFringeOutcome:
    """Execute the mandatory live-search handoff for a <=2-column state."""

    ownership = completion_backend_owner(state)
    _require(not ownership.dfs_may_branch,
             "branch fringe decoder cannot take ownership above its threshold")
    problem = branch_fringe_problem(compiler, state)
    decoded = decode_typed_fringe(
        problem, work_bound, cursor=cursor, shard=shard
    )
    terminal = tuple(
        replay_branch_fringe_hit(compiler, state, problem, hit)
        for hit in decoded.hits
    )
    return BranchFringeOutcome(ownership, problem, decoded, terminal)


__all__ = [
    "COMPLETION_SCHEMA_VERSION",
    "HASH_DECODER_SCHEMA_VERSION",
    "FRINGE_WEIGHT_THRESHOLD",
    "BoundedSearchOutcome",
    "BranchFringeOutcome",
    "CellCapState",
    "DecoderShard",
    "FringeOwnershipDecision",
    "HashDecoderCursor",
    "ResidualDecodeOutcome",
    "SearchCursor",
    "TypedActiveDomain",
    "TypedFringeProblem",
    "U3CompletionError",
    "bounded_q_goal_zero_search",
    "branch_fringe_problem",
    "completion_backend_owner",
    "concatenate_decoder_intervals",
    "decode_branch_fringe",
    "decode_residual",
    "decode_typed_fringe",
    "replay_branch_fringe_hit",
    "verify_typed_fringe_hit",
]
