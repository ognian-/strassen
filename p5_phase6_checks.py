#!/usr/bin/env python3
"""Optimization-safe acceptance gates for Plan-5 Phase 6."""

from __future__ import annotations

import ast
from copy import deepcopy
from hashlib import sha256
import json
import os
from pathlib import Path
import stat
from tempfile import TemporaryDirectory
from unittest.mock import patch

import classification_assemblies as assemblies_module
import classification_common as common_module
import gf2_exhaustion as exhaustion_module
import p5_phase7_checks as phase7_module
import validate_claims as claims_module
from classification_assemblies import (
    AssemblyError, DEFAULT_COVERAGE, DEFAULT_REPORT, TERMINALS, build_report,
)
from classification_common import (
    MAX_PHASE6_JSON_BYTES, Phase6SchemaError, canonical_sha256, file_sha256,
    ledger_entry, load_json, load_json_with_sha256, load_text_with_sha256,
    normalize_json, phase6_row_index, require_exact,
)
from gf2_exhaustion import (
    DEFAULT_CERTIFICATE, D5, HEADER, MAX_CERTIFICATE_BYTES, ExhaustionError,
    _read_exact, _require_certificate_snapshot, _safe_open_certificate,
    segre_buckets, verify_certificate,
)
from validate_claims import (
    validate_evidence_registry, validate_finding_domains,
    validate_review_registry, validate_status,
)
from verification import VerificationError, require_rejected


ROOT = Path(__file__).resolve().parent
STATUS_PATH = ROOT / "implementation_status.json"
CLAIMS_PATH = ROOT / "claims_registry.json"
TAXONOMY_PATH = ROOT / "registry_taxonomy.json"
PLAN_PATH = ROOT / "plan-5.md"
REVIEWS_PATH = ROOT / "reviews" / "reviews.json"
FINDINGS_PATH = ROOT / "reviews" / "finding-domains.json"
PHASE6_AGGREGATE_PATH = ROOT / "evidence" / "p5-phase-6.json"
CERTIFICATE_SHA256 = \
    "af37b05f4e3caf8b386c5d8fa59d21c3a5d95bb1a56c7a7c414acd208ff58720"
REPORT_SHA256 = \
    "98a22b7b3d769980726a8cb8c98722c2d1f403b39ddb78314dd4f86820d0b637"
COVERAGE_SHA256 = \
    "31f4901fa73da807e55ee5104e514e1f1f0330b4d853a4d1222d89fc495fc2e6"
AGGREGATE_SHA256 = \
    "012fb5cbb2089a5f7d2e9d9308b97777babd047f638dd60417d140c50cb2b293"
TAXONOMY_ROWS_SHA256 = \
    "94c35af8e3d6775b8357342af8549b39f005995d28a99d4bac7fbe4281e0ab10"
PHASE7_SUCCESSOR_TAXONOMY_ROWS_SHA256 = \
    "0958942bbc8944c74496c6a36ee73c0ca582fc0b4139dd9b9a2f3c38b1b4bf04"
PHASE7_INTEGRATION_PATH = ROOT / "evidence" / "p5-phase-7-integration.json"
PHASE7_REVIEWED_SOURCE_BINDINGS_PATH = \
    ROOT / "evidence" / "p5-phase-7-reviewed-sources.json"
PLAN_SHA256 = \
    "9657d6add2c1603989c1742daa08e8b492700f7a3f970052a5f367442ab564a1"
PHASE6_ACCEPTANCE = (
    "python p5_phase6_checks.py", "python -O p5_phase6_checks.py",
)
PHASE6_SIGNING_REVIEW_IDS = (
    "P5A-P6-MATH-2", "P5A-P6-CERT-2", "P5A-P6-ENG-4",
)
PHASE6_FINAL_REVIEW_IDS = (
    "P5A-P6-MATH-3", "P5A-P6-CERT-3", "P5A-P6-ENG-16",
)
PHASE6_FINAL_REVIEW_MEMOS = (
    "reviews/p5-phase-6-math-3.md",
    "reviews/p5-phase-6-cert-3.md",
    "reviews/p5-phase-6-eng-16.md",
)
PHASE6_ARTIFACTS = (
    "classification_common.py",
    "gf2_exhaustion.py",
    "gf2_exhaustion_certificate.bin",
    "gf2_tangent_stabilizer.py",
    "k33_reconstruction.py",
    "q_classification_attempts.py",
    "n3_cross_corpus.py",
    "n3_degeneration_probe.py",
    "classification_assemblies.py",
    "classification_assemblies.md",
    "classification_coverage.json",
    "p5_phase6_checks.py",
    "evidence/p5-phase-6-classification-assemblies.json",
    "plan-5.md",
    "claims_registry.json",
    "registry_taxonomy.json",
    "research-registry.md",
    "historical_threads.json",
    "implementation_status.json",
    "validate_claims.py",
    "verify_all.py",
    "reviews/p5-phase-6-math-1.md",
    "reviews/p5-phase-6-cert-1.md",
    "reviews/p5-phase-6-eng-1.md",
    "reviews/p5-phase-6-math-2.md",
    "reviews/p5-phase-6-cert-2.md",
    "reviews/p5-phase-6-eng-2.md",
    "reviews/p5-phase-6-eng-3.md",
    "reviews/p5-phase-6-eng-4.md",
    "reviews/p5-phase-6-math-3.md",
    "reviews/p5-phase-6-cert-3.md",
    "reviews/p5-phase-6-eng-5.md",
    "reviews/p5-phase-6-eng-6.md",
    "reviews/p5-phase-6-eng-7.md",
    "reviews/p5-phase-6-eng-8.md",
    "reviews/p5-phase-6-eng-9.md",
    "reviews/p5-phase-6-eng-10.md",
    "reviews/p5-phase-6-eng-11.md",
    "reviews/p5-phase-6-eng-12.md",
    "reviews/p5-phase-6-eng-13.md",
    "reviews/p5-phase-6-eng-14.md",
    "reviews/p5-phase-6-eng-15.md",
    "reviews/reviews.json",
    "reviews/finding-domains.json",
    "evidence/p5-phase-6.json",
)
PHASE6_FINAL_ARTIFACTS = PHASE6_ARTIFACTS + (
    "reviews/p5-phase-6-eng-16.md",
)
PHASE7_SUCCESSOR_ARTIFACTS = (
    "p5_phase7_checks.py",
    "p5_phase7_final_stage.py",
    "p5_phase6_checks.py",
    "p5_phase5_checks.py",
    "p5_phase4_checks.py",
    "p5_phase3_checks.py",
    "p5_phase2_checks.py",
    "p5_phase1_checks.py",
    "p5_phase0_checks.py",
    "evidence/p5-phase-7-integration.json",
    "evidence/p5-phase-7-formulations.json",
    "evidence/p5-phase-7-reviewed-sources.json",
    "evidence/p5-phase-7-unsigned-snapshot.json",
    "plan-5.md",
    "claims_registry.json",
    "registry_taxonomy.json",
    "research-registry.md",
    "historical_threads.json",
    "implementation_status.json",
    "validate_claims.py",
    "verify_all.py",
    "reviews/reviews.json",
    "reviews/finding-domains.json",
    "reviews/p5-phase-7-math-1.md",
    "reviews/p5-phase-7-eng-1.md",
    "reviews/p5-phase-7-math-2.md",
    "reviews/p5-phase-7-eng-2.md",
    "reviews/p5-phase-7-math-3.md",
    "reviews/p5-phase-7-eng-3.md",
)
PHASE7_FINAL_REVIEW_IDS = ("P5A-P7-MATH-4", "P5A-P7-ENG-4")
PHASE7_FINAL_ARTIFACTS = PHASE7_SUCCESSOR_ARTIFACTS + (
    "reviews/p5-phase-7-math-4.md",
    "reviews/p5-phase-7-eng-4.md",
    "evidence/p5-phase-7.json",
)

U3_COLLISION_ACCOUNTING = {
    "111-WLE23": (7_804, 7_804, 0, False),
    "112-WLE23": (6_012_679, 262_144, 5_750_535, True),
    "121-WLE23": (7_680, 7_680, 0, False),
    "122-WLE23": (10_512, 10_512, 0, False),
    "211-WLE23": (1_753_204_156, 262_144, 1_752_942_012, True),
    "212-WLE23": (1_750_545_332, 262_144, 1_750_283_188, True),
    "221-WLE23": (1_753_204_156, 262_144, 1_752_942_012, True),
    "222-WLE23": (1_750_545_332, 262_144, 1_750_283_188, True),
}


class Phase6VerificationError(ValueError):
    """A Phase-6 candidate, lifecycle record, or mutation is invalid."""


class _HostileEquality:
    def __hash__(self) -> int:
        raise RuntimeError("hostile hashing escaped an exact-type gate")

    def __eq__(self, other: object) -> bool:
        del other
        raise RuntimeError("hostile equality escaped an exact-type gate")


class _IntSubclass(int):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise Phase6VerificationError(message)


def _reject_difference(mutated: object, expected: object, label: str) -> None:
    require_rejected(
        lambda: require_exact(mutated, expected, label),
        label=label,
        error=Phase6SchemaError,
    )


def _verify_core_report(report: dict[str, object]) -> None:
    require(report["schema"] == "P5-PHASE-6-CLASSIFICATION-ASSEMBLIES-V1"
            and report["deliverable_id"] == "P5A-CLASSIFICATION-ASSEMBLIES"
            and report["phase"] == 6 and report["state"] == "in_progress"
            and report["candidate_for_independent_review"] is True
            and report["generated_on"] == "2026-08-08",
            "Phase-6 candidate identity or pinned date changed")
    require(report["review_ids"] == []
            and report["aggregate_evidence_created"] is False
            and report["waiver"] is None,
            "unsigned candidate fabricated review, aggregate, or waiver data")
    payload = dict(report)
    supplied_digest = payload.pop("payload_sha256_without_self")
    require(type(supplied_digest) is str
            and supplied_digest == canonical_sha256(payload),
            "candidate self-digest fails canonical reconstruction")

    assemblies = report["assemblies"]
    require(type(assemblies) is dict, "candidate assemblies are malformed")
    gf2 = assemblies["gf2_exhaustion"]
    require(gf2["certificate_sha256"] == CERTIFICATE_SHA256
            and gf2["line_count"] == 4_095
            and gf2["plane_count"] == 2_794_155
            and gf2["three_space_count"] == 854_628
            and gf2["rank_at_most_6_presentations"] == 0
            and gf2["rank_7_unordered_presentations"] == 36
            and gf2["rank_7_ordered_presentations"] == 181_440
            and gf2["rank_7_declared_action_orbits"] == 1
            and gf2["rank_oracles"] == [
                "high-pivot elimination", "additive-span closure"],
            "GF(2) exhaustion summary changed")
    require(gf2["line_segre_span_rank_histogram"]
            == {"0": 3_897, "1": 171, "2": 27}
            and gf2["plane_segre_span_rank_histogram"]
            == {"0": 2_407_230, "1": 319_068, "2": 63_402,
                "3": 4_167, "4": 288}
            and gf2["three_space_point_rank_histogram"]["7,7"] == 36,
            "GF(2) obstruction histograms changed")

    tangent = assemblies["gf2_action_and_tangent"]
    action_records = tangent["faithful_action_descriptors_and_fingerprints"]
    require(tangent["faithful_target_action_order"] == 1_296
            and tangent["faithful_action_distinct_linear_map_count"] == 1_296
            and type(action_records) is list and len(action_records) == 1_296
            and len({record["fingerprint_sha256"]
                     for record in action_records}) == 1_296
            and tangent["faithful_action_fingerprint_stream_sha256"]
            == "900410db17af6332407d53a71a219f6bad4f6a4dab0998d11fd158e7aedb06dc"
            and tangent["faithful_action_generator_count"] == 8
            and tangent["faithful_action_generator_left_closure_verified"] is True
            and tangent["faithful_presentation_orbit_size"] == 36
            and tangent["presentation_stabilizer_order"] == 36,
            "faithful GF(2) action/orbit/stabilizer summary changed")
    require(tangent["jacobian_rank"] == 61
            and tangent["kernel_dimension"] == 23
            and tangent["kernel_map_count"] == 36
            and tangent["homomorphism_law_verified"] is True
            and tangent["fixed_dimension_histogram"]
            == {"4": 6, "5": 10, "7": 2, "9": 2,
                "12": 12, "13": 3, "23": 1}
            and tangent["common_invariant_dimension"] == 1
            and tangent["common_invariant_coordinate_mask_hex"] == "0x6bb138"
            and tangent["common_invariant_variable_mask_hex"]
            == "0x6bd6dbd6dbb6dd6b6b000"
            and tangent["burnside_fixed_vector_sum"] == 8_464_032
            and tangent["kernel_vector_orbit_count"] == 235_112,
            "presentation-stabilizer kernel representation changed")
    mover = tangent["ambient_mover"]
    require(mover["fixes_target"] is True
            and mover["fixes_presentation"] is False
            and mover["basis_zero_derivative_image_hex"] == "0x9d"
            and mover["basis_zero_failing_original_jacobian_rows"]
            == [32, 35, 44, 47]
            and mover["moved_jacobian_rank"] == 61
            and mover["moved_jacobian_nullity"] == 23
            and mover["transported_basis_rank"] == 23
            and mover["kernel_transport_is_equality"] is True
            and mover["all_23_basis_images_annihilate_moved_jacobian"] is True
            and mover["all_23_basis_images_annihilate_original_jacobian"] is False,
            "ambient kernel-transport obstruction changed")

    k33 = assemblies["gf2_k33_reconstruction"]
    require(k33["classification_cases"] == 36
            and k33["simultaneous_automorphisms_per_case"] == 6
            and k33["legal_factor_permutations"] == 6
            and k33["transport_checks"] == 1_296
            and k33["bipartition_is_unordered"] is True
            and k33["hamiltonian_rim_claimed"] is False
            and k33["optional_representative_rim_noninvariance"]
            == {"moved_by": 4, "preserved_by": 2}
            and len(k33["representative_to_case_witnesses"]) == 36
            and all(witness["all_isomorphism_count"] == 36
                    and witness["isomorphisms_per_legal_factor_order"] == 6
                    for witness in k33["representative_to_case_witnesses"]),
            "unlabeled K3,3 reconstruction coverage changed")

    q = assemblies["q_and_finite_attempts"]
    theta = q["q_theta_sign_cube_substitution"]
    require(theta["assignment_count"] == 2_187
            and theta["pivot_count"] == 7
            and theta["assignment_pivot_evaluations"] == 15_309
            and theta["compatible_assignment_count"] == 1
            and theta["compatible_assignment"] == [1] * 7
            and all(branch["outcomes"] == {
                "-1": {"cases": 729, "target_passes": 0},
                "0": {"cases": 729, "target_passes": 0},
                "+1": {"cases": 729, "target_passes": 729},
            } for branch in theta["pivot_branches"]),
            "Q theta sign-cube totals or unique all-one solution changed")
    gram = q["signed_gram_descent_counterexample"]
    require(gram["generator_checked"] is True
            and gram["inverse_checked"] is True
            and gram["sandwich_mismatch_count"] == 49
            and gram["inverse_sandwich_mismatch_count"] == 49
            and gram["seven_slot_correlated_sign_gauge_classes"] == 16_384
            and gram["every_correlated_sign_gauge_class_preserves_expanded_terms"]
            is True
            and len(gram["factor_symmetry_branches_checked"]) == 6
            and gram["terminal"] == "THM-NEG",
            "signed-Gram same-orbit counterexample changed")
    extension_rows = q["finite_extension_normal_form_preflight"]["rows"]
    require([(row["field"], row["exact_action_states_required_by_preregistered_algorithm"])
             for row in extension_rows]
            == [("GF(4)", 34_992_000), ("GF(8)", 263_473_523_712)]
            and all(row["group_element_cap"] == 250_000
                    and row["cpu_seconds_cap"] == 3_600
                    and row["cpu_seconds_consumed"] == 0
                    and row["cpu_cap_reached"] is False
                    and "CPU cap is therefore unused" in row["preflight_trigger"]
                    and row["enumeration_started"] is False
                    for row in extension_rows),
            "finite-extension preflight frontier changed")
    u3 = q["structured_u3_isd_frontier"]
    require(u3["rank_one_dictionary_count"] == 91_125
            and u3["global_syndrome_rank"] == 729
            and u3["global_kernel_dimension"] == 90_396
            and u3["global_weight_one_columns_checked"] == 91_125
            and u3["global_weight_one_hits"] == 0
            and u3["global_weight_two_complement_lookups"] == 91_125
            and u3["global_unordered_weight_two_hits"] == 0
            and u3["profile_column_counts"] == {
                "111-WLE23": 729, "112-WLE23": 2_916,
                "121-WLE23": 2_916, "122-WLE23": 11_664,
                "211-WLE23": 2_916, "212-WLE23": 11_664,
                "221-WLE23": 11_664, "222-WLE23": 46_656,
            }
            and len(u3["branches"]) == 8
            and u3["systematic_information_set_trials"] == 8
            and u3["dumer_p1_trials"] == 8
            and u3["maximum_trials"] == 2 ** 28
            and u3["memory_cap_bytes"] == 4 * 1024 ** 3,
            "structured U3 executed tranche or frontier changed")
    u3_by_branch = {branch["branch"]: branch for branch in u3["branches"]}
    require(len(u3_by_branch) == len(u3["branches"])
            and set(u3_by_branch) == set(U3_COLLISION_ACCOUNTING),
            "structured U3 detailed branch domain changed")
    for branch_id, expected_accounting in U3_COLLISION_ACCOUNTING.items():
        branch = u3_by_branch[branch_id]
        dumer = branch["dumer_p1_trial"]
        available, checked, unvisited, cap_reached = expected_accounting
        require(dumer["birthday_collisions_available"] == available
                and dumer["birthday_collisions_checked"] == checked
                and dumer["birthday_collisions_unvisited"] == unvisited
                and dumer["birthday_collision_visit_cap"] == 2 ** 18
                and dumer["birthday_collision_visit_cap_reached"]
                    is cap_reached
                and available == checked + unvisited
                and checked == min(available, 2 ** 18)
                and cap_reached == (available > 2 ** 18),
                f"structured U3 collision accounting changed for {branch_id}")
        frontier = branch["unexplored_frontier"]
        collision_frontier = [
            item for item in frontier
            if type(item) is str and "p=1 collisions" in item
        ]
        require(collision_frontier == (
                    [f"{unvisited} p=1 collisions after the deterministic visit cap"]
                    if unvisited else []),
                f"structured U3 detailed false frontier for {branch_id}")
    exact_111 = next(branch for branch in u3["branches"]
                     if branch["branch"] == "111-WLE23")
    require(exact_111["disposition"] == "exact-negative"
            and exact_111["exact_111_unique_target_weight"] == 27
            and exact_111["terminal"] == "THM-NEG",
            "U3 111 exact-negative branch changed")

    n3 = assemblies["n3_cross_corpus"]
    require(n3["manifest_verified_offline"] is True
            and n3["network_accessed"] is False
            and n3["external_observation_promotion_forbidden"] is True
            and n3["pair_count"] == 6
            and n3["rational_pairwise_relations"]["pairs_decided_offline"] == 0
            and len(n3["sources"]) == 4,
            "N3 source-honest corpus boundary changed")
    for source in n3["sources"]:
        predicates = source["preregistered_source_bound_predicates"]
        require(source["offline_source_available"] is False
                and source["source_gate_terminal"] == "unavailable_at_source_gate"
                and predicates["source_gate"]["parent_checks_executed"] == 0
                and predicates["bounded_simultaneous_factor_rank_profile"]
                    ["simultaneous_subset_records_declared"] == 2_048
                and predicates["bounded_simultaneous_factor_rank_profile"]
                    ["factor_rank_queries_declared_total"] == 6_147
                and predicates["projective_chart_fingerprint"]
                    ["normalized_projective_scalars_declared"] == 621
                and predicates["coordinate_222_restriction_predicate"]
                    ["cartesian_restriction_records_declared"] == 27
                and predicates["bounded_factor_matroid_minor_profile"]
                    ["minor_full_ground_rank_records_declared"] == 1_656
                and predicates["restricted_seven_slot_direct_summand_and_theta"]
                    ["candidate_pairs_declared"] == 6_619_239
                and predicates["restricted_seven_slot_direct_summand_and_theta"]
                    ["candidate_pairs_executed"] == 0
                and predicates["GF2_collision_sieve"]["reductions_executed"] == 0
                and predicates["GF2_collision_sieve"]
                    ["counts_as_rational_evidence"] is False
                and predicates["exact_Q_tangent"]["certificates_executed"] == 0,
                "N3 predicate preregistration or source-gate count changed")
    degeneration = assemblies["n3_degenerations"]
    require(degeneration["source_payloads_available"] == 0
            and degeneration["network_accessed"] is False
            and degeneration["complete_degeneration_neighborhood"]
                ["parameter_branches"] == 34_344
            and all(scheme["shape_count"] == 4
                    and scheme["preregistered_parameter_branches"] == 8_586
                    and scheme["nontrivial_probes_executed"] == 0
                    for scheme in degeneration["schemes"]),
            "N3 degeneration domain or honest source gate changed")


def _verify_coverage(
    coverage: dict[str, object], report: dict[str, object],
) -> None:
    taxonomy = phase6_row_index(TAXONOMY_PATH)
    require(set(taxonomy) == set(TERMINALS) and len(taxonomy) == 29,
            "Phase-6 terminal domain is not the exact 29-row taxonomy")
    require(coverage["schema"] == "P5-COVERAGE-LEDGER-V1"
            and coverage["phase"] == 6 and coverage["row_count"] == 29
            and coverage["terminal_map"] == dict(sorted(TERMINALS.items())),
            "Phase-6 coverage header or terminal map changed")
    expected = {
        (row_id, branch)
        for row_id, row in taxonomy.items()
        for branch in row["coverage"]["branch_ids"]
    }
    records = coverage["records"]
    actual = {(record["row_id"], record["branch_id"]) for record in records}
    require(len(actual) == len(records)
            and actual == expected
            and coverage["branch_record_count"] == len(records),
            "coverage ledger omits, duplicates, or invents a taxonomy branch")
    u3_branches = report["assemblies"]["q_and_finite_attempts"] \
        ["structured_u3_isd_frontier"]["branches"]
    u3_by_branch = {
        branch["branch"]: branch for branch in u3_branches
        if type(branch) is dict and type(branch.get("branch")) is str
    }
    require(len(u3_by_branch) == len(u3_branches) == 8
            and set(u3_by_branch) == set(U3_COLLISION_ACCOUNTING),
            "coverage cannot bind the exact detailed U3 branch domain")
    u3_seen: set[str] = set()
    for record in records:
        row = taxonomy[record["row_id"]]
        require(record["universe_id"] == row["coverage"]["universe_id"]
                and f"terminal={TERMINALS[record['row_id']]}" in record["evidence"],
                "coverage record is not bound to its taxonomy universe/terminal")
        if record["disposition"] == "capped-inconclusive":
            require(type(record["cap"]) is str and bool(record["cap"])
                    and type(record["unexplored"]) is list
                    and bool(record["unexplored"]),
                    "inconclusive branch lacks an exact cap or frontier")
            if record["row_id"] == "RR-P3-GENERAL-FINITE-NORMAL-FORM/GF2K-N2":
                require("250,000" in record["cap"]
                        and "3,600 CPU seconds" in record["cap"]
                        and "CPU cap was unused" in record["cap"],
                        "finite-extension ledger lost a declared state/CPU cap")
            if record["row_id"] == "RR-P6-STRUCTURED-U3-ISD-LIFT" \
                    and record["branch_id"] != "111-WLE23":
                require("visit_cap=262144" in record["cap"]
                        and "2^28 Dumer trials" in record["cap"]
                        and "4 GiB resident memory" in record["cap"],
                        "U3 ledger lost its executed or hard resource ceiling")
        else:
            require(record["disposition"] in {"exact-positive", "exact-negative"}
                    and record["cap"] is None and record["unexplored"] == [],
                    "exact branch carries a cap/frontier or illegal disposition")
        if record["row_id"] == "RR-P6-STRUCTURED-U3-ISD-LIFT":
            branch_id = record["branch_id"]
            u3_seen.add(branch_id)
            detail = u3_by_branch[branch_id]
            dumer = detail["dumer_p1_trial"]
            available = dumer["birthday_collisions_available"]
            checked = dumer["birthday_collisions_checked"]
            unvisited = dumer["birthday_collisions_unvisited"]
            visit_cap = dumer["birthday_collision_visit_cap"]
            cap_reached = dumer["birthday_collision_visit_cap_reached"]
            require(all(type(value) is int for value in (
                        available, checked, unvisited, visit_cap))
                    and type(cap_reached) is bool
                    and available == checked + unvisited
                    and checked == min(available, visit_cap)
                    and cap_reached == (available > visit_cap),
                    f"detailed U3 collision accounting is invalid for {branch_id}")
            accounting = (
                f"p1_collision_accounting available={available} "
                f"checked={checked} unvisited={unvisited} "
                f"visit_cap={visit_cap} "
                f"cap_reached={'true' if cap_reached else 'false'}"
            )
            require(record["evidence"].count(accounting) == 1,
                    f"U3 evidence is not cross-bound for {branch_id}")
            p1_frontier = [
                item for item in record["unexplored"]
                if type(item) is str and item.startswith(
                    "p1_unvisited_collisions=")
            ]
            require(p1_frontier == (
                        [f"p1_unvisited_collisions={unvisited}"]
                        if unvisited else []),
                    f"U3 coverage collision frontier is false for {branch_id}")
            if branch_id == "111-WLE23":
                require(record["disposition"] == "exact-negative"
                        and record["cap"] is None and not cap_reached,
                        "U3 111 exact branch gained a cap or wrong status")
            else:
                require(record["disposition"] == "capped-inconclusive"
                        and accounting in record["cap"],
                        f"U3 cap is not cross-bound for {branch_id}")
    require(u3_seen == set(U3_COLLISION_ACCOUNTING),
            "coverage did not cross-bind all eight U3 branches")


def _certificate_mutations() -> None:
    raw = DEFAULT_CERTIFICATE.read_bytes()
    require(file_sha256(DEFAULT_CERTIFICATE) == CERTIFICATE_SHA256,
            "pinned GF(2) certificate hash changed")
    _, residues = segre_buckets()
    spaces = exhaustion_module._three_spaces(residues)

    def rejected(path: Path, label: str) -> None:
        with patch.object(exhaustion_module, "_three_spaces",
                          return_value=spaces):
            require_rejected(
                lambda: verify_certificate(path), label=label,
                error=ExhaustionError)

    offset = HEADER.size
    with TemporaryDirectory(prefix="p5-phase6-cert-") as directory:
        root = Path(directory)

        omitted = root / "omitted.bin"
        omitted.write_bytes(raw[:offset] + raw[offset + D5.size:] + raw[-D5.size:])
        rejected(omitted, "omitted first line record")

        reordered = root / "reordered.bin"
        reordered.write_bytes(
            raw[:offset] + raw[offset + D5.size:offset + 2 * D5.size]
            + raw[offset:offset + D5.size] + raw[offset + 2 * D5.size:])
        rejected(reordered, "reordered first line records")

        duplicated = root / "duplicated.bin"
        duplicated.write_bytes(
            raw[:offset + D5.size] + raw[offset:offset + D5.size]
            + raw[offset + 2 * D5.size:])
        rejected(duplicated, "duplicated first line record")

        corrupt = bytearray(raw)
        corrupt[offset + D5.size - 1] ^= 1
        corrupt_path = root / "rank-corrupt.bin"
        corrupt_path.write_bytes(corrupt)
        rejected(corrupt_path, "corrupt first line obstruction rank")

        truncated = root / "truncated.bin"
        truncated.write_bytes(raw[:-1])
        rejected(truncated, "truncated certificate")

        appended = root / "appended.bin"
        appended.write_bytes(raw + b"\0")
        rejected(appended, "certificate with trailing byte")

        oversized = root / "oversized.bin"
        with oversized.open("wb") as handle:
            handle.truncate(MAX_CERTIFICATE_BYTES + 1)
        rejected(oversized, "certificate beyond hard byte cap")

        symlink = root / "certificate-link.bin"
        symlink.symlink_to(DEFAULT_CERTIFICATE)
        rejected(symlink, "symlink certificate")

        race = root / "race.bin"
        replacement = root / "race-replacement.bin"
        race.write_bytes(raw)
        replacement.write_bytes(raw)
        original_open = exhaustion_module.os.open

        def replace_before_open(path: object, flags: int) -> int:
            if Path(path) == race:
                os.replace(replacement, race)
            return original_open(path, flags)

        with patch.object(exhaustion_module.os, "open",
                          side_effect=replace_before_open), \
                patch.object(exhaustion_module, "_three_spaces",
                             return_value=spaces):
            require_rejected(
                lambda: verify_certificate(race),
                label="deterministic certificate identity change during open",
                error=ExhaustionError,
            )

        for consumed, label in (
            (HEADER.size, "same-inode mutation after certificate header"),
            (HEADER.size + D5.size,
             "same-inode mutation after first certificate record"),
        ):
            same_inode = root / f"same-inode-{consumed}.bin"
            same_inode.write_bytes(raw)
            descriptor, opened = _safe_open_certificate(same_inode)
            try:
                _read_exact(descriptor, consumed)
                identity_before = (same_inode.stat().st_ino,
                                   same_inode.stat().st_size)
                with same_inode.open("r+b") as handle:
                    first = handle.read(1)
                    handle.seek(0)
                    handle.write(bytes([first[0] ^ 1]))
                    handle.flush()
                    os.fsync(handle.fileno())
                require((same_inode.stat().st_ino, same_inode.stat().st_size)
                        == identity_before,
                        "certificate mutation fixture changed inode or size")
                require_rejected(
                    lambda descriptor=descriptor, opened=opened,
                    same_inode=same_inode: _require_certificate_snapshot(
                        descriptor, opened, same_inode),
                    label=label,
                    error=ExhaustionError,
                )
            finally:
                os.close(descriptor)


