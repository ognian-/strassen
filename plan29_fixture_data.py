#!/usr/bin/env python3
"""Frozen identities and hard bounds for the bounded Plan-29 campaign."""

from __future__ import annotations

from pathlib import Path


PLAN28_ARTIFACT_PATH = Path("artifacts/plan28/plan28.json")
PLAN28_ARTIFACT_SHA256 = (
    "b52fa4ce51389d073e5c4aaab21cb01eda0e321554ce183e925d4711f1e0923c"
)
PLAN28_COMMIT = "655ac6e725b74ccd5aaa3eaa8e18c56cf6c45c61"
PLAN27_COMMIT = "bb6def84fd6dcb9a062a76675f8f1261ae218994"

EXPECTED_TERMINALS = 3_342
EXPECTED_FIBERS = 236
EXPECTED_PAIR_EDGES = 45_739
EXPECTED_BASIS_EDGES = 3_106
EXPECTED_CLOSED_LOOPS = 290
EXPECTED_DEMANDS = 15
EXPECTED_SELECTORS = 75
EXPECTED_GRAMMAR_HOLE_DEMANDS = 8
EXPECTED_GRAMMAR_HOLE_WITNESSES = 12
EXPECTED_PLAN26_ROWS = 240

MAX_WORKERS = 1
SOFT_RSS_BYTES = 4 * 1024**3
HARD_RSS_BYTES = 8 * 1024**3
MAX_CAMPAIGN_SECONDS = 90 * 60
MAX_FRONTIER_SECONDS = 10 * 60
MAX_LIVE_STATES = 50_000
MAX_RELATION_APPLICATIONS = 50_000
MAX_RELATION_APPLICATIONS_PER_STATE = 2
MAX_INCIDENCE_PER_WITNESS = 4_096
MAX_EXTERIOR_SUPPLIERS = 4
MAX_OTHER_SUPPLIERS = 3
MAX_ARTIFACT_BYTES = 512 * 1024**2

EXTERIOR_FRONTIER_ID = (
    "976b9d732d5251b69fe076d2d7b3e67ef65361c96fcffbe272d13cb95a87d395"
)
EXTERIOR_DEMAND_ID = (
    "53e30f98f557c61872b376dbbe6905a0113934420a0190459ef0aef45fd01f85"
)
EXTERIOR_SELECTOR_ID = (
    "d5d5a354420fcffd62082f5540ab8443464570ab49a59719ca9556e722335de4"
)
EXTERIOR_CONSUMED_WITNESS_ID = (
    "1afaf1ed0df703abb1f3f7c5e0dd5a64396ed117cadedb1ba5044ae87fd9c1c9"
)

CLEAN_DEMAND_ID = (
    "8fb29701dd331a0ecb887676384a042ff528a2184b4fb39495ae38b61c315af7"
)
CLEAN_WITNESS_ID = (
    "7f8b17c141cae0251a39ad77b53b09e6f1a4afe10e2773743b68fb4e5c694ddb"
)
B478_DEMAND_ID = (
    "b4789152d1d0ca3f1c5d41788e9d9cd039dd4bf1e6f7c5bba5ef1f24c77c8994"
)

PLAN30_RECOMMENDATIONS = (
    "plan30_finish_relation_operationalization_pilot",
    "plan30_finalize_and_generalize_relation_guided_route",
    "plan30_solve_post_relation_endpoint_frontier",
    "plan30_complete_oriented_relation_grammar",
    "plan30_classify_minimal_port_hitting_production",
    "plan30_optimize_bounded_relation_search",
    "plan30_build_context_lift_for_dominant_guard",
    "plan30_advance_relative_shell_to_211",
    "plan30_leave_d602_relation_basis_lane",
)


__all__ = [name for name in globals() if name.isupper()]
