#!/usr/bin/env python3
"""Bounded, mutation-aware N3 degeneration frontier without hidden corpus I/O."""

from __future__ import annotations

import json

from n3_corpus import CANONICAL_ENTRY_ORDER, load_n3_manifest


class DegenerationProbeError(ValueError):
    """The bounded N3 degeneration coverage statement is inconsistent."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise DegenerationProbeError(message)


def build_report() -> dict[str, object]:
    manifest = load_n3_manifest()
    require(tuple(entry.entry_id for entry in manifest.entries) == CANONICAL_ENTRY_ORDER,
            "pinned N3 degeneration source order changed")
    shapes = (
        {
            "id": "diagonal_valuation_profile",
            "action_form": "choose one of 3 factor maps and one of 9 diagonal entries; replace that identity entry by t^e",
            "parameter_domain": {"factor": 3, "diagonal_coordinate": 9, "e": [-1, 1], "leading_order": [-1, 0, 1]},
            "branch_count": 3 * 9 * 2 * 3,
        },
        {
            "id": "single_shear_plus_diagonal",
            "action_form": "I + c*t^e*E_ij in one of 3 factor maps, i!=j; all other maps identity",
            "parameter_domain": {"factor": 3, "ordered_i_ne_j": 72, "c": [-1, 1], "e": [-1, 1], "leading_order": [-1, 0, 1]},
            "branch_count": 3 * 72 * 2 * 2 * 3,
        },
        {
            "id": "two_factor_balanced_diagonal",
            "action_form": "choose 2 of 3 factor maps and one diagonal coordinate in each; use t^e and t^-e",
            "parameter_domain": {"factor_pair": 3, "first_coordinate": 9, "second_coordinate": 9, "e": [-1, 1], "leading_order": [-1, 0, 1]},
            "branch_count": 3 * 9 * 9 * 2 * 3,
        },
        {
            "id": "cyclic_three_factor_diagonal",
            "action_form": "choose one diagonal coordinate in each factor map and apply the common monomial t^e",
            "parameter_domain": {"coordinate_triple": 9 ** 3, "e": [-1, 1], "leading_order": [-1, 0, 1]},
            "branch_count": 9 ** 3 * 2 * 3,
        },
    )
    per_scheme_branch_count = sum(shape["branch_count"] for shape in shapes)
    require(per_scheme_branch_count == 8_586,
            "preregistered Laurent shape branch count changed")
    per_scheme = []
    branch_ids = {
        "courtois-bard-hulme": "CBH", "laderman": "LADERMAN",
        "oh-kim-moon": "OH-KIM-MOON", "smirnov": "SMIRNOV",
    }
    for entry in manifest.entries:
        per_scheme.append({
            "id": entry.entry_id,
            "taxonomy_branch_id": branch_ids[entry.entry_id],
            "source_sha256": entry.sha256,
            "declared_probe_shapes": list(shapes),
            "shape_count": len(shapes),
            "laurent_coefficient_domain": [-1, 0, 1],
            "laurent_exponent_degree_range": [-1, 1],
            "leading_order_range": [-1, 0, 1],
            "preregistered_parameter_branches": per_scheme_branch_count,
            "nontrivial_probes_executed": 0,
            "executed_branch_cap": 0,
            "identity_generic_action_is_not_counted_as_a_nontrivial_hit": True,
            "terminal": "EXP_INCONCLUSIVE",
            "cap": "4 fixed shapes; 8,586 exact parameter branches; exponents/leading orders in {-1,0,1}; coefficient source absent offline",
            "unexplored_frontier": (
                "cannot form the exact Laurent action image, target limit, or useful-neighbor "
                "test without the source-bound 23-term decomposition"
            ),
        })
    require(len(per_scheme) == 4 and all(row["shape_count"] == 4
                                         and row["preregistered_parameter_branches"] == 8_586
                                         for row in per_scheme),
            "N3 degeneration branch universe is incomplete")
    return {
        "schema": "P5-N3-DEGENERATION-PROBE-V1",
        "network_accessed": False,
        "source_payloads_available": 0,
        "schemes": per_scheme,
        "useful_degenerations": {
            "terminal": "EXP_INCONCLUSIVE",
            "shape_branches": 16,
            "parameter_branches": 4 * per_scheme_branch_count,
            "branches_executed": 0,
        },
        "complete_degeneration_neighborhood": {
            "terminal": "EXP_INCONCLUSIVE",
            "shape_branches": 16,
            "parameter_branches": 4 * per_scheme_branch_count,
            "closed_neighborhood_claimed": False,
        },
        "required_negative_controls": [
            "wrong target limit", "Laurent pole", "wrong leading order",
            "generically singular action matrix",
        ],
        "negative_controls_status": (
            "specified for the first reproducible source-bound run; not reported as passed "
            "because no corpus coefficient payload is present"
        ),
    }


if __name__ == "__main__":
    print(json.dumps(build_report(), sort_keys=True, indent=2))
