"""Ordering tournament and conservative production-gate controls."""

from __future__ import annotations

from dataclasses import replace
import unittest
from unittest.mock import patch

from u3_benchmark import (
    ORDERING_POLICIES,
    PilotCase,
    PilotStratification,
    ProductionViability,
    REQUIRED_STRUCTURAL_RULES,
    U3BenchmarkError,
    VIABILITY_CHECK_NAMES,
    ViabilityEvidence,
    evaluate_production_viability,
    predeclare_pilot_stratification,
    run_ordering_tournament,
)
from u3_branch import BranchSpec
from u3_live import (
    LIVE_STRUCTURAL_RULES,
    LiveSearchConfig,
    build_live_work_unit,
)
from u3_plan7_controls import block26_distractor_work_unit


class OrderingTournamentTests(unittest.TestCase):
    def test_viability_requires_every_declared_live_structural_rule(self) -> None:
        self.assertEqual(REQUIRED_STRUCTURAL_RULES, set(LIVE_STRUCTURAL_RULES))

    def test_authorization_boolean_cannot_override_failed_checks(self) -> None:
        with self.assertRaisesRegex(U3BenchmarkError, "disagrees"):
            ProductionViability(
                tuple((name, False) for name in VIABILITY_CHECK_NAMES),
                True,
                "dictionary-index",
                0.0,
                0.0,
                0,
                "0" * 64,
                "1" * 64,
                0,
                1,
                "2" * 64,
                "3" * 64,
                "4" * 64,
                "5" * 64,
                "forged",
            )

    def test_comparable_policies_select_but_restricted_pilot_blocks_production(self) -> None:
        _, work = block26_distractor_work_unit()
        base = LiveSearchConfig(
            mode="clean-signable",
            enable_residual_span=False,
            enable_partial_sign=False,
            enable_local_energy=False,
        )
        pilot = PilotCase(
            "block26-slice",
            "restricted-control",
            work,
            False,
            predeclare_pilot_stratification(work, base),
        )
        tournament = run_ordering_tournament(
            (pilot,),
            ("dictionary-index", "smallest-domain-first"),
            base_configuration=base,
            max_nodes=100,
        )
        self.assertIsNotNone(tournament.selected_policy)
        self.assertEqual(len(tournament.scores), 2)
        self.assertEqual(len(ORDERING_POLICIES), 7)
        self.assertFalse(tournament.all_required_policies_measured)
        self.assertTrue(tournament.dimensions_comparable)
        self.assertFalse(tournament.production_pilot_scope_complete)
        self.assertIsNone(tournament.production_compiler_digest)
        self.assertEqual(tournament.to_data()["tournament_sha256"],
                         tournament.tournament_digest)
        self.assertTrue(all(score.completed_pilots == 1
                            for score in tournament.scores))
        self.assertTrue(all(score.completed_raw_coverage == pilot.raw_orbit_weight
                            for score in tournament.scores))
        self.assertTrue(all(
            score.throughput.numerator * score.deterministic_work
            == score.completed_raw_coverage * score.throughput.denominator
            for score in tournament.scores
        ))
        self.assertTrue(all(score.peak_rss_bytes > 0
                            for score in tournament.scores))
        self.assertTrue(all(measurement.outcome.depth_metrics
                            for measurement in tournament.measurements))
        self.assertTrue(all(len(measurement.outcome.hits) == 1
                            for measurement in tournament.measurements))

        evidence = ViabilityEvidence(
            True,
            True,
            False,
            False,
            (),
            False,
            ("restricted-control",),
        )
        viability = evaluate_production_viability(tournament, evidence)
        self.assertFalse(viability.production_authorized)
        checks = dict(viability.checks)
        self.assertFalse(checks["comparable_seven_policy_tournament"])
        self.assertTrue(checks["live_hash_fringe"])
        self.assertFalse(checks["mode_specific_structural_rules"])
        self.assertFalse(checks["all_cost_strata_including_upper_tail"])
        self.assertFalse(checks["orbit_weighted_resource_projection"])
        self.assertIsNone(viability.authorization_digest)
        self.assertEqual(viability.tournament_digest,
                         tournament.tournament_digest)
        self.assertEqual(viability.evidence_digest, evidence.evidence_digest)

        template = tournament.measurements[0]

        def measured_with_large_rss(case, configuration, *, max_nodes):
            return replace(
                template,
                pilot=case,
                policy=configuration.ordering_policy,
                outcome=replace(template.outcome, configuration=configuration),
                peak_rss_bytes=2,
                maximum_nodes=max_nodes,
            )

        with patch("u3_benchmark._measure", side_effect=measured_with_large_rss):
            memory_rejected = run_ordering_tournament(
                (pilot,),
                ("dictionary-index", "smallest-domain-first"),
                base_configuration=base,
                max_nodes=100,
                memory_limit_bytes=1,
            )
        self.assertIsNone(memory_rejected.selected_policy)

        def measured_without_completed_coverage(
            case, configuration, *, max_nodes
        ):
            start = replace(
                template.outcome.start_cursor,
                configuration_digest=configuration.digest,
            )
            incomplete = replace(
                template.outcome,
                configuration=configuration,
                start_cursor=start,
                end_cursor=start,
                stop_reason="node_limit",
            )
            return replace(
                template,
                pilot=case,
                policy=configuration.ordering_policy,
                outcome=incomplete,
                maximum_nodes=max_nodes,
            )

        with patch(
            "u3_benchmark._measure", side_effect=measured_without_completed_coverage
        ):
            no_coverage = run_ordering_tournament(
                (pilot,),
                ("dictionary-index", "smallest-domain-first"),
                base_configuration=base,
                max_nodes=1,
            )
        self.assertIsNone(no_coverage.selected_policy)

        # A completed pilot may not mask an unfinished pilot carrying the
        # same declared stratum label in the production item-7 gate.
        full_work = build_live_work_unit(
            BranchSpec(23, 0, 19, 4, 0, "clean-signable"),
            (414, 3_617, 5_949, 19_315),
        )
        self.assertIsNotNone(template.root_residual_rank)
        self.assertIsNotNone(template.root_projected_width)
        shared = PilotCase(
            "shared-pilot",
            "shared-stratum",
            full_work,
            True,
            PilotStratification(
                full_work.matching_stabilizer_order,
                template.concrete_seed_footprint,
                (template.root_active_pool_size, template.root_active_pool_size),
                (template.root_residual_rank, template.root_residual_rank),
                (template.root_projected_width, template.root_projected_width),
            ),
        )
        completed = replace(
            template,
            pilot=shared,
            outcome=replace(template.outcome, work_unit=full_work),
        )
        incomplete = replace(
            completed,
            outcome=replace(
                completed.outcome,
                end_cursor=completed.outcome.start_cursor,
                stop_reason="node_bound_reached",
            ),
        )
        masked = replace(
            tournament,
            measurements=(completed, incomplete),
            selected_policy=completed.policy,
        )
        masked_evidence = ViabilityEvidence(
            True,
            True,
            True,
            True,
            tuple(sorted(REQUIRED_STRUCTURAL_RULES)),
            True,
            ("shared-stratum",),
            gf2_complete_mode_audited=True,
        )
        self.assertFalse(dict(evaluate_production_viability(
            masked, masked_evidence
        ).checks)["all_cost_strata_including_upper_tail"])


if __name__ == "__main__":
    unittest.main()