def _structured_mutations(report: dict[str, object]) -> None:
    mutation = deepcopy(report)
    mutation["assemblies"]["gf2_action_and_tangent"] \
        ["faithful_action_distinct_linear_map_count"] = 2_592
    _reject_difference(mutation, report, "invented 2,592 faithful action maps")

    mutation = deepcopy(report)
    mutation["assemblies"]["gf2_action_and_tangent"] \
        ["common_invariant_coordinate_mask_hex"] = "0x1"
    _reject_difference(mutation, report, "identity-only invariant vector")

    mutation = deepcopy(report)
    mutation["assemblies"]["gf2_action_and_tangent"] \
        ["ambient_mover"]["basis_zero_failing_original_jacobian_rows"] = []
    _reject_difference(mutation, report, "ambient mover obstruction erased")

    mutation = deepcopy(report)
    mutation["assemblies"]["gf2_action_and_tangent"] \
        ["fixed_dimension_histogram"]["4"] = 5
    _reject_difference(mutation, report, "fixed-space histogram mutation")

    mutation = deepcopy(report)
    mutation["assemblies"]["gf2_k33_reconstruction"] \
        ["representative_to_case_witnesses"][0]["all_isomorphism_count"] = 35
    _reject_difference(mutation, report, "K3,3 cross-case witness omitted")

    mutation = deepcopy(report)
    mutation["assemblies"]["gf2_k33_reconstruction"] \
        ["hamiltonian_rim_claimed"] = True
    _reject_difference(mutation, report, "invented canonical K3,3 rim")

    q = report["assemblies"]["q_and_finite_attempts"]
    mutation = deepcopy(report)
    mutation["assemblies"]["q_and_finite_attempts"] \
        ["q_theta_sign_cube_substitution"]["compatible_assignment_count"] = 729
    _reject_difference(mutation, report, "729 global sign assignments conflation")

    mutation = deepcopy(report)
    mutation["assemblies"]["q_and_finite_attempts"] \
        ["signed_gram_descent_counterexample"]["inverse_checked"] = False
    _reject_difference(mutation, report, "signed-Gram inverse omitted")

    mutation = deepcopy(report)
    mutation["assemblies"]["q_and_finite_attempts"] \
        ["signed_gram_descent_counterexample"] \
        ["every_correlated_sign_gauge_class_preserves_expanded_terms"] = False
    _reject_difference(mutation, report, "signed-Gram gauge branch mutation")

    mutation = deepcopy(report)
    mutation["assemblies"]["q_and_finite_attempts"] \
        ["structured_u3_isd_frontier"]["branches"][1] \
        ["dumer_p1_trial"]["birthday_collision_visit_cap"] += 1
    _reject_difference(mutation, report, "U3 collision cap mutation")
    mutation = deepcopy(report)
    mutation["assemblies"]["q_and_finite_attempts"] \
        ["finite_extension_normal_form_preflight"]["rows"][0] \
        ["cpu_seconds_cap"] = 3_599
    _reject_difference(mutation, report, "finite-extension CPU cap mutation")
    mutation = deepcopy(report)
    mutation["assemblies"]["q_and_finite_attempts"] \
        ["structured_u3_isd_frontier"]["maximum_trials"] = 2 ** 27
    _reject_difference(mutation, report, "U3 hard trial ceiling mutation")
    require(q["q_theta_sign_cube_substitution"]["compatible_assignment_count"] == 1,
            "unique all-one Q assignment was not pinned")

    mutation = deepcopy(report)
    source = mutation["assemblies"]["n3_cross_corpus"]["sources"][0]
    source["offline_source_available"] = True
    source["preregistered_source_bound_predicates"] \
        ["coordinate_222_restriction_predicate"]["restriction_records_executed"] = 1
    _reject_difference(mutation, report, "N3 source-gate promotion")

    mutation = deepcopy(report)
    mutation["assemblies"]["n3_degenerations"]["schemes"][0] \
        ["preregistered_parameter_branches"] = 8_585
    _reject_difference(mutation, report, "N3 degeneration domain omission")


def _expected_phase6_aggregate() -> dict[str, object]:
    return {
        "schema_version": 1,
        "records": [{
            "deliverable_id": "P5A-CLASSIFICATION-ASSEMBLIES",
            "date": "2026-08-08",
            "result": "pass",
            "commands": [
                {"command": PHASE6_ACCEPTANCE[0], "result": "pass"},
                {"command": PHASE6_ACCEPTANCE[1], "result": "pass"},
            ],
            "frozen_reports": [
                {
                    "path": (
                        "evidence/"
                        "p5-phase-6-classification-assemblies.json"
                    ),
                    "sha256": REPORT_SHA256,
                },
                {
                    "path": "classification_coverage.json",
                    "sha256": COVERAGE_SHA256,
                },
            ],
            "review_ids": list(PHASE6_SIGNING_REVIEW_IDS),
        }],
    }


def _expected_phase6_reviews() -> dict[str, dict[str, object]]:
    deliverable = ["P5A-CLASSIFICATION-ASSEMBLIES"]
    zero = {"blockers": 0, "majors": 0, "minors": 0}
    return {
        "P5A-P6-MATH-1": {
            "id": "P5A-P6-MATH-1", "phase": 6,
            "role": "mathematics_scope", "reviewer": "/root/phase2_impl",
            "outcome": "not_clear",
            "counts": {"blockers": 0, "majors": 0, "minors": 1},
            "reviewed_deliverables": deliverable,
            "findings": ["P5A6-MATH-001"], "closes": [],
        },
        "P5A-P6-CERT-1": {
            "id": "P5A-P6-CERT-1", "phase": 6,
            "role": "adversarial_certificate",
            "reviewer": "/root/phase2_impl", "outcome": "not_clear",
            "counts": {"blockers": 0, "majors": 0, "minors": 1},
            "reviewed_deliverables": deliverable,
            "findings": ["P5A6-CERT-001"], "closes": [],
        },
        "P5A-P6-ENG-1": {
            "id": "P5A-P6-ENG-1", "phase": 6,
            "role": "engineering",
            "reviewer": "/root/phase6_impl/track_a_audit",
            "outcome": "not_clear",
            "counts": {"blockers": 0, "majors": 3, "minors": 0},
            "reviewed_deliverables": deliverable,
            "findings": [
                "P5A6-ENG-001", "P5A6-ENG-002", "P5A6-ENG-003",
            ],
            "closes": [],
        },
        "P5A-P6-MATH-2": {
            "id": "P5A-P6-MATH-2", "phase": 6,
            "role": "mathematics_scope", "reviewer": "/root/phase2_impl",
            "outcome": "clear", "counts": zero,
            "reviewed_deliverables": deliverable, "findings": [],
            "closes": ["P5A6-MATH-001"],
        },
        "P5A-P6-CERT-2": {
            "id": "P5A-P6-CERT-2", "phase": 6,
            "role": "adversarial_certificate",
            "reviewer": "/root/phase2_impl", "outcome": "clear",
            "counts": zero, "reviewed_deliverables": deliverable,
            "findings": [], "closes": ["P5A6-CERT-001"],
        },
        "P5A-P6-ENG-2": {
            "id": "P5A-P6-ENG-2", "phase": 6,
            "role": "engineering", "reviewer": "/root/phase2_impl",
            "outcome": "not_clear",
            "counts": {"blockers": 0, "majors": 1, "minors": 0},
            "reviewed_deliverables": deliverable,
            "findings": ["P5A6-ENG-004"], "closes": [],
        },
        "P5A-P6-ENG-3": {
            "id": "P5A-P6-ENG-3", "phase": 6,
            "role": "engineering",
            "reviewer": "/root/phase6_eng_rereview",
            "outcome": "not_clear",
            "counts": {"blockers": 0, "majors": 1, "minors": 0},
            "reviewed_deliverables": deliverable,
            "findings": ["P5A6-ENG-005"], "closes": [],
        },
        "P5A-P6-ENG-4": {
            "id": "P5A-P6-ENG-4", "phase": 6,
            "role": "engineering",
            "reviewer": "/root/phase6_eng_review4", "outcome": "clear",
            "counts": zero, "reviewed_deliverables": deliverable,
            "findings": [],
            "closes": [
                "P5A6-ENG-001", "P5A6-ENG-002", "P5A6-ENG-003",
                "P5A6-ENG-004", "P5A6-ENG-005",
            ],
        },
        "P5A-P6-MATH-3": {
            "id": "P5A-P6-MATH-3", "phase": 6,
            "role": "mathematics_scope",
            "reviewer": "/root/phase6_math_final", "outcome": "clear",
            "counts": zero, "reviewed_deliverables": deliverable,
            "findings": [], "closes": [],
        },
        "P5A-P6-CERT-3": {
            "id": "P5A-P6-CERT-3", "phase": 6,
            "role": "adversarial_certificate",
            "reviewer": "/root/phase6_cert_final", "outcome": "clear",
            "counts": zero, "reviewed_deliverables": deliverable,
            "findings": [], "closes": [],
        },
        "P5A-P6-ENG-5": {
            "id": "P5A-P6-ENG-5", "phase": 6,
            "role": "engineering", "reviewer": "/root/phase6_eng_final",
            "outcome": "not_clear",
            "counts": {"blockers": 0, "majors": 1, "minors": 0},
            "reviewed_deliverables": deliverable,
            "findings": ["P5A6-ENG-006"], "closes": [],
        },
        "P5A-P6-ENG-6": {
            "id": "P5A-P6-ENG-6", "phase": 6,
            "role": "engineering", "reviewer": "/root/phase6_eng_round6",
            "outcome": "not_clear",
            "counts": {"blockers": 0, "majors": 1, "minors": 0},
            "reviewed_deliverables": deliverable,
            "findings": ["P5A6-ENG-007"],
            "closes": ["P5A6-ENG-006"],
        },
        "P5A-P6-ENG-7": {
            "id": "P5A-P6-ENG-7", "phase": 6,
            "role": "engineering", "reviewer": "/root/phase6_eng_round7",
            "outcome": "not_clear",
            "counts": {"blockers": 0, "majors": 1, "minors": 0},
            "reviewed_deliverables": deliverable,
            "findings": ["P5A6-ENG-008"],
            "closes": ["P5A6-ENG-007"],
        },
        "P5A-P6-ENG-8": {
            "id": "P5A-P6-ENG-8", "phase": 6,
            "role": "engineering", "reviewer": "/root/phase6_eng_round8",
            "outcome": "not_clear",
            "counts": {"blockers": 0, "majors": 1, "minors": 0},
            "reviewed_deliverables": deliverable,
            "findings": ["P5A6-ENG-009"],
            "closes": ["P5A6-ENG-008"],
        },
        "P5A-P6-ENG-9": {
            "id": "P5A-P6-ENG-9", "phase": 6,
            "role": "engineering", "reviewer": "/root/phase6_eng_round9",
            "outcome": "not_clear",
            "counts": {"blockers": 0, "majors": 1, "minors": 0},
            "reviewed_deliverables": deliverable,
            "findings": ["P5A6-ENG-010"],
            "closes": ["P5A6-ENG-009"],
        },
        "P5A-P6-ENG-10": {
            "id": "P5A-P6-ENG-10", "phase": 6,
            "role": "engineering", "reviewer": "/root/phase6_eng_round10",
            "outcome": "not_clear",
            "counts": {"blockers": 0, "majors": 1, "minors": 0},
            "reviewed_deliverables": deliverable,
            "findings": ["P5A6-ENG-011"],
            "closes": ["P5A6-ENG-010"],
        },
        "P5A-P6-ENG-11": {
            "id": "P5A-P6-ENG-11", "phase": 6,
            "role": "engineering", "reviewer": "/root/phase6_eng_round11",
            "outcome": "not_clear",
            "counts": {"blockers": 0, "majors": 1, "minors": 0},
            "reviewed_deliverables": deliverable,
            "findings": ["P5A6-ENG-012"],
            "closes": ["P5A6-ENG-011"],
        },
        "P5A-P6-ENG-12": {
            "id": "P5A-P6-ENG-12", "phase": 6,
            "role": "engineering", "reviewer": "/root/phase6_eng_round12",
            "outcome": "not_clear",
            "counts": {"blockers": 0, "majors": 1, "minors": 0},
            "reviewed_deliverables": deliverable,
            "findings": ["P5A6-ENG-013"],
            "closes": ["P5A6-ENG-012"],
        },
        "P5A-P6-ENG-13": {
            "id": "P5A-P6-ENG-13", "phase": 6,
            "role": "engineering", "reviewer": "/root/phase6_eng_round13",
            "outcome": "not_clear",
            "counts": {"blockers": 0, "majors": 1, "minors": 0},
            "reviewed_deliverables": deliverable,
            "findings": ["P5A6-ENG-014"],
            "closes": ["P5A6-ENG-013"],
        },
        "P5A-P6-ENG-14": {
            "id": "P5A-P6-ENG-14", "phase": 6,
            "role": "engineering", "reviewer": "/root/phase6_eng_round14",
            "outcome": "not_clear",
            "counts": {"blockers": 0, "majors": 1, "minors": 0},
            "reviewed_deliverables": deliverable,
            "findings": ["P5A6-ENG-015"],
            "closes": ["P5A6-ENG-014"],
        },
        "P5A-P6-ENG-15": {
            "id": "P5A-P6-ENG-15", "phase": 6,
            "role": "engineering", "reviewer": "/root/phase6_eng_round15",
            "outcome": "not_clear",
            "counts": {"blockers": 0, "majors": 1, "minors": 0},
            "reviewed_deliverables": deliverable,
            "findings": ["P5A6-ENG-016"],
            "closes": ["P5A6-ENG-015"],
        },
        "P5A-P6-ENG-16": {
            "id": "P5A-P6-ENG-16", "phase": 6,
            "role": "engineering", "reviewer": "/root/phase6_eng_round16",
            "outcome": "clear", "counts": zero,
            "reviewed_deliverables": deliverable,
            "findings": [], "closes": ["P5A6-ENG-016"],
        },
    }


PHASE6_REVIEW_MEMO_SHA256 = {
    "reviews/p5-phase-6-math-1.md":
        "d67a5d8b47e9d0d11dee197c675fe539a324f9a7d6552ac45bd5565d5d0052e2",
    "reviews/p5-phase-6-cert-1.md":
        "136d293e28b1f8eda2ee65141b3850c17f200b5082999e7bf74f2ecaf9533fa2",
    "reviews/p5-phase-6-eng-1.md":
        "e6944fd73834074c9d4600d2a2cdbd83012e420c3c1d319027e0c4e0326a5909",
    "reviews/p5-phase-6-math-2.md":
        "297d257cdba8f39aed92f29a2b974f11158b7183ad1ca288278363da26642b3a",
    "reviews/p5-phase-6-cert-2.md":
        "45246652fbcbfe3fc52c0d4fa1b0e101cf0635052e7054b965dd067322d15174",
    "reviews/p5-phase-6-eng-2.md":
        "5a04a5ebe4d654fc864ec6f4559b9f960cd7b0c049d11fc9f64f3f8230718d33",
    "reviews/p5-phase-6-eng-3.md":
        "483d577ac9c4afa28c8f734faa9c9e8b198939e98d0dfce685cab31c6f08105f",
    "reviews/p5-phase-6-eng-4.md":
        "ab3046f5eacd746e9d4d1fb0ef7996fcb88274840f13dc552f3799483614d054",
    "reviews/p5-phase-6-math-3.md":
        "313451b1a71061bf5de8b9f56e239d3ff96d2a024da9bae863c74d009d6cba03",
    "reviews/p5-phase-6-cert-3.md":
        "40b31158162b6cbb0e5d5faabe0080d364d2773be19b8b5c3dfb7279a99fc552",
    "reviews/p5-phase-6-eng-5.md":
        "b77b1d9e9c192939983e758628a6f5fe4cf73a8297a9bd6835793366a27f0046",
    "reviews/p5-phase-6-eng-6.md":
        "2a67e3e6c76f9ef61ecdd954b973c32362dee716f4afe8b8db7a20a99ec716fc",
    "reviews/p5-phase-6-eng-7.md":
        "129fe5605e5149e504d8619e0419c573ceaf0fc75fec1dfca7ac352b8e3c4f41",
    "reviews/p5-phase-6-eng-8.md":
        "3b44fe2e4692648979971b1a89f0f4a851c6a8ee6655d66d2593bf49737f30f1",
    "reviews/p5-phase-6-eng-9.md":
        "6076d1b0b091b628d557b84430a9aeb7fcb3a4ecc80d8886c12fd54199134b0c",
    "reviews/p5-phase-6-eng-10.md":
        "9b6efa97d594762c7cb8de30fb7096c26a1cf0bad3513ddf609bb4f6e0c61658",
    "reviews/p5-phase-6-eng-11.md":
        "f69537cb0c4b869c07bbf057e0dfa892fd010e1aa0bd7d319710262e2c367d72",
    "reviews/p5-phase-6-eng-12.md":
        "5f6052397057403db17527f796e3d72eb88bc45a6db9905d9d0349dbfa710a72",
    "reviews/p5-phase-6-eng-13.md":
        "9f17d24d96df6a8c4c88300d3c22d2db8d0a32a7dad35b461ee4aa4d58cb1fab",
    "reviews/p5-phase-6-eng-14.md":
        "3c682a9dedb1875204e17405d4c1e70164f173ef07c6eedb39d2cd97921aebdb",
    "reviews/p5-phase-6-eng-15.md":
        "c5aad36576e10f9135ac026266ab61b0b4167db87410c74766f7b66a7e564e9f",
    "reviews/p5-phase-6-eng-16.md":
        "2a41d757521312afbfd589bf2ddde942f5805b35aedd46baa93a0407838e1ad3",
}


def _expected_phase6_finding_events() -> list[dict[str, object]]:
    deliverable = ["P5A-CLASSIFICATION-ASSEMBLIES"]
    return [{
        "sequence": 57, "event": "opened", "phase": 6,
        "role": "mathematics_scope",
        "reviewed_deliverables": deliverable,
        "review_id": "P5A-P6-MATH-1",
        "finding_ids": ["P5A6-MATH-001"], "disposition": "open",
    }, {
        "sequence": 58, "event": "opened", "phase": 6,
        "role": "adversarial_certificate",
        "reviewed_deliverables": deliverable,
        "review_id": "P5A-P6-CERT-1",
        "finding_ids": ["P5A6-CERT-001"], "disposition": "open",
    }, {
        "sequence": 59, "event": "opened", "phase": 6,
        "role": "engineering", "reviewed_deliverables": deliverable,
        "review_id": "P5A-P6-ENG-1",
        "finding_ids": [
            "P5A6-ENG-001", "P5A6-ENG-002", "P5A6-ENG-003",
        ],
        "disposition": "open",
    }, {
        "sequence": 60, "event": "closed", "phase": 6,
        "role": "mathematics_scope",
        "reviewed_deliverables": deliverable,
        "review_id": "P5A-P6-MATH-2",
        "finding_ids": ["P5A6-MATH-001"], "disposition": "closed",
    }, {
        "sequence": 61, "event": "closed", "phase": 6,
        "role": "adversarial_certificate",
        "reviewed_deliverables": deliverable,
        "review_id": "P5A-P6-CERT-2",
        "finding_ids": ["P5A6-CERT-001"], "disposition": "closed",
    }, {
        "sequence": 62, "event": "opened", "phase": 6,
        "role": "engineering", "reviewed_deliverables": deliverable,
        "review_id": "P5A-P6-ENG-2",
        "finding_ids": ["P5A6-ENG-004"], "disposition": "open",
    }, {
        "sequence": 63, "event": "opened", "phase": 6,
        "role": "engineering", "reviewed_deliverables": deliverable,
        "review_id": "P5A-P6-ENG-3",
        "finding_ids": ["P5A6-ENG-005"], "disposition": "open",
    }, {
        "sequence": 64, "event": "closed", "phase": 6,
        "role": "engineering", "reviewed_deliverables": deliverable,
        "review_id": "P5A-P6-ENG-4",
        "finding_ids": [
            "P5A6-ENG-001", "P5A6-ENG-002", "P5A6-ENG-003",
            "P5A6-ENG-004", "P5A6-ENG-005",
        ],
        "disposition": "closed",
    }, {
        "sequence": 65, "event": "opened", "phase": 6,
        "role": "engineering", "reviewed_deliverables": deliverable,
        "review_id": "P5A-P6-ENG-5",
        "finding_ids": ["P5A6-ENG-006"], "disposition": "open",
    }, {
        "sequence": 66, "event": "closed", "phase": 6,
        "role": "engineering", "reviewed_deliverables": deliverable,
        "review_id": "P5A-P6-ENG-6",
        "finding_ids": ["P5A6-ENG-006"], "disposition": "closed",
    }, {
        "sequence": 67, "event": "opened", "phase": 6,
        "role": "engineering", "reviewed_deliverables": deliverable,
        "review_id": "P5A-P6-ENG-6",
        "finding_ids": ["P5A6-ENG-007"], "disposition": "open",
    }, {
        "sequence": 68, "event": "closed", "phase": 6,
        "role": "engineering", "reviewed_deliverables": deliverable,
        "review_id": "P5A-P6-ENG-7",
        "finding_ids": ["P5A6-ENG-007"], "disposition": "closed",
    }, {
        "sequence": 69, "event": "opened", "phase": 6,
        "role": "engineering", "reviewed_deliverables": deliverable,
        "review_id": "P5A-P6-ENG-7",
        "finding_ids": ["P5A6-ENG-008"], "disposition": "open",
    }, {
        "sequence": 70, "event": "closed", "phase": 6,
        "role": "engineering", "reviewed_deliverables": deliverable,
        "review_id": "P5A-P6-ENG-8",
        "finding_ids": ["P5A6-ENG-008"], "disposition": "closed",
    }, {
        "sequence": 71, "event": "opened", "phase": 6,
        "role": "engineering", "reviewed_deliverables": deliverable,
        "review_id": "P5A-P6-ENG-8",
        "finding_ids": ["P5A6-ENG-009"], "disposition": "open",
    }, {
        "sequence": 72, "event": "closed", "phase": 6,
        "role": "engineering", "reviewed_deliverables": deliverable,
        "review_id": "P5A-P6-ENG-9",
        "finding_ids": ["P5A6-ENG-009"], "disposition": "closed",
    }, {
        "sequence": 73, "event": "opened", "phase": 6,
        "role": "engineering", "reviewed_deliverables": deliverable,
        "review_id": "P5A-P6-ENG-9",
        "finding_ids": ["P5A6-ENG-010"], "disposition": "open",
    }, {
        "sequence": 74, "event": "closed", "phase": 6,
        "role": "engineering", "reviewed_deliverables": deliverable,
        "review_id": "P5A-P6-ENG-10",
        "finding_ids": ["P5A6-ENG-010"], "disposition": "closed",
    }, {
        "sequence": 75, "event": "opened", "phase": 6,
        "role": "engineering", "reviewed_deliverables": deliverable,
        "review_id": "P5A-P6-ENG-10",
        "finding_ids": ["P5A6-ENG-011"], "disposition": "open",
    }, {
        "sequence": 76, "event": "closed", "phase": 6,
        "role": "engineering", "reviewed_deliverables": deliverable,
        "review_id": "P5A-P6-ENG-11",
        "finding_ids": ["P5A6-ENG-011"], "disposition": "closed",
    }, {
        "sequence": 77, "event": "opened", "phase": 6,
        "role": "engineering", "reviewed_deliverables": deliverable,
        "review_id": "P5A-P6-ENG-11",
        "finding_ids": ["P5A6-ENG-012"], "disposition": "open",
    }, {
        "sequence": 78, "event": "closed", "phase": 6,
        "role": "engineering", "reviewed_deliverables": deliverable,
        "review_id": "P5A-P6-ENG-12",
        "finding_ids": ["P5A6-ENG-012"], "disposition": "closed",
    }, {
      "sequence": 79, "event": "opened", "phase": 6,
        "role": "engineering", "reviewed_deliverables": deliverable,
        "review_id": "P5A-P6-ENG-12",
        "finding_ids": ["P5A6-ENG-013"], "disposition": "open",
    }, {
        "sequence": 80, "event": "closed", "phase": 6,
        "role": "engineering", "reviewed_deliverables": deliverable,
        "review_id": "P5A-P6-ENG-13",
        "finding_ids": ["P5A6-ENG-013"], "disposition": "closed",
    }, {
        "sequence": 81, "event": "opened", "phase": 6,
        "role": "engineering", "reviewed_deliverables": deliverable,
        "review_id": "P5A-P6-ENG-13",
        "finding_ids": ["P5A6-ENG-014"], "disposition": "open",
    }, {
        "sequence": 82, "event": "closed", "phase": 6,
        "role": "engineering", "reviewed_deliverables": deliverable,
        "review_id": "P5A-P6-ENG-14",
        "finding_ids": ["P5A6-ENG-014"], "disposition": "closed",
    }, {
        "sequence": 83, "event": "opened", "phase": 6,
        "role": "engineering", "reviewed_deliverables": deliverable,
        "review_id": "P5A-P6-ENG-14",
        "finding_ids": ["P5A6-ENG-015"], "disposition": "open",
    }, {
        "sequence": 84, "event": "closed", "phase": 6,
        "role": "engineering", "reviewed_deliverables": deliverable,
        "review_id": "P5A-P6-ENG-15",
        "finding_ids": ["P5A6-ENG-015"], "disposition": "closed",
    }, {
        "sequence": 85, "event": "opened", "phase": 6,
        "role": "engineering", "reviewed_deliverables": deliverable,
        "review_id": "P5A-P6-ENG-15",
        "finding_ids": ["P5A6-ENG-016"], "disposition": "open",
    }, {
        "sequence": 86, "event": "closed", "phase": 6,
        "role": "engineering", "reviewed_deliverables": deliverable,
        "review_id": "P5A-P6-ENG-16",
        "finding_ids": ["P5A6-ENG-016"], "disposition": "closed",
    }]


def _run_central_validation(action: object, label: str) -> object:
    require(callable(action) and type(label) is str and bool(label),
            "central validation invocation is malformed")
    try:
        return action()
    except VerificationError as exc:
        raise Phase6VerificationError(
            f"{label} failed central validation: {exc}") from exc


def _verify_current_phase6_reviews(
    reviews: dict[str, object],
    memo_hashes: dict[str, str] | None = None,
) -> dict[str, dict[str, object]]:
    review_index = _run_central_validation(
        lambda: validate_review_registry(reviews),
        "Phase-6 review registry",
    )
    require(type(review_index) is dict,
            "Phase-6 review registry returned a malformed index")
    expected_reviews = _expected_phase6_reviews()
    require(all(review_index.get(review_id) == expected
                for review_id, expected in expected_reviews.items()),
            "Phase-6 registered review objects through ENG-16 changed")
    actual_review_ids = {
        review["id"] for review in reviews["reviews"]
        if review.get("phase") == 6
        and review.get("reviewed_deliverables") == [
            "P5A-CLASSIFICATION-ASSEMBLIES"]
    }
    require(actual_review_ids == set(expected_reviews),
            "Phase-6 current review-record domain changed")
    if memo_hashes is None:
        actual_memo_hashes = {
            path: file_sha256(ROOT / path)
            for path in PHASE6_REVIEW_MEMO_SHA256
        }
    else:
        actual_memo_hashes = memo_hashes
    require(actual_memo_hashes == PHASE6_REVIEW_MEMO_SHA256,
            "Phase-6 registered review memo hash changed")
    return review_index


