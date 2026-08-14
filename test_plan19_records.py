#!/usr/bin/env python3
"""Focused strict-record tests for the Plan-19 demand fixture."""

from __future__ import annotations

from dataclasses import replace
from unittest import TestCase, main

from plan17_records import TermWitness
from plan19_fixture_data import fixture_data
from plan19_records import (
    EXPECTED_PLAN19_DEMAND_FIXTURE_SHA256, ExactTerminalMacro,
    Plan19DemandFixture, Plan19RecordError,
)


class Plan19RecordTests(TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.fixture = Plan19DemandFixture.from_data(fixture_data())

    def test_complete_fixture_round_trips_every_literal_record(self) -> None:
        fixture = self.fixture
        self.assertEqual(fixture.fixture_sha256,
                         EXPECTED_PLAN19_DEMAND_FIXTURE_SHA256)
        self.assertEqual((len(fixture.macros), len(fixture.cores),
                          len(fixture.cross_demands),
                          len(fixture.coupled_demands)),
                         (99, 72, 368, 288))
        rebuilt = Plan19DemandFixture.from_data(fixture.to_data())
        self.assertEqual(rebuilt, fixture)
        self.assertIsNot(rebuilt.macros[0], fixture.macros[0])

    def test_macros_are_literal_equalities_not_route_authorities(self) -> None:
        for macro in self.fixture.macros:
            self.assertEqual(macro.construction_mode,
                             "direct_coordinate_macro")
            self.assertEqual(macro.cost, len(macro.endpoint_terms))
            self.assertTrue(macro.historical_route_ids)
        macro = self.fixture.macros[0]
        annotation = "0" * 64
        mutated = replace(
            macro,
            historical_route_ids=tuple(sorted(set(
                macro.historical_route_ids + (annotation,)
            ))),
        )
        self.assertEqual(mutated.equality_sha256, macro.equality_sha256)
        self.assertEqual(mutated.endpoint_terms, macro.endpoint_terms)

    def test_mutating_literal_endpoint_sign_is_rejected(self) -> None:
        macro = self.fixture.macros[0]
        term = macro.endpoint_terms[0]
        factors = (
            tuple(-value for value in term.factors[0]),
            term.factors[1], term.factors[2],
        )
        with self.assertRaises(Exception):
            forged = TermWitness(
                term.column, term.entries, factors, term.spatial_class,
                term.profile, term.flexible, term.term_sha256,
            )
            replace(macro, endpoint_terms=(forged,) + macro.endpoint_terms[1:])

    def test_cross_state_or_owner_mutation_breaks_demand_identity(self) -> None:
        demand = self.fixture.cross_demands[0]
        with self.assertRaisesRegex(Plan19RecordError, "stale"):
            replace(demand, source_state_sha256="0" * 64)
        key, owners = demand.owner_assignment[0]
        with self.assertRaisesRegex(Plan19RecordError, "owners|stale"):
            replace(demand, owner_assignment=((key, owners + owners),)
                    + demand.owner_assignment[1:])

    def test_coupled_weight_and_state_bindings_are_strict(self) -> None:
        demand = self.fixture.coupled_demands[0]
        with self.assertRaisesRegex(Plan19RecordError, "malformed|stale"):
            replace(demand, result_weight=29)
        with self.assertRaisesRegex(Plan19RecordError, "stale"):
            replace(demand, result_state_sha256="f" * 64)

    def test_serialized_boolean_cannot_coerce_to_integer(self) -> None:
        data = self.fixture.to_data()
        data["schema_version"] = True
        with self.assertRaisesRegex(Plan19RecordError, "integer"):
            Plan19DemandFixture.from_data(data)


if __name__ == "__main__":
    main()
