"""Focused Plan-7 Phase-1 matching and concrete-seed quotient controls."""

from __future__ import annotations

from collections import Counter
import hashlib
from itertools import product
from math import prod
import os
import unittest
from unittest.mock import patch

from plan7_records import target_action_digest as plan7_target_action_digest
from u3_branch import search_dictionary_digest
from u3_compiler import compile_columns, seed_pair_index
from u3_live import live_work_unit_from_seed_tuple_record
from u3_symmetry import (
    apply_seed_matching,
    canonical_seed_matching,
    goal_cells,
    symmetry_generators,
    symmetry_group,
)
from u3_phase1 import (
    EXPECTED_CONCRETE_TUPLE_ORBIT_COUNT,
    EXPECTED_MATCHING_MANIFEST_SHA256,
    EXPECTED_MATCHING_ORBIT_COUNT,
    EXPECTED_RAW_CONCRETE_CONFIGURATION_COUNT,
    EXPECTED_REPRESENTATIVE_TUPLE_COUNT,
    RAW_TIGHT_MATCHING_COUNT,
    SeedTupleOrbit,
    U3Phase1Error,
    build_seed_tuple_record,
    canonical_matching_key,
    concrete_seed_tuple_census,
    deterministic_matching_sample,
    deterministic_tuple_sample,
    exhaust_matching_census,
    iter_matching_orbits,
    iter_seed_tuple_orbits,
    matching_burnside_census,
    matching_orbit_record,
    run_stratified_pilot,
    target_action_digest,
)


EXTENDED = os.environ.get("PLAN7_EXTENDED") == "1"


