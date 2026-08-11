import copy
from dataclasses import replace
import unittest

from plan9_records import Plan9Manifest
from u3_anchor import anchored_roots
from u3_j1m6 import make_shard, problem_from_root, solve_shard, transversal_count
from u3_plan9 import (
    CONFIGURATION_SHA256,
    DOCUMENTED_CAMPAIGN,
    ORDERING_SHA256,
    Plan9CoordinatorError,
    _record_result,
    _steering_from_run,
    _work_unit,
    atlas_report,
    campaign_shard_data,
    coefficient_report,
    combine_campaign_runs,
    current_manifest,
    decode_campaign_shard,
    replay_persisted_frontier,
    run_campaign_range,
    status_report,
)


class Plan9CoordinatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.run300 = run_campaign_range(300, 301)

    def test_manifest_and_frozen_h6_configuration_are_replayable(self):
        manifest = current_manifest()
        self.assertEqual(Plan9Manifest.from_data(manifest.to_data()), manifest)
        self.assertEqual(
            manifest.manifest_id,
            "b0eeac0c02905945f3f388eb24bf07e8ca2616e65210f4d16ec4b804585d3b5d",
        )
        self.assertEqual(len(ORDERING_SHA256), 64)
        self.assertEqual(len(CONFIGURATION_SHA256), 64)

    def test_complete_real_integration_root_persists_exact_zero(self):
        run = self.run300
        self.assertTrue(run.complete)
        self.assertEqual(run.total_cores, 31_474_080)
        self.assertEqual(run.permanently_pruned_cores, run.total_cores)
        self.assertEqual(run.evaluated_cores, 0)
        self.assertEqual(run.residual_gate_cores, 0)
        self.assertEqual(run.support_words, 0)
        self.assertEqual(run.rows_sha256,
                         "2d3381fea1e3c0cda46729dea62aa400c7cb4a60b84a7a690a5fe6ad5f773c2c")
        self.assertEqual(len(run.work_unit_ids), 1)
        self.assertEqual(len(run.result_ids), 1)

    def test_result_cannot_be_attached_to_another_root_work_unit(self):
        root300 = anchored_roots()[300]
        problem300 = problem_from_root(root300)
        solved300 = solve_shard(problem300, make_shard(problem300), max_cores=0)
        root0_problem = problem_from_root(anchored_roots()[0])
        root0_work = _work_unit(
            current_manifest(), 0, transversal_count(root0_problem),
            root0_problem.problem_sha256,
        )
        with self.assertRaises(Plan9CoordinatorError):
            _record_result(root0_work, solved300)

    def test_capped_frontier_retains_digest_and_replays(self):
        root = anchored_roots()[300]
        problem = problem_from_root(root)
        result = solve_shard(
            problem, make_shard(problem), max_transitions=0,
            reference_first_hit=True,
        )
        self.assertFalse(result.completed)
        work = _work_unit(
            current_manifest(), 300, result.total_core_count,
            problem.problem_sha256,
        )
        persisted = _record_result(work, result)
        self.assertIsNotNone(persisted.frontier)
        self.assertEqual(persisted.frontier.segment_sha256,
                         result.segment_sha256)
        self.assertTrue(replay_persisted_frontier(
            work, persisted.frontier, problem
        ))
        forged = replace(
            persisted.frontier,
            segment_sha256="0" * 64,
        )
        with self.assertRaises((Plan9CoordinatorError, ValueError)):
            replay_persisted_frontier(work, forged, problem)

    def test_shard_decoder_and_adjacent_combiner_bind_literal_records(self):
        wire300 = campaign_shard_data(self.run300)
        decoded300 = decode_campaign_shard(copy.deepcopy(wire300))
        self.assertEqual(decoded300.rows, self.run300.rows)
        self.assertEqual(decoded300.coverage_entries,
                         self.run300.coverage_entries)

        run301 = run_campaign_range(301, 302)
        decoded301 = decode_campaign_shard(campaign_shard_data(run301))
        combined = combine_campaign_runs((decoded300, decoded301))
        self.assertEqual((combined.start, combined.stop), (300, 302))
        self.assertEqual(len(combined.coverage_entries), 2)

        forged = copy.deepcopy(wire300)
        forged["rows"][0][7] = 1
        with self.assertRaises(Plan9CoordinatorError):
            decode_campaign_shard(forged)
        with self.assertRaises(Plan9CoordinatorError):
            combine_campaign_runs((decoded301, decoded300))
        with self.assertRaises(Plan9CoordinatorError):
            combine_campaign_runs((decoded300, decoded300))
        with self.assertRaises(Plan9CoordinatorError):
            _steering_from_run(decoded300)

    def test_coefficient_controls_keep_three_valued_contract(self):
        report = coefficient_report()
        self.assertEqual(report["real_j1m6_attempt_count"], 0)
        self.assertEqual(report["normalized_ratio_dimensions"], {
            "122": 2, "212": 2, "221": 2, "222": 3,
        })
        self.assertEqual(report["affine_separator_control"]["outcome"],
                         "negative")
        self.assertEqual(report["finite_sign_control"]["outcome"], "unknown")
        self.assertEqual(report["bounded_rational_control"]["outcome"],
                         "unknown")
        self.assertEqual(
            report["nonlinear_dirty_positive_control"]["equations_verified"],
            729,
        )

    def test_projected_atlas_smoke_does_not_claim_a_molecule(self):
        report = atlas_report(exact_root_scan=False)
        self.assertFalse(report["exact_residual_scan"])
        self.assertEqual(report["support_templates"], [])
        self.assertEqual(report["algorithmic_templates"], [])
        self.assertFalse(report["molecule_claimed"])
        self.assertEqual(report["anchor_support_stabilizer_order"], 12)
        self.assertEqual(report["exact_signed_anchor_stabilizer_order"], 6)

    def test_status_is_the_documented_campaign_not_an_inferred_widening(self):
        status = status_report()
        self.assertEqual(status["active_h"], 6)
        self.assertFalse(status["higher_h_started"])
        self.assertEqual(status["status"], "complete")
        self.assertEqual(status["root_count"], 7_633)
        self.assertEqual(status["support_word_count"], 0)
        self.assertEqual(status["status"], DOCUMENTED_CAMPAIGN["status"])


if __name__ == "__main__":
    unittest.main()
