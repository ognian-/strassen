"""Exact aggregated six-port residual census for Plan 11.

Plan 10 retained every low-residual :class:`~u3_j1m6.J1M6Core` because its
threshold-12 locus was small.  Plan 11 raises the necessary precursor bound
to eighteen.  This module traverses the *same* canonical six-port ordinal
order and applies the same permanent-bit pruning, but aggregates accepted
leaves immediately by

``(root, used goals, full residual, weight, nu_c, port profiles)``.

Each bucket retains an exact concrete multiplicity and the first literal core
tuple.  The first ordinal is an honest replay cursor through ``core_at``; it
is not a hash standing in for a witness.  No buffer-pair or flexible choice is
constructed here.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from typing import Iterable, Sequence

from u3_anchor import AnchoredRoot, anchored_roots
from u3_branch import stable_digest
from u3_j1m6 import (
    J1M6Core,
    J1M6Problem,
    NONLINEAR_PROFILES,
    core_at,
    permanent_residual_lower_bound,
    problem_from_root,
    transversal_count,
)


PLAN11_RESIDUAL_THRESHOLD = 18
PLAN11_ACCEPTED_WEIGHTS = (8, 10, 12, 14, 16, 18)
PROFILE_ORDER = ("122", "212", "221", "222")


class Plan11CoreError(ValueError):
    """A Plan-11 core bucket, census, or replay is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan11CoreError(message)


