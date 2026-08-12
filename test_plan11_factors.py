from __future__ import annotations

from dataclasses import replace
import unittest

from u3_anchor import anchored_roots
from u3_j1m6 import FlexibleDomain, FlexibleOption, problem_from_root
from u3_j1m7_buffers import root_buffer_catalog
from u3_margin_core import CURVATURE
from u3_j1m8_factors import (
    BufferPairKey,
    EXPECTED_ROOT0_PAIR_FACTOR_SHA256,
    J1M8FactorError,
    PLAN11_FLEXIBLE_AUGMENTATION,
    buffer_pair_factor,
    buffer_pair_factor_from_domains,
    direct_buffer_pair_buckets,
    direct_buffer_pair_query,
    direct_flexible_buckets,
    direct_flexible_query,
    five_flexible_factor,
    five_flexible_factor_from_domains,
    profile_multiset,
    query_pair_flexible_demand,
)


def _bits(cells: tuple[int, ...]) -> int:
    output = 0
    for cell in cells:
        output |= 1 << cell
    return output


class BufferPairFactorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.catalog = root_buffer_catalog(0)
        cls.goals = cls.catalog.unmatched_goals[:2]
        cls.factor = buffer_pair_factor(cls.catalog, cls.goals)

    def test_root0_pair_factor_digest_augmentation_and_cache(self) -> None:
        factor = self.factor
        self.assertEqual(factor.pair_count, 492 * 492)
        self.assertEqual(sum(count for _, count in factor.profile_augmentation),
                         factor.pair_count)
        self.assertEqual(factor.pair_only_sha256,
                         EXPECTED_ROOT0_PAIR_FACTOR_SHA256)
        self.assertNotEqual(factor.pair_only_sha256,
                            factor.source_catalog_sha256)
        self.assertIs(buffer_pair_factor(0, self.goals),
                      buffer_pair_factor(0, self.goals))

    def test_root0_demanded_xor_matches_direct_cartesian_scan(self) -> None:
        first = self.factor.left_buffers[0]
        second = self.factor.right_buffers[0]
        demanded = first.junk_mask ^ second.junk_mask
        indexed = self.factor.query(demanded)
        direct = direct_buffer_pair_query(
            self.factor, demanded, max_pair_checks=self.factor.pair_count,
        )
        self.assertEqual(indexed, direct)
        self.assertGreater(sum(bucket.multiplicity for bucket in indexed), 0)
        for bucket in indexed:
            concrete = tuple(self.factor.iter_concrete_pairs(
                bucket.key, max_pairs=bucket.multiplicity,
            ))
            self.assertEqual(len(concrete), bucket.multiplicity)
            self.assertEqual(concrete[0], bucket.first_pair)

    def _synthetic_factor(self):
        left_source = self.catalog.domains[0].buffers[:2]
        right_source = self.catalog.domains[1].buffers[:2]
        excluded = set(self.catalog.boundary_cells) | set(self.goals)
        cells = tuple(cell for cell in range(729) if cell not in excluded)
        mask_a = tuple(cells[:3])
        mask_b = (cells[1], cells[2], cells[3])
        mask_c = tuple(cells[4:7])

        def remask(item, junk_cells):
            mask = _bits(junk_cells)
            return replace(
                item,
                profile="122",
                expansion_mask=(1 << item.goal) ^ mask,
                junk_mask=mask,
                junk_cells=tuple(sorted(junk_cells)),
                mask_size=3,
                preimage_columns=(item.column,),
                curvature=CURVATURE["122"],
                is_222=False,
            )

        left = (remask(left_source[0], mask_a),
                remask(left_source[1], mask_c))
        right = (remask(right_source[0], mask_a),
                 remask(right_source[1], mask_b))
        return buffer_pair_factor_from_domains(left, right)

    def test_synthetic_equal_overlap_and_cancelling_masks(self) -> None:
        factor = self._synthetic_factor()
        buckets = direct_buffer_pair_buckets(
            factor, max_pair_checks=factor.pair_count,
        )
        self.assertEqual(sum(bucket.multiplicity for bucket in buckets), 4)

        cancelling = factor.query(0)
        self.assertEqual(len(cancelling), 1)
        self.assertEqual(cancelling[0].multiplicity, 1)
        self.assertEqual(cancelling[0].mutual_overlap, 3)
        self.assertEqual(cancelling[0].first_pair[0].junk_mask,
                         cancelling[0].first_pair[1].junk_mask)

        overlap_xor = (factor.left_buffers[0].junk_mask
                       ^ factor.right_buffers[1].junk_mask)
        overlapping = factor.query(overlap_xor)
        self.assertTrue(overlapping)
        self.assertTrue(any(bucket.mutual_overlap == 2
                            for bucket in overlapping))

        for bucket in buckets:
            self.assertIn(bucket, factor.query(
                bucket.key.xor_mask,
                nu_222=bucket.key.nu_222,
                profiles=bucket.key.profiles,
            ))

    def test_pair_mutation_and_bound_guards(self) -> None:
        first = self.factor.left_buffers[0]
        second = self.factor.right_buffers[0]
        bucket = self.factor.query(first.junk_mask ^ second.junk_mask)[0]
        with self.assertRaises(J1M8FactorError):
            replace(bucket, mutual_overlap=bucket.mutual_overlap + 1)
        with self.assertRaises(J1M8FactorError):
            BufferPairKey(self.goals, 0, 2, profile_multiset(("122", "212")))
        with self.assertRaises(J1M8FactorError):
            replace(self.factor, pair_only_sha256="0" * 64)
        with self.assertRaises(J1M8FactorError):
            direct_buffer_pair_query(
                self.factor, 0, max_pair_checks=self.factor.pair_count - 1,
            )
        with self.assertRaises(J1M8FactorError):
            buffer_pair_factor_from_domains(
                self.factor.left_buffers, self.factor.left_buffers,
            )


class FiveFlexibleFactorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.problem = problem_from_root(anchored_roots()[0])
        cls.goals = cls.problem.unmatched_goals[2:7]
        cls.factor = five_flexible_factor(cls.problem, cls.goals)

    def test_root0_full_augmentation_and_exact_queries(self) -> None:
        factor = self.factor
        self.assertTrue(factor.is_plan11_full_factor)
        self.assertEqual(factor.augmentation, PLAN11_FLEXIBLE_AUGMENTATION)
        self.assertEqual(factor.plan11_augmentation, 25**5)

        demands = [0]
        first_bit = next(option.junk_mask
                         for option in factor.domains[0].options
                         if option.junk_mask)
        second_bit = next(option.junk_mask
                          for option in factor.domains[1].options
                          if option.junk_mask != first_bit
                          and option.junk_mask)
        demands.extend((first_bit, first_bit ^ second_bit))
        for syndrome in demands:
            primary = factor.query(syndrome)
            direct = direct_flexible_query(
                factor, syndrome, max_transitions=100_000,
            )
            self.assertEqual(primary, direct)
            self.assertIs(primary, factor.query(syndrome))

        self.assertEqual(factor.even_demands.allowed_weights, (0, 2, 4))
        self.assertEqual(factor.even_demands.query(0), factor.query(0))
        with self.assertRaises(J1M8FactorError):
            factor.even_demands.query(first_bit)
        with self.assertRaises(J1M8FactorError):
            factor.even_demands.query(sum(1 << index for index in range(6)))

    def test_synthetic_full_materialization_and_cancellation(self) -> None:
        domains = []
        labels = (20, 20, 21, 22, 23)
        for index, label in enumerate(labels):
            base = 10_000 + 2 * index
            domains.append(FlexibleDomain(
                100 + index,
                (FlexibleOption(base, 0),
                 FlexibleOption(base + 1, 1 << label)),
            ))
        factor = five_flexible_factor_from_domains(domains)
        buckets = direct_flexible_buckets(factor, max_choices=32)
        self.assertEqual(factor.augmentation, 32)
        self.assertEqual(sum(bucket.solution_count for bucket in buckets), 32)
        zero = factor.query(0)
        self.assertIsNotNone(zero)
        self.assertEqual(zero.solution_count, 2)  # type: ignore[union-attr]
        for bucket in buckets:
            self.assertEqual(factor.query(bucket.syndrome), bucket)
        with self.assertRaises(J1M8FactorError):
            _ = factor.plan11_augmentation
        with self.assertRaises(J1M8FactorError):
            direct_flexible_buckets(factor, max_choices=31)

    def test_flexible_mutation_and_foreign_goal_guards(self) -> None:
        with self.assertRaises(J1M8FactorError):
            replace(self.factor, factor_sha256="f" * 64)
        repeated = self.factor.domains[:-1] + (self.factor.domains[0],)
        with self.assertRaises(J1M8FactorError):
            five_flexible_factor_from_domains(repeated)
        with self.assertRaises(J1M8FactorError):
            self.factor.query(-1)
        with self.assertRaises(J1M8FactorError):
            direct_flexible_query(self.factor, 0, max_transitions=1)

    def test_pair_flexible_convolution_interface(self) -> None:
        catalog = root_buffer_catalog(0)
        pair = buffer_pair_factor(catalog, catalog.unmatched_goals[:2])
        left, right = pair.left_buffers[0], pair.right_buffers[0]
        pair_xor = left.junk_mask ^ right.junk_mask
        demand = query_pair_flexible_demand(
            pair, self.factor, pair_xor, pair_xor,
        )
        self.assertEqual(demand.flexible_syndrome, 0)
        self.assertEqual(
            demand.decorated_multiplicity,
            sum(bucket.multiplicity for bucket in demand.pair_buckets)
            * self.factor.query(0).solution_count,  # type: ignore[union-attr]
        )
        overlapping_goals = five_flexible_factor(
            self.problem, self.problem.unmatched_goals[:5],
        )
        with self.assertRaises(J1M8FactorError):
            query_pair_flexible_demand(pair, overlapping_goals, 0, 0)


if __name__ == "__main__":
    unittest.main()
