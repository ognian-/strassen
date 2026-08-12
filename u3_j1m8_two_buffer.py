"""Exact sparse two-buffer convolution for Plan 11 Phase 3.

One :class:`Plan11CoreBucket` fixes ``C_R(U,rho)``.  Its seven unused goals
have 21 canonical two-subsets ``V``; the complement is ``W``.  Each ``V`` is
an atomic, half-open work unit.  The solver scans one literal buffer domain,
uses a Hamming lower bound before looking at the opposite indexed domain,
then queries the exact five-flexible factor only for literal residuals of
weight 0, 2, or 4.  It never expands the global buffer Cartesian product or
the ``25^5`` flexible product.

Counts retain the three independent multiplicities

``core bucket x buffer-pair bucket x flexible syndrome``

while canonical words are deduplicated by their sorted 23 columns.  Every
retained word carries all root/role provenance and is replayed against the
literal 729-bit target.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations, product
from typing import Iterable, Iterator, Sequence

from u3_anchor import AnchoredRoot, anchored_roots, fixed_anchor
from u3_branch import stable_digest
from u3_compiler import compile_columns, raw_dictionary
from u3_j1m6 import J1M6Core, J1M6Problem, core_at, problem_from_root
from u3_j1m8_factors import (
    BufferPairBucket,
    BufferPairFactor,
    BufferPairKey,
    FiveFlexibleFactor,
    FlexibleSyndromeBucket,
    buffer_pair_factor,
    five_flexible_factor,
    profile_multiset,
)
from u3_j1m7_buffers import SeedBoundaryZeroBuffer
from u3_plan11_core import Plan11CoreBucket


TWO_BUFFER_SCHEMA_VERSION = 1
FLEXIBLE_DEMAND_WEIGHTS = (0, 2, 4)


class TwoBufferError(ValueError):
    """A two-buffer problem, join, witness, or frontier is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise TwoBufferError(message)


def _is_digest(value: object) -> bool:
    return (type(value) is str and len(value) == 64
            and all(character in "0123456789abcdef" for character in value))


def _xor_masks(masks: Iterable[int]) -> int:
    output = 0
    for mask in masks:
        output ^= mask
    return output


def _mask_cells(mask: int) -> tuple[int, ...]:
    _require(type(mask) is int and mask >= 0, "mask is malformed")
    output = []
    while mask:
        bit = mask & -mask
        output.append(bit.bit_length() - 1)
        mask ^= bit
    return tuple(output)


def _coerce_problem(
    root_or_problem: int | AnchoredRoot | J1M6Problem,
) -> J1M6Problem:
    roots = anchored_roots()
    if type(root_or_problem) is J1M6Problem:
        problem = root_or_problem
        _require(0 <= problem.root_ordinal < len(roots)
                 and problem == problem_from_root(roots[problem.root_ordinal]),
                 "two-buffer join rejected a foreign root problem")
        return problem
    if type(root_or_problem) is int:
        _require(0 <= root_or_problem < len(roots),
                 "two-buffer root ordinal is out of range")
        return problem_from_root(roots[root_or_problem])
    _require(type(root_or_problem) is AnchoredRoot,
             "two-buffer join needs a root ordinal, root, or problem")
    _require(roots[root_or_problem.ordinal] == root_or_problem,
             "two-buffer join rejected a forged root")
    return problem_from_root(root_or_problem)


def _validate_bucket(problem: J1M6Problem, bucket: Plan11CoreBucket) -> None:
    _require(type(bucket) is Plan11CoreBucket
             and bucket.problem_sha256 == problem.problem_sha256
             and bucket.root_ordinal == problem.root_ordinal,
             "two-buffer join received a foreign core bucket")
    _require(bucket.residual_weight in (12, 14, 16, 18),
             "core bucket is outside the open two-buffer capacity bands")
    bucket.replay_first(problem)


def goal_partitions(
    problem: J1M6Problem, bucket: Plan11CoreBucket,
) -> tuple[tuple[tuple[int, int], tuple[int, ...]], ...]:
    """Return the 21 canonical ``(V,W)`` partitions for one core bucket."""

    _validate_bucket(problem, bucket)
    remainder = tuple(goal for goal in problem.unmatched_goals
                      if goal not in set(bucket.used_goals))
    _require(len(remainder) == 7,
             "six-port core did not leave seven unused goals")
    output = tuple(
        (pair, tuple(goal for goal in remainder if goal not in pair))
        for pair in combinations(remainder, 2)
    )
    _require(len(output) == 21
             and all(len(pair) == 2 and len(flexible) == 5
                     and not (set(pair) & set(flexible))
                     and set(pair) | set(flexible) == set(remainder)
                     for pair, flexible in output),
             "two-buffer goal partition compiler changed")
    return output


