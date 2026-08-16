#!/usr/bin/env python3
"""Coordinator for Plan 24's chart-first and atomic suffix campaign."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations
import json
from types import SimpleNamespace
from typing import Callable, Mapping, Sequence

from plan24_fixture_data import (
    EXPECTED_ABSTRACT_MODE_COUNT,
    EXPECTED_ALGEBRAIC_ONLY_INVERSE_CONTROL_COUNT,
    EXPECTED_ARM_COUNT,
    EXPECTED_ATOMIC_SLOT_COUNT,
    EXPECTED_ATOMIC_TRIAL_COUNT,
    EXPECTED_BLOCKED_ADAPTATION_COUNT,
    EXPECTED_CHART_COUNT,
    EXPECTED_COCYCLE_COUNT,
    EXPECTED_COORDINATE_APPLICABLE_INVERSE_CONTROL_COUNT,
    EXPECTED_DIRECT_TRIAL_COUNT,
    EXPECTED_EXECUTABLE_ADAPTATION_COUNT,
    EXPECTED_EXPANDED_INVERSE_CONTROL_COUNT,
    EXPECTED_INVERSE_FAILURE_COUNT,
    EXPECTED_INVERSE_ATOMIC_SLOT_COUNT,
    EXPECTED_LEGACY_INVERSE_REGRESSION_COUNT,
    EXPECTED_NONINVERSE_FAILURE_COUNT,
    EXPECTED_NONINVERSE_CONSUMER_COUNT,
    EXPECTED_ORDERED_TRACE_COUNT,
    EXPECTED_ORIENTED_ADAPTATION_COUNT,
    EXPECTED_PAIR_ARM_COMPARISON_CELL_COUNT,
    EXPECTED_PAIR_COUNT,
    EXPECTED_PLAN22_CONTEXT_FOUNDATION_ID,
    EXPECTED_PLAN22_INTERFACE_ATLAS_ID,
    EXPECTED_PLAN23_CONTRACT_ATLAS_ID,
    EXPECTED_PLAN23_CUT_ATLAS_ID,
    EXPECTED_PLAN23_INGRESS_ATLAS_ID,
    EXPECTED_SEQUENTIAL_TRIAL_COUNT,
    EXPECTED_SERVICE_COUNT,
    EXPECTED_SERVICE_SEAM_COUNT,
    EXPECTED_STAR_EDGE_COUNT,
    EXPECTED_SURVIVING_COOUTPUT_OCCURRENCE_COUNT,
    EXPECTED_RAW_SERVICE_OBJECT_COUNT,
    EXPECTED_SETUP_SHA256,
    INVERSE_R1_CONSUMER_OPERATION_ID,
    MAX_INHERITED_SERVICES_PER_ROUTE,
    MAX_PEAK_WEIGHT,
    MAX_SERIALIZED_OUTPUT_BYTES,
    MAX_SERVICE_JOIN_ATTEMPTS,
    REPAIR_DIRECTION_ID,
    SOURCE_FUTURE_ID,
)
from plan24_records import (
    PLAN24_SCHEMA_VERSION, AtomicVariantManifest, StaticExperimentManifest,
)
from u3_branch import stable_digest


APOLY_COMMAND = (
    "/home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly "
    "python -B -m unittest -v test_plan24_apoly.py"
)


class Plan24CoordinatorError(ValueError):
    """A frozen population, replay, cursor, or steering predicate changed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan24CoordinatorError(message)


@lru_cache(maxsize=1)
def static_manifest() -> StaticExperimentManifest:
    """Freeze the bounded experiment before importing any producer."""

    return StaticExperimentManifest.create(
        upstream_ids=tuple(sorted((
            ("context_foundation", EXPECTED_PLAN22_CONTEXT_FOUNDATION_ID),
            ("cut_atlas", EXPECTED_PLAN23_CUT_ATLAS_ID),
            ("hole_contract_atlas", EXPECTED_PLAN23_CONTRACT_ATLAS_ID),
            ("ingress_atlas", EXPECTED_PLAN23_INGRESS_ATLAS_ID),
            ("interface_atlas", EXPECTED_PLAN22_INTERFACE_ATLAS_ID),
            ("setup_object", EXPECTED_SETUP_SHA256),
            ("source_future", SOURCE_FUTURE_ID),
        ))),
        structural_counts=tuple(sorted((
            ("abstract_modes", EXPECTED_ABSTRACT_MODE_COUNT),
            ("arms", EXPECTED_ARM_COUNT),
            ("atomic_pair_slots", EXPECTED_ATOMIC_SLOT_COUNT),
            ("atomic_trials", EXPECTED_ATOMIC_TRIAL_COUNT),
            ("blocked_service_adaptations",
             EXPECTED_BLOCKED_ADAPTATION_COUNT),
            ("charts", EXPECTED_CHART_COUNT),
            ("cocycle_identities", EXPECTED_COCYCLE_COUNT),
            ("direct_trials", EXPECTED_DIRECT_TRIAL_COUNT),
            ("executable_service_adaptations",
             EXPECTED_EXECUTABLE_ADAPTATION_COUNT),
            ("expanded_inverse_controls",
             EXPECTED_EXPANDED_INVERSE_CONTROL_COUNT),
            ("inherited_services", EXPECTED_SERVICE_COUNT),
            ("inverse_atomic_slots", EXPECTED_INVERSE_ATOMIC_SLOT_COUNT),
            ("inverse_failures", EXPECTED_INVERSE_FAILURE_COUNT),
            ("legacy_inverse_regressions",
             EXPECTED_LEGACY_INVERSE_REGRESSION_COUNT),
            ("noninverse_failures", EXPECTED_NONINVERSE_FAILURE_COUNT),
            ("noninverse_consumers", EXPECTED_NONINVERSE_CONSUMER_COUNT),
            ("ordered_common_traces", EXPECTED_ORDERED_TRACE_COUNT),
            ("coordinate_applicable_inverse_controls",
             EXPECTED_COORDINATE_APPLICABLE_INVERSE_CONTROL_COUNT),
            ("algebraic_only_inverse_controls",
             EXPECTED_ALGEBRAIC_ONLY_INVERSE_CONTROL_COUNT),
            ("oriented_service_adaptations",
             EXPECTED_ORIENTED_ADAPTATION_COUNT),
            ("pair_arm_comparison_cells",
             EXPECTED_PAIR_ARM_COMPARISON_CELL_COUNT),
            ("pair_cells", EXPECTED_PAIR_COUNT),
            ("raw_service_objects", EXPECTED_RAW_SERVICE_OBJECT_COUNT),
            ("sequential_trials", EXPECTED_SEQUENTIAL_TRIAL_COUNT),
            ("service_seams", EXPECTED_SERVICE_SEAM_COUNT),
            ("star_edges", EXPECTED_STAR_EDGE_COUNT),
            ("surviving_cooutput_occurrences",
             EXPECTED_SURVIVING_COOUTPUT_OCCURRENCE_COUNT),
        ))),
        caps=tuple(sorted((
            ("inherited_services_per_route",
             MAX_INHERITED_SERVICES_PER_ROUTE),
            ("peak_live_frontier", MAX_PEAK_WEIGHT),
            ("serialized_output_bytes", MAX_SERIALIZED_OUTPUT_BYTES),
            ("service_join_attempts_per_invocation",
             MAX_SERVICE_JOIN_ATTEMPTS),
        ))),
        negative_control_ids=tuple(sorted((
            INVERSE_R1_CONSUMER_OPERATION_ID, REPAIR_DIRECTION_ID,
        ))),
    )


