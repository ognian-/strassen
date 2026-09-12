#!/usr/bin/env python3
"""Focused exact/preimage tests for Plan 28's filtered chart."""

from __future__ import annotations

from types import SimpleNamespace
import unittest

from plan28_bridge_records import (
    BridgeNode, BridgePresentation, ChartPreimage,
)
from test_plan27_schedule import chain_domain
from u3_branch import stable_digest
from u3_plan28_bridge import BridgeSearchLimits, compile_bridge_atlas
from u3_plan28_parser import (
    _classify_ambiguity, compile_filtered_chart,
    parser_control_reconstruction,
)


def _two_equal_bridges():
    handoff, atlas, _first, second, _spectator = chain_domain()
    base = atlas.interfaces[0]
    demand_id = base.demand_id
    identity_id = stable_digest("plan28-parser-identity")
    inherited_id = stable_digest("plan28-parser-inherited")
    selectors = (
        SimpleNamespace(
            lift_id=identity_id, demand_id=demand_id, scope="identity",
            logical_count=1, service_ids=(),
            missing_companion_ids=(base.relation.required_terms[0].term_sha256,),
        ),
        SimpleNamespace(
            lift_id=inherited_id, demand_id=demand_id,
            scope="static_service_class", logical_count=1,
            service_ids=(second.service_id,),
            missing_companion_ids=(base.relation.required_terms[0].term_sha256,),
        ),
    )
    interface = SimpleNamespace(
        demand_id=demand_id, relation_id=base.relation_id,
        relation=base.relation, primary_relation=base.relation,
        target_witness=base.target_witness, r2_witness=base.r2_witness,
        cooutputs=(),
        protected_m_witness_id=stable_digest("plan28-parser-protected"),
        sealed_anchor_witness_ids=(),
    )
    live = SimpleNamespace(
        interfaces=(interface,), selector_lifts=selectors,
        services=atlas.services, source_terms=atlas.source_terms,
    )
    x = base.relation.required_terms[0]
    decoded = BridgeNode.create(
        operation_id=stable_digest("plan28-parser-decoded"),
        role="decoded_family", required_terms=atlas.source_terms,
        produced_terms=(x,), physical_cooutput_terms=(x,),
        joint_realization_id=stable_digest("plan28-parser-joint"),
        family_id="synthetic-family:parser",
        decoder_id=stable_digest("plan28-parser-decoder"),
        source_parameters=((0, 1),), target_parameters=((1, 1),),
        interface_width=1,
    )
    decoded_side_id = stable_digest({
        "schema": "plan28_bridge_causal_side_data_v1",
        "role": decoded.role,
        "joint_realization_id": decoded.joint_realization_id,
        "family_id": decoded.family_id,
        "decoder_id": decoded.decoder_id,
        "source_parameters": [list(row) for row in decoded.source_parameters],
        "target_parameters": [list(row) for row in decoded.target_parameters],
    })
    zero = BridgeNode.create(
        operation_id=stable_digest("plan28-parser-zero"),
        role="zero_relation", required_terms=atlas.source_terms,
        produced_terms=(x,), physical_cooutput_terms=(x,),
        # This synthetic relation carries the same already-recovered side
        # datum, so it really is an equality-state competitor to the decoded
        # presentation rather than merely a same-tensor/different-K row.
        observational_byproducts=(decoded_side_id,),
    )
    compiled = compile_bridge_atlas(
        SimpleNamespace(
            **vars(handoff), handoff_id=stable_digest("plan28-parser-handoff"),
        ),
        live, extra_suppliers=(decoded, zero),
        limits=BridgeSearchLimits(
            max_live_states=128, max_bridge_nodes=1,
            seconds_per_selector=5,
        ),
    )
    assert len(compiled.bridges) == 2
    return compiled.bridges