def iter_bucket_cores(
    problem: J1M6Problem,
    bucket: Plan11CoreBucket,
    *,
    max_transitions: int,
) -> Iterator[J1M6Core]:
    """Replay every concrete preimage of an aggregate bucket canonically.

    The core census deliberately stores a first ordinal rather than a trusted
    list of preimages.  This bounded cursor follows the same canonical nested
    port order, but restricts each layer immediately by the bucket's goal set
    and ordered profile.  Exact suffix counts retain each core's global
    ordinal without scanning preceding cores.  It is intended for retained
    witnesses and coefficient follow-up, not the production support count.
    """

    _validate_bucket(problem, bucket)
    from functools import lru_cache

    _require(type(max_transitions) is int and max_transitions >= 0,
             "bucket core cursor transition bound is malformed")
    goal_bit = {goal: 1 << index
                for index, goal in enumerate(problem.unmatched_goals)}

    @lru_cache(maxsize=None)
    def suffix_count(layer: int, used: int) -> int:
        if layer == len(problem.port_domains):
            return 1
        return sum(
            suffix_count(layer + 1, used | goal_bit[option.goal])
            for option in problem.port_domains[layer].options
            if not used & goal_bit[option.goal]
        )

    emitted = 0
    transitions = 0
    choices = []

    def visit(
        layer: int, used: int, ordinal: int, partial_xor: int,
    ) -> Iterator[J1M6Core]:
        nonlocal emitted, transitions
        if layer == len(problem.port_domains):
            if partial_xor != bucket.rho_mask:
                return
            core = J1M6Core(
                problem.problem_sha256, problem.root_ordinal, ordinal,
                tuple(choices), partial_xor,
            )
            _require(bucket.matches(core),
                     "bucket core cursor emitted a foreign core")
            emitted += 1
            yield core
            return
        running = ordinal
        for option in problem.port_domains[layer].options:
            bit = goal_bit[option.goal]
            if used & bit:
                continue
            size = suffix_count(layer + 1, used | bit)
            if (option.goal in bucket.used_goals
                    and option.profile == bucket.profiles[layer]):
                transitions += 1
                _require(transitions <= max_transitions,
                         "bucket core cursor exceeded its transition bound")
                choices.append(option)
                yield from visit(
                    layer + 1, used | bit, running,
                    partial_xor ^ option.off_port_mask,
                )
                choices.pop()
            running += size

    yield from visit(0, 0, 0, 0)
    _require(emitted == bucket.multiplicity,
             "bucket core cursor disagrees with exact multiplicity")


def core_preimage_at(
    problem: J1M6Problem,
    bucket: Plan11CoreBucket,
    index: int,
    *,
    max_transitions: int,
) -> J1M6Core:
    """Unrank the ``index``-th concrete core preimage of one bucket."""

    _require(type(index) is int and 0 <= index < bucket.multiplicity,
             "bucket core preimage index is outside its multiplicity")
    for ordinal, core in enumerate(iter_bucket_cores(
        problem, bucket, max_transitions=max_transitions,
    )):
        if ordinal == index:
            return core
    raise TwoBufferError("bucket core preimage cursor terminated early")


def _support_indices(
    root_ordinal: int,
    core_columns: tuple[int, ...],
    buffers: tuple[SeedBoundaryZeroBuffer, SeedBoundaryZeroBuffer],
    flexible_columns: tuple[int, ...],
) -> tuple[int, ...]:
    root = anchored_roots()[root_ordinal]
    return (fixed_anchor().indices + root.seed_indices + core_columns
            + tuple(item.column for item in buffers) + flexible_columns)


@dataclass(frozen=True, slots=True)
class TwoBufferSupportWitness:
    """One literal role-decorated ``J.1m8-2B`` support completion."""

    problem_sha256: str
    root_ordinal: int
    bucket_sha256: str
    core_ordinal: int
    anchor_columns: tuple[int, ...]
    seed_columns: tuple[int, ...]
    core_columns: tuple[int, ...]
    core_goals: tuple[int, ...]
    buffer_columns: tuple[int, int]
    buffer_goals: tuple[int, int]
    flexible_columns: tuple[int, ...]
    flexible_goals: tuple[int, ...]
    rho_mask: int
    pair_xor: int
    flexible_syndrome: int
    word: tuple[int, ...]

    def __post_init__(self) -> None:
        _require(_is_digest(self.problem_sha256)
                 and type(self.root_ordinal) is int
                 and self.root_ordinal >= 0
                 and _is_digest(self.bucket_sha256)
                 and type(self.core_ordinal) is int
                 and self.core_ordinal >= 0,
                 "two-buffer witness provenance is malformed")
        _require(self.anchor_columns == fixed_anchor().indices
                 and len(self.anchor_columns) == 7,
                 "two-buffer witness has the wrong fixed anchor")
        root = anchored_roots()[self.root_ordinal]
        _require(self.seed_columns == root.seed_indices
                 and len(self.seed_columns) == 3,
                 "two-buffer witness has the wrong residual seeds")
        _require(type(self.core_columns) is tuple
                 and len(self.core_columns) == 6
                 and len(set(self.core_columns)) == 6
                 and type(self.core_goals) is tuple
                 and len(self.core_goals) == len(set(self.core_goals)) == 6,
                 "two-buffer witness core roles are malformed")
        _require(type(self.buffer_columns) is tuple
                 and len(self.buffer_columns) == 2
                 and type(self.buffer_goals) is tuple
                 and self.buffer_goals == tuple(sorted(set(self.buffer_goals)))
                 and len(self.buffer_goals) == 2,
                 "two-buffer witness buffer roles are malformed")
        _require(type(self.flexible_columns) is tuple
                 and len(self.flexible_columns) == 5
                 and type(self.flexible_goals) is tuple
                 and self.flexible_goals == tuple(sorted(set(self.flexible_goals)))
                 and len(self.flexible_goals) == 5,
                 "two-buffer witness flexible roles are malformed")
        _require(len(set(self.core_goals + self.buffer_goals
                         + self.flexible_goals)) == 13
                 and tuple(sorted(self.core_goals + self.buffer_goals
                                  + self.flexible_goals))
                 == root.unmatched_goals,
                 "two-buffer witness goal roles do not partition the root")
        _require(type(self.rho_mask) is int and self.rho_mask >= 0
                 and type(self.pair_xor) is int and self.pair_xor >= 0
                 and type(self.flexible_syndrome) is int
                 and self.flexible_syndrome
                 == self.rho_mask ^ self.pair_xor
                 and self.rho_mask ^ self.pair_xor
                 ^ self.flexible_syndrome == 0,
                 "two-buffer witness XOR closure is malformed")
        roles = (self.anchor_columns + self.seed_columns + self.core_columns
                 + self.buffer_columns + self.flexible_columns)
        _require(len(roles) == len(set(roles)) == 23
                 and self.word == tuple(sorted(roles)),
                 "two-buffer witness is not one canonical 23-column word")

    @property
    def provenance_sha256(self) -> str:
        return stable_digest(self.to_data())

    def to_data(self) -> dict[str, object]:
        return {
            "schema": "plan11_two_buffer_support_witness_v1",
            "problem_sha256": self.problem_sha256,
            "root_ordinal": self.root_ordinal,
            "bucket_sha256": self.bucket_sha256,
            "core_ordinal": self.core_ordinal,
            "anchor_columns": list(self.anchor_columns),
            "seed_columns": list(self.seed_columns),
            "core_columns": list(self.core_columns),
            "core_goals": list(self.core_goals),
            "buffer_columns": list(self.buffer_columns),
            "buffer_goals": list(self.buffer_goals),
            "flexible_columns": list(self.flexible_columns),
            "flexible_goals": list(self.flexible_goals),
            "rho_cells": list(_mask_cells(self.rho_mask)),
            "pair_xor_cells": list(_mask_cells(self.pair_xor)),
            "flexible_syndrome_cells": list(
                _mask_cells(self.flexible_syndrome)
            ),
            "word": list(self.word),
        }


