#!/usr/bin/env python3
"""Focused unit tests for Plan 29's named-context evaluator."""

from __future__ import annotations

from types import SimpleNamespace
import unittest

from plan17_records import TermWitness
from plan28_bridge_records import BridgeNode, witness_counter
from u3_anchor import fixed_anchor
from u3_branch import stable_digest
from u3_plan18_cover import witness_from_rank_one
from u3_plan29_focus import (
    _compile_l1_selector_frontiers, _pareto_class, _presentation_trial,
    compile_b478_joint_trials,
)
from u3_plan28_bridge import _presentations
from u3_plan29_shell import B478_DEMAND_ID, compile_plan29_shell


class Plan29FocusTests(unittest.TestCase):
    def test_pareto_taxonomy_separates_guard_change_from_cost_only(self) -> None:
        self.assertEqual(
            _pareto_class(
                (1, 1, 0, 1, 0, 25), (2, 1, 0, 1, 1, 25),
                causal_reduction=False,
            ),
            "guard_priority_tradeoff",
        )
        self.assertEqual(
            _pareto_class(
                (1, 1, 0, 1, 0, 25), (1, 1, 0, 1, 1, 25),
                causal_reduction=False,
            ),
            "cost_only",
        )

    @staticmethod
    def _gauge_variant(
        witness: TermWitness, axes: tuple[int, int], label: str,
    ) -> TermWitness:
        factors = tuple(
            tuple(-value for value in factor) if axis in axes else factor
            for axis, factor in enumerate(witness.factors)
        )
        payload = {
            "schema": "plan17_literal_term_witness_v1",
            "column": witness.column,
            "entries": [list(row) for row in witness.entries],
            "factors": [list(row) for row in factors],
            "spatial_class": witness.spatial_class,
            "profile": witness.profile,
            "flexible": witness.flexible,
        }
        return TermWitness(
            witness.column, witness.entries, factors,
            witness.spatial_class, witness.profile, witness.flexible,
            stable_digest(payload),
        )

    def test_named_four_supplier_evaluator_checks_all_orders(self) -> None:
        anchor = fixed_anchor()
        terms = tuple(witness_from_rank_one(index, term) for index, term in zip(
            anchor.indices[:6], anchor.decomposition.terms[:6], strict=True,
        ))
        original, r2 = terms[:2]
        factors = (
            tuple(-value for value in original.factors[0]),
            tuple(-value for value in original.factors[1]),
            original.factors[2],
        )
        target_payload = {
            "schema": "plan17_literal_term_witness_v1",
            "column": original.column,
            "entries": [list(row) for row in original.entries],
            "factors": [list(row) for row in factors],
            "spatial_class": original.spatial_class,
            "profile": original.profile, "flexible": original.flexible,
        }
        target = TermWitness(
            original.column, original.entries, factors,
            original.spatial_class, original.profile, original.flexible,
            stable_digest(target_payload),
        )
        nodes = [BridgeNode.create(
            operation_id=stable_digest(("p29-four", 0)),
            role="target_relation", required_terms=(original,),
            produced_terms=(target,), execution_ordinal=0,
        )] + [BridgeNode.create(
            operation_id=stable_digest(("p29-four", ordinal)),
            role="fixed_service", required_terms=(term,),
            produced_terms=(term,), execution_ordinal=ordinal,
        ) for ordinal, term in enumerate(terms[2:6], start=1)]
        interface = SimpleNamespace(
            demand_id=stable_digest("p29-four-demand"),
            relation_id=nodes[0].operation_id,
            target_witness=target, r2_witness=r2,
            protected_m_witness_id=stable_digest("protected"),
            sealed_anchor_witness_ids=(), peak_ceiling=30,
        )
        result = _presentation_trial(
            label="test", interface=interface, source=terms,
            nodes=nodes, selector_ids=(stable_digest("selector"),),
        )
        self.assertEqual(result["orders_checked"], 120)
        self.assertEqual(result["collision_free_executable_order_count"], 120)
        self.assertEqual(result["first_failed_gate"], "r2_ready")

    def test_b478_atomic_joint_tests_both_exact_producers(self) -> None:
        shell = compile_plan29_shell()
        producer = shell.b478_source_producers[0]
        target = shell.target_witness
        # The test source makes the producer applicable.  The real campaign
        # uses the full anchored source and discovers the exact residual port.
        source = producer.required_terms
        fake_r2 = producer.required_terms[0]
        relation = SimpleNamespace(
            relation_id=shell.b478_joint.target_relation_id,
            required_terms=shell.b478_joint.target_relation_required_terms,
            produced_terms=shell.b478_joint.target_relation_produced_terms,
        )
        interface = SimpleNamespace(
            demand_id=B478_DEMAND_ID, relation_id=relation.relation_id,
            relation=relation, target_witness=target, r2_witness=fake_r2,
            missing_companions=shell.b478_joint.target_relation_required_terms,
            protected_m_witness_id=stable_digest("protected-b478"),
            sealed_anchor_witness_ids=(), peak_ceiling=100,
        )
        service_ids = tuple(sorted({identifier for row in
                                    shell.b478_source_producers
                                    for identifier in row.represented_service_ids}))
        lifts = tuple(SimpleNamespace(
            demand_id=B478_DEMAND_ID,
            lift_id=stable_digest(("b478-lift", ordinal)),
            scope="default_service_class", service_ids=service_ids,
        ) for ordinal in range(5))
        result = compile_b478_joint_trials(
            shell=shell, live_handoff=SimpleNamespace(source_terms=source),
            interfaces=SimpleNamespace(interfaces=(interface,),
                                       selector_lifts=lifts),
        )
        self.assertEqual(result["trial_count"], 2)
        self.assertTrue(all(row["exact_729_replay"]
                            for row in result["trials"]))
        self.assertTrue(all(row["atomic_joint_not_false_sequentialized"]
                            for row in result["trials"]))
        self.assertTrue(all(row["causal_deficit_reduction"]
                            for row in result["trials"]))
        self.assertTrue(all(row["pareto_class"] == "guard_priority_tradeoff"
                            for row in result["trials"]))
        self.assertTrue(all(row["status"]
                            == "exact_port_hit_no_improvement"
                            for row in result["trials"]))
        self.assertTrue(all(not row["resource_reuse"]
                            for row in result["trials"]))

    def test_l1_frontier_incidence_finds_new_selector_and_proves_nonimpact(
        self,
    ) -> None:
        anchor = fixed_anchor()
        source = tuple(witness_from_rank_one(index, term) for index, term in zip(
            anchor.indices[:2], anchor.decomposition.terms[:2], strict=True,
        ))
        affected_hole = self._gauge_variant(source[0], (0, 1), "hole-a")
        affected_target = self._gauge_variant(source[0], (0, 2), "target-a")
        unaffected_hole = self._gauge_variant(source[1], (0, 1), "hole-u")
        unaffected_target = self._gauge_variant(source[1], (0, 2), "target-u")
        selector_a = stable_digest("selector-a")
        selector_u = stable_digest("selector-u")
        demand_a = stable_digest("demand-a")
        demand_u = stable_digest("demand-u")
        interfaces = []
        outcomes = []
        frontiers = []
        lifts = []
        for demand_id, selector_id, hole, target in (
            (demand_a, selector_a, affected_hole, affected_target),
            (demand_u, selector_u, unaffected_hole, unaffected_target),
        ):
            relation_id = stable_digest(("relation", demand_id))
            interface = SimpleNamespace(
                demand_id=demand_id, relation_id=relation_id,
                target_witness=target, r2_witness=target,
                protected_m_witness_id=stable_digest(("protected", demand_id)),
                sealed_anchor_witness_ids=(), peak_ceiling=10,
            )
            node = BridgeNode.create(
                operation_id=relation_id, role="target_relation",
                required_terms=(hole,), produced_terms=(target,),
                execution_ordinal=0,
            )
            presentation = _presentations(
                interface=interface, demand_id=demand_id,
                selector_ids=(selector_id,), nodes=(node,), source=source,
                target=target, r2=target,
            )[0]
            frontier_id = stable_digest(("frontier", demand_id))
            lift_id = stable_digest(("lift", demand_id))
            interfaces.append(interface)
            lifts.append(SimpleNamespace(
                demand_id=demand_id, lift_id=lift_id, scope="identity",
                service_ids=(),
            ))
            frontiers.append({
                "frontier_id": frontier_id,
                "presentation": presentation.to_data(include_terms=True),
            })
            outcomes.append({
                "selector_id": selector_id, "demand_id": demand_id,
                "lift_id": lift_id, "closest_frontier_id": frontier_id,
                "best_missing_counter": [list(row) for row in
                                           witness_counter((hole,))],
            })

        primitive_id = stable_digest("primitive-forward")
        reverse_id = stable_digest("primitive-reverse")
        primitives = (
            SimpleNamespace(
                primitive_id=primitive_id, required_terms=(source[0],),
                produced_terms=(affected_hole,),
                provenance_ids=(stable_digest("primitive-forward-proof"),),
            ),
            SimpleNamespace(
                primitive_id=reverse_id, required_terms=(affected_hole,),
                produced_terms=(source[0],),
                provenance_ids=(stable_digest("primitive-reverse-proof"),),
            ),
        )
        atlas = _compile_l1_selector_frontiers(
            plan28_document={"bridges": {
                "outcomes": outcomes, "closest_frontiers": frontiers,
            }},
            shell=SimpleNamespace(primitives=primitives, hole_demands=()),
            live_handoff=SimpleNamespace(source_terms=source),
            interfaces=SimpleNamespace(
                interfaces=tuple(interfaces), selector_lifts=tuple(lifts),
                postings=SimpleNamespace(produced_for=lambda _witness: ()),
            ),
            expected_selector_count=2, expected_primitive_count=2,
            expected_affected_count=1, expected_newly_affected_count=1,
        )
        self.assertEqual(atlas["affected_selector_count"], 1)
        self.assertEqual(atlas["newly_affected_selector_count"], 1)
        self.assertEqual(atlas["trial_count"], 1)
        signatures = {row["selector_id"]: row
                      for row in atlas["signatures"]}
        self.assertTrue(signatures[selector_a]["posting_changed"])
        self.assertTrue(signatures[selector_a][
            "declared_reachability_changed"
        ])
        self.assertEqual(
            signatures[selector_u]["old_posting_signature_id"],
            signatures[selector_u]["new_posting_signature_id"],
        )
        self.assertEqual(
            signatures[selector_u]["old_declared_reachability_id"],
            signatures[selector_u]["new_declared_reachability_id"],
        )
        trial = atlas["trials"][0]
        self.assertEqual(trial["selector_ids"], [selector_a])
        self.assertEqual(trial["primitive_id"], primitive_id)
        self.assertEqual(trial["status"], "complete_route")


if __name__ == "__main__":
    unittest.main()
