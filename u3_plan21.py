#!/usr/bin/env python3
"""Coordinator for Plan 21's named boundary-fiber constructor campaign.

``manifest`` and ``status`` are intentionally producer-free.  The measured
``report`` and definitive ``check`` run only in the documented read-only
``apoly`` environment and are assembled lazily from the exact grammar,
boundary, context, and independent-checker layers.
"""

from __future__ import annotations

import argparse
from functools import lru_cache
import json
import os
from pathlib import Path
from typing import Callable, Mapping

from u3_branch import stable_digest


PLAN21_SCHEMA_VERSION = 1

SOURCE_FUTURE_ID = (
    "00073c6b5abf48f49c978f01c16454c8e873d2a84ece326856a335e271f4d29a"
)
SOURCE_COMPONENT_ID = (
    "7a83d0bc23ef910d58966ffd9a0f542d67fc4d320f4bf00b02ce88a4b9a28684"
)
TARGET_TRANSPORT_ID = (
    "0b3324256e5481cc2f822f7cdbbd6b9a9e159d26a8a6c233f6a7853aaeafb79a"
)
REPAIR_DIRECTION_ID = (
    "86ec7b1ff8f653df2469c934acd82017a4b176b6e5540526a40e7105fb51a704"
)
A_WITNESS_ID = (
    "1bdda8ff349c5223b8afc4a289cf0b3c124c0356cc47e360e696962323cfb1e2"
)
M_WITNESS_ID = (
    "432ac15c9b72506918a6c5235b76b0099fed15bd38c9fb7b84d975dc98c923b3"
)
T_WITNESS_ID = (
    "2618081b881117eb4b9cf87c6d7a6ba9728977a71888cd8bee6adfb361e73206"
)

MAX_OPEN_LEAVES = 3
MAX_ZERO_SUBSTITUTIONS = 2
MAX_EXTERNAL_JUNCTIONS = 8
MAX_COORDINATE_WEIGHT = 32
MAX_ABSTRACT_ITEMS = 100_000
MAX_COORDINATE_ITEMS = 50_000
MAX_GENERATED_ATTEMPTS = 500_000
MAX_NORMAL_FORM_REPLAYS = 25_000
MAX_MICROCLOSURE_STATES = 50_000
MAX_MICROCLOSURE_ATTEMPTS = 250_000
MAX_SERIALIZED_OUTPUT_BYTES = 1 << 30

APOLY_COMMAND = (
    "/home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly "
    "python -B -m unittest -v test_plan21_apoly.py"
)
APOLY_REPORT_COMMAND = (
    "/home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly "
    "python -B u3_plan21.py report"
)