def manifest_report() -> dict[str, object]:
    manifest = static_manifest()
    return {
        "kind": "plan24_manifest_report",
        "schema_version": PLAN24_SCHEMA_VERSION,
        "status": "frozen_bounded_scope",
        "manifest": manifest.to_data(),
        "producer_started": False,
        "apoly": {
            "command": APOLY_COMMAND,
            "environment": "A/apoly",
            "neighbor_access": "read_only",
        },
        "excluded": [
            "original_hole_signing",
            "embedded_U2_synthesis",
            "second_inherited_service",
            "service_chain_BFS",
            "weight4_or_second_new_atom_shell",
            "recursive_ambiguity_grammar",
            "unrestricted_chart_parser",
            "rank23_generation_connectivity_confluence_or_optimality",
        ],
    }


def atomic_variant_manifest(composition: object) -> AtomicVariantManifest:
    """Freeze the measured nested variants before any arm lift."""

    slots = tuple(getattr(composition, "pair_slots"))
    _require(len(slots) == EXPECTED_ATOMIC_SLOT_COUNT,
             "atomic manifest received an incomplete slot population")
    return AtomicVariantManifest.create(
        static_manifest_id=static_manifest().manifest_id,
        slot_ids=tuple(sorted(row.slot_id for row in slots)),
        normal_form_ids=tuple(sorted(row.normal_form_id for row in slots)),
        variant_ids=tuple(sorted(
            variant.variant_id for row in slots for variant in row.variants
        )),
    )


def _strict_direct_improvement_ids(direct: object) -> tuple[str, ...]:
    """Compare exact residual counters only within one pair/arm context."""

    grouped: dict[tuple[str, str], list[object]] = defaultdict(list)
    for outcome in tuple(getattr(direct, "outcomes")):
        grouped[(outcome.attempt.pair_id, outcome.attempt.arm_id)].append(
            outcome
        )
    improvements = []
    for rows in grouped.values():
        baseline = tuple(
            row for row in rows if row.attempt.mode == "R_then_X"
        )
        _require(len(baseline) == 1,
                 "one pair/arm context lost its ordered baseline")
        base = baseline[0]
        base_missing = Counter(
            row.term_sha256 for row in base.missing_terms
        )
        base_charges = set(base.context_obstruction_charges)
        for candidate in rows:
            if candidate is base:
                continue
            if candidate.success and not base.success:
                improvements.append(candidate.outcome_id)
                continue
            if candidate.success or base.success:
                continue
            candidate_missing = Counter(
                row.term_sha256 for row in candidate.missing_terms
            )
            candidate_charges = set(
                candidate.context_obstruction_charges
            )
            missing_leq = all(
                count <= base_missing[witness]
                for witness, count in candidate_missing.items()
            )
            charges_leq = candidate_charges <= base_charges
            strict = (
                candidate_missing != base_missing
                or candidate_charges != base_charges
            )
            if missing_leq and charges_leq and strict:
                improvements.append(candidate.outcome_id)
    return tuple(sorted(set(improvements)))


