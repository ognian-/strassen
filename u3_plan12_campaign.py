"""Streamed representative-root campaign for Plan 12.

The expensive object is the inherited threshold-18 six-port DFS.  Each
worker therefore compiles, solves, records, and releases one representative
root.  Compact rows are committed in frozen leader order; only a complete
653-row run transports to the 7,633 raw roots.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import combinations
from multiprocessing import get_all_start_methods, get_context
from typing import Sequence

from plan12_records import (
    PLAN12_REPRESENTATIVE_COUNT,
    Plan12CampaignShard,
    Plan12Manifest,
    Plan12MinimumWitness,
    Plan12ResourceCaps,
    Plan12RootRow,
    build_steering_record,
    combine_campaign_shards,
    complete_coverage_report,
    representative_ordinals,
)
from u3_anchor import anchored_roots
from u3_compiler import compile_columns, raw_dictionary
from u3_j1m8_two_buffer import join_core_bucket
from u3_plan11_core import aggregate_six_port_cores
from u3_plan12_precursor import (
    PLAN12_FLEXIBLE_DEMAND_WEIGHTS,
    PrecursorIncidence,
    RootPrecursorReport,
    precursor_shadows,
    replay_precursor_witness,
    root_precursor_report,
)


class Plan12CampaignError(ValueError):
    """A streamed campaign request, row, or conditional join failed."""


class Plan12CapReached(Plan12CampaignError):
    """A root was deliberately left uncommitted at a resource cap."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan12CampaignError(message)


def _require_within_cap(condition: bool, message: str) -> None:
    if not condition:
        raise Plan12CapReached(message)


FROZEN_PLAN12_CAPS = Plan12ResourceCaps()


def _candidate_pairs(
    report: RootPrecursorReport,
) -> tuple[int, int, frozenset[str]]:
    """Count decorated candidate/source pairs and exact low-band pairs."""

    by_shadow: dict[str, list[PrecursorIncidence]] = defaultdict(list)
    for incidence in report.incidences:
        by_shadow[incidence.shadow_sha256].append(incidence)
    candidate = 0
    aligned = 0
    active_shadows = set()
    for shadow_sha256, rows in by_shadow.items():
        source_counts = {row.source_bucket_count for row in rows}
        rho_masks = {row.rho_mask for row in rows}
        _require(len(source_counts) == len(rho_masks) == 1,
                 "precursor rows disagree on one shadow's refinements")
        source_count = next(iter(source_counts))
        rho = next(iter(rho_masks))
        for left, right in combinations(rows, 2):
            if left.buffer_goal == right.buffer_goal:
                continue
            candidate += source_count
            syndrome = rho ^ left.buffer_mask ^ right.buffer_mask
            if syndrome.bit_count() in PLAN12_FLEXIBLE_DEMAND_WEIGHTS:
                aligned += source_count
                active_shadows.add(shadow_sha256)
    return candidate, aligned, frozenset(active_shadows)