class TightMatchingCensusTests(unittest.TestCase):
    def test_independent_burnside_count(self) -> None:
        census = matching_burnside_census()
        self.assertEqual(len(census.terms), 13)
        self.assertEqual(census.fixed_point_sum, 237_092_832)
        self.assertEqual(census.orbit_count, EXPECTED_MATCHING_ORBIT_COUNT)
        self.assertEqual(census.fixed_point_sum // 1_296,
                         census.orbit_count)
        self.assertEqual(sum(term.action_count for term in census.terms), 1_296)
        identity = next(term for term in census.terms
                        if term.cycle_type == ((1, 27),))
        self.assertEqual(identity.fixed_matchings, RAW_TIGHT_MATCHING_COUNT)

    def test_lazy_prefix_is_canonical_and_replays_stabilizers(self) -> None:
        stream = iter_matching_orbits()
        records = tuple(next(stream) for _ in range(24))
        self.assertEqual(len({record.canonical_key for record in records}), 24)
        first = records[0]
        self.assertEqual(first.canonical_key,
                         ((0, 1), (2, 3), (4, 5), (6, 7)))
        self.assertEqual(first.goal_pairs,
                         ((0, 10), (20, 108), (118, 128), (216, 226)))
        self.assertEqual((first.orbit_size, first.stabilizer_order), (648, 2))
        self.assertEqual(first.pair_seed_multiplicities, (9, 1, 9, 9))
        self.assertEqual(first.action_sha256, target_action_digest())
        self.assertEqual(first.action_sha256, plan7_target_action_digest())
        self.assertEqual(first.to_data()["dictionary_sha256"],
                         search_dictionary_digest())
        group = symmetry_group()
        for record in records:
            with self.subTest(key=record.canonical_key):
                self.assertEqual(record.orbit_size * record.stabilizer_order,
                                 1_296)
                self.assertEqual(canonical_matching_key(record.goal_pairs),
                                 record.canonical_key)
                self.assertTrue(all(
                    canonical_matching_key(
                        apply_seed_matching(generator, record.goal_pairs)
                    ) == record.canonical_key
                    for generator in symmetry_generators()
                ))
                concrete_images = {
                    apply_seed_matching(element, record.goal_pairs)
                    for element in group
                }
                self.assertEqual(len(concrete_images), record.orbit_size)
                self.assertEqual(
                    tuple(index for index, element in enumerate(group)
                          if apply_seed_matching(element, record.goal_pairs)
                          == record.goal_pairs),
                    record.stabilizer_indices,
                )

    def test_exhausted_generator_matches_burnside_and_raw_sum(self) -> None:
        census = exhaust_matching_census()
        self.assertEqual(
            (census.orbit_count, census.raw_matching_count,
             census.burnside_orbit_count),
            (EXPECTED_MATCHING_ORBIT_COUNT, RAW_TIGHT_MATCHING_COUNT,
             EXPECTED_MATCHING_ORBIT_COUNT),
        )
        self.assertEqual(dict(census.stabilizer_histogram), {
            1: 177_083,
            2: 5_308,
            3: 15,
            4: 467,
            6: 10,
            8: 49,
            12: 3,
            16: 6,
            48: 1,
        })
        self.assertEqual(
            sum((1_296 // stabilizer) * count
                for stabilizer, count in census.stabilizer_histogram),
            RAW_TIGHT_MATCHING_COUNT,
        )
        self.assertTrue(census.exhausted)
        self.assertEqual(census.manifest_sha256,
                         EXPECTED_MATCHING_MANIFEST_SHA256)


class ConcreteSeedTupleTests(unittest.TestCase):
    def test_tuple_quotient_uses_only_the_matching_stabilizer(self) -> None:
        matching = next(iter_matching_orbits())
        tuples = tuple(iter_seed_tuple_orbits(matching))
        self.assertEqual(len(tuples), 378)
        self.assertEqual(sum(item.tuple_orbit_size for item in tuples),
                         matching.raw_seed_tuple_count)
        self.assertEqual(Counter(item.tuple_stabilizer_order for item in tuples),
                         Counter({1: 351, 2: 27}))
        for item in tuples:
            self.assertEqual(
                item.tuple_orbit_size * item.tuple_stabilizer_order,
                matching.stabilizer_order,
            )
            self.assertTrue(set(item.tuple_stabilizer_indices)
                            <= set(matching.stabilizer_indices))
            self.assertEqual(item.full_orbit_size,
                             1_296 // item.tuple_stabilizer_order)

        raw_tuples = {
            tuple(sorted(choices))
            for choices in product(*(
                seed_pair_index()[pair] for pair in matching.goal_pairs
            ))
        }
        covered: set[tuple[int, ...]] = set()
        group = symmetry_group()
        for item in tuples:
            images = {
                tuple(sorted(group[index].column_image(seed)
                             for seed in item.seed_indices))
                for index in matching.stabilizer_indices
            }
            self.assertEqual(item.seed_indices, min(images))
            self.assertEqual(len(images), item.tuple_orbit_size)
            self.assertFalse(covered.intersection(images))
            covered.update(images)
        self.assertEqual(covered, raw_tuples)

    def test_enriched_record_binds_saturation_domains_residual_and_rank(self) -> None:
        key = ((0, 1), (2, 3), (4, 5), (6, 9))
        concrete = tuple(
            tuple(sorted((goal_cells()[left], goal_cells()[right])))
            for left, right in key
        )
        matching = matching_orbit_record(concrete)
        self.assertEqual(matching.canonical_key, key)
        tuple_orbit = next(
            item for item in iter_seed_tuple_orbits(matching)
            if item.seed_indices == (3_617, 19_315, 20_664, 49_241)
        )
        record = build_seed_tuple_record(matching, tuple_orbit)
        records = compile_columns()

        residual = 0
        for index in record.seed_indices:
            residual ^= records[index].expansion_mask
        # record.residual is target XOR the selected seed masks.
        self.assertEqual((record.residual ^ residual).bit_count(), 27)
        self.assertEqual(len(record.uncovered_goal_ordinals), 19)
        self.assertEqual(len(record.one_goal_domains), 19)
        self.assertEqual(
            [domain.removed_by_clean_saturation
             for domain in record.one_goal_domains],
            [8, 8, 1, 1, 1, 1, 1, 0, 1, 1, 8, 1, 1, 1, 1, 1, 0, 1, 1],
        )
        self.assertEqual(Counter(dict(record.seed_junk_multiplicities).values()),
                         Counter({1: 18, 2: 1}))
        expected_multiplicities: Counter[int] = Counter()
        for index in record.seed_indices:
            expected_multiplicities.update(records[index].box_cells)
        self.assertEqual(record.cell_multiplicities,
                         tuple(sorted(expected_multiplicities.items())))
        self.assertEqual((len(record.open_seed_cells),
                          len(record.closed_seed_cells)), (18, 1))
        self.assertEqual(record.residual_span_rank, 720)
        self.assertTrue(record.residual_in_active_span)

        def independent_rank(values: list[int]) -> int:
            basis: dict[int, int] = {}
            for supplied in values:
                value = supplied
                while value:
                    pivot = (value & -value).bit_length() - 1
                    if pivot in basis:
                        value ^= basis[pivot]
                    else:
                        basis[pivot] = value
                        break
            return len(basis)

        active_masks = [
            records[index].expansion_mask
            for domain in record.one_goal_domains
            for index in domain.candidate_indices
        ]
        independent_active_rank = independent_rank(active_masks)
        self.assertEqual(record.residual_span_rank, independent_active_rank)
        self.assertEqual(
            record.residual_in_active_span,
            independent_rank(active_masks + [record.residual])
            == independent_active_rank,
        )
        self.assertEqual(record.root_status, "active")
        self.assertEqual(record.work_estimate.proved_completion_lower_bound, 0)
        self.assertEqual(
            record.work_estimate.exact_active_cartesian_size,
            record.work_estimate.proved_completion_upper_bound,
        )
        self.assertEqual(
            record.work_estimate.exact_active_cartesian_size,
            prod(len(domain.candidate_indices)
                 for domain in record.one_goal_domains),
        )
        self.assertEqual(len(record.active_domain_sha256), 64)
        digest = hashlib.sha256(b"u3-plan7-active-one-goal-domains-v1\0")
        digest.update(search_dictionary_digest().encode("ascii"))
        for domain in record.one_goal_domains:
            digest.update(domain.goal_ordinal.to_bytes(1, "little"))
            digest.update(len(domain.candidate_indices).to_bytes(2, "little"))
            for index in domain.candidate_indices:
                digest.update(index.to_bytes(4, "little"))
        self.assertEqual(record.active_domain_sha256, digest.hexdigest())
        self.assertEqual(record.to_data()["dictionary_sha256"],
                         search_dictionary_digest())
        saturated = set(record.closed_seed_cells)
        self.assertTrue(all(
            not saturated.intersection(records[index].junk_cells)
            for domain in record.one_goal_domains
            for index in domain.candidate_indices
        ))

        live = live_work_unit_from_seed_tuple_record(record)
        self.assertTrue(live.full_compiled_domains)
        self.assertTrue(live.canonical_orbit_root)
        self.assertEqual(live.matching_orbit_size, record.matching_orbit_size)
        self.assertEqual(
            live.matching_stabilizer_order
            // live.seed_tuple_stabilizer_order,
            record.tuple_orbit_size,
        )
        self.assertEqual(live.action_digest, record.action_sha256)
        self.assertEqual(
            {domain.goal_cell: domain.candidates
             for domain in live.one_goal_domains},
            {domain.goal_cell: domain.candidate_indices
             for domain in record.one_goal_domains},
        )

    def test_tuple_record_replays_the_exact_parent_matching(self) -> None:
        key = ((0, 1), (2, 3), (4, 5), (6, 9))
        concrete = tuple(
            tuple(sorted((goal_cells()[left], goal_cells()[right])))
            for left, right in key
        )
        matching = matching_orbit_record(concrete)
        self.assertEqual(matching.stabilizer_order, 1)

        # These seeds cover the same eight goals, but realize a different
        # pairing.  Endpoint-union validation alone must not accept them.
        wrong_key = ((0, 2), (1, 3), (4, 5), (6, 9))
        wrong_pairs = tuple(
            tuple(sorted((goal_cells()[left], goal_cells()[right])))
            for left, right in wrong_key
        )
        wrong_seeds = tuple(sorted(seed_pair_index()[pair][0]
                                   for pair in wrong_pairs))
        forged = SeedTupleOrbit(
            matching.canonical_key,
            wrong_seeds,
            matching.orbit_size,
            matching.stabilizer_order,
            1,
            matching.stabilizer_indices,
            target_action_digest(),
        )
        with self.assertRaisesRegex(
            U3Phase1Error, "do not realize the matching's four pairs"
        ):
            build_seed_tuple_record(matching, forged)

    def test_live_adapter_replays_phase1s_hierarchical_canonical_order(self) -> None:
        matching = next(
            record for record in iter_matching_orbits()
            if canonical_seed_matching(record.goal_pairs) != record.goal_pairs
        )
        self.assertEqual(
            matching.canonical_key,
            ((0, 1), (2, 5), (3, 6), (4, 7)),
        )
        tuple_orbit = next(iter_seed_tuple_orbits(matching))
        record = build_seed_tuple_record(matching, tuple_orbit)
        self.assertEqual(record.root_status, "active")

        live = live_work_unit_from_seed_tuple_record(record)
        self.assertTrue(live.canonical_orbit_root)
        self.assertEqual(live.matching, matching.goal_pairs)
        self.assertEqual(live.matching_canonical_key, matching.goal_pairs)
        self.assertEqual(live.seed_tuple_canonical_key, record.seed_indices)
        self.assertEqual(live.action_digest, target_action_digest())

    def test_deterministic_samples_are_explicitly_not_exhaustion(self) -> None:
        left = deterministic_matching_sample(per_stratum=1, max_records=12)
        right = deterministic_matching_sample(per_stratum=1, max_records=12)
        self.assertEqual(left.sample_sha256, right.sample_sha256)
        self.assertEqual(tuple(record.canonical_key for record in left.records),
                         tuple(record.canonical_key for record in right.records))
        self.assertFalse(left.source_exhausted_for_sampling)
        self.assertFalse(left.production_exhaustion)

        matching = left.records[0]
        tuple_left, metadata_left = deterministic_tuple_sample(
            matching, per_stratum=1, max_tuple_orbits=12
        )
        tuple_right, metadata_right = deterministic_tuple_sample(
            matching, per_stratum=1, max_tuple_orbits=12
        )
        self.assertEqual(tuple_left, tuple_right)
        self.assertEqual(metadata_left["sample_sha256"],
                         metadata_right["sample_sha256"])
        self.assertEqual(metadata_left["action_sha256"],
                         plan7_target_action_digest())
        self.assertEqual(metadata_left["dictionary_sha256"],
                         search_dictionary_digest())
        self.assertFalse(metadata_left["source_exhausted_for_sampling"])
        self.assertFalse(metadata_left["production_exhaustion"])

        singleton_matching = next(
            record for record in iter_matching_orbits()
            if record.raw_seed_tuple_count == 1
        )
        singleton_tuples, singleton_metadata = deterministic_tuple_sample(
            singleton_matching, max_tuple_orbits=12
        )
        self.assertEqual(len(singleton_tuples), 1)
        self.assertEqual(singleton_metadata["source_tuple_orbits_seen"], 1)
        self.assertTrue(
            singleton_metadata["source_exhausted_for_sampling"]
        )
        self.assertFalse(singleton_metadata["production_exhaustion"])

        with patch("u3_phase1.iter_matching_orbits",
                   return_value=iter((matching,))):
            exhausted_matching_sample = deterministic_matching_sample(
                max_records=12
            )
        self.assertEqual(exhausted_matching_sample.source_records_seen, 1)
        self.assertTrue(
            exhausted_matching_sample.source_exhausted_for_sampling
        )
        self.assertFalse(exhausted_matching_sample.production_exhaustion)

        pilot = run_stratified_pilot(
            max_matching_records=2,
            max_tuple_orbits_per_matching=2,
        )
        self.assertEqual(pilot["scope"], "deterministic_stratified_pilot")
        self.assertFalse(pilot["production_exhaustion"])
        self.assertEqual(pilot["proof_claim"], "none_measurement_only")
        self.assertGreater(pilot["enriched_tuple_record_count"], 0)
        self.assertIn("decoder_hit_or_empty_rates",
                      pilot["unavailable_in_phase1"])


@unittest.skipUnless(EXTENDED, "set PLAN7_EXTENDED=1 for the global tuple census")
class ExtendedConcreteTupleCensusTests(unittest.TestCase):
    def test_exact_global_tuple_orbit_and_stabilizer_sums(self) -> None:
        census = concrete_seed_tuple_census()
        self.assertEqual(census.matching_orbit_count,
                         EXPECTED_MATCHING_ORBIT_COUNT)
        self.assertEqual(census.tuple_orbit_count,
                         EXPECTED_CONCRETE_TUPLE_ORBIT_COUNT)
        self.assertEqual(census.representative_raw_tuple_count,
                         EXPECTED_REPRESENTATIVE_TUPLE_COUNT)
        self.assertEqual(census.raw_configuration_count,
                         EXPECTED_RAW_CONCRETE_CONFIGURATION_COUNT)
        self.assertEqual(dict(census.tuple_stabilizer_histogram), {
            1: 12_040_745,
            2: 194_016,
            3: 54,
            4: 3_397,
            6: 16,
            8: 138,
            12: 3,
            16: 12,
            48: 1,
        })
        self.assertEqual(
            sum((1_296 // stabilizer) * count
                for stabilizer, count in census.tuple_stabilizer_histogram),
            EXPECTED_RAW_CONCRETE_CONFIGURATION_COUNT,
        )


if __name__ == "__main__":
    unittest.main()
