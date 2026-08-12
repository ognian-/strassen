"""Streamed 653-leader execution for Plan 13.

The repeated-port engine owns literal core/index/pair/support mathematics.
This layer enforces durable root commits, operational caps, canonical return
order, conditional coefficient work, and the separately resumable radius-12
diagnostic.  A capped root emits no row and therefore no mathematical zero.
"""

from __future__ import annotations

from collections import Counter
from multiprocessing import get_all_start_methods, get_context
from typing import Callable, Sequence

from plan13_records import (
    PLAN13_REPRESENTATIVE_COUNT,
    Plan13CampaignShard,
    Plan13DiagnosticRow,
    Plan13DiagnosticShard,
    Plan13IncidenceWitness,
    Plan13Manifest,
    Plan13ResourceCaps,
    Plan13RootRow,
    build_steering_record,
    complete_coverage_report,
    diagnostic_coverage_report,
    representative_ordinals,
    same_port_catalog_sha256,
)
from u3_anchor import anchored_roots
from u3_compiler import compile_columns, raw_dictionary
from u3_j1m6 import problem_from_root


class Plan13CampaignError(ValueError):
    """A Plan-13 campaign request, engine report, or ledger is invalid."""


class Plan13CapReached(Plan13CampaignError):
    """The next root is deliberately uncommitted at an operational cap."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan13CampaignError(message)


def _require_within_cap(condition: bool, message: str) -> None:
    if not condition:
        raise Plan13CapReached(message)


FROZEN_PLAN13_CAPS = Plan13ResourceCaps()


def _field(value: object, *names: str, default: object = ...) -> object:
    for name in names:
        if hasattr(value, name):
            return getattr(value, name)
    if default is not ...:
        return default
    raise Plan13CampaignError(
        "repeated-port engine report is missing " + "/".join(names)
    )


def _tuples(value: object) -> tuple[tuple, ...]:
    _require(type(value) in (tuple, list), "engine histogram is not a sequence")
    return tuple(tuple(row) for row in value)  # type: ignore[arg-type]


def _adapt_incidence_witness(value: object | None) -> Plan13IncidenceWitness | None:
    if value is None:
        return None
    if type(value) is Plan13IncidenceWitness:
        return value
    return Plan13IncidenceWitness(
        _field(value, "core_ordinal"),
        tuple(_field(value, "core_columns")),
        tuple(sorted(_field(value, "used_goals"))),
        _field(value, "distinguished_port", "port_cell"),
        _field(value, "base_goal"),
        _field(value, "base_column"),
        _field(value, "base_profile"),
        _field(value, "rho_mask"),
        _field(value, "candidate_goal"),
        _field(value, "candidate_column"),
        _field(value, "candidate_profile"),
        _field(value, "candidate_off_port_mask", "off_port_mask"),
        _field(value, "distance"),
        _field(value, "overlap"),
        _field(value, "witness_sha256"),
    )


def _conditional_coefficient_ledger(
    report: object,
    caps: Plan13ResourceCaps,
) -> tuple[int, int, int, int, bool]:
    """Read/run coefficients only after literal support replay.

    An engine may expose exact fields directly or a callable
    ``coefficient_ledger()``.  Until it does, a positive support row remains a
    deliberately unresolved coefficient frontier; zero-support rows complete
    without importing any algebra module.
    """

    support = int(_field(
        report, "GF2_support_word_count", "support_word_count", default=0,
    ))
    if support == 0:
        for field in (
            "coefficient_attempt_count", "coefficient_positive_count",
            "coefficient_negative_count", "coefficient_unknown_count",
        ):
            if hasattr(report, field):
                _require(int(getattr(report, field)) == 0,
                         "empty support report exposes coefficient work")
        return (0, 0, 0, 0, True)
    ledger = getattr(report, "coefficient_ledger", None)
    if callable(ledger):
        outcome = ledger()
        attempts = int(_field(outcome, "attempt_count"))
        positive = int(_field(outcome, "positive_count"))
        negative = int(_field(outcome, "negative_count"))
        unknown = int(_field(outcome, "unknown_count"))
        complete = bool(_field(outcome, "complete"))
    elif all(hasattr(report, name) for name in (
        "coefficient_attempt_count", "coefficient_positive_count",
        "coefficient_negative_count", "coefficient_unknown_count",
        "coefficient_complete",
    )):
        attempts = int(report.coefficient_attempt_count)
        positive = int(report.coefficient_positive_count)
        negative = int(report.coefficient_negative_count)
        unknown = int(report.coefficient_unknown_count)
        complete = bool(report.coefficient_complete)
    else:
        return (0, 0, 0, 0, False)
    _require(
        attempts == positive + negative + unknown
        and min(attempts, positive, negative, unknown) >= 0,
        "coefficient outcome ledger does not conserve attempts",
    )
    _require_within_cap(
        attempts <= caps.maximum_coefficient_attempts,
        "coefficient-attempt cap reached before root commit",
    )
    return attempts, positive, negative, unknown, complete


def _support_row_from_report(
    root_ordinal: int,
    report: object,
    caps: Plan13ResourceCaps,
) -> Plan13RootRow:
    root = anchored_roots()[root_ordinal]
    problem = problem_from_root(root)
    _require(
        _field(report, "root_ordinal") == root_ordinal
        and _field(report, "problem_sha256") == problem.problem_sha256
        and bool(_field(report, "complete_root", default=True)),
        "repeated-port engine returned a foreign or partial root report",
    )
    catalog_sha256 = same_port_catalog_sha256(root_ordinal)
    reported_catalog = _field(
        report, "catalog_sha256", default=catalog_sha256,
    )
    _require(reported_catalog == catalog_sha256,
             "engine and independent same-port catalog identities disagree")
    minimum_witness = _field(report, "minimum_witness")
    if minimum_witness is not None:
        from u3_plan13_repeated_port import replay_incidence_witness
        _require(replay_incidence_witness(root_ordinal, minimum_witness),
                 "engine minimum-distance witness failed literal replay")

    transitions = int(_field(report, "core_transitions", "transitions"))
    queries = int(_field(report, "index_query_count", "index_queries"))
    incidence = int(_field(report, "radius10_concrete_incidence_count"))
    pairs = int(_field(report, "candidate_pair_count", default=0))
    flexible = int(_field(report, "flexible_reachable_count", default=0))
    support = int(_field(
        report, "GF2_support_word_count", "support_word_count", default=0,
    ))
    _require_within_cap(
        transitions <= caps.maximum_core_transitions
        and queries <= caps.maximum_index_queries
        and incidence <= caps.maximum_candidate_incidences
        and pairs <= caps.maximum_candidate_pairs
        and flexible <= caps.maximum_flexible_expansions
        and support <= caps.maximum_support_words,
        "repeated-port root exceeded a frozen cap before commit",
    )
    coefficient = _conditional_coefficient_ledger(report, caps)
    first_support = _field(
        report, "first_support_word_sha256", default=None,
    )
    supports = _field(report, "supports", "support_words", default=())
    if support and first_support is None and supports:
        first = supports[0]
        first_support = _field(
            first, "support_word_sha256", "word_sha256", "witness_sha256",
        )

    return Plan13RootRow(
        root_ordinal,
        root.root_sha256,
        problem.problem_sha256,
        catalog_sha256,
        _field(report, "census_sha256"),
        _field(report, "report_sha256"),
        int(_field(report, "total_core_count")),
        int(_field(report, "processed_core_count")),
        int(_field(report, "permanent_pruned_core_count")),
        int(_field(report, "visited_leaf_count")),
        int(_field(report, "retained_core_count")),
        int(_field(report, "oriented_concrete_count")),
        int(_field(report, "source_bucket_count", "source_count")),
        int(_field(report, "shadow_count")),
        _tuples(_field(report, "residual_weight_histogram")),
        _tuples(_field(
            report, "weight_nu222_histogram", "weight_nu_c_histogram",
        )),
        _tuples(_field(report, "port_oriented_histogram")),
        tuple(_field(report, "radius10_enumerator")),
        int(_field(report, "radius10_shadow_incidence_count")),
        incidence,
        _tuples(_field(report, "distance_histogram")),
        _tuples(_field(report, "overlap_histogram")),
        _field(report, "minimum_distance"),
        _adapt_incidence_witness(minimum_witness),
        pairs,
        int(_field(report, "pair_size_compatible_count", default=pairs)),
        int(_field(report, "pair_xor_low_band_count", default=0)),
        flexible,
        support,
        int(_field(report, "support_replay_count", default=support)),
        first_support,
        *coefficient,
        bool(_field(report, "downstream_complete", default=True)),
        transitions,
        queries,
    )


def solve_representative_root(
    root_ordinal: int,
    *,
    caps: Plan13ResourceCaps = FROZEN_PLAN13_CAPS,
    verify_routes: bool = False,
) -> Plan13RootRow:
    _require(
        type(root_ordinal) is int
        and root_ordinal in set(representative_ordinals())
        and type(caps) is Plan13ResourceCaps
        and type(verify_routes) is bool,
        "Plan-13 root solver needs a canonical leader and typed options",
    )
    from u3_plan13_repeated_port import root_repeated_port_report

    report = root_repeated_port_report(
        root_ordinal, diagnostic=False, verify_routes=verify_routes,
    )
    return _support_row_from_report(root_ordinal, report, caps)


def _diagnostic_row_from_report(
    root_ordinal: int,
    report: object,
    caps: Plan13ResourceCaps,
) -> Plan13DiagnosticRow:
    root = anchored_roots()[root_ordinal]
    problem = problem_from_root(root)
    _require(
        _field(report, "root_ordinal") == root_ordinal
        and _field(report, "problem_sha256") == problem.problem_sha256
        and bool(_field(report, "complete_root", default=True))
        and bool(_field(report, "diagnostic_complete", default=False)),
        "diagnostic engine returned a foreign or partial root report",
    )
    reported_catalog = _field(
        report, "catalog_sha256", default=same_port_catalog_sha256(root_ordinal),
    )
    _require(reported_catalog == same_port_catalog_sha256(root_ordinal),
             "diagnostic engine and literal catalog identities disagree")
    concrete = int(_field(report, "distance12_concrete_incidence_count"))
    transitions = int(_field(report, "core_transitions", "transitions"))
    queries = int(_field(report, "index_query_count", "index_queries"))
    _require_within_cap(
        concrete <= caps.maximum_diagnostic_incidences
        and transitions <= caps.maximum_core_transitions
        and queries <= caps.maximum_index_queries,
        "diagnostic root exceeded a frozen cap before commit",
    )
    first_witness = _field(
        report, "first_distance12_witness", default=None,
    )
    if first_witness is not None:
        from u3_plan13_repeated_port import replay_incidence_witness
        _require(replay_incidence_witness(root_ordinal, first_witness),
                 "diagnostic teacher witness failed literal replay")
    return Plan13DiagnosticRow(
        root_ordinal, root.root_sha256, problem.problem_sha256,
        same_port_catalog_sha256(root_ordinal),
        _field(report, "diagnostic_report_sha256", "report_sha256"),
        int(_field(report, "total_core_count")),
        int(_field(report, "processed_core_count")),
        int(_field(report, "permanent_pruned_core_count")),
        int(_field(report, "visited_leaf_count")),
        int(_field(report, "retained_core_count")),
        int(_field(report, "oriented_concrete_count")),
        _tuples(_field(report, "residual_weight_histogram")),
        int(_field(report, "distance12_shadow_incidence_count")),
        concrete,
        _tuples(_field(report, "radius12_shell_histogram")),
        _adapt_incidence_witness(first_witness),
        transitions, queries, True,
    )


def solve_diagnostic_root(
    root_ordinal: int,
    *,
    caps: Plan13ResourceCaps = FROZEN_PLAN13_CAPS,
    verify_routes: bool = False,
) -> Plan13DiagnosticRow:
    _require(
        type(root_ordinal) is int
        and root_ordinal in set(representative_ordinals())
        and type(caps) is Plan13ResourceCaps
        and type(verify_routes) is bool,
        "Plan-13 diagnostic solver needs a canonical leader",
    )
    from u3_plan13_repeated_port import root_repeated_port_report

    report = root_repeated_port_report(
        root_ordinal, diagnostic=True, verify_routes=verify_routes,
    )
    return _diagnostic_row_from_report(root_ordinal, report, caps)


def _solve_support_task(
    task: tuple[int, int, dict[str, int]],
) -> tuple[int, dict[str, object] | None, str | None]:
    index, ordinal, caps = task
    try:
        row = solve_representative_root(
            ordinal, caps=Plan13ResourceCaps.from_data(caps),
        )
    except Plan13CapReached as exc:
        return index, None, str(exc)
    except Exception as exc:
        raise Plan13CampaignError(
            f"Plan-13 support root {ordinal} failed: {exc}"
        ) from exc
    return index, row.to_data(), None


def _solve_diagnostic_task(
    task: tuple[int, int, dict[str, int]],
) -> tuple[int, dict[str, object] | None, str | None]:
    index, ordinal, caps = task
    try:
        row = solve_diagnostic_root(
            ordinal, caps=Plan13ResourceCaps.from_data(caps),
        )
    except Plan13CapReached as exc:
        return index, None, str(exc)
    except Exception as exc:
        raise Plan13CampaignError(
            f"Plan-13 diagnostic root {ordinal} failed: {exc}"
        ) from exc
    return index, row.to_data(), None


def _prewarm_fork_state() -> None:
    anchored_roots()
    compile_columns()
    raw_dictionary()
    representative_ordinals()


def _run_ordinals(
    ordinals: Sequence[int],
    *,
    workers: int,
    caps: Plan13ResourceCaps,
    diagnostic: bool = False,
    progress_callback: Callable[[int, object], None] | None = None,
) -> tuple[Plan13RootRow, ...] | tuple[Plan13DiagnosticRow, ...]:
    _require(type(workers) is int and workers >= 1
             and type(diagnostic) is bool,
             "Plan-13 worker configuration is malformed")
    typed = tuple(ordinals)
    _require(typed and len(set(typed)) == len(typed)
             and set(typed) <= set(representative_ordinals()),
             "Plan-13 worker input contains duplicates or nonleaders")
    solver = solve_diagnostic_root if diagnostic else solve_representative_root
    decoder = Plan13DiagnosticRow.from_data if diagnostic else Plan13RootRow.from_data
    task_solver = _solve_diagnostic_task if diagnostic else _solve_support_task
    if workers == 1:
        output = []
        for index, ordinal in enumerate(typed):
            try:
                row = solver(ordinal, caps=caps)
            except Plan13CapReached:
                break
            output.append(row)
            if progress_callback is not None:
                progress_callback(index, row)
        return tuple(output)
    _require("fork" in get_all_start_methods(),
             "parallel Plan-13 execution requires explicit fork support")
    _prewarm_fork_state()
    context = get_context("fork")
    tasks = tuple(
        (index, ordinal, caps.to_data())
        for index, ordinal in enumerate(typed)
    )
    slots: list[object | None] = [None] * len(tasks)
    with context.Pool(processes=min(workers, len(tasks))) as pool:
        for index, encoded, cap_message in pool.imap_unordered(
            task_solver, tasks, 1,
        ):
            slots[index] = (
                Plan13CapReached(cap_message) if cap_message is not None
                else decoder(encoded)
            )
    _require(all(value is not None for value in slots),
             "Plan-13 worker pool lost a root envelope")
    committed = []
    for index, value in enumerate(slots):
        if type(value) is Plan13CapReached:
            break
        _require(type(value) in (Plan13RootRow, Plan13DiagnosticRow),
                 "Plan-13 worker returned an invalid row")
        committed.append(value)
        if progress_callback is not None:
            progress_callback(index, value)
    return tuple(committed)


def _estimated_root_cost(root_ordinal: int) -> tuple[int, int]:
    """Outcome-blind scheduling hint; canonical hashing remains unchanged."""

    problem = problem_from_root(anchored_roots()[root_ordinal])
    domain_product = 1
    for domain in problem.port_domains:
        domain_product *= len(domain.options)
    return (-domain_product, root_ordinal)


def run_leader_shard(
    leader_start: int,
    leader_stop: int,
    *,
    workers: int = 1,
    caps: Plan13ResourceCaps = FROZEN_PLAN13_CAPS,
    maximum_committed_roots: int | None = None,
) -> Plan13CampaignShard:
    _require(
        type(leader_start) is int and type(leader_stop) is int
        and 0 <= leader_start < leader_stop <= PLAN13_REPRESENTATIVE_COUNT
        and type(workers) is int and workers >= 1
        and type(caps) is Plan13ResourceCaps
        and (maximum_committed_roots is None
             or (type(maximum_committed_roots) is int
                 and maximum_committed_roots >= 0)),
        "Plan-13 support shard request is malformed",
    )
    limit = min(leader_stop - leader_start, caps.maximum_completed_roots)
    if maximum_committed_roots is not None:
        limit = min(limit, maximum_committed_roots)
    if limit == 0:
        return Plan13CampaignShard(leader_start, leader_stop, (), caps)
    ordinals = representative_ordinals()[leader_start:leader_start + limit]
    rows = _run_ordinals(ordinals, workers=workers, caps=caps)
    return Plan13CampaignShard(leader_start, leader_stop, rows, caps)  # type: ignore[arg-type]


def resume_leader_shard(
    shard: Plan13CampaignShard,
    *,
    workers: int = 1,
) -> Plan13CampaignShard:
    _require(type(shard) is Plan13CampaignShard and not shard.complete,
             "Plan-13 resume needs a frontier-bearing support shard")
    continuation = run_leader_shard(
        shard.next_leader_index, shard.leader_stop,
        workers=workers, caps=shard.caps,
    )
    return Plan13CampaignShard(
        shard.leader_start, shard.leader_stop,
        shard.rows + continuation.rows, shard.caps,
    )


def run_full_representative_campaign(
    *, workers: int = 1,
    caps: Plan13ResourceCaps = FROZEN_PLAN13_CAPS,
    schedule_largest_first: bool = True,
) -> Plan13CampaignShard:
    _require(type(schedule_largest_first) is bool,
             "Plan-13 full-campaign scheduling flag is malformed")
    if (not schedule_largest_first or workers == 1
            or caps.maximum_completed_roots < PLAN13_REPRESENTATIVE_COUNT):
        return run_leader_shard(
            0, PLAN13_REPRESENTATIVE_COUNT, workers=workers, caps=caps,
        )
    leaders = representative_ordinals()
    scheduled = tuple(sorted(leaders, key=_estimated_root_cost))
    rows = _run_ordinals(scheduled, workers=workers, caps=caps)
    by_root = {row.root_ordinal: row for row in rows}
    # A cap in cost order does not define a canonical committed prefix.  Keep
    # only the longest leader prefix actually present; all later completed
    # work remains uncommitted telemetry and cannot become a mathematical row.
    committed = []
    for ordinal in leaders:
        row = by_root.get(ordinal)
        if row is None:
            break
        committed.append(row)
    return Plan13CampaignShard(
        0, PLAN13_REPRESENTATIVE_COUNT, tuple(committed), caps,
    )


def run_diagnostic_shard(
    support: Plan13CampaignShard,
    leader_start: int,
    leader_stop: int,
    *,
    workers: int = 1,
    maximum_committed_roots: int | None = None,
) -> Plan13DiagnosticShard:
    _require(
        type(support) is Plan13CampaignShard and support.complete
        and support.aggregates["GF2_support_word_count"] == 0
        and support.leader_start <= leader_start < leader_stop
        <= support.leader_stop,
        "diagnostic execution requires a completed empty support interval",
    )
    limit = min(leader_stop - leader_start,
                support.caps.maximum_completed_roots)
    if maximum_committed_roots is not None:
        _require(type(maximum_committed_roots) is int
                 and maximum_committed_roots >= 0,
                 "diagnostic commit limit is malformed")
        limit = min(limit, maximum_committed_roots)
    if limit == 0:
        return Plan13DiagnosticShard(
            leader_start, leader_stop, (), support.rows_sha256, support.caps,
        )
    ordinals = representative_ordinals()[leader_start:leader_start + limit]
    rows = _run_ordinals(
        ordinals, workers=workers, caps=support.caps, diagnostic=True,
    )
    return Plan13DiagnosticShard(
        leader_start, leader_stop, rows, support.rows_sha256, support.caps,
    )  # type: ignore[arg-type]


def resume_diagnostic_shard(
    support: Plan13CampaignShard,
    diagnostic: Plan13DiagnosticShard,
    *, workers: int = 1,
) -> Plan13DiagnosticShard:
    _require(type(diagnostic) is Plan13DiagnosticShard
             and not diagnostic.complete
             and diagnostic.support_campaign_rows_sha256 == support.rows_sha256,
             "Plan-13 diagnostic resume needs its exact support binding")
    continuation = run_diagnostic_shard(
        support, diagnostic.next_leader_index, diagnostic.leader_stop,
        workers=workers,
    )
    return Plan13DiagnosticShard(
        diagnostic.leader_start, diagnostic.leader_stop,
        diagnostic.rows + continuation.rows, support.rows_sha256,
        support.caps,
    )


def verify_campaign_shard(
    shard: Plan13CampaignShard,
    *, deep: bool = False,
) -> bool:
    _require(type(shard) is Plan13CampaignShard and type(deep) is bool,
             "Plan-13 campaign verifier input is malformed")
    if deep:
        for row in shard.rows:
            _require(
                solve_representative_root(row.root_ordinal, caps=shard.caps)
                == row,
                "Plan-13 support row differs from a live rerun",
            )
    return True


def verify_diagnostic_shard(
    shard: Plan13DiagnosticShard,
    *, deep: bool = False,
) -> bool:
    _require(type(shard) is Plan13DiagnosticShard and type(deep) is bool,
             "Plan-13 diagnostic verifier input is malformed")
    if deep:
        for row in shard.rows:
            _require(
                solve_diagnostic_root(row.root_ordinal, caps=shard.caps) == row,
                "Plan-13 diagnostic row differs from a live rerun",
            )
    return True


def campaign_summary(
    support: Plan13CampaignShard,
    diagnostic: Plan13DiagnosticShard | None = None,
) -> dict[str, object]:
    _require(type(support) is Plan13CampaignShard
             and (diagnostic is None
                  or type(diagnostic) is Plan13DiagnosticShard),
             "Plan-13 campaign summary inputs are malformed")
    support_coverage = complete_coverage_report(support)
    diagnostic_coverage = diagnostic_coverage_report(support, diagnostic)
    steering = build_steering_record(
        Plan13Manifest(support.caps), support, diagnostic,
    )
    minimums = Counter(row.minimum_distance for row in support.rows)
    return {
        "kind": "plan13_campaign_summary_v1",
        "leader_interval": [support.leader_start, support.leader_stop],
        "committed_representative_count": len(support.rows),
        "structurally_complete": support.complete,
        "frontier": None if support.frontier is None else support.frontier.to_data(),
        "rows_sha256": support.rows_sha256,
        "aggregates": support.aggregates,
        "minimum_distance_histogram": {
            "none" if key is None else str(key): count
            for key, count in sorted(
                minimums.items(),
                key=lambda row: -1 if row[0] is None else row[0],
            )
        },
        "support_coverage": support_coverage,
        "diagnostic": None if diagnostic is None else {
            "rows_sha256": diagnostic.rows_sha256,
            "aggregates": diagnostic.aggregates,
            "frontier": (None if diagnostic.frontier is None
                         else diagnostic.frontier.to_data()),
        },
        "diagnostic_coverage": diagnostic_coverage,
        "steering": steering.to_data(),
        "projected_populations_are_support_counts": False,
        "execution_counters_transported": False,
    }


__all__ = [
    "FROZEN_PLAN13_CAPS", "Plan13CampaignError", "Plan13CapReached",
    "campaign_summary", "resume_diagnostic_shard", "resume_leader_shard",
    "run_diagnostic_shard", "run_full_representative_campaign",
    "run_leader_shard", "solve_diagnostic_root",
    "solve_representative_root", "verify_campaign_shard",
    "verify_diagnostic_shard",
]