def _verify_phase6_finding_closeout(
    findings: dict[str, object], reviews: dict[str, object],
) -> None:
    _run_central_validation(
        lambda: validate_finding_domains(findings, reviews),
        "Phase-6 finding domain",
    )
    events = findings["events"][57:87]
    require(events == _expected_phase6_finding_events(),
            "Phase-6 finding events 57-86 changed")
    require([event for event in findings["events"]
             if event["review_id"].startswith("P5A-P6-")] == events,
            "Phase-6 finding events were duplicated outside their exact block")
    opened: set[tuple[str, str]] = set()
    for event in events:
        keys = {(event["role"], finding_id)
                for finding_id in event["finding_ids"]}
        if event["event"] == "opened":
            opened.update(keys)
        else:
            opened.difference_update(keys)
    require(opened == set(),
            "Phase-6 final finding domain is not empty")


def _verify_final_phase6_reviews(
    review_index: dict[str, dict[str, object]],
) -> None:
    expected_roles = (
        ("P5A-P6-MATH-3", "mathematics_scope",
         "reviews/p5-phase-6-math-3.md", []),
        ("P5A-P6-CERT-3", "adversarial_certificate",
         "reviews/p5-phase-6-cert-3.md", []),
        ("P5A-P6-ENG-16", "engineering",
         "reviews/p5-phase-6-eng-16.md", ["P5A6-ENG-016"]),
    )
    memo_hashes = []
    for review_id, role, memo_path, expected_closes in expected_roles:
        require(review_id in review_index,
                f"final Phase-6 review record is absent: {review_id}")
        review = review_index[review_id]
        require(review["id"] == review_id and review["phase"] == 6
                and review["role"] == role and review["outcome"] == "clear"
                and review["counts"] == {
                    "blockers": 0, "majors": 0, "minors": 0}
                and review["reviewed_deliverables"] == [
                    "P5A-CLASSIFICATION-ASSEMBLIES"]
                and review["findings"] == []
                and review["closes"] == expected_closes,
                f"final Phase-6 review object is not exact: {review_id}")
        memo, memo_hash = load_text_with_sha256(ROOT / memo_path)
        require(f"Review ID: `{review_id}`" in memo
                and "Deliverable: `P5A-CLASSIFICATION-ASSEMBLIES`" in memo
                and "Outcome: **CLEAR**" in memo,
                f"final Phase-6 review memo is not bound to {review_id}")
        memo_hashes.append(memo_hash)
    require(len(set(memo_hashes)) == len(PHASE6_FINAL_REVIEW_IDS),
            "final Phase-6 review memos are not byte-distinct")


def _verify_taxonomy_successor_transition(
    taxonomy: dict[str, object], phase7: dict[str, object],
    phase7_report: dict[str, object] | None,
    phase7_report_sha256: str | None,
    taxonomy_file_sha256: str,
) -> None:
    require(type(taxonomy) is dict
            and type(taxonomy.get("normative_rows")) is list
            and type(taxonomy.get("normative_rows_sha256")) is str,
            "live taxonomy is malformed")
    rows_sha256 = canonical_sha256(taxonomy["normative_rows"])
    require(taxonomy["normative_rows_sha256"] == rows_sha256
            and len(taxonomy["normative_rows"]) == 114,
            "live taxonomy declared hash/count is not canonical")
    if rows_sha256 == TAXONOMY_ROWS_SHA256:
        require(phase7["state"] == "pending"
                and phase7["artifacts"] == []
                and phase7["evidence"] == []
                and phase7["review_ids"] == []
                and phase7["waiver"] is None
                and phase7_report is None
                and phase7_report_sha256 is None,
                "historical Phase-6 taxonomy was paired with started Phase 7")
        return

    require(rows_sha256 == PHASE7_SUCCESSOR_TAXONOMY_ROWS_SHA256,
            "live taxonomy is neither the reviewed Phase-6 pin nor its exact "
            "Phase-7 successor")
    require(type(phase7_report) is dict
            and type(phase7_report_sha256) is str
            and len(phase7_report_sha256) == 64,
            "Phase-7 successor taxonomy lacks its exact transition evidence")
    require(phase7_report_sha256 == phase7_module.EXPECTED_EVIDENCE_SHA256,
            "Phase-7 successor transition evidence digest is not canonical")
    require(set(phase7_report) == {
        "schema_version", "record_type", "fixture_only", "plan",
        "deliverable_id", "lifecycle", "unsigned_lifecycle_binding",
        "artifact_bindings", "taxonomy",
        "historical_threads", "registrations", "source_review_ledgers",
        "review_round_history",
        "future_final_review_contract", "terminal_source_bindings",
        "integration_coverage_ledgers", "nonclaims",
        "payload_sha256_without_self",
    } and type(phase7_report["schema_version"]) is int
        and phase7_report["schema_version"] == 1
        and phase7_report["record_type"] ==
            "P5-PHASE-7-REGISTRATION-INTEGRATION-V1"
        and phase7_report["fixture_only"] is False
        and phase7_report["plan"] == "plan-5.md"
        and phase7_report["deliverable_id"] == "P5A-INTEGRATION"
        and phase7_report["lifecycle"] == "unsigned_in_progress",
            "Phase-7 successor transition evidence identity changed")
    payload = dict(phase7_report)
    supplied_payload_sha256 = payload.pop("payload_sha256_without_self")
    require(type(supplied_payload_sha256) is str
            and supplied_payload_sha256 == canonical_sha256(payload),
            "Phase-7 successor transition self-hash changed")

    # Keep the predecessor gate one-way while delegating the complete successor
    # contract to the Phase-7 state-aware validator.  Raw object and digest
    # equality are established before delegation, so a stripped in-memory object
    # cannot borrow the canonical report's digest.
    canonical_report, canonical_report_sha256 = load_json_with_sha256(
        PHASE7_INTEGRATION_PATH)
    require(canonical_report_sha256 == phase7_report_sha256
            and phase7_report == canonical_report,
            "Phase-7 successor report is not the exact canonical report")
    live_status = phase7_module._repository_json("implementation_status.json")
    live_phase7 = next(
        row for row in live_status["deliverables"]
        if row["id"] == "P5A-INTEGRATION")
    require(phase7 == live_phase7,
            "supplied Phase-7 successor row differs from live lifecycle bytes")
    _run_central_validation(
        lambda: phase7_module.validate_live_phase7_successor(taxonomy),
        "Phase-7 successor integration report",
    )
    transition = phase7_report["taxonomy"]
    require(type(transition) is dict and set(transition) == {
        "historical_phase6_normative_rows_sha256", "normative_rows_sha256",
        "transition", "row_count", "status_partition",
        "open_parent_resolutions",
    } and transition["historical_phase6_normative_rows_sha256"] ==
        TAXONOMY_ROWS_SHA256
        and transition["normative_rows_sha256"] ==
            PHASE7_SUCCESSOR_TAXONOMY_ROWS_SHA256
        and transition["transition"] ==
            "reviewed_phase6_to_unsigned_phase7_reconciliation"
        and transition["row_count"] == 114,
            "Phase-7 successor evidence lost its reviewed Phase-6 provenance")

    bindings = phase7_report["artifact_bindings"]
    expected_paths = [
        "plan-5.md", "claims_registry.json", "registry_taxonomy.json",
        "research-registry.md", "historical_threads.json",
        "reviews/reviews.json", "reviews/finding-domains.json",
        "evidence/p5-phase-7-formulations.json",
        "reviews/p5-phase-7-math-1.md",
        "reviews/p5-phase-7-eng-1.md",
        "reviews/p5-phase-7-math-2.md",
        "reviews/p5-phase-7-eng-2.md",
        "reviews/p5-phase-7-math-3.md",
        "reviews/p5-phase-7-eng-3.md",
        "evidence/p5-phase-7-unsigned-snapshot.json",
        "evidence/p5-phase-7-reviewed-sources.json",
    ]
    require(type(bindings) is list
            and [item.get("path") if type(item) is dict else None
                 for item in bindings] == expected_paths,
            "Phase-7 successor artifact provenance is missing or reordered")
    for item in bindings:
        mutable_checkpoint = item.get("path") in {
            "reviews/reviews.json", "reviews/finding-domains.json",
        }
        require(type(item) is dict and set(item) == {"path", "sha256"}
                and type(item["sha256"]) is str
                and len(item["sha256"]) == 64
                and (phase7["state"] == "complete" and mutable_checkpoint
                     or item["sha256"] == file_sha256(ROOT / item["path"])),
                f"Phase-7 successor binding changed: {item.get('path')}")
    require(bindings[0]["sha256"] == PLAN_SHA256
            and bindings[2]["sha256"] == taxonomy_file_sha256,
            "Phase-7 successor is not bound to the reviewed plan/live taxonomy")
    predecessor, predecessor_sha256 = load_json_with_sha256(
        PHASE7_REVIEWED_SOURCE_BINDINGS_PATH)
    require(bindings[-1]["sha256"] == predecessor_sha256,
            "Phase-7 successor lost its predecessor-gate manifest binding")
    _verify_reviewed_source_bindings(predecessor)

    unsigned_phase7 = {
        "id": "P5A-INTEGRATION", "phase": 7, "required": True,
        "state": "in_progress",
        "artifacts": list(PHASE7_SUCCESSOR_ARTIFACTS),
        "acceptance": ["python p5_phase7_checks.py",
                       "python -O p5_phase7_checks.py"],
        "evidence": [], "review_ids": [], "waiver": None,
    }
    if phase7["state"] == "in_progress":
        require(phase7 == unsigned_phase7,
                "Phase-7 successor status is not the exact unsigned checkpoint")
    else:
        require(phase7 == {
            "id": "P5A-INTEGRATION", "phase": 7, "required": True,
            "state": "complete",
            "artifacts": list(PHASE7_FINAL_ARTIFACTS),
            "acceptance": ["python p5_phase7_checks.py",
                           "python -O p5_phase7_checks.py"],
            "evidence": ["evidence/p5-phase-7.json"],
            "review_ids": list(PHASE7_FINAL_REVIEW_IDS),
            "waiver": None,
        }, "Phase-7 successor status is not the exact final checkpoint")


def _verify_reviewed_source_bindings(manifest: object) -> None:
    require(type(manifest) is dict and set(manifest) == {
        "schema_version", "record_type", "sources",
    } and type(manifest["schema_version"]) is int
        and manifest["schema_version"] == 1
        and manifest["record_type"] ==
            "P5-PHASE-7-REVIEWED-SOURCE-BINDINGS-V1",
            "reviewed-source manifest identity changed")
    sources = manifest["sources"]
    expected_paths = ([f"p5_phase{phase}_checks.py" for phase in range(7)]
                      + ["p5_phase7_final_stage.py",
                         "validate_claims.py", "verify_all.py"])
    require(type(sources) is list
            and [item.get("path") if type(item) is dict else None
                 for item in sources] == expected_paths,
            "reviewed-source manifest domain is missing or reordered")
    for item in sources:
        require(type(item) is dict and set(item) == {"path", "sha256"}
                and item["sha256"] == file_sha256(ROOT / item["path"]),
                f"reviewed source hash changed: {item.get('path')}")


def _verify_live_taxonomy_successor(status: dict[str, object]) -> None:
    taxonomy, taxonomy_file_sha256 = load_json_with_sha256(TAXONOMY_PATH)
    rows = {row["id"]: row for row in status["deliverables"]}
    phase7 = rows["P5A-INTEGRATION"]
    if taxonomy.get("normative_rows_sha256") == TAXONOMY_ROWS_SHA256:
        _verify_taxonomy_successor_transition(
            taxonomy, phase7, None, None, taxonomy_file_sha256)
        return
    phase7_report, phase7_report_sha256 = load_json_with_sha256(
        PHASE7_INTEGRATION_PATH)
    _verify_taxonomy_successor_transition(
        taxonomy, phase7, phase7_report, phase7_report_sha256,
        taxonomy_file_sha256,
    )


def _taxonomy_successor_mutations(status: dict[str, object]) -> None:
    taxonomy, taxonomy_file_sha256 = load_json_with_sha256(TAXONOMY_PATH)
    phase7_report, phase7_report_sha256 = load_json_with_sha256(
        PHASE7_INTEGRATION_PATH)
    phase7 = next(row for row in status["deliverables"]
                  if row["id"] == "P5A-INTEGRATION")
    _verify_taxonomy_successor_transition(
        taxonomy, phase7, phase7_report, phase7_report_sha256,
        taxonomy_file_sha256,
    )

    require_rejected(
        lambda: _verify_taxonomy_successor_transition(
            taxonomy, phase7, None, None, taxonomy_file_sha256),
        label="Phase-7 taxonomy successor without transition evidence",
        error=Phase6VerificationError,
    )

    def reject_report(label: str, mutate) -> None:
        mutation = deepcopy(phase7_report)
        mutate(mutation)
        payload = dict(mutation)
        payload.pop("payload_sha256_without_self", None)
        mutation["payload_sha256_without_self"] = canonical_sha256(payload)
        require_rejected(
            lambda: _verify_taxonomy_successor_transition(
                taxonomy, phase7, mutation, phase7_report_sha256,
                taxonomy_file_sha256),
            label=label, error=Phase6VerificationError,
        )

    reject_report(
        "Phase-7 taxonomy successor with reordered artifact provenance",
        lambda value: value["artifact_bindings"].reverse(),
    )
    reject_report(
        "Phase-7 taxonomy successor without historical Phase-6 provenance",
        lambda value: value["taxonomy"].pop(
            "historical_phase6_normative_rows_sha256"),
    )
    reject_report(
        "Phase-7 taxonomy successor with forged historical Phase-6 hash",
        lambda value: value["taxonomy"].update({
            "historical_phase6_normative_rows_sha256": "0" * 64}),
    )
    reject_report(
        "Phase-7 taxonomy successor with changed transition label",
        lambda value: value["taxonomy"].update({
            "transition": "unreviewed_replacement"}),
    )
    for field, replacement in (
        ("unsigned_lifecycle_binding", {}),
        ("nonclaims", []),
        ("registrations", []),
        ("source_review_ledgers", []),
        ("review_round_history", []),
        ("future_final_review_contract", {}),
        ("terminal_source_bindings", []),
        ("integration_coverage_ledgers", []),
        ("historical_threads", {}),
    ):
        reject_report(
            f"Phase-7 taxonomy successor with stripped {field}",
            lambda value, field=field, replacement=replacement:
                value.__setitem__(field, replacement),
        )
    require_rejected(
        lambda: _verify_taxonomy_successor_transition(
            taxonomy, phase7, phase7_report, "0" * 64,
            taxonomy_file_sha256),
        label="Phase-7 taxonomy successor with forged supplied digest",
        error=Phase6VerificationError,
    )
    bad_self_hash = deepcopy(phase7_report)
    bad_self_hash["payload_sha256_without_self"] = "0" * 64
    require_rejected(
        lambda: _verify_taxonomy_successor_transition(
            taxonomy, phase7, bad_self_hash, phase7_report_sha256,
            taxonomy_file_sha256),
        label="Phase-7 taxonomy successor with forged self hash",
        error=Phase6VerificationError,
    )

    predecessor = load_json(PHASE7_REVIEWED_SOURCE_BINDINGS_PATH)
    for label, mutate in (
        ("missing predecessor gate binding", lambda value:
            value["sources"].pop()),
        ("reordered predecessor gate bindings", lambda value:
            value["sources"].reverse()),
        ("forged predecessor gate hash", lambda value:
            value["sources"][0].update(sha256="0" * 64)),
    ):
        mutation = deepcopy(predecessor)
        mutate(mutation)
        require_rejected(
            lambda mutation=mutation:
                _verify_reviewed_source_bindings(mutation),
            label=label, error=Phase6VerificationError,
        )

    third_taxonomy = deepcopy(taxonomy)
    third_taxonomy["normative_rows"][0]["status"] = "DEFERRED"
    third_taxonomy["normative_rows_sha256"] = canonical_sha256(
        third_taxonomy["normative_rows"])
    require_rejected(
        lambda: _verify_taxonomy_successor_transition(
            third_taxonomy, phase7, phase7_report, phase7_report_sha256,
            taxonomy_file_sha256),
        label="unapproved third taxonomy generation",
        error=Phase6VerificationError,
    )

    missing_checker = deepcopy(phase7)
    missing_checker["artifacts"].remove("p5_phase6_checks.py")
    require_rejected(
        lambda: _verify_taxonomy_successor_transition(
            taxonomy, missing_checker, phase7_report, phase7_report_sha256,
            taxonomy_file_sha256),
        label="Phase-7 successor omitted modified Phase-6 checker scope",
        error=Phase6VerificationError,
    )

    simulated_final = deepcopy(phase7)
    simulated_final.update({
        "state": "complete",
        "artifacts": list(PHASE7_FINAL_ARTIFACTS),
        "evidence": ["evidence/p5-phase-7.json"],
        "review_ids": list(PHASE7_FINAL_REVIEW_IDS),
    })
    if phase7["state"] == "in_progress":
        require_rejected(
            lambda: _verify_taxonomy_successor_transition(
                taxonomy, simulated_final, phase7_report, phase7_report_sha256,
                taxonomy_file_sha256),
            label="stale final Phase-7 row over unsigned live bytes",
            error=Phase6VerificationError,
        )
    else:
        _verify_taxonomy_successor_transition(
            taxonomy, simulated_final, phase7_report, phase7_report_sha256,
            taxonomy_file_sha256)
        for label, mutate in (
            ("final Phase-7 review missing", lambda value:
                value["review_ids"].pop()),
            ("final Phase-7 reviews reordered", lambda value:
                value["review_ids"].reverse()),
            ("final Phase-7 aggregate missing", lambda value:
                value.update(evidence=[])),
            ("final Phase-7 artifact missing", lambda value:
                value["artifacts"].remove("reviews/p5-phase-7-eng-4.md")),
        ):
            mutation = deepcopy(simulated_final)
            mutate(mutation)
            require_rejected(
                lambda mutation=mutation: _verify_taxonomy_successor_transition(
                    taxonomy, mutation, phase7_report, phase7_report_sha256,
                    taxonomy_file_sha256),
                label=label, error=Phase6VerificationError,
            )


def _verify_lifecycle_status(
    status: dict[str, object], reviews: dict[str, object],
    aggregate: dict[str, object],
) -> None:
    _run_central_validation(
        lambda: validate_status(
            status, review_data=reviews,
            evidence_overrides={
                "evidence/p5-phase-6.json": aggregate,
            }),
        "Phase-6 final status",
    )
    rows = {row["id"]: row for row in status["deliverables"]}
    phase6 = rows["P5A-CLASSIFICATION-ASSEMBLIES"]
    phase7 = rows["P5A-INTEGRATION"]
    require(phase6["state"] == "complete"
            and tuple(phase6["acceptance"]) == PHASE6_ACCEPTANCE
            and phase6["evidence"] == ["evidence/p5-phase-6.json"]
            and tuple(phase6["review_ids"]) == PHASE6_FINAL_REVIEW_IDS
            and phase6["waiver"] is None,
            "Phase-6 status is not the exact reviewed final state")
    require(tuple(phase6["artifacts"]) == PHASE6_FINAL_ARTIFACTS
            and len(phase6["artifacts"]) == len(set(phase6["artifacts"])),
            "Phase-6 final artifact authorization or uniqueness changed")
    _verify_live_taxonomy_successor(status)


def _verify_phase6_closeout(
    status: dict[str, object], reviews: dict[str, object],
    findings: dict[str, object], aggregate: dict[str, object],
    *, memo_hashes: dict[str, str] | None = None,
) -> None:
    normalized_aggregate = require_exact(
        aggregate, _expected_phase6_aggregate(),
        "Phase-6 aggregate evidence")
    _run_central_validation(
        lambda: validate_evidence_registry(
            normalized_aggregate, "evidence/p5-phase-6.json"),
        "Phase-6 aggregate evidence",
    )
    require(file_sha256(DEFAULT_REPORT) == REPORT_SHA256
            and file_sha256(DEFAULT_COVERAGE) == COVERAGE_SHA256,
            "Phase-6 aggregate frozen-report bytes changed")
    review_index = _verify_current_phase6_reviews(reviews, memo_hashes)
    _verify_phase6_finding_closeout(findings, reviews)
    _verify_final_phase6_reviews(review_index)
    _verify_lifecycle_status(status, reviews, normalized_aggregate)
    require(file_sha256(PHASE6_AGGREGATE_PATH) == AGGREGATE_SHA256,
            "historical signed aggregate bytes changed")
    require(all(review_id in review_index
                for review_id in PHASE6_FINAL_REVIEW_IDS),
            "a final Phase-6 review is absent")


def _require_closeout_rejected(
    status: dict[str, object], reviews: dict[str, object],
    findings: dict[str, object], aggregate: dict[str, object],
    label: str, *, memo_hashes: dict[str, str] | None = None,
) -> None:
    try:
        _verify_phase6_closeout(
            status, reviews, findings, aggregate,
            memo_hashes=memo_hashes,
        )
    except (Phase6VerificationError, Phase6SchemaError, VerificationError):
        return
    raise Phase6VerificationError(
        f"Phase-6 closeout mutation was accepted: {label}")


def _phase6_closeout_mutations(
    status: dict[str, object], reviews: dict[str, object],
    findings: dict[str, object], aggregate: dict[str, object],
) -> None:
    _verify_phase6_closeout(status, reviews, findings, aggregate)
    require(claims_module.P5A_PHASE6_SIGNING_REVIEW_IDS ==
                PHASE6_SIGNING_REVIEW_IDS
            and claims_module.P5A_PHASE6_FINAL_REVIEW_IDS ==
                PHASE6_FINAL_REVIEW_IDS,
            "central and Phase-6 signed-review transitions differ")

    def phase6_row(value: dict[str, object]) -> dict[str, object]:
        return next(row for row in value["deliverables"]
                    if row["id"] == "P5A-CLASSIFICATION-ASSEMBLIES")

    status_mutations = (
        ("final completion reverted to unsigned rework", lambda row:
            row.update({
                "state": "in_progress", "evidence": [], "review_ids": [],
            })),
        ("final evidence removed", lambda row:
            row.update({"evidence": []})),
        ("historical signing reviews retained as final", lambda row:
            row.update({
            "review_ids": list(PHASE6_SIGNING_REVIEW_IDS)})),
        ("final engineering review omitted", lambda row: row.update({
            "review_ids": list(PHASE6_FINAL_REVIEW_IDS[:2])})),
        ("final review order changed", lambda row:
            row["review_ids"].reverse()),
        ("duplicate final artifact", lambda row: row["artifacts"].append(
            "reviews/p5-phase-6-eng-16.md")),
        ("unauthorized final artifact", lambda row: row["artifacts"].append(
            "evidence/p5-phase-5.json")),
        ("historical aggregate artifact removed", lambda row:
            row["artifacts"].remove(
            "evidence/p5-phase-6.json")),
        ("ENG-15 review memo removed", lambda row: row["artifacts"].remove(
            "reviews/p5-phase-6-eng-15.md")),
        ("ENG-16 review memo removed", lambda row: row["artifacts"].remove(
            "reviews/p5-phase-6-eng-16.md")),
        ("final waiver fabricated", lambda row: row.update({
            "waiver": "fabricated"})),
    )
    for label, mutate in status_mutations:
        mutation = deepcopy(status)
        mutate(phase6_row(mutation))
        _require_closeout_rejected(
            mutation, reviews, findings, aggregate, label)

    phase7_started = deepcopy(status)
    phase7 = next(row for row in phase7_started["deliverables"]
                  if row["id"] == "P5A-INTEGRATION")
    phase7["state"] = "in_progress"
    phase7["artifacts"] = ["implementation_status.json"]
    _require_closeout_rejected(
        phase7_started, reviews, findings, aggregate,
        "Phase 7 started during Phase-6 closeout",
    )

    aggregate_mutations = (
        ("aggregate result changed", lambda value:
            value["records"][0].update({"result": "fail"})),
        ("aggregate command result changed", lambda value:
            value["records"][0]["commands"][0].update({"result": "fail"})),
        ("aggregate command order changed", lambda value:
            value["records"][0]["commands"].reverse()),
        ("aggregate report order changed", lambda value:
            value["records"][0]["frozen_reports"].reverse()),
        ("aggregate frozen hash changed", lambda value:
            value["records"][0]["frozen_reports"][0].update({
                "sha256": "0" * 64})),
        ("aggregate signing reviews changed", lambda value:
            value["records"][0].update({
                "review_ids": list(PHASE6_FINAL_REVIEW_IDS)})),
        ("aggregate record duplicated", lambda value:
            value["records"].append(deepcopy(value["records"][0]))),
    )
    for label, mutate in aggregate_mutations:
        mutation = deepcopy(aggregate)
        mutate(mutation)
        _require_closeout_rejected(
            status, reviews, findings, mutation, label)

    review_mutation = deepcopy(reviews)
    next(review for review in review_mutation["reviews"]
         if review["id"] == "P5A-P6-ENG-16")["reviewer"] = \
        "/root/phase6_eng_replaced"
    _require_closeout_rejected(
        status, review_mutation, findings, aggregate,
        "registered ENG-16 review object changed",
    )
    finding_review_mutation = deepcopy(reviews)
    next(review for review in finding_review_mutation["reviews"]
         if review["id"] == "P5A-P6-ENG-15")["findings"] = []
    _require_closeout_rejected(
        status, finding_review_mutation, findings, aggregate,
        "registered ENG-016 finding removed",
    )

    finding_mutation = deepcopy(findings)
    finding_mutation["events"] = [
        event for event in finding_mutation["events"]
        if event["review_id"] != "P5A-P6-ENG-16"
    ]
    for sequence, event in enumerate(finding_mutation["events"]):
        event["sequence"] = sequence
    _require_closeout_rejected(
        status, reviews, finding_mutation, aggregate,
        "Phase-6 ENG-016 closure removed",
    )

    memo_hash_mutation = dict(PHASE6_REVIEW_MEMO_SHA256)
    memo_hash_mutation["reviews/p5-phase-6-eng-16.md"] = "0" * 64
    _require_closeout_rejected(
        status, reviews, findings, aggregate,
        "Phase-6 ENG-16 memo hash changed",
        memo_hashes=memo_hash_mutation,
    )


def _verify_plan_provenance() -> None:
    plan, digest = load_text_with_sha256(PLAN_PATH)
    require(digest == PLAN_SHA256, "Plan-5 Phase-6 provenance hash changed")
    flattened = " ".join(plan.split())
    required = (
        "The all-64-basis action certificate has exactly `6^3 * 6 = 1,296` distinct target-fixing maps.",
        "the original 2,592-scoped child remains in the taxonomy and terminates `THM-NEG`",
        "`RR-FOUNDATION-FULL-STABILIZER/GF2-FAITHFUL-ACTION` terminates `THM` at the faithful 1,296-map scope.",
        "the originally scheduled full-ambient action on one Phase-1 **recomputed** GF(2) Jacobian kernel is false",
        "the broad row and its `/GF2-RECOMPUTED-KERNEL` formulation terminate `THM-NEG`",
        "the exact order-36 unordered-presentation stabilizer `H`, which really acts on the fixed 23-dimensional `K_X`",
        "original 2,592-scoped child `/GF2-AMBIENT-POINT` terminates THM-NEG; corrected `/GF2-FAITHFUL-ACTION` certifies the 1,296 distinct typed target-fixing maps, orbit 36, stabilizer 36",
        "broad full-ambient-on-one-kernel row and `/GF2-RECOMPUTED-KERNEL` terminate THM-NEG by an exact mover; corrected `/GF2-PRESENTATION-STABILIZER-KERNEL` certifies the order-36 H action",
    )
    require(all(fragment in flattened for fragment in required),
            "Plan-5 lost a corrected action/tangent erratum or Section-13 pin")
    forbidden = (
        "certifies the 2,592 distinct typed target-fixing maps",
        "2,592-scoped child `/GF2-AMBIENT-POINT` terminates THM;",
        "`/GF2-RECOMPUTED-KERNEL` formulation terminate `THM`",
        "full-ambient stabilizer `H` acts on the fixed 23-dimensional `K_X`",
    )
    require(not any(fragment in flattened for fragment in forbidden),
            "Plan-5 revived a prohibited stale action/tangent formulation")


