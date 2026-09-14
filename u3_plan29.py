#!/usr/bin/env python3
"""Coordinator for Plan 29's bounded relation-guided grammar campaign."""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import asdict
from hashlib import sha256
import json
import os
from pathlib import Path
import resource
import tempfile
import time
from typing import Mapping, Sequence

from plan29_fixture_data import (
    MAX_ARTIFACT_BYTES, MAX_CAMPAIGN_SECONDS, MAX_FRONTIER_SECONDS,
    MAX_LIVE_STATES, MAX_WORKERS, PLAN28_ARTIFACT_PATH,
    PLAN28_ARTIFACT_SHA256, PLAN28_COMMIT, PLAN30_RECOMMENDATIONS,
)
from u3_branch import stable_digest


DEFAULT_ARTIFACT = Path("artifacts/plan29/plan29.json")
DEFAULT_CHECKPOINT = Path("artifacts/plan29/checkpoint.json")
APOLY_COMMAND = (
    "PYTHONHASHSEED=0 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 "
    "MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 "
    "/home/ogi/miniforge3/envs/apoly/bin/python -B u3_plan29.py run"
)


class Plan29CoordinatorError(RuntimeError):
    """A frozen input, bounded phase, checker, or environment gate failed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan29CoordinatorError(message)


def _field(row: object, name: str, default: object = None) -> object:
    return row.get(name, default) if isinstance(row, Mapping) else getattr(
        row, name, default,
    )


def _rows(row: object, *names: str) -> tuple[object, ...]:
    for name in names:
        value = _field(row, name)
        if isinstance(value, Sequence) and not isinstance(
            value, (str, bytes, bytearray),
        ):
            return tuple(value)
    return ()


def _to_data(value: object) -> object:
    if value is None or type(value) in (str, int, bool, float):
        return value
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, Mapping):
        return {str(key): _to_data(child) for key, child in sorted(
            value.items(), key=lambda item: str(item[0]),
        )}
    if isinstance(value, (tuple, list, set, frozenset)):
        return [_to_data(child) for child in value]
    method = getattr(value, "to_data", None)
    if callable(method):
        return _to_data(method())
    raise Plan29CoordinatorError(f"cannot serialize {type(value).__name__}")


def _atomic_json(path: Path, payload: Mapping[str, object]) -> dict[str, object]:
    encoded = json.dumps(
        _to_data(payload), sort_keys=True, separators=(",", ":"),
        ensure_ascii=True,
    ).encode("ascii")
    _require(len(encoded) <= MAX_ARTIFACT_BYTES,
             "Plan-29 artifact exceeds its 512 MiB hard bound")
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(
        prefix=f".{path.name}.", dir=path.parent,
    )
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(encoded)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    return {
        "path": str(path), "byte_count": len(encoded),
        "sha256": sha256(encoded).hexdigest(), "atomic_replace": True,
    }


def _rss_bytes() -> int:
    return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss) * 1024


def static_manifest() -> dict[str, object]:
    return {
        "schema": "plan29_relation_guided_campaign_manifest_v1",
        "master_object": "D_r(M3)=Sigma_r^{-1}(M3)",
        "repository_base_commit": PLAN28_COMMIT,
        "frozen_plan28_artifact_sha256": PLAN28_ARTIFACT_SHA256,
        "workers": MAX_WORKERS,
        "limits": {
            "whole_campaign_seconds": MAX_CAMPAIGN_SECONDS,
            "named_frontier_seconds": MAX_FRONTIER_SECONDS,
            "clean_live_states": MAX_LIVE_STATES,
            "relation_applications_per_state": 2,
            "ordinary_suppliers": 3,
            "named_exterior_suppliers": 4,
            "artifact_bytes": MAX_ARTIFACT_BYTES,
        },
        "declared_alphabet": {
            "relation_basis": "canonical_undirected_forest",
            "production_shell": "Plan26_support_only_minimum_overlap",
            "fallback_3000_plus_18000_atoms": "skipped_after_L1_coverage",
        },
        "excluded": [
            "resume_plan27", "plan27_population_scan",
            "global_fourth_supplier", "native_u3_or_weight4_relations",
            "relation_basis_as_free_supplier", "rank23_claim_from_prefix",
            "write_poly_complex", "install_or_upgrade_environment",
        ],
    }


def compile_basis_incidence(basis: object, shell: object,
                            binding: object) -> dict[str, object]:
    hole_ids = {row.term_sha256 for row in _field(shell, "hole_terms", ())}
    edges = tuple(edge for fiber in _field(basis, "fibers", ())
                  for edge in _field(fiber, "edges", ()))
    exact_hits = []
    support_hits = []
    hole_columns = {row.column for row in _field(shell, "hole_terms", ())}
    # Exact counters are available directly.  Support-only incidence is
    # measured from the edge's complete support-column footprint.
    for edge in edges:
        identifiers = {
            identifier for name in (
                "effect_required_counter", "effect_produced_counter",
                "literal_left_counter", "literal_right_counter",
            ) for identifier, _count in _field(edge, name, ())
        }
        hit = sorted(identifiers & hole_ids)
        if hit:
            exact_hits.append((_field(edge, "edge_id"), hit))
        columns = set(_field(edge, "support_columns", ())) & hole_columns
        if columns and not hit:
            support_hits.append((_field(edge, "edge_id"), sorted(columns)))
    named_node_counters = []
    for frontier in (
        _field(binding, "exterior_frontier"),
        _field(binding, "clean_shell_frontier"),
    ):
        nodes = tuple(_field(_field(frontier, "presentation"),
                             "execution_nodes", ()))
        counter = Counter(row.node_id for row in nodes
                          if row.role != "target_relation")
        named_node_counters.append((
            _field(frontier, "frontier_id"), counter,
            tuple(_field(frontier, "guard_vector", ())),
        ))
    loop_matches = []
    for loop in _field(basis, "closed_loops", ()):
        required = Counter(dict(_field(loop, "node_counter")))
        for frontier_id, host, guards in named_node_counters:
            if not (required - host):
                remainder = host - required
                loop_matches.append({
                    "loop_id": _field(loop, "loop_id"),
                    "frontier_id": frontier_id,
                    "before_supplier_count": sum(host.values()),
                    "after_supplier_count": sum(remainder.values()),
                    "removed_node_counter": [list(row) for row in
                                             _field(loop, "node_counter")],
                    "guard_vector_before": [list(row) for row in guards],
                    "guard_vector_after": [list(row) for row in guards],
                    "missing_boundary_changed": False,
                    "collision_boundary_changed": False,
                    "r2_boundary_changed": False,
                    "orientation": "delete_present_closed_loop",
                    "pareto_class": "strict_dominance",
                    "free_supplier": False,
                })
    payload = {
        "schema": "plan29_basis_incidence_v1",
        "edge_count": len(edges),
        "exact_hole_hit_count": len(exact_hits),
        "exact_hole_hits": exact_hits,
        "support_only_hole_hit_count": len(support_hits),
        "support_only_hole_hits": support_hits,
        "named_frontier_matched_loop_count": len(loop_matches),
        "named_frontier_matched_loops": loop_matches,
        "host_orientations_admitted": len(loop_matches),
        "free_supplier_nodes_admitted": 0,
        "basis_incidence": (
            "typed_local_hit" if loop_matches else
            "abstract_hit" if exact_hits else "none"
        ),
        "interpretation": (
            "forest paths compare existing presentations; unmatched loops "
            "cannot create a missing port"
        ),
    }
    payload["incidence_id"] = stable_digest(payload)
    return payload


def decide_plan30(focus: Mapping[str, object]) -> dict[str, object]:
    b478_statuses = {
        str(_field(row, "status")) for row in _rows(
            _field(focus, "b478"), "trials",
        )
    }
    exterior_status = str(_field(_field(focus, "exterior"), "status"))
    clean_status = str(_field(_field(focus, "clean"), "status"))
    observed = b478_statuses | {exterior_status, clean_status}
    if "incomplete_error" in observed:
        recommendation = PLAN30_RECOMMENDATIONS[0]
        reason = "a required named experiment is invalid or incomplete"
        disposition = "incomplete_error"
    elif "complete_route" in observed:
        recommendation = PLAN30_RECOMMENDATIONS[1]
        reason = "a literal source/d602/K4/729 route completed"
        disposition = "complete_route"
    elif "applicable_bridge_endpoint_open" in observed:
        recommendation = PLAN30_RECOMMENDATIONS[2]
        reason = "an applicable bridge reached a new open endpoint"
        disposition = "applicable_bridge_endpoint_open"
    elif "strict_operational_improvement" in observed:
        recommendation = PLAN30_RECOMMENDATIONS[3]
        reason = (
            "the minimal L1 shell strictly reduces a real demand but leaves "
            "a smaller typed prerequisite/R2 completion problem"
        )
        disposition = "strict_operational_improvement"
    elif "exact_port_hit_no_improvement" in observed:
        recommendation = PLAN30_RECOMMENDATIONS[4]
        reason = "the L1 shell hits ports but does not improve a context"
        disposition = "exact_port_hit_no_improvement"
    elif "budget_exhausted" in observed:
        recommendation = PLAN30_RECOMMENDATIONS[5]
        reason = "the strongest remaining named result is resource-limited"
        disposition = "budget_exhausted"
    elif "context_blocked_relation" in observed:
        recommendation = PLAN30_RECOMMENDATIONS[6]
        reason = "a complete context failure is concentrated at named guards"
        disposition = "context_blocked_relation"
    else:
        recommendation = PLAN30_RECOMMENDATIONS[-1]
        reason = "the complete bounded relation lane produced no useful signal"
        disposition = "scoped_exhaustive_miss"
    payload = {
        "schema": "plan29_plan30_decision_v1", "code": "R",
        "complete": True, "disposition": disposition,
        "recommendation": recommendation, "reason": reason,
        "exactly_one_recommendation": True,
    }
    payload["decision_id"] = stable_digest(payload)
    return payload


def _environment_ok(comparison: Mapping[str, object]) -> bool:
    return bool(
        comparison.get("identical") is True
        and comparison.get("setup_binding_unchanged") is True
        and comparison.get("apoly_environment_unchanged") is True
        and comparison.get("campaign_interpreter_matches_apoly") is True
        and comparison.get("plan29_access_mode") == "read_only"
    )


def run_campaign(
    *, artifact_path: str | os.PathLike[str] | None = DEFAULT_ARTIFACT,
    checkpoint_path: str | os.PathLike[str] | None = DEFAULT_CHECKPOINT,
    clean_state_limit: int = MAX_LIVE_STATES,
    clean_seconds: float = MAX_FRONTIER_SECONDS,
) -> dict[str, object]:
    """Run the bounded phases, independently check them, and write JSON."""

    from plan29_check import check_plan29_campaign
    from plan29_environment import (
        compare_environment_snapshots, environment_snapshot,
    )
    from plan29_input import (
        load_plan28_input, observe_plan27_campaign_processes,
        verify_bound_plan27_metadata,
    )
    from u3_plan27_handoff import compile_plan27_handoff
    from u3_plan27_interfaces import compile_demand_interfaces
    from u3_plan29_focus import compile_focused_experiments
    from u3_plan29_host_relations import (
        compile_basis_host_applications, compile_named_shell_applications,
    )
    from u3_plan29_relation_basis import compile_relation_basis
    from u3_plan29_shell import compile_plan29_shell

    _require(0 < clean_state_limit <= MAX_LIVE_STATES,
             "clean state limit exceeds Plan 29")
    _require(0 < clean_seconds <= MAX_FRONTIER_SECONDS,
             "clean time limit exceeds Plan 29")
    artifact = None if artifact_path is None else Path(artifact_path)
    checkpoint = None if checkpoint_path is None else Path(checkpoint_path)
    started = time.monotonic()
    before = environment_snapshot()
    _require(before["campaign_interpreter_matches_apoly"] is True,
             "Plan 29 must run under Environment A/apoly")
    timestamp_before, active_before = observe_plan27_campaign_processes()
    _require(not active_before, "a Plan-27 campaign process is live")

    def save(stage: str, values: Mapping[str, object]) -> None:
        if checkpoint is not None:
            _atomic_json(checkpoint, {
                "schema": "plan29_checkpoint_v1", "stage": stage,
                "elapsed_milliseconds": int((time.monotonic() - started) * 1000),
                "peak_rss_bytes": _rss_bytes(), "values": dict(values),
            })

    try:
        basis = compile_relation_basis(PLAN28_ARTIFACT_PATH)
        save("relation_basis", {
            "atlas_id": basis.atlas_id,
            "pairs": basis.evaluated_pair_count,
            "edges": basis.retained_edge_count,
        })
        binding = load_plan28_input()
        metadata = verify_bound_plan27_metadata(binding)
        shell = compile_plan29_shell(
            artifact=binding.document,
            artifact_sha256=binding.artifact_sha256,
        )
        basis_incidence = compile_basis_incidence(basis, shell, binding)
        save("finite_shell", {
            "catalog_id": shell.catalog_id,
            "basis_incidence_id": basis_incidence["incidence_id"],
            "metadata_rows": len(metadata),
        })
        live_handoff = compile_plan27_handoff()
        interfaces = compile_demand_interfaces(live_handoff)
        basis_host_applications = compile_basis_host_applications(
            basis=basis, binding=binding, live_handoff=live_handoff,
            interfaces=interfaces,
        )
        paused_handoff = binding.document["handoff"]
        focus = compile_focused_experiments(
            binding=binding, live_handoff=live_handoff,
            interfaces=interfaces, paused_handoff=paused_handoff,
            shell=shell, clean_state_limit=clean_state_limit,
            clean_seconds=clean_seconds,
        )
        named_shell_applications = compile_named_shell_applications(
            shell=shell, binding=binding, live_handoff=live_handoff,
            interfaces=interfaces, exterior_result=focus["exterior"],
        )
        decision = decide_plan30(focus)
        save("focused_experiments", {
            "atlas_id": focus["atlas_id"],
            "overall_status": focus["overall_status"],
            "decision_id": decision["decision_id"],
        })
        partial: dict[str, object] = {
            "schema": "plan29_relation_guided_campaign_v1",
            "kind": "plan29_relation_guided_campaign_report",
            "manifest": static_manifest(), "input": binding.to_data(),
            "relation_basis": basis.to_data(),
            "basis_incidence": basis_incidence,
            "basis_host_applications": basis_host_applications,
            "shell": shell.to_data(),
            "named_shell_applications": named_shell_applications,
            "focus": focus,
            "decision": decision,
            "phase_gates": {
                "phase0_frozen_input": True,
                "phase1_relation_basis": True,
                "phase2_complete_L1_shell": True,
                "phase3_focused_contexts": True,
                "all_75_selectors_accounted":
                    focus["selector_impact"]["selector_count"] == 75,
            },
            "plan27": {
                "process_observation_before": timestamp_before,
                "active_processes_before": [],
                "metadata_rows_checked": len(metadata),
                "metadata_records": [_to_data(row) for row in metadata],
                "population_tables_read": False,
                "checker_resumed": False,
                "databases_modified": False,
            },
            "runtime": {
                "workers": 1,
                "elapsed_milliseconds_before_final_checks": int(
                    (time.monotonic() - started) * 1000
                ),
                "peak_rss_bytes": _rss_bytes(),
            },
        }
    finally:
        after = environment_snapshot()
        timestamp_after, active_after = observe_plan27_campaign_processes()

    comparison = compare_environment_snapshots(before, after)
    _require(not active_after, "a Plan-27 campaign process started")
    _require(_environment_ok(comparison),
             "Environment A or the poly_complex neighbor changed")
    _require(time.monotonic() - started <= MAX_CAMPAIGN_SECONDS,
             "whole Plan-29 campaign exceeded its safety time")
    partial["environment"] = {
        "before": before, "after": after, "comparison": comparison,
    }
    partial["plan27"].update({
        "process_observation_after": timestamp_after,
        "active_processes_after": [],
    })
    partial["runtime"].update({
        "elapsed_milliseconds": int((time.monotonic() - started) * 1000),
        "peak_rss_bytes": _rss_bytes(),
    })
    checked = check_plan29_campaign(
        partial, basis=basis, shell=shell, live_handoff=live_handoff,
        interfaces=interfaces, rebuild=False,
    )
    partial["independent_check"] = checked
    partial["campaign_id"] = stable_digest({
        key: value for key, value in partial.items()
        if key not in {"environment", "runtime"}
    })
    partial["exactly_one_plan30_recommendation"] = True
    if artifact is not None:
        artifact_meta = _atomic_json(artifact, partial)
        partial["artifact"] = artifact_meta
        save("complete", {
            "artifact": artifact_meta,
            "campaign_id": partial["campaign_id"],
            "decision_id": decision["decision_id"],
        })
    return partial


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", nargs="?", choices=("manifest", "run"),
                        default="manifest")
    parser.add_argument("--artifact", default=str(DEFAULT_ARTIFACT))
    parser.add_argument("--checkpoint", default=str(DEFAULT_CHECKPOINT))
    parser.add_argument("--clean-state-limit", type=int,
                        default=MAX_LIVE_STATES)
    parser.add_argument("--clean-seconds", type=float,
                        default=MAX_FRONTIER_SECONDS)
    return parser


def main() -> None:
    arguments = _parser().parse_args()
    report = static_manifest() if arguments.command == "manifest" else run_campaign(
        artifact_path=arguments.artifact,
        checkpoint_path=arguments.checkpoint,
        clean_state_limit=arguments.clean_state_limit,
        clean_seconds=arguments.clean_seconds,
    )
    print(json.dumps(_to_data(report), sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()


__all__ = [
    "APOLY_COMMAND", "DEFAULT_ARTIFACT", "DEFAULT_CHECKPOINT",
    "Plan29CoordinatorError", "compile_basis_incidence", "decide_plan30",
    "run_campaign", "static_manifest",
]
