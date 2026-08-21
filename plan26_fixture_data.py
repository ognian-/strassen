#!/usr/bin/env python3
"""Frozen addresses and finite ceilings for Plan 26.

The values below identify the already measured Plan-25/Plan-23 handoff.  They
never manufacture a witness: producers must recover the literal factors from
the live upstream objects and compare them with these addresses.
"""

from __future__ import annotations

from plan25_fixture_data import (
    DIRECT_A_EXPANSION_OPERATION_ID,
    EXCEPTIONAL_ARM_ID,
    EXCEPTIONAL_ENTRANCE_OPERATION_ID,
    EXPECTED_NATIVE_ROOT_COUNT,
    EXPECTED_SERVICE_COUNT,
    NATIVE_M_CONSUMER_OPERATION_ID,
    PLAN25_MODES,
    PROTECTED_M_COLUMN,
    PROTECTED_M_OWNER,
    PROTECTED_M_WITNESS_ID,
    SIGNED_K4_RIGHT_FACE_OPERATION_ID,
)
from plan22_fixture_data import EXPECTED_ROLE_TERM_SHA256
from u3_plan23_synthesis import (
    MAX_RETAINED_INCIDENT_SUPPORTS,
    MAX_SIGNING_CANDIDATES,
    MAX_SUPPORT_ROWS,
)


TARGET_WITNESS_ID = (
    "d6029da89ea9a04a68df9c3b2e6e5d479dda9c6f6f06fd5853110830727721a7"
)
TARGET_COLUMN = 61_348
MINIMUM_OVERLAP_WORD = "221"

R2_WITNESS_ID = EXPECTED_ROLE_TERM_SHA256["R2_plus"]
X_WITNESS_ID = EXPECTED_ROLE_TERM_SHA256["X_plus"]
INVERSE_K4_SERVICE_ID = (
    "585b360a0ced7739c2a1292a617235dd1689365050888c21bfc3d0b8bd18b5d6"
)
INVERSE_K4_OPERATION_ID = (
    "7dcdefc0946c7303dae89a09d5868bcaa227a3958a516097cd3257ac906c89d0"
)

EXPECTED_WEIGHT3_ATOM_COUNT = 3_000
EXPECTED_INCIDENT_SUPPORTS_PER_CORNER = 9
EXPECTED_NONINCIDENT_SUPPORTS_PER_CORNER = 2_991
EXPECTED_CHART_COUNT = 4
EXPECTED_CONTEXT_COUNT = EXPECTED_NATIVE_ROOT_COUNT
EXPECTED_FORMAL_HOLE_CONTROL_COUNT = 144

MAX_NEW_ATOMS = 1
MAX_INHERITED_CONNECTORS = 1


__all__ = [
    name for name in globals()
    if name.startswith((
        "DIRECT_", "EXCEPTIONAL_", "EXPECTED_", "MAX_", "MINIMUM_",
        "NATIVE_", "PLAN25_", "PROTECTED_", "R2_", "SIGNED_",
        "TARGET_", "X_",
    ))
]
