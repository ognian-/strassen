#!/usr/bin/env python3
"""Canonical U3 cap-two dictionary, calibration, and candidate verifier."""

from __future__ import annotations

import argparse
from collections import Counter
from functools import lru_cache
import json
from math import comb
from typing import Iterable, Sequence

from gadget_universe import build_universe, gf2_rank, pop


PROFILE_ORDER = ("111", "112", "121", "122", "211", "212", "221", "222")
EXPECTED_INCIDENCE = (72_441, 17_685, 999)
EXPECTED_PROFILES = (729, 2916, 2916, 11664, 2916, 11664, 11664, 46656)
JOINT_CAPACITY = (
    (702, 2700, 2700, 9963, 2700, 9963, 9963, 33750),
    (27, 216, 216, 1674, 216, 1674, 1674, 11988),
    (0, 0, 0, 27, 0, 27, 27, 918),
)


class U3SearchError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise U3SearchError(message)


@lru_cache(maxsize=1)
def dictionary() -> tuple[
    tuple[tuple[frozenset[tuple[int, int]], ...], ...],
    tuple[int, ...],
    int,
    tuple[int, ...],
]:
    """Return columns, expansion masks, target, and naive target columns."""

    gadgets, masks, goal, naive, *_ = build_universe(3, cap=2)
    require(len(gadgets) == len(masks) == 91_125, "U3 dictionary size changed")
    require(pop(goal) == 27 and len(naive) == 27, "U3 target changed")
    return tuple(gadgets), tuple(masks), goal, tuple(naive)


def incidence_formula(n: int) -> tuple[int, int, int]:
    """Return the exact (zero, one, two) goal-incidence bucket sizes."""

    require(type(n) is int and n >= 1, "n must be a positive integer")
    forms = n * n * (n * n + 1) // 2
    two = comb(n**3, 2) + 3 * n * n * (n * n - 1) * comb(n, 2)
    one = n**9 - 2 * two
    return forms**3 - one - two, one, two


def _profile(column: Sequence[Iterable[object]]) -> str:
    return "".join(str(len(factor)) for factor in column)


def summary() -> dict[str, object]:
    """Recompute all small exact facts used to branch the U3 search."""

    gadgets, masks, goal, naive = dictionary()
    incidence = Counter(pop(mask & goal) for mask in masks)
    profiles = Counter(_profile(column) for column in gadgets)
    require(tuple(incidence[i] for i in range(3)) == EXPECTED_INCIDENCE,
            "U3 incidence enumeration disagrees with the theorem")
    require(incidence_formula(3) == EXPECTED_INCIDENCE,
            "U3 incidence formula disagrees with direct enumeration")
    require(tuple(profiles[p] for p in PROFILE_ORDER) == EXPECTED_PROFILES,
            "U3 support-profile counts changed")
    require(gf2_rank(masks) == 729, "U3 expansion map is not surjective")
    joint = tuple(
        tuple(sum(
            1 for column, mask in zip(gadgets, masks)
            if pop(mask & goal) == incidence_count and _profile(column) == profile
        ) for profile in PROFILE_ORDER)
        for incidence_count in range(3)
    )
    require(joint == JOINT_CAPACITY, "U3 joint incidence/profile capacities changed")
    all_columns = 0
    for mask in masks:
        all_columns ^= mask
    return {
        "n": 3,
        "form_count_per_factor": 45,
        "column_count": len(gadgets),
        "column_order": (
            "forms by support size 1 then 2, lexicographic row-major; "
            "column=((A*45)+B)*45+C"
        ),
        "target_weight": pop(goal),
        "naive_column_count": len(naive),
        "syndrome_rank": 729,
        "kernel_dimension": len(masks) - 729,
        "incidence_buckets": list(EXPECTED_INCIDENCE),
        "profile_order": list(PROFILE_ORDER),
        "profile_sizes": list(EXPECTED_PROFILES),
        "joint_capacity": [list(row) for row in JOINT_CAPACITY],
        "minimum_weight_from_incidence": 14,
        "tight_rank23": {"z": 0, "u": 19, "s": 4, "q": 0},
        "all_columns_syndrome": "all_ones" if pop(all_columns) == 729 else pop(all_columns),
    }


def _canonical_indices(indices: Iterable[int]) -> tuple[int, ...]:
    values = tuple(indices)
    require(all(type(index) is int for index in values),
            "candidate indices must be integers")
    require(values == tuple(sorted(set(values))),
            "candidate indices must be sorted and distinct")
    require(all(0 <= index < 91_125 for index in values),
            "candidate index is outside the U3 dictionary")
    return values


def candidate_summary(
    indices: Iterable[int], *, target: str = "phi",
) -> dict[str, object]:
    """Reconstruct a word and check its complete 729-coordinate syndrome."""

    selected = _canonical_indices(indices)
    require(target in {"phi", "complement"}, "target must be phi or complement")
    gadgets, masks, phi, _ = dictionary()
    target_mask = phi if target == "phi" else ((1 << 729) - 1) ^ phi
    syndrome = 0
    incidence = [0, 0, 0]
    profiles = [0] * len(PROFILE_ORDER)
    joint = [[0] * len(PROFILE_ORDER) for _ in range(3)]
    multiplicities = [0] * 729
    for index in selected:
        column = gadgets[index]
        mask = masks[index]
        syndrome ^= mask
        bucket = pop(mask & phi)
        require(bucket <= 2, "cap-two column exceeds incidence two")
        profile_index = PROFILE_ORDER.index(_profile(column))
        incidence[bucket] += 1
        profiles[profile_index] += 1
        joint[bucket][profile_index] += 1
        value = mask
        while value:
            bit = value & -value
            multiplicities[bit.bit_length() - 1] += 1
            value ^= bit

    target_equal = syndrome == target_mask
    q: int | None = None
    if target_equal:
        q = sum(
            (multiplicities[coordinate] - 1) // 2
            if target == "phi" else multiplicities[coordinate] // 2
            for coordinate in range(729) if (phi >> coordinate) & 1
        )
        tau = 27 if target == "phi" else 0
        require(incidence[2] - incidence[0] == tau - len(selected) + 2 * q,
                "candidate violates the incidence identity")

    return {
        "target": target,
        "indices": list(selected),
        "rank": len(selected),
        "target_equal": target_equal,
        "syndrome_weight": pop(syndrome),
        "syndrome_error_weight": pop(syndrome ^ target_mask),
        "incidence": {"z": incidence[0], "u": incidence[1], "s": incidence[2]},
        "q": q,
        "profile_order": list(PROFILE_ORDER),
        "profile_histogram": profiles,
        "joint_incidence_profile": joint,
    }


def _parse_indices(value: str) -> tuple[int, ...]:
    if not value.strip():
        return ()
    try:
        return tuple(int(item) for item in value.split(","))
    except ValueError as exc:
        raise U3SearchError("indices must be a comma-separated integer list") from exc


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("summary", help="recompute the exact U3 dictionary summary")
    verify = commands.add_parser("verify", help="verify a candidate by column indices")
    verify.add_argument("--indices", required=True, help="sorted comma-separated indices")
    verify.add_argument("--target", choices=("phi", "complement"), default="phi")
    args = parser.parse_args(argv)
    result = summary() if args.command == "summary" else candidate_summary(
        _parse_indices(args.indices), target=args.target
    )
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))
    return 0 if args.command == "summary" or result["target_equal"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
