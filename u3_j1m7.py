"""Exact one-buffer support solver for Plan 10's ``J.1m_7`` family.

The six one-port nonlinear terms are enumerated by :mod:`u3_j1m6`.  This
module joins only the retained residual bands 8, 10, and 12 to one literal
seed-boundary-zero nonlinear term on an unused goal, then solves the six
remaining flexible domains.  Full masks and concrete columns are retained
throughout; subset indexing changes work, never the mathematical ledger.

Half-open six-core ordinal intervals remain the unit of coverage.  A six-core
ordinal is also the atomic join unit: if an operational cap fires while its
buffers or flexible completions are being processed, none of that core's
provisional counters are committed and its ordinal is the replay frontier.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations
from time import monotonic
from types import MappingProxyType
from typing import Iterable, Mapping, Sequence

from u3_anchor import AnchoredRoot, anchored_roots, fixed_anchor
from u3_branch import stable_digest
from u3_compiler import compile_columns, raw_dictionary
from u3_j1m6 import (
    FlexibleDomain,
    FlexibleSolveResult,
    J1M6Core,
    J1M6Problem,
    J1M6Shard,
    SixPortResidualResult,
    core_at,
    make_shard as make_six_core_shard,
    problem_from_root as six_core_problem_from_root,
    replay_flexible_witness,
    solve_flexible,
    transversal_count,
    traverse_six_port_cores,
)
from u3_j1m7_buffers import (
    RootBufferCatalog,
    SeedBoundaryZeroBuffer,
    root_buffer_catalog,
)
from u3_margin_core import root_port_spectrum, widened_margin_domains


J1M7_SCHEMA_VERSION = 1
RESIDUAL_THRESHOLD = 12
NEAR_RESIDUAL_WEIGHTS = (8, 10, 12)
BUFFERED_RESIDUAL_WEIGHTS = (1, 3, 5)
JOIN_METHODS = ("direct", "indexed")


class J1M7Error(ValueError):
    """A one-buffer problem, join, shard, frontier, or witness is invalid."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise J1M7Error(message)


def _is_digest(value: object) -> bool:
    return (type(value) is str and len(value) == 64
            and all(character in "0123456789abcdef" for character in value))


def _mask_cells(mask: int) -> tuple[int, ...]:
    _require(type(mask) is int and mask >= 0, "cell mask is malformed")
    output = []
    value = mask
    while value:
        bit = value & -value
        output.append(bit.bit_length() - 1)
        value ^= bit
    return tuple(output)


def _bits(cells: Iterable[int]) -> int:
    output = 0
    for cell in cells:
        _require(type(cell) is int and 0 <= cell < 729,
                 "cell label is outside the U3 chart")
        output |= 1 << cell
    return output


def _xor_masks(masks: Iterable[int]) -> int:
    output = 0
    for mask in masks:
        output ^= mask
    return output


@dataclass(frozen=True, slots=True)
class J1M7Problem:
    """One canonical anchored root with both port and zero-buffer literals."""

    core_problem: J1M6Problem
    buffer_catalog: RootBufferCatalog

    def __post_init__(self) -> None:
        _require(type(self.core_problem) is J1M6Problem
                 and type(self.buffer_catalog) is RootBufferCatalog,
                 "J.1m7 problem inputs are untyped")
        core = self.core_problem
        catalog = self.buffer_catalog
        _require(core.root_ordinal == catalog.root_ordinal
                 and core.unmatched_goals == catalog.unmatched_goals
                 and _mask_cells(core.boundary_mask) == catalog.boundary_cells,
                 "J.1m7 core and buffer compilers describe different roots")

    @property
    def root_ordinal(self) -> int:
        return self.core_problem.root_ordinal

    @property
    def root_sha256(self) -> str:
        return self.core_problem.root_sha256

    @property
    def problem_sha256(self) -> str:
        return stable_digest({
            "schema": "u3_j1m7_problem_v1",
            "schema_version": J1M7_SCHEMA_VERSION,
            "root_ordinal": self.root_ordinal,
            "root_sha256": self.root_sha256,
            "six_core_problem_sha256": self.core_problem.problem_sha256,
            "buffer_catalog_sha256": self.buffer_catalog.literal_catalog_sha256,
            "residual_threshold": RESIDUAL_THRESHOLD,
            "accepted_residual_weights": list(NEAR_RESIDUAL_WEIGHTS),
        })


@lru_cache(maxsize=128)
def _problem_from_ordinal(root_ordinal: int) -> J1M7Problem:
    roots = anchored_roots()
    _require(type(root_ordinal) is int and 0 <= root_ordinal < len(roots),
             "J.1m7 root ordinal is out of range")
    root = roots[root_ordinal]
    return J1M7Problem(
        six_core_problem_from_root(root),
        root_buffer_catalog(root),
    )


def problem_from_root(root_or_ordinal: AnchoredRoot | int) -> J1M7Problem:
    """Compile one canonical root, rejecting a forged root record."""

    if type(root_or_ordinal) is int:
        return _problem_from_ordinal(root_or_ordinal)
    _require(type(root_or_ordinal) is AnchoredRoot,
             "J.1m7 compiler requires an anchored root or ordinal")
    canonical = anchored_roots()[root_or_ordinal.ordinal]
    _require(canonical == root_or_ordinal,
             "J.1m7 compiler rejected a forged anchored root")
    return _problem_from_ordinal(root_or_ordinal.ordinal)


compile_j1m7_problem = problem_from_root


def required_buffer_overlap(
    six_core_residual_weight: int, buffer_mask_size: int
) -> int | None:
    """Return the cardinality overlap floor before pinned-domain matching."""

    _require(type(six_core_residual_weight) is int
             and type(buffer_mask_size) is int,
             "overlap-table coordinates must be integers")
    return {
        (8, 3): 3,
        (8, 7): 5,
        (10, 7): 6,
        (12, 7): 7,
    }.get((six_core_residual_weight, buffer_mask_size))


def overlap_gate(residual_mask: int, buffer_mask: int) -> bool:
    """Apply the literal 8/10/12 by 3/7 overlap table to two full masks."""

    _require(type(residual_mask) is int and residual_mask >= 0
             and type(buffer_mask) is int and buffer_mask >= 0,
             "overlap gate received malformed masks")
    floor = required_buffer_overlap(
        residual_mask.bit_count(), buffer_mask.bit_count()
    )
    if floor is None:
        return False
    accepted = (residual_mask & buffer_mask).bit_count() >= floor
    if accepted:
        _require((residual_mask ^ buffer_mask).bit_count()
                 in BUFFERED_RESIDUAL_WEIGHTS,
                 "overlap table admitted a residual outside 1/3/5")
    return accepted