def adapt_direct_measurements(direct: object) -> object:
    """Project complete route evidence into the pure steering API."""

    from u3_plan24_analysis import DirectMeasurements, DirectSuffixSuccess

    outcomes = tuple(getattr(direct, "outcomes"))
    logical_ids = tuple(getattr(direct, "logical_trial_ids"))
    successful: dict[str, list[object]] = defaultdict(list)
    for outcome in outcomes:
        if outcome.success:
            successful[outcome.logical_trial_id].append(outcome)
    rows = []
    for route_id, members in sorted(successful.items()):
        first = members[0]
        _require(
            all(row.attempt.pair_id == first.attempt.pair_id
                and row.attempt.arm_id == first.attempt.arm_id
                and row.attempt.mode == first.attempt.mode
                for row in members),
            "one direct success route merged pair, arm, or mode",
        )
        rows.append(DirectSuffixSuccess.create(
            route_id=route_id, arm_id=first.attempt.arm_id,
            arm_kind=("cooutput" if first.cooutput_fates else "clean"),
            mode=first.attempt.mode,
            successful_variant_ids=tuple(
                row.atomic_variant_id for row in members
                if row.atomic_variant_id is not None
            ),
        ))
    atomic_outcomes = tuple(
        row for row in outcomes if row.attempt.mode == "atomic"
    )
    atomic_trials = {
        row.logical_trial_id for row in atomic_outcomes
    }
    _require(
        len(logical_ids) == EXPECTED_DIRECT_TRIAL_COUNT
        and len(atomic_trials) == EXPECTED_ATOMIC_TRIAL_COUNT
        and all(row.atomic_variant_id is not None for row in atomic_outcomes),
        "direct steering adaptation lost an atomic trial or variant",
    )
    return DirectMeasurements.create(
        completed_trial_count=len(logical_ids),
        atomic_variant_replay_complete=True,
        successes=rows,
        strict_improvement_ids=_strict_direct_improvement_ids(direct),
    )


def compatible_interface_maps(direct: object) -> tuple[object, ...]:
    """Admit comparisons only when a literal identity map validates."""

    from u3_plan24_residuals import (
        Plan24ResidualError, identity_interface_map,
    )

    operational = set(getattr(direct, "operational_residual_ids"))
    interfaces = tuple(
        row for row in tuple(getattr(direct, "interfaces"))
        if row.residual_id in operational
    )
    rows = []
    for left, right in combinations(interfaces, 2):
        try:
            rows.append(identity_interface_map(left, right))
        except Plan24ResidualError:
            continue
    return tuple(sorted(rows, key=lambda row: row.map_id))


_PROVIDER_FAILURE_BY_JOIN_STATUS = {
    "endpoint_absent": "source_missing",
    "multiplicity_short": "source_missing",
    "source_prerequisite_absent": "source_missing",
    "protected_context_conflict": "protected_context_blocked",
    "owner_resource_mismatch": "protected_context_blocked",
    "column_collision": "collision",
    "circular_dependency": "later_pair_failure",
    "extra_output_obstruction": "extra_output_obstruction",
    "suffix_replay_failure": "later_pair_failure",
    "repair_replay_failure": "repair_failure",
}


def _dominator_bindings(direct: object) -> dict[str, tuple[str, ...]]:
    """Retain every operational witness for a deliberately skipped row."""

    result: dict[str, tuple[str, ...]] = {}
    for cell in tuple(getattr(direct, "operational_antichain")):
        witnesses = tuple(sorted(cell.residual_ids))
        for residual_id in cell.dominated_residual_ids:
            result[residual_id] = witnesses
    return result


def provider_dispositions(
    direct: object, foundation: object, *,
    direct_success: bool, schedule: object | None = None,
    execution: object | None = None,
) -> dict[str, dict[str, object]]:
    """Classify provider state without drawing conclusions from skipped work."""

    from u3_plan24_ingress import endpoint_candidates

    operational = set(getattr(direct, "operational_residual_ids"))
    dominators = _dominator_bindings(direct)
    joins_by_residual: dict[str, list[object]] = defaultdict(list)
    if schedule is not None and execution is not None:
        for join in execution.joins:
            descriptor = schedule.descriptor_at(join.schedule_ordinal)
            joins_by_residual[str(descriptor["residual_id"])].append(join)

    result: dict[str, dict[str, object]] = {}
    for residual in tuple(getattr(direct, "residuals")):
        residual_id = residual.residual_id
        base = {
            "provider_route_ids": (),
            "provider_first_failures": (),
            "dominating_residual_id": None,
            "dominating_residual_ids": (),
        }
        if not residual.missing_terms:
            result[residual_id] = {
                **base,
                "provider_readiness": "not_queried_zero_witness",
            }
            continue
        if direct_success:
            result[residual_id] = {
                **base,
                "provider_readiness": "not_queried_direct_success",
            }
            continue
        if residual_id not in operational:
            witnesses = dominators.get(residual_id, ())
            _require(bool(witnesses),
                     "a nonoperational residual has no strict dominator")
            # The checker schema asks for one proof witness.  The report also
            # retains the complete equal-minimum family, so this binding does
            # not choose or discard a scientific representative.
            result[residual_id] = {
                **base,
                "provider_readiness": "not_queried_dominated",
                "dominating_residual_id": witnesses[0],
                "dominating_residual_ids": witnesses,
            }
            continue
        if execution is None or not execution.complete:
            result[residual_id] = {
                **base, "provider_readiness": "pending_cursor",
            }
            continue

        matches, _census = endpoint_candidates(
            residual, foundation.endpoint_index,
        )
        if not matches:
            result[residual_id] = {
                **base, "provider_readiness": "no_provider",
            }
            continue
        joins = tuple(sorted(
            joins_by_residual.get(residual_id, ()),
            key=lambda row: row.schedule_ordinal,
        ))
        _require(joins,
                 "a covered operational residual has no executed route")
        failed = tuple(row for row in joins
                       if row.status != "conditional_suffix")
        failures = tuple(sorted({
            _PROVIDER_FAILURE_BY_JOIN_STATUS[row.status] for row in failed
        }))
        result[residual_id] = {
            **base,
            "provider_readiness": (
                "source_ready" if any(row.after_state_id is not None
                                      for row in joins)
                else "context_blocked"
            ),
            "provider_route_ids": tuple(sorted(
                row.join_id for row in joins
            )),
            "provider_first_failures": failures,
        }
    return dict(sorted(result.items()))


