#!/usr/bin/env python3
"""Focused scheduler and exact-census contracts for Plan 18."""

from __future__ import annotations

from dataclasses import dataclass
import unittest
from unittest.mock import patch

from u3_branch import stable_digest
from u3_plan18_search import (
    Plan18SearchError, RawReplayProposal, SearchCursor,
    _coupled_teacher_context_summary, _fair_interleave,
    _prefix_add, _prefix_seed, _relation_proposal, _route_context_key,
    _run_prefix, _run_relation_prefix, _transport_witness,
    compile_exchange_campaign, regenerate_cursor_boundary,
)


@dataclass(frozen=True)
class _Proposal:
    name: str

    @property
    def proposal_id(self) -> str:
        return stable_digest({"proposal": self.name})

    def to_data(self) -> dict[str, object]:
        return {"kind": "test", "name": self.name,
                "proposal_id": self.proposal_id}


class Plan18SearchTests(unittest.TestCase):
    @staticmethod
    def _real_relation_fixture() -> tuple[object, ...]:
        from u3_plan17_compose import compile_three_seed_campaign
        from u3_plan18_cover import reconstruct_root
        from u3_plan18_terminals import compile_terminal_atlas

        core = next(
            row for row in compile_three_seed_campaign().orbit_representatives
            if row.core_id
            == "b745b9700a966e4072fa19bc2f82f1ddbfc161382809441129202fa722524fe8"
        )
        state = reconstruct_root(core)
        atlas = compile_terminal_atlas()
        applicable = next(
            row for row in atlas.directed_relations
            if row.directed_id
            == "1a15b6feb3a4bbf4fe52762b880bc2b4e907b99cb3bb0433a1de303f28d25780"
        )
        absent = next(
            row for row in atlas.directed_relations
            if not set(term.term_key for term in row.required_terms)
            <= set(term.term_key for term in state.terms)
        )
        proposals = (
            _relation_proposal(state, applicable, 1),
            _relation_proposal(state, absent, 1),
        )
        payload = {
            proposals[0].proposal_id: (state, applicable),
            proposals[1].proposal_id: (state, absent),
        }
        initial = {state.continuation_key: state}
        return initial, proposals, payload

    def test_prefix_cursor_is_inclusive_and_split_resume_exact(self) -> None:
        rows = tuple(_Proposal(str(index)) for index in range(7))
        first = _run_prefix("independent_terminal_product", rows, 3)
        self.assertEqual(first.processed_count, 3)
        assert first.cursor is not None
        self.assertEqual(first.cursor.next_proposal, rows[3].to_data())
        second = _run_prefix(
            "independent_terminal_product", rows, 2, cursor=first.cursor,
        )
        unsplit = _run_prefix("independent_terminal_product", rows, 5)
        self.assertEqual(second.processed_count, unsplit.processed_count)
        self.assertEqual(second.processed_prefix_sha256,
                         unsplit.processed_prefix_sha256)
        self.assertEqual(second.cursor, unsplit.cursor)

    def test_cursor_mutation_and_identity_collision_fail_closed(self) -> None:
        rows = tuple(_Proposal(str(index)) for index in range(3))
        run = _run_prefix("independent_terminal_product", rows, 1)
        assert run.cursor is not None
        forged = SearchCursor(
            run.cursor.convention, run.cursor.stage,
            run.cursor.ordering_sha256, "0" * 64, run.cursor.next_index,
            run.cursor.next_proposal,
        )
        with self.assertRaisesRegex(Plan18SearchError, "prefix"):
            _run_prefix("independent_terminal_product", rows, 1,
                        cursor=forged)
        with self.assertRaisesRegex(Plan18SearchError, "collision"):
            _run_prefix("independent_terminal_product", (rows[0], rows[0]), 1)

    def test_fair_interleave_round_robins_buckets(self) -> None:
        a = tuple(_Proposal(f"a{index}") for index in range(3))
        b = tuple(_Proposal(f"b{index}") for index in range(2))
        result = _fair_interleave({("a",): a, ("b",): b})
        self.assertEqual({row.name[0] for row in result[:2]}, {"a", "b"})
        self.assertEqual(set(result), set(a + b))

    def test_fair_interleave_alternates_lanes_not_just_cores(self) -> None:
        mixed = tuple(_Proposal(f"m{index}") for index in range(4))
        observed = tuple(_Proposal(f"o{index}") for index in range(2))
        result = _fair_interleave({
            ("mixed", "c0"): mixed,
            ("observed", "c1"): observed,
        })
        self.assertEqual([row.name[0] for row in result[:4]],
                         ["m", "o", "m", "o"])

    def test_state_cap_stages_are_distinct_and_retag_without_loss(self) -> None:
        row = _Proposal("next")
        for stage in (
            "route_retained_state_cap", "placement_retained_state_cap",
        ):
            cursor = SearchCursor(
                "inclusive_first_unvisited_zero_based", stage,
                "1" * 64, "2" * 64, 7, row.to_data(), (),
            )
            self.assertEqual(cursor.stage, stage)
            self.assertEqual(cursor.to_data()["processed_count"], 7)
        self.assertNotEqual(
            SearchCursor(
                "inclusive_first_unvisited_zero_based",
                "route_retained_state_cap", "1" * 64, "2" * 64, 7,
                row.to_data(), (),
            ).stage,
            "placement_retained_state_cap",
        )

    def test_route_context_key_keeps_future_step_depth(self) -> None:
        class _Step:
            move_id = "m"

        class _Route:
            origin_authority = "fixture_identity_rooted"
            peak_cost = 4
            origin_entry_ids = ("e",)
            resource_columns = ()
            causal_terms = ()
            companion_ports = ()
            steps = (_Step(),)

            def __init__(self, depth: int) -> None:
                self.local_depth = depth

        self.assertNotEqual(_route_context_key(_Route(1)),
                            _route_context_key(_Route(2)))

    def test_raw_cursor_regenerates_nonzero_outcome_bound_prefix(self) -> None:
        zero = "0" * 64
        payload = {
            "schema": "plan18_raw_independent_replay_v2",
            "representative": zero, "raw_core": zero,
            "independent": zero, "transport": zero,
            "representative_terminals": [zero], "raw_terminals": [zero],
        }
        proposal = RawReplayProposal(
            zero, zero, "mixed_high_low_low", zero, zero, (zero,), (zero,),
            stable_digest(payload),
        )
        second_payload = {**payload, "raw_core": "1" * 64}
        second = RawReplayProposal(
            zero, "1" * 64, "mixed_high_low_low", zero, zero, (zero,),
            (zero,), stable_digest(second_payload),
        )
        ordering = stable_digest([proposal.proposal_id, second.proposal_id])
        outcome_id = stable_digest({
            "proposal_id": proposal.proposal_id,
            "disposition": "accepted", "score": [1, 0],
            "v_count": 1, "weight": 23,
        })
        cursor = SearchCursor(
            "inclusive_first_unvisited_zero_based", "raw_core_replay",
            ordering, _prefix_add(_prefix_seed("raw_core_replay"), outcome_id),
            1, second.to_data(), (),
        )
        foundation = (object(), object(), (), {}, {}, {})
        with patch("u3_plan18_search._foundation", return_value=foundation), \
             patch("u3_plan18_search._raw_replay_schedule",
                   return_value=((proposal, second), {
                       proposal.proposal_id: (object(), object(), (object(),)),
                   })), \
             patch("u3_plan18_search._replay_abstract_product"), \
             patch("u3_plan18_search._abstract_endpoint",
                   return_value=(type("D", (), {
                       "score": (1, 0), "v_cells": (1,),
                   })(), "23")):
            regenerated = regenerate_cursor_boundary(cursor)
        self.assertEqual(regenerated["processed_count"], 1)
        self.assertEqual(regenerated["next_proposal"], second.to_data())
        forged = SearchCursor(
            cursor.convention, cursor.stage, cursor.ordering_sha256,
            "f" * 64, cursor.next_index, cursor.next_proposal, (),
        )
        with patch("u3_plan18_search._foundation", return_value=foundation), \
             patch("u3_plan18_search._raw_replay_schedule",
                   return_value=((proposal, second), {
                       proposal.proposal_id: (object(), object(), (object(),)),
                   })), \
             patch("u3_plan18_search._replay_abstract_product"), \
             patch("u3_plan18_search._abstract_endpoint",
                   return_value=(type("D", (), {
                       "score": (1, 0), "v_cells": (1,),
                   })(), "23")):
            with self.assertRaisesRegex(Plan18SearchError, "prefix"):
                regenerate_cursor_boundary(forged)

    def test_relation_prefix_split_resume_and_state_cap_are_transactional(
        self,
    ) -> None:
        initial, proposals, payload = self._real_relation_fixture()
        split = _run_relation_prefix(
            initial, proposals, payload, 1, len(initial) + 2,
        )
        assert split[4] is not None
        resumed = _run_relation_prefix(
            initial, proposals, payload, 1, len(initial) + 2,
            cursor=split[4],
        )
        unsplit = _run_relation_prefix(
            initial, proposals, payload, 2, len(initial) + 2,
        )
        self.assertEqual(
            tuple(sorted(row.state_id for row in resumed[0].values())),
            tuple(sorted(row.state_id for row in unsplit[0].values())),
        )
        self.assertEqual(resumed[1:], unsplit[1:])

        forged_prefix = SearchCursor(
            split[4].convention, split[4].stage,
            split[4].ordering_sha256, "f" * 64, split[4].next_index,
            split[4].next_proposal, split[4].replay_checkpoint_ids,
        )
        with self.assertRaisesRegex(Plan18SearchError, "prefix"):
            _run_relation_prefix(
                initial, proposals, payload, 1, len(initial) + 2,
                cursor=forged_prefix,
            )
        forged_next = SearchCursor(
            split[4].convention, split[4].stage,
            split[4].ordering_sha256, split[4].processed_prefix_sha256,
            split[4].next_index, proposals[0].to_data(),
            split[4].replay_checkpoint_ids,
        )
        with self.assertRaisesRegex(Plan18SearchError, "first unvisited"):
            _run_relation_prefix(
                initial, proposals, payload, 1, len(initial) + 2,
                cursor=forged_next,
            )

        capped = _run_relation_prefix(
            initial, proposals, payload, 2, len(initial),
        )
        self.assertEqual(len(capped[0]), len(initial))
        self.assertEqual(capped[3], 0)
        assert capped[4] is not None
        self.assertEqual(capped[4].stage, "placement_retained_state_cap")
        self.assertEqual(capped[4].next_proposal, proposals[0].to_data())
        continued = _run_relation_prefix(
            initial, proposals, payload, 1, len(initial) + 1,
            cursor=capped[4],
        )
        self.assertEqual(len(continued[0]), len(initial) + 1)
        self.assertEqual(continued[3], 1)
        self.assertEqual(continued[2]["one_exchange_applied"], 1)

    def test_transport_identity_preserves_negative_presentation_sign(
        self,
    ) -> None:
        from u3_plan14_atoms import ExactPresentationTerm
        from u3_plan17_orbits import derive_root_stabilizer
        from u3_plan18_terminals import compile_terminal_atlas

        atlas = compile_terminal_atlas()
        identity = next(
            row for row in derive_root_stabilizer()
            if row.cell_permutation() == tuple(range(729))
        )
        terminal = next(
            row for row in atlas.terminals
            if any(
                ExactPresentationTerm.from_factors(
                    1, witness.column, witness.factors,
                ).presentation_sign == -1
                for witness in row.endpoint_terms
            )
        )
        endpoint = tuple(sorted(
            (_transport_witness(row, identity)
             for row in terminal.endpoint_terms),
            key=lambda row: row.term_key,
        ))
        self.assertEqual(
            tuple(row.term_key for row in endpoint),
            tuple(row.term_key for row in terminal.endpoint_terms),
        )

    def test_live_cap_zero_cursor_regenerates_from_frozen_inputs(self) -> None:
        campaign = compile_exchange_campaign(maximum_independent_products=0)
        report = campaign.to_data()
        self.assertEqual(report["independent_proposal_count"], 44_113)
        self.assertFalse(report["mathematical_independent_complete"])
        self.assertEqual(report["abstract_endpoint_count"], 0)
        assert campaign.cursor is not None
        self.assertEqual(campaign.cursor.stage,
                         "independent_terminal_product")
        self.assertEqual(campaign.cursor.next_index, 0)
        regenerated = regenerate_cursor_boundary(campaign.cursor)
        self.assertTrue(regenerated["validated"])
        self.assertEqual(regenerated["next_proposal"],
                         campaign.cursor.next_proposal)

    def test_coupled_teachers_have_exact_rooted_context_cut(self) -> None:
        from u3_plan18_terminals import compile_terminal_atlas

        report = _coupled_teacher_context_summary(compile_terminal_atlas())
        self.assertEqual(report["eligible_teacher_count"], 0)
        self.assertEqual(report["context_blocked_teacher_count"], 24)
        self.assertEqual(report["rooted_route_availability_histogram"], {
            "0,0": 16, "0,31": 4, "31,0": 2,
            "0,18": 1, "18,0": 1,
        })
        self.assertEqual(
            report["context_sha256"],
            "6163d898e7a1931f135d4b968e3dcb8cf92c53f578b07781def19aaa587a72b4",
        )


if __name__ == "__main__":
    unittest.main()
