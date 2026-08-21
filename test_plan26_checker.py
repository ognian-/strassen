#!/usr/bin/env python3
"""Hostile mutations for Plan 26's independent raw checker."""

from __future__ import annotations

from dataclasses import fields, replace
from types import SimpleNamespace
import unittest

from plan22_records import SourceOwnerBinding
from plan26_apoly_check import (
    Plan26ApolyCheckError, check_plan26_atlases, check_plan26_prefix,
    independent_connector_report, independent_replay_report,
    independent_shell_report,
)
from plan26_records import NativeContext
from u3_branch import stable_digest
from u3_plan18_cover import negate_witness
from u3_plan26_connectors import compile_connector_atlas
from u3_plan26_shell import compile_literal_shell

from test_plan26_handoff import CORNER_221, Plan26HandoffRecordTests
from test_plan26_replay import _domain as _replay_domain
from u3_plan26_analysis import compile_analysis_atlas
from u3_plan26_replay import compile_grounding_replay_atlas


def _copy_record(row: object, **updates: object) -> SimpleNamespace:
    values = {field.name: getattr(row, field.name) for field in fields(row)}
    values.update(updates)
    return SimpleNamespace(**values)


class Plan26IndependentCheckerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        Plan26HandoffRecordTests.setUpClass()
        tc = Plan26HandoffRecordTests()
        base = tc._create()
        q_inverse = negate_witness(base.repair_input_witness)
        charts = tuple(SimpleNamespace(
            operation_id=row.operation_id,
            required_terms=(base.collapsed_operation.produced_terms[0],),
            produced_terms=tuple(sorted((
                base.collapsed_operation.produced_terms[0],
                base.repair_input_witness, q_inverse,
            ), key=lambda witness: witness.term_key)),
        ) for row in base.chart_operations)
        repair = SimpleNamespace(
            operation_id=base.repair_operation_id,
            required_terms=(base.repair_input_witness,),
            produced_terms=(base.repair_input_witness,),
        )
        contexts = []
        for chart in charts:
            for mode in ("R_then_X", "X_then_R", "atomic"):
                contexts.append(NativeContext.create(SimpleNamespace(
                    root_id=stable_digest((chart.operation_id, mode, "root")),
                    chart_operation_id=chart.operation_id,
                    consumer_operation_id=stable_digest("consumer"),
                    pair_id=stable_digest((chart.operation_id, "pair")),
                    mode=mode,
                )))
        cls.handoff = SimpleNamespace(
            target_witness=base.target_witness,
            supporting_corners=(CORNER_221,),
            source_owner_bindings=base.source_owner_bindings,
            cut_id=base.cut_id, handoff_id=base.handoff_id,
            minimum_overlap_word="221",
            formal_owner_id=base.formal_owner_id,
            formal_obligation=base.formal_obligation,
            protected_m_witness=base.protected_m_witness,
            protected_m_owner=base.protected_m_owner,
            collapsed_operation=base.collapsed_operation,
            chart_operations=charts, repair_operation=repair,
            repair_input_witness=base.repair_input_witness,
            contexts=tuple(sorted(contexts, key=lambda row: row.context_id)),
            services=(),
        )
        cls.shell = compile_literal_shell(cls.handoff)
        cls.connectors = compile_connector_atlas(cls.handoff, cls.shell)

    def test_independent_prefix_reconstruction_passes(self) -> None:
        report = check_plan26_prefix(
            self.handoff, self.shell, self.connectors,
            strict_live_counts=False,
        )
        self.assertEqual(report["status"], "passed")
        self.assertEqual(report["shell"]["support_schedule_count"], 3_000)
        self.assertEqual(report["shell"]["incident_support_count"], 9)

    def test_false_endpoint_classification_is_rejected(self) -> None:
        first = self.shell.relations[0]
        wrong = _copy_record(first, endpoint_disposition="support_only")
        mutated = _copy_record(
            self.shell, relations=(wrong,) + self.shell.relations[1:],
        )
        with self.assertRaisesRegex(
            Plan26ApolyCheckError, r"raw GF\(2\)/factor replay",
        ):
            independent_shell_report(self.handoff, mutated)

    def test_omitted_affine_orientation_is_rejected(self) -> None:
        mutated = _copy_record(
            self.shell, relations=self.shell.relations[:-1], cursor=None,
        )
        with self.assertRaisesRegex(
            Plan26ApolyCheckError, "first unvisited raw row",
        ):
            independent_shell_report(self.handoff, mutated)

    def test_forged_inclusive_next_relation_is_rejected(self) -> None:
        capped = compile_literal_shell(self.handoff, maximum_candidates=1)
        assert capped.cursor is not None
        forged_cursor = _copy_record(
            capped.cursor, next_relation_id=stable_digest("wrong-next-row"),
        )
        mutated = _copy_record(capped, cursor=forged_cursor)
        with self.assertRaisesRegex(
            Plan26ApolyCheckError, "first unvisited raw row",
        ):
            independent_shell_report(self.handoff, mutated)

    def test_missing_connector_coverage_row_is_rejected(self) -> None:
        mutated = _copy_record(
            self.connectors, coverage=self.connectors.coverage[:-1],
        )
        _report, exact = independent_shell_report(self.handoff, self.shell)
        with self.assertRaisesRegex(
            Plan26ApolyCheckError, "exclusion partition",
        ):
            independent_connector_report(
                self.handoff, exact, mutated, strict_live_counts=False,
            )

    def test_connector_demands_and_coverage_join_ids_are_bound(self) -> None:
        _report, exact = independent_shell_report(self.handoff, self.shell)
        without_demands = _copy_record(self.connectors, demands=())
        with self.assertRaisesRegex(Plan26ApolyCheckError, "demand ledger"):
            independent_connector_report(
                self.handoff, exact, without_demands,
                strict_live_counts=False,
            )

    def test_hidden_checkpoint_cooutput_is_rejected(self) -> None:
        # Make at least one identity atom source-ready, then remove one live
        # checkpoint occurrence from its producer claim.
        relation = self.shell.exact_toward_target[0]
        bindings = tuple(SourceOwnerBinding(
            witness, (f"ready:{index}",), "checker-ready-source",
        ) for index, witness in enumerate(relation.required_terms))
        ready_handoff = SimpleNamespace(**{
            **self.handoff.__dict__, "source_owner_bindings": bindings,
            "protected_m_witness": bindings[0].witness,
            "protected_m_owner": bindings[0].owners[0],
        })
        ready_shell = compile_literal_shell(ready_handoff)
        ready_connectors = compile_connector_atlas(ready_handoff, ready_shell)
        self.assertTrue(ready_connectors.joins)
        join = ready_connectors.joins[0]
        damaged_counter = join.checkpoint_counter[:-1]
        damaged_join = _copy_record(join, checkpoint_counter=damaged_counter)
        damaged = _copy_record(
            ready_connectors,
            joins=(damaged_join,) + ready_connectors.joins[1:],
        )
        _report, exact = independent_shell_report(ready_handoff, ready_shell)
        with self.assertRaisesRegex(
            Plan26ApolyCheckError, "connector joins",
        ):
            independent_connector_report(
                ready_handoff, exact, damaged, strict_live_counts=False,
            )

    def test_posthoc_target_repair_alias_is_rejected(self) -> None:
        mutated = SimpleNamespace(**{
            **self.handoff.__dict__,
            "repair_input_witness": self.handoff.target_witness,
        })
        with self.assertRaisesRegex(
            Plan26ApolyCheckError, "conflated at column",
        ):
            check_plan26_prefix(
                mutated, self.shell, self.connectors,
                strict_live_counts=False,
            )


