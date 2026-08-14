#!/usr/bin/env python3
"""Hostile finite-search tests for Plan 20's one-family microclosure."""

from __future__ import annotations

from copy import copy
from dataclasses import dataclass
import unittest
from unittest.mock import patch

from u3_branch import stable_digest
from plan20_records import CriticalPairRow
from u3_plan20_search import (
    ExactSearchSnapshot, MicroclosureOrigin, MicroOperation, Plan20SearchError,
    SelectedFamilyCertificate, classify_critical_pair, compile_microclosure,
    run_selected_family_microclosure,
)


TermKey = tuple[int, tuple[tuple[int, int], ...]]


def _key(column: int) -> TermKey:
    return column, ((column % 729, 1),)


def _id(label: str) -> str:
    return stable_digest({"synthetic_plan20": label})


@dataclass(frozen=True)
class _Tagged:
    term_key: TermKey
    owners: tuple[str, ...]


@dataclass(frozen=True)
class _State:
    terms: tuple[_Tagged, ...]
    v_cells: tuple[int, ...]
    u0_cells: tuple[int, ...]
    u1_cells: tuple[int, ...]
    peak_weight: int
    history: tuple[str, ...] = ()
    boundary_entries: tuple[tuple[int, int], ...] = ((7, 1),)
    target_kind: str = "M3_plus_BC"

    @property
    def future_id(self) -> str:
        return stable_digest({
            "schema": "synthetic_plan20_future_v1",
            "terms": [[row.term_key[0], list(row.term_key[1]),
                       list(row.owners)] for row in self.terms],
            "boundary": [list(row) for row in self.boundary_entries],
        })

    @property
    def state_id(self) -> str:
        return stable_digest({
            "future": self.future_id, "V": list(self.v_cells),
            "U0": list(self.u0_cells), "U1": list(self.u1_cells),
            "peak": self.peak_weight, "history": list(self.history),
        })


def _state(columns: tuple[int, ...], *, v: tuple[int, ...] = (1, 2, 3),
           u0: tuple[int, ...] = (1, 2, 3), peak: int | None = None,
           boundary: tuple[tuple[int, int], ...] = ((7, 1),),
           target_kind: str = "M3_plus_BC") -> _State:
    terms = tuple(_Tagged(_key(column), (f"owner:{column}",))
                  for column in sorted(columns))
    return _State(terms, tuple(sorted(v)), tuple(sorted(u0)), (),
                  len(terms) if peak is None else peak, (), boundary,
                  target_kind)


def _snapshot(state: _State) -> ExactSearchSnapshot:
    return ExactSearchSnapshot(
        state.future_id, state.state_id,
        tuple((row.term_key, row.owners) for row in state.terms),
        state.boundary_entries, _id("sealed-anchor"), state.v_cells,
        state.u0_cells, state.u1_cells, _id("flexible:" + state.state_id),
        _id("nonlinear:" + state.state_id), state.peak_weight,
        state.target_kind,
    )


def _operation(label: str, kind: str, required: tuple[int, ...],
               produced: tuple[int, ...], *, family: str,
               creates: tuple[str, ...] = (),
               discharges: tuple[str, ...] = (),
               action: str | None = None) -> MicroOperation:
    return MicroOperation(
        _id("operation:" + label), kind, family,
        tuple(_key(row) for row in sorted(required)),
        tuple(_key(row) for row in sorted(produced)), creates, discharges,
        action,
    )


def _apply_factory(
    effects: dict[str, tuple[tuple[int, ...], tuple[int, ...],
                             tuple[int, ...]]] | None = None,
):
    effects = {} if effects is None else effects

    def apply(state: _State, operation: MicroOperation,
              maximum_weight: int) -> tuple[_State | None, str]:
        live = {row.term_key: row for row in state.terms}
        if not set(operation.required_terms) <= set(live):
            return None, "required_exact_source_absent"
        inherited = tuple(sorted({owner for key in operation.required_terms
                                  for owner in live[key].owners}))
        rows = [row for key, row in live.items()
                if key not in set(operation.required_terms)]
        rows.extend(_Tagged(key, inherited) for key in operation.produced_terms)
        rows.sort(key=lambda row: row.term_key)
        if len({row.term_key for row in rows}) != len(rows) \
                or len({row.term_key[0] for row in rows}) != len(rows):
            return None, "collision_or_repeated_term"
        if len(rows) > maximum_weight:
            return None, "positive_expansion_frontier"
        v, u0, u1 = effects.get(
            operation.operation_id,
            (state.v_cells, state.u0_cells, state.u1_cells),
        )
        return _State(
            tuple(rows), tuple(sorted(v)), tuple(sorted(u0)),
            tuple(sorted(u1)), max(state.peak_weight, len(rows)),
            state.history + (operation.operation_id,),
            state.boundary_entries, state.target_kind,
        ), "applied"

    return apply


