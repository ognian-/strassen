#!/usr/bin/env python3
"""Pure hostile tests for Plan 24's ordered A--I steering reducer."""

from __future__ import annotations

import unittest

from plan24_fixture_data import EXPECTED_DIRECT_TRIAL_COUNT
from u3_branch import stable_digest
from u3_plan24_analysis import (
    DirectMeasurements,
    DirectSuffixSuccess,
    FrontierMeasurement,
    Plan24AnalysisError,
    ServiceMeasurements,
    ServiceSuffixSuccess,
    SteeringMeasurements,
    decide_plan25,
)


def _id(label: str) -> str:
    return stable_digest({"plan24-analysis-test": label})


def _direct(
    *, successes: tuple[DirectSuffixSuccess, ...] = (),
    improvements: tuple[str, ...] = (),
) -> DirectMeasurements:
    return DirectMeasurements.create(
        completed_trial_count=EXPECTED_DIRECT_TRIAL_COUNT,
        successes=successes,
        strict_improvement_ids=improvements,
    )


def _complete_service(
    successes: tuple[ServiceSuffixSuccess, ...] = (),
) -> ServiceMeasurements:
    return ServiceMeasurements.create(
        schedule_complete=True,
        positive_residual_replay_complete=True,
        successes=successes,
    )


def _zero(label: str) -> FrontierMeasurement:
    return FrontierMeasurement.create(
        residual_id=_id(f"residual:{label}"),
        missing_count=0,
        context_obstruction_charges=("collision", "owner"),
        provider_readiness="not_queried_zero_witness",
    )


def _provider(label: str) -> FrontierMeasurement:
    return FrontierMeasurement.create(
        residual_id=_id(f"residual:{label}"),
        missing_count=1,
        provider_readiness="context_blocked",
        provider_route_ids=(_id(f"provider:{label}:a"),
                            _id(f"provider:{label}:b")),
        provider_first_failures=("protected_context_blocked",),
    )


def _unserved(
    label: str, *, missing_count: int = 1,
    atomic: bool = False,
) -> FrontierMeasurement:
    return FrontierMeasurement.create(
        residual_id=_id(f"residual:{label}"),
        missing_count=missing_count,
        provider_readiness="no_provider",
        nontrivial_atomic_interface=atomic,
    )