def _validate_core(problem: J1M7Problem, core: J1M6Core) -> None:
    _require(type(core) is J1M6Core
             and core.problem_sha256 == problem.core_problem.problem_sha256
             and core.root_ordinal == problem.root_ordinal,
             "six-port core belongs to another J.1m7 problem")
    _require(core.rho_mask.bit_count() in NEAR_RESIDUAL_WEIGHTS,
             "J.1m7 join requires a residual of weight 8, 10, or 12")
    # Unranking is an independent, literal membership and ordering check.
    _require(core_at(problem.core_problem, core.ordinal) == core,
             "six-port core differs from its canonical ordinal")


def _validate_buffer(
    problem: J1M7Problem,
    core: J1M6Core,
    buffer: SeedBoundaryZeroBuffer,
) -> None:
    _require(type(buffer) is SeedBoundaryZeroBuffer
             and buffer.root_ordinal == problem.root_ordinal,
             "buffer belongs to another J.1m7 root")
    domain = next((domain for domain in problem.buffer_catalog.domains
                   if domain.goal == buffer.goal), None)
    _require(domain is not None and buffer in domain.buffers,
             "buffer is absent from the literal root catalog")
    _require(buffer.goal not in core.goals,
             "buffer reuses a nonlinear core goal")


def _remaining_flexible_domains(
    problem: J1M7Problem,
    core: J1M6Core,
    buffer: SeedBoundaryZeroBuffer,
) -> tuple[FlexibleDomain, ...]:
    used = set(core.goals) | {buffer.goal}
    domains = tuple(domain for domain in problem.core_problem.flexible_domains
                    if domain.goal not in used)
    _require(len(domains) == 6 and len(used) == 7,
             "J.1m7 did not leave exactly six flexible goal domains")
    return domains


def direct_overlap_buffers(
    problem: J1M7Problem, core: J1M6Core
) -> tuple[SeedBoundaryZeroBuffer, ...]:
    """Literal baseline: scan every unused-goal buffer and apply full masks."""

    _validate_core(problem, core)
    return tuple(buffer for buffer in
                 problem.buffer_catalog.compatible_buffers(core.goals)
                 if overlap_gate(core.rho_mask, buffer.junk_mask))


@dataclass(frozen=True, slots=True)
class _BufferSubsetIndex:
    """Root-independent nonlinear-mask index keyed by literal subsets."""

    tables: Mapping[tuple[int, int], Mapping[int, tuple[int, ...]]]

    def mapping(self, size: int, overlap: int) -> Mapping[int, tuple[int, ...]]:
        return self.tables.get((size, overlap), MappingProxyType({}))


@lru_cache(maxsize=1)
def _subset_index() -> _BufferSubsetIndex:
    """Index the 10,138 global nonlinear literals once for every root."""

    requested = ((3, 3), (7, 5), (7, 6), (7, 7))
    tables: dict[tuple[int, int], dict[int, list[int]]] = {
        key: defaultdict(list) for key in requested
    }
    seen_columns: set[int] = set()
    for domain in widened_margin_domains().values():
        for choice in domain.nonlinear_choices:
            _require(choice.column not in seen_columns,
                     "global nonlinear subset index repeats a column")
            seen_columns.add(choice.column)
            size = len(choice.junk_cells)
            for expected_size, overlap in requested:
                if size != expected_size:
                    continue
                for cells in combinations(choice.junk_cells, overlap):
                    tables[(expected_size, overlap)][_bits(cells)].append(
                        choice.column
                    )
    _require(len(seen_columns) == 10_138,
             "global nonlinear subset index lost literal columns")
    frozen = {}
    for size, overlap in requested:
        frozen[(size, overlap)] = MappingProxyType({
            mask: tuple(columns) for mask, columns in
            sorted(tables[(size, overlap)].items())
        })
    return _BufferSubsetIndex(MappingProxyType(frozen))


@lru_cache(maxsize=16)
def _zero_buffer_by_column(
    root_ordinal: int, catalog_sha256: str
) -> dict[int, SeedBoundaryZeroBuffer]:
    catalog = root_buffer_catalog(root_ordinal)
    _require(catalog.literal_catalog_sha256 == catalog_sha256,
             "zero-buffer lookup was requested for a foreign catalog")
    return {buffer.column: buffer for buffer in catalog.buffers}


def indexed_overlap_buffers(
    problem: J1M7Problem, core: J1M6Core
) -> tuple[SeedBoundaryZeroBuffer, ...]:
    """Return the same literal pairs via exact subset/near-subset lookup."""

    _validate_core(problem, core)
    index = _subset_index()
    by_column = _zero_buffer_by_column(
        problem.root_ordinal, problem.buffer_catalog.literal_catalog_sha256
    )
    weight = core.rho_mask.bit_count()
    specs = ((3, 3), (7, 5)) if weight == 8 else (
        ((7, 6),) if weight == 10 else ((7, 7),)
    )
    used = set(core.goals)
    candidates: dict[int, SeedBoundaryZeroBuffer] = {}
    residual_cells = _mask_cells(core.rho_mask)
    for size, minimum in specs:
        table = index.mapping(size, minimum)
        for cells in combinations(residual_cells, minimum):
            for column in table.get(_bits(cells), ()):
                buffer = by_column.get(column)
                if buffer is not None and buffer.goal not in used:
                    candidates[buffer.column] = buffer
    output = tuple(sorted(candidates.values(),
                          key=lambda buffer: (buffer.goal, buffer.column)))
    _require(all(overlap_gate(core.rho_mask, buffer.junk_mask)
                 for buffer in output),
             "subset index emitted a false overlap candidate")
    return output


def direct_logical_pair_count(problem: J1M7Problem) -> int:
    """Count every six-core/unused-buffer pair without enumerating cores."""

    _require(type(problem) is J1M7Problem,
             "logical pair counter requires a J.1m7 problem")
    goal_bit = {goal: 1 << ordinal for ordinal, goal in
                enumerate(problem.core_problem.unmatched_goals)}
    states: dict[int, int] = {0: 1}
    for domain in problem.core_problem.port_domains:
        output: dict[int, int] = defaultdict(int)
        for used, count in states.items():
            for option in domain.options:
                bit = goal_bit[option.goal]
                if not (used & bit):
                    output[used | bit] += count
        states = output
    widths = {domain.goal: domain.zero_count
              for domain in problem.buffer_catalog.domains}
    return sum(count * sum(widths[goal] for goal, bit in goal_bit.items()
                           if not (used & bit))
               for used, count in states.items())