def _family(operations: tuple[MicroOperation, ...], *,
            action_count: int = 1) -> SelectedFamilyCertificate:
    actions = tuple(_id(f"action:{index}") for index in range(action_count))
    operation_ids = tuple(sorted(row.operation_id for row in operations))
    rows = [(action, operation_ids) for action in actions]
    action_images = tuple(sorted(
        (action, operation.operation_id, operation.operation_id)
        for action in actions for operation in operations
    ))
    return SelectedFamilyCertificate(
        _id("component"), operations[0].family_id,
        tuple(sorted(row.operation_id for row in operations)),
        tuple(sorted(_id("effect:" + row.operation_id)
                     for row in operations)), actions, tuple(rows),
        _id("component-digest"), action_images,
    )


class _FakeCampaign:
    campaign_sha256 = _id("campaign")


@dataclass(frozen=True)
class _FakeDisposition:
    source_future_id: str
    operation_id: str
    operation_kind: str
    disposition: str
    missing_source_terms: tuple[TermKey, ...]
    support_shadow_v_cells: tuple[int, ...]
    disposition_id: str


@dataclass(frozen=True)
class _FakeComposite:
    source_future_id: str
    transport_id: str
    transport_direction_id: str
    producer_id: str
    missing_transport_sources: tuple[TermKey, ...]
    missing_transport_v_hit_cells: tuple[int, ...]
    producer_missing_sources: tuple[TermKey, ...]
    producer_source_v_hit_cells: tuple[int, ...]
    disposition: str
    producer_effect_id: str | None
    composite_effect_id: str | None
    disposition_id: str


@dataclass(frozen=True)
class _FakeCoverage:
    source_future_id: str
    transport_id: str
    transport_direction_id: str
    missing_transport_sources: tuple[TermKey, ...]
    missing_transport_v_hit_cells: tuple[int, ...]
    covering_producer_ids: tuple[str, ...]
    summary_id: str


@dataclass(frozen=True)
class _FakeAtlas:
    candidate_families: tuple[object, ...] = ()
    selected_family_id: str | None = None
    dispositions: tuple[object, ...] = ()
    tier1_coverage_summaries: tuple[object, ...] = ()
    tier1_composite_dispositions: tuple[object, ...] = ()
    atlas_sha256: str = _id("atlas")


@dataclass(frozen=True)
class _FakeCandidate:
    decorated_family_id: str


def _forged_cursor(cursor: object, **changes: object) -> object:
    forged = copy(cursor)
    for name, value in changes.items():
        object.__setattr__(forged, name, value)
    return forged


