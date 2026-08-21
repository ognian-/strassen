#!/usr/bin/env python3
"""Focused occurrence and temporal replays for Plan 26."""

from __future__ import annotations

import unittest
from types import SimpleNamespace

from exact_linalg import Z
from plan22_records import SourceOwnerBinding
from tensor_scheme import MatrixFormat, RankOneTerm
from u3_branch import stable_digest
from u3_plan18_cover import witness_from_rank_one
from u3_plan23_synthesis import affine_signing_classes
from u3_plan26_connectors import compile_connector_atlas
from u3_plan26_replay import (
    GroundedOccurrence, _select, compile_grounding_replay_atlas,
)
from u3_plan26_shell import compile_literal_shell


CORNER = ((0, 1), (0, 1), (0, 2))


def _witness(term: object):
    return witness_from_rank_one(
        term.column_index,
        RankOneTerm(MatrixFormat(3, 3, 3).tensor_space(Z), term.factors),
    )


def _operation(label: str, required, produced):
    key = lambda row: (row.term_key, row.term_sha256)
    return SimpleNamespace(
        operation_id=stable_digest(("plan26-replay", label)),
        required_terms=tuple(sorted(required, key=key)),
        produced_terms=tuple(sorted(produced, key=key)),
    )


def _domain():
    signing = affine_signing_classes(0, CORNER)[0]
    terms = signing.terms
    plus = tuple(row for row in terms if row.presentation_sign == 1)
    if len(plus) != 2:
        terms = tuple(row.with_presentation_sign(-row.presentation_sign)
                      for row in terms)
        plus = tuple(row for row in terms if row.presentation_sign == 1)
    target, r2 = tuple(_witness(row) for row in plus)
    x = _witness(next(row for row in terms if row.presentation_sign == -1))
    collapsed = _operation("collapsed", (target, r2), (x,))
    inverse = _operation("inverse", (x,), (target, r2))
    q = witness_from_rank_one(
        x.column,
        RankOneTerm(MatrixFormat(3, 3, 3).tensor_space(Z), (
            tuple(-value for value in x.factors[0]),
            tuple(-value for value in x.factors[1]), x.factors[2],
        )),
    )
    charts = tuple(_operation(f"chart:{i}", (x,), (q,)) for i in range(4))
    repair = _operation("repair", (q,), (q,))
    protected = None
    occupied = {target.column, r2.column, x.column}
    for index in range(1, 20):
        for row in affine_signing_classes(index, CORNER)[0].terms:
            candidate = _witness(row)
            if candidate.column not in occupied:
                protected = candidate
                break
        if protected is not None:
            break
    assert protected is not None
    bindings = tuple(sorted((
        SourceOwnerBinding(x, ("seed:x",), "synthetic"),
        SourceOwnerBinding(protected, ("seed:m",), "synthetic"),
    ), key=lambda row: (row.witness.term_key, row.witness.term_sha256)))
    contexts = []
    resources = {}
    operands = []
    for chart in charts:
        resource = stable_digest((chart.operation_id, "resource"))
        resources[chart.operation_id] = (resource,)
        operands.append(SimpleNamespace(
            operation_id=chart.operation_id,
            chart_resources=SimpleNamespace(resource_ids=(resource,)),
        ))
        for mode in ("R_then_X", "X_then_R", "atomic"):
            contexts.append(SimpleNamespace(
                context_id=stable_digest((chart.operation_id, mode)),
                chart_operation_id=chart.operation_id, mode=mode,
            ))
    service = SimpleNamespace(
        service_id=stable_digest("plan26-inverse-service"), operation=inverse,
        provenance_ids=(),
    )
    formal_obligation = SimpleNamespace(
        witness=target, formal_owner_id="formal-hole:synthetic",
    )
    arms = tuple(stable_digest(("plan26-control-arm", index))
                 for index in range(6))
    control_prefixes = tuple(SimpleNamespace(
        arm_id=arm_id,
        state_id=stable_digest(("plan26-control-prefix", arm_id)),
        live_occurrences=bindings,
        formal_obligation=formal_obligation,
    ) for arm_id in arms)
    roots = []
    controls = []
    for pair_index in range(12):
        chart = charts[pair_index % len(charts)]
        for mode in ("R_then_X", "X_then_R"):
            root_id = stable_digest(("plan26-control-root", pair_index, mode))
            roots.append(SimpleNamespace(
                root_id=root_id, mode=mode,
                consumer_operation_id=collapsed.operation_id,
                chart_operation_id=chart.operation_id,
            ))
            for arm_id in arms:
                controls.append(SimpleNamespace(
                    control_id=stable_digest((
                        "plan26-control", arm_id, root_id,
                    )),
                    arm_id=arm_id, mode=mode,
                    consumer_operation_id=collapsed.operation_id,
                    chart_operation_id=chart.operation_id,
                    expected_failure="required_exact_source_absent",
                ))
    controls = tuple(sorted(controls, key=lambda row: row.control_id))
    roots = tuple(sorted(roots, key=lambda row: row.root_id))
    handoff = SimpleNamespace(
        handoff_id=stable_digest("plan26-replay-handoff"),
        cut_id=stable_digest("plan26-replay-cut"), target_witness=target,
        minimum_overlap_word="221", supporting_corners=(CORNER,),
        source_owner_bindings=bindings, protected_m_witness=protected,
        protected_m_owner="seed:m",
        protected_source_occurrence_id=stable_digest(
            "plan26-protected-source",
        ),
        protected_source_occurrence=SimpleNamespace(
            occurrence_id=stable_digest("plan26-protected-source"),
            witness=protected, owners=("seed:m",), origin="named_source",
        ),
        source_future_id=stable_digest("plan26-source-future"),
        source_state_id=stable_digest("plan26-source-state"),
        source_core_id="synthetic-core", source_lane="synthetic-lane",
        source_boundary_entries=(), source_goal_pairs=(),
        source_peak_weight=len(bindings),
        formal_owner_id="formal-hole:synthetic",
        formal_obligation=formal_obligation,
        collapsed_operation=collapsed, chart_operations=charts,
        repair_operation=repair, repair_input_witness=q,
        contexts=tuple(contexts), services=(service,),
        chart_operands=tuple(operands),
        owner_no_go=SimpleNamespace(
            monotone_owner_union=True,
            singleton_restoration_impossible=True,
            induction_rule=(
                "output_owners_are_exact_union_of_consumed_component_owners"
            ),
            introduced_owner_ids=("formal-hole:synthetic",),
            proof_path_operation_ids=(collapsed.operation_id,),
        ),
        expanded_operations=(collapsed,),
        plan25_formal_controls=controls,
        plan25_control_operations=(collapsed, *charts),
        plan25_control_prefixes=control_prefixes,
        plan25_reclassification_roots=roots,
    )
    shell = compile_literal_shell(handoff)
    connectors = compile_connector_atlas(handoff, shell)
    return handoff, shell, connectors


