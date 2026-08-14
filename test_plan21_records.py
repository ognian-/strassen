#!/usr/bin/env python3
"""Focused hostile tests for strict Plan-21 records."""

from dataclasses import replace
import unittest

from exact_linalg import Z
from plan14_records import flatten_tensor_entries
from plan21_records import (
    AbstractConstructorItem, ConstructorCursor, ExternalNormalForm,
    Plan21RecordError, WitnessOperand,
)
from tensor_scheme import MatrixFormat, RankOneTerm
from u3_branch import stable_digest


def _operand(column: int, first: tuple[int, ...]) -> WitnessOperand:
    e0 = (1, 0, 0, 0, 0, 0, 0, 0, 0)
    factors = (first, e0, e0)
    entries = flatten_tensor_entries(RankOneTerm(
        MatrixFormat(3, 3, 3).tensor_space(Z), factors,
    ).expand())
    return WitnessOperand.create((column, entries), factors)


class Plan21RecordTests(unittest.TestCase):
    def setUp(self) -> None:
        e0 = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        e1 = (0, 1, 0, 0, 0, 0, 0, 0, 0)
        both = (1, 1, 0, 0, 0, 0, 0, 0, 0)
        self.whole = _operand(2, both)
        self.left = _operand(0, e0)
        self.right = _operand(1, e1)
        self.leaves = tuple(sorted((
            (stable_digest({"leaf": 0}), -1),
            (stable_digest({"leaf": 1}), 1),
        )))

    def test_factor_gauge_is_resolved_not_duplicated(self) -> None:
        factors = self.left.factors
        gauged = (
            tuple(-value for value in factors[0]),
            tuple(-value for value in factors[1]), factors[2],
        )
        self.assertEqual(
            WitnessOperand.create(self.left.term_key, gauged), self.left,
        )

    def test_external_normal_form_replays_and_rejects_empty_side(self) -> None:
        normal = ExternalNormalForm.create(
            (), (self.whole,), tuple(sorted((self.left, self.right),
                                            key=lambda row: row.term_key)),
            self.leaves,
        )
        self.assertFalse(normal.identity)
        with self.assertRaises(Plan21RecordError):
            ExternalNormalForm.create((), (self.whole,), (), self.leaves)

    def test_fourth_leaf_and_third_zero_step_are_rejected(self) -> None:
        normal = ExternalNormalForm.create(
            (), (self.whole,), tuple(sorted((self.left, self.right),
                                            key=lambda row: row.term_key)),
            self.leaves,
        )
        ids = tuple(stable_digest({"zero": value}) for value in range(3))
        with self.assertRaises(Plan21RecordError):
            replace(normal, zero_step_ids=ids)
        with self.assertRaises(Plan21RecordError):
            replace(normal, leaf_orientations=tuple(
                (stable_digest({"leaf": value}), 1) for value in range(4)
            ))

    def test_cursor_binds_first_unvisited_payload(self) -> None:
        identifier = stable_digest({"source": 1})
        next_id = stable_digest({"next": 1})
        digest = stable_digest({"empty": 1})
        cursor = ConstructorCursor.create(
            identifier, next_id, ("substitute", 1), 0, digest,
            1, digest, 0, digest, 0, 100, 50, 25_000, 2,
            "maximum_proposals",
        )
        with self.assertRaises(Plan21RecordError):
            replace(cursor, next_proposal_payload=("substitute", 2))


if __name__ == "__main__":
    unittest.main()
