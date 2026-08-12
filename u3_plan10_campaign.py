"""Compact raw-root campaign runner for Plan 10's exact ``J.1m_7`` lane.

The solver works on half-open six-core intervals.  This module deliberately
adds only the outer, half-open *raw-root* interval: every row is either a
complete root or an honest atomic frontier at its first wholly unvisited
six-core ordinal.  A resource stop is therefore ``unknown``, never an empty
support result.

Rows retain the complete scientific attrition ledger but not the potentially
large sequences of cores, joins, or words.  Their segment digest and canonical
first-core/first-witness identifiers bind those replay objects.  The optional
fixed-anchor transport hook compares mathematical counts of complete raw-root
rows only; it never manufactures execution counters or transports a partial
core interval.
"""

from __future__ import annotations

from collections import Counter
from copy import deepcopy
from dataclasses import dataclass
from functools import lru_cache
from multiprocessing import get_all_start_methods, get_context
from typing import Sequence

from u3_anchor import anchored_roots
from u3_branch import stable_digest
from u3_compiler import compile_columns, raw_dictionary
from u3_j1m6 import core_at, transversal_count
from u3_j1m7 import (
    direct_logical_pair_count,
    J1M7Problem,
    J1M7SolveResult,
    make_shard,
    problem_from_root,
    projected_logical_pair_count,
    solve_shard,
)


CAMPAIGN_SCHEMA_VERSION = 1
FULL_ROOT_COUNT = 7_633
CAMPAIGN_JOIN_METHOD = "indexed"


