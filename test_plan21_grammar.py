#!/usr/bin/env python3
"""Focused exact tests for Plan 21's constructor and closure grammar."""

from __future__ import annotations

from dataclasses import replace
import unittest

from exact_linalg import Z
from plan14_records import add_sparse, negate_sparse
from tensor_scheme import MatrixFormat, RankOneTerm
from u3_plan18_cover import witness_from_rank_one
from u3_plan21_grammar import (
    Plan21GrammarError, compile_constructor_quotient,
    compile_named_bindings, compile_next_context_steering,
    compile_zero_closures, resolve_witness, witness_class,
)


class Plan21NamedGrammarTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.bindings = compile_named_bindings()
        cls.quotient = compile_constructor_quotient()

    def test_named_factor_line_and_source_owner_replay(self) -> None:
        binding = self.bindings
        self.assertEqual(
            add_sparse(binding.A.entries, binding.m.entries), binding.T.entries,
        )
        live = {row.term_key: row for row in binding.source_terms}
        owners = dict(binding.source_owners)
        self.assertEqual(live[binding.m.term_key], binding.m)
        self.assertEqual(owners[binding.m.term_key], ("seed:0:61933",))
        self.assertNotIn(binding.A.term_key, live)
        self.assertNotIn(binding.T.term_key, live)
        self.assertEqual(binding.target_transport.boundary_entries,
                         binding.boundary_entries)

    def test_factor_gauge_is_resolved_but_a_false_sign_is_rejected(self) -> None:
        A = self.bindings.A
        factors = (
            tuple(-value for value in A.factors[0]),
            tuple(-value for value in A.factors[1]),
            A.factors[2],
        )
        gauge_copy = witness_from_rank_one(
            A.column,
            RankOneTerm(MatrixFormat(3, 3, 3).tensor_space(Z), factors),
        )
        self.assertNotEqual(gauge_copy, A)
        self.assertEqual(witness_class(gauge_copy), witness_class(A))
        self.assertEqual(resolve_witness(gauge_copy, (A,)), A)

        bad_factors = (
            tuple(-value for value in A.factors[0]),
            A.factors[1], A.factors[2],
        )
        with self.assertRaises(ValueError):
            replace(A, factors=bad_factors)

    def test_full_witness_producers_and_ungrounded_projected_cycle(self) -> None:
        quotient = self.quotient
        self.assertEqual(len(quotient.operations), 654)
        self.assertEqual(len(quotient.A_producers), 3)
        self.assertEqual(len(quotient.T_producers), 3)
        # The preliminary 1,232 count had collapsed signing/columns and
        # symmetrized equalities.  The exact directed TermKey SCC is 38.
        self.assertEqual(len(quotient.named_scc), 38)
        self.assertTrue(quotient.named_scc_live_terms)
        self.assertFalse(any(row.grounded for row in quotient.A_producers))
        self.assertFalse(any(
            row.operation.operation_id in quotient.grounded_operation_ids
            for row in quotient.A_producers + quotient.T_producers
        ))
        best = min(quotient.T_producers,
                   key=lambda row: len(row.missing_required_terms))
        self.assertEqual(best.operation.operation_id[:8], "9b012428")
        self.assertEqual(best.missing_required_terms,
                         (self.bindings.A,))

    def test_three_producer_repair_composites_are_absorbed(self) -> None:
        rows = {row.producer_id: row
                for row in self.quotient.producer_repair_normal_forms}
        self.assertTrue(next(row for key, row in rows.items()
                             if key.startswith("289508ca")).identity)
        second = next(row for key, row in rows.items()
                      if key.startswith("54b49a5c"))
        third = next(row for key, row in rows.items()
                     if key.startswith("9b012428"))
        self.assertIn(
            "0a9dbacd3219d9f9a581ae3d1c5e970a441c90bd9aacc14feebeb78bbfda42d3",
            second.alias_operation_ids,
        )
        self.assertIn(
            "37baabcc507228eaf2f8c62d12b0ae9116a19fc9e6c510ed9dfaa3f62ac9e832",
            third.alias_operation_ids,
        )
        self.assertIn(
            "734e745a4e0799f5e401af0c5aef3656f002864dd19808792cdc359499b19b54",
            third.alias_operation_ids,
        )
        self.assertFalse(self.quotient.novel_normal_forms)
        for row in rows.values():
            self.assertEqual(
                add_sparse(
                    *(term.entries for term in row.produced_terms),
                    *(negate_sparse(term.entries)
                      for term in row.required_terms),
                ),
                (),
            )


