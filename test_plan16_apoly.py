#!/usr/bin/env python3
"""Independent Environment-A acceptance and mutation checks for Plan 16."""

from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace
import hashlib
import unittest
from unittest.mock import patch

from plan16_apoly_check import (
    _authenticate_operation_schedule,
    _check_decomposition,
    _check_width_authority,
    _check_context_root_provenance,
    _independent_compact_width_frontier,
    _independent_max_exposed_interface,
    _independent_max_exposed_junction_interface,
    _independent_backward_apply,
    _independent_meet,
    _independent_parallel_apply,
    _independent_root_provenance_frontier,
    _independent_partition,
    _independent_operation_result,
    _independent_projection,
    _nx_exact_vertex_cut,
    _stream_digest_row,
    apoly_report,
    nx,
    sp,
)
from u3_plan16_width import (
    ContextGraph, TypedNode,
    _decomposition_from_elimination,
)
from u3_branch import stable_digest


def pid(letter: str) -> str:
    return letter * 64


def replace_namespace(value: SimpleNamespace, **changes: object) -> SimpleNamespace:
    fields = vars(value).copy()
    fields.update(changes)
    return SimpleNamespace(**fields)


class Plan16ApolyHelperTests(unittest.TestCase):
    def test_capped_schedule_stops_before_poison_tail(self) -> None:
        stored = SimpleNamespace(
            member_id="member", family="unary", operation_id="a",
        )
        frontier = SimpleNamespace(
            family="unary", member_id="member", operation_id="b",
            checked=1,
        )
        quotient = SimpleNamespace(
            operation_ledger=(stored,), frontier=frontier,
        )

        def groups():
            yield "member", "unary", ("a", "b")
            raise AssertionError("capped verifier consumed unvisited tail")

        with patch(
            "plan16_apoly_check._independent_operation_groups",
            return_value=groups(),
        ):
            report = _authenticate_operation_schedule(
                quotient, (), (), (), {"member": (stored,)},
            )
        self.assertEqual(report["first_unvisited"]["operation_id"], "b")

    def test_schedule_rejects_duplicate_canonical_address(self) -> None:
        duplicate = (
            SimpleNamespace(member_id="member", family="unary",
                            operation_id="a"),
            SimpleNamespace(member_id="member", family="unary",
                            operation_id="a"),
        )
        quotient = SimpleNamespace(operation_ledger=duplicate, frontier=None)
        with self.assertRaisesRegex(Exception, "noncanonical or repeats"):
            _authenticate_operation_schedule(
                quotient, (), (), (), {"member": duplicate},
            )

    def test_independent_mixed_depth_unary_and_macro_filtering(self) -> None:
        t0 = (0, ((0, 1),))
        t1 = (1, ((1, 1),))
        shallow3 = (pid("a"), pid("b"), pid("c"))
        overdepth4 = shallow3 + (pid("d"),)
        production_id = pid("p")
        member = SimpleNamespace(
            terms=(t1,), goal_pairs=(),
            derivation_contexts=(shallow3, overdepth4),
            boundary_entries=(), resource_columns=(1,), demand_term=t1,
        )
        production = SimpleNamespace(
            production_id=production_id, required_terms=(t0,),
            produced_terms=(t1,), goal_pair=None,
            boundary_entries=((0, -1), (1, 1)),
        )
        interfaces = {
            **{value: (frozenset({t1}), False)
               for value in set(shallow3 + overdepth4)},
            production_id: (frozenset({t0, t1}), False),
        }
        with patch("plan16_apoly_check._junction_count", return_value=0):
            result, guard = _independent_backward_apply(
                member, production, interfaces=interfaces,
            )
            capped, capped_guard = _independent_backward_apply(
                replace_namespace(member, derivation_contexts=(overdepth4,)),
                production, interfaces=interfaces,
            )
        self.assertEqual(guard, "applied")
        self.assertEqual(result["derivation_contexts"],
                         (shallow3 + (production_id,),))
        self.assertEqual(result["depth"], 4)
        self.assertIsNone(capped)
        self.assertEqual(capped_guard, "depth_cap")

        shallow2 = shallow3[:2]
        overdepth3 = shallow3
        macro_terms = (pid("m"), pid("n"))
        macro_member = SimpleNamespace(
            direction="backward", terms=(t1,), goal_pairs=(),
            derivation_contexts=(shallow2, overdepth3), depth=2,
            boundary_entries=(), resource_columns=(1,), demand_term=t1,
            state_id=pid("s"),
        )
        item = SimpleNamespace(
            required_terms=(t0,), produced_terms=(t1,), goal_pairs=(),
            resource_columns=(0, 1), depth=2,
            provenances=(SimpleNamespace(terminal_multiset=macro_terms),),
            boundary_entries=((0, -1), (1, 1)), item_id=pid("i"),
        )
        macro_interfaces = {
            **{value: (frozenset({t1}), False)
               for value in set(shallow2 + overdepth3)},
            **{value: (frozenset({t0, t1}), False)
               for value in macro_terms},
        }
        with patch("plan16_apoly_check._junction_count", return_value=0):
            result, guard = _independent_parallel_apply(
                macro_member, item, interfaces=macro_interfaces,
            )
            capped, capped_guard = _independent_parallel_apply(
                replace_namespace(
                    macro_member, derivation_contexts=(overdepth3,), depth=3,
                ), item, interfaces=macro_interfaces,
            )
        self.assertEqual(guard, "applied")
        self.assertEqual(result["depth"], 4)
        self.assertIsNone(capped)
        self.assertEqual(capped_guard, "backward_macro_depth_cap")

        forward_root = tuple(sorted(
            (t0,) + tuple((index, ((index, 1),))
                          for index in range(2, 27))
        ))
        forward_member = replace_namespace(
            macro_member, direction="forward", terms=forward_root,
            resource_columns=(0,), demand_term=None,
        )
        forward_interfaces = {
            **{value: (frozenset({t0}), False)
               for value in set(shallow2 + overdepth3)},
            **{value: (frozenset({t0, t1}), False)
               for value in macro_terms},
        }
        with patch(
            "plan16_apoly_check._junction_count", return_value=0,
        ), patch(
            "plan16_apoly_check.fixed_anchor",
            return_value=SimpleNamespace(indices=()),
        ), patch(
            "plan16_apoly_check.compile_grammar",
            return_value=SimpleNamespace(root_terms=forward_root),
        ):
            forward_result, forward_guard = _independent_parallel_apply(
                forward_member, item, interfaces=forward_interfaces,
            )
        self.assertEqual(forward_guard, "applied")
        self.assertEqual(forward_result["depth"], 4)

    def test_independent_mixed_depth_meet_filters_pairs(self) -> None:
        terms = tuple((index, ((index, 1),)) for index in range(26))
        demand = terms[-1]
        shallow = (pid("a"), pid("b"))
        overdepth = shallow + (pid("d"),)
        forward = SimpleNamespace(
            direction="forward", cone_id="cone", cone_demand_term=demand,
            terms=terms, resource_columns=(0,), goal_pairs=(), depth=2,
            derivation_contexts=(shallow, overdepth), member_id=pid("f"),
            boundary_entries=(),
        )
        backward = SimpleNamespace(
            direction="backward", cone_id="cone", cone_demand_term=demand,
            terms=(demand,), resource_columns=(25,), goal_pairs=(), depth=2,
            derivation_contexts=((pid("x"), pid("y")),),
            member_id=pid("r"), demand_term=demand, boundary_entries=(),
        )
        interfaces = {
            pid("a"): (frozenset({terms[0]}), False),
            pid("b"): (frozenset({terms[0]}), False),
            pid("d"): (frozenset({terms[1]}), True),
            pid("x"): (frozenset({demand}), False),
            pid("y"): (frozenset({demand}), False),
        }
        with patch(
            "plan16_apoly_check.compile_grammar",
            return_value=SimpleNamespace(root_terms=terms),
        ), patch(
            "plan16_apoly_check._independent_result_seed",
            return_value=("seed",),
        ):
            meet = _independent_meet(
                forward, backward, interfaces=interfaces,
            )
            no_meet = _independent_meet(
                replace_namespace(
                    forward, derivation_contexts=(overdepth,), depth=3,
                ), backward, interfaces=interfaces,
            )
        self.assertEqual(meet[0], "compatible")
        self.assertEqual(no_meet, ("depth_cap", None, None, None))

    def test_independent_meet_replays_leaf_anchor_and_boundary_guards(self) -> None:
        terms = tuple((index, ((index, 1),)) for index in range(26))
        demand = terms[-1]
        forward = SimpleNamespace(
            direction="forward", cone_id="cone",
            cone_demand_term=demand, terms=terms, resource_columns=(),
            goal_pairs=((0, 1), (2, 3)), depth=0,
            derivation_contexts=((),), member_id=pid("f"),
            boundary_entries=(),
        )
        backward = SimpleNamespace(
            direction="backward", cone_id="cone",
            cone_demand_term=demand, terms=(demand,), resource_columns=(),
            goal_pairs=((4, 5), (6, 7)), depth=0,
            derivation_contexts=((),), member_id=pid("b"),
            demand_term=demand, boundary_entries=(),
        )
        with patch(
            "plan16_apoly_check.fixed_anchor",
            return_value=SimpleNamespace(indices=()),
        ):
            self.assertEqual(
                _independent_meet(forward, backward, interfaces={}),
                ("leaf_cap", None, None, None),
            )
        with patch(
            "plan16_apoly_check.fixed_anchor",
            return_value=SimpleNamespace(indices=(demand[0],)),
        ):
            self.assertEqual(
                _independent_meet(
                    replace_namespace(forward, goal_pairs=()),
                    replace_namespace(backward, goal_pairs=()),
                    interfaces={},
                ),
                ("backward_frontier_consumes_fixed_anchor",
                 None, None, None),
            )
        with patch(
            "plan16_apoly_check.fixed_anchor",
            return_value=SimpleNamespace(indices=()),
        ), patch(
            "plan16_apoly_check.compile_grammar",
            return_value=SimpleNamespace(root_terms=terms),
        ):
            self.assertEqual(
                _independent_meet(
                    replace_namespace(
                        forward, goal_pairs=(),
                        boundary_entries=((0, 1),),
                    ),
                    replace_namespace(backward, goal_pairs=()),
                    interfaces={},
                ),
                ("boundary_mismatch", None, None, None),
            )

    def test_stream_digest_is_length_framed_and_canonical(self) -> None:
        left = hashlib.sha256()
        right = hashlib.sha256()
        _stream_digest_row(left, {"b": 2, "a": 1})
        _stream_digest_row(right, {"a": 1, "b": 2})
        self.assertEqual(left.hexdigest(), right.hexdigest())
        joined = hashlib.sha256()
        _stream_digest_row(joined, ["ab", "c"])
        separate = hashlib.sha256()
        _stream_digest_row(separate, ["a", "bc"])
        self.assertNotEqual(joined.hexdigest(), separate.hexdigest())

    @unittest.skipUnless(nx is not None, "requires apoly NetworkX")
    def test_networkx_directed_cut_rejects_mutated_edge(self) -> None:
        nodes = tuple(TypedNode(value, kind, value) for value, kind in (
            ("root", "root_terminal"), ("state", "state"),
            ("factor", "factor"), ("demand", "demand_terminal"),
        ))
        graph = ContextGraph(
            "cone", (0, ((0, 1),)), nodes,
            (("root", "state"), ("state", "factor"),
             ("factor", "demand")),
            (("factor", "demand"), ("factor", "state"),
             ("root", "state")),
            (), (("factor", ("factor", "state")),),
            "root", "demand", True, None,
        )
        self.assertEqual(_nx_exact_vertex_cut(graph, directed=True)[0], 1)
        broken = replace(graph, directed_edges=(
            ("root", "state"), ("factor", "demand"),
        ))
        self.assertEqual(_nx_exact_vertex_cut(broken, directed=True)[0], 0)

    @unittest.skipUnless(nx is not None, "requires apoly NetworkX")
    def test_decomposition_checker_recomputes_running_intersection(self) -> None:
        nodes = tuple(TypedNode(value, "state", value)
                      for value in ("a", "b", "c"))
        graph = ContextGraph(
            "cone", (0, ((0, 1),)), nodes, (),
            (("a", "b"), ("b", "c")),
            (("a", "b"), ("b", "c")), (), "a", "c", True, None,
        )
        certificate = _decomposition_from_elimination(
            ("a", "b", "c"), graph.primal_edges, graph_kind="primal",
        )
        self.assertTrue(_check_decomposition(graph, certificate)["valid"])
        broken = replace(certificate, tree_edges=())
        self.assertFalse(_check_decomposition(graph, broken)["valid"])

    def test_partition_keeps_concrete_member_ids(self) -> None:
        rows = (SimpleNamespace(member_id="a"),
                SimpleNamespace(member_id="b"))
        self.assertEqual(_independent_partition(
            rows, {"a": "same", "b": "same"},
        ), (("a", "b"),))

    def test_projection_filters_other_cones(self) -> None:
        nodes = (TypedNode("p", "term_port", "p", value_digest="v"),)
        graph = ContextGraph(
            "cone", (0, ((0, 1),)), nodes, (), (), (), (),
            "p", "p", True, None,
        )
        certificate = SimpleNamespace(bags=(("p",),))
        inside = SimpleNamespace(
            member_id="inside", cone_id="cone", terms=((0, ((0, 1),)),),
            goal_pairs=(), resource_columns=(0,),
        )
        outside = SimpleNamespace(
            member_id="outside", cone_id="other", terms=((1, ((1, 1),)),),
            goal_pairs=((1, 2),), resource_columns=(1,),
        )
        with_outside = SimpleNamespace(
            members=(inside, outside),
            member_class={"inside": 0, "outside": 1},
        )
        alone = SimpleNamespace(
            members=(inside,), member_class={"inside": 0},
        )
        self.assertEqual(
            _independent_projection(graph, certificate, with_outside),
            _independent_projection(graph, certificate, alone),
        )

    @unittest.skipUnless(nx is not None, "requires apoly NetworkX")
    def test_width_authority_recomputes_lower_and_exact_value(self) -> None:
        nodes = tuple(TypedNode(value, "state", value)
                      for value in ("a", "b", "c", "d"))
        edges = (("a", "b"), ("b", "c"), ("c", "d"), ("a", "d"))
        graph = ContextGraph(
            "cone", (0, ((0, 1),)), nodes, (), edges, edges, (),
            "a", "c", True, None,
        )
        certificate = _decomposition_from_elimination(
            tuple(row.node_id for row in nodes), edges,
            graph_kind="primal",
        )
        exact = replace(
            certificate, method="exact_elimination_branch_and_bound",
            exact_width=True,
        )
        self.assertEqual(_check_width_authority(graph, exact, 2), 2)
        with self.assertRaisesRegex(Exception, "stored width lower"):
            _check_width_authority(graph, exact, 1)

    def test_independent_interface_collapses_duplicate_occurrences(self) -> None:
        term = (0, ((0, 1),))
        other = (1, ((1, 1),))
        nodes = (
            TypedNode("a", "term_port", "a", junction=True, term_key=term),
            TypedNode("b", "gluing", "b", junction=True, term_key=term),
            TypedNode("c", "term_port", "c", term_key=other),
        )
        graph = ContextGraph(
            "cone", term, nodes, (), (), (), (), "a", "b", True, None,
        )
        self.assertEqual(_independent_max_exposed_interface(
            graph, SimpleNamespace(bags=(("a", "b", "c"),)),
        ), 2)
        self.assertEqual(_independent_max_exposed_junction_interface(
            graph, SimpleNamespace(bags=(("a", "b", "c"),)),
        ), 1)

    def test_independent_frontier_compaction_keeps_cursor_not_witness_list(self) -> None:
        missing = ["a", "b"]
        full = {
            "reason": "missing_root_construction_provenance",
            "missing_state_ids": missing,
            "missing_state_count": len(missing),
            "missing_state_set_sha256": stable_digest(missing),
            "first_missing_state_id": "a",
            "cursor_convention": "inclusive_first_missing_state",
        }
        compact = _independent_compact_width_frontier(full)
        self.assertNotIn("missing_state_ids", compact)
        self.assertEqual(compact["first_missing_state_id"], "a")
        forged = dict(full, first_missing_state_id="b")
        with self.assertRaisesRegex(Exception, "witness/cursor"):
            _independent_compact_width_frontier(forged)

    def test_root_provenance_frontier_is_derived_not_trusted(self) -> None:
        root = SimpleNamespace(
            state_id="r", direction="forward", depth=0,
            terms=((0, ((0, 1),)),),
        )
        orphan = SimpleNamespace(
            state_id="o", direction="forward", depth=2,
            terms=((1, ((1, 1),)),),
        )
        nodes = tuple(TypedNode(value, kind, value, state_id=(
            value if kind == "state" else ""
        )) for value, kind in (
            ("root", "root_terminal"), ("r", "state"),
            ("o", "state"), ("demand", "demand_terminal"),
        ))
        graph = ContextGraph(
            "cone", (1, ((1, 1),)), nodes,
            (("root", "r"), ("o", "demand")),
            (("o", "demand"), ("r", "root")), (), (),
            "root", "demand", False, None,
        )
        states = {"r": root, "o": orphan}
        expected = _independent_root_provenance_frontier(
            graph, states, {}, states, {}, root.terms,
        )
        self.assertIsNotNone(expected)
        graph = replace(graph, root_provenance_frontier=expected)
        self.assertEqual(_check_context_root_provenance(
            graph, states, {}, states, {},
            root.terms,
        ), 1)
        forged = replace(graph, root_provenance_frontier={
            **expected, "missing_state_ids": ["r"],
        })
        with self.assertRaisesRegex(
            Exception, "root-provenance frontier disagrees"
        ):
            _check_context_root_provenance(
                forged, states, {}, states, {},
                root.terms,
            )

    def test_disconnected_producer_cycle_is_not_root_reachable(self) -> None:
        t0 = (0, ((0, 1),))
        t1 = (1, ((1, 1),))
        t2 = (2, ((2, 1),))
        root_terms = (t0, t1, t2)
        states = {
            "root": SimpleNamespace(
                state_id="root", direction="forward", depth=0,
                terms=root_terms, boundary_entries=(), goal_pairs=(),
                resource_columns=(), demand_term=None,
                junction_component_count=0, derivation_contexts=((),),
            ),
            "left": SimpleNamespace(
                state_id="left", direction="forward", depth=1,
                terms=(t0, t1), boundary_entries=((2, -1),),
                goal_pairs=(), resource_columns=(1, 2), demand_term=None,
                junction_component_count=0,
                derivation_contexts=(("p",),),
            ),
            "right": SimpleNamespace(
                state_id="right", direction="forward", depth=1,
                terms=(t0, t2), boundary_entries=((1, -1),),
                goal_pairs=(), resource_columns=(1, 2), demand_term=None,
                junction_component_count=0,
                derivation_contexts=(("q",),),
            ),
        }
        transitions = {
            "p": SimpleNamespace(
                transition_id="p", cone_id="cone",
                source_state_id="left", result_state_id="right",
                production_id="p", reason="applied",
            ),
            "q": SimpleNamespace(
                transition_id="q", cone_id="cone",
                source_state_id="right", result_state_id="left",
                production_id="q", reason="applied",
            ),
        }
        productions = {
            "p": SimpleNamespace(
                production_id="p",
                required_terms=(t1,), produced_terms=(t2,),
                boundary_entries=((1, -1), (2, 1)), goal_pair=None,
            ),
            "q": SimpleNamespace(
                production_id="q",
                required_terms=(t2,), produced_terms=(t1,),
                boundary_entries=((1, 1), (2, -1)), goal_pair=None,
            ),
        }
        graph = ContextGraph(
            "cone", t1, (), (), (), (), (), "root", "demand", False, None,
        )
        frontier = _independent_root_provenance_frontier(
            graph, states, transitions, states, productions, root_terms,
        )
        self.assertEqual(frontier["missing_state_ids"], ["left", "right"])

    def test_missing_root_provenance_cannot_claim_completeness(self) -> None:
        state = SimpleNamespace(
            state_id="o", direction="forward", depth=1,
            terms=((1, ((1, 1),)),),
        )
        graph = ContextGraph(
            "cone", (1, ((1, 1),)), (), (), (), (), (),
            "root", "demand", True, None, {
                "reason": "missing_root_construction_provenance",
                "missing_state_ids": ["o"], "missing_state_count": 1,
                "missing_state_set_sha256": "0" * 64,
            },
        )
        with self.assertRaisesRegex(Exception, "frontier disagrees|complete"):
            _check_context_root_provenance(
                graph, ("o",), {}, {"o": state}, {},
                ((0, ((0, 1),)),),
            )

    def test_capped_quotient_schedule_binds_inclusive_frontier(self) -> None:
        stored = SimpleNamespace(
            member_id="member", family="unary", operation_id="a",
        )
        frontier = SimpleNamespace(
            family="unary", member_id="member", operation_id="b",
            checked=1,
        )
        quotient = SimpleNamespace(
            operation_ledger=(stored,), frontier=frontier,
        )
        groups = (("member", "unary", ("a", "b")),)
        with patch(
            "plan16_apoly_check._independent_operation_groups",
            return_value=iter(groups),
        ):
            report = _authenticate_operation_schedule(
                quotient, (), (), (), {"member": (stored,)},
            )
        self.assertEqual(report["schedule_prefix_count"], 1)
        self.assertEqual(report["first_unvisited"]["operation_id"], "b")

        forged = SimpleNamespace(
            operation_ledger=(stored,),
            frontier=SimpleNamespace(
                family="unary", member_id="member", operation_id="a",
                checked=1,
            ),
        )
        with patch(
            "plan16_apoly_check._independent_operation_groups",
            return_value=iter(groups),
        ), self.assertRaisesRegex(Exception, "inclusive first-unvisited"):
            _authenticate_operation_schedule(
                forged, (), (), (), {"member": (stored,)},
            )

    def test_independent_result_maps_into_merged_context_member(self) -> None:
        result = {
            "direction": "forward", "terms": (), "boundary_entries": (),
            "goal_pairs": (), "demand_term": None,
            "junction_component_count": 0, "resource_columns": (),
            "derivation_contexts": (("a" * 64,),), "state_id": "state",
        }
        retained = SimpleNamespace(
            member_id="retained", cone_id="cone", state_id="state",
            direction="forward", terms=(), boundary_entries=(),
            goal_pairs=(), demand_term=None, junction_component_count=0,
            resource_columns=(),
            derivation_contexts=(("a" * 64,), ("b" * 64,)),
        )
        source = SimpleNamespace(cone_id="cone")
        index = {(
            "cone", "state",
            ("forward", (), (), (), 0, None, 0, ()),
        ): retained}
        with patch(
            "plan16_apoly_check._independent_result_seed",
            return_value=("seed",),
        ), patch(
            "plan16_apoly_check._independent_context_member_id",
            return_value="child-application",
        ):
            _, application_id, result_member_id = (
                _independent_operation_result(
                    result, source, "operation", index,
                )
            )
        self.assertEqual(application_id, "child-application")
        self.assertEqual(result_member_id, "retained")


