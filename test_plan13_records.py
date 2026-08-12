"""Adversarial persistence tests for Plan 13."""

from __future__ import annotations

import copy
from dataclasses import replace
import hashlib
import unittest
from unittest.mock import patch

import plan13_records as records
from plan13_records import (
    DIAGNOSTIC_ROW_FIELDS,
    DOCUMENTED_PLAN13_OUTCOME,
    ROOT_ROW_FIELDS,
    Plan13CampaignFrontier,
    Plan13CampaignShard,
    Plan13DiagnosticRow,
    Plan13DiagnosticShard,
    Plan13IncidenceWitness,
    Plan13Manifest,
    Plan13RecordError,
    Plan13ResourceCaps,
    Plan13RootRow,
    Plan13SteeringRecord,
    combine_campaign_shards,
    combine_diagnostic_shards,
    complete_coverage_report,
    representative_ordinals,
    same_port_catalog_sha256,
)
from u3_anchor import anchored_roots
from u3_j1m6 import problem_from_root


def digest(label: str) -> str:
    return hashlib.sha256(label.encode()).hexdigest()


def empty_row(leader_index: int, *, transitions: int = 7) -> Plan13RootRow:
    ordinal = representative_ordinals()[leader_index]
    root = anchored_roots()[ordinal]
    problem = problem_from_root(root)
    return Plan13RootRow(
        ordinal, root.root_sha256, problem.problem_sha256,
        same_port_catalog_sha256(ordinal), digest(f"census-{ordinal}"),
        digest(f"report-{ordinal}"),
        10, 10, 10, 0, 0, 0, 0, 0,
        (), (), (), (0, 0, 0, 0, 0, 0), 0, 0, (), (), None, None,
        0, 0, 0, 0, 0, 0, None, 0, 0, 0, 0, True, True,
        transitions, 0,
    )


def distance12_row(leader_index: int) -> Plan13RootRow:
    ordinal = representative_ordinals()[leader_index]
    root = anchored_roots()[ordinal]
    problem = problem_from_root(root)
    port = problem.port_domains[0].port_cell
    rho = sum(1 << cell for cell in range(12))
    candidate = (1 << 0) | (1 << 20)
    witness = Plan13IncidenceWitness(
        3, (0, 1, 2, 3, 4, 5), (100, 101, 102, 103, 104, 105),
        port, 100, 0, "122", rho, 106, 10, "122", candidate,
        12, 1, digest(f"witness-{ordinal}"),
    )
    ports = tuple((domain.port_cell, 1) for domain in problem.port_domains)
    return Plan13RootRow(
        ordinal, root.root_sha256, problem.problem_sha256,
        same_port_catalog_sha256(ordinal), digest(f"census-{ordinal}"),
        digest(f"report-{ordinal}"),
        10, 10, 9, 1, 1, 6, 6, 6,
        ((12, 1),), ((12, 0, 1),), ports,
        (0, 0, 0, 0, 0, 0), 0, 0, ((12, 1, 1),), (), 12, witness,
        0, 0, 0, 0, 0, 0, None, 0, 0, 0, 0, True, True, 20, 6,
    )


def diagnostic_row(leader_index: int, *, populated: bool = True) -> Plan13DiagnosticRow:
    ordinal = representative_ordinals()[leader_index]
    root = anchored_roots()[ordinal]
    problem = problem_from_root(root)
    if populated:
        port = problem.port_domains[0].port_cell
        rho = sum(1 << cell for cell in range(12))
        candidate = (1 << 0) | (1 << 20)
        witness = Plan13IncidenceWitness(
            3, (0, 1, 2, 3, 4, 5),
            (100, 101, 102, 103, 104, 105), port, 100, 0, "122",
            rho, 106, 10, "122", candidate, 12, 1,
            digest(f"diag-witness-{ordinal}"),
        )
        histogram = ((port, 12, "122", 2, "122", 1, 1, 1),)
        shadow = concrete = 1
        retained = 1
        oriented = 6
        residual = ((12, 1),)
        visited = 1
        pruned = 9
    else:
        witness = None
        histogram = ()
        shadow = concrete = retained = oriented = visited = 0
        residual = ()
        pruned = 10
    return Plan13DiagnosticRow(
        ordinal, root.root_sha256, problem.problem_sha256,
        same_port_catalog_sha256(ordinal), digest(f"diagnostic-{ordinal}"),
        10, 10, pruned, visited, retained, oriented, residual,
        shadow, concrete, histogram, witness, 20, 6, True,
    )


