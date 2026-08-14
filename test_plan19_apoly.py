#!/usr/bin/env python3
"""Independent Plan-19 checks in the existing read-only ``apoly`` env."""

from __future__ import annotations

from copy import copy, deepcopy
from dataclasses import replace
from types import SimpleNamespace
from unittest import TestCase, main, skipIf

from plan19_apoly_check import (
    Plan19ApolyCheckError, independent_coordinate_state_report,
    independent_foundation_report, independent_search_report,
    _merge_control, _proposal_order_control, _propagate_ancestry_control, sp,
)
from plan19_fixture_data import fixture_data
from plan19_records import Plan19DemandFixture
from u3_branch import stable_digest


class _DataProxy:
    def __init__(self, data: dict[str, object]) -> None:
        self.data = deepcopy(data)

    def to_data(self, *, include_incidence_ids: bool = False) -> dict[str, object]:
        data = deepcopy(self.data)
        if not include_incidence_ids:
            data.pop("incidence_ids", None)
        return data


class _CertificateProxy:
    def __init__(self, state: object, spelling: str) -> None:
        self._state = state
        self._spelling = spelling

    def __getattr__(self, name: str) -> object:
        return getattr(self._state, name)

    def to_data(self) -> dict[str, object]:
        return {
            "schema": "plan19_test_certificate_spelling_v1",
            "future_id": self._state.future_id,
            "spelling": self._spelling,
        }

    @property
    def state_id(self) -> str:
        return stable_digest(self.to_data())


