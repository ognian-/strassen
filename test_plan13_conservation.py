from __future__ import annotations

from dataclasses import replace
import unittest

from u3_h8_projection import FLEXIBLE_FACTOR_H8
from u3_plan13_conservation import (
    PLAN13_PROJECTED_REPEATED_PORT_POPULATION,
    PLAN13_PROJECTED_WITH_FLEXIBLE_POPULATION,
    Plan13ConservationError,
    parity_h8_modes,
    parity_inventory_report,
    repeated_port_conservation_report,
)


class Plan13ConservationTests(unittest.TestCase):
    def test_parity_inventory_has_exactly_the_two_h8_modes(self) -> None:
        rows = parity_h8_modes()
        self.assertEqual(len(rows), 7)
        self.assertEqual(sum(row[0] == 2 for row in rows), 1)
        self.assertEqual(sum(row[0] == 0 for row in rows), 6)
        self.assertTrue(all(6 + z + 2 * sum(e) == 8 for z, e in rows))
        report = parity_inventory_report()
        self.assertEqual(report["mode_count"], 2)
        self.assertEqual(report["two_buffer_status"], "closed_by_plan12")
        self.assertEqual(report["active_mode"], "repeated_port")

    def test_full_plan10_projection_replays_all_named_marginals(self) -> None:
        report = repeated_port_conservation_report()
        self.assertEqual(
            report.projected_repeated_port_population,
            PLAN13_PROJECTED_REPEATED_PORT_POPULATION,
        )
        self.assertEqual(
            report.projected_with_flexible_population,
            PLAN13_PROJECTED_WITH_FLEXIBLE_POPULATION,
        )
        self.assertEqual(
            report.projected_with_flexible_population,
            report.projected_repeated_port_population * FLEXIBLE_FACTOR_H8,
        )
        self.assertEqual(len(report.repeated_port_by_nu222), 9)
        self.assertEqual(
            len(report.repeated_port_by_boundary_ordinal_and_nu222), 6,
        )
        self.assertEqual(len(report.triple_profile_compositions), 20)
        self.assertEqual(
            tuple(sum(row[i] for row in
                      report.repeated_port_by_boundary_ordinal_and_nu222)
                  for i in range(9)),
            report.repeated_port_by_nu222,
        )
        data = report.to_data()
        self.assertIsNone(data["support_count"])
        self.assertFalse(data["projection_is_support_evidence"])

    def test_projection_mutations_fail_the_strict_binding(self) -> None:
        report = repeated_port_conservation_report()
        broken = list(report.repeated_port_by_nu222)
        broken[0] += 1
        with self.assertRaises(Plan13ConservationError):
            replace(report, repeated_port_by_nu222=tuple(broken))
        with self.assertRaises(Plan13ConservationError):
            replace(report, root_rows_sha256="0" * 64)


if __name__ == "__main__":
    unittest.main()