def replay_support_witness(
    problem: J1M6Problem,
    bucket: Plan11CoreBucket,
    witness: TwoBufferSupportWitness,
) -> bool:
    """Reconstruct roles and replay one support witness in all 729 cells."""

    _validate_bucket(problem, bucket)
    _require(type(witness) is TwoBufferSupportWitness
             and witness.problem_sha256 == problem.problem_sha256
             and witness.root_ordinal == problem.root_ordinal
             and witness.bucket_sha256 == bucket.bucket_sha256,
             "support replay received a foreign witness")
    core = core_at(problem, witness.core_ordinal)
    _require(bucket.matches(core)
             and core.columns == witness.core_columns
             and core.goals == witness.core_goals
             and core.rho_mask == witness.rho_mask,
             "support witness core no longer belongs to its bucket")

    pair = buffer_pair_factor(problem.root_ordinal, witness.buffer_goals)
    pair_rows = pair.query(witness.pair_xor)
    concrete_pair = None
    for row in pair_rows:
        for candidate in pair.iter_concrete_pairs(
            row.key, max_pairs=row.multiplicity,
        ):
            if tuple(item.column for item in candidate) == witness.buffer_columns:
                concrete_pair = candidate
                break
        if concrete_pair is not None:
            break
    _require(concrete_pair is not None,
             "support witness buffer pair is absent from its exact factor")

    flexible = five_flexible_factor(problem, witness.flexible_goals)
    by_goal = {domain.goal: domain for domain in flexible.domains}
    parity = 0
    for goal, column in zip(witness.flexible_goals, witness.flexible_columns):
        choices = {option.column: option for option in by_goal[goal].options}
        _require(column in choices,
                 "support witness flexible column is absent from its goal")
        parity ^= choices[column].junk_mask
    _require(parity == witness.flexible_syndrome,
             "support witness flexible tuple has the wrong syndrome")

    indices = _support_indices(
        problem.root_ordinal, core.columns, concrete_pair,
        witness.flexible_columns,
    )
    _require(tuple(sorted(indices)) == witness.word,
             "support witness canonical word changed during replay")
    records = compile_columns()
    expansion = _xor_masks(records[column].expansion_mask for column in indices)
    _, _, target, _ = raw_dictionary()
    _require(expansion == target,
             "two-buffer support witness failed the 729-bit target replay")
    return True


def flexible_witness_at(
    factor: FiveFlexibleFactor,
    syndrome: int,
    index: int,
    *,
    max_transitions: int,
) -> tuple[int, ...]:
    """Unrank one exact flexible preimage in canonical option order."""

    _require(type(index) is int and index >= 0,
             "flexible preimage index is malformed")
    _require(type(max_transitions) is int and max_transitions >= 0,
             "flexible preimage transition bound is malformed")
    coefficient = factor.query(syndrome)
    _require(coefficient is not None and index < coefficient.solution_count,
             "flexible preimage index is outside its exact coefficient")
    suffix_union = [0] * 6
    for layer in range(4, -1, -1):
        union = 0
        for option in factor.domains[layer].options:
            union |= option.junk_mask
        suffix_union[layer] = suffix_union[layer + 1] | union
    remaining = index
    found: tuple[int, ...] | None = None
    transitions = 0

    def visit(layer: int, parity: int, witness: tuple[int, ...]) -> bool:
        nonlocal remaining, found, transitions
        if layer == 5:
            if parity != syndrome:
                return False
            if remaining:
                remaining -= 1
                return False
            found = witness
            return True
        for option in factor.domains[layer].options:
            transitions += 1
            _require(transitions <= max_transitions,
                     "flexible preimage cursor exceeded its transition bound")
            new_parity = parity ^ option.junk_mask
            if (syndrome ^ new_parity) & ~suffix_union[layer + 1]:
                continue
            if visit(layer + 1, new_parity, witness + (option.column,)):
                return True
        return False

    _require(visit(0, 0, ()) and found is not None,
             "flexible preimage cursor did not reach its exact coefficient")
    return found


