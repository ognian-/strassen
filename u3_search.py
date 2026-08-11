#!/usr/bin/env python3
"""Canonical U3 cap-two dictionary, calibration, and candidate verifier."""

from __future__ import annotations

import argparse
from collections import Counter
from functools import lru_cache
import json
from math import comb
from typing import Iterable, Sequence

from exact_linalg import BaseRing
from gadget_universe import gf2_rank, pop
from tensor_scheme import Decomposition, MatrixFormat, RankOneTerm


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

    # Phase-2 modules and the public search surface share one materialization;
    # this avoids retaining a second 91,125-column dictionary in mixed runs.
    from u3_compiler import raw_dictionary

    gadgets, masks, goal, naive = raw_dictionary()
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


def decomposition_from_indices(
    indices: Iterable[int],
    *,
    ring: BaseRing | None = None,
    entry_signs: Sequence[int] | None = None,
) -> Decomposition:
    """Convert canonical ``U3`` dictionary indices to a typed decomposition.

    ``entry_signs`` uses the dictionary's exact row-major order: selected term,
    then factor ``A/B/C``, then the sorted entries of that factor support.  It
    is deliberately a flat sequence so callers cannot silently drift a sign
    onto a zero coordinate.  Omitting it gives the canonical all-positive
    ``GF(2)`` source presentation.
    """

    selected = _canonical_indices(indices)
    coefficient_ring = BaseRing.prime_field(2) if ring is None else ring
    require(isinstance(coefficient_ring, BaseRing), "ring must be a BaseRing")
    gadgets, _, _, _ = dictionary()
    expected_signs = sum(
        len(form) for index in selected for form in gadgets[index]
    )
    if entry_signs is None:
        signs = (1,) * expected_signs
    else:
        signs = tuple(entry_signs)
        require(len(signs) == expected_signs,
                "entry signs do not match the selected dictionary supports")
        require(all(type(value) is int and value in (-1, 1) for value in signs),
                "entry signs must be exact plus or minus one integers")

    matrix_format = MatrixFormat(3, 3, 3)
    space = matrix_format.tensor_space(coefficient_ring)
    cursor = 0
    terms = []
    for index in selected:
        factors = []
        for factor_index, support in enumerate(gadgets[index]):
            vector = [coefficient_ring.zero] * 9
            for row, column in sorted(support):
                position = matrix_format.flat_index(factor_index, row, column)
                value = coefficient_ring.coerce(signs[cursor])
                cursor += 1
                require(not coefficient_ring.is_zero(value),
                        "an entry sign became zero in the requested ring")
                vector[position] = value
            actual_support = tuple(
                position for position, value in enumerate(vector)
                if not coefficient_ring.is_zero(value)
            )
            expected_support = tuple(
                matrix_format.flat_index(factor_index, row, column)
                for row, column in sorted(support)
            )
            require(actual_support == expected_support,
                    "coefficient/support drift in the U3 adapter")
            factors.append(tuple(vector))
        term = RankOneTerm(space, tuple(factors))
        require(term.is_nonzero, "the U3 adapter produced a zero term")
        terms.append(term)
    require(cursor == len(signs), "unused entry signs in the U3 adapter")
    decomposition = Decomposition(space, tuple(terms))
    require(decomposition.slot_count == len(selected)
            and decomposition.is_nonzero_presentation,
            "the U3 adapter changed the canonical term locus")
    return decomposition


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
    q_goal: int | None = None
    if target_equal:
        q_goal = sum(
            (multiplicities[coordinate] - 1) // 2
            if target == "phi" else multiplicities[coordinate] // 2
            for coordinate in range(729) if (phi >> coordinate) & 1
        )
        tau = 27 if target == "phi" else 0
        require(incidence[2] - incidence[0]
                == tau - len(selected) + 2 * q_goal,
                "candidate violates the incidence identity")

    return {
        "schema": "U3-CANDIDATE-SUMMARY-V2",
        "target": target,
        "indices": list(selected),
        "weight": len(selected),
        "rank": len(selected),
        "rank_compatibility_alias": "weight",
        "target_equal": target_equal,
        "syndrome_weight": pop(syndrome),
        "syndrome_error_weight": pop(syndrome ^ target_mask),
        "incidence": {"z": incidence[0], "u": incidence[1], "s": incidence[2]},
        "q_goal": q_goal,
        "q": q_goal,
        "q_compatibility_alias": "q_goal",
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


def _parse_nonnegative_int(value: str, *, label: str) -> int:
    try:
        parsed = int(value, 0)
    except ValueError as exc:
        raise U3SearchError(f"{label} must be an integer (decimal or 0x-prefixed)") from exc
    require(parsed >= 0, f"{label} must be nonnegative")
    return parsed


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("summary", help="recompute the exact U3 dictionary summary")
    commands.add_parser(
        "compile", help="compile all column annotations and eight local-state tables"
    )
    commands.add_parser(
        "symmetry-check", help="verify the order-1296 target action on every column"
    )
    commands.add_parser(
        "closure-check", help="run direct-recomputation closure-oracle controls"
    )
    moves = commands.add_parser(
        "moves-check", help="verify the orbit-reduced embedded-U2 null-move catalog"
    )
    moves.add_argument(
        "--full-source", action="store_true",
        help="also stream all 931,500 declared-corner source boundaries",
    )
    moves.add_argument("--native-prefix", type=int, default=256)
    moves.add_argument("--native-pair-work-limit", type=int, default=32_768)
    verify = commands.add_parser("verify", help="verify a candidate by column indices")
    verify.add_argument("--indices", required=True, help="sorted comma-separated indices")
    verify.add_argument("--target", choices=("phi", "complement"), default="phi")
    branches = commands.add_parser(
        "branches", help="compile the feasible q_goal=0 scalar branches at one weight"
    )
    branches.add_argument("--weight", type=int, default=23)
    branches.add_argument(
        "--mode",
        choices=("clean-complete", "clean-signable", "gf2-complete"),
        default="clean-complete",
    )
    inventory = commands.add_parser(
        "inventory", help="compile the feasible scalar inventory at one weight"
    )
    inventory.add_argument("--weight", type=int, default=23)
    inventory.add_argument(
        "--mode",
        choices=("clean-complete", "clean-signable", "gf2-complete"),
        default="gf2-complete",
    )
    decode = commands.add_parser(
        "decode", help="decode one deterministic hash/MITM residual interval"
    )
    decode.add_argument("--candidate-indices", required=True,
                        help="sorted comma-separated dictionary indices")
    decode.add_argument("--residual", default="phi",
                        help="phi or a nonnegative decimal/0x integer mask")
    decode.add_argument("--target-weight", type=int, required=True)
    decode.add_argument("--work-bound", type=int, required=True)
    decode.add_argument("--start-ordinal", type=int, default=0,
                        help=(
                            "legacy option now interpreted as a coarse canonical "
                            "probe-list start; use --cursor-json for exact resume"
                        ))
    decode.add_argument("--cursor-json",
                        help="exact serialized hash-decoder resume cursor")
    search = commands.add_parser(
        "search", help="run a deterministic bounded q_goal=0 structural DFS interval"
    )
    search.add_argument("--weight", type=int, default=23)
    search.add_argument("--z", type=int, default=0)
    search.add_argument(
        "--mode",
        choices=("clean-complete", "clean-signable", "gf2-complete"),
        default="clean-complete",
    )
    search.add_argument("--max-nodes", type=int, default=10_000)
    search.add_argument("--max-hits", type=int, default=1)
    search.add_argument(
        "--candidate-indices",
        help="optional sorted restricted domain; omission means all 91,125 columns",
    )
    search.add_argument(
        "--naive27-domain", action="store_true",
        help="use the 27 singleton fixture as an explicitly restricted calibration domain",
    )
    search.add_argument(
        "--cursor-json",
        help="exact end-cursor JSON emitted by an earlier run on this branch/domain",
    )
    gate = commands.add_parser(
        "gate", help="independently verify and realize/export one GF(2) candidate"
    )
    gate.add_argument("--indices", required=True, help="sorted comma-separated indices")
    dirty_export = commands.add_parser(
        "dirty-export",
        help="print the full canonical export for one verified dirty fixed support",
    )
    dirty_export.add_argument("--indices", required=True,
                              help="sorted comma-separated indices")
    args = parser.parse_args(argv)
    if args.command == "summary":
        result = summary()
        status = 0
    elif args.command == "compile":
        from u3_compiler import compiler_summary

        result = compiler_summary()
        status = 0
    elif args.command == "symmetry-check":
        from u3_symmetry import verify_symmetry

        result = verify_symmetry()
        status = 0
    elif args.command == "closure-check":
        from u3_closure import bounded_soundness_check

        result = bounded_soundness_check()
        status = 0
    elif args.command == "moves-check":
        from u3_moves import (
            bounded_native_shell_search,
            build_null_move_catalog,
            verify_full_embedded_source,
        )

        require(0 <= args.native_prefix <= 91_125,
                "native prefix must lie between 0 and 91,125")
        require(args.native_pair_work_limit >= 0,
                "native pair work limit must be nonnegative")
        catalog = build_null_move_catalog()
        result = {
            "catalog": catalog.summary(),
            "native_shell": bounded_native_shell_search(
                range(args.native_prefix),
                pair_work_limit=args.native_pair_work_limit,
            ),
        }
        if args.full_source:
            result["full_embedded_source"] = verify_full_embedded_source()
        status = 0
    elif args.command == "verify":
        result = candidate_summary(_parse_indices(args.indices), target=args.target)
        status = 0 if result["target_equal"] else 1
    elif args.command == "branches":
        from u3_branch import q_goal_zero_strata

        result = {
            "kind": "u3_q_goal_zero_branch_inventory",
            "weight": args.weight,
            "mode": args.mode,
            "branches": [
                value.to_data() for value in q_goal_zero_strata(args.weight, args.mode)
            ],
            "scalar_inventory_only": True,
        }
        status = 0
    elif args.command == "inventory":
        from u3_branch import scalar_inventory

        rows = scalar_inventory(args.weight, args.mode)
        result = {
            "kind": "u3_scalar_branch_inventory",
            "weight": args.weight,
            "mode": args.mode,
            "branches": [value.to_data() for value in rows],
            "q_goal_positive_rows_require_positional_descriptors": any(
                value.q_goal > 0 for value in rows
            ),
            "scalar_inventory_is_not_coverage_certificate": True,
        }
        status = 0
    elif args.command == "decode":
        from u3_completion import HashDecoderCursor, decode_residual

        indices = _parse_indices(args.candidate_indices)
        _, masks, goal, _ = dictionary()
        residual = goal if args.residual == "phi" else _parse_nonnegative_int(
            args.residual, label="residual"
        )
        decode_cursor = None
        if args.cursor_json:
            try:
                decode_cursor = HashDecoderCursor.from_data(
                    json.loads(args.cursor_json)
                )
            except json.JSONDecodeError as exc:
                raise U3SearchError("decoder cursor JSON is malformed") from exc
        require(not (decode_cursor is not None and args.start_ordinal),
                "use either --cursor-json or --start-ordinal")
        outcome = decode_residual(
            indices,
            tuple(masks[index] for index in indices),
            residual,
            args.target_weight,
            args.work_bound,
            start_ordinal=args.start_ordinal,
            cursor=decode_cursor,
        )
        result = outcome.to_data()
        status = 0
    elif args.command == "search":
        from u3_branch import tight_q_goal_zero_branch
        from u3_completion import SearchCursor, bounded_q_goal_zero_search
        from u3_results import build_search_result

        require(not (args.naive27_domain and args.candidate_indices is not None),
                "choose either --naive27-domain or --candidate-indices")
        domain: tuple[int, ...] | None
        if args.naive27_domain:
            domain = tuple(sorted(dictionary()[3]))
        elif args.candidate_indices is not None:
            domain = _parse_indices(args.candidate_indices)
        else:
            domain = None
        cursor = None
        if args.cursor_json:
            try:
                cursor = SearchCursor.from_data(json.loads(args.cursor_json))
            except json.JSONDecodeError as exc:
                raise U3SearchError("cursor JSON is malformed") from exc
        spec = tight_q_goal_zero_branch(
            weight=args.weight, z=args.z, mode=args.mode
        )
        outcome = bounded_q_goal_zero_search(
            spec,
            candidate_indices=domain,
            max_nodes=args.max_nodes,
            max_hits=args.max_hits,
            cursor=cursor,
        )
        result = build_search_result(outcome).to_data()
        status = 0
    elif args.command == "gate":
        from u3_results import gate_candidate

        result = gate_candidate(_parse_indices(args.indices)).to_data()
        status = 0
    else:
        from u3_results import gate_candidate

        gated = gate_candidate(_parse_indices(args.indices))
        require(gated.record["incidence"]["clean"] is False,
                "dirty-export requires a dirty candidate; use gate for clean hits")
        require(gated.lift_export is not None,
                "dirty gate did not retain its canonical export")
        print(gated.lift_export.to_json())
        return 0
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))
    return status


if __name__ == "__main__":
    raise SystemExit(main())
