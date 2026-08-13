#!/usr/bin/env python3
"""Independent read-only SymPy/NetworkX controls for Plan 15.

The checker consumes the literal objects produced by the Plan-15 compilers;
it does not consume any of their report dictionaries or final booleans.
SymPy independently expands rank-one factors, while NetworkX rebuilds the
exact production hypergraph, retained derivation-prefix graph, and ambiguity
graph.  The neighboring ``poly_complex`` checkout supplies only the already
installed ``apoly`` environment and is never written.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import replace
from functools import lru_cache
from itertools import combinations, product
from typing import Iterable, Sequence

try:  # optional outside the shared Environment-A interpreter
    import networkx as nx
    import sympy as sp
except ModuleNotFoundError:  # pragma: no cover - exercised by normal Python
    nx = None
    sp = None

from plan15_environment import (
    compare_environment_snapshots,
    environment_snapshot,
)
from u3_anchor import fixed_anchor, spatial_class
from u3_branch import stable_digest
from u3_compiler import compile_columns
from u3_deficit_atlas import exact_anchor_stabilizer
from u3_plan15_ambiguity import (
    MAX_AMBIGUITY_PAIRS,
    MAX_AMBIGUITY_PAIRS_PER_LAYER,
    MAX_EXACT_AMBIGUITY_REPLAYS,
    MAX_EXACT_AMBIGUITY_REPLAYS_PER_LAYER,
    compile_ambiguities,
)
from u3_plan15_chart import (
    AbstractParallelItem,
    MAX_CHART_KEYS_PER_DIRECTION,
    MAX_DERIVATION_DEPTH,
    MAX_LIVE_JUNCTION_TERMS,
    MAX_MOLECULE_LEAVES,
    _apply_forward,
    _backward_parallel_bridge,
    _coordinate_parallel_bridge,
    compile_abstract_parallel_chart,
    compile_charts,
)
from u3_plan15_grammar import MAX_FIXED_POINT_DEPTH, compile_grammar
from u3_plan15_signing import (
    compile_signing_overlay,
    compile_targeted_signings,
)
from transition_presentation import load_primary_atoms
from gadget_universe import build_universe


SparseEntries = tuple[tuple[int, int], ...]
TermKey = tuple[int, SparseEntries]
TARGETED_FACTOR_SAMPLE = 128
CHART_BOUNDARY_SAMPLE = 256
AMBIGUITY_FACTOR_SAMPLE = 256
AFFINE_SYSTEM_SAMPLE = 32
ABSTRACT_DAG_SAMPLE = 256


class Plan15ApolyCheckError(RuntimeError):
    """An independent Environment-A reconstruction disagrees."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan15ApolyCheckError(message)


def _require_apoly() -> None:
    _require(nx is not None and sp is not None,
             "run this checker in the existing read-only apoly environment")


def _negate(entries: SparseEntries) -> SparseEntries:
    return tuple((cell, -coefficient) for cell, coefficient in entries)


def _sparse_sum(*values: Iterable[tuple[int, int]]) -> SparseEntries:
    coefficients: Counter[int] = Counter()
    for entries in values:
        for cell, coefficient in entries:
            coefficients[cell] += int(coefficient)
            if coefficients[cell] == 0:
                del coefficients[cell]
    return tuple(sorted(coefficients.items()))


def _difference(
    positive: Iterable[TermKey], negative: Iterable[TermKey],
) -> SparseEntries:
    return _sparse_sum(
        *(entries for _, entries in positive),
        *(_negate(entries) for _, entries in negative),
    )


def _spread_sample(rows: Sequence[object], count: int) -> tuple[object, ...]:
    """Select deterministic evenly spread rows, including both endpoints."""

    if len(rows) <= count:
        return tuple(rows)
    _require(count >= 2, "spread sample needs at least two rows")
    indices = tuple((ordinal * (len(rows) - 1)) // (count - 1)
                    for ordinal in range(count))
    _require(len(set(indices)) == count, "spread sample indices collided")
    return tuple(rows[index] for index in indices)


def _independent_affine_equations(
    atom: tuple[int, int, int], gadgets: Sequence[object],
) -> tuple[tuple[tuple[int, int], ...], int, int]:
    """Rebuild the unit-sign equations from raw local occurrences.

    Variables are one overall sign per slot plus one sign for every
    non-leading factor occurrence.  Each tensor cell in the three expanded
    rank-one terms must have even parity and opposite signs in its two
    occurrences.  This duplicates neither the producer's descriptor builder
    nor its GF(2) solver.
    """

    variables: dict[tuple[object, ...], int] = {}
    reversal = 0
    for slot, local_column in enumerate(atom):
        variables[("overall", slot)] = len(variables)
        reversal |= 1 << variables[("overall", slot)]
        for factor, side in enumerate(gadgets[local_column]):
            for ordinal, coordinate in enumerate(sorted(side)):
                if ordinal:
                    variables[("factor", factor, slot, coordinate)] = len(
                        variables
                    )
    occurrences: dict[tuple[object, ...], list[int]] = defaultdict(list)
    for slot, local_column in enumerate(atom):
        supports = tuple(tuple(sorted(side))
                         for side in gadgets[local_column])
        for coordinates in product(*supports):
            mask = 1 << variables[("overall", slot)]
            for factor, coordinate in enumerate(coordinates):
                ordinal = supports[factor].index(coordinate)
                if ordinal:
                    mask ^= 1 << variables[
                        ("factor", factor, slot, coordinate)
                    ]
            occurrences[coordinates].append(mask)
    equations = []
    for cell, masks in sorted(occurrences.items()):
        _require(len(masks) in {0, 2},
                 "sampled atom is not a pair-cancellation support")
        if masks:
            # The two coefficients must have opposite signs.
            equations.append((masks[0] ^ masks[1], 1))
    return tuple(equations), len(variables), reversal


def _independent_local_relation_key(
    atom: tuple[int, int, int], gadgets: Sequence[object], solution: int,
) -> tuple[SparseEntries, ...]:
    """Expand one raw bit assignment in the local 4x4x4 tensor cube."""

    variables: dict[tuple[object, ...], int] = {}
    for slot, local_column in enumerate(atom):
        variables[("overall", slot)] = len(variables)
        for factor, side in enumerate(gadgets[local_column]):
            for ordinal, coordinate in enumerate(sorted(side)):
                if ordinal:
                    variables[("factor", factor, slot, coordinate)] = len(
                        variables
                    )
    entries = []
    for slot, local_column in enumerate(atom):
        supports = tuple(tuple(sorted(side))
                         for side in gadgets[local_column])
        coefficient = -1 if (
            (solution >> variables[("overall", slot)]) & 1
        ) else 1
        term = []
        for coordinates in product(*supports):
            value = coefficient
            for factor, coordinate in enumerate(coordinates):
                key = ("factor", factor, slot, coordinate)
                if key in variables and ((solution >> variables[key]) & 1):
                    value *= -1
            cell = tuple(2 * row + column for row, column in coordinates)
            flat = 16 * cell[0] + 4 * cell[1] + cell[2]
            term.append((flat, value))
        entries.append(tuple(sorted(term)))
    direct = tuple(sorted(entries))
    reverse = tuple(sorted(_negate(term) for term in direct))
    return min(direct, reverse)


