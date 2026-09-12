#!/usr/bin/env python3
"""Hostile occurrence and authority controls for Plan 27 replay."""

from __future__ import annotations

from contextlib import closing
import unittest
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from test_plan26_replay import _domain, _operation
from u3_branch import stable_digest
from u3_plan26_replay import GroundedOccurrence
from u3_plan27_replay import (
    Plan27ReplayError, _binding_choices, compile_plan27_replay,
    compile_plan27_replay_spooled,
)
from u3_plan27_schedule import CancellationEdge, OperationSlot


def _unit(label: str, operation, *, kind: str = "operation", resources=()):
    return SimpleNamespace(
        unit_id=operation.operation_id, operation=operation, kind=kind,
        member_slot_ids=(label,), resource_ids=tuple(resources),
    )


def _presentation(
    handoff, *, authority: str, label: str, units=(), order=(),
    required=None, produced=None,
):
    target = handoff.target_witness
    collapsed = handoff.collapsed_operation
    r2 = next(row for row in collapsed.required_terms if row != target)
    x = collapsed.produced_terms[0]
    relation = _operation(label + ":G", (x,), (target, r2))
    if required is None:
        required = (x,)
    if produced is None:
        produced = (target, r2)
    if not units and authority == "sequential":
        units = (_unit("G", relation),)
        order = (relation.operation_id,)
    return SimpleNamespace(
        presentation_id=stable_digest(("plan27-presentation", label)),
        relation_id=relation.operation_id,
        demand_id=stable_digest(("plan27-demand", label)),
        authority=authority, execution_units=tuple(units), order=tuple(order),
        external_required_terms=tuple(required),
        external_produced_terms=tuple(produced),
        target_producer_relation_id=relation.operation_id,
    )


def _atlas(*presentations):
    return SimpleNamespace(
        presentations=tuple(presentations), complete=True, cursor=None,
        atlas_id=stable_digest((
            "plan27-presentation-atlas",
            tuple(row.presentation_id for row in presentations),
        )),
    )


def _dual_defect_empty_pair_presentation(handoff):
    """Return an exact exterior with both a missing input and target loss."""

    target = handoff.target_witness
    collapsed = handoff.collapsed_operation
    r2 = next(row for row in collapsed.required_terms if row != target)
    x = collapsed.produced_terms[0]
    g_operation = _operation(
        "plan27-dual-defect-G", (x,), (target, r2),
    )
    inverse = _operation(
        "plan27-dual-defect-inverse", (target, r2), (x,),
    )
    target_identity = _operation(
        "plan27-dual-defect-C2", (target,), (target,),
    )
    g = OperationSlot.create(role="G", operation=g_operation)
    c1 = OperationSlot.create(
        role="C1", operation=inverse,
        service_id=stable_digest("plan27-dual-defect-C1"),
        execution_ordinal=1,
    )
    c2 = OperationSlot.create(
        role="C2", operation=target_identity,
        service_id=stable_digest("plan27-dual-defect-C2-service"),
        execution_ordinal=2,
    )
    edges = (
        CancellationEdge.create(
            next(row for row in g.produced_ports if row.witness == target),
            next(row for row in c1.required_ports if row.witness == target),
        ),
        CancellationEdge.create(
            next(row for row in g.produced_ports if row.witness == r2),
            next(row for row in c1.required_ports if row.witness == r2),
        ),
        CancellationEdge.create(
            c1.produced_ports[0], g.required_ports[0],
        ),
    )
    empty_pair = SimpleNamespace(
        unit_id=stable_digest("plan27-dual-defect-empty-pair"),
        kind="atomic_component", required_terms=(), produced_terms=(),
        member_slot_ids=(g.slot_id, c1.slot_id), resource_ids=(),
    )
    c2_unit = _unit(c2.slot_id, c2.operation)
    return SimpleNamespace(
        presentation_id=stable_digest("plan27-dual-defect-presentation"),
        relation_id=g_operation.operation_id,
        demand_id=stable_digest("plan27-dual-defect-demand"),
        authority="atomic_pair_plus_service",
        operation_slots=(g, c1, c2), cancellation_edges=edges,
        execution_units=(empty_pair, c2_unit),
        order=(empty_pair.unit_id, c2_unit.unit_id),
        external_required_terms=(target,),
        external_produced_terms=(target,),
        target_external_multiplicity=1, target_from_g=False,
        target_producer_relation_id=g_operation.operation_id,
        first_service_essential=False, second_service_essential=False,
    )


