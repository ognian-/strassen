import copy
import hashlib
import json
import unittest
from dataclasses import replace

from plan10_records import (
    ATOMIC_CORE_SEMANTICS,
    PLAN10_RESIDUAL_THRESHOLD,
    Plan10Attrition,
    Plan10Manifest,
    Plan10RecordError,
    Plan10SteeringRecord,
    Plan10SupportFrontier,
    Plan10SupportResult,
    Plan10SupportWitness,
    Plan10WorkUnit,
    combine_plan10_support_results,
    verify_plan10_combination,
    verify_plan10_result_association,
)


def digest(label: str) -> str:
    return hashlib.sha256(label.encode("ascii")).hexdigest()


class Plan10RecordTests(unittest.TestCase):
    def setUp(self):
        self.manifest = Plan10Manifest(
            inherited_plan9_manifest_id=digest("plan9-manifest"),
            inherited_plan9_campaign_sha256=digest("plan9-complete-campaign"),
            buffer_catalog_sha256=digest("all-root-buffer-catalog"),
            six_core_ordering_sha256=digest("six-core-ordering"),
            solver_configuration_sha256=digest("threshold-12-config"),
        )
        self.work = Plan10WorkUnit(
            manifest_id=self.manifest.manifest_id,
            root_ordinal=17,
            root_sha256=digest("root-17"),
            problem_sha256=digest("problem-17"),
            buffer_catalog_sha256=digest("root-17-buffer-catalog"),
            ordering_sha256=self.manifest.six_core_ordering_sha256,
            configuration_sha256=self.manifest.solver_configuration_sha256,
            interval_start=10,
            interval_stop=20,
            maximum_core_commits=10,
            maximum_buffer_tests=100_000,
            maximum_transitions=500_000,
            maximum_states=20_000,
            maximum_seconds=120,
        )
        self.witness = self.make_witness()
        self.terminal_attrition = Plan10Attrition(
            completed_core_count=10,
            pruned_core_count=4,
            visited_leaf_count=6,
            near_core_count=2,
            buffer_tests=8,
            overlap_qualified_pairs=1,
            buffered_residual_weight_1=0,
            buffered_residual_weight_3=0,
            buffered_residual_weight_5=1,
            flexible_capacity_survivors=1,
            flexible_support_cores=1,
            concrete_support_words=2,
            target_replay_count=1,
            transitions=90,
            peak_states=12,
        )
        self.completed = Plan10SupportResult(
            work_unit=self.work,
            completed=True,
            completed_segment_sha256=digest("complete-10-20"),
            attrition=self.terminal_attrition,
            exact_support_count=2,
            witnesses=(self.witness,),
            frontier=None,
        )

    def make_witness(self, *, root=17, core=12):
        residual = (1 << 8) - 1
        buffer = (1 << 3) - 1
        target = sum(1 << cell for cell in range(0, 729, 27))
        return Plan10SupportWitness(
            root_ordinal=root,
            core_ordinal=core,
            fixed_columns=tuple(range(10)),
            port_columns=tuple(range(10, 16)),
            port_goals=tuple(range(100, 106)),
            buffer_column=16,
            buffer_goal=106,
            flexible_columns=tuple(range(17, 23)),
            flexible_goals=tuple(range(107, 113)),
            word=tuple(range(23)),
            six_core_residual_mask=residual,
            buffer_mask=buffer,
            buffered_residual_mask=residual ^ buffer,
            target_mask=target,
            replayed_target_mask=target,
        )

    @staticmethod
    def roundtrip(record, decoder):
        wire = json.loads(json.dumps(record.to_data(), sort_keys=True))
        decoded = decoder(wire)
        assert decoded == record
        assert decoded.to_data() == record.to_data()
        return wire

    def test_manifest_strict_roundtrip_binds_plan9_buffers_order_and_config(self):
        wire = self.roundtrip(self.manifest, Plan10Manifest.from_data)

        for field in (
            "inherited_plan9_manifest_id",
            "inherited_plan9_campaign_sha256",
            "buffer_catalog_sha256",
            "six_core_ordering_sha256",
            "solver_configuration_sha256",
        ):
            forged = copy.deepcopy(wire)
            forged[field] = digest(f"changed-{field}")
            with self.assertRaises(Plan10RecordError):
                Plan10Manifest.from_data(forged)

        structural = copy.deepcopy(wire)
        structural.pop("manifest_id")
        structural["residual_threshold"] = 14
        with self.assertRaises(Plan10RecordError):
            Plan10Manifest.from_data(structural)

        extra = copy.deepcopy(wire)
        extra["authority"] = "unneeded"
        with self.assertRaises(Plan10RecordError):
            Plan10Manifest.from_data(extra)

    def test_work_unit_is_threshold_12_half_open_and_resource_frozen(self):
        wire = self.roundtrip(self.work, Plan10WorkUnit.from_data)

        for mutation in (
            lambda row: row.__setitem__("residual_threshold", 7),
            lambda row: row.__setitem__("atomic_core_semantics", "partial commits allowed"),
            lambda row: row.__setitem__("interval", [20, 20]),
            lambda row: row["caps"].__setitem__("maximum_core_commits", 0),
            lambda row: row["caps"].__setitem__("maximum_seconds", 0),
        ):
            forged = copy.deepcopy(wire)
            forged.pop("work_unit_id")
            mutation(forged)
            with self.assertRaises(Plan10RecordError):
                Plan10WorkUnit.from_data(forged)

        forged = copy.deepcopy(wire)
        forged["buffer_catalog_sha256"] = digest("another-root-buffer-catalog")
        with self.assertRaises(Plan10RecordError):
            Plan10WorkUnit.from_data(forged)

        forged = copy.deepcopy(wire)
        forged.pop("work_unit_id")
        forged["schema_version"] = True
        with self.assertRaises(Plan10RecordError):
            Plan10WorkUnit.from_data(forged)

    def test_literal_attrition_partition_and_count_guards(self):
        self.roundtrip(self.terminal_attrition, Plan10Attrition.from_data)

        # Combining sequential shards adds populations but retains a real
        # peak-state maximum rather than summing simultaneous memory use.
        doubled = self.terminal_attrition + self.terminal_attrition
        self.assertEqual(doubled.completed_core_count, 20)
        self.assertEqual(doubled.concrete_support_words, 4)
        self.assertEqual(doubled.peak_states, 12)

        base = self.terminal_attrition.to_data()
        mutations = (
            ("visited_leaf_count", 5),
            ("near_core_count", 7),
            ("overlap_qualified_pairs", 9),
            ("buffered_residual_weight_3", 1),
            ("flexible_capacity_survivors", 2),
            ("flexible_support_cores", 3),
            ("target_replay_count", 0),
        )
        for field, value in mutations:
            forged = copy.deepcopy(base)
            forged[field] = value
            with self.assertRaises(Plan10RecordError, msg=field):
                Plan10Attrition.from_data(forged)

        extra = copy.deepcopy(base)
        extra["witness_authority"] = digest("irrelevant")
        with self.assertRaises(Plan10RecordError):
            Plan10Attrition.from_data(extra)

        # Exact flexible-DP multiplicity is not enumerated.  The canonical
        # full replay is per successful joined core-buffer pair.
        high_multiplicity = Plan10Attrition(
            completed_core_count=1,
            pruned_core_count=0,
            visited_leaf_count=1,
            near_core_count=1,
            buffer_tests=1,
            overlap_qualified_pairs=1,
            buffered_residual_weight_1=0,
            buffered_residual_weight_3=0,
            buffered_residual_weight_5=1,
            flexible_capacity_survivors=1,
            flexible_support_cores=1,
            concrete_support_words=1_000_000,
            target_replay_count=1,
            transitions=4,
            peak_states=2,
        )
        self.roundtrip(high_multiplicity, Plan10Attrition.from_data)

    def test_concrete_witness_retains_roles_masks_overlap_and_729_replay(self):
        wire = self.roundtrip(self.witness, Plan10SupportWitness.from_data)
        self.assertEqual(wire["word"], list(range(23)))
        self.assertEqual(wire["target_mask"], wire["replayed_target_mask"])

        mutations = (
            ("buffer_goal", 100),
            ("buffer_column", 15),
            ("word", list(range(1, 24))),
            ("buffer_mask", 1 << 100),
            ("buffered_residual_mask", 0),
            ("replayed_target_mask", wire["target_mask"] ^ 1),
        )
        for field, value in mutations:
            forged = copy.deepcopy(wire)
            forged.pop("witness_id")
            forged[field] = value
            with self.assertRaises(Plan10RecordError, msg=field):
                Plan10SupportWitness.from_data(forged)

        too_wide = copy.deepcopy(wire)
        too_wide.pop("witness_id")
        too_wide["target_mask"] = 1 << 729
        too_wide["replayed_target_mask"] = 1 << 729
        with self.assertRaises(Plan10RecordError):
            Plan10SupportWitness.from_data(too_wide)

    def partial_result(self):
        attrition = Plan10Attrition(
            completed_core_count=4,
            pruned_core_count=2,
            visited_leaf_count=2,
            near_core_count=1,
            buffer_tests=4,
            overlap_qualified_pairs=1,
            buffered_residual_weight_1=0,
            buffered_residual_weight_3=0,
            buffered_residual_weight_5=1,
            flexible_capacity_survivors=1,
            flexible_support_cores=1,
            concrete_support_words=1,
            target_replay_count=1,
            transitions=44,
            peak_states=9,
        )
        frontier = Plan10SupportFrontier(
            work_unit_id=self.work.work_unit_id,
            problem_sha256=self.work.problem_sha256,
            buffer_catalog_sha256=self.work.buffer_catalog_sha256,
            ordering_sha256=self.work.ordering_sha256,
            configuration_sha256=self.work.configuration_sha256,
            completed_segment_sha256=digest("complete-10-14"),
            first_unvisited_core_ordinal=14,
            attrition=attrition,
            first_support_witness=self.witness,
            cap_reason="maximum_buffer_tests",
        )
        return Plan10SupportResult(
            work_unit=self.work,
            completed=False,
            completed_segment_sha256=frontier.completed_segment_sha256,
            attrition=attrition,
            exact_support_count=None,
            witnesses=(self.witness,),
            frontier=frontier,
        )

    def test_result_is_terminal_or_first_unvisited_atomic_frontier(self):
        self.roundtrip(self.completed, Plan10SupportResult.from_data)
        partial = self.partial_result()
        wire = self.roundtrip(partial.frontier, Plan10SupportFrontier.from_data)
        self.roundtrip(partial, Plan10SupportResult.from_data)

        # A frontier has no field in which partly processed buffer/DP state can
        # masquerade as committed coverage.
        forged = copy.deepcopy(wire)
        forged["partial_buffer_ordinal"] = 7
        with self.assertRaises(Plan10RecordError):
            Plan10SupportFrontier.from_data(forged)

        wrong_next = copy.deepcopy(partial.to_data())
        wrong_next.pop("result_id")
        wrong_next["frontier"].pop("frontier_id")
        wrong_next["frontier"]["first_unvisited_core_ordinal"] = 15
        with self.assertRaises(Plan10RecordError):
            Plan10SupportResult.from_data(wrong_next)

        dishonest_terminal = copy.deepcopy(self.completed.to_data())
        dishonest_terminal.pop("result_id")
        dishonest_terminal["attrition"]["completed_core_count"] = 9
        dishonest_terminal["attrition"]["pruned_core_count"] = 3
        with self.assertRaises(Plan10RecordError):
            Plan10SupportResult.from_data(dishonest_terminal)

        wrong_work = Plan10WorkUnit(
            manifest_id=self.work.manifest_id,
            root_ordinal=18,
            root_sha256=digest("root-18"),
            problem_sha256=digest("problem-18"),
            buffer_catalog_sha256=digest("root-18-buffer-catalog"),
            ordering_sha256=self.work.ordering_sha256,
            configuration_sha256=self.work.configuration_sha256,
            interval_start=10,
            interval_stop=20,
            maximum_core_commits=10,
            maximum_buffer_tests=100_000,
            maximum_transitions=500_000,
            maximum_states=20_000,
            maximum_seconds=120,
        )
        with self.assertRaises(Plan10RecordError):
            Plan10SupportResult(
                wrong_work, False, partial.completed_segment_sha256,
                partial.attrition, None, partial.witnesses, partial.frontier,
            )

    def test_empty_prefix_frontier_is_replayable_at_interval_start(self):
        empty = Plan10Attrition(0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0)
        frontier = Plan10SupportFrontier(
            self.work.work_unit_id, self.work.problem_sha256,
            self.work.buffer_catalog_sha256, self.work.ordering_sha256,
            self.work.configuration_sha256, digest("empty-segment"), 10,
            empty, None, "maximum_transitions",
        )
        result = Plan10SupportResult(
            self.work, False, frontier.completed_segment_sha256, empty,
            None, (), frontier,
        )
        self.roundtrip(result, Plan10SupportResult.from_data)

    def test_steering_cannot_claim_exact_miss_from_partial_root_coverage(self):
        empty_terminal = Plan10Attrition(10, 10, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0)
        zero = Plan10SupportResult(
            self.work, True, digest("zero-segment"), empty_terminal, 0, (), None,
        )
        with self.assertRaises(Plan10RecordError):
            Plan10SteeringRecord(
                manifest_id=self.manifest.manifest_id,
                coverage_kind="complete_j1m7",
                declared_work_unit_ids=(self.work.work_unit_id,),
                completed_work_unit_ids=(self.work.work_unit_id,),
                frontier_work_unit_ids=(),
                support_result_ids=(zero.result_id,),
                coverage_entries=((17, self.work.work_unit_id, zero.result_id),),
                completed_root_ordinals=(17,),
                aggregate_attrition=empty_terminal,
                coefficient_attempt_ids=(),
                verified_positive_attempt_ids=(),
                decision="prefer_two_buffer_h8",
                reason="one root cannot establish an all-root h=7 miss",
            )

    def test_exact_miss_requires_exactly_7633_unique_terminal_associations(self):
        entries = tuple(
            (root, digest(f"full-root-work-{root}"), digest(f"full-root-result-{root}"))
            for root in range(7_633)
        )
        work_ids = tuple(sorted(row[1] for row in entries))
        result_ids = tuple(sorted(row[2] for row in entries))
        aggregate = Plan10Attrition(7_633, 7_633, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0)
        exact = Plan10SteeringRecord(
            manifest_id=self.manifest.manifest_id,
            coverage_kind="complete_j1m7",
            declared_work_unit_ids=work_ids,
            completed_work_unit_ids=work_ids,
            frontier_work_unit_ids=(),
            support_result_ids=result_ids,
            coverage_entries=entries,
            completed_root_ordinals=tuple(range(7_633)),
            aggregate_attrition=aggregate,
            coefficient_attempt_ids=(),
            verified_positive_attempt_ids=(),
            decision="multilayer_residual_followup",
            reason="all canonical full-root work/result pairs are terminal exact misses",
        )
        wire = self.roundtrip(exact, Plan10SteeringRecord.from_data)

        forged = copy.deepcopy(wire)
        forged.pop("record_id")
        forged["coverage_entries"][1][2] = forged["coverage_entries"][0][2]
        with self.assertRaises(Plan10RecordError):
            Plan10SteeringRecord.from_data(forged)

        forged = copy.deepcopy(wire)
        forged.pop("record_id")
        forged["frontier_work_unit_ids"] = [work_ids[0]]
        forged["completed_work_unit_ids"].remove(work_ids[0])
        forged["completed_root_ordinals"].remove(next(
            row[0] for row in entries if row[1] == work_ids[0]
        ))
        with self.assertRaises(Plan10RecordError):
            Plan10SteeringRecord.from_data(forged)

    def test_backend_steering_retains_atomic_frontier_association(self):
        partial = self.partial_result()
        steering = Plan10SteeringRecord(
            manifest_id=self.manifest.manifest_id,
            coverage_kind="pilot",
            declared_work_unit_ids=(self.work.work_unit_id,),
            completed_work_unit_ids=(),
            frontier_work_unit_ids=(self.work.work_unit_id,),
            support_result_ids=(partial.result_id,),
            coverage_entries=((17, self.work.work_unit_id, partial.result_id),),
            completed_root_ordinals=(),
            aggregate_attrition=partial.attrition,
            coefficient_attempt_ids=(),
            verified_positive_attempt_ids=(),
            decision="support_backend_followup",
            reason="the literal first-unvisited core remains replayable",
        )
        self.roundtrip(steering, Plan10SteeringRecord.from_data)

    def test_hit_and_rational_followup_decisions_bind_actual_support_counts(self):
        attempt_id = digest("coefficient-attempt")
        shared = dict(
            manifest_id=self.manifest.manifest_id,
            coverage_kind="pilot",
            declared_work_unit_ids=(self.work.work_unit_id,),
            completed_work_unit_ids=(self.work.work_unit_id,),
            frontier_work_unit_ids=(),
            support_result_ids=(self.completed.result_id,),
            coverage_entries=((17, self.work.work_unit_id, self.completed.result_id),),
            completed_root_ordinals=(17,),
            aggregate_attrition=self.terminal_attrition,
            coefficient_attempt_ids=(attempt_id,),
        )
        hit = Plan10SteeringRecord(
            **shared,
            verified_positive_attempt_ids=(attempt_id,),
            decision="verified_rational_h7_hit",
            reason="a literal rational lift passed all 729 equations",
        )
        self.roundtrip(hit, Plan10SteeringRecord.from_data)

        unknown = Plan10SteeringRecord(
            **shared,
            verified_positive_attempt_ids=(),
            decision="rational_geometry_followup",
            reason="GF(2) support exists but the rational fiber remains unknown",
        )
        self.roundtrip(unknown, Plan10SteeringRecord.from_data)

        with self.assertRaises(Plan10RecordError):
            Plan10SteeringRecord(
                **shared,
                verified_positive_attempt_ids=(),
                decision="verified_rational_h7_hit",
                reason="a hash alone cannot replace a verified positive",
            )

    @staticmethod
    def empty_terminal(work, label):
        size = work.interval_stop - work.interval_start
        attrition = Plan10Attrition(
            size, size, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
        )
        return Plan10SupportResult(
            work, True, digest(label), attrition, 0, (), None,
        )

    def test_terminal_combiner_is_adjacent_literal_and_compositional(self):
        right_work = replace(self.work, interval_start=20, interval_stop=25)
        right = self.empty_terminal(right_work, "right-20-25")
        combined = combine_plan10_support_results(self.completed, right)

        self.assertTrue(combined.completed)
        self.assertEqual(
            (combined.work_unit.interval_start, combined.work_unit.interval_stop),
            (10, 25),
        )
        self.assertEqual(combined.work_unit.source_segment_count, 2)
        self.assertEqual(combined.work_unit.maximum_core_commits, 20)
        self.assertEqual(combined.work_unit.maximum_buffer_tests, 200_000)
        self.assertEqual(combined.work_unit.maximum_transitions, 1_000_000)
        self.assertEqual(combined.work_unit.maximum_states, 20_000)
        self.assertEqual(combined.work_unit.maximum_seconds, 240)
        self.assertEqual(combined.work_unit.leaf_cap_profile,
                         self.work.leaf_cap_profile)
        self.assertEqual(combined.exact_support_count, 2)
        self.assertEqual(combined.attrition.completed_core_count, 15)
        self.assertEqual(combined.attrition.peak_states, 12)
        self.assertEqual(combined.witnesses, (self.witness,))
        self.roundtrip(combined, Plan10SupportResult.from_data)
        self.assertTrue(verify_plan10_result_association(self.manifest, combined))
        self.assertTrue(verify_plan10_combination(self.completed, right, combined))

        forged_segment = replace(
            combined, completed_segment_sha256=digest("forged-combination")
        )
        with self.assertRaises(Plan10RecordError):
            verify_plan10_combination(self.completed, right, forged_segment)

        # The source-count cap profile makes repeated combination honest.
        third_work = replace(self.work, interval_start=25, interval_stop=30)
        third = self.empty_terminal(third_work, "right-25-30")
        all_three = combine_plan10_support_results(combined, third)
        self.assertEqual(all_three.work_unit.source_segment_count, 3)
        self.assertEqual(all_three.work_unit.maximum_core_commits, 30)
        self.assertEqual(all_three.work_unit.maximum_seconds, 360)
        self.assertEqual(all_three.attrition.completed_core_count, 20)
        self.roundtrip(all_three, Plan10SupportResult.from_data)

        expected_segment = hashlib.sha256(
            json.dumps({
                "children": [
                    {
                        "completed_segment_sha256": self.completed.completed_segment_sha256,
                        "interval": [10, 20],
                        "result_id": self.completed.result_id,
                    },
                    {
                        "completed_segment_sha256": right.completed_segment_sha256,
                        "interval": [20, 25],
                        "result_id": right.result_id,
                    },
                ],
                "combined_interval": [10, 25],
                "kind": "plan10_combined_terminal_segment",
                "root_ordinal": 17,
            }, sort_keys=True, separators=(",", ":")).encode("utf-8")
        ).hexdigest()
        self.assertEqual(combined.completed_segment_sha256, expected_segment)

    def test_terminal_combiner_rejects_gap_overlap_reorder_foreign_and_frontier(self):
        adjacent = self.empty_terminal(
            replace(self.work, interval_start=20, interval_stop=25),
            "adjacent",
        )
        with self.assertRaises(Plan10RecordError):
            combine_plan10_support_results(adjacent, self.completed)
        for start in (19, 21):
            other = self.empty_terminal(
                replace(self.work, interval_start=start, interval_stop=25),
                f"bad-interval-{start}",
            )
            with self.assertRaises(Plan10RecordError):
                combine_plan10_support_results(self.completed, other)

        foreign_work = replace(
            adjacent.work_unit,
            root_ordinal=18,
            root_sha256=digest("root-18"),
            problem_sha256=digest("problem-18"),
            buffer_catalog_sha256=digest("root-18-buffer-catalog"),
        )
        with self.assertRaises(Plan10RecordError):
            combine_plan10_support_results(
                self.completed, self.empty_terminal(foreign_work, "foreign")
            )

        changed_cap = self.empty_terminal(
            replace(adjacent.work_unit, maximum_seconds=121),
            "changed-cap",
        )
        with self.assertRaises(Plan10RecordError):
            combine_plan10_support_results(self.completed, changed_cap)

        changed_config = self.empty_terminal(
            replace(adjacent.work_unit, configuration_sha256=digest("another-config")),
            "changed-config",
        )
        with self.assertRaises(Plan10RecordError):
            combine_plan10_support_results(self.completed, changed_config)

        with self.assertRaises(Plan10RecordError):
            combine_plan10_support_results(self.partial_result(), adjacent)

        other_manifest = replace(
            self.manifest,
            buffer_catalog_sha256=digest("another-all-root-buffer-catalog"),
        )
        with self.assertRaises(Plan10RecordError):
            verify_plan10_result_association(other_manifest, self.completed)


if __name__ == "__main__":
    unittest.main()
