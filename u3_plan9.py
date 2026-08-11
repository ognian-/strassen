#!/usr/bin/env python3
"""Coordinator for Plan 9's minimum nonlinear-margin core campaign."""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
import json
from typing import Callable

from exact_linalg import Q
from plan9_records import (
    Plan9Manifest,
    Plan9SteeringRecord,
    Plan9SupportFrontier,
    Plan9SupportResult,
    Plan9WorkUnit,
)
from u3_anchor import anchored_roots, fixed_anchor, root_census
from u3_branch import search_dictionary_digest, stable_digest
from u3_core_coefficients import (
    NONLINEAR_PROFILES,
    affine_separator_gate,
    all_one_gate,
    bounded_rational_probe,
    compile_coefficient_problem,
    finite_sign_gate,
    lift_known_core,
    normalized_term_chart,
)
from u3_deficit_atlas import (
    decompose_relative_presentations,
    exact_anchor_stabilizer,
    projected_template,
    reference_residual_terms,
)
from u3_j1m6 import (
    J1M6Frontier,
    J1M6Problem,
    J1M6SolveResult,
    make_shard,
    problem_from_root,
    solve_shard,
    transversal_count,
    verify_frontier,
)
from u3_margin_core import (
    phase1_margin_core_report,
    root_port_spectrum,
    root_structural_summary,
    widened_domain_report,
    widened_margin_domains,
)
from u3_plan8 import flexible_control_report, status_report as plan8_status_report
from u3_compiler import compile_columns, raw_dictionary
from u3_search import decomposition_from_indices
from u3_search_check import NONLINEAR_DIRTY_EXPORT_FIXTURE


INTEGRATION_ROOT_ORDINAL = 300
FULL_ROOT_COUNT = 7_633
CAMPAIGN_SHARDS = ((0, 2_545), (2_545, 5_089), (5_089, 7_633))

# These limits exceed the measured complete run by a generous margin.  They
# terminate work, never alter a domain or authorize a mathematical claim.
MAXIMUM_TRANSITIONS_PER_ROOT = 5_000_000
MAXIMUM_STATES_PER_ROOT = 1_000_000
MAXIMUM_SECONDS_PER_ROOT = 7_200

ORDERING_SHA256 = stable_digest({
    "schema": "plan9_j1m6_ordering_v1",
    "ports": "ascending physical boundary cell",
    "options": "ascending (goal,column) within each port",
    "cores": "depth-first lexicographic with distinct goal pins",
    "interval": "half-open concrete nonlinear-core ordinal",
})
CONFIGURATION_SHA256 = stable_digest({
    "schema": "plan9_j1m6_configuration_v1",
    "h": 6,
    "use_permanent_residual_lower_bound": True,
    "exact_residual_histogram": False,
    "maximum_transitions_per_root": MAXIMUM_TRANSITIONS_PER_ROOT,
    "maximum_states_per_root": MAXIMUM_STATES_PER_ROOT,
    "maximum_seconds_per_root": MAXIMUM_SECONDS_PER_ROOT,
    "higher_h_started": False,
})


