#!/usr/bin/env python3
"""Independent read-only SymPy/NetworkX controls for Plan 14.

Run only inside Environment A documented by
``/home/ogi/github/poly_complex/SETUP.md``.  SymPy reconstructs the six
unipotent Strassen families from the original factors; NetworkX and SymPy
independently expand the two block controls.  The module writes no cache and
does not import the production symbolic-flow implementation.
"""

from __future__ import annotations

from collections import Counter
from functools import lru_cache
from itertools import combinations, product

try:  # optional outside the shared apoly environment
    import networkx as nx
    import sympy as sp
except ModuleNotFoundError:  # pragma: no cover
    nx = None
    sp = None

from brent import strassen_decomposition
from exact_linalg import Z
from plan14_records import add_sparse
from u3_branch import stable_digest
from u3_plan14_atoms import compile_atom_shell
from u3_plan14_blocks import coordinate_block26_control, sheared_block26_control


class Plan14ApolyCheckError(RuntimeError):
    """An independent Environment-A calculation disagrees."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan14ApolyCheckError(message)


def _require_apoly() -> None:
    _require(nx is not None and sp is not None,
             "run this checker inside the existing read-only apoly environment")


def _factor_matrix(values):
    return sp.Matrix(2, 2, list(values))


def _flatten(matrix):
    return tuple(sp.expand(matrix[row, column])
                 for row in range(2) for column in range(2))


def _transformed_term(term, operand: str, position: tuple[int, int], t):
    identity = sp.eye(2)
    elementary = sp.zeros(2)
    elementary[position] = 1
    positive = identity + t * elementary
    negative = identity - t * elementary
    P = positive if operand == "P" else identity
    Q = positive if operand == "Q" else identity
    R = positive if operand == "R" else identity
    P_inverse = negative if operand == "P" else identity
    Q_inverse = negative if operand == "Q" else identity
    R_inverse = negative if operand == "R" else identity
    U, V, W = map(_factor_matrix, term.factors)
    return (
        _flatten(P_inverse.T * U * Q.T),
        _flatten(Q_inverse.T * V * R.T),
        _flatten(P * W * R_inverse),
    )


def symbolic_flow_control() -> dict[str, object]:
    _require_apoly()
    t = sp.symbols("t")
    source = strassen_decomposition(Z)
    target = {
        coordinate: sp.Integer(value) for coordinate, value in source.expand().entries
    }
    rows = []
    for operand in ("P", "Q", "R"):
        for position in ((0, 1), (1, 0)):
            transformed = tuple(
                _transformed_term(term, operand, position, t)
                for term in source.terms
            )
            expanded = {}
            for factors in transformed:
                for coordinate in product(range(4), repeat=3):
                    value = sp.expand(
                        factors[0][coordinate[0]]
                        * factors[1][coordinate[1]]
                        * factors[2][coordinate[2]]
                    )
                    if value:
                        expanded[coordinate] = sp.expand(
                            expanded.get(coordinate, 0) + value
                        )
            expanded = {coordinate: value for coordinate, value in expanded.items()
                        if sp.expand(value) != 0}
            _require(expanded == target,
                     "SymPy flow expansion failed the Strassen identity")
            generic_profiles = tuple("".join(str(sum(value != 0 for value in factor))
                                               for factor in factors)
                                     for factors in transformed)
            roots = set()
            for factors in transformed:
                for factor in factors:
                    for value in factor:
                        if value != 0:
                            roots.update(sp.solve(sp.Eq(value, 0), t))
            rational_roots = tuple(sorted(int(root) for root in roots
                                          if root.is_Integer))
            _require(rational_roots == (-1, 0),
                     "SymPy internal-flow support walls changed")
            profile_at_zero = tuple("".join(str(sum(
                sp.expand(value.subs(t, 0)) != 0 for value in factor
            )) for factor in factors) for factors in transformed)
            _require(all(all(int(size) <= 2 for size in profile)
                         for profile in profile_at_zero),
                     "t=0 did not return to the cap-two Strassen chart")
            rows.append({
                "operand": operand,
                "position": list(position),
                "generic_profiles": list(generic_profiles),
                "exceptional_parameters": list(rational_roots),
                "t0_profiles": list(profile_at_zero),
                "generic_cap_two": all(all(int(size) <= 2 for size in profile)
                                       for profile in generic_profiles),
            })
    return {
        "kind": "plan14_apoly_symbolic_flow_control",
        "family_count": len(rows),
        "all_coefficientwise_exact": True,
        "all_corner_pure": True,
        "generic_cap_two_count": sum(row["generic_cap_two"] for row in rows),
        "rows": rows,
        "control_sha256": stable_digest(rows),
    }


def _block_expansion(control):
    coefficients = Counter()
    graph = nx.Graph()
    for ordinal, term in enumerate(control.decomposition.terms):
        term_node = ("term", ordinal)
        graph.add_node(term_node, bipartite=0)
        for coordinate, value in term.iter_expanded_entries():
            cell_node = ("cell",) + coordinate
            graph.add_node(cell_node, bipartite=1)
            graph.add_edge(term_node, cell_node, coefficient=int(value))
            coefficients[coordinate] += sp.Integer(value)
            if coefficients[coordinate] == 0:
                del coefficients[coordinate]
    return coefficients, graph


def block_controls_independent_report() -> dict[str, object]:
    _require_apoly()
    target = Counter({(3 * i + j, 3 * j + k, 3 * i + k): sp.Integer(1)
                      for i, j, k in product(range(3), repeat=3)})
    rows = []
    for control in (coordinate_block26_control(), sheared_block26_control()):
        expansion, graph = _block_expansion(control)
        _require(expansion == target,
                 "independent SymPy block expansion missed the U3 target")
        term_nodes = [node for node, data in graph.nodes(data=True)
                      if data["bipartite"] == 0]
        cell_nodes = [node for node, data in graph.nodes(data=True)
                      if data["bipartite"] == 1]
        expected_cells = 39 if control.name == "coordinate-block-26" else 48
        _require(len(term_nodes) == 26 and len(cell_nodes) == expected_cells,
                 "block incidence graph population changed")
        rows.append({
            "name": control.name,
            "term_count": len(term_nodes),
            "active_cell_count": len(cell_nodes),
            "incidence_edge_count": graph.number_of_edges(),
            "component_count": nx.number_connected_components(graph),
            "profile_inventory": [list(item) for item in control.profile_inventory],
            "spatial_inventory": [list(item) for item in control.spatial_inventory],
        })
    return {
        "kind": "plan14_apoly_block_controls",
        "status": "passed",
        "rows": rows,
        "control_sha256": stable_digest(rows),
    }


@lru_cache(maxsize=1)
def compatibility_graph_independent_report() -> dict[str, object]:
    """Rebuild the complete applicable pair graph without its producer.

    The atom compiler supplies literal signed-presentation nodes, playing the
    role of serialized endpoint input.  This route independently applies the
    pair predicate, constructs a NetworkX graph, and replays a deterministic
    exact-boundary sample; it never imports ``u3_plan14_compatibility``.
    """

    _require_apoly()
    nodes = tuple(sorted(
        (node for node in compile_atom_shell().all_nodes
         if node.coordinate_block_applicable),
        key=lambda row: row.node_id,
    ))
    _require(len(nodes) == 840, "independent applicable-node count changed")
    graph = nx.Graph()
    graph.add_nodes_from(node.node_id for node in nodes)
    pair_types = Counter()
    checks = 0
    replayed = 0
    for left, right in combinations(nodes, 2):
        checks += 1
        if set(left.goal_pair) & set(right.goal_pair):
            continue
        if set(left.active_columns) & set(right.active_columns):
            continue
        graph.add_edge(left.node_id, right.node_id)
        pair_types["/".join(sorted((left.origin, right.origin)))] += 1
        if replayed < 96:
            combined_terms = add_sparse(*(
                term.signed_entries
                for node in (left, right) for term in node.terms
            ))
            combined_boundaries = add_sparse(
                left.boundary_entries, right.boundary_entries,
            )
            _require(combined_terms == combined_boundaries,
                     "independent pair boundary replay failed")
            replayed += 1
    degrees = Counter(dict(graph.degree()).values())
    components = tuple(sorted(
        (len(component) for component in nx.connected_components(graph)),
        reverse=True,
    ))
    rows = {
        "node_count": graph.number_of_nodes(),
        "generated_pair_check_count": checks,
        "compatible_pair_count": graph.number_of_edges(),
        "pair_type_counts": dict(sorted(pair_types.items())),
        "degree_histogram": dict(sorted(degrees.items())),
        "component_sizes": list(components),
        "exact_boundary_sample_replays": replayed,
    }
    _require(
        checks == 352_380
        and graph.number_of_edges() == 283_433
        and components == (840,)
        and replayed == 96,
        "independent compatibility graph summary changed",
    )
    return {
        "kind": "plan14_apoly_compatibility_graph_control",
        "status": "passed",
        **rows,
        "control_sha256": stable_digest(rows),
        "production_compatibility_module_imported": False,
        "full_edge_list_serialized": False,
    }


def apoly_report() -> dict[str, object]:
    flow = symbolic_flow_control()
    blocks = block_controls_independent_report()
    compatibility = compatibility_graph_independent_report()
    return {
        "kind": "plan14_apoly_independent_report",
        "status": "passed",
        "environment": "apoly_read_only",
        "symbolic_flows": flow,
        "block_controls": blocks,
        "compatibility_graph": compatibility,
        "neighbor_repository_writes": False,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(apoly_report(), sort_keys=True, indent=2))


__all__ = [
    "Plan14ApolyCheckError", "apoly_report", "block_controls_independent_report",
    "compatibility_graph_independent_report", "nx", "sp",
    "symbolic_flow_control",
]
