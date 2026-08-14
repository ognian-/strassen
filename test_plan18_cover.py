#!/usr/bin/env python3
"""Exact rooted exchange and fixed-locus mutation tests for Plan 18."""

from __future__ import annotations

from dataclasses import replace
from fractions import Fraction
import unittest

from plan14_records import negate_sparse
from plan18_records import DirectedExactRelation
from exact_linalg import Z
from tensor_scheme import MatrixFormat, RankOneTerm
from u3_anchor import fixed_anchor
from u3_branch import stable_digest
from u3_plan17_compose import _catalogs, _make_core, _raw_triples
from u3_plan18_cover import (
    DefectProfile,
    TaggedTerm,
    apply_exact_substitution,
    apply_seed_terminal,
    coefficient_discovery,
    defect_profile,
    negate_witness,
    reconstruct_root,
    witness_from_rank_one,
)
from u3_plan18_cover import _normalize_with_cancellation
from u3_plan18_terminals import compile_terminal_atlas


class Plan18CoverTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        molecules, _, _ = _catalogs()
        observed, mixed = _raw_triples()
        cls.observed_core = _make_core(
            "observed_orbit_triple", observed[0], molecules,
        )
        cls.mixed_core = _make_core(
            "mixed_high_low_low", mixed[0], molecules,
        )
        cls.atlas = compile_terminal_atlas()

    def test_exact_root_reproduces_18_and_10(self) -> None:
        observed = reconstruct_root(self.observed_core)
        mixed = reconstruct_root(self.mixed_core)
        self.assertEqual((len(observed.terms), observed.defect.score,
                          len(observed.defect.v_cells)), (23, (18, 0), 18))
        self.assertEqual((len(mixed.terms), mixed.defect.score,
                          len(mixed.defect.v_cells)), (23, (10, 0), 10))
        self.assertEqual(observed.defect.v_cells,
                         observed.defect.private_cells)
        self.assertEqual(observed.defect.v_cells,
                         observed.defect.u0_cells)

    def test_terminals_preserve_open_tensor_and_bind_slot(self) -> None:
        state = reconstruct_root(self.observed_core)
        terminal = next(row for row in self.atlas.terminals
                        if row.seed_term.column
                        == self.observed_core.seed_indices[0])
        route = min(terminal.routes, key=lambda row: row.route_id)
        result, reason = apply_seed_terminal(
            state, terminal, route=route,
        )
        self.assertEqual(reason, "applied")
        self.assertIsNotNone(result)
        assert result is not None
        self.assertEqual(result.boundary_entries, state.boundary_entries)
        self.assertEqual(result.consumed_seed_slots, (0,))
        self.assertEqual(result.defect.v_cells, state.defect.v_cells)
        self.assertEqual(result.route_ids, (route.route_id,))
        self.assertGreaterEqual(
            result.peak_weight, len(state.terms) - 1 + route.peak_cost,
        )

    def test_relation_requires_literal_signed_source(self) -> None:
        state = reconstruct_root(self.observed_core)
        relation = self.atlas.directed_relations[0]
        result, reason = apply_exact_substitution(
            state, relation, required_owners={},
        )
        self.assertIsNone(result)
        self.assertEqual(reason, "required_exact_source_absent")

    def test_one_live_relation_replays_exact_boundary(self) -> None:
        state = reconstruct_root(self.observed_core)
        found = None
        for relation in self.atlas.directed_relations:
            live = {row.term_key: row for row in state.terms}
            owners = {
                row.term_key: live[row.term_key].owners
                for row in relation.required_terms
                if row.term_key in live
            }
            result, reason = apply_exact_substitution(
                state, relation, required_owners=owners,
            )
            if result is not None:
                found = (relation, result, reason)
                break
        self.assertIsNotNone(found)
        relation, result, reason = found
        self.assertEqual(reason, "applied")
        self.assertEqual(result.boundary_entries, state.boundary_entries)
        self.assertEqual(len(result.path), 1)
        self.assertEqual(result.path[0].relation_id, relation.directed_id)

    def test_anchor_source_is_rejected(self) -> None:
        state = reconstruct_root(self.observed_core)
        anchor = next(row for row in state.terms
                      if row.witness.column in set(fixed_anchor().indices))
        # A valid exact equality t -> t is enough to exercise the context
        # guard; the relation constructor independently checks equality.
        term_data = [anchor.witness.column,
                     [list(cell) for cell in anchor.witness.entries]]
        directed_id = stable_digest({
            "schema": "plan18_directed_exact_relation_v1",
            "required": [term_data], "produced": [term_data],
        })
        relation = DirectedExactRelation(
            directed_id, "0" * 64, (anchor.witness,), (anchor.witness,),
            ("1" * 64,), ("mutation",), ("mutation",),
        )
        result, reason = apply_exact_substitution(
            state, relation,
            required_owners={anchor.term_key: anchor.owners},
        )
        self.assertIsNone(result)
        self.assertEqual(reason, "sealed_anchor_consumption")

    def test_same_column_unequal_terms_do_not_cancel_or_merge(self) -> None:
        state = reconstruct_root(self.observed_core)
        row = next(term for term in state.terms
                   if term.witness.column not in set(fixed_anchor().indices))
        inverse = negate_witness(row.witness)
        # Mutating only one sign back yields the same column with unequal
        # exact terms; the profile must reject a repeated support word.
        duplicate = TaggedTerm(inverse, ("mutation",), "mutation")
        with self.assertRaises(ValueError):
            defect_profile(tuple(state.terms) + (duplicate,))

    def test_owner_assignment_is_checked_literally(self) -> None:
        state = reconstruct_root(self.observed_core)
        for relation in self.atlas.directed_relations:
            keys = {row.term_key for row in state.terms}
            if all(row.term_key in keys for row in relation.required_terms):
                forged = {row.term_key: ("wrong-owner",)
                          for row in relation.required_terms}
                result, reason = apply_exact_substitution(
                    state, relation, required_owners=forged,
                )
                self.assertIsNone(result)
                self.assertEqual(reason, "tagged_owner_assignment_mismatch")
                return
        self.fail("fixture exposed no root-applicable relation")

    def test_owner_assignment_domain_is_exact(self) -> None:
        state = reconstruct_root(self.observed_core)
        live = {row.term_key: row for row in state.terms}
        relation = next(row for row in self.atlas.directed_relations
                        if all(term.term_key in live
                               for term in row.required_terms))
        owners = {term.term_key: live[term.term_key].owners
                  for term in relation.required_terms}
        owners[(91_124, ((0, 1),))] = ("forged",)
        result, reason = apply_exact_substitution(
            state, relation, required_owners=owners,
        )
        self.assertIsNone(result)
        self.assertEqual(reason, "tagged_owner_assignment_domain_mismatch")

    def test_owner_assignment_cannot_drop_causal_provenance(self) -> None:
        state = reconstruct_root(self.observed_core)
        live = {row.term_key: row for row in state.terms}
        relation = next(row for row in self.atlas.directed_relations
                        if all(term.term_key in live
                               for term in row.required_terms))
        source = relation.required_terms[0].term_key
        owners = {term.term_key: live[term.term_key].owners
                  for term in relation.required_terms}
        augmented = tuple(sorted(owners[source] + ("fringe:0",)))
        changed_terms = tuple(sorted(
            (replace(row, owners=augmented) if row.term_key == source else row
             for row in state.terms),
            key=lambda row: row.term_key,
        ))
        with self.assertRaisesRegex(ValueError, "owner"):
            replace(state, terms=changed_terms)

        # Exercise the derived-state API directly: even when a live
        # occurrence legitimately carries several causal colors, callers
        # may not select a strict subset and thereby erase provenance.
        terminal = next(
            row for row in self.atlas.terminals
            if row.seed_term.column == self.observed_core.seed_indices[0]
        )
        route = min(terminal.routes, key=lambda row: row.route_id)
        derived, reason = apply_seed_terminal(state, terminal, route=route)
        self.assertEqual(reason, "applied")
        assert derived is not None
        live = {row.term_key: row for row in derived.terms}
        relation = next(row for row in self.atlas.directed_relations
                        if all(term.term_key in live
                               for term in row.required_terms))
        owners = {term.term_key: live[term.term_key].owners
                  for term in relation.required_terms}
        key = relation.required_terms[0].term_key
        if len(owners[key]) == 1:
            # The exact check is independent of how many colors this fixture
            # happens to expose: an empty strict subset is also forbidden.
            owners[key] = ()
        else:
            owners[key] = owners[key][:-1]
        rejected, reason = apply_exact_substitution(
            derived, relation, required_owners=owners,
        )
        self.assertIsNone(rejected)
        self.assertEqual(reason, "tagged_owner_assignment_mismatch")

    def test_terminal_peak_uses_route_not_only_endpoint(self) -> None:
        state = reconstruct_root(self.observed_core)
        terminal = next(
            row for row in self.atlas.terminals
            if row.seed_term.column in self.observed_core.seed_indices
            and row.maximum_route_peak_cost > row.cost
        )
        route = max(terminal.routes, key=lambda row: row.peak_cost)
        result, reason = apply_seed_terminal(
            state, terminal, route=route,
        )
        self.assertEqual(reason, "applied")
        assert result is not None
        self.assertEqual(
            result.peak_weight,
            max(23, len(state.terms) - 1 + route.peak_cost),
        )
        rejected, reason = apply_seed_terminal(
            state, terminal, route=route,
            maximum_weight=result.peak_weight - 1,
        )
        self.assertIsNone(rejected)
        self.assertEqual(reason, "positive_expansion_frontier")

    def test_relation_peak_precedes_inverse_cancellation(self) -> None:
        state = reconstruct_root(self.observed_core)
        live = {row.term_key: row for row in state.terms}
        relation = next(row for row in self.atlas.directed_relations
                        if all(term.term_key in live
                               for term in row.required_terms))
        owners = {term.term_key: live[term.term_key].owners
                  for term in relation.required_terms}
        expected = len(state.terms) - len(relation.required_terms) \
            + len(relation.produced_terms)
        result, reason = apply_exact_substitution(
            state, relation, required_owners=owners,
        )
        self.assertEqual(reason, "applied")
        assert result is not None
        self.assertGreaterEqual(result.peak_weight, expected)
        self.assertEqual(result.path[-1].pre_normalization_weight, expected)

    def test_common_action_and_resource_ledgers_are_enforced(self) -> None:
        state = reconstruct_root(self.observed_core)
        terminal = next(row for row in self.atlas.terminals
                        if row.seed_term.column
                        == self.observed_core.seed_indices[0])
        route = min(terminal.routes, key=lambda row: row.route_id)
        result, reason = apply_seed_terminal(
            state, terminal, route=route, common_action_id="forged",
        )
        self.assertIsNone(result)
        self.assertEqual(reason, "common_action_mismatch")
        result, reason = apply_seed_terminal(state, terminal, route=route)
        self.assertEqual(reason, "applied")
        assert result is not None
        source = next(
            row for row in result.terms
            if row.witness.column not in set(fixed_anchor().indices)
        )
        term_data = [source.witness.column,
                     [list(cell) for cell in source.witness.entries]]
        directed_id = stable_digest({
            "schema": "plan18_directed_exact_relation_v1",
            "required": [term_data], "produced": [term_data],
        })
        relation = DirectedExactRelation(
            directed_id, "0" * 64, (source.witness,), (source.witness,),
            ("1" * 64,), ("mutation",), ("mutation",),
        )
        rejected, reason = apply_exact_substitution(
            result, relation,
            required_owners={source.term_key: source.owners},
            resource_columns=(result.resource_columns[0],),
        )
        self.assertIsNone(rejected)
        self.assertEqual(reason, "relation_resource_assertion_mismatch")

    def test_coefficient_adapter_uses_literal_witnesses(self) -> None:
        state = reconstruct_root(self.observed_core)
        discovery = coefficient_discovery(state)
        self.assertEqual(discovery.terms, state.witnesses)
        self.assertEqual(discovery.discovery_id, state.state_id)
        self.assertEqual(discovery.rooted_context_id, state.core_id)

    def test_incidence_trace_and_exact_v_equals_uc(self) -> None:
        state = reconstruct_root(self.observed_core)
        self.assertEqual(len(state.defect.incidence_multiplicities), 729)
        self.assertEqual(state.defect.v_cells, state.defect.u_c_cells)
        with self.assertRaisesRegex(ValueError, "defect masks"):
            replace(state.defect, v_cells=())

    def test_state_rejects_mutated_boundary_goal_and_defect(self) -> None:
        state = reconstruct_root(self.observed_core)
        with self.assertRaises(ValueError):
            replace(state, boundary_entries=state.boundary_entries[1:])
        with self.assertRaises(ValueError):
            replace(state, goal_pairs=state.goal_pairs[::-1])
        with self.assertRaises(ValueError):
            replace(
                state.defect,
                nonlinear_residuals=tuple(Fraction(0) for _ in range(729)),
            )

    def test_state_rejects_coherent_defect_trace_mutation(self) -> None:
        state = reconstruct_root(self.observed_core)
        incidence = list(state.defect.incidence_multiplicities)
        cell = state.defect.v_cells[0]
        incidence[cell] += 1
        mutated = DefectProfile(
            tuple(row for row in state.defect.v_cells if row != cell),
            tuple(row for row in state.defect.u_c_cells if row != cell),
            state.defect.u0_cells, state.defect.u1_cells,
            tuple(incidence), state.defect.flexible_multiplicities,
            state.defect.nonlinear_residuals, state.defect.input_binding,
        )
        with self.assertRaisesRegex(ValueError, "exactly replay"):
            replace(state, defect=mutated)

    def test_report_signature_not_state_identity(self) -> None:
        state = reconstruct_root(self.observed_core)
        with self.assertRaises(ValueError):
            replace(state, authority="exact_local_substitution")

    def test_negation_is_literal(self) -> None:
        state = reconstruct_root(self.observed_core)
        term = state.terms[0].witness
        inverse = negate_witness(term)
        self.assertEqual(inverse.entries, negate_sparse(term.entries))
        self.assertEqual(negate_witness(inverse), term)

    def test_literal_cancellation_counts_seed_and_fringe(self) -> None:
        state = reconstruct_root(self.observed_core)
        seed = next(row for row in state.terms
                    if row.origin.startswith("seed:"))
        inverse_seed = TaggedTerm(
            negate_witness(seed.witness), ("mutation",), "mutation",
        )
        normalized, pairs, slots, fringe = _normalize_with_cancellation(
            (seed, inverse_seed),
            anchor_columns=set(fixed_anchor().indices),
        )
        self.assertFalse(normalized)
        self.assertEqual(len(pairs), 1)
        self.assertEqual(slots, (int(seed.origin.split(":")[1]),))
        self.assertFalse(fringe)

        margin = next(row for row in state.terms
                      if row.origin.startswith("fringe:"))
        inverse_margin = TaggedTerm(
            negate_witness(margin.witness), ("mutation",), "mutation",
        )
        normalized, pairs, slots, fringe = _normalize_with_cancellation(
            (margin, inverse_margin),
            anchor_columns=set(fixed_anchor().indices),
        )
        self.assertFalse(normalized)
        self.assertEqual(len(pairs), 1)
        self.assertFalse(slots)
        self.assertEqual(fringe, (margin.witness.column,))

    def test_same_column_noninverse_fails_normalization(self) -> None:
        state = reconstruct_root(self.observed_core)
        row = next(term for term in state.terms
                   if term.witness.column not in set(fixed_anchor().indices))
        factors = list(row.witness.factors)
        factors[0] = tuple(2 * value for value in factors[0])
        scaled = witness_from_rank_one(row.witness.column, RankOneTerm(
            MatrixFormat(3, 3, 3).tensor_space(Z), tuple(factors),
        ))
        with self.assertRaisesRegex(ValueError, "support column"):
            _normalize_with_cancellation(
                (row, TaggedTerm(scaled, row.owners, "mutation")),
                anchor_columns=set(fixed_anchor().indices),
            )

    def test_ids_bind_factor_path_resource_and_action(self) -> None:
        state = reconstruct_root(self.observed_core)
        fringe = next(row for row in state.terms
                      if row.origin.startswith("fringe:"))
        factors = list(fringe.witness.factors)
        factors[0] = tuple(-value for value in factors[0])
        factors[1] = tuple(-value for value in factors[1])
        gauged = witness_from_rank_one(fringe.witness.column, RankOneTerm(
            MatrixFormat(3, 3, 3).tensor_space(Z), tuple(factors),
        ))
        changed_terms = tuple(sorted(
            (TaggedTerm(gauged, fringe.owners, fringe.origin)
             if row is fringe else row for row in state.terms),
            key=lambda row: row.term_key,
        ))
        with self.assertRaisesRegex(ValueError, "final occurrence word"):
            replace(
                state, terms=changed_terms,
                defect=defect_profile(
                    changed_terms, boundary_entries=state.boundary_entries,
                ),
            )

        live = {row.term_key: row for row in state.terms}
        relation = next(row for row in self.atlas.directed_relations
                        if all(term.term_key in live
                               for term in row.required_terms))
        owners = {term.term_key: live[term.term_key].owners
                  for term in relation.required_terms}
        result, reason = apply_exact_substitution(
            state, relation, required_owners=owners,
        )
        self.assertEqual(reason, "applied")
        assert result is not None
        self.assertEqual(result.authority, "declared_grammar_rooted")
        mutated_step = replace(result.path[-1], operation_id="f" * 64)
        with self.assertRaisesRegex(ValueError, "operation ID|exact atlas"):
            replace(result, path=(mutated_step,))
        action_step = replace(result.path[-1], common_action_id="acted")
        with self.assertRaisesRegex(ValueError, "derived identity"):
            replace(result, path=(action_step,), common_action_id="acted")
        resource_step = replace(
            result.path[-1], resource_columns_added=(0,),
        )
        with self.assertRaisesRegex(ValueError, "derived move context"):
            replace(result, path=(resource_step,), resource_columns=(0,))

    def test_common_action_is_derived_identity(self) -> None:
        state = reconstruct_root(self.observed_core)
        with self.assertRaisesRegex(ValueError, "derived identity"):
            replace(state, common_action_id="forged")
        terminal = next(
            row for row in self.atlas.terminals
            if row.seed_term.column == self.observed_core.seed_indices[0]
        )
        route = min(terminal.routes, key=lambda row: row.route_id)
        result, reason = apply_seed_terminal(state, terminal, route=route)
        self.assertEqual(reason, "applied")
        assert result is not None
        forged_path = tuple(
            replace(step, common_action_id="forged") for step in result.path
        )
        with self.assertRaisesRegex(ValueError, "derived identity"):
            replace(
                result, path=forged_path, common_action_id="forged",
            )

    def test_relation_context_is_derived_not_caller_metadata(self) -> None:
        state = reconstruct_root(self.observed_core)
        live = {row.term_key: row for row in state.terms}
        relation = next(row for row in self.atlas.directed_relations
                        if all(term.term_key in live
                               for term in row.required_terms))
        owners = {term.term_key: live[term.term_key].owners
                  for term in relation.required_terms}
        result, reason = apply_exact_substitution(
            state, relation, required_owners=owners,
        )
        self.assertEqual(reason, "applied")
        assert result is not None
        expected_resources = tuple(sorted({
            row.column
            for row in relation.required_terms + relation.produced_terms
        }))
        self.assertEqual(result.path[-1].resource_columns_added,
                         expected_resources)
        self.assertEqual(result.resource_columns, expected_resources)

        rejected, reason = apply_exact_substitution(
            state, relation, required_owners=owners,
            resource_columns=(0,),
        )
        self.assertIsNone(rejected)
        self.assertEqual(reason, "relation_resource_assertion_mismatch")
        rejected, reason = apply_exact_substitution(
            state, relation, required_owners=owners,
            companion_ports=(state.terms[0].term_key,),
        )
        self.assertIsNone(rejected)
        self.assertEqual(reason, "relation_companion_assertion_mismatch")

        arbitrary_port = result.terms[0].term_key
        mutated_step = replace(
            result.path[-1], companion_ports_added=(arbitrary_port,),
        )
        with self.assertRaisesRegex(ValueError, "derived move context"):
            replace(
                result, path=(mutated_step,),
                companion_ports=(arbitrary_port,),
            )

    def test_terminal_origin_ledger_is_derived_from_route(self) -> None:
        state = reconstruct_root(self.observed_core)
        terminal, route = next(
            (terminal, route)
            for terminal in self.atlas.terminals
            if terminal.seed_term.column in self.observed_core.seed_indices
            for route in terminal.routes
        )
        result, reason = apply_seed_terminal(
            state, terminal, route=route,
        )
        self.assertEqual(reason, "applied")
        assert result is not None
        self.assertEqual(result.origin_entry_ids, route.origin_entry_ids)
        with self.assertRaisesRegex(ValueError, "aggregate ledgers"):
            replace(result, origin_entry_ids=("f" * 64,))

    def test_semantic_terminal_authority_cannot_be_promoted(self) -> None:
        state = reconstruct_root(self.observed_core)
        terminal, route = next(
            (terminal, route)
            for terminal in self.atlas.terminals
            if terminal.seed_term.column in self.observed_core.seed_indices
            for route in terminal.routes
            if not route.declared_grammar_rooted
        )
        result, reason = apply_seed_terminal(
            state, terminal, route=route,
        )
        self.assertEqual(reason, "applied")
        assert result is not None
        self.assertEqual(result.authority, "exact_local_substitution")
        with self.assertRaisesRegex(ValueError, "aggregate ledgers"):
            replace(result, authority="declared_grammar_rooted")

    def test_extra_companion_port_is_rejected(self) -> None:
        state = reconstruct_root(self.observed_core)
        with self.assertRaisesRegex(ValueError, "aggregate ledgers"):
            replace(state, companion_ports=(state.terms[0].term_key,))

    def test_reordered_or_absent_path_source_is_rejected(self) -> None:
        state = reconstruct_root(self.observed_core)
        first = next(
            row for row in self.atlas.terminals
            if row.seed_term.column == self.observed_core.seed_indices[0]
        )
        second = next(
            row for row in self.atlas.terminals
            if row.seed_term.column == self.observed_core.seed_indices[1]
        )
        first_route = min(first.routes, key=lambda row: row.route_id)
        second_route = min(second.routes, key=lambda row: row.route_id)
        once, reason = apply_seed_terminal(state, first, route=first_route)
        self.assertEqual(reason, "applied")
        assert once is not None
        twice, reason = apply_seed_terminal(once, second, route=second_route)
        if twice is None:
            self.skipTest(f"two fixture routes conflict: {reason}")
        assert twice is not None
        with self.assertRaisesRegex(
            ValueError, "absent exact source|pre-normalization cost",
        ):
            replace(twice, path=twice.path[::-1])

        absent = replace(
            twice.path[0],
            consumed_term_keys=(twice.terms[0].term_key,),
            owner_assignment=((twice.terms[0].term_key,
                               twice.terms[0].owners),),
        )
        with self.assertRaisesRegex(
            ValueError,
            "terminal path source|operation ID|absent exact source|migrated",
        ):
            replace(twice, path=(absent,) + twice.path[1:])

    def test_root_owner_mutation_is_rejected(self) -> None:
        state = reconstruct_root(self.observed_core)
        changed = list(state.terms)
        changed[0] = replace(changed[0], owners=("wrong-owner",))
        with self.assertRaisesRegex(ValueError, "owner"):
            replace(state, terms=tuple(changed))


if __name__ == "__main__":
    unittest.main()