def adapt_service_measurements(
    execution: object | None, schedule: object | None = None,
) -> object:
    from u3_plan24_analysis import ServiceMeasurements

    if execution is None:
        return ServiceMeasurements.skipped()
    _require(schedule is not None,
             "service measurement needs its exact ordinal schedule")
    return _service_measurements(schedule, execution)


def _service_measurements(schedule: object, execution: object) -> object:
    from u3_plan24_analysis import ServiceMeasurements, ServiceSuffixSuccess

    rows = []
    for join in execution.joins:
        if join.status != "conditional_suffix":
            continue
        descriptor = schedule.descriptor_at(join.schedule_ordinal)
        rows.append(ServiceSuffixSuccess(
            join.join_id, str(descriptor["residual_id"]), join.service_id,
        ))
    return ServiceMeasurements.create(
        schedule_complete=execution.complete,
        positive_residual_replay_complete=execution.complete,
        cursor_id=(None if execution.cursor is None
                   else execution.cursor.cursor_id),
        successes=rows,
    )


def adapt_frontier_measurements(
    frontier: object, direct: object, composition: object,
    providers: Mapping[str, Mapping[str, object]],
) -> tuple[object, ...]:
    """Bind measured provider ties to the pure analysis frontier records."""

    from u3_plan24_analysis import FrontierMeasurement

    residuals = {row.residual_id: row
                 for row in tuple(getattr(direct, "residuals"))}
    slots = {row.pair_id: row
             for row in tuple(getattr(composition, "pair_slots"))}
    rows = []
    for frontier_row in tuple(getattr(frontier, "rows")):
        residual = residuals[frontier_row.residual_id]
        provider = providers[residual.residual_id]
        rows.append(FrontierMeasurement.create(
            residual_id=residual.residual_id,
            missing_count=len(residual.missing_terms),
            context_obstruction_charges=(
                residual.context_obstruction_charges
            ),
            provider_readiness=str(provider["provider_readiness"]),
            provider_route_ids=tuple(provider["provider_route_ids"]),
            provider_first_failures=tuple(
                provider["provider_first_failures"]
            ),
            nontrivial_atomic_interface=(
                residual.mode == "atomic"
                and bool(slots[residual.pair_id].external_required_terms)
            ),
        ))
    return tuple(sorted(rows, key=lambda row: row.residual_id))


def environment_binding_id(snapshot: Mapping[str, object]) -> str:
    """Bind only immutable setup/package inputs, never neighbor dirtiness."""

    return stable_digest({
        "schema": "plan24_read_only_environment_binding_v1",
        "setup_sha256": snapshot["setup_sha256"],
        "worktree_setup_sha256": snapshot["worktree_setup_sha256"],
        "apoly_explicit_sha256": snapshot["apoly_explicit_sha256"],
        "access_mode": snapshot["access_mode"],
    })


@dataclass(frozen=True, slots=True)
class CampaignDependencies:
    """Injectable orchestration surface used by bounded coordinator tests."""

    snapshot_environment: Callable[[], dict[str, object]]
    compare_environment: Callable[
        [dict[str, object], dict[str, object]], dict[str, object]
    ]
    compile_interface: Callable[[], object]
    compile_composition: Callable[[object], object]
    freeze_atomic_manifest: Callable[[object], object]
    compile_direct: Callable[[object], object]
    compile_diagnostics: Callable[[object], object]
    compile_ingress: Callable[[], object]
    adapt_direct: Callable[[object], object]
    compile_service_contexts: Callable[[object, object, object], object]
    compile_schedule: Callable[..., object]
    bind_replay: Callable[[object], object]
    execute_schedule: Callable[..., object]
    compile_maps: Callable[[object], tuple[object, ...]]
    compile_frontier: Callable[..., object]
    build_evidence: Callable[..., dict[str, object]]


def default_campaign_dependencies() -> CampaignDependencies:
    """Load producers lazily, after the static manifest has been frozen."""

    from plan24_environment import (
        compare_environment_snapshots, environment_snapshot,
    )
    from u3_plan24_composition import compile_composition_atlas
    from u3_plan24_evidence import independent_evidence
    from u3_plan24_diagnostics import compile_diagnostic_atlas
    from u3_plan24_ingress import (
        compile_ingress_foundation, compile_service_schedule,
        execute_service_schedule,
    )
    from u3_plan24_interfaces import compile_suffix_interface_atlas
    from u3_plan24_residuals import (
        compile_live_direct_residual_atlas, compile_scientific_frontier,
    )
    from u3_plan24_service_lift import (
        bind_service_replay, compile_service_context_atlas,
    )

    return CampaignDependencies(
        environment_snapshot, compare_environment_snapshots,
        compile_suffix_interface_atlas, compile_composition_atlas,
        atomic_variant_manifest, compile_live_direct_residual_atlas,
        compile_diagnostic_atlas,
        compile_ingress_foundation, adapt_direct_measurements,
        compile_service_context_atlas, compile_service_schedule,
        bind_service_replay, execute_service_schedule,
        compatible_interface_maps, compile_scientific_frontier,
        independent_evidence,
    )


