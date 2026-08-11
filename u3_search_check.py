#!/usr/bin/env python3
"""Focused deterministic checks for the bounded Plan-6 U3 search surface."""

from __future__ import annotations

from gadget_universe import build_universe
from plan6_fixtures import u2_leader_indices
from u3_branch import q_goal_zero_strata, scalar_inventory, tight_q_goal_zero_branch
from u3_completion import bounded_q_goal_zero_search, decode_residual
from u3_results import build_search_result, gate_candidate
from u3_search import candidate_summary, dictionary


class U3SearchCheckError(RuntimeError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise U3SearchCheckError(message)


# This is naive-27 toggled by one independently verified embedded U2 null
# move.  It is a coefficientwise valid all-flexible dirty GF(2) word
# (q_goal=1), now used as the positive flexible-lift regression; it is not a
# low-weight discovery.
DIRTY_EXPORT_FIXTURE = (
    0, 9, 11, 18, 46, 92, 2160, 2206, 2252, 4320, 4366, 4412,
    6078, 6124, 6170, 8238, 8284, 8330, 10398, 10444, 10490,
    12156, 12202, 12248, 14316, 14362, 14408, 16476, 16522, 16568,
)
# Naive-27 toggled by embedded U2 atom 32.  Unlike the fixture above, this
# word contains a 122 term, so the flexible theorem must not consume it.  It
# remains the positive GF(2), genuinely nonlinear export/unknown control.
NONLINEAR_DIRTY_EXPORT_FIXTURE = (
    0, 9, 46, 54, 92, 414, 2160, 2206, 2252, 4320, 4366, 4412,
    6078, 6124, 6170, 8238, 8284, 8330, 10398, 10444, 10490,
    12156, 12202, 12248, 14316, 14362, 14408, 16476, 16522, 16568,
)
FULL_DOMAIN_WORK_BOUND = 100_000


def run_checks() -> dict[str, object]:
    rows = q_goal_zero_strata(23, "clean-complete")
    require(
        tuple((row.z, row.u, row.s, row.q_goal) for row in rows)
        == tuple((z, 19 - 2 * z, z + 4, 0) for z in range(10)),
        "weight-23 q_goal=0 strata changed",
    )
    inventory = scalar_inventory(23)
    require(len(inventory) == 55 and max(row.q_goal for row in inventory) == 9,
            "weight-23 scalar inventory changed")

    cursor = None
    resumed_hits = []
    intervals = 0
    while True:
        interval = decode_residual(
            (10, 20, 30), (1, 2, 3), 3, 2, 2, cursor=cursor,
        )
        intervals += 1
        resumed_hits.extend(interval.hits)
        if interval.completed:
            break
        require(interval.end_cursor is not None,
                "hash decoder stopped without its exact resume cursor")
        cursor = interval.end_cursor
    require(tuple(resumed_hits) == ((10, 20),) and intervals == 3,
            "hash decoder split/resume frontier changed")
    require(not interval.completed_full_pool
            and interval.to_data()["completed_remaining_suffix_from_start_cursor"]
            is True
            and interval.to_data()["completed_atomic_shard"] is False,
            "a resumed decoder suffix was promoted to full-pool completion")
    unsplit_interval = decode_residual(
        (10, 20, 30), (1, 2, 3), 3, 2, 100,
    )
    require(unsplit_interval.completed_full_pool
            and unsplit_interval.hits == tuple(resumed_hits)
            and unsplit_interval.pool_sha256 == unsplit_interval.candidate_sha256
            and unsplit_interval.total_subsets == 3
            and (unsplit_interval.interval_start, unsplit_interval.interval_stop)
            == (0, 3),
            "hash decoder compatibility aliases or unsplit control changed")

    _, u2_masks, u2_goal, *_ = build_universe(2, cap=2)
    u2_seed = 666
    u2_leader = next(row for row in u2_leader_indices() if u2_seed in row)
    u2_ports = u2_masks[u2_seed] & ~u2_goal
    u2_seed_goals = u2_masks[u2_seed] & u2_goal
    u2_pool = tuple(
        index for index, mask in enumerate(u2_masks)
        if (mask & u2_goal).bit_count() == 1
        and not (mask & u2_seed_goals)
        and mask & u2_ports
    )
    require(len(u2_pool) == 42, "U2 port control no longer has 42 columns")
    u2_decode = decode_residual(
        u2_pool, tuple(u2_masks[index] for index in u2_pool),
        u2_goal ^ u2_masks[u2_seed], 6, 1_000_000,
    )
    require(u2_decode.completed_full_pool
            and u2_decode.hits
            == (tuple(index for index in u2_leader if index != u2_seed),),
            "dimension-independent hash/MITM missed the U2 port control")

    _, _, _, naive = dictionary()
    naive_domain = tuple(sorted(naive))
    naive_spec = tight_q_goal_zero_branch(
        weight=27, z=0, mode="clean-complete"
    )
    prefix = bounded_q_goal_zero_search(
        naive_spec, candidate_indices=naive_domain, max_nodes=10, max_hits=1,
    )
    require(not prefix.completed and prefix.end_cursor is not None
            and prefix.nodes_visited == 10 and not prefix.hits,
            "restricted naive DFS prefix/frontier changed")
    suffix = bounded_q_goal_zero_search(
        naive_spec, candidate_indices=naive_domain, max_nodes=20, max_hits=1,
        cursor=prefix.end_cursor,
    )
    require(suffix.completed and suffix.hits == (naive_domain,)
            and suffix.nodes_visited == 17,
            "restricted naive DFS resume changed")
    naive_record = build_search_result(suffix)
    require(naive_record.gates[0].record["realization_gate"]["status"]
            == "verified_clean_unit_realization",
            "naive clean realization gate changed")
    require(naive_record.gates[0].record["gf2_verification"]
            ["typed_Brent_coordinates_verified"] == 729,
            "naive independent GF(2) verification count changed")
    naive_record_data = naive_record.to_data()
    require(
        naive_record_data["claims"]["completed_remaining_suffix_from_start_cursor"]
        is True
        and naive_record_data["claims"]["completed_declared_branch_and_domain"]
        is False
        and naive_record_data["claims"]["branch_exclusion"] is False,
        "resumed suffix was incorrectly promoted to whole-branch coverage",
    )

    dirty_summary = candidate_summary(DIRTY_EXPORT_FIXTURE)
    require(dirty_summary["target_equal"] is True
            and dirty_summary["q_goal"] == dirty_summary["q"] == 1,
            "dirty export fixture no longer presents Phi_3")
    dirty = gate_candidate(DIRTY_EXPORT_FIXTURE)
    dirty_gate = dirty.record["realization_gate"]
    require(dirty.record["incidence"]["clean"] is False
            and dirty_gate["status"] == "verified_dirty_flexible_realization"
            and dirty_gate["fixed_support_rational_liftable"] is True
            and dirty_gate["exact_rational_Brent_coordinates_verified"] == 729
            and dirty.exact_realization is not None,
            "all-flexible dirty support did not receive its exact lift")

    nonlinear_summary = candidate_summary(NONLINEAR_DIRTY_EXPORT_FIXTURE)
    nonlinear = gate_candidate(NONLINEAR_DIRTY_EXPORT_FIXTURE)
    nonlinear_gate = nonlinear.record["realization_gate"]
    require(nonlinear_summary["target_equal"] is True
            and nonlinear_summary["profile_histogram"][3] == 1
            and nonlinear.record["incidence"]["clean"] is False
            and nonlinear_gate["status"] == "export_only"
            and nonlinear_gate["rational_liftability"] == "unknown"
            and nonlinear.exact_realization is None,
            "genuinely nonlinear dirty fixture escaped its export/unknown gate")

    bounded = bounded_q_goal_zero_search(
        tight_q_goal_zero_branch(weight=23, z=0, mode="clean-complete"),
        max_nodes=FULL_DOMAIN_WORK_BOUND,
        max_hits=1,
    )
    bounded_record = build_search_result(bounded).to_data()
    require(not bounded.completed
            and bounded.nodes_visited == FULL_DOMAIN_WORK_BOUND
            and bounded.end_cursor is not None,
            "full-domain bounded prefix lost its exact frontier")
    require(bounded_record["claims"]["bounded_negative_experiment"] is True
            and bounded_record["claims"]["branch_exclusion"] is False
            and bounded_record["claims"]["weight_exclusion_in_cap_two_chart"] is False
            and bounded_record["claims"]["unrestricted_rational_rank_lower_bound"] is False,
            "bounded negative prefix overclaimed its coverage")
    domain_bindings = bounded_record["candidate_domain"]
    require(
        all(type(domain_bindings[field]) is str
            and len(domain_bindings[field]) == 64
            for field in ("candidate_domain_sha256", "dictionary_sha256",
                          "branch_compiler_sha256"))
        and domain_bindings["closure_oracle_used"] is False,
        "bounded result omitted a dictionary/compiler/domain binding",
    )

    return {
        "weight23_q_goal_zero_strata": len(rows),
        "weight23_scalar_inventory_rows": len(inventory),
        "residual_decoder_u2_42_column_control": "unique_completion_recovered",
        "naive27_restricted_branch_completed": True,
        "naive27_clean_unit_realization": True,
        "dirty_export_fixture_weight": len(DIRTY_EXPORT_FIXTURE),
        "dirty_lane": "verified_flexible_realization",
        "nonlinear_dirty_fixture_weight": len(NONLINEAR_DIRTY_EXPORT_FIXTURE),
        "nonlinear_dirty_lane": "export_only_unknown",
        "weight23_z0_full_domain_nodes_visited": bounded.nodes_visited,
        "weight23_z0_residual_bound_prunes": dict(
            bounded.pruning_counts
        )["residual_hamming_lower_bound"],
        "weight23_z0_frontier_depth": len(bounded.end_cursor.path),
        "weight23_z0_hits": len(bounded.hits),
        "weight23_z0_frontier_recorded": bounded.end_cursor is not None,
        "global_exclusion_claimed": False,
    }


def main() -> None:
    report = run_checks()
    print("U3 bounded search/gate: PASS")
    for key, value in report.items():
        print(f"  {key}: {value}")


if __name__ == "__main__":
    main()
