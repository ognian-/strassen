#!/usr/bin/env python3
"""Focused cheap tests for Plan 24's one-service ingress scheduler."""

from __future__ import annotations

from types import SimpleNamespace
import unittest

from plan24_records import ResidualDemand, SERVICE_SEAMS
from u3_branch import stable_digest
import u3_plan24_ingress as ingress


def _identifier(label: str) -> str:
    return stable_digest({"plan24-ingress-test": label})


def _witness_from_factors(column: int, factors):
    from exact_linalg import Z
    from tensor_scheme import MatrixFormat, RankOneTerm
    from u3_plan18_cover import witness_from_rank_one

    return witness_from_rank_one(
        column,
        RankOneTerm(MatrixFormat(3, 3, 3).tensor_space(Z), factors),
    )


def _literal_witness(column: int):
    from u3_compiler import compile_columns

    record = compile_columns()[column]
    factors = tuple(tuple(
        1 if support & (1 << index) else 0 for index in range(9)
    ) for support in record.factor_support_masks)
    return _witness_from_factors(column, factors)


def _named_a_m_t():
    from plan21_fixture_data import A_COLUMN, M_COLUMN, T_COLUMN

    first = (0, 0, 0, 1, 1, 0, 0, 0, 0)
    third = (1, 0, 0, 0, 0, 1, 0, 0, 0)
    a = _witness_from_factors(A_COLUMN, (
        first, (1, 0, -1, 0, 0, 0, 0, 0, 0), third,
    ))
    m = _witness_from_factors(M_COLUMN, (
        first, (0, 0, 1, 0, 0, 1, 0, 0, 0), third,
    ))
    t = _witness_from_factors(T_COLUMN, (
        first, (1, 0, 0, 0, 0, 1, 0, 0, 0), third,
    ))
    return a, m, t


def _gauge_variant(witness):
    factors = (
        tuple(-value for value in witness.factors[0]),
        tuple(-value for value in witness.factors[1]),
        witness.factors[2],
    )
    return _witness_from_factors(witness.column, factors)


def _service(label: str, required, produced):
    operation = SimpleNamespace(
        required_terms=tuple(required), produced_terms=tuple(produced),
    )
    return SimpleNamespace(
        service_id=_identifier(f"service:{label}"), operation=operation,
        source_adaptation_ids=(), provenance_ids=(),
    )


def _foundation(*services):
    atlas = SimpleNamespace(
        atlas_id=_identifier("synthetic-ingress-atlas"),
        services=tuple(services), adaptations=(), incidences=(),
    )
    return ingress.compile_ingress_foundation(atlas)


def _residual(
    label: str, missing, *, mode: str = "R_then_X",
    charges=(), protected_occurrence_ids=(), present=(),
):
    missing_rows = tuple(sorted(missing, key=lambda row: row.term_key))
    present_rows = tuple(sorted(present, key=lambda row: row.term_key))
    return ResidualDemand.create(
        attempt_id=_identifier(f"attempt:{label}"),
        pair_id=_identifier(f"pair:{label}"), mode=mode,
        arm_id=_identifier(f"arm:{label}"), failing_stage="R1_consumer",
        present_terms=present_rows, required_terms=missing_rows,
        missing_terms=missing_rows, extra_terms=(), owner_bindings=(),
        remaining_resource_ids=(), used_resource_ids=(),
        live_columns=tuple(sorted({row.column for row in present_rows})),
        forbidden_columns=(),
        protected_occurrence_ids=tuple(sorted(protected_occurrence_ids)),
        boundary_entries=(), goal_pairs=(),
        frontier_weight=len(present_rows), live_weight=len(present_rows),
        remaining_suffix_roles=(
            ("atomic_R1_X", "conditional_repair_preflight")
            if mode == "atomic"
            else ("R1_consumer", "X_chart", "conditional_repair_preflight")
        ),
        repair_required_terms=(),
        context_obstruction_charges=tuple(charges),
    )