class Plan24AnalysisTests(unittest.TestCase):
    def test_A_precedes_B_and_retains_complete_success_family(self) -> None:
        clean = DirectSuffixSuccess.create(
            route_id=_id("route:clean"), arm_id=_id("arm:clean"),
            arm_kind="clean", mode="atomic",
            successful_variant_ids=(_id("variant:1"), _id("variant:2")),
        )
        cooutput = DirectSuffixSuccess.create(
            route_id=_id("route:cooutput"), arm_id=_id("arm:cooutput"),
            arm_kind="cooutput", mode="X_then_R",
        )
        result = decide_plan25(SteeringMeasurements.create(
            direct=_direct(successes=(cooutput, clean)),
            service=ServiceMeasurements.skipped(),
        ))
        self.assertEqual(result.decision, "A")
        self.assertEqual(set(result.retained_route_ids),
                         {clean.route_id, cooutput.route_id})
        self.assertEqual(set(result.retained_variant_ids),
                         set(clean.successful_variant_ids))

    def test_B_retains_all_cooutput_ties(self) -> None:
        rows = tuple(DirectSuffixSuccess.create(
            route_id=_id(f"route:B:{index}"),
            arm_id=_id(f"arm:B:{index}"), arm_kind="cooutput",
            mode="X_then_R",
        ) for index in range(2))
        result = decide_plan25(SteeringMeasurements.create(
            direct=_direct(successes=tuple(reversed(rows))),
            service=ServiceMeasurements.skipped(),
        ))
        self.assertEqual(result.decision, "B")
        self.assertEqual(set(result.retained_route_ids),
                         {row.route_id for row in rows})

    def test_C_requires_complete_service_and_retains_all_successes(self) -> None:
        rows = tuple(ServiceSuffixSuccess(
            _id(f"join:{index}"), _id(f"residual:C:{index}"),
            _id(f"service:{index}"),
        ) for index in range(2))
        result = decide_plan25(SteeringMeasurements.create(
            direct=_direct(), service=_complete_service(tuple(reversed(rows))),
        ))
        self.assertEqual(result.decision, "C")
        self.assertEqual(set(result.retained_route_ids),
                         {row.result_id for row in rows})

    def test_cursor_precedes_every_negative_conclusion(self) -> None:
        cursor = _id("cursor")
        partial = ServiceSuffixSuccess(
            _id("partial-result"), _id("partial-residual"),
            _id("partial-service"),
        )
        result = decide_plan25(SteeringMeasurements.create(
            direct=_direct(),
            service=ServiceMeasurements.create(
                schedule_complete=False,
                positive_residual_replay_complete=False,
                cursor_id=cursor, successes=(partial,),
            ),
            scientific_frontier=(_zero("would-be-E"),),
        ))
        self.assertEqual(result.decision, "D")
        self.assertEqual(result.cursor_id, cursor)
        self.assertIn(partial.result_id, result.retained_route_ids)

    def test_E_then_F_precedence(self) -> None:
        zero = _zero("E")
        provider = _provider("F")
        result = decide_plan25(SteeringMeasurements.create(
            direct=_direct(), service=_complete_service(),
            scientific_frontier=(provider, zero),
        ))
        self.assertEqual(result.decision, "E")
        self.assertEqual(result.retained_residual_ids, (zero.residual_id,))
        self.assertEqual(set(result.retained_obstruction_charges),
                         set(zero.context_obstruction_charges))

    def test_F_precedes_G_and_retains_provider_ties_and_failures(self) -> None:
        rows = (_provider("one"), _provider("two"))
        result = decide_plan25(SteeringMeasurements.create(
            direct=_direct(), service=_complete_service(),
            scientific_frontier=tuple(reversed(rows)),
        ))
        self.assertEqual(result.decision, "F")
        self.assertEqual(set(result.retained_residual_ids),
                         {row.residual_id for row in rows})
        self.assertEqual(len(result.retained_provider_route_ids), 4)
        self.assertEqual(len(result.retained_provider_failures), 2)

    def test_G_precedes_singleton_synthesis_without_strict_improvement(self) -> None:
        rows = (_unserved("one"), _unserved("two"))
        result = decide_plan25(SteeringMeasurements.create(
            direct=_direct(), service=_complete_service(),
            scientific_frontier=rows,
        ))
        self.assertEqual(result.decision, "G")
        self.assertEqual(set(result.retained_residual_ids),
                         {row.residual_id for row in rows})

    def test_H_and_I_are_disjoint_after_a_strict_improvement(self) -> None:
        improvement = (_id("strict-improvement"),)
        singleton = _unserved("singleton")
        h_result = decide_plan25(SteeringMeasurements.create(
            direct=_direct(improvements=improvement),
            service=_complete_service(), scientific_frontier=(singleton,),
        ))
        self.assertEqual(h_result.decision, "H")

        multi = _unserved("multi", missing_count=2)
        atomic = _unserved("atomic", atomic=True)
        i_result = decide_plan25(SteeringMeasurements.create(
            direct=_direct(improvements=improvement),
            service=_complete_service(),
            scientific_frontier=(singleton, multi, atomic),
        ))
        self.assertEqual(i_result.decision, "I")
        self.assertEqual(set(i_result.trigger_ids),
                         {multi.residual_id, atomic.residual_id})
        self.assertEqual(set(i_result.retained_residual_ids),
                         {singleton.residual_id, multi.residual_id,
                          atomic.residual_id})

    def test_empty_frontier_fails_instead_of_inventing_recommendation(self) -> None:
        with self.assertRaisesRegex(Plan24AnalysisError,
                                    "scientific frontier is empty"):
            decide_plan25(SteeringMeasurements.create(
                direct=_direct(), service=_complete_service(),
            ))

    def test_incomplete_direct_population_is_rejected(self) -> None:
        with self.assertRaisesRegex(Plan24AnalysisError,
                                    "complete 252-trial"):
            DirectMeasurements.create(completed_trial_count=251)
        with self.assertRaisesRegex(Plan24AnalysisError,
                                    "complete 252-trial"):
            DirectMeasurements.create(atomic_variant_replay_complete=False)

    def test_stable_ids_order_display_but_never_select_a_tie(self) -> None:
        rows = tuple(DirectSuffixSuccess.create(
            route_id=_id(f"route:tie:{index}"),
            arm_id=_id(f"arm:tie:{index}"), arm_kind="clean",
            mode="R_then_X",
        ) for index in range(3))
        forward = decide_plan25(SteeringMeasurements.create(
            direct=_direct(successes=rows),
            service=ServiceMeasurements.skipped(),
        ))
        reverse = decide_plan25(SteeringMeasurements.create(
            direct=_direct(successes=tuple(reversed(rows))),
            service=ServiceMeasurements.skipped(),
        ))
        self.assertEqual(forward.recommendation_id, reverse.recommendation_id)
        self.assertEqual(len(forward.trigger_ids), 3)
        self.assertEqual(set(forward.trigger_ids),
                         {row.route_id for row in rows})


if __name__ == "__main__":
    unittest.main()
