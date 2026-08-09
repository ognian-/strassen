#!/usr/bin/env python3
"""Offline, source-honest Phase-6 cross-corpus coverage ledger.

The manifest is reproducible; the four coefficient payloads are intentionally
not redistributed because permission was not found.  Consequently this module
never promotes a prior external-cache observation to an offline theorem.
"""

from __future__ import annotations

from itertools import combinations
import json

from n3_corpus import CANONICAL_ENTRY_ORDER, load_n3_manifest
from n3_sparse_tangent import (
    DEFAULT_CERTIFICATE_PRIMES, MAX_N3_DEPENDENCY_BIT_LENGTH,
    MAX_N3_DEPENDENCY_NNZ, MAX_N3_DEPENDENCY_VECTORS,
    MAX_N3_ECHELON_NNZ, MAX_N3_JACOBIAN_NNZ, MAX_N3_ROW_UPDATES,
    MAX_N3_SCALAR_BIT_LENGTH, MAX_N3_SCALAR_UPDATES,
)


N3_SLOT_COUNT = 23
FACTOR_SUBSET_SIZES = (0, 1, 2, 3)
FACTOR_SUBSET_COUNTS = (1, 23, 253, 1771)
SIMULTANEOUS_FACTOR_SUBSET_COUNT = 2_048
FACTOR_RANK_QUERY_COUNT = 6_147
PROJECTIVE_SCALAR_COUNT = 621
COORDINATE_PAIR_DOMAIN = ((0, 1), (0, 2), (1, 2))
COORDINATE_RESTRICTION_COUNT = 27
FACTOR_MINOR_RECORD_COUNT = 1_656
SEVEN_SLOT_SUBSET_COUNT = 245_157
RESTRICTED_DIRECT_SUMMAND_CANDIDATE_COUNT = 6_619_239