def replay_completion_address(
    root_or_problem: int | AnchoredRoot | J1M6Problem,
    bucket: Plan11CoreBucket,
    address: ConcreteCompletionAddress,
    *,
    max_flexible_transitions: int,
) -> TwoBufferSupportWitness:
    """Reconstruct and fully replay one lazy concrete completion address."""

    problem = _coerce_problem(root_or_problem)
    _validate_bucket(problem, bucket)
    _require(type(address) is ConcreteCompletionAddress,
             "completion replay needs a typed address")
    core = core_at(problem, address.core_ordinal)
    _require(bucket.matches(core),
             "completion address core is absent from its aggregate bucket")
    pair_factor = buffer_pair_factor(problem.root_ordinal, address.pair_goals)
    key = BufferPairKey(
        address.pair_goals, address.pair_xor, address.pair_nu_222,
        address.pair_profiles,
    )
    rows = pair_factor.query(
        key.xor_mask, nu_222=key.nu_222, profiles=key.profiles,
    )
    pair_count = sum(row.multiplicity for row in rows)
    _require(address.pair_index < pair_count,
             "completion address pair index is outside its exact bucket")
    pair = next(
        candidate for index, candidate in enumerate(
            pair_factor.iter_concrete_pairs(key, max_pairs=pair_count)
        ) if index == address.pair_index
    )
    flexible_factor = five_flexible_factor(
        problem, address.flexible_goals,
    )
    flexible_columns = flexible_witness_at(
        flexible_factor, address.flexible_syndrome, address.flexible_index,
        max_transitions=max_flexible_transitions,
    )
    coefficient = flexible_factor.query(address.flexible_syndrome)
    _require(coefficient is not None,
             "completion address lost its flexible coefficient")
    synthetic_coefficient = FlexibleSyndromeBucket(
        address.flexible_syndrome,
        coefficient.solution_count,
        flexible_columns,
    )
    return _make_witness(
        problem, bucket, core, pair, flexible_factor, synthetic_coefficient,
    )


@dataclass(frozen=True, slots=True)
class ConcreteCompletionAddress:
    """Lazy address of one concrete ``core x pair x flexible`` completion.

    A Plan-11 core bucket stores only its first concrete core.  The address
    therefore records the concrete core ordinal rather than pretending that
    a bucket multiplicity shares one word.  Pair and flexible indices are
    local to their exact compressed coefficient and are independently
    replayable by the factor cursors.
    """

    core_ordinal: int
    pair_goals: tuple[int, int]
    pair_xor: int
    pair_nu_222: int
    pair_profiles: tuple[int, int, int, int]
    pair_index: int
    flexible_goals: tuple[int, ...]
    flexible_syndrome: int
    flexible_index: int

    def __post_init__(self) -> None:
        _require(type(self.core_ordinal) is int and self.core_ordinal >= 0
                 and self.pair_goals == tuple(sorted(set(self.pair_goals)))
                 and len(self.pair_goals) == 2
                 and type(self.pair_xor) is int and self.pair_xor >= 0
                 and type(self.pair_nu_222) is int
                 and 0 <= self.pair_nu_222 <= 2
                 and type(self.pair_profiles) is tuple
                 and len(self.pair_profiles) == 4
                 and sum(self.pair_profiles) == 2
                 and all(type(value) is int and value >= 0
                         for value in self.pair_profiles)
                 and type(self.pair_index) is int and self.pair_index >= 0,
                 "concrete completion pair address is malformed")
        _require(self.flexible_goals
                 == tuple(sorted(set(self.flexible_goals)))
                 and len(self.flexible_goals) == 5
                 and type(self.flexible_syndrome) is int
                 and self.flexible_syndrome >= 0
                 and type(self.flexible_index) is int
                 and self.flexible_index >= 0,
                 "concrete completion flexible address is malformed")
        _require(not (set(self.pair_goals) & set(self.flexible_goals)),
                 "concrete completion address repeats a goal role")


@dataclass(frozen=True, slots=True)
class RetainedSupportSample:
    """One concrete sample; never a surrogate for an exact word count."""

    word: tuple[int, ...]
    address: ConcreteCompletionAddress
    witness: TwoBufferSupportWitness

    def __post_init__(self) -> None:
        _require(type(self.word) is tuple
                 and self.word == tuple(sorted(set(self.word)))
                 and len(self.word) == 23,
                 "canonical support word is malformed")
        _require(type(self.address) is ConcreteCompletionAddress
                 and type(self.witness) is TwoBufferSupportWitness
                 and self.witness.word == self.word
                 and self.witness.core_ordinal == self.address.core_ordinal
                 and self.witness.buffer_goals == self.address.pair_goals
                 and self.witness.pair_xor == self.address.pair_xor
                 and self.witness.flexible_goals
                 == self.address.flexible_goals
                 and self.witness.flexible_syndrome
                 == self.address.flexible_syndrome,
                 "retained support sample disagrees with its lazy address")

    @property
    def word_sha256(self) -> str:
        return stable_digest({
            "schema": "plan11_retained_support_sample_word_v1",
            "word": list(self.word),
        })


@dataclass(frozen=True, slots=True)
class TwoBufferJoinFrontier:
    problem_sha256: str
    bucket_sha256: str
    unit_start: int
    unit_stop: int
    next_unit: int
    segment_sha256: str

    def __post_init__(self) -> None:
        _require(_is_digest(self.problem_sha256)
                 and _is_digest(self.bucket_sha256)
                 and _is_digest(self.segment_sha256),
                 "two-buffer frontier digest is malformed")
        _require(type(self.unit_start) is int and type(self.unit_stop) is int
                 and type(self.next_unit) is int
                 and 0 <= self.unit_start <= self.next_unit < self.unit_stop <= 21,
                 "two-buffer frontier interval is malformed")


