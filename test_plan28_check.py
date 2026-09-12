#!/usr/bin/env python3
"""Focused semantic and mutation tests for the bounded Plan-28 checker."""

from __future__ import annotations

from dataclasses import fields, replace
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import sqlite3
import unittest
from unittest.mock import patch

from plan28_analysis_records import Plan28Measurements
from plan28_bridge_records import (
    BridgeAtlas, BridgeGrammarManifest, BridgeNode, BridgeOutcome,
    BridgePresentation, ClosestFrontierRecord, FRONTIER_GUARD_ORDER,
)
from plan28_check import (
    Plan28CheckError, _atlas_payload, _catalog_payload, _decision_code,
    _family_payload, _handoff_payload, _measurement_payload,
    _outcome_payload, _relative_audit_payload, _relative_catalog_payload,
    _relative_incidence_payload, _stable, check_bridge_atlas,
    check_filtered_chart,
    check_measurements, check_paused_handoff, check_plan28_campaign,
    check_parser_controls, check_plan29_decision, check_port_catalog,
    check_relative_catalog, check_relative_incidence,
)
from plan28_fixture_data import MAX_LIVE_STATES, PLAN27_COMMIT
from plan28_handoff_records import FrozenSelector
from test_plan28_handoff import _compact_objects, _create_databases
from u3_anchor import fixed_anchor
from u3_branch import stable_digest
from u3_plan18_cover import witness_from_rank_one
from u3_plan28_analysis import decide_plan29, measure_plan28
from u3_plan28_catalog import compile_port_catalog, decoded_sector_transition
from u3_plan28_control_suite import phase3_control_suite_report
from u3_plan28_controls import (
    NONCORNER_NONSCALE_SECTORS, block26_control_report,
)
from u3_plan28_handoff import compile_paused_handoff
from u3_plan28_parser import (
    compile_filtered_chart, parser_control_reconstruction,
)
from u3_plan28_relative import (
    compile_relative_molecule_catalog, initial_demand_incidence,
)


def _namespace(row: object, **changes: object) -> SimpleNamespace:
    if hasattr(row, "__dataclass_fields__"):
        values = {field.name: getattr(row, field.name) for field in fields(row)}
    else:
        values = dict(vars(row))
    values.update(changes)
    return SimpleNamespace(**values)


def _chart_identity(
    witness: object, label: str, *, demand_id: str | None = None,
) -> BridgePresentation:
    relation_id = stable_digest(("plan28-check-chart-relation", label))
    node = BridgeNode.create(
        operation_id=relation_id, role="target_relation",
        required_terms=(witness,), produced_terms=(witness,),
    )
    return BridgePresentation.create(
        demand_id=(demand_id or stable_digest((
            "plan28-check-chart-demand", label,
        ))),
        relation_id=relation_id,
        selector_ids=(stable_digest((
            "plan28-check-chart-selector", label,
        )),), execution_nodes=(node,), execution_order=(node.node_id,),
        external_required_terms=(witness,),
        external_produced_terms=(witness,), missing_source_counter=(),
        collision_columns=(), resource_ids=(), resource_reuse=False,
        peak_weight=1, target_external_multiplicity=1,
        target_from_g=True, protected_preserved=True,
        anchor_preserved=True, r2_ready=True, execution_ready=True,
        source_ready=True, decoded_side_data_ids=(), unresolved_bag=(),
        interface_width=0,
    )


def _exact_compact_objects() -> tuple[object, object, object]:
    handoff, interfaces = _compact_objects()
    anchor = fixed_anchor()
    witness = witness_from_rank_one(
        anchor.indices[0], anchor.decomposition.terms[0],
    )
    rows = tuple({
        **row,
        "required_terms": [witness.to_data()],
        "produced_terms": [witness.to_data()],
        "required_counter": [[witness.term_sha256, 1]],
        "produced_counter": [[witness.term_sha256, 1]],
    } for row in interfaces.interfaces)
    interfaces = SimpleNamespace(**{
        **interfaces.__dict__, "interfaces": rows,
    })
    return handoff, interfaces, witness