def projected_logical_pair_count(problem: J1M7Problem) -> int:
    """Evaluate Plan 10 equation (8.1), independently of literal core joins."""

    _require(type(problem) is J1M7Problem,
             "projected pair oracle requires a J.1m7 problem")
    spectrum = root_port_spectrum(anchored_roots()[problem.root_ordinal])
    coefficient = sum(spectrum.coefficient(7, nu_222)
                      for nu_222 in range(8))
    divisor = 25 ** 6
    _require(coefficient % divisor == 0,
             "projected h=7 coefficient lost its six flexible factors")
    return coefficient // divisor


@dataclass(frozen=True, slots=True)
class J1M7SupportWitness:
    """One concrete 23-column support word for a successful joined pair."""

    problem_sha256: str
    core: J1M6Core
    buffer: SeedBoundaryZeroBuffer
    buffered_residual_mask: int
    flexible_choices: tuple[tuple[int, int], ...]

    def __post_init__(self) -> None:
        _require(_is_digest(self.problem_sha256)
                 and type(self.core) is J1M6Core
                 and type(self.buffer) is SeedBoundaryZeroBuffer,
                 "J.1m7 support witness is untyped")
        _require(self.buffered_residual_mask
                 == (self.core.rho_mask ^ self.buffer.junk_mask)
                 and self.buffered_residual_mask.bit_count()
                 in BUFFERED_RESIDUAL_WEIGHTS,
                 "J.1m7 witness has the wrong buffered residual")
        _require(type(self.flexible_choices) is tuple
                 and len(self.flexible_choices) == 6
                 and tuple(goal for goal, _ in self.flexible_choices)
                 == tuple(sorted({goal for goal, _ in self.flexible_choices})),
                 "J.1m7 witness does not contain six canonical flexible goals")

    @property
    def completion_columns(self) -> tuple[int, ...]:
        return (self.core.columns + (self.buffer.column,)
                + tuple(column for _, column in self.flexible_choices))

    @property
    def word_columns(self) -> tuple[int, ...]:
        root = anchored_roots()[self.core.root_ordinal]
        return fixed_anchor().indices + root.seed_indices + self.completion_columns

    @property
    def witness_sha256(self) -> str:
        return stable_digest({
            "schema": "u3_j1m7_support_witness_v1",
            "problem_sha256": self.problem_sha256,
            "core_sha256": self.core.core_sha256,
            "buffer_column": self.buffer.column,
            "buffer_goal": self.buffer.goal,
            "buffered_residual_cells": list(_mask_cells(
                self.buffered_residual_mask
            )),
            "flexible_choices": [list(row) for row in self.flexible_choices],
            "word_columns": list(self.word_columns),
        })


def replay_support_witness(
    problem: J1M7Problem, witness: J1M7SupportWitness
) -> bool:
    """Replay reduced parity and the complete canonical 729-bit target."""

    _require(type(problem) is J1M7Problem
             and type(witness) is J1M7SupportWitness
             and witness.problem_sha256 == problem.problem_sha256,
             "support witness belongs to another J.1m7 problem")
    _validate_core(problem, witness.core)
    _validate_buffer(problem, witness.core, witness.buffer)
    domains = _remaining_flexible_domains(
        problem, witness.core, witness.buffer
    )
    _require(tuple(goal for goal, _ in witness.flexible_choices)
             == tuple(domain.goal for domain in domains),
             "support witness uses the wrong six flexible domains")
    replay_flexible_witness(
        domains,
        witness.buffered_residual_mask,
        tuple(column for _, column in witness.flexible_choices),
    )
    word = witness.word_columns
    _require(len(word) == len(set(word)) == 23,
             "J.1m7 support witness is not 23 distinct columns")
    records = compile_columns()
    _require(records[witness.buffer.column].expansion_mask
             == witness.buffer.expansion_mask,
             "live buffer expansion changed under a witness")
    expansion = _xor_masks(records[column].expansion_mask for column in word)
    _, _, target, _ = raw_dictionary()
    _require(expansion == target,
             "J.1m7 witness failed the literal 729-bit target replay")
    return True


replay_j1m7_witness = replay_support_witness


@dataclass(frozen=True, slots=True)
class J1M7BufferJoin:
    """One overlap-qualified literal buffer and its exact flexible result."""

    core: J1M6Core
    buffer: SeedBoundaryZeroBuffer
    overlap: int
    cancellation_gain: int
    buffered_residual_mask: int
    flexible: FlexibleSolveResult
    witness: J1M7SupportWitness | None

    def __post_init__(self) -> None:
        _require(type(self.core) is J1M6Core
                 and type(self.buffer) is SeedBoundaryZeroBuffer
                 and overlap_gate(self.core.rho_mask, self.buffer.junk_mask),
                 "buffer join is not overlap-qualified")
        expected_overlap = (self.core.rho_mask & self.buffer.junk_mask).bit_count()
        expected_residual = self.core.rho_mask ^ self.buffer.junk_mask
        _require(self.overlap == expected_overlap
                 and self.cancellation_gain
                 == self.core.rho_mask.bit_count() - expected_residual.bit_count()
                 and self.buffered_residual_mask == expected_residual
                 and expected_residual.bit_count() in BUFFERED_RESIDUAL_WEIGHTS,
                 "buffer join annotations differ from its complete masks")
        _require(type(self.flexible) is FlexibleSolveResult
                 and len(self.flexible.domain_goals) == 6
                 and self.flexible.rhs_mask == expected_residual,
                 "buffer join has a foreign flexible result")
        _require((self.flexible.solution_count == 0 and self.witness is None)
                 or (self.flexible.solution_count > 0
                     and type(self.witness) is J1M7SupportWitness
                     and self.witness.core == self.core
                     and self.witness.buffer == self.buffer
                     and tuple(goal for goal, _
                               in self.witness.flexible_choices)
                     == self.flexible.domain_goals
                     and tuple(column for _, column
                               in self.witness.flexible_choices)
                     == self.flexible.first_witness),
                 "buffer join support status is inconsistent")
        _require((self.flexible.matching_witness is None)
                 == (self.flexible.solution_count == 0)
                 and (self.flexible.matching_witness is not None)
                 == (self.witness is not None),
                 "buffer join matching, exact DP, and replay statuses differ")

    @property
    def join_sha256(self) -> str:
        return stable_digest({
            "schema": "u3_j1m7_buffer_join_v1",
            "core_sha256": self.core.core_sha256,
            "buffer_column": self.buffer.column,
            "buffer_goal": self.buffer.goal,
            "buffer_profile": self.buffer.profile,
            "buffer_junk_cells": list(self.buffer.junk_cells),
            "buffer_preimages": list(self.buffer.preimage_columns),
            "overlap": self.overlap,
            "cancellation_gain": self.cancellation_gain,
            "buffered_residual_cells": list(_mask_cells(
                self.buffered_residual_mask
            )),
            "flexible_goals": list(self.flexible.domain_goals),
            "flexible_solution_count": self.flexible.solution_count,
            "flexible_first_witness": (
                None if self.flexible.first_witness is None
                else list(self.flexible.first_witness)
            ),
            "support_witness_sha256": (
                None if self.witness is None else self.witness.witness_sha256
            ),
        })

    @property
    def matching_capacity_survivor(self) -> bool:
        """Whether the odd labels inject into the six pinned domains."""

        return self.flexible.matching_witness is not None

    @property
    def exact_support(self) -> bool:
        """Whether the complete multiple-choice parity DP is nonempty."""

        return self.flexible.solution_count > 0


