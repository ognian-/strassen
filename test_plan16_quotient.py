#!/usr/bin/env python3
"""Focused mutation and authority checks for the Plan-16 quotient."""

from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from u3_branch import stable_digest
from u3_plan15_chart import ChartState
from u3_plan16_quotient import (
    ContextMember,
    OperationSignature,
    QuotientAtlas,
    QuotientFrontier,
    _classes,
    _apply_g15_backward,
    _apply_g15_parallel_forward,
    _apply_g15_parallel_backward,
    _exposed_terms,
    _meet_observation,
    _meet_signature,
    _refine_operation_classes,
    _result_observation,
    _streaming_list_digest,
)


T0 = (0, ((0, 1),))
T1 = (1, ((1, 1),))


def pid(letter: str) -> str:
    return letter * 64


def replace_namespace(value: SimpleNamespace, **changes: object) -> SimpleNamespace:
    fields = vars(value).copy()
    fields.update(changes)
    return SimpleNamespace(**fields)


def member(
    *, terms=(T0,), goal_pairs=(), resources=(0,), contexts=((),),
    direction="forward", demand=None, cone_id="global", cone_demand=None,
) -> ContextMember:
    boundary = ()
    state_id = stable_digest({
        "schema": "plan15_chart_application_state_v1",
        "direction": direction,
        "terms": [[column, [list(row) for row in entries]]
                  for column, entries in terms],
        "boundary": [],
        "goal_pairs": [list(pair) for pair in goal_pairs],
        "demand": (None if demand is None else
                   [demand[0], [list(row) for row in demand[1]]]),
        "junction_component_count": 0,
        "resource_columns": list(resources),
    })
    member_id = stable_digest({
        "schema": "plan16_context_member_v1",
        "state_id": state_id,
        "derivation_contexts": [list(row) for row in contexts],
        "resource_columns": list(resources),
        "cone_id": cone_id,
        "cone_demand": (None if cone_demand is None else
                        [cone_demand[0],
                         [list(row) for row in cone_demand[1]]]),
        "anchor_binding": "signed_c0",
    })
    return ContextMember(
        member_id, direction, demand, tuple(terms), boundary,
        tuple(goal_pairs), len(contexts[0]), 0, tuple(resources),
        tuple(contexts), cone_id, cone_demand,
        frozenset({T0, T1}), frozenset(),
    )


