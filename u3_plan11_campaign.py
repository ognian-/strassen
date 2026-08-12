"""Deterministic campaign layer for Plan 11's two-buffer convolution.

The native atomic unit is one complete aggregate six-core bucket.  A cap
never commits a partial 21-partition join.  Complete-root results alone can
be translated into the concrete-core interval records used by the atlas;
partial aggregate-bucket frontiers retain their native type.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Callable, Iterable, Sequence

from plan11_records import (
    FROZEN_CAMPAIGN_CAPS_DATA,
    PLAN11_CAMPAIGN_CONFIGURATION_SHA256,
    PLAN11_REPRESENTATIVE_SHARD_SHA256,
    PLAN11_ROOT_COUNT,
    Plan11Attrition,
    Plan11Manifest,
    Plan11ResourceCaps,
    Plan11SupportResult,
    Plan11SupportWitnessAddress,
    Plan11WorkUnit,
)
from u3_anchor import AnchoredRoot, anchored_roots, fixed_anchor, low_edges
from u3_branch import stable_digest
from u3_j1m6 import J1M6Problem, problem_from_root
from u3_j1m7_buffers import root_buffer_catalog
from u3_j1m8_factors import (
    buffer_pair_factor,
    five_flexible_factor,
    root_flexible_catalog_sha256,
)
from u3_j1m8_two_buffer import (
    RetainedSupportSample,
    TwoBufferJoinResult,
    join_core_bucket,
)
from u3_compiler import compile_columns, raw_dictionary
from u3_plan10_transport import anchor_root_transports
from u3_plan11_core import (
    PLAN11_ACCEPTED_WEIGHTS,
    PLAN11_RESIDUAL_THRESHOLD,
    Plan11CoreCensus,
    Plan11CoreError,
    plan11_core_census,
    verify_plan11_core_census,
)
from u3_plan11_transport import plan11_transport_report
from u3_margin_core import widened_margin_domains


class Plan11CampaignError(ValueError):
    """A campaign input, frontier, combination, or frozen sidecar changed."""


def _canonical_census_matches(
    problem: J1M6Problem, census: Plan11CoreCensus,
) -> bool:
    try:
        return verify_plan11_core_census(problem, census)
    except Plan11CoreError:
        return False


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan11CampaignError(message)


@dataclass(frozen=True, slots=True)
class CampaignCaps:
    """Operational bucket cap; it is never a mathematical assumption."""

    maximum_buckets: int = 100_000
    maximum_buffer_left_checks: int = 1_000_000_000
    maximum_demand_queries: int = 10_000_000_000
    maximum_candidate_checks: int = 1_000_000_000
    maximum_support_words: int = 1_000_000_000_000_000_000

    def __post_init__(self) -> None:
        _require(all(type(getattr(self, field)) is int
                     and getattr(self, field) >= 0
                     for field in self.__dataclass_fields__),
                 "campaign cap is malformed")

    def to_data(self) -> dict[str, int]:
        return {field: getattr(self, field) for field in self.__dataclass_fields__}

    @property
    def configuration_sha256(self) -> str:
        return stable_digest({
            "schema": "plan11_campaign_caps_v1",
            "atomic_unit": "one_complete_aggregate_six_core_bucket",
            "caps": self.to_data(),
        })


FROZEN_CAMPAIGN_CAPS = CampaignCaps()
_require(FROZEN_CAMPAIGN_CAPS.to_data() == FROZEN_CAMPAIGN_CAPS_DATA
         and FROZEN_CAMPAIGN_CAPS.configuration_sha256
         == PLAN11_CAMPAIGN_CONFIGURATION_SHA256,
         "campaign caps diverged from the Plan-11 manifest")


@dataclass(frozen=True, slots=True)
class CampaignMathematicalCounts:
    processed_core_count: int = 0
    pruned_core_count: int = 0
    visited_leaf_count: int = 0
    six_core_band_count: int = 0
    pair_size_compatible_count: int = 0
    logical_pair_population: int = 0
    pair_xor_low_band_count: int = 0
    flexible_reachable_count: int = 0
    decorated_completion_count: int = 0
    root_local_support_word_count: int = 0

    def __post_init__(self) -> None:
        values = tuple(getattr(self, field) for field in self.__dataclass_fields__)
        _require(all(type(value) is int and value >= 0 for value in values),
                 "campaign mathematical count is malformed")
        _require(self.pruned_core_count + self.visited_leaf_count
                 == self.processed_core_count,
                 "campaign core counts do not close")
        _require(self.six_core_band_count <= self.visited_leaf_count,
                 "campaign capacity count exceeds visited leaves")
        _require(self.pair_xor_low_band_count
                 <= self.pair_size_compatible_count,
                 "campaign pair-XOR count exceeds compatible pairs")
        _require(self.pair_size_compatible_count <= self.logical_pair_population,
                 "campaign compatible pairs exceed the projected population")
        _require(self.flexible_reachable_count <= self.pair_xor_low_band_count,
                 "campaign flexible count exceeds aligned pairs")
        _require(self.root_local_support_word_count
                 == self.decorated_completion_count,
                 "root-local support count is not the exact decorated count")
        _require((self.flexible_reachable_count == 0)
                 == (self.decorated_completion_count == 0),
                 "campaign flexible/support emptiness disagrees")

    def __add__(self, other: "CampaignMathematicalCounts") -> "CampaignMathematicalCounts":
        _require(type(other) is CampaignMathematicalCounts,
                 "campaign mathematical counts are untyped")
        return CampaignMathematicalCounts(**{
            field: getattr(self, field) + getattr(other, field)
            for field in self.__dataclass_fields__
        })

    def to_data(self) -> dict[str, int]:
        return {field: getattr(self, field) for field in self.__dataclass_fields__}


@dataclass(frozen=True, slots=True)
class CampaignExecutionCounts:
    completed_bucket_count: int = 0
    buffer_left_check_count: int = 0
    demand_query_count: int = 0
    indexed_candidate_check_count: int = 0
    target_replay_count: int = 0
    core_transitions: int = 0
    peak_states: int = 0

    def __post_init__(self) -> None:
        values = tuple(getattr(self, field) for field in self.__dataclass_fields__)
        _require(all(type(value) is int and value >= 0 for value in values),
                 "campaign execution count is malformed")

    def __add__(self, other: "CampaignExecutionCounts") -> "CampaignExecutionCounts":
        _require(type(other) is CampaignExecutionCounts,
                 "campaign execution counts are untyped")
        return CampaignExecutionCounts(**{
            field: (max(getattr(self, field), getattr(other, field))
                    if field == "peak_states"
                    else getattr(self, field) + getattr(other, field))
            for field in self.__dataclass_fields__
        })

    def to_data(self) -> dict[str, int]:
        return {field: getattr(self, field) for field in self.__dataclass_fields__}


@dataclass(frozen=True, slots=True)
class CampaignFrontier:
    census_sha256: str
    bucket_start: int
    bucket_stop: int
    next_bucket: int
    completed_segment_sha256: str

    def __post_init__(self) -> None:
        for value in (self.census_sha256, self.completed_segment_sha256):
            _require(type(value) is str and len(value) == 64,
                     "campaign frontier digest is malformed")
        _require(0 <= self.bucket_start <= self.next_bucket < self.bucket_stop,
                 "campaign frontier interval is malformed")


@dataclass(frozen=True, slots=True)
class CampaignRootResult:
    census: Plan11CoreCensus
    bucket_start: int
    bucket_stop: int
    end_bucket: int
    caps: CampaignCaps
    mathematical: CampaignMathematicalCounts
    execution: CampaignExecutionCounts
    retained_word_samples: tuple[RetainedSupportSample, ...]
    stop_reason: str | None

    def __post_init__(self) -> None:
        _require(type(self.census) is Plan11CoreCensus
                 and type(self.caps) is CampaignCaps,
                 "campaign result census/caps are untyped")
        _require(0 <= self.bucket_start <= self.end_bucket
                 <= self.bucket_stop <= self.census.bucket_count,
                 "campaign result bucket interval is malformed")
        _require(type(self.mathematical) is CampaignMathematicalCounts
                 and type(self.execution) is CampaignExecutionCounts,
                 "campaign result counts are untyped")
        expected_core = (
            self.census.processed_core_count,
            self.census.permanent_pruned_core_count,
            self.census.visited_leaf_count,
            self.census.retained_core_count,
        ) if self.bucket_start == 0 else (0, 0, 0, 0)
        actual_core = (
            self.mathematical.processed_core_count,
            self.mathematical.pruned_core_count,
            self.mathematical.visited_leaf_count,
            self.mathematical.six_core_band_count,
        )
        _require(actual_core == expected_core,
                 "campaign capacity ledger differs from its census segment")
        _require(self.execution.core_transitions
                 == (self.census.transitions if self.bucket_start == 0 else 0),
                 "campaign core transitions differ from executed census work")
        _require(self.execution.completed_bucket_count
                 == self.end_bucket - self.bucket_start,
                 "campaign completed-bucket count disagrees with its interval")
        _require(type(self.retained_word_samples) is tuple
                 and all(type(item) is RetainedSupportSample
                         for item in self.retained_word_samples),
                 "campaign retained samples are malformed")
        sample_keys = tuple(
            (item.word, item.witness.provenance_sha256)
            for item in self.retained_word_samples
        )
        _require(sample_keys == tuple(sorted(set(sample_keys))),
                 "campaign retained samples are repeated or noncanonical")
        _require(self.execution.target_replay_count
                 == len(self.retained_word_samples),
                 "campaign replay count differs from retained samples")
        _require((self.mathematical.root_local_support_word_count == 0)
                 == (not self.retained_word_samples)
                 and len(self.retained_word_samples)
                 <= self.mathematical.root_local_support_word_count,
                 "campaign retained samples do not witness exact support")
        _require(all(item.witness.root_ordinal == self.census.root_ordinal
                     and item.witness.problem_sha256
                     == self.census.problem_sha256
                     for item in self.retained_word_samples),
                 "campaign retained sample belongs to another root/problem")
        bucket_digests = {item.bucket_sha256 for item in self.census.buckets}
        _require(all(item.witness.bucket_sha256 in bucket_digests
                     and self.census.start <= item.witness.core_ordinal
                     < self.census.stop
                     for item in self.retained_word_samples),
                 "campaign retained sample lies outside its census buckets")
        _require(self.stop_reason in (
            None, "maximum_buckets", "maximum_buffer_left_checks",
            "maximum_demand_queries",
            "maximum_candidate_checks", "maximum_support_words",
        )
                 and ((self.end_bucket == self.bucket_stop
                       and self.stop_reason is None)
                      or (self.end_bucket < self.bucket_stop
                          and self.stop_reason is not None)),
                 "campaign completion and stop reason disagree")

    @property
    def root_ordinal(self) -> int:
        return self.census.root_ordinal

    @property
    def complete(self) -> bool:
        return self.end_bucket == self.bucket_stop

    @property
    def segment_sha256(self) -> str:
        return stable_digest(self.to_data())

    @property
    def frontier(self) -> CampaignFrontier | None:
        if self.complete:
            return None
        return CampaignFrontier(
            self.census.census_sha256, self.bucket_start, self.bucket_stop,
            self.end_bucket, self.segment_sha256,
        )

    @property
    def outcome(self) -> str:
        if not self.complete:
            return "unknown_frontier"
        return ("GF2_support" if self.mathematical.root_local_support_word_count
                else "exact_root_local_miss")

    def to_data(self) -> dict[str, object]:
        return {
            "schema": "plan11_root_campaign_result_v1",
            "root_ordinal": self.root_ordinal,
            "problem_sha256": self.census.problem_sha256,
            "census_sha256": self.census.census_sha256,
            "bucket_interval": [self.bucket_start, self.bucket_stop],
            "end_bucket": self.end_bucket,
            "complete": self.complete,
            "stop_reason": self.stop_reason,
            "caps": self.caps.to_data(),
            "configuration_sha256": self.caps.configuration_sha256,
            "mathematical": self.mathematical.to_data(),
            "execution": self.execution.to_data(),
            "retained_sample_count": len(self.retained_word_samples),
            "retained_samples": [
                [list(item.word), item.witness.provenance_sha256]
                for item in self.retained_word_samples
            ],
            "outcome": self.outcome,
        }

    def to_support_result(self, manifest: Plan11Manifest) -> Plan11SupportResult:
        """Translate only a complete full-root run into the strict atlas record."""

        _require(type(manifest) is Plan11Manifest and self.complete
                 and self.census.complete_root
                 and self.bucket_start == 0
                 and self.bucket_stop == self.census.bucket_count,
                 "only a complete full-root campaign can enter the atlas")
        root = anchored_roots()[self.root_ordinal]
        problem = problem_from_root(root)
        pair_digest = root_buffer_catalog(self.root_ordinal).literal_catalog_sha256
        _require(
            self.census.problem_sha256 == problem.problem_sha256
            and self.census.root_ordinal == root.ordinal
            and self.census.residual_threshold == PLAN11_RESIDUAL_THRESHOLD
            and self.census.accepted_weights == PLAN11_ACCEPTED_WEIGHTS
            and self.census.use_permanent_prune
            and _canonical_census_matches(problem, self.census),
            "campaign result census is not the live canonical root census",
        )
        flexible_digest = root_flexible_catalog_sha256(problem)
        work = Plan11WorkUnit(
            manifest.manifest_id, self.root_ordinal, root.root_sha256,
            problem.problem_sha256, pair_digest, flexible_digest,
            0, self.census.total_core_count, manifest.resource_caps,
        )
        m, e = self.mathematical, self.execution
        attrition = Plan11Attrition(
            m.processed_core_count, m.pruned_core_count, m.visited_leaf_count,
            m.six_core_band_count, m.pair_size_compatible_count,
            e.demand_query_count, e.indexed_candidate_check_count,
            m.pair_xor_low_band_count, m.flexible_reachable_count,
            m.decorated_completion_count, m.root_local_support_word_count,
            e.target_replay_count, 0, e.core_transitions, e.peak_states,
        )
        records = compile_columns()
        _, _, target, _ = raw_dictionary()
        witness_addresses = []
        for sample in self.retained_word_samples:
            witness = sample.witness
            address = sample.address
            buffer_masks = tuple(
                records[column].expansion_mask ^ (1 << goal)
                for column, goal in zip(
                    witness.buffer_columns, witness.buffer_goals
                )
            )
            expansion = 0
            for column in witness.word:
                expansion ^= records[column].expansion_mask
            _require(expansion == target,
                     "campaign sample failed target replay during atlas conversion")
            replay_sha256 = stable_digest({
                "schema": "plan11_campaign_target_replay_v1",
                "word": list(witness.word),
                "target_cells": [cell for cell in range(729)
                                 if target & (1 << cell)],
            })
            pair_rows = buffer_pair_factor(
                self.root_ordinal, address.pair_goals,
            ).query(
                address.pair_xor,
                nu_222=address.pair_nu_222,
                profiles=address.pair_profiles,
            )
            pair_multiplicity = sum(row.multiplicity for row in pair_rows)
            flexible_row = five_flexible_factor(
                problem, address.flexible_goals,
            ).query(address.flexible_syndrome)
            _require(pair_multiplicity > address.pair_index
                     and flexible_row is not None
                     and flexible_row.solution_count > address.flexible_index,
                     "campaign sample lost an exact factor preimage")
            core_bucket = next(
                item for item in self.census.buckets
                if item.bucket_sha256 == witness.bucket_sha256
            )
            witness_addresses.append(Plan11SupportWitnessAddress(
                self.root_ordinal, root.root_sha256, problem.problem_sha256,
                witness.core_ordinal, witness.bucket_sha256,
                tuple(sorted(witness.anchor_columns + witness.seed_columns)),
                witness.core_columns, witness.core_goals,
                witness.buffer_columns, witness.buffer_goals,
                witness.flexible_columns, witness.flexible_goals,
                witness.word, witness.rho_mask, buffer_masks,
                witness.pair_xor, witness.flexible_syndrome, replay_sha256,
                0, address.pair_index, address.flexible_index,
                core_bucket.multiplicity, pair_multiplicity,
                flexible_row.solution_count,
            ))
        witnesses = tuple(sorted(
            {item.witness_id: item for item in witness_addresses}.values(),
            key=lambda item: item.witness_id,
        ))
        return Plan11SupportResult(
            work, True, self.segment_sha256, attrition,
            m.decorated_completion_count, m.root_local_support_word_count,
            witnesses, None,
        )


Joiner = Callable[..., TwoBufferJoinResult]


def _coerce_census(value: int | AnchoredRoot | J1M6Problem | Plan11CoreCensus) -> Plan11CoreCensus:
    if type(value) is Plan11CoreCensus:
        _require(0 <= value.root_ordinal < len(anchored_roots()),
                 "campaign census root ordinal is outside the live atlas")
        problem = problem_from_root(anchored_roots()[value.root_ordinal])
        _require(
            value.problem_sha256 == problem.problem_sha256
            and value.residual_threshold == PLAN11_RESIDUAL_THRESHOLD
            and value.accepted_weights == PLAN11_ACCEPTED_WEIGHTS
            and value.use_permanent_prune
            and _canonical_census_matches(problem, value),
            "campaign census is not associated with the live Plan-11 root",
        )
        return value
    return plan11_core_census(value)


def _initial_counts(census: Plan11CoreCensus, start: int) -> CampaignMathematicalCounts:
    if start:
        return CampaignMathematicalCounts()
    return CampaignMathematicalCounts(
        census.processed_core_count,
        census.permanent_pruned_core_count,
        census.visited_leaf_count,
        census.retained_core_count,
    )


def run_root_pilot(
    root_or_census: int | AnchoredRoot | J1M6Problem | Plan11CoreCensus,
    *,
    start_bucket: int = 0,
    stop_bucket: int | None = None,
    caps: CampaignCaps = FROZEN_CAMPAIGN_CAPS,
    joiner: Joiner = join_core_bucket,
) -> CampaignRootResult:
    """Run a deterministic half-open bucket interval with whole-bucket commits."""

    census = _coerce_census(root_or_census)
    stop = census.bucket_count if stop_bucket is None else stop_bucket
    _require(type(caps) is CampaignCaps and callable(joiner)
             and type(start_bucket) is int and type(stop) is int
             and 0 <= start_bucket <= stop <= census.bucket_count,
             "campaign bucket interval is malformed")
    proposed_end = min(stop, start_bucket + caps.maximum_buckets)
    end = start_bucket
    math = _initial_counts(census, start_bucket)
    execution = CampaignExecutionCounts(
        core_transitions=census.transitions if start_bucket == 0 else 0
    )
    samples: list[RetainedSupportSample] = []
    problem = problem_from_root(anchored_roots()[census.root_ordinal])
    stop_reason = None
    for bucket in census.buckets[start_bucket:proposed_end]:
        joined = joiner(problem, bucket)
        _require(
            type(joined) is TwoBufferJoinResult
            and joined.completed
            and joined.problem_sha256 == problem.problem_sha256
            and joined.root_ordinal == census.root_ordinal
            and joined.bucket_sha256 == bucket.bucket_sha256
            and joined.bucket_multiplicity == bucket.multiplicity
            and joined.unit_start == 0
            and joined.unit_stop == joined.end == 21,
            "campaign joiner returned a partial or foreign atomic bucket",
        )
        increment_math = CampaignMathematicalCounts(
            pair_size_compatible_count=(
                bucket.multiplicity
                * joined.size_compatible_pair_population
            ),
            logical_pair_population=joined.logical_core_pair_population,
            pair_xor_low_band_count=(
                bucket.multiplicity * joined.pair_xor_low_band_count
            ),
            flexible_reachable_count=(
                bucket.multiplicity * joined.flexible_reachable_count
            ),
            decorated_completion_count=joined.decorated_completion_multiplicity,
            root_local_support_word_count=joined.root_local_support_word_count,
        )
        increment_execution = CampaignExecutionCounts(
            completed_bucket_count=1,
            buffer_left_check_count=joined.buffer_left_checks,
            demand_query_count=joined.demand_query_count,
            indexed_candidate_check_count=joined.buffer_candidate_checks,
            target_replay_count=joined.witness_replay_count,
            # The join currently exposes no independent live-state watermark.
            # Witness retention is reported separately and is not relabelled
            # as solver state.
            peak_states=0,
        )
        proposed_math = math + increment_math
        proposed_execution = execution + increment_execution
        for reason, value, limit in (
            ("maximum_buffer_left_checks",
             proposed_execution.buffer_left_check_count,
             caps.maximum_buffer_left_checks),
            ("maximum_demand_queries", proposed_execution.demand_query_count,
             caps.maximum_demand_queries),
            ("maximum_candidate_checks",
             proposed_execution.indexed_candidate_check_count,
             caps.maximum_candidate_checks),
            ("maximum_support_words",
             proposed_math.root_local_support_word_count,
             caps.maximum_support_words),
        ):
            if value > limit:
                stop_reason = reason
                break
        if stop_reason is not None:
            break
        math = proposed_math
        execution = proposed_execution
        samples.extend(joined.retained_word_samples)
        end += 1
    if stop_reason is None and end < stop:
        stop_reason = "maximum_buckets"
    return CampaignRootResult(
        census, start_bucket, stop, end, caps, math, execution,
        tuple(sorted(
            { (item.word, item.witness.provenance_sha256): item
              for item in samples }.values(),
            key=lambda item: (item.word, item.witness.provenance_sha256),
        )), None if end == stop else stop_reason,
    )


def resume_root_pilot(
    census: Plan11CoreCensus,
    frontier: CampaignFrontier,
    *, completed_segment: CampaignRootResult,
    caps: CampaignCaps = FROZEN_CAMPAIGN_CAPS,
    joiner: Joiner = join_core_bucket,
) -> CampaignRootResult:
    """Resume from a frontier bound to its literal completed prefix."""

    _require(type(census) is Plan11CoreCensus
             and type(frontier) is CampaignFrontier
             and type(completed_segment) is CampaignRootResult
             and frontier.census_sha256 == census.census_sha256
             and completed_segment.census.census_sha256
             == census.census_sha256
             and completed_segment.caps == caps
             and not completed_segment.complete
             and completed_segment.frontier == frontier
             and completed_segment.segment_sha256
             == frontier.completed_segment_sha256,
             "campaign resume received an unauthenticated frontier")
    return run_root_pilot(
        census, start_bucket=frontier.next_bucket,
        stop_bucket=frontier.bucket_stop, caps=caps, joiner=joiner,
    )


def combine_adjacent_root_results(
    left: CampaignRootResult, right: CampaignRootResult,
) -> CampaignRootResult:
    _require(type(left) is CampaignRootResult and type(right) is CampaignRootResult
             and left.census.census_sha256 == right.census.census_sha256
             and left.caps == right.caps
             and left.bucket_stop == right.bucket_stop
             and left.end_bucket == right.bucket_start,
             "campaign segments are foreign or nonadjacent")
    samples = tuple(sorted(
        {
            (item.word, item.witness.provenance_sha256): item
            for item in (left.retained_word_samples
                         + right.retained_word_samples)
        }.values(),
        key=lambda item: (item.word, item.witness.provenance_sha256),
    ))
    execution = left.execution + right.execution
    execution = replace(execution, target_replay_count=len(samples))
    return CampaignRootResult(
        left.census, left.bucket_start, left.bucket_stop, right.end_bucket,
        left.caps, left.mathematical + right.mathematical,
        execution, samples,
        right.stop_reason,
    )


ROOT300_RESULT_SHA256 = (
    "150e80d9355a893c3462d2ac324f9b6633e21e22461cafb105444e2e54720017"
)


def documented_root300_pilot() -> CampaignRootResult:
    """Reconstruct the measured complete root-300 zero result without a search."""

    census = Plan11CoreCensus(
        "c6bb9553cec03e3485f7918db77b2cf2e84055897dd2cbfcd6bc779114c38c22",
        300, 0, 31_474_080, 31_474_080, 18, (8, 10, 12, 14, 16, 18),
        True, 31_474_080, 0, 31_474_080, 0, (), (), (), 1_708_345,
    )
    result = CampaignRootResult(
        census, 0, 0, 0, FROZEN_CAMPAIGN_CAPS,
        CampaignMathematicalCounts(31_474_080, 31_474_080, 0, 0),
        CampaignExecutionCounts(core_transitions=1_708_345), (), None,
    )
    if ROOT300_RESULT_SHA256:
        _require(result.segment_sha256 == ROOT300_RESULT_SHA256,
                 "documented root-300 campaign result changed")
    return result


ROOT0_DOCUMENTED = {
    "root_ordinal": 0,
    "problem_sha256": (
        "2672d7772cbaf02d4a5e95a48aced8d9b234ff4e06d62003140d18155e9b2d96"
    ),
    "threshold18_census_sha256": (
        "b6d317948be62bdc11a4536131ec320099a756509550a55c8485de5ee9cb298c"
    ),
    "total_core_count": 131_628_224,
    "retained_core_count": 4_784,
    "bucket_count": 4_784,
    "residual_weight_histogram": {12: 48, 16: 3_152, 18: 1_584},
    "completed_V_units": 100_464,
    "logical_pair_population": 26_787_138_128,
    "size_compatible_pair_population": 11_828_190_252,
    "population_by_residual_weight": {
        12: {"logical": 267_367_792, "size_compatible": 236_616_948},
        16: {"logical": 17_656_011_440,
             "size_compatible": 7_718_203_724},
        18: {"logical": 8_863_758_896,
             "size_compatible": 3_873_369_580},
    },
    "buffer_left_checks": 50_693_380,
    "indexed_candidate_check_count": 0,
    "flexible_demand_query_count": 0,
    "pair_xor_low_band_count": 0,
    "flexible_reachable_count": 0,
    "root_local_support_word_count": 0,
    "target_replay_count": 0,
}
ROOT0_SIDECAR_SHA256 = (
    "0bf8d774d95b3d459c4363a53818c6d0b30cf6e27986f4490e4e3d981788fb09"
)
ROOT0_CAMPAIGN_SEGMENT_SHA256 = (
    "22fc822d0033ccb818847ecde6193dddde3b4197cc59f88126fe48476f8ffbf8"
)


def documented_root0_pilot() -> dict[str, object]:
    payload = {"schema": "plan11_documented_root0_pilot_v1", **ROOT0_DOCUMENTED}
    sidecar_sha256 = stable_digest(payload)
    _require(sidecar_sha256 == ROOT0_SIDECAR_SHA256,
             "documented root-0 campaign summary changed")
    payload["sidecar_sha256"] = sidecar_sha256
    # This is the native ``CampaignRootResult.segment_sha256`` from the
    # complete root-0 replay.  It is deliberately distinct from the compact
    # human-readable sidecar digest above.
    payload["campaign_segment_sha256"] = ROOT0_CAMPAIGN_SEGMENT_SHA256
    return payload


# Outcome-blind representatives selected before their exact joins.  Together
# with the separately recorded root-0 active control and root-300 empty
# control, they exercise small, medium, and relatively dense retained-core
# populations, threshold-12 capacity, and the rare residual-14 stratum.
# These rows are measurements, not a transported family theorem.
DOCUMENTED_REPRESENTATIVE_PILOTS = (
    {
        "root_ordinal": 2,
        "total_core_count": 118_791_488,
        "pruned_core_count": 118_790_248,
        "retained_core_count": 1_240,
        "bucket_count": 1_240,
        "residual_weight_histogram": {12: 8, 16: 984, 18: 248},
        "weight_nu_c_histogram": {
            "12:0": 8, "16:1": 984, "18:2": 248,
        },
        "logical_pair_population": 7_108_117_568,
        "size_compatible_pair_population": 3_142_101_728,
        "buffer_left_checks": 13_254_712,
        "census_sha256": (
            "121077a97641adb4040758e73e137efa3d05002389ef7a33b28c99bf06ff8b4a"
        ),
        "result_sha256": (
            "a25e7ce4b3b6fbcdaf5fdf9948e85ae4441f364c2ad2ac6ec598070c486e7de0"
        ),
    },
    {
        "root_ordinal": 17,
        "total_core_count": 319_691_792,
        "pruned_core_count": 319_676_691,
        "retained_core_count": 15_101,
        "bucket_count": 15_101,
        "residual_weight_histogram": {12: 177, 16: 10_702, 18: 4_222},
        "weight_nu_c_histogram": {
            "12:0": 177, "16:1": 10_702,
            "18:2": 4_216, "18:3": 6,
        },
        "logical_pair_population": 87_491_526_128,
        "size_compatible_pair_population": 38_899_039_776,
        "buffer_left_checks": 163_505_110,
        "census_sha256": (
            "1563794d4252d159f088469f852eb8ec2070120dbf1f77d595ffec2a868696a5"
        ),
        "result_sha256": (
            "aa43caee17dbc8aaeb1f6a4ec5d484c05f74b9bfc6a63af5b802de18bced8774"
        ),
    },
    {
        "root_ordinal": 231,
        "total_core_count": 62_689_808,
        "pruned_core_count": 62_689_312,
        "retained_core_count": 496,
        "bucket_count": 496,
        "residual_weight_histogram": {16: 160, 18: 336},
        "weight_nu_c_histogram": {
            "16:1": 160, "18:2": 328, "18:3": 8,
        },
        "logical_pair_population": 2_739_555_760,
        "size_compatible_pair_population": 1_194_740_068,
        "buffer_left_checks": 5_246_584,
        "census_sha256": (
            "5eb99ebed16dd72f67ad4805fc952ae732372f34d98ba45b44b1cf50851b7445"
        ),
        "result_sha256": (
            "af54a7453b3186c55e5d8e8a564e9a37b44b06c6e954533ceabef7d8a7df5342"
        ),
    },
    {
        "root_ordinal": 360,
        "total_core_count": 183_904_752,
        "pruned_core_count": 183_899_598,
        "retained_core_count": 5_154,
        "bucket_count": 5_145,
        "residual_weight_histogram": {12: 27, 14: 6, 16: 2_547, 18: 2_574},
        "weight_nu_c_histogram": {
            "12:0": 27, "14:1": 6, "16:1": 2_532,
            "16:2": 15, "18:2": 2_574,
        },
        "logical_pair_population": 27_981_208_816,
        "size_compatible_pair_population": 12_235_487_882,
        "buffer_left_checks": 54_559_074,
        "census_sha256": (
            "5a98e721183b297cb883728ce2d5ab81c53533800821fe76203eb50906435d65"
        ),
        "result_sha256": (
            "2588f046f943c7ed3fe3c6ff802e61113550266a93d3566e8911d51d23a110b5"
        ),
    },
    {
        "root_ordinal": 512,
        "total_core_count": 196_059_296,
        "pruned_core_count": 196_052_809,
        "retained_core_count": 6_487,
        "bucket_count": 6_487,
        "residual_weight_histogram": {12: 63, 16: 4_434, 18: 1_990},
        "weight_nu_c_histogram": {
            "12:0": 63, "16:1": 4_434,
            "18:2": 1_983, "18:3": 7,
        },
        "logical_pair_population": 36_591_883_408,
        "size_compatible_pair_population": 16_167_791_772,
        "buffer_left_checks": 69_353_406,
        "census_sha256": (
            "28a53fdc43552192dfad877a40641658a9709f34c40dd77e346d8a6d81e73c1c"
        ),
        "result_sha256": (
            "26b0d888136420340e5e1d7afa371caf5ef0b40bda2240a067dbe00f753a3f29"
        ),
    },
)
_DOCUMENTED_REPRESENTATIVE_PILOTS_PAYLOAD = {
    "schema": "plan11_documented_representative_pilots_v1",
    "campaign_configuration_sha256": FROZEN_CAMPAIGN_CAPS.configuration_sha256,
    "rows": DOCUMENTED_REPRESENTATIVE_PILOTS,
    "candidate_checks": 0,
    "demand_queries": 0,
    "pair_xor_low_band_count": 0,
    "flexible_reachable_count": 0,
    "root_local_support_word_count": 0,
}
DOCUMENTED_REPRESENTATIVE_PILOTS_SHA256 = (
    "1d03770e3677d17c9f4eff5bac7b717c7a9bf8ca9570f3c4c3da6323da6e7f9b"
)
_require(
    stable_digest(_DOCUMENTED_REPRESENTATIVE_PILOTS_PAYLOAD)
    == DOCUMENTED_REPRESENTATIVE_PILOTS_SHA256,
    "documented representative pilot sidecar changed",
)


def documented_representative_pilots() -> dict[str, object]:
    """Return five measured complete leaders without launching producers."""

    return {
        "kind": "plan11_documented_representative_pilots",
        "campaign_configuration_sha256": (
            FROZEN_CAMPAIGN_CAPS.configuration_sha256
        ),
        "rows": [dict(row) for row in DOCUMENTED_REPRESENTATIVE_PILOTS],
        "candidate_checks": 0,
        "demand_queries": 0,
        "pair_xor_low_band_count": 0,
        "flexible_reachable_count": 0,
        "root_local_support_word_count": 0,
        "representative_family_complete": False,
        "scientific_family_miss_claimed": False,
        "sidecar_sha256": DOCUMENTED_REPRESENTATIVE_PILOTS_SHA256,
    }


def campaign_summary_report(result: object) -> dict[str, object]:
    if type(result) is CampaignRootResult:
        return {"kind": "plan11_root_campaign_summary", **result.to_data(),
                "result_sha256": result.segment_sha256,
                "frontier": (None if result.frontier is None else {
                    "next_bucket": result.frontier.next_bucket,
                    "frontier_sha256": result.frontier.completed_segment_sha256,
                }),
                "retained_sample_count_is_exact_support_count": False,
                "caps_are_mathematical_misses": False}
    _require(type(result) is RepresentativeCampaignRun,
             "campaign summary received an unsupported object")
    return result.to_data()


@dataclass(frozen=True, slots=True)
class RepresentativeCampaignRun:
    representatives: tuple[int, ...]
    rows: tuple[CampaignRootResult, ...]
    transport_sha256: str

    def __post_init__(self) -> None:
        _require(self.representatives == tuple(sorted(set(self.representatives)))
                 and len(self.representatives) == len(self.rows)
                 and tuple(row.root_ordinal for row in self.rows)
                 == self.representatives,
                 "representative campaign rows are reordered")
        _require(type(self.transport_sha256) is str
                 and len(self.transport_sha256) == 64,
                 "representative campaign transport digest is malformed")
        low_seed_indices = {
            edge.low_seed_index for edge in low_edges()
        }
        completion_columns = {
            choice.column
            for domain in widened_margin_domains().values()
            for choice in domain.choices
        }
        _require(not (low_seed_indices & completion_columns)
                 and not (low_seed_indices & set(fixed_anchor().indices)),
                 "low-seed root signature leaked into a completion role")
        seed_roots = {
            tuple(sorted(root.seed_indices)): root.ordinal
            for root in anchored_roots()
        }
        retained_words: dict[tuple[int, ...], int] = {}
        for row in self.rows:
            for sample in row.retained_word_samples:
                signature = tuple(sorted(
                    set(sample.word) & low_seed_indices
                ))
                _require(seed_roots.get(signature) == row.root_ordinal,
                         "support word lost its root-identifying low seeds")
                prior = retained_words.setdefault(sample.word, row.root_ordinal)
                _require(prior == row.root_ordinal,
                         "one support word was credited to distinct roots")

    @property
    def complete(self) -> bool:
        return all(row.complete for row in self.rows)

    @property
    def global_canonical_word_count(self) -> int:
        """Exact cross-root count via the three recoverable low-seed columns."""

        return sum(row.mathematical.root_local_support_word_count
                   for row in self.rows)

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "plan11_representative_campaign_summary",
            "representatives": list(self.representatives),
            "rows": [campaign_summary_report(row) for row in self.rows],
            "complete": self.complete,
            "global_canonical_word_count": self.global_canonical_word_count,
            "global_deduplication_rule": (
                "three_low_seed_columns_recover_a_unique_residual_root"
            ),
            "retained_global_sample_count": len({
                sample.word for row in self.rows
                for sample in row.retained_word_samples
            }),
            "transport_sha256": self.transport_sha256,
            "execution_counters_transported": False,
            "partial_bucket_intervals_transported": False,
            "family_miss_claimed": False,
        }


def run_representative_campaign(
    ordinals: Sequence[int] | None = None,
    *,
    caps: CampaignCaps = FROZEN_CAMPAIGN_CAPS,
    censuses: Iterable[Plan11CoreCensus] | None = None,
) -> RepresentativeCampaignRun:
    leaders = tuple(sorted({
        transport.representative_ordinal
        for transport in anchor_root_transports()
    }))
    _require(len(leaders) == 653 and stable_digest({
        "schema": "plan11_representative_root_shards_v1",
        "atomic_unit": "one_complete_aggregate_six_core_bucket",
        "representatives": list(leaders),
    }) == PLAN11_REPRESENTATIVE_SHARD_SHA256,
             "frozen representative-root shard list changed")
    if censuses is not None:
        typed = tuple(censuses)
        representatives = tuple(item.root_ordinal for item in typed)
    else:
        representatives = (leaders if ordinals is None else tuple(ordinals))
    _require(representatives == tuple(sorted(set(representatives)))
             and all(type(root) is int for root in representatives)
             and set(representatives) <= set(leaders),
             "representative ordinals are not canonical orbit leaders")
    if censuses is None:
        typed = tuple(plan11_core_census(root) for root in representatives)
    transport = plan11_transport_report()
    return RepresentativeCampaignRun(
        representatives,
        tuple(run_root_pilot(census, caps=caps) for census in typed),
        transport["root_transport_sha256"],
    )


__all__ = [
    "CampaignCaps", "CampaignExecutionCounts", "CampaignFrontier",
    "CampaignMathematicalCounts", "CampaignRootResult",
    "FROZEN_CAMPAIGN_CAPS", "Plan11CampaignError", "ROOT0_DOCUMENTED",
    "DOCUMENTED_REPRESENTATIVE_PILOTS",
    "DOCUMENTED_REPRESENTATIVE_PILOTS_SHA256",
    "ROOT0_CAMPAIGN_SEGMENT_SHA256", "ROOT0_SIDECAR_SHA256",
    "ROOT300_RESULT_SHA256", "RepresentativeCampaignRun",
    "campaign_summary_report", "combine_adjacent_root_results",
    "documented_representative_pilots", "documented_root0_pilot",
    "documented_root300_pilot",
    "resume_root_pilot", "run_representative_campaign", "run_root_pilot",
]