@unittest.skipUnless(
    nx is not None and sp is not None,
    "optional checks run inside the shared read-only apoly environment",
)
class Plan16ApolyIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        # The consolidated call must run first so its before/after snapshots
        # surround the heavyweight campaign rather than cached no-ops.
        cls.report = apoly_report()

    def test_registry_resume_reconstruction(self) -> None:
        report = self.report["registry_resume"]
        self.assertEqual(report["status"], "passed")
        self.assertEqual(report["production_count"], 39_926)
        self.assertEqual(report["base_production_count"], 29_682)
        self.assertEqual(report["base_oriented_side_pair_count"], 29_658)
        self.assertEqual(
            report["base_shared_side_extra_operation_count"], 24,
        )
        self.assertEqual(report["learned_pre_dedup_count"], 10_244)
        self.assertEqual(report["legacy_processed_prefix_count"], 301_266)
        self.assertFalse(report["production_report_dictionary_imported"])

    def test_all_obligations_and_cones(self) -> None:
        report = self.report["obligations_cones"]
        self.assertEqual(report["status"], "passed")
        self.assertEqual(report["raw_obligation_count"], 1_440)
        self.assertEqual(report["demand_cone_count"], 96)
        self.assertGreater(report["unique_obligation_count"], 0)
        self.assertFalse(report["production_report_dictionary_imported"])

    def test_retained_domain_quotient_refinement(self) -> None:
        report = self.report["quotient"]
        self.assertEqual(report["status"], "passed")
        self.assertGreater(report["member_count"], 0)
        self.assertGreater(report["operation_signature_count"], 0)
        self.assertGreaterEqual(report["operation_replay_count"], 0)
        self.assertEqual(
            report["operation_schedule_prefix_count"],
            report["operation_signature_count"],
        )
        self.assertEqual(
            report["operation_frontier_present"],
            report["operation_first_unvisited"] is not None,
        )
        self.assertFalse(report["production_report_dictionary_imported"])

    def test_networkx_width_certificates(self) -> None:
        report = self.report["width"]
        self.assertEqual(report["status"], "passed")
        self.assertEqual(report["context_graph_count"], 96)
        self.assertGreaterEqual(report["networkx_exact_cut_check_count"], 0)
        self.assertFalse(report["production_report_dictionary_imported"])

    def test_consolidated_environment_is_read_only(self) -> None:
        report = self.report
        self.assertEqual(report["status"], "passed")
        self.assertEqual(report["environment"], "apoly_read_only")
        self.assertTrue(report["environment_comparison"][
            "apoly_environment_unchanged"
        ])
        self.assertEqual(report["environment_comparison"][
            "plan16_access_mode"
        ], "read_only")
        self.assertFalse(report["neighbor_repository_writes"])
        self.assertFalse(report["environment_install_or_upgrade_performed"])


if __name__ == "__main__":
    unittest.main()
