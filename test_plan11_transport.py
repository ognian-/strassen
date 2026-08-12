from dataclasses import replace
import unittest

from u3_anchor import anchored_roots
from u3_j1m6 import core_at, problem_from_root, transversal_count
from u3_j1m7_buffers import root_buffer_catalog
from u3_plan10_transport import RootTransport
from u3_plan11_core import Plan11CoreBucket, aggregate_six_port_cores
from u3_plan11_transport import (
    BufferTermState,
    EXPECTED_ORBIT_COUNT,
    EXPECTED_ORBIT_SIZE_HISTOGRAM,
    Plan11TransportError,
    anchor_root_transports,
    decorated_state_from_columns,
    plan11_transport_report,
    transport_complete_root_counts,
    transport_core_bucket,
    transport_decorated_state,
    verify_plan11_root_transport,
)
from u3_symmetry import U3Symmetry, apply_word


def _bucket_from_core(core) -> Plan11CoreBucket:
    profiles = tuple(choice.profile for choice in core.choices)
    return Plan11CoreBucket(
        core.problem_sha256,
        core.root_ordinal,
        tuple(sorted(core.goals)),
        core.rho_mask,
        core.rho_mask.bit_count(),
        core.nu_222,
        profiles,
        1,
        core.ordinal,
        core.columns,
        core.goals,
        core.core_sha256,
    )