def _producer_local_relation_key(
    relation, corner: tuple[tuple[int, int], tuple[int, int], tuple[int, int]],
) -> tuple[SparseEntries, ...]:
    inverse = []
    for local_a in range(4):
        for local_b in range(4):
            for local_c in range(4):
                a_row, a_column = divmod(local_a, 2)
                b_row, b_column = divmod(local_b, 2)
                c_row, c_column = divmod(local_c, 2)
                global_a = 3 * corner[0][a_row] + corner[1][a_column]
                global_b = 3 * corner[1][b_row] + corner[2][b_column]
                global_c = 3 * corner[0][c_row] + corner[2][c_column]
                global_cell = 81 * global_a + 9 * global_b + global_c
                local_cell = 16 * local_a + 4 * local_b + local_c
                inverse.append((global_cell, local_cell))
    mapping = dict(inverse)
    entries = tuple(sorted(tuple(sorted(
        (mapping[cell], coefficient)
        for cell, coefficient in term.signed_entries
    )) for term in relation.terms))
    reverse = tuple(sorted(_negate(term) for term in entries))
    return min(entries, reverse)


def _independent_affine_classes(
    equations: Sequence[tuple[int, int]], variable_count: int,
    reversal: int,
) -> tuple[int, ...]:
    solutions = tuple(
        value for value in range(1 << variable_count)
        if all(((mask & value).bit_count() & 1) == rhs
               for mask, rhs in equations)
    )
    _require(solutions, "independent affine system is inconsistent")
    # Simultaneous reversal toggles exactly the three overall variables,
    # which occupy indices 0 and then each subsequent slot's first variable.
    # Infer it as the unique nonzero vector v for which s^v is also a
    # solution for every s and which changes all three tensor coefficients.
    solution_set = set(solutions)
    _require(reversal.bit_count() == 3
             and all((value ^ reversal) in solution_set
                     for value in solutions),
             "raw global-reversal mask does not preserve the fibre")
    classes = tuple(sorted({min(value, value ^ reversal)
                            for value in solutions}))
    return classes


def _sympy_expand_term(term, *, signed: bool) -> SparseEntries:
    """Expand three literal length-nine factors without tensor helpers."""

    _require_apoly()
    supports = [
        tuple((index, sp.Integer(value)) for index, value in enumerate(factor)
              if value)
        for factor in term.factors
    ]
    coefficient = sp.Integer(term.presentation_sign if signed else 1)
    output = []
    for ia, a_value in supports[0]:
        for ib, b_value in supports[1]:
            for ic, c_value in supports[2]:
                value = sp.expand(coefficient * a_value * b_value * c_value)
                if value:
                    _require(value.is_Integer,
                             "rank-one factor expansion ceased to be integral")
                    output.append((81 * ia + 9 * ib + ic, int(value)))
    return tuple(sorted(output))


def _literal_live_key(term) -> TermKey:
    """Derive a live rank-one tensor from factors, ignoring arrow side."""

    return term.column_index, term.unsigned_entries


def _literal_production_sides(production) -> tuple[
    tuple[TermKey, ...], tuple[TermKey, ...]
]:
    required = tuple(sorted(
        _literal_live_key(term) for term in production.terms
        if term.presentation_sign == -1
    ))
    produced = tuple(sorted(
        _literal_live_key(term) for term in production.terms
        if term.presentation_sign == 1
    ))
    _require(required and produced,
             "literal production has an empty source or target")
    _require(len(required) == len(set(required))
             and len(produced) == len(set(produced)),
             "literal production repeats an exact term on one side")
    boundary = _sparse_sum(*(
        term.unsigned_entries if term.presentation_sign == 1
        else _negate(term.unsigned_entries)
        for term in production.terms
    ))
    _require(boundary == production.boundary_entries,
             "literal production terms do not replay its boundary")
    _require(required == production.required_terms
             and produced == production.produced_terms,
             "independent source/target extraction disagrees")
    return required, produced


@lru_cache(maxsize=1)
def signing_independent_report() -> dict[str, object]:
    """Replay overlay, transport, symmetry, and targeted signing literals."""

    _require_apoly()
    overlay = compile_signing_overlay()
    targeted = compile_targeted_signings()
    _require(len(overlay.embedded_lifts) == len(overlay.transports) == 96,
             "coherent overlay population changed")

    lift_expansions = 0
    for lift in overlay.embedded_lifts:
        signed = []
        for term in lift.terms:
            unsigned = _sympy_expand_term(term, signed=False)
            _require(unsigned == term.unsigned_entries,
                     "SymPy disagrees with an embedded-lift factor witness")
            signed.append(_sympy_expand_term(term, signed=True))
            lift_expansions += 1
        _require(_sparse_sum(*signed) == (),
                 "SymPy found a nonzero embedded lift")

    transport_expansions = 0
    for transport in overlay.transports:
        signed = []
        for term in transport.terms:
            unsigned = _sympy_expand_term(term, signed=False)
            _require(unsigned == term.unsigned_entries,
                     "SymPy disagrees with a transport factor witness")
            signed.append(_sympy_expand_term(term, signed=True))
            transport_expansions += 1
        _require(_sparse_sum(*signed) == transport.boundary_entries,
                 "SymPy transport expansion missed its open boundary")

    # This is deliberately a cell-level action, independent of the factor
    # transformation routine that constructed the overlay.
    group = exact_anchor_stabilizer()
    by_support = {lift.support_columns: lift
                  for lift in overlay.embedded_lifts}
    _require(len(group) == 6 and len(by_support) == 96,
             "exact symmetry control has the wrong population")
    symmetry_checks = 0
    symmetry_violations = 0
    for lift in overlay.embedded_lifts:
        for element in group:
            permutation = element.cell_permutation()
            image_support = tuple(sorted(
                element.column_image(column)
                for column in lift.support_columns
            ))
            target = by_support.get(image_support)
            image_relation = tuple(sorted(
                tuple(sorted((permutation[cell], coefficient)
                             for cell, coefficient in term.signed_entries))
                for term in lift.terms
            ))
            target_relation = (() if target is None else tuple(sorted(
                term.signed_entries for term in target.terms
            )))
            symmetry_checks += 1
            if target is None or image_relation != target_relation:
                symmetry_violations += 1
    _require((symmetry_checks, symmetry_violations) == (576, 0),
             "literal cell action broke overlay equivariance")

    relation_groups = Counter(
        (row.source_corner_ordinal, row.local_atom_index)
        for row in targeted.relations
    )
    class_histogram = Counter(relation_groups.values())
    _require(len(relation_groups) == 792
             and class_histogram == Counter({8: 288, 16: 504}),
             "targeted signing classes do not cover the measured supports")
    atoms = load_primary_atoms()
    gadgets, *_ = build_universe(2, cap=2)
    support_keys = tuple(sorted(relation_groups))
    affine_sample = _spread_sample(support_keys, AFFINE_SYSTEM_SAMPLE)
    affine_class_histogram: Counter[int] = Counter()
    affine_system_ids = []
    for corner_ordinal, atom_index in affine_sample:
        equations, variable_count, reversal = _independent_affine_equations(
            atoms[atom_index], gadgets,
        )
        classes = _independent_affine_classes(
            equations, variable_count, reversal,
        )
        expected_count = relation_groups[(corner_ordinal, atom_index)]
        _require((variable_count, len(classes)) in {(10, 8), (12, 16)}
                 and len(classes) == expected_count,
                 "independent affine class population disagrees")
        _require(reversal.bit_count() == 3,
                 "independent reversal does not toggle three coefficients")
        affine_class_histogram[len(classes)] += 1
        independent_keys = {
            _independent_local_relation_key(
                atoms[atom_index], gadgets, solution,
            ) for solution in classes
        }
        # Producer relations live in their selected U3 corner.  Remap them
        # with that actual corner before comparing canonical local tensors.
        source_corner = next(
            lift.source_corner for lift in overlay.embedded_lifts
            if lift.source_corner_ordinal == corner_ordinal
        )
        producer_keys = {
            _producer_local_relation_key(relation, source_corner)
            for relation in targeted.relations
            if relation.source_corner_ordinal == corner_ordinal
            and relation.local_atom_index == atom_index
        }
        _require(independent_keys == producer_keys,
                 "independent affine canonical class set disagrees")
        affine_system_ids.append(stable_digest({
            "corner_ordinal": corner_ordinal,
            "atom_index": atom_index,
            "equations": [list(row) for row in equations],
            "variable_count": variable_count,
            "reversal": reversal,
            "classes": list(classes),
        }))
    # Every literal census relation is checked sparsely; a deterministic
    # spread is additionally rebuilt coefficientwise from its factors.
    _require(all(
        _sparse_sum(*(term.signed_entries for term in relation.terms)) == ()
        for relation in targeted.relations
    ), "targeted census contains a nonzero literal relation")
    sample = _spread_sample(targeted.relations, TARGETED_FACTOR_SAMPLE)
    sample_ids = []
    targeted_factor_expansions = 0
    for relation in sample:
        signed = []
        sample_ids.append(relation.relation_id)
        for term in relation.terms:
            unsigned = _sympy_expand_term(term, signed=False)
            _require(unsigned == term.unsigned_entries,
                     "SymPy disagrees with a targeted signing witness")
            signed.append(_sympy_expand_term(term, signed=True))
            targeted_factor_expansions += 1
        _require(_sparse_sum(*signed) == (),
                 "sampled targeted signing is not zero in SymPy")

    transports = {row.transport_id: row for row in overlay.transports}
    for incidence in targeted.incidences:
        transport = transports[incidence.demand_transport_id]
        endpoint = next(
            term for term in incidence.terms
            if term.column_index == incidence.demanded_column
        )
        _require(endpoint.signed_entries
                 == _negate(transport.junction_source_entries),
                 "targeted incidence is only support-equal to its demand")
        _require(_sparse_sum(*(term.signed_entries
                              for term in incidence.terms)) == (),
                 "targeted endpoint incidence is not an exact zero relation")

    rows = {
        "overlay_lift_count": len(overlay.embedded_lifts),
        "transport_count": len(overlay.transports),
        "lift_sympy_factor_expansion_count": lift_expansions,
        "transport_sympy_factor_expansion_count": transport_expansions,
        "literal_symmetry_action_check_count": symmetry_checks,
        "literal_symmetry_action_violation_count": symmetry_violations,
        "targeted_relation_count": len(targeted.relations),
        "targeted_support_count": len(relation_groups),
        "targeted_classes_per_support_histogram": dict(sorted(
            class_histogram.items()
        )),
        "targeted_factor_sample_count": len(sample),
        "targeted_factor_expansion_count": targeted_factor_expansions,
        "targeted_factor_sample_sha256": stable_digest(sample_ids),
        "independent_affine_system_sample_count": len(affine_sample),
        "independent_affine_class_histogram": dict(sorted(
            affine_class_histogram.items()
        )),
        "independent_affine_system_sample_sha256": stable_digest(
            affine_system_ids
        ),
        "exact_targeted_endpoint_incidence_count": len(targeted.incidences),
        "direct_entry_count": sum(
            row.classification == "direct_entry"
            for row in targeted.incidences
        ),
    }
    return {
        "kind": "plan15_apoly_literal_signing_control",
        "status": "passed",
        **rows,
        "control_sha256": stable_digest(rows),
        "production_report_dictionary_imported": False,
    }


