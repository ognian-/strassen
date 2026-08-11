"""Deterministic Plan-7 active-domain and live-kernel controls."""

from __future__ import annotations

from collections import Counter
from dataclasses import replace
import unittest

from plan6_fixtures import block26_u3_fixture, naive_u3_fixture
from u3_branch import BranchSpec
from u3_compiler import compile_columns, raw_dictionary
from u3_live import (
    LiveCompletionKernel,
    LiveSearchConfig,
    TypedCandidateDomain,
    build_live_work_unit,
    residual_span_state,
)
from u3_results import gate_candidate
from u3_symmetry import apply_word, goal_cells, word_stabilizer


def _block26_work_unit(mode: str = "clean-signable"):
    fixture = block26_u3_fixture()
    records = compile_columns()
    seeds = tuple(index for index in fixture.indices
                  if records[index].goal_bucket == 2)
    domains = {
        records[index].goal_pins[0]: (index,)
        for index in fixture.indices if records[index].goal_bucket == 1
    }
    return fixture, build_live_work_unit(
        BranchSpec(26, 0, 25, 1, 0, mode),
        seeds,
        one_goal_overrides=domains,
        zero_goal_override=(),
        require_canonical_root=False,
        source_key="block26-restricted-live-control",
    )


class ResidualSpanTests(unittest.TestCase):
    def test_left_witness_is_orthogonal_and_charged(self) -> None:
        rows = (0b0011, 0b0101)
        state = residual_span_state(rows, 0b1000, width=4)
        self.assertFalse(state.residual_in_span)
        self.assertEqual(state.rank, 2)
        self.assertIsNotNone(state.left_witness)
        assert state.left_witness is not None
        self.assertTrue(all((state.left_witness & row).bit_count() % 2 == 0
                            for row in rows))
        self.assertEqual((state.left_witness & 0b1000).bit_count() % 2, 1)

        inside = residual_span_state(rows, rows[0] ^ rows[1], width=4)
        self.assertTrue(inside.residual_in_span)
        self.assertIsNone(inside.left_witness)


