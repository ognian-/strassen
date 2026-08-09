#!/usr/bin/env python3
"""Exact syndrome-valid finite censuses for Plan-5 Phase 4.

This module counts the affine target-syndrome coset.  Its numbers are not
ordinary code shells, matroid specializations, or arbitrary-subset counts.
The canonical base calculation is confined to ``build_universe(2, cap=2)``
and the verified 16-element goal-isotropy action.
"""

from __future__ import annotations

import itertools
import json
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from math import comb, factorial
from pathlib import Path
from typing import Iterable

from gadget_isotropy import get_u2_isotropy, permute_bits
from gadget_universe import build_universe, gf2_rank
from tower_meinardus import (
    build_base_group, fixed_points_on_domain, product_action_cycle_histogram,
    wreath_elements,
)


FAMILY = "syndrome-valid coset"
BASE_UNIVERSE_ID = "U2-GF2-SUPPORT-CAP2-1000"
BASE_GROUP_ID = "U2-GF2-GOAL-ISOTROPY-G16"
BASE_MAX_EXACT_WEIGHT = 4
PAIR_PREFLIGHT_CAP = 500_000
PAIR_FRONTIER = comb(1000, 2)
TRIPLE_FRONTIER = comb(1000, 3)
TRIPLE_FRONTIER_CAP = 5_000_000
K2_LEVEL_COLUMNS = 1_000_000
K2_GROUP_ORDER = 16 ** 2 * factorial(2)
REPORT_SCHEMA_VERSION = 1
COVERAGE_COMMANDS = (
    "python p5_phase4_checks.py", "python -O p5_phase4_checks.py",
)


