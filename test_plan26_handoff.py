#!/usr/bin/env python3
"""Focused temporal/identity checks for the Plan-26 handoff record."""

from __future__ import annotations

import unittest
from types import SimpleNamespace

from exact_linalg import Z
from plan22_records import SourceOwnerBinding
from plan26_records import (
    GroundingHandoff, NativeContext, Plan26RecordError,
    canonical_witnesses,
)
from tensor_scheme import MatrixFormat, RankOneTerm
from u3_branch import stable_digest
from u3_plan18_cover import witness_from_rank_one
from u3_plan23_synthesis import affine_signing_classes


CORNER_221 = ((0, 1), (0, 1), (0, 2))


def _witness(term: object):
    return witness_from_rank_one(
        term.column_index,
        RankOneTerm(MatrixFormat(3, 3, 3).tensor_space(Z), term.factors),
    )


class Plan26HandoffRecordTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        signing = affine_signing_classes(0, CORNER_221)[0]
        terms = signing.terms
        if sum(row.presentation_sign == -1 for row in terms) != 2:
            terms = tuple(
                row.with_presentation_sign(-row.presentation_sign)
                for row in terms
            )
        required = canonical_witnesses(tuple(
            _witness(row) for row in terms if row.presentation_sign == -1
        ), allow_empty=False)
        produced = canonical_witnesses(tuple(
            _witness(row) for row in terms if row.presentation_sign == 1
        ), allow_empty=False)
        cls.target, cls.r2 = required
        cls.x = produced[0]
        gauge_factors = (
            tuple(-value for value in cls.target.factors[0]),
            tuple(-value for value in cls.target.factors[1]),
            cls.target.factors[2],
        )
        cls.q = witness_from_rank_one(
            cls.target.column,
            RankOneTerm(
                MatrixFormat(3, 3, 3).tensor_space(Z), gauge_factors,
            ),
        )
        assert cls.q != cls.target
        cls.collapsed = SimpleNamespace(
            operation_id=stable_digest("collapsed"),
            required_terms=required, produced_terms=produced,
        )
        cls.expanded = tuple(SimpleNamespace(
            operation_id=stable_digest(f"expanded:{index}"),
        ) for index in range(3))
        chart_rows = tuple(sorted((SimpleNamespace(
            operation_id=stable_digest(f"chart:{index}"),
            required_terms=(cls.x,), produced_terms=(cls.q,),
        ) for index in range(4)), key=lambda row: row.operation_id))
        cls.charts = chart_rows
        cls.repair = SimpleNamespace(
            operation_id=stable_digest("repair"),
            required_terms=(cls.q,), produced_terms=(cls.r2,),
        )
        roots = []
        for chart in chart_rows:
            for mode in ("R_then_X", "X_then_R", "atomic"):
                roots.append(SimpleNamespace(
                    root_id=stable_digest((chart.operation_id, mode, "root")),
                    chart_operation_id=chart.operation_id,
                    consumer_operation_id=stable_digest("consumer"),
                    pair_id=stable_digest((chart.operation_id, "pair")),
                    mode=mode,
                ))
        cls.contexts = tuple(sorted(
            (NativeContext.create(row) for row in roots),
            key=lambda row: row.context_id,
        ))

    def _create(self, **updates: object) -> GroundingHandoff:
        formal = SimpleNamespace(
            witness=self.target,
            formal_owner_id="formal-hole:synthetic",
            obligation_id=stable_digest("formal"),
        )
        cut = SimpleNamespace(missing_witness=self.target)
        service = SimpleNamespace(service_id=stable_digest("service"))
        values = dict(
            alias_atlas_id=stable_digest("alias"),
            ingress_foundation_id=stable_digest("ingress"),
            cut_id=stable_digest("cut"), target_witness=self.target,
            formal_obligation_id=formal.obligation_id,
            formal_owner_id=formal.formal_owner_id,
            minimum_overlap_word="221", supporting_corners=(CORNER_221,),
            source_owner_bindings=(SourceOwnerBinding(
                self.r2, ("protected-m",), "synthetic-source",
            ),),
            protected_m_witness=self.r2,
            protected_m_owner="protected-m",
            protected_source_occurrence_id=stable_digest("protected-source"),
            source_future_id=stable_digest("source-future"),
            source_state_id=stable_digest("source-state"),
            source_core_id="synthetic-core", source_lane="synthetic-lane",
            source_boundary_entries=(), source_goal_pairs=(),
            source_peak_weight=1,
            plan25_formal_control_ids=(),
            plan25_control_operation_ids=(),
            plan25_control_prefix_ids=(),
            plan25_reclassification_root_ids=(),
            collapsed_operation_id=self.collapsed.operation_id,
            expanded_operation_ids=tuple(
                row.operation_id for row in self.expanded
            ),
            chart_operation_ids=tuple(
                row.operation_id for row in self.charts
            ),
            repair_operation_id=self.repair.operation_id,
            contexts=self.contexts,
            service_ids=(service.service_id,),
            repair_input_witness=self.q,
            cut=cut, formal_obligation=formal,
            source_state=SimpleNamespace(),
            collapsed_operation=self.collapsed,
            expanded_operations=self.expanded,
            chart_operations=self.charts,
            repair_operation=self.repair,
            services=(service,), chart_operands=self.charts,
            owner_no_go=SimpleNamespace(
                singleton_restoration_impossible=True,
            ),
            protected_source_occurrence=SimpleNamespace(
                occurrence_id=stable_digest("protected-source"),
                witness=self.r2, owners=("protected-m",),
            ),
            plan25_formal_controls=(), plan25_control_operations=(),
            plan25_control_prefixes=(),
            plan25_reclassification_roots=(),
        )
        values.update(updates)
        return GroundingHandoff.create(**values)

    def test_target_and_future_repair_input_remain_distinct(self) -> None:
        row = self._create()
        self.assertEqual(row.target_witness.column, row.repair_input_witness.column)
        self.assertNotEqual(row.target_witness, row.repair_input_witness)
        self.assertEqual(len(row.contexts), 12)
        self.assertEqual(len(row.chart_operation_ids), 4)

    def test_repair_input_cannot_be_the_formal_target(self) -> None:
        with self.assertRaisesRegex(Plan26RecordError, "temporal fact"):
            self._create(repair_input_witness=self.target)


if __name__ == "__main__":
    unittest.main()