class Plan9CoordinatorError(ValueError):
    """A phase result or coverage ledger is inconsistent."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan9CoordinatorError(message)


def _mask_cells(mask: int) -> tuple[int, ...]:
    output = []
    value = mask
    while value:
        bit = value & -value
        output.append(bit.bit_length() - 1)
        value ^= bit
    return tuple(output)


def target_digest() -> str:
    """Bind the canonical 729-bit matrix-multiplication target."""

    _, _, target, _ = raw_dictionary()
    return stable_digest({
        "schema": "u3_matrix_multiplication_target_cells_v1",
        "cells": list(_mask_cells(target)),
    })


def current_manifest() -> Plan9Manifest:
    census = root_census()
    domains = widened_domain_report()
    return Plan9Manifest(
        search_dictionary_digest(),
        target_digest(),
        fixed_anchor().anchor_sha256,
        census["root_manifest_sha256"],
        domains["exact_mask_preimage_sha256"],
    )


def phase0_report() -> dict[str, object]:
    """Replay the inherited theorem and reusable positive/negative controls."""

    status = plan8_status_report()
    flexible = flexible_control_report()
    _require(status["status"] == "complete"
             and status["result"] == "strict_J0_family_exactly_empty"
             and status["raw_roots_completed"] == FULL_ROOT_COUNT,
             "Plan-8 replay is not the completed strict-J.0 theorem")
    _require(flexible["equations_verified"] == 729
             and flexible["nonlinear_dirty_gate_status"] == "export_only"
             and flexible["nonlinear_dirty_rational_liftability"] == "unknown",
             "Plan-8 lift controls changed")
    return {
        "kind": "plan9_phase0_replay",
        "manifest": current_manifest().to_data(),
        "plan8_status": status,
        "all_flexible_positive": {
            "lift_sha256": flexible["lift_sha256"],
            "equations_verified": flexible["equations_verified"],
            "candidate_gate_status": flexible["candidate_gate_status"],
        },
        "nonlinear_dirty_control": {
            "status": flexible["nonlinear_dirty_gate_status"],
            "rational_liftability": flexible[
                "nonlinear_dirty_rational_liftability"
            ],
        },
    }


def domains_report() -> dict[str, object]:
    return {
        "kind": "plan9_domains",
        "manifest_id": current_manifest().manifest_id,
        "domains": widened_domain_report(),
    }


def port_census_report() -> dict[str, object]:
    report = phase1_margin_core_report()
    _require(report["root_count"] == FULL_ROOT_COUNT
             and report["h_min_histogram"] == {6: FULL_ROOT_COUNT}
             and report["multiport_violations"] == 0,
             "Phase-1 all-root theorem did not reach its exit gate")
    return {
        "kind": "plan9_port_census",
        "manifest_id": current_manifest().manifest_id,
        "phase1": report,
    }


def _work_unit(
    manifest: Plan9Manifest,
    root_ordinal: int,
    total: int,
    problem_sha256: str,
) -> Plan9WorkUnit:
    root = anchored_roots()[root_ordinal]
    return Plan9WorkUnit(
        manifest.manifest_id,
        root_ordinal,
        root.root_sha256,
        problem_sha256,
        manifest.domain_catalog_sha256,
        ORDERING_SHA256,
        CONFIGURATION_SHA256,
        (),
        0,
        total,
        MAXIMUM_TRANSITIONS_PER_ROOT,
        MAXIMUM_STATES_PER_ROOT,
        MAXIMUM_SECONDS_PER_ROOT,
    )


def _support_word(result: J1M6SolveResult) -> tuple[int, ...] | None:
    witness = result.first_support
    if witness is None:
        return None
    root = anchored_roots()[witness.core.root_ordinal]
    return tuple(sorted(
        fixed_anchor().indices
        + root.seed_indices
        + witness.core.columns
        + tuple(column for _, column in witness.flexible_choices)
    ))


def _record_result(
    work: Plan9WorkUnit, result: J1M6SolveResult
) -> Plan9SupportResult:
    problem = _canonical_problem_for_work(work)
    _require(
        result.problem_sha256 == work.problem_sha256
        and result.shard.problem_sha256 == work.problem_sha256
        and result.shard.start == work.interval_start
        and result.shard.stop == work.interval_stop
        and result.total_core_count == transversal_count(problem)
        and work.interval_stop <= result.total_core_count,
        "solver result does not cover the declared root/problem interval",
    )
    if result.completed:
        word = _support_word(result)
        witnesses = () if word is None else (word,)
        return Plan9SupportResult(
            work, True, result.support_word_count, witnesses, None
        )
    frontier = result.frontier
    _require(frontier is not None and frontier.next_ordinal == result.end,
             "unfinished solver result omitted its first-unvisited cursor")
    persisted = Plan9SupportFrontier(
        work.work_unit_id,
        work.problem_sha256,
        frontier.segment_sha256,
        frontier.exact_residual_histogram,
        frontier.use_permanent_prune,
        frontier.next_ordinal,
        result.support_word_count,
        _support_word(result),
        (),
        (),
        0,
        (),
        result.transitions,
        max(1, result.peak_states),
    )
    return Plan9SupportResult(work, False, None, (), persisted)


def _canonical_problem_for_work(
    work: Plan9WorkUnit, manifest: Plan9Manifest | None = None
) -> J1M6Problem:
    """Rebuild and bind a work unit to the frozen canonical campaign."""

    _require(type(work) is Plan9WorkUnit,
             "campaign work must be a typed Plan-9 work unit")
    campaign_manifest = current_manifest() if manifest is None else manifest
    _require(
        type(campaign_manifest) is Plan9Manifest
        and work.manifest_id == campaign_manifest.manifest_id
        and work.domain_catalog_sha256 == campaign_manifest.domain_catalog_sha256
        and work.ordering_sha256 == ORDERING_SHA256
        and work.configuration_sha256 == CONFIGURATION_SHA256
        and not work.transversal_prefix,
        "work unit does not belong to the frozen Plan-9 campaign",
    )
    root = anchored_roots()[work.root_ordinal]
    _require(root.root_sha256 == work.root_sha256,
             "work unit root digest does not match its ordinal")
    problem = problem_from_root(root)
    total = transversal_count(problem)
    _require(
        problem.problem_sha256 == work.problem_sha256
        and work.interval_start == 0
        and work.interval_stop == total,
        "work unit problem or concrete-core interval is not canonical",
    )
    return problem


def replay_persisted_frontier(
    work: Plan9WorkUnit,
    frontier: Plan9SupportFrontier,
    problem: J1M6Problem | None = None,
) -> bool:
    """Replay a persisted first-unvisited cursor and its partial witness."""

    canonical = _canonical_problem_for_work(work)
    if problem is not None:
        _require(type(problem) is J1M6Problem
                 and problem.problem_sha256 == canonical.problem_sha256,
                 "supplied frontier problem is not the canonical work problem")
    _require(
        frontier.work_unit_id == work.work_unit_id
        and frontier.problem_sha256 == work.problem_sha256
        and work.interval_start <= frontier.next_transversal_ordinal
        < work.interval_stop,
        "persisted frontier belongs to another work unit or interval",
    )
    solver_frontier = J1M6Frontier(
        frontier.problem_sha256,
        work.interval_start,
        work.interval_stop,
        frontier.next_transversal_ordinal,
        frontier.segment_sha256,
        frontier.exact_residual_histogram,
        frontier.use_permanent_prune,
    )
    verify_frontier(canonical, solver_frontier)
    replay = solve_shard(
        canonical,
        make_shard(canonical, start=work.interval_start,
                   stop=work.interval_stop),
        max_cores=frontier.next_transversal_ordinal - work.interval_start,
        exact_residual_histogram=frontier.exact_residual_histogram,
        use_permanent_prune=frontier.use_permanent_prune,
        reference_first_hit=True,
    )
    _require(
        replay.segment_sha256 == frontier.segment_sha256
        and replay.support_word_count == frontier.completed_support_count
        and _support_word(replay) == frontier.first_support_word,
        "persisted frontier counters or first witness differ on replay",
    )
    return True


@dataclass(frozen=True, slots=True)
class CampaignRun:
    start: int
    stop: int
    rows: tuple[tuple[object, ...], ...]
    work_units: tuple[Plan9WorkUnit, ...]
    support_results: tuple[Plan9SupportResult, ...]
    completed_roots: tuple[int, ...]
    frontier_roots: tuple[int, ...]
    total_cores: int
    evaluated_cores: int
    permanently_pruned_cores: int
    residual_gate_cores: int
    support_cores: int
    support_words: int
    transitions: int

    def __post_init__(self) -> None:
        _require(type(self.start) is int and type(self.stop) is int
                 and 0 <= self.start < self.stop <= FULL_ROOT_COUNT,
                 "campaign run interval is malformed")
        expected_length = self.stop - self.start
        _require(
            type(self.rows) is tuple
            and type(self.work_units) is tuple
            and type(self.support_results) is tuple
            and len(self.rows) == len(self.work_units)
            == len(self.support_results) == expected_length,
            "campaign run does not contain one row/work/result per root",
        )
        manifest = current_manifest()
        completed = []
        frontiers = []
        totals = Counter()
        for offset, (row, work, result) in enumerate(zip(
            self.rows, self.work_units, self.support_results
        )):
            ordinal = self.start + offset
            _require(type(row) is tuple and len(row) == 10,
                     "campaign result row is malformed")
            _require(type(work) is Plan9WorkUnit
                     and type(result) is Plan9SupportResult
                     and result.work_unit == work,
                     "campaign support result is attached to another work unit")
            problem = _canonical_problem_for_work(work, manifest)
            _require(work.root_ordinal == ordinal
                     and row[0] == ordinal
                     and row[1] == work.root_sha256
                     and row[2] == transversal_count(problem),
                     "campaign row is attached to another canonical root")
            _require(
                all(type(row[index]) is int and row[index] >= 0
                    for index in range(2, 9))
                and type(row[9]) is str and len(row[9]) == 64
                and all(character in "0123456789abcdef" for character in row[9]),
                "campaign row counters or segment digest are malformed",
            )
            processed = (row[2] if result.completed else
                         result.frontier.next_transversal_ordinal)
            _require(
                row[3] + row[4] == processed
                and row[6] <= row[5] <= row[3]
                and row[7] >= row[6],
                "campaign row counters do not partition the covered segment",
            )
            if result.completed:
                completed.append(ordinal)
                _require(result.exact_support_count == row[7],
                         "completed support count differs from its campaign row")
            else:
                frontiers.append(ordinal)
                frontier = result.frontier
                _require(frontier is not None
                         and frontier.segment_sha256 == row[9]
                         and frontier.completed_support_count == row[7]
                         and frontier.transitions == row[8],
                         "unfinished campaign row differs from its frontier")
            for key, value in zip(
                ("cores", "evaluated", "pruned", "gate", "support_cores",
                 "support_words", "transitions"),
                row[2:9],
            ):
                totals[key] += int(value)
        _require(self.completed_roots == tuple(completed)
                 and self.frontier_roots == tuple(frontiers),
                 "campaign completion ledger differs from its support records")
        _require(
            (
                self.total_cores, self.evaluated_cores,
                self.permanently_pruned_cores, self.residual_gate_cores,
                self.support_cores, self.support_words, self.transitions,
            ) == (
                totals["cores"], totals["evaluated"], totals["pruned"],
                totals["gate"], totals["support_cores"],
                totals["support_words"], totals["transitions"],
            ),
            "campaign aggregate counters differ from the literal root rows",
        )

    @property
    def work_unit_ids(self) -> tuple[str, ...]:
        return tuple(work.work_unit_id for work in self.work_units)

    @property
    def result_ids(self) -> tuple[str, ...]:
        return tuple(result.result_id for result in self.support_results)

    @property
    def coverage_entries(self) -> tuple[tuple[int, str, str], ...]:
        return tuple(
            (work.root_ordinal, work.work_unit_id, result.result_id)
            for work, result in zip(self.work_units, self.support_results)
        )

    @property
    def rows_sha256(self) -> str:
        return stable_digest({
            "schema": "plan9_full_j1m6_root_results_v1",
            "start": self.start,
            "stop": self.stop,
            "rows": [list(row) for row in self.rows],
        })

    @property
    def complete(self) -> bool:
        return not self.frontier_roots and len(self.completed_roots) == (
            self.stop - self.start
        )


def run_campaign_range(start: int, stop: int) -> CampaignRun:
    """Run one frozen root interval with exact support counts/frontiers."""

    _require(type(start) is int and type(stop) is int
             and 0 <= start < stop <= FULL_ROOT_COUNT,
             "campaign root interval is malformed")
    roots = anchored_roots()
    manifest = current_manifest()
    rows = []
    work_units = []
    support_results = []
    completed = []
    frontiers = []
    totals = Counter()
    for ordinal in range(start, stop):
        problem = problem_from_root(roots[ordinal])
        shard = make_shard(problem)
        result = solve_shard(
            problem,
            shard,
            max_transitions=MAXIMUM_TRANSITIONS_PER_ROOT,
            max_states=MAXIMUM_STATES_PER_ROOT,
            max_seconds=MAXIMUM_SECONDS_PER_ROOT,
            use_permanent_prune=True,
            exact_residual_histogram=False,
            reference_first_hit=True,
        )
        work = _work_unit(
            manifest, ordinal, result.total_core_count, problem.problem_sha256
        )
        persisted = _record_result(work, result)
        work_units.append(work)
        support_results.append(persisted)
        (completed if result.completed else frontiers).append(ordinal)
        row = (
            ordinal,
            problem.root_sha256,
            result.total_core_count,
            result.evaluated_core_count,
            result.permanent_pruned_core_count,
            result.residual_gate_core_count,
            result.support_core_count,
            result.support_word_count,
            result.transitions,
            result.segment_sha256,
        )
        rows.append(row)
        for key, value in zip(
            ("cores", "evaluated", "pruned", "gate", "support_cores",
             "support_words", "transitions"),
            row[2:9],
        ):
            totals[key] += int(value)
    return CampaignRun(
        start, stop, tuple(rows), tuple(work_units), tuple(support_results),
        tuple(completed), tuple(frontiers), totals["cores"], totals["evaluated"],
        totals["pruned"], totals["gate"], totals["support_cores"],
        totals["support_words"], totals["transitions"],
    )


def campaign_shard_data(run: CampaignRun) -> dict[str, object]:
    """Encode one literal, typed campaign interval for independent replay."""

    _require(type(run) is CampaignRun,
             "campaign shard encoder requires a typed run")
    payload: dict[str, object] = {
        "schema": "plan9_j1m6_campaign_shard_v1",
        "kind": "plan9_j1m6_campaign_shard",
        "manifest_id": current_manifest().manifest_id,
        "root_interval": [run.start, run.stop],
        "rows": [list(row) for row in run.rows],
        "root_result_rows_sha256": run.rows_sha256,
        "work_units": [work.to_data() for work in run.work_units],
        "support_results": [result.to_data()
                            for result in run.support_results],
        "coverage_entries": [list(entry) for entry in run.coverage_entries],
        "completed_root_ordinals": list(run.completed_roots),
        "frontier_root_ordinals": list(run.frontier_roots),
        "aggregates": {
            "total_concrete_nonlinear_cores": run.total_cores,
            "evaluated_leaf_cores": run.evaluated_cores,
            "safe_permanent_bit_pruned_cores": run.permanently_pruned_cores,
            "residual_weight_at_most_seven_cores": run.residual_gate_cores,
            "support_core_count": run.support_cores,
            "support_word_count": run.support_words,
            "transitions": run.transitions,
        },
    }
    payload["shard_id"] = stable_digest(payload)
    return payload


def decode_campaign_shard(value: object) -> CampaignRun:
    """Strictly decode and rebind every root/work/result association."""

    _require(type(value) is dict, "campaign shard JSON must be an object")
    data = value
    required = {
        "schema", "kind", "manifest_id", "root_interval", "rows",
        "root_result_rows_sha256", "work_units", "support_results",
        "coverage_entries", "completed_root_ordinals",
        "frontier_root_ordinals", "aggregates", "shard_id",
    }
    _require(set(data) == required,
             "campaign shard has missing or extra fields")
    _require(data["schema"] == "plan9_j1m6_campaign_shard_v1"
             and data["kind"] == "plan9_j1m6_campaign_shard"
             and data["manifest_id"] == current_manifest().manifest_id,
             "campaign shard schema, kind, or manifest changed")
    _require(type(data["root_interval"]) in (list, tuple)
             and len(data["root_interval"]) == 2,
             "campaign shard root interval is malformed")
    start, stop = data["root_interval"]
    _require(type(data["rows"]) in (list, tuple)
             and type(data["work_units"]) in (list, tuple)
             and type(data["support_results"]) in (list, tuple),
             "campaign shard rows or records are not arrays")
    rows = tuple(
        tuple(row) if type(row) in (list, tuple) else ()
        for row in data["rows"]
    )
    try:
        work_units = tuple(Plan9WorkUnit.from_data(item)
                           for item in data["work_units"])
        results = tuple(Plan9SupportResult.from_data(item)
                        for item in data["support_results"])
    except ValueError as exc:
        raise Plan9CoordinatorError(
            "campaign shard contains a malformed work/result record"
        ) from exc
    aggregates = data["aggregates"]
    _require(type(aggregates) is dict and set(aggregates) == {
        "total_concrete_nonlinear_cores", "evaluated_leaf_cores",
        "safe_permanent_bit_pruned_cores",
        "residual_weight_at_most_seven_cores", "support_core_count",
        "support_word_count", "transitions",
    }, "campaign shard aggregates are malformed")
    _require(type(data["completed_root_ordinals"]) in (list, tuple)
             and type(data["frontier_root_ordinals"]) in (list, tuple),
             "campaign shard completion ledgers are malformed")
    try:
        run = CampaignRun(
            start,
            stop,
            rows,
            work_units,
            results,
            tuple(data["completed_root_ordinals"]),
            tuple(data["frontier_root_ordinals"]),
            aggregates["total_concrete_nonlinear_cores"],
            aggregates["evaluated_leaf_cores"],
            aggregates["safe_permanent_bit_pruned_cores"],
            aggregates["residual_weight_at_most_seven_cores"],
            aggregates["support_core_count"],
            aggregates["support_word_count"],
            aggregates["transitions"],
        )
    except (TypeError, ValueError) as exc:
        if isinstance(exc, Plan9CoordinatorError):
            raise
        raise Plan9CoordinatorError("campaign shard fields are malformed") from exc
    _require(type(data["coverage_entries"]) in (list, tuple),
             "campaign shard coverage entries are not an array")
    coverage_entries = []
    for entry in data["coverage_entries"]:
        _require(type(entry) in (list, tuple) and len(entry) == 3,
                 "campaign shard coverage entry is malformed")
        coverage_entries.append(tuple(entry))
    _require(tuple(coverage_entries) == run.coverage_entries,
             "campaign shard coverage entries changed")
    _require(data["root_result_rows_sha256"] == run.rows_sha256,
             "campaign shard row digest changed")
    payload = dict(data)
    shard_id = payload.pop("shard_id")
    _require(shard_id == stable_digest(payload),
             "campaign shard content digest changed")
    return run


def combine_campaign_runs(runs: tuple[CampaignRun, ...]) -> CampaignRun:
    """Combine adjacent decoded intervals without accepting a gap or overlap."""

    _require(type(runs) is tuple and bool(runs)
             and all(type(run) is CampaignRun for run in runs),
             "campaign combiner requires a nonempty tuple of typed runs")
    for left, right in zip(runs, runs[1:]):
        _require(left.stop == right.start,
                 "campaign shards contain a gap, overlap, or reordering")
    return CampaignRun(
        runs[0].start,
        runs[-1].stop,
        tuple(row for run in runs for row in run.rows),
        tuple(work for run in runs for work in run.work_units),
        tuple(result for run in runs for result in run.support_results),
        tuple(root for run in runs for root in run.completed_roots),
        tuple(root for run in runs for root in run.frontier_roots),
        sum(run.total_cores for run in runs),
        sum(run.evaluated_cores for run in runs),
        sum(run.permanently_pruned_cores for run in runs),
        sum(run.residual_gate_cores for run in runs),
        sum(run.support_cores for run in runs),
        sum(run.support_words for run in runs),
        sum(run.transitions for run in runs),
    )


def replay_campaign_run(run: CampaignRun) -> bool:
    """Rerun a decoded interval and compare every literal root row."""

    replay = run_campaign_range(run.start, run.stop)
    _require(replay.rows == run.rows
             and replay.coverage_entries == run.coverage_entries,
             "campaign shard differs from an exact solver replay")
    return True


def campaign_report(start: int = 0, stop: int = FULL_ROOT_COUNT) -> dict[str, object]:
    run = run_campaign_range(start, stop)
    exceptional = [list(row) for row in run.rows
                   if any(int(row[index]) for index in (3, 5, 6, 7))]
    return {
        "kind": "plan9_j1m6_campaign",
        "manifest_id": current_manifest().manifest_id,
        "root_interval": [start, stop],
        "completed_root_count": len(run.completed_roots),
        "frontier_root_ordinals": list(run.frontier_roots),
        "total_concrete_nonlinear_cores": run.total_cores,
        "evaluated_leaf_cores": run.evaluated_cores,
        "safe_permanent_bit_pruned_cores": run.permanently_pruned_cores,
        "residual_weight_at_most_seven_cores": run.residual_gate_cores,
        "support_core_count": run.support_cores,
        "support_word_count": run.support_words,
        "transitions": run.transitions,
        "exceptional_rows": exceptional,
        "root_result_rows_sha256": run.rows_sha256,
        "work_unit_ids_sha256": stable_digest(sorted(run.work_unit_ids)),
        "support_result_ids_sha256": stable_digest(sorted(run.result_ids)),
        "literal_campaign_shard": campaign_shard_data(run),
        "higher_h_started": False,
        "claim_scope": (
            "exact J.1m6 support coverage of this half-open raw-root interval"
        ),
    }


def coefficient_report() -> dict[str, object]:
    """Replay the coefficient machinery; real work is empty after support miss."""

    records = compile_columns()
    root = anchored_roots()[0]
    domains = widened_margin_domains()
    goals = root.unmatched_goals
    nonlinear = tuple(sorted(
        domains[goal].nonlinear_choices[0].column for goal in goals[:6]
    ))
    flexible = tuple(sorted(
        next(choice.column for choice in domains[goal].flexible_choices
             if choice.profile != "111")
        for goal in goals[6:]
    ))
    control = compile_coefficient_problem(
        root.seed_indices, nonlinear, flexible, require_support=False
    )
    affine = affine_separator_gate(control)
    all_one = all_one_gate(control)
    signs = finite_sign_gate(control)
    rational = bounded_rational_probe(control, maximum_assignments=1)

    dirty_nonlinear = tuple(
        index for index in NONLINEAR_DIRTY_EXPORT_FIXTURE
        if records[index].profile in NONLINEAR_PROFILES
    )
    point = decomposition_from_indices(dirty_nonlinear, ring=Q)
    lift = lift_known_core(
        NONLINEAR_DIRTY_EXPORT_FIXTURE,
        dict(zip(dirty_nonlinear, point.terms)),
    )
    dimensions = {
        profile: normalized_term_chart(next(
            choice.column for domain in domains.values()
            for choice in domain.nonlinear_choices
            if choice.profile == profile
        )).ratio_count
        for profile in sorted(NONLINEAR_PROFILES)
    }
    _require(dimensions == {"122": 2, "212": 2, "221": 2, "222": 3}
             and affine.outcome == "negative"
             and all_one.outcome == signs.outcome == rational.outcome == "unknown"
             and lift.equations_verified == 729,
             "coefficient controls did not preserve their scoped contracts")
    return {
        "kind": "plan9_coefficient_report",
        "real_j1m6_attempt_count": 0,
        "reason": "complete support campaign is empty before coefficients",
        "normalized_ratio_dimensions": dimensions,
        "affine_separator_control": {
            "outcome": affine.outcome, "reason": affine.reason,
        },
        "all_one_control": {"outcome": all_one.outcome,
                            "reason": all_one.reason},
        "finite_sign_control": {
            "outcome": signs.outcome, "reason": signs.reason,
            "assignments_tested": signs.assignments_tested,
        },
        "bounded_rational_control": {
            "outcome": rational.outcome, "reason": rational.reason,
            "assignments_tested": rational.assignments_tested,
        },
        "nonlinear_dirty_positive_control": {
            "known_nonlinear_columns": list(dirty_nonlinear),
            "lift_sha256": lift.lift_sha256,
            "equations_verified": lift.equations_verified,
        },
        "sign_or_grid_miss_implies_general_rational_empty": False,
    }


def atlas_report(*, exact_root_scan: bool = True) -> dict[str, object]:
    """Build the projected discovery atlas and exact relative controls."""

    root = anchored_roots()[INTEGRATION_ROOT_ORDINAL]
    problem = problem_from_root(root)
    if exact_root_scan:
        result = solve_shard(
            problem,
            make_shard(problem),
            exact_residual_histogram=True,
            use_permanent_prune=False,
        )
        _require(result.completed and result.support_word_count == 0
                 and result.minimum_observed_residual_weight == 20
                 and result.minimum_observed_core is not None,
                 "root-300 exact residual scan changed")
        core = result.minimum_observed_core
        residual_histogram = dict(result.residual_weight_histogram)
        exact_minimum = True
    else:
        # The canonical first core is a cheap structural smoke control only.
        from u3_j1m6 import core_at
        core = core_at(problem, 0)
        residual_histogram = {}
        exact_minimum = False
    template = projected_template(problem, core)
    reference = reference_residual_terms()
    self_components = decompose_relative_presentations(
        {column: "flexible" for column in reference},
        candidate_terms=reference,
        cancel_common=False,
    )
    _require(len(self_components) == 19
             and all(component.support_zero and component.rational_zero
                     for component in self_components),
             "relative block-26 self-control changed")
    return {
        "kind": "plan9_deficit_component_atlas",
        "integration_root": INTEGRATION_ROOT_ORDINAL,
        "exact_residual_scan": exact_minimum,
        "minimum_residual_weight": (
            core.rho_mask.bit_count() if exact_minimum else None
        ),
        "residual_weight_histogram": residual_histogram,
        "projected_templates": [template],
        "support_templates": [],
        "algorithmic_templates": [],
        "observed_deficit_partition_histogram": {},
        "relative_block26_self_component_count": len(self_components),
        "anchor_support_stabilizer_order": 12,
        "exact_signed_anchor_stabilizer_order": len(exact_anchor_stabilizer()),
        "molecule_claimed": False,
        "reason": "complete J.1m6 support census is empty",
    }


def _steering_from_run(run: CampaignRun) -> Plan9SteeringRecord:
    _require(run.start == 0 and run.stop == FULL_ROOT_COUNT and run.complete,
             "terminal steering requires complete all-root coverage")
    _require(run.support_words == 0 and run.residual_gate_cores == 0,
             "empty-family steering received a support survivor")
    return Plan9SteeringRecord(
        current_manifest().manifest_id,
        "complete_j1m6",
        tuple(sorted(run.work_unit_ids)),
        tuple(sorted(run.work_unit_ids)),
        (),
        tuple(sorted(run.result_ids)),
        run.coverage_entries,
        tuple(range(FULL_ROOT_COUNT)),
        0,
        (),
        (),
        "advance_to_h7_after_complete_j1m6_miss",
        (
            "Every concrete h=6 six-port transversal in all 7,633 fixed-anchor "
            "roots is rejected by the exact full-mask permanent-bit bound; no "
            "core reaches the seven-flexible-domain residual gate. The next "
            "scope is the separate h=7 margin-only layer."
        ),
    )


def _verify_documented_campaign_shards(
    runs: tuple[CampaignRun, ...]
) -> CampaignRun:
    """Check the three measured shards before emitting terminal steering."""

    expected = tuple(
        (start, stop, digest)
        for start, stop, digest in DOCUMENTED_CAMPAIGN["campaign_shards"]
    )
    observed = tuple((run.start, run.stop, run.rows_sha256) for run in runs)
    _require(observed == expected,
             "campaign shard intervals or independently measured row digests changed")
    shard_manifest = stable_digest({
        "schema": "plan9_full_j1m6_campaign_shards_v1",
        "shards": [list(row) for row in observed],
    })
    _require(
        shard_manifest
        == DOCUMENTED_CAMPAIGN["campaign_shard_manifest_sha256"],
        "campaign shard manifest digest changed",
    )
    run = combine_campaign_runs(runs)
    _require(
        run.start == 0 and run.stop == FULL_ROOT_COUNT and run.complete
        and run.total_cores
        == DOCUMENTED_CAMPAIGN["total_concrete_nonlinear_cores"]
        and run.permanently_pruned_cores
        == DOCUMENTED_CAMPAIGN["safe_permanent_bit_pruned_cores"]
        and run.evaluated_cores
        == DOCUMENTED_CAMPAIGN["evaluated_leaf_cores"]
        and run.residual_gate_cores
        == DOCUMENTED_CAMPAIGN["residual_gate_cores"]
        and run.support_cores == DOCUMENTED_CAMPAIGN["support_core_count"]
        and run.support_words == DOCUMENTED_CAMPAIGN["support_word_count"]
        and run.transitions == DOCUMENTED_CAMPAIGN["transitions"],
        "combined exact campaign differs from the measured terminal ledger",
    )
    return run


def steering_report() -> dict[str, object]:
    encoded_shards = []
    decoded_shards = []
    for start, stop in CAMPAIGN_SHARDS:
        encoded = campaign_shard_data(run_campaign_range(start, stop))
        encoded_shards.append(encoded)
        decoded_shards.append(decode_campaign_shard(encoded))
    run = _verify_documented_campaign_shards(tuple(decoded_shards))
    record = _steering_from_run(run)
    return {
        "kind": "plan9_terminal_report",
        "manifest": current_manifest().to_data(),
        "campaign": {
            "root_count": len(run.completed_roots),
            "total_concrete_nonlinear_cores": run.total_cores,
            "safe_permanent_bit_pruned_cores": run.permanently_pruned_cores,
            "evaluated_leaf_cores": run.evaluated_cores,
            "residual_gate_cores": run.residual_gate_cores,
            "support_words": run.support_words,
            "transitions": run.transitions,
            "root_result_rows_sha256": run.rows_sha256,
            "shards": encoded_shards,
        },
        "coefficients": coefficient_report(),
        "atlas": atlas_report(exact_root_scan=True),
        "steering": record.to_data(),
    }


def check_report() -> dict[str, object]:
    """Fast integration checks without rerunning either extended all-root pass."""

    root = anchored_roots()[INTEGRATION_ROOT_ORDINAL]
    spectrum = root_port_spectrum(root)
    structure = root_structural_summary(spectrum)
    problem = problem_from_root(root)
    support = solve_shard(problem, make_shard(problem))
    _require(spectrum.h_min == 6
             and structure.projected_transversal_count == 31_474_080
             and support.completed and support.support_word_count == 0,
             "Plan-9 vertical integration slice failed")
    return {
        "kind": "plan9_check",
        "phase0": phase0_report(),
        "domains": widened_domain_report(),
        "integration_root": {
            "ordinal": root.ordinal,
            "edges": list(root.edge_ordinals),
            "h_min": spectrum.h_min,
            "minimum_nu222": spectrum.min_nu222,
            "concrete_nonlinear_cores": structure.projected_transversal_count,
            "completed": support.completed,
            "support_word_count": support.support_word_count,
            "permanently_pruned_cores": support.permanent_pruned_core_count,
        },
        "coefficient_controls": coefficient_report(),
        "atlas_control": atlas_report(exact_root_scan=False),
    }


# Filled only with results independently replayed by the three disjoint
# campaign workers.  ``status`` is intentionally cheap; ``pilot``/``report``
# regenerate the literal rows.
DOCUMENTED_CAMPAIGN = {
    "status": "complete",
    "result": "fixed_anchor_J1m6_family_exactly_empty",
    "root_count": 7_633,
    "total_concrete_nonlinear_cores": 2_569_538_429_152,
    "safe_permanent_bit_pruned_cores": 2_569_538_429_152,
    "evaluated_leaf_cores": 0,
    "residual_gate_cores": 0,
    "support_core_count": 0,
    "support_word_count": 0,
    "transitions": 579_518_151,
    "campaign_shards": [
        [0, 2_545,
         "85dde81c0511658e9c900d0f3cf639ea2cf5df6cdfe204ac96c070882ac99797"],
        [2_545, 5_089,
         "3ab2ccbc77eb119c77cc25248979068f69718ff9829b934a08786cbbc8a7fa19"],
        [5_089, 7_633,
         "ccef3c2e282f1e16ba65e8a9b602a7fb5a5471a6418e40ae248b5ef77b44e502"],
    ],
    "campaign_shard_manifest_sha256": (
        "e79108ade56fafb379141612f3e9cac0d53333cfec334403ae63fe3f37a68d50"
    ),
    "integration_root_exact_residual_scan": {
        "root_ordinal": 300,
        "concrete_core_count": 31_474_080,
        "minimum_residual_weight": 20,
        "minimum_core_ordinal": 114_582,
        "minimum_core_columns": [22_015, 35_732, 49_883,
                                 78_803, 80_285, 15_609],
        "segment_sha256": (
            "5678a6d3b6735e24355fa235eac3edf36d7a6d5b27715a785fe1fa1da68405ea"
        ),
    },
    "decision": "advance_to_h7_after_complete_j1m6_miss",
}


def status_report() -> dict[str, object]:
    return {
        "kind": "plan9_status",
        **DOCUMENTED_CAMPAIGN,
        "manifest_id": current_manifest().manifest_id,
        "active_h": 6,
        "higher_h_started": False,
    }


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command", nargs="?", default="status",
        choices=("check", "domains", "port-census", "pilot", "coefficients",
                 "atlas", "report", "status"),
    )
    parser.add_argument("--start", type=int, default=0,
                        help="first raw root for the pilot command")
    parser.add_argument("--stop", type=int, default=FULL_ROOT_COUNT,
                        help="exclusive raw-root bound for the pilot command")
    return parser


def main() -> None:
    args = _parser().parse_args()
    commands: dict[str, Callable[[], dict[str, object]]] = {
        "check": check_report,
        "domains": domains_report,
        "port-census": port_census_report,
        "pilot": lambda: campaign_report(args.start, args.stop),
        "coefficients": coefficient_report,
        "atlas": lambda: atlas_report(exact_root_scan=True),
        "report": steering_report,
        "status": status_report,
    }
    print(json.dumps(
        commands[args.command](), sort_keys=True, indent=2, ensure_ascii=True
    ))


if __name__ == "__main__":
    main()


__all__ = [
    "CAMPAIGN_SHARDS", "CONFIGURATION_SHA256", "CampaignRun",
    "DOCUMENTED_CAMPAIGN", "INTEGRATION_ROOT_ORDINAL", "ORDERING_SHA256",
    "Plan9CoordinatorError", "atlas_report", "campaign_report",
    "campaign_shard_data", "check_report", "coefficient_report",
    "combine_campaign_runs", "current_manifest", "decode_campaign_shard",
    "domains_report", "main", "phase0_report", "port_census_report",
    "replay_campaign_run", "replay_persisted_frontier",
    "run_campaign_range", "status_report", "steering_report",
    "target_digest",
]
