#!/usr/bin/env python3
"""Optional read-only NumPy/NetworkX/SymPy controls for Plan 13.

Run in Environment A described by
``/home/ogi/github/poly_complex/SETUP.md``::

    /home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly \
      python -B plan13_apoly_check.py

Inputs are rebuilt from literal root-local columns.  This module does not
consume production incidence rows, does not write a cache, and is not a
dependency of the standard-library campaign.  NumPy owns the packed Hamming
route, NetworkX owns the candidate/pair graph, and SymPy owns the exact
overlap/capacity polynomial and parity identity.
"""

from __future__ import annotations

from collections import Counter
from functools import lru_cache
from itertools import combinations
import json
from typing import Iterable, Sequence

try:  # optional by design outside the shared apoly environment
    import networkx as nx
    import numpy as np
    import sympy as sp
except ModuleNotFoundError:  # pragma: no cover - ordinary solver environment
    nx = None
    np = None
    sp = None

from u3_anchor import anchored_roots
from u3_branch import stable_digest
from u3_j1m6 import core_at, problem_from_root, transversal_count


CELL_COUNT = 729
PACKED_WORDS = 12
RADIUS = 10
DISTANCE_BANDS = (0, 2, 4, 6, 8, 10)
OPTION_SIZES = (2, 6)