class Plan13RecordTests(unittest.TestCase):
    def test_documented_outcome_is_strict_roundtrippable_and_mutation_safe(self) -> None:
        outcome = DOCUMENTED_PLAN13_OUTCOME
        self.assertEqual(
            records.Plan13DocumentedOutcome.from_data(outcome.to_data()),
            outcome,
        )
        self.assertEqual(len(outcome.sidecar_sha256), 64)
        self.assertEqual(outcome.exact_support_minimum_distance, 14)
        self.assertEqual(outcome.radius12_teacher_count, 0)
        self.assertEqual(outcome.distance_histogram[0],
                         (14, 636_104, 636_104))
        self.assertEqual(outcome.distance_histogram[-1],
                         (22, 388_356_351, 388_356_351))
        self.assertEqual(sum(count for _, count
                             in outcome.port_oriented_histogram),
                         50_912_784)
        forged = copy.deepcopy(outcome.to_data())
        forged["exact_support_minimum_distance"] = 12
        with self.assertRaises(Plan13RecordError):
            records.Plan13DocumentedOutcome.from_data(forged)
        forged = copy.deepcopy(outcome.to_data())
        forged["distance_histogram"][0][1] -= 1
        with self.assertRaises(Plan13RecordError):
            records.Plan13DocumentedOutcome.from_data(forged)

    def test_manifest_caps_and_live_catalog_are_strict(self) -> None:
        caps = Plan13ResourceCaps()
        self.assertEqual(Plan13ResourceCaps.from_data(caps.to_data()), caps)
        manifest = Plan13Manifest(caps)
        self.assertEqual(Plan13Manifest.from_data(manifest.to_data()), manifest)
        self.assertEqual(manifest.to_data()["two_buffer_status"],
                         "closed_by_plan12")
        self.assertIn("least_concrete_column", manifest.to_data()["orientation"])
        self.assertEqual(len(same_port_catalog_sha256(0)), 64)
        for field, replacement in (
            ("radius", 12), ("support_threshold", 18),
            ("family", "all-h8"), ("two_buffer_status", "open"),
            ("orientation", "three_base_points"),
        ):
            forged = copy.deepcopy(manifest.to_data())
            forged[field] = replacement
            with self.assertRaises(Plan13RecordError, msg=field):
                Plan13Manifest.from_data(forged)
        bad_caps = caps.to_data()
        bad_caps["maximum_candidate_pairs"] = True
        with self.assertRaises(Plan13RecordError):
            Plan13ResourceCaps.from_data(bad_caps)

    def test_root_row_binds_live_identity_ledgers_and_witness(self) -> None:
        row = distance12_row(0)
        self.assertEqual(Plan13RootRow.from_data(row.to_data()), row)
        self.assertTrue(row.support_empty)
        self.assertEqual(row.minimum_distance, 12)
        mutations = {
            "catalog_sha256": digest("foreign-catalog"),
            "source_bucket_count": 5,
            "radius10_enumerator": [0, 0, 0, 0, 0, 1],
            "distance_histogram": [[10, 1, 1]],
            "minimum_distance": 10,
            "pair_size_compatible_count": 1,
            "coefficient_complete": False,
        }
        for field, replacement in mutations.items():
            wire = copy.deepcopy(row.to_data())
            wire[field] = replacement
            with self.assertRaises(Plan13RecordError, msg=field):
                Plan13RootRow.from_data(wire)
        extra = row.to_data()
        extra["authority"] = "digest"
        with self.assertRaises(Plan13RecordError):
            Plan13RootRow.from_data(extra)

    def test_support_shards_frontier_codec_caps_and_combine(self) -> None:
        caps = Plan13ResourceCaps()
        first = Plan13CampaignShard(0, 2, (empty_row(0),), caps)
        self.assertFalse(first.complete)
        self.assertEqual(first.frontier.next_leader_index, 1)  # type: ignore[union-attr]
        self.assertEqual(
            Plan13CampaignFrontier.from_data(first.frontier.to_data()),  # type: ignore[union-attr]
            first.frontier,
        )
        self.assertEqual(Plan13CampaignShard.from_data(first.to_data()), first)
        forged = copy.deepcopy(first.to_data())
        forged["rows"][0]["root_ordinal"] = representative_ordinals()[1]
        with self.assertRaises(Plan13RecordError):
            Plan13CampaignShard.from_data(forged)
        left = Plan13CampaignShard(0, 1, (empty_row(0),), caps)
        right = Plan13CampaignShard(1, 2, (empty_row(1),), caps)
        self.assertTrue(combine_campaign_shards((left, right)).complete)
        with self.assertRaises(Plan13RecordError):
            combine_campaign_shards((left, Plan13CampaignShard(
                2, 3, (empty_row(2),), caps,
            )))
        tight = replace(caps, maximum_core_transitions=1)
        with self.assertRaises(Plan13RecordError):
            Plan13CampaignShard(0, 1, (empty_row(0),), tight)

    def test_diagnostic_is_separate_strict_teacher_ledger(self) -> None:
        support = Plan13CampaignShard(0, 2, (empty_row(0), empty_row(1)))
        first = Plan13DiagnosticShard(
            0, 1, (diagnostic_row(0),), support.rows_sha256,
        )
        second = Plan13DiagnosticShard(
            1, 2, (diagnostic_row(1, populated=False),), support.rows_sha256,
        )
        combined = combine_diagnostic_shards((first, second))
        self.assertTrue(combined.complete)
        self.assertEqual(
            Plan13DiagnosticShard.from_data(combined.to_data()), combined,
        )
        wire = diagnostic_row(0).to_data()
        self.assertEqual(tuple(wire), DIAGNOSTIC_ROW_FIELDS)
        wire["distance12_concrete_incidence_count"] = 0
        with self.assertRaises(Plan13RecordError):
            Plan13DiagnosticRow.from_data(wire)
        with self.assertRaises(Plan13RecordError):
            combine_diagnostic_shards((
                first,
                replace(second, support_campaign_rows_sha256=digest("other")),
            ))

    def test_structurally_complete_forgery_needs_measured_full_row_binding(self) -> None:
        leaders = representative_ordinals()[:2]
        rows = (empty_row(0), empty_row(1))
        with patch.object(records, "PLAN13_REPRESENTATIVE_COUNT", 2), patch.object(
            records, "representative_ordinals", return_value=leaders,
        ), patch.object(records, "_transport_coverage_ok",
                        return_value=(True, digest("transport"))):
            shard = Plan13CampaignShard(0, 2, rows)
            coverage = complete_coverage_report(shard)
            self.assertTrue(coverage["structurally_complete"])
            self.assertFalse(coverage["frozen_full_row_binding"])
            self.assertFalse(coverage["complete"])
            with patch.object(
                records, "PLAN13_DOCUMENTED_ROWS_SHA256", shard.rows_sha256,
            ):
                accepted = complete_coverage_report(shard)
            self.assertTrue(accepted["complete"])

    def test_steering_table_keeps_support_and_diagnostic_boundaries(self) -> None:
        derive = Plan13SteeringRecord.derived_decision
        self.assertEqual(derive(False, False, 0, 0, 0, True),
                         "continue_repeated_port_campaign")
        self.assertEqual(derive(True, False, 0, 0, 0, True),
                         "finish_radius12_diagnostic")
        self.assertEqual(derive(True, True, 0, 0, 0, True),
                         "scope_bounded_junction_teacher")
        self.assertEqual(derive(True, False, 2, 0, 1, False),
                         "complete_repeated_port_coefficients")
        self.assertEqual(derive(True, False, 2, 0, 0, True),
                         "scope_support_wall_enlargement")
        self.assertEqual(derive(False, False, 1, 1, 0, False),
                         "classify_rational_repeated_port_hit")


if __name__ == "__main__":
    unittest.main()