class SyndromeCensusError(ValueError):
    """A census input, certificate, or resource contract is invalid."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SyndromeCensusError(message)


def canonical_json_bytes(value: object) -> bytes:
    # Insertion order is part of the report contract: machine reports declare
    # the family in their first field before any numeric payload.
    return (json.dumps(value, sort_keys=False, indent=2, ensure_ascii=True)
            + "\n").encode("ascii")


def canonical_json_sha256(value: object) -> str:
    return sha256(canonical_json_bytes(value)).hexdigest()


def _strict_int(value: object, label: str, *, lower: int = 0,
                upper: int | None = None) -> int:
    require(type(value) is int and value >= lower,
            f"{label} must be a strict integer >= {lower}")
    if upper is not None:
        require(value <= upper, f"{label} exceeds its hard cap")
    return value


def _admit_mask_domain(masks: object, goal: object) -> tuple[int, ...]:
    require(type(masks) is tuple and 1 <= len(masks) <= 1000,
            "mask domain must be a pre-bounded tuple")
    admitted = []
    for index, mask in enumerate(masks):
        admitted.append(_strict_int(mask, f"mask[{index}]", upper=(1 << 64) - 1))
    _strict_int(goal, "goal", upper=(1 << 64) - 1)
    return tuple(admitted)


def permutation_cycles(permutation: object, degree: int) -> tuple[tuple[int, ...], ...]:
    _strict_int(degree, "permutation degree", lower=1, upper=1_000_000)
    require(type(permutation) is tuple and len(permutation) == degree,
            "point permutation has the wrong exact schema or degree")
    values = tuple(_strict_int(value, "permutation image", upper=degree - 1)
                   for value in permutation)
    require(len(set(values)) == degree, "point permutation is not bijective")
    seen: set[int] = set()
    cycles: list[tuple[int, ...]] = []
    for start in range(degree):
        if start in seen:
            continue
        cycle: list[int] = []
        current = start
        while current not in seen:
            seen.add(current)
            cycle.append(current)
            current = values[current]
        require(current == start, "permutation walk did not close at its start")
        cycles.append(tuple(cycle))
    require(sum(map(len, cycles)) == degree, "cycle decomposition is incomplete")
    return tuple(cycles)


def cycle_histogram(permutation: tuple[int, ...]) -> tuple[tuple[int, int], ...]:
    return tuple(sorted(Counter(map(len, permutation_cycles(
        permutation, len(permutation)))).items()))


def pair_table(masks: object, *, cap: int = PAIR_PREFLIGHT_CAP
               ) -> tuple[dict[int, tuple[tuple[int, int], ...]], dict[str, int]]:
    """Build and independently audit every unordered distinct pair."""
    admitted = _admit_mask_domain(masks, 0)
    _strict_int(cap, "pair preflight cap", lower=1, upper=10_000_000)
    frontier = comb(len(admitted), 2)
    require(frontier <= cap, "unordered-pair frontier exceeds the preflight cap")
    buckets: dict[int, list[tuple[int, int]]] = defaultdict(list)
    endpoint_sum = 0
    endpoint_square_sum = 0
    generated = 0
    for left in range(len(admitted)):
        for right in range(left + 1, len(admitted)):
            buckets[admitted[left] ^ admitted[right]].append((left, right))
            generated += 1
            endpoint_sum += left + right
            endpoint_square_sum += left * left + right * right
    require(generated == frontier, "pair generator missed or duplicated a pair")
    require(endpoint_sum == (len(admitted) - 1) * sum(range(len(admitted))),
            "pair endpoint incidence sum is wrong")
    require(endpoint_square_sum == (len(admitted) - 1) *
            sum(index * index for index in range(len(admitted))),
            "pair endpoint square incidence is wrong")

    audited = 0
    for syndrome, pairs in buckets.items():
        previous = (-1, -1)
        for pair in pairs:
            require(type(pair) is tuple and len(pair) == 2,
                    "pair bucket contains a malformed pair")
            left, right = pair
            require(0 <= left < right < len(admitted),
                    "pair bucket violates distinct ordered endpoints")
            require(pair > previous, "pair bucket order is not deterministic")
            require(admitted[left] ^ admitted[right] == syndrome,
                    "pair was stored under the wrong syndrome")
            previous = pair
            audited += 1
    require(audited == frontier, "independent pair-bucket audit is incomplete")
    frozen = {syndrome: tuple(pairs) for syndrome, pairs in buckets.items()}
    stats = {
        "preflight_cap": cap,
        "frontier": frontier,
        "audited_pairs": audited,
        "xor_bucket_count": len(frozen),
        "maximum_bucket_size": max(map(len, frozen.values()), default=0),
        "endpoint_incidence_sum": endpoint_sum,
        "endpoint_square_incidence_sum": endpoint_square_sum,
    }
    return frozen, stats


def identity_coefficients(masks: object, goal: object, *,
                          cap: int = PAIR_PREFLIGHT_CAP) -> dict[str, object]:
    """Exact W0--W4 coefficients with explicit collision correction."""
    admitted = _admit_mask_domain(masks, goal)
    target = _strict_int(goal, "goal", upper=(1 << 64) - 1)
    pairs, pair_stats = pair_table(admitted, cap=cap)
    mask_to_indices: dict[int, list[int]] = defaultdict(list)
    for index, mask in enumerate(admitted):
        mask_to_indices[mask].append(index)

    w0 = int(target == 0)
    w1 = len(mask_to_indices.get(target, ()))
    w2 = len(pairs.get(target, ()))

    triple_raw = 0
    triple_collisions = 0
    for syndrome, bucket in pairs.items():
        candidates = mask_to_indices.get(target ^ syndrome, ())
        triple_raw += len(bucket) * len(candidates)
        for left, right in bucket:
            triple_collisions += int(left in candidates) + int(right in candidates)
    triple_distinct = triple_raw - triple_collisions
    require(triple_distinct >= 0 and triple_distinct % 3 == 0,
            "singleton/pair collision correction is nonintegral")
    w3 = triple_distinct // 3

    pair_pair_raw = 0
    pair_pair_collisions = 0
    for syndrome, left_bucket in pairs.items():
        right_bucket = pairs.get(target ^ syndrome, ())
        pair_pair_raw += len(left_bucket) * len(right_bucket)
        for left_a, left_b in left_bucket:
            for right_a, right_b in right_bucket:
                if (left_a == right_a or left_a == right_b or
                        left_b == right_a or left_b == right_b):
                    pair_pair_collisions += 1
    pair_pair_distinct = pair_pair_raw - pair_pair_collisions
    require(pair_pair_distinct >= 0 and pair_pair_distinct % 6 == 0,
            "pair/pair collision correction is nonintegral")
    w4 = pair_pair_distinct // 6

    return {
        "coefficients": [w0, w1, w2, w3, w4],
        "pair_arithmetic": pair_stats,
        "weight3_correction": {
            "raw_singleton_pair_matches": triple_raw,
            "rejected_endpoint_collisions": triple_collisions,
            "distinct_matches": triple_distinct,
            "symmetry_divisor": 3,
        },
        "weight4_correction": {
            "raw_ordered_pair_pair_matches": pair_pair_raw,
            "rejected_endpoint_collisions": pair_pair_collisions,
            "disjoint_ordered_matches": pair_pair_distinct,
            "symmetry_divisor": 6,
        },
    }


def _combination_xor_counts(values: tuple[int, ...], choose: int) -> Counter[int]:
    require(type(values) is tuple and all(type(value) is int for value in values),
            "cycle syndromes must be a strict integer tuple")
    _strict_int(choose, "cycle selection size", upper=4)
    output: Counter[int] = Counter()
    for selected in itertools.combinations(values, choose):
        syndrome = 0
        for value in selected:
            syndrome ^= value
        output[syndrome] += 1
    return output


def _weight_partitions(total: int, maximum_part: int) -> tuple[tuple[int, ...], ...]:
    output: list[tuple[int, ...]] = []

    def visit(remaining: int, largest: int, prefix: tuple[int, ...]) -> None:
        if remaining == 0:
            output.append(prefix)
            return
        for part in range(min(largest, remaining), 0, -1):
            visit(remaining - part, part, prefix + (part,))

    visit(total, maximum_part, ())
    return tuple(output)


def fixed_cycle_syndrome_counts(masks: object, goal: object,
                                permutation: object,
                                max_weight: int = BASE_MAX_EXACT_WEIGHT
                                ) -> tuple[int, ...]:
    """Cycle-orbit XOR/weight convolution for a nonidentity group term."""
    admitted = _admit_mask_domain(masks, goal)
    target = _strict_int(goal, "goal", upper=(1 << 64) - 1)
    _strict_int(max_weight, "maximum solved weight", upper=4)
    cycles = permutation_cycles(permutation, len(admitted))
    by_length: dict[int, list[int]] = defaultdict(list)
    for cycle in cycles:
        syndrome = 0
        for index in cycle:
            syndrome ^= admitted[index]
        if len(cycle) <= max_weight:
            by_length[len(cycle)].append(syndrome)

    combination_cache: dict[tuple[int, int], Counter[int]] = {}
    results = []
    for weight in range(max_weight + 1):
        count = 0
        for partition in _weight_partitions(weight, max_weight):
            multiplicities = Counter(partition)
            if any(len(by_length.get(length, ())) < multiplicity
                   for length, multiplicity in multiplicities.items()):
                continue
            factors: list[Counter[int]] = []
            for length, multiplicity in sorted(multiplicities.items()):
                key = (length, multiplicity)
                if key not in combination_cache:
                    combination_cache[key] = _combination_xor_counts(
                        tuple(by_length[length]), multiplicity)
                factors.append(combination_cache[key])
            state: Counter[int] = Counter({0: 1})
            for factor in factors:
                updated: Counter[int] = Counter()
                for left, left_count in state.items():
                    for right, right_count in factor.items():
                        updated[left ^ right] += left_count * right_count
                state = updated
            count += state[target]
        results.append(count)
    return tuple(results)


def _fixed_term_record(index: int, permutation: tuple[int, ...],
                       counts: tuple[int, ...], identity: bool) -> dict[str, object]:
    return {
        "term_id": f"G{index:02d}",
        "identity": identity,
        "cycle_structure": [list(item) for item in cycle_histogram(permutation)],
        "fixed_counts_w0_w4": list(counts),
    }


def base_census() -> dict[str, object]:
    gadgets, raw_masks, goal, naive, *_ = build_universe(2, cap=2)
    masks = tuple(raw_masks)
    require(len(gadgets) == len(masks) == 1000 and len(naive) == 8,
            "canonical U2 support-cap-two universe has the wrong dimensions")
    require(len(set(masks)) == len(masks), "canonical gadget masks are not injective")
    action = get_u2_isotropy()
    require(action.order == 16, "verified goal-isotropy order changed")
    identity_permutation = tuple(range(len(masks)))
    identity = identity_coefficients(masks, goal)
    identity_counts = tuple(identity["coefficients"])
    term_records: list[dict[str, object]] = []
    for index, (gadget_permutation, tensor_permutation) in enumerate(zip(
            action.gadget_permutations, action.tensor_permutations)):
        require(permute_bits(goal, tensor_permutation) == goal,
                "group term does not preserve the target syndrome")
        for source, mask in enumerate(masks):
            require(permute_bits(mask, tensor_permutation) ==
                    masks[gadget_permutation[source]],
                    "group term is not epsilon-equivariant")
        is_identity = gadget_permutation == identity_permutation
        counts = (identity_counts if is_identity else
                  fixed_cycle_syndrome_counts(masks, goal, gadget_permutation))
        term_records.append(_fixed_term_record(
            index, gadget_permutation, counts, is_identity))
    require(sum(bool(record["identity"]) for record in term_records) == 1,
            "base action must have exactly one identity term")
    burnside_sums = [sum(record["fixed_counts_w0_w4"][weight]
                         for record in term_records)
                     for weight in range(5)]
    require(all(total % action.order == 0 for total in burnside_sums),
            "base Burnside sums are not divisible by the group order")
    orbit_counts = [total // action.order for total in burnside_sums]
    require(identity_counts == (0, 0, 0, 0, 0),
            "canonical W0--W4 result changed; inspect the recomputation")
    require(all(total == 0 for total in burnside_sums),
            "a fixed term cannot exceed the independently zero identity term")
    return {
        "universe_id": BASE_UNIVERSE_ID,
        "group_id": BASE_GROUP_ID,
        "dictionary_size": len(masks),
        "tensor_coordinate_count": 64,
        "goal_hex": f"0x{goal:016x}",
        "goal_weight": goal.bit_count(),
        "identity": identity,
        "fixed_terms": term_records,
        "burnside": {
            "group_order": action.order,
            "fixed_term_sums_w0_w4": burnside_sums,
            "orbit_counts_w0_w4": orbit_counts,
            "orbit_partitions_w0_w4": [[], [], [], [], []],
            "stabilizer_sums_w0_w4": burnside_sums,
            "independent_identity_coefficients_w0_w4": list(identity_counts),
        },
        "resource_attempt": {
            "terminal": "EXP_INCONCLUSIVE",
            "disposition": "capped-inconclusive",
            "weights": [5, 6],
            "required_triple_frontier": TRIPLE_FRONTIER,
            "committed_triple_frontier_cap": TRIPLE_FRONTIER_CAP,
            "admitted": TRIPLE_FRONTIER <= TRIPLE_FRONTIER_CAP,
            "unexplored_identity_frontier": {
                "kind": "all unordered distinct triples",
                "count": TRIPLE_FRONTIER,
            },
        },
        "weight7": {
            "disposition": "open",
            "coefficient_known": False,
            "known_leaders_used_in_accounting": False,
            "known_leaders_typing": "upper witnesses only; not the coefficient",
        },
    }


def _apply_subset(subset: int, permutation: tuple[int, ...]) -> int:
    image = 0
    value = subset
    while value:
        bit = value & -value
        image |= 1 << permutation[bit.bit_length() - 1]
        value ^= bit
    return image


def _exhaustive_fixture(masks: tuple[int, ...], goal: int,
                        item_permutations: tuple[tuple[int, ...], ...],
                        bit_permutations: tuple[tuple[int, ...], ...],
                        label: str) -> dict[str, object]:
    require(2 <= len(masks) <= 8 and len(item_permutations) >= 2,
            "toy universe must be reduced with a nontrivial action")
    require(len(item_permutations) == len(bit_permutations),
            "toy action components have different orders")
    degree_bits = max(1, max((mask.bit_length() for mask in masks), default=0),
                      goal.bit_length())
    paired = set(zip(item_permutations, bit_permutations))
    require(len(paired) == len(item_permutations), "toy group has duplicate terms")
    for item, bits in paired:
        permutation_cycles(item, len(masks))
        permutation_cycles(bits, degree_bits)
        require(permute_bits(goal, bits) == goal, "toy goal is not invariant")
        require(all(permute_bits(mask, bits) == masks[item[index]]
                    for index, mask in enumerate(masks)),
                "toy action is not epsilon-equivariant")
    for left_items, left_bits in paired:
        for right_items, right_bits in paired:
            composite = (
                tuple(left_items[right_items[index]] for index in range(len(masks))),
                tuple(left_bits[right_bits[index]] for index in range(degree_bits)),
            )
            require(composite in paired, "toy paired action is not closed")

    identity = identity_coefficients(masks, goal, cap=comb(len(masks), 2))
    # Retain explicit empty W4 even for a three-column toy so every fixture
    # exercises the same solved-weight schema as the canonical calculation.
    exact_by_weight: list[list[int]] = [[] for _ in range(
        max(len(masks), BASE_MAX_EXACT_WEIGHT) + 1)]
    for subset in range(1 << len(masks)):
        syndrome = 0
        for index, mask in enumerate(masks):
            if subset & (1 << index):
                syndrome ^= mask
        if syndrome == goal:
            exact_by_weight[subset.bit_count()].append(subset)
    require(identity["coefficients"] ==
            [len(exact_by_weight[w]) for w in range(5)],
            "toy identity convolution differs from exhaustive enumeration")
    fixed_terms = []
    for index, item in enumerate(item_permutations):
        exhaustive = [sum(_apply_subset(subset, item) == subset
                          for subset in exact_by_weight[weight])
                      for weight in range(5)]
        if item == tuple(range(len(masks))):
            symbolic = tuple(identity["coefficients"])
        else:
            symbolic = fixed_cycle_syndrome_counts(masks, goal, item)
        require(tuple(exhaustive) == symbolic,
                "toy fixed-term convolution differs from exhaustive enumeration")
        fixed_terms.append({
            "term_id": f"{label}-G{index}",
            "cycle_structure": [list(value) for value in cycle_histogram(item)],
            "fixed_counts_w0_w4": exhaustive,
        })

    seen: set[int] = set()
    partitions: list[list[list[int]]] = [[] for _ in range(5)]
    stabilizer_sums = [0] * 5
    for weight in range(5):
        for subset in exact_by_weight[weight]:
            stabilizer_sums[weight] += sum(
                _apply_subset(subset, item) == subset
                for item in item_permutations)
            if subset in seen:
                continue
            orbit = sorted({_apply_subset(subset, item)
                            for item in item_permutations})
            require(all(member in exact_by_weight[weight] for member in orbit),
                    "toy syndrome-valid orbit left its exact slice")
            seen.update(orbit)
            partitions[weight].append(orbit)
    burnside_sums = [sum(term["fixed_counts_w0_w4"][weight]
                         for term in fixed_terms) for weight in range(5)]
    require(stabilizer_sums == burnside_sums,
            "toy stabilizer and Burnside sums disagree")
    require(all(total % len(item_permutations) == 0 for total in burnside_sums),
            "toy Burnside average is nonintegral")
    orbit_counts = [len(partition) for partition in partitions]
    require(orbit_counts == [total // len(item_permutations)
                             for total in burnside_sums],
            "toy orbit partitions disagree with Burnside")
    return {
        "fixture_id": label,
        "dictionary_size": len(masks),
        "group_order": len(item_permutations),
        "goal": goal,
        "identity": identity,
        "fixed_terms": fixed_terms,
        "orbit_counts_w0_w4": orbit_counts,
        "orbit_partitions_w0_w4": partitions,
        "stabilizer_sums_w0_w4": stabilizer_sums,
    }


def toy_regressions() -> list[dict[str, object]]:
    identity3 = (0, 1, 2)
    identity4 = (0, 1, 2, 3)
    fixtures = [
        _exhaustive_fixture(
            (1, 2, 4, 3), 7,
            (identity4, (1, 0, 2, 3)),
            (identity3, (1, 0, 2)), "TOY-C2-W3"),
        _exhaustive_fixture(
            (1, 2, 4, 8), 15,
            (identity4, (1, 0, 3, 2)),
            (identity4, (1, 0, 3, 2)), "TOY-C2-W4"),
        _exhaustive_fixture(
            (1, 2, 4), 7,
            (identity3, (1, 2, 0), (2, 0, 1)),
            (identity3, (1, 2, 0), (2, 0, 1)), "TOY-C3-W3"),
    ]
    require(any(fixture["identity"]["weight3_correction"]["distinct_matches"] > 0
                for fixture in fixtures),
            "toy fixtures did not exercise the weight-three divisor")
    require(any(fixture["identity"]["weight4_correction"]["disjoint_ordered_matches"] > 0
                for fixture in fixtures),
            "toy fixtures did not exercise the weight-four divisor")
    return fixtures


def _target_square_flattening(goal: int) -> tuple[int, ...]:
    rows = [0] * 16
    support = tuple(index for index in range(64) if goal & (1 << index))
    for first in support:
        a1, remainder1 = divmod(first, 16)
        b1, c1 = divmod(remainder1, 4)
        for second in support:
            a2, remainder2 = divmod(second, 16)
            b2, c2 = divmod(remainder2, 4)
            row = a1 * 4 + a2
            column = (((b1 * 4 + b2) * 4 + c1) * 4 + c2)
            rows[row] ^= 1 << column
    return tuple(rows)


def _k2_goal_preserved(labels: tuple[int, int], sigma: tuple[int, int],
                       tensor_permutations: tuple[tuple[int, ...], ...],
                       goal: int) -> bool:
    inverse = [0, 0]
    for source, destination in enumerate(sigma):
        inverse[destination] = source
    support = tuple(index for index in range(64) if goal & (1 << index))
    source_support = set(itertools.product(support, repeat=2))
    image = {
        tuple(tensor_permutations[labels[slot]][point[inverse[slot]]]
              for slot in range(2))
        for point in source_support
    }
    return image == source_support


def k2_certificate() -> dict[str, object]:
    gadgets, raw_masks, goal, *_ = build_universe(2, cap=2)
    masks = tuple(raw_masks)
    action = get_u2_isotropy()
    group = build_base_group(action.gadget_permutations)
    fixed = fixed_points_on_domain(action.gadget_permutations, tuple(range(1000)))
    flattening = _target_square_flattening(goal)
    target_rank = gf2_rank(flattening)
    require(target_rank == 16, "tensor-square target flattening rank is not 16")

    verified_columns = 0
    maximum_column_rank = 0
    minimum_column_rank = 2
    for left in gadgets:
        for right in gadgets:
            a_support = len(left[0]) * len(right[0])
            bc_support = (len(left[1]) * len(right[1]) *
                          len(left[2]) * len(right[2]))
            column_rank = int(a_support > 0 and bc_support > 0)
            require(column_rank == 1,
                    "a level-two product dictionary column is not rank one")
            minimum_column_rank = min(minimum_column_rank, column_rank)
            maximum_column_rank = max(maximum_column_rank, column_rank)
            verified_columns += 1
    require(verified_columns == K2_LEVEL_COLUMNS,
            "level-two product dictionary coverage is incomplete")

    term_records: list[dict[str, object]] = []
    cycle_groups: dict[tuple[tuple[int, int], ...], list[str]] = defaultdict(list)
    for labels, sigma in wreath_elements(group.order, 2):
        require(type(labels) is tuple and len(labels) == 2 and
                type(sigma) is tuple and len(sigma) == 2,
                "wreath term has a malformed exact schema")
        histogram = tuple(sorted(product_action_cycle_histogram(
            labels, sigma, group, fixed, 1000).items()))
        require(sum(length * count for length, count in histogram) ==
                K2_LEVEL_COLUMNS,
                "K2 wreath cycle structure has the wrong degree")
        require(_k2_goal_preserved(labels, sigma, action.tensor_permutations, goal),
                "K2 wreath term does not preserve the tensor-square goal")
        sigma_name = "ID" if sigma == (0, 1) else "SWAP"
        term_id = f"K2-G{labels[0]:02d}-G{labels[1]:02d}-{sigma_name}"
        term_records.append({
            "term_id": term_id,
            "labels": list(labels),
            "slot_permutation": list(sigma),
            "cycle_structure": [list(item) for item in histogram],
            "goal_preserved": True,
            "fixed_counts_w0_w3": [0, 0, 0, 0],
        })
        cycle_groups[histogram].append(term_id)
    require(len(term_records) == K2_GROUP_ORDER and
            len({record["term_id"] for record in term_records}) == K2_GROUP_ORDER,
            "K2 wreath-element coverage is incomplete or duplicated")
    require(target_rank > 3 * maximum_column_rank,
            "flattening certificate does not exclude three columns")
    return {
        "universe_id": "U2-GF2-SUPPORT-CAP2-TENSOR-SQUARE-1000000",
        "group_id": "U2-GF2-G16-WREATH-S2-512",
        "flattening_certificate": {
            "shape": [16, 256],
            "target_rank": target_rank,
            "verified_product_columns": verified_columns,
            "minimum_product_column_rank": minimum_column_rank,
            "maximum_product_column_rank": maximum_column_rank,
            "rank_upper_bound_for_three_columns": 3,
        },
        "term_count": len(term_records),
        "terms": term_records,
        "cycle_type_groups": [
            {
                "cycle_structure": [list(item) for item in histogram],
                "multiplicity": len(term_ids),
                "term_ids": term_ids,
            }
            for histogram, term_ids in sorted(cycle_groups.items())
        ],
        "identity_coefficients_w0_w3": [0, 0, 0, 0],
        "fixed_term_sums_w0_w3": [0, 0, 0, 0],
        "orbit_counts_w0_w3": [0, 0, 0, 0],
        "orbit_partitions_w0_w3": [[], [], [], []],
        "stabilizer_sums_w0_w3": [0, 0, 0, 0],
    }


def coverage_ledger(base: dict[str, object], k2: dict[str, object]) -> dict[str, object]:
    base_term_ids = [record["term_id"] for record in base["fixed_terms"]]
    k2_term_ids = [record["term_id"] for record in k2["terms"]]
    slices = []
    for weight in range(5):
        slices.append({
            "coverage_id": f"BASE-W{weight}", "level": 1, "weight": weight,
            "status": "exact", "commands": list(COVERAGE_COMMANDS),
            "universe_id": BASE_UNIVERSE_ID, "term_domain_id": "BASE-G16",
            "identity_status": "exact", "nonidentity_status": "exact",
            "cap": None, "unexplored_frontier": [],
        })
        slices.append({
            "coverage_id": f"K1-W{weight}", "level": 1, "weight": weight,
            "status": "exact", "commands": list(COVERAGE_COMMANDS),
            "universe_id": "RR-P7-SYNDROME-TOWER-CENSUS/K1-SOLVED-WEIGHTS-UNIVERSE",
            "term_domain_id": "BASE-G16", "identity_status": "exact",
            "nonidentity_status": "exact", "cap": None,
            "unexplored_frontier": [],
        })
    for weight in (5, 6):
        slices.append({
            "coverage_id": f"BASE-W{weight}", "level": 1, "weight": weight,
            "status": "capped-inconclusive",
            "commands": list(COVERAGE_COMMANDS),
            "universe_id": "RR-P0-CENSUS-VALID/U2-GF2-W5-6-UNIVERSE",
            "term_domain_id": "BASE-G16", "identity_status": "capped-inconclusive",
            "nonidentity_status": "open",
            "cap": {"triple_frontier": TRIPLE_FRONTIER_CAP},
            "unexplored_frontier": [{
                "kind": "all unordered distinct triples",
                "count": TRIPLE_FRONTIER,
            }],
        })
    slices.extend((
        {
            "coverage_id": "BASE-W7", "level": 1, "weight": 7,
            "status": "open", "commands": list(COVERAGE_COMMANDS),
            "universe_id": "RR-P0-CENSUS-VALID/U2-GF2-W7-UNIVERSE",
            "term_domain_id": "BASE-G16", "identity_status": "open",
            "nonidentity_status": "open", "cap": None,
            "unexplored_frontier": [{"kind": "complete W7 coefficient", "count": None}],
        },
        {
            "coverage_id": "K1-WGE5", "level": 1, "weight": ">=5",
            "status": "open", "commands": list(COVERAGE_COMMANDS),
            "universe_id": "RR-P7-SYNDROME-TOWER-CENSUS-UNIVERSE",
            "term_domain_id": "BASE-G16", "identity_status": "open",
            "nonidentity_status": "open", "cap": None,
            "unexplored_frontier": [{"kind": "all K1 weights >=5", "count": None}],
        },
    ))
    for weight in range(4):
        slices.append({
            "coverage_id": f"K2-W{weight}", "level": 2, "weight": weight,
            "status": "exact", "commands": list(COVERAGE_COMMANDS),
            "universe_id": "RR-P7-SYNDROME-TOWER-CENSUS/K2-WLE3-UNIVERSE",
            "term_domain_id": "K2-WREATH-512", "identity_status": "exact",
            "nonidentity_status": "exact", "cap": None,
            "unexplored_frontier": [],
        })
    slices.extend((
        {
            "coverage_id": "K2-WGE4", "level": 2, "weight": ">=4",
            "status": "open", "commands": list(COVERAGE_COMMANDS),
            "universe_id": "RR-P7-SYNDROME-TOWER-CENSUS-UNIVERSE",
            "term_domain_id": "K2-WREATH-512", "identity_status": "open",
            "nonidentity_status": "open", "cap": None,
            "unexplored_frontier": [{"kind": "all K2 weights >=4", "count": None}],
        },
        {
            "coverage_id": "KGE3-ALL-WEIGHTS", "level": ">=3", "weight": "all",
            "status": "open", "commands": list(COVERAGE_COMMANDS),
            "universe_id": "RR-P7-SYNDROME-TOWER-CENSUS-UNIVERSE",
            "term_domain_id": "UNREGISTERED-HIGHER-LEVEL", "identity_status": "open", "nonidentity_status": "open",
            "cap": None,
            "unexplored_frontier": [{"kind": "all levels k>=3 and all weights", "count": None}],
        },
    ))
    return {
        "family": FAMILY,
        "schema_version": REPORT_SCHEMA_VERSION,
        "ledger_schema": "P5-COVERAGE-LEDGER-V1",
        "declared_slice_ids": [record["coverage_id"] for record in slices],
        "slices": slices,
        "term_domains": {
            "BASE-G16": {
                "group_order": 16, "identity_term_id": next(
                    record["term_id"] for record in base["fixed_terms"]
                    if record["identity"]),
                "term_ids": base_term_ids,
            },
            "K2-WREATH-512": {
                "group_order": K2_GROUP_ORDER, "term_ids": k2_term_ids,
            },
            "UNREGISTERED-HIGHER-LEVEL": {
                "group_order": None,
                "term_ids": [],
                "reason": "higher-level term domains remain OPEN and undeclared",
            },
        },
    }


@lru_cache(maxsize=1)
def phase4_payloads() -> tuple[dict[str, object], dict[str, object]]:
    base = base_census()
    toys = toy_regressions()
    k2 = k2_certificate()
    coverage = coverage_ledger(base, k2)
    report = {
        "family": FAMILY,
        "schema_version": REPORT_SCHEMA_VERSION,
        "deliverable_id": "P5A-SYNDROME-CENSUS",
        "scope": "GF(2), n=2, support-cap-two affine target-syndrome coset and declared K1/K2 slices",
        "theorem_tag": "[THM P5-SYNDROME-CENSUS/U2-GF2-WLE4-K1-K2]",
        "base": base,
        "toy_regressions": toys,
        "tower": {
            "k1": {
                "mirrors_base_exact_weights": [0, 1, 2, 3, 4],
                "identity_coefficients_w0_w4": base["identity"]["coefficients"],
                "fixed_terms": base["fixed_terms"],
                "burnside": base["burnside"],
                "terminal": "THM",
            },
            "k2": k2,
            "higher_levels": "OPEN",
        },
        "coverage_sha256": canonical_json_sha256(coverage),
        "terminal_records": [
            {
                "row_id": "RR-P0-CENSUS-VALID/U2-GF2-WLE4",
                "terminal": "THM", "parent_promotion": False,
            },
            {
                "row_id": "RR-P0-CENSUS-VALID/U2-GF2-W5-6",
                "terminal": "EXP_INCONCLUSIVE", "parent_promotion": False,
            },
            {
                "row_id": "RR-P7-SYNDROME-TOWER-CENSUS/K1-SOLVED-WEIGHTS",
                "terminal": "THM", "parent_promotion": False,
            },
            {
                "row_id": "RR-P7-SYNDROME-TOWER-CENSUS/K2-WLE3",
                "terminal": "THM", "parent_promotion": False,
            },
        ],
        "open_boundaries": [
            "RR-P0-CENSUS-VALID", "RR-P0-CENSUS-VALID/U2-GF2-W5-6",
            "RR-P0-CENSUS-VALID/U2-GF2-W7",
            "RR-P7-WEIGHT6-CERTIFIED-EXCLUSION/U2-GF2-CHART",
            "P5-SUPPORT-CAP2-EXACT-VALUE/U2-GF2-CHART",
            "RR-P7-ANALYTICAL-WEIGHT6-EXCLUSION",
            "RR-P7-SYNDROME-TOWER-CENSUS", "RR-P7-TOWER-ASYMPTOTICS",
            "all K2 weights >=4 and all tower levels k>=3",
        ],
        "forbidden_promotions": [
            "matroid or code weight enumerator", "field-complete GF(2) rank value",
            "other fields or support caps", "intrinsic or analytical exclusion",
        ],
    }
    return report, coverage


def main() -> None:
    print(FAMILY)
    report, coverage = phase4_payloads()
    base = report["base"]
    k2 = report["tower"]["k2"]
    print("base W0-W4:", *base["identity"]["coefficients"])
    print("base G16 fixed terms and Burnside accounting: PASS")
    print("toy cycle/collision/orbit regressions: PASS")
    print("K1 W0-W4:", *report["tower"]["k1"]["identity_coefficients_w0_w4"])
    print("K2 W0-W3:", *k2["identity_coefficients_w0_w3"],
          f"({k2['term_count']}/512 terms)")
    print(f"W5/W6: EXP_INCONCLUSIVE — triple frontier {TRIPLE_FRONTIER} exceeds "
          f"cap {TRIPLE_FRONTIER_CAP}")
    print("W7 and higher tower slices: OPEN")
    print("coverage slices:", len(coverage["slices"]))


if __name__ == "__main__":
    main()
