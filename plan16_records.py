#!/usr/bin/env python3
"""Strict compact records for Plan 16's exact continuation layer.

The records here bind executable ordering and transition data.  Digests make
the finite continuation resumable; they never replace literal term equality
or transition replay.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from plan14_records import SparseEntries, add_sparse, negate_sparse
from u3_branch import stable_digest
from u3_plan15_grammar import GrammarProduction, TermKey


PLAN16_SCHEMA_VERSION = 1
LEGACY_FEEDBACK_PROCESSED_PAIRS = 301_266
LEGACY_FEEDBACK_NEXT_STATE_ID = (
    "05898efc9bc6cc4750f2820fec3941f36c14c2f7a1408e79ff3fdd6968470ba1"
)
LEGACY_FEEDBACK_NEXT_PRODUCTION_ID = (
    "0915514150e6edcd1f56a30c88b97dbf71e84de42e2e19daff428e8e4821872b"
)


class Plan16RecordError(ValueError):
    """A Plan-16 registry, checkpoint, or replay record is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan16RecordError(message)


LegacyWorklistPair = tuple[int, str, str]


def _require_worklist_pair(
    value: LegacyWorklistPair | None, message: str,
) -> None:
    if value is None:
        return
    _require(
        type(value) is tuple and len(value) == 3
        and type(value[0]) is int and value[0] >= 0
        and all(type(item) is str and len(item) == 64 for item in value[1:]),
        message,
    )


def _canonical_terms(values: Sequence[TermKey]) -> tuple[TermKey, ...]:
    rows = tuple(values)
    _require(rows and rows == tuple(sorted(rows)),
             "production side is empty or noncanonical")
    return rows


def _term_difference(
    produced: Sequence[TermKey], required: Sequence[TermKey],
) -> SparseEntries:
    return add_sparse(
        *(entries for _, entries in produced),
        *(negate_sparse(entries) for _, entries in required),
    )


@dataclass(frozen=True, slots=True)
class G15Production:
    """One deterministic, exact oriented arrow in the ``G15+`` registry."""

    production_id: str
    kind: str
    priority_class: str
    required_terms: tuple[TermKey, ...]
    produced_terms: tuple[TermKey, ...]
    boundary_entries: SparseEntries
    goal_pair: tuple[int, int] | None
    molecule_leaf_count: int
    resource_columns: tuple[int, ...]
    has_junction: bool
    provenance_ids: tuple[str, ...]
    grammar_production: GrammarProduction

    def __post_init__(self) -> None:
        _require(type(self.production_id) is str
                 and len(self.production_id) == 64,
                 "G15+ production ID is malformed")
        _require(self.kind in {
            "base", "learned_demand", "learned_strict",
            "learned_report_only",
        }, "G15+ production kind is invalid")
        _require(self.priority_class in {
            "base", "demand_producing", "strict_decrease",
            "equal_complexity_bridge",
        }, "G15+ production priority is invalid")
        required = _canonical_terms(self.required_terms)
        produced = _canonical_terms(self.produced_terms)
        _require(len({column for column, _ in required}) == len(required)
                 and len({column for column, _ in produced}) == len(produced),
                 "G15+ production side repeats a support column")
        _require(self.boundary_entries
                 == _term_difference(produced, required),
                 "G15+ production boundary does not replay")
        _require(
            (self.goal_pair is None and self.molecule_leaf_count == 0)
            or (type(self.goal_pair) is tuple and len(self.goal_pair) == 2
                and self.goal_pair[0] < self.goal_pair[1]
                and self.molecule_leaf_count == 1),
            "G15+ production goal/leaf binding is malformed",
        )
        endpoints = required + produced
        columns = tuple(sorted({column for column, _ in endpoints}))
        _require(self.resource_columns == columns,
                 "G15+ production resource columns do not bind endpoints")
        _require(type(self.has_junction) is bool,
                 "G15+ junction flag is not Boolean")
        _require(type(self.provenance_ids) is tuple and self.provenance_ids
                 and self.provenance_ids
                 == tuple(sorted(set(self.provenance_ids))),
                 "G15+ production provenance is empty or noncanonical")
        gp = self.grammar_production
        _require(type(gp) is GrammarProduction
                 and gp.production_id == self.production_id
                 and gp.required_terms == required
                 and gp.produced_terms == produced
                 and gp.boundary_entries == self.boundary_entries
                 and gp.goal_pair == self.goal_pair
                 and gp.molecule_leaf_count == self.molecule_leaf_count,
                 "G15+ grammar witness disagrees with its wrapper")

    @property
    def source_cost(self) -> int:
        return len(self.required_terms)

    @property
    def target_cost(self) -> int:
        return len(self.produced_terms)

    @property
    def deficit(self) -> int:
        return self.source_cost - self.target_cost

    def to_data(self, *, include_terms: bool = False) -> dict[str, object]:
        return {
            "production_id": self.production_id,
            "kind": self.kind,
            "priority_class": self.priority_class,
            "source_cost": self.source_cost,
            "target_cost": self.target_cost,
            "deficit": self.deficit,
            "required_columns": [column for column, _ in self.required_terms],
            "produced_columns": [column for column, _ in self.produced_terms],
            "boundary_entries": [list(row) for row in self.boundary_entries],
            "goal_pair": None if self.goal_pair is None else list(self.goal_pair),
            "molecule_leaf_count": self.molecule_leaf_count,
            "resource_columns": list(self.resource_columns),
            "has_junction": self.has_junction,
            "provenance_ids": list(self.provenance_ids),
            "required_terms": (
                [[column, [list(row) for row in entries]]
                 for column, entries in self.required_terms]
                if include_terms else []
            ),
            "produced_terms": (
                [[column, [list(row) for row in entries]]
                 for column, entries in self.produced_terms]
                if include_terms else []
            ),
        }


