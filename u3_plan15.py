#!/usr/bin/env python3
"""Deterministic coordinator for Plan 15's exact demand-parser campaign."""

from __future__ import annotations

import argparse
from collections import Counter
from functools import lru_cache
import json
from typing import Callable

from plan15_records import PLAN15_SCHEMA_VERSION
from u3_branch import stable_digest
from u3_plan15_absorption import (
    MAX_FLEXIBLE_CLOSURE_QUERIES,
    absorption_campaign,
)
from u3_plan15_ambiguity import (
    MAX_AMBIGUITY_PAIRS,
    MAX_AMBIGUITY_PAIRS_PER_LAYER,
    MAX_EXACT_AMBIGUITY_REPLAYS,
    MAX_EXACT_AMBIGUITY_REPLAYS_PER_LAYER,
    ambiguity_report,
)
from u3_plan15_chart import (
    MAX_CHART_KEYS_PER_DIRECTION,
    MAX_DERIVATION_DEPTH,
    MAX_GENERATED_PRODUCTION_JOINS,
    MAX_JUNCTION_COMPONENTS,
    MAX_LIVE_JUNCTION_TERMS,
    MAX_MOLECULE_LEAVES,
    MAX_TOTAL_CHART_KEYS,
    chart_report,
    compile_charts,
    typed_core_candidates,
)
from u3_plan15_grammar import (
    MAX_FIXED_POINT_DEPTH, _presentation_sides, compile_grammar,
    grammar_report,
)
from u3_plan15_signing import (
    MAX_TARGETED_SIGNING_CLASSES,
    compile_targeted_signings,
    signing_overlay_report,
    targeted_signing_report,
)


APOLY_COMMAND = (
    "/home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly "
    "python -B -m unittest -v test_plan15_apoly.py"
)
MAX_SERIALIZED_OUTPUT_BYTES = 1 << 30


