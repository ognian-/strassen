import json
from pathlib import Path
import subprocess
import sys
import unittest

from u3_plan15 import (
    check_report,
    manifest_report,
    status_report,
    steering_report,
)


class Plan15CoordinatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = steering_report()

    def test_manifest_is_side_effect_free_and_bounded(self):
        manifest = manifest_report()
        self.assertFalse(manifest["producer_started"])
        self.assertEqual(manifest["caps"]["ambiguity_feedback_rounds"], 1)
        self.assertEqual(manifest["caps"]["chart_keys_per_direction"], 100_000)
        self.assertEqual(manifest["caps"]["chart_keys_across_all_layers"],
                         200_000)
        self.assertEqual(manifest["caps"]["junction_transport_components"], 1)
        self.assertFalse(manifest["apoly"]["neighbor_writes_allowed"])

    def test_fresh_status_does_not_start_the_campaign(self):
        completed = subprocess.run(
            [sys.executable, "-B", "u3_plan15.py", "status"],
            cwd=Path(__file__).resolve().parent,
            check=True, capture_output=True, text=True,
        )
        status = json.loads(completed.stdout)
        self.assertEqual(status["status"], "producer_not_started")
        self.assertFalse(status["producer_started_by_status"])

    def test_terminal_decision_preserves_unknown_chart_scope(self):
        report = self.report
        self.assertEqual(
            report["decision"],
            "plan16_resume_demand_indexed_frontier_and_measure_separator_width",
        )
        self.assertEqual(report["charts"]["status"], "unknown_frontier")
        self.assertEqual(
            report["charts"]["shared_finite_budgets"][
                "generated_total_joins_and_meet_checks"
            ], 698_734,
        )
        self.assertEqual(
            report["ambiguities"]["demand_feedback_application_checks"],
            301_266,
        )
        self.assertEqual(
            report["charts"]["shared_finite_budgets"][
                "generated_total_joins_and_meet_checks"
            ] + report["ambiguities"]["feedback_application_checks"],
            1_000_000,
        )
        self.assertFalse(report["chart_mediated_absence_claimed"])
        self.assertFalse(report["rank23_algorithm_claimed"])
        self.assertEqual(report["decision_count"], 1)

    def test_status_and_check_bind_the_full_report(self):
        status = status_report()
        check = check_report()
        self.assertEqual(status["report_sha256"], self.report["report_sha256"])
        self.assertFalse(status["producer_started_by_status"])
        self.assertEqual(check["report_sha256"], self.report["report_sha256"])
        self.assertEqual(check["status"], "passed")
        self.assertEqual(check["frontier_count"], 5)
        self.assertFalse(check["chart_mediated_absence_claimed"])

    def test_measured_discoveries_reach_steering(self):
        learned = self.report["learned"]
        self.assertTrue(learned["signing_section_repaired"])
        self.assertTrue(learned["direct_weight3_entry_absent"])
        self.assertTrue(learned["abstract_term_reachability_nonempty"])
        self.assertEqual(learned["ambiguity_relations_discovered"], 6_810)
        self.assertEqual(learned["ambiguity_feedback_reached_demand_count"], 0)
        self.assertTrue(learned["ambiguity_feedback_well_founded"])
        self.assertFalse(learned["ambiguity_feedback_completed"])


if __name__ == "__main__":
    unittest.main()
