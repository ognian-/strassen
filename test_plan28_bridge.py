#!/usr/bin/env python3
"""Focused bounded bridge synthesis tests for Plan 28."""

from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace
import unittest

from exact_linalg import Z
from plan28_bridge_records import BridgeNode, Plan28BridgeRecordError
from tensor_scheme import MatrixFormat, RankOneTerm
from test_plan27_schedule import _service, chain_domain
from u3_branch import stable_digest
from u3_compiler import compile_columns
from u3_plan18_cover import witness_from_rank_one
from u3_plan28_bridge import (
    BridgeSearchLimits, _presentations, _state_key, _strict_subcounter,
    _subcounter, compile_bridge_atlas,
)


def _selector(
    label: object, demand_id: str, *, scope: str,
    service_ids: tuple[str, ...], missing_id: str,
) -> object:
    return SimpleNamespace(
        lift_id=stable_digest(("plan28-test-lift", label)),
        demand_id=demand_id, scope=scope,
        logical_count=1 if scope == "identity" else len(service_ids),
        service_ids=service_ids, missing_companion_ids=(missing_id,),
    )


def _interface(base: object, demand_id: str | None = None) -> object:
    return SimpleNamespace(
        demand_id=base.demand_id if demand_id is None else demand_id,
        relation_id=base.relation_id, relation=base.relation,
        primary_relation=base.relation, target_witness=base.target_witness,
        r2_witness=base.r2_witness, cooutputs=(),
        protected_m_witness_id=stable_digest("plan28-test-protected"),
        sealed_anchor_witness_ids=(),
    )


