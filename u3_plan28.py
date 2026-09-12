#!/usr/bin/env python3
"""Coordinator for Plan 28's bounded causal-port bridge pilot.

The live path rebuilds only the compact Plan-26/27 object graph.  It opens the
large paused Plan-27 databases through the metadata-only handoff adapter and
never invokes the unfinished Plan-27 checker or a population-table loader.
"""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import asdict, dataclass
from fractions import Fraction
from hashlib import sha256
import json
import os
from pathlib import Path
import resource
import tempfile
import time
from typing import Callable, Mapping, Sequence

from plan17_records import TermWitness
from plan28_fixture_data import (
    EXPECTED_SELECTOR_COUNT, HARD_RSS_BYTES, MAX_ARTIFACT_BYTES,
    MAX_BRIDGE_NODES, MAX_LIVE_STATES, MAX_PIVOT_WIDTH, MAX_WORKERS,
    SOFT_RSS_BYTES, frozen_scope,
)
from u3_plan28_bridge import BridgeSearchLimits


DEFAULT_ARTIFACT = Path("artifacts/plan28/plan28.json")
DEFAULT_CHECKPOINT = Path("artifacts/plan28/checkpoint.json")
# The fixture constants are absolute ceilings.  The default live pilot stays
# deliberately smaller because Plan 27 was paused for host-capacity reasons.
DEFAULT_CAMPAIGN_STATES = 20_000
DEFAULT_SECONDS_PER_DEMAND = 15.0

APOLY_COMMAND = (
    "PYTHONHASHSEED=0 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 "
    "MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 "
    "/home/ogi/miniforge3/envs/apoly/bin/python -B u3_plan28.py run"
)


