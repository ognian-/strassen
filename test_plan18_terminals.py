#!/usr/bin/env python3
"""Focused producer-free tests for Plan 18's exact terminal foundation."""

from __future__ import annotations

from collections import Counter
from dataclasses import replace
from unittest import TestCase, main
from unittest.mock import patch

from plan17_records import TermWitness
from plan18_records import (
    EXPECTED_TERMINAL_FIXTURE_SHA256,
    DirectedExactRelation,
    ExactRelation,
    ParkedPlan17Cursor,
    Plan18RecordError,
    Plan18TerminalFixture,
    PremiseMeasurements,
    SingleSeedTerminal,
)
from u3_branch import stable_digest
from u3_plan18_terminals import (
    Plan18TerminalError, compile_terminal_atlas, terminal_atlas_report,
    verify_terminal_fixture,
)


class Plan18TerminalFoundationTests(TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.atlas = compile_terminal_atlas()
        cls.fixture = cls.atlas.fixture

    def test_fast_fixture_has_every_frozen_population_and_premise(self) -> None:
        premise = self.atlas.premise
        self.assertEqual(premise.application_state_count, 2_526)
        self.assertEqual(premise.application_route_count, 2_526)
        self.assertEqual(len(self.atlas.terminals), 138)
        self.assertEqual(len(self.atlas.relations), 258)
        self.assertEqual(len(self.atlas.directed_relations), 516)
        self.assertEqual(sum(
            len(direction.move_ids) for relation in self.atlas.relations
            for direction in relation.directions
        ), 624)
        self.assertEqual(len(self.atlas.coupled_applications), 24)
        self.assertEqual(
            (premise.maximum_terminal_cost,
             premise.maximum_positive_relation_delta,
             premise.maximum_source_depth),
            (4, 4, 3),
        )

    def test_terminal_cost_routes_and_authority_are_retained(self) -> None:
        self.assertEqual(
            Counter(row.cost for row in self.atlas.terminals),
            Counter({1: 18, 2: 18, 3: 30, 4: 72}),
        )
        routes = tuple(route for row in self.atlas.terminals
                       for route in row.routes)
        self.assertEqual(len(routes), 2_526)
        self.assertEqual(
            Counter(row.origin_authority for row in routes),
            Counter({"H_root_semantic_only": 2_105,
                     "fixture_identity_rooted": 421}),
        )
        self.assertTrue(all(
            row.seed_term.entries
            == tuple(sorted(row.seed_term.entries))
            and all(type(term) is TermWitness for term in row.endpoint_terms)
            and row.routes
            for row in self.atlas.terminals
        ))
        self.assertTrue(any(row.steps for row in routes))
        self.assertTrue(all(
            len(row.state_path_ids) == len(row.steps) + 1
            and row.state_path_ids[-1] == row.application_state_id
            for row in routes
        ))

    def test_exact_relation_dedup_preserves_moves_and_inverse_sides(self) -> None:
        shapes = Counter(
            (len(row.required_terms), len(row.produced_terms))
            for row in self.atlas.directed_relations
        )
        self.assertEqual(shapes, Counter({
            (1, 2): 114, (2, 1): 114,
            (1, 4): 72, (4, 1): 72,
            (1, 5): 60, (5, 1): 60,
            (2, 2): 24,
        }))
        self.assertTrue(all(
            relation.forward.required_terms == relation.reverse.produced_terms
            and relation.forward.produced_terms == relation.reverse.required_terms
            and relation.forward.authority == "exact_local_substitution"
            and relation.reverse.authority == "exact_local_substitution"
            for relation in self.atlas.relations
        ))
        self.assertEqual(
            len({move for row in self.atlas.directed_relations
                 for move in row.move_ids}),
            624,
        )

    def test_coupled_teachers_retain_sources_owners_and_nonpromotion(self) -> None:
        rows = self.atlas.coupled_applications
        self.assertEqual(Counter(
            (len(row.source_state_ids), row.source_cost, row.result_cost)
            for row in rows
        ), Counter({(2, 7, 7): 12, (2, 8, 7): 12}))
        self.assertTrue(all(
            row.authority == "abstract_coupled_exact"
            and row.coordinate_context_disposition == "not_reconstructed"
            and len({owner for _, owner in row.required_term_owners}) >= 2
            and len(row.source_route_ids) == len(row.source_state_ids)
            for row in rows
        ))

    def test_parked_legacy_cursor_is_literal_and_not_reordered(self) -> None:
        cursor = self.atlas.parked_cursor
        self.assertEqual(cursor.convention,
                         "inclusive_first_unvisited_zero_based")
        self.assertEqual(cursor.cursor_stage, "independent_raw_state_combo")
        self.assertEqual(cursor.processed_attempt_count, 100_000)
        self.assertEqual(cursor.next_state_ids, (
            "0006f02a8aa8da60a3fb6adf256b18cc7441f3bf6f7a6b08872f4ffb35e3d290",
            "3b1cbb090f55f43082f3aff81759aec01771daab993f07e85e67e4fa1dfcd0a7",
            "59624174d4dac461ad17f6e92bc72edabf9bde35877b2e5ae50f29f49864eb04",
        ))
        self.assertEqual(cursor.next_joint_state_id,
            "c0bd87e17d596f7909dfc855e99721e2ed4bb48879fe904446467a83a4523bfe")
        self.assertEqual(cursor.processed_prefix_sha256,
            "3e96da05e1b1d3f3d6d9aa0b2a1d80d56e276e8fc053c9f104c8c31fa2dc2951")
        self.assertEqual(cursor.disposition, "parked_not_resumed")

    def test_fixture_codec_round_trip_rebuilds_literal_witnesses(self) -> None:
        encoded = self.fixture.to_data()
        rebuilt = Plan18TerminalFixture.from_data(encoded)
        self.assertEqual(rebuilt, self.fixture)
        self.assertEqual(rebuilt.fixture_sha256,
                         "8c3982e94fe3af42a718bcb3b9a42ce380927162b9479a8e602ded109bf4a7d2")
        self.assertIsNot(
            rebuilt.terminals[0].endpoint_terms[0],
            self.fixture.terminals[0].endpoint_terms[0],
        )
        verify_terminal_fixture(rebuilt)

    def test_fast_path_does_not_import_or_start_plan17_producer(self) -> None:
        # The compact loader is already cached in this process, so clear only
        # the public atlas wrapper and make any cold producer invocation fatal.
        compile_terminal_atlas.cache_clear()
        with patch(
            "u3_plan17_factorizations.compile_factorization_atlas",
            side_effect=AssertionError("cold Plan-17 producer was started"),
        ):
            atlas = compile_terminal_atlas()
        self.assertEqual(len(atlas.terminals), 138)

    def test_mutation_same_column_different_signing_is_rejected(self) -> None:
        terminal = self.fixture.terminals[0]
        term = terminal.endpoint_terms[0]
        factors = (
            tuple(-value for value in term.factors[0]),
            term.factors[1], term.factors[2],
        )
        with self.assertRaisesRegex(Exception, "expand|digest"):
            forged = TermWitness(
                term.column, term.entries, factors, term.spatial_class,
                term.profile, term.flexible, term.term_sha256,
            )
            replace(terminal, endpoint_terms=(forged,) + terminal.endpoint_terms[1:])

    def test_mutation_semantic_route_cannot_be_promoted(self) -> None:
        terminal = next(row for row in self.fixture.terminals
                        if any(route.origin_authority == "H_root_semantic_only"
                               for route in row.routes))
        route = next(row for row in terminal.routes
                     if row.origin_authority == "H_root_semantic_only")
        # This is the other *valid* label, so rejection proves the route ID
        # binds authority rather than merely checking an enum.
        with self.assertRaisesRegex(Plan18RecordError, "route ID"):
            replace(route, origin_authority="fixture_identity_rooted")

    def test_mutation_route_id_and_endpoint_migration_are_rejected(self) -> None:
        route = self.fixture.terminals[0].routes[0]
        with self.assertRaisesRegex(Plan18RecordError, "route ID"):
            replace(route, route_id="f" * 64)

        by_seed = {}
        for terminal in self.fixture.terminals:
            by_seed.setdefault(terminal.seed_id, []).append(terminal)
        source, target = next(
            pair[:2] for pair in by_seed.values() if len(pair) >= 2
        )
        foreign_route = source.routes[0]
        with self.assertRaisesRegex(Plan18RecordError, "route|migrated|endpoint"):
            replace(target, routes=(foreign_route,))

    def test_mutation_rehashed_intermediate_prefix_is_rejected(self) -> None:
        terminal = next(
            row for row in self.fixture.terminals
            if any(route.steps for route in row.routes)
        )
        route = next(row for row in terminal.routes if row.steps)
        other_state_id = next(
            candidate.application_state_id
            for candidate_terminal in self.fixture.terminals
            for candidate in candidate_terminal.routes
            if candidate.application_state_id not in route.state_path_ids
        )
        bad_steps = (
            replace(route.steps[0], source_state_id=other_state_id),
        ) + route.steps[1:]
        bad_path = (other_state_id,) + route.state_path_ids[1:]
        payload = {
            "schema": "plan18_terminal_application_route_v1",
            "application_state_id": route.application_state_id,
            "start_state_id": other_state_id,
            "seed_id": route.seed_id,
            "orbit_family_id": route.orbit_family_id,
            "origin_authority": route.origin_authority,
            "origin_entry_ids": list(route.origin_entry_ids),
            "state_path_ids": list(bad_path),
            "move_ids": [row.move_id for row in bad_steps],
            "peak_cost": route.peak_cost,
            "resources": list(route.resource_columns),
            "causal": [[term[0], [list(entry) for entry in term[1]]]
                       for term in route.causal_terms],
            "companions": [[term[0], [list(entry) for entry in term[1]]]
                           for term in route.companion_ports],
        }
        bad_route = replace(
            route, route_id=stable_digest(payload),
            start_state_id=other_state_id, state_path_ids=bad_path,
            steps=bad_steps,
        )
        bad_terminal = replace(terminal, routes=tuple(sorted(
            (bad_route if row == route else row for row in terminal.routes),
            key=lambda row: row.route_id,
        )))
        with self.assertRaisesRegex(Plan18RecordError, "prefix|intermediate"):
            replace(self.fixture, terminals=tuple(
                bad_terminal if row == terminal else row
                for row in self.fixture.terminals
            ))

    def test_mutation_coupled_id_and_positional_bindings_are_rejected(self) -> None:
        coupled = self.fixture.coupled_applications[0]
        with self.assertRaisesRegex(Plan18RecordError, "teacher ID"):
            replace(coupled, application_id="f" * 64)

        mixed = next(
            row for row in self.fixture.coupled_applications
            if len(set(row.source_authorities)) > 1
        )
        bad = replace(
            mixed,
            source_seed_ids=tuple(reversed(mixed.source_seed_ids)),
            source_route_ids=tuple(reversed(mixed.source_route_ids)),
            source_authorities=tuple(reversed(mixed.source_authorities)),
        )
        with self.assertRaisesRegex(Plan18RecordError, "positional"):
            replace(self.fixture, coupled_applications=tuple(
                bad if row == mixed else row
                for row in self.fixture.coupled_applications
            ))

    def test_mutation_coupled_owner_and_move_are_replayed(self) -> None:
        coupled = self.fixture.coupled_applications[0]
        swapped_owners = tuple(
            (term, coupled.source_state_ids[1 - index])
            for index, (term, _) in enumerate(coupled.required_term_owners)
        )

        def application_id(row, *, move_id=None, owners=None, states=None):
            owner_rows = row.required_term_owners if owners is None else owners
            return stable_digest({
                "schema": "plan17_coupled_relation_application_v1",
                "move": row.move_id if move_id is None else move_id,
                "states": list(row.source_state_ids if states is None else states),
                "owners": [
                    [[term[0], [list(entry) for entry in term[1]]], owner]
                    for term, owner in owner_rows
                ],
                "source": [
                    [term.column, [list(entry) for entry in term.entries]]
                    for term in row.source_terms
                ],
                "result": [
                    [term.column, [list(entry) for entry in term.entries]]
                    for term in row.result_terms
                ],
            })

        bad_owner = replace(
            coupled, required_term_owners=swapped_owners,
            application_id=application_id(coupled, owners=swapped_owners),
        )
        with self.assertRaisesRegex(Plan18RecordError, "owner.*contain"):
            replace(self.fixture, coupled_applications=tuple(sorted(
                (bad_owner,) + self.fixture.coupled_applications[1:],
                key=lambda row: row.application_id,
            )))

        # Borrow a different valid positional source tuple while retaining the
        # old literal union.  All IDs and metadata remain individually valid;
        # only exact union replay can reject the splice.
        other_sources = next(
            row for row in self.fixture.coupled_applications
            if row.source_terms != coupled.source_terms
        )
        rebound_owners = tuple(
            (term, other_sources.source_state_ids[index])
            for index, (term, _) in enumerate(coupled.required_term_owners)
        )
        bad_union = replace(
            coupled,
            source_state_ids=other_sources.source_state_ids,
            source_seed_ids=other_sources.source_seed_ids,
            source_route_ids=other_sources.source_route_ids,
            source_authorities=other_sources.source_authorities,
            required_term_owners=rebound_owners,
            application_id=application_id(
                coupled, states=other_sources.source_state_ids,
                owners=rebound_owners,
            ),
        )
        with self.assertRaisesRegex(Plan18RecordError, "union|source"):
            replace(self.fixture, coupled_applications=tuple(sorted(
                (bad_union,) + self.fixture.coupled_applications[1:],
                key=lambda row: row.application_id,
            )))

        other_move = next(
            move_id for direction in self.atlas.directed_relations
            for move_id in direction.move_ids if move_id != coupled.move_id
        )
        bad_move = replace(
            coupled, move_id=other_move,
            application_id=application_id(coupled, move_id=other_move),
        )
        with self.assertRaisesRegex(Plan18RecordError,
                                    "owner ledger|required side|replay"):
            replace(self.fixture, coupled_applications=tuple(sorted(
                (bad_move,) + self.fixture.coupled_applications[1:],
                key=lambda row: row.application_id,
            )))

    def test_mutation_coupled_costs_and_flags_are_derived(self) -> None:
        coupled = self.fixture.coupled_applications[0]
        for field in (
            "source_cost", "result_cost", "independent_primitive_cost",
        ):
            with self.subTest(field=field), self.assertRaisesRegex(
                Plan18RecordError, "cost ledger"
            ):
                replace(coupled, **{field: getattr(coupled, field) + 1})
        with self.assertRaisesRegex(Plan18RecordError, "strict-reduction"):
            replace(coupled,
                    strict_cost_reduction=not coupled.strict_cost_reduction)
        for field in (
            "resource_disjoint_screen",
            "interface_changed_at_primitive_cost",
        ):
            with self.subTest(field=field), self.assertRaisesRegex(
                Plan18RecordError, "flags are not derived"
            ):
                bad = replace(coupled, **{field: not getattr(coupled, field)})
                replace(self.fixture, coupled_applications=(bad,)
                        + self.fixture.coupled_applications[1:])

    def test_mutation_json_types_are_not_coerced(self) -> None:
        premise = self.fixture.premise.to_data()
        premise["application_state_count"] = "2526"
        with self.assertRaisesRegex(Plan18RecordError, "integer"):
            PremiseMeasurements.from_data(premise)

        route_data = self.fixture.terminals[0].routes[0].to_data()
        route_data["declared_grammar_rooted"] = 1
        with self.assertRaisesRegex(Plan18RecordError, "coerced"):
            type(self.fixture.terminals[0].routes[0]).from_data(route_data)

        coupled_data = self.fixture.coupled_applications[0].to_data()
        coupled_data["resource_disjoint_screen"] = 1
        with self.assertRaisesRegex(Plan18RecordError, "Boolean"):
            type(self.fixture.coupled_applications[0]).from_data(coupled_data)

        fixture_data = self.fixture.to_data()
        fixture_data["schema_version"] = True
        with self.assertRaisesRegex(Plan18RecordError, "integer"):
            Plan18TerminalFixture.from_data(fixture_data)

    def test_mutation_cursor_constants_and_fixture_digest_are_pinned(self) -> None:
        cursor = self.fixture.parked_cursor
        mutations = {
            "next_state_ids": ("f" * 64,) + cursor.next_state_ids[1:],
            "next_joint_state_id": "f" * 64,
            "processed_prefix_sha256": "f" * 64,
        }
        for field, value in mutations.items():
            with self.subTest(field=field), self.assertRaisesRegex(
                Plan18RecordError, "cursor"
            ):
                replace(cursor, **{field: value})

        self.assertEqual(self.fixture.fixture_sha256,
                         EXPECTED_TERMINAL_FIXTURE_SHA256)
        fixture_data = self.fixture.to_data()
        fixture_data["fixture_sha256"] = "f" * 64
        with self.assertRaisesRegex(Plan18RecordError, "accepted foundation"):
            Plan18TerminalFixture.from_data(fixture_data)

    def test_mutation_relation_coefficient_and_authority_are_rejected(self) -> None:
        direction = self.fixture.relations[0].forward
        term = direction.required_terms[0]
        entries = tuple(
            (cell, coefficient + (1 if index == 0 else 0))
            for index, (cell, coefficient) in enumerate(term.entries)
        )
        with self.assertRaises(Exception):
            forged = replace(term, entries=entries)
            replace(direction, required_terms=(forged,) + direction.required_terms[1:])
        with self.assertRaisesRegex(Plan18RecordError, "G15"):
            replace(direction, authority="declared_grammar_rooted")

    def test_mutation_unused_move_and_relation_metadata_need_authentication(self) -> None:
        route_moves = {
            step.move_id for terminal in self.fixture.terminals
            for route in terminal.routes for step in route.steps
        }
        coupled_moves = {row.move_id for row in self.fixture.coupled_applications}
        used_moves = route_moves | coupled_moves
        target_index, target_relation, target_side, unused_move = next(
            (index, relation, side, move_id)
            for index, relation in enumerate(self.fixture.relations)
            for side in relation.directions
            for move_id in side.move_ids
            if move_id not in used_moves
        )

        def fixture_with_direction(direction: DirectedExactRelation):
            relation = ExactRelation(
                target_relation.relation_id,
                direction if target_side is target_relation.forward
                else target_relation.forward,
                direction if target_side is target_relation.reverse
                else target_relation.reverse,
            )
            relations = list(self.fixture.relations)
            relations[target_index] = relation
            return replace(self.fixture, relations=tuple(relations))

        forged_move = next(
            character * 64 for character in "fedcba987654321"
            if character * 64 not in {
                move_id for relation in self.fixture.relations
                for side in relation.directions for move_id in side.move_ids
            }
        )
        move_ids = tuple(sorted(
            forged_move if move_id == unused_move else move_id
            for move_id in target_side.move_ids
        ))
        mutated_move = fixture_with_direction(replace(
            target_side, move_ids=move_ids,
        ))
        with self.assertRaisesRegex(Plan18TerminalError,
                                    "accepted authenticated"):
            verify_terminal_fixture(mutated_move)

        for field, value in (
            ("kinds", ("forged_semantics",)),
            ("provenance_ids", ("forged-provenance",)),
        ):
            with self.subTest(field=field):
                mutated = fixture_with_direction(replace(
                    target_side, **{field: value},
                ))
                with self.assertRaisesRegex(Plan18TerminalError,
                                            "accepted authenticated"):
                    verify_terminal_fixture(mutated)

    def test_mutation_duplicate_exact_relation_is_rejected(self) -> None:
        first = self.fixture.relations[0]
        relations = list(self.fixture.relations)
        relations[1] = first
        relations.sort(key=lambda row: row.relation_id)
        with self.assertRaisesRegex(Plan18RecordError,
                                    "relation populations|duplicated"):
            replace(self.fixture, relations=tuple(relations))

    def test_mutation_factor_gauge_requires_authenticated_literal(self) -> None:
        coupled_states = {
            state_id for row in self.fixture.coupled_applications
            for state_id in row.source_state_ids
        }
        terminal_index, terminal = next(
            (index, terminal)
            for index, terminal in enumerate(self.fixture.terminals)
            if not any(route.application_state_id in coupled_states
                       for route in terminal.routes)
        )
        term = terminal.endpoint_terms[0]
        factors = (
            tuple(-value for value in term.factors[0]),
            tuple(-value for value in term.factors[1]),
            term.factors[2],
        )
        witness_payload = {
            "schema": "plan17_literal_term_witness_v1",
            "column": term.column,
            "entries": [list(row) for row in term.entries],
            "factors": [list(row) for row in factors],
            "spatial_class": term.spatial_class,
            "profile": term.profile,
            "flexible": term.flexible,
        }
        gauged = replace(
            term, factors=factors, term_sha256=stable_digest(witness_payload),
        )
        changed = replace(
            terminal,
            endpoint_terms=(gauged,) + terminal.endpoint_terms[1:],
        )
        terminals = list(self.fixture.terminals)
        terminals[terminal_index] = changed
        mutated = replace(self.fixture, terminals=tuple(terminals))
        with self.assertRaisesRegex(Plan18TerminalError,
                                    "accepted authenticated"):
            verify_terminal_fixture(mutated)

    def test_mutation_leaf_causal_ledger_requires_authenticated_literal(self) -> None:
        coupled_states = {
            state_id for row in self.fixture.coupled_applications
            for state_id in row.source_state_ids
        }
        terminal_index, terminal, route_index, route = next(
            (terminal_index, terminal, route_index, route)
            for terminal_index, terminal in enumerate(self.fixture.terminals)
            for route_index, route in enumerate(terminal.routes)
            if route.local_depth == 3 and route.causal_terms
            and route.application_state_id not in coupled_states
        )

        def term_key_data(term):
            return [term[0], [list(entry) for entry in term[1]]]

        application_state_id = stable_digest({
            "schema": "plan17_occurrence_causal_fiber_state_v1",
            "seed_id": route.seed_id,
            "orbit_family_id": route.orbit_family_id,
            "origin_authority": route.origin_authority,
            "goal_pair": list(terminal.goal_pair),
            "terms": [term_key_data(row.term_key)
                      for row in terminal.endpoint_terms],
            "causal": [],
            "companion_ports": [term_key_data(row)
                                for row in route.companion_ports],
            "resources": list(route.resource_columns),
            "origins": list(route.origin_entry_ids),
            "inherited_global_depth": route.inherited_global_depth,
            "local_radius": route.local_depth,
            "history": [row.move_id for row in route.steps],
        })
        state_path = route.state_path_ids[:-1] + (application_state_id,)
        steps = route.steps[:-1] + (
            replace(route.steps[-1], result_state_id=application_state_id),
        )
        route_payload = {
            "schema": "plan18_terminal_application_route_v1",
            "application_state_id": application_state_id,
            "start_state_id": route.start_state_id,
            "seed_id": route.seed_id,
            "orbit_family_id": route.orbit_family_id,
            "origin_authority": route.origin_authority,
            "origin_entry_ids": list(route.origin_entry_ids),
            "state_path_ids": list(state_path),
            "move_ids": [row.move_id for row in steps],
            "peak_cost": route.peak_cost,
            "resources": list(route.resource_columns),
            "causal": [],
            "companions": [term_key_data(row)
                           for row in route.companion_ports],
        }
        changed_route = replace(
            route, route_id=stable_digest(route_payload),
            application_state_id=application_state_id,
            state_path_ids=state_path, steps=steps, causal_terms=(),
        )
        routes = list(terminal.routes)
        routes[route_index] = changed_route
        changed_terminal = replace(
            terminal, routes=tuple(sorted(routes, key=lambda row: row.route_id)),
        )
        terminals = list(self.fixture.terminals)
        terminals[terminal_index] = changed_terminal
        mutated = replace(self.fixture, terminals=tuple(terminals))
        with self.assertRaisesRegex(Plan18TerminalError,
                                    "accepted authenticated"):
            verify_terminal_fixture(mutated)

    def test_mutation_premise_and_cursor_off_by_one_are_rejected(self) -> None:
        premise = self.fixture.premise
        with self.assertRaisesRegex(Plan18RecordError, "premise"):
            replace(premise, maximum_positive_relation_delta=3)
        cursor = self.fixture.parked_cursor
        with self.assertRaisesRegex(Plan18RecordError, "cursor"):
            replace(cursor, processed_attempt_count=99_999)

    def test_report_has_no_digest_only_or_g15_promotion_claim(self) -> None:
        report = terminal_atlas_report()
        self.assertFalse(report["digest_only_verification_used"])
        self.assertFalse(report["inherited_g15_authority_promoted"])
        self.assertTrue(report["literal_fixture_authenticated"])
        self.assertTrue(report["literal_mathematics_replayed"])
        self.assertFalse(report["independent_live_provenance_reconciled"])
        self.assertFalse(report["route_ledgers_independently_derived"])
        self.assertEqual(report["provenance_mode"],
                         "authenticated_frozen_literal")
        self.assertEqual(report["premise"]["directed_relation_count"], 516)
        self.assertEqual(report["premise"]["maximum_positive_relation_delta"], 4)


if __name__ == "__main__":
    main()
