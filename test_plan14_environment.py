import unittest

from plan14_environment import compare_environment_snapshots


class Plan14EnvironmentTests(unittest.TestCase):
    def test_comparison_distinguishes_environment_from_concurrent_repo_state(self):
        before = {
            "status_sha256": "a", "tracked_diff_sha256": "b",
            "untracked_list_sha256": "c", "apoly_explicit_sha256": "d",
        }
        after = dict(before, status_sha256="x", untracked_list_sha256="y")
        report = compare_environment_snapshots(before, after)
        self.assertFalse(report["identical"])
        self.assertTrue(report["apoly_environment_unchanged"])
        self.assertTrue(report["neighbor_status_changed_concurrently"])
        self.assertFalse(report["causal_attribution_claimed"])


if __name__ == "__main__":
    unittest.main()