def _replay(bridge: BridgePresentation, owner: str, resource: str = ""):
    target = bridge.external_produced_terms[0]
    occurrence_id = stable_digest(("plan28-parser-occurrence", owner))
    occurrence = SimpleNamespace(
        occurrence_id=occurrence_id, witness=target, owners=(owner,),
        parent_occurrence_ids=(), producer_id=bridge.relation_id,
    )
    checkpoint = SimpleNamespace(occurrences=(occurrence,))
    prefix = SimpleNamespace(
        materialized=True, checkpoint=checkpoint,
        target_occurrence_id=occurrence_id, collision_columns=(),
        supplier_resource_ids=(() if not resource else (resource,)),
    )
    return SimpleNamespace(bridge_id=bridge.bridge_id, prefixes=(prefix,))


def _identity_bridge(label: str, demand_id: str, witness) -> BridgePresentation:
    relation_id = stable_digest(("plan28-parser-relation", label))
    selector_id = stable_digest(("plan28-parser-selector", label))
    node = BridgeNode.create(
        operation_id=relation_id, role="target_relation",
        required_terms=(witness,), produced_terms=(witness,),
        physical_cooutput_terms=(),
    )
    return BridgePresentation.create(
        demand_id=demand_id, relation_id=relation_id,
        selector_ids=(selector_id,), execution_nodes=(node,),
        execution_order=(node.node_id,),
        external_required_terms=(witness,),
        external_produced_terms=(witness,), missing_source_counter=(),
        collision_columns=(), resource_ids=(), resource_reuse=False,
        peak_weight=1, target_external_multiplicity=1,
        target_from_g=True, protected_preserved=True,
        anchor_preserved=True, r2_ready=True, execution_ready=True,
        source_ready=True,
        decoded_side_data_ids=(), unresolved_bag=(), interface_width=0,
    )


