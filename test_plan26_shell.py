#!/usr/bin/env python3
"""Focused regressions for Plan 26's literal minimum-shell census."""

from __future__ import annotations

import unittest
from types import SimpleNamespace

from exact_linalg import Z
from plan22_records import SourceOwnerBinding
from plan26_records import LiteralShellCursor
from tensor_scheme import MatrixFormat, RankOneTerm
from u3_branch import stable_digest
from u3_plan18_cover import witness_from_rank_one
from u3_plan23_synthesis import affine_signing_classes
from u3_plan26_shell import Plan26ShellError, compile_literal_shell


CORNER_221 = ((0, 1), (0, 1), (0, 2))


def _witness(term: object):
    return witness_from_rank_one(
        term.column_index,
        RankOneTerm(MatrixFormat(3, 3, 3).tensor_space(Z), term.factors),
    )


class Plan26ShellTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        signing = affine_signing_classes(0, CORNER_221)[0]
        witnesses = tuple(_witness(row) for row in signing.terms)
        cls.target = witnesses[0]
        source = tuple(
            SourceOwnerBinding(row, (f"owner:{ordinal}",), "synthetic")
            for ordinal, row in enumerate(witnesses[1:])
        )
        cls.handoff = SimpleNamespace(
            minimum_overlap_word="221",
            supporting_corners=(CORNER_221,),
            target_witness=cls.target,
            cut_id=stable_digest("plan26-shell-cut"),
            handoff_id=stable_digest("plan26-shell-handoff"),
            source_owner_bindings=source,
        )
        cls.complete = compile_literal_shell(cls.handoff)

    def test_complete_221_schedule_and_literal_relations(self) -> None:
        result = self.complete
        self.assertTrue(result.complete)
        self.assertEqual(len(result.support_schedule), 3_000)
        self.assertEqual(len(result.incident_supports), 9)
        self.assertEqual(
            len(result.relations), result.total_relation_count,
        )
        self.assertGreater(len(result.relations), 0)
        self.assertEqual(
            sum(count for name, count in result.disposition_counts
                if name != "no_incidence"),
            len(result.relations),
        )
        self.assertEqual(dict(result.disposition_counts)["no_incidence"], 2_991)
        self.assertTrue(all(
            row.exact_zero and row.overlap_word == "221"
            and row.target_multiplicity == 1
            and row.orientation in {"toward_target", "away_from_target"}
            for row in result.relations
        ))
        self.assertTrue(result.exact_toward_target)
        self.assertTrue(all(
            self.target in row.produced_terms
            and row.endpoint_disposition == "exact_full_witness"
            for row in result.exact_toward_target
        ))

    def test_cursor_is_inclusive_and_resume_reconstructs_prefix(self) -> None:
        capped = compile_literal_shell(self.handoff, maximum_candidates=1)
        self.assertFalse(capped.complete)
        self.assertEqual(len(capped.relations), 1)
        cursor = capped.cursor
        assert cursor is not None
        self.assertEqual(cursor.next_ordinal, 1)
        resumed = compile_literal_shell(
            self.handoff, cursor=cursor, maximum_candidates=250_000,
        )
        self.assertEqual(resumed.result_id, self.complete.result_id)

        forged = LiteralShellCursor.create(
            domain_id=cursor.domain_id,
            schedule_id=cursor.schedule_id,
            next_ordinal=cursor.next_ordinal,
            next_relation_id=stable_digest("wrong-next"),
            processed_prefix_id=cursor.processed_prefix_id,
            maximum_candidates=cursor.maximum_candidates,
        )
        with self.assertRaisesRegex(Plan26ShellError, "resume cursor"):
            compile_literal_shell(
                self.handoff, cursor=forged,
                maximum_candidates=250_000,
            )

    def test_exact_source_matching_is_not_gauge_matching(self) -> None:
        from u3_plan26_shell import _exact_source_partition

        target = self.target
        factors = (
            tuple(-value for value in target.factors[0]),
            tuple(-value for value in target.factors[1]),
            target.factors[2],
        )
        gauge = witness_from_rank_one(
            target.column,
            RankOneTerm(MatrixFormat(3, 3, 3).tensor_space(Z), factors),
        )
        self.assertNotEqual(gauge, target)
        present, missing = _exact_source_partition((target,), (
            SourceOwnerBinding(gauge, ("gauge-owner",), "synthetic"),
        ))
        self.assertFalse(present)
        self.assertEqual(missing, (target,))


if __name__ == "__main__":
    unittest.main()
