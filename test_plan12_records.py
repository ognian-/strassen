"""Adversarial tests for the compact Plan-12 persistence boundary."""

from __future__ import annotations

import copy
from dataclasses import replace
import hashlib
import unittest

from plan12_records import (
    DOCUMENTED_PLAN12_CAMPAIGN,
    PLAN12_DISTANCE_BANDS,
    PLAN12_REPRESENTATIVE_COUNT,
    ROOT_ROW_FIELDS,
    Plan12CampaignFrontier,
    Plan12CampaignShard,
    Plan12DocumentedCampaign,
    Plan12Manifest,
    Plan12MinimumWitness,
    Plan12RecordError,
    Plan12ResourceCaps,
    Plan12RootRow,
    Plan12SteeringRecord,
    build_steering_record,
    combine_campaign_shards,
    complete_coverage_report,
    representative_ordinals,
)
from u3_anchor import anchored_roots
from u3_j1m6 import problem_from_root
from u3_j1m7_buffers import root_buffer_catalog


def digest(label: str) -> str:
    return hashlib.sha256(label.encode("utf-8")).hexdigest()


def empty_row(leader_index: int, *, transitions: int = 7) -> Plan12RootRow:
    ordinal = representative_ordinals()[leader_index]
    root = anchored_roots()[ordinal]
    problem = problem_from_root(root)
    catalog = root_buffer_catalog(ordinal)
    return Plan12RootRow(
        ordinal, root.root_sha256, problem.problem_sha256,
        catalog.literal_catalog_sha256, digest(f"census-{ordinal}"),
        digest(f"report-{ordinal}"),
        10, 10, 10, 0, 0, 0, 0, (), (), (0, 0, 0, 0, 0, 0),
        0, 0, (), (), None, None,
        0, 0, 0, 0, 0, 0, 0, 0, True, transitions, 0,
    )


def distance13_row(leader_index: int) -> Plan12RootRow:
    ordinal = representative_ordinals()[leader_index]
    root = anchored_roots()[ordinal]
    problem = problem_from_root(root)
    catalog = root_buffer_catalog(ordinal)
    rho = sum(1 << cell for cell in range(12))
    buffer = (1 << 0) | (1 << 12) | (1 << 13)
    witness = Plan12MinimumWitness(
        3, tuple(range(6)), tuple(range(100, 106)), rho,
        106, 10, buffer, 13, digest(f"witness-{ordinal}"),
    )
    return Plan12RootRow(
        ordinal, root.root_sha256, problem.problem_sha256,
        catalog.literal_catalog_sha256, digest(f"census-{ordinal}"),
        digest(f"report-{ordinal}"),
        10, 10, 9, 1, 1, 1, 1, ((12, 1),), ((12, 0, 1),),
        (0, 0, 0, 0, 0, 0), 0, 0,
        ((13, 1, 1),), ((12, 3, 1, 13, 1, 1),), 13, witness,
        0, 0, 0, 0, 0, 0, 0, 0, True, 20, 2,
    )