def _data(value: object, *, include_rows: bool = False) -> dict[str, object]:
    method = getattr(value, "to_data", None)
    if not callable(method):
        return {"type": type(value).__name__}
    try:
        return method(include_rows=include_rows)
    except TypeError:
        return method()


def _measurement_data(
    direct: object, service: object, frontier: Sequence[object],
) -> dict[str, object]:
    return {
        "direct": {
            "completed_trial_count": direct.completed_trial_count,
            "atomic_variant_replay_complete": (
                direct.atomic_variant_replay_complete
            ),
            "successes": [row.to_data() for row in direct.successes],
            "strict_improvement_ids": list(direct.strict_improvement_ids),
        },
        "service": {
            "phase_run": service.phase_run,
            "schedule_complete": service.schedule_complete,
            "positive_residual_replay_complete": (
                service.positive_residual_replay_complete
            ),
            "cursor_id": service.cursor_id,
            "successes": [row.to_data() for row in service.successes],
        },
        "scientific_frontier": [row.to_data() for row in frontier],
    }


def measured_report_extract(
    producer: Mapping[str, object],
    checked: Mapping[str, object] | None = None,
) -> dict[str, object]:
    """Compact one already-measured campaign without running it again.

    The adapter retains every scientific tie and every successful literal
    trace.  It aggregates only display histograms; the independent checker,
    not this report helper, remains responsible for validation.
    """

    def mapping(value: object, label: str) -> Mapping[str, object]:
        _require(isinstance(value, Mapping), f"{label} is not a mapping")
        return value

    def rows(value: object, label: str) -> tuple[Mapping[str, object], ...]:
        _require(type(value) in {tuple, list}, f"{label} is not an array")
        result = tuple(mapping(row, label) for row in value)
        return result

    def histogram(
        values: Sequence[Mapping[str, object]], *coordinates: str,
    ) -> list[dict[str, object]]:
        counter = Counter(tuple(row.get(key) for key in coordinates)
                          for row in values)
        return [
            {"coordinates": list(key), "count": count}
            for key, count in sorted(
                counter.items(), key=lambda item: tuple(
                    "" if value is None else str(value)
                    for value in item[0]
                ),
            )
        ]

    _require(
        producer.get("kind") == "plan24_steering_report",
        "measured report extractor needs a completed Plan-24 producer report",
    )
    evidence = mapping(
        producer.get("independent_evidence"), "independent evidence",
    )
    handoff = mapping(evidence.get("raw_handoff"), "raw handoff")
    inherited = mapping(
        evidence.get("inherited_contract_rows"), "inherited contracts",
    )
    algebra = mapping(evidence.get("raw_direct_algebra"), "direct algebra")
    service_inventory = mapping(
        evidence.get("raw_service_quotient"), "service inventory",
    )
    inverse = mapping(evidence.get("inverse_controls"), "inverse controls")
    diagnostics = mapping(evidence.get("diagnostics"), "diagnostics")
    direct = mapping(evidence.get("direct"), "direct evidence")
    residual = mapping(evidence.get("residual"), "residual evidence")
    schedule_value = evidence.get("schedule")
    schedule = (
        None if schedule_value is None
        else mapping(schedule_value, "schedule evidence")
    )
    measurements = mapping(producer.get("measurements"), "measurements")
    decision = mapping(producer.get("decision"), "decision")

    direct_outcomes = rows(direct.get("outcomes"), "direct outcomes")
    fate_rows = []
    for outcome in direct_outcomes:
        for fate in rows(outcome.get("cooutput_fates"), "cooutput fates"):
            roles = fate.get("stage_roles")
            _require(type(roles) in {tuple, list},
                     "cooutput fate roles are not an array")
            for role in roles:
                fate_rows.append({
                    "mode": outcome.get("mode"),
                    "terminal_disposition": fate.get(
                        "terminal_disposition"
                    ),
                    "stage_role": role,
                })
    direct_successes = tuple(
        row for row in direct_outcomes
        if row.get("status") == "conditional_suffix"
    )

    residual_rows = rows(residual.get("rows"), "residual rows")
    frontier_ids_value = residual.get("scientific_frontier_ids")
    _require(type(frontier_ids_value) in {tuple, list},
             "scientific frontier IDs are not an array")
    frontier_ids = tuple(str(row) for row in frontier_ids_value)
    residual_by_id = {str(row.get("residual_id")): row
                      for row in residual_rows}
    _require(set(frontier_ids) <= set(residual_by_id),
             "scientific frontier references an absent residual")
    frontier_rows = [residual_by_id[row] for row in frontier_ids]

    entrance_equations = [{
        key: entrance.get(key) for key in (
            "cut_id", "operation_id", "required_terms", "produced_terms",
            "source_present", "missing_witness", "a_plus_witness",
            "visible_cooutput_terms", "provenance_ids",
        )
    } for entrance in rows(handoff.get("entrances"), "entrance rows")]
    prefix_admissibilities = [dict(row) for row in rows(
        handoff.get("prefix_admissibilities"),
        "prefix admissibility rows",
    )]
    expansion_equation = {
        key: mapping(
            handoff.get("expansion_equation"), "expansion equation",
        ).get(key)
        for key in (
            "operation_id", "required_terms", "produced_terms",
            "provenance_ids",
        )
    }
    consumer_equations = [dict(row) for row in rows(
        handoff.get("consumer_equations"), "consumer equations",
    )]
    inverse_equation = dict(mapping(
        handoff.get("inverse_equation"), "inverse equation",
    ))
    chart_equations = [dict(row) for row in rows(
        handoff.get("chart_equations"), "chart equations",
    )]
    pair_equations = [{
        key: pair.get(key) for key in (
            "pair_id", "consumer_operation_id", "chart_operation_id",
            "raw_required_class_counts", "raw_produced_class_counts",
            "required_class_counts", "produced_class_counts",
            "canceled_class_counts", "literal_cancellation_matching_count",
            "variants",
        )
    } for pair in rows(direct.get("pairs"), "direct pair rows")]

    schedule_extract = None
    if schedule is not None:
        candidate_rows = rows(
            schedule.get("candidate_sets"), "schedule candidate sets",
        )
        causal_rows = rows(
            schedule.get("causal_seams"), "schedule causal seams",
        )
        join_rows = rows(schedule.get("join_results"), "schedule joins")
        run_rows = rows(schedule.get("result_runs"), "schedule result runs")
        schedule_extract = {
            "manifest": schedule.get("manifest"),
            "counts": schedule.get("counts"),
            "complete": schedule.get("complete"),
            "cursor": schedule.get("cursor"),
            "candidate_census": list(candidate_rows),
            "result_runs": list(run_rows),
            "causal_seams": list(causal_rows),
            "causal_seam_histogram": histogram(
                causal_rows, "mode", "seam", "reachability",
                "failure_reason",
            ),
            "join_status_histogram": histogram(
                join_rows, "seam", "status", "reason",
            ),
            "successful_join_traces": [
                row for row in join_rows
                if row.get("status") == "conditional_suffix"
            ],
            "digest": schedule.get("digest"),
        }

    direct_measurements = mapping(
        measurements.get("direct"), "direct measurements",
    )
    service_measurements = mapping(
        measurements.get("service"), "service measurements",
    )
    result = {
        "schema": "plan24_measured_report_extract_v1",
        "status": producer.get("status"),
        "populations": {
            "raw_handoff": {
                key: handoff.get(key) for key in (
                    "raw_A_producer_count", "entrance_count",
                    "cooutput_count_histogram", "pair_count",
                    "abstract_mode_count", "direct_arm_trial_count",
                    "mode_expanded_inverse_control_count",
                    "prefix_admissibility_count",
                    "admissible_prefix_count", "blocked_prefix_count",
                    "prefix_admissibility_digest",
                )
            },
            "inherited_contracts": inherited.get("counts"),
            "direct_algebra": {
                key: algebra.get(key) for key in (
                    "atomic_pair_count",
                    "literal_cancellation_matching_count",
                    "ordered_mode_count", "atomic_mode_count",
                    "abstract_mode_count", "sequential_direct_trial_count",
                    "atomic_direct_trial_count", "direct_logical_trial_count",
                    "mode_expanded_inverse_control_count",
                )
            },
            "service_inventory": {
                key: service_inventory.get(key) for key in (
                    "raw_source_count", "oriented_adaptation_count",
                    "coordinate_executable_adaptation_count",
                    "coordinate_blocked_adaptation_count", "service_count",
                    "raw_shape_histogram", "reduced_shape_histogram",
                )
            },
            "inverse_controls": inverse.get("counts"),
            "diagnostics": diagnostics.get("counts"),
            "direct": direct.get("counts"),
            "residual": residual.get("counts"),
        },
        "equation_ledger": {
            "entrances": entrance_equations,
            "prefix_admissibilities": prefix_admissibilities,
            "fixed_A_expansion": expansion_equation,
            "consumers": consumer_equations,
            "inverse_control": inverse_equation,
            "charts": chart_equations,
            "repair": {
                "operation_id": handoff.get("repair_operation_id"),
                "required_terms": handoff.get("repair_required_terms"),
                "produced_terms": handoff.get("repair_produced_terms"),
            },
            "atomic_pairs": pair_equations,
            "successful_direct_traces": list(direct_successes),
            "successful_service_traces": (
                [] if schedule_extract is None else
                schedule_extract["successful_join_traces"]
            ),
        },
        "direct_science": {
            "prefix_admissibility_histogram": histogram(
                direct_outcomes, "prefix_admissibility_status",
                "prefix_admissibility_reason",
            ),
            "status_histogram": histogram(
                direct_outcomes, "mode", "status",
            ),
            "first_failure_histogram": histogram(
                direct_outcomes, "mode", "failing_stage", "failure_reason",
            ),
            "frontier_peak_histogram": histogram(
                direct_outcomes, "frontier_peak",
            ),
            "cooutput_fate_histogram": histogram(
                fate_rows, "mode", "stage_role", "terminal_disposition",
            ),
            "success_ties": direct_measurements.get("successes"),
            "strict_improvement_ids": direct_measurements.get(
                "strict_improvement_ids"
            ),
        },
        "residual_science": {
            "provider_readiness_histogram": histogram(
                residual_rows, "provider_readiness",
            ),
            "first_failure_histogram": histogram(
                residual_rows, "mode", "failing_stage", "failure_reason",
            ),
            "scientific_frontier": frontier_rows,
            "strict_improvement_ids": residual.get(
                "strict_improvement_ids"
            ),
            "interface_maps": residual.get("interface_maps"),
        },
        "service_science": schedule_extract,
        "service_success_ties": service_measurements.get("successes"),
        "decision": dict(decision),
        "identities": {
            "static_manifest_id": mapping(
                producer.get("static_manifest"), "static manifest",
            ).get("manifest_id"),
            "atomic_variant_manifest_id": mapping(
                producer.get("atomic_variant_manifest"),
                "atomic variant manifest",
            ).get("manifest_id"),
            "handoff_id": handoff.get("handoff_id"),
            "service_quotient_id": service_inventory.get("quotient_id"),
            "evidence_sha256": evidence.get("evidence_sha256"),
            "producer_report_sha256": producer.get("report_sha256"),
            "independent_acceptance_sha256": None,
            "checked_report_sha256": None,
        },
        "environment": {
            "before": producer.get("environment_before"),
            "after": producer.get("environment_after"),
            "comparison": producer.get("environment_comparison"),
            "neighbor_repository_writes": producer.get(
                "neighbor_repository_writes"
            ),
            "install_or_upgrade_performed": producer.get(
                "environment_install_or_upgrade_performed"
            ),
        },
    }
    if checked is not None:
        independent = mapping(checked.get("independent"),
                              "checked independent report")
        _require(
            checked.get("producer_report_sha256")
            == producer.get("report_sha256"),
            "checked report belongs to another producer campaign",
        )
        identities = result["identities"]
        assert isinstance(identities, dict)
        identities["independent_acceptance_sha256"] = independent.get(
            "acceptance_sha256"
        )
        identities["checked_report_sha256"] = checked.get("check_sha256")
    result["extract_sha256"] = stable_digest(result)
    return result