class Plan28IndependentCheckerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.temporary = TemporaryDirectory(prefix="plan28-check-test-")
        cls.root = Path(cls.temporary.name, "campaign")
        cls.root.mkdir()
        cls.recovery = Path(cls.temporary.name, "recovery.sqlite3")
        _create_databases(cls.root, cls.recovery)
        compact, interfaces, cls.witness = _exact_compact_objects()
        cls.live_handoff = SimpleNamespace(
            **compact.__dict__, source_terms=(cls.witness,), services=(),
        )
        cls.interfaces = interfaces
        cls.handoff = compile_paused_handoff(
            compact, interfaces, campaign_root=cls.root,
            recovery_schedule_path=cls.recovery,
            partial_commit=PLAN27_COMMIT, validate_live=False,
            process_observation=("2026-09-12T10:00:00+03:00", ()),
        )
        cls.literal_handoff = SimpleNamespace(
            source_terms=(cls.witness,), services=(),
        )
        outcomes = []
        frontiers = []
        for selector in cls.handoff.selectors:
            node = BridgeNode.create(
                operation_id=selector.relation_id, role="target_relation",
                required_terms=(cls.witness,), produced_terms=(cls.witness,),
                execution_ordinal=0,
            )
            presentation = BridgePresentation.create(
                demand_id=selector.demand_id,
                relation_id=selector.relation_id,
                selector_ids=(selector.selector_id,), execution_nodes=(node,),
                execution_order=(node.node_id,), external_required_terms=(),
                external_produced_terms=(), missing_source_counter=(),
                collision_columns=(), resource_ids=(), resource_reuse=False,
                peak_weight=1, target_external_multiplicity=0,
                target_from_g=False, protected_preserved=True,
                anchor_preserved=True, r2_ready=False,
                execution_ready=True, source_ready=False,
                decoded_side_data_ids=(), unresolved_bag=(),
                interface_width=0,
            )
            guards = tuple(zip(FRONTIER_GUARD_ORDER, (
                True, True, False, True, True, True, True, True, False,
            ), strict=True))
            frontier = ClosestFrontierRecord.create(
                selector_id=selector.selector_id,
                demand_id=selector.demand_id, presentation=presentation,
                baseline_missing_counter=selector.missing_counter,
                best_missing_counter=(), baseline_relation="strict_subcounter",
                guard_vector=guards,
                first_failed_gate="target_from_designated_g",
                unresolved_witness=None, unresolved_direction=None,
                unresolved_candidate_count=0, deterministic_tie_count=1,
                grammar_boundary=False, search_exit_kind="finite_exhaustion",
                exit_metric=None, exit_limit=None, exit_observed=None,
                states_generated=1, states_merged=0, states_rejected=1,
                states_scheduled=1, states_queued=0,
                rejection_counts=(("finite_exhaustion", 1),),
            )
            frontiers.append(frontier)
            outcomes.append(BridgeOutcome.create(
                selector_id=selector.selector_id, lift_id=selector.lift_id,
                demand_id=selector.demand_id,
                disposition="algebraic_deficiency",
                reason="bounded exact frontier fails target provenance",
                bridge_ids=(), closest_frontier_id=frontier.frontier_id,
                best_missing_counter=(),
                represented_service_count=0,
                represented_service_ids_sha256=stable_digest(()),
                strictly_improves_entire_stratum=False,
                target_on_exceptional_divisor=False,
                family_wide_cokernel_separator=False,
                finite_incidence_separator=False,
                interface_width=None, states_generated=1,
                states_merged=0, states_rejected=1,
                states_scheduled=1, states_queued=0,
                rejection_counts=(("finite_exhaustion", 1),),
                retained_presentation_count=0, retention_exhausted=False,
                elapsed_milliseconds=1, peak_rss_bytes=1,
            ))
        cls.relative_catalog = compile_relative_molecule_catalog()
        grammar = BridgeGrammarManifest.create(
            role_counts={
                "target_relation": 15, "fixed_service": 0,
                "decoded_family": 0,
                "relative_molecule": len(cls.relative_catalog.bridge_nodes),
                "zero_relation": 0, "flexible_closure": 0,
            },
            maximum_supplier_nodes=3,
            maximum_causal_family_nodes=1,
            maximum_zero_relation_nodes=1,
            maximum_flexible_closure_nodes=1,
            flexible_closure_last=True,
            flexible_eligible_states=0, flexible_attempt_counts=(),
            flexible_nodes_admitted=0,
            initial_port_hit_counts=tuple(
                (role, 0) for role in sorted((
                    "fixed_service", "decoded_family", "relative_molecule",
                    "zero_relation", "flexible_closure",
                ))
            ),
            transition_role_counts=tuple(
                (role, 0) for role in sorted((
                    "fixed_service", "decoded_family", "relative_molecule",
                    "zero_relation", "flexible_closure",
                ))
            ),
        )
        cls.bridge_atlas = BridgeAtlas.create(
            handoff_id=cls.handoff.handoff_id, bridges=(),
            outcomes=tuple(sorted(outcomes, key=lambda row: row.selector_id)),
            closest_frontiers=tuple(sorted(
                frontiers, key=lambda row: row.selector_id,
            )), grammar_manifest=grammar,
            selector_count=75, state_limit=MAX_LIVE_STATES,
            retained_presentation_limit_per_demand=1_000,
            complete=True,
        )
        cls.chart = compile_filtered_chart(cls.bridge_atlas)
        cls.catalog = compile_port_catalog(literal_terms=(cls.witness,))
        cls.controls = phase3_control_suite_report()
        cls.parser_controls = parser_control_reconstruction(cls.controls)
        cls.relative_incidence = initial_demand_incidence(
            cls.relative_catalog, cls.interfaces.interfaces,
        )
        cls.measurements = measure_plan28(
            families=cls.catalog.families, decoders=cls.catalog.decoders,
            outcomes=cls.bridge_atlas.outcomes,
            bridges=cls.bridge_atlas.bridges, replays=(),
            ambiguities=cls.chart.ambiguities,
        )
        cls.decision = decide_plan29(
            cls.measurements, cls.bridge_atlas.outcomes,
            controls_complete=True, decoders_complete=True,
            checker_complete=True,
        )

    @classmethod
    def tearDownClass(cls) -> None:
        cls.temporary.cleanup()

    def test_complete_callable_checks_bounded_campaign(self) -> None:
        database_contract = tuple(
            (row.logical_name, Path(row.path).name, row.byte_count)
            for row in self.handoff.databases
        )
        science = {
            "schedule_universe": dict(next(
                row for row in self.handoff.databases
                if row.logical_name == "schedule"
            ).scientific_ids)["universe_id"],
            "schedule": dict(next(
                row for row in self.handoff.databases
                if row.logical_name == "schedule"
            ).scientific_ids)["schedule_id"],
            "presentation": dict(next(
                row for row in self.handoff.databases
                if row.logical_name == "presentations"
            ).scientific_ids)["atlas_id"],
            "presentation_universe": dict(next(
                row for row in self.handoff.databases
                if row.logical_name == "presentations"
            ).scientific_ids)["universe_id"],
            "replay": dict(next(
                row for row in self.handoff.databases
                if row.logical_name == "replay"
            ).scientific_ids)["atlas_id"],
            "analysis": dict(next(
                row for row in self.handoff.databases
                if row.logical_name == "analysis"
            ).scientific_ids)["analysis_id"],
        }
        with patch.multiple(
            "plan28_check", PLAN27_CAMPAIGN_ROOT=self.root,
            PLAN27_RECOVERY_SCHEDULE=self.recovery,
            PLAN27_DATABASES=database_contract,
            PLAN27_SCIENTIFIC_IDS=tuple(science.items()),
            PLAN27_POPULATIONS=self.handoff.populations,
            PLAN27_AUTHORITIES=self.handoff.authority_counts,
            PLAN27_REPLAY_FAILURES=self.handoff.replay_failure_counts,
            PLAN27_ANALYSIS_COUNTS=self.handoff.analysis_counts,
            EXPECTED_SERVICE_COUNT=len(self.handoff.service_ids),
        ):
            report = check_plan28_campaign(
                paused_handoff=self.handoff, live_handoff=self.live_handoff,
                literal_handoff=self.literal_handoff,
                interface_atlas=self.interfaces, catalog=self.catalog,
                relative_catalog=self.relative_catalog,
                relative_incidence=self.relative_incidence,
                controls=self.controls, bridge_atlas=self.bridge_atlas,
                parser_controls=self.parser_controls,
                replays=(), chart=self.chart, measurements=self.measurements,
                decision=self.decision,
            )
        self.assertTrue(report["passed"])
        self.assertTrue(report["complete"])
        self.assertTrue(report["metadata_only"])
        self.assertFalse(report["plan27_checker_complete"])
        self.assertEqual(report["selectors_checked"], 75)
        self.assertEqual(report["report_id"], _stable({
            key: value for key, value in report.items()
            if key != "report_id"
        }))

    def test_metadata_connections_are_immutable_and_never_population_reads(self) -> None:
        original = sqlite3.connect
        calls = []

        def tracked(database, *args, **kwargs):
            calls.append((str(database), dict(kwargs)))
            return original(database, *args, **kwargs)

        with patch("plan28_check.sqlite3.connect", tracked):
            result = check_paused_handoff(
                self.handoff, enforce_frozen_contract=False,
            )
        self.assertTrue(result["metadata_only"])
        self.assertEqual(len(calls), 6)
        self.assertTrue(all(options.get("uri") is True for _uri, options in calls))
        self.assertTrue(all("mode=ro&immutable=1" in uri
                            for uri, _options in calls))

    def test_paused_cut_is_bound_to_both_in_memory_sources(self) -> None:
        result = check_paused_handoff(
            self.handoff, live_handoff=self.live_handoff,
            interface_atlas=self.interfaces, enforce_frozen_contract=False,
        )
        self.assertEqual(result["selector_count"], 75)
        rows = list(self.interfaces.interfaces)
        rows[0] = {**rows[0], "checker_mutation": True}
        mutated = SimpleNamespace(
            **{**self.interfaces.__dict__, "interfaces": tuple(rows)}
        )
        with self.assertRaisesRegex(Plan28CheckError, "payload differs"):
            check_paused_handoff(
                self.handoff, live_handoff=self.live_handoff,
                interface_atlas=mutated, enforce_frozen_contract=False,
            )

    def test_frozen_plan27_constants_are_not_inferred_from_metadata(self) -> None:
        with self.assertRaisesRegex(Plan28CheckError, "frozen Plan-27"):
            check_paused_handoff(self.handoff)

    def test_selector_overlap_rejected_after_recomputing_outer_ids(self) -> None:
        selectors = list(self.handoff.selectors)
        demand = selectors[0].demand_id
        indices = [index for index, row in enumerate(selectors)
                   if row.demand_id == demand and row.scope != "identity"]
        first, second = indices[:2]
        source = selectors[first]
        old = selectors[second]
        replacement = FrozenSelector.create(
            relation_id=old.relation_id, demand_id=old.demand_id,
            residual_id=old.residual_id, lift_id=old.lift_id,
            scope=old.scope, first_failure=old.first_failure,
            logical_count=old.logical_count,
            missing_counter=old.missing_counter,
            cooutput_counter=old.cooutput_counter,
            original_payload_json=old.original_payload_json,
            membership_bitmap=source.membership_bitmap,
            membership_sha256=sha256(source.membership_bitmap).hexdigest(),
        )
        selectors[second] = replacement
        selectors = sorted(selectors, key=lambda row: (row.demand_id, row.selector_id))
        mutated = _namespace(self.handoff, selectors=tuple(selectors), handoff_id="")
        mutated.handoff_id = _stable(_handoff_payload(mutated))
        with self.assertRaisesRegex(Plan28CheckError, "overlap|omits"):
            check_paused_handoff(mutated, enforce_frozen_contract=False)

    def test_decoder_identity_mutation_rejected_with_recomputed_catalog_id(self) -> None:
        decoder = self.catalog.decoders[0]
        family = next(row for row in self.catalog.families
                      if row.family_id == decoder.family_id)
        block = decoder.blocks[0]
        changed_matrix = tuple(
            tuple(value * 2 for value in matrix_row)
            for matrix_row in block.matrix
        )
        changed_block = _namespace(block, matrix=changed_matrix)
        changed_decoder = _namespace(
            decoder, blocks=(changed_block, *decoder.blocks[1:]),
            decoder_sha256="0" * 64,
        )
        mini = SimpleNamespace(
            families=(family,), decoders=(changed_decoder,), decoded_nodes=(),
            term_profile_columns=(), molecule_ids=(),
            target_relation_family_ids=(), corpus_teacher={},
            fixed_service_adapter_available=True, catalog_id="",
        )
        mini.catalog_id = _stable(_catalog_payload(mini))
        with self.assertRaisesRegex(Plan28CheckError, "nonunit|identity"):
            check_port_catalog(mini)

    def test_transition_checker_preserves_the_coordinate_support_wall(
        self,
    ) -> None:
        control = decoded_sector_transition(
            NONCORNER_NONSCALE_SECTORS[0], 1,
        )
        catalog = compile_port_catalog(literal_terms=(
            *control.required_terms, *control.produced_terms,
        ))
        self.assertGreater(len(catalog.decoded_nodes), 0)
        checked = check_port_catalog(catalog)
        self.assertEqual(
            checked["transition_discovery"]["node_count"],
            len(catalog.decoded_nodes),
        )
        self.assertTrue(any(
            not row.source_exact_support or not row.target_exact_support
            for row in catalog.transition_discovery.evidence
        ))

    def test_transition_discovery_is_bound_to_the_live_witness_universe(self) -> None:
        control = decoded_sector_transition(
            NONCORNER_NONSCALE_SECTORS[0], 1,
        )
        literal = (*control.required_terms, *control.produced_terms)
        catalog = compile_port_catalog(literal_terms=literal)
        checked = check_port_catalog(
            catalog, literal_witnesses=literal, demand_witnesses=(),
        )
        self.assertGreater(checked["transition_discovery"]["node_count"], 0)
        with self.assertRaisesRegex(Plan28CheckError, "live universe"):
            check_port_catalog(
                catalog, literal_witnesses=(), demand_witnesses=(),
            )

    def test_nonconstant_factor_denominator_requires_localization(self) -> None:
        family = next(
            row for row in self.catalog.families
            if row.family_kind == "term_torus" and row.support_profile == "221"
        )
        broken_gauge = replace(family.gauge_slice, localization_divisors=())
        broken_family = replace(family, gauge_slice=broken_gauge)
        families = tuple(
            broken_family if row.family_id == family.family_id else row
            for row in self.catalog.families
        )
        mutated = _namespace(self.catalog, families=families, catalog_id="")
        mutated.catalog_id = _stable(_catalog_payload(mutated))
        with self.assertRaisesRegex(Plan28CheckError, "factor denominators"):
            check_port_catalog(mutated)

    def test_outcome_semantic_mutation_rejected_with_recomputed_ids(self) -> None:
        outcomes = list(self.bridge_atlas.outcomes)
        changed = _namespace(
            outcomes[0], disposition="budget_exhausted", outcome_id="",
        )
        changed.outcome_id = _stable(_outcome_payload(changed))
        outcomes[0] = changed
        outcomes = tuple(sorted(outcomes, key=lambda row: row.selector_id))
        atlas = _namespace(self.bridge_atlas, outcomes=outcomes, atlas_id="")
        atlas.atlas_id = _stable(_atlas_payload(atlas))
        with self.assertRaisesRegex(Plan28CheckError, "resource exhaustion"):
            check_bridge_atlas(
                self.handoff, atlas,
                literal_handoff=self.literal_handoff,
                catalog=self.catalog, relative_catalog=self.relative_catalog,
            )

    def test_ambiguity_inner_mutation_is_rejected(self) -> None:
        selector_id = self.handoff.selectors[0].selector_id
        demand_id = self.handoff.selectors[0].demand_id
        relation_id = self.handoff.selectors[0].relation_id
        nodes = tuple(BridgeNode.create(
            operation_id=relation_id, role="target_relation",
            required_terms=(self.witness,), produced_terms=(self.witness,),
            execution_ordinal=ordinal,
        ) for ordinal in (0, 1))
        bridges = tuple(BridgePresentation.create(
            demand_id=demand_id, relation_id=relation_id,
            selector_ids=(selector_id,), execution_nodes=(node,),
            execution_order=(node.node_id,), external_required_terms=(),
            external_produced_terms=(), missing_source_counter=(),
            collision_columns=(), resource_ids=(), resource_reuse=False,
            peak_weight=0, target_external_multiplicity=0,
            target_from_g=False, protected_preserved=True,
            anchor_preserved=True, r2_ready=False,
            execution_ready=False, source_ready=False,
            decoded_side_data_ids=(), unresolved_bag=(), interface_width=0,
        ) for node in nodes)
        atlas = SimpleNamespace(bridges=bridges)
        chart = compile_filtered_chart(atlas)
        self.assertEqual(len(chart.ambiguities), 1)
        check_filtered_chart(chart, atlas, ())
        ambiguity = _namespace(
            chart.ambiguities[0], exact_difference_zero=False,
            ambiguity_id="",
        )
        from plan28_check import _ambiguity_payload
        ambiguity.ambiguity_id = _stable(_ambiguity_payload(ambiguity))
        payload = {
            "schema": "plan28_filtered_chart_atlas_v1",
            "abstract_item_ids": [row.item_id for row in chart.abstract_items],
            "applicable_item_ids": [row.item_id for row in chart.applicable_items],
            "ambiguity_ids": [ambiguity.ambiguity_id],
            "rejection_counts": [list(value) for value in chart.rejection_counts],
            "generated_joins": chart.generated_joins,
            "merged_preimages": chart.merged_preimages,
            "budget_exhausted": chart.budget_exhausted,
            "state_limit": chart.state_limit,
        }
        mutated = _namespace(chart, ambiguities=(ambiguity,),
                             atlas_id=_stable(payload))
        with self.assertRaisesRegex(Plan28CheckError, "ambiguity difference"):
            check_filtered_chart(mutated, atlas, ())

    def test_shared_closest_presentation_is_one_chart_terminal(self) -> None:
        """Symmetry selectors may honestly share one semantic frontier."""

        first = self.bridge_atlas.closest_frontiers[0]
        selector_ids = tuple(
            row.selector_id for row in self.bridge_atlas.closest_frontiers[:2]
        )
        values = {
            field.name: getattr(first.presentation, field.name)
            for field in fields(first.presentation)
            if field.name != "bridge_id"
        }
        values["selector_ids"] = tuple(sorted(selector_ids))
        presentation = BridgePresentation.create(**values)
        frontiers = tuple(SimpleNamespace(
            selector_id=selector_id, presentation=presentation,
            first_failed_gate="target_from_designated_g",
            search_exit_kind="finite_exhaustion",
        ) for selector_id in selector_ids)
        atlas = SimpleNamespace(
            bridges=(), closest_frontiers=frontiers,
            outcomes=tuple(SimpleNamespace(selector_id=selector_id)
                           for selector_id in selector_ids),
        )
        chart = compile_filtered_chart(atlas)
        self.assertEqual(len(chart.abstract_items), 1)
        self.assertEqual(
            chart.abstract_items[0].preimages[0].presentation_ids,
            (presentation.bridge_id,),
        )
        check_filtered_chart(chart, atlas, ())

    def test_late_chart_exhaustion_keeps_the_complete_terminal_alphabet(
        self,
    ) -> None:
        """A join-cap exit occurs after, not instead of, terminal loading."""

        anchor = fixed_anchor()
        alternate = witness_from_rank_one(
            anchor.indices[1], anchor.decomposition.terms[1],
        )
        left = _chart_identity(self.witness, "left")
        right = _chart_identity(alternate, "right")
        retained = (left, right)
        atlas = SimpleNamespace(
            bridges=retained, closest_frontiers=(), outcomes=(),
        )
        chart = compile_filtered_chart(
            atlas, max_depth=2, state_limit=2,
        )
        self.assertTrue(chart.budget_exhausted)
        self.assertEqual(dict(chart.rejection_counts).get(
            "terminal_preimage_capacity", 0,
        ), 0)
        self.assertEqual(dict(chart.rejection_counts)[
            "preimage_capacity"
        ], 1)
        check_filtered_chart(chart, atlas, ())

    def test_terminal_and_ambiguity_capacity_exits_are_stage_typed(
        self,
    ) -> None:
        first = _chart_identity(self.witness, "terminal-cap-left")
        second = _chart_identity(self.witness, "terminal-cap-right")
        terminal_atlas = SimpleNamespace(
            bridges=(first, second), closest_frontiers=(), outcomes=(),
        )
        terminal_chart = compile_filtered_chart(
            terminal_atlas, max_depth=1, state_limit=1,
        )
        self.assertEqual(dict(terminal_chart.rejection_counts)[
            "terminal_preimage_capacity"
        ], 1)
        check_filtered_chart(terminal_chart, terminal_atlas, ())

        demand_id = stable_digest("plan28-check-ambiguity-cap-demand")
        ambiguous = tuple(
            _chart_identity(
                self.witness, f"ambiguity-cap-{index}",
                demand_id=demand_id,
            )
            for index in range(4)
        )
        ambiguity_atlas = SimpleNamespace(
            bridges=ambiguous, closest_frontiers=(), outcomes=(),
        )
        ambiguity_chart = compile_filtered_chart(
            ambiguity_atlas, max_depth=1, state_limit=4,
        )
        self.assertEqual(dict(ambiguity_chart.rejection_counts)[
            "ambiguity_capacity"
        ], 1)
        check_filtered_chart(ambiguity_chart, ambiguity_atlas, ())

    def test_chart_frontier_explanation_mutation_is_rejected(self) -> None:
        rejection = list(self.chart.rejection_counts)
        index = next(index for index, (name, _count) in enumerate(rejection)
                     if name.startswith("closest:"))
        name, count = rejection[index]
        rejection[index] = (name, count + 1)
        rejection = tuple(sorted(rejection))
        payload = {
            "schema": "plan28_filtered_chart_atlas_v1",
            "abstract_item_ids": [row.item_id
                                  for row in self.chart.abstract_items],
            "applicable_item_ids": [row.item_id
                                    for row in self.chart.applicable_items],
            "ambiguity_ids": [row.ambiguity_id
                              for row in self.chart.ambiguities],
            "rejection_counts": [list(value) for value in rejection],
            "generated_joins": self.chart.generated_joins,
            "merged_preimages": self.chart.merged_preimages,
            "budget_exhausted": self.chart.budget_exhausted,
            "state_limit": self.chart.state_limit,
        }
        mutated = _namespace(
            self.chart, rejection_counts=rejection,
            atlas_id=_stable(payload),
        )
        with self.assertRaisesRegex(Plan28CheckError, "two explanations"):
            check_filtered_chart(mutated, self.bridge_atlas, ())

    def test_measurement_mutation_rejected_after_recomputed_digest(self) -> None:
        values = {field.name: getattr(self.measurements, field.name)
                  for field in fields(self.measurements)
                  if field.name != "measurement_id"}
        values["families"] += 1
        changed = Plan28Measurements.create(**values)
        with self.assertRaisesRegex(Plan28CheckError, "measurement families"):
            check_measurements(
                changed, self.catalog, self.bridge_atlas, (), self.chart,
            )

    def test_exactly_one_decision_is_required(self) -> None:
        with self.assertRaisesRegex(Plan28CheckError, "exactly one"):
            check_plan29_decision(
                (self.decision, self.decision), self.measurements,
                self.bridge_atlas.outcomes, controls_complete=True,
                decoders_complete=True,
            )

    def test_flexible_attempt_ledger_mutation_is_rejected(self) -> None:
        from plan28_check import _grammar_manifest_payload

        grammar = _namespace(
            self.bridge_atlas.grammar_manifest,
            flexible_eligible_states=1, flexible_attempt_counts=(),
            manifest_id="",
        )
        grammar.manifest_id = _stable(_grammar_manifest_payload(grammar))
        atlas = _namespace(self.bridge_atlas, grammar_manifest=grammar,
                           atlas_id="")
        atlas.atlas_id = _stable(_atlas_payload(atlas))
        with self.assertRaisesRegex(Plan28CheckError, "flexible closure ledger"):
            check_bridge_atlas(
                self.handoff, atlas, literal_handoff=self.literal_handoff,
                catalog=self.catalog, relative_catalog=self.relative_catalog,
            )

    def test_parser_control_semantic_mutation_is_rejected(self) -> None:
        payload = dict(self.parser_controls)
        payload["recovered_decoder_count"] = 5
        payload.pop("report_sha256")
        payload["report_sha256"] = _stable(payload)
        with self.assertRaisesRegex(Plan28CheckError, "payload differs"):
            check_parser_controls(payload, self.controls, self.catalog)