def _coverage_and_lifecycle_mutations(report: dict[str, object]) -> None:
    coverage = report["coverage"]
    _verify_coverage(coverage, report)
    for label, mutate in (
        ("coverage record omitted", lambda value: value["records"].pop()),
        ("coverage record duplicated", lambda value: value["records"].append(
            deepcopy(value["records"][0]))),
        ("coverage terminal changed", lambda value: value["terminal_map"].update({
            "P5-GLOBAL-STRASSEN-CLASSIFICATION/GF2": "EXP_INCONCLUSIVE"})),
        ("coverage cap erased", lambda value: next(
            record for record in value["records"]
            if record["disposition"] == "capped-inconclusive").update({"cap": None})),
        ("coverage frontier erased", lambda value: next(
            record for record in value["records"]
            if record["disposition"] == "capped-inconclusive").update({
                "unexplored": []})),
    ):
        mutation = deepcopy(coverage)
        mutate(mutation)
        require_rejected(
            lambda mutation=mutation: _verify_coverage(mutation, report),
                         label=label, error=Phase6VerificationError)

    def u3_record(value: dict[str, object], branch_id: str) -> dict[str, object]:
        return next(
            record for record in value["records"]
            if record["row_id"] == "RR-P6-STRUCTURED-U3-ISD-LIFT"
            and record["branch_id"] == branch_id
        )

    def rewrite_record(
        value: dict[str, object], branch_id: str,
        replacements: tuple[tuple[str, str], ...],
    ) -> None:
        record = u3_record(value, branch_id)
        if type(record["cap"]) is str:
            text = record["cap"]
            for old, new in replacements:
                text = text.replace(old, new)
            record["cap"] = text
        for field in ("evidence", "unexplored"):
            rewritten = []
            for item in record[field]:
                for old, new in replacements:
                    item = item.replace(old, new)
                rewritten.append(item)
            record[field] = rewritten

    u3_mutations = (
        ("U3 zero unvisited changed positive", "121-WLE23", (
            ("available=7680", "available=7681"),
            ("unvisited=0", "unvisited=1"),
        )),
        ("U3 positive unvisited changed zero", "112-WLE23", (
            ("available=6012679", "available=262144"),
            ("unvisited=5750535", "unvisited=0"),
            ("cap_reached=true", "cap_reached=false"),
            ("p1_unvisited_collisions=5750535", ""),
        )),
        ("U3 numeric available total changed", "211-WLE23", (
            ("available=1753204156", "available=1753204157"),
            ("unvisited=1752942012", "unvisited=1752942013"),
        )),
        ("U3 unreached cap claimed reached", "121-WLE23", (
            ("cap_reached=false", "cap_reached=true"),
        )),
        ("U3 reached cap claimed unreached", "112-WLE23", (
            ("cap_reached=true", "cap_reached=false"),
        )),
    )
    for label, branch_id, replacements in u3_mutations:
        mutation = deepcopy(coverage)
        rewrite_record(mutation, branch_id, replacements)
        require_rejected(
            lambda mutation=mutation: _verify_coverage(mutation, report),
            label=label,
            error=Phase6VerificationError,
        )

    status = load_json(STATUS_PATH)
    reviews = load_json(REVIEWS_PATH)
    findings = load_json(FINDINGS_PATH)
    aggregate = load_json(PHASE6_AGGREGATE_PATH)
    _phase6_closeout_mutations(status, reviews, findings, aggregate)
    for label, replacement in (
        ("Plan-5 omitted from Phase-6 lifecycle", None),
        ("Plan-5 replaced in Phase-6 lifecycle", "plan-4.md"),
    ):
        mutation = deepcopy(status)
        target = next(row for row in mutation["deliverables"]
                      if row["id"] == "P5A-CLASSIFICATION-ASSEMBLIES")
        index = target["artifacts"].index("plan-5.md")
        if replacement is None:
            target["artifacts"].pop(index)
        else:
            target["artifacts"][index] = replacement
        require_rejected(
            lambda mutation=mutation: _verify_lifecycle_status(
                mutation, reviews, aggregate),
            label=label,
            error=Phase6VerificationError,
        )

    taxonomy = load_json(TAXONOMY_PATH)
    _verify_live_taxonomy_successor(status)
    _taxonomy_successor_mutations(status)
    taxonomy_index = {row["id"]: row for row in taxonomy["normative_rows"]}
    require(taxonomy_index[
        "RR-FOUNDATION-FULL-STABILIZER/GF2-FAITHFUL-ACTION"]
            ["plan_disposition"] is None
            and taxonomy_index[
        "RR-P5-TANGENT-STABILIZER-DECOMPOSITION/GF2-PRESENTATION-STABILIZER-KERNEL"]
            ["plan_disposition"] is None,
            "corrected non-section-13 child fabricated a plan disposition")

    claims = load_json(CLAIMS_PATH)
    claim_index = {claim["id"]: claim for claim in claims["claims"]}
    statement = claim_index["P5A-Q-THETA-SIGN-CUBE"]["statement"]
    require("15,309 pivot evaluations" in statement
            and "729 +1 passes" in statement
            and "unique globally compatible assignment is the all-one vector"
                in statement
            and "729 all-nonzero sign assignments" not in statement,
            "Q sign-cube live claim conflates per-pivot passes with compatibility")
    require(claim_index["P5A-SIGNED-GRAM-RECORDED-ORBIT"]
            ["parent_row"] == "P0-SIGNED-GRAM-DESCENT"
            and claim_index["P5A-SIGNED-GRAM-RECORDED-ORBIT"]
            ["restricted_instance_of"] == "P0-SIGNED-GRAM-DESCENT",
            "signed-Gram restricted child lost its open-parent binding")


def _hostile_json_and_files() -> None:
    require_rejected(
        lambda: ledger_entry(
            row_id="R", universe_id="U", branch_id="B",
            disposition=_HostileEquality(), cap=None, evidence=["e"],
            unexplored=[]),
        label="hostile ledger disposition",
        error=Phase6SchemaError,
    )
    require_rejected(lambda: normalize_json(_IntSubclass(1)),
                     label="integer subclass", error=Phase6SchemaError)
    require_rejected(lambda: normalize_json({"x": _HostileEquality()}),
                     label="hostile nested scalar", error=Phase6SchemaError)

    hostile_documents = (
        b'{"x":1,"x":2}', b'{"x":1.5}', b'{"x":NaN}',
        ('{"x":' + '9' * 129 + '}').encode("ascii"),
        ("[" * 66 + "0" + "]" * 66).encode("ascii"),
    )
    with TemporaryDirectory(prefix="p5-phase6-json-") as directory:
        root = Path(directory)
        for index, payload in enumerate(hostile_documents):
            path = root / f"hostile-{index}.json"
            path.write_bytes(payload)
            require_rejected(lambda path=path: load_json(path),
                             label=f"hostile JSON {index}",
                             error=Phase6SchemaError)

        oversized = root / "oversized.json"
        with oversized.open("wb") as handle:
            handle.truncate(MAX_PHASE6_JSON_BYTES + 1)
        require_rejected(lambda: load_json(oversized),
                         label="oversized JSON", error=Phase6SchemaError)

        regular = root / "regular.json"
        regular.write_text('{"x":1}', encoding="ascii")
        symlink = root / "report-link.json"
        symlink.symlink_to(regular)
        require_rejected(lambda: load_json(symlink),
                         label="symlink JSON", error=Phase6SchemaError)
        require_rejected(lambda: file_sha256(symlink),
                         label="symlink hash input", error=Phase6SchemaError)

        race = root / "race.json"
        replacement = root / "race-replacement.json"
        race.write_text('{"x":1}', encoding="ascii")
        replacement.write_text('{"x":1}', encoding="ascii")
        original_open = common_module.os.open

        def replace_before_open(path: object, flags: int) -> int:
            if Path(path) == race:
                os.replace(replacement, race)
            return original_open(path, flags)

        with patch.object(common_module.os, "open",
                          side_effect=replace_before_open):
            require_rejected(lambda: load_json(race),
                             label="deterministic JSON identity change during open",
                             error=Phase6SchemaError)

        for label, reader in (
            ("same-inode JSON mutation after first chunk",
             lambda path: load_json_with_sha256(path)),
            ("same-inode hash mutation after first chunk",
             lambda path: file_sha256(path)),
        ):
            same_inode = root / "same-inode.json"
            same_inode.write_bytes(b'{"x":1}')
            identity_before = (same_inode.stat().st_ino,
                               same_inode.stat().st_size)
            original_read = common_module.os.read
            mutated = False

            def mutate_after_first_read(descriptor: int, size: int) -> bytes:
                nonlocal mutated
                chunk = original_read(descriptor, size)
                if chunk and not mutated:
                    mutated = True
                    with same_inode.open("r+b") as handle:
                        handle.write(b'{"x":2}')
                        handle.flush()
                        os.fsync(handle.fileno())
                return chunk

            with patch.object(common_module.os, "read",
                              side_effect=mutate_after_first_read):
                require_rejected(
                    lambda reader=reader, same_inode=same_inode:
                        reader(same_inode),
                    label=label,
                    error=Phase6SchemaError,
                )
            require(mutated and (same_inode.stat().st_ino,
                                 same_inode.stat().st_size) == identity_before,
                    "JSON mutation fixture changed inode/size or did not execute")