class CrossCorpusError(ValueError):
    """The pinned N3 cross-corpus frontier is inconsistent."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise CrossCorpusError(message)


def _predicate_preregistration() -> dict[str, object]:
    """Return the exact finite source-bound predicate domain for one scheme.

    These are executable domains, not descriptions of observations.  Every
    executed count is zero because the source gate precedes all coefficient
    predicates.
    """

    require(sum(FACTOR_SUBSET_COUNTS) == SIMULTANEOUS_FACTOR_SUBSET_COUNT,
            "bounded factor subset accounting changed")
    require(3 * SIMULTANEOUS_FACTOR_SUBSET_COUNT + 3
            == FACTOR_RANK_QUERY_COUNT,
            "bounded factor rank query accounting changed")
    require(len(COORDINATE_PAIR_DOMAIN) ** 3 == COORDINATE_RESTRICTION_COUNT,
            "coordinate restriction accounting changed")
    require(3 * (N3_SLOT_COUNT + N3_SLOT_COUNT
                 + N3_SLOT_COUNT * (N3_SLOT_COUNT - 1))
            == FACTOR_MINOR_RECORD_COUNT,
            "factor minor accounting changed")
    require(SEVEN_SLOT_SUBSET_COUNT == 245_157
            and COORDINATE_RESTRICTION_COUNT * SEVEN_SLOT_SUBSET_COUNT
            == RESTRICTED_DIRECT_SUMMAND_CANDIDATE_COUNT,
            "restricted direct-summand accounting changed")
    return {
        "source_gate": {
            "required_input": "checksum-bound 23-slot integral coefficient payload",
            "required_parent_check": "all 729 integral Brent equations",
            "input_available": False,
            "parent_checks_executed": 0,
        },
        "bounded_simultaneous_factor_rank_profile": {
            "slot_ground_size": N3_SLOT_COUNT,
            "subset_sizes": list(FACTOR_SUBSET_SIZES),
            "subset_count_by_size": list(FACTOR_SUBSET_COUNTS),
            "simultaneous_subset_records_declared": SIMULTANEOUS_FACTOR_SUBSET_COUNT,
            "simultaneous_subset_records_executed": 0,
            "factor_colors_per_subset": 3,
            "subset_factor_rank_queries_declared": 6_144,
            "full_ground_factor_rank_queries_declared": 3,
            "factor_rank_queries_declared_total": FACTOR_RANK_QUERY_COUNT,
            "factor_rank_queries_executed": 0,
            "unexplored_simultaneous_subset_records": SIMULTANEOUS_FACTOR_SUBSET_COUNT,
            "unexplored_factor_rank_queries": FACTOR_RANK_QUERY_COUNT,
        },
        "projective_chart_fingerprint": {
            "domain": "23 ordered slots x 3 ordered factors x 9 declared coordinates",
            "pivot_choices_declared": 69,
            "normalized_projective_scalars_declared": PROJECTIVE_SCALAR_COUNT,
            "normalized_projective_scalars_executed": 0,
            "unexplored_normalized_projective_scalars": PROJECTIVE_SCALAR_COUNT,
        },
        "coordinate_222_restriction_predicate": {
            "row_index_pair_domain": [list(pair) for pair in COORDINATE_PAIR_DOMAIN],
            "middle_index_pair_domain": [list(pair) for pair in COORDINATE_PAIR_DOMAIN],
            "column_index_pair_domain": [list(pair) for pair in COORDINATE_PAIR_DOMAIN],
            "cartesian_restriction_records_declared": COORDINATE_RESTRICTION_COUNT,
            "restriction_records_executed": 0,
            "seven_slot_hits_executed": 0,
            "unexplored_restriction_records": COORDINATE_RESTRICTION_COUNT,
            "predicate": (
                "restrict the verified integral presentation to each typed "
                "<2,2,2> coordinate subformat, remove zero slots, verify the "
                "64 Brent coefficients, and record whether exactly seven slots remain"
            ),
        },
        "bounded_factor_matroid_minor_profile": {
            "factor_colors": ["U", "V", "W"],
            "slot_ground_size": N3_SLOT_COUNT,
            "minor_families": [
                {"kind": "single_deletion", "records_per_factor": 23},
                {"kind": "single_contraction", "records_per_factor": 23},
                {
                    "kind": "ordered_distinct_deletion_then_contraction",
                    "records_per_factor": 506,
                },
            ],
            "minor_full_ground_rank_records_declared": FACTOR_MINOR_RECORD_COUNT,
            "minor_full_ground_rank_records_executed": 0,
            "unexplored_minor_full_ground_rank_records": FACTOR_MINOR_RECORD_COUNT,
            "deduplication": "none; every factor color and ordered minor operation is retained",
        },
        "restricted_seven_slot_direct_summand_and_theta": {
            "coordinate_restriction_records": COORDINATE_RESTRICTION_COUNT,
            "original_slot_subset_size": 7,
            "seven_slot_subsets_per_restriction": SEVEN_SLOT_SUBSET_COUNT,
            "candidate_pairs_declared": RESTRICTED_DIRECT_SUMMAND_CANDIDATE_COUNT,
            "candidate_pairs_executed": 0,
            "unexplored_candidate_pairs": RESTRICTED_DIRECT_SUMMAND_CANDIDATE_COUNT,
            "coefficientwise_sum_predicates_per_candidate": 2,
            "coefficientwise_sum_predicates_declared": 13_238_478,
            "coefficient_comparisons_per_sum_predicate": 64,
            "coefficient_comparisons_declared": 847_262_592,
            "predicate": (
                "for each typed coordinate restriction and each 7-subset of the "
                "original 23 slots, require the selected restricted sum to equal "
                "<2,2,2> and the restricted complement to equal zero"
            ),
            "hit_postcheck": (
                "on every hit, rerun the 64 Brent equations and all three complete "
                "128-subset generalized-theta factor tables"
            ),
            "maximum_hit_Brent_coefficient_comparisons": 423_631_296,
            "maximum_hit_theta_factor_rank_queries": 2_541_787_776,
            "hits_executed": 0,
        },
        "GF2_collision_sieve": {
            "reductions_declared": 1,
            "reductions_executed": 0,
            "unexplored_reductions": 1,
            "requires_verified_integral_parent": True,
            "output": (
                "bounded factor-rank profiles, three full ranks, and exact quiver "
                "signature modulo 2, hashed after quotienting legal factor order"
            ),
            "counts_as_rational_evidence": False,
        },
        "exact_Q_tangent": {
            "certificates_declared": 1,
            "certificates_executed": 0,
            "unexplored_certificates": 1,
            "starts_only_after_source_and_integral_parent_gate": True,
        },
    }


def build_report() -> dict[str, object]:
    manifest = load_n3_manifest()
    entries = manifest.entries
    require(tuple(entry.entry_id for entry in entries) == CANONICAL_ENTRY_ORDER,
            "pinned N3 entry order changed")
    sources = []
    branch_ids = {
        "courtois-bard-hulme": "CBH", "laderman": "LADERMAN",
        "oh-kim-moon": "OH-KIM-MOON", "smirnov": "SMIRNOV",
    }
    for entry in entries:
        require(entry.local_fixture is None
                and entry.license_status == "unknown"
                and entry.redistribution_permission == "not_found",
                "an N3 source unexpectedly changed redistribution status")
        sources.append({
            "id": entry.entry_id,
            "taxonomy_branch_id": branch_ids[entry.entry_id],
            "source_sha256": entry.sha256,
            "source_bytes": entry.content_length,
            "source_ring": entry.source_ring,
            "term_count": entry.term_count,
            "repository_coefficient_fixture": None,
            "offline_source_available": False,
            "source_gate_terminal": "unavailable_at_source_gate",
            "preregistered_source_bound_predicates": _predicate_preregistration(),
        })
    pairs = []
    pair_ids = {
        frozenset(("courtois-bard-hulme", "laderman")): "LADERMAN-CBH",
        frozenset(("laderman", "oh-kim-moon")): "LADERMAN-OHM",
        frozenset(("laderman", "smirnov")): "LADERMAN-SMIRNOV",
        frozenset(("courtois-bard-hulme", "oh-kim-moon")): "CBH-OHM",
        frozenset(("courtois-bard-hulme", "smirnov")): "CBH-SMIRNOV",
        frozenset(("oh-kim-moon", "smirnov")): "OHM-SMIRNOV",
    }
    for left, right in combinations(sources, 2):
        pair_branch = pair_ids[frozenset((left["id"], right["id"]))]
        pairs.append({
            "pair": [left["id"], right["id"]],
            "left_source_sha256": left["source_sha256"],
            "right_source_sha256": right["source_sha256"],
            "taxonomy_source_branches": [left["taxonomy_branch_id"], right["taxonomy_branch_id"]],
            "canonical_pair_branch": pair_branch,
            "terminal": "EXP_INCONCLUSIVE",
            "cap": "closed four-entry manifest; zero redistributable coefficient payloads",
            "unexplored_frontier": (
                "exact Q factor-rank profiles, rational equivalence witnesses, and "
                "independently checkable pairwise separation certificates require both "
                "pinned coefficient payloads"
            ),
            "GF2_collision_used_as_Q_evidence": False,
        })
    require(len(pairs) == 6, "four-scheme pair universe is not six")
    return {
        "schema": "P5-N3-CROSS-CORPUS-V1",
        "corpus_id": manifest.corpus_id,
        "manifest_verified_offline": True,
        "network_accessed": False,
        "sources": sources,
        "pair_count": len(pairs),
        "pairs": pairs,
        "general_lifting": {
            "terminal": "EXP_INCONCLUSIVE",
            "checked_manifest_claim": "each listed parent is declared integral in the manifest",
            "not_checked_offline": (
                "the coefficient payloads and their 729 Brent equations are unavailable; "
                "manifest strings are not a proof of integral parenthood"
            ),
        },
        "pinned_four_rank23_landscape": {
            "terminal": "EXP_INCONCLUSIVE",
            "schemes_declared": 4,
            "schemes_with_offline_coefficients": 0,
        },
        "rational_pairwise_relations": {
            "terminal": "EXP_INCONCLUSIVE",
            "pairs_declared": 6,
            "pairs_decided_offline": 0,
        },
        "remaining_exact_Q_tangents": {
            "terminal": "EXP_INCONCLUSIVE",
            "schemes_declared": 4,
            "exact_Q_tangent_certificates_recomputed_offline": 0,
            "preregistered_sparse_resource_cap": {
                "jacobian_nnz": MAX_N3_JACOBIAN_NNZ,
                "echelon_nnz": MAX_N3_ECHELON_NNZ,
                "row_updates": MAX_N3_ROW_UPDATES,
                "scalar_updates": MAX_N3_SCALAR_UPDATES,
                "scalar_bit_length": MAX_N3_SCALAR_BIT_LENGTH,
                "dependency_vectors": MAX_N3_DEPENDENCY_VECTORS,
                "dependency_nnz": MAX_N3_DEPENDENCY_NNZ,
                "dependency_bit_length": MAX_N3_DEPENDENCY_BIT_LENGTH,
                "certificate_primes": list(DEFAULT_CERTIFICATE_PRIMES),
            },
            "unexplored_frontier": (
                "three modular upper witnesses and the prior external Laderman run cannot "
                "be reproduced without source coefficients"
            ),
        },
        "external_observation_promotion_forbidden": True,
    }


if __name__ == "__main__":
    print(json.dumps(build_report(), sort_keys=True, indent=2))