@lru_cache(maxsize=1)
def grammar_hypergraph_independent_report() -> dict[str, object]:
    """Rebuild the production hypergraph and the bounded endpoint operator."""

    _require_apoly()
    grammar = compile_grammar()
    graph = nx.DiGraph()
    literal_sides = {}
    kind_counts = Counter()
    required_edges = 0
    produced_edges = 0
    for production in grammar.productions:
        required, produced = _literal_production_sides(production)
        literal_sides[production.production_id] = (required, produced)
        kind_counts[production.kind] += 1
        production_node = ("production", production.production_id)
        graph.add_node(production_node, kind="production")
        for term in required:
            term_node = ("term", term)
            graph.add_node(term_node, kind="term")
            graph.add_edge(term_node, production_node, side="required")
            required_edges += 1
        for term in produced:
            term_node = ("term", term)
            graph.add_node(term_node, kind="term")
            graph.add_edge(production_node, term_node, side="produced")
            produced_edges += 1

    forward_seen = set(grammar.root_terms)
    forward_layers = []
    for _ in range(MAX_FIXED_POINT_DEPTH):
        added = {
            term
            for production_id, (required, produced) in literal_sides.items()
            if set(required) <= forward_seen
            for term in produced if term not in forward_seen
        }
        forward_layers.append(tuple(sorted(added)))
        forward_seen |= added
    backward_seen = set(grammar.demanded_terms)
    backward_layers = []
    for _ in range(MAX_FIXED_POINT_DEPTH):
        added = {
            term
            for production_id, (required, produced) in literal_sides.items()
            if set(produced) & backward_seen
            for term in required if term not in backward_seen
        }
        backward_layers.append(tuple(sorted(added)))
        backward_seen |= added
    relevant_ids = tuple(sorted(
        production_id for production_id, (required, produced)
        in literal_sides.items()
        if set(required) <= forward_seen and set(produced) & backward_seen
    ))
    reached = tuple(sorted(set(grammar.demanded_terms) & forward_seen))
    _require(tuple(forward_layers) == grammar.forward_layers,
             "independent forward fixed point disagrees")
    _require(tuple(backward_layers) == grammar.backward_layers,
             "independent backward fixed point disagrees")
    _require(relevant_ids == grammar.relevant_production_ids,
             "independent relevance cone disagrees")
    _require(reached == grammar.structurally_reachable_demands,
             "independent reachable-demand set disagrees")

    term_nodes = sum(data["kind"] == "term"
                     for _, data in graph.nodes(data=True))
    production_nodes = graph.number_of_nodes() - term_nodes
    _require(production_nodes == len(grammar.productions)
             and graph.number_of_edges() == required_edges + produced_edges,
             "NetworkX hypergraph lost a literal incidence")
    components = tuple(sorted(
        (len(component) for component
         in nx.weakly_connected_components(graph)), reverse=True,
    ))
    rows = {
        "production_count": production_nodes,
        "production_kind_counts": dict(sorted(kind_counts.items())),
        "term_node_count": term_nodes,
        "required_incidence_count": required_edges,
        "produced_incidence_count": produced_edges,
        "hypergraph_edge_count": graph.number_of_edges(),
        "weak_component_count": len(components),
        "largest_weak_component_size": components[0],
        "forward_new_term_counts": [len(layer) for layer in forward_layers],
        "backward_new_term_counts": [len(layer) for layer in backward_layers],
        "relevant_production_count": len(relevant_ids),
        "structurally_reachable_demand_count": len(reached),
        "structurally_unreachable_demand_count": (
            len(grammar.demanded_terms) - len(reached)
        ),
    }
    return {
        "kind": "plan15_apoly_exact_production_hypergraph_control",
        "status": "passed",
        **rows,
        "control_sha256": stable_digest(rows),
        "production_report_dictionary_imported": False,
    }


def _state_sample(states: Sequence[object], count: int) -> tuple[object, ...]:
    ordered = tuple(sorted(states, key=lambda row: row.state_id))
    return _spread_sample(ordered, min(count, len(ordered)))


def _literal_junction_component_count(
    derivation: Sequence[str], productions: dict[str, object],
) -> int:
    """Count exact endpoint-incidence components without chart helpers."""

    records = compile_columns()
    graph = nx.Graph()
    endpoint_owners = defaultdict(list)
    junction_nodes = set()
    for ordinal, production_id in enumerate(derivation):
        production = productions[production_id]
        required, produced = _literal_production_sides(production)
        graph.add_node(ordinal)
        endpoints = set(required) | set(produced)
        if any(spatial_class(records[column]) == "junction"
               for column, _ in endpoints):
            junction_nodes.add(ordinal)
        for endpoint in endpoints:
            for owner in endpoint_owners[endpoint]:
                graph.add_edge(owner, ordinal)
            endpoint_owners[endpoint].append(ordinal)
    if not derivation:
        return 0
    return sum(bool(set(component) & junction_nodes)
               for component in nx.connected_components(graph))