def _conditional_downstream(
    census,
    report: RootPrecursorReport,
    caps: Plan12ResourceCaps,
) -> tuple[int, int, int, int, int, int, int, int, bool]:
    """Finish the exact Plan-11 factors only for viable precursor shadows."""

    candidate_pairs, aligned_pairs, active = _candidate_pairs(report)
    _require_within_cap(
        candidate_pairs <= caps.maximum_candidate_pairs,
        "candidate-pair cap reached before a root could commit",
    )
    if not report.incidences:
        return (0, 0, 0, 0, 0, 0, 0, 0, True)
    shadows = {shadow.shadow_sha256: shadow
               for shadow in precursor_shadows(census, verify=False)}
    buckets = {bucket.bucket_sha256: bucket for bucket in census.buckets}
    joins = []
    for shadow_sha256 in sorted(active):
        shadow = shadows.get(shadow_sha256)
        _require(shadow is not None,
                 "conditional join lost a precursor shadow")
        for source in shadow.sources:
            bucket = buckets.get(source.bucket_sha256)
            _require(bucket is not None and source.matches_bucket(bucket),
                     "conditional join lost a source profile bucket")
            result = join_core_bucket(census.root_ordinal, bucket)
            _require(result.completed,
                     "uncapped conditional bucket join returned a frontier")
            joins.append(result)
    measured_aligned = sum(result.pair_xor_low_band_count for result in joins)
    _require(measured_aligned == aligned_pairs,
             "candidate self-join and exact Plan-11 low band disagree")
    flexible = sum(result.flexible_reachable_count for result in joins)
    support = sum(result.root_local_support_word_count for result in joins)
    replay = sum(result.witness_replay_count for result in joins)
    _require_within_cap(
        support <= caps.maximum_support_words,
        "support-word cap reached before a root could commit",
    )
    positives = negatives = unknowns = 0
    if support:
        # Import lazily: zero-precursor campaigns never start coefficient work.
        from u3_plan11 import coefficient_report

        coefficient = coefficient_report(joins)
        outcomes = Counter(coefficient["real_attempt_outcomes"])
        positives = outcomes["positive"]
        negatives = outcomes["negative"]
        unknowns = outcomes["unknown"]
    _require_within_cap(
        positives + negatives + unknowns
        <= caps.maximum_coefficient_attempts,
        "coefficient-attempt cap reached before a root could commit",
    )
    return (
        candidate_pairs,
        measured_aligned,
        flexible,
        support,
        replay,
        positives,
        negatives,
        unknowns,
        True,
    )


def _minimum_record(report: RootPrecursorReport) -> Plan12MinimumWitness | None:
    witness = report.minimum_witness
    if witness is None:
        return None
    replay_precursor_witness(witness)
    return Plan12MinimumWitness(
        witness.core_ordinal,
        witness.core_columns,
        witness.used_goals,
        witness.rho_mask,
        witness.buffer_goal,
        witness.buffer_column,
        witness.buffer_mask,
        witness.distance,
        witness.witness_sha256,
    )


def solve_representative_root(
    root_ordinal: int,
    *,
    caps: Plan12ResourceCaps = FROZEN_PLAN12_CAPS,
    verify_routes: bool = False,
) -> Plan12RootRow:
    """Solve and compact one canonical representative root."""

    _require(
        type(root_ordinal) is int
        and root_ordinal in set(representative_ordinals())
        and type(caps) is Plan12ResourceCaps
        and type(verify_routes) is bool,
        "Plan-12 root solver requires a canonical leader and typed caps",
    )
    census = aggregate_six_port_cores(root_ordinal)
    report = root_precursor_report(
        census, verify_routes=verify_routes, verify_census=False,
    )
    _require(report.complete_root,
             "representative root producer returned a partial census")
    _require_within_cap(
        report.core_transitions <= caps.maximum_core_transitions
        and report.index_query_count <= caps.maximum_index_queries
        and report.radius11_concrete_incidence_count
        <= caps.maximum_precursor_incidences,
        "Plan-12 root exceeded a frozen cap before commit",
    )
    downstream = _conditional_downstream(census, report, caps)
    root = anchored_roots()[root_ordinal]
    return Plan12RootRow(
        root_ordinal,
        root.root_sha256,
        report.problem_sha256,
        report.catalog_sha256,
        report.census_sha256,
        report.report_sha256,
        report.total_core_count,
        report.processed_core_count,
        report.permanent_pruned_core_count,
        report.visited_leaf_count,
        report.retained_core_count,
        report.source_bucket_count,
        report.shadow_count,
        report.residual_weight_histogram,
        report.weight_nu_c_histogram,
        report.radius11_enumerator,
        report.radius11_shadow_buffer_incidence_count,
        report.radius11_concrete_incidence_count,
        report.distance_histogram,
        report.overlap_histogram,
        report.threshold18_minimum_distance,
        _minimum_record(report),
        *downstream,
        report.core_transitions,
        report.index_query_count,
    )


