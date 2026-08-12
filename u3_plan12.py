#!/usr/bin/env python3
"""Coordinator for Plan 12's exact precursor-distance campaign.

``status``, ``report``, ``campaign-summary``, and ``atlas`` are read-only.
They consume the compact frozen outcome of the completed 653-leader campaign;
producer commands are named separately and never run merely because status is
queried.  Tests may install a literal shard hook to exercise partial-frontier
semantics without changing the documented result.
"""

from __future__ import annotations

import argparse
from collections.abc import Callable
import json
from typing import Any

from plan12_records import (
    DOCUMENTED_PLAN12_CAMPAIGN,
    PLAN12_DISTANCE_BANDS,
    PLAN12_FAMILY,
    PLAN12_H,
    PLAN12_INHERITED_CZ_SHA256,
    PLAN12_INHERITED_CZ_TOTAL,
    PLAN12_INHERITED_PLAN11_MANIFEST_ID,
    PLAN12_PRECURSOR_RADIUS,
    PLAN12_REPEATED_PORT_STATUS,
    PLAN12_REPRESENTATIVE_COUNT,
    PLAN12_REPRESENTATIVE_SHA256,
    PLAN12_RESIDUAL_THRESHOLD,
    PLAN12_ROOT_COUNT,
    PLAN12_WEIGHT,
    Plan12CampaignShard,
    Plan12DocumentedCampaign,
    Plan12Manifest,
    Plan12ResourceCaps,
    representative_ordinals,
)
from u3_branch import stable_digest
from u3_plan10_transport import root_transport_report
from u3_plan12_campaign import (
    FROZEN_PLAN12_CAPS,
    campaign_summary,
    run_leader_shard,
    solve_representative_root,
)
from u3_plan12_precursor import (
    PLAN12_BUFFER_SIZES,
    precursor_overlap_floor,
    root_buffer_incidence_index,
    root_precursor_report,
    threshold18_is_complete_for_radius11,
)


APOLY_COMMAND = (
    "/home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly "
    "python -B plan12_apoly_check.py"
)
FROZEN_RESOURCE_CAPS = FROZEN_PLAN12_CAPS


