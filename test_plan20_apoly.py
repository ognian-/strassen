#!/usr/bin/env python3
"""Definitive read-only independent replay for the Plan-20 campaign."""

from __future__ import annotations

from copy import deepcopy
import unittest

from plan20_apoly_check import (
    Plan20ApolyCheckError, _apply_independent_operation,
    _canonical_action_registry, _independent_image, _literal_registries,
    _live_from_state, _replay_compact_recipe, _require, apoly_report,
)
from plan20_fixture_data import component_fixture
from plan20_environment import environment_snapshot
from u3_branch import stable_digest


class Plan20ApolyReplayTests(unittest.TestCase):
    """Build the finite locus once, then inspect its independent controls."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.environment_before = environment_snapshot()
        from u3_plan20_component import compile_component_campaign
        from u3_plan20_ports import compile_effect_atlas
        from u3_plan20_search import compile_microclosure

        cls.components = compile_component_campaign()
        states = cls.components.global_replay.retained_states
        tied_futures = set(cls.components.global_replay.endpoint_future_ids)
        cls.effects = compile_effect_atlas(
            tuple(row for row in states if row.future_id in tied_futures),
            ancestry_states=tuple(row for row in states
                                  if row.future_id not in tied_futures),
            components=cls.components.tied_components,
            source_component_memberships=(
                cls.components.source_component_memberships
            ),
        )
        cls.search = compile_microclosure(cls.components, cls.effects)
        cls.report = apoly_report(
            component_campaign=cls.components,
            effect_atlas=cls.effects,
            microclosure=cls.search,
            environment_before=cls.environment_before,
        )

    def test_complete_independent_report_passes(self) -> None:
        report = self.report
        self.assertEqual(report["status"], "passed")
        self.assertEqual(report["environment"], "apoly_read_only")
        self.assertTrue(report["environment_comparison"][
            "setup_binding_unchanged"
        ])
        self.assertTrue(report["environment_comparison"][
            "apoly_environment_unchanged"
        ])
        self.assertEqual(
            report["environment_baseline"]["setup_binding_source"],
            "git_object:eb2d93be4b5a2fbcdcb3268913307048b7aba5e5:SETUP.md",
        )
        self.assertIn("worktree_setup_matches_binding",
                      report["environment_baseline"])
        self.assertEqual(report["component"]["tied_endpoint_count"], 288)
        self.assertEqual(report["component"]["global_state_count"], 864)
        self.assertEqual(report["component"]["global_edge_count"], 576)
        self.assertEqual(report["foundation"]["relation_count"],
                         516)
        self.assertEqual(report["foundation"]["active_macro_count"], 99)
        self.assertEqual(report["foundation"]["transport_count"], 96)
        self.assertEqual(report["effects"]["state_count"], 864)

    def test_no_family_hole_uses_literal_schema_v2(self) -> None:
        if self.search.smallest_missing_interface is None:
            self.skipTest("the live atlas selected a positive family")
        row = self.search.smallest_missing_interface.to_data()
        self.assertEqual(row["schema"],
                         "plan20_smallest_missing_interface_v2")
        self.assertEqual(len(row["missing_terms"]),
                         len(row["missing_term_ids"]))
        if row["disposition_kind"] == "registered_direction_source_gap":
            self.assertIsNotNone(row["coverage_summary_id"])

    def test_historical_ancestry_uses_shelf_not_active_effect_subset(
        self,
    ) -> None:
        _, active, shelf, _ = _literal_registries()
        used = {
            operation_id
            for recipe in component_fixture()["t25"]
            for kind, operation_ids in recipe["steps"]
            if kind == "direct_terminal_macro"
            for operation_id in operation_ids
        }
        historical_only = used - set(active)
        self.assertEqual(len(historical_only), 7)
        self.assertLessEqual(used, set(shelf))
        self.assertTrue(historical_only.isdisjoint(active))
        effect_operation_ids = {
            row.operation_id for row in self.effects.foundation.active_macros
        }
        self.assertTrue(historical_only.isdisjoint(effect_operation_ids))

    def test_nonidentity_action_resolves_rank_one_gauge_to_literal_ledger(
        self,
    ) -> None:
        recipes = component_fixture()["t25"]
        rebuilt = tuple(_replay_compact_recipe(row) for row in recipes)
        registry = _canonical_action_registry(rebuilt)
        from u3_plan17_orbits import derive_root_stabilizer, symmetry_id

        action = next(
            row for row in derive_root_stabilizer()
            if symmetry_id(row)
            == "06b2acf86233510f6603b46ec44ccd8fbfccafa589818afb882a91a94e2f7a3b"
        )
        source = next(
            row for row in rebuilt
            if row.future_id
            == "00073c6b5abf48f49c978f01c16454c8e873d2a84ece326856a335e271f4d29a"
        )
        image_future, image_rows, _, image_v, image_core = \
            _independent_image(source, action, registry)
        self.assertEqual(
            image_future,
            "796c027f8bbe5fa3046bbb467d35ff24b3a79ed2e7c5be387dfabd2bdf73ccc8",
        )
        target = next(value for value in registry.values()
                      if value.future_id == image_future)
        self.assertEqual(image_rows, target.rows)
        self.assertEqual(image_v, target.profile["v_cells"])
        self.assertEqual(image_core, target.core.core_id)
        self.assertNotEqual(target.future_id, source.future_id)

    def test_independent_invalid_reasons_preserve_rooted_semantics(self) -> None:
        registries = _literal_registries()
        states = {row.future_id: row
                  for row in self.components.global_replay.retained_states}
        expected = {
            "full_but_invalid:primitive_seed_owner_malformed":
                "primitive_seed_owner_malformed",
            "full_but_invalid:live exact term is repeated":
                "live exact term is repeated",
        }
        for disposition, reason in expected.items():
            row = next(value for value in self.effects.dispositions
                       if value.disposition == disposition)
            kind = row.operation_kind
            operation = (registries[0][row.operation_id]
                         if kind == "directed_relation"
                         else registries[1][row.operation_id])
            effect, actual_reason = _apply_independent_operation(
                _live_from_state(states[row.source_future_id]),
                operation, kind,
            )
            self.assertIsNone(effect)
            self.assertEqual(actual_reason, reason)

    def test_top_report_digest_is_consequential(self) -> None:
        forged = deepcopy(self.report)
        forged["effects"]["exact_effect_count"] += 1
        self.assertNotEqual(forged["report_sha256"], stable_digest({
            key: value for key, value in forged.items()
            if key != "report_sha256"
        }))

    def test_checker_failure_type_rejects_mutated_control(self) -> None:
        with self.assertRaisesRegex(Plan20ApolyCheckError, "mutation"):
            _require(False, "mutation reached the independent gate")


if __name__ == "__main__":
    unittest.main()