class Plan28BridgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        handoff, atlas, first, second, spectator = chain_domain()
        cls.base_handoff = SimpleNamespace(
            **vars(handoff), handoff_id=stable_digest("plan28-test-handoff"),
        )
        cls.base_atlas = atlas
        cls.first = first
        cls.second = second
        cls.spectator = spectator
        cls.base_interface = atlas.interfaces[0]
        cls.x = cls.base_interface.relation.required_terms[0]

    def _extra(self, label: str, role: str = "decoded_family") -> BridgeNode:
        values = {}
        if role == "decoded_family":
            values.update(
                joint_realization_id=stable_digest(
                    ("plan28-test-joint", label),
                ),
                family_id=f"synthetic-family:{label}",
                decoder_id=stable_digest(("plan28-test-decoder", label)),
                source_parameters=((0, 1),),
                target_parameters=((1, 1),),
            )
        return BridgeNode.create(
            operation_id=stable_digest(("plan28-test-extra", label)),
            role=role, required_terms=self.base_atlas.source_terms,
            produced_terms=(self.x,), physical_cooutput_terms=(self.x,),
            interface_width=2, **values,
        )

    def _compile(
        self, selectors: tuple[object, ...], *, services=None,
        extra_suppliers=(), max_nodes=2, diagnostics=(),
        retained_limit=4_096, flexible_limit=4_096,
        checkpoint_callback=None,
    ):
        interface = _interface(self.base_interface)
        atlas = SimpleNamespace(
            interfaces=(interface,), selector_lifts=selectors,
            services=(self.base_atlas.services if services is None
                      else tuple(services)),
            source_terms=self.base_atlas.source_terms,
        )
        return compile_bridge_atlas(
            self.base_handoff, atlas, extra_suppliers=extra_suppliers,
            family_diagnostics=diagnostics,
            checkpoint_callback=checkpoint_callback,
            limits=BridgeSearchLimits(
                max_live_states=256, max_bridge_nodes=max_nodes,
                seconds_per_selector=5,
                max_retained_presentations_per_demand=retained_limit,
                max_flexible_attempt_entries=flexible_limit,
            ),
        )

    @staticmethod
    def _scaled_witness(
        scalar: int, factor_scalars: tuple[int, int, int], *, split=False,
    ):
        assert factor_scalars[0] * factor_scalars[1] * factor_scalars[2] \
            == scalar
        basis = ((1, 1) + (0,) * 7) if split else ((1,) + (0,) * 8)
        singleton = (1,) + (0,) * 8
        term = RankOneTerm(
            MatrixFormat(3, 3, 3).tensor_space(Z),
            (
                tuple(factor_scalars[0] * value for value in basis),
                tuple(factor_scalars[1] * value for value in singleton),
                tuple(factor_scalars[2] * value for value in singleton),
            ),
        )
        masks = tuple(sum(1 << index for index, value in enumerate(factor)
                          if value) for factor in term.factors)
        column = next(row.index for row in compile_columns()
                      if row.factor_support_masks == masks)
        return witness_from_rank_one(column, term)

    def _diamond_domain(self):
        x, u, v, w, source = (
            self._scaled_witness(12, scales, split=True)
            for scales in (
                (1, 1, 12), (1, 2, 6), (1, 3, 4),
                (2, 1, 6), (2, 2, 3),
            )
        )
        target = self._scaled_witness(12, (1, 1, 12))
        r2_basis = (0, 1) + (0,) * 7
        r2_term = RankOneTerm(
            MatrixFormat(3, 3, 3).tensor_space(Z),
            (tuple(12 * value for value in r2_basis),
             (1,) + (0,) * 8, (1,) + (0,) * 8),
        )
        r2_masks = tuple(sum(1 << index for index, value in enumerate(factor)
                             if value) for factor in r2_term.factors)
        r2_column = next(row.index for row in compile_columns()
                         if row.factor_support_masks == r2_masks)
        r2 = witness_from_rank_one(r2_column, r2_term)
        relation_id = stable_digest("plan28-test-diamond-G")
        relation = SimpleNamespace(
            relation_id=relation_id, operation_id=relation_id,
            required_terms=(x,), produced_terms=(target, r2),
        )
        first = _service("plan28-diamond-first", (u,), (x,))
        services = (
            first,
            _service("plan28-diamond-left-1", (v,), (u,)),
            _service("plan28-diamond-right-1", (w,), (u,)),
            _service("plan28-diamond-left-2", (source,), (v,)),
            _service("plan28-diamond-right-2", (source,), (w,)),
        )
        demand_id = stable_digest("plan28-test-diamond-demand")
        interface = SimpleNamespace(
            demand_id=demand_id, relation_id=relation_id,
            relation=relation, primary_relation=relation,
            target_witness=target, r2_witness=r2, cooutputs=(),
            protected_m_witness_id=stable_digest(
                "plan28-test-diamond-protected"
            ),
            sealed_anchor_witness_ids=(),
        )
        selector = _selector(
            "diamond", demand_id, scope="static_service_class",
            service_ids=(first.service_id,), missing_id=x.term_sha256,
        )
        handoff = SimpleNamespace(
            handoff_id=stable_digest("plan28-test-diamond-handoff"),
            source_terms=(source,), services=services,
        )
        atlas = SimpleNamespace(
            interfaces=(interface,), selector_lifts=(selector,),
            source_terms=(source,), services=services,
        )
        return handoff, atlas

    def test_progress_order_rejects_a_smaller_incomparable_hole(self) -> None:
        first = stable_digest("plan28-progress-first")
        second = stable_digest("plan28-progress-second")
        replacement = stable_digest("plan28-progress-replacement")
        baseline = ((first, 1), (second, 1))
        self.assertFalse(_subcounter(((replacement, 1),), baseline))
        self.assertFalse(_strict_subcounter(((replacement, 1),), baseline))
        self.assertTrue(_subcounter(((first, 1),), baseline))
        self.assertTrue(_strict_subcounter(((first, 1),), baseline))

    def test_identity_does_not_borrow_a_first_fixed_service(self) -> None:
        demand_id = self.base_interface.demand_id
        missing = self.x.term_sha256
        identity = _selector(
            "identity", demand_id, scope="identity", service_ids=(),
            missing_id=missing,
        )
        inherited = _selector(
            "inherited", demand_id, scope="static_service_class",
            service_ids=(self.second.service_id,), missing_id=missing,
        )
        atlas = self._compile((identity, inherited))
        by_id = {row.selector_id: row for row in atlas.outcomes}
        self.assertEqual(by_id[inherited.lift_id].disposition, "exact_bridge")
        self.assertEqual(by_id[identity.lift_id].disposition,
                         "budget_exhausted")
        bridge = atlas.bridges[0]
        self.assertEqual(bridge.selector_ids, (inherited.lift_id,))
        self.assertEqual(len(bridge.execution_nodes), 3)
        self.assertTrue(bridge.applicable and bridge.r2_ready)

    def test_genuine_extra_opens_identity_and_retains_equal_state_dags(
        self,
    ) -> None:
        demand_id = self.base_interface.demand_id
        missing = self.x.term_sha256
        identity = _selector(
            "extra-identity", demand_id, scope="identity", service_ids=(),
            missing_id=missing,
        )
        inherited = _selector(
            "extra-inherited", demand_id, scope="static_service_class",
            service_ids=(self.second.service_id,), missing_id=missing,
        )
        decoded = self._extra("decoded")
        zero = self._extra("zero", "zero_relation")
        atlas = self._compile(
            (identity, inherited), extra_suppliers=(decoded, zero),
            max_nodes=1,
        )
        self.assertEqual({row.disposition for row in atlas.outcomes},
                         {"exact_bridge"})
        self.assertEqual(len(atlas.bridges), 2)
        self.assertTrue(all(
            row.selector_ids == tuple(sorted((identity.lift_id,
                                              inherited.lift_id)))
            for row in atlas.bridges
        ))
        # Their exteriors agree, but their grammar capacities differ: using a
        # causal-family slot is not the same future state as using the one
        # zero-relation slot.  Both expanded DAGs nevertheless survive.
        self.assertTrue(all(row.states_merged == 0
                            for row in atlas.outcomes))
        self.assertTrue(all(len(row.bridge_ids) == 2
                            for row in atlas.outcomes))
        manifest = atlas.grammar_manifest
        self.assertEqual(dict(manifest.initial_port_hit_counts)[
            "decoded_family"
        ], 1)
        self.assertEqual(dict(manifest.initial_port_hit_counts)[
            "zero_relation"
        ], 1)
        self.assertGreater(dict(manifest.transition_role_counts)[
            "decoded_family"
        ], 0)
        self.assertGreater(dict(manifest.transition_role_counts)[
            "zero_relation"
        ], 0)

    def test_missing_supplier_is_a_finite_incidence_hole_not_a_cokernel(self) -> None:
        demand_id = self.base_interface.demand_id
        selector = _selector(
            "grammar-boundary", demand_id, scope="static_service_class",
            service_ids=(self.spectator.service_id,),
            missing_id=self.x.term_sha256,
        )
        atlas = self._compile((selector,), services=(self.spectator,))
        outcome = atlas.outcomes[0]
        self.assertEqual(outcome.disposition, "grammar_hole")
        self.assertIn("declared_bridge_grammar", outcome.reason)
        self.assertTrue(outcome.finite_incidence_separator)
        self.assertFalse(outcome.family_wide_cokernel_separator)

        diagnostic = SimpleNamespace(
            demand_id=demand_id, selector_id=selector.lift_id,
            family_wide_cokernel_separator=True, interface_width=2,
        )
        separated = self._compile(
            (selector,), services=(self.spectator,),
            diagnostics=(diagnostic,),
        ).outcomes[0]
        self.assertEqual(separated.disposition, "algebraic_deficiency")
        self.assertTrue(separated.family_wide_cokernel_separator)

    def test_retained_preimage_cap_is_unknown_and_checkpoints_atomically(
        self,
    ) -> None:
        demand_id = self.base_interface.demand_id
        missing = self.x.term_sha256
        selectors = (
            _selector(
                "cap-identity", demand_id, scope="identity",
                service_ids=(), missing_id=missing,
            ),
            _selector(
                "cap-inherited", demand_id, scope="static_service_class",
                service_ids=(self.second.service_id,), missing_id=missing,
            ),
        )
        calls = []
        atlas = self._compile(
            selectors,
            extra_suppliers=(
                self._extra("cap-decoded"),
                self._extra("cap-zero", "zero_relation"),
            ),
            max_nodes=1, retained_limit=1,
            checkpoint_callback=lambda *rows: calls.append(rows),
        )
        self.assertEqual(len(atlas.bridges), 1)
        self.assertEqual(atlas.retained_presentation_limit_per_demand, 1)
        self.assertTrue(all(row.disposition == "budget_exhausted"
                            for row in atlas.outcomes))
        self.assertTrue(all(row.retention_exhausted
                            for row in atlas.outcomes))
        self.assertTrue(all(row.retained_presentation_count == 1
                            for row in atlas.outcomes))
        self.assertEqual(len(calls), 1)
        checkpoint_demand, checkpoint_bridges, checkpoint_outcomes = calls[0]
        self.assertEqual(checkpoint_demand, demand_id)
        self.assertEqual(checkpoint_bridges, atlas.bridges)
        self.assertEqual(tuple(sorted(
            checkpoint_outcomes, key=lambda row: row.selector_id,
        )), atlas.outcomes)

    def test_equal_semantic_state_exports_compact_dag_preimages_or_none(
        self,
    ) -> None:
        handoff, live = self._diamond_domain()
        complete = compile_bridge_atlas(
            handoff, live, limits=BridgeSearchLimits(
                max_live_states=128, max_bridge_nodes=3,
                seconds_per_selector=5,
                max_retained_presentations_per_demand=8,
            ),
        )
        self.assertEqual(complete.outcomes[0].disposition, "exact_bridge")
        self.assertGreaterEqual(complete.outcomes[0].states_merged, 1)
        # Exactly the two compositional diamonds are exported.  Executable
        # ordering aliases do not spend the ambiguity budget.
        self.assertEqual(len(complete.bridges), 2)
        self.assertEqual(len({tuple(sorted(
            node.operation_id for node in row.execution_nodes
        )) for row in complete.bridges}), 2)

        capped = compile_bridge_atlas(
            handoff, live, limits=BridgeSearchLimits(
                max_live_states=128, max_bridge_nodes=3,
                seconds_per_selector=5,
                max_retained_presentations_per_demand=1,
            ),
        )
        self.assertEqual(capped.outcomes[0].disposition, "budget_exhausted")
        self.assertEqual(capped.closest_frontiers[0].search_exit_kind,
                         "preimage_capacity_limit")
        self.assertEqual(capped.bridges, ())

    def test_flexible_attempt_ledger_cap_is_a_typed_resource_exit(self) -> None:
        selector = _selector(
            "flex-ledger", self.base_interface.demand_id,
            scope="static_service_class",
            service_ids=(self.second.service_id,),
            missing_id=self.x.term_sha256,
        )
        atlas = self._compile((selector,), flexible_limit=1)
        outcome = atlas.outcomes[0]
        self.assertEqual(outcome.disposition, "budget_exhausted")
        self.assertEqual(atlas.closest_frontiers[0].search_exit_kind,
                         "flexible_attempt_limit")
        self.assertEqual(atlas.closest_frontiers[0].exit_metric,
                         "flexible_attempt_entries")
        self.assertEqual(
            len(atlas.grammar_manifest.flexible_closure_attempts), 1,
        )

    def test_shared_masks_emit_exactly_all_seventy_five_outcomes(self) -> None:
        services = self.base_atlas.services
        interfaces = []
        selectors = []
        for demand_ordinal in range(15):
            demand_id = stable_digest(("plan28-test-demand", demand_ordinal))
            interfaces.append(_interface(self.base_interface, demand_id))
            selectors.append(_selector(
                (demand_ordinal, "identity"), demand_id, scope="identity",
                service_ids=(), missing_id=self.x.term_sha256,
            ))
            for service_ordinal, service in enumerate(services):
                selectors.append(_selector(
                    (demand_ordinal, service_ordinal), demand_id,
                    scope="static_service_class",
                    service_ids=(service.service_id,),
                    missing_id=self.x.term_sha256,
                ))
        live = SimpleNamespace(
            interfaces=tuple(interfaces), selector_lifts=tuple(selectors),
            services=services, source_terms=self.base_atlas.source_terms,
        )
        atlas = compile_bridge_atlas(
            self.base_handoff, live, extra_suppliers=(self._extra("all-75"),),
            limits=BridgeSearchLimits(
                max_live_states=128, max_bridge_nodes=1,
                seconds_per_selector=5,
            ),
        )
        self.assertEqual(atlas.selector_count, 75)
        self.assertEqual(len({row.selector_id for row in atlas.outcomes}), 75)
        self.assertTrue(all(row.disposition == "exact_bridge"
                            for row in atlas.outcomes))
        self.assertEqual(len(atlas.bridges), 15)
        self.assertTrue(all(len(row.selector_ids) == 5
                            for row in atlas.bridges))
        for demand_id in {row.demand_id for row in atlas.outcomes}:
            metrics = {
                (row.states_generated, row.states_merged,
                 row.states_rejected)
                for row in atlas.outcomes if row.demand_id == demand_id
            }
            self.assertEqual(len(metrics), 1)

    def test_observation_is_not_a_physical_cooutput(self) -> None:
        node = self._extra("cooutput")
        self.assertEqual(node.physical_cooutput_terms, (self.x,))
        self.assertEqual(node.observational_byproducts, ())
        with self.assertRaisesRegex(
            Plan28BridgeRecordError, "exact sides|realization authority",
        ):
            replace(node, observational_byproducts=(self.x.term_sha256,))

    def test_memo_key_retains_future_physical_cooutput_state(self) -> None:
        operation_id = stable_digest("plan28-test-physical-state")
        plain = BridgeNode.create(
            operation_id=operation_id, role="zero_relation",
            required_terms=self.base_atlas.source_terms,
            produced_terms=(self.x,), physical_cooutput_terms=(),
        )
        physical = BridgeNode.create(
            operation_id=operation_id, role="zero_relation",
            required_terms=self.base_atlas.source_terms,
            produced_terms=(self.x,), physical_cooutput_terms=(self.x,),
        )
        relation = self.base_interface.relation
        g = BridgeNode.create(
            operation_id=relation.relation_id, role="target_relation",
            required_terms=relation.required_terms,
            produced_terms=relation.produced_terms,
        )
        self.assertNotEqual(
            _state_key(
                (g, plain), self.base_atlas.source_terms,
                self.base_interface.target_witness,
                self.base_interface.r2_witness,
            ),
            _state_key(
                (g, physical), self.base_atlas.source_terms,
                self.base_interface.target_witness,
                self.base_interface.r2_witness,
            ),
        )

    def test_flexible_closure_is_last_in_every_executable_supplier_order(
        self,
    ) -> None:
        first, second, third = self.base_atlas.source_terms[:3]
        relation_id = stable_digest("plan28-test-flex-order-G")
        g = BridgeNode.create(
            operation_id=relation_id, role="target_relation",
            required_terms=(first,), produced_terms=(first,),
        )
        ordinary = BridgeNode.create(
            operation_id=stable_digest("plan28-test-flex-order-ordinary"),
            role="zero_relation", required_terms=(second,),
            produced_terms=(second,),
        )
        flexible = BridgeNode.create(
            operation_id=stable_digest("plan28-test-flex-order-terminal"),
            role="flexible_closure", required_terms=(third,),
            produced_terms=(third,),
        )
        interface = SimpleNamespace(
            relation_id=relation_id, protected_m_witness_id="",
            sealed_anchor_witness_ids=(),
        )
        rows = _presentations(
            interface=interface,
            demand_id=stable_digest("plan28-test-flex-order-demand"),
            selector_ids=(stable_digest("plan28-test-flex-order-selector"),),
            nodes=(g, ordinary, flexible), source=self.base_atlas.source_terms,
            target=first, r2=second,
        )
        self.assertGreater(len(rows), 0)
        for row in rows:
            roles = {
                node.node_id: node.role for node in row.execution_nodes
            }
            order = tuple(roles[identifier] for identifier in row.execution_order)
            flex = order.index("flexible_closure")
            self.assertTrue(all(role == "target_relation"
                                for role in order[flex + 1:]))


if __name__ == "__main__":
    unittest.main()