class Plan20SearchTests(unittest.TestCase):
    def test_no_family_is_typed_and_does_not_fabricate_search(self) -> None:
        composite = _FakeComposite(
            _id("source"), _id("transport"), _id("direction"),
            _id("producer"), (_key(9),), (2,), (_key(10),), (3,),
            "producer_source_absent", None, None,
            _id("disposition"),
        )
        summary = _FakeCoverage(
            composite.source_future_id, composite.transport_id,
            composite.transport_direction_id,
            composite.missing_transport_sources,
            composite.missing_transport_v_hit_cells,
            (composite.producer_id,), _id("summary"),
        )
        result = compile_microclosure(
            _FakeCampaign(), _FakeAtlas(
                tier1_coverage_summaries=(summary,),
                tier1_composite_dispositions=(composite,),
            ),
        )
        self.assertEqual(result.status, "complete_no_eligible_family")
        self.assertEqual(result.attempt_count, 0)
        self.assertFalse(result.retained_rows)
        self.assertIsNone(result.cursor)
        assert result.smallest_missing_interface is not None
        self.assertEqual(
            result.smallest_missing_interface.disposition_kind,
            "registered_direction_source_gap",
        )
        self.assertEqual(result.smallest_missing_interface.producer_id,
                         composite.producer_id)
        self.assertEqual(
            len(result.smallest_missing_interface.missing_term_ids), 1,
        )
        self.assertEqual(result.smallest_missing_interface.missing_terms,
                         composite.producer_missing_sources)
        self.assertEqual(result.smallest_missing_interface.coverage_summary_id,
                         summary.summary_id)
        self.assertEqual(
            result.smallest_missing_interface.to_data()["missing_terms"],
            [[composite.producer_missing_sources[0][0],
              [list(row) for row
               in composite.producer_missing_sources[0][1]]]],
        )
        self.assertEqual(result.smallest_missing_interface.reason,
                         "producer_source_absent")
        changed = compile_microclosure(
            _FakeCampaign(), _FakeAtlas(
                tier1_coverage_summaries=(summary,),
                tier1_composite_dispositions=(composite,),
                atlas_sha256=_id("different-atlas"),
            ),
        )
        self.assertNotEqual(result.input_binding_sha256,
                            changed.input_binding_sha256)
        self.assertNotEqual(result.campaign_sha256,
                            changed.campaign_sha256)

    def test_no_family_ignores_raw_open_transport_holes(self) -> None:
        rows = (
            _FakeDisposition(
                _id("s1"), _id("o1"), "directed_relation", "partial",
                (_key(4), _key(5)), (2,), _id("d1"),
            ),
            _FakeDisposition(
                _id("s2"), _id("o2"), "signed_transport",
                "one_companion_hole", (_key(8),), (2, 3), _id("d2"),
            ),
        )
        result = compile_microclosure(
            _FakeCampaign(), _FakeAtlas(dispositions=rows),
        )
        assert result.smallest_missing_interface is not None
        self.assertEqual(result.smallest_missing_interface.operation_id,
                         rows[0].operation_id)
        self.assertEqual(len(result.smallest_missing_interface.missing_term_ids),
                         2)
        self.assertEqual(result.smallest_missing_interface.missing_terms,
                         rows[0].missing_source_terms)
        self.assertIsNone(result.smallest_missing_interface.transport_id)

    def test_multi_hole_interface_names_only_a_verified_supplier(self) -> None:
        missing = (_key(7), _key(8))
        supplied = _FakeComposite(
            _id("source-multi"), _id("transport-multi"),
            _id("direction-multi"), _id("producer-multi"), missing,
            (2, 3), (), (), "transport_owner_or_collision_failure",
            _id("producer-effect"), None, _id("multi-disposition"),
        )
        summary = _FakeCoverage(
            supplied.source_future_id, supplied.transport_id,
            supplied.transport_direction_id, missing, (2, 3),
            (supplied.producer_id,), _id("multi-summary"),
        )
        result = compile_microclosure(
            _FakeCampaign(), _FakeAtlas(
                tier1_coverage_summaries=(summary,),
                tier1_composite_dispositions=(supplied,),
            ),
        )
        interface = result.smallest_missing_interface
        assert interface is not None
        self.assertEqual(interface.producer_id, supplied.producer_id)
        self.assertEqual(len(interface.missing_term_ids), 2)
        self.assertEqual(interface.missing_terms, missing)
        self.assertEqual(interface.coverage_summary_id, summary.summary_id)
        self.assertEqual(interface.reason,
                         "transport_owner_or_collision_failure")

    def test_live_covering_failure_is_not_mislabeled_no_supplier(self) -> None:
        for reason, effect_id in (
            ("producer_invalid", None),
            ("producer_output_cancelled", _id("cancelled-producer-effect")),
        ):
            with self.subTest(reason=reason):
                attempt = _FakeComposite(
                    _id("source-covering"), _id("transport-covering"),
                    _id("direction-covering"), _id("producer-covering"),
                    (_key(11), _key(12)), (4,), (), (), reason,
                    effect_id, None, _id("covering-failure:" + reason),
                )
                summary = _FakeCoverage(
                    attempt.source_future_id, attempt.transport_id,
                    attempt.transport_direction_id,
                    attempt.missing_transport_sources,
                    attempt.missing_transport_v_hit_cells,
                    (attempt.producer_id,), _id("covering-summary:" + reason),
                )
                result = compile_microclosure(
                    _FakeCampaign(), _FakeAtlas(
                        tier1_coverage_summaries=(summary,),
                        tier1_composite_dispositions=(attempt,),
                    ),
                )
                interface = result.smallest_missing_interface
                assert interface is not None
                self.assertEqual(interface.producer_id, attempt.producer_id)
                self.assertEqual(interface.reason, reason)

    def test_atlas_cannot_name_a_family_without_candidates(self) -> None:
        with self.assertRaisesRegex(Plan20SearchError, "selection disagrees"):
            compile_microclosure(
                _FakeCampaign(),
                _FakeAtlas(selected_family_id=_id("fabricated")),
            )

    def test_positive_live_wrapper_runs_the_bound_selected_bundle(self) -> None:
        import u3_plan20_search as search
        family_id = _id("family")
        repair = _operation("repair", "selected_family", (1,), (2,),
                            family=family_id)
        family = _family((repair,))
        bundle = search._LiveSelectedBundle(
            family, (MicroclosureOrigin(
                _state((1,)), _state((1,)).future_id, family.component_id,
                (_id("action:0"),), (1, 2, 3),
                (_id("effect:" + repair.operation_id),),
                (_state((1,)).state_id,),
            ),), (repair,), (), (), _apply_factory(), _snapshot,
        )
        candidate = _FakeCandidate(family_id)
        atlas = _FakeAtlas(
            candidate_families=(candidate,), selected_family_id=family_id,
        )
        with patch.object(search, "_compile_live_selected_bundle",
                          return_value=bundle) as compiler:
            result = compile_microclosure(
                _FakeCampaign(), atlas, maximum_attempts=2,
                maximum_states=3,
            )
        compiler.assert_called_once()
        self.assertEqual(result.status, "complete_selected_family")
        self.assertTrue(any(row.family_use_count == 1
                            for row in result.retained_rows))

    def test_selected_family_requires_complete_hroot_saturation(self) -> None:
        family_id = _id("family")
        left = _operation("left", "selected_family", (1,), (2,),
                          family=family_id)
        right = _operation("right", "selected_family", (3,), (4,),
                           family=family_id)
        valid = _family((left, right), action_count=2)
        self.assertEqual(len(valid.action_operation_rows), 2)
        with self.assertRaisesRegex(Plan20SearchError, "H_root-saturated"):
            SelectedFamilyCertificate(
                valid.component_id, valid.family_id, valid.operation_ids,
                valid.effect_ids, valid.hroot_action_ids,
                ((valid.hroot_action_ids[0], (left.operation_id,)),),
                valid.component_digest, valid.operation_action_image_rows,
            )

    def test_disjoint_pair_replays_both_orders_to_one_future(self) -> None:
        family_id = _id("family")
        economy = _operation("economy", "economy", (1,), (2,),
                             family=_id("economy-family"))
        repair = _operation("repair", "selected_family", (3,), (4,),
                            family=family_id)
        family = _family((repair,))
        pair = classify_critical_pair(
            component_id=family.component_id, family=family,
            economy_edge_id=_id("edge"), economy_operation=economy,
            repair_operation=repair, economy_source=_state((1, 3)),
            apply_operation=_apply_factory(), snapshot_state=_snapshot,
        )
        self.assertEqual(pair.pair_class, "disjoint_commuting")
        self.assertEqual(len(pair.branch_operation_ids), 2)
        self.assertEqual(len(set(pair.branch_result_future_ids)), 1)
        self.assertTrue(pair.exact_replay)

    def test_product_consuming_and_precursor_orders_are_forced(self) -> None:
        family_id = _id("family")
        economy = _operation("economy", "economy", (1,), (2,),
                             family=_id("economy-family"))
        consuming = _operation("consume", "selected_family", (2,), (3,),
                               family=family_id)
        precursor = _operation("precursor", "selected_family", (4,), (1,),
                               family=family_id)
        for repair, source, expected in (
            (consuming, _state((1,)), "product_consuming"),
            (precursor, _state((4,)), "precursor_producing"),
        ):
            with self.subTest(expected=expected):
                family = _family((repair,))
                pair = classify_critical_pair(
                    component_id=family.component_id, family=family,
                    economy_edge_id=_id("edge:" + expected),
                    economy_operation=economy, repair_operation=repair,
                    economy_source=source, apply_operation=_apply_factory(),
                    snapshot_state=_snapshot,
                )
                self.assertEqual(pair.pair_class, expected)
                self.assertEqual(len(pair.branch_operation_ids), 1)
                self.assertTrue(pair.exact_replay)

    def test_overlapping_pair_joins_only_after_exact_closers(self) -> None:
        family_id = _id("family")
        economy = _operation("economy", "economy", (1,), (2,),
                             family=_id("economy-family"))
        repair = _operation("repair", "selected_family", (1,), (3,),
                            family=family_id)
        close_left = _operation("close-left", "closer", (2,), (4,),
                                family=_id("closer-family"))
        close_right = _operation("close-right", "closer", (3,), (4,),
                                 family=_id("closer-family"))
        family = _family((repair,))
        pair = classify_critical_pair(
            component_id=family.component_id, family=family,
            economy_edge_id=_id("edge"), economy_operation=economy,
            repair_operation=repair, economy_source=_state((1,)),
            apply_operation=_apply_factory(), snapshot_state=_snapshot,
            closing_operations=(close_left, close_right),
        )
        self.assertEqual(pair.pair_class, "overlapping_joinable")
        self.assertEqual(set(pair.closing_operation_ids),
                         {close_left.operation_id, close_right.operation_id})
        self.assertEqual(len(set(pair.branch_result_future_ids)), 1)

    def test_microclosure_uses_family_once_and_only_causal_closers(self) -> None:
        family_id = _id("family")
        obligation = _id("obligation")
        repair = _operation(
            "repair", "selected_family", (1,), (2,), family=family_id,
            creates=(obligation,),
        )
        product_closer = _operation(
            "product-closer", "closer", (2,), (3,),
            family=_id("closer-family"),
        )
        obligation_closer = _operation(
            "obligation-closer", "closer", (3,), (4,),
            family=_id("closer-family"), discharges=(obligation,),
        )
        unrelated = _operation(
            "unrelated", "closer", (9,), (10,),
            family=_id("closer-family"),
        )
        effects = {
            repair.operation_id: ((1, 2), (1, 2), ()),
            product_closer.operation_id: ((1,), (1,), ()),
            obligation_closer.operation_id: ((), (), ()),
        }
        result = run_selected_family_microclosure(
            initial_states=(_state((1, 9)),), family=_family((repair,)),
            selected_operations=(repair,),
            closer_operations=(product_closer, obligation_closer, unrelated),
            apply_operation=_apply_factory(effects), snapshot_state=_snapshot,
            maximum_attempts=20, maximum_states=20,
        )
        self.assertEqual(result.status, "complete_selected_family")
        self.assertTrue(all(row.family_use_count in (0, 1)
                            for row in result.retained_rows))
        selected_rows = [row for row in result.retained_rows
                         if row.family_use_count == 1]
        self.assertTrue(selected_rows)
        self.assertLessEqual(max(len(row.closer_operation_ids)
                                 for row in selected_rows), 2)
        self.assertFalse(any(unrelated.operation_id in row.closer_operation_ids
                             for row in selected_rows))
        self.assertTrue(any(not row.companion_obligation_ids
                            and len(row.closer_operation_ids) == 2
                            for row in selected_rows))
        self.assertEqual(result.tradeoff_frontier.minimum_weight_by_v[0],
                         (0, 2))
        self.assertTrue(result.support_feasible_hooks)
        self.assertTrue(all(row.route == "open_support_feasible_only"
                            for row in result.support_feasible_hooks))

    def test_critical_pair_closer_is_bound_to_its_repair_operation(self) -> None:
        family_id = _id("family:pair-local")
        repair_a = _operation(
            "pair-local-a", "selected_family", (1,), (2,), family=family_id,
        )
        repair_b = _operation(
            "pair-local-b", "selected_family", (1,), (3,), family=family_id,
        )
        closer = _operation(
            "pair-local-closer", "closer", (9,), (10,),
            family=_id("closer-family:pair-local"),
        )
        family = _family((repair_a, repair_b))
        pair = CriticalPairRow(
            family.component_id, family.family_id, _id("economy-edge:pair-local"),
            repair_a.operation_id, "precursor_producing",
            ((repair_a.operation_id, closer.operation_id),),
            (_id("pair-local-result"),),
            (closer.operation_id,), True, None,
        )
        result = run_selected_family_microclosure(
            initial_states=(_state((1, 9)),), family=family,
            selected_operations=(repair_a, repair_b),
            closer_operations=(closer,), critical_pairs=(pair,),
            apply_operation=_apply_factory(), snapshot_state=_snapshot,
            maximum_attempts=10, maximum_states=10,
        )
        self.assertTrue(any(
            node.selected_operation_id == repair_a.operation_id
            and closer.operation_id in node.closer_operation_ids
            for node in result.retained_nodes
        ))
        self.assertFalse(any(
            node.selected_operation_id == repair_b.operation_id
            and closer.operation_id in node.closer_operation_ids
            for node in result.retained_nodes
        ))

    def test_disjoint_pair_economy_suffix_is_a_repair_local_closer(self) -> None:
        family_id = _id("family:disjoint-suffix")
        repair = _operation(
            "disjoint-suffix-repair", "selected_family", (1,), (2,),
            family=family_id,
        )
        economy = _operation(
            "disjoint-suffix-economy", "economy", (9,), (10,),
            family=_id("economy-family:disjoint-suffix"),
        )
        family = _family((repair,))
        source = _state((1, 9))
        pair = classify_critical_pair(
            component_id=family.component_id, family=family,
            economy_edge_id=_id("economy-edge:disjoint-suffix"),
            economy_operation=economy, repair_operation=repair,
            economy_source=source, apply_operation=_apply_factory(),
            snapshot_state=_snapshot,
        )
        self.assertEqual(pair.pair_class, "disjoint_commuting")
        economy_closer = MicroOperation(
            economy.operation_id, "closer", economy.family_id,
            economy.required_terms, economy.produced_terms,
            economy.creates_obligation_ids,
            economy.discharges_obligation_ids, economy.hroot_action_id,
        )
        result = run_selected_family_microclosure(
            initial_states=(source,), family=family,
            selected_operations=(repair,),
            closer_operations=(economy_closer,), critical_pairs=(pair,),
            apply_operation=_apply_factory(), snapshot_state=_snapshot,
            maximum_attempts=4, maximum_states=4,
        )
        self.assertTrue(any(
            node.selected_operation_id == repair.operation_id
            and economy.operation_id in node.closer_operation_ids
            for node in result.retained_nodes
        ))

    def test_explicit_origin_baseline_must_equal_its_exact_state(self) -> None:
        family_id = _id("family:origin-baseline-guard")
        repair = _operation(
            "origin-baseline-guard", "selected_family", (1,), (2,),
            family=family_id,
        )
        family = _family((repair,))
        source = _state((1,), v=(1,), u0=())
        forged = MicroclosureOrigin(
            source, source.future_id, family.component_id,
            (_id("origin-action:forged-baseline"),), (99,),
            (_id("origin-effect:forged-baseline"),), (source.state_id,),
        )
        with self.assertRaisesRegex(Plan20SearchError, "baseline V"):
            run_selected_family_microclosure(
                initial_states=(source,), family=family, origins=(forged,),
                selected_operations=(repair,), closer_operations=(),
                apply_operation=_apply_factory(), snapshot_state=_snapshot,
            )

    def test_continuation_identity_keeps_obligations_and_selected_operation(self) -> None:
        family_id = _id("family")
        obligation = _id("obligation")
        repair_a = _operation(
            "repair-a", "selected_family", (1,), (2,), family=family_id,
            creates=(obligation,),
        )
        repair_b = _operation(
            "repair-b", "selected_family", (1,), (2,), family=family_id,
        )
        result = run_selected_family_microclosure(
            initial_states=(_state((1,)),),
            family=_family((repair_a, repair_b), action_count=2),
            selected_operations=(repair_a, repair_b), closer_operations=(),
            apply_operation=_apply_factory(), snapshot_state=_snapshot,
            maximum_attempts=10, maximum_states=10,
        )
        selected = [row for row in result.retained_rows
                    if row.family_use_count == 1]
        counts = {}
        for row in selected:
            counts.setdefault(row.algebraic_future_id, []).append(row)
        same_future = max(counts.values(), key=len)
        self.assertEqual(len(same_future), 2)
        self.assertEqual(len({row.continuation_id for row in same_future}), 2)
        self.assertEqual({len(row.companion_obligation_ids)
                          for row in same_future}, {0, 1})

    def test_causal_discovery_colours_merge_outside_continuation_identity(self) -> None:
        import u3_plan20_search as search
        family_id = _id("family:causal-annotation")
        repair = _operation(
            "causal-annotation", "selected_family", (1,), (2,),
            family=family_id,
        )
        family = _family((repair,))
        source = _state((1,))
        snapshot = _snapshot(source)
        common = dict(
            component_id=family.component_id, family_id=family.family_id,
            origin_ids=(_id("causal-origin"),), family_use_count=0,
            companion_obligation_ids=(), selected_operation_id=None,
            closer_operation_ids=(),
        )
        left = search._make_node(
            source, snapshot, causal_colors=("discovered:left",),
            provenance_ids=(_id("causal-provenance:left"),), **common,
        )
        right = search._make_node(
            source, snapshot, causal_colors=("discovered:right",),
            provenance_ids=(_id("causal-provenance:right"),), **common,
        )
        self.assertEqual(left.continuation_id, right.continuation_id)
        left_proposal = search._schedule_level(
            (left,), (repair,), (), 0, {},
        )[0]
        right_proposal = search._schedule_level(
            (right,), (repair,), (), 0, {},
        )[0]
        self.assertEqual(left_proposal.proposal_id,
                         right_proposal.proposal_id)
        merged = search._merge_nodes(left, right)
        self.assertEqual(merged.causal_colors,
                         ("discovered:left", "discovered:right"))

    def test_converged_continuation_retains_each_origin_baseline_tradeoff(self) -> None:
        family_id = _id("family:origin-convergence")
        repair = _operation(
            "origin-convergence", "selected_family", (1,), (2,),
            family=family_id,
        )
        family = _family((repair,))
        left = _state((1,), v=(1,), u0=())
        right = _state((1,), v=(2,), u0=())
        left_origin = MicroclosureOrigin(
            left, left.future_id, family.component_id,
            (_id("origin-action:left"),), left.v_cells,
            (_id("origin-effect:left"),), (left.state_id,),
        )
        right_origin = MicroclosureOrigin(
            right, right.future_id, family.component_id,
            (_id("origin-action:right"),), right.v_cells,
            (_id("origin-effect:right"),), (right.state_id,),
        )
        result = run_selected_family_microclosure(
            initial_states=(left, right), family=family,
            origins=(left_origin, right_origin),
            selected_operations=(repair,), closer_operations=(),
            apply_operation=_apply_factory({
                repair.operation_id: ((2,), (), ()),
            }), snapshot_state=_snapshot,
            maximum_attempts=4, maximum_states=4,
        )
        children = [node for node in result.retained_nodes
                    if node.family_use_count == 1]
        self.assertEqual(len(children), 1)
        self.assertEqual(set(children[0].origin_ids),
                         {left_origin.origin_id, right_origin.origin_id})
        self.assertFalse(any(
            color.startswith(("origin:", "root_action:", "baseline:"))
            for color in children[0].causal_colors
        ))
        rows = {
            row[1]: row for row in result.tradeoff_frontier.exact_rows
            if row[0] == children[0].continuation_id
        }
        self.assertEqual(rows[left_origin.origin_id][8], (1,))
        self.assertEqual(rows[left_origin.origin_id][9], (2,))
        self.assertEqual(rows[right_origin.origin_id][8], ())
        self.assertEqual(rows[right_origin.origin_id][9], ())
        payload_rows = dict(
            (row[0], tuple(row[1]))
            for row in result.to_data()["continuation_origin_rows"]
        )
        self.assertEqual(set(payload_rows[children[0].continuation_id]),
                         {left_origin.origin_id, right_origin.origin_id})

    def test_cursor_binds_origin_baseline_and_action_annotations(self) -> None:
        family_id = _id("family:origin-cursor")
        repair = _operation(
            "origin-cursor", "selected_family", (1,), (2,),
            family=family_id,
        )
        family = _family((repair,))
        source = _state((1,), v=(1,), u0=())
        origin = MicroclosureOrigin(
            source, source.future_id, family.component_id,
            (_id("origin-cursor-action"),), source.v_cells,
            (_id("origin-cursor-effect"),), (source.state_id,),
        )
        capped = run_selected_family_microclosure(
            initial_states=(source,), family=family, origins=(origin,),
            selected_operations=(repair,), closer_operations=(),
            apply_operation=_apply_factory(), snapshot_state=_snapshot,
            maximum_attempts=0, maximum_states=2,
        )
        assert capped.cursor is not None
        changed_state = _state((1,), v=(2,), u0=())
        changed_origins = (
            (source, MicroclosureOrigin(
                source, source.future_id, family.component_id,
                (_id("origin-cursor-action:changed"),), source.v_cells,
                origin.seed_effect_ids, origin.source_provenance_ids,
            )),
            (changed_state, MicroclosureOrigin(
                changed_state, changed_state.future_id, family.component_id,
                origin.root_action_ids, changed_state.v_cells,
                origin.seed_effect_ids, (changed_state.state_id,),
            )),
        )
        for changed_source, changed in changed_origins:
            with self.subTest(origin=changed.origin_id), \
                    self.assertRaisesRegex(Plan20SearchError,
                                           "prefix replay"):
                run_selected_family_microclosure(
                    initial_states=(changed_source,), family=family,
                    origins=(changed,), selected_operations=(repair,),
                    closer_operations=(), apply_operation=_apply_factory(),
                    snapshot_state=_snapshot, maximum_attempts=2,
                    maximum_states=2, cursor=capped.cursor,
                )

    def test_attempt_cursor_split_resume_equals_one_shot(self) -> None:
        family_id = _id("family")
        operations = (
            _operation("r1", "selected_family", (1,), (3,), family=family_id),
            _operation("r2", "selected_family", (2,), (4,), family=family_id),
        )
        family = _family(operations, action_count=2)
        first = run_selected_family_microclosure(
            initial_states=(_state((1, 2)),), family=family,
            selected_operations=operations, closer_operations=(),
            apply_operation=_apply_factory(), snapshot_state=_snapshot,
            maximum_attempts=1, maximum_states=10,
        )
        self.assertEqual(first.status, "unknown_frontier")
        assert first.cursor is not None
        self.assertEqual(first.cursor.stop_reason, "attempt_cap")
        resumed = run_selected_family_microclosure(
            initial_states=(_state((1, 2)),), family=family,
            selected_operations=operations, closer_operations=(),
            apply_operation=_apply_factory(), snapshot_state=_snapshot,
            maximum_attempts=10, maximum_states=10, cursor=first.cursor,
        )
        one_shot = run_selected_family_microclosure(
            initial_states=(_state((1, 2)),), family=family,
            selected_operations=operations, closer_operations=(),
            apply_operation=_apply_factory(), snapshot_state=_snapshot,
            maximum_attempts=10, maximum_states=10,
        )
        self.assertEqual(resumed.to_data(include_states=True),
                         one_shot.to_data(include_states=True))

    def test_state_cap_triggering_success_is_uncommitted(self) -> None:
        family_id = _id("family")
        repair = _operation("repair", "selected_family", (1,), (2,),
                            family=family_id)
        family = _family((repair,))
        capped = run_selected_family_microclosure(
            initial_states=(_state((1,)),), family=family,
            selected_operations=(repair,), closer_operations=(),
            apply_operation=_apply_factory(), snapshot_state=_snapshot,
            maximum_attempts=1, maximum_states=1,
        )
        assert capped.cursor is not None
        self.assertEqual(capped.cursor.stop_reason, "retained_state_cap")
        self.assertEqual(capped.attempt_count, 0)
        self.assertEqual(len(capped.retained_rows), 1)
        self.assertTrue(capped.cursor.cap_triggering_proposal_uncommitted)
        resumed = run_selected_family_microclosure(
            initial_states=(_state((1,)),), family=family,
            selected_operations=(repair,), closer_operations=(),
            apply_operation=_apply_factory(), snapshot_state=_snapshot,
            maximum_attempts=1, maximum_states=2, cursor=capped.cursor,
        )
        one_shot = run_selected_family_microclosure(
            initial_states=(_state((1,)),), family=family,
            selected_operations=(repair,), closer_operations=(),
            apply_operation=_apply_factory(), snapshot_state=_snapshot,
            maximum_attempts=1, maximum_states=2,
        )
        self.assertEqual(resumed.to_data(include_states=True),
                         one_shot.to_data(include_states=True))

    def test_state_cap_cannot_drop_a_frozen_root(self) -> None:
        family_id = _id("family")
        repair = _operation("repair", "selected_family", (1,), (2,),
                            family=family_id)
        with self.assertRaisesRegex(Plan20SearchError, "root frontier"):
            run_selected_family_microclosure(
                initial_states=(_state((1,)), _state((1, 3))),
                family=_family((repair,)), selected_operations=(repair,),
                closer_operations=(), apply_operation=_apply_factory(),
                snapshot_state=_snapshot, maximum_attempts=2,
                maximum_states=1,
            )

    def test_cursor_mutations_fail_prefix_replay(self) -> None:
        family_id = _id("family")
        repair = _operation("repair", "selected_family", (1,), (2,),
                            family=family_id)
        family = _family((repair,))
        capped = run_selected_family_microclosure(
            initial_states=(_state((1,)),), family=family,
            selected_operations=(repair,), closer_operations=(),
            apply_operation=_apply_factory(), snapshot_state=_snapshot,
            maximum_attempts=0, maximum_states=2,
        )
        assert capped.cursor is not None
        for mutation in (
            {"family_digest": "f" * 64},
            {"source_frontier_sha256": "f" * 64},
            {"retained_state_sha256": "f" * 64},
            {"processed_outcome_sha256": "f" * 64},
            {"next_index": capped.cursor.next_index + 1},
            {"stop_reason": "retained_state_cap"},
            {"checkpoint_continuation_ids": ("f" * 64,)},
            {"cursor_id": "f" * 64},
        ):
            with self.subTest(mutation=mutation):
                forged = _forged_cursor(capped.cursor, **mutation)
                with self.assertRaises(Exception):
                    run_selected_family_microclosure(
                        initial_states=(_state((1,)),), family=family,
                        selected_operations=(repair,), closer_operations=(),
                        apply_operation=_apply_factory(),
                        snapshot_state=_snapshot, maximum_attempts=2,
                        maximum_states=2, cursor=forged,
                    )

    def test_open_target_cannot_be_labeled_m3(self) -> None:
        state = _state((1,), boundary=((7, 1),), target_kind="M3")
        with self.assertRaisesRegex(Plan20SearchError, "mislabeled"):
            _snapshot(state)

    def test_closed_target_cannot_be_labeled_open_m3_plus_bc(self) -> None:
        state = _state((1,), boundary=(), target_kind="M3_plus_BC")
        with self.assertRaisesRegex(Plan20SearchError, "mislabeled"):
            _snapshot(state)

    def test_v_empty_closed_target_routes_to_coefficient_finalizer(self) -> None:
        family_id = _id("family")
        repair = _operation("repair", "selected_family", (1,), (2,),
                            family=family_id)
        closed = _state((1,), v=(1,), u0=(), boundary=(), target_kind="M3")
        effects = {repair.operation_id: ((), (), ())}
        result = run_selected_family_microclosure(
            initial_states=(closed,), family=_family((repair,)),
            selected_operations=(repair,), closer_operations=(),
            apply_operation=_apply_factory(effects), snapshot_state=_snapshot,
            maximum_attempts=2, maximum_states=4,
        )
        hooks = [row for row in result.support_feasible_hooks
                 if row.target_kind == "M3" and row.weight == 1]
        self.assertTrue(hooks)
        self.assertEqual(hooks[-1].route, "coefficient_brent_finalizer")


if __name__ == "__main__":
    unittest.main()
