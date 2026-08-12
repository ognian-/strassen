#!/usr/bin/env python3
"""Optional read-only NetworkX/SymPy controls for Plan 11.

Run this file in the existing ``apoly`` environment described by
``/home/ogi/github/poly_complex/SETUP.md``.  It imports this repository in
place, writes neither repository nor environment state, and is not a core
solver dependency.
"""

from __future__ import annotations

from collections import Counter
from itertools import product
import json

try:  # Optional by design in the standard-library solver environment.
    import networkx as nx
    import sympy as sp
except ModuleNotFoundError:  # pragma: no cover
    nx = None
    sp = None

from u3_anchor import anchored_roots
from u3_core_coefficients import compile_coefficient_problem
from u3_j1m6 import problem_from_root, solve_flexible
from u3_j1m7_buffers import root_buffer_catalog
from u3_j1m8_factors import buffer_pair_factor
from u3_margin_core import widened_margin_domains


def _xor(values) -> int:
    output = 0
    for value in values:
        output ^= value
    return output


def _independent_parity_count(domains, rhs_mask: int) -> int:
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
        reachable = {
            option.junk_mask.bit_length() - 1
            for option in domain.options if option.junk_mask
        }
        for cell in labels:
            if cell in reachable:
                graph.add_edge(("cell", cell), ("goal", domain.goal))
    matching = nx.algorithms.bipartite.maximum_matching(graph, top_nodes=left)
    feasible = all(node in matching for node in left)
    project = solve_flexible(domains, rhs_mask)
    independent = _independent_parity_count(domains, rhs_mask)
    if feasible != (project.matching_witness is not None):
        raise RuntimeError("NetworkX and the matching theorem disagree")
    if independent != project.solution_count:
        raise RuntimeError("meet-in-the-middle and flexible DP counts disagree")
    return {
        "rhs_cells": list(labels),
        "networkx_feasible": feasible,
        "solution_count": independent,
    }


def _pair_graph_control() -> dict[str, object]:
    """Independently realize one demanded pair-XOR query as a graph."""

    if nx is None:
        raise RuntimeError("run this checker inside the read-only apoly environment")
    catalog = root_buffer_catalog(0)
    factor = buffer_pair_factor(catalog, catalog.unmatched_goals[:2])
    first = factor.left_buffers[0]
    second = factor.right_buffers[0]
    demand = first.junk_mask ^ second.junk_mask
    graph = nx.Graph()
    left_nodes = tuple(("L", item.column) for item in factor.left_buffers)
    right_nodes = tuple(("R", item.column) for item in factor.right_buffers)
    graph.add_nodes_from(left_nodes, bipartite=0)
    graph.add_nodes_from(right_nodes, bipartite=1)
    for left in factor.left_buffers:
        for right in factor.right_buffers:
            if left.junk_mask ^ right.junk_mask == demand:
                graph.add_edge(("L", left.column), ("R", right.column))
    indexed = factor.query(demand)
    exact = sum(bucket.multiplicity for bucket in indexed)
    if graph.number_of_edges() != exact:
        raise RuntimeError("NetworkX pair graph and XOR index disagree")
    return {
        "goal_pair": list(factor.goals),
        "demand_weight": demand.bit_count(),
        "left_vertices": len(left_nodes),
        "right_vertices": len(right_nodes),
        "edge_count": exact,
        "pair_only_sha256": factor.pair_only_sha256,
    }


def _coefficient_control() -> dict[str, object]:
    if sp is None:
        raise RuntimeError("run this checker inside the read-only apoly environment")
    root = anchored_roots()[0]
    domains = widened_margin_domains()
    nonlinear = tuple(sorted(
        next(choice.column for choice in domains[goal].nonlinear_choices
             if choice.profile == "222")
        for goal in root.unmatched_goals[:8]
    ))
    flexible = tuple(sorted(
        next(choice.column for choice in domains[goal].flexible_choices
             if choice.profile != "111")
        for goal in root.unmatched_goals[8:]
    ))
    problem = compile_coefficient_problem(
        root.seed_indices, nonlinear, flexible, require_support=False
    )
    rows = sp.Matrix([
        [sp.Rational(value.numerator, value.denominator) for value in row]
        for row in problem.affine.rows
    ])
    augmented = rows.row_join(sp.Matrix([
        sp.Rational(value.numerator, value.denominator)
        for value in problem.affine.rhs
    ]))
    rank = int(rows.rank())
    augmented_rank = int(augmented.rank())
    project = problem.affine.solution
    if rank != project.rank or (augmented_rank > rank) != (not project.consistent):
        raise RuntimeError("SymPy and the exact affine solver disagree")
    return {
        "completion_partition": list(problem.completion_partition),
        "ratio_count": problem.ratio_count,
        "row_count": len(problem.affine.rows),
        "column_count": len(problem.affine.occurrence_order),
        "sympy_rank": rank,
        "sympy_augmented_rank": augmented_rank,
        "consistent": project.consistent,
        "unsupported_negative_control": not problem.support_verified,
    }


def check_report() -> dict[str, object]:
    if nx is None or sp is None:
        raise RuntimeError("run this checker inside the read-only apoly environment")
    problem = problem_from_root(anchored_roots()[0])
    domains = problem.flexible_domains[-5:]
    chosen = []
    for domain in domains[:4]:
        cell = next(
            option.junk_mask.bit_length() - 1
            for option in domain.options
            if option.junk_mask
            and option.junk_mask.bit_length() - 1 not in chosen
        )
        chosen.append(cell)
    rhs = sum(1 << cell for cell in chosen)
    return {
        "kind": "plan11_apoly_independent_check",
        "environment": "apoly_read_only",
        "networkx_version": nx.__version__,
        "sympy_version": sp.__version__,
        "five_flexible_matching_control": _matching_control(domains, rhs),
        "pair_graph_control": _pair_graph_control(),
        "coefficient_control": _coefficient_control(),
        "claimed_rational_positives": 0,
        "neighbor_repository_writes": False,
        "environment_mutations": False,
        "core_solver_dependency_added": False,
        "repeated_port_h8_started": False,
    }


def main() -> None:
    print(json.dumps(check_report(), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