def run_campaign(
    *, dependencies: CampaignDependencies | None = None,
    prior_joins: Sequence[object] = (),
    prior_join_traces: Sequence[object] = (),
    resume_cursor: object | None = None,
) -> dict[str, object]:
    """Run the measured phases, preserving every tied route and result run."""

    if len(tuple(prior_joins)) != len(tuple(prior_join_traces)):
        raise Plan24CoordinatorError(
            "resumed campaign requires one retained trace per prior join"
        )
    deps = default_campaign_dependencies() if dependencies is None else dependencies
    manifest = static_manifest()
    before = deps.snapshot_environment()
    try:
        interface = deps.compile_interface()
        composition = deps.compile_composition(interface)
        atomic_manifest = deps.freeze_atomic_manifest(composition)
        direct = deps.compile_direct(composition)
        diagnostics = deps.compile_diagnostics(composition)
        # The complete service quotient is a Phase-0 input even when a direct
        # suffix succeeds and service execution is therefore skipped.
        ingress = deps.compile_ingress()
        direct_measurements = deps.adapt_direct(direct)

        service_atlas = None
        schedule = None
        execution = None
        scientific_execution = None
        maps: tuple[object, ...] = ()
        frontier = None
        frontier_measurements: tuple[object, ...] = ()
        if direct_measurements.successes:
            if prior_joins or prior_join_traces or resume_cursor is not None:
                raise Plan24CoordinatorError(
                    "service resume state is unreachable after direct closure"
                )
            service_measurements = adapt_service_measurements(None)
        else:
            service_atlas = deps.compile_service_contexts(
                direct, composition, interface,
            )
            residual_by_id = {
                row.residual_id: row for row in direct.residuals
            }
            scheduled_residuals = tuple(
                residual_by_id[row]
                for row in service_atlas.operational_positive_residual_ids
            )
            schedule = deps.compile_schedule(
                residuals=scheduled_residuals,
                seam_contexts=service_atlas.contexts,
                foundation=ingress,
                static_manifest_id=manifest.manifest_id,
                atomic_variant_manifest_id=atomic_manifest.manifest_id,
                residual_atlas_id=direct.atlas_id,
            )
            from u3_plan24_ingress import ExecutionBindings

            bindings = ExecutionBindings(
                str(interface.cut_atlas_id), str(interface.contract_atlas_id),
                environment_binding_id(before),
            )
            execution = deps.execute_schedule(
                schedule, bindings=bindings,
                replay=deps.bind_replay(service_atlas),
                prior_joins=prior_joins,
                prior_join_traces=prior_join_traces,
                resume_cursor=resume_cursor,
                maximum_attempts=MAX_SERVICE_JOIN_ATTEMPTS,
                maximum_output_bytes=MAX_SERIALIZED_OUTPUT_BYTES,
            )
            combined_joins = tuple(prior_joins) + tuple(execution.joins)
            chunk_traces = getattr(execution, "join_traces", None)
            combined_traces = (
                () if chunk_traces is None else
                tuple(prior_join_traces) + tuple(chunk_traces)
            )
            if chunk_traces is not None \
                    and len(combined_joins) != len(combined_traces):
                raise Plan24CoordinatorError(
                    "resumed science requires one retained trace per join"
                )
            scientific_execution = SimpleNamespace(
                joins=combined_joins, join_traces=combined_traces,
                cursor=execution.cursor, complete=execution.complete,
                next_ordinal=getattr(
                    execution, "next_ordinal", len(combined_joins),
                ),
                invocation_start_ordinal=(
                    getattr(execution, "invocation_start_ordinal", 0)
                ),
                processed_prefix_digest=getattr(
                    execution, "processed_prefix_digest", None,
                ),
                retained_result_ids=getattr(
                    execution, "retained_result_ids", (),
                ),
                retained_residual_ids=getattr(
                    execution, "retained_residual_ids", (),
                ),
            )
            service_measurements = _service_measurements(
                schedule, scientific_execution,
            )

        providers = provider_dispositions(
            direct, ingress,
            direct_success=bool(direct_measurements.successes),
            schedule=schedule, execution=scientific_execution,
        )
        # Success and cursor branches intentionally suppress negative
        # science.  Only a complete unsuccessful service prefix can rank
        # readiness and form the cross-context frontier.
        if (execution is not None and execution.complete
                and not service_measurements.successes):
            maps = deps.compile_maps(direct)
            readiness = {
                residual_id: str(row["provider_readiness"])
                for residual_id, row in providers.items()
                if residual_id in set(direct.operational_residual_ids)
                and any(residual.residual_id == residual_id
                        and residual.missing_terms
                        for residual in direct.residuals)
            }
            frontier = deps.compile_frontier(
                direct, maps, provider_readiness=readiness,
            )
            frontier_measurements = adapt_frontier_measurements(
                frontier, direct, composition, providers,
            )

        from u3_plan24_analysis import (
            SteeringMeasurements, analysis_report,
        )
        measurements = SteeringMeasurements.create(
            direct=direct_measurements, service=service_measurements,
            scientific_frontier=frontier_measurements,
        )
        decision = analysis_report(measurements)
        evidence = deps.build_evidence(
            interface=interface, composition=composition, direct=direct,
            diagnostics=diagnostics,
            ingress_foundation=ingress, provider_rows=providers,
            interface_maps=maps, scientific_frontier=frontier,
            service_atlas=service_atlas, schedule=schedule,
            execution=scientific_execution,
            decision_code=decision["decision"],
        )
        core = {
            "kind": "plan24_steering_report",
            "schema_version": PLAN24_SCHEMA_VERSION,
            "status": (
                "cursored" if execution is not None
                and execution.cursor is not None else "complete"
            ),
            "static_manifest": manifest.to_data(),
            "atomic_variant_manifest": atomic_manifest.to_data(),
            "artifacts": {
                "interface": _data(interface),
                "composition": _data(composition),
                "inverse_controls": {
                    "schema": evidence["inverse_controls"]["schema"],
                    "counts": evidence["inverse_controls"]["counts"],
                    "digest": evidence["inverse_controls"]["digest"],
                },
                "direct_residual": _data(direct),
                "diagnostics": _data(diagnostics),
                "ingress_foundation_id": ingress.foundation_id,
                "service_context": (
                    None if service_atlas is None else _data(service_atlas)
                ),
                "service_schedule": (
                    None if schedule is None
                    else schedule.manifest.to_data()
                ),
                "service_execution_result_id": (
                    None if execution is None else execution.result_id
                ),
                "scientific_frontier": (
                    None if frontier is None else _data(frontier)
                ),
            },
            "provider_dispositions": {
                key: {
                    name: list(value) if isinstance(value, tuple) else value
                    for name, value in row.items()
                } for key, row in providers.items()
            },
            "interface_map_ids": [row.map_id for row in maps],
            "measurements": _measurement_data(
                direct_measurements, service_measurements,
                frontier_measurements,
            ),
            "decision": decision,
            "independent_evidence": evidence,
            "neighbor_repository_writes": False,
            "environment_install_or_upgrade_performed": False,
        }
    finally:
        after = deps.snapshot_environment()

    comparison = deps.compare_environment(before, after)
    core["environment_before"] = before
    core["environment_after"] = after
    core["environment_comparison"] = comparison
    core["report_sha256"] = stable_digest(core)
    return core


