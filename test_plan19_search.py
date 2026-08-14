#!/usr/bin/env python3
"""Focused transactional tests for Plan 19's affected-shell scheduler."""

from __future__ import annotations

from copy import copy
from dataclasses import dataclass, replace
import unittest
from unittest.mock import patch

from u3_branch import stable_digest
from u3_plan19_search import (
    EntranceAttribution, Plan19Cursor, Plan19SearchError, SearchEntrance,
    _entrance_source_hook, _proposal_order, _run_affected_shell,
)


TermKey = tuple[int, tuple[tuple[int, int], ...]]


def _key(column: int, coefficient: int = 1) -> TermKey:
    return column, ((column % 729, coefficient),)


@dataclass(frozen=True)
class _Witness:
    term_key: TermKey


@dataclass(frozen=True)
class _Tagged:
    witness: _Witness
    owners: tuple[str, ...]

    @property
    def term_key(self) -> TermKey:
        return self.witness.term_key


@dataclass(frozen=True)
class _Defect:
    v_cells: tuple[int, ...]
    u0_cells: tuple[int, ...] = ()
    u1_cells: tuple[int, ...] = ()


@dataclass(frozen=True)
class _Step:
    canceled_pairs: tuple[tuple[TermKey, TermKey], ...] = ()
    step_kind: str = "synthetic"
    consumed_terms: tuple[_Witness, ...] = ()
    produced_terms: tuple[_Witness, ...] = ()
    owner_assignment: tuple[tuple[TermKey, tuple[str, ...]], ...] = ()
    path_peak_weight: int = 0


@dataclass(frozen=True)
class _State:
    core_id: str
    terms: tuple[_Tagged, ...]
    relation_depth: int
    peak_weight: int
    defect: _Defect
    history: tuple[str, ...] = ()
    labels: tuple[str, ...] = ()
    action_ids: tuple[str, ...] = ("identity",)
    steps: tuple[_Step, ...] = (_Step(),)

    @property
    def future_id(self) -> str:
        return stable_digest({
            "core": self.core_id,
            "terms": [[row.term_key[0], list(row.term_key[1]),
                       list(row.owners)] for row in self.terms],
        })

    @property
    def state_id(self) -> str:
        return stable_digest({
            "future": self.future_id, "depth": self.relation_depth,
            "peak": self.peak_weight, "history": list(self.history),
            "labels": list(self.labels),
        })


@dataclass(frozen=True)
class _Relation:
    directed_id: str
    required_terms: tuple[_Witness, ...]
    produced_terms: tuple[_Witness, ...]


def _relation(name: str, required: tuple[int, ...],
              produced: tuple[int, ...]) -> _Relation:
    return _Relation(
        stable_digest({"relation": name}),
        tuple(_Witness(_key(row)) for row in sorted(required)),
        tuple(_Witness(_key(row)) for row in sorted(produced)),
    )


def _state(columns: tuple[int, ...], *, depth: int = 1,
           label: str = "a", v: int = 3) -> _State:
    core = stable_digest({"core": "fixture"})
    rows = tuple(_Tagged(_Witness(_key(column)), (f"seed:0:{column}",))
                 for column in sorted(columns))
    return _State(core, rows, depth, len(rows), _Defect(tuple(range(v))),
                  (), (label,))


def _merge(left: _State, right: _State) -> _State:
    if left.future_id != right.future_id:
        raise AssertionError("test merge crossed a future key")
    base = min((left, right), key=lambda row: (
        row.relation_depth, row.peak_weight, row.state_id,
    ))
    return replace(base, labels=tuple(sorted(set(left.labels)
                                             | set(right.labels))))


def _apply(state: _State, relation: _Relation,
           owners: dict[TermKey, tuple[str, ...]], proposal_id: str,
           maximum_weight: int) -> tuple[_State | None, str]:
    live = {row.term_key: row for row in state.terms}
    required = tuple(row.term_key for row in relation.required_terms)
    if any(row not in live for row in required):
        return None, "required_exact_source_absent"
    if owners != {row: live[row].owners for row in required}:
        return None, "tagged_owner_assignment_mismatch"
    inherited = tuple(sorted({owner for row in required
                              for owner in live[row].owners}))
    remaining = [row for key, row in live.items() if key not in set(required)]
    output = remaining + [_Tagged(row, inherited)
                          for row in relation.produced_terms]
    output = sorted(output, key=lambda row: row.term_key)
    if len({row.term_key[0] for row in output}) != len(output):
        return None, "live exact term is repeated"
    if len(output) > maximum_weight:
        return None, "positive_expansion_frontier"
    return _State(
        state.core_id, tuple(output), state.relation_depth + 1,
        max(state.peak_weight, len(output)),
        _Defect(tuple(range(max(0, len(state.defect.v_cells) - 1)))),
        state.history + (relation.directed_id,), state.labels,
        state.action_ids, state.steps + (_Step(),),
    ), "applied"


