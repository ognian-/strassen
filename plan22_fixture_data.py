#!/usr/bin/env python3
"""Small immutable bindings for the Plan-22 interface campaign.

The mathematical rows are always rebuilt from the live Plan-21 compilers.
This module contains only identities and census values that make accidental
scope drift fail loudly; it is not a serialized witness authority.
"""

from __future__ import annotations


SOURCE_FUTURE_ID = (
    "00073c6b5abf48f49c978f01c16454c8e873d2a84ece326856a335e271f4d29a"
)
REPAIR_DIRECTION_ID = (
    "86ec7b1ff8f653df2469c934acd82017a4b176b6e5540526a40e7105fb51a704"
)

EXPECTED_ZERO_OPERATION_COUNT = 30_980
EXPECTED_NONALIAS_CHART_COUNT = 681
EXPECTED_TWO_HOLE_COUNT = 27
EXPECTED_ONE_HOLE_X_COUNT = 4
EXPECTED_JOINT_X_R1_COUNT = 0
EXPECTED_BYPASS_T_R2_COUNT = 1

EXPECTED_TWO_HOLE_COLUMN_HISTOGRAM = (
    ((6_538, 8_563), 1),
    ((8_563, 61_213), 1),
    ((60_763, 60_988), 1),
    ((61_200, 61_205), 1),
    ((61_205, 61_213), 1),
    ((61_210, 61_226), 1),
    ((61_211, 61_231), 1),
    ((61_213, 61_843), 10),
    ((61_213, 61_930), 1),
    ((61_213, 61_931), 4),
    ((61_213, 62_158), 4),
    ((61_348, 62_158), 1),
)

# Exact positive live tensors used by the alternate pinned K4 sector.  The
# edge sign is part of the full factor witness and is checked independently.
EXPECTED_ROLE_TERM_SHA256 = {
    "A_plus": (
        "8e01a3236eff72dc2065dcdab8815ac15ede93a452453036bcc5b5dc64453457"
    ),
    "m_plus": (
        "432ac15c9b72506918a6c5235b76b0099fed15bd38c9fb7b84d975dc98c923b3"
    ),
    "T_minus": (
        "d6029da89ea9a04a68df9c3b2e6e5d479dda9c6f6f06fd5853110830727721a7"
    ),
    "X_plus": (
        "7f8b17c141cae0251a39ad77b53b09e6f1a4afe10e2773743b68fb4e5c694ddb"
    ),
    "R1_minus": (
        "7aa3ff0e5eeb1e17c49a0ea9acb1b0c954a8f3be5ea172627e3d4e8ba2d429a9"
    ),
    "R2_plus": (
        "476dcea0eeaef14cfdc59d934d6eba849093e301fabfc628e2f61dabe1963bf9"
    ),
}

# Frozen from the complete live Phase-2 census.  The compiler remains the
# source of every literal row; these values only make registry drift loud.
EXPECTED_R1_CONSUMER_COUNT = 4
EXPECTED_R2_SUPPLIER_COUNT = 15
EXPECTED_CLEAN_R2_SUPPLIER_COUNT = 14
EXPECTED_A_PLUS_PRODUCER_COUNT = 15
EXPECTED_T_MINUS_PRODUCER_COUNT = 4
EXPECTED_EXACT_FULL_WITNESS_FIXED_COUNT = 726
EXPECTED_INTERFACE_ATLAS_ID = (
    "59f007acf72897a80e18437e06cd4b0164d0dbc23772e0e4f1d8031342809af5"
)


__all__ = [name for name in globals() if name.startswith(("EXPECTED_", "SOURCE_", "REPAIR_"))]
