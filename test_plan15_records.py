"""Strict record and mutation tests for the Plan-15 signing layer."""

from __future__ import annotations

from dataclasses import replace
import unittest

from plan14_records import add_sparse, negate_sparse
from plan15_records import Plan15RecordError, relation_key
from u3_plan14_atoms import ExactPresentationTerm, Plan14AtomError
from u3_plan15_signing import compile_signing_overlay, compile_targeted_signings


def _flip_first_term(terms):
    first = terms[0].with_presentation_sign(-terms[0].presentation_sign)
    return (first,) + terms[1:]


def _mutate_sparse(entries):
    cell, coefficient = entries[0]
    changed = (cell, coefficient + (1 if coefficient > 0 else -1))
    return (changed,) + entries[1:]


class Plan15RecordTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.overlay = compile_signing_overlay()
        cls.census = compile_targeted_signings()

    def test_literal_relation_key_has_explicit_reversal_semantics(self) -> None:
        terms = self.overlay.embedded_lifts[0].terms
        reversed_terms = tuple(
            term.with_presentation_sign(-term.presentation_sign)
            for term in terms
        )
        self.assertNotEqual(relation_key(terms), relation_key(reversed_terms))
        self.assertEqual(
            relation_key(terms, modulo_reversal=True),
            relation_key(reversed_terms, modulo_reversal=True),
        )

    def test_materialized_local_classes_use_the_canonical_reversal(self) -> None:
        for row in self.overlay.local_classes:
            reversed_entries = tuple(sorted(
                negate_sparse(entries) for entries in row.relation_entries
            ))
            self.assertLessEqual(row.relation_entries, reversed_entries)
            self.assertFalse(add_sparse(*row.relation_entries))

    def test_action_and_local_class_scalar_mutations_are_rejected(self) -> None:
        provenance = self.overlay.embedded_lifts[0].provenances[0]
        with self.assertRaisesRegex(Plan15RecordError, "group index"):
            replace(provenance, group_index=6)

        local_class = self.overlay.local_classes[0]
        with self.assertRaisesRegex(Plan15RecordError, "shape changed"):
            replace(local_class, sign_rank=6)
        with self.assertRaisesRegex(Plan15RecordError, "does not bind"):
            replace(local_class, class_id="0" * 64)

    def test_embedded_lift_rejects_relation_and_support_mutations(self) -> None:
        lift = self.overlay.embedded_lifts[0]
        with self.assertRaisesRegex(Plan15RecordError, "does not sum to zero"):
            replace(lift, terms=_flip_first_term(lift.terms))
        with self.assertRaisesRegex(Plan15RecordError, "support and terms disagree"):
            replace(lift, support_columns=(0, 1, 2))
        with self.assertRaisesRegex(Plan15RecordError, "does not bind"):
            replace(lift, lift_id="0" * 64)
        with self.assertRaisesRegex(Plan15RecordError, "does not bind"):
            replace(
                lift,
                source_corner=((0, 2), (0, 1), (0, 1)),
            )

    def test_factor_vector_sign_mutation_is_replayed_not_trusted(self) -> None:
        term = next(
            value for lift in self.overlay.embedded_lifts
            for value in lift.terms
            if any(sum(entry != 0 for entry in factor) >= 2
                   for factor in value.factors)
        )
        factors = [list(factor) for factor in term.factors]
        factor_index = next(
            index for index, factor in enumerate(factors)
            if sum(entry != 0 for entry in factor) >= 2
        )
        positions = [index for index, entry in enumerate(factors[factor_index])
                     if entry]
        factors[factor_index][positions[1]] *= -1
        with self.assertRaisesRegex(
            Plan14AtomError, "factors do not expand|exact tensor",
        ):
            ExactPresentationTerm(
                term.presentation_sign, term.column_index,
                tuple(tuple(factor) for factor in factors),
                term.unsigned_entries,
            )

    def test_transport_rejects_boundary_and_endpoint_mutations(self) -> None:
        transport = self.overlay.transports[0]
        with self.assertRaisesRegex(Plan15RecordError, "open boundary"):
            replace(
                transport,
                boundary_entries=_mutate_sparse(transport.boundary_entries),
            )
        with self.assertRaisesRegex(Plan15RecordError, "endpoint is absent"):
            replace(transport, junction_source_entries=((728, 37),))
        with self.assertRaisesRegex(Plan15RecordError, "does not bind"):
            replace(transport, transport_id="0" * 64)

    def test_targeted_records_reject_relation_and_incidence_mutations(self) -> None:
        relation = self.census.relations[0]
        with self.assertRaisesRegex(Plan15RecordError, "no canonical demanded"):
            replace(relation, demanded_support_columns=())
        with self.assertRaisesRegex(Plan15RecordError, "does not sum to zero"):
            replace(relation, terms=_flip_first_term(relation.terms))

        incidence = self.census.incidences[0]
        with self.assertRaisesRegex(Plan15RecordError, "orientation is invalid"):
            replace(incidence, relation_orientation=0)
        with self.assertRaisesRegex(Plan15RecordError, "not a zero relation"):
            replace(incidence, terms=_flip_first_term(incidence.terms))
        with self.assertRaisesRegex(Plan15RecordError, "classification is invalid"):
            replace(incidence, classification="support_only")
        with self.assertRaisesRegex(Plan15RecordError, "does not bind"):
            replace(incidence, incidence_id="0" * 64)
        with self.assertRaisesRegex(Plan15RecordError, "does not bind"):
            replace(incidence, relation_id="0" * 64)
        with self.assertRaisesRegex(Plan15RecordError, "does not bind"):
            replace(
                incidence,
                relation_orientation=-incidence.relation_orientation,
            )
        with self.assertRaisesRegex(Plan15RecordError, "demanded column is absent"):
            replace(incidence, demanded_column=91_124)
        with self.assertRaisesRegex(Plan15RecordError,
                                    "demanded-support binding"):
            replace(incidence, demanded_support_columns=())


if __name__ == "__main__":
    unittest.main()