class Plan21ZeroClosureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.bindings = compile_named_bindings()
        cls.closures = compile_zero_closures()

    def test_complete_z1_and_separate_z2_closures(self) -> None:
        z1, z2 = self.closures.z1, self.closures.z2
        self.assertEqual(len(z1.operations), 20_736)
        self.assertEqual(len(z2.new_operations), 10_244)
        self.assertEqual(len(z2.operations), 30_980)
        expected = (9, 78, 97, 200, 185, 108, 18, 5, 1, 0)
        self.assertEqual(z1.layer_counts, expected)
        self.assertEqual(z2.layer_counts, expected)
        self.assertEqual(len(z1.fixed_terms), 726)
        self.assertEqual(z1.fixed_terms, z2.fixed_terms)
        self.assertNotIn(self.bindings.A.term_key, z1.fixed_terms)
        self.assertNotIn(self.bindings.T.term_key, z1.fixed_terms)

    def test_producer_cut_retains_every_literal_prerequisite(self) -> None:
        A_rows = tuple(row for row in self.closures.z1.producer_cut
                       if row.target_name == "A")
        self.assertEqual(len(A_rows), 15)
        self.assertTrue(all(row.missing_prerequisites for row in A_rows))
        self.assertTrue(all(not row.endpoint_reachable for row in A_rows))
        self.assertTrue(self.closures.z1.source_ready_operations)
        for row in self.closures.z1.source_ready_operations:
            self.assertLessEqual(
                set(row.required_term_keys),
                set(self.closures.z1.source_terms),
            )


