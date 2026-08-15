#!/usr/bin/env python3
"""Focused system-Python regressions for Plan 23's signed atom shell."""

from __future__ import annotations

import unittest
from dataclasses import dataclass
from types import SimpleNamespace
from unittest.mock import patch

from exact_linalg import Z
from plan14_records import add_sparse
from plan15_records import relation_key
from plan22_records import SourceOwnerBinding, full_witness_class_id
from plan23_records import Plan23RecordError, SynthesisCursor
from tensor_scheme import MatrixFormat, RankOneTerm
from u3_anchor import BASE_CORNER
from u3_branch import stable_digest
from u3_moves import U2_WEIGHT3_COUNT, corner_embedding
from u3_plan18_cover import negate_witness, witness_from_rank_one
from u3_plan23_synthesis import (
    MATCH_DISPOSITIONS,
    Plan23SynthesisError,
    SynthesisNotRun,
    affine_signing_classes,
    classify_endpoint,
    compile_synthesis_shell,
    overlap_word,
    target_support_schedule,
)


@dataclass(frozen=True)
class _Cut:
    cut_id: str
    missing_witness: object
    missing_witness_class_id: str
    supporting_corners: tuple[object, ...]
    overlap_words: tuple[str, ...]


def _witness(term: object):
    space = MatrixFormat(3, 3, 3).tensor_space(Z)
    return witness_from_rank_one(
        term.column_index, RankOneTerm(space, term.factors),
    )


