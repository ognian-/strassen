"""Environment-A acceptance for Plan 17's independent checker."""

from __future__ import annotations

import unittest

from plan17_apoly_check import apoly_report, nx, sp


@unittest.skipIf(sp is None or nx is None, "requires the provisioned apoly env")
class Plan17ApolyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.report = apoly_report()

    def test_independent_algebra_orbits_and_composition(self) -> None:
        self.assertEqual(self.report["status"], "passed")
        self.assertEqual(self.report["replay"]["entry_count"], 5)
        self.assertEqual(self.report["replay"]["flip_count"], 2)
        self.assertEqual(self.report["third_arm"]["arm_count"], 12)
        self.assertEqual(self.report["third_arm"]["novel_arm_count"], 7)
        self.assertEqual(self.report["orbit"]["root_stabilizer_order"], 6)
        self.assertEqual(self.report["composition"]["open_core_count"], 10_530)
        self.assertEqual(
            self.report["composition"][
                "private_support_word_exclusion_count"
            ], 10_530,
        )
        self.assertFalse(
            self.report["producer_report_dictionaries_imported"]
        )

    def test_shared_environment_remained_read_only(self) -> None:
        self.assertTrue(
            self.report["environment_comparison"]
            ["apoly_environment_unchanged"]
        )
        self.assertFalse(self.report["neighbor_repository_writes"])
        self.assertFalse(
            self.report["environment_install_or_upgrade_performed"]
        )


if __name__ == "__main__":
    unittest.main()