class Plan15CoordinatorError(ValueError):
    """A phase contract, steering condition, or replay identity changed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan15CoordinatorError(message)


def manifest_report() -> dict[str, object]:
    payload = {
        "kind": "plan15_manifest",
        "schema_version": PLAN15_SCHEMA_VERSION,
        "status": "frozen_finite_contract",
        "active_family": (
            "fixed_signed_c0_coordinate_block26_96_junction_demands_"
            "demand_incident_weight3_221_unit_signings"
        ),
        "caps": {
            "targeted_signing_classes": MAX_TARGETED_SIGNING_CLASSES,
            "fixed_point_depth": MAX_FIXED_POINT_DEPTH,
            "chart_keys_per_direction": MAX_CHART_KEYS_PER_DIRECTION,
            "chart_keys_across_all_layers": MAX_TOTAL_CHART_KEYS,
            "generated_production_joins": MAX_GENERATED_PRODUCTION_JOINS,
            "derivation_depth": MAX_DERIVATION_DEPTH,
            "molecule_leaves": MAX_MOLECULE_LEAVES,
            "consumed_goals": 2 * MAX_MOLECULE_LEAVES,
            "live_junction_terms": MAX_LIVE_JUNCTION_TERMS,
            "junction_transport_components": MAX_JUNCTION_COMPONENTS,
            "ambiguity_pairs": MAX_AMBIGUITY_PAIRS,
            "ambiguity_zero_replays": MAX_EXACT_AMBIGUITY_REPLAYS,
            "ambiguity_pairs_per_layer": MAX_AMBIGUITY_PAIRS_PER_LAYER,
            "ambiguity_zero_replays_per_layer": (
                MAX_EXACT_AMBIGUITY_REPLAYS_PER_LAYER
            ),
            "ambiguity_layer_split": ["coordinate", "abstract_parallel"],
            "flexible_closure_queries": MAX_FLEXIBLE_CLOSURE_QUERIES,
            "ambiguity_feedback_rounds": 1,
            "serialized_output_bytes": MAX_SERIALIZED_OUTPUT_BYTES,
        },
        "frontier_semantics": (
            "deterministic first exact unvisited state/production/query; "
            "affected lane is unknown"
        ),
        "excluded": [
            "blind_plan14_all_margin_triples",
            "unrestricted_2_power_19_chart",
            "all_3000_atom_signing_fibres",
            "weight4_atoms",
            "211_or_111_overlap_shells",
            "native_u3_kernel_enumeration",
            "h_greater_than_8",
            "external_corpus_dependency",
            "tree_decomposition_parser",
            "global_nonlinear_solve",
            "rank23_completeness",
            "generation_confluence_or_lower_bound_claim",
        ],
        "apoly": {
            "command": APOLY_COMMAND,
            "setup": "/home/ogi/github/poly_complex/SETUP.md",
            "mode": "read_only_independent_checker",
            "neighbor_writes_allowed": False,
        },
        "producer_started": False,
    }
    payload["manifest_sha256"] = stable_digest(payload)
    return payload


def _decision(
    signing: dict[str, object], grammar: dict[str, object],
    chart: dict[str, object], ambiguity: dict[str, object],
    absorption: dict[str, object],
) -> str:
    if absorption["rank23_presentation_count"]:
        return "plan16_independently_validate_and_classify_rank23_hit"
    if signing["direct_entry_count"]:
        return "plan16_compose_direct_entry_transport_component"
    if chart["exact_meet_count"] and absorption["positive_closure_count"]:
        return "plan16_classify_parser_discovered_fixed_cores"
    if ambiguity["feedback_reached_demand_count"]:
        return "plan16_compose_and_classify_ambiguity_demand_entry"
    if chart["status"] != "complete" or ambiguity["status"] != "complete":
        return "plan16_resume_demand_indexed_frontier_and_measure_separator_width"
    if grammar["structurally_reachable_demand_count"]:
        return "plan16_target_restricted_weight4_221_context_gap"
    return "plan16_target_restricted_weight4_221_endpoint_shell"


def incidence_steering_report() -> dict[str, object]:
    """Refine the signed census against the exact compiled chart alphabet."""

    census = compile_targeted_signings()
    grammar = compile_grammar()
    charts = compile_charts()
    alphabet = {
        term for production in grammar.relevant_productions
        for term in production.required_terms + production.produced_terms
    }
    reached_terms = {
        term for state in charts.forward_states for term in state.terms
    }
    counts = Counter()
    for incidence in census.incidences:
        required_terms, produced_terms = _presentation_sides(incidence.terms)
        demanded_outputs = tuple(
            term for term in produced_terms
            if term[0] == incidence.demanded_column
        )
        _require(len(demanded_outputs) == 1,
                 "oriented incidence has no unique produced demand")
        other_sources = required_terms
        if incidence.classification == "direct_entry":
            counts["direct_entry"] += 1
        elif not all(term in alphabet for term in other_sources):
            counts["abstract_only_outside_relevant_alphabet"] += 1
        elif all(term in reached_terms for term in other_sources):
            counts["chart_alphabet_individually_reached_context_unknown"] += 1
        else:
            counts["chart_alphabet_not_individually_reached"] += 1
    support_only = (
        census.support_endpoint_query_count
        - census.exact_endpoint_incidence_count
    )
    _require(sum(counts.values()) == census.exact_endpoint_incidence_count,
             "incidence steering partition lost an exact incidence")
    payload = {
        "kind": "plan15_incidence_steering_partition",
        "status": (
            "unknown_chart_mediated_at_forward_frontier"
            if charts.forward_frontier is not None else "complete"
        ),
        "exact_incidence_partition": dict(sorted(counts.items())),
        "support_only_endpoint_query_count": support_only,
        "total_endpoint_query_count": census.support_endpoint_query_count,
        "chart_mediated_entry_count_claimed": 0,
        "chart_mediated_absence_claimed": False,
        "classification_rule": (
            "literal oriented other endpoints versus relevant exact alphabet "
            "and union of retained forward live terms; individual reach is "
            "not simultaneous context applicability"
        ),
    }
    payload["partition_sha256"] = stable_digest(payload)
    return payload


@lru_cache(maxsize=1)
def steering_report() -> dict[str, object]:
    overlay = signing_overlay_report()
    signing = targeted_signing_report()
    grammar = grammar_report()
    chart = chart_report()
    incidence_partition = incidence_steering_report()
    ambiguity = ambiguity_report()
    absorption = absorption_campaign(typed_core_candidates())
    decision = _decision(signing, grammar, chart, ambiguity, absorption)
    _require(
        overlay["embedded_lift_count"] == 96
        and overlay["local_lift_class_count"] == 48
        and overlay["local_u2_atom_count"] == 42
        and overlay["nondestructive_additional_local_class_count"] == 36
        and overlay["equivariance_checks"] == 576
        and overlay["equivariance_violations"] == 0
        and overlay["transport_count"] == 96
        and overlay["distinct_junction_source_count"] == 96
        and overlay["distinct_junction_target_count"] == 96
        and overlay["source_target_overlap_count"] == 0
        and signing["incident_atom_record_count"] == 792
        and signing["support_incidence_count"] == 864
        and signing["canonical_signing_class_count"] == 10_368
        and signing["exact_endpoint_incidence_count"] == 1_440
        and signing["support_only_endpoint_query_count"] == 10_080
        and signing["direct_entry_count"] == 0
        and grammar["production_count"] == 29_682
        and grammar["relevant_production_count"] == 3_058
        and grammar["structurally_reachable_demand_count"] == 30
        and chart["forward_application_key_count"] == 100_000
        and chart["backward_application_key_count"] == 104
        and chart["abstract_backward_status"] == "complete"
        and chart["coordinate_applicable_forward_status"]
        == "unknown_frontier"
        and set(chart["forward_junction_component_histogram"]) <= {0, 1}
        and set(chart["backward_junction_component_histogram"]) <= {0, 1}
        and chart["status"] == "unknown_frontier"
        and chart["exact_meet_count"] == 0
        and chart["typed_core_candidate_count"] == 0
        and chart["abstract_parallel_chart"]["application_key_count"]
        == 99_896
        and chart["abstract_parallel_chart"]["generated_parallel_joins"]
        == 128_240
        and chart["parallel_coordinate_bridge"][
            "sequential_equivalence_failures"
        ] == 0
        and chart["shared_finite_budgets"]["retained_total_chart_keys"]
        == 200_000
        and chart["shared_finite_budgets"][
            "generated_total_joins_and_meet_checks"
        ] == 698_734
        and incidence_partition["exact_incidence_partition"] == {
            "abstract_only_outside_relevant_alphabet": 1_098,
            "chart_alphabet_individually_reached_context_unknown": 3,
            "chart_alphabet_not_individually_reached": 339,
        }
        and ambiguity["exact_zero_replay_count"] == 10_000
        and ambiguity["distinct_relation_count"] == 6_810
        and ambiguity["feedback_reason_counts"] == {
            "new_demanded_endpoint": 642,
            "report_only_no_well_founded_improvement": 3_438,
            "strict_complexity_reduction": 2_730,
        }
        and ambiguity["feedback_production_count"] == 3_368
        and ambiguity["feedback_application_checks"] == 301_266
        and ambiguity["demand_feedback_application_checks"] == 301_266
        and (
            chart["shared_finite_budgets"][
                "generated_total_joins_and_meet_checks"
            ] + ambiguity["feedback_application_checks"]
        ) == MAX_GENERATED_PRODUCTION_JOINS
        and ambiguity["feedback_rounds_attempted"] == 1
        and ambiguity["feedback_rounds_completed"] == 0
        and ambiguity["feedback_frontier"]["reason"]
        == "shared_production_join_cap_demand_feedback"
        and absorption["status"] == "complete_no_typed_cores"
        and decision
        == "plan16_resume_demand_indexed_frontier_and_measure_separator_width",
        "Plan-15 live campaign or terminal steering decision changed",
    )
    payload = {
        "kind": "plan15_steering_report",
        "status": "complete_declared_plan15_phases_with_exact_frontiers",
        "manifest": manifest_report(),
        "signing_overlay": overlay,
        "targeted_signing_census": signing,
        "incidence_steering_partition": incidence_partition,
        "exact_grammar": grammar,
        "charts": chart,
        "ambiguities": ambiguity,
        "absorption": absorption,
        "decision": decision,
        "decision_count": 1,
        "learned": {
            "signing_section_repaired": True,
            "direct_weight3_entry_absent": True,
            "direct_absence_scope": (
                "unit_signed demand_incident weight3 atoms in c0_plus_six_221"
            ),
            "abstract_term_reachability_nonempty": True,
            "coordinate_parser_entry_status": "unknown_application_key_frontier",
            "ambiguity_relations_discovered": ambiguity[
                "distinct_relation_count"
            ],
            "ambiguity_feedback_well_founded": True,
            "ambiguity_feedback_completed": False,
            "ambiguity_feedback_reached_demand_count": ambiguity[
                "feedback_reached_demand_count"
            ],
            "ambiguity_feedback_first_demand_hit": ambiguity[
                "first_demand_hit"
            ],
            "incidence_context_partition": incidence_partition[
                "exact_incidence_partition"
            ],
            "rank23_candidate_found": False,
        },
        "next_scope": {
            "primary": (
                "compose and classify the finite ambiguity-discovered demand "
                "entry component" if ambiguity["feedback_reached_demand_count"]
                else "resume the exact saved frontiers with a demand-indexed "
                "agenda/interface quotient on the same alphabet, and measure "
                "separator/bag width on each of the 30 reachable demand cones"
            ),
            "conditional_architecture": (
                "after the finite entry component is understood, or if no "
                "entry is found, use tree-decomposition parsing only when "
                "measured demand-cone separators are narrow"
            ),
            "secondary_if_frontier_closes_without_entry": (
                "target-restricted weight-four 221 atoms incident to the 96 "
                "exact demanded junction sources"
            ),
            "do_not_infer": [
                "chart-mediated entry absence",
                "rank23 absence",
                "native_u3 relation completeness",
                "generation_or_confluence",
            ],
        },
        "rank23_algorithm_claimed": False,
        "chart_mediated_absence_claimed": False,
        "generation_or_confluence_claimed": False,
    }
    payload["report_sha256"] = stable_digest(payload)
    return payload


report = steering_report


def status_report() -> dict[str, object]:
    if steering_report.cache_info().currsize == 0:
        manifest = manifest_report()
        return {
            "kind": "plan15_status",
            "status": "producer_not_started",
            "decision": None,
            "manifest_sha256": manifest["manifest_sha256"],
            "report_sha256": None,
            "producer_started_by_status": False,
        }
    complete = steering_report()
    return {
        "kind": "plan15_status",
        "status": complete["status"],
        "decision": complete["decision"],
        "report_sha256": complete["report_sha256"],
        "signing_class_count": complete["targeted_signing_census"][
            "canonical_signing_class_count"
        ],
        "forward_chart_key_count": complete["charts"][
            "forward_application_key_count"
        ],
        "ambiguity_relation_count": complete["ambiguities"][
            "distinct_relation_count"
        ],
        "rank23_candidate_found": False,
        "producer_started_by_status": False,
    }


def check_report() -> dict[str, object]:
    complete = steering_report()
    _require(complete["decision_count"] == 1
             and complete["charts"]["frontiers"]["forward"] is not None
             and complete["ambiguities"]["frontier"] is not None
             and complete["ambiguities"]["feedback_frontier"] is not None,
             "Plan-15 exact frontiers were not retained")
    return {
        "kind": "plan15_check",
        "status": "passed",
        "manifest_sha256": complete["manifest"]["manifest_sha256"],
        "report_sha256": complete["report_sha256"],
        "overlay_sha256": complete["signing_overlay"]["overlay_sha256"],
        "census_sha256": complete["targeted_signing_census"]["census_sha256"],
        "grammar_sha256": complete["exact_grammar"]["grammar_sha256"],
        "chart_atlas_sha256": complete["charts"]["atlas_sha256"],
        "ambiguity_sha256": complete["ambiguities"]["ambiguity_sha256"],
        "decision": complete["decision"],
        "frontier_count": 5,
        "direct_entry_absence_replayed": True,
        "chart_mediated_absence_claimed": False,
        "rank23_search_completed": False,
    }


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command", nargs="?", default="status",
        choices=(
            "manifest", "overlay", "signings", "grammar", "chart",
            "ambiguity", "absorption", "report", "status", "check",
        ),
    )
    return parser


def main() -> None:
    args = _parser().parse_args()
    commands: dict[str, Callable[[], dict[str, object]]] = {
        "manifest": manifest_report,
        "overlay": signing_overlay_report,
        "signings": targeted_signing_report,
        "grammar": grammar_report,
        "chart": chart_report,
        "ambiguity": ambiguity_report,
        "absorption": lambda: absorption_campaign(typed_core_candidates()),
        "report": steering_report,
        "status": status_report,
        "check": check_report,
    }
    try:
        payload = commands[args.command]()
    except (Plan15CoordinatorError, ValueError) as exc:
        raise SystemExit(f"Plan-15 error: {exc}") from exc
    serialized = json.dumps(
        payload, sort_keys=True, indent=2, ensure_ascii=True
    )
    if len(serialized.encode("ascii")) > MAX_SERIALIZED_OUTPUT_BYTES:
        raise SystemExit("Plan-15 error: serialized output cap exceeded")
    print(serialized)


if __name__ == "__main__":
    main()


__all__ = [
    "APOLY_COMMAND", "Plan15CoordinatorError", "check_report", "main",
    "manifest_report", "report", "status_report", "steering_report",
]
