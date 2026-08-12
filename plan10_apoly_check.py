#!/usr/bin/env python3
"""Optional read-only SymPy/NetworkX checks for Plan 10.

Run this file inside the existing ``apoly`` conda environment documented by
``/home/ogi/github/poly_complex/SETUP.md``.  It imports the project in place,
writes no cache or neighbor-repository data, and does not become a dependency
of the core solver.
"""

from __future__ import annotations

from collections import Counter
from itertools import product
import json

try:  # Optional by design: the core environment need not provide either.
    import networkx as nx
    import sympy as sp
except ModuleNotFoundError:  # pragma: no cover - exercised by the core env.
    nx = None
    sp = None

from u3_anchor import anchored_roots
from u3_core_coefficients import compile_coefficient_problem
from u3_j1m6 import problem_from_root, solve_flexible
from u3_margin_core import widened_margin_domains


def _independent_parity_count(domains, rhs_mask: int) -> int:
    """Meet in the middle without consuming the project's pruned DP state."""

    split = len(domains) // 2

    def half(rows) -> Counter[int]:
        return Counter(
            _xor(option.junk_mask for option in choices)
            for choices in product(*(domain.options for domain in rows))
        )

    left = half(domains[:split])
    right = half(domains[split:])
    return sum(count * right.get(parity ^ rhs_mask, 0)
               for parity, count in left.items())


def _xor(values) -> int:
    output = 0
    for value in values:
        output ^= value
    return output


def _matching_control(domains, rhs_mask: int) -> dict[str, object]:
    if nx is None:
        raise RuntimeError("run this checker inside the read-only apoly environment")
    labels = tuple(index for index in range(729) if rhs_mask & (1 << index))
    graph = nx.Graph()
    left = tuple(("cell", cell) for cell in labels)
    right = tuple(("goal", domain.goal) for domain in domains)
    graph.add_nodes_from(left, bipartite=0)
    graph.add_nodes_from(right, bipartite=1)
    for domain in domains:
        reachable = {option.junk_mask.bit_length() - 1
                     for option in domain.options if option.junk_mask}
        for cell in labels:
            if cell in reachable:
                graph.add_edge(("cell", cell), ("goal", domain.goal))
    matching = nx.algorithms.bipartite.maximum_matching(graph, top_nodes=left)
    networkx_feasible = all(node in matching for node in left)
    project = solve_flexible(domains, rhs_mask)
    independent_count = _independent_parity_count(domains, rhs_mask)
    if networkx_feasible != (project.matching_witness is not None):
        raise RuntimeError("NetworkX and the project matching theorem disagree")
    if independent_count != project.solution_count:
        raise RuntimeError("independent group-algebra and project DP counts disagree")
    return {
        "rhs_cells": list(labels),
        "networkx_feasible": networkx_feasible,
        "solution_count": independent_count,
        "project_transitions": project.transitions,
    }


def _coefficient_control() -> dict[str, object]:
    if sp is None:
        raise RuntimeError("run this checker inside the read-only apoly environment")
    root = anchored_roots()[0]
    domains = widened_margin_domains()
    nonlinear = tuple(sorted(
        next(choice.column for choice in domains[goal].nonlinear_choices
             if choice.profile == "222")
        for goal in root.unmatched_goals[:7]
    ))
    flexible = tuple(sorted(
        next(choice.column for choice in domains[goal].flexible_choices
             if choice.profile != "111")
        for goal in root.unmatched_goals[7:]
    ))
    problem = compile_coefficient_problem(
        root.seed_indices, nonlinear, flexible, require_support=False
    )
    rows = sp.Matrix([[sp.Rational(value.numerator, value.denominator)
                       for value in row] for row in problem.affine.rows])
    augmented = rows.row_join(sp.Matrix([
        sp.Rational(value.numerator, value.denominator)
        for value in problem.affine.rhs
    ]))
    rank = int(rows.rank())
    augmented_rank = int(augmented.rank())
    project = problem.affine.solution
    if rank != project.rank or (augmented_rank > rank) != (not project.consistent):
        raise RuntimeError("SymPy and the exact affine occurrence solver disagree")
    return {
        "completion_partition": list(problem.completion_partition),
        "ratio_count": problem.ratio_count,
        "row_count": len(problem.affine.rows),
        "column_count": len(problem.affine.occurrence_order),
        "sympy_rank": rank,
        "sympy_augmented_rank": augmented_rank,
        "consistent": project.consistent,
    }


def check_report() -> dict[str, object]:
    if nx is None or sp is None:
        raise RuntimeError("run this checker inside the read-only apoly environment")
    root = anchored_roots()[0]
    problem = problem_from_root(root)
    domains = problem.flexible_domains[:6]

    # Select three distinct reachable singleton labels greedily, keeping the
    # control literal and deterministic.  The exact count still includes all
    # zero options and all cancelling-pair preimages.
    selected: list[int] = []
    for domain in domains[:3]:
        cell = next(
            option.junk_mask.bit_length() - 1
            for option in domain.options
            if option.junk_mask
            and option.junk_mask.bit_length() - 1 not in selected
        )
        selected.append(cell)
    rhs_mask = sum(1 << cell for cell in selected)
    return {
        "kind": "plan10_apoly_independent_check",
        "environment": "apoly_read_only",
        "networkx_version": nx.__version__,
        "sympy_version": sp.__version__,
        "matching_control": _matching_control(domains, rhs_mask),
        "coefficient_control": _coefficient_control(),
        "neighbor_repository_writes": False,
        "core_solver_dependency_added": False,
        "h8_full_mask_started": False,
    }


def main() -> None:
    print(json.dumps(check_report(), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