@dataclass(frozen=True, slots=True)
class FeedbackCheckpoint:
    """Inclusive first-unvisited checkpoint in the legacy logical worklist."""

    ordering_schema: str
    convention: str
    chart_state_set_sha256: str
    chart_provenance_sha256: str
    ambiguity_relation_set_sha256: str
    ambiguity_context_set_sha256: str
    feedback_production_set_sha256: str
    ordered_worklist_sha256: str
    processed_prefix_sha256: str
    processed_logical_pair_count: int
    next_ordinal: int
    next_state_id: str
    next_production_id: str

    def __post_init__(self) -> None:
        _require(self.ordering_schema
                 == "plan15_state_then_demand_feedback_production_v1"
                 and self.convention == "inclusive_first_unvisited_zero_based",
                 "feedback checkpoint ordering contract changed")
        digests = (
            self.chart_state_set_sha256, self.chart_provenance_sha256,
            self.ambiguity_relation_set_sha256,
            self.ambiguity_context_set_sha256,
            self.feedback_production_set_sha256,
            self.ordered_worklist_sha256, self.processed_prefix_sha256,
            self.next_state_id, self.next_production_id,
        )
        _require(all(type(value) is str and len(value) == 64
                     for value in digests),
                 "feedback checkpoint digest or ID is malformed")
        _require(self.processed_logical_pair_count
                 == self.next_ordinal == LEGACY_FEEDBACK_PROCESSED_PAIRS,
                 "feedback checkpoint ordinal is off by one")
        _require(self.next_state_id == LEGACY_FEEDBACK_NEXT_STATE_ID
                 and self.next_production_id
                 == LEGACY_FEEDBACK_NEXT_PRODUCTION_ID,
                 "feedback checkpoint does not name the published pair")

    def to_data(self) -> dict[str, object]:
        return {
            "ordering_schema": self.ordering_schema,
            "convention": self.convention,
            "chart_state_set_sha256": self.chart_state_set_sha256,
            "chart_provenance_sha256": self.chart_provenance_sha256,
            "ambiguity_relation_set_sha256": self.ambiguity_relation_set_sha256,
            "ambiguity_context_set_sha256": self.ambiguity_context_set_sha256,
            "feedback_production_set_sha256": self.feedback_production_set_sha256,
            "ordered_worklist_sha256": self.ordered_worklist_sha256,
            "processed_prefix_sha256": self.processed_prefix_sha256,
            "processed_logical_pair_count": self.processed_logical_pair_count,
            "next_ordinal": self.next_ordinal,
            "next_state_id": self.next_state_id,
            "next_production_id": self.next_production_id,
        }


