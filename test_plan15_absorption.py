import unittest

from plan6_fixtures import block26_u3_fixture
from u3_plan15_absorption import (
    FixedSupportClosureRequest,
    Plan15AbsorptionError,
    absorption_campaign,
    attempt_fixed_support_closure,
    empty_absorption_control,
)


class Plan15AbsorptionTests(unittest.TestCase):
    def test_empty_stream_is_not_a_negative(self):
        report = empty_absorption_control()
        self.assertEqual(report["status"], "complete_no_typed_cores")
        self.assertFalse(report["absence_claimed_when_no_typed_core_supplied"])

    def test_literal_block_cost_is_derived_not_assumed_rank23(self):
        fixture = block26_u3_fixture()
        request = FixedSupportClosureRequest(
            "block26-control", 26, fixture.indices, fixture.indices,
            fixture.decomposition.terms, (), 0,
        )
        row = attempt_fixed_support_closure(request)
        self.assertEqual(row["status"], "exact_rational_closure")
        self.assertEqual(row["final_weight"], 26)
        self.assertEqual(row["net_deficit"], 0)
        self.assertFalse(row["rank23_presentation"])

    def test_false_deficit_is_rejected_at_record_boundary(self):
        fixture = block26_u3_fixture()
        with self.assertRaises(Plan15AbsorptionError):
            FixedSupportClosureRequest(
                "bad", 26, fixture.indices, fixture.indices,
                fixture.decomposition.terms, (), 3,
            )

    def test_zero_cap_preserves_first_frontier(self):
        fixture = block26_u3_fixture()
        request = FixedSupportClosureRequest(
            "block26-control", 26, fixture.indices, fixture.indices,
            fixture.decomposition.terms, (), 0,
        )
        report = absorption_campaign((request,), maximum_queries=0)
        self.assertEqual(report["status"], "unknown_query_cap")
        self.assertEqual(report["first_unvisited_candidate_id"], "block26-control")


if __name__ == "__main__":
    unittest.main()