class Plan21CoordinatorError(ValueError):
    """A frozen input, measured layer, or steering claim changed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan21CoordinatorError(message)


def _mapping(value: object, label: str) -> Mapping[str, object]:
    _require(isinstance(value, Mapping), f"{label} is not a mapping")
    return value


def _valid_digest(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _bound_digest(value: Mapping[str, object], key: str, label: str) -> None:
    supplied = value.get(key)
    _require(_valid_digest(supplied), f"{label} digest is malformed")
    payload = {name: row for name, row in value.items() if name != key}
    _require(supplied == stable_digest(payload),
             f"{label} digest does not bind its payload")


def manifest_report() -> dict[str, object]:
    """Return the finite contract without importing a producer module."""

    payload: dict[str, object] = {
        "kind": "plan21_manifest",
        "schema_version": PLAN21_SCHEMA_VERSION,
        "status": "frozen_finite_contract",
        "active_family": "named_owner_preserving_boundary_fiber",
        "named_locus": {
            "source_future_id": SOURCE_FUTURE_ID,
            "source_component_id": SOURCE_COMPONENT_ID,
            "target_transport_id": TARGET_TRANSPORT_ID,
            "repair_direction_id": REPAIR_DIRECTION_ID,
            "A_witness_id": A_WITNESS_ID,
            "m_witness_id": M_WITNESS_ID,
            "T_witness_id": T_WITNESS_ID,
            "source_weight": 25,
            "target_shadow_cells": [288, 293, 369],
            "target_boundary_cells": [261, 288, 293, 342, 347, 369],
        },
        "expected": {
            "directed_relation_count": 516,
            "terminal_shelf_count": 138,
            "open_transport_count": 96,
            "foundation_exact_directed_scc_size": 38,
            "foundation_exact_directed_scc_live_count": 1,
            "foundation_exact_directed_scc_grounded_term_count": 16,
            "foundation_and_closure_term_count": 66,
            "foundation_and_closure_new_layer_counts": [32, 4, 5, 0],
            "z1_zero_relation_count": 20_736,
            "z2_learned_zero_relation_count": 10_244,
            "z2_total_zero_relation_count": 30_980,
            "plan15_production_count": 29_682,
            "zero_closure_term_count": 726,
            "zero_closure_new_layer_counts": [
                9, 78, 97, 200, 185, 108, 18, 5, 1, 0,
            ],
            "source_ready_z1_operation_count": 5,
            "source_ready_z1_applied_count": 4,
            "source_ready_z1_collision_blocked_count": 1,
            "source_ready_z2_learned_operation_count": 0,
            "source_ready_strict_V_repair_count": 0,
            "open_presentation_count": 8_946,
            "primitive_open_count": 531,
            "plan14_open_variant_count": 8_319,
            "open_boundary_class_count": 531,
            "target_boundary_presentation_count": 35,
            "target_boundary_kind_counts": {
                "primitive_open": 1,
                "plan14_open_variant": 32,
                "junction_transport": 2,
            },
            "same_boundary_pair_count": 595,
            "target_relative_comparison_count": 34,
            "target_relative_one_source_hole_count": 1,
            "target_relative_multiple_source_hole_count": 33,
            "signed_three_leaf_equation_count": 564_984,
            "signed_three_leaf_solution_count": 0,
            "constructor_proposal_count": 3_529,
            "constructor_normal_form_replay_count": 2_848,
            "constructor_abstract_equality_count": 684,
            "constructor_ambiguity_derivation_count": 3_887,
            "constructor_inherited_alias_count": 3,
            "constructor_nonalias_abstract_count": 681,
            "constructor_coordinate_attempt_count": 681,
            "constructor_coordinate_applicable_count": 0,
            "constructor_outcome_counts": {
                "ambiguity": 1_327,
                "coordinate_blocked": 681,
                "known_alias_rejected": 3,
                "new_equality": 651,
                "target_multiplicity_rejected": 870,
            },
            "constructor_block_reason_counts": {
                "required_exact_source_absent": 394,
                "required_exact_source_partial": 219,
                "repeated_required_endpoint_not_coordinate_applicable": 66,
                "repeated_produced_endpoint_collision": 2,
            },
            "constructor_missing_required_cardinality_counts": {
                "0": 3, "1": 4, "2": 27, "3": 76,
                "4": 227, "5": 113, "6": 234,
            },
            "constructor_one_missing_witness_count": 4,
            "constructor_minimal_missing_column": 61_258,
            "constructor_minimal_missing_operand_id": (
                "96f7d51da9f1909765cffa2778d2e4bc87668c71c7eae88b8c38217cd1d00bad"
            ),
            "constructor_minimal_missing_term_sha256": (
                "7f8b17c141cae0251a39ad77b53b09e6f1a4afe10e2773743b68fb4e5c694ddb"
            ),
            "next_context_open_incidence_count": 0,
            "next_context_zero_incidence_count": 8,
            "next_context_zero_required_incidence_count": 4,
            "next_context_zero_produced_incidence_count": 4,
            "next_context_termkey_factor_mismatch_count": 0,
            "next_context_A_cut_incidence_count": 1,
            "next_context_inverse_pair_count": 4,
            "next_context_grounded_supplier_count": 0,
            "next_context_target_independent_producer_ids": [
                "1b5d4c84059130fe6e46824e76395ddbb6f26b60ca06efc45235da3602e44108",
                "f375f54b395c052b6d56e50383ef6aa4b3006193e7ded0ee268d9cf4bf2bd051",
            ],
            "next_context_target_independent_missing_witness_ids": [
                "8e01a3236eff72dc2065dcdab8815ac15ede93a452453036bcc5b5dc64453457",
                "d6029da89ea9a04a68df9c3b2e6e5d479dda9c6f6f06fd5853110830727721a7",
            ],
            "next_context_signed_k4_vertex_count": 4,
            "next_context_signed_k4_edge_count": 6,
            "next_context_signed_k4_edge_witness_count": 12,
            "next_context_signed_k4_face_count": 4,
            "next_context_signed_k4_face_family_count": 16,
            "next_context_signed_k4_oriented_operation_count": 32,
            "next_context_signed_k4_pinned_family_count": 8,
            "next_context_signed_k4_flat_sector_count": 8,
            "next_context_signed_k4_pinned_sector_count": 2,
            "next_context_signed_k4_macro_direct_operation_count": 0,
            "next_context_signed_k4_source_expansion_operation_id": (
                "937c02851711781fbb7b14fc7764d5fb1cfaa6c872eef80a8b6681deb9171dcf"
            ),
            "next_context_action": (
                "materialize_owner_valid_repair_compatible_X_at_pinned_k4_interface"
            ),
            "A_plan15_producer_count": 15,
            "T_plan15_producer_count": 4,
            "equations_per_exact_replay": 729,
            "setup_sha256": (
                "477ec49d8a6576f75c4df70f4a80d4d5c2bf3f3993cc575c13d390d6d07eb956"
            ),
        },
        "caps": {
            "open_leaves": MAX_OPEN_LEAVES,
            "zero_substitutions": MAX_ZERO_SUBSTITUTIONS,
            "external_junctions": MAX_EXTERNAL_JUNCTIONS,
            "coordinate_weight": MAX_COORDINATE_WEIGHT,
            "abstract_items": MAX_ABSTRACT_ITEMS,
            "coordinate_items": MAX_COORDINATE_ITEMS,
            "generated_attempts": MAX_GENERATED_ATTEMPTS,
            "normal_form_replays": MAX_NORMAL_FORM_REPLAYS,
            "microclosure_states": MAX_MICROCLOSURE_STATES,
            "microclosure_attempts": MAX_MICROCLOSURE_ATTEMPTS,
        },
        "scope_guards": {
            "raw_open_presentation_is_coordinate_operation": False,
            "termkey_without_factor_witness_is_application": False,
            "projected_scc_is_grounded_derivation": False,
            "known_external_alias_is_new_family": False,
            "hroot_saturation_before_literal_success": False,
            "global_rank23_absence_claimed": False,
            "global_generation_or_confluence_claimed": False,
            "neighbor_access": "read_only",
            "install_fetch_or_upgrade_allowed": False,
        },
        "commands": {
            "independent_tests": APOLY_COMMAND,
            "measured_report": APOLY_REPORT_COMMAND,
        },
        "producer_started": False,
    }
    payload["manifest_sha256"] = stable_digest(payload)
    return payload


def status_report() -> dict[str, object]:
    """Return cheap readiness without importing any producer."""

    manifest = manifest_report()
    return {
        "kind": "plan21_status",
        "status": "ready_frozen_contract",
        "manifest_sha256": manifest["manifest_sha256"],
        "producer_started": False,
    }


def _inside_apoly() -> bool:
    name = os.environ.get("CONDA_DEFAULT_ENV")
    prefix = Path(os.environ.get("CONDA_PREFIX", ""))
    return name == "apoly" or (prefix.name == "apoly" and prefix.exists())


def _apoly_reporter() -> Callable[..., dict[str, object]]:
    """Fail before producer imports outside the documented runtime."""

    _require(
        _inside_apoly(),
        "Plan-21 report/check requires the documented read-only apoly "
        f"runtime; run: {APOLY_REPORT_COMMAND}",
    )
    import plan21_apoly_check as checker

    return checker.apoly_report


def _decision(report: Mapping[str, object]) -> str:
    """Choose exactly one Plan-22 scope in plan-21.md priority order."""

    effect = report.get("effect")
    if isinstance(effect, Mapping):
        if (effect.get("closed_target") is True
                and effect.get("result_weight", 99) <= 23):
            return "plan22_validate_and_classify_exact_rank_le_23_hit"
    chart = _mapping(report.get("chart"), "constructor chart")
    microclosure = report.get("microclosure")
    if chart.get("cursor") is not None or (
        isinstance(microclosure, Mapping) and microclosure.get("cursor") is not None
    ):
        return "plan22_resume_exact_constructor_or_microclosure_cursor"
    if isinstance(effect, Mapping) and effect.get("strict_old_V_repair") is True:
        if effect.get("result_weight", 99) <= 25:
            return "plan22_develop_owner_preserving_repair_family"
        return "plan22_find_economy_edge_paying_repair_price"
    if chart.get("nonalias_abstract_count", 0) \
            and not chart.get("applicable_item_count", 0):
        return "plan22_lift_named_constructor_context_obstruction"
    if chart.get("applicable_item_count", 0) and chart.get(
        "selection_status"
    ) in {"selected_replay_blocked", "selected_replay_complete"}:
        return "plan22_select_next_reduced_registered_direction"
    zero = _mapping(report.get("zero_closures"), "zero closures")
    if zero.get("first_grounding_tier") == "Z2":
        return "plan22_develop_shortest_learned_relation_component"
    if chart.get("status") == "complete":
        return "plan22_target_restricted_relative_S2_shell_for_A_cut"
    return "plan22_preserve_unknown_constructor_frontier"


def _validate_measured_layers(
    *, bindings: Mapping[str, object], quotient: Mapping[str, object],
    zero: Mapping[str, object], source_ready: Mapping[str, object],
    boundary: Mapping[str, object], chart: Mapping[str, object],
    next_context: Mapping[str, object],
) -> None:
    """Bind the compact report to the complete finite populations."""

    expected = _mapping(manifest_report().get("expected"), "manifest expected")
    _require(
        bindings.get("source_future_id") == SOURCE_FUTURE_ID
        and bindings.get("source_weight") == 25
        and bindings.get("factor_identity_replays") is True,
        "named source/factor-line report changed",
    )
    _require(
        quotient.get("operation_count")
        == expected["directed_relation_count"]
        + expected["terminal_shelf_count"]
        and quotient.get("named_scc_term_count")
        == expected["foundation_exact_directed_scc_size"]
        and quotient.get("named_scc_live_term_count")
        == expected["foundation_exact_directed_scc_live_count"]
        and quotient.get("projected_named_scc_grounded_term_count")
        == expected["foundation_exact_directed_scc_grounded_term_count"]
        and quotient.get("foundation_and_fixed_term_count")
        == expected["foundation_and_closure_term_count"]
        and quotient.get("foundation_and_layer_counts")
        == expected["foundation_and_closure_new_layer_counts"]
        and quotient.get("novel_normal_form_count") == 0,
        "constructor absorption quotient changed",
    )
    z1 = _mapping(zero.get("z1"), "Z1 closure")
    z2 = _mapping(zero.get("z2"), "Z2 closure")
    _require(
        z1.get("operation_count") == expected["z1_zero_relation_count"]
        and z2.get("new_operation_count")
        == expected["z2_learned_zero_relation_count"]
        and z2.get("operation_count")
        == expected["z2_total_zero_relation_count"]
        and z1.get("fixed_term_count") == z2.get("fixed_term_count")
        == expected["zero_closure_term_count"]
        and z1.get("layer_counts") == z2.get("layer_counts")
        == expected["zero_closure_new_layer_counts"]
        and zero.get("z2_adds_reached_terms") is False,
        "Z1/Z2 closure report changed",
    )
    _require(
        source_ready.get("z1_count")
        == expected["source_ready_z1_operation_count"]
        and source_ready.get("z1_applied_count")
        == expected["source_ready_z1_applied_count"]
        and source_ready.get("z2_learned_count")
        == expected["source_ready_z2_learned_operation_count"],
        "source-ready coordinate replay changed",
    )
    k4_expansion_rows = tuple(
        row for row in source_ready.get("z1", ())
        if row.get("candidate_id")
        == expected["next_context_signed_k4_source_expansion_operation_id"]
    )
    _require(
        len(k4_expansion_rows) == 1
        and k4_expansion_rows[0].get("applied") is True
        and _mapping(
            k4_expansion_rows[0].get("effect"),
            "signed K4 source expansion effect",
        ).get("source_weight") == 25
        and _mapping(
            k4_expansion_rows[0].get("effect"),
            "signed K4 source expansion effect",
        ).get("result_weight") == 26
        and _mapping(
            k4_expansion_rows[0].get("effect"),
            "signed K4 source expansion effect",
        ).get("peak_weight") == 28
        and _mapping(
            k4_expansion_rows[0].get("protected"),
            "signed K4 source expansion protected disposition",
        ).get("m_lost") is True,
        "named m+ to R1-/R2+ source replay changed",
    )
    signed = _mapping(
        boundary.get("signed_boundary_census"), "signed boundary census",
    )
    _require(
        boundary.get("open_presentation_count")
        == expected["open_presentation_count"]
        and boundary.get("boundary_class_count")
        == expected["open_boundary_class_count"]
        and boundary.get("target_presentation_count")
        == expected["target_boundary_presentation_count"]
        and boundary.get("comparison_count")
        == expected["same_boundary_pair_count"]
        and boundary.get("target_relative_comparison_count")
        == expected["target_relative_comparison_count"]
        and signed.get("scheduled_equation_count")
        == expected["signed_three_leaf_equation_count"]
        and len(signed.get("solutions", ()))
        == expected["signed_three_leaf_solution_count"],
        "target boundary atlas report changed",
    )
    _require(
        chart.get("complete") is True and chart.get("cursor") is None
        and chart.get("proposal_count")
        == expected["constructor_proposal_count"]
        and chart.get("normal_form_replay_count")
        == expected["constructor_normal_form_replay_count"]
        and chart.get("abstract_item_count")
        == expected["constructor_abstract_equality_count"]
        and chart.get("ambiguity_replay_count")
        == expected["constructor_ambiguity_derivation_count"]
        and chart.get("nonalias_abstract_count")
        == expected["constructor_nonalias_abstract_count"]
        and chart.get("coordinate_attempt_count")
        == expected["constructor_coordinate_attempt_count"]
        and chart.get("applicable_item_count")
        == expected["constructor_coordinate_applicable_count"]
        and dict(chart.get("outcome_counts", ()))
        == expected["constructor_outcome_counts"]
        and chart.get("alias_attempt_count")
        == expected["constructor_inherited_alias_count"]
        and chart.get("blocked_reason_histogram")
        == expected["constructor_block_reason_counts"]
        and {
            str(key): value for key, value in _mapping(
                chart.get("missing_required_cardinality_histogram"),
                "missing-required histogram",
            ).items()
        } == expected["constructor_missing_required_cardinality_counts"]
        and len(chart.get("one_hole_obstructions", ()))
        == expected["constructor_one_missing_witness_count"]
        and chart.get("selected_item_id") is None
        and chart.get("selected_effect") is None
        and chart.get("selection_status")
        == "no_nonalias_coordinate_applicable",
        "bounded constructor chart report changed",
    )
    for row in chart.get("one_hole_obstructions", ()):
        operands = row.get("missing_required_operands", ())
        _require(
            len(operands) == 1
            and operands[0].get("witness_id")
            == expected["constructor_minimal_missing_operand_id"]
            and operands[0].get("term", (None,))[0]
            == expected["constructor_minimal_missing_column"],
            "one-hole chart obstruction changed factor witness",
        )
    obstruction = _mapping(
        next_context.get("obstruction"), "next-context obstruction",
    )
    signed_k4 = _mapping(
        next_context.get("signed_k4_context"), "signed K4 context",
    )
    signed_k4_macro = _mapping(
        signed_k4.get("derived_critical_pair_macro"),
        "signed K4 derived critical-pair macro",
    )
    _bound_digest(next_context, "steering_sha256", "next-context steering")
    _require(
        next_context.get("schema") == "plan21_next_context_steering_v4"
        and next_context.get("decision") == "E"
        and next_context.get("obstruction_operand_id")
        == expected["constructor_minimal_missing_operand_id"]
        and obstruction.get("term_sha256")
        == expected["constructor_minimal_missing_term_sha256"]
        and len(next_context.get("chart_rows", ()))
        == expected["constructor_one_missing_witness_count"]
        and next_context.get("minimal_item_id")
        == chart.get("minimal_blocked_obstruction", {}).get(
            "abstract_item_id"
        )
        and next_context.get("nonalias_chart_count")
        == expected["constructor_nonalias_abstract_count"]
        and next_context.get("open_presentation_count")
        == expected["open_presentation_count"]
        and next_context.get("zero_operation_count")
        == expected["z2_total_zero_relation_count"]
        and len(next_context.get("open_incidences", ()))
        == expected["next_context_open_incidence_count"]
        and len(next_context.get("zero_incidences", ()))
        == expected["next_context_zero_incidence_count"]
        and all(
            row.get("kind") == "Z1"
            for row in next_context.get("zero_incidences", ())
        )
        and sum(
            row.get("side") == "required"
            for row in next_context.get("zero_incidences", ())
        ) == expected["next_context_zero_required_incidence_count"]
        and sum(
            row.get("side") == "produced"
            for row in next_context.get("zero_incidences", ())
        ) == expected["next_context_zero_produced_incidence_count"]
        and len(next_context.get("termkey_factor_mismatch_ids", ()))
        == expected["next_context_termkey_factor_mismatch_count"]
        and len(next_context.get("a_cut_operation_ids", ()))
        == expected["next_context_A_cut_incidence_count"]
        and next_context.get("zero_interface_pair_count")
        == expected["next_context_inverse_pair_count"]
        and next_context.get("grounded_zero_supplier_count")
        == expected["next_context_grounded_supplier_count"]
        and next_context.get("target_independent_zero_producer_ids")
        == expected["next_context_target_independent_producer_ids"]
        and sorted(
            row["missing_prerequisites"][0]["term_sha256"]
            for row in next_context.get("zero_interface_pairs", ())
            if row.get("target_independent_at_immediate_cut") is True
        ) == expected["next_context_target_independent_missing_witness_ids"]
        and len(signed_k4.get("middle_vertices", ()))
        == expected["next_context_signed_k4_vertex_count"]
        and len(signed_k4.get("edges", ()))
        == expected["next_context_signed_k4_edge_count"]
        and signed_k4.get("edge_witness_count")
        == expected["next_context_signed_k4_edge_witness_count"]
        and signed_k4.get("face_count")
        == expected["next_context_signed_k4_face_count"]
        and signed_k4.get("registered_face_family_count")
        == expected["next_context_signed_k4_face_family_count"]
        and signed_k4.get("registered_oriented_operation_count")
        == expected["next_context_signed_k4_oriented_operation_count"]
        and signed_k4.get("pinned_face_family_count")
        == expected["next_context_signed_k4_pinned_family_count"]
        and signed_k4.get("flat_sector_count")
        == expected["next_context_signed_k4_flat_sector_count"]
        and signed_k4.get("pinned_flat_sector_count")
        == expected["next_context_signed_k4_pinned_sector_count"]
        and signed_k4_macro.get("literal_registry_operation_count")
        == expected["next_context_signed_k4_macro_direct_operation_count"]
        and signed_k4_macro.get("source_expansion_operation_id")
        == expected["next_context_signed_k4_source_expansion_operation_id"]
        and [row.get("term_count_trace")
             for row in signed_k4_macro.get("forward_paths", ())]
        == [[2, 1, 2], [2, 3, 2]]
        and signed_k4_macro.get("owner_transport_path_dependent") is True
        and signed_k4_macro.get("authorizes_coordinate_application") is False
        and signed_k4.get("complete_k4_support") is True
        and signed_k4.get("complete_literal_face_registry") is True
        and signed_k4.get("operational_switching_quotient_authorized") is False
        and next_context.get("next_action")
        == expected["next_context_action"]
        and next_context.get("authorizes_coordinate_application") is False
        and next_context.get("authorizes_shell_expansion") is False
        and next_context.get("new_shell_expanded") is False,
        "Decision-E next-context steering changed",
    )


@lru_cache(maxsize=1)
def steering_report() -> dict[str, object]:
    """Run the measured campaign.  Patched once producer APIs are loaded."""

    _apoly_reporter()
    # Imports stay here so manifest/status remain producer-free.  The concrete
    # composition is deliberately filled by the integration phase after the
    # independently developed layers publish their stable public APIs.
    from plan21_environment import environment_snapshot
    from u3_plan21_grammar import (
        compile_constructor_quotient, compile_named_bindings,
        compile_next_context_steering, compile_zero_closures,
    )
    from u3_plan21_context import (
        compile_protected_owner_ledger, replay_source_ready_zero_relations,
    )
    from u3_plan21_boundary import compile_boundary_atlas
    from u3_plan21_search import run_constructor_chart
    from u3_plan21_orbits import compile_post_hit_orbit

    environment_before = environment_snapshot()
    bindings_object = compile_named_bindings()
    quotient_object = compile_constructor_quotient()
    zero_object = compile_zero_closures()
    owner_object = compile_protected_owner_ledger()
    source_ready_object = replay_source_ready_zero_relations()
    boundary_object = compile_boundary_atlas()
    chart_object = run_constructor_chart(
        boundary_object, zero_closures=zero_object,
        bindings=bindings_object, owner_ledger=owner_object,
    )
    # Bind the Decision-E handoff to the live, completed chart rather than
    # compiling a detached post-hoc hint.
    next_context_object = compile_next_context_steering(chart_object)

    bindings = bindings_object.to_data(include_literals=False)
    quotient = quotient_object.to_data(include_rows=False)
    zero = zero_object.to_data(include_rows=False)
    owner = owner_object.to_data(include_trace=False)
    source_ready = source_ready_object.to_data(include_trace=False)
    boundary = boundary_object.to_data(
        include_open_rows=False, include_comparisons=False,
    )
    chart = chart_object.to_data(include_items=False)
    next_context = next_context_object.to_data()
    _validate_measured_layers(
        bindings=bindings, quotient=quotient, zero=zero,
        source_ready=source_ready, boundary=boundary, chart=chart,
        next_context=next_context,
    )
    effect_object = getattr(chart_object, "selected_effect", None)
    effect = (None if effect_object is None
              else effect_object.to_data(include_trace=False))
    # An applied-but-inert or blocked sequential replay is not a passing
    # representative and must not cross the post-hit symmetry gate.
    orbit_input = (
        effect_object
        if getattr(effect_object, "strict_old_v_repair", False) is True
        else None
    )
    orbit_object = compile_post_hit_orbit(orbit_input)

    reporter = _apoly_reporter()
    independent = reporter(
        bindings=bindings_object,
        constructor_quotient=quotient_object,
        zero_closures=zero_object,
        owner_ledger=owner_object,
        source_ready_replay=source_ready_object,
        boundary_atlas=boundary_object,
        chart_result=chart_object,
        next_context_steering=next_context_object,
        effect_result=effect_object,
        environment_before=environment_before,
    )
    independent_next_context = _mapping(
        independent.get("next_context_steering"),
        "independent next-context steering",
    )
    independent_k4 = _mapping(
        independent_next_context.get("signed_k4_context"),
        "independent signed K4 context",
    )
    macro_repair_gate = _mapping(
        independent_k4.get("macro_repair_gate"),
        "independent signed K4 macro repair gate",
    )
    closure_authority = _mapping(
        independent_k4.get("closure_authority"),
        "independent signed K4 closure authority",
    )
    _require(
        macro_repair_gate.get("chart_residual_disposition_resolved") is True
        and macro_repair_gate.get("chart_row_count") == 4
        and {
            row.get("disposition")
            for row in macro_repair_gate.get("chart_rows", ())
        } == {"retained_R1_minus_then_repair_duplicate"}
        and all(row.get("produces_named_T") is True
                for row in macro_repair_gate.get("chart_rows", ()))
        and macro_repair_gate.get(
            "authorizes_macro_coordinate_application"
        ) is False
        and closure_authority.get("all_registered_direction_count") == 32
        and closure_authority.get("contraction_direction_count") == 16
        and _mapping(
            closure_authority.get("named_state_sequential_replay"),
            "independent signed K4 source replay",
        ).get("operation_id")
        == "937c02851711781fbb7b14fc7764d5fb1cfaa6c872eef80a8b6681deb9171dcf",
        "independent signed K4 scientific handoff changed",
    )
    payload: dict[str, object] = {
        "kind": "plan21_boundary_fiber_constructor_campaign",
        "status": chart.get("status"),
        "manifest_sha256": manifest_report()["manifest_sha256"],
        "bindings": bindings,
        "constructor_quotient": quotient,
        "zero_closures": zero,
        "owner_ledger": owner,
        "source_ready_replay": source_ready,
        "boundary_atlas": boundary,
        "chart": chart,
        "next_context_steering": next_context,
        "pinned_k4_macro_repair_gate": macro_repair_gate,
        "signed_k4_closure_authority": closure_authority,
        "effect": effect,
        "post_hit_orbit": orbit_object.to_data(),
        "microclosure": None,
        "independent_acceptance": independent,
        "raw_open_presentation_promoted": False,
        "termkey_only_application_promoted": False,
        "known_alias_promoted": False,
        "global_rank23_absence_claimed": False,
        "producer_started": True,
    }
    payload["decision"] = _decision(payload)
    payload["decision_count"] = 1
    payload["report_sha256"] = stable_digest(payload)
    return payload


def check_report(report: Mapping[str, object] | None = None) -> dict[str, object]:
    """Regenerate and validate the measured result."""

    _apoly_reporter()
    steering_report.cache_clear()
    regenerated = steering_report()
    if report is not None:
        _require(dict(report) == regenerated,
                 "supplied Plan-21 report differs from live replay")
    _bound_digest(regenerated, "report_sha256", "Plan-21 report")
    _require(
        regenerated.get("manifest_sha256")
        == manifest_report()["manifest_sha256"]
        and regenerated.get("decision_count") == 1
        and regenerated.get("decision") == _decision(regenerated)
        and regenerated.get("raw_open_presentation_promoted") is False
        and regenerated.get("termkey_only_application_promoted") is False
        and regenerated.get("known_alias_promoted") is False
        and regenerated.get("global_rank23_absence_claimed") is False
        and regenerated.get("producer_started") is True,
        "Plan-21 outer result or scope guard changed",
    )
    independent = _mapping(regenerated.get("independent_acceptance"),
                           "independent acceptance")
    _require(independent.get("status") == "passed"
             and independent.get("neighbor_repository_writes") is False,
             "independent read-only acceptance is absent or failed")
    return regenerated


def _commands() -> dict[str, Callable[[], dict[str, object]]]:
    return {
        "manifest": manifest_report,
        "status": status_report,
        "report": steering_report,
        "check": check_report,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=tuple(_commands()), nargs="?",
                        default="status")
    parser.add_argument("--indent", type=int, default=2)
    args = parser.parse_args(argv)
    rendered = json.dumps(_commands()[args.command](), sort_keys=True,
                          indent=args.indent)
    _require(len(rendered.encode("utf-8")) <= MAX_SERIALIZED_OUTPUT_BYTES,
             "serialized Plan-21 report exceeded the frozen bound")
    print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


__all__ = [
    "APOLY_COMMAND", "APOLY_REPORT_COMMAND", "A_WITNESS_ID",
    "MAX_ABSTRACT_ITEMS", "MAX_COORDINATE_ITEMS", "MAX_COORDINATE_WEIGHT",
    "MAX_EXTERNAL_JUNCTIONS", "MAX_GENERATED_ATTEMPTS",
    "MAX_NORMAL_FORM_REPLAYS", "MAX_OPEN_LEAVES", "MAX_ZERO_SUBSTITUTIONS",
    "M_WITNESS_ID", "PLAN21_SCHEMA_VERSION", "Plan21CoordinatorError",
    "REPAIR_DIRECTION_ID", "SOURCE_COMPONENT_ID", "SOURCE_FUTURE_ID",
    "TARGET_TRANSPORT_ID", "T_WITNESS_ID", "check_report",
    "manifest_report", "status_report", "steering_report",
]