class LiveKernelTests(unittest.TestCase):
    def test_mandatory_structural_rejections_fire_on_real_u3_columns(self) -> None:
        records = compile_columns()
        naive_by_goal = {
            record.goal_pins[0]: record.index
            for record in records
            if record.goal_bucket == 1 and record.profile == "111"
        }

        # Four disjoint two-goal seeds meet one junk cell three times, so the
        # clean root must reject before it treats multiplicity as closure.
        overflow_seeds = (3_617, 18_732, 23_104, 25_680)
        covered = {cell for index in overflow_seeds
                   for cell in records[index].goal_pins}
        overflow_domains = {
            cell: (naive_by_goal[cell],)
            for cell in goal_cells() if cell not in covered
        }
        overflow_work = build_live_work_unit(
            BranchSpec(23, 0, 19, 4, 0, "clean-complete"),
            overflow_seeds,
            one_goal_overrides=overflow_domains,
            zero_goal_override=(),
            require_canonical_root=False,
            source_key="live-clean-overflow-control",
        )
        cheap_clean = LiveSearchConfig(
            mode="clean-complete",
            enable_odd_111=False,
            enable_typed_capacity=False,
            enable_residual_span=False,
            enable_partial_sign=False,
            enable_local_energy=False,
        )
        overflow = LiveCompletionKernel(overflow_work, cheap_clean).root()
        self.assertIsNotNone(overflow.rejection)
        self.assertEqual(overflow.rejection.rule,
                         "clean-multiplicity-overflow")

        # A seed-saturated cell removes the sole supplied candidate and gives
        # a typed-domain proof, rather than an untyped empty branch.
        _, block_work = _block26_work_unit("clean-complete")
        block_domains = {
            domain.goal_cell: domain.candidates
            for domain in block_work.one_goal_domains
        }
        block_domains[20] = (475,)
        quota_work = build_live_work_unit(
            block_work.branch,
            block_work.seed_indices,
            one_goal_overrides=block_domains,
            zero_goal_override=(),
            require_canonical_root=False,
            source_key="live-typed-quota-control",
        )
        quota = LiveCompletionKernel(quota_work, cheap_clean).root()
        self.assertIsNotNone(quota.rejection)
        self.assertEqual(quota.rejection.rule, "typed-domain-quota-failure")

        # Candidate 100 is seed-legal at the root but creates an odd junk cell
        # no remaining typed candidate can repair.
        block_domains = {
            domain.goal_cell: domain.candidates
            for domain in block_work.one_goal_domains
        }
        block_domains[20] = (92, 100)
        unit_work = build_live_work_unit(
            block_work.branch,
            block_work.seed_indices,
            one_goal_overrides=block_domains,
            zero_goal_override=(),
            require_canonical_root=False,
            source_key="live-junk-unit-empty-control",
        )
        unit_kernel = LiveCompletionKernel(unit_work, cheap_clean)
        unit_root = unit_kernel.root()
        self.assertIsNone(unit_root.rejection)
        self.assertIsNotNone(unit_root.state)
        unit = unit_kernel.apply(unit_root.state, 100)
        self.assertIsNotNone(unit.rejection)
        self.assertEqual(unit.rejection.rule, "junk-unit-domain-empty")

    def test_typed_capacity_and_live_span_certificates_fire(self) -> None:
        records = compile_columns()
        naive_by_goal = {
            record.goal_pins[0]: record.index
            for record in records
            if record.goal_bucket == 1 and record.profile == "111"
        }
        capacity_seeds = (39_836, 49_344, 60_359, 80_941)
        covered = {cell for index in capacity_seeds
                   for cell in records[index].goal_pins}
        capacity_domains = {
            cell: (naive_by_goal[cell],)
            for cell in goal_cells() if cell not in covered
        }
        capacity_domains[10] = (
            19_053, 20_672, 20_673, 21_114, 21_126, 21_216, 21_303,
            22_697, 23_327, 23_328, 25_119, 25_164, 25_173, 27_290,
            27_378, 29_313, 29_315, 29_403, 29_405, 33_264, 33_276,
            33_354,
        )
        capacity_domains[610] = (
            44_745, 44_763, 45_105, 45_123, 45_933, 56_895, 56_922,
            57_268, 57_273, 58_362, 58_443, 67_393, 68_563, 68_568,
            75_120, 75_138, 76_290, 82_660, 82_743, 86_703, 86_710,
            86_793, 86_800, 89_295, 89_322, 90_735,
        )
        capacity_work = build_live_work_unit(
            BranchSpec(23, 0, 19, 4, 0, "clean-complete"),
            capacity_seeds,
            one_goal_overrides=capacity_domains,
            zero_goal_override=(),
            require_canonical_root=False,
            source_key="live-typed-capacity-control",
        )
        capacity = LiveCompletionKernel(capacity_work, LiveSearchConfig(
            mode="clean-complete",
            enable_odd_111=False,
            enable_residual_span=False,
            enable_partial_sign=False,
            enable_local_energy=False,
        )).root()
        self.assertIsNotNone(capacity.rejection)
        self.assertEqual(capacity.rejection.rule, "typed-junk-capacity")
        self.assertEqual(dict(capacity.rejection.evidence), {
            "junk_residual_weight": 24,
            "proved_capacity": 14,
        })

        naive = naive_u3_fixture()
        span_domains = {
            records[index].goal_pins[0]: (index,) for index in naive.indices
        }
        span_domains[0] = (9,)
        span_work = build_live_work_unit(
            BranchSpec(27, 0, 27, 0, 0, "clean-complete"),
            (),
            one_goal_overrides=span_domains,
            zero_goal_override=(),
            require_canonical_root=False,
            source_key="live-residual-span-control",
        )
        span = LiveCompletionKernel(span_work, LiveSearchConfig(
            mode="clean-complete",
            enable_odd_111=False,
            enable_typed_capacity=False,
            span_activation_remaining=27,
            enable_partial_sign=False,
            enable_local_energy=False,
        )).root()
        self.assertIsNotNone(span.rejection)
        self.assertEqual(span.rejection.rule, "residual-outside-active-span")
        witness = int(dict(span.rejection.evidence)["left_witness_hex"], 16)
        active_masks = tuple(records[index].expansion_mask
                             for domain in span_work.one_goal_domains
                             for index in domain.candidates)
        goal_mask = raw_dictionary()[2]
        self.assertTrue(all(not ((witness & mask).bit_count() & 1)
                            for mask in active_masks))
        self.assertEqual((witness & goal_mask).bit_count() & 1, 1)

    def test_closed_unpinned_component_uses_real_parallel_cell_move(self) -> None:
        _, work = _block26_work_unit("clean-complete")
        kernel = LiveCompletionKernel(work, LiveSearchConfig(
            mode="clean-complete",
            enable_residual_span=False,
            enable_partial_sign=False,
            enable_local_energy=False,
        ))
        support = (1, 3, 18)
        counts = Counter(cell for index in support
                         for cell in kernel.records[index].box_cells)
        self.assertEqual(set(counts.values()), {2})
        incidence = kernel._partial_incidence(
            support, counts, set(counts)
        )
        self.assertEqual(incidence.closed_unpinned_components, (support,))
        self.assertEqual(len(incidence.closed_twofold_junk_edges), 2)

    def test_rank_drop_policy_uses_exact_active_span_drop(self) -> None:
        from u3_plan7_controls import block26_distractor_work_unit

        _, work = block26_distractor_work_unit("clean-complete")
        kernel = LiveCompletionKernel(work, LiveSearchConfig(
            mode="clean-complete",
            ordering_policy="maximum-rank-drop-first",
            enable_residual_span=False,
            enable_partial_sign=False,
            enable_local_energy=False,
        ))
        root = kernel.root()
        self.assertIsNone(root.rejection)
        self.assertIsNotNone(root.state)
        state = root.state
        active = {candidate for domain in state.one_goal_domains
                  for candidate in domain.candidates}
        full_rank = residual_span_state(
            tuple(kernel.records[index].expansion_mask for index in active), 0
        ).rank
        scores = {}
        for domain in state.one_goal_domains:
            remaining = active - set(domain.candidates)
            rank = residual_span_state(
                tuple(kernel.records[index].expansion_mask
                      for index in remaining), 0
            ).rank
            scores[domain.goal_cell] = (
                full_rank - rank, -len(domain.candidates), -domain.goal_cell
            )
        expected = max(scores, key=scores.__getitem__)
        self.assertEqual(kernel.choose_domain(state), ("one", expected))

    def test_exact_fixed_point_ordering_preview_does_not_count_as_execution(self) -> None:
        from u3_plan7_controls import block26_distractor_work_unit

        _, work = block26_distractor_work_unit("clean-complete")
        kernel = LiveCompletionKernel(work, LiveSearchConfig(
            mode="clean-complete",
            ordering_policy="maximum-closure-first",
            enable_residual_span=False,
            enable_partial_sign=False,
            enable_local_energy=False,
        ))
        root = kernel.root()
        self.assertIsNotNone(root.state)
        state = root.state
        assert state is not None
        before = tuple(metric.to_data() for metric in kernel.rule_metrics())
        ordered = kernel.ordered_candidates(state)
        after = tuple(metric.to_data() for metric in kernel.rule_metrics())
        self.assertEqual(after, before)
        active = tuple(
            candidate for _, _, candidates in kernel._decision_domains(state)
            for candidate in candidates
        )
        self.assertEqual(
            kernel._policy_candidate_score(state, ordered[0]),
            max(kernel._policy_candidate_score(state, candidate)
                for candidate in active),
        )
        preview = kernel._ordering_preview(state, ordered[0])
        executed = kernel.apply(state, ordered[0])
        self.assertEqual(preview.accepted, executed.state is not None)
        if executed.state is not None:
            self.assertEqual(preview.selected, executed.state.selected)
            self.assertEqual(preview.closed_cells, executed.state.closed_cells)
            self.assertEqual(preview.newly_forced, executed.newly_forced)

    def test_smallest_domain_compares_the_future_zero_goal_bucket(self) -> None:
        _, work = _block26_work_unit("clean-complete")
        kernel = LiveCompletionKernel(work, LiveSearchConfig(
            mode="clean-complete",
            ordering_policy="smallest-domain-first",
            enable_residual_span=False,
            enable_partial_sign=False,
            enable_local_energy=False,
        ))
        root = kernel.root()
        self.assertIsNotNone(root.state)
        state = root.state
        assert state is not None
        domain = state.one_goal_domains[0]
        alternative = next(
            record.index for record in kernel.records
            if record.goal_pins == (domain.goal_cell,)
            and record.index not in domain.candidates
        )
        zero = next(record.index for record in kernel.records
                    if record.goal_bucket == 0)
        decision_view = replace(
            state,
            one_goal_domains=(TypedCandidateDomain(
                domain.goal_cell,
                tuple(sorted((*domain.candidates, alternative))),
            ),),
            zero_goal_candidates=(zero,),
            remaining_z=1,
        )
        self.assertEqual(kernel.choose_domain(decision_view), ("zero", None))

    def test_full_compiler_candidate_orbits_are_nontrivial_and_equivariant(self) -> None:
        seeds = (414, 3_617, 5_949, 19_315)
        work = build_live_work_unit(
            BranchSpec(23, 0, 19, 4, 0, "clean-signable"), seeds
        )
        kernel = LiveCompletionKernel(work, LiveSearchConfig(
            mode="clean-signable",
            ordering_policy="dictionary-index",
            enable_odd_111=False,
            enable_typed_capacity=False,
            enable_residual_span=False,
            enable_partial_sign=False,
            enable_local_energy=False,
        ))
        root = kernel.root()
        self.assertIsNotNone(root.state)
        state = root.state
        assert state is not None
        orbits = kernel.candidate_orbits(state)
        ordered = kernel.ordered_candidates(state)
        self.assertEqual(sum(len(orbit) for _, orbit in orbits), len(ordered))
        self.assertEqual((len(ordered), len(orbits)), (655, 360))
        self.assertEqual(max(len(orbit) for _, orbit in orbits), 2)

        _, goal = kernel.choose_domain(state)
        preserving = tuple(
            element for element in word_stabilizer(state.selected)
            if element.cell_permutation()[goal] == goal
        )
        checked = False
        for representative, orbit in orbits:
            if len(orbit) == 1:
                continue
            mate = orbit[1]
            element = next(
                item for item in preserving
                if item.column_image(representative) == mate
            )
            left = kernel.apply(state, representative)
            right = kernel.apply(state, mate)
            if left.state is None or right.state is None:
                continue
            self.assertEqual(
                apply_word(element, left.state.selected), right.state.selected
            )
            permutation = element.cell_permutation()
            mapped_closed = {permutation[cell]
                             for cell in left.state.closed_cells}
            self.assertEqual(mapped_closed, set(right.state.closed_cells))
            mapped_residual = sum(
                1 << permutation[cell]
                for cell in range(729)
                if (left.state.residual >> cell) & 1
            )
            self.assertEqual(mapped_residual, right.state.residual)
            checked = True
            break
        self.assertTrue(checked)

    def test_structural_control_summary_accepts_all_live_rules(self) -> None:
        from u3_live import LIVE_STRUCTURAL_RULES
        from u3_plan7_controls import run_structural_rule_controls

        summary = run_structural_rule_controls()
        self.assertTrue(summary.accepted)
        self.assertEqual(set(summary.exercised_rules), set(LIVE_STRUCTURAL_RULES))
        self.assertTrue(summary.propagation_bruteforce_verified)
        self.assertTrue(summary.closure_bruteforce_verified)
        self.assertTrue(summary.rule_telemetry_verified)

    def test_block26_restricted_path_propagates_closes_and_gates(self) -> None:
        fixture, work = _block26_work_unit()
        kernel = LiveCompletionKernel(work, LiveSearchConfig(
            mode="clean-signable",
            ordering_policy="smallest-domain-first",
            span_activation_remaining=2,
        ))
        transition = kernel.root()
        self.assertIsNone(transition.rejection)
        assert transition.state is not None
        state = transition.state
        # The seed's odd junk boundary causes a genuine fixed-point cascade.
        self.assertEqual(len(state.forced_columns), 6)
        self.assertEqual(len(state.selected), 7)
        self.assertEqual(state.remaining_weight, 19)
        self.assertTrue(set(state.saturated_cells) <= set(state.closed_cells))

        active = {
            candidate
            for domain in state.one_goal_domains
            for candidate in domain.candidates
        }
        relevant = set(state.multiplicity_map) | set(kernel.goal_cells)
        brute_closed = {
            cell for cell in relevant
            if not any(cell in kernel.records[candidate].box_cells
                       for candidate in active)
        }
        self.assertEqual(set(state.closed_cells), brute_closed)
        self.assertEqual(
            sum(len(orbit) for _, orbit in kernel.candidate_orbits(state)),
            len(kernel.ordered_candidates(state)),
        )

        explicit_steps = 0
        while not state.terminal:
            candidate = kernel.ordered_candidates(state)[0]
            transition = kernel.apply(state, candidate)
            self.assertIsNone(transition.rejection)
            assert transition.state is not None
            state = transition.state
            explicit_steps += 1
        self.assertEqual(explicit_steps, 19)
        self.assertEqual(state.selected, fixture.indices)
        self.assertEqual(state.residual, 0)
        self.assertIsNotNone(state.projected_sign)
        assert state.projected_sign is not None
        self.assertTrue(state.projected_sign.feasible)
        self.assertLessEqual(state.local_energy or 0, 6)
        gated = gate_candidate(state.selected)
        self.assertEqual(
            gated.record["realization_gate"]["status"],
            "verified_clean_unit_realization",
        )

    def test_clean_complete_can_disable_costly_sound_telemetry(self) -> None:
        _, work = _block26_work_unit("clean-complete")
        kernel = LiveCompletionKernel(work, LiveSearchConfig(
            mode="clean-complete",
            enable_residual_span=False,
            enable_partial_sign=False,
            enable_local_energy=False,
        ))
        transition = kernel.root()
        self.assertIsNone(transition.rejection)
        assert transition.state is not None
        self.assertIsNone(transition.state.residual_span)
        self.assertIsNone(transition.state.projected_sign)
        self.assertEqual(len(transition.state.forced_columns), 6)

    def test_odd_111_checks_reachability_not_running_parity(self) -> None:
        fixture = naive_u3_fixture()
        records = compile_columns()
        domains = {
            records[index].goal_pins[0]: (index,)
            for index in fixture.indices
        }
        # With the genuine all-111 completion, selected parity starts even but
        # remains repairable to the required odd final parity.
        spec = BranchSpec(27, 0, 27, 0, 0, "clean-complete")
        work = build_live_work_unit(
            spec, (), one_goal_overrides=domains, zero_goal_override=(),
            require_canonical_root=False, source_key="naive27-parity-positive",
        )
        config = LiveSearchConfig(
            mode="clean-complete",
            enable_residual_span=False,
            enable_partial_sign=False,
            enable_local_energy=False,
        )
        positive = LiveCompletionKernel(work, config).root()
        self.assertIsNone(positive.rejection)
        assert positive.state is not None
        self.assertEqual(positive.state.selected_111_parity, 0)
        self.assertIn(1, positive.state.reachable_final_111_parities)

        # Replace one singleton with a non-111 column pinned to the same goal;
        # singleton domains then prove that odd final parity is unreachable.
        changed = dict(domains)
        goal = min(changed)
        alternative = next(
            record.index for record in records
            if record.goal_pins == (goal,) and record.profile != "111"
        )
        changed[goal] = (alternative,)
        negative_work = build_live_work_unit(
            spec, (), one_goal_overrides=changed, zero_goal_override=(),
            require_canonical_root=False, source_key="naive27-parity-negative",
        )
        negative = LiveCompletionKernel(negative_work, config).root()
        self.assertIsNotNone(negative.rejection)
        assert negative.rejection is not None
        self.assertEqual(negative.rejection.rule, "odd-111-unreachable")

        # The invariant is deliberately clean-mode scoped.  The identical
        # typed domain is not rejected by the odd-111 rule in gf2-complete.
        gf2_work = build_live_work_unit(
            BranchSpec(27, 0, 27, 0, 0, "gf2-complete"),
            (), one_goal_overrides=changed, zero_goal_override=(),
            require_canonical_root=False, source_key="naive27-parity-gf2-scope",
        )
        gf2 = LiveCompletionKernel(gf2_work, LiveSearchConfig(
            mode="gf2-complete",
            enable_typed_capacity=False,
            enable_residual_span=False,
            enable_partial_sign=False,
            enable_local_energy=False,
        )).root()
        self.assertIsNone(gf2.rejection)
        self.assertIsNotNone(gf2.state)


if __name__ == "__main__":
    unittest.main()