def _occurrence(label: str, witness, *, protected=False):
    return ingress.SeamOccurrence(
        _identifier(f"occurrence:{label}"), witness,
        (f"owner:{label}",), protected,
    )


def _context(
    residual, seam: str, live, formal, *, protected=False,
    inherited_service_count=0, later_output_class_ids=(),
    circular_service_ids=(), future_inverse_effect_ids=(),
):
    occurrences = tuple(sorted((
        _occurrence(
            f"{residual.residual_id}:{seam}:{index}", witness,
            protected=protected,
        )
        for index, witness in enumerate(live)
    ), key=lambda row: (row.witness.term_key, row.occurrence_id)))
    return ingress.ServiceSeamContext.create(
        residual_id=residual.residual_id, pair_id=residual.pair_id,
        arm_id=residual.arm_id, mode=residual.mode, seam=seam,
        normal_form_id=_identifier(f"normal:{residual.residual_id}"),
        atomic_variant_id=(
            _identifier(f"variant:{residual.residual_id}")
            if residual.mode == "atomic" else None
        ),
        before_state_id=_identifier(
            f"state:{residual.residual_id}:{seam}"
        ),
        live_occurrences=occurrences, formal_hole_witness=formal,
        later_output_class_ids=tuple(sorted(set(later_output_class_ids))),
        circular_service_ids=tuple(sorted(set(circular_service_ids))),
        future_inverse_effect_ids=tuple(sorted(set(
            future_inverse_effect_ids
        ))),
        forbidden_columns=(), inherited_service_count=inherited_service_count,
        peak_weight=len(occurrences),
        source_future_id=_identifier("source-future"),
        boundary_entries=residual.boundary_entries,
        goal_pairs=residual.goal_pairs,
        remaining_resource_ids=(), used_resource_ids=(),
    )


def _schedule(residuals, contexts, foundation):
    return ingress.compile_service_schedule(
        residuals=tuple(residuals), seam_contexts=tuple(contexts),
        foundation=foundation,
        static_manifest_id=_identifier("static-manifest"),
        atomic_variant_manifest_id=_identifier("atomic-manifest"),
        residual_atlas_id=_identifier("residual-atlas"),
    )


def _success_replay(row, _context, _residual, _state, _match):
    return ingress.ReplayOutcome(
        "conditional_suffix", _identifier(f"closed:{row.row_id}"),
    )


