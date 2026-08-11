"""End-to-end Plan-7 live-search and mandatory fringe controls."""

from __future__ import annotations

from dataclasses import replace
import unittest

from u3_live import (
    LiveCompletionKernel,
    LiveSearchConfig,
    U3LiveError,
    build_live_work_unit,
)
from u3_live_search import (
    LiveSearchCursor,
    U3LiveSearchError,
    bounded_live_search,
    decode_live_fringe,
    live_backend_owner,
)
from u3_plan7_controls import (
    block26_distractor_work_unit,
    run_naive27_vertical_slice,
)


def _distractor_work_unit():
    return block26_distractor_work_unit()


class LiveFringeIntegrationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.fixture, self.work = _distractor_work_unit()
        self.config = LiveSearchConfig(
            mode="clean-signable",
            ordering_policy="smallest-domain-first",
            span_activation_remaining=2,
        )

    def test_mandatory_two_column_threshold_cannot_be_lowered(self) -> None:
        for threshold in (0, 1, 3):
            with self.subTest(threshold=threshold):
                with self.assertRaises(U3LiveError):
                    LiveSearchConfig(fringe_threshold=threshold)

        kernel = LiveCompletionKernel(self.work, self.config)
        transition = kernel.root()
        self.assertIsNone(transition.rejection)
        assert transition.state is not None
        with self.assertRaises(U3LiveSearchError):
            live_backend_owner(transition.state, 1)

    def test_distractor_slice_forces_branches_decodes_and_gates(self) -> None:
        kernel = LiveCompletionKernel(self.work, self.config)
        transition = kernel.root()
        self.assertIsNone(transition.rejection)
        assert transition.state is not None
        state = transition.state
        self.assertEqual(len(state.forced_columns), 6)
        self.assertTrue(state.closed_cells)
        self.assertEqual(
            sorted(len(domain.candidates) for domain in state.one_goal_domains),
            [1] * 17 + [2, 2],
        )

        # Structural search owns every state above two; it must stop exactly
        # at the first decoder-owned state.
        while state.remaining_weight > 2:
            self.assertEqual(live_backend_owner(state),
                             "orbit_first_structural_search")
            transition = kernel.apply(state, kernel.ordered_candidates(state)[0])
            self.assertIsNone(transition.rejection)
            assert transition.state is not None
            state = transition.state
        self.assertEqual(live_backend_owner(state), "typed_hash_fringe_decoder")
        fringe = decode_live_fringe(kernel, state)
        self.assertTrue(fringe.decoder.completed_full_pool)
        self.assertEqual(fringe.decoder.mathematical_subset_count, 6)
        self.assertEqual(len(fringe.gates), 1)
        self.assertEqual(fringe.terminal_states[0].selected, self.fixture.indices)
        self.assertEqual(
            fringe.gates[0].record["realization_gate"]["status"],
            "verified_clean_unit_realization",
        )

    def test_bounded_search_resume_matches_unsplit_without_dfs_fringe(self) -> None:
        unsplit = bounded_live_search(
            self.work, self.config, max_nodes=100, max_hits=0
        )
        self.assertTrue(unsplit.completed_work_unit)
        self.assertEqual(unsplit.nodes_visited, 17)
        self.assertEqual(len(unsplit.fringe_outcomes), 1)
        self.assertEqual(len(unsplit.hits), 1)
        self.assertEqual(unsplit.fringe_outcomes[0].decoder.target_weight, 2)

        prefix = bounded_live_search(
            self.work, self.config, max_nodes=5, max_hits=0
        )
        self.assertFalse(prefix.completed_work_unit)
        self.assertIsNotNone(prefix.end_cursor)
        assert prefix.end_cursor is not None
        suffix = bounded_live_search(
            self.work, self.config, max_nodes=100, max_hits=0,
            cursor=prefix.end_cursor,
        )
        self.assertTrue(suffix.completed_suffix)
        self.assertFalse(suffix.completed_work_unit)
        self.assertEqual(prefix.nodes_visited + suffix.nodes_visited,
                         unsplit.nodes_visited)
        self.assertEqual(
            tuple(gate.record["indices"] for gate in suffix.hits),
            tuple(gate.record["indices"] for gate in unsplit.hits),
        )
        self.assertTrue(all(
            item.to_data()["dfs_below_fringe"] is False
            for item in suffix.fringe_outcomes
        ))

    def test_naive27_uses_the_same_live_fringe_and_gate_path(self) -> None:
        outcome = run_naive27_vertical_slice()
        self.assertTrue(outcome.completed_work_unit)
        self.assertEqual(outcome.nodes_visited, 25)
        self.assertEqual(len(outcome.fringe_outcomes), 1)
        self.assertTrue(
            outcome.fringe_outcomes[0].decoder.completed_full_pool
        )
        self.assertEqual(len(outcome.hits), 1)
        self.assertEqual(
            outcome.hits[0].record["realization_gate"]["status"],
            "verified_clean_unit_realization",
        )

    def test_cursor_json_round_trip_and_runtime_binding_are_strict(self) -> None:
        prefix = bounded_live_search(
            self.work, self.config, max_nodes=5, max_hits=0
        )
        self.assertIsNotNone(prefix.end_cursor)
        cursor = prefix.end_cursor
        assert cursor is not None
        restored = LiveSearchCursor.from_data(cursor.to_data())
        self.assertEqual(restored, cursor)
        resumed = bounded_live_search(
            self.work, self.config, max_nodes=100, max_hits=0,
            cursor=restored,
        )
        self.assertTrue(resumed.completed_suffix)

        mutated = cursor.to_data()
        mutated["runtime_artifact_sha256"] = "0" * 64
        with self.assertRaises(U3LiveSearchError):
            LiveSearchCursor.from_data(mutated)
        extra = cursor.to_data()
        extra["unexpected"] = True
        with self.assertRaises(U3LiveSearchError):
            LiveSearchCursor.from_data(extra)
        with self.assertRaises(U3LiveSearchError):
            replace(cursor, runtime_artifact_digest="0" * 64)

    def test_search_retains_replayable_structural_rejection_certificates(self) -> None:
        base_domains = {
            domain.goal_cell: domain.candidates
            for domain in self.work.one_goal_domains
        }
        base_domains[20] = (92, 100)
        work = build_live_work_unit(
            self.work.branch,
            self.work.seed_indices,
            one_goal_overrides=base_domains,
            zero_goal_override=(),
            require_canonical_root=False,
            source_key="live-search-retained-rejection-control",
        )
        config = LiveSearchConfig(
            mode="clean-signable",
            ordering_policy="dictionary-index",
            enable_residual_span=False,
            enable_partial_sign=False,
            enable_local_energy=False,
        )
        outcome = bounded_live_search(
            work, config, max_nodes=100, max_hits=0
        )
        self.assertTrue(outcome.completed_work_unit)
        self.assertEqual(dict(outcome.pruning_counts), {
            "junk-unit-domain-empty": 1,
        })
        self.assertEqual(len(outcome.structural_rejections), 1)
        rejection = outcome.structural_rejections[0]
        self.assertEqual(rejection.rule, "junk-unit-domain-empty")
        self.assertEqual(rejection.explicit_path, (100,))
        self.assertIn(100, rejection.selected)
        serialized = rejection.to_data()
        self.assertEqual(serialized["certificate_sha256"],
                         rejection.certificate_digest)
        self.assertEqual(len(rejection.certificate_digest), 64)
        replay_kernel = LiveCompletionKernel(work, config)
        replay_root = replay_kernel.root()
        self.assertIsNotNone(replay_root.state)
        replay = replay_kernel.apply(replay_root.state, 100)
        self.assertIsNotNone(replay.rejection)
        self.assertEqual(replay.rejection.rule, rejection.rule)
        self.assertEqual(replay.rejection.certificate_digest,
                         rejection.certificate_digest)
        record = outcome.to_data()
        self.assertIn("candidates",
                      record["work_unit"]["one_goal_domains"][0])
        self.assertEqual(
            record["root_state_bindings"]["active_domain_sha256"],
            outcome.root_active_domain_digest,
        )

    def test_outcome_reports_separate_rule_calls_prunes_and_time(self) -> None:
        outcome = bounded_live_search(
            self.work, self.config, max_nodes=100, max_hits=0
        )
        metrics = {metric.rule: metric for metric in outcome.rule_metrics}
        self.assertEqual(len(metrics), len(outcome.rule_metrics))
        self.assertEqual(metrics["fringe-takeover"].calls, 1)
        self.assertGreater(metrics["junk-unit-force"].calls, 0)
        self.assertGreater(metrics["closure"].calls, 0)
        self.assertTrue(all(metric.prunes <= metric.calls
                            and metric.elapsed_ns >= 0
                            for metric in metrics.values()))
        self.assertTrue(outcome.depth_metrics)
        self.assertEqual(outcome.depth_metrics[0].forced_columns, 6)
        self.assertGreaterEqual(
            outcome.depth_metrics[0].maximum_projected_factor_width_estimate,
            0,
        )
        bindings = outcome.to_data()["root_state_bindings"]
        self.assertEqual(len(bindings["active_domain_sha256"]), 64)
        self.assertEqual(len(bindings["projected_sign_sha256"]), 64)


if __name__ == "__main__":
    unittest.main()