@dataclass(frozen=True, slots=True)
class TransitionCursor:
    """Inclusive first-unvisited cursor in the dense source-complete agenda."""

    convention: str
    processed_transition_count: int
    next_transition_ordinal: int
    legacy_ordinal: int
    state_id: str
    production_id: str

    def __post_init__(self) -> None:
        _require(self.convention == "inclusive_first_unvisited_zero_based",
                 "transition cursor convention is invalid")
        _require(self.processed_transition_count == self.next_transition_ordinal
                 and self.processed_transition_count >= 0
                 and self.legacy_ordinal >= LEGACY_FEEDBACK_PROCESSED_PAIRS,
                 "transition cursor is not a dense first-unvisited prefix")
        _require(all(type(value) is str and len(value) == 64
                     for value in (self.state_id, self.production_id)),
                 "transition cursor IDs are malformed")

    def to_data(self) -> dict[str, object]:
        return {
            "convention": self.convention,
            "processed_transition_count": self.processed_transition_count,
            "next_transition_ordinal": self.next_transition_ordinal,
            "legacy_ordinal": self.legacy_ordinal,
            "state_id": self.state_id,
            "production_id": self.production_id,
        }


@dataclass(frozen=True, slots=True)
class ResumeBoundaryControl:
    state_id: str
    production_id: str
    source_complete: bool
    application_count: int
    dense_source_complete_ordinal: int | None
    transition_reason: str
    result_state_id: str | None
    reached_demand_columns: tuple[int, ...]

    def __post_init__(self) -> None:
        _require(self.state_id == LEGACY_FEEDBACK_NEXT_STATE_ID
                 and self.production_id
                 == LEGACY_FEEDBACK_NEXT_PRODUCTION_ID,
                 "resume control did not apply the published boundary pair")
        _require(type(self.source_complete) is bool
                 and type(self.application_count) is int
                 and self.application_count == 1
                 and type(self.transition_reason) is str
                 and self.transition_reason,
                 "resume control result is malformed")
        _require(
            (self.source_complete
             and type(self.dense_source_complete_ordinal) is int
             and self.dense_source_complete_ordinal >= 0)
            or (not self.source_complete
                and self.dense_source_complete_ordinal is None),
            "resume control dense-agenda membership is malformed",
        )
        _require(self.result_state_id is None
                 or (type(self.result_state_id) is str
                     and len(self.result_state_id) == 64),
                 "resume control result-state ID is malformed")
        _require(
            (self.source_complete
             and self.transition_reason != "required_exact_source_absent")
            or (not self.source_complete
                and self.transition_reason == "required_exact_source_absent"
                and self.result_state_id is None),
            "resume control disagrees with the literal first guard",
        )
        _require(self.reached_demand_columns
                 == tuple(sorted(set(self.reached_demand_columns))),
                 "resume control demand columns are noncanonical")

    def to_data(self) -> dict[str, object]:
        return {
            "state_id": self.state_id,
            "production_id": self.production_id,
            "source_complete": self.source_complete,
            "application_count": self.application_count,
            "dense_source_complete_ordinal": (
                self.dense_source_complete_ordinal
            ),
            "transition_reason": self.transition_reason,
            "result_state_id": self.result_state_id,
            "reached_demand_columns": list(self.reached_demand_columns),
        }


