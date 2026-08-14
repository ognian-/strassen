"""Independent exact-arithmetic acceptance tests for Plan 22."""

from __future__ import annotations

from types import SimpleNamespace
import unittest

import plan22_apoly_check as checker
from plan22_environment import environment_snapshot


class _Override:
    """Read-only hostile view which changes only named stored attributes."""

    def __init__(self, base: object, **values: object) -> None:
        self._base = base
        self._values = values

    def __getattr__(self, name: str) -> object:
        if name in self._values:
            return self._values[name]
        return getattr(self._base, name)


class Plan22IndependentPrimitiveTests(unittest.TestCase):
    def test_diagonal_factor_formula_preserves_all_target_cells(self) -> None:
        maps = checker._factor_maps(
            (-1, 1, 1), (1, 1, 1), (-1, 1, 1),
        )
        self.assertTrue(checker._mm_target_preserved(maps))
        mutated = (tuple(-value for value in maps[0]), maps[1], maps[2])
        self.assertFalse(checker._mm_target_preserved(mutated))

    def test_literal_factor_action_is_coordinatewise(self) -> None:
        factors = (
            (1, 0, -1, 0, 0, 0, 0, 0, 0),
            (0, 1, 0, 0, 0, 0, 0, 0, 0),
            (0, 0, 1, 0, 0, 0, 0, 0, 0),
        )
        maps = checker._factor_maps(
            (-1, 1, 1), (1, 1, 1), (-1, 1, 1),
        )
        acted = checker._acted_factors(factors, maps)
        self.assertEqual(acted[0][0], -1)
        self.assertNotEqual(acted, factors)

    def test_invalid_diagonal_entry_is_rejected(self) -> None:
        with self.assertRaisesRegex(
            checker.Plan22ApolyCheckError, "non-sign",
        ):
            checker._factor_maps((0, 1, 1), (1, 1, 1), (1, 1, 1))

    def test_campaign_checker_rejects_middle_only_decision_F(self) -> None:
        foundation = SimpleNamespace(
            one_hole_x_items=(), two_hole_items=(),
            action_census=SimpleNamespace(
                minimum_damage_authorizes_synthesis=False,
            ),
        )
        campaign = SimpleNamespace(
            proposals=(), processed_proposal_ids=(), replays=(),
            retained_states=(), selected_route=None, complete=True,
            decision="F_minimum_full_action_damage_cut", cursor=None,
        )
        with self.assertRaisesRegex(
            checker.Plan22ApolyCheckError, "Decision F",
        ):
            checker.independent_campaign_report(foundation, campaign)

    def test_v_empty_alone_is_not_a_closed_target(self) -> None:
        profile = SimpleNamespace(
            v_cells=(), u_c_cells=(), u0_cells=(17,), u1_cells=(),
            nonlinear_residuals=(0,) * 729,
        )
        state = SimpleNamespace(view=SimpleNamespace(
            profile=profile, boundary_entries=(), terms=(object(),),
        ))
        self.assertFalse(checker._independent_closed_m3_state(state))


class Plan22IndependentActionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        from u3_plan22_actions import compile_action_census

        cls.census = compile_action_census()
        cls.report = checker.independent_action_report(cls.census)

    def test_full_independent_action_census(self) -> None:
        report = self.report
        self.assertEqual(report["raw_action_count"], 512)
        self.assertEqual(report["canonical_factor_map_count"], 256)
        self.assertEqual(report["canonical_tensor_action_count"], 64)
        self.assertEqual(report["desired_middle_switch_count"], 128)
        self.assertEqual(report["full_k4_switch_count"], 0)
        self.assertEqual(report["port_stabilizer_count"], 16)
        self.assertEqual(report["minimum_damage_count"], 16)
        self.assertEqual(report["minimum_damage_score"], [0, 0, 1, 1, 1])

    def test_rejects_forged_raw_action_identity_and_owner(self) -> None:
        first = self.census.rows[0]
        forged_action = _Override(first.action, factor_map_id="0" * 64)
        forged_row = _Override(first, action=forged_action)
        forged = _Override(
            self.census, rows=(forged_row,) + self.census.rows[1:],
        )
        with self.assertRaisesRegex(
            checker.Plan22ApolyCheckError, "action identity",
        ):
            checker.independent_action_report(forged)

        owned = first.source_images[0]
        forged_owned = _Override(owned, owners=("forged-owner",))
        forged_row = _Override(
            first,
            source_images=(forged_owned,) + first.source_images[1:],
        )
        forged = _Override(
            self.census, rows=(forged_row,) + self.census.rows[1:],
        )
        with self.assertRaisesRegex(
            checker.Plan22ApolyCheckError, "owner flow",
        ):
            checker.independent_action_report(forged)

    def test_rejects_stored_boolean_and_minimum_partition(self) -> None:
        first = self.census.rows[0]
        forged_row = _Override(
            first, boundary_fixed=not first.boundary_fixed,
        )
        forged = _Override(
            self.census, rows=(forged_row,) + self.census.rows[1:],
        )
        with self.assertRaisesRegex(
            checker.Plan22ApolyCheckError, "action/port row",
        ):
            checker.independent_action_report(forged)

        forged = _Override(self.census, minimum_damage_rows=())
        with self.assertRaisesRegex(
            checker.Plan22ApolyCheckError, "partitions",
        ):
            checker.independent_action_report(forged)