def _independent_frontier_successor(
    grammar, chart, *, frontier_override=None,
) -> tuple[object, ...]:
    """Rebuild the valid state intentionally left beyond the forward cap."""

    frontier = (chart.forward_frontier if frontier_override is None
                else frontier_override)
    _require(frontier is not None and frontier.reason == "application_key_cap",
             "forward chart did not retain an application-key frontier")
    states = {row.state_id: row for row in chart.forward_states}
    productions = {row.production_id: row for row in grammar.productions}
    state = states.get(frontier.first_state_id)
    production = productions.get(frontier.first_production_id)
    _require(state is not None and production is not None,
             "frontier does not bind a retained state and production")
    required, produced = _literal_production_sides(production)
    live = set(state.terms)
    _require(set(required) <= live,
             "frontier production source is not literally live")
    anchor_columns = set(fixed_anchor().indices)
    _require(not any(column in anchor_columns for column, _ in required),
             "frontier consumes a fixed anchor term")
    pairs = state.goal_pairs
    if production.goal_pair is not None:
        old_goals = {goal for pair in pairs for goal in pair}
        _require(not (set(production.goal_pair) & old_goals),
                 "frontier production overlaps a consumed goal")
        pairs = tuple(sorted(pairs + (production.goal_pair,)))
    _require(len(pairs) <= MAX_MOLECULE_LEAVES,
             "frontier exceeds the molecule-leaf cap")
    remaining = live - set(required)
    remaining_columns = {column for column, _ in remaining}
    _require(not any(column in remaining_columns for column, _ in produced),
             "frontier target collides with a retained live column")
    terms = tuple(sorted(remaining | set(produced)))
    _require(len({column for column, _ in terms}) == len(terms)
             and 26 - len(terms) <= 3,
             "frontier successor violates support or deficit caps")
    records = compile_columns()
    _require(sum(spatial_class(records[column]) == "junction"
                 for column, _ in terms) <= MAX_LIVE_JUNCTION_TERMS,
             "frontier successor violates the junction cap")
    _require(state.depth + 1 <= MAX_DERIVATION_DEPTH,
             "frontier successor violates the depth cap")
    boundary = _sparse_sum(state.boundary_entries,
                           production.boundary_entries)
    _require(_difference(terms, grammar.root_terms) == boundary,
             "frontier successor fails the exact root invariant")
    component_count = _literal_junction_component_count(
        state.derivation + (production.production_id,),
        {row.production_id: row for row in grammar.productions},
    )
    resource_columns = tuple(sorted(
        set(state.resource_columns) | {
            column for column, _ in required + produced
        }
    ))
    key = (
        "forward", terms, boundary, pairs, len(pairs), None,
        component_count, resource_columns,
    )
    _require(key not in {row.application_key for row in chart.forward_states},
             "frontier successor was already retained")
    return key


def _dag_operators(dag: tuple[object, ...]) -> frozenset[str]:
    """Return every operator appearing in one serialized derivation DAG."""

    _require(type(dag) is tuple and dag,
             "operator census saw an empty derivation DAG")
    operator = str(dag[0])
    if operator == "terminal":
        return frozenset({operator})
    if operator == "parallel":
        return frozenset({operator}) | _dag_operators(dag[1]) \
            | _dag_operators(dag[2])
    if operator == "sequential":
        return frozenset({operator}) | _dag_operators(dag[1])
    raise Plan15ApolyCheckError("operator census saw an unknown DAG operator")