class Plan28CoordinatorError(ValueError):
    """A bounded phase, checker, artifact, or environment gate failed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan28CoordinatorError(message)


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


def _to_data(value: object, *, include_rows: bool = False) -> object:
    """Convert bounded scientific records to JSON without implicit I/O."""

    if value is None or type(value) in (str, int, bool, float):
        return value
    if isinstance(value, Fraction):
        return [value.numerator, value.denominator]
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, bytes):
        return {"bytes_hex": value.hex()}
    if isinstance(value, Mapping):
        return {
            str(key): _to_data(item, include_rows=include_rows)
            for key, item in sorted(value.items(), key=lambda row: str(row[0]))
            if key != "family"
        }
    if isinstance(value, (tuple, list, set, frozenset)):
        return [_to_data(item, include_rows=include_rows) for item in value]
    method = getattr(value, "to_data", None)
    if callable(method):
        try:
            result = method(include_rows=include_rows)
        except TypeError:
            result = method()
        return _to_data(result, include_rows=include_rows)
    raise Plan28CoordinatorError(
        f"cannot serialize bounded record {type(value).__name__}"
    )


def _atomic_json(path: Path, payload: Mapping[str, object]) -> dict[str, object]:
    encoded = json.dumps(
        _to_data(payload, include_rows=True), sort_keys=True,
        separators=(",", ":"), ensure_ascii=True,
    ).encode("ascii")
    _require(len(encoded) <= MAX_ARTIFACT_BYTES,
             "Plan-28 artifact exceeds its declared hard byte limit")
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
        "schema": "plan28_causal_port_bridge_manifest_v1",
        "scope": frozen_scope(),
        "representation": {
            "master_object_unchanged": "D_r(M3)=Sigma_r^{-1}(M3)",
            "port_boundary_is_literal_occurrence_data": True,
            "aggregate_tensor_is_not_a_port_state": True,
            "decoder_strengths_are_disjoint": True,
            "physical_cooutputs_are_not_observations": True,
            "joint_realization_required": True,
        },
        "bridge_grammar": {
            "target_relations": 15, "selector_classes": 75,
            "maximum_supplier_nodes": MAX_BRIDGE_NODES,
            "maximum_pivot_width": MAX_PIVOT_WIDTH,
            "one_decoded_family_per_bridge": True,
            "flexible_closure_is_last": True,
            "source_and_application_charts_separate": True,
        },
        "live_default": {
            "workers": MAX_WORKERS,
            "live_states_per_demand": DEFAULT_CAMPAIGN_STATES,
            "seconds_per_demand": DEFAULT_SECONDS_PER_DEMAND,
            "soft_rss_bytes": SOFT_RSS_BYTES,
            "hard_rss_bytes": HARD_RSS_BYTES,
            "artifact_bytes": MAX_ARTIFACT_BYTES,
        },
        "excluded": [
            "resume_plan27_checker", "scan_plan27_population_tables",
            "unrestricted_service_bfs", "generic_rank23_search",
            "second_new_parameterized_family", "expanded_k4",
            "higher_peak_ceiling", "resource_exit_as_negative_theorem",
        ],
    }


@dataclass(frozen=True)
class CampaignDependencies:
    compile_live_handoff: Callable[[], object]
    compile_interfaces: Callable[[object], object]
    compile_paused_handoff: Callable[[object, object], object]
    compile_catalog: Callable[
        [Sequence[object], object | None, Sequence[TermWitness],
         Sequence[TermWitness]], object
    ]
    compile_relative: Callable[[], object]
    compile_relative_incidence: Callable[
        [object, Sequence[object]], Sequence[object]
    ]
    run_controls: Callable[[], Mapping[str, object]]
    synthesize_bridges: Callable[
        [object, object, object, Sequence[object], BridgeSearchLimits,
         Callable[[str, tuple[object, ...], tuple[object, ...]], None]], object
    ]
    replay_bridge: Callable[[object, object], object]
    compile_chart: Callable[[object, Sequence[object], int], object]
    run_parser_controls: Callable[[Mapping[str, object]], Mapping[str, object]]
    measure: Callable[..., object]
    decide: Callable[..., object]
    independent_check: Callable[..., Mapping[str, object]]
    snapshot_environment: Callable[[], dict[str, object]]
    compare_environment: Callable[
        [dict[str, object], dict[str, object]], dict[str, object]
    ]


def default_campaign_dependencies() -> CampaignDependencies:
    from plan28_check import check_plan28_campaign
    from plan28_environment import (
        compare_environment_snapshots, environment_snapshot,
    )
    from u3_plan27_handoff import compile_plan27_handoff
    from u3_plan27_interfaces import compile_demand_interfaces
    from u3_plan28_analysis import decide_plan29, measure_plan28
    from u3_plan28_bridge import synthesize_demand_bridges
    from u3_plan28_catalog import compile_port_catalog
    from u3_plan28_control_suite import phase3_control_suite_report
    from u3_plan28_handoff import compile_paused_handoff
    from u3_plan28_parser import (
        compile_filtered_chart, parser_control_reconstruction,
    )
    from u3_plan28_relative import (
        compile_relative_molecule_catalog, initial_demand_incidence,
    )
    from u3_plan28_replay import replay_bridge

    return CampaignDependencies(
        compile_live_handoff=compile_plan27_handoff,
        compile_interfaces=compile_demand_interfaces,
        compile_paused_handoff=lambda handoff, interfaces:
            compile_paused_handoff(handoff, interfaces),
        compile_catalog=lambda relations, service, literal_terms, demand_terms:
            compile_port_catalog(
                target_relations=relations, service_probe=service,
                literal_terms=literal_terms, demand_terms=demand_terms,
            ),
        compile_relative=compile_relative_molecule_catalog,
        compile_relative_incidence=initial_demand_incidence,
        run_controls=phase3_control_suite_report,
        synthesize_bridges=lambda handoff, interfaces, paused, extras, limits,
        checkpoint_callback:
            synthesize_demand_bridges(
                handoff, interfaces, paused_handoff=paused,
                extra_suppliers=extras, limits=limits,
                checkpoint_callback=checkpoint_callback,
            ),
        replay_bridge=replay_bridge,
        compile_chart=lambda bridges, replays, limit:
            compile_filtered_chart(
                bridges, replays=replays, max_depth=2, state_limit=limit,
            ),
        run_parser_controls=parser_control_reconstruction,
        measure=measure_plan28, decide=decide_plan29,
        independent_check=check_plan28_campaign,
        snapshot_environment=environment_snapshot,
        compare_environment=compare_environment_snapshots,
    )


def manifest_report() -> dict[str, object]:
    return {
        "kind": "plan28_manifest_report", "status": "bounded_scope_frozen",
        "manifest": static_manifest(), "producer_started": False,
        "environment": {
            "kind": "Environment A/apoly", "neighbor_access": "read_only",
            "command": APOLY_COMMAND,
        },
    }


def _relations(interfaces: object) -> tuple[object, ...]:
    rows = _rows(interfaces, "interfaces", "demands")
    result = tuple(_field(row, "relation", _field(row, "primary_relation"))
                   for row in rows)
    _require(result and all(row is not None for row in result),
             "demand interfaces lost their exact target relations")
    return result


def _literal_term_universe(
    live_handoff: object, interfaces: object,
) -> tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    """Collect the already-materialized finite term universe without I/O."""

    literal: dict[str, TermWitness] = {}
    demands: dict[str, TermWitness] = {}

    def retain(values: Sequence[object], *, demand: bool = False) -> None:
        for row in values:
            _require(type(row) is TermWitness,
                     "live causal discovery received a nonliteral witness")
            literal[row.term_sha256] = row
            if demand:
                demands[row.term_sha256] = row

    retain(_rows(live_handoff, "source_terms"))
    for service in _rows(live_handoff, "services"):
        operation = _field(service, "operation", service)
        retain(_rows(operation, "required_terms"))
        retain(_rows(operation, "produced_terms"))
    for interface in _rows(interfaces, "interfaces", "demands"):
        relation = _field(interface, "relation", _field(
            interface, "primary_relation",
        ))
        retain(_rows(relation, "required_terms"))
        retain(_rows(relation, "produced_terms"))
        retain(_rows(interface, "cooutputs"))
        retain(_rows(interface, "missing_companions"), demand=True)
        for name in ("target_witness", "r2_witness"):
            witness = _field(interface, name)
            if witness is not None:
                retain((witness,))
    return (
        tuple(literal[key] for key in sorted(literal)),
        tuple(demands[key] for key in sorted(demands)),
    )


def _environment_is_unchanged(comparison: Mapping[str, object]) -> bool:
    return bool(
        comparison.get("identical") is True
        and comparison.get("setup_binding_unchanged") is True
        and comparison.get("apoly_environment_unchanged") is True
        and comparison.get("campaign_interpreter_matches_apoly") is True
        and comparison.get("plan28_access_mode") == "read_only"
    )


def run_campaign(
    *, dependencies: CampaignDependencies | None = None,
    limits: BridgeSearchLimits | None = None,
    artifact_path: str | os.PathLike[str] | None = DEFAULT_ARTIFACT,
    checkpoint_path: str | os.PathLike[str] | None = DEFAULT_CHECKPOINT,
    include_rows: bool = True,
) -> dict[str, object]:
    """Run every bounded phase once, check it, and write a compact artifact."""

    deps = default_campaign_dependencies() if dependencies is None else dependencies
    limits = limits or BridgeSearchLimits(
        max_live_states=DEFAULT_CAMPAIGN_STATES,
        seconds_per_selector=DEFAULT_SECONDS_PER_DEMAND,
    )
    _require(limits.max_live_states <= MAX_LIVE_STATES,
             "live state request exceeds the frozen Plan-28 scope")
    artifact = None if artifact_path is None else Path(artifact_path)
    checkpoint = None if checkpoint_path is None else Path(checkpoint_path)
    started = time.monotonic()
    before = deps.snapshot_environment()
    _require(
        before.get("campaign_interpreter_matches_apoly") is True,
        "Plan 28 must execute under the declared Environment-A/apoly interpreter",
    )

    def save_checkpoint(stage: str, values: Mapping[str, object]) -> None:
        if checkpoint is not None:
            _atomic_json(checkpoint, {
                "schema": "plan28_checkpoint_v1", "stage": stage,
                "elapsed_milliseconds": int((time.monotonic() - started) * 1000),
                "peak_rss_bytes": _rss_bytes(), "limits": asdict(limits),
                "values": dict(values),
            })

    try:
        live_handoff = deps.compile_live_handoff()
        interfaces = deps.compile_interfaces(live_handoff)
        paused = deps.compile_paused_handoff(live_handoff, interfaces)
        save_checkpoint("paused_handoff", {
            "handoff_id": _field(paused, "handoff_id"),
            "demands": len(_rows(paused, "demands")),
            "selectors": len(_rows(paused, "selectors")),
        })

        relation_rows = _relations(interfaces)
        service_rows = _rows(live_handoff, "services")
        literal_terms, demand_terms = _literal_term_universe(
            live_handoff, interfaces,
        )
        catalog = deps.compile_catalog(
            relation_rows, service_rows[0] if service_rows else None,
            literal_terms, demand_terms,
        )
        relative = deps.compile_relative()
        relative_incidence = tuple(deps.compile_relative_incidence(
            relative, _rows(interfaces, "interfaces", "demands"),
        ))
        controls = dict(deps.run_controls())
        save_checkpoint("port_catalog", {
            "catalog_id": _field(catalog, "catalog_id"),
            "families": len(_rows(catalog, "families")),
            "decoders": len(_rows(catalog, "decoders")),
            "live_decoded_nodes": len(_rows(
                catalog, "bridge_nodes", "decoded_nodes",
            )),
            "relative_catalog_id": _field(relative, "catalog_id"),
            "relative_nodes": len(_rows(relative, "bridge_nodes")),
            "relative_initial_hits": len(relative_incidence),
            "controls_complete": controls.get("complete"),
        })

        completed_demands: list[dict[str, object]] = []

        def demand_checkpoint(
            demand_id: str, demand_bridges: tuple[object, ...],
            demand_outcomes: tuple[object, ...],
        ) -> None:
            completed_demands.append({
                "demand_id": demand_id,
                "bridge_ids": sorted(str(_field(row, "bridge_id"))
                                     for row in demand_bridges),
                "outcome_ids": sorted(str(_field(row, "outcome_id"))
                                      for row in demand_outcomes),
                "dispositions": dict(sorted(Counter(
                    str(_field(row, "disposition"))
                    for row in demand_outcomes
                ).items())),
            })
            save_checkpoint("bridge_demand", {
                "completed_demand_count": len(completed_demands),
                "completed_demands": completed_demands,
                "resume_cursor": demand_id,
                "cursor_scope": "bounded_plan28_only",
            })

        bridge_atlas = deps.synthesize_bridges(
            live_handoff, interfaces, paused,
            (*_rows(catalog, "bridge_nodes", "decoded_nodes"),
             *_rows(relative, "bridge_nodes")),
            limits, demand_checkpoint,
        )
        outcomes = _rows(bridge_atlas, "outcomes")
        bridges = _rows(bridge_atlas, "bridges")
        save_checkpoint("bridge_atlas", {
            "atlas_id": _field(bridge_atlas, "atlas_id"),
            "outcomes": len(outcomes), "bridges": len(bridges),
            "dispositions": dict(sorted(Counter(
                str(_field(row, "disposition")) for row in outcomes
            ).items())),
            # The bounded rows make a checker failure diagnosable without
            # preserving or reopening any giant Plan-27 population.
            "bridge_atlas": _to_data(bridge_atlas, include_rows=True),
        })

        positive = tuple(row for row in bridges
                         if bool(_field(row, "applicable", False)))
        replays = tuple(deps.replay_bridge(live_handoff, row)
                        for row in positive)
        replay_exhausted_ids = tuple(sorted(
            str(_field(row, "bridge_id")) for row in replays
            if bool(_field(row, "branch_exhausted", False))
        ))
        save_checkpoint("bridge_replay", {
            "eligible_bridge_ids": [
                str(_field(row, "bridge_id")) for row in positive
            ],
            "replay_count": len(replays),
            "branch_exhausted_bridge_ids": list(replay_exhausted_ids),
            "branch_exhausted_count": len(replay_exhausted_ids),
            "search_complete": not replay_exhausted_ids,
        })
        chart = deps.compile_chart(
            bridge_atlas, replays, limits.max_live_states,
        )
        parser_controls = dict(deps.run_parser_controls(controls))
        measurements = deps.measure(
            families=_rows(catalog, "families"),
            decoders=_rows(catalog, "decoders"), outcomes=outcomes,
            bridges=bridges, replays=replays,
            ambiguities=_rows(chart, "ambiguities"),
            chart=chart,
        )
        controls_complete = (
            controls.get("complete") is True
            and parser_controls.get("complete") is True
        )
        decoders_complete = all(bool(_field(
            row, "decoder_sha256", "",
        )) for row in _rows(catalog, "decoders"))
        decision = deps.decide(
            measurements, outcomes,
            controls_complete=controls_complete,
            decoders_complete=decoders_complete,
            checker_complete=True,
        )
        checked = dict(deps.independent_check(
            paused_handoff=paused, live_handoff=live_handoff,
            interface_atlas=interfaces, catalog=catalog,
            relative_catalog=relative,
            relative_incidence=relative_incidence,
            controls=controls, bridge_atlas=bridge_atlas,
            parser_controls=parser_controls,
            replays=replays, chart=chart, measurements=measurements,
            decision=decision,
        ))
    finally:
        after = deps.snapshot_environment()

    comparison = deps.compare_environment(before, after)
    comparison = {
        **comparison,
        "campaign_interpreter_matches_apoly": bool(
            before.get("campaign_interpreter_matches_apoly") is True
            and after.get("campaign_interpreter_matches_apoly") is True
        ),
    }
    _require(len(_rows(paused, "demands")) == 15
             and len(_rows(paused, "selectors")) == EXPECTED_SELECTOR_COUNT,
             "compact paused handoff is not the complete 15/75 cut")
    _require(not _rows(paused, "active_plan27_processes"),
             "the paused Plan-27 search/checker is running")
    _require(_field(bridge_atlas, "complete") is True
             and len(outcomes) == EXPECTED_SELECTOR_COUNT,
             "bridge synthesis did not disposition every selector")
    _require(set(_field(row, "bridge_id") for row in replays)
             == set(_field(row, "bridge_id") for row in positive),
             "literal replay population differs from applicable bridges")
    _require(controls_complete, "a required Plan-28 control failed")
    _require(parser_controls.get("complete") is True,
             "the parser did not reconstruct every positive control")
    _require(checked.get("passed") is True
             and checked.get("complete") is True,
             "bounded independent checker rejected Plan 28")
    _require(checked.get("decision_id") == _field(decision, "decision_id"),
             "producer and independent Plan-29 decisions disagree")
    _require(_field(decision, "complete") is True,
             "Plan-28 decision is still the incomplete-pilot branch")
    _require(_environment_is_unchanged(comparison),
             "Environment A or its neighboring repository changed")

    report: dict[str, object] = {
        "schema": "plan28_causal_port_bridge_campaign_v1",
        "kind": "plan28_causal_port_bridge_campaign_report",
        "manifest": static_manifest(), "limits_used": asdict(limits),
        "handoff": _to_data(paused, include_rows=include_rows),
        "port_catalog": _to_data(catalog, include_rows=include_rows),
        "relative_molecules": _to_data(
            relative, include_rows=include_rows,
        ),
        "relative_initial_demand_incidence": _to_data(
            relative_incidence, include_rows=include_rows,
        ),
        "controls": _to_data(controls, include_rows=include_rows),
        "bridges": _to_data(bridge_atlas, include_rows=include_rows),
        "replays": [_to_data(row, include_rows=include_rows)
                    for row in replays],
        "chart": _to_data(chart, include_rows=include_rows),
        "parser_controls": _to_data(
            parser_controls, include_rows=True,
        ),
        "measurements": _to_data(measurements, include_rows=True),
        "decision": _to_data(decision, include_rows=True),
        "independent_check": _to_data(checked, include_rows=True),
        "environment": {
            "before": before, "after": after, "comparison": comparison,
        },
        "runtime": {
            "elapsed_milliseconds": int((time.monotonic() - started) * 1000),
            "peak_rss_bytes": _rss_bytes(), "workers": 1,
            "replay_branch_exhausted": bool(replay_exhausted_ids),
            "replay_branch_exhausted_count": len(replay_exhausted_ids),
            "replay_branch_exhausted_bridge_ids": list(replay_exhausted_ids),
        },
        "plan27_checker_was_resumed": False,
        "exactly_one_plan29_recommendation": True,
    }
    if artifact is not None:
        artifact_meta = _atomic_json(artifact, report)
        report["artifact"] = artifact_meta
        save_checkpoint("complete", {
            "artifact": artifact_meta,
            "decision_id": _field(decision, "decision_id"),
        })
    return report


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command", nargs="?", choices=("manifest", "run"),
        default="manifest",
    )
    parser.add_argument("--artifact", default=str(DEFAULT_ARTIFACT))
    parser.add_argument("--checkpoint", default=str(DEFAULT_CHECKPOINT))
    parser.add_argument("--state-limit", type=int,
                        default=DEFAULT_CAMPAIGN_STATES)
    parser.add_argument("--seconds-per-demand", type=float,
                        default=DEFAULT_SECONDS_PER_DEMAND)
    parser.add_argument("--summary-only", action="store_true")
    return parser


def main() -> None:
    arguments = _parser().parse_args()
    if arguments.command == "manifest":
        report = manifest_report()
    else:
        limits = BridgeSearchLimits(
            max_live_states=arguments.state_limit,
            seconds_per_selector=arguments.seconds_per_demand,
        )
        report = run_campaign(
            limits=limits, artifact_path=arguments.artifact,
            checkpoint_path=arguments.checkpoint,
            include_rows=not arguments.summary_only,
        )
    print(json.dumps(_to_data(report, include_rows=True),
                     sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()


__all__ = [
    "APOLY_COMMAND", "CampaignDependencies", "Plan28CoordinatorError",
    "default_campaign_dependencies", "manifest_report", "run_campaign",
    "static_manifest",
]
