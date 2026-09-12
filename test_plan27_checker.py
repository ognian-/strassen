#!/usr/bin/env python3
"""Independent reconstruction and hostile-mutation tests for Plan 27."""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from contextlib import closing
from dataclasses import replace
from functools import lru_cache
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import plan27_apoly_check as checker
from plan27_apoly_check import Plan27CheckError
from test_plan26_replay import _domain
from test_plan27_replay import (
    _atlas, _dual_defect_empty_pair_presentation,
    _target_valid_missing_presentation,
)
from test_plan27_schedule import _service, cleanup_domain
from u3_branch import stable_digest
from u3_plan27_analysis import (
    PLAN28_RECOMMENDATIONS, compile_plan27_analysis, decide_plan28,
)
from u3_plan27_compose import compile_joint_presentations
from u3_plan27_replay import (
    compile_plan27_replay, compile_plan27_replay_spooled,
)
from u3_plan27_schedule import compile_two_hop_schedule


class _RepeatablePresentationRows(Sequence[object]):
    """Small exact-row facade exercising the streamed checker path."""

    is_spooled = True

    def __init__(self, rows: Sequence[object]) -> None:
        self._rows = tuple(rows)

    def __len__(self) -> int:
        return len(self._rows)

    def __getitem__(self, index):
        return self._rows[index]

    def __iter__(self) -> Iterator[object]:
        return iter(self._rows)

    def iter_compose_order(self) -> Iterator[object]:
        return iter(self._rows)


@lru_cache(maxsize=1)
def _mini_campaign():
    base, _shell, _connectors = _domain()
    target = base.target_witness
    r2 = next(row for row in base.collapsed_operation.required_terms
              if row != target)
    x = base.collapsed_operation.produced_terms[0]
    relation_id = stable_digest("plan27-checker-mini-G")
    relation = SimpleNamespace(
        relation_id=relation_id, operation_id=relation_id,
        required_terms=(x,), produced_terms=(target, r2),
    )
    services = (
        _service("checker-identity-one", (x,), (x,)),
        _service("checker-identity-two", (x,), (x,)),
    )
    demand_id = stable_digest("plan27-checker-mini-demand")
    interface = SimpleNamespace(
        demand_id=demand_id, relation_id=relation_id,
        relation=relation, primary_relation=relation,
        required_terms=relation.required_terms,
        produced_terms=relation.produced_terms,
        missing_companions=(), target_witness=target, r2_witness=r2,
    )
    source = tuple(row.witness for row in base.source_owner_bindings)
    interfaces = SimpleNamespace(
        interfaces=(interface,), services=services, source_terms=source,
        complete=True,
    )
    handoff = SimpleNamespace(
        plan26_handoff=base,
        shell=SimpleNamespace(exact_toward_target=(relation,)),
        services=services, source_terms=source,
    )
    schedule = compile_two_hop_schedule(handoff, interfaces)
    # The analysis A population is the inherited one-service presentation
    # count.  Give this bounded analogue the exact reconstructed root rows.
    handoff.connectors = SimpleNamespace(
        atomic_variant_audits=tuple(range(len(schedule.root_presentations))),
    )
    presentations = compile_joint_presentations(
        handoff, interfaces, schedule,
    )
    replay = compile_plan27_replay(handoff, presentations)
    analysis = compile_plan27_analysis(
        handoff, interfaces, presentations, replay,
    )
    return handoff, interfaces, schedule, presentations, replay, analysis


