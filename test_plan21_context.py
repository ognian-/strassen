#!/usr/bin/env python3
"""Focused owner, boundary, and 729-cell tests for Plan 21."""

from __future__ import annotations

import unittest
from dataclasses import replace
from types import SimpleNamespace

from plan21_records import ExternalNormalForm, WitnessOperand
from u3_anchor import fixed_anchor
from u3_plan21_context import (
    ClosedCandidate, apply_closed_candidate, apply_constructor_then_repair,
    SequentialApplication, compile_protected_owner_ledger,
    replay_source_ready_zero_relations,
)
from u3_plan21_grammar import compile_named_bindings


class Plan21ContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.bindings = compile_named_bindings()
        cls.ledger = compile_protected_owner_ledger()
        cls.forward_m = next(
            row for row in cls.bindings.foundation.relations
            if row.operation_id
            == "37baabcc507228eaf2f8c62d12b0ae9116a19fc9e6c510ed9dfaa3f62ac9e832"
        )

    def test_protected_ledger_binds_old_v_and_literal_m_owner(self) -> None:
        ledger = self.ledger
        self.assertEqual(len(ledger.protected_cells), 18)
        self.assertEqual(len(ledger.cells), 18)
        self.assertEqual(ledger.target_shadow_cells, (288, 293, 369))
        self.assertEqual(ledger.m_occurrence.witness, self.bindings.m)
        self.assertEqual(ledger.m_occurrence.owners, ("seed:0:61933",))
        self.assertTrue(all(row.occurrences for row in ledger.cells))

    def test_raw_open_transport_never_reaches_coordinate_application(self) -> None:
        result = apply_closed_candidate(self.bindings.target_transport)
        self.assertFalse(result.applied)
        self.assertEqual(result.reason, "raw_open_boundary_rejected")

    def test_termkey_only_candidate_is_rejected_before_application(self) -> None:
        bare = SimpleNamespace(
            operation_id="termkey-only",
            boundary_entries=(),
            required_terms=(self.bindings.m.term_key,),
            produced_terms=(self.bindings.m.term_key,),
            provenance_ids=("hostile",),
        )
        result = apply_closed_candidate(bare)
        self.assertFalse(result.applied)
        self.assertIn("no resolvable factor witness", result.reason)

    def test_repeated_endpoint_multiplicity_is_not_silently_flattened(self) -> None:
        repeated = ClosedCandidate(
            "repeated-m", (self.bindings.m, self.bindings.m),
            (self.bindings.m, self.bindings.m), (), ("hostile",),
        )
        result = apply_closed_candidate(repeated)
        self.assertFalse(result.applied)
        self.assertEqual(
            result.reason, "repeated_required_endpoint_not_coordinate_applicable",
        )

    def test_sealed_anchor_occurrence_cannot_be_consumed(self) -> None:
        anchors = set(fixed_anchor().indices)
        witness = next(row for row in self.bindings.source_terms
                       if row.column in anchors)
        candidate = ClosedCandidate(
            "anchor-identity", (witness,), (witness,), (), ("hostile",),
        )
        result = apply_closed_candidate(candidate)
        self.assertFalse(result.applied)
        self.assertEqual(result.reason, "sealed_anchor_consumption")

    def test_known_closed_m_replacement_replays_all_cells_and_owner_loss(self) -> None:
        result = apply_closed_candidate(self.forward_m)
        self.assertTrue(result.applied, result.reason)
        self.assertIsNotNone(result.effect)
        self.assertIsNotNone(result.protected)
        assert result.effect is not None and result.protected is not None
        self.assertEqual(result.effect.source_weight, 25)
        self.assertEqual(result.effect.result_weight, 28)
        self.assertEqual(len(result.protected.incidence_before), 729)
        self.assertEqual(len(result.protected.incidence_delta), 729)
        self.assertEqual(len(result.protected.incidence_after), 729)
        self.assertTrue(result.protected.m_lost)
        self.assertIn(self.bindings.m.term_key, result.effect.consumed_terms)
        self.assertEqual(
            tuple(old + delta for old, delta in zip(
                result.protected.incidence_before,
                result.protected.incidence_delta,
            )),
            result.protected.incidence_after,
        )

    def test_boundary_layer_full_operands_adapt_without_termkey_shortcut(self) -> None:
        normal = ExternalNormalForm.create(
            (),
            tuple(WitnessOperand.create(row.term_key, row.factors)
                  for row in self.forward_m.required_terms),
            tuple(WitnessOperand.create(row.term_key, row.factors)
                  for row in self.forward_m.produced_terms),
            ((self.forward_m.operation_id, 1),),
        )
        result = apply_closed_candidate(normal)
        self.assertTrue(result.applied, result.reason)
        self.assertEqual(result.candidate_id, normal.normal_form_id)

    def test_identity_control_restores_the_same_literal_owner(self) -> None:
        identity = ClosedCandidate(
            "identity-m", (self.bindings.m,), (self.bindings.m,), (),
            ("identity-control",),
        )
        result = apply_closed_candidate(identity)
        self.assertTrue(result.applied, result.reason)
        assert result.protected is not None
        self.assertFalse(result.protected.lost)
        self.assertEqual(result.protected.restored_same_owner,
                         (self.ledger.m_occurrence,))
        self.assertFalse(any(result.protected.incidence_delta))

    def test_absorbed_alias_does_not_pretend_to_materialize_T(self) -> None:
        result = apply_constructor_then_repair(self.forward_m)
        self.assertFalse(result.applied)
        self.assertEqual(result.reason, "constructed_T_did_not_survive")

    def test_sequential_summary_compares_final_defects_to_original_source(self) -> None:
        source_effect = SimpleNamespace(
            source_v_cells=(1, 2), peak_weight=27,
        )
        constructor = SimpleNamespace(
            effect=source_effect,
            to_data=lambda **_: {"stage": "constructor"},
        )
        profile = SimpleNamespace(
            v_cells=(2, 3), u_c_cells=(), u0_cells=(), u1_cells=(),
        )
        repair = SimpleNamespace(
            result_v_cells=(2, 3), result_weight=25, peak_weight=28,
            poststate=SimpleNamespace(
                boundary_entries=((0, 1),), profile=profile,
            ),
            to_data=lambda **_: {"stage": "repair"},
        )
        protected = SimpleNamespace(
            m_lost=False, to_data=lambda **_: {"m_lost": False},
        )
        result = SequentialApplication(
            "synthetic", "applied", constructor, repair, protected,
        )
        self.assertEqual(result.repaired_old_v_cells, (1,))
        self.assertEqual(result.damaged_v_cells, (3,))
        self.assertTrue(result.strict_old_v_repair)
        self.assertEqual(result.result_weight, 25)
        self.assertEqual(result.peak_weight, 28)
        self.assertFalse(result.closed_target)
        data = result.to_data()
        self.assertTrue(data["strict_old_V_repair"])
        self.assertTrue(data["protected_owner_context_preserved"])
        self.assertEqual(data["repaired_old_V"], [1])
        self.assertEqual(data["damaged_V"], [3])
        self.assertFalse(data["brent_equations_verified"])
        lost_m = replace(result, final_protected=SimpleNamespace(
            m_lost=True, to_data=lambda **_: {"m_lost": True},
        ))
        self.assertTrue(lost_m.repaired_old_v_cells)
        self.assertFalse(lost_m.strict_old_v_repair)
        self.assertFalse(
            lost_m.to_data()["protected_owner_context_preserved"]
        )

    def test_closed_target_summary_requires_live_brent_replay(self) -> None:
        from brent import naive_decomposition
        from exact_linalg import Z
        from tensor_scheme import MatrixFormat

        decomposition = naive_decomposition(MatrixFormat(3, 3, 3), Z)
        empty_profile = SimpleNamespace(
            v_cells=(), u_c_cells=(), u0_cells=(), u1_cells=(),
        )
        constructor = SimpleNamespace(
            effect=SimpleNamespace(source_v_cells=(), peak_weight=27),
            to_data=lambda **_: {"stage": "constructor"},
        )
        repair = SimpleNamespace(
            result_v_cells=(), result_weight=27, peak_weight=27,
            poststate=SimpleNamespace(
                boundary_entries=(), profile=empty_profile,
                terms=tuple(SimpleNamespace(witness=term)
                            for term in decomposition.terms),
            ),
            to_data=lambda **_: {"stage": "repair"},
        )
        result = SequentialApplication(
            "synthetic-brent", "applied", constructor, repair, None,
        )
        self.assertTrue(result.closed_target)
        self.assertTrue(result.to_data()["brent_equations_verified"])


class Plan21SourceReadyReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.replay = replay_source_ready_zero_relations()

    def test_all_five_rank_zero_rows_receive_coordinate_dispositions(self) -> None:
        self.assertEqual(len(self.replay.z1), 5)
        self.assertEqual(sum(row.applied for row in self.replay.z1), 4)
        self.assertFalse(self.replay.z2_learned)
        blocked = tuple(row for row in self.replay.z1 if not row.applied)
        self.assertEqual(len(blocked), 1)
        self.assertEqual(blocked[0].reason,
                         "remaining support column is repeated")
        effects = tuple(row.effect for row in self.replay.z1 if row.applied)
        self.assertTrue(all(row is not None for row in effects))
        self.assertTrue(all(not row.repaired_v_cells and not row.damaged_v_cells
                            for row in effects if row is not None))


if __name__ == "__main__":
    unittest.main()
