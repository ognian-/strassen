#!/usr/bin/env python3
"""Focused graph/cut/decomposition checks for Plan 16."""

from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from u3_branch import stable_digest
from u3_plan16_width import (
    ContextGraph,
    DecompositionCertificate,
    EndpointHyperarc,
    EndpointHypergraph,
    TypedNode,
    WidthAtlas,
    _context_graph_for_cone,
    _connectivity_structure,
    _bounded_width_certificate,
    _decomposition_from_elimination,
    _exact_component_order,
    _max_flow_cut,
    _max_distinct_junction_term_interface,
    _max_distinct_term_interface,
    _signature_projection,
    validate_decomposition,
)


T0 = (0, ((0, 1),))
T1 = (1, ((1, 1),))
T2 = (2, ((2, 1),))


def fake_production(
    required: tuple[object, ...], produced: tuple[object, ...],
    production_id: str = "p",
) -> object:
    term_rows = tuple(SimpleNamespace(
        presentation_sign=(-1 if term in required else 1),
        column_index=term[0], factors=((1,), (1,), (1,)),
        unsigned_entries=term[1],
    ) for term in required + produced)
    coefficients = {}
    for sign, terms in ((-1, required), (1, produced)):
        for _, entries in terms:
            for cell, value in entries:
                coefficients[cell] = coefficients.get(cell, 0) + sign * value
    boundary = tuple(sorted((cell, value) for cell, value in coefficients.items()
                            if value))
    witness = SimpleNamespace(
        production_id=production_id, required_terms=required,
        produced_terms=produced,
        boundary_entries=boundary, goal_pair=None, terms=term_rows,
    )
    return SimpleNamespace(
        production_id=production_id, required_terms=required,
        produced_terms=produced, grammar_production=witness,
    )


def path_graph() -> ContextGraph:
    kinds = {
        "root": "root_terminal", "s0": "state", "f": "factor",
        "s1": "state", "demand": "demand_terminal",
    }
    nodes = tuple(TypedNode(name, kind, name) for name, kind in kinds.items())
    directed = (("root", "s0"), ("s0", "f"), ("f", "s1"),
                ("s1", "demand"))
    incidence = tuple(sorted(tuple(sorted(edge)) for edge in directed))
    return ContextGraph(
        "cone", T1, nodes, directed, incidence,
        (("s0", "s1"),), (("f", ("s0", "s1")),),
        "root", "demand", True, None,
    )