@dataclass(frozen=True, slots=True)
class LogicalFeedbackLedger:
    """Complete U/I accounting for the legacy demand-feedback worklist."""

    total_pair_count: int
    processed_prefix_count: int
    suffix_pair_count: int
    suffix_source_absent_count: int
    suffix_source_complete_count: int
    full_worklist_sha256: str
    suffix_sha256: str
    source_complete_agenda_sha256: str
    source_classification_sha256: str
    first_source_absent_pair: LegacyWorklistPair | None
    last_source_absent_pair: LegacyWorklistPair | None
    first_source_complete_pair: LegacyWorklistPair | None
    last_source_complete_pair: LegacyWorklistPair | None
    source_guard_probes: tuple[tuple[int, str, str, bool], ...]

    def __post_init__(self) -> None:
        _require(self.total_pair_count == (
            self.processed_prefix_count + self.suffix_pair_count
        ) and self.processed_prefix_count == LEGACY_FEEDBACK_PROCESSED_PAIRS,
                 "logical feedback prefix/suffix accounting is not gap-free")
        _require(self.suffix_pair_count == (
            self.suffix_source_absent_count + self.suffix_source_complete_count
        ), "logical feedback U/I partition is incomplete")
        _require(all(type(value) is str and len(value) == 64 for value in (
            self.full_worklist_sha256, self.suffix_sha256,
            self.source_complete_agenda_sha256,
            self.source_classification_sha256,
        )), "logical feedback digest is malformed")
        for pair in (
            self.first_source_absent_pair, self.last_source_absent_pair,
            self.first_source_complete_pair, self.last_source_complete_pair,
        ):
            _require_worklist_pair(
                pair, "logical feedback endpoint pair is malformed",
            )
            _require(
                pair is None
                or pair[0] >= LEGACY_FEEDBACK_PROCESSED_PAIRS,
                "logical feedback endpoint precedes the suffix",
            )
        _require(
            (self.suffix_source_absent_count == 0
             and self.first_source_absent_pair is None
             and self.last_source_absent_pair is None)
            or (self.suffix_source_absent_count > 0
                and self.first_source_absent_pair is not None
                and self.last_source_absent_pair is not None
                and self.first_source_absent_pair[0]
                <= self.last_source_absent_pair[0]),
            "logical feedback absent endpoints disagree with their count",
        )
        _require(
            (self.suffix_source_complete_count == 0
             and self.first_source_complete_pair is None
             and self.last_source_complete_pair is None)
            or (self.suffix_source_complete_count > 0
                and self.first_source_complete_pair is not None
                and self.last_source_complete_pair is not None
                and self.first_source_complete_pair[0]
                <= self.last_source_complete_pair[0]),
            "logical feedback complete endpoints disagree with their count",
        )
        _require(
            type(self.source_guard_probes) is tuple
            and all(
                type(row) is tuple and len(row) == 4
                and type(row[0]) is int
                and row[0] >= LEGACY_FEEDBACK_PROCESSED_PAIRS
                and all(type(value) is str and len(value) == 64
                        for value in row[1:3])
                and type(row[3]) is bool
                for row in self.source_guard_probes
            ),
            "logical feedback source-guard probes are noncanonical",
        )
        _require(
            len(self.source_guard_probes) == len(set(self.source_guard_probes))
            and self.source_guard_probes
            == tuple(sorted(self.source_guard_probes,
                            key=lambda row: row[:3])),
            "logical feedback source-guard probes are noncanonical",
        )
        probe_dispositions = {row[3] for row in self.source_guard_probes}
        _require(
            (self.suffix_source_absent_count == 0 or False in probe_dispositions)
            and (self.suffix_source_complete_count == 0
                 or True in probe_dispositions),
            "logical feedback source-guard probes omit a live disposition",
        )
        probe_set = set(self.source_guard_probes)
        for pair, disposition in (
            (self.first_source_absent_pair, False),
            (self.last_source_absent_pair, False),
            (self.first_source_complete_pair, True),
            (self.last_source_complete_pair, True),
        ):
            _require(
                pair is None or pair + (disposition,) in probe_set,
                "logical feedback endpoint is absent from guard probes",
            )

    def to_data(self) -> dict[str, object]:
        return {
            "total_pair_count": self.total_pair_count,
            "processed_prefix_count": self.processed_prefix_count,
            "suffix_pair_count": self.suffix_pair_count,
            "suffix_source_absent_count": self.suffix_source_absent_count,
            "suffix_source_complete_count": self.suffix_source_complete_count,
            "full_worklist_sha256": self.full_worklist_sha256,
            "suffix_sha256": self.suffix_sha256,
            "source_complete_agenda_sha256": self.source_complete_agenda_sha256,
            "source_classification_sha256": self.source_classification_sha256,
            "first_source_absent_pair": (
                None if self.first_source_absent_pair is None
                else list(self.first_source_absent_pair)
            ),
            "last_source_absent_pair": (
                None if self.last_source_absent_pair is None
                else list(self.last_source_absent_pair)
            ),
            "first_source_complete_pair": (
                None if self.first_source_complete_pair is None
                else list(self.first_source_complete_pair)
            ),
            "last_source_complete_pair": (
                None if self.last_source_complete_pair is None
                else list(self.last_source_complete_pair)
            ),
            "source_guard_probes": [list(row)
                                    for row in self.source_guard_probes],
            "gap_free": True,
        }


