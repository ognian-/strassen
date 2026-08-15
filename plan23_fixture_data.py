#!/usr/bin/env python3
"""Compact inherited bindings for the Plan-23 seven-arm campaign.

Plan 23 reconstructs its cuts, missing witnesses, relative geometry, and
constructor shell from the live Plan-21/22 compilers.  This module therefore
contains only immutable upstream identities, inherited negative controls,
and the structural sizes of the declared seven-arm experiment.  In
particular, it is not a serialized cut atlas or witness authority.
"""

from __future__ import annotations


# Shared read-only Environment-A binding, inherited unchanged from Plan 22.
PINNED_SETUP_COMMIT = "eb2d93be4b5a2fbcdcb3268913307048b7aba5e5"
EXPECTED_SETUP_SHA256 = (
    "477ec49d8a6576f75c4df70f4a80d4d5c2bf3f3993cc575c13d390d6d07eb956"
)

# Named coordinate locus inherited from Plans 21 and 22.
SOURCE_FUTURE_ID = (
    "00073c6b5abf48f49c978f01c16454c8e873d2a84ece326856a335e271f4d29a"
)
REPAIR_DIRECTION_ID = (
    "86ec7b1ff8f653df2469c934acd82017a4b176b6e5540526a40e7105fb51a704"
)
EXPECTED_SOURCE_WEIGHT = 25
PROTECTED_M_OWNER = "seed:0:61933"
REPAIR_COLLISION_COLUMN = 61_843
EXPECTED_OLD_V_CELLS = (
    261, 276, 277, 285, 286, 288, 293, 330, 331,
    339, 340, 342, 347, 369, 493, 501, 601, 609,
)

# Exact Plan-22 products.  These bind the upstream handoff, not a selected
# representative of the seven-arm family.
EXPECTED_PLAN22_INTERFACE_ATLAS_ID = (
    "59f007acf72897a80e18437e06cd4b0164d0dbc23772e0e4f1d8031342809af5"
)
EXPECTED_PLAN22_CONTEXT_FOUNDATION_ID = (
    "ea372e9d7ea13e29e3cebee75c24b39ed981427d64802cf890747be72a644111"
)
EXPECTED_PLAN22_ROUTE_CAMPAIGN_ID = (
    "123c4e8c5552bdc23f3c957d7ba95ead8d3c27b4633fc5b7c878c715f97541bd"
)

# Inherited finite-census and negative controls.  Plan 23 must rebuild and
# check these values before it introduces a new relation alphabet.
EXPECTED_ZERO_OPERATION_COUNT = 30_980
EXPECTED_EXACT_FULL_WITNESS_FIXED_COUNT = 726
EXPECTED_ROUTE_PROPOSAL_COUNT = 479
EXPECTED_SELECTED_CUT_SCIENTIFIC_TIE_COUNT = 238
EXPECTED_RETAINED_OWNER_STATE_COUNT = 0
EXPECTED_STRICT_REPAIR_COUNT = 0
EXPECTED_CO_MINIMAL_LITERAL_CUT_COUNT = 17
EXPECTED_CO_MINIMAL_A_PLUS_CUT_COUNT = 7
EXPECTED_CO_MINIMAL_T_MINUS_CUT_COUNT = 2
EXPECTED_CO_MINIMAL_CLEAN_R2_CUT_COUNT = 8
EXPECTED_R1_CONSUMER_COUNT = 4
EXPECTED_ONE_HOLE_X_COUNT = 4

# Structural sizes, not stored scientific rows.  The live cut set remains the
# authority for which seven operations and witnesses realize these products.
EXPECTED_DIRECT_A_CUT_COUNT = 7
EXPECTED_DIRECT_A_PAIR_COUNT = 21
EXPECTED_DIRECT_A_CONTINUATION_COUNT = 112


__all__ = [
    "EXPECTED_CO_MINIMAL_A_PLUS_CUT_COUNT",
    "EXPECTED_CO_MINIMAL_CLEAN_R2_CUT_COUNT",
    "EXPECTED_CO_MINIMAL_LITERAL_CUT_COUNT",
    "EXPECTED_CO_MINIMAL_T_MINUS_CUT_COUNT",
    "EXPECTED_DIRECT_A_CONTINUATION_COUNT",
    "EXPECTED_DIRECT_A_CUT_COUNT",
    "EXPECTED_DIRECT_A_PAIR_COUNT",
    "EXPECTED_EXACT_FULL_WITNESS_FIXED_COUNT",
    "EXPECTED_OLD_V_CELLS",
    "EXPECTED_ONE_HOLE_X_COUNT",
    "EXPECTED_PLAN22_CONTEXT_FOUNDATION_ID",
    "EXPECTED_PLAN22_INTERFACE_ATLAS_ID",
    "EXPECTED_PLAN22_ROUTE_CAMPAIGN_ID",
    "EXPECTED_RETAINED_OWNER_STATE_COUNT",
    "EXPECTED_R1_CONSUMER_COUNT",
    "EXPECTED_ROUTE_PROPOSAL_COUNT",
    "EXPECTED_SELECTED_CUT_SCIENTIFIC_TIE_COUNT",
    "EXPECTED_SETUP_SHA256",
    "EXPECTED_SOURCE_WEIGHT",
    "EXPECTED_STRICT_REPAIR_COUNT",
    "EXPECTED_ZERO_OPERATION_COUNT",
    "PINNED_SETUP_COMMIT",
    "PROTECTED_M_OWNER",
    "REPAIR_COLLISION_COLUMN",
    "REPAIR_DIRECTION_ID",
    "SOURCE_FUTURE_ID",
]