class WidthTests(unittest.TestCase):
    def test_endpoint_hyperarc_replays_literal_boundary_and_factor_witness(self) -> None:
        arc = EndpointHyperarc(
            "a" * 64, "cone", "b" * 64, (T0,), (T1,), "base",
            0, (0, 1), ((0, -1), (1, 1)), 1, 1, None,
            ("source",), "c" * 64,
        )
        self.assertEqual(arc.orientation, "required_to_produced")
        with self.assertRaisesRegex(Exception, "boundary does not replay"):
            replace(arc, boundary_entries=())
        with self.assertRaisesRegex(Exception, "factor witness"):
            replace(arc, factor_witness_sha256="short")

    def test_exact_directed_and_undirected_vertex_cuts(self) -> None:
        graph = path_graph()
        directed = _max_flow_cut(graph, directed=True)
        undirected = _max_flow_cut(graph, directed=False)
        self.assertEqual(directed.value, 1)
        self.assertTrue(directed.disconnects)
        self.assertEqual(undirected.value, 1)
        self.assertTrue(undirected.disconnects)
        self.assertEqual(sum(dict(directed.typed_profile).values()), 1)
        restricted = _max_flow_cut(
            graph, directed=True, cuttable_kind="term_port"
        )
        self.assertIsNone(restricted.value)
        self.assertEqual(
            restricted.authority,
            "unavailable_typed_nodes_not_on_directed_transition_spine",
        )

    def test_inactive_cone_has_no_cut_authority(self) -> None:
        graph = replace(path_graph(), active=False, complete=False)
        cut = _max_flow_cut(graph, directed=True)
        self.assertIsNone(cut.value)
        self.assertEqual(cut.authority,
                         "unavailable_inactive_endpoint_cone")

    def test_connectivity_and_articulation_are_exact(self) -> None:
        graph = path_graph()
        nodes = tuple(row.node_id for row in graph.nodes)
        components, blocks, articulation = _connectivity_structure(
            nodes, graph.incidence_edges,
        )
        self.assertEqual(components, 1)
        self.assertEqual(blocks, 4)
        self.assertEqual(articulation, ("f", "s0", "s1"))

    def test_constructive_decomposition_replays(self) -> None:
        graph = path_graph()
        nodes = tuple(row.node_id for row in graph.nodes)
        certificate = _decomposition_from_elimination(
            nodes, graph.primal_edges, graph_kind="primal",
            factor_scopes=graph.factor_scopes,
        )
        self.assertTrue(certificate.valid)
        self.assertTrue(validate_decomposition(graph, certificate))

    def test_bounded_exact_width_has_explicit_authority(self) -> None:
        nodes = ("0", "1", "2", "3")
        edges = (("0", "1"), ("1", "2"), ("2", "3"), ("0", "3"))
        certificate = _bounded_width_certificate(
            nodes, edges, graph_kind="incidence",
        )
        self.assertTrue(certificate.exact_width)
        self.assertEqual(certificate.width, 2)
        self.assertIsNone(certificate.search_frontier)

    def test_exact_width_cap_retains_bounds_and_cursor(self) -> None:
        nodes = tuple(str(row * 3 + column)
                      for row in range(3) for column in range(3))
        edges = tuple(sorted(
            (str(row * 3 + column), str(other_row * 3 + other_column))
            for row in range(3) for column in range(3)
            for other_row, other_column in ((row + 1, column),
                                             (row, column + 1))
            if other_row < 3 and other_column < 3
        ))
        order, upper, exact, frontier = _exact_component_order(
            nodes, edges, maximum_search_nodes=1,
        )
        self.assertFalse(exact)
        self.assertEqual(set(order), set(nodes))
        self.assertGreaterEqual(upper, 3)
        self.assertEqual(frontier["reason"], "exact_width_search_node_cap")
        self.assertLessEqual(frontier["lower_bound"], upper)

    def test_disconnected_decomposition_is_joined_validly(self) -> None:
        graph = path_graph()
        nodes = tuple(row.node_id for row in graph.nodes) + ("isolated",)
        certificate = _decomposition_from_elimination(
            nodes, graph.incidence_edges, graph_kind="incidence",
            factor_scopes=graph.factor_scopes,
        )
        augmented = replace(
            graph,
            nodes=graph.nodes + (TypedNode(
                "isolated", "resource_token", "isolated"
            ),),
        )
        self.assertTrue(certificate.valid)
        self.assertTrue(validate_decomposition(augmented, certificate))

    def test_running_intersection_mutation_reaches_checker(self) -> None:
        graph = path_graph()
        nodes = tuple(row.node_id for row in graph.nodes)
        certificate = _decomposition_from_elimination(
            nodes, graph.incidence_edges, graph_kind="incidence",
            factor_scopes=graph.factor_scopes,
        )
        broken = replace(certificate, tree_edges=())
        with self.assertRaisesRegex(Exception, "stored running-intersection"):
            validate_decomposition(graph, broken)

    def test_forged_validity_boolean_reaches_checker(self) -> None:
        graph = path_graph()
        nodes = tuple(row.node_id for row in graph.nodes)
        certificate = _decomposition_from_elimination(
            nodes, graph.primal_edges, graph_kind="primal",
            factor_scopes=graph.factor_scopes,
        )
        with self.assertRaisesRegex(Exception, "stored decomposition validity"):
            validate_decomposition(graph, replace(certificate, valid=False))

    def test_uncovered_factor_scope_mutation_reaches_checker(self) -> None:
        graph = path_graph()
        nodes = tuple(row.node_id for row in graph.nodes)
        certificate = _decomposition_from_elimination(
            nodes, graph.primal_edges, graph_kind="primal",
            factor_scopes=graph.factor_scopes,
        )
        bags = tuple(tuple(value for value in bag if value != "s1")
                     for bag in certificate.bags)
        broken = replace(certificate, bags=bags,
                         width=max(map(len, bags)) - 1)
        with self.assertRaisesRegex(Exception,
                                    "vertex-coverage|factor-scope|graph edge"):
            validate_decomposition(graph, broken)

    def test_context_gluing_connects_exact_occurrence_ports(self) -> None:
        root = SimpleNamespace(
            state_id="r", direction="forward", depth=0, terms=(T0, T2),
            boundary_entries=(), goal_pairs=(), resource_columns=(),
            demand_term=None, junction_component_count=0,
            derivation_contexts=((),),
        )
        result = SimpleNamespace(
            state_id="s", direction="forward", depth=1, terms=(T0, T1),
            boundary_entries=((1, 1), (2, -1)), goal_pairs=(),
            resource_columns=(1, 2), demand_term=None,
            junction_component_count=0, derivation_contexts=(("p",),),
        )
        transition = SimpleNamespace(
            transition_id="x", cone_id="cone", source_state_id="r",
            result_state_id="s", production_id="p", reason="applied",
        )
        cone = EndpointHypergraph("cone", T1, (T0, T1, T2), (), True)
        fake_records = (SimpleNamespace(kind="margin"),
                        SimpleNamespace(kind="junction"),
                        SimpleNamespace(kind="margin"))
        with patch("u3_plan16_width.compile_columns",
                   return_value=fake_records), \
             patch("u3_plan16_width.spatial_class",
                   side_effect=lambda row: row.kind):
            graph = _context_graph_for_cone(
                cone, (root, result), (transition,),
                SimpleNamespace(complete_congruence=True),
                maximum_vertices=100,
                production_by_id={"p": fake_production((T2,), (T1,))},
                literal_root_terms=(T0, T2),
            )
        self.assertTrue(graph.complete)
        self.assertIsNone(graph.root_provenance_frontier)
        kinds = graph.node_by_id
        gluing = next(row.node_id for row in graph.nodes
                       if row.kind == "gluing"
                       and row.role == "retained_live")
        neighbors = {
            other for edge in graph.incidence_edges if gluing in edge
            for other in edge if other != gluing
        }
        self.assertEqual(sum(kinds[node].kind == "term_port"
                             for node in neighbors), 2)
        operation_roles = {
            row.role for row in graph.nodes
            if row.kind == "resource_token" and row.role in {
                "historical_frozen", "required", "produced",
                "legally_shared", "retained_live",
            }
        }
        self.assertEqual(operation_roles, {
            "historical_frozen", "required", "produced", "retained_live",
        })
        from plan16_apoly_check import _check_context_occurrence_semantics
        self.assertTrue(_check_context_occurrence_semantics(
            graph, {"x": transition}, {"r": root, "s": result},
            {"p": fake_production((T2,), (T1,))},
        ))
        shared = next(row for row in graph.nodes
                      if row.role == "produced")
        broken = replace(graph, nodes=tuple(
            replace(row, role="required") if row == shared else row
            for row in graph.nodes
        ))
        with self.assertRaisesRegex(Exception, "resource roles"):
            _check_context_occurrence_semantics(
                broken, {"x": transition}, {"r": root, "s": result},
                {"p": fake_production((T2,), (T1,))},
            )

    def test_edge_cap_keeps_only_whole_occurrence_bundles(self) -> None:
        root = SimpleNamespace(
            state_id="r", direction="forward", depth=0, terms=(T0, T2),
            boundary_entries=(), goal_pairs=(), resource_columns=(),
            demand_term=None, junction_component_count=0,
            derivation_contexts=((),),
        )
        result = SimpleNamespace(
            state_id="s", direction="forward", depth=1, terms=(T0, T1),
            boundary_entries=((1, 1), (2, -1)), goal_pairs=(),
            resource_columns=(1, 2), demand_term=None,
            junction_component_count=0, derivation_contexts=(("p",),),
        )
        transition = SimpleNamespace(
            transition_id="x", cone_id="cone", source_state_id="r",
            result_state_id="s", production_id="p", reason="applied",
        )
        cone = EndpointHypergraph("cone", T1, (T0, T1, T2), (), True)
        fake_records = tuple(SimpleNamespace(kind="margin") for _ in range(3))
        with patch("u3_plan16_width.compile_columns",
                   return_value=fake_records), \
             patch("u3_plan16_width.spatial_class",
                   side_effect=lambda row: row.kind):
            graph = _context_graph_for_cone(
                cone, (root, result), (transition,),
                SimpleNamespace(complete_congruence=True),
                maximum_vertices=100, maximum_edges=11,
                production_by_id={"p": fake_production((T2,), (T1,))},
                literal_root_terms=(T0, T2),
            )
        self.assertEqual(graph.frontier["reason"], "context_edge_cap")
        self.assertEqual(graph.frontier["first_unvisited_id"], "x")
        self.assertFalse(any(row.kind == "factor" for row in graph.nodes))
        self.assertFalse(graph.factor_scopes)

    def test_interface_counts_distinct_terms_not_occurrences(self) -> None:
        graph = ContextGraph(
            "cone", T0,
            (TypedNode("a", "term_port", "a", term_key=T0),
             TypedNode("b", "gluing", "b", junction=True, term_key=T0),
             TypedNode("c", "term_port", "c", term_key=T1)),
            (), (), (), (), "a", "c", True, None,
        )
        certificate = SimpleNamespace(bags=(("a", "b", "c"),))
        self.assertEqual(_max_distinct_term_interface(
            graph, certificate,
        ), 2)
        self.assertEqual(_max_distinct_junction_term_interface(
            graph, certificate,
        ), 1)

    def test_missing_exact_production_is_a_frontier(self) -> None:
        root = SimpleNamespace(
            state_id="r", direction="forward", depth=0, terms=(T0, T2),
            boundary_entries=(), goal_pairs=(), resource_columns=(),
            demand_term=None, junction_component_count=0,
            derivation_contexts=((),),
        )
        result = SimpleNamespace(
            state_id="s", direction="forward", depth=1, terms=(T0, T1),
            boundary_entries=((1, 1), (2, -1)), goal_pairs=(),
            resource_columns=(1, 2), demand_term=None,
            junction_component_count=0, derivation_contexts=(("p",),),
        )
        transition = SimpleNamespace(
            transition_id="x", cone_id="cone", source_state_id="r",
            result_state_id="s", production_id="missing", reason="applied",
        )
        cone = EndpointHypergraph("cone", T1, (T0, T1, T2), (), True)
        fake_records = tuple(SimpleNamespace(kind="margin") for _ in range(3))
        with patch("u3_plan16_width.compile_columns",
                   return_value=fake_records), \
             patch("u3_plan16_width.spatial_class",
                   side_effect=lambda row: row.kind):
            graph = _context_graph_for_cone(
                cone, (root, result), (transition,),
                SimpleNamespace(complete_congruence=True),
                maximum_vertices=100, production_by_id={},
                literal_root_terms=(T0, T2),
            )
        self.assertFalse(graph.complete)
        self.assertEqual(graph.frontier["reason"],
                         "missing_registry_production")

    def test_unproduced_selected_state_is_exact_root_provenance_frontier(self) -> None:
        root = SimpleNamespace(
            state_id="r", direction="forward", depth=0, terms=(T0, T2),
            boundary_entries=(), goal_pairs=(), resource_columns=(),
            demand_term=None, junction_component_count=0,
            derivation_contexts=((),),
        )
        result = SimpleNamespace(
            state_id="s", direction="forward", depth=1, terms=(T0, T1),
            boundary_entries=((1, 1), (2, -1)), goal_pairs=(),
            resource_columns=(1, 2), demand_term=None,
            junction_component_count=0, derivation_contexts=(("p",),),
        )
        orphan = SimpleNamespace(
            state_id="orphan", direction="forward", depth=3,
            terms=(T1,), boundary_entries=((0, -1), (1, 1), (2, -1)),
            goal_pairs=(), resource_columns=(1,), demand_term=None,
            junction_component_count=0, derivation_contexts=(("q",),),
        )
        transition = SimpleNamespace(
            transition_id="x", cone_id="cone", source_state_id="r",
            result_state_id="s", production_id="p", reason="applied",
        )
        cone = EndpointHypergraph("cone", T1, (T0, T1, T2), (), True)
        fake_records = (SimpleNamespace(kind="margin"),
                        SimpleNamespace(kind="junction"),
                        SimpleNamespace(kind="margin"))
        with patch("u3_plan16_width.compile_columns",
                   return_value=fake_records), \
             patch("u3_plan16_width.spatial_class",
                   side_effect=lambda row: row.kind):
            graph = _context_graph_for_cone(
                cone, (root, result, orphan), (transition,),
                SimpleNamespace(complete_congruence=True),
                maximum_vertices=100,
                production_by_id={"p": fake_production((T2,), (T1,))},
                literal_root_terms=(T0, T2),
            )
        self.assertFalse(graph.complete)
        frontier = graph.root_provenance_frontier
        self.assertIsNotNone(frontier)
        assert frontier is not None
        self.assertEqual(frontier["reason"],
                         "missing_root_construction_provenance")
        self.assertEqual(frontier["missing_state_ids"], ["orphan"])
        self.assertEqual(frontier["missing_state_count"], 1)
        self.assertEqual(len(frontier["missing_state_set_sha256"]), 64)
        self.assertEqual(frontier["first_missing_state_id"], "orphan")
        self.assertEqual(frontier["cursor_convention"],
                         "inclusive_first_missing_state")
        for directed in (True, False):
            cut = _max_flow_cut(graph, directed=directed)
            self.assertFalse(cut.authority.startswith("exact_"))
            self.assertIn("incomplete_occurrence_graph", cut.authority)
        with patch("u3_plan16_width.compile_columns",
                   return_value=fake_records), \
             patch("u3_plan16_width.spatial_class",
                   side_effect=lambda row: row.kind):
            capped = _context_graph_for_cone(
                cone, (root, result, orphan), (transition,),
                SimpleNamespace(complete_congruence=True),
                maximum_vertices=2,
                production_by_id={"p": fake_production((T2,), (T1,))},
                literal_root_terms=(T0, T2),
            )
        self.assertEqual(capped.frontier["reason"], "context_vertex_cap")
        self.assertEqual(capped.root_provenance_frontier, frontier)

    def test_disconnected_producer_cycle_is_not_root_provenance(self) -> None:
        root_terms = (T0, T1, T2)
        root = SimpleNamespace(
            state_id="root", direction="forward", depth=0,
            terms=root_terms, boundary_entries=(), goal_pairs=(),
            resource_columns=(), demand_term=None,
            junction_component_count=0, derivation_contexts=((),),
        )
        left = SimpleNamespace(
            state_id="left", direction="forward", depth=1,
            terms=(T0, T1), boundary_entries=((2, -1),), goal_pairs=(),
            resource_columns=(1, 2), demand_term=None,
            junction_component_count=0, derivation_contexts=(("p",),),
        )
        right = SimpleNamespace(
            state_id="right", direction="forward", depth=1,
            terms=(T0, T2), boundary_entries=((1, -1),), goal_pairs=(),
            resource_columns=(1, 2), demand_term=None,
            junction_component_count=0, derivation_contexts=(("q",),),
        )
        transitions = (
            SimpleNamespace(
                transition_id="cycle-p", cone_id="cone",
                source_state_id="left", result_state_id="right",
                production_id="p", reason="applied",
            ),
            SimpleNamespace(
                transition_id="cycle-q", cone_id="cone",
                source_state_id="right", result_state_id="left",
                production_id="q", reason="applied",
            ),
        )
        productions = {
            "p": fake_production((T1,), (T2,), "p"),
            "q": fake_production((T2,), (T1,), "q"),
        }
        cone = EndpointHypergraph(
            "cone", T1, root_terms, (), True,
        )
        fake_records = tuple(SimpleNamespace(kind="margin") for _ in range(3))
        with patch("u3_plan16_width.compile_columns",
                   return_value=fake_records), \
             patch("u3_plan16_width.spatial_class",
                   side_effect=lambda row: row.kind):
            graph = _context_graph_for_cone(
                cone, (root, left, right), transitions,
                SimpleNamespace(complete_congruence=True),
                maximum_vertices=200, production_by_id=productions,
                literal_root_terms=root_terms,
            )
        self.assertFalse(graph.complete)
        self.assertEqual(
            graph.root_provenance_frontier["missing_state_ids"],
            ["left", "right"],
        )

    def test_default_frontier_serialization_is_compact_but_replayable(self) -> None:
        missing = ["a", "b", "c"]
        full = {
            "reason": "missing_root_construction_provenance",
            "cone_id": "cone", "stage": "context_root_provenance",
            "missing_state_ids": missing, "missing_state_count": 3,
            "missing_state_set_sha256": stable_digest(missing),
            "first_missing_state_id": "a",
            "cursor_convention": "inclusive_first_missing_state",
        }
        atlas = WidthAtlas((), (), (), "q", (full,))
        compact = atlas.to_data()
        self.assertNotIn("missing_state_ids", compact["frontier"])
        self.assertEqual(compact["frontier"]["first_missing_state_id"], "a")
        self.assertEqual(compact["frontier"]["missing_state_count"], 3)
        detailed = atlas.to_data(include_graphs=True)
        self.assertEqual(detailed["full_frontiers"], [full])

    def test_interface_histograms_exclude_unmeasured_records(self) -> None:
        measured_certificate = SimpleNamespace(
            width=3, valid=True, exact_width=False,
        )
        common = {
            "parser_license": False,
            "incidence_upper": None,
            "incidence_lower_bound": None,
            "primal_lower_bound": None,
            "connected_component_count": 1,
            "biconnected_component_count": 1,
            "articulation_nodes": (),
            "directed_cut": SimpleNamespace(value=None),
        }
        measured = SimpleNamespace(
            **common, primal_upper=measured_certificate,
            max_exposed_interface=7, max_exposed_junction_interface=2,
        )
        unmeasured = SimpleNamespace(
            **common, primal_upper=None,
            max_exposed_interface=0, max_exposed_junction_interface=0,
        )
        report = WidthAtlas(
            (), (), (measured, unmeasured), "q", (),
        ).to_data()
        self.assertEqual(report["exact_term_bag_interface_histogram"], {7: 1})
        self.assertEqual(
            report["exact_junction_term_bag_interface_histogram"], {2: 1},
        )
        self.assertEqual(report["bag_interface_measured_record_count"], 1)
        self.assertEqual(report["bag_interface_unmeasured_record_count"], 1)

    def test_projection_never_imports_members_from_another_cone(self) -> None:
        graph = path_graph()
        nodes = tuple(row.node_id for row in graph.nodes)
        decomposition = _decomposition_from_elimination(
            nodes, graph.primal_edges, graph_kind="primal",
            factor_scopes=graph.factor_scopes,
        )
        in_cone = SimpleNamespace(
            member_id="inside", cone_id="cone", terms=(T0,),
            goal_pairs=(), resource_columns=(0,),
        )
        outside = SimpleNamespace(
            member_id="outside", cone_id="other", terms=(T1,),
            goal_pairs=((1, 2),), resource_columns=(1,),
        )
        quotient = SimpleNamespace(
            members=(in_cone, outside),
            member_class={"inside": 0, "outside": 1},
        )
        first = _signature_projection(graph, decomposition, quotient)
        second = _signature_projection(
            graph, decomposition,
            SimpleNamespace(members=(in_cone,), member_class={"inside": 0}),
        )
        self.assertEqual(first, second)

    def test_context_cap_is_an_explicit_frontier(self) -> None:
        root = SimpleNamespace(
            state_id="r", direction="forward", depth=0,
            terms=(T0, T1), boundary_entries=(), goal_pairs=(),
            resource_columns=(), demand_term=None,
            junction_component_count=0, derivation_contexts=((),),
        )
        cone = EndpointHypergraph("cone", T1, (T0, T1), (), True)
        fake_records = (SimpleNamespace(kind="margin"),
                        SimpleNamespace(kind="junction"))
        with patch("u3_plan16_width.compile_columns",
                   return_value=fake_records), \
             patch("u3_plan16_width.spatial_class",
                   side_effect=lambda row: row.kind):
            graph = _context_graph_for_cone(
                cone, (root,), (), SimpleNamespace(complete_congruence=True),
                maximum_vertices=3, literal_root_terms=(T0, T1),
            )
        self.assertFalse(graph.complete)
        self.assertEqual(graph.frontier["reason"], "context_vertex_cap")
        self.assertIn(graph.root_terminal_id, graph.node_by_id)
        self.assertIn(graph.demand_terminal_id, graph.node_by_id)


if __name__ == "__main__":
    unittest.main()