class Plan22IndependentMeasuredTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        from u3_plan22_actions import compile_action_census
        from u3_plan22_context import compile_context_foundation
        from u3_plan22_interfaces import compile_interface_atlas
        from u3_plan22_search import compile_route_campaign

        before = environment_snapshot()
        interface = compile_interface_atlas()
        actions = compile_action_census()
        context = compile_context_foundation(interface, actions)
        campaign = compile_route_campaign(context)
        cls.context = context
        cls.campaign = campaign
        cls.report = checker.apoly_report(
            interface_atlas=interface, action_census=actions,
            context_foundation=context, route_campaign=campaign,
            environment_before=before,
        )

    def test_independent_report_passes(self) -> None:
        self.assertEqual(self.report["status"], "passed")
        self.assertFalse(self.report["neighbor_repository_writes"])
        self.assertFalse(
            self.report["environment_install_or_upgrade_performed"]
        )

    def test_complete_two_hole_and_action_negatives_are_replayed(self) -> None:
        interface = self.report["interface"]
        action = self.report["action_census"]
        self.assertEqual(interface["two_hole_count"], 27)
        self.assertEqual(interface["joint_X_R1_count"], 0)
        self.assertEqual(interface["bypass_T_R2_count"], 1)
        self.assertEqual(action["raw_action_count"], 512)
        self.assertEqual(action["full_k4_switch_count"], 0)
        self.assertFalse(action["middle_support_action_promoted"])

    def test_campaign_scope_is_exact_and_bounded(self) -> None:
        campaign = self.report["route_campaign"]
        self.assertTrue(campaign["complete"])
        self.assertLessEqual(campaign["proposal_count"], 50_000)
        self.assertLessEqual(campaign["retained_state_count"], 10_000)
        self.assertFalse(campaign["raw_open_presentation_promoted"])
        self.assertFalse(campaign["live_R1_at_repair_accepted"])
        self.assertEqual(campaign["co_minimal_literal_cut_count"], 17)
        self.assertEqual(
            campaign["co_minimal_literal_cut_embedding_count"], 20,
        )

    def test_checker_rejects_schedule_omission_and_forged_outcome(self) -> None:
        omitted = _Override(
            self.campaign,
            proposals=self.campaign.proposals[:-1],
            processed_proposal_ids=self.campaign.processed_proposal_ids[:-1],
            replays=self.campaign.replays[:-1],
        )
        with self.assertRaisesRegex(
            checker.Plan22ApolyCheckError, "J/C/B products",
        ):
            checker.independent_campaign_report(self.context, omitted)

        first = self.campaign.replays[0]
        forged_first = _Override(
            first, reason=(
                "required_exact_source_partial"
                if first.reason != "required_exact_source_partial"
                else "required_exact_source_absent"
            ),
        )
        forged = _Override(
            self.campaign,
            replays=(forged_first,) + self.campaign.replays[1:],
        )
        with self.assertRaisesRegex(
            checker.Plan22ApolyCheckError, "independent entrance result",
        ):
            checker.independent_campaign_report(self.context, forged)

        mislabeled_first = _Override(first, template="B")
        mislabeled = _Override(
            self.campaign,
            replays=(mislabeled_first,) + self.campaign.replays[1:],
        )
        with self.assertRaisesRegex(
            checker.Plan22ApolyCheckError, "replay label",
        ):
            checker.independent_campaign_report(self.context, mislabeled)


if __name__ == "__main__":
    unittest.main()
