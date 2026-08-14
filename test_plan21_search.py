#!/usr/bin/env python3
"""Bounded chart, exact descriptor, and cursor regressions for Plan 21."""

import unittest
from collections import Counter

from u3_plan21_boundary import compile_boundary_atlas
from u3_plan21_context import compile_protected_owner_ledger
from u3_plan21_grammar import compile_named_bindings, compile_zero_closures
from u3_plan21_search import Plan21SearchError, run_constructor_chart


class Plan21SearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.boundary = compile_boundary_atlas()
        cls.zeros = compile_zero_closures()
        cls.bindings = compile_named_bindings()
        cls.ledger = compile_protected_owner_ledger()
        cls.result = run_constructor_chart(
            cls.boundary, cls.zeros, cls.bindings, cls.ledger,
        )

    def test_complete_declared_box(self) -> None:
        result = self.result
        self.assertTrue(result.complete)
        self.assertIsNone(result.cursor)
        self.assertEqual(result.base_comparison_count, 34)
        self.assertEqual(result.normal_form_replay_count, 2_848)
        self.assertLess(result.normal_form_replay_count, 25_000)
        self.assertEqual(len(result.abstract_items), 684)
        self.assertEqual(len(result.leaf_contexts), 35)
        self.assertEqual({row.goal_pair for row in result.leaf_contexts}, {
            (266, 374),
        })
        self.assertEqual(len(result.processed_proposal_ids), 3_529)
        self.assertEqual(
            result.processed_proposal_ids, result.scheduled_proposal_ids,
        )
        self.assertEqual(result.outcome_counts, (
            ("ambiguity", 1_327),
            ("coordinate_blocked", 681),
            ("known_alias_rejected", 3),
            ("new_equality", 651),
            ("target_multiplicity_rejected", 870),
        ))

    def test_every_item_keeps_target_and_declared_bounds(self) -> None:
        target = self.result.target_operand
        for row in self.result.abstract_items:
            self.assertEqual(
                sum(term == target
                    for term in row.normal_form.produced_operands), 1,
            )
            self.assertLessEqual(row.depth, 2)
            self.assertLessEqual(row.junction_witness_count, 8)

    def test_every_zero_descriptor_resolves_to_schedule(self) -> None:
        descriptors = {
            row.descriptor_id: row for row in self.result.zero_step_descriptors
        }
        self.assertTrue(descriptors)
        for item in self.result.abstract_items:
            for descriptor in item.zero_step_descriptors:
                self.assertIn(descriptor, descriptors)

    def test_coordinate_and_selection_status_are_explicit(self) -> None:
        data = self.result.to_data(include_items=False)
        self.assertIn("nonalias_abstract_count", data)
        self.assertIn("blocked_reason_histogram", data)
        self.assertIn(self.result.selection_status, {
            "no_nonalias_coordinate_applicable",
            "selected_replay_complete", "selected_replay_blocked",
        })
        self.assertEqual(len(self.result.applicable_items), 0)
        self.assertIsNone(self.result.selected_effect)
        self.assertEqual(data["nonalias_abstract_count"], 681)
        self.assertEqual(data["coordinate_attempt_count"], 681)
        self.assertIsNotNone(data["minimal_blocked_obstruction"])
        self.assertEqual(len(self.result.coordinate_attempts), 684)
        self.assertEqual(data["alias_attempt_count"], 3)
        self.assertEqual(data["blocked_reason_histogram"], {
            "repeated_produced_endpoint_collision": 2,
            "repeated_required_endpoint_not_coordinate_applicable": 66,
            "required_exact_source_absent": 394,
            "required_exact_source_partial": 219,
        })
        self.assertEqual(Counter(
            len(row.missing_required_terms)
            for row in self.result.coordinate_attempts
        ), Counter({6: 234, 4: 227, 5: 113, 3: 76,
                    2: 27, 1: 4, 0: 3}))

    def test_exact_one_hole_obstruction_family_is_bound(self) -> None:
        data = self.result.to_data(include_items=False)
        rows = data["one_hole_obstructions"]
        expected_rows = (
            (
                "1cfce39f39dc6777fbd5f0174bfca69e9904758ee5ea75705924f9cee932c90a",
                "3ffe230f3ee3a7b8cf9e59f0e45f980f160cad29a60b9ec1672b83b92848bb4c",
                "9bc5a4486537547d6f8f2b1a4933188e9facbfb414f54a92e9d9d11a6ed00f18",
                "9e386c7994b79a1614133b39b3349b96c2ed90457d585cb6888896c02e86192b",
            ),
            (
                "82e719d33b032976f747c49dcb000dd42ed9a589ec29d4314545ed8706beab35",
                "99c59b6c1b0b276e72c374813e27ecb98d51c5d922f5feda8f48ac0f324e9e1b",
                "911b82c850599e301e99e178a5a48f074fd85b200a04a326e4f8d6481d87986d",
                "292fab6344daef2f0fa64a2c8156c725c079eb688ec6dd145ca5508f9be1cd83",
            ),
            (
                "bba60ca744238093e683a0de0cf2835dc56fafecf0ba79cdbd225d5efdf1acb7",
                "fc8439d156e7b1f6c4799e1c63e6c3f97c67303e2390c4244ef27552e1f98dbc",
                "3607d9b6c1b5fd06bb4eb0c52d08a39e45a7a175f15971999fad87e75ecc93e0",
                "f4bcbf44e8a96f21da19301da6d2ff59ae62a14c4ad13154772d01ecfca1848f",
            ),
            (
                "e22d0b95b39fd7739fa83f1133b9a6a2c39a6a21555712e56950cf49beef66dd",
                "2a3751298ff9a1516b2d6800cbeb6cec4d86cb93a174109638f6ec0d89a23683",
                "ec56926b7782109adccd99829c4bb272714854c00721f6d4e0011c9d1861005b",
                "3ee1c352e2645c5eddc94681dfbf5bb586a6759b6cc454c103e2feba7a60be92",
            ),
        )
        common_leaf_ids = [
            "13d9326281684f5e7880b56614cb9ed219937a10cb413b1968ae1f036ed76384",
            "14319a4d7e937394759ce545facf617093f9d7f527f18179c6f85b6ce2969c14",
        ]
        common_second_descriptor = (
            "aafdd58f3757345f5c047dad8c767c845b15ead3b2bd4006cb39680065c6174d"
        )
        missing_term = [61258, [
            [243, 1], [248, 1], [270, 1], [275, 1],
            [324, 1], [329, 1], [351, 1], [356, 1],
        ]]
        missing_factors = [
            [0, 0, 0, 1, 1, 0, 0, 0, 0],
            [1, 0, 0, 1, 0, 0, 0, 0, 0],
            [1, 0, 0, 0, 0, 1, 0, 0, 0],
        ]
        missing_witness_id = (
            "96f7d51da9f1909765cffa2778d2e4bc87668c71c7eae88b8c38217cd1d00bad"
        )

        self.assertEqual(len(rows), 4)
        for row, (item_id, context_id, normal_id, first_descriptor) in zip(
            rows, expected_rows,
        ):
            self.assertEqual(row["abstract_item_id"], item_id)
            self.assertEqual(row["context_result_id"], context_id)
            self.assertEqual(row["normal_form_id"], normal_id)
            self.assertEqual(row["reason"], "required_exact_source_absent")
            self.assertEqual(row["required_side_size"], 1)
            self.assertEqual(row["zero_step_depth"], 2)
            self.assertEqual(row["open_leaf_ids"], common_leaf_ids)
            self.assertEqual(row["zero_step_descriptors"], [
                first_descriptor, common_second_descriptor,
            ])
            self.assertEqual(row["missing_required_terms"], [missing_term])
            self.assertEqual(len(row["missing_required_operands"]), 1)
            operand = row["missing_required_operands"][0]
            self.assertEqual(operand["term"], missing_term)
            self.assertEqual(operand["factors"], missing_factors)
            self.assertEqual(operand["witness_id"], missing_witness_id)
            self.assertEqual(
                row["external_normal_form"]["required"], [operand],
            )
            self.assertTrue(row["derivation_ids"])

        self.assertEqual(data["minimal_blocked_obstruction"], rows[0])

    def test_inclusive_first_unvisited_cursor_replays(self) -> None:
        capped = run_constructor_chart(
            self.boundary, self.zeros, self.bindings, self.ledger,
            maximum_proposals=0,
        )
        self.assertFalse(capped.complete)
        self.assertEqual(capped.cursor.stop_reason, "maximum_proposals")
        replayed = run_constructor_chart(
            self.boundary, self.zeros, self.bindings, self.ledger,
            maximum_proposals=0, resume_cursor=capped.cursor,
        )
        self.assertEqual(replayed.cursor, capped.cursor)
        self.assertEqual(replayed.result_id, capped.result_id)

        resumed = run_constructor_chart(
            self.boundary, self.zeros, self.bindings, self.ledger,
            resume_cursor=capped.cursor,
        )
        self.assertTrue(resumed.complete)
        self.assertEqual(resumed.result_id, self.result.result_id)

        cursor = capped.cursor
        forged = type(cursor).create(
            cursor.source_atlas_id, "0" * 64,
            cursor.next_proposal_payload,
            cursor.processed_proposal_count,
            cursor.processed_prefix_sha256,
            cursor.retained_abstract_count,
            cursor.retained_abstract_sha256,
            cursor.retained_applicable_count,
            cursor.retained_applicable_sha256,
            cursor.maximum_proposals,
            cursor.maximum_abstract_items,
            cursor.maximum_applicable_items,
            cursor.maximum_normal_form_replays,
            cursor.maximum_zero_steps,
            cursor.stop_reason,
        )
        with self.assertRaisesRegex(
            Plan21SearchError, "inclusive cursor",
        ):
            run_constructor_chart(
                self.boundary, self.zeros, self.bindings, self.ledger,
                resume_cursor=forged,
            )


if __name__ == "__main__":
    unittest.main()
