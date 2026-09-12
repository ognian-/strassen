#!/usr/bin/env python3
"""Focused exact-witness and multiplicity tests for Plan 27 interfaces."""

from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace
import unittest

from exact_linalg import Z
from plan22_records import SourceOwnerBinding
from plan27_records import (
    DemandInterface,
    Plan27RecordError,
    SelectorStratumLift,
)
from tensor_scheme import MatrixFormat, RankOneTerm
from u3_branch import stable_digest
from u3_plan18_cover import witness_from_rank_one
from u3_plan23_synthesis import affine_signing_classes
from u3_plan27_interfaces import Plan27InterfaceError, compile_exact_postings


CORNER = ((0, 1), (0, 1), (0, 2))


def _witness(row: object):
    return witness_from_rank_one(
        row.column_index,
        RankOneTerm(MatrixFormat(3, 3, 3).tensor_space(Z), row.factors),
    )


class Plan27InterfaceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        terms = affine_signing_classes(0, CORNER)[0].terms
        if sum(row.presentation_sign == 1 for row in terms) != 1:
            terms = tuple(row.with_presentation_sign(-row.presentation_sign)
                          for row in terms)
        cls.required = tuple(sorted(
            (_witness(row) for row in terms if row.presentation_sign == -1),
            key=lambda row: (row.term_key, row.term_sha256),
        ))
        cls.produced = tuple(sorted(
            (_witness(row) for row in terms if row.presentation_sign == 1),
            key=lambda row: (row.term_key, row.term_sha256),
        ))
        cls.target = cls.produced[0]
        cls.operation = SimpleNamespace(
            operation_id=stable_digest("plan27-test-operation"),
            required_terms=(*cls.required, *cls.required),
            produced_terms=(*cls.produced, *cls.produced),
        )
        cls.service = SimpleNamespace(
            service_id=stable_digest("plan27-test-service"),
            operation=cls.operation,
        )

    def test_exact_postings_preserve_physical_multiplicity(self) -> None:
        postings = compile_exact_postings(
            (self.service,), (*self.required, *self.required),
        )
        first = self.required[0]
        required_ports = postings.required_for(first)
        produced_ports = postings.produced_for(self.target)
        self.assertEqual([row.port_ordinal for row in required_ports], [0, 1])
        self.assertTrue(all(row.side_multiplicity == 2
                            for row in required_ports))
        self.assertEqual(len(produced_ports), 2)
        self.assertEqual(
            postings.source_applicable_service_ids,
            (self.service.service_id,),
        )
        summary = postings.to_data()
        self.assertEqual(summary["source_applicable_service_count"], 1)
        self.assertEqual(summary["exact_side_signature_class_count"], 1)
        self.assertEqual(
            summary["exact_side_signature_multiplicity_histogram"],
            [[1, 1]],
        )
        with self.assertRaisesRegex(Plan27RecordError, "postings lost"):
            replace(postings, ports=postings.ports[:-1])

    def test_gauge_peer_does_not_enter_literal_posting(self) -> None:
        factors = (
            tuple(-value for value in self.target.factors[0]),
            tuple(-value for value in self.target.factors[1]),
            self.target.factors[2],
        )
        peer = witness_from_rank_one(
            self.target.column,
            RankOneTerm(MatrixFormat(3, 3, 3).tensor_space(Z), factors),
        )
        self.assertNotEqual(peer, self.target)
        postings = compile_exact_postings((self.service,), self.required)
        self.assertEqual(postings.produced_for(peer), ())
        self.assertTrue(postings.produced_for(self.target))

    def test_nonexact_service_is_rejected_before_indexing(self) -> None:
        broken = SimpleNamespace(
            service_id=stable_digest("broken-service"),
            operation=SimpleNamespace(
                operation_id=stable_digest("broken-operation"),
                required_terms=self.required,
                produced_terms=self.produced + (self.target,),
            ),
        )
        with self.assertRaisesRegex(Plan27InterfaceError, "729-cell"):
            compile_exact_postings((broken,), self.required)

    def test_selector_lift_binds_exact_service_population(self) -> None:
        services = tuple(sorted((stable_digest("s1"), stable_digest("s2"))))
        row = SelectorStratumLift.create(
            relation_id=stable_digest("relation"),
            demand_id=stable_digest("demand"),
            residual_id=stable_digest("residual"),
            scope="dynamic_service_class", first_failure="missing",
            logical_count=2, service_ids=services,
            service_selector=("explicit_service_ids", services),
            missing_companion_ids=(stable_digest("missing"),),
            cooutput_ids=(stable_digest("cooutput"),),
            residual=SimpleNamespace(),
        )
        self.assertEqual(row.logical_count, len(row.service_ids))
        with self.assertRaisesRegex(Plan27RecordError, "selector lift"):
            replace(row, logical_count=1)

    def test_demand_interface_keeps_target_and_five_selectors(self) -> None:
        relation = SimpleNamespace(
            relation_id=stable_digest("primary-relation"),
            required_terms=self.required, produced_terms=self.produced,
        )
        binding = SourceOwnerBinding(
            self.required[0], ("source:0",), "synthetic",
        )
        row = DemandInterface.create(
            relation_id=relation.relation_id,
            demand_id=stable_digest("primary-demand"), relation=relation,
            target_witness=self.target, r2_witness=self.required[1],
            required_terms=self.required, produced_terms=self.produced,
            source_bindings=(binding,),
            missing_companions=(self.required[1],), cooutputs=(),
            selector_lift_ids=tuple(sorted(
                stable_digest(("lift", index)) for index in range(5)
            )),
            protected_m_witness_id=stable_digest("protected-m"),
            protected_source_occurrence_id=stable_digest("protected-occ"),
            sealed_anchor_witness_ids=(), peak_ceiling=32,
        )
        self.assertIs(row.primary_relation, relation)
        self.assertEqual(row.missing_terms, (self.required[1],))
        self.assertEqual(row.target_witness, self.target)
        with self.assertRaisesRegex(Plan27RecordError, "demand interface"):
            replace(row, target_witness=self.required[0])


if __name__ == "__main__":
    unittest.main()