class Plan28RelativeCheckerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.catalog = compile_relative_molecule_catalog()
        cls.checked = check_relative_catalog(cls.catalog)
        node = cls.catalog.bridge_nodes[0]
        cls.demand_witness = node.produced_terms[0]
        cls.cooutput_witness = node.required_terms[0]
        cls.demand_id = stable_digest(("plan28-relative-check-demand",))
        live_demand = SimpleNamespace(
            demand_id=cls.demand_id,
            missing_companions=(cls.demand_witness,),
            cooutputs=(cls.cooutput_witness,),
        )
        cls.incidences = initial_demand_incidence(
            cls.catalog, (live_demand,),
        )
        payload = json.dumps({
            "missing_companions": [cls.demand_witness.to_data()],
            "cooutputs": [cls.cooutput_witness.to_data()],
        }, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
        cls.handoff = SimpleNamespace(demands=(SimpleNamespace(
            demand_id=cls.demand_id, payload_json=payload,
        ),))

    def test_complete_relative_catalog_and_literal_incidences(self) -> None:
        self.assertEqual(self.checked["fiber_count"], 4)
        self.assertEqual(self.checked["variant_count"], 143)
        self.assertEqual(self.checked["relation_count"], 103)
        self.assertEqual(self.checked["bridge_node_count"], 206)
        self.assertEqual(self.checked["derivation_count"], 286)
        result = check_relative_incidence(
            self.handoff, self.catalog, self.incidences, self.checked,
        )
        self.assertGreater(result["incidence_count"], 0)

    def test_recomputed_relative_audit_mutation_is_rejected(self) -> None:
        audit = _namespace(
            self.catalog.audit,
            applicable_variant_count=(
                self.catalog.audit.applicable_variant_count + 1
            ), audit_id="",
        )
        audit.audit_id = _stable(_relative_audit_payload(audit))
        catalog = _namespace(self.catalog, audit=audit, catalog_id="")
        catalog.catalog_id = _stable(_relative_catalog_payload(catalog))
        with self.assertRaisesRegex(Plan28CheckError, "audit counts"):
            check_relative_catalog(catalog)

    def test_recomputed_incidence_inner_hit_mutation_is_rejected(self) -> None:
        row = self.incidences[0]
        replacement = next(
            term for node in self.catalog.bridge_nodes
            for term in node.produced_terms
            if term.term_sha256
            != row.produced_missing_terms[0].term_sha256
        )
        changed = _namespace(
            row, produced_missing_terms=(replacement,), incidence_id="",
        )
        changed.incidence_id = _stable(_relative_incidence_payload(changed))
        rows = (changed, *self.incidences[1:])
        with self.assertRaisesRegex(Plan28CheckError, "literal producer hit"):
            check_relative_incidence(
                self.handoff, self.catalog, rows, self.checked,
            )


if __name__ == "__main__":
    unittest.main()
