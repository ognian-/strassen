import copy
from dataclasses import replace
import hashlib
import unittest

from plan11_records import (
    ATOMIC_CORE_SEMANTICS,
    CONVOLUTION_RULE,
    INHERITED_PLAN10_CAMPAIGN_SHA256,
    INHERITED_PLAN10_CONFIGURATION_SHA256,
    INHERITED_PLAN10_MANIFEST_ID,
    PAIR_RULE,
    PLAN11_CORE_ORDERING_SHA256,
    PLAN11_FAMILY,
    PLAN11_RESIDUAL_THRESHOLD,
    REPEATED_PORT_STATUS,
    Plan11Attrition,
    Plan11CoefficientStatus,
    Plan11Manifest,
    Plan11RecordError,
    Plan11ResourceCaps,
    Plan11SteeringRecord,
    Plan11SupportFrontier,
    Plan11SupportResult,
    Plan11SupportWitnessAddress,
    Plan11WorkUnit,
    verify_plan11_result_association,
)


def digest(label: str) -> str:
    return hashlib.sha256(label.encode("utf-8")).hexdigest()


class Plan11RecordTests(unittest.TestCase):
    def setUp(self):
        self.caps = Plan11ResourceCaps()
        self.manifest = Plan11Manifest(self.caps)
        self.work = Plan11WorkUnit(
            manifest_id=self.manifest.manifest_id,
            root_ordinal=17,
            root_sha256=digest("root-17"),
            problem_sha256=digest("problem-17"),
            pair_catalog_sha256=digest("pair-catalog-17"),
            flexible_catalog_sha256=digest("flexible-catalog-17"),
            interval_start=10,
            interval_stop=20,
            resource_caps=self.caps,
        )
        first_buffer = sum(1 << cell for cell in range(7))
        second_buffer = sum(1 << cell for cell in range(4, 11))
        rho = sum(1 << cell for cell in range(12))
        pair_xor = first_buffer ^ second_buffer
        syndrome = rho ^ pair_xor
        self.witness = Plan11SupportWitnessAddress(
            root_ordinal=17,
            root_sha256=self.work.root_sha256,
            problem_sha256=self.work.problem_sha256,
            core_ordinal=12,
            core_bucket_sha256=digest("core-bucket"),
            fixed_columns=tuple(range(10)),
            port_columns=tuple(range(10, 16)),
            port_goals=tuple(range(100, 106)),
            buffer_columns=(16, 17),
            buffer_goals=(106, 107),
            flexible_columns=tuple(range(18, 23)),
            flexible_goals=tuple(range(108, 113)),
            word=tuple(range(23)),
            rho_mask=rho,
            buffer_masks=(first_buffer, second_buffer),
            pair_xor_mask=pair_xor,
            flexible_syndrome_mask=syndrome,
            target_replay_sha256=digest("729-bit-target-replay"),
        )
        self.attrition = Plan11Attrition(
            completed_core_count=10,
            pruned_core_count=4,
            visited_leaf_count=6,
            six_core_band_count=6,
            pair_size_compatible_count=20,
            demand_query_count=18,
            indexed_candidate_check_count=11,
            pair_xor_low_band_count=5,
            pinned_flexible_reachable_count=2,
            decorated_completion_count=10,
            root_local_support_word_count=2,
            target_replay_count=1,
            coefficient_attempt_count=1,
            transitions=100,
            peak_states=12,
        )
        self.completed = Plan11SupportResult(
            self.work, True, digest("complete-segment"), self.attrition,
            10, 2, (self.witness,), None,
        )
        self.unknown = Plan11CoefficientStatus(
            self.witness.witness_id,
            self.witness.support_word_sha256,
            self.witness.concrete_preimage_sha256,
            "unknown",
            "not_attempted",
            "coefficient routes have not covered this preimage",
            None,
            0,
            0,
            False,
            False,
        )
        self.positive = Plan11CoefficientStatus(
            self.witness.witness_id,
            self.witness.support_word_sha256,
            self.witness.concrete_preimage_sha256,
            "positive",
            "rational_probe",
            None,
            digest("rational-lift"),
            729,
            17,
            False,
            False,
        )
        self.negative = Plan11CoefficientStatus(
            self.witness.witness_id,
            self.witness.support_word_sha256,
            self.witness.concrete_preimage_sha256,
            "negative",
            "affine_separator",
            "every localization divisor and this concrete preimage are covered",
            digest("rabinowitsch-identity"),
            0,
            0,
            True,
            True,
        )

    def roundtrip(self, value, decoder):
        wire = value.to_data()
        self.assertEqual(decoder(wire), value)
        return wire

    def test_manifest_binds_plan10_family_rules_and_caps(self):
        from u3_plan10 import inherited_configuration_sha256

        wire = self.roundtrip(self.manifest, Plan11Manifest.from_data)
        self.assertEqual(wire["inherited_plan10_manifest_id"],
                         INHERITED_PLAN10_MANIFEST_ID)
        self.assertEqual(wire["inherited_plan10_campaign_sha256"],
                         INHERITED_PLAN10_CAMPAIGN_SHA256)
        self.assertEqual(wire["inherited_plan10_configuration_sha256"],
                         INHERITED_PLAN10_CONFIGURATION_SHA256)
        self.assertEqual(INHERITED_PLAN10_CONFIGURATION_SHA256,
                         inherited_configuration_sha256())
        self.assertEqual(wire["family"], PLAN11_FAMILY)
        self.assertEqual(wire["weight"], 23)
        self.assertEqual(wire["h"], 8)
        self.assertEqual(wire["residual_threshold"], PLAN11_RESIDUAL_THRESHOLD)
        self.assertEqual(wire["pair_rule"], PAIR_RULE)
        self.assertEqual(wire["convolution_rule"], CONVOLUTION_RULE)
        self.assertEqual(wire["repeated_port_status"], REPEATED_PORT_STATUS)
        self.assertEqual(wire["core_ordering_sha256"],
                         PLAN11_CORE_ORDERING_SHA256)
        self.assertEqual(wire["solver_configuration_sha256"],
                         self.caps.configuration_sha256)

        mutations = (
            ("inherited_plan10_manifest_id", digest("another-plan10")),
            ("inherited_plan10_campaign_sha256", digest("another-campaign")),
            ("inherited_plan10_configuration_sha256", digest("another-config")),
            ("family", "all-h8"),
            ("weight", 24),
            ("residual_threshold", 12),
            ("pair_rule", "ordered-disjoint-buffers"),
            ("repeated_port_status", "active"),
        )
        for field, value in mutations:
            forged = copy.deepcopy(wire)
            forged.pop("manifest_id")
            forged[field] = value
            with self.assertRaises(Plan11RecordError, msg=field):
                Plan11Manifest.from_data(forged)

        forged = copy.deepcopy(wire)
        forged.pop("manifest_id")
        forged["resource_caps"]["maximum_pair_queries"] += 1
        with self.assertRaises(Plan11RecordError):
            Plan11Manifest.from_data(forged)

        forged = copy.deepcopy(wire)
        forged["authority_ledger"] = []
        with self.assertRaises(Plan11RecordError):
            Plan11Manifest.from_data(forged)

    def test_resource_caps_are_positive_strict_and_configuration_bound(self):
        self.roundtrip(self.caps, Plan11ResourceCaps.from_data)
        for field in self.caps.__dataclass_fields__:
            forged = self.caps.to_data()
            forged[field] = 0
            with self.assertRaises(Plan11RecordError, msg=field):
                Plan11ResourceCaps.from_data(forged)
        forged = self.caps.to_data()
        forged["maximum_states"] = True
        with self.assertRaises(Plan11RecordError):
            Plan11ResourceCaps.from_data(forged)

    def test_work_unit_is_half_open_root_local_and_whole_core_atomic(self):
        wire = self.roundtrip(self.work, Plan11WorkUnit.from_data)
        self.assertEqual(wire["atomic_core_semantics"], ATOMIC_CORE_SEMANTICS)
        self.assertEqual(wire["configuration_sha256"],
                         self.caps.configuration_sha256)

        mutations = (
            lambda row: row.__setitem__("root_ordinal", 7_633),
            lambda row: row.__setitem__("interval", [10, 10]),
            lambda row: row.__setitem__("residual_threshold", 12),
            lambda row: row.__setitem__("ordering_sha256", digest("wrong-order")),
            lambda row: row.__setitem__("atomic_core_semantics", "partial pair cursor"),
            lambda row: row.__setitem__("configuration_sha256", digest("wrong-caps")),
        )
        for mutation in mutations:
            forged = copy.deepcopy(wire)
            forged.pop("work_unit_id")
            mutation(forged)
            with self.assertRaises(Plan11RecordError):
                Plan11WorkUnit.from_data(forged)

    def test_attrition_gates_are_separate_and_composable(self):
        self.roundtrip(self.attrition, Plan11Attrition.from_data)
        doubled = self.attrition + self.attrition
        self.assertEqual(doubled.completed_core_count, 20)
        self.assertEqual(doubled.decorated_completion_count, 20)
        self.assertEqual(doubled.peak_states, 12)

        mutations = {
            "visited_leaf_count": 7,
            "six_core_band_count": 7,
            "pair_xor_low_band_count": 21,
            "pinned_flexible_reachable_count": 6,
            "decorated_completion_count": 0,
            "root_local_support_word_count": 11,
            "target_replay_count": 3,
            "coefficient_attempt_count": 3,
        }
        for field, value in mutations.items():
            forged = self.attrition.to_data()
            forged[field] = value
            with self.assertRaises(Plan11RecordError, msg=field):
                Plan11Attrition.from_data(forged)

    def test_support_address_retains_roles_two_masks_xor_and_replay(self):
        wire = self.roundtrip(
            self.witness, Plan11SupportWitnessAddress.from_data
        )
        self.assertEqual(wire["word"], list(range(23)))
        self.assertEqual(wire["equations_verified"], 729)
        self.assertEqual(wire["core_preimage_index"], 0)
        self.assertEqual(wire["pair_bucket_multiplicity"], 1)
        self.assertEqual(
            wire["pair_xor_mask"],
            wire["buffer_masks"][0] ^ wire["buffer_masks"][1],
        )

        mutations = {
            "buffer_goals": [106, 106],
            "buffer_columns": [16, 10],
            "pair_xor_mask": wire["pair_xor_mask"] ^ 1,
            "flexible_syndrome_mask": wire["flexible_syndrome_mask"] ^ 1,
            "equations_verified": 728,
            "pair_preimage_index": 1,
            "flexible_solution_count": 0,
            "word": list(range(1, 24)),
        }
        for field, value in mutations.items():
            forged = copy.deepcopy(wire)
            forged.pop("witness_id")
            forged[field] = value
            with self.assertRaises(Plan11RecordError, msg=field):
                Plan11SupportWitnessAddress.from_data(forged)

        forged = copy.deepcopy(wire)
        forged.pop("witness_id")
        forged["support_word_sha256"] = digest("another-word")
        with self.assertRaises(Plan11RecordError):
            Plan11SupportWitnessAddress.from_data(forged)

    def test_coefficient_status_is_three_valued_and_word_bound(self):
        for status in (self.unknown, self.positive, self.negative):
            self.roundtrip(status, Plan11CoefficientStatus.from_data)

        forged = self.positive.to_data()
        forged.pop("status_id")
        forged["equations_verified"] = 728
        with self.assertRaises(Plan11RecordError):
            Plan11CoefficientStatus.from_data(forged)

        forged = self.negative.to_data()
        forged.pop("status_id")
        forged["localization_cover_complete"] = False
        with self.assertRaises(Plan11RecordError):
            Plan11CoefficientStatus.from_data(forged)

        forged = self.unknown.to_data()
        forged.pop("status_id")
        forged["proof_sha256"] = digest("unsupported-unknown-proof")
        with self.assertRaises(Plan11RecordError):
            Plan11CoefficientStatus.from_data(forged)

    def partial_result(self):
        attrition = replace(
            self.attrition,
            completed_core_count=4,
            pruned_core_count=2,
            visited_leaf_count=2,
            six_core_band_count=2,
            pair_size_compatible_count=4,
            demand_query_count=4,
            indexed_candidate_check_count=3,
            pair_xor_low_band_count=1,
            pinned_flexible_reachable_count=1,
            decorated_completion_count=1,
            root_local_support_word_count=1,
            coefficient_attempt_count=0,
        )
        frontier = Plan11SupportFrontier(
            self.work.work_unit_id,
            self.work.problem_sha256,
            self.work.configuration_sha256,
            digest("complete-10-14"),
            14,
            attrition,
            self.witness,
            "maximum_pair_queries",
        )
        result = Plan11SupportResult(
            self.work, False, frontier.completed_segment_sha256, attrition,
            None, None, (self.witness,), frontier,
        )
        return result

    def test_result_is_terminal_or_first_unvisited_atomic_frontier(self):
        self.roundtrip(self.completed, Plan11SupportResult.from_data)
        partial = self.partial_result()
        frontier_wire = self.roundtrip(
            partial.frontier, Plan11SupportFrontier.from_data
        )
        self.roundtrip(partial, Plan11SupportResult.from_data)
        self.assertTrue(verify_plan11_result_association(
            self.manifest, self.completed
        ))

        forged = copy.deepcopy(frontier_wire)
        forged["partial_pair_cursor"] = 7
        with self.assertRaises(Plan11RecordError):
            Plan11SupportFrontier.from_data(forged)

        forged = copy.deepcopy(partial.to_data())
        forged.pop("result_id")
        forged["frontier"].pop("frontier_id")
        forged["frontier"]["first_unvisited_core_ordinal"] = 15
        with self.assertRaises(Plan11RecordError):
            Plan11SupportResult.from_data(forged)

        forged = copy.deepcopy(self.completed.to_data())
        forged.pop("result_id")
        forged["attrition"]["completed_core_count"] = 9
        forged["attrition"]["pruned_core_count"] = 3
        with self.assertRaises(Plan11RecordError):
            Plan11SupportResult.from_data(forged)

        foreign_manifest = Plan11Manifest(replace(
            self.caps, maximum_pair_queries=self.caps.maximum_pair_queries + 1
        ))
        with self.assertRaises(Plan11RecordError):
            verify_plan11_result_association(foreign_manifest, self.completed)

    def test_empty_prefix_frontier_replays_interval_start(self):
        empty = Plan11Attrition(*(0 for _ in range(15)))
        frontier = Plan11SupportFrontier(
            self.work.work_unit_id, self.work.problem_sha256,
            self.work.configuration_sha256, digest("empty-segment"), 10,
            empty, None, "maximum_seconds",
        )
        result = Plan11SupportResult(
            self.work, False, frontier.completed_segment_sha256, empty,
            None, None, (), frontier,
        )
        self.roundtrip(result, Plan11SupportResult.from_data)

    def steering(self, *, status, decision, complete=False,
                 coefficient_complete=False, attrition=None, partial=False):
        result = self.partial_result() if partial else self.completed
        result_ids = (result.result_id,)
        return Plan11SteeringRecord(
            manifest_id=self.manifest.manifest_id,
            coverage_kind="complete_j1m8_2b" if complete else "pilot",
            declared_result_ids=result_ids,
            completed_result_ids=() if partial else result_ids,
            frontier_result_ids=result_ids if partial else (),
            representative_root_ordinals=(17,),
            covered_raw_root_count=7_633 if complete else 1,
            transport_sha256=digest("decorated-transport") if complete else None,
            aggregate_attrition=self.attrition if attrition is None else attrition,
            coefficient_witness_universe=(self.witness.witness_id,),
            coefficient_statuses=() if status is None else (status,),
            coefficient_coverage_complete=coefficient_complete,
            decision=decision,
            reason="one evidence-bound Plan-11 decision",
        )

    def test_exactly_one_steering_decision_and_branch_preconditions(self):
        hit = self.steering(
            status=self.positive,
            decision="verified_rational_two_buffer_hit",
        )
        self.roundtrip(hit, Plan11SteeringRecord.from_data)

        unresolved = self.steering(
            status=self.unknown,
            decision="coefficient_geometry_followup",
        )
        self.roundtrip(unresolved, Plan11SteeringRecord.from_data)

        with self.assertRaises(Plan11RecordError):
            self.steering(
                status=self.negative,
                decision="verified_rational_two_buffer_miss",
                complete=True,
                coefficient_complete=True,
            )

        with self.assertRaises(Plan11RecordError):
            self.steering(
                status=None,
                decision="prefer_repeated_port_h8",
                complete=False,
            )

        backend = self.steering(
            status=None,
            decision="continue_two_buffer_backend",
            partial=True,
            attrition=self.partial_result().attrition,
        )
        self.roundtrip(backend, Plan11SteeringRecord.from_data)

        forged = hit.to_data()
        forged["decisions"] = [hit.decision, "prefer_repeated_port_h8"]
        with self.assertRaises(Plan11RecordError):
            Plan11SteeringRecord.from_data(forged)

    def test_one_result_cannot_assert_complete_support_miss(self):
        empty = Plan11Attrition(
            completed_core_count=10,
            pruned_core_count=4,
            visited_leaf_count=6,
            six_core_band_count=6,
            pair_size_compatible_count=20,
            demand_query_count=18,
            indexed_candidate_check_count=11,
            pair_xor_low_band_count=0,
            pinned_flexible_reachable_count=0,
            decorated_completion_count=0,
            root_local_support_word_count=0,
            target_replay_count=0,
            coefficient_attempt_count=0,
            transitions=100,
            peak_states=12,
        )
        with self.assertRaises(Plan11RecordError):
            self.steering(
                status=None,
                decision="prefer_repeated_port_h8",
                complete=True,
                attrition=empty,
            )

        aligned_but_unreachable = replace(
            empty, pair_xor_low_band_count=3
        )
        with self.assertRaises(Plan11RecordError):
            self.steering(
                status=None,
                decision="pinned_absorption_followup",
                complete=True,
                attrition=aligned_but_unreachable,
            )


if __name__ == "__main__":
    unittest.main()
