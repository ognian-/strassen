#!/usr/bin/env python3
"""Deterministic coordinator for Plan 14's finite signed-relation atlas.

The coordinator has no hidden campaign mode.  Every producer is finite under
the ceilings frozen in :mod:`plan-14.md`, and ``report`` derives its steering
decision from live exact replay.  The optional external corpus remains a
caller-supplied, checksum-bound teacher lane and is never fetched here.
"""

from __future__ import annotations

import argparse
from functools import lru_cache
import json
from pathlib import Path
from typing import Callable

from plan14_records import PLAN14_SCHEMA_VERSION, U3_CELL_COUNT, U3_COLUMN_COUNT
from u3_anchor import corner_split_report, fixed_anchor
from u3_branch import stable_digest
from u3_deficit_atlas import exact_anchor_stabilizer
from u3_moves import U2_WEIGHT3_COUNT
from u3_plan14_atoms import (
    DECLARED_CORNERS,
    MAX_EXACT_ENDPOINT_REPLAYS,
    MAX_RETAINED_CANONICAL_NODES,
    PLAN14_SOURCE_ATOM_COUNT,
    atom_shell_report,
    compile_atom_shell,
)
from u3_plan14_blocks import block_controls_report
from u3_plan14_calibration import (
    chart_flow_report,
    compare_plan13_metric,
    plan13_distance14_control,
)
from u3_plan14_compatibility import (
    MAX_GENERATED_PAIR_CHECKS,
    MAX_RETAINED_COMPATIBLE_PAIRS,
    RETAINED_PAIR_WITNESS_LIMIT,
    compatibility_report,
)
from u3_plan14_corpus import corpus_teacher_report
from u3_plan14_molecules import open_molecule_report
from u3_plan14_signing import signing_closure_report


APOLY_COMMAND = (
    "/home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly "
    "python -B -m unittest -v test_plan14_apoly.py"
)
MAX_SERIALIZED_OUTPUT_BYTES = 1 << 30
PLAN14_DECISION = "plan15_targeted_junction_entry_morphisms"