class Plan23SynthesisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.signing = affine_signing_classes(0, BASE_CORNER)[0]
        cls.relation_witnesses = tuple(_witness(row)
                                       for row in cls.signing.terms)
        cls.target = next(row for row in cls.relation_witnesses
                          if row.column == 9)
        cls.source_terms = tuple(row for row in cls.relation_witnesses
                                 if row.column != cls.target.column)
        cls.source_bindings = tuple(
            SourceOwnerBinding(row, (f"synthetic-owner:{ordinal}",),
                               "plan23-synthesis-test")
            for ordinal, row in enumerate(cls.source_terms)
        )
        cls.cut = _Cut(
            stable_digest("plan23-synthesis-test-cut"),
            cls.target,
            full_witness_class_id(cls.target),
            (BASE_CORNER,),
            ("222",),
        )
        cls.atlas_id = stable_digest("plan23-synthesis-test-atlas")
        cls.atlas = SimpleNamespace(
            cuts=(cls.cut,),
            source_terms=cls.source_terms,
            source_owner_bindings=cls.source_bindings,
            atlas_id=cls.atlas_id,
        )
        cls.contracts = SimpleNamespace(contracts=(SimpleNamespace(
            cut_id=cls.cut.cut_id, suffix_compatible=True,
        ),))
        cls.full_result = compile_synthesis_shell(cls.atlas, cls.contracts)

    def test_overlap_namespaces_are_geometric(self) -> None:
        self.assertEqual(overlap_word(BASE_CORNER), "222")
        self.assertEqual(
            overlap_word(((0, 1), (0, 1), (0, 2))), "221",
        )

    def test_affine_signing_fibre_is_complete_modulo_reversal(self) -> None:
        classes = affine_signing_classes(0, BASE_CORNER)
        first = classes[0]
        self.assertEqual(
            len(classes), 1 << (
                first.variable_count - first.equation_rank - 1
            ),
        )
        self.assertTrue(all(row.raw_solution_count == 2 for row in classes))
        self.assertEqual(len({row.class_id for row in classes}), len(classes))
        self.assertEqual(
            len({relation_key(row.terms, modulo_reversal=True)
                 for row in classes}),
            len(classes),
        )
        self.assertTrue(all(
            not add_sparse(*(term.signed_entries for term in row.terms))
            for row in classes
        ))

    def test_support_schedule_is_complete_before_incidence_filtering(self) -> None:
        schedule = target_support_schedule((self.cut,))
        self.assertEqual(len(schedule), U2_WEIGHT3_COUNT)
        self.assertEqual(len({row.row_id for row in schedule}), len(schedule))
        incident = tuple(row for row in schedule
                         if row.target_support_incident)
        self.assertEqual(len(incident), 9)
        self.assertTrue(all(
            self.target.column in row.support_columns
            and len(row.support_columns) == 3
            and row.corner == BASE_CORNER
            for row in incident
        ))
        self.assertEqual(incident[0].local_atom_index, 0)

    def test_endpoint_identity_levels_never_collapse(self) -> None:
        target = self.target
        factors = (
            tuple(-value for value in target.factors[0]),
            tuple(-value for value in target.factors[1]),
            target.factors[2],
        )
        gauge_copy = witness_from_rank_one(
            target.column,
            RankOneTerm(MatrixFormat(3, 3, 3).tensor_space(Z), factors),
        )
        self.assertNotEqual(gauge_copy, target)
        self.assertEqual(classify_endpoint(target, target),
                         "exact_full_witness")
        self.assertEqual(classify_endpoint(target, gauge_copy),
                         "gauge_equivalent")
        with patch(
            "u3_plan23_synthesis.witness_class",
            side_effect=lambda row: row.term_sha256,
        ):
            self.assertEqual(classify_endpoint(target, gauge_copy),
                             "termkey_only")
        self.assertEqual(classify_endpoint(target, negate_witness(target)),
                         "support_only")
        self.assertEqual(classify_endpoint(target, self.source_terms[0]),
                         "no_incidence")
        self.assertEqual(classify_endpoint(target, None), "no_incidence")

    def test_compiler_visits_only_weight_three_target_incidence(self) -> None:
        result = self.full_result
        self.assertTrue(result.complete)
        self.assertEqual(len(result.shells), 1)
        self.assertEqual(result.shells[0].relation_weights, (3,))
        self.assertEqual(result.shells[0].maximum_new_atoms, 1)
        self.assertEqual(result.shells[0].maximum_inherited_connectors, 1)
        self.assertEqual(len(result.candidates), 68)
        self.assertEqual(
            {name for name, _ in result.disposition_counts},
            MATCH_DISPOSITIONS,
        )
        self.assertEqual(
            dict(result.disposition_counts),
            {
                "exact_full_witness": 34,
                "gauge_equivalent": 0,
                "termkey_only": 0,
                "support_only": 34,
                "no_incidence": 2_991,
            },
        )
        self.assertEqual(
            {row.orientation for row in result.candidates},
            {"toward_target", "away_from_target"},
        )
        self.assertTrue(all(
            row.relation_weight == 3
            and row.exact_zero
            and row.source_corner == BASE_CORNER
            and self.atlas_id in row.provenance_ids
            and add_sparse(*(term.entries for term in row.required_terms))
            == add_sparse(*(term.entries for term in row.produced_terms))
            for row in result.candidates
        ))
        self.assertEqual(len(result.constructors), 1)
        constructor = result.constructors[0]
        self.assertEqual(constructor.atom_index, 0)
        self.assertEqual(constructor.match_disposition,
                         "exact_full_witness")
        self.assertFalse(constructor.missing_from_source)
        self.assertIn(self.target, constructor.produced_terms)
        self.assertEqual(result.selected_candidate_ids,
                         (constructor.candidate_id,))

    def test_candidate_cap_has_an_inclusive_replayable_cursor(self) -> None:
        capped = compile_synthesis_shell(
            self.atlas, self.contracts, maximum_signing_candidates=1,
        )
        self.assertFalse(capped.complete)
        self.assertEqual(len(capped.candidates), 1)
        self.assertIsNotNone(capped.cursor)
        cursor = capped.cursor
        assert cursor is not None
        self.assertEqual(cursor.next_ordinal, 1)
        self.assertEqual(cursor.processed_count, 1)
        self.assertNotEqual(cursor.next_candidate_id,
                            capped.candidates[0].candidate_id)
        resumed = compile_synthesis_shell(
            self.atlas, self.contracts,
            maximum_signing_candidates=250_000,
            cursor=cursor,
        )
        self.assertTrue(resumed.complete)
        self.assertEqual(resumed.result_id, self.full_result.result_id)

        forged = SynthesisCursor.create(
            shell_id=cursor.shell_id,
            schedule_sha256=cursor.schedule_sha256,
            next_ordinal=cursor.next_ordinal,
            next_candidate_id=stable_digest("wrong-next-candidate"),
            processed_count=cursor.processed_count,
            processed_prefix_sha256=cursor.processed_prefix_sha256,
            maximum_candidates=cursor.maximum_candidates,
            stop_reason=cursor.stop_reason,
        )
        with self.assertRaisesRegex(
            Plan23SynthesisError, "inclusive live prefix",
        ):
            compile_synthesis_shell(
                self.atlas, self.contracts,
                maximum_signing_candidates=250_000,
                cursor=forged,
            )

        with self.assertRaisesRegex(
            Plan23RecordError, "inclusive or payload-bound",
        ):
            SynthesisCursor.create(
                shell_id=cursor.shell_id,
                schedule_sha256=cursor.schedule_sha256,
                next_ordinal=cursor.next_ordinal,
                next_candidate_id=cursor.next_candidate_id,
                processed_count=cursor.processed_count,
                processed_prefix_sha256=cursor.processed_prefix_sha256,
                maximum_candidates=cursor.maximum_candidates + 1,
                stop_reason=cursor.stop_reason,
            )

    def test_capped_prefix_cannot_supply_a_weight_three_route(self) -> None:
        from u3_plan23_search import _supplier_bindings

        constructor_id = self.full_result.constructors[0].candidate_id
        constructor_ordinal = next(
            ordinal for ordinal, row in enumerate(self.full_result.candidates)
            if row.candidate_id == constructor_id
        )
        capped = compile_synthesis_shell(
            self.atlas, self.contracts,
            maximum_signing_candidates=constructor_ordinal + 1,
        )
        self.assertFalse(capped.complete)
        self.assertTrue(capped.constructors)
        contract = SimpleNamespace(
            contract_id=stable_digest("plan23-synthesis-route-contract"),
            cut_id=self.cut.cut_id,
            suffix_compatible=True,
        )
        bindings = _supplier_bindings(
            self.atlas,
            SimpleNamespace(contracts=(contract,)),
            SimpleNamespace(source_ready=()),
            capped,
        )
        self.assertFalse(tuple(
            row for row in bindings if row.supplier_kind == "weight3_atom"
        ))

    def test_cut_order_is_not_scientific_order(self) -> None:
        second = _Cut(
            stable_digest("plan23-synthesis-test-cut-two"),
            self.target,
            full_witness_class_id(self.target),
            (BASE_CORNER,),
            ("222",),
        )
        contracts = SimpleNamespace(contracts=tuple(
            SimpleNamespace(cut_id=row.cut_id, suffix_compatible=True)
            for row in (self.cut, second)
        ))

        def run(cuts: tuple[_Cut, ...]):
            atlas = SimpleNamespace(
                cuts=cuts,
                source_terms=self.source_terms,
                source_owner_bindings=self.source_bindings,
                atlas_id=self.atlas_id,
            )
            return compile_synthesis_shell(atlas, contracts)

        forward = run((self.cut, second))
        reverse = run((second, self.cut))
        self.assertEqual(forward.result_id, reverse.result_id)
        self.assertEqual(len(forward.candidates), 136)
        self.assertEqual(len(forward.shells), 1)
        self.assertEqual(
            forward.shells[0].cut_ids,
            tuple(sorted((self.cut.cut_id, second.cut_id))),
        )

    def test_cut_partitions_reuse_global_shell_identity(self) -> None:
        second = _Cut(
            stable_digest("plan23-synthesis-test-cut-chunk-two"),
            self.target,
            full_witness_class_id(self.target),
            (BASE_CORNER,),
            ("222",),
        )
        atlas = SimpleNamespace(
            cuts=(self.cut, second), source_terms=self.source_terms,
            source_owner_bindings=self.source_bindings,
            atlas_id=self.atlas_id,
        )
        contracts = SimpleNamespace(contracts=tuple(
            SimpleNamespace(cut_id=row.cut_id, suffix_compatible=True)
            for row in atlas.cuts
        ))
        whole = compile_synthesis_shell(atlas, contracts)
        chunks = tuple(
            compile_synthesis_shell(atlas, contracts, cuts=(cut,))
            for cut in atlas.cuts
        )
        self.assertTrue(all(
            chunk.shells == whole.shells for chunk in chunks
        ))
        chunk_ids = {
            row.candidate_id for chunk in chunks for row in chunk.candidates
        }
        self.assertEqual(
            chunk_ids, {row.candidate_id for row in whole.candidates},
        )
        self.assertEqual(
            sum(len(chunk.candidates) for chunk in chunks),
            len(whole.candidates),
        )
        forged = _Cut(
            self.cut.cut_id, second.missing_witness,
            second.missing_witness_class_id,
            (((0, 1), (0, 1), (0, 2)),), ("221",),
        )
        with self.assertRaisesRegex(
            Plan23SynthesisError, "altered a cut",
        ):
            compile_synthesis_shell(atlas, contracts, cuts=(forged,))

    def test_preflight_bounds_and_suffix_gate_stop_before_signing(self) -> None:
        with self.assertRaisesRegex(
            Plan23SynthesisError, "support schedule exceeds",
        ):
            compile_synthesis_shell(
                self.atlas, self.contracts, maximum_support_rows=2_999,
            )
        blocked_contracts = SimpleNamespace(contracts=(SimpleNamespace(
            cut_id=self.cut.cut_id, suffix_compatible=False,
        ),))
        stopped = compile_synthesis_shell(self.atlas, blocked_contracts)
        self.assertIs(type(stopped), SynthesisNotRun)
        self.assertTrue(stopped.complete)
        self.assertEqual(stopped.status,
                         "not_run_no_suffix_compatible_cut")
        self.assertEqual(stopped.considered_cut_ids, (self.cut.cut_id,))
        self.assertFalse(stopped.candidates)
        self.assertIsNone(stopped.cursor)


if __name__ == "__main__":
    unittest.main()
