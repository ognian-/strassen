#!/usr/bin/env python3
"""Focused regression checks for the frozen Plan-26/27 handoff."""

from __future__ import annotations

from dataclasses import replace
from hashlib import sha256
from types import SimpleNamespace
import unittest

from plan27_fixture_data import (
    EXPECTED_EXACT_DEMAND_COUNT,
    EXPECTED_FIRST_STAGE_SEAM_PAIR_COUNT,
    EXPECTED_FIRST_STAGE_VARIANT_COUNT,
    EXPECTED_INCIDENT_SUPPORTS_PER_CORNER,
    EXPECTED_SELECTOR_LIFT_COUNT,
    EXPECTED_SERVICE_COUNT,
    EXPECTED_SIGNED_RELATION_COUNT,
    EXPECTED_SUPPORT_SCHEDULE_COUNT,
    PLAN26_ANALYSIS_ID,
    PLAN26_CONNECTOR_ATLAS_ID,
    PLAN26_DECISION_ID,
    PLAN26_HANDOFF_ID,
    PLAN26_POPULATIONS,
    PLAN26_RECOMMENDATION,
    PLAN26_REPLAY_ATLAS_ID,
    PLAN26_SHELL_RESULT_ID,
    RAW_TWO_SERVICE_LOGICAL_ROWS,
    frozen_scope,
)
from plan27_records import Plan27RecordError
from u3_plan27_handoff import Plan27HandoffError, compile_plan27_handoff


def _id(label: object) -> str:
    return sha256(repr(label).encode()).hexdigest()


def _domain() -> tuple[object, object, object, object, object]:
    service_ids = tuple(sorted(
        _id(("service", index)) for index in range(EXPECTED_SERVICE_COUNT)
    ))
    services = tuple(SimpleNamespace(service_id=row) for row in service_ids)
    handoff = SimpleNamespace(
        handoff_id=PLAN26_HANDOFF_ID, services=services,
    )
    relation_ids = tuple(_id(("relation", index))
                         for index in range(EXPECTED_EXACT_DEMAND_COUNT))
    exact = tuple(SimpleNamespace(relation_id=row) for row in relation_ids)
    filler = tuple(SimpleNamespace(relation_id=_id(("filler", index)))
                   for index in range(
                       EXPECTED_SIGNED_RELATION_COUNT - len(exact)
                   ))
    shell = SimpleNamespace(
        result_id=PLAN26_SHELL_RESULT_ID, complete=True,
        support_schedule=tuple(range(EXPECTED_SUPPORT_SCHEDULE_COUNT)),
        relations=(*exact, *filler),
        exact_toward_target=exact,
        incident_supports=tuple(range(EXPECTED_INCIDENT_SUPPORTS_PER_CORNER)),
    )
    demands = tuple(SimpleNamespace(
        relation_id=relation_id, demand_id=_id(("demand", relation_id)),
    ) for relation_id in relation_ids)
    audits = []
    for index in range(EXPECTED_FIRST_STAGE_VARIANT_COUNT):
        base = index % EXPECTED_FIRST_STAGE_SEAM_PAIR_COUNT
        audits.append(SimpleNamespace(
            relation_id=relation_ids[base % len(relation_ids)],
            service_id=service_ids[base],
        ))
    connectors = SimpleNamespace(
        atlas_id=PLAN26_CONNECTOR_ATLAS_ID, demands=demands,
        service_ids=service_ids, service_count=EXPECTED_SERVICE_COUNT,
        logical_row_count=EXPECTED_EXACT_DEMAND_COUNT
        * (EXPECTED_SERVICE_COUNT + 1), complete=True,
        atomic_variant_audits=tuple(audits),
        atomic_seam_pair_count=EXPECTED_FIRST_STAGE_SEAM_PAIR_COUNT,
        atomic_viable_variant_count=0, joins=(),
    )
    replay = SimpleNamespace(
        atlas_id=PLAN26_REPLAY_ATLAS_ID, complete=True, replays=(),
    )
    residuals = tuple(SimpleNamespace(
        relation_id=relation_id,
        residual_id=_id(("residual", relation_id, index)),
    ) for relation_id in relation_ids for index in range(5))
    decision = SimpleNamespace(
        code="E", recommendation=PLAN26_RECOMMENDATION,
        complete=True, decision_id=PLAN26_DECISION_ID,
    )
    analysis = SimpleNamespace(
        analysis_id=PLAN26_ANALYSIS_ID, decision=decision,
        populations=PLAN26_POPULATIONS,
        frontiers_by_layer=(
            ("source_demand", residuals), ("materialization", ()),
            ("k4_readiness", ()), ("continuation", ()),
        ),
    )
    return handoff, shell, connectors, replay, analysis


class Plan27HandoffTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.domain = _domain()
        cls.handoff = compile_plan27_handoff(*cls.domain)

    def test_complete_decision_e_handoff_is_bound(self) -> None:
        row = self.handoff
        self.assertEqual(len(row.exact_relation_ids), 15)
        self.assertEqual(len(row.demand_ids), 15)
        self.assertEqual(len(row.selector_residual_ids), 75)
        self.assertEqual(len(row.service_ids), 37_030)
        self.assertEqual(row.first_stage_variant_count, 1_156)
        self.assertEqual(row.first_stage_seam_pair_count, 1_108)

    def test_raw_square_is_a_rejected_schedule_coordinate(self) -> None:
        scope = frozen_scope()
        self.assertEqual(
            scope["raw_pair_product_is_not_schedule"],
            RAW_TWO_SERVICE_LOGICAL_ROWS,
        )
        self.assertEqual(scope["supplier_budget"], 2)
        self.assertFalse(scope["new_provider_atom"])

    def test_partial_injected_campaign_is_rejected(self) -> None:
        with self.assertRaisesRegex(Plan27HandoffError, "all five"):
            compile_plan27_handoff(plan26_handoff=self.domain[0])

    def test_population_drift_is_rejected(self) -> None:
        bad = SimpleNamespace(**{
            **self.domain[4].__dict__,
            "populations": (("I", 9), ("E", 15), ("S", 1),
                            ("M", 0), ("K", 0), ("Z", 0)),
        })
        with self.assertRaisesRegex(Plan27HandoffError, "Decision-E"):
            compile_plan27_handoff(*self.domain[:4], bad)

    def test_inner_mutation_with_stale_id_fails_record(self) -> None:
        with self.assertRaisesRegex(Plan27RecordError, "frozen Plan-26"):
            replace(self.handoff, first_stage_variant_count=1_155)

    def test_fixture_dimensions_are_not_accidentally_tiny(self) -> None:
        self.assertEqual(EXPECTED_SELECTOR_LIFT_COUNT, 75)
        self.assertEqual(EXPECTED_SERVICE_COUNT, 37_030)


if __name__ == "__main__":
    unittest.main()