class Plan12CoordinatorError(ValueError):
    """A coordinator command, inherited binding, or campaign hook is invalid."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan12CoordinatorError(message)


def _root_ordinal(root: int) -> int:
    _require(type(root) is int and 0 <= root < PLAN12_ROOT_COUNT,
             "Plan-12 raw-root ordinal is malformed")
    return root


def _leader_interval(start: int, stop: int) -> tuple[int, int]:
    _require(
        type(start) is int and type(stop) is int
        and 0 <= start < stop <= PLAN12_REPRESENTATIVE_COUNT,
        "Plan-12 leader interval is malformed",
    )
    return start, stop


def current_manifest() -> Plan12Manifest:
    """Return the cheap frozen manifest without starting a producer."""

    return Plan12Manifest(FROZEN_RESOURCE_CAPS)


def manifest_report() -> dict[str, object]:
    manifest = current_manifest()
    return {
        "kind": "plan12_manifest_report",
        "status": "frozen",
        "manifest": manifest.to_data(),
        "manifest_id": manifest.manifest_id,
        "active_family": PLAN12_FAMILY,
        "weight": PLAN12_WEIGHT,
        "h": PLAN12_H,
        "precursor_radius": PLAN12_PRECURSOR_RADIUS,
        "residual_threshold": PLAN12_RESIDUAL_THRESHOLD,
        "distance_bands": list(PLAN12_DISTANCE_BANDS),
        "representative_count": PLAN12_REPRESENTATIVE_COUNT,
        "representative_sha256": PLAN12_REPRESENTATIVE_SHA256,
        "repeated_port_h8": PLAN12_REPEATED_PORT_STATUS,
        "live_inherited_replay_performed": False,
        "producer_started": False,
    }


def phase0_report() -> dict[str, object]:
    """Replay the bounded live Plan-11 contract inherited by Plan 12."""

    from u3_plan11 import (
        check_report as plan11_check_report,
        current_manifest as plan11_manifest,
        status_report as plan11_status_report,
    )

    inherited_manifest = plan11_manifest()
    inherited_check = plan11_check_report()
    inherited_status = plan11_status_report()
    transport = root_transport_report()
    _require(
        inherited_manifest.manifest_id
        == PLAN12_INHERITED_PLAN11_MANIFEST_ID
        and inherited_check["status"] == "passed"
        and inherited_status["active_family"] == PLAN12_FAMILY
        and inherited_status["repeated_port_h8"] == "not_started",
        "Plan-11 inherited family or bounded integration check changed",
    )
    _require(
        transport["root_count"] == PLAN12_ROOT_COUNT
        and transport["orbit_count"] == PLAN12_REPRESENTATIVE_COUNT
        and transport["complete_root_results_transportable"] is True
        and transport["partial_core_intervals_transportable"] is False,
        "fixed-anchor complete-root transport boundary changed",
    )
    return {
        "kind": "plan12_phase0_replay",
        "status": "complete",
        "manifest": current_manifest().to_data(),
        "inherited_plan11": {
            "manifest_id": inherited_manifest.manifest_id,
            "check_status": inherited_check["status"],
            "status": inherited_status["status"],
            "steering_decision": inherited_status["steering_decision"],
        },
        "inherited_C_times_Z_augmentation": PLAN12_INHERITED_CZ_TOTAL,
        "inherited_C_times_Z_sha256": PLAN12_INHERITED_CZ_SHA256,
        "transport": transport,
        "active_family": PLAN12_FAMILY,
        "repeated_port_h8": PLAN12_REPEATED_PORT_STATUS,
        "apoly": {
            "command": APOLY_COMMAND,
            "mode": "read_only_optional_independent_checker",
            "neighbor_repository_writes_allowed": False,
        },
    }


def _report_row(report: Any) -> dict[str, object]:
    return {
        "root_ordinal": report.root_ordinal,
        "problem_sha256": report.problem_sha256,
        "catalog_sha256": report.catalog_sha256,
        "census_sha256": report.census_sha256,
        "report_sha256": report.report_sha256,
        "total_core_count": report.total_core_count,
        "retained_core_count": report.retained_core_count,
        "source_bucket_count": report.source_bucket_count,
        "shadow_count": report.shadow_count,
        "residual_weight_histogram": {
            str(weight): count
            for weight, count in report.residual_weight_histogram
        },
        "radius11_enumerator": list(report.radius11_enumerator),
        "radius11_shadow_buffer_incidence_count": (
            report.radius11_shadow_buffer_incidence_count
        ),
        "radius11_concrete_incidence_count": (
            report.radius11_concrete_incidence_count
        ),
        "threshold18_minimum_distance": (
            report.threshold18_minimum_distance
        ),
        "exact_root_lower_bound": report.exact_root_lower_bound,
        "minimum_witness": (
            None if report.minimum_witness is None
            else report.minimum_witness.to_data()
        ),
        "distance_histogram": [list(row) for row in report.distance_histogram],
        "overlap_histogram": [list(row) for row in report.overlap_histogram],
        "core_transitions": report.core_transitions,
        "index_query_count": report.index_query_count,
    }


def index_report(root: int = 0) -> dict[str, object]:
    """Compile one root-local literal buffer index without a core census."""

    ordinal = _root_ordinal(root)
    index = root_buffer_incidence_index(ordinal)
    sizes = {size: 0 for size in PLAN12_BUFFER_SIZES}
    goals: dict[int, int] = {}
    for buffer in index.buffers:
        sizes[buffer.mask_size] += 1
        goals[buffer.goal] = goals.get(buffer.goal, 0) + 1
    return {
        "kind": "plan12_root_buffer_incidence_index",
        "manifest_id": current_manifest().manifest_id,
        "root_ordinal": ordinal,
        "catalog_sha256": index.catalog_sha256,
        "index_sha256": index.index_sha256,
        "buffer_count": len(index.buffers),
        "buffer_size_histogram": {str(key): value
                                  for key, value in sorted(sizes.items())},
        "goal_width_histogram": {
            str(width): count
            for width, count in sorted(
                __import__("collections").Counter(goals.values()).items()
            )
        },
        "stable_dense_ids_serialized": False,
        "producer_started": True,
    }


def direct_control_report(root: int = 0) -> dict[str, object]:
    """Run one complete root with all three literal incidence routes."""

    ordinal = _root_ordinal(root)
    report = root_precursor_report(ordinal, verify_routes=True)
    return {
        "kind": "plan12_precursor_direct_control",
        "manifest_id": current_manifest().manifest_id,
        "routes": ["bitset", "direct", "subset_posting"],
        "routes_equal": True,
        "row": _report_row(report),
        "producer_started": True,
    }


def distance_report(root: int = 0) -> dict[str, object]:
    """Run the production precursor-distance census for one raw root."""

    ordinal = _root_ordinal(root)
    report = root_precursor_report(ordinal)
    return {
        "kind": "plan12_root_distance_report",
        "manifest_id": current_manifest().manifest_id,
        "row": _report_row(report),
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
    """Run an explicit streamed leader shard under frozen caps."""

    start, stop = _leader_interval(leader_start, leader_stop)
    _require(type(workers) is int and workers >= 1,
             "Plan-12 worker count must be positive")
    shard = run_leader_shard(
        start, stop, workers=workers,
        caps=FROZEN_RESOURCE_CAPS,
        maximum_committed_roots=maximum_committed_roots,
    )
    return {
        "kind": "plan12_streamed_pilot",
        "manifest_id": current_manifest().manifest_id,
        "campaign": campaign_summary(shard),
        "shard": shard.to_data(),
        "all_representatives_claimed": (
            start == 0 and stop == PLAN12_REPRESENTATIVE_COUNT
            and shard.complete
        ),
        "producer_started": True,
    }


# Explicit read-only test/integration hook.  In ordinary use the compact
# documented campaign below is authoritative; a hook must return literal rows.
_DOCUMENTED_CAMPAIGN_LOADER: Callable[[], Plan12CampaignShard] | None = None


def install_documented_campaign_loader(
    loader: Callable[[], Plan12CampaignShard] | None,
) -> None:
    """Install the measured-result hook programmatically for integration."""

    global _DOCUMENTED_CAMPAIGN_LOADER
    _require(loader is None or callable(loader),
             "documented campaign loader must be callable or None")
    _DOCUMENTED_CAMPAIGN_LOADER = loader


def _documented_campaign() -> Plan12CampaignShard | None:
    if _DOCUMENTED_CAMPAIGN_LOADER is None:
        return None
    shard = _DOCUMENTED_CAMPAIGN_LOADER()
    _require(type(shard) is Plan12CampaignShard,
             "documented campaign hook returned an untyped result")
    # Round-trip the full rows rather than trusting a caller-owned instance.
    try:
        decoded = Plan12CampaignShard.from_data(shard.to_data())
    except Exception as exc:  # strict public coordinator boundary
        raise Plan12CoordinatorError(
            "documented campaign failed its strict literal codec"
        ) from exc
    _require(decoded == shard,
             "documented campaign codec changed its literal rows")
    return shard


def _pending_campaign_summary() -> dict[str, object]:
    return {
        "kind": "plan12_current_campaign_summary",
        "status": "campaign_not_documented",
        "manifest_id": current_manifest().manifest_id,
        "committed_representative_count": 0,
        "required_representative_count": PLAN12_REPRESENTATIVE_COUNT,
        "covered_raw_root_count": 0,
        "required_raw_root_count": PLAN12_ROOT_COUNT,
        "coverage_complete": False,
        "radius11_concrete_incidence_count": None,
        "GF2_support_word_count": None,
        "decision": "continue_precursor_campaign",
        "scientific_miss_claimed": False,
        "producer_started": False,
    }


def _documented_sidecar_summary(
    documented: Plan12DocumentedCampaign = DOCUMENTED_PLAN12_CAMPAIGN,
) -> dict[str, object]:
    """Expand the strict compact sidecar into the public summary shape."""

    _require(type(documented) is Plan12DocumentedCampaign,
             "documented campaign sidecar is untyped")
    aggregate = dict(documented.aggregates)
    coverage = {
        "kind": "plan12_complete_coverage",
        "representative_count": PLAN12_REPRESENTATIVE_COUNT,
        "required_representative_count": PLAN12_REPRESENTATIVE_COUNT,
        "covered_raw_root_count": documented.covered_raw_root_count,
        "required_raw_root_count": PLAN12_ROOT_COUNT,
        "representative_sha256": documented.representative_sha256,
        "transport_sha256": documented.transport_sha256,
        "complete": True,
        "execution_counters_transported": False,
        "partial_intervals_transported": False,
        "coverage_sha256": documented.coverage_sha256,
    }
    steering = {
        "schema": "plan12_documented_steering_projection_v1",
        "manifest_id": documented.manifest_id,
        "campaign_rows_sha256": documented.rows_sha256,
        "coverage_sha256": documented.coverage_sha256,
        "coverage_complete": True,
        "precursor_incidence_count": aggregate[
            "radius11_concrete_incidence_count"
        ],
        "GF2_support_word_count": aggregate["GF2_support_word_count"],
        "coefficient_positive_count": aggregate[
            "coefficient_positive_count"
        ],
        "all_downstream_complete": True,
        "decision": documented.steering_decision,
        "decision_count": 1,
        "repeated_port_h8_started": False,
    }
    return {
        "kind": "plan12_campaign_summary",
        "leader_interval": [0, PLAN12_REPRESENTATIVE_COUNT],
        "committed_representative_count": PLAN12_REPRESENTATIVE_COUNT,
        "complete": True,
        "frontier": None,
        "rows_sha256": documented.rows_sha256,
        "aggregates": aggregate,
        "threshold18_minimum_histogram": {
            "none" if distance is None else str(distance): count
            for distance, count in documented.threshold18_minimum_histogram
        },
        "representatives_with_literal_distance13_witness": (
            documented.representatives_with_literal_distance13_witness
        ),
        "coverage": coverage,
        "steering": steering,
        "global_precursor_lower_bound": (
            documented.global_precursor_lower_bound
        ),
        "global_precursor_exact_minimum": (
            documented.global_precursor_exact_minimum
        ),
        "execution_counters_transported": False,
        "repeated_port_h8_started": False,
    }


def campaign_summary_report() -> dict[str, object]:
    """Read the documented outcome only; never start the campaign."""

    shard = _documented_campaign()
    if shard is None:
        summary = _documented_sidecar_summary()
        return {
            "kind": "plan12_current_campaign_summary",
            "status": "documented_complete",
            "manifest_id": current_manifest().manifest_id,
            "campaign": summary,
            "documented_sidecar_sha256": (
                DOCUMENTED_PLAN12_CAMPAIGN.sidecar_sha256
            ),
            "decision": summary["steering"]["decision"],
            "scientific_miss_claimed": True,
            "producer_started": False,
        }
    summary = campaign_summary(shard)
    return {
        "kind": "plan12_current_campaign_summary",
        "status": (
            "documented_complete" if summary["coverage"]["complete"]
            else "documented_frontier"
        ),
        "manifest_id": current_manifest().manifest_id,
        "campaign": summary,
        "documented_shard_sha256": shard.to_data()["shard_sha256"],
        "decision": summary["steering"]["decision"],
        "scientific_miss_claimed": (
            summary["steering"]["decision"] == "plan13_repeated_port_h8"
        ),
        "producer_started": False,
    }


def atlas_report() -> dict[str, object]:
    """Build the atlas only from the read-only documented campaign hook."""

    shard = _documented_campaign()
    if shard is None:
        documented = DOCUMENTED_PLAN12_CAMPAIGN
        aggregate = dict(documented.aggregates)
        levels = {
            "six_core_capacity": aggregate["retained_core_count"],
            "precursor_incidence": 0,
            "distinct_goal_candidate_pair": 0,
            "pair_xor_aligned": 0,
            "flexible_reachable": 0,
            "GF2_support": 0,
            "rational_positive": 0,
        }
        payload = {
            "schema": "plan12_documented_distance_atlas_v1",
            "manifest_id": documented.manifest_id,
            "campaign_rows_sha256": documented.rows_sha256,
            "documented_sidecar_sha256": documented.sidecar_sha256,
            "level_counts": levels,
            "first_nonempty_level": "six_core_capacity",
            "first_empty_level_after_nonempty": "precursor_incidence",
            "threshold18_minimum_histogram": {
                "none" if distance is None else str(distance): count
                for distance, count in documented.threshold18_minimum_histogram
            },
            "coverage_complete": True,
            "global_precursor_lower_bound": 13,
            "global_precursor_exact_minimum": 13,
            "decision": documented.steering_decision,
            "molecule_claimed": False,
            "repeated_port_h8_started": False,
        }
        payload["atlas_sha256"] = stable_digest(payload)
        return {
            "kind": "plan12_atlas_report",
            "status": "documented_complete",
            "manifest_id": current_manifest().manifest_id,
            "atlas": payload,
            "atlas_summary": payload,
            "decision": documented.steering_decision,
            "scientific_miss_claimed": True,
            "producer_started": False,
        }
    from u3_plan12_atlas import atlas_summary, build_plan12_atlas

    atlas = build_plan12_atlas(current_manifest(), shard)
    return {
        "kind": "plan12_atlas_report",
        "status": (
            "documented_complete" if atlas.coverage_complete
            else "documented_frontier"
        ),
        "manifest_id": current_manifest().manifest_id,
        "atlas": atlas.to_data(),
        "atlas_summary": atlas_summary(atlas),
        "decision": atlas.steering.decision,
        "scientific_miss_claimed": (
            atlas.steering.decision == "plan13_repeated_port_h8"
        ),
        "producer_started": False,
    }


def downstream_report() -> dict[str, object]:
    """Report conditional work reached by the documented campaign."""

    shard = _documented_campaign()
    if shard is None:
        aggregate = dict(DOCUMENTED_PLAN12_CAMPAIGN.aggregates)
        return {
            "kind": "plan12_conditional_downstream_report",
            "status": "skipped_by_complete_empty_precursor_theorem",
            **{field: aggregate[field] for field in (
                "candidate_pair_count", "pair_xor_aligned_count",
                "flexible_reachable_count", "GF2_support_word_count",
                "support_replay_count", "coefficient_positive_count",
                "coefficient_negative_count", "coefficient_unknown_count",
            )},
            "all_committed_rows_downstream_complete": True,
            "producer_started": False,
        }
    aggregate = shard.aggregates
    return {
        "kind": "plan12_conditional_downstream_report",
        "status": "documented",
        **{field: aggregate[field] for field in (
            "candidate_pair_count", "pair_xor_aligned_count",
            "flexible_reachable_count", "GF2_support_word_count",
            "support_replay_count", "coefficient_positive_count",
            "coefficient_negative_count", "coefficient_unknown_count",
        )},
        "all_committed_rows_downstream_complete": all(
            row.downstream_complete for row in shard.rows
        ),
        "producer_started": False,
    }


def status_report() -> dict[str, object]:
    """Return cheap measured state without running any producer."""

    campaign = campaign_summary_report()
    documented_complete = campaign["status"] == "documented_complete"
    decision = campaign["decision"]
    return {
        "kind": "plan12_status",
        "status": (
            "complete_fixed_anchor_two_buffer_exclusion" if documented_complete
            else "implementation_ready_campaign_pending"
        ),
        "result": (
            "fixed_anchor_J1m8_2B_exactly_empty_over_GF2"
            if documented_complete
            else "no_scientific_family_result_yet"
        ),
        "manifest_id": current_manifest().manifest_id,
        "active_family": PLAN12_FAMILY,
        "active_h": PLAN12_H,
        "weight": PLAN12_WEIGHT,
        "precursor_radius": PLAN12_PRECURSOR_RADIUS,
        "residual_threshold": PLAN12_RESIDUAL_THRESHOLD,
        "precursor_engine": "implemented",
        "streamed_campaign": "implemented",
        "distance_atlas": "implemented",
        "documented_campaign": campaign,
        "campaign_complete": (
            documented_complete
        ),
        "steering_decision": decision,
        "next_action": (
            "scope_separate_repeated_port_h8" if documented_complete
            else "run_and_install_complete_653_leader_campaign"
        ),
        "repeated_port_h8": PLAN12_REPEATED_PORT_STATUS,
        "producer_started_by_status": False,
    }


def steering_report() -> dict[str, object]:
    """Emit exactly one current decision without starting producers."""

    campaign = campaign_summary_report()
    atlas = atlas_report()
    payload: dict[str, object] = {
        "kind": "plan12_report",
        "status": campaign["status"],
        "manifest": current_manifest().to_data(),
        "inherited_plan11": {
            "manifest_id": PLAN12_INHERITED_PLAN11_MANIFEST_ID,
            "C_times_Z_augmentation": PLAN12_INHERITED_CZ_TOTAL,
            "C_times_Z_sha256": PLAN12_INHERITED_CZ_SHA256,
            "live_replay_performed_this_call": False,
        },
        "campaign": campaign,
        "atlas": atlas,
        "decision": campaign["decision"],
        "decision_count": 1,
        "scientific_miss_claimed": campaign["scientific_miss_claimed"],
        "repeated_port_h8": PLAN12_REPEATED_PORT_STATUS,
        "producer_started_by_report": False,
    }
    payload["report_sha256"] = stable_digest(payload)
    return payload


report = steering_report


def check_report() -> dict[str, object]:
    """Run bounded integration controls; never launch the 653-root pass."""

    manifest = current_manifest()
    _require(Plan12Manifest.from_data(manifest.to_data()) == manifest,
             "Plan-12 manifest failed its strict codec")
    leaders = representative_ordinals()
    _require(
        len(leaders) == PLAN12_REPRESENTATIVE_COUNT
        and stable_digest({
            "schema": "plan12_streamed_representative_order_v1",
            "leaders": list(leaders),
        }) == PLAN12_REPRESENTATIVE_SHA256,
        "Plan-12 representative order changed",
    )
    overlap_table = {
        f"{weight}:{size}": precursor_overlap_floor(weight, size)
        for weight in (8, 10, 12, 14, 16, 18)
        for size in PLAN12_BUFFER_SIZES
    }
    _require(
        overlap_table == {
            "8:3": 0, "8:7": 2, "10:3": 1, "10:7": 3,
            "12:3": 2, "12:7": 4, "14:3": 3, "14:7": 5,
            "16:3": 4, "16:7": 6, "18:3": 5, "18:7": 7,
        }
        and threshold18_is_complete_for_radius11(18)
        and not threshold18_is_complete_for_radius11(20),
        "Plan-12 radius/threshold theorem changed",
    )
    index = index_report(300)
    empty = solve_representative_root(300, caps=FROZEN_RESOURCE_CAPS)
    _require(
        empty.retained_core_count == 0
        and empty.radius11_concrete_incidence_count == 0
        and empty.downstream_complete
        and index["buffer_count"] > 0
        and status_report()["steering_decision"]
        in {"continue_precursor_campaign", "plan13_repeated_port_h8",
            "plan13_concrete_8_plus_5_coefficients",
            "classify_rational_two_buffer_hit"},
        "Plan-12 bounded root-300 integration control changed",
    )
    return {
        "kind": "plan12_check",
        "status": "passed",
        "manifest": manifest.to_data(),
        "representative_count": len(leaders),
        "overlap_table": overlap_table,
        "root300": {
            "root_ordinal": empty.root_ordinal,
            "retained_core_count": empty.retained_core_count,
            "shadow_count": empty.shadow_count,
            "radius11_enumerator": list(empty.radius11_enumerator),
            "radius11_concrete_incidence_count": (
                empty.radius11_concrete_incidence_count
            ),
            "downstream_complete": empty.downstream_complete,
            "row_sha256": empty.row_sha256,
        },
        "root300_index_sha256": index["index_sha256"],
        "all_653_representatives_performed": False,
        "all_7633_roots_expanded": False,
        "repeated_port_h8_started": False,
    }


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command", nargs="?", default="status",
        choices=(
            "phase0", "check", "manifest", "index", "direct-control",
            "pilot", "campaign", "campaign-summary", "distance",
            "downstream", "atlas", "report", "status",
        ),
    )
    parser.add_argument("--root", type=int, default=0)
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
        "index": lambda: index_report(args.root),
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
        "distance": lambda: distance_report(args.root),
        "downstream": downstream_report,
        "atlas": atlas_report,
        "report": steering_report,
        "status": status_report,
    }
    try:
        payload = commands[args.command]()
    except (Plan12CoordinatorError, ValueError) as exc:
        parser.exit(2, f"Plan-12 error: {exc}\n")
    print(json.dumps(payload, sort_keys=True, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()


__all__ = [
    "APOLY_COMMAND", "FROZEN_RESOURCE_CAPS", "Plan12CoordinatorError",
    "atlas_report", "campaign_summary_report", "check_report",
    "current_manifest", "direct_control_report", "distance_report",
    "downstream_report", "index_report", "install_documented_campaign_loader",
    "main", "manifest_report", "phase0_report", "pilot_report", "report",
    "status_report", "steering_report",
]