@dataclass(frozen=True, slots=True)
class TwoBufferJoinResult:
    """Exact attrition ledger for one half-open sequence of V units.

    ``root_local_support_word_count`` is exact, not a retained-sample count.
    Within a fixed root a concrete word uniquely recovers its roles: goal pin
    separates the thirteen domains, flexible versus nonlinear profile
    separates ``W``, and seed-boundary incidence separates one-port ``U``
    from zero-port ``V``.  It therefore equals the concrete decorated
    completion count and is additive across core buckets and V units of that
    root.  It is *not* deduplicated across different residual roots.
    """

    problem_sha256: str
    root_ordinal: int
    bucket_sha256: str
    bucket_multiplicity: int
    unit_start: int
    unit_stop: int
    end: int
    pair_goal_compatible_count: int
    logical_pair_population: int
    size_compatible_pair_population: int
    buffer_left_checks: int
    buffer_candidate_checks: int
    demand_query_count: int
    pair_xor_low_band_count: int
    flexible_reachable_count: int
    pair_multiplicity_sum: int
    flexible_solution_sum: int
    decorated_completion_multiplicity: int
    root_local_support_word_count: int
    witness_replay_count: int
    retained_word_samples: tuple[RetainedSupportSample, ...]
    stop_reason: str | None

    def __post_init__(self) -> None:
        _require(_is_digest(self.problem_sha256)
                 and _is_digest(self.bucket_sha256)
                 and type(self.root_ordinal) is int
                 and self.root_ordinal >= 0
                 and type(self.bucket_multiplicity) is int
                 and self.bucket_multiplicity > 0,
                 "two-buffer result provenance is malformed")
        _require(type(self.unit_start) is int and type(self.unit_stop) is int
                 and type(self.end) is int
                 and 0 <= self.unit_start <= self.end <= self.unit_stop <= 21,
                 "two-buffer result interval is malformed")
        counters = (
            self.pair_goal_compatible_count,
            self.logical_pair_population,
            self.size_compatible_pair_population,
            self.buffer_left_checks,
            self.buffer_candidate_checks,
            self.demand_query_count,
            self.pair_xor_low_band_count,
            self.flexible_reachable_count,
            self.pair_multiplicity_sum,
            self.flexible_solution_sum,
            self.decorated_completion_multiplicity,
            self.root_local_support_word_count,
            self.witness_replay_count,
        )
        _require(all(type(value) is int and value >= 0 for value in counters),
                 "two-buffer result counters are malformed")
        _require(self.pair_goal_compatible_count == self.end - self.unit_start
                 and self.size_compatible_pair_population
                 <= self.logical_pair_population
                 and self.buffer_candidate_checks
                 <= self.size_compatible_pair_population
                 and self.demand_query_count
                 <= self.pair_xor_low_band_count
                 and self.pair_xor_low_band_count
                 <= self.buffer_candidate_checks
                 and self.flexible_reachable_count
                 <= self.pair_xor_low_band_count,
                 "two-buffer attrition counters are inconsistent")
        _require(self.root_local_support_word_count
                 == self.decorated_completion_multiplicity,
                 "root-local word count differs from the injective role count")
        _require(type(self.retained_word_samples) is tuple
                 and all(type(item) is RetainedSupportSample
                         for item in self.retained_word_samples)
                 and tuple((item.word, item.witness.provenance_sha256)
                           for item in self.retained_word_samples)
                 == tuple(sorted({
                     (item.word, item.witness.provenance_sha256)
                     for item in self.retained_word_samples
                 })),
                 "two-buffer retained samples are untyped, repeated, or reordered")
        _require(self.witness_replay_count
                 == len(self.retained_word_samples)
                 and (self.decorated_completion_multiplicity == 0)
                 == (not self.retained_word_samples),
                 "two-buffer witness and completion counts disagree")
        _require(all(
            sample.witness.problem_sha256 == self.problem_sha256
            and sample.witness.root_ordinal == self.root_ordinal
            and sample.witness.bucket_sha256 == self.bucket_sha256
            and sample.witness.core_ordinal == sample.address.core_ordinal
            for sample in self.retained_word_samples
        ), "two-buffer result retained a sample from another join")
        _require(self.stop_reason in (None, "unit_cap")
                 and ((self.end == self.unit_stop and self.stop_reason is None)
                      or (self.end < self.unit_stop
                          and self.stop_reason == "unit_cap")),
                 "two-buffer completion and stop reason disagree")

    @property
    def completed(self) -> bool:
        return self.end == self.unit_stop

    @property
    def logical_core_pair_population(self) -> int:
        return self.bucket_multiplicity * self.logical_pair_population

    @property
    def rooted_support_word_count(self) -> int:
        """Explicit alias warning that cross-root deduplication is separate."""

        return self.root_local_support_word_count

    @property
    def retained_sample_count(self) -> int:
        return len(self.retained_word_samples)

    def _segment_data(self) -> dict[str, object]:
        return {
            "schema": "plan11_two_buffer_join_segment_v1",
            "schema_version": TWO_BUFFER_SCHEMA_VERSION,
            "problem_sha256": self.problem_sha256,
            "root_ordinal": self.root_ordinal,
            "bucket_sha256": self.bucket_sha256,
            "bucket_multiplicity": self.bucket_multiplicity,
            "interval": [self.unit_start, self.unit_stop],
            "end": self.end,
            "pair_goal_compatible_count": self.pair_goal_compatible_count,
            "logical_pair_population": self.logical_pair_population,
            "size_compatible_pair_population": (
                self.size_compatible_pair_population
            ),
            "buffer_left_checks": self.buffer_left_checks,
            "buffer_candidate_checks": self.buffer_candidate_checks,
            "demand_query_count": self.demand_query_count,
            "pair_xor_low_band_count": self.pair_xor_low_band_count,
            "flexible_reachable_count": self.flexible_reachable_count,
            "pair_multiplicity_sum": self.pair_multiplicity_sum,
            "flexible_solution_sum": self.flexible_solution_sum,
            "decorated_completion_multiplicity": (
                self.decorated_completion_multiplicity
            ),
            "root_local_support_word_count": self.root_local_support_word_count,
            "witness_replay_count": self.witness_replay_count,
            "retained_word_samples": [[
                list(item.word), item.witness.provenance_sha256,
                item.address.core_ordinal, item.address.pair_index,
                item.address.flexible_index,
            ] for item in self.retained_word_samples],
        }

    @property
    def segment_sha256(self) -> str:
        return stable_digest(self._segment_data())

    @property
    def frontier(self) -> TwoBufferJoinFrontier | None:
        if self.completed:
            return None
        return TwoBufferJoinFrontier(
            self.problem_sha256, self.bucket_sha256,
            self.unit_start, self.unit_stop, self.end, self.segment_sha256,
        )


