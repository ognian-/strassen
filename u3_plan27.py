#!/usr/bin/env python3
"""Coordinator for Plan 27's target-rooted two-supplier campaign."""

from __future__ import annotations

from contextlib import closing
import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import pickle
import sqlite3
from tempfile import TemporaryDirectory
from typing import Callable, Mapping

from plan27_fixture_data import (
    EXPECTED_EXACT_DEMAND_COUNT,
    EXPECTED_EXECUTED_STILL_MISSING_COUNT,
    EXPECTED_EXPANDED_CONTROL_COUNT,
    EXPECTED_FIRST_STAGE_SEAM_PAIR_COUNT,
    EXPECTED_FIRST_STAGE_VARIANT_COUNT,
    EXPECTED_FORMAL_ABSENCE_CONTROL_COUNT,
    EXPECTED_FORMAL_RECLASSIFICATION_COUNT,
    EXPECTED_INVERSE_CONTEXT_CONTROL_COUNT,
    EXPECTED_SELECTOR_LIFT_COUNT,
    FALLBACK_STAGE_SERVICE_PREDICATE_ROWS,
    MAX_INHERITED_SERVICE_EXECUTIONS,
    PLAN26_POPULATIONS,
    PLAN26_RECOMMENDATION,
    RAW_TWO_SERVICE_LOGICAL_ROWS,
    frozen_scope,
)


APOLY_COMMAND = (
    "PLAN27_RUN_LIVE_APOLY=1 /home/ogi/miniforge3/bin/conda run "
    "--no-capture-output -n apoly "
    "python -B -m unittest -v test_plan27_apoly.py"
)


STREAMING_STAGE_FILENAMES = {
    "schedule": "schedule.sqlite3",
    "presentations": "presentations.sqlite3",
    "replay": "replay.sqlite3",
    "analysis": "analysis.sqlite3",
    "checker": "checker.sqlite3",
}

STREAMING_STAGE_SCOPES = {
    "schedule": "schedule",
    "presentations": "composition",
    "replay": "replay",
    "analysis": "analysis",
    "checker": "checker",
}