@skipIf(sp is None, "requires the existing apoly environment")
class Plan19ApolyIndependentTests(TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.fixture = Plan19DemandFixture.from_data(fixture_data())
        cls.foundation = independent_foundation_report(cls.fixture)
        cls._campaign = None

    @classmethod
    def _one_attempt_campaign(cls) -> object:
        if cls._campaign is not None:
            return cls._campaign
        from u3_plan19_context import (
            apply_cross_demand, reconstruct_coordinate_root,
        )
        from u3_plan19_search import SearchEntrance, compile_affected_shell
        demand = cls.fixture.cross_demands[0]
        core = next(row for row in cls.fixture.cores
                    if row.core_id == demand.core_id)
        state, reason = apply_cross_demand(
            reconstruct_coordinate_root(core), demand,
            {row.terminal_id: row for row in cls.fixture.macros},
        )
        if reason != "applied" or state is None:
            raise AssertionError(reason)
        entrance = SearchEntrance.bind(
            state, demand.demand_id, "cross", lift_tier=demand.lift_cost,
            provenance_ids=(demand.demand_id,),
        )
        cls._campaign = compile_affected_shell(
            (entrance,), maximum_attempts=1, maximum_states=50_000,
            maximum_depth=3, maximum_weight=32,
        )
        return cls._campaign

    def test_complete_finite_foundation_is_reconstructed_from_factors(self) -> None:
        report = self.foundation
        self.assertEqual(report["status"], "passed")
        self.assertEqual(
            (report["macro_count"], report["context_core_count"],
             report["cross_demand_count"],
             report["coupled_placement_count"]),
            (99, 72, 368, 288),
        )
        self.assertEqual(report["coefficient_coordinates_replayed"],
                         729 * (99 + 368 + 288))
        self.assertEqual(report["cross_inverse_cancellation_count"], 0)
        self.assertEqual(report["coupled_inverse_cancellation_count"], 0)
        self.assertFalse(report["producer_success_booleans_imported"])
        self.assertFalse(report["historical_route_authority_used"])

    def test_owned_source_and_result_populations_are_not_marginal_counts(self) -> None:
        report = self.foundation
        self.assertEqual(report["unique_cross_source_state_count"], 368)
        self.assertEqual(report["unique_cross_result_state_count"], 368)
        self.assertEqual(report["unique_coupled_source_state_count"], 288)
        self.assertEqual(report["unique_coupled_result_state_count"], 288)
        self.assertEqual(
            report["cross_ordering_sha256"],
            "de0a662b4e4bc162b53486a4e0eea9dd6ec63cc0d9df51d091059977a8b1798c",
        )
        self.assertEqual(
            report["coupled_ordering_sha256"],
            "be71dc3457d0cd271e9b767b97d6a472fa93714e78ef57a35f1aad7af384d060",
        )

    def test_one_direct_cross_certificate_replays_full_729_trace(self) -> None:
        from u3_plan19_context import (
            apply_cross_demand, reconstruct_coordinate_root,
        )
        demand = self.fixture.cross_demands[0]
        core = next(row for row in self.fixture.cores
                    if row.core_id == demand.core_id)
        root = reconstruct_coordinate_root(core)
        state, reason = apply_cross_demand(
            root, demand,
            {row.terminal_id: row for row in self.fixture.macros},
        )
        self.assertEqual(reason, "applied")
        self.assertIsNotNone(state)
        report = independent_coordinate_state_report(state, core)
        self.assertEqual(report["relation_depth"], 1)
        self.assertEqual(report["coefficient_coordinates_replayed"], 3 * 729)
        self.assertTrue(report["full_trace_reconstructed"])
        self.assertEqual((report["v_count"], report["u0_count"],
                          report["u1_count"]), (18, 18, 0))

    def test_compact_defect_tampering_is_rejected_independently(self) -> None:
        from u3_plan19_context import reconstruct_coordinate_root
        core = self.fixture.cores[0]
        root = reconstruct_coordinate_root(core)
        forged_defect = replace(root.defect, trace_sha256="0" * 64)
        forged = SimpleNamespace(**{
            name: getattr(root, name) for name in (
                "core_id", "steps", "terms", "peak_weight",
                "relation_depth", "future_id",
            )
        }, defect=forged_defect)
        with self.assertRaisesRegex(
            Plan19ApolyCheckError, "compact defect",
        ):
            independent_coordinate_state_report(forged, core)

    def test_fake_noop_relation_is_rejected_by_independent_registry(self) -> None:
        from u3_plan19_context import ExactContextStep, reconstruct_coordinate_root
        core = self.fixture.cores[0]
        root = reconstruct_coordinate_root(core)
        source = next(row for row in root.terms
                      if row.origin.startswith("seed:"))
        fake = ExactContextStep(
            "exact_relation", ("0" * 64,), (), (source.witness,),
            (source.witness,), ((source.term_key, source.owners),),
            ((source.term_key, source.owners),), (), 23, 23, 23,
            ("descendant",), (),
        )
        forged = SimpleNamespace(**{
            name: getattr(root, name) for name in (
                "core_id", "terms", "peak_weight", "future_id", "defect",
            )
        }, steps=(fake,), relation_depth=1)
        with self.assertRaisesRegex(
            Plan19ApolyCheckError, "outside the frozen registry",
        ):
            independent_coordinate_state_report(forged, core)

    def test_fake_macro_is_rejected_by_independent_registry(self) -> None:
        from u3_plan19_context import (
            apply_direct_macros, reconstruct_coordinate_root,
        )
        demand = self.fixture.cross_demands[0]
        core = next(row for row in self.fixture.cores
                    if row.core_id == demand.core_id)
        root = reconstruct_coordinate_root(core)
        macro = next(row for row in self.fixture.macros
                     if row.terminal_id == demand.terminal_ids[0])
        state, reason = apply_direct_macros(root, (macro,))
        self.assertEqual(reason, "applied")
        assert state is not None
        binding = state.steps[0].terminal_bindings[0]
        fake_id = "0" * 64
        fake_binding = replace(
            binding, terminal_id=fake_id,
            equality_sha256=stable_digest({
                "schema": "plan19_direct_macro_binding_v1",
                "terminal": fake_id, "seed_id": binding.seed_id,
                "slot": binding.seed_slot,
                "goal_pair": list(binding.goal_pair),
                "source": binding.source_term.to_data(),
                "endpoint": [row.to_data()
                             for row in binding.endpoint_terms],
            }),
        )
        fake_step = replace(
            state.steps[0], operation_ids=(fake_id,),
            terminal_bindings=(fake_binding,),
        )
        forged = SimpleNamespace(**{
            name: getattr(state, name) for name in (
                "core_id", "terms", "peak_weight", "relation_depth",
                "future_id", "defect",
            )
        }, steps=(fake_step,))
        with self.assertRaisesRegex(
            Plan19ApolyCheckError, "outside the frozen registry",
        ):
            independent_coordinate_state_report(forged, core)

    def test_all_six_whole_context_images_replay_factors_and_owners(self) -> None:
        from plan19_apoly_check import independent_raw_report
        from u3_plan17_orbits import derive_root_stabilizer
        from u3_plan19_context import (
            apply_cross_demand, reconstruct_coordinate_root,
            transport_coordinate_state,
        )
        demand = self.fixture.cross_demands[0]
        core = next(row for row in self.fixture.cores
                    if row.core_id == demand.core_id)
        root = reconstruct_coordinate_root(core)
        state, reason = apply_cross_demand(
            root, demand,
            {row.terminal_id: row for row in self.fixture.macros},
        )
        self.assertEqual(reason, "applied")
        images = []
        for element in derive_root_stabilizer():
            image, reason = transport_coordinate_state(state, element)
            self.assertEqual(reason, "applied")
            images.append(image)
        report = independent_raw_report((state,), tuple(images), self.fixture)
        self.assertEqual(report["h_root_action_count"], 6)
        self.assertEqual(report["representative_action_pairs_replayed"], 6)
        self.assertTrue(report["whole_factor_owner_boundary_action_checked"])
        expected_labels = {
            (row.core_id, row.future_id): row.teacher_ids for row in images
        }
        changed = list(images)
        changed[0] = replace(changed[0], teacher_ids=("f" * 64,))
        with self.assertRaisesRegex(
            Plan19ApolyCheckError, "teacher labels do not resolve",
        ):
            independent_raw_report(
                (state,), tuple(changed), self.fixture,
                expected_teacher_labels=expected_labels,
            )

    def test_inclusive_search_cursor_regenerates_literal_next_proposal(self) -> None:
        campaign = self._one_attempt_campaign()
        report = independent_search_report(campaign, self.fixture)
        self.assertTrue(report["cursor_present"])
        self.assertTrue(report["inclusive_cursor_replayed"])
        self.assertEqual(report["proposal_attempt_count"], 1)
        self.assertEqual(report["cursor_boundary"], campaign.cursor.to_data())
        self.assertEqual(
            report["depth_one_port_atlas"]["atlas_sha256"],
            campaign.depth_one_port_atlas.atlas_sha256,
        )
        self.assertEqual(
            report["steering_metrics"]["first_improvement_witness"],
            campaign.first_improvement_witness.to_data(),
        )

        checkpoint = tuple(sorted(
            (*campaign.cursor.checkpoint_future_ids[:-1], "f" * 64)
        ))
        # Bypass the frozen constructor to model a coherently re-digested
        # serialized forgery; the independent schedule must still reject it.
        forged_cursor = copy(campaign.cursor)
        object.__setattr__(forged_cursor, "checkpoint_future_ids", checkpoint)
        object.__setattr__(
            forged_cursor, "cursor_id",
            stable_digest(forged_cursor._payload()),
        )
        with self.assertRaisesRegex(
            Plan19ApolyCheckError, "cursor differs",
        ):
            independent_search_report(
                replace(campaign, cursor=forged_cursor), self.fixture,
            )

    def test_semantic_proposal_id_excludes_certificate_spelling(self) -> None:
        campaign = self._one_attempt_campaign()
        state = campaign.entrances[0].state
        relation = SimpleNamespace(
            directed_id=stable_digest({"relation": "semantic-control"}),
            required_terms=(state.terms[0].witness,), produced_terms=(),
        )

        def retained(spelling: str) -> dict[str, object]:
            proxy = _CertificateProxy(state, spelling)
            return {
                "state": proxy, "minimum_depth": 1,
                "entrance_ids": {stable_digest({"entrance": spelling})},
                "interaction_kinds": {"cross"}, "lift_tiers": {1},
                "action_ids": {"identity"}, "provenance_ids": set(),
                "producer_proposal_ids": set(),
            }

        left, _ = _proposal_order_control((retained("left"),), (relation,), 1)
        right, _ = _proposal_order_control((retained("right"),), (relation,), 1)
        self.assertNotEqual(left[0]["source_state_id"],
                            right[0]["source_state_id"])
        self.assertEqual(left[0]["proposal_id"], right[0]["proposal_id"])

    def test_duplicate_future_merge_reconstructs_state_annotations(self) -> None:
        state = self._one_attempt_campaign().entrances[0].state
        left_demand_id = stable_digest({"demand": "independent-merge-left"})
        right_demand_id = stable_digest({"demand": "independent-merge-right"})
        teacher_id = stable_digest({"teacher": "independent-merge"})
        action_id = stable_digest({"action": "independent-merge"})
        left_state = replace(
            state,
            demand_ids=tuple(sorted((*state.demand_ids, left_demand_id))),
        )
        right_state = replace(
            state,
            demand_ids=tuple(sorted((*state.demand_ids, right_demand_id))),
            teacher_ids=tuple(sorted((*state.teacher_ids, teacher_id))),
            interaction_kinds=tuple(sorted(
                (*state.interaction_kinds, "coupled")
            )),
            action_ids=tuple(sorted((*state.action_ids, action_id))),
        )

        def row(value: object, marker: str) -> dict[str, object]:
            return {
                "state": value, "minimum_depth": 1,
                "entrance_ids": {marker},
                "interaction_kinds": set(value.interaction_kinds),
                "lift_tiers": {1}, "action_ids": set(value.action_ids),
                "provenance_ids": {marker},
                "producer_proposal_ids": set(),
            }

        merged = _merge_control(
            row(left_state, "left"), row(right_state, "right"),
        )
        certificate = merged["state"]
        self.assertEqual(certificate.future_id, state.future_id)
        self.assertIn(left_demand_id, certificate.demand_ids)
        self.assertIn(right_demand_id, certificate.demand_ids)
        self.assertIn(teacher_id, certificate.teacher_ids)
        self.assertIn("coupled", certificate.interaction_kinds)
        self.assertIn(action_id, certificate.action_ids)
        self.assertEqual(merged["entrance_ids"], {"left", "right"})

    def test_transitive_ancestry_control_closes_existing_future_edges(self) -> None:
        def row(name: str, kind: str) -> dict[str, object]:
            return {
                "state": SimpleNamespace(future_id=name), "minimum_depth": 1,
                "entrance_ids": {name}, "interaction_kinds": {kind},
                "lift_tiers": {1}, "action_ids": {name},
                "provenance_ids": {name},
                "producer_proposal_ids": {name},
            }

        states = {
            "a": row("a", "cross"), "b": row("b", "coupled"),
            "c": row("c", "coupled"),
        }
        _propagate_ancestry_control(
            states, {"a": {"b"}, "b": {"c"}}, "a",
        )
        self.assertEqual(states["c"]["interaction_kinds"],
                         {"cross", "coupled"})
        self.assertEqual(states["c"]["entrance_ids"], {"a", "b", "c"})
        self.assertEqual(states["c"]["producer_proposal_ids"],
                         {"a", "b", "c"})

        broken = {
            "a": row("a", "cross"), "b": row("b", "coupled"),
            "c": row("c", "coupled"),
        }
        _propagate_ancestry_control(broken, {"a": {"b"}}, "a")
        self.assertNotIn("a", broken["c"]["entrance_ids"])

    def test_port_incidence_and_companion_mutations_are_rejected(self) -> None:
        campaign = self._one_attempt_campaign()
        atlas = campaign.depth_one_port_atlas.to_data(
            include_incidence_ids=True,
        )
        self.assertTrue(atlas["incidence_ids"])
        incidence_mutation = deepcopy(atlas)
        incidence_mutation["incidence_ids"][0] = "0" * 64
        with self.assertRaisesRegex(
            Plan19ApolyCheckError, "port atlas differs",
        ):
            independent_search_report(replace(
                campaign,
                depth_one_port_atlas=_DataProxy(incidence_mutation),
            ), self.fixture)

        companion_mutation = deepcopy(atlas)
        companion_mutation["port_types"][0]["companion_ports"].append(
            [0, [[0, 1]]],
        )
        with self.assertRaisesRegex(
            Plan19ApolyCheckError, "port atlas differs",
        ):
            independent_search_report(replace(
                campaign,
                depth_one_port_atlas=_DataProxy(companion_mutation),
            ), self.fixture)

    def test_literal_improvement_hook_mutation_is_rejected(self) -> None:
        campaign = self._one_attempt_campaign()
        self.assertIsNotNone(campaign.first_improvement_witness)
        witness = campaign.first_improvement_witness.to_data()
        witness["result"]["term_rows"][0][1].append("seed:9:forged")
        with self.assertRaisesRegex(
            Plan19ApolyCheckError, "improvement witnesses differ",
        ):
            independent_search_report(replace(
                campaign, first_improvement_witness=_DataProxy(witness),
            ), self.fixture)


if __name__ == "__main__":
    main()
