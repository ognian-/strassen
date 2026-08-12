from dataclasses import replace
import unittest

from u3_j1m7 import make_shard, problem_from_root, solve_shard
from u3_anchor import anchored_roots
from u3_core_coefficients import (
    affine_separator_gate,
    compile_coefficient_problem,
)
from u3_margin_core import widened_margin_domains
from u3_plan10_atlas import (
    ATLAS_LEVELS,
    Plan10AtlasError,
    SixCoreLowBandEntry,
    SupportCoefficientStatus,
    _interaction_fingerprint,
    build_atlas,
    teacher_report,
)


class Plan10AtlasTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.problem0 = problem_from_root(0)
        cls.root0 = solve_shard(cls.problem0, make_shard(cls.problem0))
        problem300 = problem_from_root(300)
        cls.root300 = solve_shard(problem300, make_shard(problem300))

    def test_real_controls_stop_at_the_first_buffer_gate(self):
        report = build_atlas((self.root0, self.root300))
        self.assertEqual(tuple(report["level_counts"]), ATLAS_LEVELS)
        self.assertEqual(report["level_counts"], {
            "six_core_low_band": 48,
            "buffer_aligned": 0,
            "flex_capacity": 0,
            "support": 0,
            "algorithmic": 0,
        })
        self.assertEqual(report["first_nonempty_level"],
                         "six_core_low_band")
        self.assertEqual(report["first_empty_level_after_nonempty"],
                         "buffer_aligned")
        self.assertFalse(report["molecule_claimed"])
        self.assertEqual(report["support_coefficient_contract"],
                         ["positive", "negative", "unknown"])
        self.assertEqual(report["support_entries"], [])
        comparison = report["teacher"]["active_comparison"]
        self.assertEqual(comparison["status"], "compared")
        self.assertEqual(comparison["active_low_band_count"], 48)
        self.assertEqual(
            comparison["field_match_counts"]["residual_weight"], 0
        )
        self.assertEqual(
            comparison["buffer_signature_comparison"],
            "unavailable_teacher_has_no_buffer",
        )
        self.assertFalse(comparison["known_algorithm_in_active_family_inferred"])
        self.assertEqual(len(report["atlas_sha256"]), 64)

    def test_low_entries_replay_literal_cores_before_classification(self):
        entry = SixCoreLowBandEntry.from_core(
            self.problem0, self.root0.near_cores[0]
        )
        self.assertEqual(entry.residual_weight, 12)
        self.assertGreaterEqual(entry.root_seed_stabilizer_order, 1)
        self.assertEqual(len(entry.columns), 6)
        self.assertEqual(sum(map(len, entry.overlap_components)), 6)
        with self.assertRaises(Plan10AtlasError):
            replace(entry, residual_mask=entry.residual_mask ^ 1)
        with self.assertRaises(Plan10AtlasError):
            replace(entry, interaction_width=entry.interaction_width + 1)

    def test_teacher_is_verified_but_nonblocking(self):
        teacher = teacher_report()
        self.assertEqual(teacher["availability"],
                         "verified_singleton_block26")
        self.assertTrue(teacher["full_729_target_replay"])
        self.assertFalse(teacher["active_search_term"])
        self.assertFalse(teacher["used_for_pruning"])
        self.assertFalse(teacher["j1m7_witness_claimed"])
        self.assertFalse(teacher["molecule_inferred"])
        self.assertFalse(teacher["generation_inferred"])
        self.assertEqual(teacher["fingerprint"], {
            "residual_weight": 19,
            "overlap": None,
            "component_sizes": [1] * 19,
            "interaction_width": 0,
            "buffer_signature": None,
        })

    def test_post_buffer_fingerprint_adds_the_literal_buffer_vertex(self):
        pre_components, pre_width = _interaction_fingerprint(
            (10, 20), (1, 2)
        )
        post_components, post_width = _interaction_fingerprint(
            (10, 20, 30), (1, 2, 3)
        )
        self.assertEqual(pre_components, ((10,), (20,)))
        self.assertEqual(pre_width, 0)
        self.assertEqual(post_components, ((10, 20, 30),))
        self.assertEqual(post_width, 1)

    def test_unattempted_support_status_is_explicitly_unknown(self):
        status = SupportCoefficientStatus.from_probe(
            "1" * 64, tuple(range(23)), None
        )
        self.assertEqual(status.outcome, "unknown")
        self.assertEqual(status.route, "not_attempted")
        self.assertEqual(status.equations_verified, 0)
        with self.assertRaises(Plan10AtlasError):
            replace(status, outcome="positive", reason=None)

    def test_foreign_coefficient_probe_cannot_label_a_support_word(self):
        root = anchored_roots()[0]
        domains = widened_margin_domains()
        nonlinear = tuple(sorted(
            next(choice.column
                 for choice in domains[goal].nonlinear_choices
                 if choice.profile == "222")
            for goal in root.unmatched_goals[:7]
        ))
        flexible = tuple(sorted(
            next(choice.column
                 for choice in domains[goal].flexible_choices
                 if choice.profile != "111")
            for goal in root.unmatched_goals[7:]
        ))
        problem = compile_coefficient_problem(
            root.seed_indices, nonlinear, flexible, require_support=False,
        )
        probe = affine_separator_gate(problem)
        foreign_word = tuple(range(23))
        self.assertNotEqual(problem.word, foreign_word)
        with self.assertRaisesRegex(
            Plan10AtlasError, "another support word"
        ):
            SupportCoefficientStatus.from_probe(
                "1" * 64, foreign_word, (problem, probe)
            )

    def test_unverified_problem_cannot_supply_a_coefficient_status(self):
        root = anchored_roots()[0]
        domains = widened_margin_domains()
        nonlinear = tuple(sorted(
            next(choice.column
                 for choice in domains[goal].nonlinear_choices
                 if choice.profile == "222")
            for goal in root.unmatched_goals[:7]
        ))
        flexible = tuple(sorted(
            next(choice.column
                 for choice in domains[goal].flexible_choices
                 if choice.profile != "111")
            for goal in root.unmatched_goals[7:]
        ))
        problem = compile_coefficient_problem(
            root.seed_indices, nonlinear, flexible, require_support=False,
        )
        with self.assertRaisesRegex(Plan10AtlasError, "verified 7\\+6"):
            SupportCoefficientStatus.from_probe(
                "1" * 64,
                problem.word,
                (problem, affine_separator_gate(problem)),
            )

    def test_algorithmic_promotion_needs_a_real_support_witness(self):
        with self.assertRaises(Plan10AtlasError):
            build_atlas((self.root0,), algorithmic_witness_ids=("0" * 64,))


if __name__ == "__main__":
    unittest.main()