@lru_cache(maxsize=1)
def chart_prefix_independent_report() -> dict[str, object]:
    """Rebuild retained derivation prefixes and sample literal boundaries."""

    _require_apoly()
    grammar = compile_grammar()
    chart = compile_charts()
    abstract = compile_abstract_parallel_chart()
    production_by_id = {row.production_id: row
                        for row in grammar.productions}
    prefix_graph = nx.DiGraph()
    terminal_prefixes = set()
    component_histograms = {
        "forward": Counter(),
        "backward": Counter(),
    }
    for state in (*chart.forward_states, *chart.backward_states):
        root = None if state.direction == "forward" else state.demand_term
        _require(len(state.derivation) == state.depth,
                 "chart state depth differs from its literal derivation")
        for context in state.derivation_contexts:
            _require(all(value in production_by_id for value in context),
                     "chart context names an absent production")
            previous = (state.direction, root, ())
            prefix_graph.add_node(previous, depth=0)
            for depth, production_id in enumerate(context, start=1):
                current = (state.direction, root, context[:depth])
                prefix_graph.add_node(current, depth=depth)
                prefix_graph.add_edge(previous, current,
                                      production_id=production_id)
                previous = current
            terminal_prefixes.add(previous)
            component_count = _literal_junction_component_count(
                context, production_by_id,
            )
            _require(component_count == state.junction_component_count,
                     "chart context changed its junction component signature")
            literal_resources = tuple(sorted({
                column
                for production_id in context
                for column, _ in (
                    production_by_id[production_id].required_terms
                    + production_by_id[production_id].produced_terms
                )
            }))
            _require(literal_resources == state.resource_columns,
                     "chart resource history differs from literal context")
        component_histograms[state.direction][
            state.junction_component_count
        ] += 1
    _require(nx.is_directed_acyclic_graph(prefix_graph),
             "derivation-prefix graph is cyclic")
    retained_context_count = sum(
        len(state.derivation_contexts)
        for state in (*chart.forward_states, *chart.backward_states)
    )
    _require(len(terminal_prefixes) == retained_context_count,
             "two retained chart contexts collapsed to one derivation prefix")

    sample = (
        _state_sample(chart.forward_states, CHART_BOUNDARY_SAMPLE)
        + _state_sample(chart.backward_states, CHART_BOUNDARY_SAMPLE)
        + tuple(chart.meets)
    )
    for state in sample:
        if hasattr(state, "derivation"):
            for context in state.derivation_contexts:
                derived_boundary = _sparse_sum(*(
                    production_by_id[production_id].boundary_entries
                    for production_id in context
                ))
                _require(derived_boundary == state.boundary_entries,
                         "chart context does not sum to its stored boundary")
            if state.direction == "forward":
                literal = _difference(state.terms, grammar.root_terms)
            else:
                _require(state.demand_term is not None,
                         "sampled backward state lost its demand")
                literal = _difference((state.demand_term,), state.terms)
            _require(literal == state.boundary_entries,
                     "sampled chart state fails its directional invariant")
        else:
            # Future positive meets are included without importing a report.
            _require(_difference(state.live_terms, grammar.root_terms)
                     == state.boundary_entries,
                     "sampled chart meet fails its exact root invariant")

    production_by_id = {
        production.production_id: production
        for production in grammar.productions
    }
    spread = [
        (item, min(item.derivation_dags, key=repr))
        for item in _spread_sample(abstract.items, ABSTRACT_DAG_SAMPLE)
    ]
    retained_operators: set[str] = set()
    representatives: dict[str, tuple[object, tuple[object, ...]]] = {}
    for item in abstract.items:
        for dag in sorted(item.derivation_dags, key=repr):
            for operator in sorted(_dag_operators(dag)):
                retained_operators.add(operator)
                representatives.setdefault(operator, (item, dag))
    # Preserve the fixed sample size while forcing coverage of every live
    # recursive operator, including sequential if a future bounded run keeps
    # one.  This avoids a lexicographic sample silently seeing only parallels.
    selected = {
        (item.item_id, repr(dag)): (item, dag)
        for item, dag in representatives.values()
    }
    for item, dag in spread:
        if len(selected) >= ABSTRACT_DAG_SAMPLE:
            break
        selected.setdefault((item.item_id, repr(dag)), (item, dag))
    abstract_sample = tuple(sorted(
        selected.values(), key=lambda row: (row[0].item_id, repr(row[1]))
    ))
    abstract_operator_counts: Counter[str] = Counter()
    for item, dag in abstract_sample:
        replayed = _independent_abstract_dag(dag, production_by_id)
        abstract_operator_counts[str(dag[0])] += 1
        _require(
            replayed["required"] == item.required_terms
            and replayed["produced"] == item.produced_terms
            and replayed["boundary"] == item.boundary_entries
            and replayed["goals"] == item.goal_pairs
            and replayed["resources"] == item.resource_columns
            and replayed["depth"] == item.depth,
            "independent recursive abstract DAG replay disagrees",
        )
    observed_operators = set()
    for _, dag in abstract_sample:
        observed_operators.update(_dag_operators(dag))
    _require(observed_operators == retained_operators,
             "independent DAG sample omitted a retained operator")

    # Mutation test the resume contract itself: a syntactically well-formed
    # but false cursor must not resolve to the first exact unvisited successor.
    bad_frontier = replace(
        chart.forward_frontier, first_production_id="0" * 64,
    )
    try:
        _independent_frontier_successor(
            grammar, chart, frontier_override=bad_frontier,
        )
    except Plan15ApolyCheckError:
        frontier_resume_mismatch_rejected = True
    else:  # pragma: no cover - an unsound cursor validator
        frontier_resume_mismatch_rejected = False
    _require(frontier_resume_mismatch_rejected,
             "false resume cursor passed the independent frontier gate")

    _independent_frontier_successor(grammar, chart)
    demands = set(grammar.demanded_terms)
    reached = {
        demand for state in chart.forward_states for demand in demands
        if demand in set(state.terms)
    }
    components = tuple(sorted(
        (len(component) for component
         in nx.weakly_connected_components(prefix_graph)), reverse=True,
    ))
    rows = {
        "forward_application_key_count": len(chart.forward_states),
        "backward_application_key_count": len(chart.backward_states),
        "exact_meet_count": len(chart.meets),
        "forward_generated_production_joins": (
            chart.forward_generated_joins
        ),
        "backward_generated_production_joins": (
            chart.backward_generated_joins
        ),
        "meet_checks": chart.meet_checks,
        "prefix_graph_node_count": prefix_graph.number_of_nodes(),
        "prefix_graph_edge_count": prefix_graph.number_of_edges(),
        "retained_derivation_context_count": retained_context_count,
        "prefix_graph_component_count": len(components),
        "largest_prefix_component_size": components[0],
        "prefix_graph_is_dag": True,
        "forward_junction_component_histogram": dict(sorted(
            component_histograms["forward"].items()
        )),
        "backward_junction_component_histogram": dict(sorted(
            component_histograms["backward"].items()
        )),
        "all_states_at_most_one_junction_component": True,
        "sampled_directional_boundary_replay_count": len(sample),
        "distinct_forward_reached_demand_count": len(reached),
        "frontier_reason": chart.forward_frontier.reason,
        "frontier_first_state_id": chart.forward_frontier.first_state_id,
        "frontier_first_production_id": (
            chart.forward_frontier.first_production_id
        ),
        "frontier_generated_joins": chart.forward_frontier.generated_joins,
        "frontier_successor_rebuilt_and_unretained": True,
        "backward_frontier_present": chart.backward_frontier is not None,
        "meet_frontier_present": chart.meet_frontier is not None,
        "abstract_application_key_count": len(abstract.items),
        "abstract_generated_parallel_joins": (
            abstract.generated_parallel_joins
        ),
        "abstract_generated_sequential_joins": (
            abstract.generated_sequential_joins
        ),
        "independent_abstract_dag_replay_count": len(abstract_sample),
        "independent_abstract_root_operator_counts": dict(sorted(
            abstract_operator_counts.items()
        )),
        "independent_abstract_operator_coverage": sorted(
            observed_operators
        ),
        "frontier_resume_mismatch_mutation_rejected": (
            frontier_resume_mismatch_rejected
        ),
        "abstract_frontier": (
            None if abstract.frontier is None
            else abstract.frontier.to_data()
        ),
    }
    _require(len(chart.forward_states) == MAX_CHART_KEYS_PER_DIRECTION,
             "forward chart did not stop at its declared exact key cap")
    return {
        "kind": "plan15_apoly_derivation_prefix_control",
        "status": "passed",
        **rows,
        "control_sha256": stable_digest(rows),
        "production_chart_report_dictionary_imported": False,
    }


def _ambiguity_sides(
    left: Sequence[TermKey], right: Sequence[TermKey],
) -> tuple[tuple[TermKey, ...], tuple[TermKey, ...]] | None:
    common = set(left) & set(right)
    positive = tuple(sorted(set(left) - common))
    negative = tuple(sorted(set(right) - common))
    if not positive or not negative:
        return None
    return min((positive, negative), (negative, positive))


def _abstract_ambiguity_sides(
    left: AbstractParallelItem, right: AbstractParallelItem,
) -> tuple[tuple[TermKey, ...], tuple[TermKey, ...]] | None:
    positive = Counter(left.produced_terms + right.required_terms)
    negative = Counter(left.required_terms + right.produced_terms)
    for term in tuple(positive.keys() & negative.keys()):
        count = min(positive[term], negative[term])
        positive[term] -= count
        negative[term] -= count
    positive_terms = tuple(sorted(
        term for term, count in positive.items() for _ in range(count)
    ))
    negative_terms = tuple(sorted(
        term for term, count in negative.items() for _ in range(count)
    ))
    if not positive_terms or not negative_terms:
        return None
    return min(
        (positive_terms, negative_terms),
        (negative_terms, positive_terms),
    )


def _side_complexity(terms: Sequence[TermKey]) -> tuple[int, int]:
    records = compile_columns()
    return (
        len(terms),
        sum(spatial_class(records[column]) == "junction"
            for column, _ in terms),
    )


def _reducing_orientations(
    positive: Sequence[TermKey], negative: Sequence[TermKey],
) -> tuple[int, ...]:
    return tuple(sorted(
        orientation
        for orientation, required, produced in (
            (1, negative, positive),
            (-1, positive, negative),
        )
        if _side_complexity(required) > _side_complexity(produced)
    ))


def _known_zero_sides(grammar) -> set[
    tuple[tuple[TermKey, ...], tuple[TermKey, ...]]
]:
    output = set()
    for production in grammar.productions:
        if production.boundary_entries:
            continue
        required, produced = _literal_production_sides(production)
        output.add(min((produced, required), (required, produced)))
    return output


def _independent_goal_pairs(
    pairs: Iterable[tuple[int, int]],
) -> tuple[tuple[int, int], ...]:
    """Canonicalize a finite goal set without using the chart constructor."""

    rows = tuple(sorted(tuple(sorted(pair)) for pair in pairs))
    _require(all(len(pair) == 2 and pair[0] != pair[1] for pair in rows),
             "independent abstract DAG has a malformed goal pair")
    flattened = tuple(goal for pair in rows for goal in pair)
    _require(len(flattened) == len(set(flattened)),
             "independent abstract DAG reuses a residual goal")
    return rows