class Plan27CoordinatorError(ValueError):
    """A campaign phase weakened the frozen domain or total decision."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan27CoordinatorError(message)


def _data(value: object, **options: object) -> object:
    method = getattr(value, "to_data", None)
    if method is None:
        return value
    try:
        return method(**options)
    except TypeError:
        return method()


def _mapping(value: object, label: str) -> Mapping[str, object]:
    _require(isinstance(value, Mapping), f"{label} is not a mapping")
    return value


def _validate_environment_comparison(
    before: Mapping[str, object], after: Mapping[str, object],
    comparison: Mapping[str, object],
) -> None:
    """Require immutable Environment A, including an isolated clone.

    The default shared checkout may legitimately drift because another
    project owns it; that drift is reported without causal attribution.  An
    explicit Plan-27 clone, however, is campaign-owned isolation and must be
    byte-for-byte stable for the whole run.
    """

    _require(
        comparison.get("setup_binding_unchanged") is True
        and comparison.get("apoly_environment_unchanged") is True,
        "shared read-only Environment A changed during Plan 27",
    )
    before_override = (
        before.get("repository_root_override_active") is True
    )
    after_override = after.get("repository_root_override_active") is True
    if before_override or after_override:
        _require(
            before_override and after_override
            and before.get("neighbor_repository")
            == after.get("neighbor_repository")
            and comparison.get("identical") is True
            and comparison.get("neighbor_state_changed_concurrently")
            is False,
            "isolated Environment-A clone changed during Plan 27",
        )


@dataclass(frozen=True)
class CampaignDependencies:
    compile_handoff: Callable[[], object]
    compile_interfaces: Callable[[object], object]
    compile_schedule: Callable[[object, object], object]
    compile_presentations: Callable[[object, object, object], object]
    compile_replay: Callable[[object, object], object]
    compile_analysis: Callable[[object, object, object, object], object]
    independent_check: Callable[
        [object, object, object, object, object, object], Mapping[str, object]
    ]
    snapshot_environment: Callable[[], dict[str, object]]
    compare_environment: Callable[
        [dict[str, object], dict[str, object]], dict[str, object]
    ]


def default_campaign_dependencies() -> CampaignDependencies:
    from plan27_apoly_check import check_plan27_atlases
    from plan27_environment import (
        compare_environment_snapshots, environment_snapshot,
    )
    from u3_plan27_analysis import compile_plan27_analysis
    from u3_plan27_compose import compile_joint_presentations
    from u3_plan27_handoff import compile_plan27_handoff
    from u3_plan27_interfaces import compile_demand_interfaces
    from u3_plan27_replay import compile_plan27_replay
    from u3_plan27_schedule import compile_two_hop_schedule

    return CampaignDependencies(
        compile_handoff=compile_plan27_handoff,
        compile_interfaces=compile_demand_interfaces,
        compile_schedule=compile_two_hop_schedule,
        compile_presentations=compile_joint_presentations,
        compile_replay=compile_plan27_replay,
        compile_analysis=compile_plan27_analysis,
        independent_check=check_plan27_atlases,
        snapshot_environment=environment_snapshot,
        compare_environment=compare_environment_snapshots,
    )


def static_manifest() -> dict[str, object]:
    return {
        "schema": "plan27_target_rooted_two_supplier_manifest_v1",
        "scope": frozen_scope(),
        "grammar": {
            "primary_target_atoms": 1,
            "maximum_inherited_service_executions": (
                MAX_INHERITED_SERVICE_EXECUTIONS
            ),
            "target_rooted_connected_presentations_only": True,
            "sequential_authority_requires_topological_replay": True,
            "fully_atomic_authority_is_not_sequential": True,
            "nonmaximal_cancellation_vectors_retained": True,
            "supplier_after_k4": False,
            "new_provider_atom": False,
        },
        "completeness": {
            "raw_service_square_is_forbidden": RAW_TWO_SERVICE_LOGICAL_ROWS,
            "independent_fallback_predicate_rows": (
                FALLBACK_STAGE_SERVICE_PREDICATE_ROWS
            ),
            "inclusive_cursor_required": True,
            "complement_partition_required": True,
            "streamed_rows_are_repeatable_exact_sequences": True,
            "streamed_completion_requires_finalized_stage_spools": True,
        },
        "storage": {
            "live_mode": "coordinator_or_explicit_caller_owned_sqlite_spools",
            "temporary_paths_are_not_scientific_identity_inputs": True,
            "coordinator_owned_cleanup_before_return": True,
            "caller_owned_resume_artifacts_survive": True,
            "finalized_downstream_checker_reuse": True,
        },
        "excluded": [
            "third_supplier", "new_provider_atom", "weight4",
            "next_overlap", "nonunit_coefficients", "larger_peak",
            "expanded_or_fused_k4", "new_chart", "new_repair",
            "recursive_ambiguity_feedback", "generic_service_bfs",
            "rank23_or_native_u3_claim",
        ],
    }


def manifest_report() -> dict[str, object]:
    return {
        "kind": "plan27_manifest_report",
        "status": "frozen_bounded_scope",
        "manifest": static_manifest(),
        "producer_started": False,
        "environment": {
            "kind": "Environment A/apoly",
            "neighbor_access": "read_only",
            "test_command": APOLY_COMMAND,
        },
    }


def _run_campaign_scoped(
    *, dependencies: CampaignDependencies | None = None,
    include_rows: bool = False,
    spool_paths: Mapping[str, str] | None = None,
    resume_composition: bool = False,
    recover_uncheckpointed: bool = False,
    reuse_finalized_downstream: bool = False,
) -> dict[str, object]:
    """Run each bounded phase once and independently reconstruct the result."""

    deps = default_campaign_dependencies() if dependencies is None else dependencies
    _require(not reuse_finalized_downstream or spool_paths is not None,
             "finalized downstream reuse requires explicit stage paths")
    _require(not reuse_finalized_downstream or dependencies is None,
             "finalized downstream reuse requires default live dependencies")
    schedule_temporary: TemporaryDirectory[str] | None = None
    before = deps.snapshot_environment()
    try:
        handoff = deps.compile_handoff()
        interfaces = deps.compile_interfaces(handoff)
        if reuse_finalized_downstream:
            from u3_plan27_analysis import load_plan27_analysis_spooled
            from u3_plan27_replay import load_plan27_replay_spooled

            assert spool_paths is not None
            schedule_temporary = TemporaryDirectory(
                prefix="plan27-finalized-resume-schedule-",
            )
            schedule = deps.compile_schedule(
                handoff, interfaces,
                spool_path=str(Path(schedule_temporary.name)
                               / "schedule.sqlite3"),
            )
            presentations = deps.compile_presentations(
                handoff, interfaces, schedule,
                spool_path=spool_paths["presentations"], resume=True,
            )
            replay = load_plan27_replay_spooled(
                handoff, presentations, spool_path=spool_paths["replay"],
            )
            analysis = load_plan27_analysis_spooled(
                handoff, interfaces, presentations, replay,
                spool_path=spool_paths["analysis"],
            )
        elif spool_paths is None:
            schedule = deps.compile_schedule(handoff, interfaces)
            presentations = deps.compile_presentations(
                handoff, interfaces, schedule,
            )
            replay = deps.compile_replay(handoff, presentations)
        else:
            schedule = deps.compile_schedule(
                handoff, interfaces, spool_path=spool_paths["schedule"],
            )
            presentation_options: dict[str, object] = {
                "spool_path": spool_paths["presentations"],
            }
            if resume_composition:
                presentation_options.update(
                    resume=True,
                    recover_uncheckpointed=recover_uncheckpointed,
                )
            presentations = deps.compile_presentations(
                handoff, interfaces, schedule, **presentation_options,
            )
            replay = deps.compile_replay(
                handoff, presentations, spool_path=spool_paths["replay"],
            )
        if reuse_finalized_downstream:
            pass
        elif spool_paths is None:
            analysis = deps.compile_analysis(
                handoff, interfaces, presentations, replay,
            )
        else:
            analysis = deps.compile_analysis(
                handoff, interfaces, presentations, replay,
                spool_path=spool_paths["analysis"],
            )
        if reuse_finalized_downstream:
            checked = dict(deps.independent_check(
                handoff, interfaces, schedule, presentations, replay,
                analysis, spool_path=spool_paths["checker"],
            ))
        elif spool_paths is None:
            checked = dict(deps.independent_check(
                handoff, interfaces, schedule, presentations, replay,
                analysis,
            ))
        else:
            checked = dict(deps.independent_check(
                handoff, interfaces, schedule, presentations, replay,
                analysis, spool_path=spool_paths["checker"],
            ))
    finally:
        after = deps.snapshot_environment()
    comparison = deps.compare_environment(before, after)

    inherited_connectors = getattr(handoff, "connectors", None)
    inherited_replay = getattr(handoff, "replay", None)
    inherited_controls = getattr(inherited_replay, "controls", None)
    inherited_exclusions = dict(getattr(
        inherited_connectors, "exclusion_counts", (),
    ))
    plan26_calibration = {
        "executed_still_missing_count": inherited_exclusions.get(
            "atom_required_multiset_absent_after_connector", -1,
        ),
        "expanded_control_count": getattr(
            inherited_controls, "expanded_control_count", -1,
        ),
        "expanded_tensor_equal": getattr(
            inherited_controls, "expanded_tensor_equal", False,
        ),
        "expanded_owner_no_go": getattr(
            inherited_controls, "expanded_owner_no_go", False,
        ),
        "inverse_context_control_count": getattr(
            inherited_controls, "inverse_context_control_count", -1,
        ),
        "inverse_is_circular": getattr(
            inherited_controls, "inverse_is_circular", False,
        ),
        "formal_absence_control_count": getattr(
            inherited_controls, "formal_absence_control_count", -1,
        ),
        "formal_reclassification_count": getattr(
            inherited_controls, "formal_reclassification_count", -1,
        ),
        "formal_controls_still_absent": getattr(
            inherited_controls, "formal_controls_still_absent", False,
        ),
        "control_id": getattr(inherited_controls, "control_id", None),
    }

    handoff_data = _mapping(_data(handoff), "Plan-27 handoff")
    interface_data = _mapping(
        _data(interfaces, include_rows=include_rows), "demand interfaces",
    )
    schedule_data = _mapping(
        _data(schedule, include_rows=include_rows), "two-hop schedule",
    )
    presentation_data = _mapping(
        _data(presentations, include_rows=include_rows),
        "joint-presentation atlas",
    )
    replay_data = _mapping(
        _data(replay, include_rows=include_rows), "Plan-27 replay atlas",
    )
    analysis_data = _mapping(
        _data(analysis, include_rows=include_rows), "Plan-27 analysis",
    )
    decision = _mapping(analysis_data["decision"], "Plan-28 decision")
    populations = _mapping(
        analysis_data["populations"], "D/A/Q/S/M/K/Z/L populations",
    )

    inherited_populations = handoff_data.get("plan26_populations")
    _require(
        isinstance(inherited_populations, (tuple, list))
        and dict(inherited_populations) == dict(PLAN26_POPULATIONS)
        and handoff_data.get("plan26_recommendation")
        == PLAN26_RECOMMENDATION,
        "live handoff no longer binds Plan-26 Decision E",
    )
    _require(
        plan26_calibration["executed_still_missing_count"]
        == EXPECTED_EXECUTED_STILL_MISSING_COUNT
        and plan26_calibration["expanded_control_count"]
        == EXPECTED_EXPANDED_CONTROL_COUNT
        and plan26_calibration["expanded_tensor_equal"] is True
        and plan26_calibration["expanded_owner_no_go"] is True
        and plan26_calibration["inverse_context_control_count"]
        == EXPECTED_INVERSE_CONTEXT_CONTROL_COUNT
        and plan26_calibration["inverse_is_circular"] is True
        and plan26_calibration["formal_absence_control_count"]
        == EXPECTED_FORMAL_ABSENCE_CONTROL_COUNT
        and plan26_calibration["formal_reclassification_count"]
        == EXPECTED_FORMAL_RECLASSIFICATION_COUNT
        and plan26_calibration["formal_controls_still_absent"] is True,
        "Plan-26 one-service and paired controls changed",
    )
    _require(
        interface_data.get("complete") is True
        and interface_data.get("interface_count")
        == EXPECTED_EXACT_DEMAND_COUNT
        and interface_data.get("selector_lift_count")
        == EXPECTED_SELECTOR_LIFT_COUNT,
        "demand compiler lost the exact 15-demand/75-selector lift",
    )
    _require(
        schedule_data.get("complete") is True
        and schedule_data.get("cursor") is None
        and schedule_data.get("seam_pair_count")
        == EXPECTED_FIRST_STAGE_SEAM_PAIR_COUNT
        and schedule_data.get("root_presentation_count")
        == EXPECTED_FIRST_STAGE_VARIANT_COUNT
        and schedule_data.get("raw_square_count")
        == RAW_TWO_SERVICE_LOGICAL_ROWS,
        "two-hop schedule is incomplete or changed the frozen universe",
    )
    _require(
        presentation_data.get("complete") is True
        and presentation_data.get("cursor") is None,
        "joint-presentation enumeration is incomplete",
    )
    _require(replay_data.get("complete") is True,
             "literal occurrence replay is incomplete")
    _require(
        analysis_data.get("complete") is True
        and int(populations["D"]) == EXPECTED_EXACT_DEMAND_COUNT
        and int(populations["A"]) == EXPECTED_FIRST_STAGE_VARIANT_COUNT,
        "analysis lost its calibrated D/A base",
    )
    _require(
        decision.get("exactly_one_recommendation") is True
        and decision.get("complete") is True,
        "analysis did not publish one complete Plan-28 recommendation",
    )
    _require(
        checked.get("passed") is True and checked.get("complete") is True,
        "independent checker rejected or incompletely replayed Plan 27",
    )
    _require(checked.get("populations") == dict(populations),
             "producer and checker populations differ")
    _require(checked.get("decision") == decision.get("decision"),
             "producer and checker Plan-28 decisions differ")
    _validate_environment_comparison(before, after, comparison)
    report = {
        "kind": "plan27_target_rooted_two_supplier_campaign_report",
        "manifest": static_manifest(),
        "handoff": handoff_data,
        "plan26_calibration": plan26_calibration,
        "interfaces": interface_data,
        "schedule": schedule_data,
        "presentations": presentation_data,
        "replay": replay_data,
        "analysis": analysis_data,
        "independent_check": checked,
        "environment": {
            "before": before, "after": after, "comparison": comparison,
        },
        "exactly_one_plan28_recommendation": True,
    }
    if schedule_temporary is not None:
        schedule_temporary.cleanup()
    return report


def _storage_report(
    *, streaming: bool, finalized: bool, cleanup_complete: bool,
    identity_protocols: Mapping[str, str] | None = None,
    coordinator_owned: bool | None = None,
    artifacts_retained: bool = False,
) -> dict[str, object]:
    protocols = dict(identity_protocols or {})
    owned = streaming if coordinator_owned is None else coordinator_owned
    return {
        "schema": "plan27_campaign_storage_v1",
        "mode": (
            "in_memory" if not streaming else
            "coordinator_owned_sqlite_spools" if owned else
            "caller_owned_sqlite_spools"
        ),
        "streaming": streaming,
        "coordinator_owned": owned,
        "caller_owned": bool(streaming and not owned),
        "artifacts_retained": artifacts_retained,
        "temporary_stage_count": (
            len(STREAMING_STAGE_FILENAMES) if streaming and owned else 0
        ),
        "retained_stage_count": (
            len(STREAMING_STAGE_FILENAMES)
            if streaming and artifacts_retained else 0
        ),
        "all_stage_artifacts_finalized": finalized,
        "cleanup_complete": cleanup_complete,
        "temporary_paths_exposed": False,
        "temporary_paths_in_scientific_identities": False,
        "identity_protocols": protocols,
    }


def _identity_protocols(
    report: Mapping[str, object],
) -> dict[str, str]:
    """Extract compact scientific protocols without retaining spool paths."""

    schedule = _mapping(report["schedule"], "schedule report")
    presentations = _mapping(
        report["presentations"], "presentation report",
    )
    replay = _mapping(report["replay"], "replay report")
    analysis = _mapping(report["analysis"], "analysis report")
    checker = _mapping(
        report["independent_check"], "independent checker report",
    )
    return {
        "schedule": str(schedule.get(
            "identity_protocol", "plan27_two_hop_schedule_identity_v1",
        )),
        "presentations": str(presentations.get(
            "identity_protocol", "plan27_joint_presentation_atlas_identity_v1",
        )),
        "replay": str(replay.get(
            "identity_protocol", "plan27_replay_atlas_identity_v1",
        )),
        "analysis": str(analysis.get(
            "identity_protocol", "plan27_analysis_atlas_v1",
        )),
        "checker": str(checker.get(
            "identity_protocol", "plan27_independent_check_report_v1",
        )),
    }


def _finalized_spool(path: str, stage: str) -> bool:
    """Read one stage's own completion marker without trusting existence."""

    if stage not in STREAMING_STAGE_SCOPES or not Path(path).is_file():
        return False
    try:
        with closing(sqlite3.connect(path)) as connection:
            connection.execute("PRAGMA query_only=ON")
            quick = connection.execute("PRAGMA quick_check").fetchone()
            if quick != ("ok",):
                return False
            tables = {str(row[0]) for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )}
            if "plan27_spool_tables" in tables:
                unfinished = connection.execute(
                    "SELECT table_name FROM plan27_spool_tables "
                    "WHERE lifecycle != 'FINALIZED' OR row_count IS NULL "
                    "LIMIT 1"
                ).fetchone()
                if unfinished is not None:
                    return False
            if "plan27_meta" in tables:
                row = connection.execute(
                    "SELECT value FROM plan27_meta "
                    "WHERE scope=? AND key='complete'",
                    (STREAMING_STAGE_SCOPES[stage],),
                ).fetchone()
                return row is not None and json.loads(str(row[0])) is True
            if "metadata" in tables:
                row = connection.execute(
                    "SELECT value FROM metadata WHERE key='complete'"
                ).fetchone()
                if row is None:
                    return False
                value = row[0]
                if isinstance(value, memoryview):
                    value = value.tobytes()
                if isinstance(value, bytes):
                    try:
                        value = pickle.loads(value)
                    except (pickle.PickleError, EOFError, ValueError):
                        value = json.loads(value.decode("utf-8"))
                return value is True
    except (OSError, sqlite3.Error, UnicodeError, ValueError):
        return False
    return False


