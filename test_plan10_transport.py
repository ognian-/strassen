import os
import unittest

from u3_plan10_transport import (
    EXPECTED_ORBIT_COUNT,
    EXPECTED_ORBIT_SIZE_HISTOGRAM,
    anchor_root_transports,
    root_transport_report,
    verify_root_transport,
)


class Plan10RootTransportTests(unittest.TestCase):
    def test_all_raw_roots_have_one_exact_anchor_stabilizer_arrow(self):
        transports = anchor_root_transports()
        report = root_transport_report()
        self.assertEqual(len(transports), 7_633)
        self.assertEqual(report["root_count"], 7_633)
        self.assertEqual(report["orbit_count"], EXPECTED_ORBIT_COUNT)
        self.assertEqual(report["orbit_size_histogram"],
                         EXPECTED_ORBIT_SIZE_HISTOGRAM)
        self.assertFalse(report["partial_core_intervals_transportable"])
        self.assertTrue(report["complete_root_results_transportable"])
        self.assertEqual(len(report["transport_sha256"]), 64)

    def test_literal_completion_dictionaries_are_equivariant_on_controls(self):
        transports = anchor_root_transports()
        for ordinal in (0, 1, 12, 300, 4_000, 7_632):
            self.assertTrue(verify_root_transport(transports[ordinal], deep=True))

    @unittest.skipUnless(os.environ.get("PLAN10_EXTENDED") == "1",
                         "set PLAN10_EXTENDED=1 for every deep root transport")
    def test_extended_all_root_literal_transport(self):
        for transport in anchor_root_transports():
            self.assertTrue(verify_root_transport(transport, deep=True))


if __name__ == "__main__":
    unittest.main()