@dataclass(frozen=True, slots=True)
class J1M7NearCoreResult:
    core: J1M6Core
    join_method: str
    logical_buffer_test_count: int
    candidate_buffer_check_count: int
    overlap_pair_count: int
    flexible_capacity_survivor_count: int
    flexible_matching_failure_count: int
    support_pair_count: int
    support_word_count: int
    support_replay_count: int
    joins: tuple[J1M7BufferJoin, ...]
    first_support: J1M7SupportWitness | None
    flexible_transitions: int
    peak_states: int

    def __post_init__(self) -> None:
        counters = (
            self.logical_buffer_test_count,
            self.candidate_buffer_check_count,
            self.overlap_pair_count,
            self.flexible_capacity_survivor_count,
            self.flexible_matching_failure_count,
            self.support_pair_count,
            self.support_word_count,
            self.support_replay_count,
            self.flexible_transitions,
            self.peak_states,
        )
        _require(type(self.core) is J1M6Core
                 and self.join_method in JOIN_METHODS
                 and all(type(value) is int and value >= 0 for value in counters),
                 "near-core join result is malformed")
        _require(self.candidate_buffer_check_count
                 <= self.logical_buffer_test_count
                 and self.overlap_pair_count
                 <= self.candidate_buffer_check_count
                 and self.flexible_capacity_survivor_count
                 <= self.overlap_pair_count,
                 "near-core join attrition is not monotone")
        _require(len(self.joins) == self.overlap_pair_count
                 and all(join.core == self.core for join in self.joins)
                 and tuple((join.buffer.goal, join.buffer.column)
                           for join in self.joins)
                 == tuple(sorted((join.buffer.goal, join.buffer.column)
                                 for join in self.joins)),
                 "near-core retained joins are lossy or noncanonical")
        failures = sum(join.flexible.solution_count == 0 for join in self.joins)
        capacity = sum(join.flexible.matching_witness is not None
                       for join in self.joins)
        successes = len(self.joins) - failures
        words = sum(join.flexible.solution_count for join in self.joins)
        _require(len(self.joins) == self.overlap_pair_count
                 and failures + capacity == self.overlap_pair_count
                 and (capacity, failures, successes, words)
                 == (self.flexible_capacity_survivor_count,
                     self.flexible_matching_failure_count,
                     self.support_pair_count, self.support_word_count)
                 and self.support_replay_count == successes,
                 "near-core flexible/support totals disagree with joins")
        _require(all((join.flexible.matching_witness is not None)
                     == (join.flexible.solution_count > 0)
                     for join in self.joins)
                 and self.flexible_capacity_survivor_count
                 == self.support_pair_count,
                 "singleton matching and exact DP support disagree")
        _require(self.flexible_transitions
                 == sum(join.flexible.transitions for join in self.joins)
                 and self.peak_states
                 == max((join.flexible.peak_states for join in self.joins),
                        default=0),
                 "near-core DP work counters disagree with retained joins")
        expected_first = next((join.witness for join in self.joins
                               if join.witness is not None), None)
        _require(self.first_support == expected_first,
                 "near-core first support is not canonical")

    def scientific_tuple(self) -> tuple[object, ...]:
        """Method-independent exact content for direct/index comparisons."""

        return (
            self.core.core_sha256,
            self.logical_buffer_test_count,
            self.overlap_pair_count,
            self.flexible_capacity_survivor_count,
            self.flexible_matching_failure_count,
            self.support_pair_count,
            self.support_word_count,
            tuple(join.join_sha256 for join in self.joins),
            None if self.first_support is None
            else self.first_support.witness_sha256,
        )

    @property
    def transitions(self) -> int:
        """Operational buffer checks plus exact flexible-DP advances."""

        return self.candidate_buffer_check_count + self.flexible_transitions

    @property
    def buffered_residual_weight_counts(self) -> tuple[int, int, int]:
        """Exact aligned-pair counts in the forced 1, 3, and 5 bands."""

        return tuple(sum(join.buffered_residual_mask.bit_count() == weight
                         for join in self.joins)
                     for weight in BUFFERED_RESIDUAL_WEIGHTS)  # type: ignore[return-value]


