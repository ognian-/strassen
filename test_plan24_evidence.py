#!/usr/bin/env python3
"""Cheap producer-side evidence and causal-ledger tests for Plan 24."""

from __future__ import annotations

from types import SimpleNamespace
import unittest

from plan24_records import SERVICE_SEAMS, SuffixOperandRow
from test_plan24_diagnostics import fake_witness, observation, pair, state
from test_plan24_service_lift import _Fixture
from u3_branch import stable_digest
from u3_plan24_evidence import (
    _direct_replay_evidence, causal_seam_evidence, diagnostic_evidence,
    _stable_provenance, inverse_control_evidence, result_runs,
    schedule_core_evidence,
)
from u3_plan24_diagnostics import build_comparison_cells
from u3_plan24_ingress import CandidateCensus
from u3_plan24_lift import (
    conditional_repair_preflight, replay_ordered_arm_detail,
)
from u3_plan24_service_lift import compile_service_context_atlas


class Plan24EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.fixture = _Fixture()
        cls.atlas = compile_service_context_atlas(
            cls.fixture.direct, cls.fixture.composition,
            cls.fixture.interface,
        )

    def test_raw_handoff_provenance_filters_labels_and_keeps_its_root(self):
        operation_id = stable_digest({"evidence-provenance": "operation"})
        ancestry_id = stable_digest({"evidence-provenance": "ancestry"})
        self.assertEqual(
            _stable_provenance(
                operation_id, ("legacy provenance label", ancestry_id),
            ),
            tuple(sorted((operation_id, ancestry_id))),
        )

    def test_six_seams_are_accounted_but_only_four_are_reachable(self):
        rows = causal_seam_evidence(self.fixture.direct, self.atlas)
        self.assertEqual(len(rows), 6)
        self.assertEqual({row["seam"] for row in rows}, set(SERVICE_SEAMS))
        reached = {row["seam"] for row in rows
                   if row["reachability"] == "reachable"}
        self.assertEqual(reached, {
            "before_formal_entrance", "before_A_expansion",
            "before_first_pair_step", "between_pair_steps",
        })
        illegal = next(row for row in rows
                       if row["seam"] == "before_atomic")
        self.assertEqual(illegal["reachability"], "mode_illegal")
        self.assertIsNone(illegal["context_id"])
        blocked = next(row for row in rows
                       if row["seam"] == "before_conditional_repair")
        self.assertEqual(blocked["reachability"], "unreachable")
        self.assertEqual(blocked["blocked_after_stage"], "X_chart")
        self.assertEqual(blocked["failure_reason"],
                         "required_exact_source_absent")
        self.assertTrue(all(
            (row["context_snapshot"] is not None)
            == (row["reachability"] == "reachable")
            for row in rows
        ))

    def test_result_runs_are_lossless_and_keep_all_tied_ordinals(self):
        joins = tuple(SimpleNamespace(schedule_ordinal=index, status=status)
                      for index, status in enumerate((
                          "source_prerequisite_absent",
                          "source_prerequisite_absent",
                          "column_collision", "column_collision",
                          "source_prerequisite_absent",
                      )))
        self.assertEqual(result_runs(joins), [
            {"start": 0, "stop": 2,
             "status": "source_prerequisite_absent"},
            {"start": 2, "stop": 4, "status": "column_collision"},
            {"start": 4, "stop": 5,
             "status": "source_prerequisite_absent"},
        ])

    def test_direct_repair_ready_is_the_actual_symbolic_preflight(self):
        source_view = self.fixture.foundation.source_state.view
        foundation = SimpleNamespace(
            **{
                name: value for name, value
                in vars(self.fixture.foundation).items()
                if name != "source_state"
            },
            source_state=SimpleNamespace(view=SimpleNamespace(
                **vars(source_view),
                source_future_id=self.fixture.prefix.source_future_id,
                boundary_entries=self.fixture.prefix.boundary_entries,
                goal_pairs=self.fixture.prefix.goal_pairs,
            )),
        )
        result = conditional_repair_preflight(
            self.fixture.prefix, foundation,
        )
        self.assertFalse(result.ready)
        self.assertEqual(result.reason, "protected_m_source_absent")
        self.assertFalse(result.missing_terms)

        replay = _direct_replay_evidence(
            outcome=SimpleNamespace(
                seam_state=self.fixture.prefix,
                protected_occurrence_ids=(), required_terms=(),
                missing_terms=(),
            ),
            prefix=self.fixture.prefix, consumer=self.fixture.consumer,
            chart=self.fixture.chart,
            detail=SimpleNamespace(
                before=self.fixture.prefix, transitions=(), repair=result,
            ),
            variant=None, registry={}, foundation=foundation,
        )
        self.assertTrue(replay["repair"]["attempted"])
        self.assertFalse(replay["repair"]["missing_witness_ids"])
        self.assertFalse(replay["collision_columns"])
        self.assertFalse(replay["resources"]["remaining_ids"])
        self.assertFalse(replay["repair"]["ready"])

    def test_direct_replay_canonicalizes_witness_multisets_by_id(self):
        source_view = self.fixture.foundation.source_state.view
        foundation = SimpleNamespace(
            **{
                name: value for name, value
                in vars(self.fixture.foundation).items()
                if name != "source_state"
            },
            source_state=SimpleNamespace(view=SimpleNamespace(
                **vars(source_view),
                source_future_id=self.fixture.prefix.source_future_id,
                boundary_entries=self.fixture.prefix.boundary_entries,
                goal_pairs=self.fixture.prefix.goal_pairs,
            )),
        )
        base_required = tuple(
            row.witness for row in self.fixture.prefix.live_occurrences
        )
        required = (*base_required, base_required[0])
        # The fixture's semantic occurrence order is intentionally not the
        # lexicographic order of its witness IDs.  The neutral JSON boundary
        # nevertheless commits a canonical multiset (duplicates preserved).
        self.assertNotEqual(
            [row.term_sha256 for row in base_required],
            sorted(row.term_sha256 for row in base_required),
        )
        replay = _direct_replay_evidence(
            outcome=SimpleNamespace(
                seam_state=self.fixture.prefix,
                protected_occurrence_ids=(), required_terms=required,
                missing_terms=(base_required[0],),
            ),
            prefix=self.fixture.prefix, consumer=self.fixture.consumer,
            chart=self.fixture.chart,
            detail=SimpleNamespace(
                before=self.fixture.prefix, transitions=(), repair=None,
            ),
            variant=None, registry={}, foundation=foundation,
        )
        self.assertEqual(
            replay["required_witness_ids"],
            sorted(row.term_sha256 for row in required),
        )
        repeated_id = base_required[0].term_sha256
        self.assertEqual(replay["required_witness_ids"].count(repeated_id), 2)
        self.assertEqual(replay["missing_witness_ids"], [repeated_id])
        for step in replay["steps"]:
            for field in (
                "required_witness_ids", "produced_witness_ids",
                "missing_witness_ids",
            ):
                self.assertEqual(step[field], sorted(step[field]))
        for field in (
            "required_witness_ids", "produced_witness_ids",
            "missing_witness_ids",
        ):
            values = replay["repair"][field]
            self.assertEqual(values, sorted(values))

    def test_direct_replay_sorts_output_owner_sources_by_opaque_id(self):
        # This harmless operation nonce makes the two produced occurrences'
        # opaque-ID order the reverse of their semantic witness order.
        consumer = SuffixOperandRow.create(
            operation_id=stable_digest({
                "plan24-service-lift-test": "consumer-order:2",
            }),
            operand_kind="R1_consumer",
            required_terms=(self.fixture.left,),
            produced_terms=(
                self.fixture.consumer_output,
                self.fixture.consumer_extra,
            ),
            distinguished_required_class_id=(
                self.fixture.consumer.distinguished_required_class_id
            ),
            orientation=1, chart_resources=None, provenance_ids=(),
        )
        detail = replay_ordered_arm_detail(
            self.fixture.prefix, consumer, self.fixture.chart,
            order="R_then_X", pair_id=self.fixture.pair_id,
            common_trace_id=self.fixture.trace_id,
            prefix_admissibility=self.fixture.prefix_admissibility,
            foundation=self.fixture.foundation,
        )
        replay = _direct_replay_evidence(
            outcome=SimpleNamespace(
                seam_state=detail.seam_state,
                protected_occurrence_ids=(),
                required_terms=self.fixture.chart.required_terms,
                missing_terms=detail.transitions[-1].step.missing_terms,
            ),
            prefix=self.fixture.prefix, consumer=consumer,
            chart=self.fixture.chart, detail=detail, variant=None,
            registry={}, foundation=self.fixture.foundation,
        )
        first_step = replay["steps"][0]
        source_ids = [
            row["output_occurrence_id"]
            for row in first_step["output_owner_sources"]
        ]
        output_ids = [
            row["occurrence_id"]
            for row in first_step["output_occurrences"]
        ]
        self.assertEqual(source_ids, sorted(source_ids))
        self.assertEqual(source_ids, output_ids)

    def test_schedule_keeps_service_and_choice_census_coordinates_distinct(self):
        positive_id = stable_digest({"schedule-census": "positive"})
        zero_id = stable_digest({"schedule-census": "zero"})
        candidate_census = (
            CandidateCensus(positive_id, 3, 2, 5, 1, False),
            CandidateCensus(zero_id, 0, 0, 0, 0, True),
        )
        schedule = SimpleNamespace(
            candidate_census=candidate_census,
            groups=(),
            manifest=SimpleNamespace(
                total_rows=0,
                ordering_rule="synthetic-order",
                ordering_digest=stable_digest({"schedule": "order"}),
                payload_digest=stable_digest({"schedule": "payload"}),
            ),
        )
        execution = SimpleNamespace(
            joins=(), join_traces=(), cursor=None, complete=True,
        )
        evidence = schedule_core_evidence(
            service_atlas=object(), schedule=schedule,
            execution=execution, causal_seams=(),
        )
        by_id = {
            row["residual_id"]: row for row in evidence["candidate_sets"]
        }
        self.assertEqual(
            (
                by_id[positive_id]["bucket_union_service_count"],
                by_id[positive_id]["full_coverage_service_count"],
                by_id[positive_id]["full_coverage_choice_count"],
                by_id[positive_id]["partial_coverage_rejected_count"],
                by_id[positive_id]["zero_witness_excluded"],
            ),
            (3, 2, 5, 1, False),
        )
        self.assertTrue(by_id[zero_id]["zero_witness_excluded"])
        self.assertEqual(
            evidence["counts"][
                "full_coverage_residual_service_incidence_count"
            ], 2,
        )
        self.assertEqual(
            evidence["counts"][
                "full_coverage_residual_choice_incidence_count"
            ], 5,
        )

    def test_diagnostic_adapter_keeps_typed_state_registry_and_digest(self):
        witness = fake_witness("evidence-state", ((0, 1),), column=0)
        before = state("evidence-before", witness, owners=("owner:source",))
        endpoint_r = state(
            "evidence-r", witness, owners=("owner:result",), path_label="R",
        )
        endpoint_x = state(
            "evidence-x", witness, owners=("owner:result",), path_label="X",
        )
        pair_row = pair()
        cells = build_comparison_cells((pair_row,), (
            observation("evidence-r", "R_then_X", before, endpoint_r,
                        success=True),
            observation("evidence-x", "X_then_R", before, endpoint_x,
                        success=True),
            observation("evidence-a", "atomic", before, before,
                        success=False),
        ))
        diagnostics = SimpleNamespace(
            arm_audits=(), star_equalities=(), cocycle_identities=(),
            comparison_cells=cells, ambiguity_relations=(),
        )
        composition = SimpleNamespace(
            source_interface=SimpleNamespace(pair_cells=(pair_row,)),
        )
        result = diagnostic_evidence(diagnostics, composition)
        self.assertEqual(result["counts"]["comparison_cell_count"], 1)
        self.assertEqual(result["counts"]["parse_observation_count"], 3)
        self.assertEqual(len(result["observation_states"]), 3)
        self.assertGreaterEqual(len(result["typed_states"]), 3)
        payload = dict(result)
        digest = payload.pop("digest")
        self.assertEqual(digest, stable_digest(payload))

    def test_inverse_adapter_binds_all_algebraic_rows_and_72_plus_12_split(self):
        descriptors = []
        replays = []
        arm_ids = tuple(stable_digest({"inverse-arm": index})
                        for index in range(7))
        admissibility_ids = tuple(
            stable_digest({"inverse-admissibility": index})
            for index in range(7)
        )
        prefix_admissibilities = tuple(
            SimpleNamespace(
                arm_id=arm_id,
                admissibility_id=admissibility_ids[index],
                status=("context_blocked" if index == 6 else "admissible"),
            )
            for index, arm_id in enumerate(arm_ids)
        )
        modes = ("R_then_X", "X_then_R", "atomic")
        dispositions = (
            "known_X_loss", "shared_input_defect", "missing_second_X",
        )
        for index in range(84):
            descriptor_id = stable_digest({"inverse-descriptor": index})
            replay_id = stable_digest({"inverse-replay": index})
            mode = modes[index % 3]
            disposition = dispositions[index % 3]
            arm_index = index // 12
            descriptors.append(SimpleNamespace(
                descriptor_id=descriptor_id,
                to_data=lambda descriptor_id=descriptor_id, mode=mode,
                disposition=disposition: {
                    "descriptor_id": descriptor_id, "mode": mode,
                    "expected_disposition": disposition,
                },
            ))
            replays.append(SimpleNamespace(
                replay_id=replay_id, descriptor_id=descriptor_id,
                attempt=SimpleNamespace(
                    mode=mode, arm_id=arm_ids[arm_index],
                    prefix_admissibility_id=(
                        admissibility_ids[arm_index]
                    ),
                ),
                expected_disposition=disposition,
                observed_disposition=disposition,
                failure_reason=f"failure:{mode}",
                to_data=lambda replay_id=replay_id,
                descriptor_id=descriptor_id, disposition=disposition,
                mode=mode: {
                    "replay_id": replay_id,
                    "descriptor_id": descriptor_id,
                    "expected_disposition": disposition,
                    "observed_disposition": disposition,
                    "failure_reason": f"failure:{mode}",
                    "exact_729_replay": True,
                    "inverse_control": True,
                },
            ))
        result = inverse_control_evidence(SimpleNamespace(
            inverse_controls=tuple(descriptors),
            inverse_control_replays=tuple(replays),
            source_interface=SimpleNamespace(
                prefix_admissibilities=prefix_admissibilities,
            ),
        ))
        self.assertEqual(result["counts"]["descriptor_count"], 84)
        self.assertEqual(result["counts"]["replay_count"], 84)
        self.assertEqual(
            result["counts"]["coordinate_applicable_replay_count"], 72,
        )
        self.assertEqual(
            result["counts"]["algebraic_only_replay_count"], 12,
        )
        self.assertEqual(result["counts"]["mode_histogram"], {
            "R_then_X": 28, "X_then_R": 28, "atomic": 28,
        })
        payload = dict(result)
        digest = payload.pop("digest")
        self.assertEqual(digest, stable_digest(payload))


if __name__ == "__main__":
    unittest.main()
