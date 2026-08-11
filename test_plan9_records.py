import copy
import hashlib
import json
import unittest

from plan9_records import (
    PLAN9_H,
    Plan9CoefficientAttempt,
    Plan9Manifest,
    Plan9RecordError,
    Plan9SteeringRecord,
    Plan9SupportFrontier,
    Plan9SupportResult,
    Plan9WorkUnit,
)


def digest(label: str) -> str:
    return hashlib.sha256(label.encode("ascii")).hexdigest()


ONE = (1, 1)
ZERO = (0, 1)


def factor_term(column: int):
    factors = tuple(tuple(ONE for _ in range(9)) for _ in range(3))
    return column, factors


def identity_projection(width: int):
    rows = tuple(
        tuple(ONE if row == column else ZERO for column in range(width))
        for row in range(width)
    )
    return rows, tuple(ONE for _ in range(width))


class Plan9RecordTests(unittest.TestCase):
    def setUp(self):
        self.manifest = Plan9Manifest(
            dictionary_sha256=digest("dictionary"),
            target_sha256=digest("target"),
            anchor_sha256=digest("anchor"),
            root_manifest_sha256=digest("root-manifest"),
            domain_catalog_sha256=digest("domain-catalog"),
        )
        self.work = Plan9WorkUnit(
            manifest_id=self.manifest.manifest_id,
            root_ordinal=17,
            root_sha256=digest("root-17"),
            problem_sha256=digest("problem-17"),
            domain_catalog_sha256=self.manifest.domain_catalog_sha256,
            ordering_sha256=digest("ordering"),
            configuration_sha256=digest("configuration"),
            transversal_prefix=(31, 47),
            interval_start=10,
            interval_stop=20,
            maximum_transitions=100_000,
            maximum_states=8_000,
            maximum_seconds=120,
        )
        self.word = tuple(range(23))
        self.completed = Plan9SupportResult(
            work_unit=self.work,
            completed=True,
            exact_support_count=2,
            witnesses=(self.word,),
            frontier=None,
        )

    @staticmethod
    def json_roundtrip(record, decoder):
        wire = json.loads(json.dumps(record.to_data(), sort_keys=True))
        decoded = decoder(wire)
        assert decoded == record
        assert decoded.to_data() == record.to_data()
        return wire

    def coefficient_attempt(
        self,
        *,
        route="rational_probe",
        outcome="positive",
        include_core=True,
        inconsistent=False,
        reason=None,
    ):
        nonlinear = tuple(range(10, 16))
        occurrence_order = tuple(
            (column, 0, 100 + ordinal)
            for ordinal, column in enumerate(nonlinear)
        )
        if inconsistent:
            affine_rows = (tuple(ZERO for _ in occurrence_order),)
            affine_rhs = (ONE,)
            particular = None
            kernel = ()
            separator = (ONE,)
        else:
            affine_rows, affine_rhs = identity_projection(len(occurrence_order))
            particular = tuple(ONE for _ in occurrence_order)
            kernel = ()
            separator = None
        return Plan9CoefficientAttempt(
            manifest_id=self.manifest.manifest_id,
            support_result_id=self.completed.result_id,
            root_sha256=self.work.root_sha256,
            word=self.word,
            fixed_indices=tuple(range(10)),
            nonlinear_indices=nonlinear,
            flexible_indices=tuple(range(16, 23)),
            fixed_point=tuple(factor_term(column) for column in range(10)),
            core_point=(
                tuple(factor_term(column) for column in nonlinear)
                if include_core else ()
            ),
            occurrence_order=occurrence_order,
            affine_rows=affine_rows,
            affine_rhs=affine_rhs,
            affine_particular=particular,
            affine_kernel=kernel,
            affine_separator=separator,
            f1_cells=(3, 100),
            route=route,
            outcome=outcome,
            lift_sha256=digest("lift") if outcome == "positive" else None,
            equations_verified=729 if outcome == "positive" else 0,
            reason=reason,
        )

    def test_manifest_and_work_unit_roundtrip_and_bind_every_input(self):
        self.json_roundtrip(self.manifest, Plan9Manifest.from_data)
        wire = self.json_roundtrip(self.work, Plan9WorkUnit.from_data)

        for path, replacement in (
            (("h",), PLAN9_H + 1),
            (("problem_sha256",), digest("other-problem")),
            (("ordering_sha256",), digest("other-order")),
            (("configuration_sha256",), digest("other-config")),
            (("interval", 0), 9),
            (("caps", "maximum_states"), 0),
        ):
            forged = copy.deepcopy(wire)
            if len(path) == 1:
                forged[path[0]] = replacement
            else:
                forged[path[0]][path[1]] = replacement
            with self.assertRaises(Plan9RecordError):
                Plan9WorkUnit.from_data(forged)

        extra = copy.deepcopy(wire)
        extra["unused_future_hierarchy"] = {}
        with self.assertRaises(Plan9RecordError):
            Plan9WorkUnit.from_data(extra)

        with self.assertRaises(Plan9RecordError):
            Plan9WorkUnit(
                **{
                    **{
                        name: getattr(self.work, name)
                        for name in self.work.__dataclass_fields__
                    },
                    "transversal_prefix": tuple(range(PLAN9_H + 1)),
                }
            )

    def test_support_result_is_terminal_count_or_replayable_frontier(self):
        self.json_roundtrip(self.completed, Plan9SupportResult.from_data)

        boundary = Plan9SupportFrontier(
            work_unit_id=self.work.work_unit_id,
            problem_sha256=self.work.problem_sha256,
            segment_sha256=digest("boundary-segment"),
            exact_residual_histogram=False,
            use_permanent_prune=True,
            next_transversal_ordinal=14,
            completed_support_count=1,
            first_support_word=self.word,
            active_nonlinear_columns=(),
            flexible_domain_order=(),
            flexible_next_layer=0,
            states=(),
            transitions=9_000,
            peak_states=30,
        )
        unfinished = Plan9SupportResult(
            work_unit=self.work,
            completed=False,
            exact_support_count=None,
            witnesses=(),
            frontier=boundary,
        )
        self.json_roundtrip(boundary, Plan9SupportFrontier.from_data)
        self.json_roundtrip(unfinished, Plan9SupportResult.from_data)

        active = Plan9SupportFrontier(
            work_unit_id=self.work.work_unit_id,
            problem_sha256=self.work.problem_sha256,
            segment_sha256=digest("active-segment"),
            exact_residual_histogram=False,
            use_permanent_prune=True,
            next_transversal_ordinal=15,
            completed_support_count=1,
            first_support_word=self.word,
            active_nonlinear_columns=tuple(range(10, 16)),
            flexible_domain_order=tuple(range(200, 207)),
            flexible_next_layer=2,
            states=((0, 1, (16, 17)), (3, 4, (18, 19))),
            transitions=10_000,
            peak_states=40,
        )
        self.json_roundtrip(active, Plan9SupportFrontier.from_data)

        with self.assertRaises(Plan9RecordError):
            Plan9SupportResult(
                self.work, True, 2, (self.word,), boundary
            )
        with self.assertRaises(Plan9RecordError):
            Plan9SupportResult(
                self.work, False, 1, (), boundary
            )
        with self.assertRaises(Plan9RecordError):
            Plan9SupportResult(
                self.work,
                False,
                None,
                (),
                Plan9SupportFrontier(
                    work_unit_id=self.work.work_unit_id,
                    problem_sha256=self.work.problem_sha256,
                    segment_sha256=digest("end-segment"),
                    exact_residual_histogram=False,
                    use_permanent_prune=True,
                    next_transversal_ordinal=20,
                    completed_support_count=0,
                    first_support_word=None,
                    active_nonlinear_columns=(),
                    flexible_domain_order=(),
                    flexible_next_layer=0,
                    states=(),
                    transitions=1,
                    peak_states=1,
                ),
            )

        forged = active.to_data()
        forged["states"][1][0] = 0
        forged.pop("frontier_id")
        with self.assertRaises(Plan9RecordError):
            Plan9SupportFrontier.from_data(forged)

    def test_coefficient_attempt_roundtrip_binds_concrete_replay_payload(self):
        attempt = self.coefficient_attempt()
        wire = self.json_roundtrip(attempt, Plan9CoefficientAttempt.from_data)
        self.assertEqual(attempt.fixed_point_sha256, wire["fixed_point_sha256"])
        self.assertEqual(attempt.core_point_sha256, wire["core_point_sha256"])
        self.assertEqual(attempt.projection_sha256, wire["projection_sha256"])

        # Dropping the outer content digests cannot turn a false affine
        # particular solution into an accepted record.
        forged = copy.deepcopy(wire)
        forged.pop("attempt_id")
        forged["projection"].pop("unused", None)
        forged["projection"]["affine_rhs"][0] = [2, 1]
        forged["projection_sha256"] = digest("forged-projection")
        with self.assertRaises(Plan9RecordError):
            Plan9CoefficientAttempt.from_data(forged)

        # The fixed known point is concrete, canonical, and covers exactly the
        # fixed ten columns.
        forged = copy.deepcopy(wire)
        forged.pop("attempt_id")
        forged["fixed_point"][0]["column"] = 9
        with self.assertRaises(Plan9RecordError):
            Plan9CoefficientAttempt.from_data(forged)

    def test_three_valued_coefficient_contract_and_affine_separator(self):
        negative = self.coefficient_attempt(
            route="affine_separator",
            outcome="negative",
            include_core=False,
            inconsistent=True,
            reason="literal affine branch is inconsistent",
        )
        self.json_roundtrip(negative, Plan9CoefficientAttempt.from_data)

        unknown = self.coefficient_attempt(
            route="finite_sign",
            outcome="unknown",
            include_core=False,
            reason="finite sign slice exhausted; rational fiber remains open",
        )
        self.json_roundtrip(unknown, Plan9CoefficientAttempt.from_data)

        with self.assertRaises(Plan9RecordError):
            self.coefficient_attempt(
                route="finite_sign",
                outcome="negative",
                include_core=False,
                reason="sign slice failed",
            )
        with self.assertRaises(Plan9RecordError):
            self.coefficient_attempt(
                route="rational_probe",
                outcome="positive",
                include_core=False,
            )

        forged = negative.to_data()
        forged.pop("attempt_id")
        forged["projection"]["affine_separator"] = [[0, 1]]
        forged["projection_sha256"] = digest("fake-separator")
        with self.assertRaises(Plan9RecordError):
            Plan9CoefficientAttempt.from_data(forged)

    def test_steering_requires_literal_coverage_premises(self):
        attempt = self.coefficient_attempt()
        hit = Plan9SteeringRecord(
            manifest_id=self.manifest.manifest_id,
            coverage_kind="pilot",
            declared_work_unit_ids=(self.work.work_unit_id,),
            completed_work_unit_ids=(self.work.work_unit_id,),
            frontier_work_unit_ids=(),
            support_result_ids=(self.completed.result_id,),
            coverage_entries=((self.work.root_ordinal,
                               self.work.work_unit_id,
                               self.completed.result_id),),
            completed_root_ordinals=(self.work.root_ordinal,),
            completed_support_word_count=2,
            coefficient_attempt_ids=(attempt.attempt_id,),
            verified_positive_attempt_ids=(attempt.attempt_id,),
            decision="verified_rational_hit",
            reason="one concrete 23-term lift passed 729 equations",
        )
        self.json_roundtrip(hit, Plan9SteeringRecord.from_data)

        zero = Plan9SupportResult(self.work, True, 0, (), None)
        with self.assertRaises(Plan9RecordError):
            Plan9SteeringRecord(
                manifest_id=self.manifest.manifest_id,
                coverage_kind="complete_j1m6",
                declared_work_unit_ids=(self.work.work_unit_id,),
                completed_work_unit_ids=(self.work.work_unit_id,),
                frontier_work_unit_ids=(),
                support_result_ids=(zero.result_id,),
                coverage_entries=((self.work.root_ordinal,
                                   self.work.work_unit_id, zero.result_id),),
                completed_root_ordinals=(self.work.root_ordinal,),
                completed_support_word_count=0,
                coefficient_attempt_ids=(),
                verified_positive_attempt_ids=(),
                decision="advance_to_h7_after_complete_j1m6_miss",
                reason="one root cannot justify h=7 steering",
            )

        full_entries = tuple(
            (root, digest(f"work-{root}"), digest(f"result-{root}"))
            for root in range(7_633)
        )
        full_work_ids = tuple(sorted(entry[1] for entry in full_entries))
        full_result_ids = tuple(sorted(entry[2] for entry in full_entries))
        exact_miss = Plan9SteeringRecord(
            manifest_id=self.manifest.manifest_id,
            coverage_kind="complete_j1m6",
            declared_work_unit_ids=full_work_ids,
            completed_work_unit_ids=full_work_ids,
            frontier_work_unit_ids=(),
            support_result_ids=full_result_ids,
            coverage_entries=full_entries,
            completed_root_ordinals=tuple(range(7_633)),
            completed_support_word_count=0,
            coefficient_attempt_ids=(),
            verified_positive_attempt_ids=(),
            decision="advance_to_h7_after_complete_j1m6_miss",
            reason="all 7,633 root/work/result associations have exact count zero",
        )
        self.json_roundtrip(exact_miss, Plan9SteeringRecord.from_data)

        frontier = Plan9SupportFrontier(
            work_unit_id=self.work.work_unit_id,
            problem_sha256=self.work.problem_sha256,
            segment_sha256=digest("backend-segment"),
            exact_residual_histogram=False,
            use_permanent_prune=True,
            next_transversal_ordinal=12,
            completed_support_count=0,
            first_support_word=None,
            active_nonlinear_columns=(),
            flexible_domain_order=(),
            flexible_next_layer=0,
            states=(),
            transitions=10,
            peak_states=2,
        )
        unfinished = Plan9SupportResult(self.work, False, None, (), frontier)
        backend = Plan9SteeringRecord(
            manifest_id=self.manifest.manifest_id,
            coverage_kind="pilot",
            declared_work_unit_ids=(self.work.work_unit_id,),
            completed_work_unit_ids=(),
            frontier_work_unit_ids=(self.work.work_unit_id,),
            support_result_ids=(unfinished.result_id,),
            coverage_entries=((self.work.root_ordinal,
                               self.work.work_unit_id,
                               unfinished.result_id),),
            completed_root_ordinals=(),
            completed_support_word_count=0,
            coefficient_attempt_ids=(),
            verified_positive_attempt_ids=(),
            decision="support_backend_followup",
            reason="the exact frontier reports a width bottleneck",
        )
        self.json_roundtrip(backend, Plan9SteeringRecord.from_data)

        with self.assertRaises(Plan9RecordError):
            Plan9SteeringRecord(
                manifest_id=self.manifest.manifest_id,
                coverage_kind="pilot",
                declared_work_unit_ids=(self.work.work_unit_id,),
                completed_work_unit_ids=(self.work.work_unit_id,),
                frontier_work_unit_ids=(self.work.work_unit_id,),
                support_result_ids=(self.completed.result_id,),
                coverage_entries=((self.work.root_ordinal,
                                   self.work.work_unit_id,
                                   self.completed.result_id),),
                completed_root_ordinals=(self.work.root_ordinal,),
                completed_support_word_count=0,
                coefficient_attempt_ids=(),
                verified_positive_attempt_ids=(),
                decision="continue_j1m6_coverage",
                reason="overlapping coverage must fail before this reason matters",
            )

        dishonest = exact_miss.to_data()
        dishonest.pop("record_id")
        dishonest["coverage_kind"] = "pilot"
        with self.assertRaises(Plan9RecordError):
            Plan9SteeringRecord.from_data(dishonest)


if __name__ == "__main__":
    unittest.main()