class Plan11DecoratedTransportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.transports = anchor_root_transports()
        cls.arrow = cls.transports[1_530]
        cls.source_problem = problem_from_root(anchored_roots()[0])
        cls.target_problem = problem_from_root(anchored_roots()[1_530])

        # This is the first root-0 weight-12 Plan-10/11 low-profile core.
        # Its public ordinal unranking is fast and avoids hiding a checked-in
        # aggregate fixture behind a digest.
        cls.source_core = core_at(cls.source_problem, 3_537)
        if cls.source_core.rho_mask.bit_count() != 12:
            raise AssertionError("root-0 transport control ordinal changed")
        cls.source_bucket = _bucket_from_core(cls.source_core)
        cls.mapped_bucket = transport_core_bucket(
            cls.arrow,
            cls.source_bucket,
            source_interval=(0, transversal_count(cls.source_problem)),
        )

        used = set(cls.source_core.goals)
        buffers = []
        for domain in root_buffer_catalog(0).domains:
            if domain.goal not in used and domain.buffers:
                buffers.append(domain.buffers[0])
                if len(buffers) == 2:
                    break
        occupied = used | {buffer.goal for buffer in buffers}
        flexible = tuple(
            domain.zero_option.column
            for domain in cls.source_problem.flexible_domains
            if domain.goal not in occupied
        )
        cls.state = decorated_state_from_columns(
            0,
            cls.source_core.columns,
            tuple(buffer.column for buffer in buffers),
            flexible,
            core_multiplicity=3,
            pair_multiplicity=5,
            flexible_multiplicity=7,
        )
        cls.mapped_state = transport_decorated_state(cls.arrow, cls.state)

    def test_shallow_cover_and_transport_authority_boundary(self) -> None:
        report = plan11_transport_report()
        self.assertEqual(len(self.transports), 7_633)
        self.assertEqual(report["root_count"], 7_633)
        self.assertEqual(report["orbit_count"], EXPECTED_ORBIT_COUNT)
        self.assertEqual(
            report["orbit_size_histogram"], EXPECTED_ORBIT_SIZE_HISTOGRAM
        )
        self.assertTrue(report["complete_core_buckets_transportable"])
        self.assertTrue(report["complete_decorated_states_transportable"])
        self.assertTrue(
            report["individual_core_witnesses_transportable_by_reranking"]
        )
        self.assertFalse(report["partial_core_intervals_transportable"])
        self.assertFalse(
            report["canonical_core_ordinals_transportable_without_reranking"]
        )
        self.assertFalse(report["execution_counters_transportable"])

    def test_root_zero_has_nontrivial_literal_arrows(self) -> None:
        targets = tuple(
            row.target_ordinal
            for row in self.transports
            if row.representative_ordinal == 0
        )
        self.assertEqual(targets, (0, 1_530, 3_014, 4_468, 5_405, 5_691))
        self.assertNotEqual(self.arrow.symmetry, U3Symmetry.identity())
        self.assertTrue(verify_plan11_root_transport(self.arrow, deep=True))

    def test_bucket_maps_roles_profiles_masks_and_literal_witness(self) -> None:
        mapped = self.mapped_bucket
        source = self.source_bucket
        cells = self.arrow.symmetry.cell_permutation()
        self.assertEqual(mapped.source_root_ordinal, 0)
        self.assertEqual(mapped.target_root_ordinal, 1_530)
        self.assertEqual(
            mapped.used_goals,
            tuple(sorted(cells[goal] for goal in source.used_goals)),
        )
        self.assertEqual(mapped.residual_weight, source.residual_weight)
        self.assertEqual(mapped.nu_c, source.nu_c)
        self.assertEqual(mapped.multiplicity, source.multiplicity)
        replay = mapped.replay_witness()
        self.assertEqual(replay.ordinal, mapped.mapped_witness_ordinal)
        self.assertEqual(replay.columns, mapped.mapped_witness_columns)
        self.assertEqual(replay.goals, mapped.mapped_witness_goals)
        self.assertNotEqual(
            mapped.mapped_witness_ordinal,
            source.first_ordinal,
            "the control should expose why ordinals require target reranking",
        )

        # A singleton target interval independently reaches the mapped literal
        # through the existing canonical traversal and produces the same
        # decorated bucket.  This source bucket has exact multiplicity one.
        target = aggregate_six_port_cores(
            self.target_problem,
            start=mapped.mapped_witness_ordinal,
            stop=mapped.mapped_witness_ordinal + 1,
            use_permanent_prune=False,
        )
        self.assertEqual(target.retained_core_count, 1)
        self.assertEqual(len(target.buckets), 1)
        self.assertTrue(mapped.matches_complete_bucket(target.buckets[0]))

    def test_complete_decorated_state_roundtrips_every_factor(self) -> None:
        state = self.state
        mapped = self.mapped_state
        self.assertEqual((len(state.U), len(state.V), len(state.W)), (6, 2, 5))
        self.assertEqual(set(state.U + state.V + state.W),
                         set(self.source_problem.unmatched_goals))
        self.assertEqual(len(state.word), 23)
        self.assertEqual(state.word, tuple(sorted(state.word)))
        self.assertEqual(mapped.word, apply_word(self.arrow.symmetry, state.word))
        self.assertEqual(mapped.concrete_multiplicity, 3 * 5 * 7)
        self.assertEqual(mapped.concrete_multiplicity,
                         state.concrete_multiplicity)
        self.assertEqual(mapped.support_balanced, state.support_balanced)
        self.assertEqual(tuple(item.goal for item in mapped.buffers), mapped.V)
        self.assertTrue(all(
            item.column in item.preimage_columns for item in mapped.buffers
        ))

        reverse = RootTransport(
            1_530,
            0,
            self.arrow.symmetry.inverse(),
        )
        self.assertEqual(transport_decorated_state(reverse, mapped), state)

    def test_mutations_and_foreign_roots_are_rejected(self) -> None:
        with self.assertRaises(Plan11TransportError):
            transport_core_bucket(
                self.arrow,
                replace(self.source_bucket, root_ordinal=1),
                source_interval=(0, transversal_count(self.source_problem)),
            )
        with self.assertRaises(Plan11TransportError):
            transport_core_bucket(
                self.arrow,
                self.source_bucket,
                source_interval=(0, self.source_bucket.first_ordinal + 1),
            )
        with self.assertRaises(Plan11TransportError):
            replace(self.state, q_mask=self.state.q_mask ^ 1)

        first = self.state.buffers[0]
        corrupted = replace(
            first,
            preimage_columns=tuple(sorted(first.preimage_columns + (90_000,))),
        )
        with self.assertRaises(Plan11TransportError):
            replace(self.state, buffers=(corrupted, self.state.buffers[1]))

        reverse = RootTransport(1_530, 0, self.arrow.symmetry.inverse())
        with self.assertRaises(Plan11TransportError):
            transport_decorated_state(reverse, self.state)

    def test_only_complete_mathematical_counts_transport(self) -> None:
        total = transversal_count(self.source_problem)
        result = transport_complete_root_counts(
            self.arrow,
            (("bucket_count", 4_784), ("retained_core_count", 4_784)),
            source_interval=(0, total),
            total_core_count=total,
        )
        self.assertEqual(result.source_root_ordinal, 0)
        self.assertEqual(result.target_root_ordinal, 1_530)
        self.assertEqual(result.total_core_count,
                         transversal_count(self.target_problem))
        with self.assertRaises(Plan11TransportError):
            transport_complete_root_counts(
                self.arrow,
                (("retained_core_count", 1),),
                source_interval=(0, total - 1),
                total_core_count=total,
            )
        with self.assertRaises(Plan11TransportError):
            transport_complete_root_counts(
                self.arrow,
                (("retained_core_count", 4_784),),
                source_interval=(0, total),
                total_core_count=total,
                execution_counters={"transitions": 12_345},
            )

    def test_buffer_term_mutations_are_locally_typed(self) -> None:
        first = self.state.buffers[0]
        with self.assertRaises(Plan11TransportError):
            BufferTermState(
                first.goal,
                first.column,
                first.profile,
                first.junk_mask,
                (),
            )


if __name__ == "__main__":
    unittest.main()
