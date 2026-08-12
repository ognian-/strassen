import json
import subprocess
import sys
import unittest
from unittest.mock import patch

from plan12_records import Plan12CampaignShard
from u3_plan12 import (
    atlas_report,
    campaign_summary_report,
    check_report,
    current_manifest,
    index_report,
    install_documented_campaign_loader,
    manifest_report,
    status_report,
    steering_report,
)
from u3_plan12_campaign import solve_representative_root


class Plan12CoordinatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.row300 = solve_representative_root(300)
        cls.root300_shard = Plan12CampaignShard(249, 250, (cls.row300,))

    def tearDown(self) -> None:
        install_documented_campaign_loader(None)

    def test_manifest_status_and_report_read_frozen_sidecar_without_producers(self):
        with patch("u3_plan12.run_leader_shard") as producer, patch(
            "u3_plan12.root_precursor_report"
        ) as distance_producer:
            manifest = manifest_report()
            status = status_report()
            report = steering_report()
            atlas = atlas_report()
            campaign = campaign_summary_report()
        producer.assert_not_called()
        distance_producer.assert_not_called()
        self.assertEqual(manifest["manifest_id"],
                         current_manifest().manifest_id)
        self.assertEqual(status["steering_decision"],
                         "plan13_repeated_port_h8")
        self.assertEqual(report["decision_count"], 1)
        self.assertEqual(report["decision"],
                         "plan13_repeated_port_h8")
        self.assertFalse(report["producer_started_by_report"])
        self.assertEqual(atlas["atlas"]["first_empty_level_after_nonempty"],
                         "precursor_incidence")
        self.assertTrue(campaign["scientific_miss_claimed"])
        self.assertEqual(campaign["campaign"]["global_precursor_exact_minimum"],
                         13)

    def test_documented_partial_hook_cannot_become_a_family_miss(self):
        install_documented_campaign_loader(lambda: self.root300_shard)
        campaign = campaign_summary_report()
        atlas = atlas_report()
        status = status_report()
        self.assertEqual(campaign["status"], "documented_frontier")
        # Complete means its selected [249,250) interval is complete; raw-root
        # family coverage remains false and controls terminal steering.
        self.assertFalse(campaign["campaign"]["coverage"]["complete"])
        self.assertEqual(campaign["decision"],
                         "continue_precursor_campaign")
        self.assertFalse(campaign["scientific_miss_claimed"])
        self.assertFalse(atlas["atlas_summary"]["coverage_complete"])
        self.assertEqual(status["steering_decision"],
                         "continue_precursor_campaign")
        self.assertFalse(status["campaign_complete"])
        self.assertEqual(status["status"],
                         "implementation_ready_campaign_pending")
        self.assertEqual(status["result"],
                         "no_scientific_family_result_yet")
        self.assertEqual(status["next_action"],
                         "run_and_install_complete_653_leader_campaign")

    def test_documented_loader_must_return_a_literal_typed_shard(self):
        install_documented_campaign_loader(lambda: {})  # type: ignore[arg-type]
        with self.assertRaisesRegex(ValueError, "untyped"):
            campaign_summary_report()

    def test_index_is_bounded_and_does_not_run_a_core_census(self):
        with patch("u3_plan12.root_precursor_report") as producer:
            report = index_report(300)
        producer.assert_not_called()
        self.assertEqual(report["root_ordinal"], 300)
        self.assertGreater(report["buffer_count"], 0)
        self.assertFalse(report["stable_dense_ids_serialized"])

    def test_bounded_check_replays_the_empty_root_and_theorem_table(self):
        report = check_report()
        self.assertEqual(report["status"], "passed")
        self.assertEqual(report["root300"]["retained_core_count"], 0)
        self.assertEqual(report["root300"]["radius11_enumerator"],
                         [0, 0, 0, 0, 0, 0])
        self.assertFalse(report["all_653_representatives_performed"])
        self.assertFalse(report["repeated_port_h8_started"])

    def test_cli_invalid_interval_has_nonzero_exit_and_no_traceback(self):
        process = subprocess.run(
            [sys.executable, "u3_plan12.py", "pilot",
             "--leader-start", "1", "--leader-stop", "1"],
            cwd=".", text=True, capture_output=True, check=False,
        )
        self.assertEqual(process.returncode, 2)
        self.assertIn("Plan-12 error", process.stderr)
        self.assertNotIn("Traceback", process.stderr)

    def test_cli_status_is_valid_json_and_successful(self):
        process = subprocess.run(
            [sys.executable, "u3_plan12.py", "status"],
            cwd=".", text=True, capture_output=True, check=False,
        )
        self.assertEqual(process.returncode, 0, process.stderr)
        payload = json.loads(process.stdout)
        self.assertFalse(payload["producer_started_by_status"])
        self.assertEqual(payload["steering_decision"],
                         "plan13_repeated_port_h8")


if __name__ == "__main__":
    unittest.main()
