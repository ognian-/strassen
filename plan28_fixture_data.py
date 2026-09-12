#!/usr/bin/env python3
"""Frozen inputs and resource bounds for the bounded Plan-28 pilot.

The large Plan-27 SQLite files are inherited evidence.  These constants bind
their finalized metadata and never authorize scanning or modifying the files.
"""

from __future__ import annotations

from pathlib import Path

from plan27_fixture_data import EXPECTED_EXACT_DEMAND_COUNT


PLAN27_COMMIT = "bb6def84fd6dcb9a062a76675f8f1261ae218994"
PLAN27_PAUSE_TIMESTAMP = "2026-09-12"
PLAN27_CAMPAIGN_ROOT = Path("/tmp/plan27-campaign-_re10egh")
PLAN27_RECOVERY_SCHEDULE = Path(
    "/tmp/plan27-finalized-resume-schedule-o07u7a73/schedule.sqlite3"
)

PLAN27_DATABASES = (
    ("schedule", "schedule.sqlite3", 1_348_554_752),
    ("presentations", "presentations.sqlite3", 23_555_403_776),
    ("replay", "replay.sqlite3", 13_925_670_912),
    ("analysis", "analysis.sqlite3", 54_023_585_792),
    ("checker", "checker.sqlite3", 24_576),
)

PLAN27_SCIENTIFIC_IDS = (
    ("schedule_universe", "a87bba30a098a9cac2c848c1708850b0de56cf5a88a52ffe3280df7e2ba670ab"),
    ("schedule", "badf149d477609aba1290a1415e55307ff7ffa020009102e89de81146f3c5761"),
    ("presentation", "bb7cf392382628ef26f6dace6e720ffe24caa748774542990f96e5562151eebd"),
    ("presentation_universe", "b73cfd761f283b22aa244423d9be87cd341d45cf7b3b1e7a9b2bf98560fc72d7"),
    ("replay", "ea91303c6dcc1a1312afc23842ca25bec67eb40a0a7258250f218949dbcd379d"),
    ("analysis", "1b36cdc78e49607fa89ba248ec85d5c22af8c42c82c20a67a65e21dfeb9cb0af"),
)

PLAN27_POPULATIONS = (
    ("D", 15), ("A", 1_156), ("Q", 30_917_399), ("S", 0),
    ("M", 0), ("K", 0), ("Z", 0), ("L", 0),
)
PLAN27_AUTHORITIES = (
    ("sequential", 23_798_982),
    ("atomic_pair_plus_service", 3_151_920),
    ("fully_atomic", 3_966_497),
)
PLAN27_REPLAY_FAILURES = (
    ("external_source_prerequisite_absent", 30_302_114),
    ("target_provenance_or_multiplicity", 615_285),
)
PLAN27_ANALYSIS_COUNTS = (
    ("residuals", 61_834_798),
    ("frontier", 61_473_092),
    ("semantic_residual_keys", 6_358_965),
    ("source_demand", 61_219_212),
    ("occurrence_interface_conflict", 253_880),
    ("k4_or_continuation", 0),
    ("ambiguity", 0),
)

EXPECTED_SELECTOR_COUNT = EXPECTED_EXACT_DEMAND_COUNT * 5
EXPECTED_SERVICE_COUNT = 37_030
EXPECTED_SCHEDULE_COUNT = 1_914_701
EXPECTED_PRESENTATION_COUNT = 30_917_399

MAX_WORKERS = 1
SOFT_RSS_BYTES = 4 * 1024**3
HARD_RSS_BYTES = 8 * 1024**3
MAX_LIVE_STATES = 100_000
MAX_SECONDS_PER_SELECTOR = 30 * 60
MAX_PIVOT_WIDTH = 4
MAX_BRIDGE_NODES = 3
MAX_ARTIFACT_BYTES = 2 * 1024**3

PLAN28_RECOMMENDATIONS = (
    "plan29_finish_causal_port_pilot",
    "plan29_finalize_and_generalize_causal_bridge_route",
    "plan29_solve_first_post_bridge_endpoint_frontier",
    "plan29_extend_one_causal_bridge_interface_shell",
    "plan29_solve_causal_decoder_exceptional_divisor",
    "plan29_add_one_cokernel_hitting_molecule_family",
    "plan29_build_tree_bag_parser_for_smallest_junction_core",
    "plan29_optimize_or_retarget_bounded_causal_port_search",
    "plan29_leave_d602_lane_and_select_another_plan8_constellation",
)


def frozen_scope() -> dict[str, object]:
    """Return the declarative bounded scope used in manifests and tests."""

    return {
        "schema": "plan28_frozen_scope_v1",
        "plan27_commit": PLAN27_COMMIT,
        "plan27_campaign_root": str(PLAN27_CAMPAIGN_ROOT),
        "plan27_databases": [list(row) for row in PLAN27_DATABASES],
        "plan27_scientific_ids": dict(PLAN27_SCIENTIFIC_IDS),
        "plan27_populations": dict(PLAN27_POPULATIONS),
        "demands": EXPECTED_EXACT_DEMAND_COUNT,
        "selectors": EXPECTED_SELECTOR_COUNT,
        "services": EXPECTED_SERVICE_COUNT,
        "limits": {
            "workers": MAX_WORKERS,
            "soft_rss_bytes": SOFT_RSS_BYTES,
            "hard_rss_bytes": HARD_RSS_BYTES,
            "live_states": MAX_LIVE_STATES,
            "seconds_per_selector": MAX_SECONDS_PER_SELECTOR,
            "pivot_width": MAX_PIVOT_WIDTH,
            "bridge_nodes": MAX_BRIDGE_NODES,
            "artifact_bytes": MAX_ARTIFACT_BYTES,
        },
        "large_plan27_scan_allowed": False,
        "plan27_checker_complete": False,
    }


__all__ = [name for name in globals() if name.isupper()] + ["frozen_scope"]