class Plan28ParserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.bridges = _two_equal_bridges()

    def test_abstract_chart_retains_both_equal_boundary_preimages(self) -> None:
        chart = compile_filtered_chart(self.bridges, max_depth=1)
        self.assertEqual(len(chart.abstract_items), 1)
        self.assertEqual(len(chart.abstract_items[0].preimages), 2)
        self.assertEqual(len(chart.applicable_items), 0)
        self.assertEqual(dict(chart.rejection_counts)["literal_replay_absent"],
                         2)
        self.assertEqual(len(chart.ambiguities), 1)
        ambiguity = chart.ambiguities[0]
        self.assertEqual(ambiguity.classification,
                         "nontrivial_critical_pair")
        self.assertTrue(ambiguity.exact_difference_zero)

    def test_literal_replay_promotes_but_does_not_replace_abstract_view(
        self,
    ) -> None:
        owner = stable_digest("plan28-parser-shared-owner")
        replays = tuple(_replay(row, owner) for row in self.bridges)
        chart = compile_filtered_chart(
            self.bridges, replays=replays, max_depth=1,
        )
        self.assertEqual(len(chart.abstract_items), 1)
        self.assertEqual(len(chart.applicable_items), 1)
        self.assertEqual(len(chart.applicable_items[0].preimages), 2)
        # One ambiguity is algebraic and one has literal block applicability.
        self.assertEqual(len(chart.ambiguities), 2)
        self.assertTrue(all(row.exact_difference_zero
                            for row in chart.ambiguities))

    def test_owner_and_resource_context_remain_applicability_keys(self) -> None:
        replays = (
            _replay(
                self.bridges[0], stable_digest("plan28-parser-owner-a"),
                stable_digest("plan28-parser-resource-a"),
            ),
            _replay(
                self.bridges[1], stable_digest("plan28-parser-owner-b"),
                stable_digest("plan28-parser-resource-b"),
            ),
        )
        chart = compile_filtered_chart(
            self.bridges, replays=replays, max_depth=1,
        )
        self.assertEqual(len(chart.abstract_items), 1)
        self.assertEqual(len(chart.applicable_items), 2)
        self.assertEqual(len(chart.ambiguities), 1)
        self.assertNotEqual(
            chart.applicable_items[0].applicable_key,
            chart.applicable_items[1].applicable_key,
        )

    def test_terminal_preimage_population_is_all_or_exhausted(self) -> None:
        chart = compile_filtered_chart(self.bridges, max_depth=1,
                                       state_limit=1)
        self.assertTrue(chart.budget_exhausted)
        self.assertEqual(dict(chart.rejection_counts)[
            "terminal_preimage_capacity"
        ], 1)
        self.assertEqual(len(chart.abstract_items), 1)
        self.assertEqual(len(chart.abstract_items[0].preimages), 1)

    def test_join_exhaustion_retains_every_abstract_terminal(self) -> None:
        _handoff, atlas, _first, _second, _spectator = chain_domain()
        witness = atlas.source_terms[0]
        bridges = (
            _identity_bridge(
                "join-cap-left",
                stable_digest("plan28-parser-join-cap-demand-left"),
                witness,
            ),
            _identity_bridge(
                "join-cap-right",
                stable_digest("plan28-parser-join-cap-demand-right"),
                next(row for row in atlas.source_terms if row != witness),
            ),
        )
        chart = compile_filtered_chart(bridges, max_depth=2,
                                       state_limit=2)
        self.assertTrue(chart.budget_exhausted)
        self.assertEqual(dict(chart.rejection_counts)["preimage_capacity"], 1)
        terminal_ids = {
            preimage.presentation_ids[0]
            for item in chart.abstract_items
            for preimage in item.preimages
            if preimage.derivation_dag[0] == "terminal"
        }
        self.assertEqual(terminal_ids,
                         {bridge.bridge_id for bridge in bridges})

    def test_ambiguity_exhaustion_has_an_explicit_capacity_reason(self) -> None:
        _handoff, atlas, _first, _second, _spectator = chain_domain()
        witness = atlas.source_terms[0]
        demand_id = stable_digest("plan28-parser-ambiguity-cap-demand")
        bridges = tuple(
            _identity_bridge(f"ambiguity-cap-{index}", demand_id, witness)
            for index in range(4)
        )
        chart = compile_filtered_chart(
            bridges, max_depth=1, state_limit=4,
        )
        self.assertTrue(chart.budget_exhausted)
        self.assertEqual(dict(chart.rejection_counts)[
            "ambiguity_capacity"
        ], 1)
        self.assertEqual(len(chart.ambiguities), 4)
        self.assertEqual(len(chart.abstract_items[0].target_provenance_ids), 4)

    def test_ambiguity_labels_use_expanded_presentation_semantics(self) -> None:
        _handoff, atlas, _first, _second, _spectator = chain_domain()
        witness = atlas.source_terms[0]
        left = _identity_bridge(
            "alias-left", stable_digest("plan28-parser-alias-demand"),
            witness,
        )
        right = _identity_bridge(
            "alias-right", left.demand_id, witness,
        )
        left_preimage = ChartPreimage.terminal(left.bridge_id)
        right_preimage = ChartPreimage.terminal(right.bridge_id)
        self.assertEqual(_classify_ambiguity(
            left_preimage, right_preimage,
            {left.bridge_id: left, right.bridge_id: right},
        ), "provenance_alias")

        spectator = BridgeNode.create(
            operation_id=stable_digest("plan28-parser-order-spectator"),
            role="zero_relation", required_terms=(witness,),
            produced_terms=(witness,), execution_ordinal=1,
        )
        target = left.execution_nodes[0]
        def ordered(order):
            return BridgePresentation.create(
                demand_id=left.demand_id, relation_id=left.relation_id,
                selector_ids=left.selector_ids,
                execution_nodes=(target, spectator), execution_order=order,
                external_required_terms=(witness,),
                external_produced_terms=(witness,),
                missing_source_counter=(), collision_columns=(),
                resource_ids=(), resource_reuse=False, peak_weight=1,
                target_external_multiplicity=1, target_from_g=True,
                protected_preserved=True, anchor_preserved=True,
                r2_ready=True, execution_ready=True, source_ready=True,
                decoded_side_data_ids=(), unresolved_bag=(),
                interface_width=0,
            )
        forward = ordered((target.node_id, spectator.node_id))
        backward = ordered((spectator.node_id, target.node_id))
        self.assertEqual(_classify_ambiguity(
            ChartPreimage.terminal(forward.bridge_id),
            ChartPreimage.terminal(backward.bridge_id),
            {forward.bridge_id: forward, backward.bridge_id: backward},
        ), "order_only")

    def test_disjoint_addition_composes_exact_counters(self) -> None:
        _handoff, atlas, _first, _second, _spectator = chain_domain()
        source = atlas.source_terms
        left = _identity_bridge(
            "left", stable_digest("plan28-parser-demand-left"), source[0],
        )
        right_witness = next(row for row in source if row != source[0])
        right = _identity_bridge(
            "right", stable_digest("plan28-parser-demand-right"),
            right_witness,
        )
        chart = compile_filtered_chart((left, right), max_depth=2)
        composite = tuple(row for row in chart.abstract_items
                          if len(row.consumed_demands) == 2)
        self.assertEqual(len(composite), 1)
        self.assertEqual(len(composite[0].required_counter), 2)
        self.assertEqual(len(composite[0].produced_counter), 2)
        self.assertEqual(len(composite[0].preimages), 1)

    def test_closest_failure_frontier_is_an_abstract_diagnostic_terminal(
        self,
    ) -> None:
        _handoff, atlas, _first, _second, _spectator = chain_domain()
        selector_id = stable_digest("plan28-parser-diagnostic-selector")
        bridge = _identity_bridge(
            "diagnostic", stable_digest("plan28-parser-diagnostic-demand"),
            atlas.source_terms[0],
        )
        frontier = SimpleNamespace(
            selector_id=selector_id, presentation=bridge,
            first_failed_gate="execution_order_ready",
            search_exit_kind="finite_exhaustion",
        )
        outcome = SimpleNamespace(selector_id=selector_id)
        chart = compile_filtered_chart(SimpleNamespace(
            bridges=(), closest_frontiers=(frontier,), outcomes=(outcome,),
        ), max_depth=1)
        self.assertEqual(len(chart.abstract_items), 1)
        self.assertEqual(len(chart.applicable_items), 0)
        counts = dict(chart.rejection_counts)
        self.assertEqual(counts["closest:execution_order_ready"], 1)
        self.assertEqual(counts["search_exit:finite_exhaustion"], 1)

    def test_positive_controls_run_through_disjoint_chart_kernel(self) -> None:
        controls = {
            "complete": True,
            "flexible_111_and_absorption": {
                "absorption_table_verified": True,
                "equations_verified": 729,
            },
            "disjoint_rectangular_decoders": {
                "mixed_parameters_recovered": True, "sector_count": 6,
            },
            "block26": {
                "coordinate_equations_checked": 729,
                "sheared_equations_checked": 729,
                "mixed_equations_checked": 729,
            },
            "corpus_fixed_teacher": {
                "exact_fixed_presentation_replayed": True,
            },
        }
        report = parser_control_reconstruction(controls)
        self.assertTrue(report["complete"])
        self.assertEqual(report["decoded_sector_terminal_count"], 6)
        self.assertEqual(report["disjoint_compositions_applied"], 5)
        self.assertEqual(len(report["decoded_terminal_node_ids"]), 6)
        self.assertEqual(len(report["decoded_decoder_ids"]), 6)
        self.assertEqual(len(report["composed_presentation_ids"]), 6)
        self.assertEqual(report["decoded_decoder_count"], 6)
        self.assertEqual(report["composed_presentation_count"], 6)
        self.assertEqual(report["decoded_terminal_node_ids_sha256"],
                         stable_digest(tuple(
                             report["decoded_terminal_node_ids"]
                         )))
        self.assertEqual(report["decoded_decoder_ids_sha256"],
                         stable_digest(tuple(report["decoded_decoder_ids"])))
        self.assertEqual(report["composed_presentation_ids_sha256"],
                         stable_digest(tuple(
                             report["composed_presentation_ids"]
                         )))


if __name__ == "__main__":
    unittest.main()
