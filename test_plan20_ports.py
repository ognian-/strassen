#!/usr/bin/env python3
"""Focused exact-algebra and hostile-boundary tests for Plan 20 ports."""

from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from u3_plan18_cover import defect_profile
from u3_plan19_context import reconstruct_coordinate_root
from u3_plan19_demands import compile_context_demands
from u3_plan20_ports import (
    EXPECTED_ACTIVE_MACRO_COUNT, EXPECTED_INACTIVE_MACRO_COUNT,
    EXPECTED_INACTIVE_MACRO_ORDER_SHA256,
    EXPECTED_INACTIVE_MACRO_PAYLOAD_SHA256,
    EXPECTED_RELATION_COUNT, EXPECTED_TERMINAL_SHELF_COUNT,
    EXPECTED_TRANSPORT_COUNT, EXPECTED_TRANSPORT_DIRECTION_HISTOGRAM,
    Plan20PortError, apply_literal_operation,
    compile_effect_atlas, compile_port_foundation, effect_atlas_report,
    _transport_disposition,
)


class Plan20PortTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.foundation = compile_port_foundation()
        core = next(iter(compile_context_demands().core_by_id.values()))
        cls.root = reconstruct_coordinate_root(core)
        cls.atlas = compile_effect_atlas((cls.root,))

    def test_frozen_shelves_have_exact_populations_and_complement(self) -> None:
        foundation = self.foundation
        self.assertEqual(len(foundation.relations), EXPECTED_RELATION_COUNT)
        self.assertEqual(len(foundation.active_macros), EXPECTED_ACTIVE_MACRO_COUNT)
        self.assertEqual(len(foundation.terminal_shelf),
                         EXPECTED_TERMINAL_SHELF_COUNT)
        self.assertEqual(len(foundation.inactive_macro_ids),
                         EXPECTED_INACTIVE_MACRO_COUNT)
        self.assertEqual(len(foundation.transports), EXPECTED_TRANSPORT_COUNT)
        active = {row.operation_id for row in foundation.active_macros}
        shelf = {row.operation_id for row in foundation.terminal_shelf}
        self.assertEqual(set(foundation.inactive_macro_ids), shelf - active)
        self.assertFalse(active & set(foundation.inactive_macro_ids))
        self.assertEqual(foundation.inactive_macro_order_sha256,
                         EXPECTED_INACTIVE_MACRO_ORDER_SHA256)
        self.assertEqual(foundation.inactive_macro_payload_sha256,
                         EXPECTED_INACTIVE_MACRO_PAYLOAD_SHA256)
        from collections import Counter
        self.assertEqual(tuple(sorted(Counter(
            len(row.registered_direction_ids) for row in foundation.transports
        ).items())), EXPECTED_TRANSPORT_DIRECTION_HISTOGRAM)
        self.assertEqual(foundation.to_data()["reverse_terminal_macros_added"], 0)

    def test_every_shelf_row_is_a_literal_forward_equality(self) -> None:
        from plan17_records import term_sum

        for operation in (*self.foundation.relations,
                          *self.foundation.terminal_shelf):
            self.assertEqual(term_sum(operation.required_terms),
                             term_sum(operation.produced_terms))
            self.assertGreater(operation.source_cost, 0)
            self.assertGreater(operation.target_cost, 0)
        for transport in self.foundation.transports:
            from plan14_records import add_sparse, negate_sparse
            self.assertEqual(
                add_sparse(term_sum(transport.target_terms),
                           negate_sparse(term_sum(transport.source_terms))),
                transport.boundary_entries,
            )
            self.assertTrue(transport.boundary_entries)
            self.assertTrue(set(transport.registered_direction_ids) <= {
                row.operation_id for row in self.foundation.relations
            })

    def test_one_real_relation_replays_all_729_effect_entries(self) -> None:
        live = {row.term_key for row in self.root.terms}
        applied = None
        for operation in self.foundation.relations:
            if not {row.term_key for row in operation.required_terms} <= live:
                continue
            effect, reason = apply_literal_operation(self.root, operation)
            if effect is not None:
                applied = effect
                self.assertEqual(reason, "applied")
                break
        self.assertIsNotNone(applied)
        assert applied is not None
        replay = defect_profile(
            applied.poststate.terms,
            boundary_entries=applied.poststate.boundary_entries,
        )
        self.assertEqual(replay, applied.poststate.profile)
        self.assertEqual(len(replay.incidence_multiplicities), 729)
        self.assertEqual(len(replay.flexible_multiplicities), 729)
        self.assertEqual(len(replay.nonlinear_residuals), 729)
        interchange = applied.as_record()
        self.assertEqual(len(interchange.source_incidence), 729)
        self.assertEqual(len(interchange.incidence_delta), 729)
        self.assertEqual(len(interchange.result_incidence), 729)
        self.assertTrue(interchange.anchor_unchanged)
        self.assertTrue(interchange.boundary_unchanged)
        self.assertEqual(
            set(applied.repaired_v_cells),
            set(applied.source_v_cells) - set(applied.result_v_cells),
        )
        self.assertEqual(
            set(applied.damaged_v_cells),
            set(applied.result_v_cells) - set(applied.source_v_cells),
        )

    def test_inverse_cancellation_uses_normalized_not_raw_delta(self) -> None:
        from u3_anchor import fixed_anchor
        from u3_branch import stable_digest
        from u3_plan18_cover import TaggedTerm, negate_witness
        from u3_plan20_ports import LiteralOperation, _cell_effect_trace

        anchor = set(fixed_anchor().indices)
        relation = next(row for row in self.foundation.relations
                        if not ({term.column for term in row.required_terms}
                                & anchor)
                        and {term.column for term in row.required_terms}
                        .isdisjoint({term.column
                                     for term in row.produced_terms}))
        operation = LiteralOperation(
            stable_digest({"cancellation-test": relation.operation_id}),
            "tier1_producer_transport_composite", relation.family_id,
            relation.required_terms, relation.produced_terms,
            "synthetic_exact_cancellation_regression",
        )
        inverse = negate_witness(operation.produced_terms[0])
        occupied = {row.column for row in (
            *operation.required_terms, *operation.produced_terms,
        )}
        untouched = next(row.witness for row in self.root.terms
                         if row.witness.column not in occupied)
        terms = tuple(sorted((
            *(TaggedTerm(row, ("source",), "cancellation-test")
              for row in operation.required_terms),
            TaggedTerm(inverse, ("inverse",), "cancellation-test"),
            TaggedTerm(untouched, ("untouched",), "cancellation-test"),
        ), key=lambda row: row.term_key))
        source = SimpleNamespace(
            terms=terms, boundary_entries=(),
            future_id=stable_digest({"cancellation-source": 1}),
            state_id=stable_digest({"cancellation-state": 1}),
            core_id="synthetic", lane="synthetic", goal_pairs=(),
            peak_weight=len(terms),
        )
        effect, reason = apply_literal_operation(source, operation)
        self.assertEqual(reason, "applied")
        assert effect is not None
        self.assertEqual(len(effect.canceled_pairs), 1)
        self.assertTrue(all(
            old + delta == new for old, delta, new in zip(
                effect.source_profile.incidence_multiplicities,
                effect.cell_trace.incidence_delta,
                effect.poststate.profile.incidence_multiplicities,
            )
        ))
        raw = _cell_effect_trace(operation)
        self.assertNotEqual(raw.trace_id, effect.cell_trace.trace_id)
        self.assertFalse(all(
            old + delta == new for old, delta, new in zip(
                effect.source_profile.incidence_multiplicities,
                raw.incidence_delta,
                effect.poststate.profile.incidence_multiplicities,
            )
        ))

    def test_complete_root_census_accounts_every_active_operation(self) -> None:
        atlas = self.atlas
        self.assertEqual(
            atlas.port_census.total_count,
            EXPECTED_RELATION_COUNT + EXPECTED_ACTIVE_MACRO_COUNT
            + EXPECTED_TRANSPORT_COUNT,
        )
        self.assertEqual(dict(atlas.port_census.row_kind_histogram), {
            "directed_relation": EXPECTED_RELATION_COUNT,
            "forward_terminal_macro": EXPECTED_ACTIVE_MACRO_COUNT,
            "signed_transport": EXPECTED_TRANSPORT_COUNT,
        })
        self.assertLess(len(atlas.dispositions), atlas.port_census.total_count)
        self.assertTrue(all(row.exact_effect_id is None
                            for row in atlas.dispositions
                            if row.disposition in {"absent", "partial",
                                                   "support_shadow_only"}))
        self.assertNotIn(self.foundation.inactive_macro_ids[0], {
            row.operation_id for row in atlas.dispositions
        })

    def test_full_registered_direction_failure_is_not_a_source_hole(self) -> None:
        relation_by_id = {row.operation_id: row
                          for row in self.foundation.relations}
        transport = next(row for row in self.foundation.transports
                         if row.registered_direction_ids)
        direction = relation_by_id[transport.registered_direction_ids[0]]
        view = SimpleNamespace(
            source_future_id=self.root.future_id,
            terms=direction.required_terms,
            profile=SimpleNamespace(v_cells=()),
            goal_pairs=(transport.goal_pair,),
        )
        with patch("u3_plan20_ports.apply_literal_operation",
                   return_value=(None, "owner_collision")):
            disposition, effects = _transport_disposition(
                view, "tied", transport, relation_by_id,
            )
        self.assertEqual(disposition.present_source_count,
                         disposition.required_source_count)
        self.assertEqual(disposition.missing_source_terms, ())
        self.assertEqual(disposition.disposition,
                         "collision_or_owner_conflict")
        self.assertEqual(effects, ())

    def test_inactive_producer_census_covers_every_registered_source_gap(self) -> None:
        atlas = self.atlas
        relation_by_id = {row.operation_id: row
                          for row in self.foundation.relations}
        live = {row.term_key for row in self.root.terms}
        gaps = sum(
            sum(term.term_key not in live for term in
                relation_by_id[direction].required_terms) > 0
            for transport in self.foundation.transports
            for direction in transport.registered_direction_ids
            if transport.goal_pair in self.root.goal_pairs
        )
        self.assertEqual(atlas.tier1_coverage_census.total_count, gaps)
        self.assertEqual(
            atlas.to_data()["tier1_static_coverage_check_count"],
            gaps * EXPECTED_INACTIVE_MACRO_COUNT,
        )
        self.assertEqual(
            len(atlas.tier1_composite_dispositions),
            sum(len(row.covering_producer_ids)
                for row in atlas.tier1_coverage_summaries),
        )
        self.assertTrue(all(
            row.producer_id in set(self.foundation.inactive_macro_ids)
            for row in atlas.tier1_composite_dispositions
        ))
        exact_ids = {
            row.composite_effect_id for row in atlas.tier1_composite_dispositions
            if row.disposition == "exact_composite_applied"
        }
        self.assertNotIn(None, exact_ids)
        self.assertEqual(
            exact_ids,
            {row.incidence_id for row in atlas.effects
             if row.operation_kind == "tier1_producer_transport_composite"},
        )
        self.assertTrue(all(row.transport_direction_id is not None
                            for row in atlas.tier1_composite_dispositions))
        unregistered = {
            row.transport_id for row in self.foundation.transports
            if not row.registered_direction_ids
        }
        self.assertEqual(
            dict(atlas.port_census.disposition_histogram)
            ["transport_direction_unregistered"], len(unregistered),
        )
        self.assertTrue(unregistered.isdisjoint({
            row.transport_id for row in atlas.tier1_composite_dispositions
        }))
        if atlas.tier1_coverage_summaries:
            row = atlas.tier1_coverage_summaries[0]
            with self.assertRaises(Plan20PortError):
                replace(row, missing_transport_sources=(
                    row.missing_transport_sources[0],
                    row.missing_transport_sources[0],
                ))

    def test_support_shadows_and_companions_never_become_effects(self) -> None:
        atlas = self.atlas
        effects = {row.incidence_id for row in atlas.effects}
        for row in atlas.dispositions:
            if row.disposition == "support_shadow_only":
                self.assertIsNone(row.exact_effect_id)
            if row.exact_effect_id is None:
                self.assertTrue(effects.isdisjoint({row.disposition_id}))
        self.assertEqual(atlas.foundation.to_data()["companion_annotations_promoted"], 0)

    def test_family_eligibility_is_literal_old_cell_repair(self) -> None:
        atlas = self.atlas
        effects = {row.incidence_id: row for row in atlas.effects}
        for family in atlas.candidate_families:
            self.assertTrue(effects[family.best_effect_id].repaired_v_cells)
            self.assertTrue(any(effects[effect_id].repaired_v_cells
                                for effect_id in family.effect_ids))
            self.assertTrue(all(
                effects[effect_id].operation_id in family.operation_ids
                for effect_id in family.effect_ids
            ))
            # Defect-inert applications of the same component x operation
            # orbit are intentionally retained; only the best/seed incidence
            # must literally repair an old V cell.

    def test_report_is_compact_but_binds_complete_ledgers(self) -> None:
        report = effect_atlas_report((self.root,))
        self.assertTrue(report["tier1_composite_census_complete"])
        self.assertEqual(report["disposition_count"],
                         EXPECTED_RELATION_COUNT + EXPECTED_ACTIVE_MACRO_COUNT
                         + EXPECTED_TRANSPORT_COUNT)
        self.assertNotIn("dispositions", report)
        self.assertNotIn("effects", report)
        self.assertEqual(report["reverse_terminal_macros_added"], 0)
        self.assertEqual(report["companion_annotations_promoted"], 0)

    def test_recorded_best_endpoint_negative_port_regression(self) -> None:
        from plan20_fixture_data import FIXTURE_SHA256
        if not FIXTURE_SHA256:
            self.skipTest("component recipe fixture is still being frozen")
        from u3_plan20_component import replay_best_core
        from u3_plan20_ports import BEST_ENDPOINT_PROPOSAL_ID

        replay = replay_best_core()
        edges = tuple(row for row in replay.accepted_edges
                      if row.proposal_id == BEST_ENDPOINT_PROPOSAL_ID)
        self.assertEqual(len(edges), 1)
        state = next(row for row in replay.retained_states
                     if row.future_id == edges[0].result_future_id)
        atlas = compile_effect_atlas((state,))
        regression = atlas.best_endpoint_regression
        self.assertIsNotNone(regression)
        assert regression is not None
        self.assertEqual((regression.full_existing_port_count,
                          regression.partial_existing_port_count), (12, 12))
        self.assertEqual(regression.full_results_with_identical_v_count, 12)
        self.assertEqual(regression.attached_companion_term_count, 8)
        self.assertEqual(regression.attached_companion_box_incidence_count, 8)
        self.assertEqual(regression.attached_companion_v_hit_cells, ())

    def test_mutated_shelf_digest_is_rejected(self) -> None:
        with self.assertRaises(Plan20PortError):
            replace(self.foundation, inactive_macro_order_sha256="0" * 64)
        with self.assertRaises(Plan20PortError):
            replace(self.atlas, atlas_sha256="0" * 64)


if __name__ == "__main__":
    unittest.main()
