import tempfile
import unittest
from u3_plan14_corpus import (
    Plan14CorpusError, _corner_teacher_rows, corpus_teacher_report,
)
from plan6_fixtures import block26_u3_fixture


class Plan14CorpusTests(unittest.TestCase):
    def test_no_cache_is_explicitly_non_scientific(self):
        report = corpus_teacher_report()
        self.assertEqual(report["corpus_status"], "prerequisite_missing")
        self.assertEqual(report["scientific_teacher_count"], 0)
        self.assertFalse(report["network_accessed"])
        self.assertFalse(report["partial_claims_emitted"])

    def test_require_complete_rejects_missing_cache(self):
        with self.assertRaises(Plan14CorpusError):
            corpus_teacher_report(require_complete_corpus=True)
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(Plan14CorpusError):
                corpus_teacher_report(
                    directory, require_complete_corpus=True,
                )

    def test_partial_external_directory_emits_no_partial_teachers(self):
        with tempfile.TemporaryDirectory() as directory:
            report = corpus_teacher_report(directory)
        self.assertEqual(report["corpus_status"], "prerequisite_missing")
        self.assertEqual(report["scientific_teacher_count"], 0)
        self.assertFalse(report["partial_claims_emitted"])

    def test_teacher_rows_retain_exact_restricted_factor_ranks(self):
        rows = _corner_teacher_rows(
            "synthetic-block-control", block26_u3_fixture().decomposition,
        )
        self.assertEqual(len(rows), 27)
        for row in rows:
            self.assertTrue(row["canonical_m2_target_verified"])
            for slot in row["slots"]:
                self.assertEqual(len(slot["restricted_factor_ranks"]), 3)
                self.assertTrue(all(rank in (0, 1, 2)
                                    for rank in slot["restricted_factor_ranks"]))


if __name__ == "__main__":
    unittest.main()