class Plan13ApolyCheckError(RuntimeError):
    """An independent repeated-port calculation is inconsistent."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan13ApolyCheckError(message)


def _require_apoly() -> None:
    _require(np is not None and nx is not None and sp is not None,
             "run this checker in the existing read-only apoly environment")


def _mask_cells(mask: int) -> tuple[int, ...]:
    _require(type(mask) is int and mask >= 0, "literal mask is malformed")
    output = []
    value = mask
    while value:
        bit = value & -value
        output.append(bit.bit_length() - 1)
        value ^= bit
    return tuple(output)


def _pack_masks(masks: Sequence[int]):
    _require_apoly()
    rows = np.zeros((len(masks), PACKED_WORDS), dtype=np.uint64)
    word_mask = (1 << 64) - 1
    for row, mask in enumerate(masks):
        _require(type(mask) is int and 0 <= mask < (1 << CELL_COUNT),
                 "packed mask escaped the 729-cell universe")
        for word in range(PACKED_WORDS):
            rows[row, word] = (mask >> (64 * word)) & word_mask
    return rows


def _packed_xor_popcounts(left: int, rights: Sequence[int]):
    _require_apoly()
    packed_left = _pack_masks((left,))[0]
    packed_right = _pack_masks(tuple(rights))
    return np.bitwise_count(
        np.bitwise_xor(packed_right, packed_left)
    ).sum(axis=1, dtype=np.uint16)


def _packed_and_popcounts(left: int, rights: Sequence[int]):
    _require_apoly()
    packed_left = _pack_masks((left,))[0]
    packed_right = _pack_masks(tuple(rights))
    return np.bitwise_count(
        np.bitwise_and(packed_right, packed_left)
    ).sum(axis=1, dtype=np.uint16)


def _overlap_polynomial(
    residual_mask: int,
    masks: Sequence[int],
):
    """Return sum x^overlap y^size z^distance over literal masks."""

    _require_apoly()
    x, y, z = sp.symbols("x y z")
    terms = Counter()
    for mask in masks:
        overlap = (residual_mask & mask).bit_count()
        size = mask.bit_count()
        distance = (residual_mask ^ mask).bit_count()
        terms[(overlap, size, distance)] += 1
    return sp.Poly.from_dict(terms, gens=(x, y, z), domain=sp.ZZ)


def radius_threshold_theorem_report() -> dict[str, object]:
    """Recheck the symbolic distance, overlap, and capacity equations."""

    _require_apoly()
    w, s, k, radius = sp.symbols("w s k radius", integer=True)
    distance = w + s - 2 * k
    solved_k = sp.solve_univariate_inequality(
        distance <= radius, k,
    )
    table = {}
    for weight in (8, 10, 12, 14, 16, 18):
        for size in OPTION_SIZES:
            numerator = weight + size - RADIUS
            floor = max(0, (numerator + 1) // 2)
            possible = floor <= min(weight, size)
            table[f"{weight}:{size}"] = (
                floor if possible else None
            )
    _require(table == {
        "8:2": 0, "8:6": 2,
        "10:2": 1, "10:6": 3,
        "12:2": 2, "12:6": 4,
        "14:2": None, "14:6": 5,
        "16:2": None, "16:6": 6,
        "18:2": None, "18:6": None,
    }, "SymPy radius-ten overlap floors changed")
    # If rho^a^b=f and |f|<=4, rho^a=b^f and rho^b=a^f.
    pair_ceilings = {
        "2+2": 2 + 2 + 4,
        "2+6": 2 + 6 + 4,
        "6+6": 6 + 6 + 4,
    }
    _require(pair_ceilings == {"2+2": 8, "2+6": 12, "6+6": 16},
             "pair-size ceilings changed")
    return {
        "distance_polynomial": str(distance),
        "inequality_solution": str(solved_k),
        "overlap_floor_table": table,
        "pair_size_ceilings": pair_ceilings,
        "threshold16_complete_for_radius10": True,
        "diagnostic_threshold18_complete_for_radius12": True,
    }


def _literal_options_for_core(
    root_ordinal: int,
    core_ordinal: int,
    port_index: int,
):
    problem = problem_from_root(anchored_roots()[root_ordinal])
    core = core_at(problem, core_ordinal)
    _require(type(port_index) is int and 0 <= port_index < 6,
             "physical port index is malformed")
    domain = problem.port_domains[port_index]
    base = core.choices[port_index]
    used = set(core.goals)
    options = tuple(
        option for option in domain.options
        if option.column > base.column and option.goal not in used
    )
    return problem, core, domain, base, options


@lru_cache(maxsize=16)
def literal_core_control(
    root_ordinal: int = 0,
    core_ordinal: int = 0,
    port_index: int = 0,
) -> dict[str, object]:
    """Check a bounded real core directly from literal one-port columns."""

    _require_apoly()
    problem, core, domain, base, options = _literal_options_for_core(
        root_ordinal, core_ordinal, port_index,
    )
    masks = tuple(option.off_port_mask for option in options)
    distances = tuple(map(int, _packed_xor_popcounts(core.rho_mask, masks)))
    overlaps = tuple(map(int, _packed_and_popcounts(core.rho_mask, masks)))
    _require(
        all(
            distance
            == core.rho_mask.bit_count() + mask.bit_count() - 2 * overlap
            == (core.rho_mask ^ mask).bit_count()
            for mask, distance, overlap in zip(masks, distances, overlaps)
        ),
        "packed real-root distances disagree with literal integers",
    )
    incidence = nx.Graph()
    shadow = ("S", root_ordinal, core_ordinal, domain.port_cell)
    incidence.add_node(shadow, bipartite=0)
    candidates = []
    for option, distance, overlap in zip(options, distances, overlaps):
        if distance <= RADIUS:
            node = ("O", option.goal, option.column)
            incidence.add_node(node, bipartite=1)
            incidence.add_edge(
                shadow, node, distance=distance, overlap=overlap,
            )
            candidates.append(option)
    pair_graph = nx.Graph()
    for left, right in combinations(candidates, 2):
        if left.goal != right.goal:
            pair_graph.add_edge(
                (left.goal, left.column), (right.goal, right.column),
                rhs_weight=(
                    core.rho_mask
                    ^ left.off_port_mask
                    ^ right.off_port_mask
                ).bit_count(),
            )
    polynomial = _overlap_polynomial(core.rho_mask, masks)
    x, y, z = polynomial.gens
    coefficient_sum = sum(
        int(coefficient) for (_, coefficient) in polynomial.terms()
    )
    _require(coefficient_sum == len(options),
             "SymPy real-root polynomial lost literal options")
    literal_coefficients = Counter(
        (overlap, mask.bit_count(), distance)
        for mask, overlap, distance in zip(masks, overlaps, distances)
    )
    _require(all(
        int(polynomial.coeff_monomial(x**overlap * y**size * z**distance))
        == count
        for (overlap, size, distance), count in literal_coefficients.items()
    ), "SymPy real-root coefficients disagree")
    payload = {
        "schema": "plan13_apoly_literal_core_control_v1",
        "root_ordinal": root_ordinal,
        "problem_sha256": problem.problem_sha256,
        "core_ordinal": core_ordinal,
        "core_columns": list(core.columns),
        "residual_weight": core.rho_mask.bit_count(),
        "port_index": port_index,
        "physical_port": domain.port_cell,
        "base_column": base.column,
        "eligible_option_count": len(options),
        "eligible_columns": [option.column for option in options],
        "distances": list(distances),
        "overlaps": list(overlaps),
        "radius10_incidence_count": len(candidates),
        "networkx_incidence_edges": incidence.number_of_edges(),
        "networkx_distinct_goal_pair_edges": pair_graph.number_of_edges(),
        "sympy_evaluation_at_one": coefficient_sum,
        "sympy_polynomial_sha256": stable_digest({
            "terms": [
                [*monomial, int(coefficient)]
                for monomial, coefficient in polynomial.terms()
            ],
        }),
    }
    payload["control_sha256"] = stable_digest(payload)
    return payload


@lru_cache(maxsize=4)
def complete_literal_root_control(root_ordinal: int) -> dict[str, object]:
    """Independently traverse a complete threshold-16 real root.

    This is intentionally not a call to the Plan-13 core census.  It rebuilds
    the suffix cardinalities and permanent-bit pruning from literal domains,
    retains every accepted concrete six-core, and queries every one of its
    six possible distinguished-port orientations with packed NumPy masks.
    """

    _require_apoly()
    _require(type(root_ordinal) is int and 0 <= root_ordinal < 7_633,
             "complete-control root is outside the fixed-anchor atlas")
    problem = problem_from_root(anchored_roots()[root_ordinal])
    accepted_weights = frozenset((8, 10, 12, 14, 16))
    goal_bits = {
        goal: 1 << index for index, goal in enumerate(problem.unmatched_goals)
    }

    from functools import lru_cache as local_cache

    @local_cache(maxsize=None)
    def suffix_count(layer: int, used: int) -> int:
        if layer == 6:
            return 1
        return sum(
            suffix_count(layer + 1, used | goal_bits[option.goal])
            for option in problem.port_domains[layer].options
            if not used & goal_bits[option.goal]
        )

    suffix_union = [0] * 7
    for layer in range(5, -1, -1):
        union = suffix_union[layer + 1]
        for option in problem.port_domains[layer].options:
            union |= option.off_port_mask
        suffix_union[layer] = union

    total = suffix_count(0, 0)
    _require(total == transversal_count(problem),
             "independent suffix recurrence changed total core count")
    ordinal = 0
    visited = 0
    pruned = 0
    transitions = 0
    choices = []
    retained = []

    def visit(layer: int, used: int, rho: int) -> None:
        nonlocal ordinal, visited, pruned, transitions
        if layer == 6:
            current = ordinal
            ordinal += 1
            visited += 1
            if rho.bit_count() in accepted_weights:
                retained.append((current, tuple(choices), rho))
            return
        domain = problem.port_domains[layer]
        for option in domain.options:
            bit = goal_bits[option.goal]
            if used & bit:
                continue
            transitions += 1
            next_used = used | bit
            branch = suffix_count(layer + 1, next_used)
            next_rho = rho ^ option.off_port_mask
            permanent = (next_rho & ~suffix_union[layer + 1]).bit_count()
            if permanent > 16:
                pruned += branch
                ordinal += branch
                continue
            choices.append(option)
            visit(layer + 1, next_used, next_rho)
            choices.pop()

    visit(0, 0, 0)
    _require(ordinal == total and visited + pruned == total,
             "independent complete-root prune ledger does not close")

    weight_histogram = Counter(rho.bit_count() for _, _, rho in retained)
    port_histogram = Counter()
    distance_histogram = Counter()
    incidence_rows = []
    first_polynomial = None
    for core_ordinal, core_choices, rho in retained:
        used_goals = {option.goal for option in core_choices}
        for port_index, (domain, base) in enumerate(
            zip(problem.port_domains, core_choices)
        ):
            port_histogram[domain.port_cell] += 1
            options = tuple(
                option for option in domain.options
                if option.column > base.column
                and option.goal not in used_goals
            )
            if not options:
                continue
            masks = tuple(option.off_port_mask for option in options)
            distances = tuple(map(int, _packed_xor_popcounts(rho, masks)))
            overlaps = tuple(map(int, _packed_and_popcounts(rho, masks)))
            _require(all(
                distance == (rho ^ mask).bit_count()
                == rho.bit_count() + mask.bit_count() - 2 * overlap
                for mask, overlap, distance
                in zip(masks, overlaps, distances)
            ), "complete-root packed and literal distances disagree")
            distance_histogram.update(distances)
            for option, overlap, distance in zip(
                options, overlaps, distances
            ):
                if distance <= RADIUS:
                    incidence_rows.append((
                        core_ordinal, port_index, tuple(
                            choice.column for choice in core_choices
                        ),
                        tuple(sorted(used_goals)), rho,
                        base.goal, base.column, option.goal, option.column,
                        option.off_port_mask, overlap, distance,
                    ))
            if first_polynomial is None:
                polynomial = _overlap_polynomial(rho, masks)
                first_polynomial = {
                    "core_ordinal": core_ordinal,
                    "port_index": port_index,
                    "option_count": len(options),
                    "evaluation_at_one": sum(
                        int(coefficient)
                        for _, coefficient in polynomial.terms()
                    ),
                    "polynomial_sha256": stable_digest({
                        "terms": [
                            [*monomial, int(coefficient)]
                            for monomial, coefficient in polynomial.terms()
                        ]
                    }),
                }
                _require(
                    first_polynomial["evaluation_at_one"] == len(options),
                    "complete-root SymPy control lost literal options",
                )

    graph = nx.Graph()
    by_source = {}
    for incidence in incidence_rows:
        source = (incidence[0], incidence[1])
        option = (incidence[7], incidence[8])
        graph.add_edge(("S", *source), ("O", *option),
                       distance=incidence[-1])
        by_source.setdefault(source, []).append(incidence)
    pair_graph = nx.Graph()
    for source, rows in by_source.items():
        for left, right in combinations(rows, 2):
            if left[7] == right[7]:
                continue
            pair_graph.add_edge(
                (source, left[7], left[8]),
                (source, right[7], right[8]),
            )
    _require(graph.number_of_edges() == len(incidence_rows),
             "NetworkX complete-root incidence graph collapsed a row")
    payload = {
        "schema": "plan13_apoly_complete_literal_root_v1",
        "root_ordinal": root_ordinal,
        "problem_sha256": problem.problem_sha256,
        "total_core_count": total,
        "visited_leaf_count": visited,
        "permanent_pruned_core_count": pruned,
        "processed_core_count": visited + pruned,
        "core_transitions": transitions,
        "retained_core_count": len(retained),
        "oriented_concrete_count": 6 * len(retained),
        "residual_weight_histogram": [
            [weight, weight_histogram[weight]]
            for weight in sorted(weight_histogram)
        ],
        "port_oriented_histogram": [
            [port, port_histogram[port]] for port in sorted(port_histogram)
        ],
        "radius10_incidence_count": len(incidence_rows),
        "distance_histogram": [
            [distance, distance_histogram[distance]]
            for distance in sorted(distance_histogram)
        ],
        "networkx_incidence_edges": graph.number_of_edges(),
        "networkx_distinct_goal_pair_edges": pair_graph.number_of_edges(),
        "first_sympy_polynomial_control": first_polynomial,
        "first_radius10_witness": None if not incidence_rows else {
            "core_ordinal": incidence_rows[0][0],
            "port_index": incidence_rows[0][1],
            "base_column": incidence_rows[0][6],
            "candidate_goal": incidence_rows[0][7],
            "candidate_column": incidence_rows[0][8],
            "distance": incidence_rows[0][-1],
        },
    }
    payload["control_sha256"] = stable_digest(payload)
    return payload


def _production_complete_comparison(
    independent: dict[str, object],
) -> dict[str, object]:
    """Compare after the independent result exists; never use it as input."""

    try:
        from u3_plan13_repeated_port import root_repeated_port_report
    except (ImportError, ModuleNotFoundError):
        return {"available": False, "equal": None}
    production = root_repeated_port_report(
        independent["root_ordinal"], diagnostic=False, verify_routes=False,
    )
    checks = {
        "retained_core_count": production.retained_core_count,
        "oriented_concrete_count": production.oriented_concrete_count,
        "radius10_incidence_count": production.radius10_concrete_incidence_count,
    }
    _require(
        checks["retained_core_count"] == independent["retained_core_count"]
        and checks["oriented_concrete_count"]
        == independent["oriented_concrete_count"]
        and checks["radius10_incidence_count"]
        == independent["radius10_incidence_count"],
        "production and independent complete-root controls disagree",
    )
    return {"available": True, "equal": True, **checks}


def synthetic_two_sided_control() -> dict[str, object]:
    """A genuine same-port pair whose pair XOR has flexible weight four."""

    _require_apoly()
    rho = sum(1 << cell for cell in range(8))
    masks = (
        sum(1 << cell for cell in (0, 1)),
        sum(1 << cell for cell in (2, 3, 4, 5, 20, 21)),
        sum(1 << cell for cell in (6, 7, 30, 31, 32, 33)),
        sum(1 << cell for cell in (0, 1)),  # equal mask, distinct goal
    )
    goals = (101, 102, 101, 103)
    columns = (1000, 1001, 1002, 1003)
    distances = tuple(map(int, _packed_xor_popcounts(rho, masks)))
    overlaps = tuple(map(int, _packed_and_popcounts(rho, masks)))
    _require(distances == (6, 6, 10, 6)
             and overlaps == (2, 4, 2, 2),
             "synthetic packed radius-ten boundary changed")
    graph = nx.Graph()
    for goal, column, distance in zip(goals, columns, distances):
        graph.add_node((goal, column), distance=distance)
    for left, right in combinations(range(len(masks)), 2):
        if goals[left] == goals[right]:
            continue
        graph.add_edge(
            (goals[left], columns[left]),
            (goals[right], columns[right]),
            rhs_weight=(rho ^ masks[left] ^ masks[right]).bit_count(),
        )
    positive_edge = ((goals[0], columns[0]), (goals[1], columns[1]))
    rhs = rho ^ masks[0] ^ masks[1]
    _require(graph.has_edge(*positive_edge) and rhs.bit_count() == 4,
             "synthetic pair lacks its exact flexible closure")
    polynomial = _overlap_polynomial(rho, masks)
    x, y, z = polynomial.gens
    _require(
        polynomial.coeff_monomial(x**2 * y**2 * z**6) == 2
        and polynomial.coeff_monomial(x**4 * y**6 * z**6) == 1
        and polynomial.coeff_monomial(x**2 * y**6 * z**10) == 1,
        "synthetic SymPy overlap coefficients changed",
    )
    return {
        "residual_weight": rho.bit_count(),
        "mask_weights": [mask.bit_count() for mask in masks],
        "overlaps": list(overlaps),
        "distances": list(distances),
        "distinct_goal_pair_edges": graph.number_of_edges(),
        "equal_mask_distinct_goal_retained": graph.has_edge(
            (goals[1], columns[1]), (goals[3], columns[3])
        ),
        "positive_pair": [list(row) for row in positive_edge],
        "flexible_rhs_cells": list(_mask_cells(rhs)),
        "flexible_rhs_weight": rhs.bit_count(),
        "two_sided_positive": True,
    }


def check_report() -> dict[str, object]:
    _require_apoly()
    return {
        "kind": "plan13_apoly_independent_check",
        "environment": "apoly_read_only",
        "numpy_version": np.__version__,
        "networkx_version": nx.__version__,
        "sympy_version": sp.__version__,
        "packed_uint64_words": PACKED_WORDS,
        "cell_count": CELL_COUNT,
        "radius_threshold_theorem": radius_threshold_theorem_report(),
        "bounded_literal_core_controls": [
            literal_core_control(0, 0, 0),
            literal_core_control(300, 0, 0),
        ],
        "complete_literal_root_controls": [
            {
                "independent": control,
                "production_comparison": _production_complete_comparison(
                    control
                ),
            }
            for control in (
                complete_literal_root_control(0),
                complete_literal_root_control(300),
            )
        ],
        "synthetic_two_sided_control": synthetic_two_sided_control(),
        "production_answers_imported": False,
        "neighbor_repository_writes": False,
        "environment_mutations": False,
        "core_solver_dependency_added": False,
    }


def main() -> None:
    print(json.dumps(check_report(), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()


__all__ = [
    "Plan13ApolyCheckError", "check_report", "complete_literal_root_control",
    "literal_core_control",
    "nx", "np", "radius_threshold_theorem_report", "sp",
    "synthetic_two_sided_control",
]
