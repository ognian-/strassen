#!/usr/bin/env python3
"""Bounded synthetic tests for Plan 24's observational diagnostics."""

from __future__ import annotations

from types import SimpleNamespace
import unittest

from plan17_records import TermWitness, term_sum
from plan22_records import SourceOwnerBinding, full_witness_class_id
from plan24_fixture_data import PROTECTED_ANCHOR_COLUMNS, PROTECTED_M_COLUMN
from plan24_records import PrefixAdmissibility, RelativeOccurrence
from u3_branch import stable_digest
from u3_plan20_ports import LiteralOperation
from u3_plan24_diagnostics import (
    ParseObservation,
    TypedStateKey,
    WitnessSeamAudit,
    audit_arm_contexts,
    bind_star_equalities,
    build_comparison_cells,
    derive_cocycle_identities,
    discover_ambiguities,
)


def identifier(label: str) -> str:
    return stable_digest({"plan24-diagnostic-test": label})


def fake_witness(
    label: str, entries: tuple[tuple[int, int], ...], *, column: int,
    factor_signs: tuple[int, int, int] = (1, 1, 1),
) -> TermWitness:
    row = object.__new__(TermWitness)
    object.__setattr__(row, "column", column)
    object.__setattr__(row, "entries", entries)
    object.__setattr__(row, "factors", tuple(
        (sign,) + (0,) * 8 for sign in factor_signs
    ))
    object.__setattr__(row, "spatial_class", "synthetic")
    object.__setattr__(row, "profile", "synthetic")
    object.__setattr__(row, "flexible", False)
    object.__setattr__(row, "term_sha256", identifier(f"witness:{label}"))
    return row


def occurrence(
    label: str, witness: TermWitness, owners: tuple[str, ...], *,
    origin: str = "synthetic", operation: str | None = None,
) -> SimpleNamespace:
    return SimpleNamespace(
        instance_ordinal=0,
        witness=witness,
        owners=owners,
        origin=origin,
        operation_id=operation,
        provenance_ids=(),
        occurrence_id=identifier(f"occurrence:{label}"),
    )


def state(
    label: str, witness: TermWitness, *, owners: tuple[str, ...],
    remaining: tuple[str, ...] = (), used: tuple[str, ...] = (),
    path_label: str | None = None,
) -> SimpleNamespace:
    path = () if path_label is None else (identifier(f"path:{path_label}"),)
    return SimpleNamespace(
        arm_id=identifier("arm"),
        formal_obligation=SimpleNamespace(
            obligation_id=identifier("obligation"),
        ),
        live_occurrences=(occurrence(
            label, witness, owners,
            operation=(None if path_label is None
                       else identifier(f"operation:{path_label}")),
        ),),
        remaining_resource_ids=remaining,
        used_resource_ids=used,
        boundary_entries=((700, 1),),
        goal_pairs=((1, 2),),
        conditional_tensor_entries=witness.entries,
        path_ids=path,
        step_kinds=(() if path_label is None else ("context",)),
        step_roles=(() if path_label is None else ("synthetic_parse",)),
    )


def observation(
    label: str, mode: str, before: SimpleNamespace, endpoint: SimpleNamespace,
    *, success: bool,
) -> ParseObservation:
    return ParseObservation.create(
        pair_id=identifier("pair"),
        arm_id=identifier("arm"),
        mode=mode,
        atomic_variant_id=(
            identifier(f"variant:{label}") if mode == "atomic" else None
        ),
        status="conditional_suffix" if success else "blocked",
        before_key=TypedStateKey.from_state(before),
        endpoint_key=TypedStateKey.from_state(endpoint),
        parse_path_ids=(identifier(f"parse:{label}"),),
        missing_witness_ids=(
            () if success else (identifier(f"missing:{label}"),)
        ),
        collision_columns=(),
        failure_reason=None if success else "required_exact_source_absent",
        exact_729_replay=True,
    )