class Plan26ReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.handoff, cls.shell, cls.connectors = _domain()
        cls.atlas = compile_grounding_replay_atlas(
            cls.handoff, cls.shell, cls.connectors,
        )

    def test_literal_target_is_committed_before_k4(self) -> None:
        self.assertTrue(self.atlas.replays)
        row = next(item for item in self.atlas.replays
                   if item.coordinate_success)
        names = tuple(stage.name for stage in row.stages)
        self.assertEqual(names[:4], ("atom", "collapsed_k4", "chart", "repair"))
        self.assertTrue(row.materialized)
        self.assertTrue(row.k4_committed)
        self.assertIsNotNone(row.target_occurrence_id)

    def test_twelve_contexts_preserve_protected_occurrence(self) -> None:
        self.assertEqual(len(self.atlas.replays), 12)
        self.assertEqual(self.atlas.route_success_count, 12)
        self.assertTrue(all(row.protected_m_preserved
                            for row in self.atlas.replays))
        self.assertEqual(self.atlas.success_count, 12)

    def test_controls_are_replayed_not_declared(self) -> None:
        control = self.atlas.controls
        self.assertTrue(control.expanded_tensor_equal)
        self.assertTrue(control.expanded_owner_no_go)
        self.assertEqual(
            control.inverse_is_circular,
            all(row.downstream_only for row in control.inverse_rows),
        )
        self.assertEqual(control.inverse_context_control_count, 12)
        self.assertEqual(control.formal_absence_control_count, 144)
        self.assertEqual(control.formal_reclassification_count, 24)
        self.assertEqual(len(control.formal_rows), 168)
        baseline = tuple(row for row in control.formal_rows
                         if row.control_kind == "plan25_arm_baseline")
        reclassified = tuple(row for row in control.formal_rows
                             if row.control_kind.endswith("reclassification"))
        self.assertEqual(len(baseline), 144)
        self.assertEqual(len(reclassified), 24)
        self.assertTrue(all(row.replayed for row in baseline))
        self.assertTrue(all(row.materialized_replayed
                            for row in reclassified))

    def test_repeated_required_witnesses_consume_distinct_occurrences(self) -> None:
        witness = self.handoff.protected_m_witness
        rows = tuple(GroundedOccurrence.create(
            witness=witness, owners=(f"owner-{ordinal}",), origin="test",
            producer_id=stable_digest("test-source"), ordinal=ordinal,
        ) for ordinal in range(2))
        selected, missing, ambiguous = _select(rows, (witness, witness))
        self.assertEqual(len(selected), 2)
        self.assertEqual(missing, ())
        self.assertEqual(ambiguous, ())

    def test_inverse_timing_control_does_not_forge_a_source_state(self) -> None:
        empty_connectors = SimpleNamespace(
            complete=True, joins=(),
            atlas_id=stable_digest("plan26-empty-connector-atlas"),
        )
        atlas = compile_grounding_replay_atlas(
            self.handoff, self.shell, empty_connectors,
        )
        rows = atlas.controls.inverse_rows
        self.assertEqual(len(rows), 12)
        self.assertEqual(
            atlas.controls.inverse_is_circular,
            all(row.downstream_only for row in rows),
        )
        self.assertTrue(all(row.join_id is None for row in rows))
        self.assertTrue(all(row.timing_basis == "collapsed_output_control"
                            for row in rows))
        self.assertTrue(all(row.post_k_ready for row in rows))


if __name__ == "__main__":
    unittest.main()