def solve_near_core(
    problem: J1M7Problem,
    core: J1M6Core,
    *,
    join_method: str = "indexed",
) -> J1M7NearCoreResult:
    """Completely process one atomic six-core against its unused buffers."""

    _require(join_method in JOIN_METHODS, "unknown J.1m7 buffer join method")
    _validate_core(problem, core)
    compatible_count = problem.buffer_catalog.compatible_buffer_count(core.goals)
    if join_method == "direct":
        candidates = problem.buffer_catalog.compatible_buffers(core.goals)
        qualified = tuple(buffer for buffer in candidates
                          if overlap_gate(core.rho_mask, buffer.junk_mask))
        candidate_checks = len(candidates)
    else:
        qualified = indexed_overlap_buffers(problem, core)
        candidate_checks = len(qualified)

    joins = []
    first_support = None
    transitions = 0
    peak_states = 0
    for buffer in qualified:
        _validate_buffer(problem, core, buffer)
        sigma = core.rho_mask ^ buffer.junk_mask
        # The overlap theorem proves only the 1/3/5 cardinality band.  Pinned
        # six-domain matching remains a genuinely separate capacity gate.
        _require(sigma.bit_count() in BUFFERED_RESIDUAL_WEIGHTS,
                 "overlap-qualified pair escaped the 1/3/5 residual bands")
        domains = _remaining_flexible_domains(problem, core, buffer)
        flexible = solve_flexible(domains, sigma)
        transitions += flexible.transitions
        peak_states = max(peak_states, flexible.peak_states)
        witness = None
        if flexible.solution_count:
            witness = J1M7SupportWitness(
                problem.problem_sha256,
                core,
                buffer,
                sigma,
                tuple(zip(flexible.domain_goals,
                          flexible.first_witness or ())),
            )
            replay_support_witness(problem, witness)
            if first_support is None:
                first_support = witness
        overlap = (core.rho_mask & buffer.junk_mask).bit_count()
        joins.append(J1M7BufferJoin(
            core,
            buffer,
            overlap,
            core.rho_mask.bit_count() - sigma.bit_count(),
            sigma,
            flexible,
            witness,
        ))
    typed_joins = tuple(joins)
    capacity = sum(join.flexible.matching_witness is not None
                   for join in typed_joins)
    failures = len(typed_joins) - capacity
    successes = sum(join.flexible.solution_count > 0 for join in typed_joins)
    return J1M7NearCoreResult(
        core,
        join_method,
        compatible_count,
        candidate_checks,
        len(qualified),
        capacity,
        failures,
        successes,
        sum(join.flexible.solution_count for join in typed_joins),
        successes,
        typed_joins,
        first_support,
        transitions,
        peak_states,
    )


@dataclass(frozen=True, slots=True)
class J1M7Shard:
    problem_sha256: str
    start: int
    stop: int

    def __post_init__(self) -> None:
        _require(_is_digest(self.problem_sha256)
                 and type(self.start) is int and type(self.stop) is int
                 and 0 <= self.start <= self.stop,
                 "J.1m7 shard is not a typed half-open interval")

    @property
    def shard_sha256(self) -> str:
        return stable_digest({
            "schema": "u3_j1m7_shard_v1",
            "problem_sha256": self.problem_sha256,
            "start": self.start,
            "stop": self.stop,
        })


def make_shard(
    problem: J1M7Problem, *, start: int = 0, stop: int | None = None
) -> J1M7Shard:
    _require(type(problem) is J1M7Problem,
             "J.1m7 shard compiler requires a problem")
    total = transversal_count(problem.core_problem)
    end = total if stop is None else stop
    _require(type(start) is int and type(end) is int
             and 0 <= start <= end <= total,
             "J.1m7 shard lies outside the six-core population")
    return J1M7Shard(problem.problem_sha256, start, end)


@dataclass(frozen=True, slots=True)
class J1M7Frontier:
    problem_sha256: str
    root_ordinal: int
    shard_start: int
    shard_stop: int
    next_ordinal: int
    join_method: str
    segment_sha256: str

    def __post_init__(self) -> None:
        _require(_is_digest(self.problem_sha256)
                 and _is_digest(self.segment_sha256)
                 and type(self.root_ordinal) is int
                 and 0 <= self.root_ordinal < len(anchored_roots())
                 and type(self.shard_start) is int
                 and type(self.shard_stop) is int
                 and type(self.next_ordinal) is int
                 and self.shard_start <= self.next_ordinal < self.shard_stop,
                 "J.1m7 frontier is malformed")
        _require(self.join_method in JOIN_METHODS,
                 "J.1m7 frontier has an unknown join method")


