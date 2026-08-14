#!/usr/bin/env python3
"""Compact literal inputs for Plan 21's named constructor port.

The Plan-20 component fixture contains 864 recipes.  Plan 21 studies one
named endpoint, so it freezes only that endpoint's compact replay recipe and
the identities which select the exact transport/repair port.  Mathematical
witnesses are rebuilt from factors by :mod:`u3_plan21_grammar`; this module
does not store digest-only substitutes for them.
"""

from __future__ import annotations

from copy import deepcopy
from functools import lru_cache


SOURCE_FUTURE_ID = (
    "00073c6b5abf48f49c978f01c16454c8e873d2a84ece326856a335e271f4d29a"
)
SOURCE_STATE_ID = (
    "b1e7c83177e0046e295cb14797ab5de76e3a73b84fc4078af0138ab2594f53db"
)
SOURCE_CORE_ID = (
    "91ca9f8d3edbc30a3e0ec7a3dbc48df11fc19a84b73fbe4dbe190474625dd2df"
)
COMPONENT_ID = (
    "7a83d0bc23ef910d58966ffd9a0f542d67fc4d320f4bf00b02ce88a4b9a28684"
)
TARGET_TRANSPORT_ID = (
    "0b3324256e5481cc2f822f7cdbbd6b9a9e159d26a8a6c233f6a7853aaeafb79a"
)
REPAIR_DIRECTION_ID = (
    "86ec7b1ff8f653df2469c934acd82017a4b176b6e5540526a40e7105fb51a704"
)
TARGET_GRAMMAR_ROW_PREFIX = "14319a4d"
PRIMITIVE_GRAMMAR_ROW_PREFIX = "05a782bc"

A_COLUMN = 61_213
M_COLUMN = 61_933
T_COLUMN = 61_348
A_TERM_SHA256 = (
    "1bdda8ff349c5223b8afc4a289cf0b3c124c0356cc47e360e696962323cfb1e2"
)
M_TERM_SHA256 = (
    "432ac15c9b72506918a6c5235b76b0099fed15bd38c9fb7b84d975dc98c923b3"
)
T_TERM_SHA256 = (
    "2618081b881117eb4b9cf87c6d7a6ba9728977a71888cd8bee6adfb361e73206"
)
TARGET_BOUNDARY = (
    (261, 1), (288, 1), (293, 1),
    (342, 1), (347, 1), (369, 1),
)
TARGET_SHADOW_CELLS = (288, 293, 369)
EXPECTED_OLD_V_CELLS = (
    261, 276, 277, 285, 286, 288, 293, 330, 331,
    339, 340, 342, 347, 369, 493, 501, 601, 609,
)

# This is the exact full Plan-20 recipe rather than a pointer into its large
# component campaign.  ``replay_recipe`` verifies all redundant identities.
_SOURCE_RECIPE = {
    "actions": [
        "a67c4ff7d950cb735510d333da0d7d657f916a5f3df531afd9660c1285c3e67b",
    ],
    "core": SOURCE_CORE_ID,
    "defect": [
        list(EXPECTED_OLD_V_CELLS), list(EXPECTED_OLD_V_CELLS), [],
    ],
    "demands": [
        "094c9e95dd30134521f94773639bac127bfa8b53ed9b032f01bcfb1ee8143e74",
    ],
    "depth": 3,
    "future": SOURCE_FUTURE_ID,
    "kinds": ["coupled", "cross", "descendant"],
    "lane": "observed_orbit_triple",
    "peak": 28,
    "seeds": [61_933, 68_217, 73_347],
    "state": SOURCE_STATE_ID,
    "steps": [
        [
            "direct_terminal_macro",
            [
                "553aaee7003becb797a8023f9ddbffb07f4c81a698f1826dc880aade60cddee6",
                "8a7b7522a299671614e8ca41360ce52aac77a5c122ee305e0ef841408c652585",
            ],
            [],
            [],
        ],
        [
            "exact_relation",
            [
                "eb72d2b1a5202e12211cd15085188073eb17c6ee2fab84bb90f9d9e2933ec555",
            ],
            ["coupled"],
            [
                "4f967ad8ae46b1dc427cfc6668337530ef850f1fa27ca376b60838d467a7b8a7",
            ],
        ],
        [
            "exact_relation",
            [
                "8af352d360ad1103fe1aadd612fe05cf7806f73a045140ed1c294a00d066494f",
            ],
            ["descendant"],
            [
                "20b2c4664abcbd6db1b1f3e959a499980a73ff02e48b93914a1abcc1f6044e58",
            ],
        ],
        [
            "exact_relation",
            [
                "acf1cab7fc484af7f8ee60b5e3f3e7ec8f5ccafbd47688fb2137bc0e16a94a22",
            ],
            ["descendant"],
            [
                "06ebfe1d234a4135c3a7b39120c59a173770d5877020cb884ab3097de1c0552e",
            ],
        ],
    ],
    "teachers": [
        "4f967ad8ae46b1dc427cfc6668337530ef850f1fa27ca376b60838d467a7b8a7",
    ],
    "weight": 25,
}


def source_recipe() -> dict[str, object]:
    """Return a fresh exact copy of the named source recipe."""

    return deepcopy(_SOURCE_RECIPE)


@lru_cache(maxsize=1)
def replay_named_source() -> object:
    """Replay only Plan 21's named coordinate state."""

    from u3_plan20_component import replay_recipe

    return replay_recipe(source_recipe())


__all__ = [
    "A_COLUMN", "A_TERM_SHA256", "COMPONENT_ID", "EXPECTED_OLD_V_CELLS",
    "M_COLUMN", "M_TERM_SHA256", "PRIMITIVE_GRAMMAR_ROW_PREFIX",
    "REPAIR_DIRECTION_ID", "SOURCE_CORE_ID", "SOURCE_FUTURE_ID",
    "SOURCE_STATE_ID", "T_COLUMN", "TARGET_BOUNDARY",
    "TARGET_GRAMMAR_ROW_PREFIX", "TARGET_SHADOW_CELLS", "TARGET_TRANSPORT_ID",
    "T_TERM_SHA256", "replay_named_source", "source_recipe",
]