def _make_witness(
    problem: J1M6Problem,
    bucket: Plan11CoreBucket,
    core: J1M6Core,
    pair: tuple[SeedBoundaryZeroBuffer, SeedBoundaryZeroBuffer],
    flexible: FiveFlexibleFactor,
    flexible_bucket: FlexibleSyndromeBucket,
) -> TwoBufferSupportWitness:
    buffer_columns = tuple(item.column for item in pair)
    buffer_goals = tuple(item.goal for item in pair)
    indices = _support_indices(
        problem.root_ordinal, core.columns, pair,
        flexible_bucket.first_witness,
    )
    witness = TwoBufferSupportWitness(
        problem.problem_sha256,
        problem.root_ordinal,
        bucket.bucket_sha256,
        core.ordinal,
        fixed_anchor().indices,
        anchored_roots()[problem.root_ordinal].seed_indices,
        core.columns,
        core.goals,
        buffer_columns,  # type: ignore[arg-type]
        buffer_goals,  # type: ignore[arg-type]
        flexible_bucket.first_witness,
        flexible.goals,
        bucket.rho_mask,
        pair[0].junk_mask ^ pair[1].junk_mask,
        flexible_bucket.syndrome,
        tuple(sorted(indices)),
    )
    replay_support_witness(problem, bucket, witness)
    return witness


def _right_mask_index(
    factor: BufferPairFactor,
) -> dict[int, tuple[SeedBoundaryZeroBuffer, ...]]:
    grouped: dict[int, list[SeedBoundaryZeroBuffer]] = defaultdict(list)
    for buffer in factor.right_buffers:
        grouped[buffer.junk_mask].append(buffer)
    return {mask: tuple(rows) for mask, rows in grouped.items()}


def _solve_unit(
    problem: J1M6Problem,
    bucket: Plan11CoreBucket,
    core: J1M6Core,
    pair_factor: BufferPairFactor,
    flexible_factor: FiveFlexibleFactor,
    samples: list[RetainedSupportSample],
) -> tuple[int, int, int, int, int, int, int, int, int, int]:
    """Solve one V unit and return its strict attrition increments."""

    logical_pairs = pair_factor.pair_count
    left_size_counts = Counter(item.mask_size
                               for item in pair_factor.left_buffers)
    right_size_counts = Counter(item.mask_size
                                for item in pair_factor.right_buffers)
    size_compatible_pairs = sum(
        left_count * right_count
        for left_size, left_count in left_size_counts.items()
        for right_size, right_count in right_size_counts.items()
        if bucket.residual_weight <= left_size + right_size + 4
    )
    left_checks = 0
    candidate_checks = 0
    demand_queries = 0
    low_band = 0
    flexible_reachable = 0
    pair_multiplicity = 0
    flexible_solution_sum = 0
    decorated = 0
    right_sizes = tuple(sorted({item.mask_size
                                for item in pair_factor.right_buffers}))
    right_by_mask = _right_mask_index(pair_factor)

    # We still inspect literal right masks only after the size lower bound.
    # For present domains this is at most ~560 entries per surviving left,
    # while most low-band core/buffer combinations die before that scan.
    for left in pair_factor.left_buffers:
        left_checks += 1
        precursor = bucket.rho_mask ^ left.junk_mask
        if not any(abs(precursor.bit_count() - size) <= 4
                   for size in right_sizes):
            continue
        for right_mask, right_rows in right_by_mask.items():
            if abs(precursor.bit_count() - right_mask.bit_count()) > 4:
                continue
            candidate_checks += len(right_rows)
            syndrome = precursor ^ right_mask
            if syndrome.bit_count() not in FLEXIBLE_DEMAND_WEIGHTS:
                continue
            low_band += len(right_rows)
            demand_queries += 1
            flexible_bucket = flexible_factor.even_demands.query(syndrome)
            if flexible_bucket is None:
                continue
            flexible_reachable += len(right_rows)
            flexible_solution_sum += (
                len(right_rows) * flexible_bucket.solution_count
            )
            pair_multiplicity += len(right_rows)
            contribution = (bucket.multiplicity * len(right_rows)
                            * flexible_bucket.solution_count)
            decorated += contribution
            first_pair = min(
                ((left, right) for right in right_rows),
                key=lambda pair: (pair[0].column, pair[1].column),
            )
            if not samples:
                pair_profiles = profile_multiset(
                    (first_pair[0].profile, first_pair[1].profile)
                )
                pair_key = BufferPairKey(
                    pair_factor.goals,
                    first_pair[0].junk_mask ^ first_pair[1].junk_mask,
                    pair_profiles[3],
                    pair_profiles,
                )
                pair_index = next(
                    index for index, candidate in enumerate(
                        pair_factor.iter_concrete_pairs(
                            pair_key, max_pairs=sum(
                                row.multiplicity for row in pair_factor.query(
                                    pair_key.xor_mask,
                                    nu_222=pair_key.nu_222,
                                    profiles=pair_key.profiles,
                                )
                            ),
                        )
                    ) if candidate == first_pair
                )
                address = ConcreteCompletionAddress(
                    core.ordinal,
                    pair_factor.goals,
                    pair_key.xor_mask,
                    pair_key.nu_222,
                    pair_key.profiles,
                    pair_index,
                    flexible_factor.goals,
                    flexible_bucket.syndrome,
                    0,
                )
                witness = _make_witness(
                    problem, bucket, core, first_pair,
                    flexible_factor, flexible_bucket,
                )
                samples.append(RetainedSupportSample(
                    witness.word, address, witness,
                ))

    return (logical_pairs, size_compatible_pairs, left_checks,
            candidate_checks, demand_queries, low_band,
            flexible_reachable, pair_multiplicity, flexible_solution_sum,
            decorated)


