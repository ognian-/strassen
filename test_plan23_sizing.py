"""Cheap two-weight sizing tests for the Plan-23 target shell."""

from __future__ import annotations

from types import SimpleNamespace
import unittest

from u3_anchor import BASE_CORNER
from u3_branch import stable_digest
from u3_moves import U2_WEIGHT3_COUNT, corner_embedding
from u3_plan23_synthesis import (
    _local_target_incidence_counts, _presentation_witness,
    affine_signing_classes, target_incidence_sizing,
)


class Plan23SizingTests(unittest.TestCase):
    def test_sizing_counts_both_weights_without_generating_weight_four(self) -> None:
        target = _presentation_witness(
            affine_signing_classes(0, BASE_CORNER)[0].terms[0]
        )
        cut = SimpleNamespace(
            cut_id=stable_digest("plan23-sizing-cut"),
            missing_witness=target, supporting_corners=(BASE_CORNER,),
        )
        row = target_incidence_sizing((cut,))
        self.assertFalse(row["generation_performed"])
        self.assertEqual(row["weight3_atom_count"], U2_WEIGHT3_COUNT)
        self.assertEqual(len(row["rows"]), 1)
        measured = row["rows"][0]
        local = corner_embedding(BASE_CORNER).index(target.column)
        weight3, weight4 = _local_target_incidence_counts()
        self.assertEqual(measured["local_column"], local)
        self.assertEqual(
            measured["weight3_support_incidence_count"], weight3[local],
        )
        self.assertEqual(
            measured["weight4_support_incidence_count"], weight4[local],
        )
        payload = {key: value for key, value in row.items()
                   if key != "sizing_sha256"}
        self.assertEqual(row["sizing_sha256"], stable_digest(payload))


if __name__ == "__main__":
    unittest.main()
