"""Focused exact tests for Plan 16's G15+ registry and legacy continuation."""

from __future__ import annotations

from collections import Counter
from dataclasses import replace
import unittest

from plan14_records import add_sparse, negate_sparse
from plan16_records import (
    LEGACY_FEEDBACK_NEXT_PRODUCTION_ID,
    LEGACY_FEEDBACK_NEXT_STATE_ID,
    Plan16RecordError,
)
from u3_plan16_resume import (
    G15Registry,
    Plan16ResumeError,
    _component_count_extended,
    _legacy_demand_productions,
    apply_g15_forward,
    compile_g15_registry,
    compile_resume_campaign,
    extended_interface_registry,
    g15_registry_status,
)


class Plan16ResumeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.registry = compile_g15_registry()
        cls.campaign = compile_resume_campaign()
        from u3_plan15_chart import ChartState
        from u3_plan15_grammar import compile_grammar

        grammar = compile_grammar()
        cls.interfaces = extended_interface_registry(cls.registry)
        root = ChartState(
            "forward", grammar.root_terms, (), (), 0, 0, (), 0,
            None, False, ((),), (),
        )
        cls.real_nonjunction_application = None
        for production in cls.registry.base_productions:
            if production.has_junction:
                continue
            result, reason = apply_g15_forward(
                root, production, grammar,
                interface_registry=cls.interfaces,
            )
            if reason == "applied":
                cls.real_nonjunction_application = production
                break
        if cls.real_nonjunction_application is None:
            raise AssertionError(
                "no real nonjunction root application exists for context tests"
            )

    def test_g15_registry_is_exact_and_deterministic(self) -> None:
        registry = self.registry
        self.assertEqual(len(registry.base_productions), 29_682)
        self.assertEqual(registry.learned_pre_dedup_count, 10_244)
        self.assertEqual(dict(registry.learned_orientation_population), {
            "learned_demand": 641,
            "learned_report_only": 6_876,
            "learned_strict": 2_727,
        })
        self.assertEqual(registry.learned_duplicate_count, 0)
        self.assertEqual(len(registry.productions), 39_926)
        self.assertEqual(len(registry.demands), 96)
        self.assertEqual(len(registry.productions),
                         len({row.production_id for row in registry.productions}))
        self.assertEqual(Counter(row.kind for row in registry.productions),
                         Counter(registry.to_data()["production_kind_counts"]))

    def test_every_extended_production_replays_boundary_and_interface(self) -> None:
        interfaces = extended_interface_registry(self.registry)
        self.assertEqual(set(interfaces),
                         {row.production_id for row in self.registry.productions})
        for row in self.registry.productions:
            boundary = add_sparse(
                *(entries for _, entries in row.produced_terms),
                *(negate_sparse(entries) for _, entries in row.required_terms),
            )
            self.assertEqual(boundary, row.boundary_entries)
            self.assertEqual(
                interfaces[row.production_id][0],
                frozenset(row.required_terms + row.produced_terms),
            )

    def test_checkpoint_reconstructs_and_applies_published_pair(self) -> None:
        campaign = self.campaign
        self.assertEqual(campaign.checkpoint.next_state_id,
                         LEGACY_FEEDBACK_NEXT_STATE_ID)
        self.assertEqual(campaign.checkpoint.next_production_id,
                         LEGACY_FEEDBACK_NEXT_PRODUCTION_ID)
        self.assertEqual(campaign.control.state_id,
                         LEGACY_FEEDBACK_NEXT_STATE_ID)
        self.assertEqual(campaign.control.production_id,
                         LEGACY_FEEDBACK_NEXT_PRODUCTION_ID)
        self.assertTrue(campaign.control.transition_reason)
        # This control is intentionally separate from the dense I agenda.
        self.assertEqual(campaign.control.to_data()["state_id"],
                         campaign.checkpoint.next_state_id)

    def test_checkpoint_binds_published_plan15_forward_provenance(self) -> None:
        from u3_plan15_chart import compile_charts

        inherited = compile_charts().to_data(include_samples=False)
        self.assertEqual(
            self.campaign.checkpoint.chart_state_set_sha256,
            inherited["forward_application_state_set_sha256"],
        )
        self.assertEqual(
            self.campaign.checkpoint.chart_provenance_sha256,
            inherited["forward_derivation_provenance_sha256"],
        )

    def test_logical_suffix_is_complete_and_gap_free(self) -> None:
        ledger = self.campaign.logical
        self.assertEqual(
            ledger.total_pair_count,
            ledger.processed_prefix_count + ledger.suffix_pair_count,
        )
        self.assertEqual(
            ledger.suffix_pair_count,
            ledger.suffix_source_absent_count
            + ledger.suffix_source_complete_count,
        )
        self.assertEqual(ledger.processed_prefix_count, 301_266)
        self.assertIsNotNone(ledger.first_source_absent_pair)
        self.assertIsNotNone(ledger.last_source_absent_pair)
        self.assertEqual(ledger.suffix_source_complete_count, 0)
        self.assertIsNone(ledger.first_source_complete_pair)
        self.assertIsNone(ledger.last_source_complete_pair)

    def test_spread_source_guard_probes_replay_the_literal_first_guard(self) -> None:
        from u3_plan15_chart import compile_charts

        states = {row.state_id: row for row in compile_charts().forward_states}
        productions = {
            row.production_id: row for row in _legacy_demand_productions()
        }
        probes = self.campaign.logical.source_guard_probes
        self.assertGreater(len(probes), 4)
        absent_endpoints = {
            self.campaign.logical.first_source_absent_pair,
            self.campaign.logical.last_source_absent_pair,
        }
        self.assertTrue(absent_endpoints <= {row[:3] for row in probes})
        self.assertTrue(all(not row[3] for row in probes))
        for _, state_id, production_id, expected in probes:
            literal = set(productions[production_id].required_terms) <= set(
                states[state_id].terms
            )
            self.assertEqual(literal, expected)

    def test_dense_source_complete_transition_prefix(self) -> None:
        ledger = self.campaign.transitions
        self.assertLessEqual(ledger.replayed_count, ledger.agenda_count)
        self.assertEqual(
            ledger.result_count + sum(dict(ledger.rejection_histogram).values()),
            ledger.replayed_count,
        )
        if ledger.cursor is None:
            self.assertEqual(ledger.replayed_count, ledger.agenda_count)
            self.assertEqual(
                ledger.last_replayed_pair,
                self.campaign.logical.last_source_complete_pair,
            )
        else:
            self.assertEqual(ledger.cursor.processed_transition_count,
                             ledger.replayed_count)
            cursor_pair = (
                ledger.cursor.legacy_ordinal,
                ledger.cursor.state_id,
                ledger.cursor.production_id,
            )
            if ledger.last_replayed_pair is not None:
                self.assertGreater(cursor_pair[0],
                                   ledger.last_replayed_pair[0])
        if ledger.replayed_count:
            self.assertEqual(
                ledger.first_replayed_pair,
                self.campaign.logical.first_source_complete_pair,
            )

    def test_boundary_control_is_once_and_not_an_extra_dense_row(self) -> None:
        control = self.campaign.control
        logical = self.campaign.logical
        transitions = self.campaign.transitions
        self.assertEqual(control.application_count, 1)
        self.assertEqual(transitions.agenda_count,
                         logical.suffix_source_complete_count)
        if control.source_complete:
            self.assertEqual(control.dense_source_complete_ordinal, 0)
            self.assertEqual(
                logical.first_source_complete_pair,
                (self.campaign.checkpoint.next_ordinal,
                 control.state_id, control.production_id),
            )
        else:
            self.assertIsNone(control.dense_source_complete_ordinal)

    def test_every_suffix_demand_hit_is_an_exact_replayable_witness(self) -> None:
        from u3_plan15_chart import compile_charts
        from u3_plan15_grammar import compile_grammar
        from u3_plan16_resume import legacy_feedback_production_aliases

        states = {row.state_id: row for row in compile_charts().forward_states}
        legacy, aliases = legacy_feedback_production_aliases(self.registry)
        interfaces = dict(self.interfaces)
        for production_id, production in legacy.items():
            interfaces[production_id] = (
                frozenset(production.required_terms
                          + production.produced_terms),
                self.registry.by_id[aliases[production_id][0]].has_junction,
            )
        demands = set(self.registry.demands)
        hits = self.campaign.transitions.demand_hits
        self.assertEqual(
            self.campaign.transitions.first_demand_hit,
            None if not hits else hits[0].to_data(),
        )
        for hit in hits:
            result, reason = apply_g15_forward(
                states[hit.source_state_id], legacy[hit.production_id],
                compile_grammar(), interface_registry=interfaces,
            )
            self.assertEqual(reason, "applied")
            assert result is not None
            self.assertEqual(result.state_id, hit.result_state_id)
            self.assertEqual(tuple(sorted(set(result.terms) & demands)),
                             hit.demand_terms)
            self.assertTrue(aliases[hit.production_id])

    def test_mixed_depth_contexts_extend_only_eligible_parents(self) -> None:
        from u3_plan15_chart import ChartState
        from u3_plan15_grammar import compile_grammar

        production = self.real_nonjunction_application
        assert production is not None
        fake_a, fake_b = "a" * 64, "b" * 64
        endpoints = frozenset(
            production.required_terms + production.produced_terms
        )
        interfaces = dict(self.interfaces)
        interfaces[fake_a] = (endpoints, False)
        interfaces[fake_b] = (endpoints, False)
        contexts = (
            (fake_a, fake_a, fake_a),
            (fake_b, fake_b, fake_b),
            (fake_a, fake_a, fake_a, fake_a),
        )
        grammar = compile_grammar()
        state = ChartState(
            "forward", grammar.root_terms, (), (), 0, 3, contexts[0], 0,
            None, False, contexts, production.resource_columns,
        )
        result, reason = apply_g15_forward(
            state, production, grammar, interface_registry=interfaces,
        )
        self.assertEqual(reason, "applied")
        assert result is not None
        self.assertEqual(result.depth, 4)
        self.assertEqual(result.derivation_contexts, (
            contexts[0] + (production.production_id,),
            contexts[1] + (production.production_id,),
        ))

    def test_component_divergence_reaches_a_correctness_gate(self) -> None:
        from u3_plan15_chart import ChartState
        from u3_plan15_grammar import compile_grammar

        production = self.real_nonjunction_application
        assert production is not None
        fake_a, fake_b = "c" * 64, "d" * 64
        endpoints = frozenset(
            production.required_terms + production.produced_terms
        )
        interfaces = dict(self.interfaces)
        interfaces[fake_a] = (endpoints, False)
        interfaces[fake_b] = (frozenset(), True)
        # The second parent plus the real nonjunction production retains two
        # disconnected junction components, beyond the declared cap.  It
        # still must not be dropped in favor of the valid zero-component
        # sibling: unequal child application keys require an explicit split.
        contexts = ((fake_a,), (fake_b, fake_b))
        grammar = compile_grammar()
        state = ChartState(
            "forward", grammar.root_terms, (), (), 0, 1, contexts[0], 0,
            None, False, contexts, production.resource_columns,
        )
        with self.assertRaisesRegex(
            Plan16ResumeError, "component-signature divergence"
        ):
            apply_g15_forward(
                state, production, grammar, interface_registry=interfaces,
            )

    def test_column_only_source_collision_is_not_exact_membership(self) -> None:
        production = next(
            row for row in self.registry.learned_productions
            if row.required_terms
        )
        term = production.required_terms[0]
        flipped = (term[0], negate_sparse(term[1]))
        self.assertEqual(flipped[0], term[0])
        self.assertNotEqual(flipped, term)

    def test_forged_boundary_reaches_exact_record_gate(self) -> None:
        production = self.registry.learned_productions[0]
        with self.assertRaisesRegex(Plan16RecordError, "boundary"):
            replace(production, boundary_entries=((0, 1),))

    def test_omitted_learned_registry_population_reaches_gate(self) -> None:
        registry = self.registry
        with self.assertRaisesRegex(
            Exception, "partition|deduplication|orientation population"
        ):
            G15Registry(
                registry.productions[:-1], registry.base_productions,
                registry.learned_productions[:-1], registry.demands,
                registry.learned_orientation_population,
                registry.learned_pre_dedup_count,
                registry.learned_duplicate_count,
            )

    def test_omitted_extended_registry_row_reaches_transition_gate(self) -> None:
        production = self.registry.learned_productions[0]
        interfaces = extended_interface_registry(self.registry)
        interfaces.pop(production.production_id)
        with self.assertRaisesRegex(Plan16ResumeError, "absent production"):
            _component_count_extended(
                (production.production_id,), interfaces,
            )

    def test_status_surface_is_available_without_running_a_new_transition(self) -> None:
        status = g15_registry_status()
        self.assertEqual(status["expected_base_production_count"], 29_682)
        self.assertEqual(status["expected_learned_pre_dedup_count"], 10_244)


if __name__ == "__main__":
    unittest.main()