def _target_valid_missing_presentation(handoff):
    """Return an exact target-valid exterior absent from the frozen source."""

    target = handoff.target_witness
    presentation = _presentation(
        handoff, authority="sequential", label="target-valid-missing",
        required=(target,), produced=(target,),
    )
    presentation.target_external_multiplicity = 1
    presentation.target_from_g = True
    presentation.first_service_essential = True
    presentation.second_service_essential = True
    presentation.component_rooted = True
    presentation.ownerless_component = False
    return presentation


class Plan27ReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.handoff, _shell, _connectors = _domain()

    def test_sequential_materialization_enters_exactly_twelve_old_tails(self) -> None:
        row = _presentation(self.handoff, authority="sequential", label="seq")
        atlas = compile_plan27_replay(self.handoff, _atlas(row))
        self.assertEqual(atlas.source_ready_count, 1)
        self.assertEqual(atlas.materialized_count, 1)
        self.assertEqual(atlas.k4_commit_count, 1)
        self.assertEqual(atlas.success_count, 12)
        self.assertEqual(len(atlas.continuations), 12)
        prefix = atlas.prefix_replays[0]
        target = next(item for item in prefix.checkpoint.occurrences
                      if item.occurrence_id == prefix.target_occurrence_id)
        self.assertEqual(target.producer_id, row.relation_id)
        self.assertTrue(prefix.protected_m_preserved)

    def test_fully_atomic_authority_is_not_promoted_to_sequential(self) -> None:
        row = _presentation(
            self.handoff, authority="fully_atomic", label="fused",
        )
        # Fully atomic rows intentionally carry no execution units: replay
        # constructs one exact exterior unit, never three sequential ones.
        row.execution_units = ()
        atlas = compile_plan27_replay(self.handoff, _atlas(row))
        self.assertEqual(atlas.materialized_count, 1)
        prefix = atlas.prefix_replays[0]
        self.assertEqual(prefix.authority, "fully_atomic")
        # There is one authority-bearing execution stage followed by the
        # no-op formal materialization checkpoint.  The latter cannot turn a
        # fused unit into a sequential derivation.
        self.assertEqual(len(prefix.stages), 2)
        self.assertEqual(prefix.stages[0].name, "fully_atomic")
        self.assertEqual(prefix.stages[1].name, "materialize")
        self.assertEqual(
            atlas.authority_counts["fully_atomic"]["success_routes"], 12,
        )
        self.assertEqual(
            atlas.authority_counts["sequential"]["success_routes"], 0,
        )

    def test_atomic_pair_requires_two_authority_preserving_units(self) -> None:
        row = _presentation(
            self.handoff, authority="atomic_pair_plus_service",
            label="pair-missing-units",
        )
        row.execution_units = ()
        with self.assertRaisesRegex(Plan27ReplayError, "omitted.*execution units"):
            compile_plan27_replay(self.handoff, _atlas(row))

    def test_consuming_and_recreating_protected_m_does_not_preserve_it(self) -> None:
        protected = self.handoff.protected_m_witness
        target = self.handoff.target_witness
        collapsed = self.handoff.collapsed_operation
        r2 = next(row for row in collapsed.required_terms if row != target)
        x = collapsed.produced_terms[0]
        touch = _operation("plan27-touch-protected", (protected,), (protected,))
        relation = _operation("plan27-protected-G", (x,), (target, r2))
        presentation = SimpleNamespace(
            presentation_id=stable_digest("plan27-protected-presentation"),
            relation_id=relation.operation_id,
            demand_id=stable_digest("plan27-protected-demand"),
            authority="sequential",
            execution_units=(
                _unit("C1", touch), _unit("G", relation),
            ),
            order=(touch.operation_id, relation.operation_id),
            external_required_terms=(protected, x),
            external_produced_terms=(protected, target, r2),
            target_producer_relation_id=relation.operation_id,
        )
        atlas = compile_plan27_replay(self.handoff, _atlas(presentation))
        self.assertEqual(atlas.source_ready_count, 1)
        self.assertEqual(atlas.materialized_count, 0)
        self.assertEqual(
            atlas.prefix_replays[0].first_failure,
            "occurrence_or_resource_application_failed",
        )
        self.assertEqual(atlas.continuations, ())

    def test_repeated_requirements_enumerate_distinct_occurrence_bindings(self) -> None:
        witness = self.handoff.protected_m_witness
        rows = tuple(GroundedOccurrence.create(
            witness=witness, owners=(f"owner:{ordinal}",), origin="test",
            producer_id=stable_digest("plan27-binding-source"), ordinal=ordinal,
        ) for ordinal in range(3))
        choices = _binding_choices(rows, (witness, witness))
        self.assertEqual(len(choices), 3)
        self.assertTrue(all(len({row.occurrence_id for row in choice}) == 2
                            for choice in choices))

    def test_supplier_linear_resource_cannot_be_reused(self) -> None:
        target = self.handoff.target_witness
        collapsed = self.handoff.collapsed_operation
        r2 = next(row for row in collapsed.required_terms if row != target)
        x = collapsed.produced_terms[0]
        identity = _operation("plan27-resource-identity", (x,), (x,))
        relation = _operation("plan27-resource-G", (x,), (target, r2))
        resource = stable_digest("plan27-linear-resource")
        presentation = SimpleNamespace(
            presentation_id=stable_digest("plan27-resource-presentation"),
            relation_id=relation.operation_id,
            demand_id=stable_digest("plan27-resource-demand"),
            authority="sequential",
            execution_units=(
                _unit("C1", identity, resources=(resource,)),
                _unit("G", relation, resources=(resource,)),
            ),
            order=(identity.operation_id, relation.operation_id),
            external_required_terms=(x,),
            external_produced_terms=(target, r2),
        )
        atlas = compile_plan27_replay(self.handoff, _atlas(presentation))
        self.assertEqual(atlas.source_ready_count, 1)
        self.assertEqual(atlas.materialized_count, 0)
        self.assertEqual(atlas.continuations, ())

    def test_deletable_service_is_not_in_structural_source_population(self) -> None:
        presentation = _presentation(
            self.handoff, authority="sequential", label="spectator",
        )
        presentation.first_service_essential = False
        atlas = compile_plan27_replay(self.handoff, _atlas(presentation))
        self.assertEqual(atlas.source_ready_count, 0)
        self.assertEqual(atlas.materialized_count, 0)
        self.assertEqual(
            atlas.prefix_replays[0].first_failure,
            "disconnected_or_deletable_spectator",
        )

    def test_service_target_recreation_is_classified_not_a_replay_abort(self) -> None:
        target = self.handoff.target_witness
        collapsed = self.handoff.collapsed_operation
        r2 = next(row for row in collapsed.required_terms if row != target)
        x = collapsed.produced_terms[0]
        g_operation = _operation(
            "plan27-target-recreation-G", (x,), (target, r2),
        )
        target_identity = _operation(
            "plan27-target-recreation-service", (target,), (target,),
        )
        x_identity = _operation(
            "plan27-target-recreation-upstream", (x,), (x,),
        )
        g = OperationSlot.create(role="G", operation=g_operation)
        c1 = OperationSlot.create(
            role="C1", operation=target_identity,
            service_id=stable_digest("plan27-target-recreation-C1"),
            execution_ordinal=1,
        )
        c2 = OperationSlot.create(
            role="C2", operation=x_identity,
            service_id=stable_digest("plan27-target-recreation-C2"),
            execution_ordinal=2,
        )
        target_edge = CancellationEdge.create(
            next(row for row in g.produced_ports if row.witness == target),
            c1.required_ports[0],
        )
        x_edge = CancellationEdge.create(
            c2.produced_ports[0], g.required_ports[0],
        )
        units = tuple(
            _unit(slot.slot_id, slot.operation)
            for slot in (c2, g, c1)
        )
        presentation = SimpleNamespace(
            presentation_id=stable_digest(
                "plan27-target-recreation-presentation"
            ),
            relation_id=g_operation.operation_id,
            demand_id=stable_digest("plan27-target-recreation-demand"),
            authority="sequential", operation_slots=(g, c1, c2),
            cancellation_edges=(target_edge, x_edge),
            execution_units=units,
            order=tuple(row.unit_id for row in units),
            external_required_terms=(x,),
            external_produced_terms=(target, r2),
            target_producer_relation_id=g_operation.operation_id,
            # The replay must reconstruct literal external-port provenance;
            # this forged producer flag may not bless a recreated target.
            target_from_g=True, first_service_essential=True,
            second_service_essential=True,
        )
        atlas = compile_plan27_replay(self.handoff, _atlas(presentation))
        self.assertEqual(atlas.source_ready_count, 0)
        self.assertEqual(atlas.materialized_count, 0)
        self.assertEqual(
            atlas.prefix_replays[0].first_failure,
            "target_provenance_or_multiplicity",
        )

    def test_empty_inverse_atomic_pair_is_classified_before_unit_decode(self) -> None:
        target = self.handoff.target_witness
        collapsed = self.handoff.collapsed_operation
        r2 = next(row for row in collapsed.required_terms if row != target)
        x = collapsed.produced_terms[0]
        g_operation = _operation(
            "plan27-empty-pair-G", (x,), (target, r2),
        )
        inverse = _operation(
            "plan27-empty-pair-inverse", (target, r2), (x,),
        )
        identity = _operation("plan27-empty-pair-C2", (x,), (x,))
        g = OperationSlot.create(role="G", operation=g_operation)
        c1 = OperationSlot.create(
            role="C1", operation=inverse,
            service_id=stable_digest("plan27-empty-pair-C1"),
            execution_ordinal=1,
        )
        c2 = OperationSlot.create(
            role="C2", operation=identity,
            service_id=stable_digest("plan27-empty-pair-C2-service"),
            execution_ordinal=2,
        )
        edges = (
            CancellationEdge.create(
                next(row for row in g.produced_ports
                     if row.witness == target),
                next(row for row in c1.required_ports
                     if row.witness == target),
            ),
            CancellationEdge.create(
                next(row for row in g.produced_ports if row.witness == r2),
                next(row for row in c1.required_ports if row.witness == r2),
            ),
            CancellationEdge.create(
                c1.produced_ports[0], g.required_ports[0],
            ),
        )
        empty_pair = SimpleNamespace(
            unit_id=stable_digest("plan27-empty-pair-unit"),
            kind="atomic_component", required_terms=(), produced_terms=(),
            member_slot_ids=(g.slot_id, c1.slot_id), resource_ids=(),
        )
        c2_unit = _unit(c2.slot_id, c2.operation)
        presentation = SimpleNamespace(
            presentation_id=stable_digest("plan27-empty-pair-presentation"),
            relation_id=g_operation.operation_id,
            demand_id=stable_digest("plan27-empty-pair-demand"),
            authority="atomic_pair_plus_service",
            operation_slots=(g, c1, c2), cancellation_edges=edges,
            execution_units=(empty_pair, c2_unit),
            order=(empty_pair.unit_id, c2_unit.unit_id),
            external_required_terms=(x,), external_produced_terms=(x,),
            target_producer_relation_id=g_operation.operation_id,
            target_from_g=True, first_service_essential=False,
            second_service_essential=False,
        )
        atlas = compile_plan27_replay(self.handoff, _atlas(presentation))
        self.assertEqual(atlas.source_ready_count, 0)
        self.assertEqual(atlas.materialized_count, 0)
        self.assertEqual(
            atlas.prefix_replays[0].first_failure,
            "target_provenance_or_multiplicity",
        )

    def test_target_port_loss_precedes_phase_four_missing_source(self) -> None:
        presentation = _dual_defect_empty_pair_presentation(self.handoff)
        atlas = compile_plan27_replay(self.handoff, _atlas(presentation))
        self.assertEqual(atlas.source_ready_count, 0)
        self.assertEqual(atlas.materialized_count, 0)
        prefix = atlas.prefix_replays[0]
        self.assertEqual(
            prefix.first_failure, "target_provenance_or_multiplicity",
        )
        self.assertEqual(prefix.missing_witness_ids, ())
        self.assertEqual(prefix.stages, ())

    def test_target_valid_missing_exterior_stops_at_phase_four_entry(self) -> None:
        presentation = _target_valid_missing_presentation(self.handoff)
        atlas = compile_plan27_replay(self.handoff, _atlas(presentation))
        prefix = atlas.prefix_replays[0]
        self.assertEqual(
            prefix.first_failure, "external_source_prerequisite_absent",
        )
        self.assertEqual(
            prefix.missing_witness_ids,
            (self.handoff.target_witness.term_sha256,),
        )
        self.assertEqual(prefix.stages, ())

    def test_spooled_replay_is_lazy_and_identity_exact(self) -> None:
        presentation = _presentation(
            self.handoff, authority="sequential", label="spooled-parity",
        )
        presentation_atlas = _atlas(presentation)
        memory = compile_plan27_replay(self.handoff, presentation_atlas)
        with TemporaryDirectory() as directory:
            path = Path(directory) / "replay.sqlite3"
            spooled = compile_plan27_replay_spooled(
                self.handoff, presentation_atlas, spool_path=str(path),
            )
            self.assertEqual(spooled.atlas_id, memory.atlas_id)
            self.assertEqual(
                spooled.to_data()["prefix_rows_sha256"],
                memory.to_data()["prefix_rows_sha256"],
            )
            self.assertEqual(
                [row.replay_id for row in spooled.prefix_replays],
                [row.replay_id for row in memory.prefix_replays],
            )
            parent_rows = tuple(
                spooled.prefix_replays.iter_parent(
                    presentation.presentation_id,
                )
            )
            self.assertEqual(len(parent_rows), 1)
            with closing(sqlite3.connect(path)) as connection:
                columns = {str(row[1]) for row in connection.execute(
                    "PRAGMA table_info(prefix_replays)"
                )}
                self.assertNotIn("payload", columns)
                self.assertNotIn("data_blob", columns)
                connection.execute(
                    "UPDATE prefix_replays SET branch_ordinal=99"
                )
                connection.commit()
            with self.assertRaisesRegex(
                Plan27ReplayError, "branch coordinate",
            ):
                tuple(spooled.prefix_replays)
            with closing(sqlite3.connect(path)) as connection:
                connection.execute(
                    "UPDATE prefix_replays SET branch_ordinal=0,"
                    "authority='fully_atomic'"
                )
                connection.commit()
            with self.assertRaisesRegex(Plan27ReplayError, "authority"):
                tuple(spooled.prefix_replays)
            spooled.close()
            self.assertTrue(path.exists())  # caller-owned lifecycle


if __name__ == "__main__":
    unittest.main()
