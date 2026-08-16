#!/usr/bin/env python3
"""End-to-end Environment-A acceptance for Plan 24.

The ordinary checker tests remain cheap and synthetic.  This class is the
single explicit boundary which runs the complete live producer and then
asks the independently implemented ``apoly`` checker to reconstruct it.
"""

from __future__ import annotations

from collections import Counter
import json
import unittest

from u3_branch import stable_digest


class Plan24ApolyLiveAcceptanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        # Importing here keeps normal unit-test discovery from starting any
        # live compiler.  steering_report is cached, so check_report checks
        # this exact producer run rather than launching a second campaign.
        from u3_plan24 import (
            check_report, measured_report_extract, steering_report,
        )

        cls.producer = steering_report()
        cls.checked = check_report()
        cls.extract = measured_report_extract(cls.producer, cls.checked)

        evidence = cls.producer["independent_evidence"]
        independent = cls.checked["independent"]
        checked_sections = independent["checked_evidence_sections"]
        checked_steering = checked_sections["steering"]
        decision = checked_steering["decision"]
        service = cls.extract["service_science"]
        frontier = cls.extract["residual_science"]["scientific_frontier"]

        def histogram(rows, *coordinates):
            counts = {}
            for row in rows:
                key = tuple(row.get(name) for name in coordinates)
                counts[key] = counts.get(key, 0) + 1
            return [{
                "coordinates": list(key), "count": count,
            } for key, count in sorted(
                counts.items(), key=lambda item: tuple(
                    "" if value is None else str(value)
                    for value in item[0]
                ),
            )]

        frontier_focus = {
            "count": len(frontier),
            "digest": stable_digest(frontier),
            "positive_count": sum(
                bool(row["missing_witness_ids"]) for row in frontier
            ),
            "zero_witness_residual_ids": sorted(
                row["residual_id"] for row in frontier
                if not row["missing_witness_ids"]
            ),
            "mode_histogram": histogram(frontier, "mode"),
            "failure_histogram": histogram(
                frontier, "mode", "failing_stage", "failure_reason",
            ),
            "provider_readiness_histogram": histogram(
                frontier, "provider_readiness",
            ),
            "atomic_interface_arity_histogram": histogram(
                frontier, "atomic_interface_arity",
            ),
        }
        service_focus = None
        if service is not None:
            result_runs = service["result_runs"]
            candidate_census = service["candidate_census"]
            causal_seams = service["causal_seams"]
            service_focus = {
                "complete": service["complete"],
                "cursor": service["cursor"],
                "candidate_census_count": len(candidate_census),
                "candidate_census_digest": stable_digest(candidate_census),
                "causal_seam_count": len(causal_seams),
                "causal_seam_digest": stable_digest(causal_seams),
                "causal_seam_histogram": service[
                    "causal_seam_histogram"
                ],
                # Preserve the complete shelf in ``extract`` while keeping
                # the one-line acceptance summary bounded and readable.
                "result_run_count": len(result_runs),
                "result_runs_digest": stable_digest(result_runs),
                "result_run_head": result_runs[:2],
                "result_run_tail": result_runs[-2:],
                "join_status_histogram": service[
                    "join_status_histogram"
                ],
            }
        cls.measured_summary = {
            "producer_status": cls.producer["status"],
            "decision": decision,
            "raw_handoff": {
                key: evidence["raw_handoff"][key]
                for key in (
                    "raw_A_producer_count", "entrance_count", "pair_count",
                    "abstract_mode_count", "direct_arm_trial_count",
                    "mode_expanded_inverse_control_count",
                    "prefix_admissibility_count",
                    "admissible_prefix_count", "blocked_prefix_count",
                )
            },
            "direct": evidence["direct"]["counts"],
            "inverse_controls": evidence["inverse_controls"]["counts"],
            "inherited_contracts": evidence[
                "inherited_contract_rows"
            ]["counts"],
            "diagnostics": evidence["diagnostics"]["counts"],
            "residual": evidence["residual"]["counts"],
            "schedule": (
                None if evidence["schedule"] is None
                else evidence["schedule"]["counts"]
            ),
            "checked_steering": checked_steering,
            "scientific_frontier": frontier_focus,
            "strict_improvement_ids": cls.extract["residual_science"][
                "strict_improvement_ids"
            ],
            "service_focus": service_focus,
            "environment_comparison": cls.producer[
                "environment_comparison"
            ],
            "producer_report_sha256": cls.producer["report_sha256"],
            "evidence_sha256": independent["producer_evidence_sha256"],
            "acceptance_sha256": independent["acceptance_sha256"],
            "check_sha256": cls.checked["check_sha256"],
            "extract_sha256": cls.extract["extract_sha256"],
        }
        print(
            "PLAN24_MEASURED_SUMMARY="
            + json.dumps(cls.measured_summary, sort_keys=True),
            flush=True,
        )

    def test_complete_producer_is_the_report_checked_by_environment_a(
        self,
    ) -> None:
        producer = self.producer
        checked = self.checked
        independent = checked["independent"]
        evidence = producer["independent_evidence"]

        self.assertEqual(producer["kind"], "plan24_steering_report")
        self.assertIn(producer["status"], {"complete", "cursored"})
        self.assertEqual(checked["kind"], "plan24_checked_report")
        self.assertEqual(checked["status"], "passed")
        self.assertEqual(
            checked["producer_report_sha256"], producer["report_sha256"],
        )
        self.assertTrue(independent["producer_evidence_checked"])
        self.assertEqual(
            independent["producer_evidence_sha256"],
            evidence["evidence_sha256"],
        )
        self.assertEqual(
            independent["producer_evidence_sha256"],
            evidence["evidence_sha256"],
        )

    def test_independent_decision_and_every_population_count_match(
        self,
    ) -> None:
        producer = self.producer
        checked = self.checked
        independent = checked["independent"]
        evidence = producer["independent_evidence"]
        decision = producer["decision"]["decision"]

        self.assertEqual(
            checked["decision"], producer["decision"]["decision"],
        )
        self.assertEqual(evidence["decision"]["code"], decision)
        self.assertEqual(independent["decision"], decision)
        self.assertEqual(
            producer["status"] == "cursored", decision == "D",
        )
        self.assertEqual(evidence["raw_handoff"]["raw_A_producer_count"], 15)
        self.assertEqual(evidence["raw_handoff"]["entrance_count"], 7)
        self.assertEqual(
            evidence["raw_handoff"]["admissible_prefix_count"], 6,
        )
        self.assertEqual(
            evidence["raw_handoff"]["blocked_prefix_count"], 1,
        )
        self.assertEqual(evidence["raw_handoff"]["pair_count"], 12)
        self.assertEqual(evidence["direct"]["counts"][
            "logical_trial_count"
        ], 252)
        self.assertEqual(evidence["direct"]["counts"][
            "prefix_blocked_logical_trial_count"
        ], 36)
        self.assertEqual(evidence["direct"]["counts"][
            "materialized_prefix_logical_trial_count"
        ], 216)
        blocked_outcome_ids = {
            row["outcome_id"] for row in evidence["direct"]["outcomes"]
            if row["prefix_admissibility_status"] == "context_blocked"
        }
        blocked_residuals = [
            row for row in evidence["residual"]["rows"]
            if set(row["outcome_ids"]) <= blocked_outcome_ids
        ]
        self.assertEqual(len(blocked_outcome_ids), 36)
        self.assertEqual(len(blocked_residuals), 36)
        self.assertTrue(all(
            next(
                outcome for outcome in evidence["direct"]["outcomes"]
                if outcome["outcome_id"] == outcome_id
            )["replay"]["extra_witness_ids"]
            for row in blocked_residuals for outcome_id in row["outcome_ids"]
        ))
        self.assertTrue(all(
            row["operational_context"]["extra_literal_counter"] == []
            for row in blocked_residuals
        ))
        self.assertEqual(
            Counter(
                sum(count for _witness_id, count in row[
                    "operational_context"
                ]["extra_literal_counter"])
                for row in evidence["residual"]["rows"]
            ),
            Counter({0: 180, 3: 72}),
        )
        self.assertEqual(
            Counter(
                len(row["replay"]["extra_witness_ids"])
                for row in evidence["direct"]["outcomes"]
            ),
            Counter({26: 108, 27: 72, 29: 72}),
        )
        self.assertEqual(evidence["inverse_controls"]["counts"][
            "replay_count"
        ], 84)
        self.assertEqual(evidence["inverse_controls"]["counts"][
            "coordinate_applicable_replay_count"
        ], 72)
        self.assertEqual(evidence["inverse_controls"]["counts"][
            "algebraic_only_replay_count"
        ], 12)
        self.assertEqual(evidence["inherited_contract_rows"]["counts"][
            "contract_count"
        ], 112)
        self.assertEqual(
            evidence["raw_service_quotient"]["raw_source_count"], 33_010,
        )
        self.assertEqual(
            evidence["raw_service_quotient"][
                "oriented_adaptation_count"
            ],
            66_020,
        )
        self.assertEqual(
            evidence["raw_service_quotient"]["service_count"], 37_030,
        )

        # Cut IDs are producer serialization labels, so the independent side
        # validates them through a one-to-one literal entrance matching rather
        # than pretending to derive their names.  All mathematical shelves and
        # population counts must nevertheless agree exactly.
        handoff_keys = (
            "raw_A_producer_count", "entrance_count",
            "cooutput_count_histogram", "expansion_operation_id",
            "expansion_equation", "noninverse_consumer_ids",
            "consumer_equations", "inverse_consumer_id",
            "inverse_equation", "chart_ids", "chart_equations",
            "repair_operation_id", "repair_required_terms",
            "repair_produced_terms", "source_future_id",
            "source_boundary_entries", "source_goal_pairs",
            "source_occurrences", "chart_resource_contracts",
            "prefix_admissibility_count",
            "admissible_prefix_count", "blocked_prefix_count",
            "pair_count", "abstract_mode_count",
            "direct_arm_trial_count", "mode_expanded_inverse_control_count",
        )
        for key in handoff_keys:
            with self.subTest(section="raw_handoff", key=key):
                self.assertEqual(
                    independent["raw_handoff"][key],
                    evidence["raw_handoff"][key],
                )

        def prefix_facts(rows):
            fields = (
                "entrance_operation_id", "source_protected_bindings",
                "post_protected_bindings", "changed_protected_columns",
                "status", "reason",
            )
            return sorted((
                {key: row[key] for key in fields} for row in rows
            ), key=lambda row: row["entrance_operation_id"])

        self.assertEqual(
            prefix_facts(independent["raw_handoff"][
                "prefix_admissibilities"
            ]),
            prefix_facts(evidence["raw_handoff"][
                "prefix_admissibilities"
            ]),
        )

        # These two quotients have no producer-only label axis and therefore
        # admit exact whole-summary comparison.
        for section in ("raw_direct_algebra", "raw_service_quotient"):
            with self.subTest(section=section):
                self.assertEqual(independent[section], evidence[section])

        checked_sections = independent["checked_evidence_sections"]
        self.assertIsNotNone(checked_sections)
        for section in (
            "inverse_controls", "inherited_contract_rows", "diagnostics",
            "direct", "residual",
        ):
            with self.subTest(section=section):
                self.assertEqual(
                    checked_sections[section]["counts"],
                    evidence[section]["counts"],
                )
                self.assertEqual(
                    checked_sections[section]["digest"],
                    evidence[section]["digest"],
                )
        if evidence["schedule"] is None:
            self.assertIsNone(checked_sections["schedule"])
        else:
            self.assertIsNotNone(checked_sections["schedule"])
            self.assertEqual(
                checked_sections["schedule"]["counts"],
                evidence["schedule"]["counts"],
            )
            self.assertEqual(
                checked_sections["schedule"]["digest"],
                evidence["schedule"]["digest"],
            )

        steering = checked_sections["steering"]
        self.assertEqual(steering["decision"], independent["decision"])
        self.assertEqual(
            steering["direct_success_outcome_ids"],
            sorted(
                row["outcome_id"] for row in evidence["direct"]["outcomes"]
                if row["status"] == "conditional_suffix"
            ),
        )
        expected_service_successes = (
            [] if evidence["schedule"] is None else sorted(
                row["join_id"]
                for row in evidence["schedule"]["join_results"]
                if row["status"] == "conditional_suffix"
            )
        )
        self.assertEqual(
            steering["service_success_join_ids"],
            expected_service_successes,
        )
        frontier_ids = evidence["residual"]["scientific_frontier_ids"]
        residual_by_id = {
            row["residual_id"]: row for row in evidence["residual"]["rows"]
        }
        self.assertEqual(
            steering["scientific_frontier_count"], len(frontier_ids),
        )
        self.assertEqual(
            steering["scientific_frontier_digest"],
            stable_digest(frontier_ids),
        )
        self.assertEqual(
            steering["zero_witness_frontier_ids"],
            sorted(
                residual_id for residual_id in frontier_ids
                if not residual_by_id[residual_id]["missing_witness_ids"]
            ),
        )

    def test_neighbor_and_shared_environment_remained_read_only(self) -> None:
        producer = self.producer
        checked = self.checked
        before = producer["environment_before"]
        after = producer["environment_after"]
        comparison = producer["environment_comparison"]

        self.assertFalse(producer["neighbor_repository_writes"])
        self.assertFalse(
            producer["environment_install_or_upgrade_performed"],
        )
        self.assertFalse(checked["neighbor_repository_writes"])
        self.assertFalse(
            checked["environment_install_or_upgrade_performed"],
        )
        for snapshot in (before, after):
            self.assertEqual(snapshot["access_mode"], "read_only")
            self.assertFalse(snapshot["neighbor_writes_performed"])
            self.assertFalse(
                snapshot["environment_install_or_upgrade_performed"],
            )
        self.assertEqual(comparison["plan24_access_mode"], "read_only")
        self.assertTrue(comparison["setup_binding_unchanged"])
        self.assertTrue(comparison["apoly_environment_unchanged"])
        self.assertFalse(comparison["causal_attribution_claimed"])


if __name__ == "__main__":
    unittest.main()