class Plan14CoordinatorError(ValueError):
    """A frozen scope identity or a derived steering invariant changed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan14CoordinatorError(message)


def manifest_report() -> dict[str, object]:
    """Return the finite contract without starting the atom or pair traversal."""

    payload = {
        "kind": "plan14_manifest_report",
        "schema_version": PLAN14_SCHEMA_VERSION,
        "status": "frozen_finite_contract",
        "dictionary_column_count": U3_COLUMN_COUNT,
        "ambient_cell_count": U3_CELL_COUNT,
        "declared_corner_count": len(DECLARED_CORNERS),
        "atoms_per_corner": U2_WEIGHT3_COUNT,
        "source_atom_count": PLAN14_SOURCE_ATOM_COUNT,
        "primitive_molecule_count": 531,
        "substitution_depth": 1,
        "pair_order": "lexicographic_unordered_node_id_pairs",
        "resource_ceilings": {
            "retained_canonical_nodes": MAX_RETAINED_CANONICAL_NODES,
            "generated_pair_checks": MAX_GENERATED_PAIR_CHECKS,
            "retained_compatible_pair_witnesses": (
                MAX_RETAINED_COMPATIBLE_PAIRS
            ),
            "exact_endpoint_replays": MAX_EXACT_ENDPOINT_REPLAYS,
            "serialized_output_bytes": MAX_SERIALIZED_OUTPUT_BYTES,
        },
        "implemented_pair_witness_sample_limit": RETAINED_PAIR_WITNESS_LIMIT,
        "excluded": [
            "compatible_triples",
            "rank23_search",
            "weight4_atoms",
            "211_or_111_corner_shells",
            "native_u3_markov_basis",
            "ambient_off_block_GL3_flow",
            "rounded_deformation",
            "transformed_anchor_search",
            "kronecker_lifting",
            "global_coefficient_solve",
        ],
        "apoly": {
            "command": APOLY_COMMAND,
            "mode": "read_only_independent_checker",
            "neighbor_repository_writes_allowed": False,
        },
        "producer_started": False,
    }
    payload["manifest_sha256"] = stable_digest(payload)
    return payload


@lru_cache(maxsize=1)
def phase0_report() -> dict[str, object]:
    """Replay the inherited finite geometry and exact anchor contracts."""

    from u3_plan13 import status_report as plan13_status_report

    split = corner_split_report()
    anchor = fixed_anchor().to_data()
    signed_stabilizer_order = len(exact_anchor_stabilizer())
    molecules = open_molecule_report()
    inherited = plan13_status_report()
    classes = split["classes"]
    _require(
        classes["pure"]["columns"] == 1_000
        and classes["pure"]["goal_buckets"] == [552, 384, 64]
        and classes["junction"]["columns"] == 26_000
        and classes["junction"]["goal_buckets"] == [18_908, 6_688, 404]
        and classes["margin"]["columns"] == 64_125
        and classes["margin"]["goal_buckets"] == [52_981, 10_613, 531],
        "Plan-14 pure/junction/margin census changed",
    )
    _require(
        split["junction_goal_location"] == {
            "one_goal_inside": 4_856,
            "one_goal_outside": 1_832,
            "two_goals_inside": 60,
            "one_inside_one_outside": 344,
        },
        "Plan-14 junction goal-location refinement changed",
    )
    _require(
        len(DECLARED_CORNERS) == 7
        and len(set(DECLARED_CORNERS)) == 7
        and U2_WEIGHT3_COUNT == 3_000
        and PLAN14_SOURCE_ATOM_COUNT == 21_000
        and molecules["molecule_count"] == 531
        and anchor["support_stabilizer_order"] == 12
        and signed_stabilizer_order == 6,
        "Plan-14 corner, atom, molecule, or anchor contract changed",
    )
    _require(
        inherited["campaign_complete"] is True
        and inherited["steering_decision"] == "scope_bounded_junction_teacher",
        "Plan-13 did not end at the bounded junction-teacher decision",
    )
    return {
        "kind": "plan14_phase0_replay",
        "status": "complete",
        "manifest": manifest_report(),
        "corner_split": split,
        "declared_corners": [[list(pair) for pair in corner]
                             for corner in DECLARED_CORNERS],
        "fixed_anchor": anchor,
        "exact_signed_anchor_stabilizer_order": signed_stabilizer_order,
        "open_molecules": molecules,
        "local_atom_count": U2_WEIGHT3_COUNT,
        "source_atom_count": PLAN14_SOURCE_ATOM_COUNT,
        "inherited_plan13": {
            "status": inherited["status"],
            "campaign_complete": inherited["campaign_complete"],
            "decision": inherited["steering_decision"],
        },
        "producer_started": True,
    }


def _junction_summary() -> dict[str, object]:
    shell = compile_atom_shell()
    junction_nodes = tuple(
        node for node in shell.variant_nodes if node.junction_term_count
    )
    applicable_junction = tuple(
        node for node in shell.coordinate_applicable_nodes
        if node.junction_term_count
    )
    source_spatial = {
        node.node_id: sorted(
            term.column_index for term in node.source_terms
        )
        for node in junction_nodes
    }
    pair = compatibility_report()["junction_transition_diagnostic"]
    action = atom_shell_report()["junction_stabilizer_action"]
    _require(
        len(junction_nodes) == 24
        and not applicable_junction
        and pair["distinct_exact_junction_endpoint_count"] == 48
        and pair["distinct_directed_edge_count"] == 24
        and pair["source_target_overlap_count"] == 0
        and pair["single_applicable_node_unlock_count"] == 0
        and pair["compatible_pair_unlock_count"] == 0
        and action["declared_subset_invariant"] is False
        and action["image_in_declared_subset_count"] == 40
        and action["image_outside_one_step_atlas_count"] == 104,
        "Plan-14 junction transport/entry wall changed",
    )
    return {
        "abstract_junction_variant_count": len(junction_nodes),
        "coordinate_block_applicable_junction_count": len(applicable_junction),
        "distinct_exact_junction_endpoint_count": pair[
            "distinct_exact_junction_endpoint_count"
        ],
        "directed_junction_transport_count": pair[
            "distinct_directed_edge_count"
        ],
        "source_target_overlap_count": pair["source_target_overlap_count"],
        "single_node_entry_unlock_count": pair[
            "single_applicable_node_unlock_count"
        ],
        "compatible_pair_entry_unlock_count": pair[
            "compatible_pair_unlock_count"
        ],
        "all_coordinate_applicable_nodes_are_margin_only": all(
            not node.junction_term_count
            for node in shell.coordinate_applicable_nodes
        ),
        "exact_anchor_stabilizer_action": action,
        "junction_node_source_columns_sha256": stable_digest(source_spatial),
        "interpretation": (
            "the declared shell discovers exact junction transport but no "
            "entry morphism from the coordinate block, and its nonclosed "
            "stabilizer saturation identifies missing neighboring relations"
        ),
    }


def _decision(
    atoms: dict[str, object], compatibility: dict[str, object],
    corpus: dict[str, object], junction: dict[str, object],
) -> str:
    if (atoms["variant_status"] != "complete"
            or compatibility["status"] != "complete_streamed_summary"):
        return "complete_declared_finite_frontier_before_widening"
    if (junction["coordinate_block_applicable_junction_count"]
            or junction["single_node_entry_unlock_count"]
            or junction["compatible_pair_entry_unlock_count"]):
        return "plan15_compose_declared_junction_grammar"
    if junction["abstract_junction_variant_count"]:
        return PLAN14_DECISION
    if (corpus["corpus_status"] == "complete"
            and corpus["scientific_teacher_count"]):
        return "plan15_smallest_complete_corpus_teacher_lane"
    return "plan15_next_exact_interface_shell"


@lru_cache(maxsize=1)
def steering_report() -> dict[str, object]:
    """Build the complete finite atlas and choose exactly one next lane."""

    phase0 = phase0_report()
    blocks = block_controls_report()
    molecules = open_molecule_report()
    atoms = atom_shell_report()
    compatibility = compatibility_report()
    flows = chart_flow_report()
    plan13 = plan13_distance14_control()
    metric = compare_plan13_metric(None)
    corpus = corpus_teacher_report()
    junction = _junction_summary()
    signing = signing_closure_report()
    decision = _decision(atoms, compatibility, corpus, junction)
    _require(
        blocks["coordinate"]["equations_checked"] == 729
        and blocks["sheared"]["equations_checked"] == 729
        and blocks["same_declared_support_orbit"] is False
        and molecules["molecule_count"] == 531
        and molecules["nonzero_boundary_count"] == 531
        and atoms["source_atom_count"] == 21_000
        and atoms["atom_endpoint_replay_count"] == 63_000
        and atoms["canonical_variant_count"] == 8_319
        and atoms["coordinate_applicable_node_count"] == 840
        and compatibility["generated_pair_check_count"] == 352_380
        and compatibility["compatible_pair_count"] == 283_433
        and compatibility["component_sizes"] == [840]
        and flows["family_count"] == 6
        and flows["all_corner_pure"] is True
        and flows["generic_cap_two_count"] == 0
        and plan13["distance"] == 14
        and metric["status"] == "metric_inapplicable"
        and corpus["corpus_status"] in {"prerequisite_missing", "complete"}
        and signing["distinct_missing_exact_presentation_count"] == 72
        and signing["coherent_saturation_embedded_support_atom_count"] == 96
        and signing["coherent_section_equivariance_violations"] == 0
        and signing["new_support_atoms_needed_for_stabilizer_saturation"]
        is False
        and decision == PLAN14_DECISION,
        "Plan-14 measured atlas or terminal decision changed",
    )
    payload = {
        "kind": "plan14_steering_report",
        "status": "complete_declared_one_step_scope",
        "manifest": manifest_report(),
        "phase0": phase0,
        "blocks": blocks,
        "molecules": molecules,
        "atoms": atoms,
        "compatibility": compatibility,
        "junction_entry_wall": junction,
        "signing_closure": signing,
        "internal_flows": flows,
        "plan13_distance_control": plan13,
        "plan13_metric_comparison": metric,
        "corpus": corpus,
        "decision": decision,
        "decision_count": 1,
        "next_scope": {
            "target": "symmetry_completed_junction_source_demand",
            "method": (
                "materialize_the_96_object_corner_relative_signed_section_then_"
                "reverse_join_incident_to_its_junction_source_endpoints"
            ),
            "widening_order": [
                "add_36_alternative_local_lift_classes_in_72_embedded_records",
                "regenerate_the_96_exact_transport_presentations",
                "smallest_exact_entry_relations_incident_to_source_endpoints",
                "weight4_in_declared_221_shell_if_needed",
                "named_211_shell_if_needed",
            ],
            "do_not_start_with": [
                "current_all_margin_pair_triples",
                "blind_h_greater_than_8",
                "unrestricted_native_u3_relation_enumeration",
            ],
        },
        "rank23_algorithm_claimed": False,
        "generation_or_confluence_claimed": False,
        "corpus_claim_requires_complete_payloads": True,
    }
    payload["report_sha256"] = stable_digest(payload)
    return payload


report = steering_report


def status_report() -> dict[str, object]:
    complete = steering_report()
    return {
        "kind": "plan14_status",
        "status": complete["status"],
        "decision": complete["decision"],
        "report_sha256": complete["report_sha256"],
        "source_atom_count": complete["atoms"]["source_atom_count"],
        "canonical_variant_count": complete["atoms"][
            "canonical_variant_count"
        ],
        "coordinate_applicable_node_count": complete["atoms"][
            "coordinate_applicable_node_count"
        ],
        "compatible_pair_count": complete["compatibility"][
            "compatible_pair_count"
        ],
        "junction_entry_wall": complete["junction_entry_wall"],
        "signing_closure_diagnostic_sha256": complete["signing_closure"][
            "diagnostic_sha256"
        ],
        "corpus_status": complete["corpus"]["corpus_status"],
        "producer_started_by_status": True,
    }


def check_report() -> dict[str, object]:
    """Run every bounded Plan-14 integration identity from live data."""

    complete = steering_report()
    witnesses = complete["compatibility"]["retained_pair_witnesses"]
    _require(
        len(witnesses) == RETAINED_PAIR_WITNESS_LIMIT
        and all(row["summed_boundary_sha256"] for row in witnesses)
        and complete["decision"] == PLAN14_DECISION,
        "Plan-14 retained replay sample or decision changed",
    )
    return {
        "kind": "plan14_check",
        "status": "passed",
        "manifest_sha256": complete["manifest"]["manifest_sha256"],
        "report_sha256": complete["report_sha256"],
        "atom_summary_sha256": complete["atoms"]["summary_sha256"],
        "compatibility_atlas_sha256": complete["compatibility"][
            "atlas_sha256"
        ],
        "signing_closure_diagnostic_sha256": complete["signing_closure"][
            "diagnostic_sha256"
        ],
        "retained_pair_witnesses_replayed": len(witnesses),
        "block_equations_replayed": 2 * 729,
        "decision": complete["decision"],
        "triple_enumeration_performed": False,
        "rank23_search_performed": False,
    }


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command", nargs="?", default="status",
        choices=(
            "manifest", "phase0", "blocks", "molecules", "atoms",
            "compatibility", "calibration", "corpus", "report", "status",
            "signing", "check",
        ),
    )
    parser.add_argument("--corpus-cache", type=Path)
    parser.add_argument("--require-complete-corpus", action="store_true")
    return parser


def main() -> None:
    parser = _parser()
    args = parser.parse_args()
    commands: dict[str, Callable[[], dict[str, object]]] = {
        "manifest": manifest_report,
        "phase0": phase0_report,
        "blocks": block_controls_report,
        "molecules": open_molecule_report,
        "atoms": atom_shell_report,
        "compatibility": compatibility_report,
        "calibration": lambda: {
            "kind": "plan14_calibration_report",
            "flows": chart_flow_report(),
            "plan13": plan13_distance14_control(),
            "metric_without_map": compare_plan13_metric(None),
        },
        "corpus": lambda: corpus_teacher_report(
            args.corpus_cache,
            require_complete_corpus=args.require_complete_corpus,
        ),
        "signing": signing_closure_report,
        "report": steering_report,
        "status": status_report,
        "check": check_report,
    }
    try:
        payload = commands[args.command]()
    except (Plan14CoordinatorError, ValueError) as exc:
        parser.exit(2, f"Plan-14 error: {exc}\n")
    print(json.dumps(payload, sort_keys=True, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()


__all__ = [
    "APOLY_COMMAND", "MAX_SERIALIZED_OUTPUT_BYTES", "PLAN14_DECISION",
    "Plan14CoordinatorError", "check_report", "main", "manifest_report",
    "phase0_report", "report", "status_report", "steering_report",
]
