#!/usr/bin/env python3
"""Immutable bindings and finite sizes for the Plan-24 suffix campaign.

Scientific rows are rebuilt from the live Plan-21/22/23 compilers.  This
module binds only inherited artifact identities, declared Cartesian-product
sizes, operational caps, and negative controls.  It is deliberately not a
serialized pair, residual, service, or arm atlas.
"""

from __future__ import annotations

from plan23_fixture_data import (
    EXPECTED_OLD_V_CELLS,
    EXPECTED_PLAN22_CONTEXT_FOUNDATION_ID,
    EXPECTED_PLAN22_INTERFACE_ATLAS_ID,
    EXPECTED_SETUP_SHA256,
    EXPECTED_SOURCE_WEIGHT,
    PINNED_SETUP_COMMIT,
    PROTECTED_M_OWNER,
    REPAIR_COLLISION_COLUMN,
    REPAIR_DIRECTION_ID,
    SOURCE_FUTURE_ID,
)


# Exact accepted Plan-23 handoff objects.  Their rows remain live-derived.
EXPECTED_PLAN23_CUT_ATLAS_ID = (
    "0a15fe97aa3684f98ba8af3190c9abc3128d4971bc7790f4b537290548adca6b"
)
EXPECTED_PLAN23_CONTRACT_ATLAS_ID = (
    "23da4b7df8d19a035c94ebf96934a5379da1149481c5005dd0675ce538673fd7"
)
EXPECTED_PLAN23_INGRESS_ATLAS_ID = (
    "af7f78822f471b104a44f6dff508ffcab32034bd999d9560b47468a8f9add1b7"
)

# Literal consumer controls are identities, not frozen scientific pair rows.
NONINVERSE_R1_CONSUMER_OPERATION_IDS = (
    "456dd69d9d76703cf95e8b3917c29de39c01ac26d519cd4c9e4de7a1ac9c104a",
    "7dadf523d0d42485dab9c3e09aa34ba44c64e4949897948587db14efd9e8ee63",
    "bc085e1f30f272d58208ae2ec4c3bf9a73c346c2facd376c41c59f465569fdab",
)
INVERSE_R1_CONSUMER_OPERATION_ID = (
    "add1aaab19e9593ca16c7208ef7d8fd5d5b8f6605397e7b47290048a92b4da82"
)

# Complete declared finite domain.
EXPECTED_ARM_COUNT = 7
EXPECTED_ADMISSIBLE_PREFIX_COUNT = 6
EXPECTED_BLOCKED_PREFIX_COUNT = 1
EXPECTED_CLEAN_ARM_COUNT = 1
EXPECTED_COOUTPUT_ARM_COUNT = 6
EXPECTED_STAR_EDGE_COUNT = 21
EXPECTED_COCYCLE_COUNT = 35
EXPECTED_SURVIVING_COOUTPUT_OCCURRENCE_COUNT = 96
EXPECTED_NONINVERSE_CONSUMER_COUNT = 3
EXPECTED_R1_CONSUMER_COUNT = 4
EXPECTED_CHART_COUNT = 4
EXPECTED_PAIR_COUNT = 12
EXPECTED_PAIR_ARM_COMPARISON_CELL_COUNT = 84
EXPECTED_ORDERED_TRACE_COUNT = 24
EXPECTED_ATOMIC_SLOT_COUNT = 12
EXPECTED_ABSTRACT_MODE_COUNT = 36
EXPECTED_DIRECT_TRIAL_COUNT = 252
EXPECTED_SEQUENTIAL_TRIAL_COUNT = 168
EXPECTED_ATOMIC_TRIAL_COUNT = 84
EXPECTED_LEGACY_INVERSE_REGRESSION_COUNT = 28
EXPECTED_EXPANDED_INVERSE_CONTROL_COUNT = 84
EXPECTED_INVERSE_ATOMIC_SLOT_COUNT = 4
EXPECTED_COORDINATE_APPLICABLE_INVERSE_CONTROL_COUNT = 72
EXPECTED_ALGEBRAIC_ONLY_INVERSE_CONTROL_COUNT = 12

# Existing-service shelf.  Keep blocked adaptations in the audit ledger while
# querying only the executable deduplicated service classes.
EXPECTED_RAW_SERVICE_OBJECT_COUNT = 33_010
EXPECTED_ORIENTED_ADAPTATION_COUNT = 66_020
EXPECTED_EXECUTABLE_ADAPTATION_COUNT = 65_882
EXPECTED_BLOCKED_ADAPTATION_COUNT = 138
EXPECTED_SERVICE_COUNT = 37_030
EXPECTED_SERVICE_SEAM_COUNT = 6
MAX_INHERITED_SERVICES_PER_ROUTE = 1

# Operational caps.  The output cap is binary GiB, as used by the plan.
MAX_CONTEXT_OPERATIONS = 2
MAX_PEAK_WEIGHT = 32

# The sealed seven-term corner of the named source.  Live compilation checks
# this regression oracle against ``fixed_anchor()`` before any campaign row is
# accepted; transition code uses it without rebuilding the full dictionary.
PROTECTED_ANCHOR_COLUMNS = (
    874, 8_606, 18_414, 22_684, 24_852, 39_825, 60_780,
)
PROTECTED_M_COLUMN = 61_933
MAX_SERVICE_JOIN_ATTEMPTS = 2_000_000
MAX_SERIALIZED_OUTPUT_BYTES = 1 << 30

# Plan-23 obstruction regressions.
EXPECTED_NONINVERSE_FAILURE_COUNT = 84
EXPECTED_INVERSE_FAILURE_COUNT = 28
EXPECTED_PLAN23_CONTINUATION_COUNT = 112


__all__ = [
    name for name in globals()
    if name.startswith((
        "EXPECTED_", "INVERSE_", "MAX_", "NONINVERSE_", "PINNED_",
        "PROTECTED_", "REPAIR_", "SOURCE_",
    ))
]