@dataclass(frozen=True, slots=True)
class LegacyDemandHit:
    """One exact demand-bearing result in the replayed legacy suffix."""

    legacy_ordinal: int
    source_state_id: str
    production_id: str
    result_state_id: str
    demand_terms: tuple[TermKey, ...]

    def __post_init__(self) -> None:
        _require(
            type(self.legacy_ordinal) is int
            and self.legacy_ordinal >= LEGACY_FEEDBACK_PROCESSED_PAIRS
            and all(type(value) is str and len(value) == 64 for value in (
                self.source_state_id, self.production_id,
                self.result_state_id,
            )),
            "legacy demand-hit identity is malformed",
        )
        _require(
            type(self.demand_terms) is tuple and self.demand_terms
            and self.demand_terms == tuple(sorted(set(self.demand_terms)))
            and all(
                type(term) is tuple and len(term) == 2
                and type(term[0]) is int and type(term[1]) is tuple
                for term in self.demand_terms
            ),
            "legacy demand-hit exact signed terms are noncanonical",
        )

    @property
    def ordering_key(self) -> tuple[object, ...]:
        return (
            self.legacy_ordinal, self.source_state_id,
            self.production_id, self.result_state_id, self.demand_terms,
        )

    def to_data(self) -> dict[str, object]:
        return {
            "legacy_ordinal": self.legacy_ordinal,
            "source_state_id": self.source_state_id,
            "production_id": self.production_id,
            "result_state_id": self.result_state_id,
            "demand_terms": [
                [column, [list(row) for row in entries]]
                for column, entries in self.demand_terms
            ],
        }