def _independent_abstract_dag(
    dag: tuple[object, ...], production_by_id: dict[str, object],
) -> dict[str, object]:
    """Replay a derivation DAG from literal endpoints and composition laws.

    This intentionally does not call any Plan-15 abstract-item constructor or
    composition helper.  It is the Environment-A control for the recursive
    terminal/parallel/sequential semantics serialized by the producer.
    """

    _require(type(dag) is tuple and dag,
             "independent abstract derivation DAG is empty")
    operator = dag[0]
    if operator == "terminal":
        _require(len(dag) == 2 and dag[1] in production_by_id,
                 "independent terminal names an absent production")
        production = production_by_id[dag[1]]
        _require(production.goal_pair is not None,
                 "independent abstract terminal has no open goal")
        required, produced = _literal_production_sides(production)
        goals = _independent_goal_pairs((production.goal_pair,))
        return {
            "required": required,
            "produced": produced,
            "boundary": _difference(produced, required),
            "goals": goals,
            "resources": tuple(sorted({
                column for column, _ in required + produced
            })),
            "depth": 1,
            "terminals": (production.production_id,),
        }
    if operator == "parallel":
        _require(len(dag) == 3,
                 "independent parallel DAG has the wrong arity")
        left = _independent_abstract_dag(dag[1], production_by_id)
        right = _independent_abstract_dag(dag[2], production_by_id)
        _require(not (set(left["resources"]) & set(right["resources"])),
                 "independent parallel DAG has a resource collision")
        required = tuple(sorted(left["required"] + right["required"]))
        produced = tuple(sorted(left["produced"] + right["produced"]))
        _require(len({column for column, _ in required}) == len(required)
                 and len({column for column, _ in produced}) == len(produced),
                 "independent parallel DAG has an endpoint collision")
        goals = _independent_goal_pairs(left["goals"] + right["goals"])
        boundary = _sparse_sum(left["boundary"], right["boundary"])
        _require(boundary == _difference(produced, required),
                 "independent parallel boundary is not additive")
        return {
            "required": required,
            "produced": produced,
            "boundary": boundary,
            "goals": goals,
            "resources": tuple(sorted(
                set(left["resources"]) | set(right["resources"])
            )),
            "depth": 1 + max(left["depth"], right["depth"]),
            "terminals": tuple(sorted(
                left["terminals"] + right["terminals"]
            )),
        }
    if operator == "sequential":
        _require(len(dag) == 3 and dag[2] in production_by_id,
                 "independent sequential DAG names an absent production")
        parent = _independent_abstract_dag(dag[1], production_by_id)
        production = production_by_id[dag[2]]
        required, produced = _literal_production_sides(production)
        live = set(parent["produced"])
        _require(set(required) <= live,
                 "independent sequential source is absent")
        remaining = live - set(required)
        _require(not ({column for column, _ in remaining}
                      & {column for column, _ in produced}),
                 "independent sequential target collides")
        new_produced = tuple(sorted(remaining | set(produced)))
        _require(len({column for column, _ in new_produced})
                 == len(new_produced),
                 "independent sequential support collides")
        goals = parent["goals"]
        if production.goal_pair is not None:
            goals = _independent_goal_pairs(
                goals + (production.goal_pair,)
            )
        boundary = _sparse_sum(
            parent["boundary"], _difference(produced, required)
        )
        _require(boundary == _difference(
            new_produced, parent["required"]
        ), "independent sequential boundary failed cancellation")
        return {
            "required": parent["required"],
            "produced": new_produced,
            "boundary": boundary,
            "goals": goals,
            "resources": tuple(sorted(
                set(parent["resources"])
                | {column for column, _ in required + produced}
            )),
            "depth": parent["depth"] + 1,
            "terminals": tuple(sorted(
                parent["terminals"] + (production.production_id,)
            )),
        }
    raise Plan15ApolyCheckError(
        "independent abstract derivation DAG has an unknown operator"
    )


def _term_factor_registry(grammar) -> dict[TermKey, object]:
    registry = {}
    for production in grammar.productions:
        for term in production.terms:
            key = _literal_live_key(term)
            if key in registry:
                _require(registry[key].factors == term.factors,
                         "one exact term key has unequal factor witnesses")
            else:
                registry[key] = term
    return registry