class Plan10CampaignError(ValueError):
    """A campaign range, compact row, cap profile, or codec is invalid."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan10CampaignError(message)


def _is_digest(value: object) -> bool:
    return (
        type(value) is str
        and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


@dataclass(frozen=True, slots=True)
class CampaignCaps:
    """Frozen generous per-root operational stops.

    All values exceed the measured pilot workload by a wide margin.  They
    bound execution only.  They do not change a domain, and reaching one
    produces a frontier rather than a mathematical miss.
    """

    # The literal all-root population census has maximum 2,302,094,912
    # (root 5,866).  This cap is therefore operationally finite without
    # truncating a complete canonical root merely because its ordinal space
    # is larger than the pre-plan sample suggested.
    maximum_core_commits: int = 3_000_000_000
    maximum_core_transitions: int = 2_000_000_000
    maximum_near_cores: int = 1_000_000
    maximum_logical_buffer_tests: int = 10_000_000_000
    maximum_indexed_candidate_checks: int = 1_000_000_000
    maximum_flexible_transitions: int = 10_000_000_000
    maximum_states: int = 10_000_000
    maximum_support_words: int = 1_000_000_000_000_000_000
    maximum_seconds: int = 7_200

    def __post_init__(self) -> None:
        values = self.to_data()
        _require(
            all(type(value) is int and value >= 0 for value in values.values()),
            "campaign caps must be nonnegative integers",
        )

    def to_data(self) -> dict[str, int]:
        return {
            "maximum_core_commits": self.maximum_core_commits,
            "maximum_core_transitions": self.maximum_core_transitions,
            "maximum_near_cores": self.maximum_near_cores,
            "maximum_logical_buffer_tests": (
                self.maximum_logical_buffer_tests
            ),
            "maximum_indexed_candidate_checks": (
                self.maximum_indexed_candidate_checks
            ),
            "maximum_flexible_transitions": self.maximum_flexible_transitions,
            "maximum_states": self.maximum_states,
            "maximum_support_words": self.maximum_support_words,
            "maximum_seconds": self.maximum_seconds,
        }

    @classmethod
    def from_data(cls, value: object) -> "CampaignCaps":
        _require(type(value) is dict, "campaign caps JSON must be an object")
        fields = tuple(cls.__dataclass_fields__)
        _require(set(value) == set(fields),
                 "campaign caps have missing or extra fields")
        try:
            return cls(**{field: value[field] for field in fields})
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan10CampaignError):
                raise
            raise Plan10CampaignError("campaign cap fields are malformed") from exc

    @property
    def configuration_sha256(self) -> str:
        return stable_digest({
            "schema": "plan10_j1m7_raw_root_configuration_v1",
            "schema_version": CAMPAIGN_SCHEMA_VERSION,
            "join_method": CAMPAIGN_JOIN_METHOD,
            "residual_threshold": 12,
            "accepted_six_core_residual_weights": [8, 10, 12],
            "buffered_residual_weights": [1, 3, 5],
            "atomic_commit": "one_complete_six_core_ordinal",
            "caps": self.to_data(),
        })

    def solver_kwargs(self) -> dict[str, int]:
        return {
            "max_cores": self.maximum_core_commits,
            "max_core_transitions": self.maximum_core_transitions,
            "max_near_cores": self.maximum_near_cores,
            "max_logical_buffer_tests": self.maximum_logical_buffer_tests,
            "max_candidate_buffer_checks": (
                self.maximum_indexed_candidate_checks
            ),
            "max_flexible_transitions": self.maximum_flexible_transitions,
            "max_states": self.maximum_states,
            "max_support_words": self.maximum_support_words,
            "max_seconds": self.maximum_seconds,
        }


FROZEN_CAMPAIGN_CAPS = CampaignCaps()
FROZEN_CONFIGURATION_SHA256 = FROZEN_CAMPAIGN_CAPS.configuration_sha256

# Filled after the complete 653-representative replay.  The report remains
# independently regenerable; this value makes the cheap terminal status bind
# the measured pair-oracle census without rerunning it.
EXPECTED_REPRESENTATIVE_PAIR_ORACLE_SHA256 = (
    "596d71b53ce442a6dc1460b975b0924c8aecb2481fa2763a072d9ec60a43561c"
)
EXPECTED_EXPANDED_LOGICAL_PAIR_COUNT = 9_242_675_127_896_704
NEAR_CORE_SPECTRUM_SCALE = 25 ** 7
EXPECTED_NEAR_CORE_SPECTRUM_SHA256 = (
    "d7b65e0a4218bb9c38f17da1409576bbf8512c70bab1dba8fcd546b4090f6a1a"
)

# Measured by the complete 653-leader campaign and a separate deep transport
# replay.  As in Plan 9, the compact rows remain regenerable rather than
# checked in; these constants make ``status`` cheap while binding it to the
# exact mathematical ledger.  The campaign ID contains the ordinary shallow
# coverage payload.  ``deep_coverage_sha256`` separately binds one literal
# root-local dictionary arrow per orbit.
DOCUMENTED_ORBIT_CAMPAIGN: dict[str, object] = {
    "status": "complete",
    "result": "fixed_anchor_J1m7_family_exactly_empty",
    "representative_count": 653,
    "raw_root_count": 7_633,
    "covered_raw_root_count": 7_633,
    "frontier_representatives": [],
    "rows_sha256": (
        "8ada71e240d07cc749d55fc059c84427fe6bc4d0836804ab0a5764e313e54fb1"
    ),
    "campaign_id": (
        "964a9ff90586cc387dc69aceda82ab051ebd42852616973c9b35b360373a9bd2"
    ),
    "deep_coverage_sha256": (
        "860ba6305d226376c08149f5627e4bd61bea559d22068ea55bda8b8df98be82b"
    ),
    "transport_sha256": (
        "8d5d900897a19a9569af66e24ef6efee97af04065fad859da4b8da4529b75ee0"
    ),
    "expanded_mathematical_counts": {
        "total_core_count": 2_569_538_429_152,
        "processed_core_count": 2_569_538_429_152,
        "permanent_pruned_core_count": 2_569_536_853_096,
        "visited_leaf_count": 1_576_056,
        "near_core_count": 1_576_056,
        "residual_weight_8_count": 0,
        "residual_weight_10_count": 0,
        "residual_weight_12_count": 1_576_056,
        "logical_buffer_test_count": 5_648_568_960,
        "overlap_pair_count": 0,
        "buffered_weight_1_count": 0,
        "buffered_weight_3_count": 0,
        "buffered_weight_5_count": 0,
        "flexible_capacity_survivor_count": 0,
        "flexible_matching_failure_count": 0,
        "supporting_six_core_count": 0,
        "successful_core_buffer_pair_count": 0,
        "support_word_count": 0,
        "support_replay_count": 0,
    },
    "representative_execution_counts": {
        "representative_root_count": 653,
        "completed_representative_count": 653,
        "indexed_candidate_check_count": 0,
        "core_traversal_transitions": 1_015_039_884,
        "flexible_transitions": 0,
        "total_transitions": 1_015_039_884,
        "peak_states": 0,
    },
    "representatives_with_near_cores": 630,
    "representatives_without_near_cores": 23,
    "raw_roots_with_near_cores": 7_369,
    "raw_roots_without_near_cores": 264,
    "maximum_near_core_root": {
        "root_ordinal": 5_866,
        "total_core_count": 2_302_094_912,
        "near_core_count": 4_808,
        "logical_buffer_test_count": 16_600_640,
        "first_near_core_ordinal": 1_183,
        "segment_sha256": (
            "65ee91268fe59160ae108ac23bff1fe9d194335e41e5a581710e4d61ec93c3c3"
        ),
    },
    "near_core_port_spectrum_identity": {
        "coefficient": "P_R[t^6 s^0]",
        "normalization": NEAR_CORE_SPECTRUM_SCALE,
        "normalized_total": 1_576_056,
        "positive_root_count": 7_369,
        "zero_root_count": 264,
        "positive_iff_min_nu222_zero": True,
        "maximum_root_ordinal": 5_866,
        "maximum_root_count": 4_808,
        "rows_sha256": EXPECTED_NEAR_CORE_SPECTRUM_SHA256,
        "independent_exact_replay_available": True,
    },
    "exact_all_root_miss": True,
    "deep_root_local_arrow_replay": True,
    "partial_intervals_transported": False,
    "execution_counters_transported": False,
}


ROOT_ROW_FIELDS = (
    "root_ordinal",
    "root_sha256",
    "problem_sha256",
    "buffer_catalog_sha256",
    "total_core_count",
    "end_core_ordinal",
    "processed_core_count",
    "completed",
    "frontier_reason",
    "permanent_pruned_core_count",
    "visited_leaf_count",
    "near_core_count",
    "residual_weight_8_count",
    "residual_weight_10_count",
    "residual_weight_12_count",
    "logical_buffer_test_count",
    "indexed_candidate_check_count",
    "overlap_pair_count",
    "buffered_weight_1_count",
    "buffered_weight_3_count",
    "buffered_weight_5_count",
    "flexible_capacity_survivor_count",
    "flexible_matching_failure_count",
    "supporting_six_core_count",
    "successful_core_buffer_pair_count",
    "support_word_count",
    "support_replay_count",
    "core_traversal_transitions",
    "flexible_transitions",
    "total_transitions",
    "peak_states",
    "segment_sha256",
    "first_near_core_ordinal",
    "first_near_core_sha256",
    "first_support_core_ordinal",
    "first_support_witness_sha256",
)


FRONTIER_REASONS = {
    "core_cap",
    "core_transition_cap",
    "near_core_cap",
    "time_cap",
    "logical_buffer_test_cap",
    "candidate_check_cap",
    "flexible_transition_cap",
    "state_cap",
    "support_word_cap",
}


@dataclass(frozen=True, slots=True)
class CampaignRootRow:
    """One compact complete-root result or exact completed-prefix frontier."""

    root_ordinal: int
    root_sha256: str
    problem_sha256: str
    buffer_catalog_sha256: str
    total_core_count: int
    end_core_ordinal: int
    processed_core_count: int
    completed: bool
    frontier_reason: str | None
    permanent_pruned_core_count: int
    visited_leaf_count: int
    near_core_count: int
    residual_weight_8_count: int
    residual_weight_10_count: int
    residual_weight_12_count: int
    logical_buffer_test_count: int
    indexed_candidate_check_count: int
    overlap_pair_count: int
    buffered_weight_1_count: int
    buffered_weight_3_count: int
    buffered_weight_5_count: int
    flexible_capacity_survivor_count: int
    flexible_matching_failure_count: int
    supporting_six_core_count: int
    successful_core_buffer_pair_count: int
    support_word_count: int
    support_replay_count: int
    core_traversal_transitions: int
    flexible_transitions: int
    total_transitions: int
    peak_states: int
    segment_sha256: str
    first_near_core_ordinal: int | None
    first_near_core_sha256: str | None
    first_support_core_ordinal: int | None
    first_support_witness_sha256: str | None

    def __post_init__(self) -> None:
        roots = anchored_roots()
        _require(
            type(self.root_ordinal) is int
            and 0 <= self.root_ordinal < len(roots) == FULL_ROOT_COUNT,
            "campaign row root ordinal is out of range",
        )
        canonical_root = roots[self.root_ordinal]
        _require(self.root_sha256 == canonical_root.root_sha256,
                 "campaign row root digest differs from the canonical root")
        _require(_is_digest(self.problem_sha256)
                 and _is_digest(self.buffer_catalog_sha256)
                 and _is_digest(self.segment_sha256),
                 "campaign row contains a malformed digest")

        problem = problem_from_root(self.root_ordinal)
        _require(
            self.problem_sha256 == problem.problem_sha256
            and self.buffer_catalog_sha256
            == problem.buffer_catalog.literal_catalog_sha256,
            "campaign row problem or buffer catalog is not canonical",
        )
        counters = tuple(
            getattr(self, field) for field in ROOT_ROW_FIELDS
            if field.endswith("_count") or field in (
                "total_core_count", "end_core_ordinal", "total_transitions",
                "peak_states",
            )
        )
        _require(all(type(value) is int and value >= 0 for value in counters),
                 "campaign row counters are malformed")
        canonical_total = transversal_count(problem.core_problem)
        _require(
            self.total_core_count == canonical_total
            and self.end_core_ordinal <= self.total_core_count
            and self.processed_core_count == self.end_core_ordinal,
            "campaign row does not cover an exact root prefix",
        )
        _require(type(self.completed) is bool,
                 "campaign row completion flag is malformed")
        _require(
            (self.completed
             and self.end_core_ordinal == self.total_core_count
             and self.frontier_reason is None)
            or (not self.completed
                and self.end_core_ordinal < self.total_core_count
                and self.frontier_reason in FRONTIER_REASONS),
            "campaign completion/frontier status is inconsistent",
        )
        _require(
            self.visited_leaf_count + self.permanent_pruned_core_count
            == self.processed_core_count,
            "campaign visited and pruned populations do not cover its prefix",
        )
        band_total = (
            self.residual_weight_8_count
            + self.residual_weight_10_count
            + self.residual_weight_12_count
        )
        _require(
            self.near_core_count == band_total
            and self.near_core_count <= self.visited_leaf_count,
            "campaign near-core count differs from its exact 8/10/12 bands",
        )
        buffered_total = (
            self.buffered_weight_1_count
            + self.buffered_weight_3_count
            + self.buffered_weight_5_count
        )
        _require(
            self.indexed_candidate_check_count
            <= self.logical_buffer_test_count
            and self.overlap_pair_count
            <= self.indexed_candidate_check_count
            and buffered_total == self.overlap_pair_count,
            "campaign buffer attrition ledger is inconsistent",
        )
        _require(
            self.flexible_capacity_survivor_count
            + self.flexible_matching_failure_count
            == self.overlap_pair_count
            and self.successful_core_buffer_pair_count
            == self.flexible_capacity_survivor_count
            and self.supporting_six_core_count
            <= self.successful_core_buffer_pair_count
            <= self.support_word_count
            and self.support_replay_count
            == self.successful_core_buffer_pair_count,
            "campaign flexible/support attrition ledger is inconsistent",
        )
        _require(
            self.total_transitions
            == (self.core_traversal_transitions
                + self.indexed_candidate_check_count
                + self.flexible_transitions),
            "campaign total transition counter changed",
        )

        if self.near_core_count == 0:
            _require(self.first_near_core_ordinal is None
                     and self.first_near_core_sha256 is None,
                     "empty near-core row contains a first near core")
        else:
            _require(
                type(self.first_near_core_ordinal) is int
                and 0 <= self.first_near_core_ordinal < self.end_core_ordinal
                and _is_digest(self.first_near_core_sha256),
                "nonempty near-core row lacks a canonical first core",
            )
            first = core_at(problem.core_problem, self.first_near_core_ordinal)
            _require(first.core_sha256 == self.first_near_core_sha256
                     and first.rho_mask.bit_count() in (8, 10, 12),
                     "campaign first near-core identifier is not canonical")

        if self.successful_core_buffer_pair_count == 0:
            _require(self.first_support_core_ordinal is None
                     and self.first_support_witness_sha256 is None,
                     "empty support row contains a first support witness")
        else:
            _require(
                type(self.first_support_core_ordinal) is int
                and 0 <= self.first_support_core_ordinal < self.end_core_ordinal
                and _is_digest(self.first_support_witness_sha256),
                "nonempty support row lacks a first support identifier",
            )
            support_core = core_at(
                problem.core_problem, self.first_support_core_ordinal
            )
            _require(support_core.rho_mask.bit_count() in (8, 10, 12),
                     "first support identifier names a non-near core")

    @classmethod
    def from_solver(
        cls, problem: J1M7Problem, result: J1M7SolveResult
    ) -> "CampaignRootRow":
        """Compress one full-root solver call without changing its claims."""

        _require(
            type(problem) is J1M7Problem
            and type(result) is J1M7SolveResult
            and result.problem_sha256 == problem.problem_sha256
            and result.root_ordinal == problem.root_ordinal,
            "campaign compressor received a foreign solver result",
        )
        _require(
            result.shard.start == 0
            and result.shard.stop == result.total_core_count,
            "campaign rows require a whole-root work interval",
        )
        histogram = dict(result.visited_residual_weight_histogram)
        bands = result.buffered_residual_weight_counts
        first_near = None if not result.near_cores else result.near_cores[0]
        first_support = result.first_support
        return cls(
            problem.root_ordinal,
            problem.root_sha256,
            problem.problem_sha256,
            problem.buffer_catalog.literal_catalog_sha256,
            result.total_core_count,
            result.end,
            result.processed_core_count,
            result.completed,
            result.stop_reason,
            result.permanent_pruned_core_count,
            result.visited_leaf_count,
            result.near_core_count,
            histogram.get(8, 0),
            histogram.get(10, 0),
            histogram.get(12, 0),
            result.logical_buffer_test_count,
            result.candidate_buffer_check_count,
            result.overlap_pair_count,
            bands[0],
            bands[1],
            bands[2],
            result.flexible_capacity_survivor_count,
            result.flexible_matching_failure_count,
            result.support_core_count,
            result.support_pair_count,
            result.support_word_count,
            result.support_replay_count,
            result.core_traversal_transitions,
            result.flexible_transitions,
            result.transitions,
            result.peak_states,
            result.segment_sha256,
            None if first_near is None else first_near.ordinal,
            None if first_near is None else first_near.core_sha256,
            None if first_support is None else first_support.core.ordinal,
            None if first_support is None else first_support.witness_sha256,
        )

    @property
    def row_sha256(self) -> str:
        return stable_digest({
            "schema": "plan10_j1m7_compact_root_row_v1",
            "fields": list(ROOT_ROW_FIELDS),
            "row": self.to_data(),
        })

    @property
    def scientific_count_tuple(self) -> tuple[int, ...]:
        """Transport-safe complete-root counts; no execution work included."""

        return (
            self.total_core_count,
            self.processed_core_count,
            self.permanent_pruned_core_count,
            self.visited_leaf_count,
            self.near_core_count,
            self.residual_weight_8_count,
            self.residual_weight_10_count,
            self.residual_weight_12_count,
            self.logical_buffer_test_count,
            self.overlap_pair_count,
            self.buffered_weight_1_count,
            self.buffered_weight_3_count,
            self.buffered_weight_5_count,
            self.flexible_capacity_survivor_count,
            self.flexible_matching_failure_count,
            self.supporting_six_core_count,
            self.successful_core_buffer_pair_count,
            self.support_word_count,
            self.support_replay_count,
        )

    def to_data(self) -> list[object]:
        return [getattr(self, field) for field in ROOT_ROW_FIELDS]

    @classmethod
    def from_data(cls, value: object) -> "CampaignRootRow":
        _require(type(value) in (list, tuple)
                 and len(value) == len(ROOT_ROW_FIELDS),
                 "compact campaign root row has the wrong width")
        try:
            return cls(*value)  # type: ignore[arg-type]
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan10CampaignError):
                raise
            raise Plan10CampaignError("campaign root row is malformed") from exc


AGGREGATE_FIELDS = (
    "root_count",
    "completed_root_count",
    "frontier_root_count",
    "total_core_count",
    "processed_core_count",
    "permanent_pruned_core_count",
    "visited_leaf_count",
    "near_core_count",
    "residual_weight_8_count",
    "residual_weight_10_count",
    "residual_weight_12_count",
    "logical_buffer_test_count",
    "indexed_candidate_check_count",
    "overlap_pair_count",
    "buffered_weight_1_count",
    "buffered_weight_3_count",
    "buffered_weight_5_count",
    "flexible_capacity_survivor_count",
    "flexible_matching_failure_count",
    "supporting_six_core_count",
    "successful_core_buffer_pair_count",
    "support_word_count",
    "support_replay_count",
    "core_traversal_transitions",
    "flexible_transitions",
    "total_transitions",
    "peak_states",
)


@dataclass(frozen=True, slots=True)
class CampaignRun:
    """A deterministic half-open raw-root campaign interval."""

    start: int
    stop: int
    rows: tuple[CampaignRootRow, ...]
    caps: CampaignCaps = FROZEN_CAMPAIGN_CAPS

    def __post_init__(self) -> None:
        _require(
            type(self.start) is int
            and type(self.stop) is int
            and 0 <= self.start < self.stop <= FULL_ROOT_COUNT,
            "campaign raw-root interval is malformed",
        )
        _require(type(self.rows) is tuple
                 and all(type(row) is CampaignRootRow for row in self.rows)
                 and len(self.rows) == self.stop - self.start,
                 "campaign interval lacks one compact row per raw root")
        _require(type(self.caps) is CampaignCaps,
                 "campaign cap profile is untyped")
        _require(
            tuple(row.root_ordinal for row in self.rows)
            == tuple(range(self.start, self.stop)),
            "campaign rows are gapped, overlapped, or reordered",
        )

    @property
    def configuration_sha256(self) -> str:
        return self.caps.configuration_sha256

    @property
    def complete(self) -> bool:
        return all(row.completed for row in self.rows)

    @property
    def exact_miss(self) -> bool | None:
        """Return ``None`` for any frontier, never converting it into a miss."""

        if not self.complete:
            return None
        return not any(row.support_word_count for row in self.rows)

    @property
    def completed_root_ordinals(self) -> tuple[int, ...]:
        return tuple(row.root_ordinal for row in self.rows if row.completed)

    @property
    def frontier_root_ordinals(self) -> tuple[int, ...]:
        return tuple(row.root_ordinal for row in self.rows if not row.completed)

    @property
    def aggregates(self) -> dict[str, int]:
        additive = AGGREGATE_FIELDS[3:-1]
        output = {
            "root_count": len(self.rows),
            "completed_root_count": len(self.completed_root_ordinals),
            "frontier_root_count": len(self.frontier_root_ordinals),
        }
        for field in additive:
            output[field] = sum(getattr(row, field) for row in self.rows)
        output["peak_states"] = max(row.peak_states for row in self.rows)
        _require(tuple(output) == AGGREGATE_FIELDS,
                 "campaign aggregate field order changed")
        return output

    @property
    def rows_sha256(self) -> str:
        return stable_digest({
            "schema": "plan10_j1m7_compact_root_rows_v1",
            "configuration_sha256": self.configuration_sha256,
            "root_interval": [self.start, self.stop],
            "row_fields": list(ROOT_ROW_FIELDS),
            "rows": [row.to_data() for row in self.rows],
        })

    @property
    def outcome(self) -> str:
        if self.exact_miss is None:
            return "unknown_frontier"
        return "exact_miss" if self.exact_miss else "support_present"


def _solve_root(ordinal: int, caps: CampaignCaps) -> CampaignRootRow:
    problem = problem_from_root(ordinal)
    result = solve_shard(
        problem,
        make_shard(problem),
        join_method=CAMPAIGN_JOIN_METHOD,
        **caps.solver_kwargs(),
    )
    return CampaignRootRow.from_solver(problem, result)


def _solve_root_task(task: tuple[int, dict[str, int]]) -> list[object]:
    """Fork-worker boundary: return only the compact JSON row."""

    ordinal, caps_data = task
    return _solve_root(ordinal, CampaignCaps.from_data(caps_data)).to_data()


def _prewarm_immutable_fork_state() -> None:
    """Build only immutable, root-independent tables before explicit fork."""

    anchored_roots()
    compile_columns()
    raw_dictionary()
    # The exact subset index is immutable after construction and dominates
    # repeated worker startup.  It is intentionally imported lazily because
    # it is an implementation detail of the indexed join, not campaign data.
    from u3_j1m7 import _subset_index

    _subset_index()


def _run_root_ordinals(
    ordinals: Sequence[int], *, workers: int, caps: CampaignCaps
) -> tuple[CampaignRootRow, ...]:
    _require(type(workers) is int and workers >= 1,
             "campaign worker count must be a positive integer")
    _require(type(caps) is CampaignCaps,
             "campaign runner requires typed caps")
    typed = tuple(ordinals)
    _require(typed and all(type(item) is int
                           and 0 <= item < FULL_ROOT_COUNT for item in typed),
             "campaign root ordinal list is malformed")
    if workers == 1:
        return tuple(_solve_root(ordinal, caps) for ordinal in typed)

    _require("fork" in get_all_start_methods(),
             "parallel Plan-10 campaign requires the explicit fork context")
    _prewarm_immutable_fork_state()
    context = get_context("fork")
    worker_count = min(workers, len(typed))
    # One root is the atomic campaign unit.  Keeping the pool chunk at one
    # prevents a failed heavy worker from stranding several otherwise
    # completed representative rows inside an opaque map chunk.
    chunksize = 1
    tasks = tuple((ordinal, caps.to_data()) for ordinal in typed)
    with context.Pool(processes=worker_count) as pool:
        encoded = pool.map(_solve_root_task, tasks, chunksize)
    return tuple(CampaignRootRow.from_data(row) for row in encoded)


def run_campaign_range(
    start: int,
    stop: int,
    *,
    workers: int = 1,
    caps: CampaignCaps = FROZEN_CAMPAIGN_CAPS,
) -> CampaignRun:
    """Run a half-open interval in canonical raw-root order."""

    _require(type(start) is int and type(stop) is int
             and 0 <= start < stop <= FULL_ROOT_COUNT,
             "campaign raw-root interval is malformed")
    rows = _run_root_ordinals(range(start, stop), workers=workers, caps=caps)
    return CampaignRun(start, stop, rows, caps)


def run_full_campaign(
    *, workers: int = 1, caps: CampaignCaps = FROZEN_CAMPAIGN_CAPS
) -> CampaignRun:
    """Run all 7,633 raw roots; no result is embedded in source code."""

    return run_campaign_range(0, FULL_ROOT_COUNT, workers=workers, caps=caps)


@dataclass(frozen=True, slots=True)
class OrbitRepresentativeRun:
    """All fixed-anchor root orbits, solved at one canonical leader each.

    Only complete-root mathematical populations are expanded across the
    verified twelve-element anchor action.  Candidate checks, transitions,
    peak states, segment digests, and first-witness identifiers remain the
    actual work performed on the 653 leaders.
    """

    rows: tuple[CampaignRootRow, ...]
    caps: CampaignCaps = FROZEN_CAMPAIGN_CAPS

    def __post_init__(self) -> None:
        from u3_plan10_transport import anchor_root_transports

        transports = anchor_root_transports()
        representatives = tuple(sorted({
            transport.representative_ordinal for transport in transports
        }))
        _require(type(self.rows) is tuple
                 and all(type(row) is CampaignRootRow for row in self.rows)
                 and tuple(row.root_ordinal for row in self.rows)
                 == representatives,
                 "orbit campaign lacks one canonical row per anchor orbit")
        _require(len(self.rows) == 653 and type(self.caps) is CampaignCaps,
                 "orbit campaign census or cap profile changed")

    @property
    def representatives(self) -> tuple[int, ...]:
        return tuple(row.root_ordinal for row in self.rows)

    @property
    def complete(self) -> bool:
        return all(row.completed for row in self.rows)

    @property
    def frontier_representatives(self) -> tuple[int, ...]:
        return tuple(row.root_ordinal for row in self.rows if not row.completed)

    @property
    def exact_all_root_miss(self) -> bool | None:
        if not self.complete:
            return None
        return not any(row.support_word_count for row in self.rows)

    @property
    def orbit_sizes(self) -> dict[int, int]:
        from u3_plan10_transport import anchor_root_transports

        return dict(Counter(
            transport.representative_ordinal
            for transport in anchor_root_transports()
        ))

    @property
    def covered_raw_root_count(self) -> int:
        sizes = self.orbit_sizes
        return sum(sizes[row.root_ordinal]
                   for row in self.rows if row.completed)

    @property
    def expanded_mathematical_counts(self) -> dict[str, int]:
        """Expand only transport-safe fields for terminal representative rows."""

        sizes = self.orbit_sizes
        return {
            field: sum(getattr(row, field) * sizes[row.root_ordinal]
                       for row in self.rows if row.completed)
            for field in TRANSPORT_COUNT_FIELDS
        }

    @property
    def representative_execution_counts(self) -> dict[str, int]:
        return {
            "representative_root_count": len(self.rows),
            "completed_representative_count": sum(
                row.completed for row in self.rows
            ),
            "indexed_candidate_check_count": sum(
                row.indexed_candidate_check_count for row in self.rows
            ),
            "core_traversal_transitions": sum(
                row.core_traversal_transitions for row in self.rows
            ),
            "flexible_transitions": sum(
                row.flexible_transitions for row in self.rows
            ),
            "total_transitions": sum(row.total_transitions for row in self.rows),
            "peak_states": max(row.peak_states for row in self.rows),
        }

    @property
    def rows_sha256(self) -> str:
        return stable_digest({
            "schema": "plan10_j1m7_orbit_representative_rows_v1",
            "configuration_sha256": self.caps.configuration_sha256,
            "representatives": list(self.representatives),
            "row_fields": list(ROOT_ROW_FIELDS),
            "rows": [row.to_data() for row in self.rows],
        })


def run_orbit_representative_campaign(
    *, workers: int = 1, caps: CampaignCaps = FROZEN_CAMPAIGN_CAPS,
) -> OrbitRepresentativeRun:
    """Solve 653 leaders whose verified anchor orbits cover all raw roots."""

    from u3_plan10_transport import anchor_root_transports

    representatives = tuple(sorted({
        transport.representative_ordinal
        for transport in anchor_root_transports()
    }))
    rows = _run_root_ordinals(representatives, workers=workers, caps=caps)
    return OrbitRepresentativeRun(rows, caps)


@lru_cache(maxsize=1)
def representative_pair_oracle_report() -> dict[str, object]:
    """Replay equation (8.1) by two routes on every anchor-orbit leader.

    The direct route counts literal six-core/unused-zero-buffer pairs by
    distinct used-goal state.  The projected route removes the six flexible
    factors from the independently compiled port polynomial.  Agreement on
    all 653 leaders, followed by the verified root transport, covers every
    raw root without enumerating any six-core word.
    """

    from u3_plan10_transport import anchor_root_transports

    transports = anchor_root_transports()
    representatives = tuple(sorted({
        transport.representative_ordinal for transport in transports
    }))
    orbit_sizes = Counter(
        transport.representative_ordinal for transport in transports
    )
    rows = []
    expanded_total = 0
    for ordinal in representatives:
        problem = problem_from_root(ordinal)
        direct = direct_logical_pair_count(problem)
        projected = projected_logical_pair_count(problem)
        _require(direct == projected,
                 "literal and projected logical-pair oracles disagree")
        rows.append([ordinal, direct])
        expanded_total += direct * orbit_sizes[ordinal]
    payload = {
        "schema": "plan10_j1m7_representative_pair_oracles_v1",
        "representative_count": len(rows),
        "raw_root_count": FULL_ROOT_COUNT,
        "routes": ["literal_used_goal_dp", "projected_port_polynomial"],
        "rows": rows,
        "expanded_logical_pair_count": expanded_total,
        "transport_used_for_complete_mathematical_counts_only": True,
    }
    digest = stable_digest(payload)
    _require(expanded_total == EXPECTED_EXPANDED_LOGICAL_PAIR_COUNT,
             "all-root logical-pair population changed")
    if EXPECTED_REPRESENTATIVE_PAIR_ORACLE_SHA256:
        _require(digest == EXPECTED_REPRESENTATIVE_PAIR_ORACLE_SHA256,
                 "representative logical-pair census changed")
    return {
        "kind": "plan10_j1m7_representative_pair_oracle_report",
        **payload,
        "pair_oracle_sha256": digest,
    }


@lru_cache(maxsize=1)
def near_core_port_spectrum_identity_report() -> dict[str, object]:
    """Rebuild the exact Plan-9/Plan-10 bridge on every raw root.

    At bidegree ``(h, nu_222)=(6,0)``, each port-polynomial monomial selects
    six low-profile nonlinear columns and leaves seven projected flexible
    domains.  Dividing by their common ``25**7`` multiplicity therefore
    counts exactly the concrete low-profile six-cores.  Plan 9 excludes
    residual weight at most seven; six size-two off-port masks have even XOR
    weight at most twelve.  Thus every such core is a Plan-10 near core.
    Equality with the independently measured campaign total proves that no
    other near cores occur.
    """

    from u3_margin_core import all_root_port_spectra

    rows = []
    for root_ordinal, spectrum in enumerate(all_root_port_spectra()):
        count, remainder = divmod(
            spectrum.coefficient(6, 0), NEAR_CORE_SPECTRUM_SCALE
        )
        _require(remainder == 0,
                 "minimum low-profile coefficient lost its 25^7 factor")
        rows.append([root_ordinal, count, spectrum.min_nu222])
    total = sum(row[1] for row in rows)
    positive = sum(row[1] > 0 for row in rows)
    maximum = max(rows, key=lambda row: row[1])
    iff = all((row[1] > 0) == (row[2] == 0) for row in rows)
    campaign_total = DOCUMENTED_ORBIT_CAMPAIGN[
        "expanded_mathematical_counts"
    ]["near_core_count"]
    payload = {
        "schema": "plan10_near_core_port_spectrum_identity_v1",
        "scale": NEAR_CORE_SPECTRUM_SCALE,
        "rows": rows,
    }
    digest = stable_digest(payload)
    _require(
        len(rows) == FULL_ROOT_COUNT
        and total == campaign_total == 1_576_056
        and positive == 7_369
        and maximum == [5_866, 4_808, 0]
        and iff
        and digest == EXPECTED_NEAR_CORE_SPECTRUM_SHA256,
        "Plan-9 port spectrum and Plan-10 near-core census diverged",
    )
    return {
        "kind": "plan10_near_core_port_spectrum_identity",
        "coefficient": "P_R[t^6 s^0]",
        "normalization": NEAR_CORE_SPECTRUM_SCALE,
        "normalized_total": total,
        "positive_root_count": positive,
        "zero_root_count": FULL_ROOT_COUNT - positive,
        "positive_iff_min_nu222_zero": iff,
        "maximum_root_ordinal": maximum[0],
        "maximum_root_count": maximum[1],
        "rows_sha256": digest,
        "campaign_total_needed_for_no_extra_near_cores": campaign_total,
        "no_extra_near_cores_after_total_comparison": True,
    }


def documented_orbit_campaign_report() -> dict[str, object]:
    """Return the frozen exact campaign ledger without rerunning it."""

    report = deepcopy(DOCUMENTED_ORBIT_CAMPAIGN)
    counts = report["expanded_mathematical_counts"]
    execution = report["representative_execution_counts"]
    bridge = report["near_core_port_spectrum_identity"]
    _require(type(counts) is dict and type(execution) is dict,
             "documented campaign ledgers are malformed")
    _require(
        report["status"] == "complete"
        and report["covered_raw_root_count"] == FULL_ROOT_COUNT
        and report["frontier_representatives"] == []
        and report["exact_all_root_miss"] is True
        and counts["processed_core_count"] == counts["total_core_count"]
        and counts["permanent_pruned_core_count"]
        + counts["visited_leaf_count"] == counts["total_core_count"]
        and counts["near_core_count"] == counts["visited_leaf_count"]
        == counts["residual_weight_12_count"]
        and counts["residual_weight_8_count"]
        == counts["residual_weight_10_count"]
        == counts["overlap_pair_count"]
        == counts["support_word_count"] == 0
        and execution["completed_representative_count"] == 653,
        "documented exact J.1m7 campaign is internally inconsistent",
    )
    _require(
        type(bridge) is dict
        and bridge["normalization"] == NEAR_CORE_SPECTRUM_SCALE
        and bridge["normalized_total"] == counts["near_core_count"]
        and bridge["positive_root_count"]
        == report["raw_roots_with_near_cores"]
        and bridge["zero_root_count"]
        == report["raw_roots_without_near_cores"]
        and bridge["positive_iff_min_nu222_zero"] is True
        and bridge["rows_sha256"] == EXPECTED_NEAR_CORE_SPECTRUM_SHA256,
        "documented port-spectrum/near-core identity is inconsistent",
    )
    report["representative_pair_oracle"] = {
        "expanded_logical_pair_count": EXPECTED_EXPANDED_LOGICAL_PAIR_COUNT,
        "pair_oracle_sha256": EXPECTED_REPRESENTATIVE_PAIR_ORACLE_SHA256,
        "two_exact_routes_agree": True,
    }
    return report


def verify_orbit_representative_run(
    run: OrbitRepresentativeRun, *, deep: bool = False,
) -> dict[str, object]:
    """Bind leader results to all 7,633 literal root arrows.

    ``deep=True`` replays one canonical literal leader-to-root dictionary
    arrow per orbit, nonidentity where that orbit has one.  The global column
    action is already covered by ``u3_symmetry``; this extra pass checks its
    root-local port/flexible/buffer restriction.
    """

    _require(type(run) is OrbitRepresentativeRun and type(deep) is bool,
             "orbit campaign verifier received malformed inputs")
    from u3_plan10_transport import (
        anchor_root_transports,
        root_transport_report,
        verify_root_transport,
    )

    transports = anchor_root_transports()
    if deep:
        by_representative = {}
        for transport in transports:
            by_representative.setdefault(
                transport.representative_ordinal, []
            ).append(transport)
        for representative in run.representatives:
            arrows = by_representative[representative]
            target = max(arrows, key=lambda item: item.target_ordinal)
            verify_root_transport(target, deep=True)

    transport = root_transport_report()
    _require(transport["root_count"] == FULL_ROOT_COUNT
             and transport["orbit_count"] == len(run.rows),
             "orbit campaign and transport atlas disagree")
    if run.complete:
        _require(run.covered_raw_root_count == FULL_ROOT_COUNT,
                 "terminal orbit campaign does not cover every raw root")
    payload = {
        "schema": "plan10_j1m7_orbit_coverage_v1",
        "representative_rows_sha256": run.rows_sha256,
        "configuration_sha256": run.caps.configuration_sha256,
        "transport_sha256": transport["transport_sha256"],
        "representative_count": len(run.rows),
        "raw_root_count": FULL_ROOT_COUNT,
        "covered_raw_root_count": run.covered_raw_root_count,
        "frontier_representatives": list(run.frontier_representatives),
        "expanded_mathematical_counts": run.expanded_mathematical_counts,
        "representative_execution_counts": run.representative_execution_counts,
        "exact_all_root_miss": run.exact_all_root_miss,
        "deep_root_local_arrow_replay": deep,
        "transport_used_for_mathematical_coverage": True,
        "transport_used_for_execution_counters": False,
        "partial_core_intervals_transportable": False,
    }
    payload["coverage_sha256"] = stable_digest(payload)
    return payload


def orbit_campaign_data(run: OrbitRepresentativeRun) -> dict[str, object]:
    """Encode the compact leader rows and their exact transport coverage."""

    _require(type(run) is OrbitRepresentativeRun,
             "orbit campaign encoder requires a typed run")
    payload: dict[str, object] = {
        "schema": "plan10_j1m7_orbit_representative_campaign_v1",
        "kind": "plan10_j1m7_orbit_representative_campaign",
        "schema_version": CAMPAIGN_SCHEMA_VERSION,
        "caps": run.caps.to_data(),
        "configuration_sha256": run.caps.configuration_sha256,
        "representatives": list(run.representatives),
        "row_fields": list(ROOT_ROW_FIELDS),
        "rows": [row.to_data() for row in run.rows],
        "rows_sha256": run.rows_sha256,
        "coverage": verify_orbit_representative_run(run),
    }
    payload["campaign_id"] = stable_digest(payload)
    return payload


def decode_orbit_campaign(value: object) -> OrbitRepresentativeRun:
    """Strictly decode and rebind every representative and coverage total."""

    _require(type(value) is dict, "orbit campaign JSON must be an object")
    required = {
        "schema", "kind", "schema_version", "caps",
        "configuration_sha256", "representatives", "row_fields", "rows",
        "rows_sha256", "coverage", "campaign_id",
    }
    _require(set(value) == required
             and value["schema"]
             == "plan10_j1m7_orbit_representative_campaign_v1"
             and value["kind"]
             == "plan10_j1m7_orbit_representative_campaign"
             and value["schema_version"] == CAMPAIGN_SCHEMA_VERSION,
             "orbit campaign schema, kind, or fields changed")
    caps = CampaignCaps.from_data(value["caps"])
    _require(type(value["rows"]) in (list, tuple)
             and tuple(value["row_fields"]) == ROOT_ROW_FIELDS,
             "orbit campaign row schema changed")
    run = OrbitRepresentativeRun(
        tuple(CampaignRootRow.from_data(row) for row in value["rows"]), caps
    )
    _require(list(run.representatives) == value["representatives"]
             and run.rows_sha256 == value["rows_sha256"]
             and run.caps.configuration_sha256
             == value["configuration_sha256"]
             and verify_orbit_representative_run(run) == value["coverage"],
             "orbit campaign rows, configuration, or coverage changed")
    payload = dict(value)
    campaign_id = payload.pop("campaign_id")
    _require(campaign_id == stable_digest(payload),
             "orbit campaign content digest changed")
    return run


def campaign_shard_data(run: CampaignRun) -> dict[str, object]:
    """Encode a strict, digest-bound raw-root interval."""

    _require(type(run) is CampaignRun,
             "campaign encoder requires a typed run")
    payload: dict[str, object] = {
        "schema": "plan10_j1m7_raw_root_campaign_v1",
        "kind": "plan10_j1m7_raw_root_campaign",
        "schema_version": CAMPAIGN_SCHEMA_VERSION,
        "root_interval": [run.start, run.stop],
        "join_method": CAMPAIGN_JOIN_METHOD,
        "caps": run.caps.to_data(),
        "configuration_sha256": run.configuration_sha256,
        "row_fields": list(ROOT_ROW_FIELDS),
        "rows": [row.to_data() for row in run.rows],
        "rows_sha256": run.rows_sha256,
        "aggregates": run.aggregates,
        "completed_root_ordinals": list(run.completed_root_ordinals),
        "frontier_root_ordinals": list(run.frontier_root_ordinals),
        "outcome": run.outcome,
        "partial_frontier_is_a_miss": False,
        "transport_used_for_execution": False,
    }
    payload["campaign_id"] = stable_digest(payload)
    return payload


def decode_campaign_shard(value: object) -> CampaignRun:
    """Strictly decode, canonically rebind, and recompute every aggregate."""

    _require(type(value) is dict,
             "campaign shard JSON must be an object")
    required = {
        "schema", "kind", "schema_version", "root_interval", "join_method",
        "caps", "configuration_sha256", "row_fields", "rows",
        "rows_sha256", "aggregates", "completed_root_ordinals",
        "frontier_root_ordinals", "outcome", "partial_frontier_is_a_miss",
        "transport_used_for_execution", "campaign_id",
    }
    _require(set(value) == required,
             "campaign shard has missing or extra fields")
    _require(
        value["schema"] == "plan10_j1m7_raw_root_campaign_v1"
        and value["kind"] == "plan10_j1m7_raw_root_campaign"
        and value["schema_version"] == CAMPAIGN_SCHEMA_VERSION
        and value["join_method"] == CAMPAIGN_JOIN_METHOD,
        "campaign schema, kind, version, or join method changed",
    )
    _require(value["partial_frontier_is_a_miss"] is False
             and value["transport_used_for_execution"] is False,
             "campaign codec broadened frontier or transport authority")
    interval = value["root_interval"]
    _require(type(interval) in (list, tuple) and len(interval) == 2,
             "campaign root interval is malformed")
    start, stop = interval
    _require(type(value["row_fields"]) in (list, tuple)
             and tuple(value["row_fields"]) == ROOT_ROW_FIELDS,
             "campaign compact row schema changed")
    _require(type(value["rows"]) in (list, tuple),
             "campaign rows are not an array")
    caps = CampaignCaps.from_data(value["caps"])
    try:
        rows = tuple(CampaignRootRow.from_data(row) for row in value["rows"])
        run = CampaignRun(start, stop, rows, caps)
    except (TypeError, ValueError) as exc:
        if isinstance(exc, Plan10CampaignError):
            raise
        raise Plan10CampaignError("campaign shard fields are malformed") from exc
    _require(value["configuration_sha256"] == run.configuration_sha256,
             "campaign configuration digest changed")
    _require(value["rows_sha256"] == run.rows_sha256,
             "campaign compact-row digest changed")
    _require(type(value["aggregates"]) is dict
             and set(value["aggregates"]) == set(AGGREGATE_FIELDS)
             and all(type(item) is int and item >= 0
                     for item in value["aggregates"].values())
             and value["aggregates"] == run.aggregates,
             "campaign aggregates differ from literal rows")
    _require(type(value["completed_root_ordinals"]) in (list, tuple)
             and all(type(item) is int
                     for item in value["completed_root_ordinals"])
             and tuple(value["completed_root_ordinals"])
             == run.completed_root_ordinals,
             "campaign completed-root ledger changed")
    _require(type(value["frontier_root_ordinals"]) in (list, tuple)
             and all(type(item) is int
                     for item in value["frontier_root_ordinals"])
             and tuple(value["frontier_root_ordinals"])
             == run.frontier_root_ordinals,
             "campaign frontier-root ledger changed")
    _require(value["outcome"] == run.outcome,
             "campaign outcome differs from its frontiers/support counts")
    payload = dict(value)
    campaign_id = payload.pop("campaign_id")
    _require(campaign_id == stable_digest(payload),
             "campaign content digest changed")
    return run


def combine_campaign_runs(runs: tuple[CampaignRun, ...]) -> CampaignRun:
    """Combine adjacent raw-root intervals without hiding any frontier."""

    _require(type(runs) is tuple and bool(runs)
             and all(type(run) is CampaignRun for run in runs),
             "campaign combiner requires a nonempty tuple of typed runs")
    for left, right in zip(runs, runs[1:]):
        _require(left.stop == right.start,
                 "campaign ranges have a gap, overlap, or reordering")
        _require(left.caps == right.caps,
                 "campaign ranges use different frozen cap profiles")
    return CampaignRun(
        runs[0].start,
        runs[-1].stop,
        tuple(row for run in runs for row in run.rows),
        runs[0].caps,
    )


TRANSPORT_COUNT_FIELDS = (
    "total_core_count",
    "processed_core_count",
    "permanent_pruned_core_count",
    "visited_leaf_count",
    "near_core_count",
    "residual_weight_8_count",
    "residual_weight_10_count",
    "residual_weight_12_count",
    "logical_buffer_test_count",
    "overlap_pair_count",
    "buffered_weight_1_count",
    "buffered_weight_3_count",
    "buffered_weight_5_count",
    "flexible_capacity_survivor_count",
    "flexible_matching_failure_count",
    "supporting_six_core_count",
    "successful_core_buffer_pair_count",
    "support_word_count",
    "support_replay_count",
)


def transport_count_crosscheck(
    run: CampaignRun, *, deep: bool = False
) -> dict[str, object]:
    """Compare complete-root mathematical counts within anchor orbits.

    This function cannot be called on a frontier-bearing run.  Candidate-index
    checks, transition counts, peak states, digests, and witness identifiers
    are intentionally absent: they are execution or root-specific data, not
    quantities this symmetry transport is authorized to synthesize.
    """

    _require(type(run) is CampaignRun and run.complete,
             "transport cross-check requires complete raw-root rows")
    _require(type(deep) is bool,
             "transport deep-check flag is malformed")
    from u3_plan10_transport import (
        anchor_root_transports,
        verify_root_transport,
    )

    transports = anchor_root_transports()
    by_ordinal = {row.root_ordinal: row for row in run.rows}
    groups: dict[int, list[CampaignRootRow]] = {}
    arrows = {}
    for transport in transports:
        row = by_ordinal.get(transport.target_ordinal)
        if row is not None:
            groups.setdefault(transport.representative_ordinal, []).append(row)
            arrows[transport.target_ordinal] = transport

    comparison_count = 0
    verified_arrows = 0
    for representative, rows in sorted(groups.items()):
        ordered = sorted(rows, key=lambda row: row.root_ordinal)
        baseline = ordered[0].scientific_count_tuple
        for row in ordered:
            _require(row.scientific_count_tuple == baseline,
                     "complete raw roots in one anchor orbit disagree")
            if deep or row.root_ordinal != representative:
                verify_root_transport(arrows[row.root_ordinal], deep=deep)
                verified_arrows += 1
        comparison_count += max(0, len(ordered) - 1)

    payload = {
        "schema": "plan10_complete_root_transport_count_crosscheck_v1",
        "root_interval": [run.start, run.stop],
        "rows_sha256": run.rows_sha256,
        "orbit_groups_seen": len(groups),
        "within_orbit_comparison_count": comparison_count,
        "verified_transport_arrow_count": verified_arrows,
        "count_fields": list(TRANSPORT_COUNT_FIELDS),
        "complete_roots_only": True,
        "partial_core_intervals_transportable": False,
        "execution_counters_transported": False,
    }
    payload["crosscheck_sha256"] = stable_digest(payload)
    return payload


def campaign_report(run: CampaignRun) -> dict[str, object]:
    """Small human-facing summary; the strict shard remains replay material."""

    _require(type(run) is CampaignRun,
             "campaign report requires a typed run")
    return {
        "kind": "plan10_j1m7_raw_root_campaign_report",
        "root_interval": [run.start, run.stop],
        "completed_root_count": len(run.completed_root_ordinals),
        "frontier_root_ordinals": list(run.frontier_root_ordinals),
        "outcome": run.outcome,
        "aggregates": run.aggregates,
        "rows_sha256": run.rows_sha256,
        "configuration_sha256": run.configuration_sha256,
        "literal_campaign_shard": campaign_shard_data(run),
        "claim_scope": (
            "exact J.1m_7 support coverage of completed prefixes in this "
            "half-open raw-root interval"
        ),
    }


__all__ = [
    "AGGREGATE_FIELDS",
    "CAMPAIGN_JOIN_METHOD",
    "CampaignCaps",
    "CampaignRootRow",
    "CampaignRun",
    "DOCUMENTED_ORBIT_CAMPAIGN",
    "OrbitRepresentativeRun",
    "EXPECTED_EXPANDED_LOGICAL_PAIR_COUNT",
    "EXPECTED_NEAR_CORE_SPECTRUM_SHA256",
    "EXPECTED_REPRESENTATIVE_PAIR_ORACLE_SHA256",
    "FROZEN_CAMPAIGN_CAPS",
    "FROZEN_CONFIGURATION_SHA256",
    "FULL_ROOT_COUNT",
    "NEAR_CORE_SPECTRUM_SCALE",
    "Plan10CampaignError",
    "ROOT_ROW_FIELDS",
    "TRANSPORT_COUNT_FIELDS",
    "campaign_report",
    "campaign_shard_data",
    "combine_campaign_runs",
    "decode_campaign_shard",
    "decode_orbit_campaign",
    "documented_orbit_campaign_report",
    "near_core_port_spectrum_identity_report",
    "orbit_campaign_data",
    "representative_pair_oracle_report",
    "run_campaign_range",
    "run_full_campaign",
    "run_orbit_representative_campaign",
    "transport_count_crosscheck",
    "verify_orbit_representative_run",
]