def _solve_task(
    task: tuple[int, int, dict[str, int]],
) -> tuple[int, list[object] | None, str | None]:
    """Worker envelope retaining the leader index for progress/frontiers."""

    leader_index, ordinal, cap_data = task
    try:
        row = solve_representative_root(
            ordinal, caps=Plan12ResourceCaps.from_data(cap_data),
        )
    except Plan12CapReached as exc:
        return leader_index, None, str(exc)
    return leader_index, row.to_data(), None


def _prewarm_fork_state() -> None:
    """Preload immutable dictionaries so fork workers share their pages."""

    anchored_roots()
    compile_columns()
    raw_dictionary()
    representative_ordinals()


def _run_ordinals(
    ordinals: Sequence[int],
    *,
    workers: int,
    caps: Plan12ResourceCaps,
    progress_callback=None,
) -> tuple[Plan12RootRow, ...]:
    _require(type(workers) is int and workers >= 1,
             "Plan-12 worker count must be positive")
    typed = tuple(ordinals)
    _require(typed and len(set(typed)) == len(typed)
             and set(typed) <= set(representative_ordinals()),
             "Plan-12 worker input contains nonleaders or duplicates")
    if workers == 1:
        rows = []
        for leader_index, root in enumerate(typed):
            try:
                row = solve_representative_root(root, caps=caps)
            except Plan12CapReached:
                break
            rows.append(row)
            if progress_callback is not None:
                progress_callback(leader_index, row)
        return tuple(rows)
    _require("fork" in get_all_start_methods(),
             "parallel Plan-12 campaign requires explicit fork support")
    _prewarm_fork_state()
    context = get_context("fork")
    tasks = tuple(
        (leader_index, root, caps.to_data())
        for leader_index, root in enumerate(typed)
    )
    rows: list[Plan12RootRow | Plan12CapReached | None] = [None] * len(tasks)
    with context.Pool(processes=min(workers, len(tasks))) as pool:
        for leader_index, encoded, cap_message in pool.imap_unordered(
            _solve_task, tasks, 1,
        ):
            if cap_message is not None:
                rows[leader_index] = Plan12CapReached(cap_message)
                continue
            _require(encoded is not None,
                     "parallel worker returned neither a row nor a cap")
            row = Plan12RootRow.from_data(encoded)
            rows[leader_index] = row
    _require(all(row is not None for row in rows),
             "parallel Plan-12 worker pool lost a committed root")
    committed: list[Plan12RootRow] = []
    for leader_index, result in enumerate(rows):
        if type(result) is Plan12CapReached:
            break
        _require(type(result) is Plan12RootRow,
                 "parallel Plan-12 worker returned an invalid envelope")
        committed.append(result)
        if progress_callback is not None:
            progress_callback(leader_index, result)
    return tuple(committed)


def run_leader_shard(
    leader_start: int,
    leader_stop: int,
    *,
    workers: int = 1,
    caps: Plan12ResourceCaps = FROZEN_PLAN12_CAPS,
    maximum_committed_roots: int | None = None,
) -> Plan12CampaignShard:
    """Run a deterministic committed prefix of a leader-index interval."""

    _require(
        type(leader_start) is int
        and type(leader_stop) is int
        and 0 <= leader_start < leader_stop <= PLAN12_REPRESENTATIVE_COUNT
        and type(caps) is Plan12ResourceCaps
        and type(workers) is int
        and workers >= 1
        and (maximum_committed_roots is None
             or (type(maximum_committed_roots) is int
                 and maximum_committed_roots >= 0)),
        "Plan-12 leader shard request is malformed",
    )
    available = leader_stop - leader_start
    limit = min(available, caps.maximum_completed_roots)
    if maximum_committed_roots is not None:
        limit = min(limit, maximum_committed_roots)
    if limit == 0:
        return Plan12CampaignShard(leader_start, leader_stop, (), caps)
    leaders = representative_ordinals()[leader_start:leader_start + limit]
    rows = _run_ordinals(leaders, workers=workers, caps=caps)
    return Plan12CampaignShard(leader_start, leader_stop, rows, caps)