def run_campaign(
    *, dependencies: CampaignDependencies | None = None,
    include_rows: bool = False,
    streaming: bool = False,
    spool_root: str | Path | None = None,
    resume: bool = False,
    recover_uncheckpointed: bool = False,
    reuse_finalized_downstream: bool = False,
) -> dict[str, object]:
    """Run Plan 27 in memory or through exact SQLite spools.

    With no ``spool_root``, the coordinator keeps all five databases alive
    through checking and removes them before returning.  An explicit root is
    caller-owned and survives success or failure.  ``resume`` is deliberately
    explicit.  ``resume`` continues the durable composition stage;
    ``reuse_finalized_downstream`` reopens already finalized composition,
    replay, and analysis atlases and runs a fresh checker.  Scientific
    identities never depend on either kind of path.
    """

    _require(
        not (streaming and include_rows),
        "streaming campaigns expose compact reports only; full row export "
        "would rematerialize the bounded spool",
    )
    _require(
        not resume or streaming and spool_root is not None,
        "resume requires streaming=True and an explicit caller-owned "
        "spool_root",
    )
    _require(
        not recover_uncheckpointed or resume,
        "recover_uncheckpointed requires explicit resume=True",
    )
    _require(
        not reuse_finalized_downstream
        or streaming and spool_root is not None and not resume,
        "finalized downstream reuse requires streaming, an explicit root, "
        "and resume=False",
    )
    _require(
        spool_root is None or streaming,
        "an explicit spool_root requires streaming=True",
    )

    if not streaming:
        report = _run_campaign_scoped(
            dependencies=dependencies, include_rows=include_rows,
        )
        report["storage"] = _storage_report(
            streaming=False, finalized=True, cleanup_complete=True,
        )
        return report

    if spool_root is not None:
        root_path = Path(spool_root).expanduser().resolve()
        _require(
            not root_path.exists() or root_path.is_dir(),
            "caller-owned spool_root is not a directory",
        )
        root_path.mkdir(parents=True, exist_ok=True)
        paths = {
            name: str(root_path / filename)
            for name, filename in STREAMING_STAGE_FILENAMES.items()
        }
        if reuse_finalized_downstream:
            required = tuple(
                stage for stage in (
                    "schedule", "presentations", "replay", "analysis",
                )
                if not Path(paths[stage]).is_file()
                or Path(paths[stage]).stat().st_size == 0
            )
            _require(
                not required,
                "finalized downstream reuse lacks stages: "
                + ",".join(required),
            )
            _require(
                all(_finalized_spool(paths[stage], stage) for stage in (
                    "schedule", "presentations", "replay", "analysis",
                )),
                "finalized downstream reuse found an incomplete upstream spool",
            )
            checker_path = Path(paths["checker"])
            _require(
                not checker_path.exists() or checker_path.stat().st_size == 0,
                "finalized downstream reuse requires a fresh checker spool",
            )
        elif resume:
            presentation_path = Path(paths["presentations"])
            _require(
                presentation_path.is_file()
                and presentation_path.stat().st_size > 0,
                "resume requires an existing nonempty presentation spool",
            )
            # Composition has a durable recovery protocol.  Later stages do
            # not yet have one, so accepting their partial files would make a
            # nominal resume silently destructive or scientifically unclear.
            blocked = tuple(
                stage for stage in ("replay", "analysis", "checker")
                if Path(paths[stage]).exists()
                and Path(paths[stage]).stat().st_size > 0
            )
            _require(
                not blocked,
                "resume requires fresh downstream spools; found "
                + ",".join(blocked),
            )
        else:
            occupied = tuple(
                stage for stage, path in paths.items()
                if Path(path).exists() and Path(path).stat().st_size > 0
            )
            _require(
                not occupied,
                "fresh caller-owned campaign refuses occupied stage spools: "
                + ",".join(occupied),
            )
        report = _run_campaign_scoped(
            dependencies=dependencies, include_rows=include_rows,
            spool_paths=paths, resume_composition=resume,
            recover_uncheckpointed=recover_uncheckpointed,
            reuse_finalized_downstream=reuse_finalized_downstream,
        )
        finalized = all(
            _finalized_spool(path, stage) for stage, path in paths.items()
        )
        _require(finalized, "one caller-owned campaign spool was not finalized")
        protocols = _identity_protocols(report)
        report["storage"] = _storage_report(
            streaming=True, finalized=True, cleanup_complete=False,
            identity_protocols=protocols, coordinator_owned=False,
            artifacts_retained=True,
        )
        return report

    root_path: Path | None = None
    finalized = False
    protocols: dict[str, str] = {}
    with TemporaryDirectory(prefix="plan27-campaign-") as root:
        root_path = Path(root)
        paths = {
            name: str(root_path / filename)
            for name, filename in STREAMING_STAGE_FILENAMES.items()
        }
        report = _run_campaign_scoped(
            dependencies=dependencies, include_rows=include_rows,
            spool_paths=paths,
        )
        finalized = all(
            _finalized_spool(path, stage) for stage, path in paths.items()
        )
        _require(finalized, "one streaming campaign spool was not finalized")
        protocols = _identity_protocols(report)
    cleanup_complete = root_path is not None and not root_path.exists()
    _require(cleanup_complete, "coordinator-owned campaign spool was not removed")
    report["storage"] = _storage_report(
        streaming=True, finalized=finalized,
        cleanup_complete=cleanup_complete, identity_protocols=protocols,
    )
    return report