def pair() -> SimpleNamespace:
    return SimpleNamespace(
        pair_id=identifier("pair"),
        forced_order="X_then_R",
        shared_unique_input_class_ids=(),
        collision_columns=(),
    )


class Plan24DiagnosticTests(unittest.TestCase):
    def setUp(self) -> None:
        self.witness = fake_witness("state", ((0, 1),), column=0)
        self.before = state(
            "before", self.witness, owners=("owner:source",),
        )

    def test_witness_seam_records_directed_gauge_without_erasing_literals(
        self,
    ) -> None:
        target = fake_witness(
            "gauge-target", self.witness.entries, column=self.witness.column,
            factor_signs=(-1, -1, 1),
        )
        seam = WitnessSeamAudit.create(
            stage="source_to_entrance",
            source_occurrence_id=identifier("source-occurrence"),
            target_operation_id=identifier("target-operation"),
            source_witness=self.witness,
            target_witness=target,
            source_owners=("owner:source",),
        )

        self.assertEqual(seam.match_kind, "directed_gauge")
        self.assertEqual(seam.factor_signs, (-1, -1, 1))
        self.assertEqual(seam.source_witness, self.witness)
        self.assertEqual(seam.target_witness, target)
        self.assertNotEqual(
            seam.source_witness.term_sha256,
            seam.target_witness.term_sha256,
        )

    def test_typed_key_does_not_merge_owner_or_resource_differences(self) -> None:
        owner_left = TypedStateKey.from_state(state(
            "owner-left", self.witness, owners=("owner:left",),
        ))
        owner_right = TypedStateKey.from_state(state(
            "owner-right", self.witness, owners=("owner:right",),
        ))
        resource_left = TypedStateKey.from_state(state(
            "resource-left", self.witness, owners=("owner:source",),
            remaining=("resource:a",),
        ))
        resource_right = TypedStateKey.from_state(state(
            "resource-right", self.witness, owners=("owner:source",),
            used=("resource:a",),
        ))
        self.assertEqual(owner_left.tensor_image_id, owner_right.tensor_image_id)
        self.assertNotEqual(owner_left.semantic_state_id,
                            owner_right.semantic_state_id)
        self.assertEqual(resource_left.tensor_image_id,
                         resource_right.tensor_image_id)
        self.assertNotEqual(resource_left.semantic_state_id,
                            resource_right.semantic_state_id)

    def test_distinct_presentations_create_replayable_zero_difference(self) -> None:
        endpoint_r = state(
            "endpoint-r", self.witness, owners=("owner:result",),
            path_label="R",
        )
        endpoint_x = state(
            "endpoint-x", self.witness, owners=("owner:result",),
            path_label="X",
        )
        rows = (
            observation("R", "R_then_X", self.before, endpoint_r,
                        success=True),
            observation("X", "X_then_R", self.before, endpoint_x,
                        success=True),
            observation("A", "atomic", self.before, self.before,
                        success=False),
        )
        cells = build_comparison_cells((pair(),), rows)
        self.assertEqual(len(cells), 1)
        self.assertIn("commuting_same_typed_state", cells[0].classifications)
        self.assertIn("same_boundary_distinct_presentation",
                      cells[0].classifications)
        self.assertIn("forced_X_then_R", cells[0].classifications)
        self.assertIn("nonjoinable_with_exact_residual",
                      cells[0].classifications)
        ambiguities = discover_ambiguities(cells)
        self.assertEqual(len(ambiguities), 1)
        self.assertEqual(ambiguities[0].zero_difference_entries, ())
        self.assertFalse(ambiguities[0].executable)
        self.assertFalse(ambiguities[0].fed_back_into_grammar)

    def test_owner_distinct_successes_do_not_form_ambiguity(self) -> None:
        endpoint_r = state(
            "owner-endpoint-r", self.witness, owners=("owner:R",),
            path_label="owner-R",
        )
        endpoint_x = state(
            "owner-endpoint-x", self.witness, owners=("owner:X",),
            path_label="owner-X",
        )
        rows = (
            observation("owner-R", "R_then_X", self.before, endpoint_r,
                        success=True),
            observation("owner-X", "X_then_R", self.before, endpoint_x,
                        success=True),
            observation("owner-A", "atomic", self.before, self.before,
                        success=False),
        )
        cells = build_comparison_cells((pair(),), rows)
        self.assertIn("same_tensor_different_owners_or_resources",
                      cells[0].classifications)
        self.assertNotIn("commuting_same_typed_state",
                         cells[0].classifications)
        self.assertEqual(discover_ambiguities(cells), ())

    def test_later_blocked_committed_parses_still_form_ambiguity(self) -> None:
        endpoint_r = state(
            "blocked-endpoint-r", self.witness, owners=("owner:result",),
            path_label="blocked-R",
        )
        endpoint_x = state(
            "blocked-endpoint-x", self.witness, owners=("owner:result",),
            path_label="blocked-X",
        )
        rows = (
            observation("blocked-R", "R_then_X", self.before, endpoint_r,
                        success=False),
            observation("blocked-X", "X_then_R", self.before, endpoint_x,
                        success=False),
            observation("blocked-A", "atomic", self.before, self.before,
                        success=False),
        )
        cells = build_comparison_cells((pair(),), rows)
        self.assertIn(
            "same_boundary_distinct_presentation",
            cells[0].classifications,
        )
        ambiguities = discover_ambiguities(cells)
        self.assertEqual(len(ambiguities), 1)
        self.assertTrue(ambiguities[0].exact_729_replay)
        self.assertFalse(ambiguities[0].executable)

    def test_blocked_noop_presentations_do_not_form_ambiguity(self) -> None:
        endpoint_r = state(
            "noop-endpoint-r", self.witness, owners=("owner:source",),
            path_label="noop-R",
        )
        endpoint_x = state(
            "noop-endpoint-x", self.witness, owners=("owner:source",),
            path_label="noop-X",
        )
        rows = (
            observation("noop-R", "R_then_X", self.before, endpoint_r,
                        success=False),
            observation("noop-X", "X_then_R", self.before, endpoint_x,
                        success=False),
            observation("noop-A", "atomic", self.before, self.before,
                        success=False),
        )
        cells = build_comparison_cells((pair(),), rows)
        self.assertNotIn(
            "same_boundary_distinct_presentation",
            cells[0].classifications,
        )
        self.assertEqual(discover_ambiguities(cells), ())

    def test_resource_distinct_successes_do_not_form_ambiguity(self) -> None:
        endpoint_r = state(
            "resource-endpoint-r", self.witness,
            owners=("owner:result",), used=("resource:a",),
            path_label="resource-R",
        )
        endpoint_x = state(
            "resource-endpoint-x", self.witness,
            owners=("owner:result",), remaining=("resource:a",),
            path_label="resource-X",
        )
        rows = (
            observation("resource-R", "R_then_X", self.before, endpoint_r,
                        success=True),
            observation("resource-X", "X_then_R", self.before, endpoint_x,
                        success=True),
            observation("resource-A", "atomic", self.before, self.before,
                        success=False),
        )
        cells = build_comparison_cells((pair(),), rows)
        self.assertIn("same_tensor_different_owners_or_resources",
                      cells[0].classifications)
        self.assertEqual(discover_ambiguities(cells), ())

    def test_independent_seven_potential_derivation_has_all_35_triangles(
        self,
    ) -> None:
        a = fake_witness("A", ((100, 1),), column=100)
        cuts = []
        for index in range(7):
            cooutput = fake_witness(
                f"cooutput-{index}", ((200 + index, 1),),
                column=200 + index,
            )
            required = fake_witness(
                f"required-{index}",
                tuple(sorted(((100, 1), (200 + index, 1)))),
                column=300 + index,
            )
            cuts.append(SimpleNamespace(
                cut_id=identifier(f"cut:{index}"),
                a_plus_witness=a,
                required_terms=(required,),
                visible_cooutput_terms=(cooutput,),
            ))
        rows = derive_cocycle_identities(tuple(cuts))
        self.assertEqual(len(rows), 35)
        self.assertTrue(all(
            row.exact_729_replay and not row.executable
            and row.composed_counter == row.direct_counter
            and not row.tensor_difference_entries
            for row in rows
        ))

    def test_inherited_star_rows_are_bound_but_not_executable(self) -> None:
        witness = fake_witness("star", ((500, 1),), column=500)
        cut_ids = tuple(identifier(f"star-cut:{index}") for index in range(7))
        relations = tuple(
            SimpleNamespace(
                relation_id=identifier(f"relation:{left}:{right}"),
                cut_ids=tuple(sorted((cut_ids[left], cut_ids[right]))),
                left_terms=(witness,), right_terms=(witness,),
                algebraic_classification="new_exact_relative_relation",
            )
            for left in range(7) for right in range(left + 1, 7)
        )
        interface = SimpleNamespace(
            source_cut_atlas=SimpleNamespace(relations=relations),
        )
        rows = bind_star_equalities(interface)
        self.assertEqual(len(rows), 21)
        self.assertTrue(all(row.exact_729_replay and not row.executable
                            for row in rows))

    def test_seven_arm_audit_reconstructs_seams_incidence_and_cooutputs(
        self,
    ) -> None:
        protected = tuple(
            fake_witness(
                f"protected-{index}", ((10 + index, 1),), column=column,
            )
            for index, column in enumerate((
                *PROTECTED_ANCHOR_COLUMNS, PROTECTED_M_COLUMN,
            ))
        )
        source_input = fake_witness("entrance-source", ((30, 1),), column=30)
        a_plus = fake_witness("audit-A", ((40, 1),), column=40)
        x_plus = fake_witness("audit-X", ((40, 1),), column=41)
        source_rows = tuple(
            SourceOwnerBinding(
                witness=row, owners=(f"owner:{row.column}",),
                origin="synthetic-source",
            )
            for row in (*protected, source_input)
        )
        expansion_id = identifier("audit-expansion")
        repair_id = identifier("audit-repair")
        expansion = LiteralOperation(
            expansion_id, "directed_relation", identifier("expansion-family"),
            (a_plus,), (x_plus,), "synthetic",
        )
        repair = LiteralOperation(
            repair_id, "directed_relation", identifier("repair-family"),
            (x_plus,), (x_plus,), "synthetic",
        )
        consumers = tuple(
            SimpleNamespace(
                row_id=identifier(f"consumer-row:{index}"),
                operation_id=identifier(f"consumer-operation:{index}"),
                required_terms=(x_plus,),
                distinguished_required_class_id=full_witness_class_id(x_plus),
            )
            for index in range(3)
        )
        prefixes = []
        admissibilities = []
        cuts = []
        for arm_index in range(7):
            cut_id = identifier(f"audit-cut:{arm_index}")
            cut_operation_id = identifier(f"audit-entrance:{arm_index}")
            source_present = (
                (source_rows[-1], source_rows[-2])
                if arm_index == 6 else (source_rows[-1],)
            )
            cuts.append(SimpleNamespace(
                cut_id=cut_id, operation_id=cut_operation_id,
                source_present=source_present,
                a_plus_witness=a_plus,
            ))
            occurrences = []
            for ordinal, binding in enumerate(source_rows[:-1]):
                if arm_index == 6 and binding.witness.column == PROTECTED_M_COLUMN:
                    continue
                occurrences.append(RelativeOccurrence.create(
                    instance_ordinal=ordinal,
                    witness=binding.witness,
                    owners=binding.owners,
                    origin="named_source",
                    operation_id=None,
                    provenance_ids=(),
                ))
            occurrences.append(RelativeOccurrence.create(
                instance_ordinal=0, witness=x_plus,
                owners=(f"formal:{arm_index}",),
                origin="A_expansion", operation_id=expansion_id,
                provenance_ids=(),
            ))
            if arm_index:
                cooutput = fake_witness(
                    f"audit-cooutput:{arm_index}",
                    ((50 + arm_index, 1),), column=50 + arm_index,
                )
                occurrences.append(RelativeOccurrence.create(
                    instance_ordinal=0, witness=cooutput,
                    owners=(f"formal:{arm_index}",),
                    origin="arm_cooutput", operation_id=cut_operation_id,
                    provenance_ids=(),
                ))
            occurrence_rows = tuple(sorted(occurrences, key=lambda row: (
                row.witness.term_key, full_witness_class_id(row.witness),
                row.instance_ordinal, row.occurrence_id,
            )))
            state_id = identifier(f"audit-prefix:{arm_index}")
            prefixes.append(SimpleNamespace(
                arm_id=cut_id,
                state_id=state_id,
                formal_obligation=SimpleNamespace(
                    obligation_id=identifier(f"audit-obligation:{arm_index}"),
                    formal_owner_id=f"formal:{arm_index}",
                    entrance_operation_id=cut_operation_id,
                ),
                live_occurrences=occurrence_rows,
                boundary_entries=(), goal_pairs=(),
                conditional_tensor_entries=term_sum(tuple(
                    row.witness for row in occurrence_rows
                )),
            ))
            source_protected = tuple(sorted((
                (row.witness, tuple(row.owners)) for row in source_rows
                if row.witness.column in {
                    *PROTECTED_ANCHOR_COLUMNS, PROTECTED_M_COLUMN,
                }
            ), key=lambda row: row[0].column))
            post_protected = tuple(sorted((
                (row.witness, tuple(row.owners)) for row in occurrence_rows
                if row.witness.column in {
                    *PROTECTED_ANCHOR_COLUMNS, PROTECTED_M_COLUMN,
                }
            ), key=lambda row: row[0].column))
            blocked = arm_index == 6
            admissibilities.append(PrefixAdmissibility.create(
                arm_id=cut_id, prefix_state_id=state_id,
                entrance_operation_id=cut_operation_id,
                source_protected_bindings=source_protected,
                post_protected_bindings=post_protected,
                changed_protected_columns=(
                    (PROTECTED_M_COLUMN,) if blocked else ()
                ),
                status="context_blocked" if blocked else "admissible",
                reason=("protected_m_consumed_by_entrance"
                        if blocked else "ready"),
            ))
        foundation = SimpleNamespace(
            source_state=SimpleNamespace(
                view=SimpleNamespace(terms=source_rows),
            ),
            direct_a_expansion_operation_id=expansion_id,
            repair_operation_id=repair_id,
            operation_by_id={expansion_id: expansion, repair_id: repair},
        )
        interface = SimpleNamespace(
            foundation=foundation,
            source_cut_atlas=SimpleNamespace(cuts=tuple(cuts)),
            prefixes=tuple(prefixes),
            prefix_admissibilities=tuple(admissibilities),
            consumer_operands=consumers,
        )
        rows = audit_arm_contexts(interface)
        self.assertEqual(len(rows), 7)
        self.assertEqual(sum(len(row.companion_audits) for row in rows), 21)
        self.assertEqual(
            sorted(len(row.cooutput_occurrence_ids) for row in rows),
            [0, 1, 1, 1, 1, 1, 1],
        )
        self.assertTrue(all(
            len(row.protected_anchor_occurrence_ids) == 7
            and row.exact_729_replay
            for row in rows
        ))
        self.assertEqual(
            sorted(len(row.protected_m_occurrence_ids) for row in rows),
            [0, 1, 1, 1, 1, 1, 1],
        )
        self.assertEqual(
            sorted(row.prefix_admissibility_status for row in rows),
            ["admissible"] * 6 + ["context_blocked"],
        )


if __name__ == "__main__":
    unittest.main()