@dataclass(frozen=True, slots=True)
class J1M7SolveResult:
    problem_sha256: str
    root_ordinal: int
    buffer_catalog_sha256: str
    shard: J1M7Shard
    end: int
    total_core_count: int
    join_method: str
    processed_core_count: int
    visited_leaf_count: int
    permanent_pruned_core_count: int
    near_core_count: int
    near_cores: tuple[J1M6Core, ...]
    visited_residual_weight_histogram: tuple[tuple[int, int], ...]
    logical_buffer_test_count: int
    candidate_buffer_check_count: int
    overlap_pair_count: int
    flexible_capacity_survivor_count: int
    flexible_matching_failure_count: int
    support_core_count: int
    support_pair_count: int
    support_word_count: int
    support_replay_count: int
    buffer_joins: tuple[J1M7BufferJoin, ...]
    first_support: J1M7SupportWitness | None
    core_traversal_transitions: int
    flexible_transitions: int
    peak_states: int
    stop_reason: str | None

    def __post_init__(self) -> None:
        _require(_is_digest(self.problem_sha256)
                 and _is_digest(self.buffer_catalog_sha256)
                 and type(self.root_ordinal) is int
                 and 0 <= self.root_ordinal < len(anchored_roots())
                 and self.shard.problem_sha256 == self.problem_sha256,
                 "J.1m7 result belongs to another problem")
        _require(self.shard.start <= self.end <= self.shard.stop
                 and self.processed_core_count == self.end - self.shard.start
                 and self.visited_leaf_count + self.permanent_pruned_core_count
                 == self.processed_core_count,
                 "J.1m7 result does not cover its exact prefix")
        counters = (
            self.total_core_count, self.visited_leaf_count,
            self.permanent_pruned_core_count, self.near_core_count,
            self.logical_buffer_test_count, self.candidate_buffer_check_count,
            self.overlap_pair_count, self.flexible_capacity_survivor_count,
            self.flexible_matching_failure_count, self.support_core_count,
            self.support_pair_count, self.support_word_count,
            self.support_replay_count, self.core_traversal_transitions,
            self.flexible_transitions, self.peak_states,
        )
        _require(all(type(value) is int and value >= 0 for value in counters)
                 and self.shard.stop <= self.total_core_count,
                 "J.1m7 result counters are malformed")
        _require(self.join_method in JOIN_METHODS
                 and self.near_core_count == len(self.near_cores)
                 and tuple(core.ordinal for core in self.near_cores)
                 == tuple(sorted({core.ordinal for core in self.near_cores}))
                 and all(self.shard.start <= core.ordinal < self.end
                         for core in self.near_cores),
                 "J.1m7 near-core sequence is malformed")
        _require(all(core.problem_sha256
                     == self.near_cores[0].problem_sha256
                     and core.root_ordinal == self.near_cores[0].root_ordinal
                     == self.root_ordinal
                     for core in self.near_cores)
                 if self.near_cores else True,
                 "J.1m7 near cores cross problems or roots")
        histogram = self.visited_residual_weight_histogram
        _require(tuple(weight for weight, _ in histogram)
                 == tuple(sorted({weight for weight, _ in histogram}))
                 and all(type(weight) is int and weight >= 0
                         and type(count) is int and count > 0
                         for weight, count in histogram)
                 and sum(count for _, count in histogram)
                 == self.visited_leaf_count,
                 "J.1m7 visited residual histogram is malformed")
        _require(self.candidate_buffer_check_count
                 <= self.logical_buffer_test_count
                 and self.overlap_pair_count
                 <= self.candidate_buffer_check_count
                 and self.flexible_capacity_survivor_count
                 <= self.overlap_pair_count,
                 "J.1m7 attrition ledger is not monotone")
        matching_failures = sum(join.flexible.matching_witness is None
                                for join in self.buffer_joins)
        capacity_survivors = sum(join.flexible.matching_witness is not None
                                 for join in self.buffer_joins)
        exact_support_pairs = sum(join.flexible.solution_count > 0
                                  for join in self.buffer_joins)
        _require(len(self.buffer_joins) == self.overlap_pair_count
                 and matching_failures + capacity_survivors
                 == self.overlap_pair_count
                 and matching_failures
                 == self.flexible_matching_failure_count
                 and capacity_survivors
                 == self.flexible_capacity_survivor_count
                 and exact_support_pairs == self.support_pair_count
                 and self.support_pair_count
                 <= self.flexible_capacity_survivor_count
                 and sum(join.flexible.solution_count
                         for join in self.buffer_joins)
                 == self.support_word_count
                 and self.support_replay_count == self.support_pair_count,
                 "J.1m7 retained joins disagree with support counters")
        _require(all((join.flexible.matching_witness is not None)
                     == (join.flexible.solution_count > 0)
                     for join in self.buffer_joins)
                 and self.flexible_capacity_survivor_count
                 == self.support_pair_count,
                 "J.1m7 singleton matching and exact DP support disagree")
        near_by_ordinal = {core.ordinal: core for core in self.near_cores}
        _require(all(near_by_ordinal.get(join.core.ordinal) == join.core
                     and join.buffer.root_ordinal == self.root_ordinal
                     for join in self.buffer_joins)
                 and tuple((join.core.ordinal, join.buffer.goal,
                            join.buffer.column)
                           for join in self.buffer_joins)
                 == tuple(sorted((join.core.ordinal, join.buffer.goal,
                                  join.buffer.column)
                                 for join in self.buffer_joins)),
                 "J.1m7 joins are foreign to, or reordered within, near cores")
        support_core_ordinals = {
            join.core.ordinal for join in self.buffer_joins
            if join.flexible.solution_count > 0
        }
        _require(len(support_core_ordinals) == self.support_core_count
                 and self.support_core_count <= self.support_pair_count,
                 "J.1m7 support-core count disagrees with successful pairs")
        expected_first = next((join.witness for join in self.buffer_joins
                               if join.witness is not None), None)
        _require(self.first_support == expected_first,
                 "J.1m7 first support witness is not canonical")
        _require(self.stop_reason in (
            None, "core_cap", "core_transition_cap", "near_core_cap",
            "time_cap", "logical_buffer_test_cap", "candidate_check_cap",
            "flexible_transition_cap", "state_cap", "support_word_cap",
        ), "J.1m7 result has an unknown stop reason")
        _require((self.completed and self.stop_reason is None)
                 or (not self.completed and self.stop_reason is not None),
                 "J.1m7 completion and stop reason disagree")

    @property
    def completed(self) -> bool:
        return self.end == self.shard.stop

    @property
    def transitions(self) -> int:
        """Total measured traversal, join-candidate, and DP transitions."""

        return (self.core_traversal_transitions
                + self.candidate_buffer_check_count
                + self.flexible_transitions)

    @property
    def buffered_residual_weight_counts(self) -> tuple[int, int, int]:
        """Exact aligned-pair counts in the forced 1, 3, and 5 bands."""

        return tuple(sum(join.buffered_residual_mask.bit_count() == weight
                         for join in self.buffer_joins)
                     for weight in BUFFERED_RESIDUAL_WEIGHTS)  # type: ignore[return-value]

    def _segment_payload(self) -> dict[str, object]:
        return {
            "schema": "u3_j1m7_segment_v1",
            "schema_version": J1M7_SCHEMA_VERSION,
            "problem_sha256": self.problem_sha256,
            "root_ordinal": self.root_ordinal,
            "buffer_catalog_sha256": self.buffer_catalog_sha256,
            "shard_start": self.shard.start,
            "shard_stop": self.shard.stop,
            "end": self.end,
            "total_core_count": self.total_core_count,
            "join_method": self.join_method,
            "residual_threshold": RESIDUAL_THRESHOLD,
            "accepted_residual_weights": list(NEAR_RESIDUAL_WEIGHTS),
            "processed_core_count": self.processed_core_count,
            "visited_leaf_count": self.visited_leaf_count,
            "permanent_pruned_core_count": self.permanent_pruned_core_count,
            "near_core_sha256": [core.core_sha256 for core in self.near_cores],
            "visited_residual_weight_histogram": [
                list(row) for row in self.visited_residual_weight_histogram
            ],
            "logical_buffer_test_count": self.logical_buffer_test_count,
            # Candidate checks, traversal/DP transitions, and peak states are
            # operational and deliberately excluded from mathematical replay.
            "overlap_pair_count": self.overlap_pair_count,
            "buffered_residual_weight_counts": list(
                self.buffered_residual_weight_counts
            ),
            "flexible_capacity_survivor_count": (
                self.flexible_capacity_survivor_count
            ),
            "flexible_matching_failure_count": (
                self.flexible_matching_failure_count
            ),
            "support_core_count": self.support_core_count,
            "support_pair_count": self.support_pair_count,
            "support_word_count": self.support_word_count,
            "support_replay_count": self.support_replay_count,
            "buffer_join_sha256": [join.join_sha256
                                    for join in self.buffer_joins],
            "first_support_sha256": (
                None if self.first_support is None
                else self.first_support.witness_sha256
            ),
        }

    @property
    def segment_sha256(self) -> str:
        return stable_digest(self._segment_payload())

    @property
    def frontier(self) -> J1M7Frontier | None:
        if self.completed:
            return None
        return J1M7Frontier(
            self.problem_sha256,
            self.root_ordinal,
            self.shard.start,
            self.shard.stop,
            self.end,
            self.join_method,
            self.segment_sha256,
        )


