#!/usr/bin/env python3
"""Focused variable-node occurrence replays for Plan 28."""

from __future__ import annotations

from types import SimpleNamespace
import unittest
from unittest.mock import patch

from test_plan26_replay import _domain, _operation
from u3_branch import stable_digest
from u3_plan28_replay import Plan28ReplayError, replay_bridge
from u3_plan28_replay import _apply_unit as original_apply_unit


def _node(label: str, operation: object, *, resource: str | None = None):
    return SimpleNamespace(
        unit_id=getattr(operation, "operation_id"), operation=operation,
        kind=label, member_slot_ids=(getattr(operation, "operation_id"),),
        resource_ids=() if resource is None else (resource,),
    )


class Plan28ReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.handoff, _shell, _connectors = _domain()
        cls.target = cls.handoff.target_witness
        cls.r2 = next(row for row in cls.handoff.collapsed_operation.required_terms
                      if row != cls.target)
        cls.x = cls.handoff.collapsed_operation.produced_terms[0]

    def _bridge(self, nodes, target_node):
        return SimpleNamespace(
            bridge_id=stable_digest(("plan28-test-bridge", tuple(
                row.unit_id for row in nodes
            ))),
            relation_id=target_node.operation.operation_id,
            demand_id=stable_digest("plan28-test-demand"),
            target_node_id=target_node.unit_id,
            execution_nodes=tuple(nodes),
            execution_order=tuple(row.unit_id for row in nodes),
        )

    def test_four_node_prefix_enters_unchanged_twelve_context_tail(self) -> None:
        suppliers = tuple(_node(f"supplier-{index}", _operation(
            f"plan28-identity-{index}", (self.x,), (self.x,),
        )) for index in range(3))
        operation = _operation(
            "plan28-target-G", (self.x,), (self.target, self.r2),
        )
        g = _node("G", operation)
        replay = replay_bridge(self.handoff, self._bridge((*suppliers, g), g))
        self.assertEqual(len(replay.prefixes), 1)
        self.assertTrue(replay.prefixes[0].materialized)
        self.assertEqual(len(replay.continuations), 12)
        self.assertTrue(all(row.coordinate_success
                            for row in replay.continuations))
        # The synthetic fixture preserves a smaller tensor, so it must not be
        # mislabeled as a literal M3/729 replay.
        self.assertFalse(replay.source_tensor_is_m3)
        self.assertFalse(replay.all_coordinate_successes_replay_729)
        self.assertFalse(replay.branch_exhausted)
        self.assertTrue(replay.search_complete)
        self.assertFalse(replay.resource_exhausted)
        self.assertIsNone(replay.resource_exit_kind)

    def test_branch_truncation_is_a_producer_visible_resource_exit(self) -> None:
        operation = _operation(
            "plan28-branch-cap-G", (self.x,), (self.target, self.r2),
        )
        g = _node("G", operation)

        def duplicated(*args, **kwargs):
            rows = tuple(original_apply_unit(*args, **kwargs))
            return iter((*rows, *rows))

        with patch("u3_plan28_replay._apply_unit", side_effect=duplicated):
            replay = replay_bridge(
                self.handoff, self._bridge((g,), g), max_branches=1,
            )
        self.assertTrue(replay.branch_exhausted)
        self.assertFalse(replay.search_complete)
        self.assertTrue(replay.resource_exhausted)
        self.assertEqual(replay.resource_exit_kind, "replay_branch_limit")
        self.assertTrue(replay.to_data()["resource_exhausted"])

    def test_reused_linear_resource_stops_at_application_gate(self) -> None:
        resource = stable_digest("plan28-test-linear-resource")
        first = _node("supplier-0", _operation(
            "plan28-resource-first", (self.x,), (self.x,),
        ), resource=resource)
        second = _node("supplier-1", _operation(
            "plan28-resource-second", (self.x,), (self.x,),
        ), resource=resource)
        g = _node("G", _operation(
            "plan28-resource-G", (self.x,), (self.target, self.r2),
        ))
        replay = replay_bridge(self.handoff, self._bridge((first, second, g), g))
        self.assertFalse(replay.prefixes[0].source_ready)
        self.assertEqual(replay.prefixes[0].first_failure,
                         "occurrence_or_resource_application_failed")
        self.assertEqual(replay.continuations, ())

    def test_target_from_non_g_node_is_rejected(self) -> None:
        producer = _node("supplier", _operation(
            "plan28-wrong-target-producer", (self.x,),
            (self.target, self.r2),
        ))
        g = _node("G", _operation(
            "plan28-fake-G", (self.r2,), (self.r2,),
        ))
        with self.assertRaisesRegex(
            Plan28ReplayError, "target node does not literally bind",
        ):
            replay_bridge(self.handoff, self._bridge((producer, g), g))


if __name__ == "__main__":
    unittest.main()