@lru_cache(maxsize=1)
def ambiguity_independent_report() -> dict[str, object]:
    """Replay the capped ambiguity traversal and its exact relation graph."""

    _require_apoly()
    grammar = compile_grammar()
    chart = compile_charts()
    abstract = compile_abstract_parallel_chart()
    atlas = compile_ambiguities()
    buckets = defaultdict(list)
    for state in (*chart.forward_states, *chart.backward_states):
        if state.depth:
            buckets[state.boundary_bucket].append(state)
    candidates = 0
    replays = 0
    frontier = None
    derived: dict[
        tuple[tuple[TermKey, ...], tuple[TermKey, ...]],
        set[tuple[object, ...]],
    ] = defaultdict(set)
    stopped = False
    for bucket in sorted(buckets, key=repr):
        states = tuple(sorted(buckets[bucket], key=lambda row: row.state_id))
        for left, right in combinations(states, 2):
            if candidates >= MAX_AMBIGUITY_PAIRS_PER_LAYER:
                frontier = {
                    "reason": "ambiguity_pair_cap",
                    "boundary_bucket_sha256": stable_digest(repr(bucket)),
                    "left_state_id": left.state_id,
                    "right_state_id": right.state_id,
                }
                stopped = True
                break
            candidates += 1
            sides = _ambiguity_sides(left.terms, right.terms)
            if sides is None:
                continue
            if replays >= MAX_EXACT_AMBIGUITY_REPLAYS_PER_LAYER:
                frontier = {
                    "reason": "ambiguity_zero_replay_cap",
                    "boundary_bucket_sha256": stable_digest(repr(bucket)),
                    "left_state_id": left.state_id,
                    "right_state_id": right.state_id,
                }
                stopped = True
                break
            replays += 1
            _require(_difference(sides[0], sides[1]) == (),
                     "independent same-boundary difference is nonzero")
            _require(left.direction == right.direction,
                     "independent ambiguity crossed chart layers")
            derived[sides].update(
                (
                    left.state_id, right.state_id, left.direction,
                    left_derivation, right_derivation,
                )
                for left_derivation in left.derivation_contexts
                for right_derivation in right.derivation_contexts
            )
        if stopped:
            break
    coordinate_frontier = frontier

    abstract_candidates = 0
    abstract_replays = 0
    frontier = None
    stopped = False
    abstract_buckets = defaultdict(list)
    for item in abstract.items:
        abstract_buckets[item.boundary_bucket].append(item)
    for bucket in sorted(abstract_buckets, key=repr):
        items = tuple(sorted(
            abstract_buckets[bucket], key=lambda row: row.item_id
        ))
        for left, right in combinations(items, 2):
            if abstract_candidates >= MAX_AMBIGUITY_PAIRS_PER_LAYER:
                frontier = {
                    "reason": "ambiguity_pair_cap",
                    "layer": "abstract_parallel",
                    "boundary_bucket_sha256": stable_digest(repr(bucket)),
                    "left_state_id": left.item_id,
                    "right_state_id": right.item_id,
                }
                stopped = True
                break
            abstract_candidates += 1
            sides = _abstract_ambiguity_sides(left, right)
            if sides is None:
                continue
            if abstract_replays >= MAX_EXACT_AMBIGUITY_REPLAYS_PER_LAYER:
                frontier = {
                    "reason": "ambiguity_zero_replay_cap",
                    "layer": "abstract_parallel",
                    "boundary_bucket_sha256": stable_digest(repr(bucket)),
                    "left_state_id": left.item_id,
                    "right_state_id": right.item_id,
                }
                stopped = True
                break
            abstract_replays += 1
            _require(_difference(sides[0], sides[1]) == (),
                     "independent abstract difference is nonzero")
            left_id, right_id = sorted((left.item_id, right.item_id))
            left_provenances = left.provenances
            right_provenances = right.provenances
            if left.item_id > right.item_id:
                left_provenances, right_provenances = (
                    right_provenances, left_provenances
                )
            derived[sides].update(
                (
                    left_id, right_id, "abstract_parallel",
                    left_row.terminal_multiset,
                    right_row.terminal_multiset,
                    left_row.derivation_dag,
                    right_row.derivation_dag,
                )
                for left_row in left_provenances
                for right_row in right_provenances
            )
        if stopped:
            break
    abstract_frontier = frontier
    frontier = {
        "kind": "per_layer_exact_frontiers",
        "coordinate": coordinate_frontier,
        "abstract_parallel": abstract_frontier,
    } if coordinate_frontier is not None or abstract_frontier is not None else None
    candidates += abstract_candidates
    replays += abstract_replays
    literal = {
        (relation.positive_terms, relation.negative_terms)
        for relation in atlas.relations
    }
    _require(set(derived) == literal,
             "independent ambiguity traversal retained different relations")
    context_count = sum(len(contexts) for contexts in derived.values())
    duplicate_contexts = context_count - len(derived)
    _require(context_count >= replays,
             "independent contexts do not cover all exact item pairs")
    _require(frontier == atlas.frontier
             and candidates == atlas.candidate_pair_count
             and replays == atlas.exact_zero_replay_count
             and duplicate_contexts
             == atlas.duplicate_relation_derivation_count,
             "independent ambiguity frontier or populations disagree")

    known = _known_zero_sides(grammar)
    classifications = Counter(
        "known_terminal_relation" if sides in known
        else "novel_in_scope_relation"
        for sides in derived
    )
    _require(classifications == Counter(
        relation.classification for relation in atlas.relations
    ), "independent ambiguity classifications disagree")

    demands = set(grammar.demanded_terms)
    already_reached = {
        demand for state in chart.forward_states for demand in demands
        if demand in set(state.terms)
    }
    expected_reasons = Counter()
    feedback_specs = []
    relation_by_sides = {
        (row.positive_terms, row.negative_terms): row
        for row in atlas.relations
    }
    for sides, contexts in derived.items():
        relation = relation_by_sides[sides]
        literal_contexts = {
            (context.left_state_id, context.right_state_id, context.direction,
             context.left_derivation, context.right_derivation,
             context.left_derivation_dag, context.right_derivation_dag)
            if context.direction == "abstract_parallel" else
            (context.left_state_id, context.right_state_id, context.direction,
             context.left_derivation, context.right_derivation)
            for context in relation.contexts
        }
        _require(contexts == literal_contexts,
                 "independent ambiguity derivation contexts disagree")
        first = min(contexts, key=lambda row: (
            row[0], row[1], row[2], row[3], row[4], repr(row[5:])
        ))
        _require((relation.left_state_id, relation.right_state_id)
                 == first[:2],
                 "ambiguity primary context is not the canonical first one")
    for sides in derived:
        positive, negative = sides
        demand_orientations = tuple(sorted(
            orientation
            for orientation, produced in (
                (1, positive), (-1, negative),
            )
            if set(produced) & (demands - already_reached)
        ))
        reducing = _reducing_orientations(positive, negative)
        if demand_orientations:
            reason = "new_demanded_endpoint"
            orientations = demand_orientations
        elif reducing:
            reason = "strict_complexity_reduction"
            orientations = reducing
        else:
            reason = "report_only_no_well_founded_improvement"
            orientations = ()
        expected_reasons[reason] += 1
        relation = relation_by_sides[sides]
        _require(relation.feedback_reason == reason
                 and relation.feedback_orientations == orientations,
                 "independent directed-feedback gate disagrees")
        if relation.classification == "novel_in_scope_relation":
            feedback_specs.extend((relation, orientation)
                                  for orientation in orientations)
    _require(len(feedback_specs) == atlas.feedback_production_count,
             "independent feedback production population disagrees")

    # Reconstruct every directed production from literal term factors and
    # independently replay the exact one-pass indexing/order through the
    # first unretained result.  We use the producer's primitive application
    # function as the semantic chart transition, but not its feedback loop,
    # relevance index, classifications, counts, or frontier selection.
    factor_registry = _term_factor_registry(grammar)
    feedback_productions = []
    for relation, orientation in feedback_specs:
        required, produced = (
            (relation.negative_terms, relation.positive_terms)
            if orientation == 1
            else (relation.positive_terms, relation.negative_terms)
        )
        terms = []
        for presentation_sign, values in ((-1, required), (1, produced)):
            for key in values:
                witness = factor_registry[key]
                from u3_plan14_atoms import ExactPresentationTerm
                terms.append(ExactPresentationTerm.from_factors(
                    presentation_sign, key[0], witness.factors,
                ))
        canonical = tuple(sorted(terms, key=lambda row: row.canonical_key))
        literal_required = tuple(sorted(
            (term.column_index, _negate(term.signed_entries))
            for term in canonical if term.presentation_sign == -1
        ))
        literal_produced = tuple(sorted(
            (term.column_index, term.signed_entries)
            for term in canonical if term.presentation_sign == 1
        ))
        _require((literal_required, literal_produced) == (required, produced),
                 "directed feedback factors changed relation orientation")
        from u3_plan15_grammar import GrammarProduction
        production_id = stable_digest({
            "schema": "plan15_feedback_production_v1",
            "relation_id": relation.relation_id,
            "orientation": orientation,
        })
        feedback_productions.append(GrammarProduction(
            production_id, "targeted_zero_relation", canonical, (), None, 0,
            (f"ambiguity:{relation.relation_id}:{orientation}",),
        ))
    feedback_index = defaultdict(list)
    for production in feedback_productions:
        for term in production.required_terms:
            feedback_index[term].append(production)
    checks = 0
    new_states = {}
    expected_frontier = None
    existing_keys = {state.application_key for state in chart.forward_states}
    remaining = max(0, 1_000_000
                    - chart.forward_generated_joins
                    - chart.backward_generated_joins
                    - chart.meet_checks
                    - abstract.generated_parallel_joins
                    - abstract.generated_sequential_joins)
    forward_bridge = _coordinate_parallel_bridge(
        abstract, chart.forward_states, grammar, maximum_checks=remaining,
    )
    remaining -= forward_bridge["application_checks"]
    backward_bridge = _backward_parallel_bridge(
        abstract, chart.backward_states, maximum_checks=remaining,
    )
    remaining -= backward_bridge["application_checks"]
    demand_ids = {
        stable_digest({
            "schema": "plan15_feedback_production_v1",
            "relation_id": relation.relation_id,
            "orientation": orientation,
        })
        for relation, orientation in feedback_specs
        if relation.feedback_reason == "new_demanded_endpoint"
    }
    reached_demand_terms = set()
    first_demand_hit = None
    for state in chart.forward_states:
        candidates_by_id = {
            production.production_id: production
            for term in state.terms
            for production in feedback_index.get(term, ())
            if production.production_id in demand_ids
        }
        for production in sorted(candidates_by_id.values(),
                                 key=lambda row: row.production_id):
            if checks >= remaining:
                expected_frontier = {
                    "reason": "shared_production_join_cap_demand_feedback",
                    "state_id": state.state_id,
                    "production_id": production.production_id,
                }
                break
            checks += 1
            result, _ = _apply_forward(state, production, grammar)
            if result is not None:
                reached_now = set(result.terms) & demands
                reached_demand_terms.update(reached_now)
                if reached_now and first_demand_hit is None:
                    first_demand_hit = {
                        "state_id": state.state_id,
                        "production_id": production.production_id,
                        "result_state_id": result.state_id,
                        "demand_columns": sorted(
                            column for column, _ in reached_now
                        ),
                    }
        if expected_frontier is not None:
            break
    demand_checks = checks
    if expected_frontier is None:
        for state in chart.forward_states:
            candidates_by_id = {
                production.production_id: production
                for term in state.terms
                for production in feedback_index.get(term, ())
                if production.production_id not in demand_ids
            }
            for production in sorted(candidates_by_id.values(),
                                     key=lambda row: row.production_id):
                if checks >= remaining:
                    expected_frontier = {
                        "reason": "shared_production_join_cap",
                        "state_id": state.state_id,
                        "production_id": production.production_id,
                    }
                    break
                checks += 1
                result, _ = _apply_forward(state, production, grammar)
                if (result is not None
                        and result.application_key not in existing_keys):
                    if len(existing_keys) + len(new_states) >= 100_000:
                        expected_frontier = {
                            "reason": "shared_forward_application_key_cap",
                            "state_id": state.state_id,
                            "production_id": production.production_id,
                            "result_state_id": result.state_id,
                            "result_application_key_sha256": stable_digest(
                                result.application_key
                            ),
                            "result_reaches_demand": bool(
                                set(result.terms) & demands
                            ),
                        }
                        break
                    new_states.setdefault(result.application_key, result)
            if expected_frontier is not None:
                break
    reached_feedback_demands = len(reached_demand_terms | {
        demand for state in new_states.values() for demand in demands
        if demand in set(state.terms)
    })
    _require(checks == atlas.feedback_application_checks
             and demand_checks == atlas.demand_feedback_application_checks
             and len(new_states) == atlas.feedback_new_state_count
             and reached_feedback_demands == atlas.feedback_reached_demand_count
             and expected_frontier == atlas.feedback_frontier,
             "independent feedback pass or first frontier disagrees")
    _require(first_demand_hit == atlas.first_demand_hit,
             "independent first demand hit disagrees")

    graph = nx.MultiGraph()
    for sides, contexts in derived.items():
        relation = relation_by_sides[sides]
        for ordinal, context in enumerate(sorted(contexts)):
            left, right, direction, *_ = context
            graph.add_edge(
                left, right, key=(relation.relation_id, ordinal),
                relation_id=relation.relation_id,
                classification=relation.classification,
                direction=direction,
            )
    components = tuple(sorted(
        (len(component) for component in nx.connected_components(graph)),
        reverse=True,
    ))

    registry = _term_factor_registry(grammar)
    sample = _spread_sample(atlas.relations, AMBIGUITY_FACTOR_SAMPLE)
    sample_ids = []
    factor_expansions = 0
    for relation in sample:
        sample_ids.append(relation.relation_id)
        positive = []
        negative = []
        for destination, terms in (
            (positive, relation.positive_terms),
            (negative, relation.negative_terms),
        ):
            for key in terms:
                witness = registry.get(key)
                _require(witness is not None,
                         "ambiguity term has no literal factor witness")
                expanded = _sympy_expand_term(witness, signed=False)
                _require(expanded == key[1],
                         "SymPy ambiguity factor witness changed its term")
                destination.append(expanded)
                factor_expansions += 1
        _require(_sparse_sum(*positive, *(_negate(row) for row in negative))
                 == (), "sampled ambiguity is nonzero after factor expansion")

    rows = {
        "candidate_pair_count": candidates,
        "exact_zero_replay_count": replays,
        "distinct_relation_count": len(derived),
        "derivation_context_count": context_count,
        "contexts_per_relation_histogram": dict(sorted(Counter(
            len(contexts) for contexts in derived.values()
        ).items())),
        "independent_relation_set_sha256": stable_digest(sorted(
            relation_by_sides[sides].relation_id for sides in derived
        )),
        "independent_relation_context_set_sha256": stable_digest([
            stable_digest({
                "relation_id": relation_by_sides[sides].relation_id,
                "contexts": [
                    {
                        "left_state_id": context[0],
                        "right_state_id": context[1],
                        "direction": context[2],
                        "left_derivation": list(context[3]),
                        "right_derivation": list(context[4]),
                        "left_derivation_dag": (
                            repr(context[5]) if len(context) > 5 else None
                        ),
                        "right_derivation_dag": (
                            repr(context[6]) if len(context) > 6 else None
                        ),
                    }
                    for context in sorted(contexts)
                ],
            })
            for sides, contexts in sorted(
                derived.items(),
                key=lambda row: relation_by_sides[row[0]].relation_id,
            )
        ]),
        "duplicate_relation_derivation_count": duplicate_contexts,
        "classification_counts": dict(sorted(classifications.items())),
        "feedback_reason_counts": dict(sorted(expected_reasons.items())),
        "frontier": frontier,
        "ambiguity_graph_node_count": graph.number_of_nodes(),
        "ambiguity_context_graph_edge_count": graph.number_of_edges(),
        "ambiguity_graph_component_count": len(components),
        "largest_ambiguity_component_size": components[0],
        "ambiguity_factor_sample_count": len(sample),
        "ambiguity_factor_expansion_count": factor_expansions,
        "ambiguity_factor_sample_sha256": stable_digest(sample_ids),
        "feedback_production_count": atlas.feedback_production_count,
        "feedback_application_checks": checks,
        "demand_feedback_application_checks": demand_checks,
        "demand_feedback_complete": not (
            expected_frontier is not None
            and expected_frontier["reason"]
            == "shared_production_join_cap_demand_feedback"
        ),
        "feedback_new_state_count": len(new_states),
        "feedback_reached_demand_count": reached_feedback_demands,
        "feedback_frontier": expected_frontier,
        "first_demand_hit": first_demand_hit,
        "feedback_direction_gate_rebuilt": True,
        "feedback_first_unretained_result_rebuilt": (
            expected_frontier is not None
            and expected_frontier["reason"] in {
                "shared_forward_application_key_cap",
                "shared_production_join_cap_demand_feedback",
            }
        ),
    }
    return {
        "kind": "plan15_apoly_exact_ambiguity_control",
        "status": "passed",
        **rows,
        "control_sha256": stable_digest(rows),
        "production_ambiguity_report_dictionary_imported": False,
    }


