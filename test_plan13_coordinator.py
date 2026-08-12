import json
import subprocess
import sys
import unittest
from unittest.mock import patch

from plan13_records import Plan13CampaignShard
from u3_plan13 import (
    atlas_report,
    campaign_summary_report,
    coefficients_report,
    current_manifest,
    index_report,
    install_documented_campaign_loader,
    install_documented_diagnostic_loader,
    manifest_report,
    status_report,
    steering_report,
)


class Plan13CoordinatorTests(unittest.TestCase):
    def tearDown(self) -> None:
        install_documented_campaign_loader(None)
        install_documented_diagnostic_loader(None)

    def test_read_only_surface_does_not_import_or_start_producers(self) -> None:
        with patch("u3_plan13._campaign_module") as campaign_producer, patch(
            "u3_plan13._engine_module"
        ) as engine_producer:
            manifest = manifest_report()
            campaign = campaign_summary_report()
            atlas = atlas_report()
            coefficients = coefficients_report()
            status = status_report()
            report = steering_report()
        campaign_producer.assert_not_called()
        engine_producer.assert_not_called()
        self.assertEqual(manifest["manifest_id"],
                         current_manifest().manifest_id)
        self.assertEqual(manifest["status"],
                         "frozen_configuration_and_documented_result")
        self.assertEqual(campaign["status"], "documented_complete")
        self.assertTrue(campaign["scientific_result_claimed"])
        self.assertTrue(campaign["family_exclusion_claimed"])
        self.assertTrue(atlas["scientific_result_claimed"])
        self.assertEqual(atlas["atlas"]["exact_support_minimum_distance"],
                         14)
        self.assertEqual(atlas["atlas"]["distance_histogram"][0],
                         [14, 636_104, 636_104])
        self.assertEqual(
            coefficients["status"],
            "no_support_words_reached_coefficient_boundary",
        )
        self.assertEqual(status["status"], "complete_repeated_port_scope")
        self.assertEqual(status["result"],
                         "see_evidence_bound_plan13_decision")
        self.assertEqual(status["steering_decision"],
                         "scope_bounded_junction_teacher")
        self.assertFalse(status["producer_started_by_status"])
        self.assertEqual(report["decision_count"], 1)
        self.assertFalse(report["producer_started_by_report"])

    def test_partial_literal_hook_cannot_become_a_family_result(self) -> None:
        partial = Plan13CampaignShard(0, 1, ())
        install_documented_campaign_loader(lambda: partial)
        campaign = campaign_summary_report()
        atlas = atlas_report()
        status = status_report()
        self.assertEqual(campaign["status"], "documented_frontier")
        self.assertFalse(campaign["campaign"]["coverage"]["complete"])
        self.assertFalse(atlas["atlas_summary"]["support_coverage_complete"])
        self.assertFalse(status["campaign_complete"])
        self.assertEqual(status["steering_decision"],
                         "continue_repeated_port_campaign")

    def test_loader_requires_a_strict_typed_literal_shard(self) -> None:
        install_documented_campaign_loader(lambda: {})  # type: ignore[arg-type]
        with self.assertRaisesRegex(ValueError, "untyped"):
            campaign_summary_report()

    def test_diagnostic_cannot_be_installed_without_support_binding(self) -> None:
        install_documented_diagnostic_loader(
            lambda: {}  # type: ignore[arg-type]
        )
        with self.assertRaisesRegex(ValueError, "untyped"):
            atlas_report()

    def test_index_compiles_only_one_bounded_catalog(self) -> None:
        with patch("u3_plan13._engine_module") as producer:
            report = index_report(300, 0)
        producer.assert_not_called()
        self.assertEqual(report["root_ordinal"], 300)
        self.assertEqual(report["port_index"], 0)
        self.assertGreater(report["option_count"], 0)
        self.assertFalse(report["dense_ids_serialized"])
        self.assertFalse(report["core_census_started"])

    def test_cli_invalid_interval_fails_cleanly_before_engine_import(self) -> None:
        process = subprocess.run(
            [sys.executable, "u3_plan13.py", "pilot",
             "--leader-start", "1", "--leader-stop", "1"],
            cwd=".", text=True, capture_output=True, check=False,
        )
        self.assertEqual(process.returncode, 2)
        self.assertIn("Plan-13 error", process.stderr)
        self.assertNotIn("Traceback", process.stderr)

    def test_cli_status_is_valid_json_and_read_only(self) -> None:
        process = subprocess.run(
            [sys.executable, "u3_plan13.py", "status"],
            cwd=".", text=True, capture_output=True, check=False,
        )
        self.assertEqual(process.returncode, 0, process.stderr)
        payload = json.loads(process.stdout)
        self.assertFalse(payload["producer_started_by_status"])
        self.assertEqual(payload["steering_decision"],
                         "scope_bounded_junction_teacher")


if __name__ == "__main__":
    unittest.main()