class Plan27IndependentCheckerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.rows = _mini_campaign()

    def _schedule_constants(self):
        schedule = self.rows[2]
        return patch.multiple(
            checker,
            EXPECTED_EXACT_DEMAND_COUNT=1,
            EXPECTED_FIRST_STAGE_SEAM_PAIR_COUNT=schedule.seam_pair_count,
            EXPECTED_FIRST_STAGE_VARIANT_COUNT=len(
                schedule.root_presentations
            ),
            RAW_TWO_SERVICE_LOGICAL_ROWS=schedule.raw_square_count,
        )

    def test_distinct_schedule_scan_accepts_complete_sparse_population(self):
        handoff, interfaces, schedule, *_rest = self.rows
        summaries = checker._service_summaries(interfaces.services)
        with self._schedule_constants():
            report, roots = checker._check_schedule(
                handoff, interfaces, schedule, summaries,
            )
        self.assertEqual(report["root_variant_count"], len(roots))
        self.assertEqual(report["candidate_count"], len(schedule.candidates))

    def test_forged_candidate_reason_fails_full_service_scan(self):
        handoff, interfaces, schedule, *_rest = self.rows
        first = replace(schedule.candidates[0], relevance_reasons=())
        forged = replace(schedule, candidates=(first, *schedule.candidates[1:]))
        with self._schedule_constants(), self.assertRaisesRegex(
            Plan27CheckError, "candidate labels/set",
        ):
            checker._check_schedule(
                handoff, interfaces, forged,
                checker._service_summaries(interfaces.services),
            )

    def test_joint_vectors_and_authorities_are_rebuilt(self):
        handoff, _interfaces, schedule, presentations, *_rest = self.rows
        report = checker._check_presentations(
            handoff, schedule, presentations,
        )
        self.assertEqual(report["presentation_count"], 32)
        self.assertEqual(report["joint_vector_count"], 4)

    def test_omitted_order_and_forged_source_flag_fail_semantically(self):
        handoff, _interfaces, schedule, presentations, *_rest = self.rows
        omitted = replace(
            presentations, presentations=presentations.presentations[:-1],
            presentation_universe_count=len(presentations.presentations) - 1,
        )
        with self.assertRaisesRegex(Plan27CheckError, "authority|population"):
            checker._check_presentations(handoff, schedule, omitted)
        first = replace(
            presentations.presentations[0],
            source_ready=not presentations.presentations[0].source_ready,
        )
        forged = replace(
            presentations,
            presentations=(first, *presentations.presentations[1:]),
        )
        with self.assertRaisesRegex(Plan27CheckError, "source_ready"):
            checker._check_presentations(handoff, schedule, forged)

    def test_contextual_cleanup_is_not_misclassified_as_spectator(self):
        handoff, interfaces, first, second, _column = cleanup_domain()
        # The checker only needs the unchanged collapsed boundary to identify
        # literal R2 on this mechanism fixture.
        handoff.collapsed_operation = SimpleNamespace(
            required_terms=(handoff.target_witness, handoff.r2_witness),
        )
        schedule = compile_two_hop_schedule(handoff, interfaces)
        presentations = compile_joint_presentations(
            handoff, interfaces, schedule,
        )
        applicable = tuple(
            row for row in presentations.presentations
            if row.first_service_id == first.service_id
            and row.second_service_id == second.service_id
            and row.authority == "fully_atomic"
            and row.source_ready
        )
        self.assertTrue(applicable)
        self.assertTrue(all(row.second_service_essential for row in applicable))
        checker._check_presentations(handoff, schedule, presentations)

    def test_replay_rejects_forged_materialization(self):
        handoff, _interfaces, _schedule, presentations, replay, _analysis = self.rows
        first = replace(
            replay.prefix_replays[0], materialized=True,
            occurrence_applicable=True,
        )
        forged = replace(
            replay, prefix_replays=(first, *replay.prefix_replays[1:]),
        )
        with self.assertRaises(Plan27CheckError):
            checker._check_replay(handoff, presentations, forged)

    def test_replay_checker_accepts_phase_three_target_first_in_both_paths(self):
        handoff = self.rows[0]
        presentation = _dual_defect_empty_pair_presentation(
            handoff.plan26_handoff,
        )
        missing = _target_valid_missing_presentation(handoff.plan26_handoff)
        presentations = _atlas(presentation, missing)
        memory = compile_plan27_replay(handoff, presentations)
        failures = {
            row.presentation_id: row.first_failure
            for row in memory.prefix_replays
        }
        self.assertEqual(
            failures[presentation.presentation_id],
            "target_provenance_or_multiplicity",
        )
        self.assertEqual(
            failures[missing.presentation_id],
            "external_source_prerequisite_absent",
        )
        checker._check_replay(handoff, presentations, memory)
        presentations.presentations = _RepeatablePresentationRows(
            presentations.presentations,
        )
        with TemporaryDirectory() as directory:
            path = Path(directory) / "replay.sqlite3"
            spooled = compile_plan27_replay_spooled(
                handoff, presentations, spool_path=str(path),
            )
            try:
                with closing(sqlite3.connect(
                    Path(directory) / "checker.sqlite3"
                )) as connection:
                    checker._check_replay(
                        handoff, presentations, spooled,
                        connection=connection,
                    )
            finally:
                spooled.close()

    def test_negative_decision_and_residual_strata_are_rebuilt(self):
        handoff, interfaces, schedule, presentations, replay, analysis = self.rows
        report = checker._check_analysis(
            interfaces, schedule, presentations, replay, analysis,
        )
        self.assertEqual(report["decision"], "I")
        forged_decision = replace(
            analysis.decision, code="E",
            recommendation=PLAN28_RECOMMENDATIONS["E"],
        )
        with self.assertRaisesRegex(Plan27CheckError, "decision"):
            checker._check_analysis(
                interfaces, schedule, presentations, replay,
                replace(analysis, decision=forged_decision),
            )
        first = replace(
            analysis.residuals[0], steering_stratum="alphabet_hole",
        )
        with self.assertRaisesRegex(Plan27CheckError, "residual"):
            checker._check_analysis(
                interfaces, schedule, presentations, replay,
                replace(analysis, residuals=(first, *analysis.residuals[1:])),
            )

    def test_residual_source_and_recomputed_outer_ids_are_rejected(self):
        _handoff, interfaces, schedule, presentations, replay, analysis = \
            self.rows
        original = analysis.residuals[0]
        forged_source_id = "0" * 64
        values = {
            "source_id": forged_source_id,
            "relation_id": original.relation_id,
            "demand_id": original.demand_id,
            "authority": original.authority,
            "first_failure": original.first_failure,
            "missing_witness_ids": original.missing_witness_ids,
            "collision_columns": original.collision_columns,
            "peak_excess": original.peak_excess,
            "strict_improvement": original.strict_improvement,
            "steering_stratum": original.steering_stratum,
            "cost": original.cost,
        }
        forged = replace(
            original, source_id=forged_source_id,
            residual_id=stable_digest({
                "schema": "plan27_supplier_residual_v1", **values,
            }),
        )

        def substitute(rows):
            return tuple(
                forged if row.residual_id == original.residual_id else row
                for row in rows
            )

        forged_frontier = substitute(analysis.frontier)
        forged_layers = tuple(
            (name, substitute(rows))
            for name, rows in analysis.frontiers_by_layer
        )
        populations = dict(analysis.populations)
        strata = dict(analysis.stratum_counts)
        forged_decision = decide_plan28(
            populations, complete=analysis.complete,
            stratum_counts=strata, frontier=forged_frontier,
            any_strict_improvement=any(
                row.strict_improvement for row in forged_frontier
            ),
        )
        forged_analysis = replace(
            analysis, residuals=substitute(analysis.residuals),
            frontier=forged_frontier, frontiers_by_layer=forged_layers,
            decision=forged_decision,
        )
        with self.assertRaisesRegex(Plan27CheckError, "provenance"):
            checker._check_analysis(
                interfaces, schedule, presentations, replay, forged_analysis,
            )


if __name__ == "__main__":
    unittest.main()
