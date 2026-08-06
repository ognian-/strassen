#!/usr/bin/env python3
"""Exact finite checks for the origin-rooted moment formulation (Step 13)."""

from __future__ import annotations

from collections import Counter
from math import comb

from gadget_isotropy import get_u2_isotropy, permute_bits
from gadget_universe import build_universe, pop


GADGET_VARIABLES = 1000
TENSOR_CHECKS = 64
CARRY_BITS_PER_CHECK = 6
TOTAL_VARIABLES = GADGET_VARIABLES + TENSOR_CHECKS * CARRY_BITS_PER_CHECK


class FormulationCheckError(RuntimeError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise FormulationCheckError(message)


def cycle_lengths(permutation: tuple[int, ...]) -> tuple[int, ...]:
    seen = set()
    lengths = []
    for start in range(len(permutation)):
        if start in seen:
            continue
        point = start
        length = 0
        while point not in seen:
            seen.add(point)
            point = permutation[point]
            length += 1
        lengths.append(length)
    return tuple(lengths)


def extended_permutations() -> tuple[tuple[int, ...], ...]:
    """G on x_g and on six carry-bit planes b_{c,j}."""
    action = get_u2_isotropy()
    permutations = []
    for gadget_permutation, tensor_permutation in zip(
            action.gadget_permutations, action.tensor_permutations):
        carry = tuple(
            GADGET_VARIABLES + bit_plane * TENSOR_CHECKS +
            tensor_permutation[coordinate]
            for bit_plane in range(CARRY_BITS_PER_CHECK)
            for coordinate in range(TENSOR_CHECKS)
        )
        permutation = tuple(gadget_permutation) + carry
        require(len(permutation) == TOTAL_VARIABLES and
                len(set(permutation)) == TOTAL_VARIABLES,
                "extended variable action is not bijective")
        permutations.append(permutation)
    require(len(set(permutations)) == 16, "extended action is not faithful of order 16")
    return tuple(permutations)


def verify_carry_encoding() -> None:
    """Parity iff exactly one six-bit carry solves s-Phi=2k."""
    for phi in (0, 1):
        for incidence_sum in range(65):
            lifts = [carry for carry in range(64)
                     if incidence_sum - phi - 2 * carry == 0]
            parity_holds = incidence_sum % 2 == phi
            require(len(lifts) == int(parity_holds),
                    f"carry lift mismatch for sum={incidence_sum}, Phi={phi}")


def verify_row_action() -> None:
    gadgets, masks, goal, _, *_ = build_universe(2, cap=2)
    require(len(gadgets) == GADGET_VARIABLES and pop(goal) == 8,
            "unexpected U2 universe or goal size")
    rows = []
    for coordinate in range(TENSOR_CHECKS):
        row = sum(1 << g for g, mask in enumerate(masks)
                  if (mask >> coordinate) & 1)
        require(pop(row) == 64, "each U2 tensor check must involve 64 gadgets")
        rows.append(row)

    action = get_u2_isotropy()
    for gadget_permutation, tensor_permutation in zip(
            action.gadget_permutations, action.tensor_permutations):
        for coordinate, row in enumerate(rows):
            require(permute_bits(row, gadget_permutation) ==
                    rows[tensor_permutation[coordinate]],
                    "goal-isotropy action does not permute lifted parity equations")


def orbit_counts_through_degree_two() -> tuple[int, int, int]:
    """Burnside counts for squarefree moment monomials of degree 0,1,2."""
    totals = [0, 0, 0]
    profiles = Counter()
    for permutation in extended_permutations():
        cycles = cycle_lengths(permutation)
        fixed_points = cycles.count(1)
        two_cycles = cycles.count(2)
        fixed_subsets = (1, fixed_points, comb(fixed_points, 2) + two_cycles)
        for degree, count in enumerate(fixed_subsets):
            totals[degree] += count
        profiles[tuple(sorted(Counter(cycles).items()))] += 1

    require(all(total % 16 == 0 for total in totals),
            "Burnside degree counts are not integral")
    counts = tuple(total // 16 for total in totals)
    require(counts == (1, 118, 61386),
            f"unexpected degree-0/1/2 orbit counts: {counts}")
    expected_profiles = Counter({
        ((1, 8), (2, 688)): 4,
        ((1, 40), (2, 672)): 3,
        ((1, 88), (2, 648)): 4,
        ((1, 1384),): 1,
        ((2, 4), (4, 344)): 4,
    })
    require(profiles == expected_profiles, "extended-action cycle profiles changed")
    return counts


def main() -> None:
    verify_carry_encoding()
    verify_row_action()
    counts = orbit_counts_through_degree_two()
    print("Step 13 finite formulation checks: PASS")
    print("carry encoding: parity iff one six-bit lift, for all sums 0..64")
    print("U2 rows: 64 checks x 64 gadgets; extended 16-group action verified")
    print(f"variables={TOTAL_VARIABLES}; M_1 dimension={TOTAL_VARIABLES + 1}")
    print(f"moment monomial orbits degree 0/1/2 = {counts}; total={sum(counts)}")


if __name__ == "__main__":
    main()