def join_core_bucket(
    root_or_problem: int | AnchoredRoot | J1M6Problem,
    bucket: Plan11CoreBucket,
    *,
    start: int = 0,
    stop: int | None = None,
    max_units: int | None = None,
) -> TwoBufferJoinResult:
    """Run an exact demand-driven join on a half-open sequence of V units."""

    problem = _coerce_problem(root_or_problem)
    _validate_bucket(problem, bucket)
    partitions = goal_partitions(problem, bucket)
    unit_stop = len(partitions) if stop is None else stop
    _require(type(start) is int and type(unit_stop) is int
             and 0 <= start <= unit_stop <= len(partitions),
             "two-buffer unit interval is malformed")
    _require(max_units is None
             or (type(max_units) is int and max_units >= 0),
             "two-buffer unit cap is malformed")
    end = unit_stop if max_units is None else min(unit_stop, start + max_units)
    core = bucket.replay_first(problem)
    samples: list[RetainedSupportSample] = []
    totals = [0] * 10
    for ordinal in range(start, end):
        pair_goals, flexible_goals = partitions[ordinal]
        pairs = buffer_pair_factor(problem.root_ordinal, pair_goals)
        flexible = five_flexible_factor(problem, flexible_goals)
        increments = _solve_unit(
            problem, bucket, core, pairs, flexible, samples,
        )
        totals = [left + right for left, right in zip(totals, increments)]
    retained = tuple(sorted(samples, key=lambda item: (
        item.word, item.witness.provenance_sha256,
    )))
    return TwoBufferJoinResult(
        problem.problem_sha256,
        problem.root_ordinal,
        bucket.bucket_sha256,
        bucket.multiplicity,
        start,
        unit_stop,
        end,
        end - start,
        totals[0],
        totals[1],
        totals[2],
        totals[3],
        totals[4],
        totals[5],
        totals[6],
        totals[7],
        totals[8],
        totals[9],
        totals[9],
        len(retained),
        retained,
        None if end == unit_stop else "unit_cap",
    )


def resume_core_bucket_join(
    root_or_problem: int | AnchoredRoot | J1M6Problem,
    bucket: Plan11CoreBucket,
    frontier: TwoBufferJoinFrontier,
    *,
    completed_segment: TwoBufferJoinResult,
    max_units: int | None = None,
) -> TwoBufferJoinResult:
    """Resume exactly at the authenticated first unvisited V unit.

    A digest-shaped frontier is not sufficient by itself: the caller also
    supplies the completed prefix whose literal counters and retained sample
    state hash to ``frontier.segment_sha256``.  This prevents an in-range
    mutation of ``next_unit`` from silently skipping a unit.
    """

    problem = _coerce_problem(root_or_problem)
    _validate_bucket(problem, bucket)
    _require(type(frontier) is TwoBufferJoinFrontier
             and type(completed_segment) is TwoBufferJoinResult
             and frontier.problem_sha256 == problem.problem_sha256
             and frontier.bucket_sha256 == bucket.bucket_sha256
             and not completed_segment.completed
             and completed_segment.problem_sha256 == problem.problem_sha256
             and completed_segment.root_ordinal == problem.root_ordinal
             and completed_segment.bucket_sha256 == bucket.bucket_sha256
             and completed_segment.bucket_multiplicity == bucket.multiplicity
             and completed_segment.frontier == frontier
             and completed_segment.segment_sha256 == frontier.segment_sha256,
             "two-buffer resume received an unauthenticated frontier")
    return join_core_bucket(
        problem, bucket, start=frontier.next_unit, stop=frontier.unit_stop,
        max_units=max_units,
    )


def combine_core_bucket_joins(
    left: TwoBufferJoinResult,
    right: TwoBufferJoinResult,
) -> TwoBufferJoinResult:
    """Combine adjacent exact counts and deduplicate retained samples only."""

    _require(type(left) is TwoBufferJoinResult
             and type(right) is TwoBufferJoinResult
             and (left.problem_sha256, left.root_ordinal, left.bucket_sha256,
                  left.bucket_multiplicity, left.unit_stop)
             == (right.problem_sha256, right.root_ordinal, right.bucket_sha256,
                 right.bucket_multiplicity, right.unit_stop)
             and left.end == right.unit_start,
             "two-buffer join segments are foreign or nonadjacent")
    samples_by_key = {
        (sample.word, sample.witness.provenance_sha256): sample
        for result in (left, right) for sample in result.retained_word_samples
    }
    retained = tuple(samples_by_key[key] for key in sorted(samples_by_key))[:1]
    return TwoBufferJoinResult(
        left.problem_sha256,
        left.root_ordinal,
        left.bucket_sha256,
        left.bucket_multiplicity,
        left.unit_start,
        left.unit_stop,
        right.end,
        left.pair_goal_compatible_count + right.pair_goal_compatible_count,
        left.logical_pair_population + right.logical_pair_population,
        (left.size_compatible_pair_population
         + right.size_compatible_pair_population),
        left.buffer_left_checks + right.buffer_left_checks,
        left.buffer_candidate_checks + right.buffer_candidate_checks,
        left.demand_query_count + right.demand_query_count,
        left.pair_xor_low_band_count + right.pair_xor_low_band_count,
        left.flexible_reachable_count + right.flexible_reachable_count,
        left.pair_multiplicity_sum + right.pair_multiplicity_sum,
        left.flexible_solution_sum + right.flexible_solution_sum,
        (left.decorated_completion_multiplicity
         + right.decorated_completion_multiplicity),
        left.root_local_support_word_count
        + right.root_local_support_word_count,
        len(retained),
        retained,
        right.stop_reason,
    )


@dataclass(frozen=True, slots=True)
class BoundedConvolutionCount:
    """Count-only sparse result used by independent bounded controls."""

    logical_pair_population: int
    pair_xor_low_band_count: int
    flexible_reachable_count: int
    rooted_support_word_count: int

    def __post_init__(self) -> None:
        _require(all(type(value) is int and value >= 0 for value in (
            self.logical_pair_population,
            self.pair_xor_low_band_count,
            self.flexible_reachable_count,
            self.rooted_support_word_count,
        )) and self.pair_xor_low_band_count <= self.logical_pair_population
        and self.flexible_reachable_count <= self.pair_xor_low_band_count,
                 "bounded convolution counters are malformed")