@dataclass(frozen=True, slots=True)
class TransitionReplayLedger:
    replay_cap: int
    agenda_count: int
    replayed_count: int
    rejection_histogram: tuple[tuple[str, int], ...]
    result_count: int
    distinct_result_count: int
    reached_demand_count: int
    first_demand_hit: dict[str, object] | None
    demand_hits: tuple[LegacyDemandHit, ...]
    demand_hit_set_sha256: str
    cursor: TransitionCursor | None
    first_replayed_pair: LegacyWorklistPair | None
    last_replayed_pair: LegacyWorklistPair | None
    replay_prefix_sha256: str
    result_set_sha256: str

    def __post_init__(self) -> None:
        _require(0 <= self.replayed_count <= self.agenda_count
                 and self.replayed_count <= self.replay_cap,
                 "transition replay population exceeds its agenda or cap")
        _require((self.cursor is None and self.replayed_count == self.agenda_count)
                 or (self.cursor is not None
                     and self.cursor.processed_transition_count
                     == self.replayed_count
                     and self.replayed_count < self.agenda_count),
                 "transition replay cursor disagrees with dense prefix")
        for pair in (self.first_replayed_pair, self.last_replayed_pair):
            _require_worklist_pair(
                pair, "transition replay endpoint pair is malformed",
            )
        _require(
            (self.replayed_count == 0
             and self.first_replayed_pair is None
             and self.last_replayed_pair is None)
            or (self.replayed_count > 0
                and self.first_replayed_pair is not None
                and self.last_replayed_pair is not None
                and self.first_replayed_pair[0]
                <= self.last_replayed_pair[0]),
            "transition replay endpoints disagree with the dense prefix",
        )
        _require(self.rejection_histogram
                 == tuple(sorted(self.rejection_histogram))
                 and all(type(reason) is str and count > 0
                         for reason, count in self.rejection_histogram),
                 "transition rejection histogram is malformed")
        _require(0 <= self.distinct_result_count <= self.result_count
                 <= self.replayed_count
                 and self.reached_demand_count >= 0,
                 "transition replay result populations are malformed")
        _require(
            self.demand_hits == tuple(sorted(
                self.demand_hits, key=lambda row: row.ordering_key
            ))
            and len({row.ordering_key for row in self.demand_hits})
            == len(self.demand_hits),
            "legacy demand-hit witnesses are duplicated or noncanonical",
        )
        reached_terms = {
            term for witness in self.demand_hits
            for term in witness.demand_terms
        }
        _require(
            self.reached_demand_count == len(reached_terms)
            and self.first_demand_hit == (
                None if not self.demand_hits
                else self.demand_hits[0].to_data()
            )
            and self.demand_hit_set_sha256 == stable_digest([
                row.to_data() for row in self.demand_hits
            ]),
            "legacy demand-hit witness population or digest disagrees",
        )
        _require(
            all(
                self.first_replayed_pair is not None
                and self.first_replayed_pair[0] <= row.legacy_ordinal
                and self.last_replayed_pair is not None
                and row.legacy_ordinal <= self.last_replayed_pair[0]
                for row in self.demand_hits
            ),
            "legacy demand-hit witness falls outside the replayed prefix",
        )
        _require(all(type(value) is str and len(value) == 64
                     for value in (
                         self.replay_prefix_sha256, self.result_set_sha256,
                         self.demand_hit_set_sha256,
                     )), "transition replay digest is malformed")

    @property
    def complete(self) -> bool:
        return self.cursor is None

    def to_data(self) -> dict[str, object]:
        return {
            "status": "complete" if self.complete else "unknown_frontier",
            "replay_cap": self.replay_cap,
            "agenda_count": self.agenda_count,
            "replayed_count": self.replayed_count,
            "rejection_histogram": dict(self.rejection_histogram),
            "result_count": self.result_count,
            "distinct_result_count": self.distinct_result_count,
            "reached_demand_count": self.reached_demand_count,
            "demand_hit_witness_count": len(self.demand_hits),
            "first_demand_hit": self.first_demand_hit,
            "demand_hits": [row.to_data() for row in self.demand_hits],
            "demand_hit_set_sha256": self.demand_hit_set_sha256,
            "cursor": None if self.cursor is None else self.cursor.to_data(),
            "first_replayed_pair": (
                None if self.first_replayed_pair is None
                else list(self.first_replayed_pair)
            ),
            "last_replayed_pair": (
                None if self.last_replayed_pair is None
                else list(self.last_replayed_pair)
            ),
            "replay_prefix_sha256": self.replay_prefix_sha256,
            "result_set_sha256": self.result_set_sha256,
        }


__all__ = [
    "FeedbackCheckpoint", "G15Production",
    "LEGACY_FEEDBACK_NEXT_PRODUCTION_ID", "LEGACY_FEEDBACK_NEXT_STATE_ID",
    "LEGACY_FEEDBACK_PROCESSED_PAIRS", "LegacyDemandHit",
    "LogicalFeedbackLedger",
    "LegacyWorklistPair",
    "PLAN16_SCHEMA_VERSION", "Plan16RecordError", "ResumeBoundaryControl",
    "TransitionCursor", "TransitionReplayLedger",
]
