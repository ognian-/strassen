#!/usr/bin/env python3
"""Plan-7 coordinator for vertical slices, gates, and widening order."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
import time
from typing import Sequence

from plan7_records import phase0_manifest
from u3_benchmark import (
    ORDERING_POLICIES,
    PilotCase,
    ProductionViability,
    ViabilityEvidence,
    evaluate_production_viability,
    peak_process_rss_bytes,
    predeclare_pilot_stratification,
    run_ordering_tournament,
)
from u3_branch import q_goal_zero_strata, stable_digest, tight_q_goal_zero_branch
from u3_live import LiveCompletionKernel, LiveSearchConfig, LiveWorkUnit
from u3_live_search import LiveSearchCursor, bounded_live_search
from u3_lp_killswitch import run_lp_kill_switch
from u3_move_descent import (
    BLOCK26_START_SHA256,
    NAIVE27_START_SHA256,
    MoveCapVector,
    bounded_move_descent,
)
from u3_phase1 import (
    EXPECTED_CONCRETE_TUPLE_ORBIT_COUNT,
    EXPECTED_MATCHING_ORBIT_COUNT,
    EXPECTED_RAW_CONCRETE_CONFIGURATION_COUNT,
    RAW_TIGHT_MATCHING_COUNT,
)
from u3_plan7_controls import (
    MatchedModeAudit,
    block26_distractor_work_unit,
    run_block26_vertical_slice,
    run_matched_mode_audit,
    run_structural_rule_controls,
)


@dataclass(frozen=True, slots=True)
class WideningStage:
    ordinal: int
    name: str
    mode: str
    domain: str
    branch_rows: tuple[tuple[int, int, int, int, int], ...]
    prerequisite: str
    production_ready_compiler: bool

    def __post_init__(self) -> None:
        if self.mode not in ("clean-signable", "clean-complete", "gf2-complete"):
            raise ValueError("widening stages must use one exact Plan-7 mode")
        if type(self.production_ready_compiler) is not bool:
            raise ValueError("compiler readiness must be an exact boolean")

    def to_data(self) -> dict[str, object]:
        return {
            "ordinal": self.ordinal,
            "name": self.name,
            "mode": self.mode,
            "domain": self.domain,
            "branch_rows": [
                {"weight": weight, "q_goal": q, "z": z, "u": u, "s": s}
                for weight, q, z, u, s in self.branch_rows
            ],
            "prerequisite": self.prerequisite,
            "production_ready_compiler": self.production_ready_compiler,
        }


@dataclass(frozen=True, slots=True)
class WideningSchedule:
    stages: tuple[WideningStage, ...]
    below_weight19_pause_rule: str

    def __post_init__(self) -> None:
        if (not self.stages
                or tuple(stage.ordinal for stage in self.stages)
                != tuple(range(1, len(self.stages) + 1))):
            raise ValueError("widening stages must have consecutive ordinals")

    @property
    def schedule_digest(self) -> str:
        return stable_digest(self.to_data(include_digest=False))

    def to_data(self, *, include_digest: bool = True) -> dict[str, object]:
        data: dict[str, object] = {
            "schema_version": 1,
            "kind": "u3_plan7_widening_schedule",
            "stages": [stage.to_data() for stage in self.stages],
            "below_weight19_pause_rule": self.below_weight19_pause_rule,
            "automatic_widening": False,
            "current_production_authorization": False,
        }
        if include_digest:
            data["schedule_sha256"] = self.schedule_digest
        return data


@dataclass(frozen=True, slots=True)
class LaneADescentStage:
    """One concrete, deterministic Lane-A cap, without implicit execution."""

    ordinal: int
    name: str
    start_name: str
    start_sha256: str
    caps: MoveCapVector
    maximum_state_expansions: int
    status: str
    prerequisite: str

    def __post_init__(self) -> None:
        if (type(self.ordinal) is not int or self.ordinal < 0
                or self.start_name not in ("block-26", "naive-27")
                or type(self.caps) is not MoveCapVector
                or type(self.maximum_state_expansions) is not int
                or self.maximum_state_expansions <= 0):
            raise ValueError("Lane-A stage is malformed")
        expected = (
            BLOCK26_START_SHA256
            if self.start_name == "block-26" else NAIVE27_START_SHA256
        )
        if self.start_sha256 != expected:
            raise ValueError("Lane-A start name and support digest disagree")

    def to_data(self) -> dict[str, object]:
        return {
            "ordinal": self.ordinal,
            "name": self.name,
            "start_name": self.start_name,
            "start_sha256": self.start_sha256,
            "caps": self.caps.to_data(),
            "cap_id": self.caps.cap_id,
            "maximum_state_expansions": self.maximum_state_expansions,
            "status": self.status,
            "prerequisite": self.prerequisite,
        }


@dataclass(frozen=True, slots=True)
class LaneAProductionPlan:
    stages: tuple[LaneADescentStage, ...]

    def __post_init__(self) -> None:
        if tuple(stage.ordinal for stage in self.stages) != (0, 1, 2):
            raise ValueError("Lane-A plan must contain the three declared stages")
        if any(stage.caps.widening_ordinal != stage.ordinal
               for stage in self.stages):
            raise ValueError("Lane-A cap and stage widening ordinals disagree")
        initial, widened, naive = self.stages
        if (initial.status != "completed_catalog_scoped"
                or widened.status != "prepared_not_run"
                or naive.status != "prepared_not_run"
                or widened.caps.atom_depth <= initial.caps.atom_depth
                or widened.caps.maximum_word_weight
                < initial.caps.maximum_word_weight
                or widened.caps.insertion_buffer < initial.caps.insertion_buffer):
            raise ValueError("Lane-A plan does not widen the completed start")

    @property
    def plan_digest(self) -> str:
        return stable_digest(self.to_data(include_digest=False))

    def to_data(self, *, include_digest: bool = True) -> dict[str, object]:
        data: dict[str, object] = {
            "schema_version": 1,
            "kind": "u3_plan7_lane_a_production_plan",
            "stages": [stage.to_data() for stage in self.stages],
            "production_execution_authorized": False,
            "authorization_rule": (
                "stages after the completed Phase-0 layer require a passed "
                "orbit-weighted Lane-B production viability record"
            ),
            "queue_resume_rule": (
                "each run retains its exact queue frontier; a changed cap or "
                "widening ordinal starts a separately digest-bound interval"
            ),
            "scientific_claim_from_a_completed_cap": False,
        }
        if include_digest:
            data["plan_sha256"] = self.plan_digest
        return data


def lane_a_production_plan() -> LaneAProductionPlan:
    """Predeclare the next block-26 and naive-27 work without running it."""

    return LaneAProductionPlan((
        LaneADescentStage(
            0,
            "phase0-block26-depth1",
            "block-26",
            BLOCK26_START_SHA256,
            MoveCapVector(1, 26, 2, widening_ordinal=0),
            1,
            "completed_catalog_scoped",
            "Phase-0 acceptance",
        ),
        LaneADescentStage(
            1,
            "widened-block26-depth2",
            "block-26",
            BLOCK26_START_SHA256,
            MoveCapVector(2, 28, 4, widening_ordinal=1),
            9,
            "prepared_not_run",
            "passed orbit-weighted production viability gate",
        ),
        LaneADescentStage(
            2,
            "initial-naive27-depth1",
            "naive-27",
            NAIVE27_START_SHA256,
            MoveCapVector(1, 27, 2, widening_ordinal=2),
            1,
            "prepared_not_run",
            "passed orbit-weighted production viability gate",
        ),
    ))


def _resource_measurement(
    started_wall: float,
    started_cpu: float,
) -> dict[str, object]:
    return {
        "elapsed_seconds": time.perf_counter() - started_wall,
        "cpu_seconds": time.process_time() - started_cpu,
        "peak_rss_bytes": peak_process_rss_bytes(),
        "rss_scope": "process_high_water_mark_at_work_interval_completion",
    }


def execute_lane_a_production_stage(
    ordinal: int,
    authorization: ProductionViability,
) -> dict[str, object]:
    """Run one prepared widened stage only under a passed viability record."""

    if type(ordinal) is not int or ordinal <= 0:
        raise ValueError("only prepared post-Phase-0 Lane-A stages are dispatchable")
    if (type(authorization) is not ProductionViability
            or not authorization.production_authorized
            or authorization.authorization_digest is None):
        raise ValueError("Lane-A widening requires a passed production gate")
    stage = next(
        (item for item in lane_a_production_plan().stages
         if item.ordinal == ordinal),
        None,
    )
    if stage is None:
        raise ValueError("unknown Lane-A production stage")
    from plan6_fixtures import block26_u3_fixture, naive_u3_fixture

    start = (
        block26_u3_fixture().indices
        if stage.start_name == "block-26" else naive_u3_fixture().indices
    )
    started_wall = time.perf_counter()
    started_cpu = time.process_time()
    outcome = bounded_move_descent(
        start,
        stage.caps,
        maximum_state_expansions=stage.maximum_state_expansions,
        verify_clean_endpoints=True,
    )
    resources = _resource_measurement(started_wall, started_cpu)
    data: dict[str, object] = {
        "schema_version": 1,
        "kind": "u3_plan7_authorized_lane_a_stage",
        "production_authorization_sha256": authorization.authorization_digest,
        "production_compiler_sha256": authorization.production_compiler_digest,
        "stage": stage.to_data(),
        "resource_measurement": resources,
        "outcome": outcome.to_data(),
    }
    data["record_sha256"] = stable_digest(data)
    return data


def execute_lane_b_production_interval(
    work_unit: LiveWorkUnit,
    configuration: LiveSearchConfig,
    authorization: ProductionViability,
    *,
    max_nodes: int,
    cursor: LiveSearchCursor | None = None,
) -> dict[str, object]:
    """Dispatch one exact tight-row interval without weakening its cursor scope."""

    if (type(authorization) is not ProductionViability
            or not authorization.production_authorized
            or authorization.authorization_digest is None):
        raise ValueError("Lane-B production requires a passed viability record")
    if (type(work_unit) is not LiveWorkUnit
            or not work_unit.full_compiled_domains
            or not work_unit.canonical_orbit_root):
        raise ValueError("Lane-B production requires a canonical full-domain root")
    if type(configuration) is not LiveSearchConfig:
        raise ValueError("Lane-B production requires an exact live configuration")
    branch = work_unit.branch
    if ((branch.weight, branch.q_goal, branch.z, branch.u, branch.s)
            != (23, 0, 0, 19, 4)
            or configuration.mode != "clean-signable"):
        raise ValueError("the current production compiler covers only tight clean z=0")
    if configuration.digest != authorization.selected_configuration_digest:
        raise ValueError("search configuration differs from the authorized winner")
    started_wall = time.perf_counter()
    started_cpu = time.process_time()
    outcome = bounded_live_search(
        work_unit,
        configuration,
        max_nodes=max_nodes,
        max_hits=0,
        cursor=cursor,
    )
    resources = _resource_measurement(started_wall, started_cpu)
    data: dict[str, object] = {
        "schema_version": 1,
        "kind": "u3_plan7_authorized_lane_b_interval",
        "production_authorization_sha256": authorization.authorization_digest,
        "production_compiler_sha256": authorization.production_compiler_digest,
        "work_unit_key": work_unit.work_unit_key,
        "configuration_sha256": configuration.digest,
        "starts_at_root": outcome.start_cursor.starts_at_root,
        "completed_remaining_suffix": outcome.completed_suffix,
        "completed_canonical_work_unit": outcome.completed_work_unit,
        "resource_measurement": resources,
        "first_unvisited_cursor": (
            None if outcome.end_cursor is None else outcome.end_cursor.to_data()
        ),
        "outcome": outcome.to_data(),
    }
    data["record_sha256"] = stable_digest(data)
    return data


def widening_schedule() -> WideningSchedule:
    tight = tight_q_goal_zero_branch(
        weight=23, z=0, mode="clean-signable"
    )
    other_z = tuple(
        (row.weight, row.q_goal, row.z, row.u, row.s)
        for row in q_goal_zero_strata(23, "clean-signable") if row.z > 0
    )
    lower_clean = tuple(
        (row.weight, row.q_goal, row.z, row.u, row.s)
        for weight in range(22, 18, -1)
        for row in q_goal_zero_strata(weight, "clean-signable")
    )
    return WideningSchedule((
        WideningStage(
            1, "tight-clean-z0", "clean-signable",
            "entire weight-23 (z,u,s)=(0,19,4) stratum",
            ((tight.weight, tight.q_goal, tight.z, tight.u, tight.s),),
            "orbit-weighted production viability gate",
            True,
        ),
        WideningStage(
            2, "remaining-clean-weight23", "clean-signable",
            "weight-23 clean z=1..9 strata", other_z,
            "stage 1 completed without a discovery",
            False,
        ),
        WideningStage(
            3, "clean-weights22-through19", "clean-signable",
            "all q_goal=0 clean strata at weights 22 down to 19", lower_clean,
            "stage 2 completed and rational discovery remains the objective",
            False,
        ),
        WideningStage(
            4, "explicit-gf2-exclusion-objective", "gf2-complete",
            "all scalar/positional branches named by a separate GF2 objective", (),
            "completed clean discovery stages plus an explicit chart-exclusion "
            "objective and its own full-domain compiler",
            False,
        ),
        WideningStage(
            5, "dirty-and-positive-q-goal", "gf2-complete",
            "q_goal>0 and junk-dirty loci; dirty hits are export-only", (),
            "named GF2 search scope; dirty lifting remains positive-certificate only",
            False,
        ),
        WideningStage(
            6, "characteristic-two-weights18-through14", "gf2-complete",
            "weights 18 through 14 under separately compiled and labelled "
            "characteristic-two objectives; q_goal=0 alone is insufficient",
            (),
            "stages 1-5 and an explicitly declared characteristic-two objective",
            False,
        ),
    ), (
        "any clean signable support below weight 19 pauses all runs for an "
        "implementation and rational-lower-bound scope audit"
    ))


def current_status() -> dict[str, object]:
    lp = run_lp_kill_switch()
    lane_a = lane_a_production_plan()
    data = {
        "schema_version": 1,
        "kind": "u3_plan7_current_status",
        "phase0": phase0_manifest(),
        "phase1_exact_census": {
            "matching_orbits": EXPECTED_MATCHING_ORBIT_COUNT,
            "raw_matchings": RAW_TIGHT_MATCHING_COUNT,
            "seed_tuple_orbits": EXPECTED_CONCRETE_TUPLE_ORBIT_COUNT,
            "raw_matching_seed_configurations": (
                EXPECTED_RAW_CONCRETE_CONFIGURATION_COUNT
            ),
        },
        "phase2": {
            "backend": "deterministic typed hash/MITM",
            "mandatory_fringe_threshold": 2,
            "live_adapter": "u3_live_search.decode_live_fringe",
        },
        "phase3": {
            "active_domain_fixed_point": True,
            "partial_sign_projection": True,
            "charged_dependency_replay": True,
            "local_energy_ordering_only": True,
            "independent_candidate_gate": True,
        },
        "phase4": {
            "ordering_tournament": "implemented",
            "production_viability": "not_passed_no_full-domain-cost-stratum-pilots",
        },
        "phase5": {
            "lane_a_initial_block26_layer": "completed_catalog_scoped",
            "lane_a_widened_block26": "prepared_not_run",
            "lane_a_naive27": "prepared_not_run",
            "lane_a_plan_sha256": lane_a.plan_digest,
            "lane_b_distractor_vertical_slice": "implemented",
            "large_production_run_started": False,
            "widening_started": False,
        },
        "conditional_lp": lp.to_data(),
        "scientific_success_criterion_met": False,
        "reason": (
            "the exact quotient/vertical-slice infrastructure is complete, but no "
            "weight-at-most-23 hit or significant-domain exclusion has been produced"
        ),
    }
    data["status_sha256"] = stable_digest(data)
    return data


def _block26_vertical_slice_gate(
    work: LiveWorkUnit,
    audit: MatchedModeAudit,
) -> tuple[bool, dict[str, object]]:
    """Replay the concrete item-5 facts rather than accepting a hit counter."""

    outcome = audit.clean_signable
    root = LiveCompletionKernel(work, outcome.configuration).root()
    state = root.state
    initial_domains = tuple(
        (domain.goal_cell, domain.candidates) for domain in work.one_goal_domains
    )
    propagated_domains = () if state is None else tuple(
        (domain.goal_cell, domain.candidates) for domain in state.one_goal_domains
    )
    decoder_completed = bool(outcome.fringe_outcomes) and all(
        fringe.decoder.completed_full_pool for fringe in outcome.fringe_outcomes
    )
    terminal_replays = sum(
        len(fringe.terminal_states) for fringe in outcome.fringe_outcomes
    )
    exact_hits = sum(
        gate.exact_realization is not None
        and gate.record.get("realization_gate", {}).get("status")
        == "verified_clean_unit_realization"
        for gate in outcome.hits
    )
    facts: dict[str, object] = {
        "completed_canonical_work_unit": outcome.completed_work_unit,
        "explicit_nodes_visited": outcome.nodes_visited,
        "active_domains_mutated": (
            state is not None and propagated_domains != initial_domains
        ),
        "root_forced_columns": (
            0 if state is None else len(state.forced_columns)
        ),
        "root_closed_cells": 0 if state is None else len(state.closed_cells),
        "decoder_calls": len(outcome.fringe_outcomes),
        "decoder_intervals_completed": decoder_completed,
        "terminal_replays": terminal_replays,
        "independently_verified_exact_hits": exact_hits,
        "matched_clean_mode_audit": audit.accepted,
    }
    passed = (
        audit.accepted
        and outcome.work_unit.work_unit_key == work.work_unit_key
        and outcome.completed_work_unit
        and outcome.nodes_visited > 1
        and facts["active_domains_mutated"] is True
        and state is not None
        and (bool(state.forced_columns) or bool(state.closed_cells))
        and decoder_completed
        and terminal_replays == 1
        and exact_hits == 1
        and len(outcome.hits) == 1
    )
    facts["passed"] = passed
    return passed, facts


def restricted_viability_control() -> dict[str, object]:
    _, work = block26_distractor_work_unit()
    base = LiveSearchConfig(
        mode="clean-signable",
        enable_residual_span=False,
        enable_partial_sign=False,
        enable_local_energy=False,
    )
    stratification = predeclare_pilot_stratification(work, base)
    pilot = PilotCase(
        "block26-slice", "restricted-control", work, False, stratification
    )
    tournament = run_ordering_tournament(
        (pilot,),
        ORDERING_POLICIES,
        base_configuration=base,
        max_nodes=100,
    )
    structural = run_structural_rule_controls()
    mode_audit = run_matched_mode_audit()
    block_passed, block_facts = _block26_vertical_slice_gate(work, mode_audit)
    evidence = ViabilityEvidence(
        True,
        True,
        (
            structural.propagation_bruteforce_verified
            and structural.closure_bruteforce_verified
        ),
        mode_audit.accepted,
        structural.exercised_rules if structural.accepted else (),
        block_passed,
        ("restricted-control",),
        gf2_complete_mode_audited=structural.gf2_mode_scope_verified,
    )
    viability = evaluate_production_viability(tournament, evidence)
    return {
        "tournament": tournament.to_data(),
        "structural_controls": structural.to_data(),
        "block26_vertical_slice_control": block_facts,
        "viability_evidence": evidence.to_data(),
        "viability": viability.to_data(),
        "expected_outcome": (
            "production withheld: this seven-policy integration tournament is "
            "not a real full-domain or upper-tail cost-stratum pilot, and no "
            "persistent-resource projection has been supplied"
        ),
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("status")
    vertical = commands.add_parser("vertical-slice")
    vertical.add_argument(
        "--mode", choices=("clean-signable", "clean-complete"),
        default="clean-signable",
    )
    commands.add_parser("mode-audit")
    commands.add_parser("lp-kill-switch")
    commands.add_parser("lane-a-plan")
    commands.add_parser("widening-schedule")
    commands.add_parser("restricted-viability-control")
    args = parser.parse_args(argv)
    if args.command == "status":
        result: object = current_status()
    elif args.command == "vertical-slice":
        result = run_block26_vertical_slice(args.mode).to_data()
    elif args.command == "mode-audit":
        result = run_matched_mode_audit().to_data()
    elif args.command == "lp-kill-switch":
        result = run_lp_kill_switch().to_data()
    elif args.command == "lane-a-plan":
        result = lane_a_production_plan().to_data()
    elif args.command == "widening-schedule":
        result = widening_schedule().to_data()
    else:
        result = restricted_viability_control()
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


__all__ = [
    "LaneADescentStage",
    "LaneAProductionPlan",
    "WideningSchedule",
    "WideningStage",
    "current_status",
    "execute_lane_a_production_stage",
    "execute_lane_b_production_interval",
    "lane_a_production_plan",
    "main",
    "restricted_viability_control",
    "widening_schedule",
]
