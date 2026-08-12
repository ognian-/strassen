#!/usr/bin/env python3
"""Read-only coordinator and explicit producers for Plan 13.

``status``, ``report``, ``campaign-summary``, ``coefficients``, and ``atlas``
never start a core census, diagnostic pass, or coefficient search.  Producer
commands are explicit.  Their default read-only surface now projects the
frozen compact outcome of the two completed 653-leader campaigns; callers may
still install literal row shards when they need row-level replay.
"""

from __future__ import annotations

import argparse
from collections import Counter
from collections.abc import Callable
import json
from typing import Any

from plan13_records import (
    DOCUMENTED_PLAN13_OUTCOME,
    PLAN13_DIAGNOSTIC_RADIUS,
    PLAN13_DIAGNOSTIC_THRESHOLD,
    PLAN13_DISTANCE_BANDS,
    PLAN13_FAMILY,
    PLAN13_H,
    PLAN13_RADIUS,
    PLAN13_REPRESENTATIVE_COUNT,
    PLAN13_REPRESENTATIVE_SHA256,
    PLAN13_ROOT_COUNT,
    PLAN13_SUPPORT_THRESHOLD,
    PLAN13_TWO_BUFFER_STATUS,
    PLAN13_WEIGHT,
    Plan13CampaignShard,
    Plan13DiagnosticShard,
    Plan13Manifest,
    Plan13ResourceCaps,
    complete_coverage_report,
    diagnostic_coverage_report,
    representative_ordinals,
)
from u3_anchor import anchored_roots
from u3_branch import stable_digest
from u3_j1m6 import problem_from_root
from u3_plan13_atlas import atlas_summary, build_plan13_atlas
from u3_plan13_conservation import (
    parity_inventory_report,
    repeated_port_conservation_report,
)
from u3_plan13_transport import (
    plan13_transport_control_report,
    plan13_transport_report,
)


APOLY_COMMAND = (
    "/home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly "
    "python -B -m unittest -v test_plan13_apoly.py"
)
FROZEN_RESOURCE_CAPS = Plan13ResourceCaps()