def _is_digest(value: object) -> bool:
    return (
        type(value) is str
        and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _mask_cells(mask: int) -> tuple[int, ...]:
    _require(type(mask) is int and mask >= 0, "residual mask is malformed")
    output = []
    value = mask
    while value:
        bit = value & -value
        output.append(bit.bit_length() - 1)
        value ^= bit
    return tuple(output)


def _xor_union(masks: Iterable[int]) -> int:
    output = 0
    for mask in masks:
        output |= mask
    return output


def _normalized_weights(
    residual_threshold: int,
    accepted_weights: Sequence[int] | None,
) -> tuple[int, ...]:
    _require(
        type(residual_threshold) is int and residual_threshold >= 0,
        "residual threshold must be a nonnegative integer",
    )
    if accepted_weights is None:
        # Match u3_j1m6.traverse_six_port_cores exactly.  The fixed Plan-11
        # entry point below supplies its narrower even-weight tuple.
        return tuple(range(residual_threshold + 1))
    typed = tuple(accepted_weights)
    _require(
        typed == tuple(sorted(set(typed)))
        and all(
            type(weight) is int and 0 <= weight <= residual_threshold
            for weight in typed
        ),
        "accepted residual weights are noncanonical or outside the threshold",
    )
    return typed


def _coerce_problem(
    root_or_problem: int | AnchoredRoot | J1M6Problem,
) -> J1M6Problem:
    if type(root_or_problem) is J1M6Problem:
        roots = anchored_roots()
        _require(0 <= root_or_problem.root_ordinal < len(roots),
                 "six-port problem root ordinal is outside the atlas")
        canonical = problem_from_root(roots[root_or_problem.root_ordinal])
        _require(root_or_problem == canonical,
                 "six-port census rejected a noncanonical root problem")
        return canonical
    roots = anchored_roots()
    if type(root_or_problem) is int:
        _require(
            0 <= root_or_problem < len(roots),
            "root ordinal lies outside the anchored-root atlas",
        )
        return problem_from_root(roots[root_or_problem])
    _require(
        type(root_or_problem) is AnchoredRoot,
        "core census requires a root ordinal, anchored root, or J.1m6 problem",
    )
    canonical = roots[root_or_problem.ordinal]
    _require(canonical == root_or_problem, "core census rejected a forged root")
    return problem_from_root(canonical)


@dataclass(frozen=True, slots=True)
class Plan11CoreBucket:
    """One exact sparse coefficient of ``C_R(U,rho,nu_c)``.

    ``profiles`` and all ``first_*`` tuples follow the six sorted physical
    port cells.  ``used_goals`` is the corresponding unordered set in sorted
    form.  Different port-to-goal assignments may contribute to one bucket;
    ``multiplicity`` counts them and ``first_goal_assignment`` retains the
    canonical first concrete assignment.
    """

    problem_sha256: str
    root_ordinal: int
    used_goals: tuple[int, ...]
    rho_mask: int
    residual_weight: int
    nu_c: int
    profiles: tuple[str, ...]
    multiplicity: int
    first_ordinal: int
    first_columns: tuple[int, ...]
    first_goal_assignment: tuple[int, ...]
    first_core_sha256: str

    def __post_init__(self) -> None:
        _require(_is_digest(self.problem_sha256), "bucket problem digest is malformed")
        _require(
            type(self.root_ordinal) is int and self.root_ordinal >= 0,
            "bucket root ordinal is malformed",
        )
        _require(
            self.used_goals == tuple(sorted(set(self.used_goals)))
            and len(self.used_goals) == 6,
            "bucket used-goal set is not six canonical goals",
        )
        _require(
            type(self.rho_mask) is int
            and self.rho_mask >= 0
            and type(self.residual_weight) is int
            and self.residual_weight == self.rho_mask.bit_count(),
            "bucket residual mask and weight disagree",
        )
        _require(
            type(self.profiles) is tuple
            and len(self.profiles) == 6
            and all(profile in NONLINEAR_PROFILES for profile in self.profiles)
            and type(self.nu_c) is int
            and self.nu_c == self.profiles.count("222"),
            "bucket profile tuple and nu_c disagree",
        )
        _require(
            type(self.multiplicity) is int and self.multiplicity > 0,
            "bucket multiplicity must be positive",
        )
        _require(
            type(self.first_ordinal) is int and self.first_ordinal >= 0,
            "bucket first ordinal is malformed",
        )
        _require(
            type(self.first_columns) is tuple
            and len(self.first_columns) == len(set(self.first_columns)) == 6
            and all(type(column) is int and column >= 0
                    for column in self.first_columns),
            "bucket first column tuple is malformed",
        )
        _require(
            type(self.first_goal_assignment) is tuple
            and len(self.first_goal_assignment) == 6
            and tuple(sorted(self.first_goal_assignment)) == self.used_goals,
            "bucket first port-to-goal assignment disagrees with U",
        )
        _require(
            _is_digest(self.first_core_sha256),
            "bucket first-core digest is malformed",
        )

    @property
    def nu_222(self) -> int:
        """Compatibility name for the Plan-9/10 core grading."""

        return self.nu_c

    @property
    def profile_counts(self) -> tuple[int, int, int, int]:
        return tuple(self.profiles.count(profile) for profile in PROFILE_ORDER)  # type: ignore[return-value]

    @property
    def key(self) -> tuple[object, ...]:
        return (
            self.root_ordinal,
            self.used_goals,
            self.rho_mask,
            self.residual_weight,
            self.nu_c,
            self.profiles,
        )

    @property
    def replay_cursor(self) -> int:
        return self.first_ordinal

    @property
    def bucket_sha256(self) -> str:
        return stable_digest(self.to_data())

    def matches(self, core: J1M6Core) -> bool:
        """Whether a literal core contributes to this aggregate bucket."""

        return (
            type(core) is J1M6Core
            and core.problem_sha256 == self.problem_sha256
            and core.root_ordinal == self.root_ordinal
            and tuple(sorted(core.goals)) == self.used_goals
            and core.rho_mask == self.rho_mask
            and core.rho_mask.bit_count() == self.residual_weight
            and core.nu_222 == self.nu_c
            and tuple(choice.profile for choice in core.choices) == self.profiles
        )

    def replay_first(self, problem: J1M6Problem) -> J1M6Core:
        """Unrank and verify the bucket's first concrete tuple literally."""

        _require(
            type(problem) is J1M6Problem
            and problem.problem_sha256 == self.problem_sha256
            and problem.root_ordinal == self.root_ordinal,
            "bucket replay received a foreign six-port problem",
        )
        core = core_at(problem, self.first_ordinal)
        _require(self.matches(core), "first ordinal no longer lies in its bucket")
        _require(
            core.columns == self.first_columns
            and core.goals == self.first_goal_assignment
            and core.core_sha256 == self.first_core_sha256,
            "first ordinal does not reconstruct the retained literal tuple",
        )
        return core

    def to_data(self) -> dict[str, object]:
        return {
            "schema": "plan11_six_core_bucket_v1",
            "problem_sha256": self.problem_sha256,
            "root_ordinal": self.root_ordinal,
            "used_goals": list(self.used_goals),
            "rho_cells": list(_mask_cells(self.rho_mask)),
            "residual_weight": self.residual_weight,
            "nu_c": self.nu_c,
            "profiles": list(self.profiles),
            "profile_counts": list(self.profile_counts),
            "multiplicity": self.multiplicity,
            "first_ordinal": self.first_ordinal,
            "first_columns": list(self.first_columns),
            "first_goal_assignment": list(self.first_goal_assignment),
            "first_core_sha256": self.first_core_sha256,
        }


@dataclass(slots=True)
class _BucketAccumulator:
    multiplicity: int
    first: J1M6Core


@dataclass(frozen=True, slots=True)
class Plan11CoreCensus:
    """One exact half-open ordinal census, aggregated without lossy counts."""

    problem_sha256: str
    root_ordinal: int
    start: int
    stop: int
    total_core_count: int
    residual_threshold: int
    accepted_weights: tuple[int, ...]
    use_permanent_prune: bool
    processed_core_count: int
    visited_leaf_count: int
    permanent_pruned_core_count: int
    retained_core_count: int
    buckets: tuple[Plan11CoreBucket, ...]
    residual_weight_histogram: tuple[tuple[int, int], ...]
    weight_nu_c_histogram: tuple[tuple[int, int, int], ...]
    transitions: int

    def __post_init__(self) -> None:
        _require(
            _is_digest(self.problem_sha256)
            and type(self.root_ordinal) is int
            and self.root_ordinal >= 0,
            "core census identity is malformed",
        )
        _require(
            type(self.start) is int
            and type(self.stop) is int
            and type(self.total_core_count) is int
            and 0 <= self.start <= self.stop <= self.total_core_count,
            "core census interval is malformed",
        )
        _require(
            self.accepted_weights
            == _normalized_weights(self.residual_threshold, self.accepted_weights)
            and type(self.use_permanent_prune) is bool,
            "core census residual configuration is malformed",
        )
        _require(
            all(
                type(value) is int and value >= 0
                for value in (
                    self.processed_core_count,
                    self.visited_leaf_count,
                    self.permanent_pruned_core_count,
                    self.retained_core_count,
                    self.transitions,
                )
            )
            and self.processed_core_count == self.stop - self.start
            and self.visited_leaf_count + self.permanent_pruned_core_count
            == self.processed_core_count,
            "core census coverage counters do not close",
        )
        _require(
            type(self.buckets) is tuple
            and all(type(bucket) is Plan11CoreBucket for bucket in self.buckets)
            and tuple(bucket.key for bucket in self.buckets)
            == tuple(sorted({bucket.key for bucket in self.buckets})),
            "core census buckets are untyped, duplicated, or noncanonical",
        )
        _require(
            all(
                bucket.problem_sha256 == self.problem_sha256
                and bucket.root_ordinal == self.root_ordinal
                and self.start <= bucket.first_ordinal < self.stop
                and bucket.residual_weight in self.accepted_weights
                and bucket.residual_weight <= self.residual_threshold
                for bucket in self.buckets
            )
            and sum(bucket.multiplicity for bucket in self.buckets)
            == self.retained_core_count
            and self.retained_core_count <= self.visited_leaf_count,
            "core census buckets do not match the covered retained population",
        )
        expected_weight = Counter()
        expected_weight_nu = Counter()
        for bucket in self.buckets:
            expected_weight[bucket.residual_weight] += bucket.multiplicity
            expected_weight_nu[(bucket.residual_weight, bucket.nu_c)] += (
                bucket.multiplicity
            )
        _require(
            self.residual_weight_histogram
            == tuple(sorted(expected_weight.items()))
            and self.weight_nu_c_histogram
            == tuple(
                (weight, nu_c, count)
                for (weight, nu_c), count in sorted(expected_weight_nu.items())
            ),
            "core census histograms disagree with exact bucket multiplicities",
        )

    @property
    def complete_root(self) -> bool:
        return self.start == 0 and self.stop == self.total_core_count

    @property
    def bucket_count(self) -> int:
        return len(self.buckets)

    @property
    def census_sha256(self) -> str:
        return stable_digest(self.to_data())

    def to_data(self) -> dict[str, object]:
        return {
            "schema": "plan11_six_core_census_v1",
            "problem_sha256": self.problem_sha256,
            "root_ordinal": self.root_ordinal,
            "interval": [self.start, self.stop],
            "total_core_count": self.total_core_count,
            "residual_threshold": self.residual_threshold,
            "accepted_weights": list(self.accepted_weights),
            "use_permanent_prune": self.use_permanent_prune,
            "processed_core_count": self.processed_core_count,
            "visited_leaf_count": self.visited_leaf_count,
            "permanent_pruned_core_count": self.permanent_pruned_core_count,
            "retained_core_count": self.retained_core_count,
            "bucket_count": self.bucket_count,
            "residual_weight_histogram": [
                list(row) for row in self.residual_weight_histogram
            ],
            "weight_nu_c_histogram": [
                list(row) for row in self.weight_nu_c_histogram
            ],
            "buckets": [bucket.to_data() for bucket in self.buckets],
            # Transitions are operational rather than part of the scientific
            # digest in Plan 10, but this standalone census deliberately
            # reports them for route comparisons.  Consumers should not
            # transport this field across roots.
            "transitions": self.transitions,
        }


def _bucket_from_core(core: J1M6Core, multiplicity: int) -> Plan11CoreBucket:
    return Plan11CoreBucket(
        core.problem_sha256,
        core.root_ordinal,
        tuple(sorted(core.goals)),
        core.rho_mask,
        core.rho_mask.bit_count(),
        core.nu_222,
        tuple(choice.profile for choice in core.choices),
        multiplicity,
        core.ordinal,
        core.columns,
        core.goals,
        core.core_sha256,
    )


def aggregate_six_port_cores(
    root_or_problem: int | AnchoredRoot | J1M6Problem,
    *,
    start: int = 0,
    stop: int | None = None,
    residual_threshold: int = PLAN11_RESIDUAL_THRESHOLD,
    accepted_weights: Sequence[int] | None = PLAN11_ACCEPTED_WEIGHTS,
    use_permanent_prune: bool = True,
) -> Plan11CoreCensus:
    """Traverse and aggregate one exact half-open six-core interval.

    Canonical ordinal order and the permanent-bit lower bound are identical
    to ``u3_j1m6.traverse_six_port_cores``.  Accepted leaves are folded into
    sparse buckets immediately; only the first concrete core per bucket is
    retained.
    """

    problem = _coerce_problem(root_or_problem)
    # The immutable problem digest serializes every option.  Reuse it across
    # accepted leaves; recomputing it in a large threshold-18 stratum can cost
    # more than the residual traversal itself.
    problem_sha256 = problem.problem_sha256
    total = transversal_count(problem)
    end = total if stop is None else stop
    _require(
        type(start) is int
        and type(end) is int
        and 0 <= start <= end <= total,
        "core census interval lies outside the transversal population",
    )
    weights = _normalized_weights(residual_threshold, accepted_weights)
    _require(type(use_permanent_prune) is bool, "permanent-prune flag is malformed")

    goal_bit = {
        goal: 1 << ordinal
        for ordinal, goal in enumerate(problem.unmatched_goals)
    }

    @lru_cache(maxsize=None)
    def suffix_count(layer: int, used: int) -> int:
        if layer == len(problem.port_domains):
            return 1
        return sum(
            suffix_count(layer + 1, used | goal_bit[option.goal])
            for option in problem.port_domains[layer].options
            if not used & goal_bit[option.goal]
        )

    suffix_union = [0] * (len(problem.port_domains) + 1)
    for layer in range(len(problem.port_domains) - 1, -1, -1):
        suffix_union[layer] = suffix_union[layer + 1] | _xor_union(
            option.off_port_mask
            for option in problem.port_domains[layer].options
        )

    ordinal = 0
    visited = 0
    pruned = 0
    transitions = 0
    choices = []
    accumulators: dict[tuple[object, ...], _BucketAccumulator] = {}

    def visit(layer: int, used: int, partial_xor: int) -> None:
        nonlocal ordinal, visited, pruned, transitions
        if ordinal >= end:
            return
        if layer == len(problem.port_domains):
            current = ordinal
            ordinal += 1
            if current < start:
                return
            visited += 1
            weight = partial_xor.bit_count()
            if weight not in weights:
                return
            typed_choices = tuple(choices)
            profiles = tuple(choice.profile for choice in typed_choices)
            used_goals = tuple(sorted(choice.goal for choice in typed_choices))
            key = (
                problem.root_ordinal,
                used_goals,
                partial_xor,
                weight,
                profiles.count("222"),
                profiles,
            )
            accumulator = accumulators.get(key)
            if accumulator is None:
                core = J1M6Core(
                    problem_sha256,
                    problem.root_ordinal,
                    current,
                    typed_choices,
                    partial_xor,
                )
                accumulators[key] = _BucketAccumulator(1, core)
            else:
                accumulator.multiplicity += 1
            return

        domain = problem.port_domains[layer]
        for option in domain.options:
            bit = goal_bit[option.goal]
            if used & bit:
                continue
            next_used = used | bit
            branch_size = suffix_count(layer + 1, next_used)
            branch_start = ordinal
            branch_stop = branch_start + branch_size
            if branch_stop <= start:
                ordinal = branch_stop
                continue
            if branch_start >= end:
                return
            transitions += 1
            next_xor = partial_xor ^ option.off_port_mask
            covered = max(0, min(branch_stop, end) - max(branch_start, start))
            if (
                use_permanent_prune
                and permanent_residual_lower_bound(
                    next_xor, suffix_union[layer + 1]
                )
                > residual_threshold
            ):
                pruned += covered
                ordinal = branch_stop
                if ordinal >= end:
                    return
                continue
            choices.append(option)
            visit(layer + 1, next_used, next_xor)
            choices.pop()
            if ordinal >= end:
                return

    if start != end:
        visit(0, 0, 0)
    else:
        ordinal = end
    processed = end - start
    _require(
        visited + pruned == processed,
        "aggregated traversal did not account for its complete interval",
    )

    buckets = tuple(sorted(
        (
            _bucket_from_core(accumulator.first, accumulator.multiplicity)
            for accumulator in accumulators.values()
        ),
        key=lambda bucket: bucket.key,
    ))
    weight_histogram = Counter()
    weight_nu_histogram = Counter()
    for bucket in buckets:
        weight_histogram[bucket.residual_weight] += bucket.multiplicity
        weight_nu_histogram[(bucket.residual_weight, bucket.nu_c)] += (
            bucket.multiplicity
        )
    retained = sum(bucket.multiplicity for bucket in buckets)
    return Plan11CoreCensus(
        problem_sha256,
        problem.root_ordinal,
        start,
        end,
        total,
        residual_threshold,
        weights,
        use_permanent_prune,
        processed,
        visited,
        pruned,
        retained,
        buckets,
        tuple(sorted(weight_histogram.items())),
        tuple(
            (weight, nu_c, count)
            for (weight, nu_c), count in sorted(weight_nu_histogram.items())
        ),
        transitions,
    )


@lru_cache(maxsize=128)
def _cached_plan11_core_census(
    root_ordinal: int, start: int, stop: int,
) -> Plan11CoreCensus:
    return aggregate_six_port_cores(
        root_ordinal,
        start=start,
        stop=stop,
        residual_threshold=PLAN11_RESIDUAL_THRESHOLD,
        accepted_weights=PLAN11_ACCEPTED_WEIGHTS,
    )


def plan11_core_census(
    root_or_problem: int | AnchoredRoot | J1M6Problem,
    *,
    start: int = 0,
    stop: int | None = None,
) -> Plan11CoreCensus:
    """Fixed Plan-11 threshold-18 entry point."""

    problem = _coerce_problem(root_or_problem)
    total = transversal_count(problem)
    end = total if stop is None else stop
    _require(type(start) is int and type(end) is int
             and 0 <= start <= end <= total,
             "Plan-11 census interval lies outside the root transversal")
    return _cached_plan11_core_census(problem.root_ordinal, start, end)


def verify_plan11_core_census(
    root_or_problem: int | AnchoredRoot | J1M6Problem,
    census: Plan11CoreCensus,
) -> bool:
    """Compare a supplied census with the deterministic literal producer."""

    problem = _coerce_problem(root_or_problem)
    _require(type(census) is Plan11CoreCensus
             and census.root_ordinal == problem.root_ordinal
             and census.problem_sha256 == problem.problem_sha256,
             "Plan-11 census belongs to another literal root problem")
    canonical = plan11_core_census(
        problem, start=census.start, stop=census.stop,
    )
    _require(census == canonical,
             "supplied Plan-11 census differs from canonical enumeration")
    return verify_core_census(problem, census)


def verify_core_census(
    root_or_problem: int | AnchoredRoot | J1M6Problem,
    census: Plan11CoreCensus,
) -> bool:
    """Replay every bucket's concrete first ordinal through ``core_at``."""

    problem = _coerce_problem(root_or_problem)
    _require(
        type(census) is Plan11CoreCensus
        and census.problem_sha256 == problem.problem_sha256
        and census.root_ordinal == problem.root_ordinal
        and census.total_core_count == transversal_count(problem),
        "core census belongs to another root problem",
    )
    for bucket in census.buckets:
        bucket.replay_first(problem)
    return True


def literal_interval_reference(
    root_or_problem: int | AnchoredRoot | J1M6Problem,
    *,
    start: int,
    stop: int,
    residual_threshold: int = PLAN11_RESIDUAL_THRESHOLD,
    accepted_weights: Sequence[int] | None = PLAN11_ACCEPTED_WEIGHTS,
) -> tuple[Plan11CoreBucket, ...]:
    """Independent ordinal-unranking aggregate for bounded test intervals."""

    problem = _coerce_problem(root_or_problem)
    total = transversal_count(problem)
    _require(
        type(start) is int and type(stop) is int and 0 <= start <= stop <= total,
        "literal reference interval lies outside the transversal population",
    )
    weights = _normalized_weights(residual_threshold, accepted_weights)
    accumulators: dict[tuple[object, ...], _BucketAccumulator] = {}
    for ordinal in range(start, stop):
        core = core_at(problem, ordinal)
        weight = core.rho_mask.bit_count()
        if weight not in weights:
            continue
        profiles = tuple(choice.profile for choice in core.choices)
        key = (
            problem.root_ordinal,
            tuple(sorted(core.goals)),
            core.rho_mask,
            weight,
            core.nu_222,
            profiles,
        )
        accumulator = accumulators.get(key)
        if accumulator is None:
            accumulators[key] = _BucketAccumulator(1, core)
        else:
            accumulator.multiplicity += 1
    return tuple(sorted(
        (
            _bucket_from_core(accumulator.first, accumulator.multiplicity)
            for accumulator in accumulators.values()
        ),
        key=lambda bucket: bucket.key,
    ))


__all__ = [
    "PLAN11_ACCEPTED_WEIGHTS",
    "PLAN11_RESIDUAL_THRESHOLD",
    "PROFILE_ORDER",
    "Plan11CoreBucket",
    "Plan11CoreCensus",
    "Plan11CoreError",
    "aggregate_six_port_cores",
    "literal_interval_reference",
    "plan11_core_census",
    "verify_plan11_core_census",
    "verify_core_census",
]