class Plan26FullCheckerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.handoff, cls.shell, cls.connectors = _replay_domain()
        cls.replay = compile_grounding_replay_atlas(
            cls.handoff, cls.shell, cls.connectors,
        )
        cls.analysis = compile_analysis_atlas(
            cls.shell, cls.connectors, cls.replay,
        )

    def test_full_independent_replay_and_decision_pass(self) -> None:
        report = check_plan26_atlases(
            self.handoff, self.shell, self.connectors, self.replay,
            self.analysis,
        )
        self.assertTrue(report["passed"])
        self.assertTrue(report["complete"])
        self.assertEqual(report["decision"], "A")

    def test_empty_join_inverse_control_is_independently_rebuilt(self) -> None:
        empty_connectors = SimpleNamespace(
            complete=True, joins=(),
            atlas_id=stable_digest("plan26-empty-checker-atlas"),
        )
        replay = compile_grounding_replay_atlas(
            self.handoff, self.shell, empty_connectors,
        )
        report = independent_replay_report(
            self.handoff, empty_connectors, replay,
        )
        self.assertEqual(report["replay_count"], 0)
        self.assertEqual(report["inverse_controls"], 12)

    def test_same_id_false_inverse_equation_is_rejected(self) -> None:
        empty_connectors = SimpleNamespace(
            complete=True, joins=(),
            atlas_id=stable_digest("plan26-empty-false-inverse-atlas"),
        )
        replay = compile_grounding_replay_atlas(
            self.handoff, self.shell, empty_connectors,
        )
        genuine = self.handoff.services[0]
        operation = genuine.operation
        x = self.handoff.collapsed_operation.produced_terms[0]
        false_operation = SimpleNamespace(
            operation_id=operation.operation_id,
            required_terms=(x,), produced_terms=(x,),
        )
        false_service = SimpleNamespace(
            service_id=genuine.service_id, operation=false_operation,
            provenance_ids=genuine.provenance_ids,
        )
        forged_handoff = SimpleNamespace(**{
            **self.handoff.__dict__, "services": (false_service,),
        })
        with self.assertRaisesRegex(
            Plan26ApolyCheckError, "inverse K4 lost the exact",
        ):
            independent_replay_report(
                forged_handoff, empty_connectors, replay,
            )

    def test_coverage_join_ids_are_bound(self) -> None:
        coverage = next(row for row in self.connectors.coverage
                        if row.join_ids)
        cleared = _copy_record(coverage, join_ids=())
        damaged = _copy_record(
            self.connectors,
            coverage=tuple(cleared if row is coverage else row
                           for row in self.connectors.coverage),
        )
        with self.assertRaisesRegex(Plan26ApolyCheckError, "partition"):
            check_plan26_atlases(
                self.handoff, self.shell, damaged, self.replay,
                self.analysis,
            )

    def test_atomic_pair_zero_certificate_is_rebuilt(self) -> None:
        damaged = _copy_record(
            self.connectors,
            atomic_default_no_seam_pair_count=(
                self.connectors.atomic_default_no_seam_pair_count + 1
            ),
        )
        with self.assertRaisesRegex(Plan26ApolyCheckError, "atomic G/C"):
            check_plan26_atlases(
                self.handoff, self.shell, damaged, self.replay,
                self.analysis,
            )

    def test_promoting_chart_before_k4_is_rejected(self) -> None:
        row = self.replay.replays[0]
        stages = list(row.stages)
        k = next(index for index, stage in enumerate(stages)
                 if stage.name == "collapsed_k4")
        c = next(index for index, stage in enumerate(stages)
                 if stage.name == "chart")
        stages[k], stages[c] = stages[c], stages[k]
        damaged_row = _copy_record(row, stages=tuple(stages))
        damaged = _copy_record(
            self.replay, replays=(damaged_row,) + self.replay.replays[1:],
        )
        with self.assertRaisesRegex(
            Plan26ApolyCheckError,
            "occurrence bindings|temporal stages",
        ):
            check_plan26_atlases(
                self.handoff, self.shell, self.connectors, damaged,
                self.analysis,
            )

    def test_false_coordinate_success_is_rejected(self) -> None:
        row = self.replay.replays[0]
        damaged_row = _copy_record(row, coordinate_success=False,
                                   first_failure="forged")
        damaged = _copy_record(
            self.replay, replays=(damaged_row,) + self.replay.replays[1:],
        )
        with self.assertRaisesRegex(
            Plan26ApolyCheckError, "replay flags",
        ):
            check_plan26_atlases(
                self.handoff, self.shell, self.connectors, damaged,
                self.analysis,
            )

    def test_forged_final_owner_ledger_is_rejected(self) -> None:
        row = next(item for item in self.replay.replays
                   if item.coordinate_success)
        final = row.final_state
        assert final is not None
        occurrence = final.occurrences[0]
        forged_occurrence = replace(occurrence, owners=("forged-owner",))
        forged_final = replace(
            final, occurrences=(forged_occurrence,) + final.occurrences[1:],
        )
        forged_row = _copy_record(row, final_state=forged_final)
        damaged = _copy_record(
            self.replay,
            replays=(forged_row,) + tuple(
                item for item in self.replay.replays if item is not row
            ),
        )
        with self.assertRaisesRegex(Plan26ApolyCheckError, "final owner"):
            check_plan26_atlases(
                self.handoff, self.shell, self.connectors, damaged,
                self.analysis,
            )

    def test_forged_occurrence_edge_is_rejected(self) -> None:
        row = self.replay.replays[0]
        stage = row.stages[0]
        forged_stage = replace(
            stage, consumed_occurrence_ids=(stable_digest("forged-input"),),
        )
        forged_row = _copy_record(
            row, stages=(forged_stage,) + row.stages[1:],
        )
        damaged = _copy_record(
            self.replay, replays=(forged_row,) + self.replay.replays[1:],
        )
        with self.assertRaisesRegex(Plan26ApolyCheckError, "occurrence bindings"):
            check_plan26_atlases(
                self.handoff, self.shell, self.connectors, damaged,
                self.analysis,
            )

    def test_runtime_atom_pointer_substitution_is_rejected(self) -> None:
        join = self.connectors.joins[0]
        relation = join.relation
        forged_relation = SimpleNamespace(
            relation_id=stable_digest("forged-runtime-relation"),
            required_terms=relation.required_terms,
            produced_terms=relation.produced_terms,
        )
        forged_join = _copy_record(join, relation=forged_relation)
        damaged = _copy_record(
            self.connectors,
            joins=(forged_join,) + self.connectors.joins[1:],
        )
        with self.assertRaisesRegex(Plan26ApolyCheckError, "runtime atom"):
            check_plan26_atlases(
                self.handoff, self.shell, damaged, self.replay,
                self.analysis,
            )

    def test_inverse_control_identity_is_replayed(self) -> None:
        controls = self.replay.controls
        inverse = controls.inverse_rows[0]
        forged_inverse = replace(
            inverse, service_id=stable_digest("forged-inverse-service"),
        )
        forged_controls = replace(
            controls,
            inverse_rows=(forged_inverse,) + controls.inverse_rows[1:],
        )
        damaged = _copy_record(self.replay, controls=forged_controls)
        with self.assertRaisesRegex(Plan26ApolyCheckError, "inverse controls"):
            check_plan26_atlases(
                self.handoff, self.shell, self.connectors, damaged,
                self.analysis,
            )

    def test_inverse_post_k_timing_is_rebuilt(self) -> None:
        controls = self.replay.controls
        row = controls.inverse_rows[0]
        values = {
            field.name: getattr(row, field.name)
            for field in fields(row) if field.name != "control_id"
        }
        values["post_k_ready"] = False
        values["downstream_only"] = False
        forged = replace(row, **values, control_id=stable_digest({
            "schema": "plan26_inverse_control_v2", **values,
        }))
        damaged_controls = replace(
            controls, inverse_rows=(forged,) + controls.inverse_rows[1:],
        )
        damaged = _copy_record(self.replay, controls=damaged_controls)
        with self.assertRaisesRegex(Plan26ApolyCheckError, "inverse controls"):
            check_plan26_atlases(
                self.handoff, self.shell, self.connectors, damaged,
                self.analysis,
            )

    def test_arm_relative_formal_control_path_is_rebuilt(self) -> None:
        controls = self.replay.controls
        row = next(item for item in controls.formal_rows
                   if item.control_kind == "plan25_arm_baseline")
        values = {
            field.name: getattr(row, field.name)
            for field in fields(row) if field.name != "control_id"
        }
        values["source_operation_ids"] = (stable_digest("forged-path"),)
        forged = replace(row, **values, control_id=stable_digest({
            "schema": "plan26_formal_absence_control_v3", **values,
        }))
        damaged_controls = replace(
            controls,
            formal_rows=(forged,) + tuple(
                item for item in controls.formal_rows if item is not row
            ),
        )
        damaged = _copy_record(self.replay, controls=damaged_controls)
        with self.assertRaisesRegex(
            Plan26ApolyCheckError, "formal absence",
        ):
            check_plan26_atlases(
                self.handoff, self.shell, self.connectors, damaged,
                self.analysis,
            )

    def test_owner_no_go_summary_cannot_be_flipped(self) -> None:
        controls = replace(self.replay.controls, expanded_owner_no_go=False)
        damaged = _copy_record(self.replay, controls=controls)
        with self.assertRaisesRegex(Plan26ApolyCheckError, "control summary"):
            check_plan26_atlases(
                self.handoff, self.shell, self.connectors, damaged,
                self.analysis,
            )

    def test_boundary_and_resource_mutations_are_rejected(self) -> None:
        row = next(item for item in self.replay.replays
                   if item.coordinate_success)
        final = row.final_state
        assert final is not None
        forged_final = replace(
            final, boundary_entries=((999, 1),), used_resources=(),
        )
        forged_row = _copy_record(row, final_state=forged_final)
        damaged = _copy_record(
            self.replay,
            replays=(forged_row,) + tuple(
                item for item in self.replay.replays if item is not row
            ),
        )
        with self.assertRaisesRegex(Plan26ApolyCheckError, "final owner"):
            check_plan26_atlases(
                self.handoff, self.shell, self.connectors, damaged,
                self.analysis,
            )

    def test_replay_content_identity_is_recomputed(self) -> None:
        row = self.replay.replays[0]
        forged = _copy_record(row, replay_id=stable_digest("forged-replay"))
        damaged = _copy_record(
            self.replay, replays=(forged,) + self.replay.replays[1:],
        )
        with self.assertRaisesRegex(Plan26ApolyCheckError, "replay content"):
            check_plan26_atlases(
                self.handoff, self.shell, self.connectors, damaged,
                self.analysis,
            )

    def test_expanded_control_rows_are_independently_replayed(self) -> None:
        controls = self.replay.controls
        row = controls.expanded_rows[0]
        values = {
            "join_id": row.join_id,
            "prefix_stage_ids": row.prefix_stage_ids,
            "expanded_stage_ids": row.expanded_stage_ids,
            "expanded_external_counter": row.expanded_external_counter,
            "collapsed_external_counter": row.collapsed_external_counter,
            "exact_tensor_equal": row.exact_tensor_equal,
            "original_protected_consumed": not row.original_protected_consumed,
            "singleton_restoration_impossible": (
                row.singleton_restoration_impossible
            ),
            "status": "forged-status",
        }
        forged = replace(row, **values, control_id=stable_digest({
            "schema": "plan26_expanded_control_v1", **values,
        }))
        damaged_controls = replace(
            controls,
            expanded_rows=(forged,) + controls.expanded_rows[1:],
        )
        damaged = _copy_record(self.replay, controls=damaged_controls)
        with self.assertRaisesRegex(Plan26ApolyCheckError, "expanded controls"):
            check_plan26_atlases(
                self.handoff, self.shell, self.connectors, damaged,
                self.analysis,
            )

    def test_residual_frontiers_and_decision_fields_are_rebuilt(self) -> None:
        erased = _copy_record(self.analysis, frontier=())
        with self.assertRaisesRegex(Plan26ApolyCheckError, "global Pareto"):
            check_plan26_atlases(
                self.handoff, self.shell, self.connectors, self.replay, erased,
            )
        erased_layers = _copy_record(
            self.analysis,
            frontiers_by_layer=tuple((name, ()) for name, _rows in
                                     self.analysis.frontiers_by_layer),
        )
        with self.assertRaisesRegex(Plan26ApolyCheckError, "stage-specific"):
            check_plan26_atlases(
                self.handoff, self.shell, self.connectors, self.replay,
                erased_layers,
            )
        forged_decision = _copy_record(
            self.analysis.decision, recommendation="forged-next-scope",
        )
        forged_analysis = _copy_record(
            self.analysis, complete=False, decision=forged_decision,
        )
        with self.assertRaisesRegex(Plan26ApolyCheckError, "decision fields"):
            check_plan26_atlases(
                self.handoff, self.shell, self.connectors, self.replay,
                forged_analysis,
            )

    def test_compressed_residual_payload_is_rebuilt(self) -> None:
        row = next(item for item in self.analysis.residuals
                   if getattr(item, "scope", None) is not None)
        forged = _copy_record(
            row, demand_id=stable_digest("forged-demand"),
            residual_id=stable_digest("forged-residual"),
        )
        damaged = _copy_record(
            self.analysis,
            residuals=(forged,) + tuple(
                item for item in self.analysis.residuals if item is not row
            ),
        )
        with self.assertRaisesRegex(Plan26ApolyCheckError, "residual payload"):
            check_plan26_atlases(
                self.handoff, self.shell, self.connectors, self.replay,
                damaged,
            )


if __name__ == "__main__":
    unittest.main()