class Plan21NextContextSteeringTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.row = compile_next_context_steering()

    def test_complete_chart_one_hole_is_the_exact_61258_witness(self) -> None:
        row = self.row
        self.assertEqual(row.obstruction.column, 61_258)
        self.assertEqual(
            row.obstruction.term_sha256,
            "7f8b17c141cae0251a39ad77b53b09e6f1a4afe10e2773743b68fb4e5c694ddb",
        )
        self.assertEqual(
            row.obstruction_operand_id,
            "96f7d51da9f1909765cffa2778d2e4bc87668c71c7eae88b8c38217cd1d00bad",
        )
        self.assertEqual(row.obstruction.entries, (
            (243, 1), (248, 1), (270, 1), (275, 1),
            (324, 1), (329, 1), (351, 1), (356, 1),
        ))
        self.assertEqual(len(row.chart_rows), 4)
        self.assertEqual(row.nonalias_chart_count, 681)
        self.assertEqual(
            row.minimal_item_id,
            "1cfce39f39dc6777fbd5f0174bfca69e9904758ee5ea75705924f9cee932c90a",
        )

    def test_cross_index_is_full_factor_and_complete(self) -> None:
        row = self.row
        self.assertEqual(row.open_presentation_count, 8_946)
        self.assertEqual(row.zero_operation_count, 30_980)
        self.assertEqual(len(row.open_incidences), 0)
        self.assertEqual(len(row.zero_incidences), 8)
        self.assertEqual(sum(value.side == "produced"
                             for value in row.zero_incidences), 4)
        self.assertEqual(sum(value.side == "required"
                             for value in row.zero_incidences), 4)
        self.assertEqual(row.termkey_factor_mismatch_ids, ())
        self.assertEqual(row.a_cut_operation_ids, (
            "bcac4ed12bbb0d8884d2fb2a7e6c8c0c84a409cc5c7edc1c6c3f968c4083979e",
        ))
        self.assertEqual(row.next_action,
                         "materialize_owner_valid_repair_compatible_X_at_pinned_k4_interface")
        self.assertEqual(len(row.zero_interface_pairs), 4)
        data = row.to_data()
        self.assertEqual(data["zero_interface_pair_count"], 4)
        self.assertEqual(data["grounded_zero_supplier_ids"], [])
        self.assertEqual(data["grounded_zero_supplier_count"], 0)
        self.assertEqual(len({value.pair_id
                              for value in row.zero_interface_pairs}), 4)
        self.assertEqual(data["target_independent_zero_producer_ids"], [
            "1b5d4c84059130fe6e46824e76395ddbb6f26b60ca06efc45235da3602e44108",
            "f375f54b395c052b6d56e50383ef6aa4b3006193e7ded0ee268d9cf4bf2bd051",
        ])
        self.assertEqual(data["target_dependent_zero_producer_ids"], [
            "6396821f36505ce2b5290f91a135b74ad92a5ac0d392c47f1e40f0d3232af199",
            "aa1fbf93571e6dbe81458f6fb61454e91ba90da22566d5728859eb7611e9599c",
        ])
        pair_by_family = {
            value.relation_family_id: value
            for value in row.zero_interface_pairs
        }
        inverse_padding = pair_by_family[
            "1983a9f260e500a4087497fbf786f94776cc42aac25dc58be7e27ee899325d81"
        ]
        self.assertEqual(inverse_padding.immediate_named_dependencies, ("A",))
        self.assertTrue(inverse_padding.paired_consumer_is_a_cut)
        self.assertFalse(inverse_padding.target_independent_at_immediate_cut)
        candidate_missing = {
            value.producer.relation_id:
            value.missing_prerequisites[0].term_sha256
            for value in row.zero_interface_pairs
            if value.target_independent_at_immediate_cut
        }
        self.assertEqual(candidate_missing, {
            "1b5d4c84059130fe6e46824e76395ddbb6f26b60ca06efc45235da3602e44108":
            "8e01a3236eff72dc2065dcdab8815ac15ede93a452453036bcc5b5dc64453457",
            "f375f54b395c052b6d56e50383ef6aa4b3006193e7ded0ee268d9cf4bf2bd051":
            "d6029da89ea9a04a68df9c3b2e6e5d479dda9c6f6f06fd5853110830727721a7",
        })
        self.assertNotEqual(row.obstruction.column, 61_231)

    def test_two_variant_cuts_are_faces_of_one_exact_signed_k4(self) -> None:
        k4 = self.row.signed_k4_context
        self.assertEqual(k4.middle_vertices, (0, 2, 3, 5))
        self.assertEqual(k4.middle_vertex_labels, ("00", "02", "10", "12"))
        self.assertEqual(k4.common_outer_factors, (
            (0, 0, 0, 1, 1, 0, 0, 0, 0),
            (1, 0, 0, 0, 0, 1, 0, 0, 0),
        ))
        self.assertEqual({row.role: (row.column, row.vertices)
                          for row in k4.edges}, {
            "A": (61_213, (0, 2)),
            "m": (61_933, (2, 5)),
            "T": (61_348, (0, 5)),
            "X": (61_258, (0, 3)),
            "R1": (61_843, (2, 3)),
            "R2": (62_158, (3, 5)),
        })
        self.assertEqual(
            {row.name: len(row.families) for row in k4.faces},
            {
                "outer_A_m_T": 4,
                "left_A_X_R1": 4,
                "right_T_X_R2": 4,
                "remaining_m_R1_R2": 4,
            },
        )
        data = k4.to_data()
        self.assertEqual(sum(len(row.witnesses) for row in k4.edges), 12)
        self.assertEqual(sum(len(row.families) for row in k4.faces), 16)
        self.assertEqual(data["registered_oriented_operation_count"], 32)
        self.assertEqual(data["pinned_face_family_count"], 8)
        self.assertEqual(data["flat_sector_count"], 8)
        self.assertEqual(data["pinned_flat_sector_count"], 2)
        self.assertEqual(data["all_signing_switch_orbit_count"], 8)
        self.assertEqual(data["flat_sector_switch_orbit_count"], 1)
        self.assertEqual(data["pinned_sector_switch_vertices"], [0, 3])
        self.assertTrue(data["complete_k4_support"])
        self.assertTrue(data["complete_literal_face_registry"])
        self.assertFalse(data["operational_switching_quotient_authorized"])
        self.assertEqual(data["face_count"], 4)
        pinned = {
            row.pinned_label: dict(row.edge_signs)
            for row in k4.flat_sectors if row.pinned_label is not None
        }
        self.assertEqual(pinned, {
            "base": {
                "A": -1, "m": 1, "T": 1,
                "X": 1, "R1": 1, "R2": -1,
            },
            "alternate": {
                "A": 1, "m": 1, "T": -1,
                "X": 1, "R1": -1, "R2": 1,
            },
        })
        variants = {
            row.role: {witness.term_sha256 for witness in row.witnesses}
            for row in k4.edges
        }
        self.assertTrue(any(value.startswith("62ea21f7ec47")
                            for value in variants["X"]))
        self.assertTrue(any(value.startswith("ff4bc1353d96")
                            for value in variants["m"]))
        macro = k4.derived_critical_pair_macro
        self.assertEqual(
            tuple(row.term_count_trace for row in macro.forward_paths),
            ((2, 1, 2), (2, 3, 2)),
        )
        self.assertEqual(macro.literal_registry_operation_ids, ())
        self.assertEqual(
            macro.source_expansion_operation_id,
            "937c02851711781fbb7b14fc7764d5fb1cfaa6c872eef80a8b6681deb9171dcf",
        )
        self.assertTrue(macro.owner_transport_path_dependent)
        self.assertNotEqual(
            macro.forward_paths[0].output_owner_sources,
            macro.forward_paths[1].output_owner_sources,
        )
        self.assertFalse(
            data["derived_critical_pair_macro"][
                "authorizes_coordinate_application"
            ]
        )
        for incidence in self.row.open_incidences + self.row.zero_incidences:
            side = (incidence.required_terms
                    if incidence.side == "required"
                    else incidence.produced_terms)
            self.assertIn(self.row.obstruction.term_key,
                          tuple(value.term_key for value in side))

    def test_steering_is_literal_and_does_not_expand_a_shell(self) -> None:
        data = self.row.to_data()
        self.assertEqual(data["schema"], "plan21_next_context_steering_v4")
        self.assertFalse(data["new_shell_expanded"])
        self.assertFalse(data["authorizes_coordinate_application"])
        self.assertFalse(data["authorizes_shell_expansion"])
        self.assertEqual(data["decision"], "E")


if __name__ == "__main__":
    unittest.main()
