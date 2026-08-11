import json
import unittest

from u3_plan8 import (
    check_all,
    flexible_control_report,
    status_report,
    steering_report,
)


class Plan8CampaignTests(unittest.TestCase):
    def test_flexible_control_is_a_positive_dirty_regression(self) -> None:
        report = flexible_control_report()
        self.assertEqual(report["candidate_gate_status"],
                         "verified_dirty_flexible_realization")
        self.assertEqual(report["equations_verified"], 729)
        self.assertTrue(report["nonlinear_control_delegated"])
        self.assertEqual(report["nonlinear_dirty_gate_status"], "export_only")
        self.assertEqual(
            report["nonlinear_dirty_rational_liftability"], "unknown"
        )

    def test_steering_selects_the_smallest_real_widening(self) -> None:
        report = steering_report()
        steering = report["steering"]
        self.assertEqual(steering["root_count"], 7633)
        self.assertEqual(steering["completed_root_count"], 7633)
        self.assertEqual(steering["solution_root_count"], 0)
        self.assertEqual(
            steering["decision"],
            "next_plan_nonlinear_margin_boundary_completion",
        )
        phases = steering["evidence"]["phase_status"]
        self.assertEqual(phases["phase_2_all_root_boundary_census"],
                         "complete_exact_family_miss")
        self.assertEqual(phases["phase_4_pilots"],
                         "not_scientifically_applicable_after_exact_miss")
        json.dumps(report, sort_keys=True)

    def test_compact_status_and_all_checks(self) -> None:
        status = status_report()
        self.assertEqual(status["status"], "complete")
        self.assertEqual(status["result"], "strict_J0_family_exactly_empty")
        all_checks = check_all()
        self.assertEqual(all_checks["compile"]["roots"]["raw_root_count"], 7633)


if __name__ == "__main__":
    unittest.main()