def status_report() -> dict[str, object]:
    if steering_report.cache_info().currsize == 0:
        return {
            "kind": "plan24_status_report", "status": "not_run",
            "static_manifest_id": static_manifest().manifest_id,
            "report_sha256": None, "producer_started": False,
        }
    report = steering_report()
    return {
        "kind": "plan24_status_report", "status": report["status"],
        "static_manifest_id": static_manifest().manifest_id,
        "report_sha256": report["report_sha256"],
        "decision": report["decision"], "producer_started": True,
    }


@lru_cache(maxsize=1)
def steering_report() -> dict[str, object]:
    """Run and cache the complete measured campaign."""

    return run_campaign()


report = steering_report


def check_report() -> dict[str, object]:
    """Ask Environment A to reconstruct and validate producer evidence."""

    from plan24_apoly_check import apoly_report

    checked = apoly_report(steering_report())
    return {
        "kind": "plan24_checked_report",
        "status": "passed",
        "producer_report_sha256": steering_report()["report_sha256"],
        "independent": checked,
        # The checked envelope publishes only the independently reconstructed
        # A--I code.  The producer's richer recommendation remains in the
        # producer report and is not silently promoted to checked evidence.
        "decision": checked["decision"],
        "neighbor_repository_writes": False,
        "environment_install_or_upgrade_performed": False,
        "check_sha256": stable_digest({
            "schema": "plan24_checked_report_v1",
            "producer_report_sha256": steering_report()["report_sha256"],
            "independent_acceptance_sha256": checked["acceptance_sha256"],
            "decision": checked["decision"],
        }),
    }


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command", nargs="?", default="status",
        choices=("manifest", "report", "status", "check"),
    )
    return parser


def main() -> None:
    args = _parser().parse_args()
    value = {
        "manifest": manifest_report,
        "report": steering_report,
        "status": status_report,
        "check": check_report,
    }[args.command]()
    serialized = json.dumps(value, indent=2, sort_keys=True)
    if len(serialized.encode("ascii")) > MAX_SERIALIZED_OUTPUT_BYTES:
        raise Plan24CoordinatorError("serialized Plan-24 output exceeds cap")
    print(serialized)


if __name__ == "__main__":
    main()


__all__ = [
    "APOLY_COMMAND", "CampaignDependencies", "Plan24CoordinatorError",
    "adapt_direct_measurements", "adapt_frontier_measurements",
    "adapt_service_measurements", "atomic_variant_manifest",
    "check_report", "compatible_interface_maps",
    "default_campaign_dependencies", "environment_binding_id", "main",
    "manifest_report", "measured_report_extract", "provider_dispositions",
    "report", "run_campaign", "static_manifest", "status_report",
    "steering_report",
]
