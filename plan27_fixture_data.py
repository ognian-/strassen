#!/usr/bin/env python3
"""Frozen Plan-26 addresses and finite bounds for Plan 27.

These values are regression assertions for the live Plan-26 reconstruction.
They never stand in for the corresponding witnesses, operations, demands, or
selector rows.
"""

from __future__ import annotations

from plan26_fixture_data import *  # re-export the unchanged literal boundary
from plan26_fixture_data import EXPECTED_SERVICE_COUNT


PLAN26_COMMIT = "0404161"
PLAN26_HANDOFF_ID = (
    "0314f0ad3253b49499f84abc5ac123ff58948deb67cfcf94012b9c9c4b6cf8ec"
)
PLAN26_SHELL_RESULT_ID = (
    "96e4eb40db5c95e80a94404be88a88630f47067be48ecf1aa940b2ca7d452ea7"
)
PLAN26_CONNECTOR_ATLAS_ID = (
    "68d3ece86a8c00038969b7ead1945e54bebba507269c28762314f81fa090bd2e"
)
PLAN26_REPLAY_ATLAS_ID = (
    "6a3ff0f98d3187c524217de74a4a4e25e7a59421cea4ad6b6a4d7b4a0385b8ab"
)
PLAN26_ANALYSIS_ID = (
    "55000814f437945721a154f0264d8205949434eb13c427aab74ce2dfda6e27af"
)
PLAN26_DECISION_ID = (
    "10b40c32fa9cced4f78f42c93cce977f4a52ac0651b390985e8419b59b1734d8"
)
PLAN26_RECOMMENDATION = "plan27_add_one_target_restricted_supplier_layer"
PLAN26_POPULATIONS = (
    ("I", 9), ("E", 15), ("S", 0),
    ("M", 0), ("K", 0), ("Z", 0),
)

EXPECTED_SUPPORT_SCHEDULE_COUNT = 3_000
EXPECTED_SIGNED_RELATION_COUNT = 240
EXPECTED_EXACT_DEMAND_COUNT = 15
EXPECTED_SELECTOR_STRATA_PER_DEMAND = 5
EXPECTED_SELECTOR_LIFT_COUNT = (
    EXPECTED_EXACT_DEMAND_COUNT * EXPECTED_SELECTOR_STRATA_PER_DEMAND
)
EXPECTED_ONE_SERVICE_LOGICAL_ROWS = (
    EXPECTED_EXACT_DEMAND_COUNT * (EXPECTED_SERVICE_COUNT + 1)
)
EXPECTED_FIRST_STAGE_SEAM_PAIR_COUNT = 1_108
EXPECTED_FIRST_STAGE_VARIANT_COUNT = 1_156
EXPECTED_FIRST_STAGE_VIABLE_COUNT = 0
EXPECTED_EXECUTED_STILL_MISSING_COUNT = 195
EXPECTED_EXPANDED_CONTROL_COUNT = 0
EXPECTED_INVERSE_CONTEXT_CONTROL_COUNT = 12
EXPECTED_FORMAL_ABSENCE_CONTROL_COUNT = 144
EXPECTED_FORMAL_RECLASSIFICATION_COUNT = 0

MAX_PRIMARY_TARGET_ATOMS = 1
MAX_INHERITED_SERVICE_EXECUTIONS = 2
# Compatibility name used by the preceding grounding modules.  In Plan 27 it
# denotes execution slots, not distinct service-class identities.
MAX_INHERITED_CONNECTORS = MAX_INHERITED_SERVICE_EXECUTIONS
MAX_PREFIX_PEAK_WEIGHT = 32
RAW_TWO_SERVICE_LOGICAL_ROWS = (
    EXPECTED_EXACT_DEMAND_COUNT
    * EXPECTED_SERVICE_COUNT
    * EXPECTED_SERVICE_COUNT
)
FALLBACK_STAGE_SERVICE_PREDICATE_ROWS = (
    EXPECTED_FIRST_STAGE_VARIANT_COUNT * EXPECTED_SERVICE_COUNT
)


def frozen_scope() -> dict[str, object]:
    """Return the small declarative scope used by manifests and tests."""

    return {
        "schema": "plan27_frozen_scope_v1",
        "plan26_commit": PLAN26_COMMIT,
        "plan26_ids": {
            "handoff": PLAN26_HANDOFF_ID,
            "shell": PLAN26_SHELL_RESULT_ID,
            "connectors": PLAN26_CONNECTOR_ATLAS_ID,
            "replay": PLAN26_REPLAY_ATLAS_ID,
            "analysis": PLAN26_ANALYSIS_ID,
            "decision": PLAN26_DECISION_ID,
        },
        "plan26_populations": dict(PLAN26_POPULATIONS),
        "services": EXPECTED_SERVICE_COUNT,
        "demands": EXPECTED_EXACT_DEMAND_COUNT,
        "selector_lifts": EXPECTED_SELECTOR_LIFT_COUNT,
        "supplier_budget": MAX_INHERITED_SERVICE_EXECUTIONS,
        "primary_target_atoms": MAX_PRIMARY_TARGET_ATOMS,
        "peak_ceiling": MAX_PREFIX_PEAK_WEIGHT,
        "raw_pair_product_is_not_schedule": RAW_TWO_SERVICE_LOGICAL_ROWS,
        "fallback_predicate_rows": FALLBACK_STAGE_SERVICE_PREDICATE_ROWS,
        "new_provider_atom": False,
        "supplier_after_k4": False,
    }


__all__ = [
    name for name in globals()
    if name.startswith((
        "DIRECT_", "EXCEPTIONAL_", "EXPECTED_", "FALLBACK_", "MAX_",
        "MINIMUM_", "NATIVE_", "PLAN25_", "PLAN26_", "PROTECTED_",
        "R2_", "RAW_", "SIGNED_", "TARGET_", "X_",
    ))
] + ["frozen_scope"]