def _validate_cap(value: int | float | None, label: str, *, seconds: bool = False) -> None:
    allowed = (int, float) if seconds else (int,)
    _require(value is None or (type(value) in allowed and value >= 0),
             f"{label} must be null or nonnegative")


def _prefix_traversal(
    problem: J1M7Problem, start: int, stop: int
) -> SixPortResidualResult:
    shard = make_six_core_shard(problem.core_problem, start=start, stop=stop)
    return traverse_six_port_cores(
        problem.core_problem,
        shard,
        residual_threshold=RESIDUAL_THRESHOLD,
        accepted_weights=NEAR_RESIDUAL_WEIGHTS,
    )


def solve_shard(
    problem: J1M7Problem,
    shard: J1M7Shard,
    *,
    join_method: str = "indexed",
    max_cores: int | None = None,
    max_core_transitions: int | None = None,
    max_near_cores: int | None = None,
    max_logical_buffer_tests: int | None = None,
    max_candidate_buffer_checks: int | None = None,
    max_flexible_transitions: int | None = None,
    max_states: int | None = None,
    max_support_words: int | None = None,
    max_seconds: float | None = None,
) -> J1M7SolveResult:
    """Solve one exact prefix, committing only completely joined six-cores."""

    _require(type(problem) is J1M7Problem and type(shard) is J1M7Shard
             and shard.problem_sha256 == problem.problem_sha256,
             "J.1m7 solver received a foreign problem or shard")
    _require(join_method in JOIN_METHODS, "unknown J.1m7 join method")
    for value, label in (
        (max_cores, "core cap"),
        (max_core_transitions, "core transition cap"),
        (max_near_cores, "near-core cap"),
        (max_logical_buffer_tests, "logical buffer-test cap"),
        (max_candidate_buffer_checks, "candidate-check cap"),
        (max_flexible_transitions, "flexible-transition cap"),
        (max_states, "state cap"),
        (max_support_words, "support-word cap"),
    ):
        _validate_cap(value, label)
    _validate_cap(max_seconds, "time cap", seconds=True)
    total = transversal_count(problem.core_problem)
    _require(shard.stop <= total, "J.1m7 shard exceeds the core population")
    started = monotonic()
    core_shard = make_six_core_shard(
        problem.core_problem, start=shard.start, stop=shard.stop
    )
    traversal = traverse_six_port_cores(
        problem.core_problem,
        core_shard,
        residual_threshold=RESIDUAL_THRESHOLD,
        accepted_weights=NEAR_RESIDUAL_WEIGHTS,
        max_cores=max_cores,
        max_transitions=max_core_transitions,
        max_emitted=max_near_cores,
        max_seconds=max_seconds,
    )

    logical = 0
    candidate_checks = 0
    overlap = 0
    capacity = 0
    failures = 0
    support_pairs = 0
    support_words = 0
    support_replays = 0
    flexible_transitions = 0
    peak_states = 0
    committed_core_results: list[J1M7NearCoreResult] = []
    join_stop: tuple[int, str] | None = None

    for core in traversal.emitted_cores:
        if max_seconds is not None and monotonic() - started >= max_seconds:
            join_stop = (core.ordinal, "time_cap")
            break
        prospective_logical = (
            problem.buffer_catalog.compatible_buffer_count(core.goals)
        )
        if (max_logical_buffer_tests is not None
                and logical + prospective_logical
                > max_logical_buffer_tests):
            join_stop = (core.ordinal, "logical_buffer_test_cap")
            break

        # Everything below is provisional until the whole core passes caps.
        result = solve_near_core(problem, core, join_method=join_method)
        reason = None
        if (max_candidate_buffer_checks is not None
                and candidate_checks + result.candidate_buffer_check_count
                > max_candidate_buffer_checks):
            reason = "candidate_check_cap"
        elif (max_flexible_transitions is not None
              and flexible_transitions + result.flexible_transitions
              > max_flexible_transitions):
            reason = "flexible_transition_cap"
        elif max_states is not None and result.peak_states > max_states:
            reason = "state_cap"
        elif (max_support_words is not None
              and support_words + result.support_word_count
              > max_support_words):
            reason = "support_word_cap"
        elif max_seconds is not None and monotonic() - started >= max_seconds:
            reason = "time_cap"
        if reason is not None:
            join_stop = (core.ordinal, reason)
            break

        committed_core_results.append(result)
        logical += result.logical_buffer_test_count
        candidate_checks += result.candidate_buffer_check_count
        overlap += result.overlap_pair_count
        capacity += result.flexible_capacity_survivor_count
        failures += result.flexible_matching_failure_count
        support_pairs += result.support_pair_count
        support_words += result.support_word_count
        support_replays += result.support_replay_count
        flexible_transitions += result.flexible_transitions
        peak_states = max(peak_states, result.peak_states)

    if join_stop is not None:
        end, stop_reason = join_stop
        # Recompute the exact mathematical core prefix.  This is needed only
        # on an operational stop and prevents look-ahead traversal from being
        # misreported as completed J.1m7 coverage.
        committed_traversal = _prefix_traversal(problem, shard.start, end)
        _require(committed_traversal.emitted_cores
                 == tuple(result.core for result in committed_core_results),
                 "atomic join stop disagrees with the literal core prefix")
    else:
        end = traversal.end
        committed_traversal = traversal
        stop_reason = ({
            "transition_cap": "core_transition_cap",
            "emitted_cap": "near_core_cap",
        }.get(traversal.stop_reason, traversal.stop_reason))

    near_cores = committed_traversal.emitted_cores
    _require(near_cores == tuple(result.core
                                 for result in committed_core_results),
             "some committed near core lacks complete buffer processing")
    joins = tuple(join for result in committed_core_results
                  for join in result.joins)
    first_support = next((result.first_support
                          for result in committed_core_results
                          if result.first_support is not None), None)
    support_core_count = sum(result.support_pair_count > 0
                             for result in committed_core_results)
    if end == shard.stop:
        stop_reason = None
    elif stop_reason is None:
        stop_reason = "core_cap"
    return J1M7SolveResult(
        problem.problem_sha256,
        problem.root_ordinal,
        problem.buffer_catalog.literal_catalog_sha256,
        shard,
        end,
        total,
        join_method,
        end - shard.start,
        committed_traversal.visited_leaf_count,
        committed_traversal.permanent_pruned_core_count,
        len(near_cores),
        near_cores,
        committed_traversal.visited_residual_weight_histogram,
        logical,
        candidate_checks,
        overlap,
        capacity,
        failures,
        support_core_count,
        support_pairs,
        support_words,
        support_replays,
        joins,
        first_support,
        committed_traversal.transitions,
        flexible_transitions,
        peak_states,
        stop_reason,
    )