class Plan12RecordTests(unittest.TestCase):
    def test_documented_complete_campaign_sidecar_is_strict_and_sharp(self):
        documented = DOCUMENTED_PLAN12_CAMPAIGN
        self.assertEqual(
            Plan12DocumentedCampaign.from_data(documented.to_data()),
            documented,
        )
        self.assertEqual(documented.global_precursor_exact_minimum, 13)
        self.assertEqual(
            documented.threshold18_minimum_histogram,
            ((None, 3), (13, 630), (17, 20)),
        )
        self.assertEqual(dict(documented.aggregates)[
            "radius11_concrete_incidence_count"
        ], 0)
        forged = copy.deepcopy(documented.to_data())
        forged["aggregates"]["radius11_concrete_incidence_count"] = 1
        with self.assertRaises(Plan12RecordError):
            Plan12DocumentedCampaign.from_data(forged)

    def test_manifest_and_caps_strict_roundtrip_and_formula_binding(self) -> None:
        caps = Plan12ResourceCaps()
        self.assertEqual(Plan12ResourceCaps.from_data(caps.to_data()), caps)
        manifest = Plan12Manifest(caps)
        wire = manifest.to_data()
        self.assertEqual(Plan12Manifest.from_data(wire), manifest)
        self.assertEqual(wire["precursor_radius"], 11)
        self.assertIn("ceil", wire["overlap_rule"])
        for field, value in (
            ("precursor_radius", 13),
            ("residual_threshold", 20),
            ("family", "all-h8"),
            ("repeated_port_status", "active"),
            ("two_sided_rule", "one-sided"),
        ):
            forged = copy.deepcopy(wire)
            forged[field] = value
            with self.assertRaises(Plan12RecordError, msg=field):
                Plan12Manifest.from_data(forged)
        extra = copy.deepcopy(wire)
        extra["authority"] = "digest"
        with self.assertRaises(Plan12RecordError):
            Plan12Manifest.from_data(extra)
        bad_caps = caps.to_data()
        bad_caps["maximum_index_queries"] = True
        with self.assertRaises(Plan12RecordError):
            Plan12ResourceCaps.from_data(bad_caps)

    def test_root_row_codec_binds_all_histogram_projections(self) -> None:
        row = distance13_row(0)
        self.assertEqual(Plan12RootRow.from_data(row.to_data()), row)
        self.assertTrue(row.precursor_empty)
        self.assertEqual(row.threshold18_minimum_distance, 13)

        positions = {field: index for index, field in enumerate(ROOT_ROW_FIELDS)}
        mutations = {
            "problem_sha256": digest("foreign-problem"),
            "catalog_sha256": digest("foreign-catalog"),
            "source_bucket_count": 0,
            "radius11_enumerator": [0, 0, 0, 0, 0, 1],
            "radius11_shadow_buffer_incidence_count": 1,
            "distance_histogram": [[15, 1, 1]],
            "overlap_histogram": [[12, 3, 1, 15, 1, 1]],
            "threshold18_minimum_distance": 15,
            "index_query_count": 1,
        }
        for field, replacement in mutations.items():
            wire = copy.deepcopy(row.to_data())
            wire[positions[field]] = replacement
            with self.assertRaises(Plan12RecordError, msg=field):
                Plan12RootRow.from_data(wire)

        malformed_witness = row.minimum_witness.to_data()  # type: ignore[union-attr]
        malformed_witness[1] = [0, 1, 2, 3, 4, "5"]
        with self.assertRaises(Plan12RecordError):
            Plan12MinimumWitness.from_data(malformed_witness)
        malformed_row = row.to_data()
        malformed_row[positions["distance_histogram"]] = 7
        with self.assertRaises(Plan12RecordError):
            Plan12RootRow.from_data(malformed_row)

    def test_radius_enumerator_uses_concrete_not_shadow_multiplicity(self) -> None:
        ordinal = representative_ordinals()[0]
        root = anchored_roots()[ordinal]
        problem = problem_from_root(root)
        catalog = root_buffer_catalog(ordinal)
        rho = sum(1 << cell for cell in range(12))
        buffer = (1 << 0) | (1 << 1) | (1 << 20)
        witness = Plan12MinimumWitness(
            0, tuple(range(6)), tuple(range(100, 106)), rho,
            106, 10, buffer, 11, digest("distance-11"),
        )
        row = Plan12RootRow(
            ordinal, root.root_sha256, problem.problem_sha256,
            catalog.literal_catalog_sha256, digest("z"),
            digest("r"), 4, 4, 2, 2, 2, 1, 1,
            ((12, 2),), ((12, 0, 2),), (0, 0, 0, 0, 0, 2),
            1, 2, ((11, 1, 2),), ((12, 3, 2, 11, 1, 2),),
            11, witness, 0, 0, 0, 0, 0, 0, 0, 0, True, 8, 2,
        )
        self.assertEqual(sum(row.radius11_enumerator), 2)
        self.assertEqual(row.radius11_shadow_buffer_incidence_count, 1)
        forged = row.to_data()
        forged[ROOT_ROW_FIELDS.index("radius11_enumerator")] = [0] * 6
        with self.assertRaises(Plan12RecordError):
            Plan12RootRow.from_data(forged)

    def test_shard_frontier_codec_gap_caps_and_adjacent_combine(self) -> None:
        caps = Plan12ResourceCaps()
        first = Plan12CampaignShard(0, 2, (empty_row(0),), caps)
        self.assertFalse(first.complete)
        frontier = first.frontier
        self.assertIsNotNone(frontier)
        wire = frontier.to_data()  # type: ignore[union-attr]
        self.assertEqual(Plan12CampaignFrontier.from_data(wire), frontier)
        forged_frontier = copy.deepcopy(wire)
        forged_frontier["next_leader_index"] += 1
        with self.assertRaises(Plan12RecordError):
            Plan12CampaignFrontier.from_data(forged_frontier)

        encoded = first.to_data()
        self.assertEqual(Plan12CampaignShard.from_data(encoded), first)
        forged = copy.deepcopy(encoded)
        forged["rows"][0][ROOT_ROW_FIELDS.index("root_ordinal")] = (
            representative_ordinals()[1]
        )
        with self.assertRaises(Plan12RecordError):
            Plan12CampaignShard.from_data(forged)
        malformed = copy.deepcopy(encoded)
        malformed["rows"] = 3
        with self.assertRaises(Plan12RecordError):
            Plan12CampaignShard.from_data(malformed)

        left = Plan12CampaignShard(0, 1, (empty_row(0),), caps)
        right = Plan12CampaignShard(1, 2, (empty_row(1),), caps)
        combined = combine_campaign_shards((left, right))
        self.assertTrue(combined.complete)
        self.assertEqual(tuple(row.root_ordinal for row in combined.rows),
                         representative_ordinals()[:2])
        with self.assertRaises(Plan12RecordError):
            combine_campaign_shards((left, Plan12CampaignShard(
                2, 3, (empty_row(2),), caps,
            )))
        tighter = replace(caps, maximum_core_transitions=1)
        with self.assertRaises(Plan12RecordError):
            Plan12CampaignShard(0, 1, (empty_row(0),), tighter)

    def test_coverage_stays_false_for_any_proper_leader_prefix(self) -> None:
        shard = Plan12CampaignShard(0, 2, (empty_row(0), empty_row(1)))
        report = complete_coverage_report(shard)
        self.assertFalse(report["complete"])
        self.assertEqual(report["covered_raw_root_count"], 0)
        self.assertEqual(PLAN12_REPRESENTATIVE_COUNT, 653)

    def test_forged_full_length_rows_cannot_authorize_terminal_coverage(self):
        # Every row has a live root/problem/catalog identity and the interval
        # is structurally complete, but its invented census/report ledgers do
        # not equal the measured full rerun.
        shard = Plan12CampaignShard(
            0, PLAN12_REPRESENTATIVE_COUNT,
            tuple(empty_row(index)
                  for index in range(PLAN12_REPRESENTATIVE_COUNT)),
        )
        self.assertNotEqual(shard.rows_sha256,
                            DOCUMENTED_PLAN12_CAMPAIGN.rows_sha256)
        coverage = complete_coverage_report(shard)
        steering = build_steering_record(Plan12Manifest(), shard)
        self.assertFalse(coverage["complete"])
        self.assertEqual(coverage["covered_raw_root_count"], 0)
        self.assertEqual(steering.decision, "continue_precursor_campaign")

    def test_steering_is_single_derived_and_configuration_bound(self) -> None:
        caps = Plan12ResourceCaps()
        shard = Plan12CampaignShard(0, 1, (distance13_row(0),), caps)
        status = build_steering_record(Plan12Manifest(caps), shard)
        self.assertEqual(status.decision, "continue_precursor_campaign")
        wire = status.to_data()
        self.assertEqual(Plan12SteeringRecord.from_data(wire), status)
        for field, value in (
            ("decision_count", 2),
            ("decision", "plan13_repeated_port_h8"),
            ("repeated_port_h8_started", True),
        ):
            forged = copy.deepcopy(wire)
            forged[field] = value
            with self.assertRaises(Plan12RecordError, msg=field):
                Plan12SteeringRecord.from_data(forged)
        foreign_caps = replace(caps, maximum_index_queries=99)
        with self.assertRaises(Plan12RecordError):
            build_steering_record(Plan12Manifest(foreign_caps), shard)


if __name__ == "__main__":
    unittest.main()