def resume_leader_shard(
    shard: Plan12CampaignShard,
    *,
    workers: int = 1,
) -> Plan12CampaignShard:
    """Resume at the first uncommitted leader and combine the exact prefix."""

    _require(type(shard) is Plan12CampaignShard and not shard.complete,
             "Plan-12 resume needs a frontier-bearing shard")
    continuation = run_leader_shard(
        shard.next_leader_index,
        shard.leader_stop,
        workers=workers,
        caps=shard.caps,
    )
    # ``shard.leader_stop`` is the requested endpoint, not the end of its
    # committed prefix, so the two records deliberately have overlapping
    # declared intervals.  Concatenate the authenticated prefix and its
    # continuation directly; the shard constructor rechecks frozen leader
    # order.  The adjacent-shard combiner is for independently declared,
    # nonoverlapping intervals and must continue rejecting this shape.
    return Plan12CampaignShard(
        shard.leader_start,
        shard.leader_stop,
        shard.rows + continuation.rows,
        shard.caps,
    )


def run_full_representative_campaign(
    *,
    workers: int = 1,
    caps: Plan12ResourceCaps = FROZEN_PLAN12_CAPS,
) -> Plan12CampaignShard:
    return run_leader_shard(
        0, PLAN12_REPRESENTATIVE_COUNT, workers=workers, caps=caps,
    )


def verify_campaign_shard(
    shard: Plan12CampaignShard,
    *,
    deep: bool = False,
) -> bool:
    """Verify compact rows; ``deep`` reruns every committed root literally."""

    _require(type(shard) is Plan12CampaignShard and type(deep) is bool,
             "campaign verifier input is malformed")
    if deep:
        for row in shard.rows:
            rebuilt = solve_representative_root(row.root_ordinal, caps=shard.caps)
            _require(rebuilt == row,
                     "compact Plan-12 row differs from a live rerun")
    return True


def campaign_summary(shard: Plan12CampaignShard) -> dict[str, object]:
    _require(type(shard) is Plan12CampaignShard,
             "campaign summary needs a typed shard")
    coverage = complete_coverage_report(shard)
    steering = build_steering_record(Plan12Manifest(shard.caps), shard)
    minimum_histogram = Counter(
        row.threshold18_minimum_distance for row in shard.rows
    )
    attaining_13 = sum(
        row.minimum_witness is not None and row.minimum_witness.distance == 13
        for row in shard.rows
    )
    return {
        "kind": "plan12_campaign_summary",
        "leader_interval": [shard.leader_start, shard.leader_stop],
        "committed_representative_count": len(shard.rows),
        "complete": shard.complete,
        "frontier": None if shard.frontier is None else shard.frontier.to_data(),
        "rows_sha256": shard.rows_sha256,
        "aggregates": shard.aggregates,
        "threshold18_minimum_histogram": {
            "none" if key is None else str(key): value
            for key, value in sorted(
                minimum_histogram.items(),
                key=lambda item: (-1 if item[0] is None else item[0]),
            )
        },
        "representatives_with_literal_distance13_witness": attaining_13,
        "coverage": coverage,
        "steering": steering.to_data(),
        "global_precursor_lower_bound": (
            13 if coverage["complete"]
            and shard.aggregates["radius11_concrete_incidence_count"] == 0
            else None
        ),
        "global_precursor_exact_minimum": (
            13 if coverage["complete"]
            and shard.aggregates["radius11_concrete_incidence_count"] == 0
            and attaining_13 > 0 else None
        ),
        "execution_counters_transported": False,
        "repeated_port_h8_started": False,
    }


__all__ = [
    "FROZEN_PLAN12_CAPS", "Plan12CampaignError", "campaign_summary",
    "combine_campaign_shards", "resume_leader_shard",
    "run_full_representative_campaign", "run_leader_shard",
    "solve_representative_root", "verify_campaign_shard",
]