def _atomic_writer_mutations(
    report: dict[str, object], coverage: dict[str, object],
) -> None:
    def encoded(value: object) -> bytes:
        return (json.dumps(
            normalize_json(value), sort_keys=True, indent=2,
            ensure_ascii=True, allow_nan=False,
        ) + "\n").encode("ascii")

    def reject_write(path: object, value: object, label: str) -> None:
        require_rejected(
            lambda: assemblies_module._write_json(path, value),
            label=label,
            error=AssemblyError,
        )

    writer_source = Path(assemblies_module.__file__).read_text(
        encoding="utf-8")
    writer_tree = ast.parse(writer_source)
    writer_os_calls = [
        node.func.attr
        for node in ast.walk(writer_tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == "os"
    ]
    require(not any(call in {"unlink", "remove", "rmdir"}
                    for call in writer_os_calls)
            and writer_os_calls.count("link") == 1
            and writer_os_calls.count("replace") == 2
            and ".bak" not in writer_source
            and "requested = min(65_536, remaining)" in writer_source
            and "len(chunk) <= requested" in writer_source,
            "atomic JSON writer deletion-free source audit changed")

    audited_internal_paths: dict[
        Path, tuple[str, int, int, int, int, str],
    ] = {}

    def internal_name_parts(path: Path) -> tuple[str, str]:
        name = path.name
        if name.endswith(".tmp"):
            kind = "temporary"
            stem = name[:-4]
        elif name.endswith(".restore"):
            kind = "recovery"
            stem = name[:-8]
        else:
            raise Phase6VerificationError(
                f"atomic JSON internal entry has an unknown suffix: {path}")
        prefix = ".p5-phase6-"
        require(stem.startswith(prefix) and "-" in stem[len(prefix):],
                f"atomic JSON internal entry has a malformed name: {path}")
        destination_name, token = stem[len(prefix):].rsplit("-", 1)
        require(bool(destination_name) and len(token) == 32
                and all(character in "0123456789abcdef"
                        for character in token),
                f"atomic JSON internal entry has a malformed token: {path}")
        return kind, destination_name

    def register_internal_artifact(
        path: Path,
        role: str,
        *,
        expected_identity: tuple[int, int] | None = None,
        expected_mode: int | None = None,
        expected_bytes: bytes | None = None,
    ) -> None:
        kind, _ = internal_name_parts(path)
        require(role in {
            "published-writer-alias",
            "exclusive-unpublished-writer-candidate",
            "provisional-observed-unverified-temporary",
            "provisional-uninspectable-temporary",
            "exact-owned-recovery",
            "untouched-untrusted-recovery",
            "provisional-observed-unverified-recovery",
            "provisional-uninspectable-recovery",
        }, f"atomic JSON internal role is unknown: {role}")
        temporary_roles = {
            "published-writer-alias",
            "exclusive-unpublished-writer-candidate",
            "provisional-observed-unverified-temporary",
            "provisional-uninspectable-temporary",
        }
        require((kind == "temporary") == (role in temporary_roles),
                f"atomic JSON internal role/suffix mismatch: {path}: {role}")
        metadata = path.lstat()
        require(stat.S_ISREG(metadata.st_mode)
                and not stat.S_ISLNK(metadata.st_mode),
                f"atomic JSON retained artifact is nonregular: {path}")
        payload = path.read_bytes()
        identity = (metadata.st_dev, metadata.st_ino)
        mode = stat.S_IMODE(metadata.st_mode)
        require(expected_identity is None or identity == expected_identity,
                f"atomic JSON retained artifact identity changed: {path}")
        require(expected_mode is None or mode == expected_mode,
                f"atomic JSON retained artifact mode changed: {path}")
        require(expected_bytes is None or payload == expected_bytes,
                f"atomic JSON retained artifact bytes changed: {path}")
        snapshot = (
            role, metadata.st_dev, metadata.st_ino, mode,
            metadata.st_size, sha256(payload).hexdigest(),
        )
        previous = audited_internal_paths.get(path)
        require(previous is None or previous == snapshot,
                f"atomic JSON retained artifact changed after audit: {path}")
        audited_internal_paths[path] = snapshot

    def audit_internal_files(root: Path) -> None:
        retained = sorted(root.rglob(".p5-phase6-*"))
        for child in retained:
            kind, destination_name = internal_name_parts(child)
            if child in audited_internal_paths:
                role = audited_internal_paths[child][0]
                register_internal_artifact(child, role)
                continue
            require(kind == "temporary",
                    "atomic JSON recovery entry lacks an explicit exact or "
                    f"untrusted classification: {child}")
            metadata = child.lstat()
            require(stat.S_ISREG(metadata.st_mode)
                    and not stat.S_ISLNK(metadata.st_mode)
                    and stat.S_IMODE(metadata.st_mode) == 0o600
                    and metadata.st_size <= MAX_PHASE6_JSON_BYTES,
                    "atomic JSON temporary lacks its exclusive writer state: "
                    f"{child}")
            destination = child.parent / destination_name
            destination_status = None
            try:
                destination_status = destination.lstat()
            except FileNotFoundError:
                pass
            if (destination_status is not None
                    and stat.S_ISREG(destination_status.st_mode)
                    and not stat.S_ISLNK(destination_status.st_mode)
                    and (destination_status.st_dev, destination_status.st_ino)
                        == (metadata.st_dev, metadata.st_ino)):
                require(metadata.st_nlink >= 2
                        and child.read_bytes() == destination.read_bytes()
                        and stat.S_IMODE(destination_status.st_mode) == 0o600,
                        "fresh publication alias lost exact destination "
                        f"continuity: {child}")
                register_internal_artifact(
                    child, "published-writer-alias",
                    expected_identity=(metadata.st_dev, metadata.st_ino),
                    expected_mode=0o600,
                    expected_bytes=destination.read_bytes(),
                )
            else:
                require(metadata.st_nlink == 1,
                        "unpublished writer candidate has unexpected links: "
                        f"{child}")
                register_internal_artifact(
                    child, "exclusive-unpublished-writer-candidate",
                    expected_identity=(metadata.st_dev, metadata.st_ino),
                    expected_mode=0o600,
                    expected_bytes=child.read_bytes(),
                )

    reject_write("not-a-path", {"x": 1}, "non-Path atomic JSON destination")
    require(assemblies_module.MAX_CACHED_RECOVERY_ATTEMPTS == 3,
            "cached rollback recovery attempt cap changed")
    require(assemblies_module.MAX_PROVISIONAL_INSPECTION_ATTEMPTS == 3,
            "provisional artifact inspection cap changed")
    with patch.object(assemblies_module, "MAX_PHASE6_JSON_BYTES", 8), \
            patch.object(assemblies_module.os, "open") as opened:
        reject_write(Path("never-opened.json"), {"oversized": True},
                     "pre-open atomic JSON byte cap")
        require(not opened.called,
                "atomic JSON byte cap was checked after filesystem access")

    with TemporaryDirectory(prefix="p5-phase6-writer-") as directory:
        root = Path(directory)

        hostile_readback = root / "hostile-readback.bin"
        hostile_payload = b'{"readback":"canonical"}\n'
        hostile_readback.write_bytes(hostile_payload)
        real_readback_read = assemblies_module.os.read

        def reject_hostile_readback(
            side_effect: object, label: str,
        ) -> None:
            descriptor = os.open(
                hostile_readback,
                os.O_RDWR | getattr(os, "O_CLOEXEC", 0)
                | getattr(os, "O_NOFOLLOW", 0),
            )
            try:
                with patch.object(
                        assemblies_module.os, "read",
                        side_effect=side_effect):
                    require_rejected(
                        lambda: assemblies_module._verified_temporary_snapshot(
                            descriptor, hostile_payload),
                        label=label, error=AssemblyError,
                    )
            finally:
                os.close(descriptor)

        zero_readback_injected = False

        def zero_progress_readback(descriptor: int, size: int) -> bytes:
            nonlocal zero_readback_injected
            chunk = real_readback_read(descriptor, size)
            if chunk and not zero_readback_injected:
                zero_readback_injected = True
                return b""
            return chunk

        reject_hostile_readback(
            zero_progress_readback,
            "zero-progress canonical temporary readback",
        )
        require(zero_readback_injected,
                "zero-progress readback mutation did not execute")

        extra_readback_injected = False

        def extra_at_eof_readback(descriptor: int, size: int) -> bytes:
            nonlocal extra_readback_injected
            chunk = real_readback_read(descriptor, size)
            if chunk == b"" and not extra_readback_injected:
                extra_readback_injected = True
                return b"X"
            return chunk

        reject_hostile_readback(
            extra_at_eof_readback,
            "trailing-byte canonical temporary readback",
        )
        require(extra_readback_injected,
                "trailing-byte readback mutation did not execute")

        def fail_readback(descriptor: int, size: int) -> bytes:
            raise OSError("injected canonical temporary readback failure")

        reject_hostile_readback(
            fail_readback,
            "canonical temporary readback error",
        )
        require(hostile_readback.read_bytes() == hostile_payload,
                "hostile readback fixtures changed source bytes")

        provisional_helper = root / "provisional-helper.bin"
        provisional_helper_bytes = b"EXACT PROVISIONAL BYTES"
        provisional_helper.write_bytes(provisional_helper_bytes)
        provisional_helper_status = provisional_helper.stat()
        provisional_helper_identity = (
            provisional_helper_status.st_dev,
            provisional_helper_status.st_ino,
        )
        provisional_helper_flags = (
            os.O_RDONLY | getattr(os, "O_CLOEXEC", 0)
            | getattr(os, "O_DIRECTORY", 0)
            | getattr(os, "O_NOFOLLOW", 0)
        )
        provisional_helper_directory = os.open(root, provisional_helper_flags)
        try:
            sound_description, sound_outstanding = \
                assemblies_module._inspect_provisional_artifact(
                    provisional_helper_directory,
                    provisional_helper.name,
                    provisional_helper_identity,
                )
            provisional_helper_digest = sha256(
                provisional_helper_bytes).hexdigest()
            require(sound_outstanding
                    and "provisional-verified-current" in sound_description
                    and f"size={len(provisional_helper_bytes)}"
                        in sound_description
                    and f"sha256={provisional_helper_digest}"
                        in sound_description,
                    "sound provisional helper digest changed")

            provisional_early_reads = 0

            def early_eof_provisional_read(
                descriptor: int, size: int,
            ) -> bytes:
                del descriptor, size
                nonlocal provisional_early_reads
                provisional_early_reads += 1
                return b""

            with patch.object(
                    assemblies_module.os, "read",
                    side_effect=early_eof_provisional_read):
                early_description, early_outstanding = \
                    assemblies_module._inspect_provisional_artifact(
                        provisional_helper_directory,
                        provisional_helper.name,
                        provisional_helper_identity,
                    )
            require(early_outstanding
                    and provisional_early_reads
                        == assemblies_module.MAX_PROVISIONAL_INSPECTION_ATTEMPTS
                    and "provisional-uninspectable-after-3"
                        in early_description
                    and "sha256=" not in early_description
                    and sha256(b"").hexdigest() not in early_description
                    and provisional_helper_digest not in early_description,
                    "early-EOF provisional helper emitted a false digest")

            provisional_extra_eof_reads = 0

            def phantom_after_provisional_eof(
                descriptor: int, size: int,
            ) -> bytes:
                nonlocal provisional_extra_eof_reads
                chunk = real_readback_read(descriptor, size)
                if chunk == b"":
                    provisional_extra_eof_reads += 1
                    return b"X"
                return chunk

            with patch.object(
                    assemblies_module.os, "read",
                    side_effect=phantom_after_provisional_eof):
                extra_description, extra_outstanding = \
                    assemblies_module._inspect_provisional_artifact(
                        provisional_helper_directory,
                        provisional_helper.name,
                        provisional_helper_identity,
                    )
            phantom_digest = sha256(
                provisional_helper_bytes + b"X").hexdigest()
            require(extra_outstanding
                    and provisional_extra_eof_reads
                        == assemblies_module.MAX_PROVISIONAL_INSPECTION_ATTEMPTS
                    and "provisional-uninspectable-after-3"
                        in extra_description
                    and "sha256=" not in extra_description
                    and phantom_digest not in extra_description
                    and provisional_helper_digest not in extra_description,
                    "extra-EOF provisional helper emitted a false digest")
        finally:
            os.close(provisional_helper_directory)
        require(provisional_helper.read_bytes() == provisional_helper_bytes,
                "hostile provisional helper changed source bytes")

        provisional_overlong_helper = \
            root / "provisional-overlong-helper.bin"
        provisional_overlong_real_bytes = b"A" * 100_000
        provisional_overlong_helper.write_bytes(
            provisional_overlong_real_bytes)
        provisional_overlong_status = provisional_overlong_helper.stat()
        provisional_overlong_identity = (
            provisional_overlong_status.st_dev,
            provisional_overlong_status.st_ino,
        )
        provisional_overlong_directory = os.open(
            root, provisional_helper_flags)
        provisional_overlong_requests: list[int] = []
        provisional_overlong_first = b"F" * 70_000
        provisional_overlong_second = b"G" * 30_000

        def overlong_provisional_read(
            descriptor: int, size: int,
        ) -> bytes:
            del descriptor
            provisional_overlong_requests.append(size)
            if size == 65_536:
                return provisional_overlong_first
            if size == 30_000:
                return provisional_overlong_second
            require(size == 1,
                    "overlong helper saw an unexpected read request")
            return b""

        try:
            with patch.object(
                    assemblies_module.os, "read",
                    side_effect=overlong_provisional_read):
                overlong_description, overlong_outstanding = \
                    assemblies_module._inspect_provisional_artifact(
                        provisional_overlong_directory,
                        provisional_overlong_helper.name,
                        provisional_overlong_identity,
                    )
        finally:
            os.close(provisional_overlong_directory)
        provisional_overlong_real_digest = sha256(
            provisional_overlong_real_bytes).hexdigest()
        provisional_overlong_false_digest = sha256(
            provisional_overlong_first
            + provisional_overlong_second).hexdigest()
        require(overlong_outstanding
                and provisional_overlong_requests == [65_536] *
                    assemblies_module.MAX_PROVISIONAL_INSPECTION_ATTEMPTS
                and "provisional-uninspectable-after-3"
                    in overlong_description
                and "sha256=" not in overlong_description
                and provisional_overlong_real_digest
                    not in overlong_description
                and provisional_overlong_false_digest
                    not in overlong_description
                and provisional_overlong_helper.read_bytes()
                    == provisional_overlong_real_bytes,
                "overlong provisional helper emitted a fabricated digest")

        provisional_tmp_overlong_container = \
            root / "provisional-tmp-overlong-container"
        provisional_tmp_overlong_container.mkdir()
        provisional_tmp_overlong_parent = \
            provisional_tmp_overlong_container / "parent"
        provisional_tmp_overlong_parent.mkdir()
        provisional_tmp_overlong_output = \
            provisional_tmp_overlong_parent / "out.json"
        provisional_tmp_overlong_unrelated = \
            provisional_tmp_overlong_parent / "unrelated.txt"
        provisional_tmp_overlong_unrelated.write_bytes(
            b"PROVISIONAL TMP OVERLONG UNRELATED")
        provisional_tmp_overlong_source = \
            provisional_tmp_overlong_parent / "replacement.bin"
        provisional_tmp_overlong_bytes = b"T" * 100_000
        provisional_tmp_overlong_source.write_bytes(
            provisional_tmp_overlong_bytes)
        provisional_tmp_overlong_source.chmod(0o604)
        provisional_tmp_overlong_source_status = \
            provisional_tmp_overlong_source.stat()
        provisional_tmp_overlong_identity = (
            provisional_tmp_overlong_source_status.st_dev,
            provisional_tmp_overlong_source_status.st_ino,
        )
        provisional_tmp_overlong_error = OSError(
            "precreated tmp overlong identity error")
        provisional_tmp_overlong_path: Path | None = None
        provisional_tmp_overlong_injected = False
        provisional_tmp_overlong_requests: list[int] = []
        provisional_tmp_overlong_real_fstat = assemblies_module.os.fstat
        provisional_tmp_overlong_first = b"U" * 70_000
        provisional_tmp_overlong_second = b"V" * 30_000

        def replace_then_fail_tmp_overlong_fstat(
            descriptor: int,
        ) -> os.stat_result:
            nonlocal provisional_tmp_overlong_path
            nonlocal provisional_tmp_overlong_injected
            current = provisional_tmp_overlong_real_fstat(descriptor)
            if (stat.S_ISREG(current.st_mode)
                    and not provisional_tmp_overlong_injected):
                candidates = sorted(provisional_tmp_overlong_parent.glob(
                    ".p5-phase6-*.tmp"))
                matching = [
                    candidate for candidate in candidates
                    if (candidate.stat().st_dev, candidate.stat().st_ino)
                        == (current.st_dev, current.st_ino)
                ]
                require(len(matching) == 1,
                        "tmp overlong fixture lost its provisional name")
                provisional_tmp_overlong_path = matching[0]
                os.replace(
                    provisional_tmp_overlong_source,
                    provisional_tmp_overlong_path,
                )
                provisional_tmp_overlong_injected = True
                raise provisional_tmp_overlong_error
            return current

        def integrated_tmp_overlong_read(
            descriptor: int, size: int,
        ) -> bytes:
            if provisional_tmp_overlong_injected:
                current = provisional_tmp_overlong_real_fstat(descriptor)
                if (current.st_dev, current.st_ino) \
                        == provisional_tmp_overlong_identity:
                    provisional_tmp_overlong_requests.append(size)
                    if size == 65_536:
                        return provisional_tmp_overlong_first
                    if size == 30_000:
                        return provisional_tmp_overlong_second
                    require(size == 1,
                            "tmp overlong fixture saw an unexpected request")
                    return b""
            return real_readback_read(descriptor, size)

        provisional_tmp_overlong_observed: AssemblyError | None = None
        try:
            with patch.object(
                    assemblies_module.os, "fstat",
                    side_effect=replace_then_fail_tmp_overlong_fstat), \
                    patch.object(
                        assemblies_module.os, "read",
                        side_effect=integrated_tmp_overlong_read):
                assemblies_module._write_json(
                    provisional_tmp_overlong_output, {"new": "blocked"})
        except AssemblyError as observed_error:
            provisional_tmp_overlong_observed = observed_error
        else:
            raise Phase6VerificationError(
                "integrated tmp overlong response was accepted")
        provisional_tmp_overlong_real_digest = sha256(
            provisional_tmp_overlong_bytes).hexdigest()
        provisional_tmp_overlong_false_digest = sha256(
            provisional_tmp_overlong_first
            + provisional_tmp_overlong_second).hexdigest()
        require(provisional_tmp_overlong_observed is not None
                and provisional_tmp_overlong_observed.__cause__
                    is provisional_tmp_overlong_error
                and provisional_tmp_overlong_path is not None
                and provisional_tmp_overlong_requests == [65_536] *
                    assemblies_module.MAX_PROVISIONAL_INSPECTION_ATTEMPTS
                and not provisional_tmp_overlong_output.exists()
                and provisional_tmp_overlong_path.read_bytes()
                    == provisional_tmp_overlong_bytes
                and (provisional_tmp_overlong_path.stat().st_dev,
                     provisional_tmp_overlong_path.stat().st_ino)
                    == provisional_tmp_overlong_identity
                and stat.S_IMODE(
                    provisional_tmp_overlong_path.stat().st_mode) == 0o604
                and any(
                    f"{provisional_tmp_overlong_path.name}:"
                    "provisional-uninspectable-after-3:" in note
                    and "sha256=" not in note
                    and provisional_tmp_overlong_real_digest not in note
                    and provisional_tmp_overlong_false_digest not in note
                    for note in getattr(
                        provisional_tmp_overlong_observed, "__notes__", [])
                )
                and provisional_tmp_overlong_unrelated.read_bytes()
                    == b"PROVISIONAL TMP OVERLONG UNRELATED",
                "integrated tmp overlong response emitted a false digest")
        register_internal_artifact(
            provisional_tmp_overlong_path,
            "provisional-uninspectable-temporary",
            expected_identity=provisional_tmp_overlong_identity,
            expected_mode=0o604,
            expected_bytes=provisional_tmp_overlong_bytes,
        )
        audit_internal_files(provisional_tmp_overlong_container)

        provisional_tmp_early_container = \
            root / "provisional-tmp-early-eof-container"
        provisional_tmp_early_container.mkdir()
        provisional_tmp_early_parent = \
            provisional_tmp_early_container / "parent"
        provisional_tmp_early_parent.mkdir()
        provisional_tmp_early_output = \
            provisional_tmp_early_parent / "out.json"
        provisional_tmp_early_unrelated = \
            provisional_tmp_early_parent / "unrelated.txt"
        provisional_tmp_early_unrelated.write_bytes(
            b"PROVISIONAL TMP EARLY EOF UNRELATED")
        provisional_tmp_early_source = \
            provisional_tmp_early_parent / "replacement.bin"
        provisional_tmp_early_bytes = \
            b"TMP EARLY EOF UNTRUSTED BYTES"
        provisional_tmp_early_source.write_bytes(
            provisional_tmp_early_bytes)
        provisional_tmp_early_source.chmod(0o604)
        provisional_tmp_early_source_status = \
            provisional_tmp_early_source.stat()
        provisional_tmp_early_identity = (
            provisional_tmp_early_source_status.st_dev,
            provisional_tmp_early_source_status.st_ino,
        )
        provisional_tmp_early_error = OSError(
            "precreated tmp post-open identity error")
        provisional_tmp_early_path: Path | None = None
        provisional_tmp_early_injected = False
        provisional_tmp_early_reads = 0
        provisional_tmp_early_real_fstat = assemblies_module.os.fstat

        def replace_then_fail_tmp_early_fstat(
            descriptor: int,
        ) -> os.stat_result:
            nonlocal provisional_tmp_early_path
            nonlocal provisional_tmp_early_injected
            current = provisional_tmp_early_real_fstat(descriptor)
            if (stat.S_ISREG(current.st_mode)
                    and not provisional_tmp_early_injected):
                candidates = sorted(provisional_tmp_early_parent.glob(
                    ".p5-phase6-*.tmp"))
                matching = [
                    candidate for candidate in candidates
                    if (candidate.stat().st_dev, candidate.stat().st_ino)
                        == (current.st_dev, current.st_ino)
                ]
                require(len(matching) == 1,
                        "tmp early-EOF fixture lost its provisional name")
                provisional_tmp_early_path = matching[0]
                os.replace(
                    provisional_tmp_early_source,
                    provisional_tmp_early_path,
                )
                provisional_tmp_early_injected = True
                raise provisional_tmp_early_error
            return current

        def fail_integrated_tmp_provisional_read(
            descriptor: int, size: int,
        ) -> bytes:
            nonlocal provisional_tmp_early_reads
            if provisional_tmp_early_injected:
                current = provisional_tmp_early_real_fstat(descriptor)
                if (current.st_dev, current.st_ino) \
                        == provisional_tmp_early_identity:
                    provisional_tmp_early_reads += 1
                    return b""
            return real_readback_read(descriptor, size)

        provisional_tmp_early_observed: AssemblyError | None = None
        try:
            with patch.object(
                    assemblies_module.os, "fstat",
                    side_effect=replace_then_fail_tmp_early_fstat), \
                    patch.object(
                        assemblies_module.os, "read",
                        side_effect=fail_integrated_tmp_provisional_read):
                assemblies_module._write_json(
                    provisional_tmp_early_output, {"new": "blocked"})
        except AssemblyError as observed_error:
            provisional_tmp_early_observed = observed_error
        else:
            raise Phase6VerificationError(
                "integrated tmp early EOF was accepted")
        require(provisional_tmp_early_observed is not None
                and provisional_tmp_early_observed.__cause__
                    is provisional_tmp_early_error
                and provisional_tmp_early_path is not None
                and provisional_tmp_early_reads
                    == assemblies_module.MAX_PROVISIONAL_INSPECTION_ATTEMPTS,
                "integrated tmp early-EOF exception contract changed")
        provisional_tmp_early_notes = getattr(
            provisional_tmp_early_observed, "__notes__", [])
        provisional_tmp_early_real_digest = sha256(
            provisional_tmp_early_bytes).hexdigest()
        require(not provisional_tmp_early_output.exists()
                and provisional_tmp_early_path.read_bytes()
                    == provisional_tmp_early_bytes
                and (provisional_tmp_early_path.stat().st_dev,
                     provisional_tmp_early_path.stat().st_ino)
                    == provisional_tmp_early_identity
                and stat.S_IMODE(
                    provisional_tmp_early_path.stat().st_mode) == 0o604
                and any(
                    f"{provisional_tmp_early_path.name}:"
                    "provisional-uninspectable-after-3:" in note
                    and "sha256=" not in note
                    and sha256(b"").hexdigest() not in note
                    and provisional_tmp_early_real_digest not in note
                    for note in provisional_tmp_early_notes
                )
                and provisional_tmp_early_unrelated.read_bytes()
                    == b"PROVISIONAL TMP EARLY EOF UNRELATED",
                "integrated tmp early EOF emitted a false digest")
        register_internal_artifact(
            provisional_tmp_early_path,
            "provisional-uninspectable-temporary",
            expected_identity=provisional_tmp_early_identity,
            expected_mode=0o604,
            expected_bytes=provisional_tmp_early_bytes,
        )
        audit_internal_files(provisional_tmp_early_container)

        provisional_tmp_container = \
            root / "provisional-tmp-replacement-container"
        provisional_tmp_container.mkdir()
        provisional_tmp_parent = provisional_tmp_container / "parent"
        provisional_tmp_parent.mkdir()
        provisional_tmp_output = provisional_tmp_parent / "out.json"
        provisional_tmp_unrelated = \
            provisional_tmp_parent / "unrelated.txt"
        provisional_tmp_unrelated.write_bytes(
            b"PROVISIONAL TMP REPLACEMENT UNRELATED")
        provisional_tmp_source = \
            provisional_tmp_parent / "replacement.bin"
        provisional_tmp_bytes = b"PROVISIONAL TMP UNTRUSTED REPLACEMENT"
        provisional_tmp_source.write_bytes(provisional_tmp_bytes)
        provisional_tmp_source.chmod(0o604)
        provisional_tmp_source_status = provisional_tmp_source.stat()
        provisional_tmp_identity = (
            provisional_tmp_source_status.st_dev,
            provisional_tmp_source_status.st_ino,
        )
        provisional_tmp_real_fstat = assemblies_module.os.fstat
        provisional_tmp_injected = False
        provisional_tmp_path: Path | None = None

        def replace_tmp_before_created_fstat(
            descriptor: int,
        ) -> os.stat_result:
            nonlocal provisional_tmp_injected, provisional_tmp_path
            current = provisional_tmp_real_fstat(descriptor)
            if stat.S_ISREG(current.st_mode) and not provisional_tmp_injected:
                candidates = sorted(provisional_tmp_parent.glob(
                    ".p5-phase6-*.tmp"))
                matching = [
                    candidate for candidate in candidates
                    if (candidate.stat().st_dev, candidate.stat().st_ino)
                        == (current.st_dev, current.st_ino)
                ]
                require(len(matching) == 1,
                        "provisional tmp fixture did not find its open name")
                provisional_tmp_path = matching[0]
                os.replace(provisional_tmp_source, provisional_tmp_path)
                provisional_tmp_injected = True
                raise OSError(
                    "injected tmp post-open/pre-fstat identity failure")
            return current

        provisional_tmp_error: AssemblyError | None = None
        try:
            with patch.object(
                    assemblies_module.os, "fstat",
                    side_effect=replace_tmp_before_created_fstat):
                assemblies_module._write_json(
                    provisional_tmp_output, {"new": "blocked"})
        except AssemblyError as observed_error:
            provisional_tmp_error = observed_error
        else:
            raise Phase6VerificationError(
                "provisional tmp identity failure was accepted")
        require(provisional_tmp_error is not None
                and provisional_tmp_injected
                and provisional_tmp_path is not None,
                "provisional tmp replacement fixture did not execute")
        provisional_tmp_notes = getattr(
            provisional_tmp_error, "__notes__", [])
        provisional_tmp_digest = sha256(provisional_tmp_bytes).hexdigest()
        require(not provisional_tmp_output.exists()
                and provisional_tmp_path.exists()
                and (provisional_tmp_path.stat().st_dev,
                     provisional_tmp_path.stat().st_ino)
                    == provisional_tmp_identity
                and stat.S_IMODE(provisional_tmp_path.stat().st_mode) == 0o604
                and provisional_tmp_path.read_bytes()
                    == provisional_tmp_bytes
                and any(
                    f"{provisional_tmp_path.name}:"
                    "provisional-observed-unverified:"
                    f"dev={provisional_tmp_identity[0]}:"
                    f"ino={provisional_tmp_identity[1]}:mode=0o604:"
                    f"size={len(provisional_tmp_bytes)}:"
                    f"sha256={provisional_tmp_digest}" in note
                    for note in provisional_tmp_notes
                )
                and all("writer-owned" not in note
                        for note in provisional_tmp_notes)
                and provisional_tmp_unrelated.read_bytes()
                    == b"PROVISIONAL TMP REPLACEMENT UNRELATED",
                "provisional tmp replacement was lost or misclassified")
        register_internal_artifact(
            provisional_tmp_path,
            "provisional-observed-unverified-temporary",
            expected_identity=provisional_tmp_identity,
            expected_mode=0o604,
            expected_bytes=provisional_tmp_bytes,
        )
        audit_internal_files(provisional_tmp_container)

        provisional_tmp_fatal_container = \
            root / "provisional-tmp-uninspectable-container"
        provisional_tmp_fatal_container.mkdir()
        provisional_tmp_fatal_parent = \
            provisional_tmp_fatal_container / "parent"
        provisional_tmp_fatal_parent.mkdir()
        provisional_tmp_fatal_output = \
            provisional_tmp_fatal_parent / "out.json"
        provisional_tmp_fatal_unrelated = \
            provisional_tmp_fatal_parent / "unrelated.txt"
        provisional_tmp_fatal_unrelated.write_bytes(
            b"PROVISIONAL TMP FATAL UNRELATED")
        provisional_tmp_fatal = KeyboardInterrupt(
            "precreated provisional tmp identity fatal")
        provisional_tmp_fatal_path: Path | None = None
        provisional_tmp_fatal_injected = False
        provisional_tmp_inspections = 0
        provisional_tmp_fatal_real_status = \
            assemblies_module._directory_entry_status

        def interrupt_tmp_before_created_fstat(
            descriptor: int,
        ) -> os.stat_result:
            nonlocal provisional_tmp_fatal_path
            nonlocal provisional_tmp_fatal_injected
            current = provisional_tmp_real_fstat(descriptor)
            if (stat.S_ISREG(current.st_mode)
                    and not provisional_tmp_fatal_injected):
                candidates = sorted(provisional_tmp_fatal_parent.glob(
                    ".p5-phase6-*.tmp"))
                matching = [
                    candidate for candidate in candidates
                    if (candidate.stat().st_dev, candidate.stat().st_ino)
                        == (current.st_dev, current.st_ino)
                ]
                require(len(matching) == 1,
                        "fatal tmp fixture did not find its open name")
                provisional_tmp_fatal_path = matching[0]
                provisional_tmp_fatal_injected = True
                raise provisional_tmp_fatal
            return current

        def fail_tmp_provisional_inspection(
            directory_fd: int, name: str,
        ) -> os.stat_result | None:
            nonlocal provisional_tmp_inspections
            if (provisional_tmp_fatal_injected
                    and provisional_tmp_fatal_path is not None
                    and name == provisional_tmp_fatal_path.name):
                provisional_tmp_inspections += 1
                raise AssemblyError(
                    "injected repeated tmp provisional inspection failure")
            return provisional_tmp_fatal_real_status(directory_fd, name)

        provisional_tmp_caught: BaseException | None = None
        try:
            with patch.object(
                    assemblies_module.os, "fstat",
                    side_effect=interrupt_tmp_before_created_fstat), \
                    patch.object(
                        assemblies_module, "_directory_entry_status",
                        side_effect=fail_tmp_provisional_inspection):
                assemblies_module._write_json(
                    provisional_tmp_fatal_output, {"new": "blocked"})
        except KeyboardInterrupt as observed_fatal:
            provisional_tmp_caught = observed_fatal
        except BaseException as wrong_error:
            raise Phase6VerificationError(
                "provisional tmp fatal changed type: "
                f"{type(wrong_error).__name__}: {wrong_error}") \
                from wrong_error
        else:
            raise Phase6VerificationError(
                "provisional tmp fatal was swallowed")
        require(provisional_tmp_caught is provisional_tmp_fatal
                and provisional_tmp_fatal_path is not None
                and provisional_tmp_inspections
                    == assemblies_module.MAX_PROVISIONAL_INSPECTION_ATTEMPTS
                and not provisional_tmp_fatal_output.exists()
                and provisional_tmp_fatal_path.read_bytes() == b""
                and stat.S_IMODE(
                    provisional_tmp_fatal_path.stat().st_mode) == 0o600
                and any(
                    f"{provisional_tmp_fatal_path.name}:"
                    "provisional-uninspectable-after-3:" in note
                    for note in getattr(
                        provisional_tmp_fatal, "__notes__", [])
                )
                and provisional_tmp_fatal_unrelated.read_bytes()
                    == b"PROVISIONAL TMP FATAL UNRELATED",
                "provisional tmp fatal/uninspectable state changed")
        provisional_tmp_fatal_status = \
            provisional_tmp_fatal_path.stat()
        register_internal_artifact(
            provisional_tmp_fatal_path,
            "provisional-uninspectable-temporary",
            expected_identity=(provisional_tmp_fatal_status.st_dev,
                               provisional_tmp_fatal_status.st_ino),
            expected_mode=0o600,
            expected_bytes=b"",
        )
        audit_internal_files(provisional_tmp_fatal_container)

        def corrupt_temporary_before_watch(
            directory_fd: int,
            expected_payload: bytes,
            replacement_payload: bytes,
            label: str,
        ) -> None:
            require(type(directory_fd) is int
                    and type(expected_payload) is bytes
                    and type(replacement_payload) is bytes
                    and type(label) is str and bool(label)
                    and len(expected_payload) == len(replacement_payload)
                    and expected_payload != replacement_payload,
                    f"{label}: malformed temporary corruption fixture")
            candidate_names = sorted(
                name for name in os.listdir(directory_fd)
                if name.startswith(".p5-phase6-") and name.endswith(".tmp")
            )
            temporary_names: list[str] = []
            for candidate_name in candidate_names:
                candidate_descriptor = os.open(
                    candidate_name,
                    os.O_RDONLY | getattr(os, "O_CLOEXEC", 0)
                    | getattr(os, "O_NOFOLLOW", 0),
                    dir_fd=directory_fd,
                )
                try:
                    candidate_chunks: list[bytes] = []
                    while True:
                        candidate_chunk = os.read(candidate_descriptor, 65_536)
                        if not candidate_chunk:
                            break
                        candidate_chunks.append(candidate_chunk)
                finally:
                    os.close(candidate_descriptor)
                if b"".join(candidate_chunks) == expected_payload:
                    temporary_names.append(candidate_name)
            require(len(temporary_names) == 1,
                    f"{label}: exact exclusive temporary was not unique")
            temporary_name = temporary_names[0]
            before = assemblies_module._directory_entry_status(
                directory_fd, temporary_name)
            require(before is not None and stat.S_ISREG(before.st_mode),
                    f"{label}: temporary was absent or nonregular")
            flags = (os.O_RDWR | getattr(os, "O_CLOEXEC", 0)
                     | getattr(os, "O_NOFOLLOW", 0))
            descriptor = os.open(
                temporary_name, flags, dir_fd=directory_fd)
            try:
                opened = os.fstat(descriptor)
                require(assemblies_module._same_file_snapshot(opened, before),
                        f"{label}: temporary changed while opening fixture")
                chunks: list[bytes] = []
                remaining = len(expected_payload) + 1
                while remaining > 0:
                    chunk = os.read(descriptor, remaining)
                    if not chunk:
                        break
                    chunks.append(chunk)
                    remaining -= len(chunk)
                require(b"".join(chunks) == expected_payload,
                        f"{label}: temporary did not contain canonical bytes")
                os.lseek(descriptor, 0, os.SEEK_SET)
                assemblies_module._write_all(
                    descriptor, replacement_payload)
                os.fsync(descriptor)
            finally:
                os.close(descriptor)
            os.utime(
                temporary_name,
                ns=(before.st_atime_ns, before.st_mtime_ns),
                dir_fd=directory_fd, follow_symlinks=False,
            )
            after = assemblies_module._directory_entry_status(
                directory_fd, temporary_name)
            require(after is not None and stat.S_ISREG(after.st_mode)
                    and (after.st_dev, after.st_ino, after.st_size,
                         after.st_mtime_ns)
                        == (before.st_dev, before.st_ino, before.st_size,
                            before.st_mtime_ns)
                    and after.st_ctime_ns != before.st_ctime_ns,
                    f"{label}: same-length/mtime-restored ctime mutation failed")

        fresh = root / "fresh.json"
        assemblies_module._write_json(fresh, {"b": 2, "a": 1})
        require(fresh.read_bytes() == encoded({"b": 2, "a": 1}),
                "fresh atomic JSON serialization changed")

        fresh_content_container = root / "fresh-content-container"
        fresh_content_container.mkdir()
        fresh_content_parent = fresh_content_container / "parent"
        fresh_content_parent.mkdir()
        fresh_content_output = fresh_content_parent / "out.json"
        (fresh_content_parent / "unrelated.txt").write_bytes(
            b"FRESH CONTENT UNRELATED")
        fresh_content_value = {"payload": "canonical"}
        fresh_content_expected = encoded(fresh_content_value)
        fresh_content_replacement = fresh_content_expected.replace(
            b"canonical", b"tampered!", 1)
        real_content_fsync = assemblies_module.os.fsync
        fresh_content_injected = False

        def corrupt_fresh_content_after_flush(descriptor: int) -> None:
            nonlocal fresh_content_injected
            real_content_fsync(descriptor)
            descriptor_status = os.fstat(descriptor)
            if stat.S_ISREG(descriptor_status.st_mode) \
                    and not fresh_content_injected:
                require(descriptor_status.st_size
                        == len(fresh_content_expected),
                        "fresh content fixture saw an unexpected temporary")
                fresh_content_injected = True
                os.lseek(descriptor, 0, os.SEEK_SET)
                assemblies_module._write_all(
                    descriptor, fresh_content_replacement)
                real_content_fsync(descriptor)

        with patch.object(
                assemblies_module.os, "fsync",
                side_effect=corrupt_fresh_content_after_flush):
            reject_write(
                fresh_content_output, fresh_content_value,
                "fresh canonical content establishment change",
            )
        require(fresh_content_injected
                and not fresh_content_output.exists()
                and (fresh_content_parent / "unrelated.txt").read_bytes()
                    == b"FRESH CONTENT UNRELATED",
                "fresh content-establishment rejection changed output or entries")
        audit_internal_files(fresh_content_container)

        fresh_snapshot_container = root / "fresh-snapshot-container"
        fresh_snapshot_container.mkdir()
        fresh_snapshot_parent = fresh_snapshot_container / "parent"
        fresh_snapshot_parent.mkdir()
        fresh_snapshot_output = fresh_snapshot_parent / "out.json"
        (fresh_snapshot_parent / "unrelated.txt").write_bytes(
            b"FRESH SNAPSHOT UNRELATED")
        fresh_snapshot_value = {"payload": "canonical"}
        fresh_snapshot_expected = encoded(fresh_snapshot_value)
        fresh_snapshot_replacement = fresh_snapshot_expected.replace(
            b"canonical", b"tampered!", 1)
        original_open_install_watch = \
            assemblies_module._open_install_watch
        fresh_snapshot_injected = False

        def corrupt_fresh_snapshot_before_watch(
            parent_path: Path, directory_fd: int,
        ) -> tuple[int, int]:
            nonlocal fresh_snapshot_injected
            require(parent_path == fresh_snapshot_parent
                    and not fresh_snapshot_injected,
                    "fresh pre-watch snapshot fixture ran unexpectedly")
            fresh_snapshot_injected = True
            corrupt_temporary_before_watch(
                directory_fd, fresh_snapshot_expected,
                fresh_snapshot_replacement, "fresh pre-watch snapshot",
            )
            return original_open_install_watch(parent_path, directory_fd)

        with patch.object(
                assemblies_module, "_open_install_watch",
                side_effect=corrupt_fresh_snapshot_before_watch):
            reject_write(
                fresh_snapshot_output, fresh_snapshot_value,
                "fresh pre-watch temporary snapshot change",
            )
        require(fresh_snapshot_injected
                and not fresh_snapshot_output.exists()
                and (fresh_snapshot_parent / "unrelated.txt").read_bytes()
                    == b"FRESH SNAPSHOT UNRELATED",
                "fresh pre-watch snapshot rejection changed output or entries")
        audit_internal_files(fresh_snapshot_container)

        parent_container = root / "fresh-parent-container"
        parent_container.mkdir()
        fresh_parent = parent_container / "parent"
        fresh_parent.mkdir()
        old_unrelated = fresh_parent / "old-unrelated.txt"
        old_unrelated.write_bytes(b"OLD DIRECTORY ENTRY")
        moved_parent = parent_container / "renamed-parent"
        original_link = assemblies_module.os.link
        parent_rename_injected = False

        def rename_parent_inside_fresh_link(
            source: object, destination: object, *,
            src_dir_fd: int | None = None,
            dst_dir_fd: int | None = None,
            follow_symlinks: bool = True,
        ) -> None:
            nonlocal parent_rename_injected
            if (not parent_rename_injected
                    and os.fspath(destination) == "out.json"
                    and os.fspath(source).endswith(".tmp")):
                parent_rename_injected = True
                fresh_parent.rename(moved_parent)
                fresh_parent.mkdir()
                (fresh_parent / "new-unrelated.txt").write_bytes(
                    b"NEW DIRECTORY ENTRY")
            original_link(
                source, destination,
                src_dir_fd=src_dir_fd, dst_dir_fd=dst_dir_fd,
                follow_symlinks=follow_symlinks,
            )

        with patch.object(assemblies_module.os, "link",
                          side_effect=rename_parent_inside_fresh_link):
            reject_write(
                fresh_parent / "out.json", {"new": "must-be-rejected"},
                "fresh publication parent rename inside link boundary",
            )
        moved_output = moved_parent / "out.json"
        moved_aliases = sorted(moved_parent.glob(".p5-phase6-*.tmp"))
        require(parent_rename_injected
                and not (fresh_parent / "out.json").exists()
                and moved_output.read_bytes()
                    == encoded({"new": "must-be-rejected"})
                and len(moved_aliases) == 1
                and (moved_aliases[0].stat().st_dev,
                     moved_aliases[0].stat().st_ino)
                    == (moved_output.stat().st_dev, moved_output.stat().st_ino)
                and (moved_parent / "old-unrelated.txt").read_bytes()
                    == b"OLD DIRECTORY ENTRY"
                and (fresh_parent / "new-unrelated.txt").read_bytes()
                    == b"NEW DIRECTORY ENTRY",
                "fresh parent-race rollback lost output postconditions or entries")
        audit_internal_files(parent_container)

        fresh_linearized_container = \
            root / "fresh-linearization-container"
        fresh_linearized_container.mkdir()
        fresh_linearized_parent = fresh_linearized_container / "parent"
        fresh_linearized_parent.mkdir()
        fresh_linearized_moved = \
            fresh_linearized_container / "renamed-parent"
        fresh_linearized_output = fresh_linearized_parent / "out.json"
        (fresh_linearized_parent / "old-unrelated.txt").write_bytes(
            b"OLD FRESH LINEARIZATION ENTRY")
        fresh_linearized_value = {"version": "new-fresh-linearized"}
        original_parent_fd_half = \
            assemblies_module._opened_parent_status_for_reconciliation
        fresh_final_half_injected = False

        def relocate_between_fresh_parent_halves(
            directory_fd: int, boundary: str,
        ) -> os.stat_result:
            nonlocal fresh_final_half_injected
            if boundary == "fresh-final-race-detection":
                require(not fresh_final_half_injected,
                        "fresh final-half relocation ran more than once")
                fresh_final_half_injected = True
                fresh_linearized_parent.rename(fresh_linearized_moved)
                fresh_linearized_parent.mkdir()
                (fresh_linearized_parent / "new-unrelated.txt").write_bytes(
                    b"NEW FRESH LINEARIZATION ENTRY")
            return original_parent_fd_half(directory_fd, boundary)

        with patch.object(
                assemblies_module,
                "_opened_parent_status_for_reconciliation",
                side_effect=relocate_between_fresh_parent_halves):
            assemblies_module._write_json(
                fresh_linearized_output, fresh_linearized_value)
        require(fresh_final_half_injected
                and not fresh_linearized_output.exists()
                and (fresh_linearized_moved / "out.json").read_bytes()
                    == encoded(fresh_linearized_value)
                and (fresh_linearized_moved / "old-unrelated.txt").read_bytes()
                    == b"OLD FRESH LINEARIZATION ENTRY"
                and (fresh_linearized_parent / "new-unrelated.txt").read_bytes()
                    == b"NEW FRESH LINEARIZATION ENTRY",
                "fresh final-half relocation violated pinned-directory "
                "linearization postconditions")
        audit_internal_files(fresh_linearized_container)

        existing = root / "existing.json"
        assemblies_module._write_json(existing, {"old": True})
        assemblies_module._write_json(existing, {"new": True})
        require(existing.read_bytes() == encoded({"new": True}),
                "existing atomic JSON replacement changed")

        existing_content_container = root / "existing-content-container"
        existing_content_container.mkdir()
        existing_content_parent = existing_content_container / "parent"
        existing_content_parent.mkdir()
        existing_content_output = existing_content_parent / "out.json"
        (existing_content_parent / "unrelated.txt").write_bytes(
            b"EXISTING CONTENT UNRELATED")
        assemblies_module._write_json(
            existing_content_output, {"payload": "old-value"})
        existing_content_old_bytes = existing_content_output.read_bytes()
        existing_content_value = {"payload": "canonical"}
        existing_content_expected = encoded(existing_content_value)
        existing_content_replacement = existing_content_expected.replace(
            b"canonical", b"tampered!", 1)
        existing_content_injected = False

        def corrupt_existing_content_after_flush(descriptor: int) -> None:
            nonlocal existing_content_injected
            real_content_fsync(descriptor)
            descriptor_status = os.fstat(descriptor)
            if stat.S_ISREG(descriptor_status.st_mode) \
                    and not existing_content_injected:
                require(descriptor_status.st_size
                        == len(existing_content_expected),
                        "existing content fixture saw an unexpected temporary")
                existing_content_injected = True
                os.lseek(descriptor, 0, os.SEEK_SET)
                assemblies_module._write_all(
                    descriptor, existing_content_replacement)
                real_content_fsync(descriptor)

        with patch.object(
                assemblies_module.os, "fsync",
                side_effect=corrupt_existing_content_after_flush):
            reject_write(
                existing_content_output, existing_content_value,
                "existing canonical content establishment change",
            )
        require(existing_content_injected
                and existing_content_output.read_bytes()
                    == existing_content_old_bytes
                and (existing_content_parent / "unrelated.txt").read_bytes()
                    == b"EXISTING CONTENT UNRELATED",
                "existing content-establishment rejection lost old bytes or entries")
        audit_internal_files(existing_content_container)

        existing_snapshot_container = root / "existing-snapshot-container"
        existing_snapshot_container.mkdir()
        existing_snapshot_parent = existing_snapshot_container / "parent"
        existing_snapshot_parent.mkdir()
        existing_snapshot_output = existing_snapshot_parent / "out.json"
        (existing_snapshot_parent / "unrelated.txt").write_bytes(
            b"EXISTING SNAPSHOT UNRELATED")
        assemblies_module._write_json(
            existing_snapshot_output, {"payload": "old-value"})
        existing_snapshot_old_bytes = existing_snapshot_output.read_bytes()
        existing_snapshot_value = {"payload": "canonical"}
        existing_snapshot_expected = encoded(existing_snapshot_value)
        existing_snapshot_replacement = existing_snapshot_expected.replace(
            b"canonical", b"tampered!", 1)
        existing_snapshot_injected = False

        def corrupt_existing_snapshot_before_watch(
            parent_path: Path, directory_fd: int,
        ) -> tuple[int, int]:
            nonlocal existing_snapshot_injected
            require(parent_path == existing_snapshot_parent
                    and not existing_snapshot_injected,
                    "existing pre-watch snapshot fixture ran unexpectedly")
            existing_snapshot_injected = True
            corrupt_temporary_before_watch(
                directory_fd, existing_snapshot_expected,
                existing_snapshot_replacement, "existing pre-watch snapshot",
            )
            return original_open_install_watch(parent_path, directory_fd)

        with patch.object(
                assemblies_module, "_open_install_watch",
                side_effect=corrupt_existing_snapshot_before_watch):
            reject_write(
                existing_snapshot_output, existing_snapshot_value,
                "existing pre-watch temporary snapshot change",
            )
        require(existing_snapshot_injected
                and existing_snapshot_output.read_bytes()
                    == existing_snapshot_old_bytes
                and (existing_snapshot_parent / "unrelated.txt").read_bytes()
                    == b"EXISTING SNAPSHOT UNRELATED",
                "existing pre-watch snapshot rejection lost old bytes or entries")
        audit_internal_files(existing_snapshot_container)

        existing_container = root / "existing-parent-container"
        existing_container.mkdir()
        existing_parent = existing_container / "parent"
        existing_parent.mkdir()
        existing_moved = existing_container / "renamed-parent"
        existing_output = existing_parent / "out.json"
        (existing_parent / "old-unrelated.txt").write_bytes(
            b"OLD EXISTING DIRECTORY ENTRY")
        assemblies_module._write_json(existing_output, {"version": "old"})
        existing_old_bytes = existing_output.read_bytes()
        original_event_reconciliation = \
            assemblies_module._require_install_watch_events
        existing_parent_rename_injected = False

        def rename_parent_after_existing_events(
            watch_fd: int, watch_id: int,
            temporary_name: str, destination_name: str,
        ) -> None:
            nonlocal existing_parent_rename_injected
            original_event_reconciliation(
                watch_fd, watch_id, temporary_name, destination_name)
            require(not existing_parent_rename_injected,
                    "existing parent relocation fixture ran more than once")
            existing_parent_rename_injected = True
            existing_parent.rename(existing_moved)
            existing_parent.mkdir()
            (existing_parent / "new-unrelated.txt").write_bytes(
                b"NEW EXISTING DIRECTORY ENTRY")

        with patch.object(
                assemblies_module, "_require_install_watch_events",
                side_effect=rename_parent_after_existing_events):
            reject_write(
                existing_output, {"version": "new-must-be-rejected"},
                "existing publication parent rename after event reconciliation",
            )
        require(existing_parent_rename_injected
                and not (existing_parent / "out.json").exists()
                and (existing_moved / "out.json").read_bytes()
                    == existing_old_bytes
                and (existing_moved / "old-unrelated.txt").read_bytes()
                    == b"OLD EXISTING DIRECTORY ENTRY"
                and (existing_parent / "new-unrelated.txt").read_bytes()
                    == b"NEW EXISTING DIRECTORY ENTRY",
                "existing parent-race rollback lost old bytes or unrelated entries")
        audit_internal_files(existing_container)

        cached_container = root / "existing-cached-rollback-container"
        cached_container.mkdir()
        cached_parent = cached_container / "parent"
        cached_parent.mkdir()
        cached_moved = cached_container / "renamed-parent"
        cached_output = cached_parent / "out.json"
        (cached_parent / "old-unrelated.txt").write_bytes(
            b"OLD CACHED DIRECTORY ENTRY")
        assemblies_module._write_json(cached_output, {"version": "old-cached"})
        cached_old_bytes = cached_output.read_bytes()
        original_snapshot_close = \
            assemblies_module._close_rollback_snapshot
        cached_parent_rename_injected = False

        def rename_parent_after_snapshot_close(descriptor: int) -> None:
            nonlocal cached_parent_rename_injected
            require(not cached_parent_rename_injected,
                    "cached snapshot-close relocation ran more than once")
            original_snapshot_close(descriptor)
            cached_parent_rename_injected = True
            cached_parent.rename(cached_moved)
            cached_parent.mkdir()
            (cached_parent / "new-unrelated.txt").write_bytes(
                b"NEW CACHED DIRECTORY ENTRY")

        with patch.object(assemblies_module, "_close_rollback_snapshot",
                          side_effect=rename_parent_after_snapshot_close):
            reject_write(
                cached_output, {"version": "new-must-also-be-rejected"},
                "existing publication parent rename after rollback snapshot close",
            )
        require(cached_parent_rename_injected
                and not (cached_parent / "out.json").exists()
                and (cached_moved / "out.json").read_bytes()
                    == cached_old_bytes
                and (cached_moved / "old-unrelated.txt").read_bytes()
                    == b"OLD CACHED DIRECTORY ENTRY"
                and (cached_parent / "new-unrelated.txt").read_bytes()
                    == b"NEW CACHED DIRECTORY ENTRY",
                "cached rollback lost old bytes or unrelated parent entries")
        audit_internal_files(cached_container)

        provisional_recovery_container = \
            root / "provisional-recovery-oserror-container"
        provisional_recovery_container.mkdir()
        provisional_recovery_parent = \
            provisional_recovery_container / "parent"
        provisional_recovery_parent.mkdir()
        provisional_recovery_output = \
            provisional_recovery_parent / "out.json"
        provisional_recovery_old_bytes = encoded(
            {"version": "old-provisional-recovery-oserror"})
        provisional_recovery_output.write_bytes(
            provisional_recovery_old_bytes)
        provisional_recovery_output.chmod(0o640)
        provisional_recovery_old_mode = stat.S_IMODE(
            provisional_recovery_output.stat().st_mode)
        provisional_recovery_unrelated = \
            provisional_recovery_parent / "unrelated.txt"
        provisional_recovery_unrelated.write_bytes(
            b"PROVISIONAL RECOVERY OSERROR UNRELATED")
        provisional_recovery_forced = False
        provisional_recovery_injected = False
        provisional_recovery_path: Path | None = None
        provisional_recovery_real_close = \
            assemblies_module._close_rollback_snapshot
        provisional_recovery_real_fstat = assemblies_module.os.fstat

        def force_provisional_recovery(descriptor: int) -> None:
            nonlocal provisional_recovery_forced
            require(not provisional_recovery_forced,
                    "provisional recovery cached path ran more than once")
            provisional_recovery_real_close(descriptor)
            provisional_recovery_forced = True
            raise AssemblyError(
                "injected provisional recovery transaction failure")

        def fail_provisional_recovery_created_fstat(
            descriptor: int,
        ) -> os.stat_result:
            nonlocal provisional_recovery_injected
            nonlocal provisional_recovery_path
            current = provisional_recovery_real_fstat(descriptor)
            if (provisional_recovery_forced
                    and stat.S_ISREG(current.st_mode)
                    and not provisional_recovery_injected):
                candidates = sorted(provisional_recovery_parent.glob(
                    ".p5-phase6-*.restore"))
                matching = [
                    candidate for candidate in candidates
                    if (candidate.stat().st_dev, candidate.stat().st_ino)
                        == (current.st_dev, current.st_ino)
                ]
                require(len(matching) == 1,
                        "provisional recovery fixture lost its open name")
                provisional_recovery_path = matching[0]
                provisional_recovery_injected = True
                raise OSError(
                    "injected recovery post-open/pre-fstat failure")
            return current

        provisional_recovery_error: AssemblyError | None = None
        try:
            with patch.object(
                    assemblies_module, "_close_rollback_snapshot",
                    side_effect=force_provisional_recovery), \
                    patch.object(
                        assemblies_module.os, "fstat",
                        side_effect=fail_provisional_recovery_created_fstat):
                assemblies_module._write_json(
                    provisional_recovery_output,
                    {"version": "new-provisional-recovery-oserror"},
                )
        except AssemblyError as observed_error:
            provisional_recovery_error = observed_error
        else:
            raise Phase6VerificationError(
                "provisional recovery OSError was accepted")
        require(provisional_recovery_error is not None
                and provisional_recovery_forced
                and provisional_recovery_injected
                and provisional_recovery_path is not None,
                "provisional recovery OSError fixture did not execute")
        provisional_recovery_status = provisional_recovery_path.stat()
        empty_digest = sha256(b"").hexdigest()
        require(provisional_recovery_output.read_bytes()
                    == provisional_recovery_old_bytes
                and stat.S_IMODE(
                    provisional_recovery_output.stat().st_mode)
                    == provisional_recovery_old_mode
                and provisional_recovery_path.read_bytes() == b""
                and stat.S_IMODE(provisional_recovery_status.st_mode) == 0o600
                and f"{provisional_recovery_path.name}:"
                    "provisional-observed-unverified:"
                    f"dev={provisional_recovery_status.st_dev}:"
                    f"ino={provisional_recovery_status.st_ino}:"
                    "mode=0o600:size=0:"
                    f"sha256={empty_digest}"
                    in str(provisional_recovery_error)
                and provisional_recovery_unrelated.read_bytes()
                    == b"PROVISIONAL RECOVERY OSERROR UNRELATED",
                "provisional recovery OSError lost exact restored state")
        register_internal_artifact(
            provisional_recovery_path,
            "provisional-observed-unverified-recovery",
            expected_identity=(provisional_recovery_status.st_dev,
                               provisional_recovery_status.st_ino),
            expected_mode=0o600,
            expected_bytes=b"",
        )
        audit_internal_files(provisional_recovery_container)

        provisional_recovery_fatal_container = \
            root / "provisional-recovery-fatal-replacement-container"
        provisional_recovery_fatal_container.mkdir()
        provisional_recovery_fatal_parent = \
            provisional_recovery_fatal_container / "parent"
        provisional_recovery_fatal_parent.mkdir()
        provisional_recovery_fatal_output = \
            provisional_recovery_fatal_parent / "out.json"
        provisional_recovery_fatal_old_bytes = encoded(
            {"version": "old-provisional-recovery-fatal"})
        provisional_recovery_fatal_output.write_bytes(
            provisional_recovery_fatal_old_bytes)
        provisional_recovery_fatal_output.chmod(0o640)
        provisional_recovery_fatal_old_mode = stat.S_IMODE(
            provisional_recovery_fatal_output.stat().st_mode)
        provisional_recovery_fatal_unrelated = \
            provisional_recovery_fatal_parent / "unrelated.txt"
        provisional_recovery_fatal_unrelated.write_bytes(
            b"PROVISIONAL RECOVERY FATAL UNRELATED")
        provisional_recovery_fatal_source = \
            provisional_recovery_fatal_parent / "untrusted.bin"
        provisional_recovery_fatal_bytes = \
            b"PROVISIONAL RECOVERY FATAL REPLACEMENT"
        provisional_recovery_fatal_source.write_bytes(
            provisional_recovery_fatal_bytes)
        provisional_recovery_fatal_source.chmod(0o604)
        provisional_recovery_fatal_source_status = \
            provisional_recovery_fatal_source.stat()
        provisional_recovery_fatal_identity = (
            provisional_recovery_fatal_source_status.st_dev,
            provisional_recovery_fatal_source_status.st_ino,
        )
        provisional_recovery_fatal = KeyboardInterrupt(
            "precreated provisional recovery identity fatal")
        provisional_recovery_fatal_forced = False
        provisional_recovery_fatal_injected = False
        provisional_recovery_fatal_path: Path | None = None

        def force_provisional_recovery_fatal(descriptor: int) -> None:
            nonlocal provisional_recovery_fatal_forced
            require(not provisional_recovery_fatal_forced,
                    "fatal provisional recovery path ran more than once")
            provisional_recovery_real_close(descriptor)
            provisional_recovery_fatal_forced = True
            raise AssemblyError(
                "injected fatal provisional recovery transaction failure")

        def replace_then_interrupt_recovery_created_fstat(
            descriptor: int,
        ) -> os.stat_result:
            nonlocal provisional_recovery_fatal_injected
            nonlocal provisional_recovery_fatal_path
            current = provisional_recovery_real_fstat(descriptor)
            if (provisional_recovery_fatal_forced
                    and stat.S_ISREG(current.st_mode)
                    and not provisional_recovery_fatal_injected):
                candidates = sorted(provisional_recovery_fatal_parent.glob(
                    ".p5-phase6-*.restore"))
                matching = [
                    candidate for candidate in candidates
                    if (candidate.stat().st_dev, candidate.stat().st_ino)
                        == (current.st_dev, current.st_ino)
                ]
                require(len(matching) == 1,
                        "fatal recovery fixture lost its provisional name")
                provisional_recovery_fatal_path = matching[0]
                os.replace(
                    provisional_recovery_fatal_source,
                    provisional_recovery_fatal_path,
                )
                provisional_recovery_fatal_injected = True
                raise provisional_recovery_fatal
            return current

        provisional_recovery_caught: BaseException | None = None
        try:
            with patch.object(
                    assemblies_module, "_close_rollback_snapshot",
                    side_effect=force_provisional_recovery_fatal), \
                    patch.object(
                        assemblies_module.os, "fstat",
                        side_effect=
                            replace_then_interrupt_recovery_created_fstat):
                assemblies_module._write_json(
                    provisional_recovery_fatal_output,
                    {"version": "new-provisional-recovery-fatal"},
                )
        except KeyboardInterrupt as observed_fatal:
            provisional_recovery_caught = observed_fatal
        except BaseException as wrong_error:
            raise Phase6VerificationError(
                "provisional recovery fatal changed type: "
                f"{type(wrong_error).__name__}: {wrong_error}") \
                from wrong_error
        else:
            raise Phase6VerificationError(
                "provisional recovery fatal was swallowed")
        require(provisional_recovery_caught is provisional_recovery_fatal
                and provisional_recovery_fatal_forced
                and provisional_recovery_fatal_injected
                and provisional_recovery_fatal_path is not None,
                "provisional recovery fatal fixture did not execute")
        provisional_recovery_fatal_digest = sha256(
            provisional_recovery_fatal_bytes).hexdigest()
        provisional_recovery_fatal_notes = getattr(
            provisional_recovery_fatal, "__notes__", [])
        require(provisional_recovery_fatal_output.read_bytes()
                    == provisional_recovery_fatal_old_bytes
                and stat.S_IMODE(
                    provisional_recovery_fatal_output.stat().st_mode)
                    == provisional_recovery_fatal_old_mode
                and provisional_recovery_fatal_path.read_bytes()
                    == provisional_recovery_fatal_bytes
                and (provisional_recovery_fatal_path.stat().st_dev,
                     provisional_recovery_fatal_path.stat().st_ino)
                    == provisional_recovery_fatal_identity
                and stat.S_IMODE(
                    provisional_recovery_fatal_path.stat().st_mode) == 0o604
                and any(
                    f"{provisional_recovery_fatal_path.name}:"
                    "provisional-observed-unverified:"
                    f"dev={provisional_recovery_fatal_identity[0]}:"
                    f"ino={provisional_recovery_fatal_identity[1]}:"
                    f"mode=0o604:"
                    f"size={len(provisional_recovery_fatal_bytes)}:"
                    f"sha256={provisional_recovery_fatal_digest}" in note
                    for note in provisional_recovery_fatal_notes
                )
                and all("writer-owned" not in note
                        for note in provisional_recovery_fatal_notes)
                and provisional_recovery_fatal_unrelated.read_bytes()
                    == b"PROVISIONAL RECOVERY FATAL UNRELATED",
                "fatal provisional recovery was lost or misclassified")
        register_internal_artifact(
            provisional_recovery_fatal_path,
            "provisional-observed-unverified-recovery",
            expected_identity=provisional_recovery_fatal_identity,
            expected_mode=0o604,
            expected_bytes=provisional_recovery_fatal_bytes,
        )
        audit_internal_files(provisional_recovery_fatal_container)

        provisional_recovery_overlong_container = \
            root / "provisional-recovery-overlong-container"
        provisional_recovery_overlong_container.mkdir()
        provisional_recovery_overlong_parent = \
            provisional_recovery_overlong_container / "parent"
        provisional_recovery_overlong_parent.mkdir()
        provisional_recovery_overlong_output = \
            provisional_recovery_overlong_parent / "out.json"
        provisional_recovery_overlong_old_bytes = encoded(
            {"version": "old-provisional-recovery-overlong"})
        provisional_recovery_overlong_output.write_bytes(
            provisional_recovery_overlong_old_bytes)
        provisional_recovery_overlong_output.chmod(0o640)
        provisional_recovery_overlong_old_mode = stat.S_IMODE(
            provisional_recovery_overlong_output.stat().st_mode)
        provisional_recovery_overlong_unrelated = \
            provisional_recovery_overlong_parent / "unrelated.txt"
        provisional_recovery_overlong_unrelated.write_bytes(
            b"PROVISIONAL RECOVERY OVERLONG UNRELATED")
        provisional_recovery_overlong_source = \
            provisional_recovery_overlong_parent / "untrusted.bin"
        provisional_recovery_overlong_bytes = b"R" * 100_000
        provisional_recovery_overlong_source.write_bytes(
            provisional_recovery_overlong_bytes)
        provisional_recovery_overlong_source.chmod(0o604)
        provisional_recovery_overlong_source_status = \
            provisional_recovery_overlong_source.stat()
        provisional_recovery_overlong_identity = (
            provisional_recovery_overlong_source_status.st_dev,
            provisional_recovery_overlong_source_status.st_ino,
        )
        provisional_recovery_overlong_fatal = KeyboardInterrupt(
            "precreated recovery overlong fatal")
        provisional_recovery_overlong_forced = False
        provisional_recovery_overlong_injected = False
        provisional_recovery_overlong_path: Path | None = None
        provisional_recovery_overlong_requests: list[int] = []
        provisional_recovery_overlong_first = b"Q" * 70_000
        provisional_recovery_overlong_second = b"P" * 30_000

        def force_provisional_recovery_overlong(descriptor: int) -> None:
            nonlocal provisional_recovery_overlong_forced
            require(not provisional_recovery_overlong_forced,
                    "overlong recovery path ran more than once")
            provisional_recovery_real_close(descriptor)
            provisional_recovery_overlong_forced = True
            raise AssemblyError(
                "injected overlong recovery transaction failure")

        def replace_then_interrupt_recovery_overlong_fstat(
            descriptor: int,
        ) -> os.stat_result:
            nonlocal provisional_recovery_overlong_injected
            nonlocal provisional_recovery_overlong_path
            current = provisional_recovery_real_fstat(descriptor)
            if (provisional_recovery_overlong_forced
                    and stat.S_ISREG(current.st_mode)
                    and not provisional_recovery_overlong_injected):
                candidates = sorted(provisional_recovery_overlong_parent.glob(
                    ".p5-phase6-*.restore"))
                matching = [
                    candidate for candidate in candidates
                    if (candidate.stat().st_dev, candidate.stat().st_ino)
                        == (current.st_dev, current.st_ino)
                ]
                require(len(matching) == 1,
                        "overlong recovery fixture lost its provisional name")
                provisional_recovery_overlong_path = matching[0]
                os.replace(
                    provisional_recovery_overlong_source,
                    provisional_recovery_overlong_path,
                )
                provisional_recovery_overlong_injected = True
                raise provisional_recovery_overlong_fatal
            return current

        def integrated_recovery_overlong_read(
            descriptor: int, size: int,
        ) -> bytes:
            current = provisional_recovery_real_fstat(descriptor)
            if (provisional_recovery_overlong_injected
                    and (current.st_dev, current.st_ino)
                        == provisional_recovery_overlong_identity):
                provisional_recovery_overlong_requests.append(size)
                if size == 65_536:
                    return provisional_recovery_overlong_first
                if size == 30_000:
                    return provisional_recovery_overlong_second
                require(size == 1,
                        "overlong recovery saw an unexpected request")
                return b""
            return real_readback_read(descriptor, size)

        provisional_recovery_overlong_caught: BaseException | None = None
        try:
            with patch.object(
                    assemblies_module, "_close_rollback_snapshot",
                    side_effect=force_provisional_recovery_overlong), \
                    patch.object(
                        assemblies_module.os, "fstat",
                        side_effect=
                            replace_then_interrupt_recovery_overlong_fstat), \
                    patch.object(
                        assemblies_module.os, "read",
                        side_effect=integrated_recovery_overlong_read):
                assemblies_module._write_json(
                    provisional_recovery_overlong_output,
                    {"version": "new-provisional-recovery-overlong"},
                )
        except KeyboardInterrupt as observed_fatal:
            provisional_recovery_overlong_caught = observed_fatal
        except BaseException as wrong_error:
            raise Phase6VerificationError(
                "overlong recovery fatal changed type: "
                f"{type(wrong_error).__name__}: {wrong_error}") \
                from wrong_error
        else:
            raise Phase6VerificationError(
                "overlong recovery fatal was swallowed")
        provisional_recovery_overlong_real_digest = sha256(
            provisional_recovery_overlong_bytes).hexdigest()
        provisional_recovery_overlong_false_digest = sha256(
            provisional_recovery_overlong_first
            + provisional_recovery_overlong_second).hexdigest()
        require(provisional_recovery_overlong_caught
                    is provisional_recovery_overlong_fatal
                and provisional_recovery_overlong_path is not None
                and provisional_recovery_overlong_requests == [65_536] *
                    assemblies_module.MAX_PROVISIONAL_INSPECTION_ATTEMPTS
                and provisional_recovery_overlong_output.read_bytes()
                    == provisional_recovery_overlong_old_bytes
                and stat.S_IMODE(
                    provisional_recovery_overlong_output.stat().st_mode)
                    == provisional_recovery_overlong_old_mode
                and provisional_recovery_overlong_path.read_bytes()
                    == provisional_recovery_overlong_bytes
                and (provisional_recovery_overlong_path.stat().st_dev,
                     provisional_recovery_overlong_path.stat().st_ino)
                    == provisional_recovery_overlong_identity
                and stat.S_IMODE(
                    provisional_recovery_overlong_path.stat().st_mode)
                    == 0o604
                and any(
                    f"{provisional_recovery_overlong_path.name}:"
                    "provisional-uninspectable-after-3:" in note
                    and "sha256=" not in note
                    and provisional_recovery_overlong_real_digest not in note
                    and provisional_recovery_overlong_false_digest not in note
                    for note in getattr(
                        provisional_recovery_overlong_fatal, "__notes__", [])
                )
                and provisional_recovery_overlong_unrelated.read_bytes()
                    == b"PROVISIONAL RECOVERY OVERLONG UNRELATED",
                "overlong recovery emitted a fabricated digest")
        register_internal_artifact(
            provisional_recovery_overlong_path,
            "provisional-uninspectable-recovery",
            expected_identity=provisional_recovery_overlong_identity,
            expected_mode=0o604,
            expected_bytes=provisional_recovery_overlong_bytes,
        )
        audit_internal_files(provisional_recovery_overlong_container)

        provisional_recovery_extra_container = \
            root / "provisional-recovery-extra-eof-container"
        provisional_recovery_extra_container.mkdir()
        provisional_recovery_extra_parent = \
            provisional_recovery_extra_container / "parent"
        provisional_recovery_extra_parent.mkdir()
        provisional_recovery_extra_output = \
            provisional_recovery_extra_parent / "out.json"
        provisional_recovery_extra_old_bytes = encoded(
            {"version": "old-provisional-recovery-extra"})
        provisional_recovery_extra_output.write_bytes(
            provisional_recovery_extra_old_bytes)
        provisional_recovery_extra_output.chmod(0o640)
        provisional_recovery_extra_old_mode = stat.S_IMODE(
            provisional_recovery_extra_output.stat().st_mode)
        provisional_recovery_extra_unrelated = \
            provisional_recovery_extra_parent / "unrelated.txt"
        provisional_recovery_extra_unrelated.write_bytes(
            b"PROVISIONAL RECOVERY EXTRA EOF UNRELATED")
        provisional_recovery_extra_fatal = KeyboardInterrupt(
            "precreated recovery extra-EOF fatal")
        provisional_recovery_extra_forced = False
        provisional_recovery_extra_injected = False
        provisional_recovery_extra_path: Path | None = None
        provisional_recovery_extra_identity: \
            tuple[int, int] | None = None
        provisional_recovery_extra_reads = 0

        def force_provisional_recovery_extra(descriptor: int) -> None:
            nonlocal provisional_recovery_extra_forced
            require(not provisional_recovery_extra_forced,
                    "extra-EOF recovery path ran more than once")
            provisional_recovery_real_close(descriptor)
            provisional_recovery_extra_forced = True
            raise AssemblyError(
                "injected extra-EOF recovery transaction failure")

        def interrupt_recovery_extra_created_fstat(
            descriptor: int,
        ) -> os.stat_result:
            nonlocal provisional_recovery_extra_injected
            nonlocal provisional_recovery_extra_path
            nonlocal provisional_recovery_extra_identity
            current = provisional_recovery_real_fstat(descriptor)
            if (provisional_recovery_extra_forced
                    and stat.S_ISREG(current.st_mode)
                    and not provisional_recovery_extra_injected):
                candidates = sorted(provisional_recovery_extra_parent.glob(
                    ".p5-phase6-*.restore"))
                matching = [
                    candidate for candidate in candidates
                    if (candidate.stat().st_dev, candidate.stat().st_ino)
                        == (current.st_dev, current.st_ino)
                ]
                require(len(matching) == 1,
                        "extra-EOF recovery fixture lost its provisional name")
                provisional_recovery_extra_path = matching[0]
                provisional_recovery_extra_identity = (
                    current.st_dev, current.st_ino)
                provisional_recovery_extra_injected = True
                raise provisional_recovery_extra_fatal
            return current

        def inject_recovery_phantom_after_eof(
            descriptor: int, size: int,
        ) -> bytes:
            nonlocal provisional_recovery_extra_reads
            current = provisional_recovery_real_fstat(descriptor)
            chunk = real_readback_read(descriptor, size)
            if (provisional_recovery_extra_injected
                    and provisional_recovery_extra_identity is not None
                    and (current.st_dev, current.st_ino)
                        == provisional_recovery_extra_identity
                    and chunk == b""):
                provisional_recovery_extra_reads += 1
                return b"X"
            return chunk

        provisional_recovery_extra_caught: BaseException | None = None
        try:
            with patch.object(
                    assemblies_module, "_close_rollback_snapshot",
                    side_effect=force_provisional_recovery_extra), \
                    patch.object(
                        assemblies_module.os, "fstat",
                        side_effect=interrupt_recovery_extra_created_fstat), \
                    patch.object(
                        assemblies_module.os, "read",
                        side_effect=inject_recovery_phantom_after_eof):
                assemblies_module._write_json(
                    provisional_recovery_extra_output,
                    {"version": "new-provisional-recovery-extra"},
                )
        except KeyboardInterrupt as observed_fatal:
            provisional_recovery_extra_caught = observed_fatal
        except BaseException as wrong_error:
            raise Phase6VerificationError(
                "extra-EOF recovery fatal changed type: "
                f"{type(wrong_error).__name__}: {wrong_error}") \
                from wrong_error
        else:
            raise Phase6VerificationError(
                "extra-EOF recovery fatal was swallowed")
        require(provisional_recovery_extra_caught
                    is provisional_recovery_extra_fatal
                and provisional_recovery_extra_path is not None
                and provisional_recovery_extra_identity is not None
                and provisional_recovery_extra_reads
                    == assemblies_module.MAX_PROVISIONAL_INSPECTION_ATTEMPTS,
                "extra-EOF recovery exception/attempt contract changed")
        provisional_recovery_extra_notes = getattr(
            provisional_recovery_extra_fatal, "__notes__", [])
        require(provisional_recovery_extra_output.read_bytes()
                    == provisional_recovery_extra_old_bytes
                and stat.S_IMODE(
                    provisional_recovery_extra_output.stat().st_mode)
                    == provisional_recovery_extra_old_mode
                and provisional_recovery_extra_path.read_bytes() == b""
                and (provisional_recovery_extra_path.stat().st_dev,
                     provisional_recovery_extra_path.stat().st_ino)
                    == provisional_recovery_extra_identity
                and any(
                    f"{provisional_recovery_extra_path.name}:"
                    "provisional-uninspectable-after-3:" in note
                    and "sha256=" not in note
                    and sha256(b"").hexdigest() not in note
                    and sha256(b"X").hexdigest() not in note
                    for note in provisional_recovery_extra_notes
                )
                and provisional_recovery_extra_unrelated.read_bytes()
                    == b"PROVISIONAL RECOVERY EXTRA EOF UNRELATED",
                "extra-EOF recovery emitted a false digest")
        register_internal_artifact(
            provisional_recovery_extra_path,
            "provisional-uninspectable-recovery",
            expected_identity=provisional_recovery_extra_identity,
            expected_mode=0o600,
            expected_bytes=b"",
        )
        audit_internal_files(provisional_recovery_extra_container)

        provisional_no_safe_container = \
            root / "provisional-recovery-no-safe-container"
        provisional_no_safe_container.mkdir()
        provisional_no_safe_parent = \
            provisional_no_safe_container / "parent"
        provisional_no_safe_parent.mkdir()
        provisional_no_safe_output = \
            provisional_no_safe_parent / "out.json"
        provisional_no_safe_old_bytes = encoded(
            {"version": "old-provisional-no-safe"})
        provisional_no_safe_output.write_bytes(
            provisional_no_safe_old_bytes)
        provisional_no_safe_output.chmod(0o640)
        provisional_no_safe_unrelated = \
            provisional_no_safe_parent / "unrelated.txt"
        provisional_no_safe_unrelated.write_bytes(
            b"PROVISIONAL NO SAFE UNRELATED")
        provisional_no_safe_fatal = RuntimeError(
            "precreated provisional no-safe fatal")
        provisional_no_safe_forced = False
        provisional_no_safe_fstat_injected = False
        provisional_no_safe_first_path: Path | None = None
        provisional_no_safe_replacements = 0
        provisional_no_safe_inspections = 0
        provisional_no_safe_unlinks = 0
        provisional_no_safe_records: dict[
            Path, tuple[tuple[int, int], bytes],
        ] = {}
        provisional_no_safe_real_status = \
            assemblies_module._directory_entry_status

        def force_provisional_no_safe(descriptor: int) -> None:
            nonlocal provisional_no_safe_forced
            require(not provisional_no_safe_forced,
                    "provisional no-safe path ran more than once")
            provisional_recovery_real_close(descriptor)
            provisional_no_safe_forced = True
            raise AssemblyError(
                "injected provisional no-safe transaction failure")

        def interrupt_first_no_safe_created_fstat(
            descriptor: int,
        ) -> os.stat_result:
            nonlocal provisional_no_safe_fstat_injected
            nonlocal provisional_no_safe_first_path
            current = provisional_recovery_real_fstat(descriptor)
            if (provisional_no_safe_forced
                    and stat.S_ISREG(current.st_mode)
                    and not provisional_no_safe_fstat_injected):
                candidates = sorted(provisional_no_safe_parent.glob(
                    ".p5-phase6-*.restore"))
                matching = [
                    candidate for candidate in candidates
                    if (candidate.stat().st_dev, candidate.stat().st_ino)
                        == (current.st_dev, current.st_ino)
                ]
                require(len(matching) == 1,
                        "provisional no-safe fixture lost its first name")
                provisional_no_safe_first_path = matching[0]
                provisional_no_safe_fstat_injected = True
                raise provisional_no_safe_fatal
            return current

        def invalidate_no_safe_verified_recovery(
            directory_fd: int,
            recovery_name: str,
            destination_name: str,
        ) -> None:
            del destination_name
            nonlocal provisional_no_safe_replacements
            provisional_no_safe_replacements += 1
            payload = (
                "PROVISIONAL NO SAFE UNTRUSTED "
                f"{provisional_no_safe_replacements}"
            ).encode("ascii")
            source_name = (
                "provisional-no-safe-untrusted-"
                f"{provisional_no_safe_replacements}.bin"
            )
            descriptor = os.open(
                source_name,
                os.O_RDWR | os.O_CREAT | os.O_EXCL
                | getattr(os, "O_CLOEXEC", 0)
                | getattr(os, "O_NOFOLLOW", 0),
                0o604, dir_fd=directory_fd,
            )
            try:
                assemblies_module._write_all(descriptor, payload)
                os.fsync(descriptor)
                source_status = provisional_recovery_real_fstat(descriptor)
            finally:
                os.close(descriptor)
            os.replace(
                source_name, recovery_name,
                src_dir_fd=directory_fd, dst_dir_fd=directory_fd,
            )
            provisional_no_safe_records[
                provisional_no_safe_parent / recovery_name
            ] = ((source_status.st_dev, source_status.st_ino), payload)
            raise AssemblyError(
                "injected provisional no-safe replacement failure")

        def fail_first_no_safe_terminal_inspection(
            directory_fd: int, name: str,
        ) -> os.stat_result | None:
            nonlocal provisional_no_safe_inspections
            if (provisional_no_safe_first_path is not None
                    and name == provisional_no_safe_first_path.name
                    and provisional_no_safe_replacements == 2):
                provisional_no_safe_inspections += 1
                raise AssemblyError(
                    "injected repeated no-safe provisional inspection "
                    "failure")
            return provisional_no_safe_real_status(directory_fd, name)

        def reject_provisional_no_safe_unlink(
            name: object, *, dir_fd: int | None = None,
        ) -> None:
            del name, dir_fd
            nonlocal provisional_no_safe_unlinks
            provisional_no_safe_unlinks += 1
            raise Phase6VerificationError(
                "provisional no-safe fixture attempted pathname deletion")

        provisional_no_safe_error: BaseException | None = None
        try:
            with patch.object(
                    assemblies_module, "_close_rollback_snapshot",
                    side_effect=force_provisional_no_safe), \
                    patch.object(
                        assemblies_module.os, "fstat",
                        side_effect=interrupt_first_no_safe_created_fstat), \
                    patch.object(
                        assemblies_module,
                        "_replace_verified_recovery",
                        side_effect=invalidate_no_safe_verified_recovery), \
                    patch.object(
                        assemblies_module, "_directory_entry_status",
                        side_effect=
                            fail_first_no_safe_terminal_inspection), \
                    patch.object(
                        assemblies_module.os, "unlink",
                        side_effect=reject_provisional_no_safe_unlink):
                assemblies_module._write_json(
                    provisional_no_safe_output,
                    {"version": "new-provisional-no-safe"},
                )
        except assemblies_module._CachedRecoveryFailure as observed_error:
            provisional_no_safe_error = observed_error
        except BaseException as wrong_error:
            raise Phase6VerificationError(
                "provisional no-safe fixture changed failure type: "
                f"{type(wrong_error).__name__}: {wrong_error}") \
                from wrong_error
        else:
            raise Phase6VerificationError(
                "provisional no-safe fixture unexpectedly succeeded")

        require(provisional_no_safe_error is not None
                and provisional_no_safe_error.__cause__
                    is provisional_no_safe_fatal
                and provisional_no_safe_forced
                and provisional_no_safe_fstat_injected
                and provisional_no_safe_first_path is not None
                and provisional_no_safe_replacements == 2
                and provisional_no_safe_inspections
                    == assemblies_module.MAX_PROVISIONAL_INSPECTION_ATTEMPTS
                and provisional_no_safe_unlinks == 0
                and len(provisional_no_safe_records) == 2,
                "provisional no-safe bounded state changed")
        provisional_no_safe_text = str(provisional_no_safe_error)
        require(provisional_no_safe_output.read_bytes()
                    != provisional_no_safe_old_bytes
                and provisional_no_safe_first_path.read_bytes() == b""
                and stat.S_IMODE(
                    provisional_no_safe_first_path.stat().st_mode) == 0o600
                and f"{provisional_no_safe_first_path.name}:"
                    "provisional-uninspectable-after-3:"
                    in provisional_no_safe_text
                and "provisional-identity-name-changed"
                    in provisional_no_safe_text
                and provisional_no_safe_unrelated.read_bytes()
                    == b"PROVISIONAL NO SAFE UNRELATED",
                "provisional no-safe terminal account changed")
        for untrusted_path, (
                untrusted_identity, untrusted_payload,
        ) in provisional_no_safe_records.items():
            untrusted_digest = sha256(untrusted_payload).hexdigest()
            require(untrusted_path.exists()
                    and (untrusted_path.stat().st_dev,
                         untrusted_path.stat().st_ino)
                        == untrusted_identity
                    and stat.S_IMODE(untrusted_path.stat().st_mode) == 0o604
                    and untrusted_path.read_bytes() == untrusted_payload
                    and untrusted_path.name in provisional_no_safe_text
                    and f"dev={untrusted_identity[0]}:"
                        f"ino={untrusted_identity[1]}:mode=0o604:"
                        f"size={len(untrusted_payload)}:"
                        f"sha256={untrusted_digest}"
                        in provisional_no_safe_text,
                    "provisional no-safe untrusted state changed")
            register_internal_artifact(
                untrusted_path, "untouched-untrusted-recovery",
                expected_identity=untrusted_identity,
                expected_mode=0o604,
                expected_bytes=untrusted_payload,
            )
        provisional_no_safe_first_status = \
            provisional_no_safe_first_path.stat()
        register_internal_artifact(
            provisional_no_safe_first_path,
            "provisional-uninspectable-recovery",
            expected_identity=(provisional_no_safe_first_status.st_dev,
                               provisional_no_safe_first_status.st_ino),
            expected_mode=0o600,
            expected_bytes=b"",
        )
        audit_internal_files(provisional_no_safe_container)

        recovery_flush_container = root / "recovery-flush-retry-container"
        recovery_flush_container.mkdir()
        recovery_flush_parent = recovery_flush_container / "parent"
        recovery_flush_parent.mkdir()
        recovery_flush_output = recovery_flush_parent / "out.json"
        (recovery_flush_parent / "unrelated.txt").write_bytes(
            b"RECOVERY FLUSH UNRELATED")
        assemblies_module._write_json(
            recovery_flush_output, {"version": "old-cache-a"})
        recovery_flush_old_bytes = recovery_flush_output.read_bytes()
        recovery_flush_bad_bytes = recovery_flush_old_bytes.replace(
            b"old-cache-a", b"bad-cache-a", 1)
        recovery_flush_forced = False
        recovery_flush_disturbances = 0
        recovery_flush_attempts = 0
        recovery_flush_real_snapshot_close = \
            assemblies_module._close_rollback_snapshot
        recovery_flush_real_fsync = assemblies_module.os.fsync

        def force_flush_fixture_cached_path(descriptor: int) -> None:
            nonlocal recovery_flush_forced
            require(not recovery_flush_forced,
                    "recovery-flush cached path ran more than once")
            recovery_flush_real_snapshot_close(descriptor)
            recovery_flush_forced = True
            raise AssemblyError(
                "injected transaction failure after rollback-link removal")

        def disturb_first_recovery_flush(descriptor: int) -> None:
            nonlocal recovery_flush_attempts, recovery_flush_disturbances
            recovery_flush_real_fsync(descriptor)
            descriptor_status = os.fstat(descriptor)
            if recovery_flush_forced \
                    and stat.S_ISREG(descriptor_status.st_mode):
                recovery_flush_attempts += 1
                if recovery_flush_disturbances == 0:
                    recovery_flush_disturbances += 1
                    os.lseek(descriptor, 0, os.SEEK_SET)
                    assemblies_module._write_all(
                        descriptor, recovery_flush_bad_bytes)
                    recovery_flush_real_fsync(descriptor)

        with patch.object(
                assemblies_module, "_close_rollback_snapshot",
                side_effect=force_flush_fixture_cached_path), \
                patch.object(
                    assemblies_module.os, "fsync",
                    side_effect=disturb_first_recovery_flush):
            reject_write(
                recovery_flush_output, {"version": "new-cache-a"},
                "cached recovery change after first recovery flush",
            )
        require(recovery_flush_forced
                and recovery_flush_disturbances == 1
                and recovery_flush_attempts == 2
                and recovery_flush_attempts
                    <= assemblies_module.MAX_CACHED_RECOVERY_ATTEMPTS
                and recovery_flush_output.read_bytes()
                    == recovery_flush_old_bytes
                and (recovery_flush_parent / "unrelated.txt").read_bytes()
                    == b"RECOVERY FLUSH UNRELATED",
                "bounded recovery-flush retry lost exact old bytes or entries")
        audit_internal_files(recovery_flush_container)

        recovery_continuity_container = \
            root / "recovery-continuity-retry-container"
        recovery_continuity_container.mkdir()
        recovery_continuity_parent = recovery_continuity_container / "parent"
        recovery_continuity_parent.mkdir()
        recovery_continuity_output = recovery_continuity_parent / "out.json"
        (recovery_continuity_parent / "unrelated.txt").write_bytes(
            b"RECOVERY CONTINUITY UNRELATED")
        assemblies_module._write_json(
            recovery_continuity_output, {"version": "old-cache-b"})
        recovery_continuity_old_bytes = \
            recovery_continuity_output.read_bytes()
        recovery_continuity_bad_bytes = \
            recovery_continuity_old_bytes.replace(
                b"old-cache-b", b"bad-cache-b", 1)
        recovery_continuity_forced = False
        recovery_continuity_disturbances = 0
        recovery_continuity_attempts = 0
        recovery_continuity_real_snapshot_close = \
            assemblies_module._close_rollback_snapshot
        recovery_continuity_real_close = assemblies_module.os.close
        recovery_continuity_real_fsync = assemblies_module.os.fsync
        real_recovery_continuity = \
            assemblies_module._require_named_recovery_snapshot

        def force_continuity_fixture_cached_path(descriptor: int) -> None:
            nonlocal recovery_continuity_forced
            require(not recovery_continuity_forced,
                    "recovery-continuity cached path ran more than once")
            recovery_continuity_real_snapshot_close(descriptor)
            recovery_continuity_forced = True
            raise AssemblyError(
                "injected transaction failure after rollback-link removal")

        def disturb_first_recovery_continuity(
            directory_fd: int,
            recovery_name: str,
            expected: os.stat_result,
        ) -> os.stat_result:
            nonlocal recovery_continuity_attempts
            nonlocal recovery_continuity_disturbances
            require(recovery_continuity_forced,
                    "recovery continuity ran before cached-path injection")
            recovery_continuity_attempts += 1
            if recovery_continuity_disturbances == 0:
                recovery_continuity_disturbances += 1
                descriptor = os.open(
                    recovery_name,
                    os.O_RDWR | getattr(os, "O_CLOEXEC", 0)
                    | getattr(os, "O_NOFOLLOW", 0),
                    dir_fd=directory_fd,
                )
                try:
                    os.lseek(descriptor, 0, os.SEEK_SET)
                    assemblies_module._write_all(
                        descriptor, recovery_continuity_bad_bytes)
                    recovery_continuity_real_fsync(descriptor)
                finally:
                    recovery_continuity_real_close(descriptor)
            return real_recovery_continuity(
                directory_fd, recovery_name, expected)

        with patch.object(
                assemblies_module, "_close_rollback_snapshot",
                side_effect=force_continuity_fixture_cached_path), \
                patch.object(
                    assemblies_module, "_require_named_recovery_snapshot",
                    side_effect=disturb_first_recovery_continuity):
            reject_write(
                recovery_continuity_output, {"version": "new-cache-b"},
                "cached recovery change at pre-replace continuity boundary",
            )
        require(recovery_continuity_forced
                and recovery_continuity_disturbances == 1
                and recovery_continuity_attempts == 2
                and recovery_continuity_attempts
                    <= assemblies_module.MAX_CACHED_RECOVERY_ATTEMPTS
                and recovery_continuity_output.read_bytes()
                    == recovery_continuity_old_bytes
                and (recovery_continuity_parent
                     / "unrelated.txt").read_bytes()
                    == b"RECOVERY CONTINUITY UNRELATED",
                "bounded recovery-continuity retry lost old bytes or entries")
        audit_internal_files(recovery_continuity_container)

        recovery_fatal_container = root / "recovery-fatal-retry-container"
        recovery_fatal_container.mkdir()
        recovery_fatal_parent = recovery_fatal_container / "parent"
        recovery_fatal_parent.mkdir()
        recovery_fatal_output = recovery_fatal_parent / "out.json"
        (recovery_fatal_parent / "unrelated.txt").write_bytes(
            b"RECOVERY FATAL UNRELATED")
        assemblies_module._write_json(
            recovery_fatal_output, {"version": "old-cache-fatal"})
        recovery_fatal_old_bytes = recovery_fatal_output.read_bytes()
        recovery_fatal_forced = False
        recovery_fatal_injected = False
        recovery_fatal_attempts = 0
        recovery_fatal_real_snapshot_close = \
            assemblies_module._close_rollback_snapshot
        real_verified_recovery_replace = \
            assemblies_module._replace_verified_recovery

        def force_fatal_fixture_cached_path(descriptor: int) -> None:
            nonlocal recovery_fatal_forced
            require(not recovery_fatal_forced,
                    "recovery-fatal cached path ran more than once")
            recovery_fatal_real_snapshot_close(descriptor)
            recovery_fatal_forced = True
            raise AssemblyError(
                "injected transaction failure after rollback-link removal")

        def interrupt_first_verified_recovery_replace(
            directory_fd: int,
            recovery_name: str,
            destination_name: str,
        ) -> None:
            nonlocal recovery_fatal_attempts, recovery_fatal_injected
            require(recovery_fatal_forced,
                    "recovery replacement ran before cached-path injection")
            recovery_fatal_attempts += 1
            if not recovery_fatal_injected:
                recovery_fatal_injected = True
                raise KeyboardInterrupt(
                    "injected fatal after verified recovery continuity")
            real_verified_recovery_replace(
                directory_fd, recovery_name, destination_name)

        try:
            with patch.object(
                    assemblies_module, "_close_rollback_snapshot",
                    side_effect=force_fatal_fixture_cached_path), \
                    patch.object(
                        assemblies_module, "_replace_verified_recovery",
                        side_effect=interrupt_first_verified_recovery_replace):
                assemblies_module._write_json(
                    recovery_fatal_output, {"version": "new-cache-fatal"})
        except KeyboardInterrupt as fatal_error:
            require(str(fatal_error)
                    == "injected fatal after verified recovery continuity",
                    "cached recovery changed the original fatal exception")
        except BaseException as wrong_error:
            raise Phase6VerificationError(
                "cached recovery masked KeyboardInterrupt as "
                f"{type(wrong_error).__name__}: {wrong_error}") from wrong_error
        else:
            raise Phase6VerificationError(
                "cached recovery swallowed the injected fatal exception")
        require(recovery_fatal_forced
                and recovery_fatal_injected
                and recovery_fatal_attempts == 2
                and recovery_fatal_attempts
                    <= assemblies_module.MAX_CACHED_RECOVERY_ATTEMPTS
                and recovery_fatal_output.read_bytes()
                    == recovery_fatal_old_bytes
                and (recovery_fatal_parent / "unrelated.txt").read_bytes()
                    == b"RECOVERY FATAL UNRELATED",
                "deferred fatal recovery lost exact old bytes or entries")
        audit_internal_files(recovery_fatal_container)

        def run_retained_terminal_fixture(
            suffix: str, disturbance: str,
        ) -> None:
            container = root / f"retained-{suffix}-terminal-container"
            container.mkdir()
            parent = container / "parent"
            parent.mkdir()
            output = parent / "out.json"
            unrelated = parent / "unrelated.txt"
            unrelated.write_bytes(f"RETAINED {suffix} UNRELATED".encode("ascii"))
            old_value = {"version": f"old-retained-{suffix}"}
            output.write_bytes(encoded(old_value))
            output.chmod(0o640)
            old_bytes = output.read_bytes()
            old_mode = stat.S_IMODE(output.stat().st_mode)
            bad_bytes = bytes([old_bytes[0] ^ 1]) + old_bytes[1:]
            replacement_source = parent / "unowned-replacement.bin"
            replacement_bytes = b"UNOWNED RETAINED REPLACEMENT"
            if disturbance == "replace":
                replacement_source.write_bytes(replacement_bytes)
                replacement_source.chmod(0o604)

            forced = False
            disturbed = False
            attempts = 0
            initial_retained_name: str | None = None
            initial_retained_identity: tuple[int, int] | None = None
            replacement_identity: tuple[int, int] | None = None
            fatal_object = KeyboardInterrupt(
                f"injected retained-{suffix} fatal")
            real_snapshot_close = assemblies_module._close_rollback_snapshot

            def force_cached_path(descriptor: int) -> None:
                nonlocal forced
                require(not forced,
                        f"retained-{suffix} cached path ran more than once")
                real_snapshot_close(descriptor)
                forced = True
                raise AssemblyError(
                    "injected transaction failure after rollback-link removal")

            def interrupt_then_disturb_retention(
                directory_fd: int,
                recovery_name: str,
                destination_name: str,
            ) -> None:
                del destination_name
                nonlocal attempts, disturbed
                nonlocal initial_retained_name, initial_retained_identity
                nonlocal replacement_identity
                require(forced,
                        f"retained-{suffix} replacement ran before injection")
                attempts += 1
                current = os.stat(
                    recovery_name, dir_fd=directory_fd,
                    follow_symlinks=False)
                if attempts == 1:
                    initial_retained_name = recovery_name
                    initial_retained_identity = (current.st_dev, current.st_ino)
                    require(not disturbed
                            and initial_retained_identity is not None,
                            f"retained-{suffix} disturbance state is malformed")
                    before = os.stat(
                        recovery_name, dir_fd=directory_fd,
                        follow_symlinks=False)
                    require((before.st_dev, before.st_ino)
                            == initial_retained_identity,
                            f"retained-{suffix} fallback changed too early")
                    if disturbance == "mutate":
                        descriptor = os.open(
                            recovery_name,
                            os.O_RDWR | getattr(os, "O_CLOEXEC", 0)
                            | getattr(os, "O_NOFOLLOW", 0),
                            dir_fd=directory_fd,
                        )
                        try:
                            require(os.lseek(descriptor, 0, os.SEEK_SET) == 0,
                                    "retained mutation seek was inexact")
                            assemblies_module._write_all(descriptor, bad_bytes)
                            os.fsync(descriptor)
                        finally:
                            os.close(descriptor)
                        after = os.stat(
                            recovery_name, dir_fd=directory_fd,
                            follow_symlinks=False)
                        require((after.st_dev, after.st_ino, after.st_size,
                                 stat.S_IMODE(after.st_mode))
                                == (before.st_dev, before.st_ino,
                                    before.st_size, stat.S_IMODE(before.st_mode)),
                                "retained mutation changed identity, size, or mode")
                    elif disturbance == "replace":
                        source = os.stat(
                            replacement_source.name, dir_fd=directory_fd,
                            follow_symlinks=False)
                        replacement_identity = (source.st_dev, source.st_ino)
                        require(replacement_identity
                                != initial_retained_identity,
                                "retained replacement reused the owned inode")
                        os.replace(
                            replacement_source.name, recovery_name,
                            src_dir_fd=directory_fd, dst_dir_fd=directory_fd,
                        )
                    else:
                        raise Phase6VerificationError(
                            f"unknown retained disturbance: {disturbance}")
                    disturbed = True
                    raise fatal_object
                raise AssemblyError(
                    f"injected retained-{suffix} recoverable replacement failure")

            caught_fatal: BaseException | None = None
            try:
                with patch.object(
                        assemblies_module, "_close_rollback_snapshot",
                        side_effect=force_cached_path), \
                        patch.object(
                            assemblies_module, "_replace_verified_recovery",
                            side_effect=interrupt_then_disturb_retention):
                    assemblies_module._write_json(
                        output, {"version": f"new-retained-{suffix}"})
            except KeyboardInterrupt as fatal_error:
                caught_fatal = fatal_error
            except BaseException as wrong_error:
                raise Phase6VerificationError(
                    f"retained-{suffix} masked its original fatal as "
                    f"{type(wrong_error).__name__}: {wrong_error}") \
                    from wrong_error
            else:
                raise Phase6VerificationError(
                    f"retained-{suffix} swallowed its original fatal")

            require(caught_fatal is fatal_object
                    and forced and disturbed
                    and attempts == assemblies_module.MAX_CACHED_RECOVERY_ATTEMPTS,
                    f"retained-{suffix} changed fatal identity or attempt bound")
            internal = sorted(parent.glob(".p5-phase6-*"))
            exact_fallbacks = [
                child for child in internal
                if child.is_file() and child.name.endswith(".restore")
                and child.read_bytes() == old_bytes
                and stat.S_IMODE(child.stat().st_mode) == old_mode
            ]
            require(len(exact_fallbacks) == 1,
                    f"retained-{suffix} lacks one current exact fallback")
            exact_fallback = exact_fallbacks[0]
            notes = getattr(fatal_object, "__notes__", [])
            require(any(
                "terminal boundary" in note
                and f"exact_owned_fallbacks=['{exact_fallback.name}']" in note
                for note in notes
            ), f"retained-{suffix} fatal note has stale provenance")
            require(initial_retained_name is not None
                    and (output.read_bytes() == old_bytes
                         or exact_fallback.read_bytes() == old_bytes)
                    and stat.S_IMODE(exact_fallback.stat().st_mode) == old_mode
                    and unrelated.read_bytes()
                        == f"RETAINED {suffix} UNRELATED".encode("ascii"),
                    f"retained-{suffix} lost exact recovery state or entries")
            stale_path = parent / initial_retained_name
            if disturbance == "mutate":
                require(stale_path == exact_fallback
                        and stale_path.exists() and len(internal) == 1
                        and (stale_path.stat().st_dev,
                             stale_path.stat().st_ino)
                            == initial_retained_identity
                        and stale_path.read_bytes() == old_bytes,
                        "same-inode fallback was not repaired and reused")
            else:
                require(replacement_identity is not None
                        and stale_path.exists()
                        and (stale_path.stat().st_dev, stale_path.stat().st_ino)
                            == replacement_identity
                        and stale_path.read_bytes() == replacement_bytes
                        and stale_path != exact_fallback,
                        "identity-changed unowned replacement was deleted")
                register_internal_artifact(
                    stale_path, "untouched-untrusted-recovery",
                    expected_identity=replacement_identity,
                    expected_mode=0o604,
                    expected_bytes=replacement_bytes,
                )
            exact_fallback_status = exact_fallback.stat()
            register_internal_artifact(
                exact_fallback, "exact-owned-recovery",
                expected_identity=(exact_fallback_status.st_dev,
                                   exact_fallback_status.st_ino),
                expected_mode=old_mode,
                expected_bytes=old_bytes,
            )
            audit_internal_files(container)

        run_retained_terminal_fixture("mutation", "mutate")
        run_retained_terminal_fixture("replacement", "replace")

        eng13_container = root / "eng13-observe-replacement-container"
        eng13_container.mkdir()
        eng13_parent = eng13_container / "parent"
        eng13_parent.mkdir()
        eng13_output = eng13_parent / "out.json"
        eng13_old_bytes = encoded({"version": "old-eng13"})
        eng13_output.write_bytes(eng13_old_bytes)
        eng13_output.chmod(0o640)
        eng13_old_mode = stat.S_IMODE(eng13_output.stat().st_mode)
        eng13_bad_bytes = (
            bytes([eng13_old_bytes[0] ^ 1]) + eng13_old_bytes[1:]
        )
        eng13_unrelated = eng13_parent / "unrelated.txt"
        eng13_unrelated.write_bytes(b"ENG13 UNRELATED CONTROL")
        eng13_replacement_source = eng13_parent / "eng13-untrusted.bin"
        eng13_replacement_bytes = b"ENG13 UNTRUSTED REPLACEMENT BYTES"
        eng13_replacement_source.write_bytes(eng13_replacement_bytes)
        eng13_replacement_source.chmod(0o604)
        eng13_replacement_before = eng13_replacement_source.stat()
        eng13_replacement_identity = (
            eng13_replacement_before.st_dev, eng13_replacement_before.st_ino)
        eng13_replacement_mode = stat.S_IMODE(
            eng13_replacement_before.st_mode)
        eng13_fatal = KeyboardInterrupt(
            "precreated ENG13 cleanup-boundary fatal")
        eng13_forced = False
        eng13_attempts = 0
        eng13_race_armed = False
        eng13_race_injected = False
        eng13_initial_name: str | None = None
        eng13_initial_identity: tuple[int, int] | None = None
        eng13_reused_name: str | None = None
        eng13_reused_identity: tuple[int, int] | None = None
        eng13_real_snapshot_close = \
            assemblies_module._close_rollback_snapshot
        eng13_real_observe = assemblies_module._observe_recovery_artifact

        def force_eng13_cached_path(descriptor: int) -> None:
            nonlocal eng13_forced
            require(not eng13_forced,
                    "ENG13 cached path ran more than once")
            eng13_real_snapshot_close(descriptor)
            eng13_forced = True
            raise AssemblyError(
                "injected transaction failure after rollback descriptor close")

        def eng13_replacement_attempt(
            directory_fd: int,
            recovery_name: str,
            destination_name: str,
        ) -> None:
            del destination_name
            nonlocal eng13_attempts, eng13_race_armed
            nonlocal eng13_initial_name, eng13_initial_identity
            nonlocal eng13_reused_name, eng13_reused_identity
            eng13_attempts += 1
            current = os.stat(
                recovery_name, dir_fd=directory_fd,
                follow_symlinks=False)
            if eng13_attempts == 1:
                eng13_initial_name = recovery_name
                eng13_initial_identity = (current.st_dev, current.st_ino)
                descriptor = os.open(
                    recovery_name,
                    os.O_RDWR | getattr(os, "O_CLOEXEC", 0)
                    | getattr(os, "O_NOFOLLOW", 0),
                    dir_fd=directory_fd,
                )
                try:
                    require(os.lseek(descriptor, 0, os.SEEK_SET) == 0,
                            "ENG13 stale recovery seek was inexact")
                    assemblies_module._write_all(
                        descriptor, eng13_bad_bytes)
                    os.fsync(descriptor)
                finally:
                    os.close(descriptor)
                eng13_race_armed = True
                raise eng13_fatal
            if eng13_attempts == 2:
                eng13_reused_name = recovery_name
                eng13_reused_identity = (current.st_dev, current.st_ino)
            else:
                require(recovery_name == eng13_reused_name
                        and (current.st_dev, current.st_ino)
                            == eng13_reused_identity,
                        "ENG13 did not reuse its exact owned recovery")
            raise AssemblyError(
                "injected ENG13 bounded recovery replacement failure")

        def replace_after_eng13_owned_observation(
            directory_fd: int,
            recovery_name: str,
            expected_identity: tuple[int, int],
        ) -> os.stat_result | None:
            nonlocal eng13_race_armed, eng13_race_injected
            observed = eng13_real_observe(
                directory_fd, recovery_name, expected_identity)
            if eng13_race_armed and not eng13_race_injected:
                require(observed is not None
                        and eng13_initial_name == recovery_name
                        and eng13_initial_identity == expected_identity
                        and (observed.st_dev, observed.st_ino)
                            == expected_identity,
                        "ENG13 observation did not accept the owned inode")
                os.replace(
                    eng13_replacement_source.name, recovery_name,
                    src_dir_fd=directory_fd, dst_dir_fd=directory_fd,
                )
                replaced = os.stat(
                    recovery_name, dir_fd=directory_fd,
                    follow_symlinks=False)
                require((replaced.st_dev, replaced.st_ino)
                        == eng13_replacement_identity,
                        "ENG13 replacement did not reach the observed path")
                eng13_race_armed = False
                eng13_race_injected = True
            return observed

        eng13_caught: BaseException | None = None
        try:
            with patch.object(
                    assemblies_module, "_close_rollback_snapshot",
                    side_effect=force_eng13_cached_path), \
                    patch.object(
                        assemblies_module, "_replace_verified_recovery",
                        side_effect=eng13_replacement_attempt), \
                    patch.object(
                        assemblies_module, "_observe_recovery_artifact",
                        side_effect=replace_after_eng13_owned_observation):
                assemblies_module._write_json(
                    eng13_output, {"version": "new-eng13"})
        except KeyboardInterrupt as fatal_error:
            eng13_caught = fatal_error
        except BaseException as wrong_error:
            raise Phase6VerificationError(
                "ENG13 cleanup-boundary race exposed the wrong exception: "
                f"{type(wrong_error).__name__}: {wrong_error}") from wrong_error
        else:
            raise Phase6VerificationError(
                "ENG13 cleanup-boundary race swallowed its fatal")

        require(eng13_caught is eng13_fatal
                and eng13_forced and eng13_race_injected
                and eng13_attempts
                    == assemblies_module.MAX_CACHED_RECOVERY_ATTEMPTS
                and eng13_initial_name is not None
                and eng13_reused_name is not None,
                "ENG13 cleanup-boundary race changed fatal or attempt state")
        eng13_untrusted_path = eng13_parent / eng13_initial_name
        eng13_exact_path = eng13_parent / eng13_reused_name
        eng13_internal = sorted(eng13_parent.glob(".p5-phase6-*"))
        require(eng13_untrusted_path.exists()
                and (eng13_untrusted_path.stat().st_dev,
                     eng13_untrusted_path.stat().st_ino)
                    == eng13_replacement_identity
                and stat.S_IMODE(eng13_untrusted_path.stat().st_mode)
                    == eng13_replacement_mode
                and eng13_untrusted_path.read_bytes()
                    == eng13_replacement_bytes
                and eng13_exact_path.exists()
                and (eng13_exact_path.stat().st_dev,
                     eng13_exact_path.stat().st_ino)
                    == eng13_reused_identity
                and stat.S_IMODE(eng13_exact_path.stat().st_mode)
                    == eng13_old_mode
                and eng13_exact_path.read_bytes() == eng13_old_bytes
                and set(eng13_internal)
                    == {eng13_untrusted_path, eng13_exact_path}
                and eng13_unrelated.read_bytes()
                    == b"ENG13 UNRELATED CONTROL",
                "ENG13 cleanup race lost untrusted or exact recovery state")
        eng13_notes = getattr(eng13_fatal, "__notes__", [])
        require(any(
            f"exact_owned_fallbacks=['{eng13_exact_path.name}']" in note
            and f"{eng13_untrusted_path.name}:untrusted:"
                f"dev={eng13_replacement_identity[0]}:"
                f"ino={eng13_replacement_identity[1]}:"
                f"mode={eng13_replacement_mode:#o}:"
                f"size={len(eng13_replacement_bytes)}" in note
            for note in eng13_notes
        ), "ENG13 terminal diagnostic did not classify retained names exactly")
        register_internal_artifact(
            eng13_untrusted_path, "untouched-untrusted-recovery",
            expected_identity=eng13_replacement_identity,
            expected_mode=eng13_replacement_mode,
            expected_bytes=eng13_replacement_bytes,
        )
        register_internal_artifact(
            eng13_exact_path, "exact-owned-recovery",
            expected_identity=eng13_reused_identity,
            expected_mode=eng13_old_mode,
            expected_bytes=eng13_old_bytes,
        )
        audit_internal_files(eng13_container)

        def run_no_safe_recovery_fixture(
            suffix: str, fatal_object: BaseException,
        ) -> None:
            container = root / f"no-safe-{suffix}-container"
            container.mkdir()
            parent = container / "parent"
            parent.mkdir()
            output = parent / "out.json"
            unrelated = parent / "unrelated.txt"
            unrelated.write_bytes(f"NO SAFE {suffix} UNRELATED".encode("ascii"))
            output.write_bytes(encoded(
                {"version": f"old-no-safe-{suffix}"}))
            output.chmod(0o640)
            old_bytes = output.read_bytes()
            forced = False
            attempts = 0
            real_snapshot_close = assemblies_module._close_rollback_snapshot

            def force_cached_path(descriptor: int) -> None:
                nonlocal forced
                require(not forced,
                        f"no-safe-{suffix} cached path ran more than once")
                real_snapshot_close(descriptor)
                forced = True
                raise AssemblyError(
                    "injected transaction failure after rollback-link removal")

            def replace_recovery_with_untrusted(
                directory_fd: int, recovery_name: str,
            ) -> None:
                source_name = f"untrusted-no-safe-{suffix}-{attempts}.bin"
                descriptor = os.open(
                    source_name,
                    os.O_RDWR | os.O_CREAT | os.O_EXCL
                    | getattr(os, "O_CLOEXEC", 0)
                    | getattr(os, "O_NOFOLLOW", 0),
                    0o604, dir_fd=directory_fd)
                try:
                    assemblies_module._write_all(
                        descriptor,
                        f"UNTRUSTED NO SAFE {suffix} {attempts}".encode("ascii"),
                    )
                    os.fsync(descriptor)
                finally:
                    os.close(descriptor)
                os.replace(
                    source_name, recovery_name,
                    src_dir_fd=directory_fd, dst_dir_fd=directory_fd,
                )

            def invalidate_every_recovery(
                directory_fd: int,
                recovery_name: str,
                destination_name: str,
            ) -> None:
                del destination_name
                nonlocal attempts
                attempts += 1
                replace_recovery_with_untrusted(
                    directory_fd, recovery_name)
                if attempts == 1:
                    raise fatal_object
                raise AssemblyError(
                    f"injected no-safe-{suffix} recovery rejection")

            observed_failure: BaseException | None = None
            try:
                with patch.object(
                        assemblies_module, "_close_rollback_snapshot",
                        side_effect=force_cached_path), \
                        patch.object(
                            assemblies_module, "_replace_verified_recovery",
                            side_effect=invalidate_every_recovery):
                    assemblies_module._write_json(
                        output, {"version": f"new-no-safe-{suffix}"})
            except assemblies_module._CachedRecoveryFailure as recovery_error:
                observed_failure = recovery_error
            except BaseException as wrong_error:
                raise Phase6VerificationError(
                    f"no-safe-{suffix} exposed the wrong exception: "
                    f"{type(wrong_error).__name__}: {wrong_error}") \
                    from wrong_error
            else:
                raise Phase6VerificationError(
                    f"no-safe-{suffix} recovery unexpectedly succeeded")

            require(observed_failure is not None
                    and observed_failure.__cause__ is fatal_object
                    and attempts
                        == assemblies_module.MAX_CACHED_RECOVERY_ATTEMPTS
                    and "without an exact durable old-byte destination"
                        in str(observed_failure)
                    and "untouched_untrusted_names=" in str(observed_failure)
                    and any(
                        "original publication transaction also failed" in note
                        for note in getattr(observed_failure, "__notes__", [])
                    )
                    and output.read_bytes() != old_bytes
                    and unrelated.read_bytes()
                        == f"NO SAFE {suffix} UNRELATED".encode("ascii"),
                    f"no-safe-{suffix} lost truthful fatal provenance")
            untrusted_recoveries = sorted(parent.glob(
                ".p5-phase6-*.restore"))
            expected_untrusted_payloads = {
                f"UNTRUSTED NO SAFE {suffix} {attempt}".encode("ascii")
                for attempt in range(
                    1, assemblies_module.MAX_CACHED_RECOVERY_ATTEMPTS + 1)
            }
            require(len(untrusted_recoveries)
                    == assemblies_module.MAX_CACHED_RECOVERY_ATTEMPTS
                    and {path.read_bytes() for path in untrusted_recoveries}
                        == expected_untrusted_payloads,
                    f"no-safe-{suffix} retained recovery set changed")
            for untrusted_recovery in untrusted_recoveries:
                untrusted_status = untrusted_recovery.stat()
                register_internal_artifact(
                    untrusted_recovery, "untouched-untrusted-recovery",
                    expected_identity=(untrusted_status.st_dev,
                                       untrusted_status.st_ino),
                    expected_mode=0o604,
                    expected_bytes=untrusted_recovery.read_bytes(),
                )
            audit_internal_files(container)

        run_no_safe_recovery_fixture(
            "keyboard", KeyboardInterrupt("precreated no-safe interrupt"))
        run_no_safe_recovery_fixture(
            "runtime", RuntimeError("precreated no-safe runtime"))

        existing_linearized_container = \
            root / "existing-linearization-container"
        existing_linearized_container.mkdir()
        existing_linearized_parent = existing_linearized_container / "parent"
        existing_linearized_parent.mkdir()
        existing_linearized_moved = \
            existing_linearized_container / "renamed-parent"
        existing_linearized_output = existing_linearized_parent / "out.json"
        (existing_linearized_parent / "old-unrelated.txt").write_bytes(
            b"OLD EXISTING LINEARIZATION ENTRY")
        assemblies_module._write_json(
            existing_linearized_output, {"version": "old-linearized"})
        existing_linearized_value = {"version": "new-linearized"}
        existing_final_half_injected = False

        def relocate_between_existing_parent_halves(
            directory_fd: int, boundary: str,
        ) -> os.stat_result:
            nonlocal existing_final_half_injected
            if boundary == "existing-final-race-detection":
                require(not existing_final_half_injected,
                        "existing final-half relocation ran more than once")
                existing_final_half_injected = True
                existing_linearized_parent.rename(existing_linearized_moved)
                existing_linearized_parent.mkdir()
                (existing_linearized_parent / "new-unrelated.txt").write_bytes(
                    b"NEW EXISTING LINEARIZATION ENTRY")
            return original_parent_fd_half(directory_fd, boundary)

        with patch.object(
                assemblies_module,
                "_opened_parent_status_for_reconciliation",
                side_effect=relocate_between_existing_parent_halves):
            assemblies_module._write_json(
                existing_linearized_output, existing_linearized_value)
        require(existing_final_half_injected
                and not existing_linearized_output.exists()
                and (existing_linearized_moved / "out.json").read_bytes()
                    == encoded(existing_linearized_value)
                and (existing_linearized_moved
                     / "old-unrelated.txt").read_bytes()
                    == b"OLD EXISTING LINEARIZATION ENTRY"
                and (existing_linearized_parent
                     / "new-unrelated.txt").read_bytes()
                    == b"NEW EXISTING LINEARIZATION ENTRY",
                "existing final-half relocation violated pinned-directory "
                "linearization postconditions")
        audit_internal_files(existing_linearized_container)

        oversized_previous = root / "oversized-previous.json"
        oversized_previous.write_bytes(b"X" * 17)
        with patch.object(assemblies_module, "MAX_PHASE6_JSON_BYTES", 16):
            reject_write(
                oversized_previous, {"x": 1},
                "oversized previous rollback snapshot",
            )
        require(oversized_previous.read_bytes() == b"X" * 17,
                "oversized previous artifact was changed during rejection")
        audit_internal_files(root)

        victim = root / "victim.txt"
        victim.write_bytes(b"DO NOT OVERWRITE")
        symlink = root / "destination-link.json"
        symlink.symlink_to(victim)
        reject_write(symlink, {"safe": True}, "symlink JSON destination")
        require(symlink.is_symlink()
                and victim.read_bytes() == b"DO NOT OVERWRITE",
                "atomic JSON writer followed a destination symlink")

        real_parent = root / "real-parent"
        real_parent.mkdir()
        linked_parent = root / "linked-parent"
        linked_parent.symlink_to(real_parent, target_is_directory=True)
        reject_write(linked_parent / "out.json", {"safe": True},
                     "symlinked JSON parent")
        require(list(real_parent.iterdir()) == [],
                "atomic JSON writer followed a symlinked parent")

        directory_target = root / "directory-target.json"
        directory_target.mkdir()
        reject_write(directory_target, {"safe": True},
                     "directory JSON destination")
        fifo_target = root / "fifo-target.json"
        os.mkfifo(fifo_target)
        reject_write(fifo_target, {"safe": True}, "FIFO JSON destination")
        require(directory_target.is_dir()
                and stat.S_ISFIFO(fifo_target.lstat().st_mode),
                "atomic JSON nonregular-target fixtures changed")

        swapped = root / "swapped.json"
        assemblies_module._write_json(swapped, {"old": "canonical"})
        old_bytes = swapped.read_bytes()
        swap_victim = root / "swap-victim.txt"
        swap_victim.write_bytes(b"VICTIM")
        original_identity_check = assemblies_module._require_destination_identity
        injected = False

        def swap_before_final_check(
            directory_fd: int, destination_name: str,
            expected: os.stat_result | None,
        ) -> os.stat_result | None:
            nonlocal injected
            if expected is not None and not injected:
                injected = True
                os.unlink(destination_name, dir_fd=directory_fd)
                os.link(
                    swap_victim.name, destination_name,
                    src_dir_fd=directory_fd, dst_dir_fd=directory_fd,
                    follow_symlinks=False,
                )
            return original_identity_check(
                directory_fd, destination_name, expected)

        with patch.object(assemblies_module, "_require_destination_identity",
                          side_effect=swap_before_final_check):
            reject_write(swapped, {"new": "candidate"},
                         "destination swap before final identity check")
        swapped_aliases = sorted(root.glob(
            f".p5-phase6-{swapped.name}-*.tmp"))
        require(injected and swapped.read_bytes() == b"VICTIM"
                and (swapped.stat().st_dev, swapped.stat().st_ino)
                    == (swap_victim.stat().st_dev, swap_victim.stat().st_ino)
                and swap_victim.read_bytes() == b"VICTIM",
                "destination-swap rejection changed the untrusted entry")
        require(len(swapped_aliases) >= 1
                and any(alias.read_bytes() == old_bytes
                        for alias in swapped_aliases),
                "destination-swap rejection lost its classified old alias")

        inside_replace = root / "inside-replace.json"
        assemblies_module._write_json(
            inside_replace, {"old": "inside-boundary"})
        inside_before = inside_replace.read_bytes()
        inside_victim = root / "inside-replace-victim.txt"
        inside_victim.write_bytes(b"INSIDE VICTIM")
        original_replace = assemblies_module.os.replace
        inside_injected = False

        def mutate_name_inside_replace(
            source: object, destination: object, *,
            src_dir_fd: int | None = None,
            dst_dir_fd: int | None = None,
        ) -> None:
            nonlocal inside_injected
            if (not inside_injected
                    and os.fspath(destination) == inside_replace.name
                    and os.fspath(source).endswith(".tmp")):
                require(dst_dir_fd is not None,
                        "inside-replace fixture lost its destination dirfd")
                inside_injected = True
                os.unlink(inside_replace.name, dir_fd=dst_dir_fd)
                os.symlink(
                    inside_victim.name, inside_replace.name,
                    dir_fd=dst_dir_fd,
                )
            original_replace(
                source, destination,
                src_dir_fd=src_dir_fd, dst_dir_fd=dst_dir_fd,
            )

        with patch.object(assemblies_module.os, "replace",
                          side_effect=mutate_name_inside_replace):
            reject_write(
                inside_replace, {"new": "must-be-rejected"},
                "destination-name update inside replacement boundary",
            )
        require(inside_injected and not inside_replace.is_symlink()
                and inside_replace.read_bytes() == inside_before
                and inside_victim.read_bytes() == b"INSIDE VICTIM",
                "inside-replacement event reconciliation lost update recovery")

        inside_regular = root / "inside-regular.json"
        assemblies_module._write_json(
            inside_regular, {"old": "regular-boundary"})
        inside_regular_before = inside_regular.read_bytes()
        regular_victim = root / "inside-regular-victim.txt"
        regular_victim.write_bytes(b"REGULAR VICTIM")
        regular_injected = False

        def mutate_regular_name_inside_replace(
            source: object, destination: object, *,
            src_dir_fd: int | None = None,
            dst_dir_fd: int | None = None,
        ) -> None:
            nonlocal regular_injected
            if (not regular_injected
                    and os.fspath(destination) == inside_regular.name
                    and os.fspath(source).endswith(".tmp")):
                require(dst_dir_fd is not None,
                        "inside-regular fixture lost its destination dirfd")
                regular_injected = True
                os.unlink(inside_regular.name, dir_fd=dst_dir_fd)
                os.link(
                    regular_victim.name, inside_regular.name,
                    src_dir_fd=dst_dir_fd, dst_dir_fd=dst_dir_fd,
                    follow_symlinks=False,
                )
            original_replace(
                source, destination,
                src_dir_fd=src_dir_fd, dst_dir_fd=dst_dir_fd,
            )

        with patch.object(assemblies_module.os, "replace",
                          side_effect=mutate_regular_name_inside_replace):
            reject_write(
                inside_regular, {"new": "must-be-rejected"},
                "regular destination update inside replacement boundary",
            )
        require(regular_injected
                and inside_regular.read_bytes() == inside_regular_before
                and regular_victim.read_bytes() == b"REGULAR VICTIM",
                "inside-replacement regular update was not rejected/recovered")

        inside_content = root / "inside-content.json"
        assemblies_module._write_json(
            inside_content, {"old": "same-inode-boundary"})
        intervening_content = b"INTERVENING SAME-INODE UPDATE"
        content_injected = False

        def mutate_content_inside_replace(
            source: object, destination: object, *,
            src_dir_fd: int | None = None,
            dst_dir_fd: int | None = None,
        ) -> None:
            nonlocal content_injected
            if (not content_injected
                    and os.fspath(destination) == inside_content.name
                    and os.fspath(source).endswith(".tmp")):
                require(dst_dir_fd is not None,
                        "inside-content fixture lost its destination dirfd")
                content_injected = True
                descriptor = os.open(
                    inside_content.name, os.O_WRONLY, dir_fd=dst_dir_fd)
                try:
                    os.write(descriptor, intervening_content)
                    os.ftruncate(descriptor, len(intervening_content))
                    os.fsync(descriptor)
                finally:
                    os.close(descriptor)
            original_replace(
                source, destination,
                src_dir_fd=src_dir_fd, dst_dir_fd=dst_dir_fd,
            )

        with patch.object(assemblies_module.os, "replace",
                          side_effect=mutate_content_inside_replace):
            reject_write(
                inside_content, {"new": "must-also-be-rejected"},
                "destination-content update inside replacement boundary",
            )
        require(content_injected
                and inside_content.read_bytes() == intervening_content,
                "inside-replacement content update was not rejected/preserved")

        watch_unavailable = root / "watch-unavailable.json"
        assemblies_module._write_json(
            watch_unavailable, {"old": "preserve"})
        watch_unavailable_before = watch_unavailable.read_bytes()
        with patch.object(
                assemblies_module, "_open_install_watch",
                side_effect=AssemblyError("injected unavailable watch")):
            reject_write(
                watch_unavailable, {"new": "blocked"},
                "unavailable atomic replacement event watch",
            )
        require(watch_unavailable.read_bytes() == watch_unavailable_before,
                "unavailable event watch changed the previous artifact")

        fresh_watch_unavailable = root / "fresh-watch-unavailable.json"
        with patch.object(
                assemblies_module, "_open_install_watch",
                side_effect=AssemblyError("injected unavailable watch")):
            reject_write(
                fresh_watch_unavailable, {"new": "blocked"},
                "unavailable fresh-publication event watch",
            )
        require(not fresh_watch_unavailable.exists(),
                "unavailable fresh event watch installed an output")
        audit_internal_files(root)

        deletion_free_fresh = root / "deletion-free-fresh.json"
        deletion_free_unlink_calls = 0

        def reject_writer_unlink(
            name: object, *, dir_fd: int | None = None,
        ) -> None:
            del name, dir_fd
            nonlocal deletion_free_unlink_calls
            deletion_free_unlink_calls += 1
            raise Phase6VerificationError(
                "atomic JSON writer attempted forbidden pathname deletion")

        with patch.object(assemblies_module.os, "unlink",
                          side_effect=reject_writer_unlink):
            assemblies_module._write_json(
                deletion_free_fresh, {"state": "fresh"})
            assemblies_module._write_json(
                deletion_free_fresh, {"state": "existing"})
        deletion_free_aliases = sorted(root.glob(
            f".p5-phase6-{deletion_free_fresh.name}-*.tmp"))
        require(deletion_free_unlink_calls == 0
                and deletion_free_fresh.read_bytes()
                    == encoded({"state": "existing"})
                and len(deletion_free_aliases) == 1
                and deletion_free_aliases[0].read_bytes()
                    == encoded({"state": "fresh"})
                and list(root.glob(".p5-phase6-*.bak")) == [],
                "deletion-free fresh/existing state machine changed")
        audit_internal_files(root)

        short_path = root / "short-write.json"
        original_write = assemblies_module.os.write

        def short_write(descriptor: int, payload: object) -> int:
            return original_write(descriptor, payload[:7])

        with patch.object(assemblies_module.os, "write",
                          side_effect=short_write):
            assemblies_module._write_json(
                short_path, {"payload": "abcdefghijklmnopqrstuvwxyz"})
        require(short_path.read_bytes()
                == encoded({"payload": "abcdefghijklmnopqrstuvwxyz"}),
                "atomic JSON writer did not complete repeated short writes")

        failed = root / "failed-write.json"
        assemblies_module._write_json(failed, {"old": "preserve"})
        failed_before = failed.read_bytes()
        write_calls = 0

        def partial_then_fail(descriptor: int, payload: object) -> int:
            nonlocal write_calls
            write_calls += 1
            if write_calls == 1:
                return original_write(descriptor, payload[:5])
            raise OSError("injected write failure")

        with patch.object(assemblies_module.os, "write",
                          side_effect=partial_then_fail):
            reject_write(failed, {"new": "partial"},
                         "partial atomic JSON write failure")
        require(failed.read_bytes() == failed_before,
                "partial write changed the previous canonical artifact")

        zero_progress = root / "zero-progress.json"
        assemblies_module._write_json(zero_progress, {"old": "preserve"})
        zero_before = zero_progress.read_bytes()
        with patch.object(assemblies_module.os, "write", return_value=0):
            reject_write(zero_progress, {"new": "blocked"},
                         "zero-progress atomic JSON write")
        require(zero_progress.read_bytes() == zero_before,
                "zero-progress write changed the previous artifact")

        interrupted = root / "interrupted.json"
        assemblies_module._write_json(interrupted, {"old": "preserve"})
        interrupted_before = interrupted.read_bytes()
        try:
            with patch.object(assemblies_module.os, "replace",
                              side_effect=KeyboardInterrupt("injected")):
                assemblies_module._write_json(interrupted, {"new": "blocked"})
        except KeyboardInterrupt:
            pass
        else:
            raise Phase6VerificationError(
                "atomic JSON interruption was unexpectedly accepted")
        require(interrupted.read_bytes() == interrupted_before,
                "interruption changed the previous canonical artifact")

        original_fsync = assemblies_module.os.fsync
        fresh_fsync = root / "fresh-fsync-failure.json"
        fresh_directory_failures = 0

        def fail_fresh_directory_fsync(descriptor: int) -> None:
            nonlocal fresh_directory_failures
            if (stat.S_ISDIR(os.fstat(descriptor).st_mode)
                    and fresh_directory_failures == 0):
                fresh_directory_failures += 1
                raise OSError("injected fresh directory fsync failure")
            original_fsync(descriptor)

        with patch.object(assemblies_module.os, "fsync",
                          side_effect=fail_fresh_directory_fsync):
            reject_write(fresh_fsync, {"new": "blocked"},
                         "fresh destination directory fsync failure")
        fresh_fsync_aliases = sorted(root.glob(
            f".p5-phase6-{fresh_fsync.name}-*.tmp"))
        require(fresh_directory_failures == 1
                and fresh_fsync.read_bytes() == encoded({"new": "blocked"})
                and len(fresh_fsync_aliases) == 1
                and (fresh_fsync_aliases[0].stat().st_dev,
                     fresh_fsync_aliases[0].stat().st_ino)
                    == (fresh_fsync.stat().st_dev, fresh_fsync.stat().st_ino)
                and fresh_fsync_aliases[0].read_bytes()
                    == fresh_fsync.read_bytes(),
                "fresh fsync failure did not retain its exact hardlink state")

        replaced_fsync = root / "replace-fsync-failure.json"
        assemblies_module._write_json(replaced_fsync, {"old": "preserve"})
        replaced_before = replaced_fsync.read_bytes()
        replaced_directory_fsyncs = 0

        def fail_first_replace_directory_fsync(descriptor: int) -> None:
            nonlocal replaced_directory_fsyncs
            if stat.S_ISDIR(os.fstat(descriptor).st_mode):
                replaced_directory_fsyncs += 1
                if replaced_directory_fsyncs == 1:
                    raise OSError("injected replacement directory fsync failure")
            original_fsync(descriptor)

        with patch.object(assemblies_module.os, "fsync",
                          side_effect=fail_first_replace_directory_fsync):
            reject_write(replaced_fsync, {"new": "blocked"},
                         "existing destination directory fsync failure")
        require(replaced_directory_fsyncs == 6
                and replaced_fsync.read_bytes() == replaced_before,
                "replacement fsync failure did not durably roll back")

        report_copy = root / "report-copy.json"
        coverage_copy = root / "coverage-copy.json"
        assemblies_module._write_json(report_copy, report)
        assemblies_module._write_json(coverage_copy, coverage)
        require(report_copy.read_bytes() == DEFAULT_REPORT.read_bytes()
                and coverage_copy.read_bytes() == DEFAULT_COVERAGE.read_bytes(),
                "atomic writer did not reproduce frozen JSON byte-for-byte")
        audit_internal_files(root)
        surviving_internal_paths = set(root.rglob(".p5-phase6-*"))
        audited_survivors = {
            path for path in audited_internal_paths if path.exists()
        }
        surviving_roles = {
            audited_internal_paths[path][0]
            for path in surviving_internal_paths
        }
        require(surviving_internal_paths == audited_survivors
                and surviving_roles == {
                    "published-writer-alias",
                    "exclusive-unpublished-writer-candidate",
                    "provisional-observed-unverified-temporary",
                    "provisional-uninspectable-temporary",
                    "exact-owned-recovery",
                    "untouched-untrusted-recovery",
                    "provisional-observed-unverified-recovery",
                    "provisional-uninspectable-recovery",
                },
                "atomic JSON final retained-artifact audit is incomplete")
        for retained_path in sorted(surviving_internal_paths):
            register_internal_artifact(
                retained_path,
                audited_internal_paths[retained_path][0],
            )


def main() -> None:
    expected = build_report()
    report_value, report_digest = load_json_with_sha256(DEFAULT_REPORT)
    coverage_value, coverage_digest = load_json_with_sha256(DEFAULT_COVERAGE)
    frozen = require_exact(report_value, expected, "frozen Phase-6 report")
    frozen_coverage = require_exact(
        coverage_value, expected["coverage"], "frozen Phase-6 coverage")
    require(report_digest == REPORT_SHA256
            and coverage_digest == COVERAGE_SHA256,
            "Phase-6 frozen report/coverage hash changed")
    _verify_core_report(frozen)
    _verify_coverage(frozen_coverage, frozen)
    _verify_plan_provenance()

    _certificate_mutations()
    print("phase6 GF2 exhaustion certificate mutations [ok]")
    _structured_mutations(frozen)
    print("phase6 action, tangent, and K33 mutations [ok]")
    print("phase6 Q and finite attempt mutations [ok]")
    print("phase6 N3 source-gate and degeneration coverage [ok]")
    _coverage_and_lifecycle_mutations(frozen)
    print("phase6 exact taxonomy ledger and lifecycle mutations [ok]")
    _hostile_json_and_files()
    print("phase6 hostile JSON/files/schema mutations [ok]")
    _atomic_writer_mutations(frozen, frozen_coverage)
    print("phase6 atomic JSON writer/failure mutations [ok]")
    print("P5 PHASE 6 CHECKS PASS")


if __name__ == "__main__":
    main()
