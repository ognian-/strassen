"""Focused strict-record tests for Plan 16's continuation boundary."""

from __future__ import annotations

from dataclasses import replace
import unittest

from plan16_records import (
    FeedbackCheckpoint,
    LEGACY_FEEDBACK_NEXT_PRODUCTION_ID,
    LEGACY_FEEDBACK_NEXT_STATE_ID,
    LEGACY_FEEDBACK_PROCESSED_PAIRS,
    LegacyDemandHit,
    LogicalFeedbackLedger,
    Plan16RecordError,
    ResumeBoundaryControl,
    TransitionCursor,
)


class Plan16RecordTests(unittest.TestCase):
    def _checkpoint(self) -> FeedbackCheckpoint:
        return FeedbackCheckpoint(
            "plan15_state_then_demand_feedback_production_v1",
            "inclusive_first_unvisited_zero_based",
            "0" * 64, "1" * 64, "2" * 64, "3" * 64,
            "4" * 64, "5" * 64, "6" * 64,
            LEGACY_FEEDBACK_PROCESSED_PAIRS,
            LEGACY_FEEDBACK_PROCESSED_PAIRS,
            LEGACY_FEEDBACK_NEXT_STATE_ID,
            LEGACY_FEEDBACK_NEXT_PRODUCTION_ID,
        )

    def test_published_checkpoint_is_inclusive_and_zero_based(self) -> None:
        row = self._checkpoint()
        self.assertEqual(row.processed_logical_pair_count, row.next_ordinal)
        self.assertEqual(row.next_ordinal, 301_266)
        self.assertEqual(row.convention,
                         "inclusive_first_unvisited_zero_based")

    def test_cursor_off_by_one_reaches_record_gate(self) -> None:
        with self.assertRaisesRegex(Plan16RecordError, "off by one"):
            replace(self._checkpoint(), next_ordinal=301_267)

    def test_reordered_feedback_production_reaches_record_gate(self) -> None:
        with self.assertRaisesRegex(Plan16RecordError, "published pair"):
            replace(self._checkpoint(), next_production_id="f" * 64)

    def test_transition_cursor_is_dense_first_unvisited(self) -> None:
        cursor = TransitionCursor(
            "inclusive_first_unvisited_zero_based", 7, 7,
            400_000, "0" * 64, "1" * 64,
        )
        self.assertEqual(cursor.next_transition_ordinal, 7)
        with self.assertRaisesRegex(Plan16RecordError, "dense"):
            replace(cursor, next_transition_ordinal=8)

    def test_boundary_control_is_exactly_one_separate_application(self) -> None:
        row = ResumeBoundaryControl(
            LEGACY_FEEDBACK_NEXT_STATE_ID,
            LEGACY_FEEDBACK_NEXT_PRODUCTION_ID,
            False, 1, None, "required_exact_source_absent", None, (),
        )
        self.assertEqual(row.application_count, 1)
        self.assertIsNone(row.dense_source_complete_ordinal)
        with self.assertRaisesRegex(Plan16RecordError, "malformed"):
            replace(row, application_count=2)
        with self.assertRaisesRegex(Plan16RecordError, "dense-agenda"):
            replace(row, source_complete=True)

    def test_logical_ledger_requires_both_guard_dispositions(self) -> None:
        absent = (
            LEGACY_FEEDBACK_PROCESSED_PAIRS,
            LEGACY_FEEDBACK_NEXT_STATE_ID,
            LEGACY_FEEDBACK_NEXT_PRODUCTION_ID,
        )
        complete = (
            LEGACY_FEEDBACK_PROCESSED_PAIRS + 1,
            "a" * 64,
            "b" * 64,
        )
        row = LogicalFeedbackLedger(
            LEGACY_FEEDBACK_PROCESSED_PAIRS + 2,
            LEGACY_FEEDBACK_PROCESSED_PAIRS,
            2, 1, 1,
            "0" * 64, "1" * 64, "2" * 64, "3" * 64,
            absent, absent, complete, complete,
            (absent + (False,), complete + (True,)),
        )
        self.assertEqual(row.first_source_complete_pair, complete)
        with self.assertRaisesRegex(Plan16RecordError, "omit"):
            replace(row, source_guard_probes=(absent + (False,),))

    def test_legacy_hit_binds_exact_signed_demands(self) -> None:
        hit = LegacyDemandHit(
            LEGACY_FEEDBACK_PROCESSED_PAIRS,
            "a" * 64, "b" * 64, "c" * 64,
            ((7, ((3, -1),)),),
        )
        self.assertEqual(hit.to_data()["demand_terms"], [
            [7, [[3, -1]]],
        ])
        with self.assertRaisesRegex(Plan16RecordError, "noncanonical"):
            replace(hit, demand_terms=hit.demand_terms * 2)


if __name__ == "__main__":
    unittest.main()