class QuotientTests(unittest.TestCase):
    def test_streaming_list_digest_matches_canonical_digest(self) -> None:
        rows = [("a", 1, None), ("b", 2, ("nested", True))]
        self.assertEqual(_streaming_list_digest(iter(rows)), stable_digest(rows))

    def test_mixed_depth_backward_unary_filters_exact_contexts(self) -> None:
        shallow = (pid("a"), pid("b"), pid("c"))
        overdepth = shallow + (pid("d"),)
        production_id = pid("p")
        state = SimpleNamespace(
            terms=(T1,), goal_pairs=(), derivation_contexts=(
                shallow, overdepth,
            ), boundary_entries=(), resource_columns=(1,), demand_term=T1,
        )
        production = SimpleNamespace(
            production_id=production_id, required_terms=(T0,),
            produced_terms=(T1,), goal_pair=None,
            boundary_entries=((0, -1), (1, 1)),
        )
        interfaces = {
            **{value: (frozenset({T1}), False)
               for value in set(shallow + overdepth)},
            production_id: (frozenset({T0, T1}), False),
        }
        with patch(
            "u3_plan16_resume.extended_interface_registry",
            return_value=interfaces,
        ), patch(
            "u3_plan16_resume._component_count_extended",
            side_effect=lambda context, _: int(pid("d") in context),
        ), patch(
            "u3_plan16_quotient._junction_count", return_value=0,
        ), patch(
            "u3_plan15_chart._base_production_interfaces", return_value={},
        ):
            result, guard = _apply_g15_backward(state, production)
            capped, capped_guard = _apply_g15_backward(
                replace_namespace(state, derivation_contexts=(overdepth,)),
                production,
            )
        self.assertEqual(guard, "applied")
        self.assertEqual(result.derivation_contexts,
                         (shallow + (production_id,),))
        self.assertEqual(result.depth, 4)
        self.assertIsNone(capped)
        self.assertEqual(capped_guard, "depth_cap")

    def test_mixed_depth_macro_and_meet_filter_combinations(self) -> None:
        shallow = (pid("a"), pid("b"))
        overdepth = shallow + (pid("d"),)
        macro_terms = (pid("m"), pid("n"))
        state = SimpleNamespace(
            direction="backward", terms=(T1,), goal_pairs=(),
            derivation_contexts=(shallow, overdepth), depth=2,
            boundary_entries=(), resource_columns=(1,), demand_term=T1,
            state_id=pid("s"),
        )
        item = SimpleNamespace(
            required_terms=(T0,), produced_terms=(T1,), goal_pairs=(),
            resource_columns=(0, 1), depth=2,
            provenances=(SimpleNamespace(terminal_multiset=macro_terms),),
            boundary_entries=((0, -1), (1, 1)), item_id=pid("i"),
        )
        interfaces = {
            **{value: (frozenset({T1}), False)
               for value in set(shallow + overdepth)},
            **{value: (frozenset({T0, T1}), False)
               for value in macro_terms},
        }
        with patch(
            "u3_plan16_resume.extended_interface_registry",
            return_value=interfaces,
        ), patch(
            "u3_plan16_resume._component_count_extended",
            side_effect=lambda context, _: int(pid("d") in context),
        ), patch(
            "u3_plan16_quotient._junction_count", return_value=0,
        ):
            result, guard = _apply_g15_parallel_backward(state, item)
            capped, capped_guard = _apply_g15_parallel_backward(
                replace_namespace(
                    state, derivation_contexts=(overdepth,), depth=3,
                ), item,
            )
        self.assertEqual(guard, "applied")
        self.assertEqual(result.depth, 4)
        self.assertIsNone(capped)
        self.assertEqual(capped_guard, "backward_macro_depth_cap")

        forward_root = tuple(sorted(
            (T0,) + tuple((index, ((index, 1),))
                          for index in range(2, 27))
        ))
        forward_state = replace_namespace(
            state, direction="forward", terms=forward_root,
            resource_columns=(0,), demand_term=None,
        )
        forward_interfaces = {
            **{value: (frozenset({T0}), False)
               for value in set(shallow + overdepth)},
            **{value: (frozenset({T0, T1}), False)
               for value in macro_terms},
        }
        with patch(
            "u3_plan16_resume.extended_interface_registry",
            return_value=forward_interfaces,
        ), patch(
            "u3_plan16_resume._component_count_extended",
            side_effect=lambda context, _: int(pid("d") in context),
        ), patch(
            "u3_plan16_quotient._junction_count", return_value=0,
        ), patch(
            "u3_plan16_quotient.fixed_anchor",
            return_value=SimpleNamespace(indices=()),
        ), patch(
            "u3_plan16_quotient.compile_grammar",
            return_value=SimpleNamespace(root_terms=forward_root),
        ):
            forward_result, forward_guard = _apply_g15_parallel_forward(
                forward_state, item,
            )
        self.assertEqual(forward_guard, "applied")
        self.assertEqual(forward_result.depth, 4)

        terms = tuple((index, ((index, 1),)) for index in range(26))
        demand = terms[-1]
        forward = SimpleNamespace(
            direction="forward", cone_id="cone", cone_demand_term=demand,
            terms=terms, resource_columns=(0,), goal_pairs=(), depth=2,
            derivation_contexts=(shallow, overdepth), member_id=pid("f"),
            anchor_binding="signed_c0", consumable_terms=frozenset(terms),
            boundary_entries=(),
        )
        backward = SimpleNamespace(
            direction="backward", cone_id="cone", cone_demand_term=demand,
            terms=(demand,), resource_columns=(25,), goal_pairs=(), depth=2,
            derivation_contexts=((pid("x"), pid("y")),),
            member_id=pid("r"), demand_term=demand, boundary_entries=(),
        )
        meet_interfaces = {
            pid("a"): (frozenset({terms[0]}), False),
            pid("b"): (frozenset({terms[0]}), False),
            pid("d"): (frozenset({terms[1]}), True),
            pid("x"): (frozenset({demand}), False),
            pid("y"): (frozenset({demand}), False),
        }
        with patch(
            "u3_plan16_resume.extended_interface_registry",
            return_value=meet_interfaces,
        ), patch(
            "u3_plan16_resume._component_count_extended",
            side_effect=lambda context, _: int(pid("d") in context),
        ), patch(
            "u3_plan16_quotient.compile_grammar",
            return_value=SimpleNamespace(root_terms=terms),
        ), patch(
            "u3_plan16_quotient._q_app_signature", return_value=("seed",),
        ):
            meet = _meet_observation(forward, backward)
            no_meet = _meet_observation(
                replace_namespace(
                    forward, derivation_contexts=(overdepth,), depth=3,
                ), backward,
            )
        self.assertEqual(meet[0], "compatible")
        self.assertEqual(no_meet, ("depth_cap", None, None, None))

    def test_equality_bucket_forgets_pair_partition_only(self) -> None:
        left = member(goal_pairs=((0, 1), (2, 3)))
        right = member(goal_pairs=((0, 2), (1, 3)))
        with patch("u3_plan16_quotient._junction_terms", return_value=()), \
             patch("u3_plan16_quotient._exposed_terms",
                   side_effect=lambda terms, _: tuple(terms)), \
             patch("u3_plan16_quotient._junction_count", return_value=0):
            self.assertEqual(left.q_eq, right.q_eq)
            self.assertNotEqual(left.q_app_seed, right.q_app_seed)

    def test_resource_and_provenance_are_member_bound(self) -> None:
        original = member()
        changed_resource = member(resources=(0, 1))
        changed_provenance = member(contexts=(("a" * 64,),))
        self.assertNotEqual(original.member_id, changed_resource.member_id)
        self.assertNotEqual(original.member_id, changed_provenance.member_id)

    def test_cone_binding_is_part_of_both_quotients(self) -> None:
        left = member(cone_id="a", cone_demand=T0)
        right = member(cone_id="b", cone_demand=T1)
        with patch("u3_plan16_quotient._junction_terms", return_value=()), \
             patch("u3_plan16_quotient._exposed_terms",
                   side_effect=lambda terms, _: tuple(terms)), \
             patch("u3_plan16_quotient._junction_count", return_value=0):
            self.assertNotEqual(left.q_eq, right.q_eq)
            self.assertNotEqual(left.q_app_seed, right.q_app_seed)

    def test_meet_rejects_cross_cone_pair(self) -> None:
        forward = member(terms=(T0, T1), resources=(0, 1),
                         cone_id="a", cone_demand=T0)
        backward = member(
            terms=(T1,), resources=(1,), direction="backward", demand=T0,
            cone_id="b", cone_demand=T0,
        )
        self.assertEqual(_meet_signature(forward, backward),
                         ("cone_mismatch", None))

    def test_future_consumable_margin_term_stays_exposed(self) -> None:
        class Record:
            def __init__(self, kind: str) -> None:
                self.kind = kind

        with patch("u3_plan16_quotient.compile_columns",
                   return_value=(Record("margin"), Record("pure"))), \
             patch("u3_plan16_quotient.spatial_class",
                   side_effect=lambda row: row.kind):
            self.assertEqual(_exposed_terms((T0, T1), frozenset({T0})),
                             (T0, T1))
            self.assertEqual(_exposed_terms((T0,), frozenset()), ())

    def test_meet_observes_resource_history(self) -> None:
        forward = member(terms=(T0, T1), resources=(0, 1))
        backward = member(
            terms=(T1,), resources=(0, 1), direction="backward", demand=T0,
        )
        guard, result = _meet_signature(forward, backward)
        self.assertEqual(guard, "resource_overlap")
        self.assertIsNone(result)

    def test_meet_replays_leaf_anchor_and_boundary_guards(self) -> None:
        terms = tuple((index, ((index, 1),)) for index in range(26))
        demand = terms[-1]
        base = dict(
            cone_id="cone", cone_demand_term=demand, terms=terms,
            resource_columns=(), depth=0, derivation_contexts=((),),
            anchor_binding="signed_c0", consumable_terms=frozenset(terms),
        )
        forward = SimpleNamespace(
            direction="forward", member_id=pid("f"), demand_term=None,
            boundary_entries=(), goal_pairs=((0, 1), (2, 3)), **base,
        )
        backward = SimpleNamespace(
            direction="backward", member_id=pid("b"), terms=(demand,),
            demand_term=demand, boundary_entries=(), resource_columns=(),
            goal_pairs=((4, 5), (6, 7)), depth=0,
            derivation_contexts=((),), cone_id="cone",
            cone_demand_term=demand, anchor_binding="signed_c0",
        )
        with patch(
            "u3_plan16_quotient.fixed_anchor",
            return_value=SimpleNamespace(indices=()),
        ):
            self.assertEqual(
                _meet_observation(forward, backward),
                ("leaf_cap", None, None, None),
            )
        with patch(
            "u3_plan16_quotient.fixed_anchor",
            return_value=SimpleNamespace(indices=(demand[0],)),
        ):
            self.assertEqual(
                _meet_observation(
                    replace_namespace(forward, goal_pairs=()),
                    replace_namespace(backward, goal_pairs=()),
                ),
                ("backward_frontier_consumes_fixed_anchor",
                 None, None, None),
            )
        with patch(
            "u3_plan16_quotient.fixed_anchor",
            return_value=SimpleNamespace(indices=()),
        ), patch(
            "u3_plan16_quotient.compile_grammar",
            return_value=SimpleNamespace(root_terms=terms),
        ):
            self.assertEqual(
                _meet_observation(
                    replace_namespace(
                        forward, goal_pairs=(),
                        boundary_entries=((0, 1),),
                    ),
                    replace_namespace(backward, goal_pairs=()),
                ),
                ("boundary_mismatch", None, None, None),
            )

    def test_upstream_frontier_downgrades_but_retained_domain_is_stable(self) -> None:
        row = member()
        atlas = QuotientAtlas(
            (row,), ((row.member_id,),), ((row.member_id,),), (), 1, (),
            None, QuotientFrontier(
                "cone_overlay", row.member_id, "next", 0
            ),
            "g15_plus",
        )
        self.assertFalse(atlas.complete_congruence)
        self.assertTrue(atlas.stable_on_retained_domain)
        self.assertEqual(atlas.to_data()["status"],
                         "stable_on_retained_domain_only")

    def test_class_partition_does_not_mix_members(self) -> None:
        left = member()
        right = member(resources=(0, 1))
        rows = (left, right)
        classes = _classes(rows, {
            left.member_id: "same", right.member_id: "same",
        })
        self.assertEqual(classes, (tuple(sorted((left.member_id,
                                                 right.member_id))),))
        with self.assertRaisesRegex(Exception, "ID does not bind"):
            replace(right, resource_columns=(0,))

    def test_two_step_result_class_split_propagates_to_predecessors(self) -> None:
        member_ids = ("a", "b", "c", "d")
        seed_keys = {"a": "source", "b": "source",
                     "c": "target", "d": "target"}
        ledger = (
            OperationSignature(
                "a", "unary", "go", "applied", "target-seed",
                "app-c", "c",
            ),
            OperationSignature(
                "b", "unary", "go", "applied", "target-seed",
                "app-d", "d",
            ),
            OperationSignature(
                "c", "unary", "mark", "left_guard", None,
            ),
            OperationSignature(
                "d", "unary", "mark", "right_guard", None,
            ),
        )
        classes, rounds, splits = _refine_operation_classes(
            member_ids, seed_keys, ledger,
        )
        self.assertEqual(classes, (("a",), ("b",), ("c",), ("d",)))
        self.assertEqual(rounds, 3)
        self.assertEqual(tuple(row.round_index for row in splits), (1, 2))
        self.assertEqual(splits[1].distinguishing_operation_id, "go")

    def test_merged_context_result_propagates_recursive_split(self) -> None:
        first = "a" * 64
        second = "b" * 64
        outsider = "c" * 64
        with patch("u3_plan15_chart._base_production_interfaces",
                   return_value={}):
            child = ChartState(
                "forward", (T0,), (), (), 0, 1, (first,), 0, None, False,
                ((first,),), (0,),
            )
            merged = ChartState(
                "forward", (T0,), (), (), 0, 1, (first,), 0, None, False,
                ((first,), (second,)), (0,),
            )
        retained = ContextMember.from_state(merged, cone_id="cone")
        source = member(cone_id="cone")
        index = {
            ("cone", merged.state_id, merged.application_key): retained,
        }
        with patch(
            "u3_plan16_quotient._result_seed", return_value=("seed",),
        ):
            seed, application_id, result_member_id = _result_observation(
                child, source, index, operation_id="go",
            )
        self.assertIsNotNone(seed)
        self.assertNotEqual(application_id, retained.member_id)
        self.assertEqual(result_member_id, retained.member_id)

        with patch("u3_plan15_chart._base_production_interfaces",
                   return_value={}):
            unrepresented = replace(
                child, derivation=(outsider,),
                derivation_contexts=((outsider,),),
            )
        with patch(
            "u3_plan16_quotient._result_seed", return_value=("seed",),
        ):
            self.assertIsNone(_result_observation(
                unrepresented, source, index, operation_id="go",
            )[2])

        member_ids = ("left", "right", retained.member_id, "other-target")
        seed_keys = {
            "left": "source", "right": "source",
            retained.member_id: "target", "other-target": "target",
        }
        ledger = (
            OperationSignature(
                "left", "unary", "go", "applied", seed,
                application_id, result_member_id,
            ),
            OperationSignature(
                "right", "unary", "go", "applied", seed,
                "other-application", "other-target",
            ),
            OperationSignature(
                retained.member_id, "unary", "mark", "left_guard", None,
            ),
            OperationSignature(
                "other-target", "unary", "mark", "right_guard", None,
            ),
        )
        classes, rounds, splits = _refine_operation_classes(
            member_ids, seed_keys, ledger,
        )
        self.assertEqual(len(classes), 4)
        self.assertEqual(rounds, 3)
        self.assertEqual(splits[-1].distinguishing_operation_id, "go")


if __name__ == "__main__":
    unittest.main()