def status_report() -> dict[str, object]:
    return run_campaign(include_rows=False, streaming=True)


def check_report() -> dict[str, object]:
    return dict(status_report()["independent_check"])


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command", nargs="?", choices=("manifest", "status", "check"),
        default="manifest",
    )
    parser.add_argument("--include-rows", action="store_true")
    parser.add_argument(
        "--spool-root",
        help="retain all streaming stage databases in this caller-owned root",
    )
    parser.add_argument(
        "--resume", action="store_true",
        help="resume the durable composition spool in --spool-root",
    )
    parser.add_argument(
        "--recover-uncheckpointed", action="store_true",
        help="validate and compact a legacy v1 composition spool before resume",
    )
    parser.add_argument(
        "--reuse-finalized-downstream", action="store_true",
        help="reuse finalized upstream atlases and run one fresh checker",
    )
    return parser


def main() -> None:
    arguments = _parser().parse_args()
    if arguments.command == "manifest":
        _require(
            arguments.spool_root is None and not arguments.resume
            and not arguments.recover_uncheckpointed
            and not arguments.reuse_finalized_downstream,
            "manifest does not run or resume a campaign",
        )
        report = manifest_report()
    else:
        campaign = run_campaign(
            include_rows=arguments.include_rows, streaming=True,
            spool_root=arguments.spool_root, resume=arguments.resume,
            recover_uncheckpointed=arguments.recover_uncheckpointed,
            reuse_finalized_downstream=(
                arguments.reuse_finalized_downstream
            ),
        )
        report = (
            dict(campaign["independent_check"])
            if arguments.command == "check" else campaign
        )
    print(json.dumps(report, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
