"""Boundary and payload tests for Plan 25's immutable core records."""

from __future__ import annotations

from dataclasses import replace
import unittest

from plan25_records import Plan25RecordError, TransactionRoot
from u3_branch import stable_digest


def _id(label: str) -> str:
    return stable_digest({"plan25-record-test": label})


def _root(*, columns: tuple[int, ...]) -> TransactionRoot:
    return TransactionRoot.create(
        entrance_operation_id=_id("entrance"),
        expansion_operation_id=_id("expansion"),
        consumer_row_id=_id("consumer-row"),
        consumer_operation_id=_id("consumer-operation"),
        chart_row_id=_id("chart-row"),
        chart_operation_id=_id("chart-operation"),
        pair_id=_id("pair"), mode="atomic", native=True,
        interface_witness_ids=(_id("witness"),),
        interface_class_ids=(_id("class"),),
        interface_columns=columns,
    )


class Plan25RecordTests(unittest.TestCase):
    def test_transaction_root_accepts_complete_u3_dictionary_range(self) -> None:
        row = _root(columns=(0, 62_208, 91_124))
        self.assertEqual(row.interface_columns, (0, 62_208, 91_124))

    def test_transaction_root_rejects_column_past_dictionary(self) -> None:
        with self.assertRaises(Plan25RecordError):
            _root(columns=(91_125,))

    def test_payload_digest_cannot_be_reused_after_mutation(self) -> None:
        row = _root(columns=(91_124,))
        with self.assertRaises(Plan25RecordError):
            replace(row, interface_columns=(0,))


if __name__ == "__main__":
    unittest.main()