@lru_cache(maxsize=1)
def apoly_report() -> dict[str, object]:
    """Run all independent controls inside read-only environment snapshots."""

    _require_apoly()
    before = environment_snapshot()
    signing = signing_independent_report()
    grammar = grammar_hypergraph_independent_report()
    chart = chart_prefix_independent_report()
    ambiguity = ambiguity_independent_report()
    after = environment_snapshot()
    comparison = compare_environment_snapshots(before, after)
    _require(comparison["apoly_environment_unchanged"],
             "shared apoly package inventory changed during the check")
    rows = {
        "kind": "plan15_apoly_independent_report",
        "status": "passed",
        "environment": "apoly_read_only",
        "signing": signing,
        "grammar_hypergraph": grammar,
        "chart_prefixes": chart,
        "ambiguities": ambiguity,
        "environment_before": before,
        "environment_after": after,
        "environment_comparison": comparison,
        "neighbor_repository_writes": False,
        "environment_install_or_upgrade_performed": False,
    }
    rows["report_sha256"] = stable_digest(rows)
    return rows


if __name__ == "__main__":
    import json
    print(json.dumps(apoly_report(), sort_keys=True, indent=2))


__all__ = [
    "AMBIGUITY_FACTOR_SAMPLE", "CHART_BOUNDARY_SAMPLE",
    "Plan15ApolyCheckError", "TARGETED_FACTOR_SAMPLE", "apoly_report",
    "ambiguity_independent_report", "chart_prefix_independent_report",
    "grammar_hypergraph_independent_report", "nx", "signing_independent_report",
    "sp",
]