class Plan24IngressTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.a, cls.m, cls.t = _named_a_m_t()
        cls.formal = _literal_witness(20)

    def test_candidate_union_postfilters_partial_and_records_gauge(self) -> None:
        partial = _service("partial-identity", (self.a,), (self.a,))
        provider = _service("provider", (self.t,), (self.a, self.m))
        gauge_a = _gauge_variant(self.a)
        gauge_provider = _service(
            "gauge-provider", (self.t,), (gauge_a, self.m),
        )
        foundation = _foundation(partial, provider, gauge_provider)
        residual = _residual("two-port", (self.a, self.m), present=(self.t,))
        matches, census = ingress.endpoint_candidates(
            residual, foundation.endpoint_index,
        )
        self.assertEqual(census.bucket_union_service_count, 3)
        self.assertEqual(census.full_coverage_service_count, 2)
        self.assertEqual(census.full_coverage_choice_count, 2)
        self.assertEqual(census.partial_coverage_rejected_count, 1)
        self.assertEqual(
            {row.service_id for row in matches},
            {provider.service_id, gauge_provider.service_id},
        )
        gauge_match = next(
            row for row in matches if row.service_id == gauge_provider.service_id
        )
        self.assertEqual(gauge_match.disposition, "harmless_gauge")
        self.assertEqual(len(gauge_match.gauge_adapters), 1)

    def test_guarded_exact_first_missing_wire_preserves_multiplicity(
        self,
    ) -> None:
        w0, w2 = _literal_witness(0), _literal_witness(2)
        required = (w0, w0, w0, w2)
        provider = _service(
            "guarded-source-missing-wire", required, required,
        )
        residual = _residual(
            "guarded-source-missing-wire", (w0,), present=(w0,),
        )
        context = _context(
            residual, "before_first_pair_step", (w0,), w2,
        )
        schedule = _schedule(
            (residual,), (context,), _foundation(provider),
        )
        join, trace = ingress._evaluate_service_join_detail(schedule, 0)

        self.assertEqual(join.status, "protected_context_conflict")
        self.assertEqual(trace.selected_occurrence_ids, ())
        semantic_ids = [
            row.term_sha256 for row in trace.source_missing_terms
        ]
        self.assertEqual(
            semantic_ids,
            [w0.term_sha256, w0.term_sha256, w2.term_sha256],
        )
        wire_ids = trace.to_data()["source_missing_witness_ids"]
        self.assertNotEqual(semantic_ids, sorted(semantic_ids))
        self.assertEqual(wire_ids, sorted(semantic_ids))
        self.assertEqual(wire_ids.count(w0.term_sha256), 2)

    def test_schedule_and_join_stream_are_full_input_order_invariant(
        self,
    ) -> None:
        wide = _service("order-wide", (self.t,), (self.a, self.m))
        narrow = _service("order-narrow", (self.a,), (self.a,))
        first = _residual("order-first", (self.a, self.m), present=(self.t,))
        second = _residual("order-second", (self.a,), present=(self.t,))
        first_context = _context(
            first, "before_first_pair_step", (self.t,), self.formal,
        )
        second_context = _context(
            second, "before_A_expansion", (self.t,), self.formal,
        )

        forward = _schedule(
            (first, second), (first_context, second_context),
            _foundation(wide, narrow),
        )
        reversed_inputs = _schedule(
            (second, first), (second_context, first_context),
            _foundation(narrow, wide),
        )
        self.assertEqual(forward.manifest, reversed_inputs.manifest)
        self.assertEqual(
            forward.candidate_census, reversed_inputs.candidate_census,
        )
        self.assertEqual(
            tuple(forward.descriptor_at(index) for index in range(len(forward))),
            tuple(reversed_inputs.descriptor_at(index)
                  for index in range(len(reversed_inputs))),
        )
        bindings = ingress.ExecutionBindings(
            _identifier("order-cut"), _identifier("order-contract"),
            _identifier("order-environment"),
        )
        forward_run = ingress.execute_service_schedule(
            forward, bindings=bindings, maximum_attempts=100,
            maximum_output_bytes=1 << 20,
        )
        reverse_run = ingress.execute_service_schedule(
            reversed_inputs, bindings=bindings, maximum_attempts=100,
            maximum_output_bytes=1 << 20,
        )
        self.assertEqual(forward_run.joins, reverse_run.joins)
        self.assertEqual(forward_run.join_traces, reverse_run.join_traces)
        self.assertEqual(
            forward_run.processed_prefix_digest,
            reverse_run.processed_prefix_digest,
        )

    def test_all_endpoint_gauge_choices_preserve_distinct_extras(self) -> None:
        gauge_a = _gauge_variant(self.a)
        provider = _service(
            "literal-or-gauge-extra",
            (self.a, self.t),
            (self.a, gauge_a, self.m),
        )
        foundation = _foundation(provider)
        residual = _residual(
            "literal-or-gauge-extra", (self.a, self.m), present=(self.t,),
        )

        matches, census = ingress.endpoint_candidates(
            residual, foundation.endpoint_index,
        )

        self.assertEqual(census.bucket_union_service_count, 1)
        self.assertEqual(census.full_coverage_service_count, 1)
        self.assertEqual(census.full_coverage_choice_count, 2)
        self.assertEqual(census.partial_coverage_rejected_count, 0)
        self.assertEqual(len(matches), 2)
        by_disposition = {row.disposition: row for row in matches}
        self.assertEqual(set(by_disposition), {
            "exact_literal", "harmless_gauge",
        })
        self.assertEqual(
            tuple(row.term_sha256 for row in
                  by_disposition["exact_literal"].extra_output_terms),
            (gauge_a.term_sha256,),
        )
        self.assertEqual(
            tuple(row.term_sha256 for row in
                  by_disposition["harmless_gauge"].extra_output_terms),
            (self.a.term_sha256,),
        )

        context = _context(
            residual, "before_first_pair_step", (self.t,), self.formal,
        )
        schedule = _schedule((residual,), (context,), foundation)
        self.assertEqual(len(schedule), 2)
        self.assertEqual(
            {schedule.row_at(index).produced_gauge_choice_id
             for index in range(len(schedule))},
            {row.choice_id for row in matches},
        )

        other_context = _context(
            residual, "before_A_expansion", (self.a, self.t), self.formal,
        )
        first_order = _schedule(
            (residual,), (context, other_context), foundation,
        )
        reverse_order = _schedule(
            (residual,), (other_context, context), foundation,
        )
        self.assertEqual(first_order.manifest, reverse_order.manifest)
        self.assertEqual(
            tuple(first_order.descriptor_at(index)
                  for index in range(len(first_order))),
            tuple(reverse_order.descriptor_at(index)
                  for index in range(len(reverse_order))),
        )

        # Stop exactly between the two choices at one causal seam.  The
        # inclusive cursor must name the second choice and replaying the two
        # chunks must equal a one-shot run without a skipped alternative.
        resume_context = _context(
            residual, "before_first_pair_step",
            (self.a, self.t), self.formal,
        )
        resume_schedule = _schedule(
            (residual,), (resume_context,), foundation,
        )
        bindings = ingress.ExecutionBindings(
            _identifier("multi-choice-cut"),
            _identifier("multi-choice-contract"),
            _identifier("multi-choice-environment"),
        )
        first = ingress.execute_service_schedule(
            resume_schedule, bindings=bindings,
            maximum_attempts=1, maximum_output_bytes=1 << 20,
        )
        self.assertFalse(first.complete)
        self.assertEqual(len(first.joins), 1)
        assert first.cursor is not None
        self.assertEqual(first.cursor.next_service_ordinal, 1)
        self.assertEqual(
            first.cursor.produced_gauge_choice_id,
            resume_schedule.row_at(1).produced_gauge_choice_id,
        )
        second = ingress.execute_service_schedule(
            resume_schedule, bindings=bindings,
            prior_joins=first.joins,
            prior_join_traces=first.join_traces,
            resume_cursor=first.cursor,
            maximum_attempts=1, maximum_output_bytes=1 << 20,
        )
        self.assertTrue(second.complete)
        one_shot = ingress.execute_service_schedule(
            resume_schedule, bindings=bindings,
            maximum_attempts=2, maximum_output_bytes=1 << 20,
        )
        self.assertEqual(first.joins + second.joins, one_shot.joins)
        self.assertEqual(
            first.join_traces + second.join_traces,
            one_shot.join_traces,
        )
        self.assertEqual(
            {row.schedule_row_id for row in first.joins + second.joins},
            {resume_schedule.row_at(index).row_id
             for index in range(len(resume_schedule))},
        )
        # Full-witness gauge classes retain the support column.  Therefore a
        # service with two alternative produced representatives is a complete
        # counter-level schedule family, but both coordinate applications are
        # honestly collision-degenerate rather than silently selecting one.
        self.assertEqual(
            {row.status for row in first.joins + second.joins},
            {"column_collision"},
        )

    def test_required_seam_gauge_points_from_live_to_service_literal(self) -> None:
        provider = _service("required-gauge", (self.t,), (self.a, self.m))
        foundation = _foundation(provider)
        residual = _residual(
            "required-gauge", (self.a, self.m),
            present=(_gauge_variant(self.t),),
        )
        live_t = _gauge_variant(self.t)
        context = _context(
            residual, "before_first_pair_step", (live_t,), self.formal,
        )
        schedule = _schedule((residual,), (context,), foundation)
        join = ingress.evaluate_service_join(schedule, 0)
        self.assertEqual(join.status, "suffix_replay_failure")
        expected = ingress._gauge_adapter(live_t, self.t)
        self.assertIn(expected.adapter_id, join.gauge_adapter_ids)

    def test_owner_flow_has_no_greedy_required_side_ambiguity(self) -> None:
        residual = _residual(
            "owner-ambiguity", (self.a,), present=(self.t,),
        )
        with self.assertRaisesRegex(
            ingress.Plan24IngressError, "owners, or guards",
        ):
            _context(
                residual, "before_first_pair_step",
                (self.t, self.t), self.formal,
            )

    def test_produced_endpoint_cannot_disappear_in_seam_cancellation(self) -> None:
        from u3_plan18_cover import negate_witness

        provider = _service(
            "cancelled-extra", (self.t,), (self.a, self.m),
        )
        foundation = _foundation(provider)
        residual = _residual(
            "cancelled-extra", (self.a,), present=(self.t,),
        )
        context = _context(
            residual, "before_first_pair_step",
            (self.t, negate_witness(self.m)), self.formal,
        )
        schedule = _schedule((residual,), (context,), foundation)
        join = ingress.evaluate_service_join(schedule, 0)
        self.assertEqual(join.status, "extra_output_obstruction")
        self.assertIsNone(join.after_state_id)
        self.assertTrue(join.context_conflict_ids)

    def test_zero_witness_residual_never_enters_output_index(self) -> None:
        provider = _service("provider", (self.t,), (self.a, self.m))
        foundation = _foundation(provider)
        residual = _residual(
            "zero", (), charges=("column_collision",), present=(self.t,),
        )
        matches, census = ingress.endpoint_candidates(
            residual, foundation.endpoint_index,
        )
        self.assertFalse(matches)
        self.assertTrue(census.zero_witness_excluded)
        context = _context(
            residual, "before_first_pair_step", (self.t,), self.formal,
        )
        schedule = _schedule((residual,), (context,), foundation)
        self.assertEqual(len(schedule), 0)

    def test_schedule_covers_all_six_declared_seams_without_illegal_mode(self) -> None:
        provider = _service("provider", (self.t,), (self.a, self.m))
        foundation = _foundation(provider)
        sequential = _residual(
            "sequential", (self.a, self.m), present=(self.t,),
        )
        atomic = _residual(
            "atomic", (self.a, self.m), mode="atomic", present=(self.t,),
        )
        contexts = tuple(
            _context(sequential, seam, (self.t,), self.formal)
            for seam in ingress.LEGAL_SEAMS[sequential.mode]
        ) + tuple(
            _context(atomic, seam, (self.t,), self.formal)
            for seam in ingress.LEGAL_SEAMS[atomic.mode]
        )
        schedule = _schedule((sequential, atomic), contexts, foundation)
        rows = tuple(schedule.row_at(index) for index in range(len(schedule)))
        self.assertEqual(len(rows), 9)
        self.assertEqual({row.seam for row in rows}, set(SERVICE_SEAMS))
        self.assertFalse(any(
            row.mode == "atomic" and row.seam == "between_pair_steps"
            for row in rows
        ))
        self.assertFalse(any(
            row.mode == "atomic" and row.seam == "before_first_pair_step"
            for row in rows
        ))
        self.assertFalse(any(
            row.mode != "atomic" and row.seam == "before_atomic"
            for row in rows
        ))
        self.assertEqual(schedule.manifest.seam_names, SERVICE_SEAMS)

    def test_formal_circular_and_protected_guards_are_operational(self) -> None:
        # Formal-hole binding is rejected before source readiness/circularity.
        formal_service = _service(
            "formal-identity", (self.formal,), (self.formal,),
        )
        formal_foundation = _foundation(formal_service)
        formal_residual = _residual("formal", (self.formal,), present=(self.t,))
        formal_context = _context(
            formal_residual, "before_formal_entrance", (self.t,), self.formal,
        )
        formal_schedule = _schedule(
            (formal_residual,), (formal_context,), formal_foundation,
        )
        formal_join = ingress.evaluate_service_join(formal_schedule, 0)
        self.assertEqual(formal_join.status, "protected_context_conflict")
        self.assertTrue(formal_join.context_conflict_ids)

        circular_service = _service("circular", (self.a,), (self.a,))
        circular_foundation = _foundation(circular_service)
        circular_residual = _residual("circular", (self.a,), present=(self.a,))
        circular_context = _context(
            circular_residual, "before_first_pair_step", (self.a,), self.formal,
        )
        circular_schedule = _schedule(
            (circular_residual,), (circular_context,), circular_foundation,
        )
        circular_join = ingress.evaluate_service_join(circular_schedule, 0)
        self.assertEqual(circular_join.status, "circular_dependency")
        self.assertTrue(circular_join.circular)

        explicit_cycle = _service(
            "explicit-future-inverse", (self.t,), (self.a, self.m),
        )
        explicit_foundation = _foundation(explicit_cycle)
        explicit_residual = _residual(
            "explicit-future-inverse", (self.a, self.m), present=(self.t,),
        )
        explicit_context = _context(
            explicit_residual, "before_A_expansion", (self.t,), self.formal,
            circular_service_ids=(explicit_cycle.service_id,),
        )
        explicit_schedule = _schedule(
            (explicit_residual,), (explicit_context,), explicit_foundation,
        )
        explicit_join = ingress.evaluate_service_join(explicit_schedule, 0)
        self.assertEqual(explicit_join.status, "circular_dependency")
        self.assertTrue(explicit_join.circular)

        effect_cycle = _service(
            "future-inverse-effect", (self.t,), (self.a, self.m),
        )
        effect_foundation = _foundation(effect_cycle)
        effect_residual = _residual(
            "future-inverse-effect", (self.a, self.m), present=(self.t,),
        )
        effect_context = _context(
            effect_residual, "before_A_expansion", (self.t,), self.formal,
            future_inverse_effect_ids=(ingress._service_effect_id(
                effect_cycle.operation.required_terms,
                effect_cycle.operation.produced_terms,
            ),),
        )
        effect_schedule = _schedule(
            (effect_residual,), (effect_context,), effect_foundation,
        )
        effect_join = ingress.evaluate_service_join(effect_schedule, 0)
        self.assertEqual(effect_join.status, "circular_dependency")
        self.assertTrue(effect_join.circular)

        # Merely sharing a class with a later output is not circular when the
        # service prerequisite is independently live with full multiplicity.
        source_ready = _service(
            "source-ready-later-class", (self.t,), (self.a, self.m),
        )
        source_ready_foundation = _foundation(source_ready)
        source_ready_residual = _residual(
            "source-ready-later-class", (self.a, self.m), present=(self.t,),
        )
        source_ready_context = _context(
            source_ready_residual, "before_first_pair_step", (self.t,),
            self.formal,
            later_output_class_ids=(
                ingress.full_witness_class_id(self.t),
            ),
        )
        source_ready_schedule = _schedule(
            (source_ready_residual,), (source_ready_context,),
            source_ready_foundation,
        )
        source_ready_join = ingress.evaluate_service_join(
            source_ready_schedule, 0,
        )
        self.assertNotEqual(
            source_ready_join.status, "circular_dependency",
        )

        provider = _service("protected-provider", (self.t,), (self.a, self.m))
        protected_foundation = _foundation(provider)
        protected_occurrence_id = _identifier("protected:T")
        protected_residual = _residual(
            "protected", (self.a, self.m), present=(self.t,),
            protected_occurrence_ids=(protected_occurrence_id,),
        )
        occurrence = ingress.SeamOccurrence(
            protected_occurrence_id, self.t, ("owner:protected",), True,
        )
        protected_context = ingress.ServiceSeamContext.create(
            residual_id=protected_residual.residual_id,
            pair_id=protected_residual.pair_id, arm_id=protected_residual.arm_id,
            mode=protected_residual.mode, seam="before_first_pair_step",
            normal_form_id=_identifier("normal:protected"),
            atomic_variant_id=None,
            before_state_id=_identifier("state:protected"),
            live_occurrences=(occurrence,), formal_hole_witness=self.formal,
            later_output_class_ids=(), circular_service_ids=(),
            forbidden_columns=(), inherited_service_count=0, peak_weight=1,
            source_future_id=_identifier("source-future"),
            boundary_entries=protected_residual.boundary_entries,
            goal_pairs=protected_residual.goal_pairs,
            remaining_resource_ids=(), used_resource_ids=(),
        )
        protected_schedule = _schedule(
            (protected_residual,), (protected_context,), protected_foundation,
        )
        protected_join = ingress.evaluate_service_join(protected_schedule, 0)
        self.assertEqual(protected_join.status, "protected_context_conflict")

    def test_second_service_context_is_rejected_before_scheduling(self) -> None:
        provider = _service("provider", (self.t,), (self.a, self.m))
        foundation = _foundation(provider)
        residual = _residual("second", (self.a, self.m), present=(self.t,))
        context = _context(
            residual, "before_first_pair_step", (self.t,), self.formal,
            inherited_service_count=1,
        )
        with self.assertRaisesRegex(
            ingress.Plan24IngressError, "already used one service",
        ):
            _schedule((residual,), (context,), foundation)

    def test_inclusive_cursor_identity_resume_and_output_cap(self) -> None:
        provider = _service("provider", (self.t,), (self.a, self.m))
        foundation = _foundation(provider)
        residual = _residual("cursor", (self.a, self.m), present=(self.t,))
        contexts = tuple(
            _context(residual, seam, (self.t,), self.formal)
            for seam in ingress.LEGAL_SEAMS[residual.mode]
        )
        uncovered = _residual(
            "cursor-uncovered", (self.formal,), present=(self.t,),
        )
        contexts += (_context(
            uncovered, "before_first_pair_step", (self.t,), self.formal,
        ),)
        schedule = _schedule((residual, uncovered), contexts, foundation)
        bindings = ingress.ExecutionBindings(
            _identifier("cut-atlas"), _identifier("contract-atlas"),
            _identifier("environment"),
        )
        first = ingress.execute_service_schedule(
            schedule, bindings=bindings, replay=_success_replay,
            maximum_attempts=2, maximum_output_bytes=1 << 20,
        )
        self.assertFalse(first.complete)
        self.assertIsNotNone(first.cursor)
        self.assertEqual(len(first.join_traces), len(first.joins))
        self.assertTrue(all(
            row.source_transaction_status == "committed"
            and row.selected_occurrence_ids
            and row.applied_state_id is not None
            for row in first.join_traces
        ))
        assert first.cursor is not None
        self.assertEqual(first.cursor.next_service_ordinal, 2)
        self.assertEqual(
            first.cursor.next_schedule_row_id, schedule.row_at(2).row_id,
        )
        self.assertEqual(
            set(first.cursor.retained_residual_ids),
            {residual.residual_id, uncovered.residual_id},
        )
        with self.assertRaisesRegex(
            ingress.Plan24IngressError, "stale",
        ):
            ingress.execute_service_schedule(
                schedule,
                bindings=ingress.ExecutionBindings(
                    bindings.cut_atlas_id, bindings.contract_atlas_id,
                    _identifier("wrong-environment"),
                ),
                replay=_success_replay, prior_joins=first.joins,
                prior_join_traces=first.join_traces,
                resume_cursor=first.cursor, maximum_attempts=2,
                maximum_output_bytes=1 << 20,
            )
        with self.assertRaisesRegex(
            ingress.Plan24IngressError, "joins and traces",
        ):
            ingress.execute_service_schedule(
                schedule, bindings=bindings, replay=_success_replay,
                prior_joins=first.joins, resume_cursor=first.cursor,
                maximum_attempts=2, maximum_output_bytes=1 << 20,
            )
        second = ingress.execute_service_schedule(
            schedule, bindings=bindings, replay=_success_replay,
            prior_joins=first.joins, resume_cursor=first.cursor,
            prior_join_traces=first.join_traces,
            maximum_attempts=2, maximum_output_bytes=1 << 20,
        )
        self.assertFalse(second.complete)
        assert second.cursor is not None
        first_two_chunks = first.joins + second.joins
        first_two_trace_chunks = first.join_traces + second.join_traces
        final = ingress.execute_service_schedule(
            schedule, bindings=bindings, replay=_success_replay,
            prior_joins=first_two_chunks, resume_cursor=second.cursor,
            prior_join_traces=first_two_trace_chunks,
            maximum_attempts=2, maximum_output_bytes=1 << 20,
        )
        self.assertTrue(final.complete)
        self.assertIsNone(final.cursor)

        one_shot = ingress.execute_service_schedule(
            schedule, bindings=bindings, replay=_success_replay,
            maximum_attempts=10, maximum_output_bytes=1 << 20,
        )
        split_rows = first_two_chunks + final.joins
        self.assertEqual(
            {row.join_id for row in split_rows},
            {row.join_id for row in one_shot.joins},
        )
        self.assertEqual(split_rows, one_shot.joins)
        self.assertEqual(
            final.processed_prefix_digest,
            one_shot.processed_prefix_digest,
        )

        row_cap = max(
            ingress._join_size(join, trace)
            for join, trace in zip(
                one_shot.joins, one_shot.join_traces,
            )
        )
        byte_prefix = ()
        byte_trace_prefix = ()
        byte_cursor = None
        byte_chunks = []
        while True:
            chunk = ingress.execute_service_schedule(
                schedule, bindings=bindings, replay=_success_replay,
                prior_joins=byte_prefix, resume_cursor=byte_cursor,
                prior_join_traces=byte_trace_prefix,
                maximum_attempts=10, maximum_output_bytes=row_cap,
            )
            self.assertLessEqual(chunk.serialized_output_bytes, row_cap)
            self.assertEqual(
                chunk.serialized_output_bytes,
                sum(ingress._join_size(join, trace)
                    for join, trace in zip(
                        chunk.joins, chunk.join_traces,
                    )),
            )
            byte_chunks.append(chunk)
            byte_prefix += chunk.joins
            byte_trace_prefix += chunk.join_traces
            if chunk.complete:
                break
            self.assertTrue(chunk.joins)
            assert chunk.cursor is not None
            byte_cursor = chunk.cursor
        self.assertGreater(len(byte_chunks), 1)
        self.assertEqual(byte_prefix, one_shot.joins)
        self.assertEqual(
            byte_chunks[-1].processed_prefix_digest,
            one_shot.processed_prefix_digest,
        )

        hostile = object.__new__(type(first))
        for name in first.__dataclass_fields__:
            if name == "result_id":
                continue
            object.__setattr__(hostile, name, getattr(first, name))
        object.__setattr__(hostile, "complete", True)
        object.__setattr__(hostile, "cursor", None)
        object.__setattr__(
            hostile, "result_id", stable_digest(hostile._payload()),
        )
        with self.assertRaisesRegex(
            ingress.Plan24IngressError, "stale, skipped|chunk",
        ):
            hostile.__post_init__()

        output_stopped = ingress.execute_service_schedule(
            schedule, bindings=bindings, replay=_success_replay,
            maximum_attempts=10, maximum_output_bytes=1,
        )
        self.assertFalse(output_stopped.complete)
        assert output_stopped.cursor is not None
        self.assertEqual(output_stopped.cursor.stop_reason, "output_byte_cap")
        self.assertEqual(output_stopped.cursor.next_service_ordinal, 0)
        self.assertFalse(output_stopped.joins)


if __name__ == "__main__":
    unittest.main()