class Plan13CoordinatorError(ValueError):
    """A command, hook, or inherited Plan-13 binding is invalid."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan13CoordinatorError(message)


def _root_ordinal(root: int) -> int:
    _require(type(root) is int and 0 <= root < PLAN13_ROOT_COUNT,
             "Plan-13 root ordinal is malformed")
    return root


def _port_index(port: int) -> int:
    _require(type(port) is int and 0 <= port < 6,
             "Plan-13 port index must lie in [0,6)")
    return port


def _leader_interval(start: int, stop: int) -> tuple[int, int]:
    _require(
        type(start) is int and type(stop) is int
        and 0 <= start < stop <= PLAN13_REPRESENTATIVE_COUNT,
        "Plan-13 leader interval is malformed",
    )
    return start, stop


def current_manifest() -> Plan13Manifest:
    """Return the frozen configuration without starting a producer."""

    return Plan13Manifest(FROZEN_RESOURCE_CAPS)


def manifest_report() -> dict[str, object]:
    manifest = current_manifest()
    return {
        "kind": "plan13_manifest_report",
        "status": "frozen_configuration_and_documented_result",
        "manifest": manifest.to_data(),
        "manifest_id": manifest.manifest_id,
        "active_family": PLAN13_FAMILY,
        "weight": PLAN13_WEIGHT,
        "h": PLAN13_H,
        "support_radius": PLAN13_RADIUS,
        "support_threshold": PLAN13_SUPPORT_THRESHOLD,
        "diagnostic_radius": PLAN13_DIAGNOSTIC_RADIUS,
        "diagnostic_threshold": PLAN13_DIAGNOSTIC_THRESHOLD,
        "distance_bands": list(PLAN13_DISTANCE_BANDS),
        "representative_count": PLAN13_REPRESENTATIVE_COUNT,
        "representative_sha256": PLAN13_REPRESENTATIVE_SHA256,
        "two_buffer_status": PLAN13_TWO_BUFFER_STATUS,
        "producer_started": False,
    }


def phase0_report() -> dict[str, object]:
    """Explicitly replay bounded inherited and conservation contracts."""

    from u3_plan12 import status_report as plan12_status_report

    inherited = plan12_status_report()
    parity = parity_inventory_report()
    conservation = repeated_port_conservation_report().to_data()
    transport = plan13_transport_report()
    _require(
        inherited["campaign_complete"] is True
        and inherited["result"]
        == "fixed_anchor_J1m8_2B_exactly_empty_over_GF2"
        and inherited["steering_decision"] == "plan13_repeated_port_h8"
        and parity["two_buffer_solution_count"] == 1
        and parity["repeated_port_oriented_solution_count"] == 6
        and transport["canonical_root_arrow_count"] == PLAN13_ROOT_COUNT,
        "Plan-12 endpoint or Plan-13 parity/transport contract changed",
    )
    return {
        "kind": "plan13_phase0_replay",
        "status": "complete",
        "manifest": current_manifest().to_data(),
        "inherited_plan12": {
            "status": inherited["status"],
            "result": inherited["result"],
            "decision": inherited["steering_decision"],
        },
        "parity_inventory": parity,
        "repeated_port_conservation": conservation,
        "transport": transport,
        "apoly": {
            "command": APOLY_COMMAND,
            "mode": "read_only_optional_independent_checker",
            "neighbor_repository_writes_allowed": False,
        },
        "producer_started": True,
    }


def conservation_report() -> dict[str, object]:
    parity = parity_inventory_report()
    projection = repeated_port_conservation_report().to_data()
    return {
        "kind": "plan13_conservation_report",
        "parity_inventory": parity,
        "repeated_port_projection": projection,
        "support_count_claimed": False,
        "producer_started": True,
    }


def index_report(root: int = 0, port: int = 0) -> dict[str, object]:
    """Compile one literal same-port catalog, without a core traversal."""

    ordinal = _root_ordinal(root)
    port_ordinal = _port_index(port)
    problem = problem_from_root(anchored_roots()[ordinal])
    domain = problem.port_domains[port_ordinal]
    sizes = Counter(option.off_port_mask.bit_count() for option in domain.options)
    goals = Counter(option.goal for option in domain.options)
    profiles = Counter(option.profile for option in domain.options)
    payload = {
        "schema": "plan13_bounded_same_port_catalog_report_v1",
        "root_ordinal": ordinal,
        "problem_sha256": problem.problem_sha256,
        "port_index": port_ordinal,
        "physical_port": domain.port_cell,
        "option_count": len(domain.options),
        "off_port_size_histogram": dict(sorted(sizes.items())),
        "profile_histogram": dict(sorted(profiles.items())),
        "distinct_goal_count": len(goals),
        "goal_multiplicity_histogram": dict(sorted(
            Counter(goals.values()).items()
        )),
        "catalog_rows": [option.to_data() for option in domain.options],
        "dense_ids_serialized": False,
        "core_census_started": False,
    }
    payload["catalog_report_sha256"] = stable_digest(payload)
    return {
        "kind": "plan13_same_port_index_report",
        **payload,
        "producer_started": True,
    }


def _campaign_module():
    try:
        import u3_plan13_campaign as module
    except (ImportError, ModuleNotFoundError) as exc:
        raise Plan13CoordinatorError(
            "Plan-13 campaign engine is not installed"
        ) from exc
    return module


def _engine_module():
    try:
        import u3_plan13_repeated_port as module
    except (ImportError, ModuleNotFoundError) as exc:
        raise Plan13CoordinatorError(
            "Plan-13 repeated-port engine is not installed"
        ) from exc
    return module


def direct_control_report(root: int = 0) -> dict[str, object]:
    """Run one explicit real-root control through independent routes."""

    ordinal = _root_ordinal(root)
    module = _engine_module()
    function = getattr(module, "root_repeated_port_report", None)
    _require(callable(function),
             "repeated-port engine lacks root_repeated_port_report")
    try:
        report = function(
            ordinal, diagnostic=False, verify_routes=True,
        )
    except TypeError:
        try:
            report = function(ordinal, verify_routes=True)
        except TypeError:
            report = function(ordinal)
    data = report.to_data() if hasattr(report, "to_data") else report
    _require(type(data) is dict,
             "repeated-port direct control returned no mapping")
    return {
        "kind": "plan13_repeated_port_direct_control",
        "manifest_id": current_manifest().manifest_id,
        "routes_requested": ["bitset", "direct", "subset_posting"],
        "row": data,
        "family_claimed": False,
        "producer_started": True,
    }


def pilot_report(
    leader_start: int = 0,
    leader_stop: int = 1,
    *,
    workers: int = 1,
    maximum_committed_roots: int | None = None,
) -> dict[str, object]:
    start, stop = _leader_interval(leader_start, leader_stop)
    _require(type(workers) is int and workers >= 1,
             "Plan-13 worker count must be positive")
    module = _campaign_module()
    runner = getattr(module, "run_leader_shard", None)
    _require(callable(runner), "campaign engine lacks run_leader_shard")
    keyword = {
        "workers": workers,
        "caps": FROZEN_RESOURCE_CAPS,
    }
    if maximum_committed_roots is not None:
        keyword["maximum_committed_roots"] = maximum_committed_roots
    shard = runner(start, stop, **keyword)
    _require(type(shard) is Plan13CampaignShard,
             "campaign producer returned an untyped shard")
    summary_builder = getattr(module, "campaign_summary", None)
    summary = (
        summary_builder(shard) if callable(summary_builder)
        else _campaign_summary_from_shard(shard)
    )
    return {
        "kind": "plan13_streamed_pilot",
        "manifest_id": current_manifest().manifest_id,
        "campaign": summary,
        "shard": shard.to_data(),
        "family_claimed": bool(
            complete_coverage_report(shard)["complete"]
        ),
        "producer_started": True,
    }


def diagnostic_producer_report(
    leader_start: int = 0,
    leader_stop: int = 1,
    *,
    workers: int = 1,
) -> dict[str, object]:
    start, stop = _leader_interval(leader_start, leader_stop)
    support = _documented_campaign()
    _require(support is not None,
             "diagnostic producer requires an installed support campaign")
    module = _campaign_module()
    runner = getattr(module, "run_diagnostic_shard", None)
    _require(callable(runner),
             "campaign engine lacks explicit run_diagnostic_shard")
    shard = runner(support, start, stop, workers=workers)
    _require(type(shard) is Plan13DiagnosticShard,
             "diagnostic producer returned an untyped shard")
    return {
        "kind": "plan13_radius12_diagnostic_producer",
        "manifest_id": current_manifest().manifest_id,
        "diagnostic": shard.to_data(),
        "teacher_scope_claimed": bool(
            diagnostic_coverage_report(support, shard)["complete"]
        ),
        "producer_started": True,
    }


# Programmatic integration hooks.  They are strict literal codecs and are
# never invoked by a producer command unless explicitly installed.
_DOCUMENTED_CAMPAIGN_LOADER: Callable[[], Plan13CampaignShard] | None = None
_DOCUMENTED_DIAGNOSTIC_LOADER: Callable[[], Plan13DiagnosticShard] | None = None


def install_documented_campaign_loader(
    loader: Callable[[], Plan13CampaignShard] | None,
) -> None:
    global _DOCUMENTED_CAMPAIGN_LOADER
    _require(loader is None or callable(loader),
             "campaign loader must be callable or None")
    _DOCUMENTED_CAMPAIGN_LOADER = loader


def install_documented_diagnostic_loader(
    loader: Callable[[], Plan13DiagnosticShard] | None,
) -> None:
    global _DOCUMENTED_DIAGNOSTIC_LOADER
    _require(loader is None or callable(loader),
             "diagnostic loader must be callable or None")
    _DOCUMENTED_DIAGNOSTIC_LOADER = loader


def _documented_campaign() -> Plan13CampaignShard | None:
    if _DOCUMENTED_CAMPAIGN_LOADER is None:
        return None
    shard = _DOCUMENTED_CAMPAIGN_LOADER()
    _require(type(shard) is Plan13CampaignShard,
             "documented campaign loader returned an untyped object")
    try:
        decoded = Plan13CampaignShard.from_data(shard.to_data())
    except Exception as exc:
        raise Plan13CoordinatorError(
            "documented campaign failed its strict literal codec"
        ) from exc
    _require(decoded == shard,
             "documented campaign roundtrip changed its rows")
    return shard


def _documented_diagnostic() -> Plan13DiagnosticShard | None:
    if _DOCUMENTED_DIAGNOSTIC_LOADER is None:
        return None
    shard = _DOCUMENTED_DIAGNOSTIC_LOADER()
    _require(type(shard) is Plan13DiagnosticShard,
             "documented diagnostic loader returned an untyped object")
    try:
        decoded = Plan13DiagnosticShard.from_data(shard.to_data())
    except Exception as exc:
        raise Plan13CoordinatorError(
            "documented diagnostic failed its strict literal codec"
        ) from exc
    _require(decoded == shard,
             "documented diagnostic roundtrip changed its rows")
    return shard


def _empty_pending_campaign() -> Plan13CampaignShard:
    return Plan13CampaignShard(
        0, PLAN13_REPRESENTATIVE_COUNT, (), FROZEN_RESOURCE_CAPS,
    )


def _campaign_summary_from_shard(
    shard: Plan13CampaignShard,
) -> dict[str, object]:
    coverage = complete_coverage_report(shard)
    return {
        "kind": "plan13_campaign_summary",
        "leader_interval": [shard.leader_start, shard.leader_stop],
        "committed_representative_count": len(shard.rows),
        "complete_interval": shard.complete,
        "frontier": None if shard.frontier is None else shard.frontier.to_data(),
        "rows_sha256": shard.rows_sha256,
        "aggregates": shard.aggregates,
        "coverage": coverage,
    }


def _documented_sidecar_summary() -> dict[str, object]:
    documented = DOCUMENTED_PLAN13_OUTCOME
    support = dict(documented.support_aggregates)
    diagnostic = dict(documented.diagnostic_aggregates)
    support_coverage = {
        "kind": "plan13_complete_support_coverage_v1",
        "representative_count": PLAN13_REPRESENTATIVE_COUNT,
        "required_representative_count": PLAN13_REPRESENTATIVE_COUNT,
        "covered_raw_root_count": documented.covered_raw_root_count,
        "required_raw_root_count": PLAN13_ROOT_COUNT,
        "representative_sha256": PLAN13_REPRESENTATIVE_SHA256,
        "transport_sha256": documented.transport_sha256,
        "structurally_complete": True,
        "frozen_full_row_binding": True,
        "complete": True,
        "partial_intervals_transported": False,
        "execution_counters_transported": False,
        "coverage_sha256": documented.support_coverage_sha256,
    }
    diagnostic_coverage = {
        "kind": "plan13_complete_diagnostic_coverage_v1",
        "representative_count": PLAN13_REPRESENTATIVE_COUNT,
        "required_representative_count": PLAN13_REPRESENTATIVE_COUNT,
        "support_campaign_rows_sha256": documented.support_rows_sha256,
        "support_family_closed": True,
        "structurally_complete": True,
        "frozen_full_row_binding": True,
        "complete": True,
        "diagnostic_is_support_evidence": False,
        "coverage_sha256": documented.diagnostic_coverage_sha256,
    }
    steering = {
        "schema": "plan13_documented_steering_projection_v1",
        "manifest_id": documented.manifest_id,
        "campaign_rows_sha256": documented.support_rows_sha256,
        "support_coverage_sha256": documented.support_coverage_sha256,
        "support_coverage_complete": True,
        "diagnostic_coverage_sha256": documented.diagnostic_coverage_sha256,
        "diagnostic_coverage_complete": True,
        "GF2_support_word_count": 0,
        "coefficient_positive_count": 0,
        "coefficient_negative_count": 0,
        "coefficient_unknown_count": 0,
        "coefficient_complete": True,
        "decision": documented.decision,
        "decision_count": 1,
    }
    return {
        "kind": "plan13_campaign_summary_v1",
        "leader_interval": [0, PLAN13_REPRESENTATIVE_COUNT],
        "committed_representative_count": PLAN13_REPRESENTATIVE_COUNT,
        "structurally_complete": True,
        "frontier": None,
        "rows_sha256": documented.support_rows_sha256,
        "aggregates": support,
        "minimum_distance_histogram": {
            "none" if distance is None else str(distance): count
            for distance, count in documented.minimum_distance_histogram
        },
        "support_coverage": support_coverage,
        "diagnostic": {
            "rows_sha256": documented.diagnostic_rows_sha256,
            "aggregates": diagnostic,
            "frontier": None,
        },
        "diagnostic_coverage": diagnostic_coverage,
        "steering": steering,
        "projected_populations_are_support_counts": False,
        "execution_counters_transported": False,
    }


def campaign_summary_report() -> dict[str, object]:
    """Read an installed literal result; never launch the campaign."""

    shard = _documented_campaign()
    if shard is None:
        summary = _documented_sidecar_summary()
        return {
            "kind": "plan13_current_campaign_summary",
            "status": "documented_complete",
            "manifest_id": current_manifest().manifest_id,
            "campaign": summary,
            "documented_sidecar_sha256": (
                DOCUMENTED_PLAN13_OUTCOME.sidecar_sha256
            ),
            "decision": DOCUMENTED_PLAN13_OUTCOME.decision,
            "scientific_result_claimed": True,
            "family_exclusion_claimed": True,
            "producer_started": False,
        }
    else:
        status = (
            "documented_complete"
            if complete_coverage_report(shard)["complete"]
            else "documented_frontier"
        )
    summary = _campaign_summary_from_shard(shard)
    atlas = build_plan13_atlas(
        current_manifest(), shard,
        _documented_diagnostic() if _DOCUMENTED_DIAGNOSTIC_LOADER else None,
    )
    positive = shard.aggregates["coefficient_positive_count"] > 0
    support_empty = shard.aggregates["GF2_support_word_count"] == 0
    return {
        "kind": "plan13_current_campaign_summary",
        "status": status,
        "manifest_id": current_manifest().manifest_id,
        "campaign": summary,
        "decision": atlas.decision.decision,
        "scientific_result_claimed": (
            atlas.support_coverage_complete or positive
        ),
        "family_exclusion_claimed": (
            atlas.support_coverage_complete and support_empty
        ),
        "producer_started": False,
    }


def atlas_report() -> dict[str, object]:
    campaign = _documented_campaign() or _empty_pending_campaign()
    diagnostic = _documented_diagnostic()
    if (_DOCUMENTED_CAMPAIGN_LOADER is None
            and _DOCUMENTED_DIAGNOSTIC_LOADER is None):
        documented = DOCUMENTED_PLAN13_OUTCOME
        support = dict(documented.support_aggregates)
        level_counts = {
            "projected_repeated_port": 586_040_942_026_368,
            "threshold16_oriented_core": support[
                "oriented_concrete_count"
            ],
            "radius10_candidate_incidence": 0,
            "canonical_distinct_goal_pair": 0,
            "pair_size_compatible": 0,
            "pair_xor_low_band": 0,
            "flexible_reachable": 0,
            "GF2_support": 0,
            "rational_positive": 0,
        }
        compact = {
            "schema": "plan13_documented_attrition_distance_atlas_v1",
            "manifest_id": documented.manifest_id,
            "campaign_rows_sha256": documented.support_rows_sha256,
            "diagnostic_rows_sha256": documented.diagnostic_rows_sha256,
            "documented_sidecar_sha256": documented.sidecar_sha256,
            "levels": list(level_counts),
            "level_counts": level_counts,
            "first_nonempty_level": "projected_repeated_port",
            "first_empty_level_after_nonempty": (
                "radius10_candidate_incidence"
            ),
            "minimum_distance_histogram": [
                [distance, count]
                for distance, count in documented.minimum_distance_histogram
            ],
            "distance_histogram": [
                list(row) for row in documented.distance_histogram
            ],
            "residual_weight_histogram": [
                list(row) for row in documented.residual_weight_histogram
            ],
            "weight_nu222_histogram": [
                list(row) for row in documented.weight_nu222_histogram
            ],
            "port_oriented_histogram": [
                list(row) for row in documented.port_oriented_histogram
            ],
            "exact_support_minimum_distance": (
                documented.exact_support_minimum_distance
            ),
            "diagnostic_distance12_teacher_count": 0,
            "support_coverage_complete": True,
            "diagnostic_coverage_complete": True,
            "decision": documented.decision,
            "distance12_teacher_is_support": False,
            "distance12_teacher_called_molecule": False,
            "execution_counters_transported": False,
        }
        compact["atlas_sha256"] = stable_digest(compact)
        summary = {
            "kind": "plan13_attrition_distance_atlas_summary",
            "atlas_sha256": compact["atlas_sha256"],
            "level_counts": level_counts,
            "first_nonempty_level": compact["first_nonempty_level"],
            "first_empty_level_after_nonempty": compact[
                "first_empty_level_after_nonempty"
            ],
            "support_coverage_complete": True,
            "diagnostic_coverage_complete": True,
            "diagnostic_distance12_teacher_count": 0,
            "decision": documented.decision,
            "decision_count": 1,
            "distance12_teacher_called_molecule": False,
        }
        return {
            "kind": "plan13_atlas_report",
            "status": "documented_complete",
            "manifest_id": current_manifest().manifest_id,
            "atlas": compact,
            "atlas_summary": summary,
            "decision": documented.decision,
            "decision_count": 1,
            "scientific_result_claimed": True,
            "family_exclusion_claimed": True,
            "producer_started": False,
        }
    if diagnostic is not None:
        _require(_DOCUMENTED_CAMPAIGN_LOADER is not None,
                 "diagnostic cannot be installed without its support campaign")
    atlas = build_plan13_atlas(current_manifest(), campaign, diagnostic)
    positive = campaign.aggregates["coefficient_positive_count"] > 0
    support_empty = campaign.aggregates["GF2_support_word_count"] == 0
    return {
        "kind": "plan13_atlas_report",
        "status": (
            "documented_complete" if atlas.support_coverage_complete
            else "campaign_frontier"
        ),
        "manifest_id": current_manifest().manifest_id,
        "atlas": atlas.to_data(),
        "atlas_summary": atlas_summary(atlas),
        "decision": atlas.decision.decision,
        "decision_count": 1,
        "scientific_result_claimed": (
            atlas.support_coverage_complete or positive
        ),
        "family_exclusion_claimed": (
            atlas.support_coverage_complete and support_empty
        ),
        "producer_started": False,
    }


def coefficients_report() -> dict[str, object]:
    campaign = _documented_campaign()
    if campaign is None:
        aggregate = dict(DOCUMENTED_PLAN13_OUTCOME.support_aggregates)
        status = "no_support_words_reached_coefficient_boundary"
    else:
        aggregate = campaign.aggregates
        if aggregate["GF2_support_word_count"] == 0:
            status = "no_support_words_reached_coefficient_boundary"
        elif aggregate["coefficient_unknown_count"] > 0:
            status = "concrete_coefficient_fibers_unresolved"
        elif aggregate["coefficient_positive_count"] > 0:
            status = "verified_rational_positive_present"
        else:
            status = "documented_exact_negatives"
    return {
        "kind": "plan13_read_only_coefficient_report",
        "status": status,
        **{field: aggregate[field] for field in (
            "GF2_support_word_count", "support_replay_count",
            "coefficient_attempt_count", "coefficient_positive_count",
            "coefficient_negative_count", "coefficient_unknown_count",
        )},
        "unsupported_words_routed_to_coefficients": False,
        "producer_started": False,
    }


def status_report() -> dict[str, object]:
    campaign = campaign_summary_report()
    atlas = atlas_report()
    decision = atlas["decision"]
    complete = atlas["atlas_summary"]["support_coverage_complete"]
    rational_hit = decision == "classify_rational_repeated_port_hit"
    return {
        "kind": "plan13_status",
        "status": (
            "verified_rational_repeated_port_hit" if rational_hit
            else "complete_repeated_port_scope" if complete
            else "implementation_ready_campaign_pending"
        ),
        "result": (
            "verified_rational_repeated_port_presentation" if rational_hit
            else "see_evidence_bound_plan13_decision" if complete
            else "no_scientific_family_result_yet"
        ),
        "manifest_id": current_manifest().manifest_id,
        "active_family": PLAN13_FAMILY,
        "active_h": PLAN13_H,
        "weight": PLAN13_WEIGHT,
        "support_radius": PLAN13_RADIUS,
        "support_threshold": PLAN13_SUPPORT_THRESHOLD,
        "diagnostic_radius": PLAN13_DIAGNOSTIC_RADIUS,
        "diagnostic_threshold": PLAN13_DIAGNOSTIC_THRESHOLD,
        "campaign": campaign,
        "campaign_complete": complete,
        "diagnostic_complete": atlas["atlas_summary"][
            "diagnostic_coverage_complete"
        ],
        "steering_decision": decision,
        "next_action": decision,
        "producer_started_by_status": False,
    }


def steering_report() -> dict[str, object]:
    campaign = campaign_summary_report()
    atlas = atlas_report()
    payload = {
        "kind": "plan13_report",
        "status": campaign["status"],
        "manifest": current_manifest().to_data(),
        "campaign": campaign,
        "atlas": atlas,
        "coefficients": coefficients_report(),
        "decision": atlas["decision"],
        "decision_count": 1,
        "scientific_result_claimed": atlas["scientific_result_claimed"],
        "family_exclusion_claimed": atlas["family_exclusion_claimed"],
        "producer_started_by_report": False,
    }
    payload["report_sha256"] = stable_digest(payload)
    return payload


report = steering_report


def check_report() -> dict[str, object]:
    """Run bounded integration controls, never the 653-leader traversal."""

    manifest = current_manifest()
    _require(Plan13Manifest.from_data(manifest.to_data()) == manifest,
             "Plan-13 manifest failed its strict codec")
    _require(
        type(DOCUMENTED_PLAN13_OUTCOME).from_data(
            DOCUMENTED_PLAN13_OUTCOME.to_data()
        ) == DOCUMENTED_PLAN13_OUTCOME,
        "documented Plan-13 outcome failed its strict codec",
    )
    leaders = representative_ordinals()
    _require(
        len(leaders) == PLAN13_REPRESENTATIVE_COUNT
        and stable_digest({
            "schema": "plan13_streamed_representative_order_v1",
            "leaders": list(leaders),
        }) == PLAN13_REPRESENTATIVE_SHA256,
        "Plan-13 representative order changed",
    )
    parity = parity_inventory_report()
    conservation = repeated_port_conservation_report().to_data()
    controls = plan13_transport_control_report()
    pending = build_plan13_atlas(manifest, _empty_pending_campaign())
    root300 = index_report(300, 0)
    _require(
        parity["two_buffer_solution_count"] == 1
        and parity["repeated_port_oriented_solution_count"] == 6
        and conservation["projected_repeated_port_population"]
        == 586_040_942_026_368
        and controls["port_changing_control_count"] >= 1
        and controls["base_changing_control_count"] >= 1
        and pending.decision.decision == "continue_repeated_port_campaign"
        and root300["option_count"] > 0,
        "Plan-13 bounded integration control changed",
    )
    return {
        "kind": "plan13_check",
        "status": "passed",
        "manifest": manifest.to_data(),
        "representative_count": len(leaders),
        "parity_inventory": parity,
        "conservation_sha256": stable_digest(conservation),
        "transport_controls_sha256": controls["controls_sha256"],
        "root300_catalog_report_sha256": root300["catalog_report_sha256"],
        "documented_decision": DOCUMENTED_PLAN13_OUTCOME.decision,
        "synthetic_empty_prefix_decision": pending.decision.decision,
        "all_653_representatives_performed": False,
        "all_7633_roots_expanded": False,
        "producer_campaign_started": False,
    }


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command", nargs="?", default="status",
        choices=(
            "phase0", "check", "manifest", "conservation", "index",
            "direct-control", "pilot", "campaign", "campaign-summary",
            "diagnostic", "coefficients", "atlas", "report", "status",
        ),
    )
    parser.add_argument("--root", type=int, default=0)
    parser.add_argument("--port", type=int, default=0)
    parser.add_argument("--leader-start", type=int, default=0)
    parser.add_argument("--leader-stop", type=int, default=1)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--maximum-committed-roots", type=int)
    return parser


def main() -> None:
    parser = _parser()
    args = parser.parse_args()
    commands: dict[str, Callable[[], dict[str, object]]] = {
        "phase0": phase0_report,
        "check": check_report,
        "manifest": manifest_report,
        "conservation": conservation_report,
        "index": lambda: index_report(args.root, args.port),
        "direct-control": lambda: direct_control_report(args.root),
        "pilot": lambda: pilot_report(
            args.leader_start, args.leader_stop, workers=args.workers,
            maximum_committed_roots=args.maximum_committed_roots,
        ),
        "campaign": lambda: pilot_report(
            args.leader_start, args.leader_stop, workers=args.workers,
            maximum_committed_roots=args.maximum_committed_roots,
        ),
        "campaign-summary": campaign_summary_report,
        "diagnostic": lambda: diagnostic_producer_report(
            args.leader_start, args.leader_stop, workers=args.workers,
        ),
        "coefficients": coefficients_report,
        "atlas": atlas_report,
        "report": steering_report,
        "status": status_report,
    }
    try:
        payload = commands[args.command]()
    except (Plan13CoordinatorError, ValueError) as exc:
        parser.exit(2, f"Plan-13 error: {exc}\n")
    print(json.dumps(payload, sort_keys=True, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()


__all__ = [
    "APOLY_COMMAND", "FROZEN_RESOURCE_CAPS", "Plan13CoordinatorError",
    "atlas_report", "campaign_summary_report", "check_report",
    "coefficients_report", "conservation_report", "current_manifest",
    "diagnostic_producer_report", "direct_control_report", "index_report",
    "install_documented_campaign_loader",
    "install_documented_diagnostic_loader", "main", "manifest_report",
    "phase0_report", "pilot_report", "report", "status_report",
    "steering_report",
]