def sparse_bounded_convolution_count(
    problem: J1M6Problem,
    bucket: Plan11CoreBucket,
    pair_factor: BufferPairFactor,
    flexible_factor: FiveFlexibleFactor,
    *,
    max_left_checks: int,
    max_right_checks: int,
) -> BoundedConvolutionCount:
    """Count a supplied small/real factor pair through the production join.

    Unlike :func:`direct_bounded_convolution`, this route never expands the
    flexible Cartesian product.  It is also witness-free, allowing synthetic
    mask fixtures to test the convolution arithmetic without claiming a
    literal U3 support word.
    """

    _validate_bucket(problem, bucket)
    _require(type(pair_factor) is BufferPairFactor
             and type(flexible_factor) is FiveFlexibleFactor
             and pair_factor.root_ordinal == problem.root_ordinal
             and flexible_factor.root_ordinal == problem.root_ordinal,
             "sparse bounded convolution received foreign factors")
    _require(set(pair_factor.goals).isdisjoint(flexible_factor.goals)
             and set(bucket.used_goals).isdisjoint(
                 set(pair_factor.goals) | set(flexible_factor.goals)
             )
             and (set(bucket.used_goals) | set(pair_factor.goals)
                  | set(flexible_factor.goals))
             == set(problem.unmatched_goals),
             "sparse bounded factors do not partition the root goals")
    _require(type(max_left_checks) is int
             and max_left_checks >= len(pair_factor.left_buffers)
             and type(max_right_checks) is int
             and max_right_checks >= pair_factor.pair_count,
             "sparse bounded convolution exceeds its declared check bounds")
    low_band = 0
    reachable = 0
    rooted = 0
    right_sizes = tuple(sorted({item.mask_size
                                for item in pair_factor.right_buffers}))
    right_by_mask = _right_mask_index(pair_factor)
    for left in pair_factor.left_buffers:
        precursor = bucket.rho_mask ^ left.junk_mask
        if not any(abs(precursor.bit_count() - size) <= 4
                   for size in right_sizes):
            continue
        for right_mask, rows in right_by_mask.items():
            syndrome = precursor ^ right_mask
            if syndrome.bit_count() not in FLEXIBLE_DEMAND_WEIGHTS:
                continue
            low_band += len(rows)
            coefficient = flexible_factor.even_demands.query(syndrome)
            if coefficient is None:
                continue
            reachable += len(rows)
            rooted += (bucket.multiplicity * len(rows)
                       * coefficient.solution_count)
    return BoundedConvolutionCount(
        pair_factor.pair_count, low_band, reachable, rooted,
    )


def direct_bounded_convolution(
    problem: J1M6Problem,
    bucket: Plan11CoreBucket,
    pair_factor: BufferPairFactor,
    flexible_factor: FiveFlexibleFactor,
    *,
    max_pair_checks: int,
    max_flexible_choices: int,
) -> tuple[int, int]:
    """Independent literal Cartesian reference for synthetic/small controls.

    Returns ``(decorated_multiplicity, distinct_words)``.  Bounds are checked
    before execution so this route cannot accidentally enumerate a real
    Plan-11 ``25^5`` product.
    """

    _validate_bucket(problem, bucket)
    _require(bucket.multiplicity == 1,
             "direct Cartesian control requires one concrete core; aggregate "
             "bucket preimages need the lazy production cursor")
    _require(type(pair_factor) is BufferPairFactor
             and type(flexible_factor) is FiveFlexibleFactor
             and pair_factor.root_ordinal == problem.root_ordinal
             and flexible_factor.root_ordinal == problem.root_ordinal,
             "direct convolution received foreign factors")
    _require(set(pair_factor.goals).isdisjoint(flexible_factor.goals)
             and set(bucket.used_goals).isdisjoint(
                 set(pair_factor.goals) | set(flexible_factor.goals)
             )
             and (set(bucket.used_goals) | set(pair_factor.goals)
                  | set(flexible_factor.goals))
             == set(problem.unmatched_goals),
             "direct convolution factors do not partition the root goals")
    _require(type(max_pair_checks) is int
             and max_pair_checks >= pair_factor.pair_count
             and type(max_flexible_choices) is int
             and max_flexible_choices >= flexible_factor.augmentation,
             "direct convolution exceeds its declared Cartesian bounds")
    core = bucket.replay_first(problem)
    decorated = 0
    words: set[tuple[int, ...]] = set()
    for left, right in product(
        pair_factor.left_buffers, pair_factor.right_buffers,
    ):
        pair_xor = left.junk_mask ^ right.junk_mask
        for choices in product(
            *(domain.options for domain in flexible_factor.domains)
        ):
            syndrome = _xor_masks(option.junk_mask for option in choices)
            if bucket.rho_mask ^ pair_xor ^ syndrome:
                continue
            decorated += 1
            indices = _support_indices(
                problem.root_ordinal, core.columns, (left, right),
                tuple(option.column for option in choices),
            )
            words.add(tuple(sorted(indices)))
    return decorated, len(words)


__all__ = [
    "BoundedConvolutionCount",
    "ConcreteCompletionAddress",
    "FLEXIBLE_DEMAND_WEIGHTS",
    "RetainedSupportSample",
    "TWO_BUFFER_SCHEMA_VERSION",
    "TwoBufferError",
    "TwoBufferJoinFrontier",
    "TwoBufferJoinResult",
    "TwoBufferSupportWitness",
    "combine_core_bucket_joins",
    "core_preimage_at",
    "direct_bounded_convolution",
    "goal_partitions",
    "flexible_witness_at",
    "iter_bucket_cores",
    "join_core_bucket",
    "replay_completion_address",
    "replay_support_witness",
    "resume_core_bucket_join",
    "sparse_bounded_convolution_count",
]
