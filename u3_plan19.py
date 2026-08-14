#!/usr/bin/env python3
"""Coordinator for Plan 19's direct-macro affected exchange campaign.

``manifest`` and ``status`` are producer-free.  The measured ``report`` and
``check`` paths run only in the documented read-only ``apoly`` environment.
"""

from __future__ import annotations

import argparse
from functools import lru_cache
import json
from typing import Callable, Mapping

from u3_branch import stable_digest


PLAN19_SCHEMA_VERSION = 1
MAX_RELATION_DEPTH = 3
MAX_TRANSIENT_WEIGHT = 32
MAX_RELATION_ATTEMPTS = 250_000
MAX_RETAINED_STATES = 50_000
MAX_COEFFICIENT_REQUESTS = 10_000
APOLY_COMMAND = (
    "/home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly "
    "python -B -m unittest -v test_plan19_apoly.py"
)
APOLY_REPORT_COMMAND = (
    "/home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly "
    "python -B u3_plan19.py report"
)
MAX_SERIALIZED_OUTPUT_BYTES = 1 << 30


class Plan19CoordinatorError(ValueError):
    """A frozen input, finite frontier, or authority boundary changed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan19CoordinatorError(message)


def _mapping(value: object, label: str) -> Mapping[str, object]:
    _require(isinstance(value, Mapping), f"{label} is not a mapping")
    return value


def _integer(value: object, label: str) -> int:
    _require(type(value) is int and value >= 0,
             f"{label} is not a nonnegative integer")
    return value


def _digest(value: object, label: str) -> str:
    _require(
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value),
        f"{label} is not a SHA-256 digest",
    )
    return value


def _integer_keyed(value: object, label: str) -> dict[int, int]:
    rows = _mapping(value, label)
    output: dict[int, int] = {}
    for key, item in rows.items():
        _require(
            type(key) is int or (type(key) is str and key.isdigit()),
            f"{label} has a noninteger key",
        )
        normalized = int(key)
        _require(normalized not in output,
                 f"{label} has a duplicate normalized key")
        output[normalized] = _integer(item, f"{label}[{normalized}]")
    return output


def _bound_digest(
    value: Mapping[str, object], digest_key: str, label: str,
    *, omitted_keys: tuple[str, ...] = (),
) -> None:
    supplied = _digest(value.get(digest_key), f"{label} digest")
    payload = {
        key: item for key, item in value.items()
        if key != digest_key and key not in omitted_keys
    }
    _require(supplied == stable_digest(payload),
             f"{label} digest does not bind its payload")


def _has_cursor(value: Mapping[str, object]) -> bool:
    return any(value.get(key) not in (None, (), [], {}) for key in (
        "cursor", "search_cursor", "coefficient_cursor", "first_unvisited",
    ))


def manifest_report() -> dict[str, object]:
    """Return the reviewed frozen contract without starting any producer."""

    payload: dict[str, object] = {
        "kind": "plan19_manifest",
        "schema_version": PLAN19_SCHEMA_VERSION,
        "status": "frozen_finite_contract",
        "active_family": (
            "direct_coordinate_macros_incident_cross_and_coupled_"
            "affected_exchange_shell"
        ),
        "expected": {
            "plan18_terminal_fixture_sha256": (
                "8c3982e94fe3af42a718bcb3b9a42ce380927162b9479a8e602ded109bf4a7d2"
            ),
            "plan18_terminal_atlas_sha256": (
                "eb933ce0a98bf340525a43e2d49d5eb645b797cedb6fc793aa40ffaf673da049"
            ),
            "plan18_cross_projection_sha256": (
                "317b2f96c848611e8ca9b502314a5a7799ae0a569be70f260fc1ad02742e0751"
            ),
            "cross_demands": 368,
            "cross_representative_cores": 12,
            "cross_directed_relations": 12,
            "cross_incident_terminals": 87,
            "macro_terminal_union": 99,
            "context_core_union": 72,
            "old_route_missing_terminals": 71,
            "one_missing_route_demands": 32,
            "two_missing_route_demands": 336,
            "relation_shape_2_to_1": 184,
            "relation_shape_2_to_2": 184,
            "coupled_teachers": 24,
            "coupled_source_terminals": 36,
            "coupled_cross_terminal_overlap": 24,
            "coupled_missing_cross_overlap": 18,
            "coupled_raw_placements": 288,
            "coupled_raw_cores": 72,
            "coupled_weight_28_to_28": 144,
            "coupled_weight_29_to_28": 144,
            "directed_relation_registry": 516,
            "root_stabilizer_order": 6,
            "cross_whole_context_images": 2_208,
            "coupled_orbit_representatives": 48,
            "coupled_saturation_images": 288,
            "canonical_raw_entrances": 2_208,
            "coupled_futures_already_in_cross_images": 288,
            "context_campaign_sha256": (
                "f9c6257c4e0d181cac1c3bc6c06dc2dc62949b65c09bc68a1a3815db8da2a0d3"
            ),
            "canonical_raw_entrance_sha256": (
                "f69294dab8b13c7d8a700f296c6656c6cc311ee0e4a76679231e67495115e573"
            ),
            "equations_per_exact_replay": 729,
            "plan19_demand_fixture_sha256": (
                "81e91086023ca65a880f4dcca469850eed71b8ed48a0ae3a6cc08c94afd5a793"
            ),
            "cross_ordering_sha256": (
                "de0a662b4e4bc162b53486a4e0eea9dd6ec63cc0d9df51d091059977a8b1798c"
            ),
            "cross_payload_sha256": (
                "b72f05f7ec9f64a7d183cc5b1101700acd5578379710fff8d53e206c71d45674"
            ),
            "coupled_ordering_sha256": (
                "be71dc3457d0cd271e9b767b97d6a472fa93714e78ef57a35f1aad7af384d060"
            ),
            "coupled_payload_sha256": (
                "69444e10b1de9414699a2131c4bf9425fa4b1fe6a4c7e4b2ec3ea076522dd9d8"
            ),
            "terminal_union_sha256": (
                "59f8427df2fc69157bde5ff81de5062d0aa8a262f82f01089f257c7963db0aee"
            ),
        },
        "caps": {
            "total_relation_depth": MAX_RELATION_DEPTH,
            "transient_weight": MAX_TRANSIENT_WEIGHT,
            "relation_attempts_cumulative": MAX_RELATION_ATTEMPTS,
            "retained_states_cumulative": MAX_RETAINED_STATES,
            "coefficient_requests_cumulative": MAX_COEFFICIENT_REQUESTS,
        },
        "authority": {
            "terminal_application": "direct_coordinate_macro",
            "historical_route_is_application_key": False,
            "historical_g15_authority_promoted": False,
            "representative_per_terminal_action": "not_applicable",
            "raw_transport": "one_whole_certificate_h_root_action",
            "transformed_relation_must_resolve_in_registry": True,
        },
        "ordering": {
            "closure": "immutable_level_synchronous_round_robin",
            "cursor": "inclusive_first_unvisited_zero_based",
            "state_identity": (
                "raw_frame_core_signed_terms_canonical_owners_boundary_anchor"
            ),
            "depth_is_state_identity": False,
            "route_action_ancestry_is_state_identity": False,
            "lossy_pareto_pruning_allowed": False,
        },
        "coefficient_gate": {
            "support_prefilter": "V_is_empty_and_weight_at_most_23",
            "automatic_lift": "U0_and_U1_are_empty",
            "discovery_point_is_target_point": False,
            "brent_equations": 729,
        },
        "excluded": [
            "historical_g15_route_reconstruction_or_promotion",
            "new_terminal_or_relation_alphabet",
            "native_u3_kernel_enumeration",
            "unrestricted_parser_or_word_space_bfs",
            "new_signing_shell_or_whole_corpus_mining",
            "repeated_support_or_ambient_nonlinear_search",
            "automatic_plan17_cursor_resume",
            "global_rank_generation_confluence_minimum_or_absence_claim",
        ],
        "apoly": {
            "command": APOLY_COMMAND,
            "report_command": APOLY_REPORT_COMMAND,
            "setup": "/home/ogi/github/poly_complex/SETUP.md",
            "setup_sha256": (
                "477ec49d8a6576f75c4df70f4a80d4d5c2bf3f3993cc575c13d390d6d07eb956"
            ),
            "mode": "read_only_independent_checker",
            "neighbor_writes_allowed": False,
            "install_fetch_or_upgrade_allowed": False,
        },
        "producer_started": False,
    }
    payload["manifest_sha256"] = stable_digest(payload)
    return payload


def status_report() -> dict[str, object]:
    """Return a cheap readiness record and never import a producer."""

    manifest = manifest_report()
    return {
        "kind": "plan19_status",
        "status": "ready_frozen_contract",
        "manifest_sha256": manifest["manifest_sha256"],
        "producer_started": False,
    }


def _decision(
    search: Mapping[str, object], coefficients: Mapping[str, object],
) -> str:
    """Choose exactly one Plan-20 scope in plan-19.md priority order."""

    if _integer(coefficients.get("verified_rank_le_23_count", 0),
                "verified rank count"):
        return "plan20_validate_and_classify_exact_rank_le_23_hit"
    relevant_cursor = (
        (_has_cursor(search)
         and bool(search.get("cursor_can_change_steering", True)))
        or (_has_cursor(coefficients)
            and bool(coefficients.get("cursor_can_change_steering", True)))
    )
    if relevant_cursor:
        return "plan20_resume_exact_plan19_cursor"
    if _integer(search.get("support_feasible_fixed_locus_obstructed_count", 0),
                "fixed-locus obstruction count"):
        return "plan20_smallest_support_feasible_nonlinear_fiber"
    coupled = _integer(
        search.get("coupled_strict_improvement_count", 0),
        "coupled strict improvement count",
    )
    other = _integer(
        search.get("other_strict_improvement_count", 0),
        "other strict improvement count",
    )
    if coupled and not other:
        return "plan20_smallest_improving_coupled_family"
    if (coupled or other
            or _integer(search.get("net_cancellation_count", 0),
                        "net cancellation count")):
        return "plan20_smallest_improving_affected_component"
    _require(search.get("declared_shell_complete") is True,
             "unfinished Plan-19 shell has no relevant cursor")
    return "plan20_smallest_support_changing_incident_family"


def _outer_status(
    search: Mapping[str, object], coefficients: Mapping[str, object],
) -> str:
    if _integer(coefficients.get("verified_rank_le_23_count", 0),
                "verified rank count"):
        return "verified_rank_le_23"
    if _has_cursor(search) or _has_cursor(coefficients):
        return "unknown_frontier"
    _require(search.get("declared_shell_complete") is True,
             "cursor-free search is not complete")
    _require(coefficients.get("status") == "complete",
             "cursor-free coefficient campaign is not complete")
    return "complete_declared_affected_shell"


def _apoly_reporter() -> Callable[..., dict[str, object]]:
    """Fail before importing any producer outside Environment A."""

    import plan19_apoly_check as checker

    _require(
        checker.sp is not None and checker.nx is not None,
        "Plan-19 report/check requires the documented read-only apoly "
        f"runtime; run: {APOLY_REPORT_COMMAND}",
    )
    return checker.apoly_report


def _validate_foundation(foundation: Mapping[str, object]) -> None:
    expected = _mapping(manifest_report()["expected"],
                        "manifest expectations")
    _require(
        foundation.get("kind") == "plan19_context_demand_foundation"
        and foundation.get("fixture_sha256")
        == expected["plan19_demand_fixture_sha256"]
        and foundation.get("macro_union_count")
        == expected["macro_terminal_union"]
        and foundation.get("context_core_count")
        == expected["context_core_union"]
        and foundation.get("cross_demand_count")
        == expected["cross_demands"]
        and foundation.get("cross_representative_core_count")
        == expected["cross_representative_cores"]
        and foundation.get("cross_relation_count")
        == expected["cross_directed_relations"]
        and foundation.get("cross_terminal_count")
        == expected["cross_incident_terminals"]
        and foundation.get("cross_missing_terminal_count")
        == expected["old_route_missing_terminals"],
        "literal demand foundation population changed",
    )
    _require(
        _integer_keyed(foundation.get("lift_cost_histogram"),
                       "lift-cost histogram") == {1: 32, 2: 336}
        and dict(_mapping(foundation.get("relation_shape_histogram"),
                          "relation-shape histogram"))
        == {"2->1": 184, "2->2": 184}
        and _integer_keyed(foundation.get("source_weight_histogram"),
                           "source-weight histogram")
        == {28: 24, 29: 48, 30: 64, 31: 136, 32: 96}
        and _integer_keyed(foundation.get("result_weight_histogram"),
                           "result-weight histogram")
        == {28: 48, 29: 48, 30: 80, 31: 192}
        and foundation.get("unique_cross_source_state_count") == 368
        and foundation.get("unique_cross_result_state_count") == 368
        and foundation.get("unique_missing_set_count") == 215
        and foundation.get("singleton_missing_vertex_count") == 3
        and _integer_keyed(
            foundation.get("singleton_missing_usage_histogram"),
            "singleton-usage histogram",
        ) == {8: 2, 16: 1}
        and foundation.get("pair_missing_edge_count") == 212
        and _integer_keyed(foundation.get("pair_missing_usage_histogram"),
                           "pair-usage histogram")
        == {1: 136, 2: 68, 8: 8},
        "demand hypergraph, weights, or owned states changed",
    )
    _require(
        foundation.get("teacher_count") == expected["coupled_teachers"]
        and foundation.get("coupled_placement_count")
        == expected["coupled_raw_placements"]
        and foundation.get("coupled_raw_core_count")
        == expected["coupled_raw_cores"]
        and foundation.get("teacher_terminal_count")
        == expected["coupled_source_terminals"]
        and foundation.get("teacher_cross_terminal_overlap_count")
        == expected["coupled_cross_terminal_overlap"]
        and foundation.get("teacher_missing_cross_overlap_count")
        == expected["coupled_missing_cross_overlap"]
        and dict(_mapping(foundation.get("coupled_weight_histogram"),
                          "coupled-weight histogram"))
        == {"28->28": 144, "29->28": 144}
        and foundation.get("unique_coupled_source_state_count") == 288
        and foundation.get("unique_coupled_result_state_count") == 288,
        "coupled teacher population changed",
    )
    for actual, key in (
        ("cross_ordering_sha256", "cross_ordering_sha256"),
        ("cross_payload_sha256", "cross_payload_sha256"),
        ("coupled_ordering_sha256", "coupled_ordering_sha256"),
        ("coupled_payload_sha256", "coupled_payload_sha256"),
        ("terminal_union_sha256", "terminal_union_sha256"),
    ):
        _require(foundation.get(actual) == expected[key],
                 f"foundation digest changed: {actual}")
    _require(
        foundation.get("normal_path_plan18_product_scan_used") is False
        and foundation.get("historical_route_authority_used") is False
        and foundation.get("literal_macro_authority")
        == "direct_coordinate_macro",
        "foundation restored historical route authority or a global scan",
    )
    _bound_digest(foundation, "report_sha256", "foundation report")


def _validate_context(context: Mapping[str, object]) -> None:
    expected = _mapping(manifest_report()["expected"],
                        "manifest expectations")
    _require(
        context.get("kind") == "plan19_context_campaign"
        and context.get("cross_state_count") == expected["cross_demands"]
        and context.get("cross_image_count")
        == expected["cross_whole_context_images"]
        and context.get("cross_raw_future_count")
        == expected["cross_whole_context_images"]
        and context.get("coupled_state_count")
        == expected["coupled_raw_placements"]
        and context.get("coupled_representative_count")
        == expected["coupled_orbit_representatives"]
        and context.get("coupled_saturation_image_count")
        == expected["coupled_saturation_images"]
        and context.get("coupled_saturation_raw_future_count")
        == expected["coupled_saturation_images"]
        and context.get("raw_entrance_count")
        == expected["canonical_raw_entrances"]
        and context.get("campaign_sha256")
        == expected["context_campaign_sha256"],
        "context representative, orbit, or raw-union population changed",
    )
    _require(
        dict(_mapping(context.get("cross_disposition_histogram"),
                      "cross dispositions")) == {"applied": 368}
        and dict(_mapping(context.get("coupled_disposition_histogram"),
                          "coupled dispositions")) == {"applied": 288}
        and dict(_mapping(context.get("transport_disposition_histogram"),
                          "transport dispositions")) == {"applied": 2_496},
        "a prescribed context or whole-certificate image did not apply",
    )
    _digest(context.get("campaign_sha256"), "context campaign digest")


def _validate_port_atlas(
    value: object, *, scope: str, expected_frontier: int | None,
    expected_complete: bool, expected_incidence: int | None = None,
) -> Mapping[str, object]:
    atlas = _mapping(value, f"{scope} port atlas")
    _bound_digest(atlas, "atlas_sha256", f"{scope} port atlas")
    frontier = _integer(atlas.get("frontier_count"), "port frontier count")
    incidence = _integer(atlas.get("incidence_count"),
                         "port incidence count")
    _require(
        atlas.get("schema") == "plan19_exact_port_atlas_v1"
        and atlas.get("scope") == scope
        and (expected_frontier is None or frontier == expected_frontier)
        and (expected_incidence is None or incidence == expected_incidence)
        and atlas.get("complete") is expected_complete,
        f"{scope} port-atlas scope or population changed",
    )
    for key in ("frontier_sha256", "incidence_sha256"):
        _digest(atlas.get(key), f"{scope} port {key}")
    types = atlas.get("port_types")
    _require(type(types) is list,
             f"{scope} port atlas has no exact type rows")
    total = 0
    type_ids = set()
    for raw in types:
        row = _mapping(raw, f"{scope} port type")
        supplied = _digest(row.get("port_type_id"), "port type ID")
        _require(
            supplied == stable_digest({
                key: item for key, item in row.items()
                if key != "port_type_id"
            }),
            "port type ID does not bind its exact payload",
        )
        count = _integer(row.get("incidence_count"),
                         "port-type incidence count")
        sources = _integer(row.get("source_count"),
                           "port-type source count")
        shape = row.get("relation_shape")
        direction = row.get("direction")
        _require(
            supplied not in type_ids and count >= sources >= 1
            and sources <= frontier
            and type(shape) is list and len(shape) == 2
            and all(type(item) is int and item > 0 for item in shape)
            and direction == (
                "fusion" if shape[1] < shape[0]
                else "fission" if shape[1] > shape[0] else "neutral"
            )
            and type(row.get("lane")) is str and bool(row.get("lane"))
            and type(row.get("owner_seed_colors")) is list
            and type(row.get("relation_kinds")) is list
            and type(row.get("companion_ports")) is list,
            "port type lost its lane, owner, relation, or companion data",
        )
        for key in (
            "relation_family_id", "incidence_sha256",
            "first_source_future_id", "first_directed_relation_id",
        ):
            _digest(row.get(key), f"port type {key}")
        type_ids.add(supplied)
        total += count
    _require(total == incidence,
             f"{scope} port types do not partition exact incidences")
    return atlas


def _validate_improvement_witness(
    value: object, label: str,
) -> Mapping[str, object]:
    witness = _mapping(value, label)
    _bound_digest(witness, "witness_id", label)
    _require(
        witness.get("schema") == "plan19_strict_improvement_witness_v1"
        and witness.get("stage") in {"initial_interaction", "descendant"}
        and witness.get("classification") in {"cross", "coupled", "mixed"},
        f"{label} has an invalid stage or attribution",
    )
    _digest(witness.get("operation_id"), f"{label} operation ID")
    hooks = []
    for name in ("source", "result"):
        hook = _mapping(witness.get(name), f"{label} {name}")
        _bound_digest(hook, "hook_id", f"{label} {name} hook")
        terms = hook.get("term_rows")
        signature = hook.get("defect_signature")
        _require(
            hook.get("schema") == "plan19_exact_improvement_state_hook_v1"
            and type(terms) is list and bool(terms)
            and type(signature) is list and len(signature) == 4
            and all(type(item) is int and item >= 0 for item in signature)
            and signature[3] == len(terms),
            f"{label} {name} hook lost literal terms or defect data",
        )
        for key in ("core_id", "certificate_state_id"):
            _digest(hook.get(key), f"{label} {name} {key}")
        hooks.append(hook)
    _require(
        hooks[0].get("core_id") == hooks[1].get("core_id")
        and tuple(hooks[1]["defect_signature"])
        < tuple(hooks[0]["defect_signature"]),
        f"{label} is not a strict exact improvement",
    )
    return witness


def _validate_search(search: Mapping[str, object]) -> None:
    expected = _mapping(manifest_report()["expected"],
                        "manifest expectations")
    _require(
        search.get("kind") == "plan19_affected_exact_relation_shell"
        and search.get("raw_entrance_count")
        == expected["canonical_raw_entrances"]
        and search.get("distinct_entrance_count")
        == expected["canonical_raw_entrances"]
        and search.get("relation_count")
        == expected["directed_relation_registry"]
        and search.get("maximum_depth") == MAX_RELATION_DEPTH
        and search.get("maximum_attempts") == MAX_RELATION_ATTEMPTS
        and search.get("maximum_states") == MAX_RETAINED_STATES
        and search.get("maximum_weight") == MAX_TRANSIENT_WEIGHT
        and search.get("entrance_sha256")
        == expected["canonical_raw_entrance_sha256"],
        "affected-shell entrance, alphabet, or cap changed",
    )
    _digest(search.get("entrance_sha256"), "search entrance digest")
    _bound_digest(search, "campaign_sha256", "search campaign")
    retained = _integer(search.get("retained_state_count"),
                        "retained-state count")
    attempts = _integer(search.get("attempt_count"), "attempt count")
    _require(
        expected["canonical_raw_entrances"] <= retained
        <= MAX_RETAINED_STATES
        and attempts <= MAX_RELATION_ATTEMPTS,
        "affected shell exceeded its cumulative finite caps",
    )
    summaries = search.get("depth_summaries")
    _require(type(summaries) is list and 1 <= len(summaries) <= 2,
             "affected shell has no valid level summaries")
    processed_total = 0
    summary_rows: list[Mapping[str, object]] = []
    for index, raw in enumerate(summaries, start=1):
        row = _mapping(raw, f"depth-{index} summary")
        summary_rows.append(row)
        frontier = _integer(row.get("frontier_count"), "frontier count")
        cartesian = _integer(row.get("cartesian_count"), "Cartesian count")
        indexed = _integer(row.get("indexed_count"), "indexed count")
        absent = _integer(row.get("all_source_absent_count"),
                          "all-source-absent count")
        partial = _integer(row.get("partial_count"), "partial count")
        full = _integer(row.get("full_count"), "full count")
        processed = _integer(row.get("processed_count"), "processed count")
        _require(
            row.get("source_depth") == index
            and row.get("result_depth") == index + 1
            and cartesian == frontier * expected["directed_relation_registry"]
            and indexed == partial + full
            and cartesian == absent + indexed
            and processed <= indexed
            and row.get("complete") is (processed == indexed),
            f"depth-{index} finite accounting changed",
        )
        dispositions = _mapping(
            row.get("disposition_histogram"),
            f"depth-{index} disposition histogram",
        )
        disposition_total = sum(
            _integer(value, f"depth-{index} disposition count")
            for value in dispositions.values()
        )
        accepted = _integer(row.get("accepted_count"), "accepted count")
        retained_new = _integer(
            row.get("retained_new_count"), "retained-new count",
        )
        merged = _integer(
            row.get("merged_duplicate_count"), "merged-duplicate count",
        )
        _require(
            disposition_total == processed
            and accepted == retained_new + merged
            and accepted <= full
            and dispositions.get("retained", 0) == retained_new
            and dispositions.get("merged_duplicate", 0) == merged,
            f"depth-{index} dispositions do not partition its prefix",
        )
        for key in ("frontier_sha256", "ordering_sha256", "outcome_sha256"):
            _digest(row.get(key), f"depth-{index} {key}")
        processed_total += processed
    _require(processed_total == attempts,
             "cumulative attempt count differs from level summaries")
    cursor = search.get("cursor")
    complete = cursor is None and len(summaries) == 2 and all(
        _mapping(row, "depth summary").get("complete") is True
        for row in summaries
    )
    _require(
        search.get("declared_shell_complete") is complete
        and search.get("status")
        == ("complete" if complete else "unknown_frontier")
        and search.get("cursor_can_change_steering") is (cursor is not None),
        "affected-shell completion or cursor status is inconsistent",
    )
    depth_one_ports = _validate_port_atlas(
        search.get("depth_one_port_atlas"), scope="depth_one",
        expected_frontier=expected["canonical_raw_entrances"],
        expected_complete=True,
        expected_incidence=_integer(
            summary_rows[0].get("full_count"), "depth-one full count",
        ),
    )
    terminal_ports = _validate_port_atlas(
        search.get("terminal_port_atlas"), scope="terminal",
        expected_frontier=None, expected_complete=complete,
    )
    _require(
        _integer(terminal_ports.get("frontier_count"),
                 "terminal port frontier") <= retained
        and _integer(depth_one_ports.get("frontier_count"),
                     "depth-one port frontier") <= retained,
        "port atlas exceeds the retained future population",
    )
    if cursor is not None:
        cursor_row = _mapping(cursor, "search cursor")
        last = summary_rows[-1]
        next_proposal = _mapping(
            cursor_row.get("next_proposal"), "cursor next proposal",
        )
        cursor_depth = _integer(
            cursor_row.get("source_depth"), "cursor source depth",
        )
        next_index = _integer(
            cursor_row.get("next_index"), "cursor next index",
        )
        checkpoint_count = _integer(
            cursor_row.get("checkpoint_state_count"),
            "cursor checkpoint state count",
        )
        cursor_max_attempts = _integer(
            cursor_row.get("maximum_attempts"),
            "cursor maximum attempts",
        )
        cursor_max_states = _integer(
            cursor_row.get("maximum_states"), "cursor maximum states",
        )
        checkpoint_ids = cursor_row.get("checkpoint_future_ids")
        _require(type(checkpoint_ids) is list,
                 "cursor checkpoint future IDs are not a list")
        checkpoint_tuple = tuple(checkpoint_ids)
        _require(
            checkpoint_tuple == tuple(sorted(set(checkpoint_tuple)))
            and len(checkpoint_tuple) == min(16, checkpoint_count)
            and all(_digest(row, "cursor checkpoint future ID")
                    for row in checkpoint_tuple),
            "cursor checkpoint future IDs are not canonical",
        )
        proposal_payload = {
            key: next_proposal.get(key) for key in (
                "schema", "source_future", "raw_core", "source_depth",
                "result_depth", "relation", "matched_owners",
                "required_count", "source_class",
            )
        }
        proposal_bound = (
            next_proposal.get("kind")
            == "plan19_affected_relation_proposal"
            and _digest(next_proposal.get("proposal_id"),
                        "cursor next proposal ID")
            == stable_digest(proposal_payload)
        )
        stop_reason = cursor_row.get("stop_reason")
        stop_consistent = (
            stop_reason == "attempt_cap"
            and attempts == cursor_max_attempts
            and checkpoint_count <= cursor_max_states
        ) or (
            stop_reason == "retained_state_cap"
            and checkpoint_count == cursor_max_states
            and attempts < cursor_max_attempts
        )
        cursor_payload = {
            key: value for key, value in cursor_row.items()
            if key != "cursor_id"
        }
        cursor_keys = {
            "schema", "convention", "stage", "source_depth",
            "result_depth", "frontier_sha256", "retained_state_sha256",
            "ordering_sha256", "processed_outcome_sha256", "next_index",
            "processed_count_at_depth", "cumulative_attempt_count",
            "next_proposal", "stop_reason", "maximum_attempts",
            "maximum_states", "maximum_weight", "maximum_depth",
            "checkpoint_state_count", "checkpoint_future_ids", "cursor_id",
        }
        _require(
            set(cursor_row) == cursor_keys
            and all(row.get("complete") is True for row in summary_rows[:-1])
            and last.get("complete") is False
            and cursor_row.get("schema")
            == "plan19_affected_relation_cursor_v2"
            and cursor_row.get("convention")
            == "inclusive_first_unvisited_zero_based"
            and cursor_row.get("stage") == "affected_relation_closure"
            and cursor_depth == last.get("source_depth")
            and cursor_row.get("result_depth") == cursor_depth + 1
            and next_index == last.get("processed_count")
            and cursor_row.get("processed_count_at_depth") == next_index
            and next_index < last.get("indexed_count", 0)
            and cursor_row.get("frontier_sha256")
            == last.get("frontier_sha256")
            and cursor_row.get("ordering_sha256")
            == last.get("ordering_sha256")
            and cursor_row.get("processed_outcome_sha256")
            == last.get("outcome_sha256")
            and cursor_row.get("retained_state_sha256")
            == search.get("retained_state_sha256")
            and cursor_row.get("cumulative_attempt_count") == attempts
            and checkpoint_count == retained
            and stop_consistent
            and next_proposal.get("source_depth")
            == cursor_depth
            and next_proposal.get("result_depth")
            == cursor_depth + 1
            and proposal_bound
            and cursor_row.get("maximum_depth") == MAX_RELATION_DEPTH
            and cursor_max_attempts == MAX_RELATION_ATTEMPTS
            and cursor_max_states == MAX_RETAINED_STATES
            and cursor_row.get("maximum_weight") == MAX_TRANSIENT_WEIGHT
            and _digest(cursor_row.get("cursor_id"), "search cursor ID")
            == stable_digest(cursor_payload),
            "search cursor is not the frozen inclusive boundary",
        )
    for key in (
        "strict_improvement_count",
        "initial_interaction_improvement_count",
        "descendant_strict_improvement_count",
        "coupled_strict_improvement_count", "cross_strict_improvement_count",
        "mixed_strict_improvement_count", "other_strict_improvement_count",
        "net_cancellation_count", "cancellation_interaction_count",
        "coefficient_request_count", "nonlinear_handoff_count",
        "support_obstructed_state_count",
        "support_feasible_fixed_locus_obstructed_count",
    ):
        _integer(search.get(key), key.replace("_", " "))
    strict = _integer(search.get("strict_improvement_count"),
                      "strict improvement count")
    initial = _integer(search.get("initial_interaction_improvement_count"),
                       "initial improvement count")
    descendant = _integer(search.get("descendant_strict_improvement_count"),
                          "descendant improvement count")
    coupled = _integer(search.get("coupled_strict_improvement_count"),
                       "coupled improvement count")
    cross = _integer(search.get("cross_strict_improvement_count"),
                     "cross improvement count")
    mixed = _integer(search.get("mixed_strict_improvement_count"),
                     "mixed improvement count")
    cancellations = _integer(search.get("net_cancellation_count"),
                             "net cancellation count")
    cancellation_events = _integer(
        search.get("cancellation_interaction_count"),
        "cancellation interaction count",
    )
    first = search.get("first_improvement_proposal_id")
    first_witness = search.get("first_improvement_witness")
    best_witness = search.get("best_improvement_witness")
    _require(
        strict == initial + descendant == coupled + cross + mixed
        and search.get("other_strict_improvement_count") == cross + mixed
        and cancellations >= cancellation_events
        and ((strict == 0 and first is None
              and first_witness is None and best_witness is None)
             or (strict > 0 and _digest(first, "first improvement ID")
                 and first_witness is not None and best_witness is not None))
        and search.get("support_obstructed_state_count") <= retained
        and search.get("support_feasible_fixed_locus_obstructed_count")
        <= retained
        and search.get("coefficient_request_count")
        <= MAX_COEFFICIENT_REQUESTS
        and search.get("level_synchronous") is True
        and search.get("lossy_pareto_pruning_used") is False
        and search.get("unrelated_plan18_population_reopened") is False
        and search.get("global_absence_claimed") is False,
        "search improvement attribution or authority boundary changed",
    )
    if strict:
        first_row = _validate_improvement_witness(
            first_witness, "first improvement witness",
        )
        best_row = _validate_improvement_witness(
            best_witness, "best improvement witness",
        )
        _require(
            tuple(_mapping(best_row.get("result"), "best result").get(
                "defect_signature"
            ))
            <= tuple(_mapping(first_row.get("result"), "first result").get(
                "defect_signature"
            )),
            "reported best improvement is worse than the first witness",
        )


def _validate_coefficients(
    coefficients: Mapping[str, object], search: Mapping[str, object],
) -> None:
    _require(coefficients.get("kind") == "plan18_coefficient_campaign",
             "coordinator received the wrong coefficient campaign")
    base = {
        key: value for key, value in coefficients.items()
        if key not in {
            "verified_rank_le_23_count", "coefficient_cursor",
            "cursor_can_change_steering",
        }
    }
    _bound_digest(base, "campaign_sha256", "coefficient campaign")
    request_ids = coefficients.get("ordered_request_ids")
    processed_ids = coefficients.get("processed_request_ids")
    dispositions = coefficients.get("dispositions")
    _require(
        type(request_ids) is list and request_ids == sorted(set(request_ids))
        and len(request_ids) == search.get("coefficient_request_count")
        and type(processed_ids) is list
        and type(dispositions) is list
        and len(processed_ids) == len(dispositions)
        == coefficients.get("queries_visited_this_run")
        and coefficients.get("total_queries_visited")
        == coefficients.get("start_index") + len(dispositions)
        and coefficients.get("verified_rank_le_23_count")
        == coefficients.get("rank_le_23_count")
        and coefficients.get("coefficient_cursor")
        == coefficients.get("cursor")
        and coefficients.get("cursor_can_change_steering")
        is (coefficients.get("cursor") is not None),
        "coefficient stream, aliases, or cursor linkage changed",
    )
    _require(
        _integer(coefficients.get("queries_visited_this_run"),
                 "coefficient queries visited") <= MAX_COEFFICIENT_REQUESTS
        and _integer(coefficients.get("rank_le_23_count"),
                     "rank-at-most-23 count") <= len(dispositions)
        and coefficients.get("absence_claimed_for_empty_stream") is False
        and coefficients.get("global_rank_claimed") is False,
        "coefficient cap or authority boundary changed",
    )
    if coefficients.get("cursor") is None:
        _require(
            coefficients.get("status") == "complete"
            and coefficients.get("total_queries_visited") == len(request_ids),
            "cursor-free coefficient stream is not complete",
        )
    else:
        cursor = _mapping(coefficients.get("cursor"), "coefficient cursor")
        _require(
            coefficients.get("status") == "unknown_query_cap"
            and cursor.get("convention")
            == "inclusive_first_unvisited_zero_based",
            "coefficient cursor is not inclusive first-unvisited",
        )


def _context_witness_payload(context_campaign: object) -> dict[str, object]:
    """Retain the compact literal index whose digest is the campaign ID."""

    return {
        "schema": "plan19_context_campaign_v1",
        "cross": [row.state_id for row in context_campaign.cross_states],
        "cross_images": [
            [row.core_id, row.future_id, list(row.demand_ids),
             list(row.action_ids)]
            for row in context_campaign.cross_images
        ],
        "coupled": [row.state_id for row in context_campaign.coupled_states],
        "coupled_representatives": [
            row.state_id for row in context_campaign.coupled_representatives
        ],
        "coupled_saturation": [
            [row.core_id, row.future_id, list(row.teacher_ids),
             list(row.action_ids)]
            for row in context_campaign.coupled_saturation_images
        ],
        "raw_entrances": [row.future_id
                          for row in context_campaign.raw_entrances],
        "cross_dispositions": [list(row)
                               for row in context_campaign.cross_dispositions],
        "coupled_dispositions": [
            list(row) for row in context_campaign.coupled_dispositions
        ],
        "transport_dispositions": [
            list(row) for row in context_campaign.transport_dispositions
        ],
    }


def _validate_witnesses(
    witnesses: Mapping[str, object], foundation: Mapping[str, object],
    context: Mapping[str, object], search: Mapping[str, object],
    coefficients: Mapping[str, object],
) -> None:
    names = (
        "context_campaign", "raw_search_entrances", "retained_states",
        "coefficient_requests", "nonlinear_handoffs",
        "coefficient_dispositions",
    )
    rows = {name: witnesses.get(name) for name in names}
    _require(
        isinstance(rows["context_campaign"], Mapping)
        and all(type(rows[name]) is list for name in names[1:]),
        "scientific witness section is incomplete",
    )
    _require(
        witnesses.get("witness_sha256") == stable_digest(rows),
        "scientific witness digest changed",
    )
    context_rows = _mapping(rows["context_campaign"],
                            "context campaign witnesses")
    _require(
        stable_digest(context_rows) == context.get("campaign_sha256")
        and len(context_rows.get("cross", ()))
        == foundation.get("cross_demand_count")
        and len(context_rows.get("cross_images", ()))
        == context.get("cross_image_count")
        and len(context_rows.get("coupled", ()))
        == foundation.get("coupled_placement_count")
        and len(context_rows.get("coupled_representatives", ()))
        == context.get("coupled_representative_count")
        and len(context_rows.get("coupled_saturation", ()))
        == context.get("coupled_saturation_image_count")
        and len(context_rows.get("raw_entrances", ()))
        == context.get("raw_entrance_count"),
        "context campaign digest or witness populations changed",
    )
    entrances = rows["raw_search_entrances"]
    retained = rows["retained_states"]
    requests = rows["coefficient_requests"]
    handoffs = rows["nonlinear_handoffs"]
    dispositions = rows["coefficient_dispositions"]
    _require(
        len(entrances) == search.get("raw_entrance_count")
        and stable_digest(entrances) == search.get("entrance_sha256")
        and len(retained) == search.get("retained_state_count")
        and stable_digest(retained) == search.get("retained_state_sha256")
        and len(requests) == search.get("coefficient_request_count")
        and len(handoffs) == search.get("nonlinear_handoff_count")
        and len(dispositions) == coefficients.get("queries_visited_this_run"),
        "search or coefficient witness populations changed",
    )
    raw_futures = set(context_rows.get("raw_entrances", ()))
    entrance_futures = {
        row.get("future_id") for row in entrances
        if isinstance(row, Mapping)
    }
    entrance_ids = {
        row.get("entrance_id") for row in entrances
        if isinstance(row, Mapping)
    }
    retained_futures = {
        row.get("future_id") for row in retained
        if isinstance(row, Mapping)
    }
    retained_depths = [
        row.get("minimum_depth") for row in retained
        if isinstance(row, Mapping)
    ]
    terminal_frontier_count = _mapping(
        search.get("terminal_port_atlas"), "terminal port atlas",
    ).get("frontier_count")
    _require(
        len(raw_futures) == len(entrances)
        and entrance_futures == raw_futures
        and len(entrance_ids) == len(entrances)
        and len(retained_futures) == len(retained)
        and raw_futures <= retained_futures,
        "raw entrances and retained futures lost exact context linkage",
    )
    _require(
        len(retained_depths) == len(retained)
        and all(type(depth) is int and 1 <= depth <= MAX_RELATION_DEPTH
                for depth in retained_depths)
        and sum(depth == MAX_RELATION_DEPTH for depth in retained_depths)
        == terminal_frontier_count,
        "terminal port frontier differs from retained depth-three states",
    )
    discovery_ids = {
        row.get("discovery_id") for row in requests + handoffs
        if isinstance(row, Mapping)
    }
    request_ids = {
        row.get("request_id") for row in requests
        if isinstance(row, Mapping)
    }
    _require(
        len(discovery_ids) == len(requests) + len(handoffs)
        and len(request_ids) == len(requests)
        and all(isinstance(row, Mapping)
                and row.get("discovery_id") in discovery_ids
                for row in requests + handoffs)
        and all(isinstance(row, Mapping)
                and row.get("request_id") in request_ids
                for row in dispositions),
        "coefficient requests, handoffs, or dispositions lost linkage",
    )
    _require(discovery_ids <= retained_futures,
             "coefficient discovery is not a retained algebraic future")
    _require(
        sum(isinstance(row, Mapping) and row.get("rank_le_23") is True
            for row in dispositions)
        == coefficients.get("verified_rank_le_23_count"),
        "verified-rank summary differs from retained target witnesses",
    )


def _validate_independent(
    independent: Mapping[str, object], context: Mapping[str, object],
    search: Mapping[str, object], coefficients: Mapping[str, object],
) -> None:
    _bound_digest(independent, "report_sha256", "independent report")
    comparison = _mapping(independent.get("environment_comparison"),
                          "environment comparison")
    foundation = _mapping(independent.get("foundation"),
                          "independent foundation")
    context_control = _mapping(independent.get("context"),
                               "independent context")
    search_control = _mapping(independent.get("search"),
                              "independent search")
    coefficient_control = _mapping(independent.get("coefficient"),
                                   "independent coefficient")
    raw = _mapping(context_control.get("raw_replay"),
                   "independent raw replay")
    _require(
        independent.get("kind") == "plan19_apoly_independent_report"
        and independent.get("status") == "passed"
        and independent.get("environment") == "apoly_read_only"
        and independent.get("neighbor_repository_writes") is False
        and independent.get("environment_install_or_upgrade_performed")
        is False
        and comparison.get("apoly_environment_unchanged") is True
        and comparison.get("plan19_access_mode") == "read_only",
        "read-only independent acceptance is absent or failed",
    )
    _require(
        foundation.get("status") == "passed"
        and foundation.get("macro_count") == 99
        and foundation.get("context_core_count") == 72
        and foundation.get("cross_demand_count") == 368
        and foundation.get("coupled_placement_count") == 288
        and context_control.get("status") == "passed"
        and context_control.get("context_campaign_sha256")
        == context.get("campaign_sha256")
        and context_control.get("cross_image_count") == 2_208
        and context_control.get("coupled_saturation_image_count") == 288
        and context_control.get("raw_entrance_count") == 2_208
        and raw.get("canonical_raw_entrance_count") == 2_208
        and raw.get("coupled_futures_are_cross_image_subset") is True
        and raw.get("coupled_teacher_label_mapping_checked") is True,
        "independent foundation or whole-context replay changed",
    )
    steering = _mapping(search_control.get("steering_metrics"),
                        "independent steering metrics")
    steering_keys = (
        "strict_improvement_count",
        "initial_interaction_improvement_count",
        "descendant_strict_improvement_count",
        "coupled_strict_improvement_count", "cross_strict_improvement_count",
        "mixed_strict_improvement_count", "other_strict_improvement_count",
        "first_improvement_proposal_id", "first_improvement_witness",
        "best_improvement_witness", "net_cancellation_count",
        "cancellation_interaction_count",
    )
    _require(
        search_control.get("status") == "passed"
        and search_control.get("raw_entrance_count") == 2_208
        and search_control.get("distinct_entrance_count") == 2_208
        and search_control.get("relation_count") == 516
        and search_control.get("proposal_attempt_count")
        == search.get("attempt_count")
        and search_control.get("retained_state_count")
        == search.get("retained_state_count")
        and search_control.get("retained_state_sha256")
        == search.get("retained_state_sha256")
        and search_control.get("cursor_boundary") == search.get("cursor")
        and search_control.get("cursor_present") is _has_cursor(search)
        and search_control.get("depth_one_port_atlas")
        == search.get("depth_one_port_atlas")
        and search_control.get("terminal_port_atlas")
        == search.get("terminal_port_atlas")
        and search_control.get("depth_one_port_incidence_ids_replayed")
        == _mapping(search.get("depth_one_port_atlas"),
                    "depth-one port atlas").get("incidence_count")
        and search_control.get("terminal_port_incidence_ids_replayed")
        == _mapping(search.get("terminal_port_atlas"),
                    "terminal port atlas").get("incidence_count")
        and search_control.get("transitive_ancestry_closed") is True
        and all(steering.get(key) == search.get(key)
                for key in steering_keys)
        and search_control.get("producer_search_regenerator_called") is False
        and coefficient_control.get("status") == "passed"
        and coefficient_control.get("request_count")
        == search.get("coefficient_request_count")
        and coefficient_control.get("disposition_count")
        == coefficients.get("queries_visited_this_run")
        and coefficient_control.get("handoff_count")
        == search.get("nonlinear_handoff_count"),
        "independent search or coefficient replay changed",
    )


def _validate_layer_contracts(
    foundation: Mapping[str, object], context: Mapping[str, object],
    search: Mapping[str, object], coefficients: Mapping[str, object],
) -> None:
    _validate_foundation(foundation)
    _validate_context(context)
    _validate_search(search)
    _validate_coefficients(coefficients, search)


@lru_cache(maxsize=1)
def steering_report() -> dict[str, object]:
    """Run every finite layer and derive exactly one evidence-led scope."""

    apoly_report = _apoly_reporter()
    from u3_plan18_coefficients import coefficient_campaign
    from u3_plan19_context import compile_context_campaign
    from u3_plan19_demands import compile_context_demands, demand_fixture_report
    from u3_plan19_search import bind_coordinate_entrances, compile_affected_shell

    demand_atlas = compile_context_demands()
    foundation = demand_fixture_report(reconcile_live=False)
    context_campaign = compile_context_campaign()
    context = context_campaign.to_data()
    entrances = bind_coordinate_entrances(context_campaign, demand_atlas)
    search_campaign = compile_affected_shell(
        entrances, maximum_attempts=MAX_RELATION_ATTEMPTS,
        maximum_states=MAX_RETAINED_STATES,
        maximum_depth=MAX_RELATION_DEPTH,
        maximum_weight=MAX_TRANSIENT_WEIGHT,
    )
    search = search_campaign.to_data(include_states=False)
    requests = tuple(search_campaign.coefficient_requests)
    handoffs = tuple(search_campaign.nonlinear_handoffs)
    coefficient_run = coefficient_campaign(
        requests, maximum_queries=MAX_COEFFICIENT_REQUESTS,
    )
    coefficient_base = coefficient_run.to_data(include_targets=True)
    coefficients = {
        **coefficient_base,
        "verified_rank_le_23_count": coefficient_base["rank_le_23_count"],
        "coefficient_cursor": coefficient_base["cursor"],
        "cursor_can_change_steering": coefficient_base["cursor"] is not None,
    }
    _validate_layer_contracts(foundation, context, search, coefficients)

    independent = apoly_report(
        fixture=demand_atlas.fixture, context_campaign=context_campaign,
        search_campaign=search_campaign, coefficient_campaign=coefficient_run,
        requests=requests, handoffs=handoffs,
    )
    _validate_independent(independent, context, search, coefficients)

    witness_rows: dict[str, object] = {
        "context_campaign": _context_witness_payload(context_campaign),
        "raw_search_entrances": [row.to_data() for row in entrances],
        "retained_states": [row.to_data()
                            for row in search_campaign.retained_states],
        "coefficient_requests": [
            row.to_data(include_factors=True) for row in requests
        ],
        "nonlinear_handoffs": [
            row.to_data(include_trace=True) for row in handoffs
        ],
        "coefficient_dispositions": [
            row.to_data(include_target=True)
            for row in coefficient_run.dispositions
        ],
    }
    witnesses = {
        **witness_rows, "witness_sha256": stable_digest(witness_rows),
    }
    _validate_witnesses(
        witnesses, foundation, context, search, coefficients,
    )
    decision = _decision(search, coefficients)
    payload: dict[str, object] = {
        "kind": "plan19_direct_macro_affected_exchange_campaign",
        "status": _outer_status(search, coefficients),
        "manifest_sha256": manifest_report()["manifest_sha256"],
        "foundation": foundation,
        "contexts": context,
        "search": search,
        "coefficients": coefficients,
        "scientific_witnesses": witnesses,
        "independent_acceptance": independent,
        "decision": decision,
        "decision_count": 1,
        "historical_route_authority_promoted": False,
        "global_rank23_absence_claimed": False,
        "global_generation_or_completeness_claimed": False,
        "producer_started": True,
    }
    payload["report_sha256"] = stable_digest(payload)
    return payload


def check_report(
    report: Mapping[str, object] | None = None,
) -> dict[str, object]:
    """Regenerate, then strictly revalidate, the measured report.

    A serialized report is a comparison target, never an independent
    checker.  Its embedded control dictionaries and digests can all be
    repriced together, whereas the live ``apoly`` replay reconstructs the
    finite search from literal inputs.  Consequently even the supplied-report
    form first enters Environment A and regenerates the authoritative result;
    it accepts only byte-for-byte-equivalent structured data.
    """

    _apoly_reporter()  # fail before producers outside the documented runtime
    # ``steering_report`` returns its cached dictionary by reference.  A prior
    # caller may therefore have mutated that object.  A check is deliberately
    # a fresh independent replay, not a validation of cache contents.
    steering_report.cache_clear()
    regenerated = steering_report()
    if report is not None:
        supplied = dict(report)
        _require(
            supplied == regenerated,
            "supplied Plan-19 report differs from live independent replay",
        )
    complete = dict(regenerated)
    _require(
        complete.get("kind")
        == "plan19_direct_macro_affected_exchange_campaign",
        "Plan-19 check received the wrong report kind",
    )
    _bound_digest(complete, "report_sha256", "Plan-19 report")
    _require(
        complete.get("manifest_sha256") == manifest_report()["manifest_sha256"],
        "Plan-19 report belongs to another frozen manifest",
    )
    foundation = _mapping(complete.get("foundation"), "foundation report")
    context = _mapping(complete.get("contexts"), "context report")
    search = _mapping(complete.get("search"), "search report")
    coefficients = _mapping(complete.get("coefficients"),
                            "coefficient report")
    _validate_layer_contracts(foundation, context, search, coefficients)
    witnesses = _mapping(complete.get("scientific_witnesses"),
                         "scientific witnesses")
    _validate_witnesses(witnesses, foundation, context, search, coefficients)
    independent = _mapping(complete.get("independent_acceptance"),
                           "independent acceptance")
    _validate_independent(independent, context, search, coefficients)
    _require(
        complete.get("status") == _outer_status(search, coefficients)
        and complete.get("decision_count") == 1
        and complete.get("decision") == _decision(search, coefficients),
        "outer status or Plan-20 decision is not evidence-derived",
    )
    _require(
        complete.get("historical_route_authority_promoted") is False
        and complete.get("global_rank23_absence_claimed") is False
        and complete.get("global_generation_or_completeness_claimed") is False
        and complete.get("producer_started") is True,
        "Plan-19 report exceeded its scientific authority",
    )
    return complete


def _commands() -> dict[str, Callable[[], dict[str, object]]]:
    return {
        "manifest": manifest_report, "status": status_report,
        "report": steering_report, "check": check_report,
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
             "serialized Plan-19 report exceeded the frozen bound")
    print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


__all__ = [
    "APOLY_COMMAND", "APOLY_REPORT_COMMAND", "MAX_COEFFICIENT_REQUESTS",
    "MAX_RELATION_ATTEMPTS", "MAX_RELATION_DEPTH", "MAX_RETAINED_STATES",
    "MAX_TRANSIENT_WEIGHT", "PLAN19_SCHEMA_VERSION",
    "Plan19CoordinatorError", "check_report", "manifest_report",
    "status_report", "steering_report",
]