solve_j1m7_shard = solve_shard


def verify_result(problem: J1M7Problem, result: J1M7SolveResult) -> bool:
    """Replay a result's exact completed prefix from canonical literals."""

    _require(type(result) is J1M7SolveResult
             and result.problem_sha256 == problem.problem_sha256
             and result.root_ordinal == problem.root_ordinal
             and result.buffer_catalog_sha256
             == problem.buffer_catalog.literal_catalog_sha256,
             "J.1m7 result belongs to another problem")
    replay = solve_shard(
        problem,
        result.shard,
        join_method=result.join_method,
        max_cores=result.end - result.shard.start,
    )
    _require(replay.segment_sha256 == result.segment_sha256,
             "J.1m7 result differs from completed-prefix replay")
    return True


def verify_frontier(problem: J1M7Problem, frontier: J1M7Frontier) -> bool:
    """Replay the exact segment authenticated by a first-unvisited frontier."""

    _require(type(frontier) is J1M7Frontier
             and frontier.problem_sha256 == problem.problem_sha256
             and frontier.root_ordinal == problem.root_ordinal,
             "J.1m7 frontier belongs to another problem")
    shard = make_shard(
        problem, start=frontier.shard_start, stop=frontier.shard_stop
    )
    replay = solve_shard(
        problem,
        shard,
        join_method=frontier.join_method,
        max_cores=frontier.next_ordinal - frontier.shard_start,
    )
    _require(replay.segment_sha256 == frontier.segment_sha256,
             "J.1m7 frontier differs from completed-prefix replay")
    return True


def resume_shard(
    problem: J1M7Problem,
    frontier: J1M7Frontier,
    *,
    verify: bool = True,
    **caps: object,
) -> J1M7SolveResult:
    """Resume exactly at a checked frontier's first unvisited six-core."""

    _require(type(verify) is bool, "J.1m7 frontier verify flag is malformed")
    _require(type(frontier) is J1M7Frontier
             and frontier.problem_sha256 == problem.problem_sha256
             and frontier.root_ordinal == problem.root_ordinal,
             "J.1m7 frontier belongs to another problem")
    if verify:
        verify_frontier(problem, frontier)
    remaining = make_shard(
        problem, start=frontier.next_ordinal, stop=frontier.shard_stop
    )
    return solve_shard(
        problem, remaining, join_method=frontier.join_method, **caps
    )


resume_j1m7_shard = resume_shard


def combine_results(
    left: J1M7SolveResult, right: J1M7SolveResult
) -> J1M7SolveResult:
    """Combine adjacent exact segments, rejecting a gap or overlap."""

    _require(type(left) is J1M7SolveResult
             and type(right) is J1M7SolveResult,
             "J.1m7 combiner requires typed results")
    _require(left.problem_sha256 == right.problem_sha256
             and left.root_ordinal == right.root_ordinal
             and left.buffer_catalog_sha256 == right.buffer_catalog_sha256
             and left.total_core_count == right.total_core_count
             and left.join_method == right.join_method,
             "J.1m7 segments use different problems or modes")
    _require(left.end == right.shard.start,
             "J.1m7 segments have a gap, overlap, or reordering")
    histogram: dict[int, int] = defaultdict(int)
    for weight, count in (left.visited_residual_weight_histogram
                          + right.visited_residual_weight_histogram):
        histogram[weight] += count
    joins = left.buffer_joins + right.buffer_joins
    near = left.near_cores + right.near_cores
    combined_shard = J1M7Shard(
        left.problem_sha256, left.shard.start, right.shard.stop
    )
    end = right.end
    stop_reason = None if end == combined_shard.stop else right.stop_reason
    return J1M7SolveResult(
        left.problem_sha256,
        left.root_ordinal,
        left.buffer_catalog_sha256,
        combined_shard,
        end,
        left.total_core_count,
        left.join_method,
        left.processed_core_count + right.processed_core_count,
        left.visited_leaf_count + right.visited_leaf_count,
        left.permanent_pruned_core_count + right.permanent_pruned_core_count,
        len(near),
        near,
        tuple(sorted(histogram.items())),
        left.logical_buffer_test_count + right.logical_buffer_test_count,
        left.candidate_buffer_check_count + right.candidate_buffer_check_count,
        left.overlap_pair_count + right.overlap_pair_count,
        (left.flexible_capacity_survivor_count
         + right.flexible_capacity_survivor_count),
        (left.flexible_matching_failure_count
         + right.flexible_matching_failure_count),
        left.support_core_count + right.support_core_count,
        left.support_pair_count + right.support_pair_count,
        left.support_word_count + right.support_word_count,
        left.support_replay_count + right.support_replay_count,
        joins,
        left.first_support if left.first_support is not None
        else right.first_support,
        left.core_traversal_transitions + right.core_traversal_transitions,
        left.flexible_transitions + right.flexible_transitions,
        max(left.peak_states, right.peak_states),
        stop_reason,
    )


combine_j1m7_results = combine_results


__all__ = [
    "BUFFERED_RESIDUAL_WEIGHTS",
    "J1M7BufferJoin",
    "J1M7Error",
    "J1M7Frontier",
    "J1M7NearCoreResult",
    "J1M7Problem",
    "J1M7Shard",
    "J1M7SolveResult",
    "J1M7SupportWitness",
    "NEAR_RESIDUAL_WEIGHTS",
    "RESIDUAL_THRESHOLD",
    "combine_j1m7_results",
    "combine_results",
    "compile_j1m7_problem",
    "direct_logical_pair_count",
    "direct_overlap_buffers",
    "indexed_overlap_buffers",
    "make_shard",
    "overlap_gate",
    "problem_from_root",
    "projected_logical_pair_count",
    "replay_j1m7_witness",
    "replay_support_witness",
    "required_buffer_overlap",
    "resume_j1m7_shard",
    "resume_shard",
    "solve_j1m7_shard",
    "solve_near_core",
    "solve_shard",
    "verify_frontier",
    "verify_result",
]