def _entrance(state: _State, name: str, kind: str = "cross",
              tier: int = 1) -> SearchEntrance:
    identity = stable_digest({"interaction": name})
    return SearchEntrance.bind(
        state, identity, kind, lift_tier=tier,
        provenance_ids=(stable_digest({"provenance": name}),),
    )


def _forged_cursor(cursor: Plan19Cursor, **changes: object) -> Plan19Cursor:
    """Bypass the frozen constructor to model a corrupted serialized cursor."""

    forged = copy(cursor)
    for name, value in changes.items():
        object.__setattr__(forged, name, value)
    return forged


class Plan19SearchTests(unittest.TestCase):
    def test_entrance_source_hook_drops_the_undone_step_peak(self) -> None:
        consumed = _Witness(_key(1))
        produced = _Witness(_key(2))
        owners = ("seed:0:1",)
        state = replace(
            _state((2,)), peak_weight=40,
            steps=(
                _Step(path_peak_weight=28),
                _Step(
                    step_kind="exact_relation",
                    consumed_terms=(consumed,), produced_terms=(produced,),
                    owner_assignment=((consumed.term_key, owners),),
                    path_peak_weight=40,
                ),
            ),
        )
        hook = _entrance_source_hook(state, (3, 0, 0, 1))
        self.assertIsNotNone(hook)
        assert hook is not None
        self.assertEqual(hook.peak_weight, 28)
        self.assertEqual(hook.relation_depth, 0)

    def test_exact_inverted_index_accounts_absent_partial_and_full(self) -> None:
        entrance = _entrance(_state((1, 2)), "entry")
        relations = (
            _relation("full", (1,), (3,)),
            _relation("partial", (1, 4), (5,)),
            _relation("absent", (8,), (9,)),
        )
        campaign = _run_affected_shell(
            (entrance,), relations, maximum_depth=2,
            maximum_attempts=20, maximum_states=20,
            expected_relation_count=None, apply_relation=_apply,
            merge_states=_merge, route_coefficients=False,
        )
        summary = campaign.depth_summaries[0]
        self.assertEqual(summary.cartesian_count, 3)
        self.assertEqual((summary.indexed_count,
                          summary.all_source_absent_count), (2, 1))
        self.assertEqual((summary.partial_count, summary.full_count), (1, 1))
        self.assertEqual(summary.processed_count, 2)
        self.assertEqual(dict(summary.disposition_histogram)[
            "required_exact_source_partial"], 1)
        self.assertEqual(len(campaign.depth_one_port_atlas.incidence_ids), 1)
        self.assertTrue(campaign.depth_one_port_atlas.complete)
        self.assertEqual(campaign.depth_one_port_atlas.port_types[0].direction,
                         "neutral")
        self.assertIsNotNone(campaign.first_improvement_witness)
        self.assertIsNotNone(campaign.best_improvement_witness)
        assert campaign.first_improvement_witness is not None
        witness = campaign.first_improvement_witness.to_data()
        self.assertTrue(witness["source"]["term_rows"])
        self.assertTrue(witness["result"]["term_rows"])

    def test_order_is_round_robin_across_fair_buckets(self) -> None:
        a = _entrance(_state((1, 2), label="a"), "a", "cross", 1)
        b = _entrance(_state((3, 4), label="b"), "b", "coupled", 2)
        # Give b a different raw core while preserving well-formed IDs.
        b_state = replace(b.state, core_id=stable_digest({"core": "b"}))
        b = _entrance(b_state, "b", "coupled", 2)
        from u3_plan19_search import _initial_states
        retained = _initial_states((a, b), _merge)
        relations = (
            _relation("a1", (1,), (10,)),
            _relation("a2", (2,), (11,)),
            _relation("b1", (3,), (12,)),
            _relation("b2", (4,), (13,)),
        )
        order, _ = _proposal_order(tuple(retained.values()), relations, 1)
        self.assertEqual(len({row.raw_core_id for row in order[:2]}), 2)

    def test_split_resume_equals_one_shot_and_cursor_is_strict(self) -> None:
        entrance = _entrance(_state((1, 2)), "entry")
        relations = (
            _relation("r1", (1,), (3,)),
            _relation("r2", (2,), (4,)),
            _relation("r3", (3,), (5,)),
            _relation("r4", (4,), (6,)),
        )
        first = _run_affected_shell(
            (entrance,), relations, maximum_attempts=1,
            maximum_states=30, expected_relation_count=None,
            apply_relation=_apply, merge_states=_merge,
            route_coefficients=False,
        )
        self.assertIsInstance(first.cursor, Plan19Cursor)
        assert first.cursor is not None
        resumed = _run_affected_shell(
            (entrance,), relations, maximum_attempts=20,
            maximum_states=30, expected_relation_count=None,
            apply_relation=_apply, merge_states=_merge,
            route_coefficients=False, cursor=first.cursor,
        )
        unsplit = _run_affected_shell(
            (entrance,), relations, maximum_attempts=20,
            maximum_states=30, expected_relation_count=None,
            apply_relation=_apply, merge_states=_merge,
            route_coefficients=False,
        )
        self.assertEqual(resumed.to_data(include_states=True),
                         unsplit.to_data(include_states=True))

        forged = _forged_cursor(
            first.cursor, processed_outcome_sha256="f" * 64,
        )
        with self.assertRaisesRegex(Plan19SearchError, "payload digest"):
            _run_affected_shell(
                (entrance,), relations, maximum_attempts=20,
                maximum_states=30, expected_relation_count=None,
                apply_relation=_apply, merge_states=_merge,
                route_coefficients=False, cursor=forged,
            )

    def test_cursor_payload_stop_and_checkpoint_are_hostile_to_mutation(
        self,
    ) -> None:
        entrance = _entrance(_state((1, 2)), "entry")
        relations = (
            _relation("r1", (1,), (3,)),
            _relation("r2", (2,), (4,)),
        )
        first = _run_affected_shell(
            (entrance,), relations, maximum_attempts=1,
            maximum_states=30, maximum_depth=2,
            expected_relation_count=None, apply_relation=_apply,
            merge_states=_merge, route_coefficients=False,
        )
        cursor = first.cursor
        assert cursor is not None
        serialized = cursor.to_data()
        self.assertEqual(
            serialized["cursor_id"],
            stable_digest({key: value for key, value in serialized.items()
                           if key != "cursor_id"}),
        )
        self.assertEqual(cursor.checkpoint_state_count,
                         len(first.retained_states))
        self.assertEqual(cursor.cumulative_attempt_count,
                         cursor.maximum_attempts)

        corruptions = (
            {"maximum_attempts": cursor.maximum_attempts + 1},
            {"maximum_states": cursor.maximum_states - 1},
            {"checkpoint_future_ids": ("f" * 64,)},
            {"stop_reason": "retained_state_cap"},
            {"cursor_id": "f" * 64},
        )
        for mutation in corruptions:
            with self.subTest(mutation=mutation):
                forged = _forged_cursor(cursor, **mutation)
                with self.assertRaises(Plan19SearchError):
                    _run_affected_shell(
                        (entrance,), relations, maximum_attempts=20,
                        maximum_states=30, maximum_depth=2,
                        expected_relation_count=None, apply_relation=_apply,
                        merge_states=_merge, route_coefficients=False,
                        cursor=forged,
                    )

        # Even a freshly rebound digest cannot make a false retained-state
        # checkpoint replay: the exact suffix is compared after reconstruction.
        rebound_bad_checkpoint = replace(
            cursor, cursor_id="", checkpoint_future_ids=tuple(sorted(
                stable_digest({"false_checkpoint": index})
                for index in range(cursor.checkpoint_state_count)
            ))[-16:],
        )
        with self.assertRaisesRegex(Plan19SearchError, "checkpoint"):
            _run_affected_shell(
                (entrance,), relations, maximum_attempts=20,
                maximum_states=30, maximum_depth=2,
                expected_relation_count=None, apply_relation=_apply,
                merge_states=_merge, route_coefficients=False,
                cursor=rebound_bad_checkpoint,
            )

        with self.assertRaisesRegex(Plan19SearchError, "strict inclusive"):
            replace(
                cursor, cursor_id="", stop_reason="retained_state_cap",
            )

    def test_cap_zero_names_first_unvisited(self) -> None:
        entrance = _entrance(_state((1,)), "entry")
        relation = _relation("r", (1,), (2,))
        campaign = _run_affected_shell(
            (entrance,), (relation,), maximum_attempts=0,
            maximum_states=2, maximum_depth=2,
            expected_relation_count=None, apply_relation=_apply,
            merge_states=_merge, route_coefficients=False,
        )
        assert campaign.cursor is not None
        self.assertEqual(campaign.attempt_count, 0)
        self.assertEqual(campaign.cursor.next_index, 0)
        self.assertEqual(campaign.cursor.next_proposal["source_depth"], 1)
        self.assertEqual(campaign.depth_summaries[0].processed_count, 0)

    def test_state_cap_triggering_success_is_not_committed(self) -> None:
        entrance = _entrance(_state((1,)), "entry")
        relation = _relation("r", (1,), (2,))
        capped = _run_affected_shell(
            (entrance,), (relation,), maximum_attempts=1,
            maximum_states=1, maximum_depth=2,
            expected_relation_count=None, apply_relation=_apply,
            merge_states=_merge, route_coefficients=False,
        )
        assert capped.cursor is not None
        self.assertEqual(capped.cursor.stop_reason, "retained_state_cap")
        self.assertEqual(capped.attempt_count, 0)
        self.assertEqual(len(capped.retained_states), 1)
        self.assertEqual(capped.depth_summaries[0].processed_count, 0)

        resumed = _run_affected_shell(
            (entrance,), (relation,), maximum_attempts=1,
            maximum_states=2, maximum_depth=2,
            expected_relation_count=None, apply_relation=_apply,
            merge_states=_merge, route_coefficients=False,
            cursor=capped.cursor,
        )
        one_shot = _run_affected_shell(
            (entrance,), (relation,), maximum_attempts=1,
            maximum_states=2, maximum_depth=2,
            expected_relation_count=None, apply_relation=_apply,
            merge_states=_merge, route_coefficients=False,
        )
        self.assertEqual(resumed.to_data(include_states=True),
                         one_shot.to_data(include_states=True))

    def test_future_dedup_merges_provenance_not_semantics(self) -> None:
        state_a = _state((1, 2), label="a")
        state_b = replace(state_a, labels=("b",))
        entrances = (_entrance(state_a, "a"), _entrance(state_b, "b"))
        campaign = _run_affected_shell(
            entrances, (_relation("absent", (9,), (10,)),),
            maximum_attempts=4, maximum_states=4, maximum_depth=2,
            expected_relation_count=None, apply_relation=_apply,
            merge_states=_merge, route_coefficients=False,
        )
        self.assertEqual(campaign.raw_entrance_count, 2)
        self.assertEqual(campaign.distinct_entrance_count, 1)
        retained = campaign.retained_states[0]
        self.assertEqual(len(retained.entrance_ids), 2)
        self.assertEqual(len(retained.provenance_ids), 4)

    def test_depth_three_is_built_only_after_depth_two_finishes(self) -> None:
        entrance = _entrance(_state((1,)), "entry")
        relations = (
            _relation("to2", (1,), (2,)),
            _relation("to3", (2,), (3,)),
        )
        campaign = _run_affected_shell(
            (entrance,), relations, maximum_attempts=10,
            maximum_states=10, expected_relation_count=None,
            apply_relation=_apply, merge_states=_merge,
            route_coefficients=False,
        )
        self.assertEqual(tuple(row.source_depth
                               for row in campaign.depth_summaries), (1, 2))
        self.assertTrue(all(row.complete for row in campaign.depth_summaries))
        self.assertIn(3, {row.minimum_depth for row in campaign.retained_states})

    def test_initial_interactions_feed_improvement_and_cancellation_counts(
        self,
    ) -> None:
        with patch(
            "u3_plan19_search._entrance_source_signature",
            return_value=((3, 0, 0, 2), 1),
        ):
            cross = _entrance(_state((1,), v=2), "cross", "cross", 1)
            coupled_state = replace(
                _state((2,), v=2),
                core_id=stable_digest({"core": "coupled"}),
            )
            coupled = _entrance(coupled_state, "coupled", "coupled", 1)
            campaign = _run_affected_shell(
                (cross, coupled), (_relation("absent", (9,), (10,)),),
                maximum_attempts=4, maximum_states=4, maximum_depth=2,
                expected_relation_count=None, apply_relation=_apply,
                merge_states=_merge, route_coefficients=False,
            )
        self.assertEqual(campaign.initial_interaction_improvement_count, 2)
        self.assertEqual(campaign.coupled_strict_improvement_count, 1)
        self.assertEqual(campaign.other_strict_improvement_count, 1)
        self.assertEqual(campaign.net_cancellation_count, 2)
        self.assertEqual(campaign.cancellation_interaction_count, 2)

    def test_mixed_raw_entrance_retains_both_origins_without_coupled_credit(
        self,
    ) -> None:
        state = _state((1,), v=2)
        cross_id = stable_digest({"interaction": "mixed-cross"})
        coupled_id = stable_digest({"interaction": "mixed-coupled"})
        with patch(
            "u3_plan19_search._entrance_source_signature",
            return_value=((3, 0, 0, 2), 0),
        ):
            attributions = (
                EntranceAttribution.bind(state, cross_id, "cross", 1),
                EntranceAttribution.bind(state, coupled_id, "coupled", 2),
            )
        entrance = SearchEntrance.bind_many(state, attributions)
        campaign = _run_affected_shell(
            (entrance,), (_relation("absent", (9,), (10,)),),
            maximum_attempts=4, maximum_states=4, maximum_depth=2,
            expected_relation_count=None, apply_relation=_apply,
            merge_states=_merge, route_coefficients=False,
        )
        self.assertEqual(entrance.interaction_kinds, ("coupled", "cross"))
        self.assertEqual(entrance.lift_tiers, (1, 2))
        self.assertEqual(len(entrance.interaction_ids), 2)
        self.assertEqual(campaign.coupled_strict_improvement_count, 0)
        self.assertEqual(campaign.cross_strict_improvement_count, 0)
        self.assertEqual(campaign.mixed_strict_improvement_count, 1)
        self.assertEqual(campaign.other_strict_improvement_count, 1)

    def test_transitive_ancestry_propagates_a_to_b_to_c_without_reexpansion(
        self,
    ) -> None:
        shared_owner = ("seed:0:99",)
        state_a = replace(
            _state((1,), label="a"),
            terms=(_Tagged(_Witness(_key(1)), shared_owner),),
        )
        state_b = replace(
            _state((2,), label="b"),
            terms=(_Tagged(_Witness(_key(2)), shared_owner),),
        )
        entrance_a = _entrance(state_a, "a", "cross", 1)
        entrance_b = _entrance(state_b, "b", "coupled", 1)
        relations = (
            _relation("a-to-b", (1,), (2,)),
            _relation("b-to-c", (2,), (3,)),
        )
        campaign = _run_affected_shell(
            (entrance_a, entrance_b), relations,
            maximum_attempts=10, maximum_states=10, maximum_depth=2,
            expected_relation_count=None, apply_relation=_apply,
            merge_states=_merge, route_coefficients=False,
        )
        self.assertEqual(campaign.attempt_count, 2)
        self.assertEqual(len(campaign.retained_states), 3)
        by_terms = {
            tuple(row.term_key[0] for row in retained.state.terms): retained
            for retained in campaign.retained_states
        }
        state_c = by_terms[(3,)]
        self.assertEqual(state_c.interaction_kinds, ("coupled", "cross"))
        self.assertEqual(len(state_c.entrance_ids), 2)
        self.assertEqual(len(state_c.producer_proposal_ids), 2)
        # B->C was initially coupled-only but final reachability is mixed.
        self.assertGreaterEqual(campaign.mixed_strict_improvement_count, 1)

    def test_proposal_identity_ignores_certificate_provenance(self) -> None:
        from u3_plan19_search import _initial_states

        left = _entrance(_state((1,), label="left"), "left")
        right = _entrance(_state((1,), label="right"), "right")
        relation = _relation("same", (1,), (2,))
        left_retained = tuple(_initial_states((left,), _merge).values())
        right_retained = tuple(_initial_states((right,), _merge).values())
        left_order, _ = _proposal_order(left_retained, (relation,), 1)
        right_order, _ = _proposal_order(right_retained, (relation,), 1)
        self.assertNotEqual(left_order[0].source_state_id,
                            right_order[0].source_state_id)
        self.assertEqual(left_order[0].proposal_id,
                         right_order[0].proposal_id)

    def test_entrance_order_is_canonical_and_resume_cap_may_safely_lower(
        self,
    ) -> None:
        a = _entrance(_state((1, 2), label="a"), "a")
        b_state = replace(
            _state((3,), label="b"), core_id=stable_digest({"core": "b"}),
        )
        b = _entrance(b_state, "b", "coupled")
        absent = (_relation("absent", (9,), (10,)),)
        forward = _run_affected_shell(
            (a, b), absent, maximum_attempts=10, maximum_states=5,
            maximum_depth=2, expected_relation_count=None,
            apply_relation=_apply, merge_states=_merge,
            route_coefficients=False,
        )
        reverse = _run_affected_shell(
            (b, a), absent, maximum_attempts=10, maximum_states=5,
            maximum_depth=2, expected_relation_count=None,
            apply_relation=_apply, merge_states=_merge,
            route_coefficients=False,
        )
        self.assertEqual(forward.to_data(include_states=True),
                         reverse.to_data(include_states=True))

        entrance = _entrance(_state((1, 2)), "resume")
        relations = (
            _relation("r1", (1,), (3,)),
            _relation("r2", (2,), (4,)),
        )
        first = _run_affected_shell(
            (entrance,), relations, maximum_attempts=1,
            maximum_states=10, maximum_depth=2,
            expected_relation_count=None, apply_relation=_apply,
            merge_states=_merge, route_coefficients=False,
        )
        assert first.cursor is not None
        resumed = _run_affected_shell(
            (entrance,), relations, maximum_attempts=2,
            maximum_states=2, maximum_depth=2,
            expected_relation_count=None, apply_relation=_apply,
            merge_states=_merge, route_coefficients=False,
            cursor=first.cursor,
        )
        one_shot = _run_affected_shell(
            (entrance,), relations, maximum_attempts=2,
            maximum_states=2, maximum_depth=2,
            expected_relation_count=None, apply_relation=_apply,
            merge_states=_merge, route_coefficients=False,
        )
        self.assertEqual(resumed.to_data(include_states=True),
                         one_shot.to_data(include_states=True))
        # New caps may equal the already replayed prefix/population.
        equal_boundary = _run_affected_shell(
            (entrance,), relations,
            maximum_attempts=first.cursor.cumulative_attempt_count,
            maximum_states=first.cursor.checkpoint_state_count,
            maximum_depth=2, expected_relation_count=None,
            apply_relation=_apply, merge_states=_merge,
            route_coefficients=False, cursor=first.cursor,
        )
        equal_one_shot = _run_affected_shell(
            (entrance,), relations,
            maximum_attempts=first.cursor.cumulative_attempt_count,
            maximum_states=first.cursor.checkpoint_state_count,
            maximum_depth=2, expected_relation_count=None,
            apply_relation=_apply, merge_states=_merge,
            route_coefficients=False,
        )
        self.assertEqual(equal_boundary.to_data(include_states=True),
                         equal_one_shot.to_data(include_states=True))
        with self.assertRaisesRegex(Plan19SearchError, "replayed checkpoint"):
            _run_affected_shell(
                (entrance,), relations, maximum_attempts=2,
                maximum_states=1, maximum_depth=2,
                expected_relation_count=None, apply_relation=_apply,
                merge_states=_merge, route_coefficients=False,
                cursor=first.cursor,
            )
        with self.assertRaisesRegex(Plan19SearchError, "replayed checkpoint"):
            _run_affected_shell(
                (entrance,), relations,
                maximum_attempts=first.cursor.cumulative_attempt_count - 1,
                maximum_states=first.cursor.checkpoint_state_count,
                maximum_depth=2, expected_relation_count=None,
                apply_relation=_apply, merge_states=_merge,
                route_coefficients=False, cursor=first.cursor,
            )


if __name__ == "__main__":
    unittest.main()
