#!/usr/bin/env python3
"""Coordinator for Plan 11's strict two-buffer ``J.1m8-2B`` program.

Producer commands are explicit.  In particular, ``status`` and ``report``
consume only the measured campaign sidecar and never start a core census,
pair/flexible compilation, sparse join, or coefficient search.
"""

from __future__ import annotations

import argparse
from collections import Counter
from collections.abc import Callable, Iterable
from itertools import combinations
import json

from plan11_records import (
    INHERITED_PLAN10_CAMPAIGN_SHA256,
    INHERITED_PLAN10_CONFIGURATION_SHA256,
    INHERITED_PLAN10_MANIFEST_ID,
    PLAN11_FAMILY,
    PLAN11_H,
    PLAN11_RESIDUAL_THRESHOLD,
    PLAN11_ROOT_COUNT,
    PLAN11_WEIGHT,
    REPEATED_PORT_STATUS,
    Plan11Manifest,
    Plan11ResourceCaps,
)
from u3_anchor import anchored_roots
from u3_branch import stable_digest
from u3_core_coefficients import (
    compile_coefficient_problem,
    verify_coefficient_problem,
)
from u3_h8_projection import FLEXIBLE_FACTOR_H8
from u3_j1m8_factors import (
    EXPECTED_ROOT0_PAIR_FACTOR_SHA256,
    PLAN11_FLEXIBLE_AUGMENTATION,
    BufferPairFactor,
    buffer_pair_factor,
    direct_buffer_pair_query,
    five_flexible_factor,
)
from u3_margin_core import widened_margin_domains
from u3_plan10 import (
    campaign_summary_report as plan10_campaign_summary_report,
    check_report as plan10_check_report,
    current_manifest as live_plan10_manifest,
    h8_inventory_report as plan10_h8_inventory_report,
    inherited_configuration_sha256 as live_plan10_configuration_sha256,
    status_report as plan10_status_report,
)
from u3_plan11_coefficients import (
    PLAN11_PARTITION,
    plan11_attempt_data,
    run_plan11_coefficient_routes,
)
from u3_plan11_core import (
    PLAN11_ACCEPTED_WEIGHTS,
    Plan11CoreCensus,
    plan11_core_census,
    verify_core_census,
)
from u3_plan11_transport import plan11_transport_report
from u3_plan11_conservation import (
    all_root_cz_conservation_report,
    literal_cz_controls_report,
)


APOLY_COMMAND = (
    "/home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly "
    "python plan11_apoly_check.py"
)
FROZEN_RESOURCE_CAPS = Plan11ResourceCaps()
PLAN10_TWO_BUFFER_AUGMENTATION = 14_246_757_470_904_831_744
PLAN10_REPEATED_PORT_AUGMENTATION = 586_040_942_026_368
PLAN10_NEAR_CORE_COUNT = 1_576_056
PLAN10_MAXIMUM_NEAR_CORE_ROOT = 5_866


class Plan11CoordinatorError(ValueError):
    """A frozen input, command interval, or integration report changed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan11CoordinatorError(message)


def _root_interval(start: int, stop: int) -> range:
    _require(
        type(start) is int
        and type(stop) is int
        and 0 <= start < stop <= PLAN11_ROOT_COUNT,
        "Plan-11 raw-root interval is malformed",
    )
    return range(start, stop)


def _root_ordinal(root: int) -> int:
    _require(
        type(root) is int and 0 <= root < PLAN11_ROOT_COUNT,
        "Plan-11 root ordinal is malformed",
    )
    return root


def current_manifest() -> Plan11Manifest:
    """Return the strict cheap Plan-11 manifest."""

    return Plan11Manifest(FROZEN_RESOURCE_CAPS)


def manifest_report() -> dict[str, object]:
    """Describe the frozen family without replaying an inherited producer."""

    manifest = current_manifest()
    return {
        "kind": "plan11_manifest_report",
        "status": "frozen",
        "manifest": manifest.to_data(),
        "active_family": PLAN11_FAMILY,
        "weight": PLAN11_WEIGHT,
        "h": PLAN11_H,
        "residual_threshold": PLAN11_RESIDUAL_THRESHOLD,
        "eligible_residual_weights": list(PLAN11_ACCEPTED_WEIGHTS),
        "repeated_port_h8": REPEATED_PORT_STATUS,
        "live_inherited_replay_performed": False,
        "producer_started": False,
    }


def phase0_report() -> dict[str, object]:
    """Replay the live Plan-10 boundary and bind Plan 11 to it exactly."""

    inherited_check = plan10_check_report()
    inherited_status = plan10_status_report()
    inherited_manifest = live_plan10_manifest()
    inherited_campaign = plan10_campaign_summary_report()
    inherited_configuration = live_plan10_configuration_sha256()
    h8 = plan10_h8_inventory_report()

    _require(
        inherited_manifest.manifest_id == INHERITED_PLAN10_MANIFEST_ID
        and inherited_campaign["campaign_id"]
        == INHERITED_PLAN10_CAMPAIGN_SHA256
        and inherited_configuration == INHERITED_PLAN10_CONFIGURATION_SHA256,
        "Plan-10 manifest/campaign/configuration binding changed",
    )
    _require(
        inherited_check["status"] == "passed"
        and inherited_status["status"] == "complete"
        and inherited_status["result"]
        == "fixed_anchor_J1m7_family_exactly_empty"
        and inherited_campaign["exact_j1m7_miss"] is True
        and inherited_campaign["support_word_count"] == 0
        and inherited_campaign["expanded_mathematical_counts"][
            "near_core_count"
        ] == PLAN10_NEAR_CORE_COUNT
        and inherited_campaign["maximum_near_core_root"]["root_ordinal"]
        == PLAN10_MAXIMUM_NEAR_CORE_ROOT,
        "Plan-10 terminal theorem or threshold-12 bridge changed",
    )
    mode_population = h8["mode_population"]
    profile_marginals = h8["two_buffer_by_zero_profile_multiset"]
    _require(
        mode_population["two_buffer"] == PLAN10_TWO_BUFFER_AUGMENTATION
        and mode_population["repeated_port"]
        == PLAN10_REPEATED_PORT_AUGMENTATION
        and len(profile_marginals) == 10
        and sum(profile_marginals) == PLAN10_TWO_BUFFER_AUGMENTATION
        and h8["h8_full_mask_solver_launched"] is False,
        "Plan-10 separated h=8 projection changed",
    )
    transport = plan11_transport_report()
    _require(
        transport["root_count"] == PLAN11_ROOT_COUNT
        and transport["complete_decorated_states_transportable"] is True
        and transport["partial_core_intervals_transportable"] is False
        and transport["execution_counters_transportable"] is False,
        "Plan-11 decorated transport boundary changed",
    )
    return {
        "kind": "plan11_phase0_replay",
        "status": "complete",
        "manifest": current_manifest().to_data(),
        "plan10": {
            "manifest_id": inherited_manifest.manifest_id,
            "campaign_sha256": inherited_campaign["campaign_id"],
            "configuration_sha256": inherited_configuration,
            "result": inherited_status["result"],
            "near_core_count": PLAN10_NEAR_CORE_COUNT,
            "maximum_near_core_root": inherited_campaign[
                "maximum_near_core_root"
            ],
        },
        "h8_projection": {
            "two_buffer_augmentation": mode_population["two_buffer"],
            "repeated_port_augmentation": mode_population["repeated_port"],
            "two_buffer_profile_marginals": list(profile_marginals),
            "root_rows_sha256": h8["root_rows_sha256"],
            "special_profile_rows_sha256": h8[
                "special_profile_rows_sha256"
            ],
            "full_mask_solver_launched": False,
        },
        "transport": transport,
        "active_family": PLAN11_FAMILY,
        "repeated_port_h8": REPEATED_PORT_STATUS,
        "apoly": {
            "command": APOLY_COMMAND,
            "mode": "read_only_optional_independent_checker",
            "neighbour_repository_writes_allowed": False,
        },
    }


def _census_row(census: Plan11CoreCensus) -> dict[str, object]:
    histogram = dict(census.residual_weight_histogram)
    weight_nu = {
        f"{weight}:{nu_c}": count
        for weight, nu_c, count in census.weight_nu_c_histogram
    }
    return {
        "root_ordinal": census.root_ordinal,
        "problem_sha256": census.problem_sha256,
        "total_core_count": census.total_core_count,
        "processed_core_count": census.processed_core_count,
        "visited_leaf_count": census.visited_leaf_count,
        "permanent_pruned_core_count": census.permanent_pruned_core_count,
        "retained_core_count": census.retained_core_count,
        "bucket_count": census.bucket_count,
        "residual_weight_histogram": dict(sorted(histogram.items())),
        "weight_nu_c_histogram": weight_nu,
        "transitions": census.transitions,
        "census_sha256": census.census_sha256,
        "first_bucket": (
            None
            if not census.buckets
            else {
                "bucket_sha256": census.buckets[0].bucket_sha256,
                "first_ordinal": census.buckets[0].first_ordinal,
                "first_columns": list(census.buckets[0].first_columns),
                "multiplicity": census.buckets[0].multiplicity,
            }
        ),
    }


def core_census_report(start: int = 0, stop: int = 1) -> dict[str, object]:
    """Run complete threshold-18 censuses for an explicit raw-root range."""

    rows = []
    totals: Counter[str] = Counter()
    weight_histogram: Counter[int] = Counter()
    weight_nu_histogram: Counter[tuple[int, int]] = Counter()
    for ordinal in _root_interval(start, stop):
        census = plan11_core_census(ordinal)
        verify_core_census(ordinal, census)
        if ordinal == 0:
            _require(
                dict(census.residual_weight_histogram)
                == {12: 48, 16: 3_152, 18: 1_584}
                and dict(
                    ((weight, nu_c), count)
                    for weight, nu_c, count in census.weight_nu_c_histogram
                ) == {(12, 0): 48, (16, 1): 3_152, (18, 2): 1_584},
                "root-0 threshold-18 census changed",
            )
        if ordinal == 300:
            _require(
                census.retained_core_count == census.bucket_count == 0,
                "root 300 is no longer empty through residual weight 18",
            )
        row = _census_row(census)
        rows.append(row)
        for field in (
            "total_core_count",
            "processed_core_count",
            "visited_leaf_count",
            "permanent_pruned_core_count",
            "retained_core_count",
            "bucket_count",
            "transitions",
        ):
            totals[field] += row[field]  # type: ignore[arg-type]
        weight_histogram.update(dict(census.residual_weight_histogram))
        weight_nu_histogram.update({
            (weight, nu_c): count
            for weight, nu_c, count in census.weight_nu_c_histogram
        })
    return {
        "kind": "plan11_threshold18_core_census",
        "manifest_id": current_manifest().manifest_id,
        "root_interval": [start, stop],
        "completed_root_count": stop - start,
        "rows": rows,
        "aggregates": {
            **dict(totals),
            "residual_weight_histogram": dict(sorted(weight_histogram.items())),
            "weight_nu_c_histogram": {
                f"{weight}:{nu_c}": count
                for (weight, nu_c), count in sorted(weight_nu_histogram.items())
            },
        },
        "pair_or_flexible_solver_started": False,
        "all_root_claimed": start == 0 and stop == PLAN11_ROOT_COUNT,
    }


def _pair_size_histogram(factor: BufferPairFactor) -> Counter[str]:
    left = Counter(item.mask_size for item in factor.left_buffers)
    right = Counter(item.mask_size for item in factor.right_buffers)
    output: Counter[str] = Counter()
    for first, left_count in left.items():
        for second, right_count in right.items():
            key = "+".join(map(str, sorted((first, second))))
            output[key] += left_count * right_count
    return output


def pair_compiler_report(root: int = 0) -> dict[str, object]:
    """Compile every unordered distinct-goal pair factor of one root."""

    ordinal = _root_ordinal(root)
    anchored = anchored_roots()[ordinal]
    factors = tuple(
        buffer_pair_factor(ordinal, pair)
        for pair in combinations(anchored.unmatched_goals, 2)
    )
    _require(len(factors) == 78, "root pair compiler did not emit 78 goal pairs")
    first = factors[0]
    queried = first.query(0)
    direct = direct_buffer_pair_query(
        first, 0, max_pair_checks=first.pair_count,
    )
    _require(queried == direct, "indexed/direct zero-XOR pair query changed")

    pair_sizes: Counter[str] = Counter()
    profiles: Counter[tuple[int, int, int, int]] = Counter()
    for factor in factors:
        pair_sizes.update(_pair_size_histogram(factor))
        profiles.update(dict(factor.profile_augmentation))
    compiler_sha256 = stable_digest({
        "schema": "plan11_root_pair_compiler_v1",
        "root_ordinal": ordinal,
        "goal_pairs": [
            [list(factor.goals), factor.pair_only_sha256]
            for factor in factors
        ],
    })
    if ordinal == 0:
        _require(
            first.pair_only_sha256 == EXPECTED_ROOT0_PAIR_FACTOR_SHA256,
            "frozen root-0 pair-only digest changed",
        )
    return {
        "kind": "plan11_buffer_pair_compiler",
        "manifest_id": current_manifest().manifest_id,
        "root_ordinal": ordinal,
        "root_sha256": anchored.root_sha256,
        "goal_pair_count": len(factors),
        "pair_augmentation": sum(factor.pair_count for factor in factors),
        "pair_size_histogram": dict(sorted(pair_sizes.items())),
        "profile_multiset_augmentation": {
            ":".join(map(str, key)): value
            for key, value in sorted(profiles.items())
        },
        "pair_compiler_sha256": compiler_sha256,
        "first_goal_pair": list(first.goals),
        "first_pair_only_sha256": first.pair_only_sha256,
        "zero_xor_bucket_count": len(queried),
        "zero_xor_multiplicity": sum(item.multiplicity for item in queried),
        "direct_indexed_zero_xor_agree": True,
        "distinct_goal_rule_enforced": True,
        "equal_overlap_and_cancellation_allowed": True,
        "joint_C_times_Z_augmentation_claimed": False,
        "joint_conservation_command": "python u3_plan11.py conservation",
        "old_plan10_special_profile_digest_relabelled": False,
    }


def _positive_flexible_demands(factor) -> tuple[tuple[int, object], ...]:
    """Choose six guaranteed literal 0..5-weight syndromes and query them."""

    singleton_choices = []
    used_cells: set[int] = set()
    for domain in factor.domains:
        chosen = next(
            option for option in domain.options
            if option.junk_mask.bit_count() == 1
            and (option.junk_mask.bit_length() - 1) not in used_cells
        )
        used_cells.add(chosen.junk_mask.bit_length() - 1)
        singleton_choices.append(chosen)
    syndromes = [0]
    value = 0
    for option in singleton_choices:
        value ^= option.junk_mask
        syndromes.append(value)
    rows = []
    for expected_weight, syndrome in enumerate(syndromes):
        bucket = factor.query(syndrome)
        _require(
            syndrome.bit_count() == expected_weight and bucket is not None,
            "five-flexible factor lost a guaranteed syndrome",
        )
        rows.append((expected_weight, bucket))
    return tuple(rows)


def flexible_compiler_report(root: int = 0) -> dict[str, object]:
    """Compile one canonical five-goal full factor and exact query controls."""

    ordinal = _root_ordinal(root)
    anchored = anchored_roots()[ordinal]
    goals = anchored.unmatched_goals[:5]
    factor = five_flexible_factor(ordinal, goals)
    positives = _positive_flexible_demands(factor)
    _require(
        factor.augmentation == factor.plan11_augmentation
        == PLAN11_FLEXIBLE_AUGMENTATION == FLEXIBLE_FACTOR_H8,
        "five-flexible 25^5 augmentation changed",
    )
    return {
        "kind": "plan11_five_flexible_compiler",
        "manifest_id": current_manifest().manifest_id,
        "root_ordinal": ordinal,
        "root_sha256": anchored.root_sha256,
        "goals": list(goals),
        "factor_sha256": factor.factor_sha256,
        "augmentation": factor.augmentation,
        "full_syndrome_weight_range": [0, 1, 2, 3, 4, 5],
        "demanded_even_weights": list(factor.even_demands.allowed_weights),
        "positive_query_controls": [
            {
                "weight": weight,
                "syndrome": bucket.syndrome,
                "solution_count": bucket.solution_count,
                "first_witness": list(bucket.first_witness),
            }
            for weight, bucket in positives
        ],
        "full_factor_not_replaced_by_even_view": True,
        "full_materialization_performed": False,
    }


def _unsupported_coefficient_control() -> tuple[object, dict[str, object]]:
    root = anchored_roots()[0]
    domains = widened_margin_domains()
    goals = root.unmatched_goals
    nonlinear = tuple(sorted(
        next(
            choice.column
            for choice in domains[goal].nonlinear_choices
            if choice.profile == "222"
        )
        for goal in goals[:8]
    ))
    flexible = tuple(sorted(
        next(
            choice.column
            for choice in domains[goal].flexible_choices
            if choice.profile != "111"
        )
        for goal in goals[8:]
    ))
    problem = verify_coefficient_problem(compile_coefficient_problem(
        root.seed_indices,
        nonlinear,
        flexible,
        require_support=False,
    ))
    routes = run_plan11_coefficient_routes(
        problem,
        maximum_rational_assignments=1,
        allow_unsupported_control=True,
    )
    witness_sha256 = stable_digest({
        "schema": "plan11_unsupported_8_plus_5_control_v1",
        "root_sha256": root.root_sha256,
        "word": list(problem.word),
    })
    attempt = plan11_attempt_data(
        problem,
        routes,
        manifest_id=current_manifest().manifest_id,
        support_witness_sha256=witness_sha256,
        concrete_preimage_sha256=stable_digest({
            "schema": "plan11_unsupported_control_preimage_v1",
            "word": list(problem.word),
        }),
        root_sha256=root.root_sha256,
        allow_unsupported_control=True,
    )
    _require(
        problem.completion_partition == PLAN11_PARTITION
        and problem.ratio_count == 24
        and tuple(item.route for item in routes) == ("affine_separator",)
        and routes[0].outcome == "negative"
        and attempt["unsupported_control"] is True
        and attempt["general_rational_unsat_claimed"] is False,
        "Plan-11 unsupported 8+5 coefficient control changed",
    )
    return problem, attempt


def coefficient_report(
    support_words: Iterable[object] = (),
) -> dict[str, object]:
    """Run the named 8+5 control and route only literal verified supports."""

    control_problem, control_attempt = _unsupported_coefficient_control()
    real_attempts = []
    seen_preimages: set[str] = set()
    for item in support_words:
        retained = getattr(item, "retained_word_samples", None)
        if type(retained) is tuple:
            samples = retained
        elif hasattr(item, "witness"):
            samples = (item,)
        else:
            # Compatibility with an already materialized canonical-word
            # wrapper: its literal witnesses remain concrete preimages.
            provenance = getattr(item, "provenance", None)
            _require(
                type(provenance) is tuple,
                "real coefficient input lacks retained concrete samples",
            )
            samples = provenance
        for sample in samples:
            witness = getattr(sample, "witness", sample)
            preimage = witness.provenance_sha256
            if preimage in seen_preimages:
                continue
            seen_preimages.add(preimage)
            root = anchored_roots()[witness.root_ordinal]
            nonlinear = tuple(sorted(
                witness.core_columns + witness.buffer_columns
            ))
            flexible = tuple(sorted(witness.flexible_columns))
            problem = verify_coefficient_problem(compile_coefficient_problem(
                root.seed_indices,
                nonlinear,
                flexible,
                require_support=True,
            ))
            routes = run_plan11_coefficient_routes(
                problem,
                maximum_rational_assignments=(
                    current_manifest().resource_caps.maximum_coefficient_attempts
                ),
            )
            real_attempts.append(plan11_attempt_data(
                problem,
                routes,
                manifest_id=current_manifest().manifest_id,
                support_witness_sha256=witness.provenance_sha256,
                concrete_preimage_sha256=preimage,
                root_sha256=root.root_sha256,
            ))
    outcomes = Counter(attempt["outcome"] for attempt in real_attempts)
    return {
        "kind": "plan11_coefficient_report",
        "manifest_id": current_manifest().manifest_id,
        "completion_partition": list(control_problem.completion_partition),
        "ratio_count": control_problem.ratio_count,
        "control": {
            "name": "unsupported_8_plus_5_negative_control",
            "attempt": control_attempt,
            "scientific_support_word": False,
            "family_negative_claimed": False,
        },
        "real_coefficient_attempt_count": len(real_attempts),
        "real_attempt_outcomes": dict(sorted(outcomes.items())),
        "real_attempts": real_attempts,
        "real_attempt_status": (
            "not_started_no_verified_support_supplied"
            if not real_attempts else "literal_verified_supports_routed"
        ),
        "real_attempts_require_verified_GF2_support": True,
        "finite_miss_implies_general_rational_empty": False,
        "one_preimage_negative_classifies_compressed_bucket": False,
    }


# Campaign, atlas, cheap status/report, and CLI functions are appended after
# the campaign API is imported below.  Keeping the producers above independent
# also makes their focused integration tests easy to mock.


def _campaign_root_ordinal(result: object) -> int:
    ordinal = getattr(result, "root_ordinal", None)
    if ordinal is None:
        census = getattr(result, "census", None)
        ordinal = getattr(census, "root_ordinal", None)
    _require(
        type(ordinal) is int and 0 <= ordinal < PLAN11_ROOT_COUNT,
        "campaign result does not name a canonical root",
    )
    return ordinal


def _campaign_support_result(result: object):
    converter = getattr(result, "to_support_result", None)
    _require(
        callable(converter) and bool(getattr(result, "complete", False)),
        "only a complete root campaign can enter the strict attrition atlas",
    )
    return converter(current_manifest())


def pilot_report(start: int = 0, stop: int = 1) -> dict[str, object]:
    """Run outcome-blind root-local pilots for an explicit raw-root range."""

    _root_interval(start, stop)
    from u3_plan11_campaign import (
        campaign_summary_report as summarize_campaign,
        run_root_pilot,
    )

    results = tuple(run_root_pilot(ordinal) for ordinal in range(start, stop))
    roots = tuple(_campaign_root_ordinal(result) for result in results)
    _require(roots == tuple(range(start, stop)),
             "pilot results were reordered or returned foreign roots")
    rows = [summarize_campaign(result) for result in results]
    return {
        "kind": "plan11_two_buffer_pilot",
        "manifest_id": current_manifest().manifest_id,
        "root_interval": [start, stop],
        "completed_root_count": sum(
            bool(getattr(result, "complete", False)) for result in results
        ),
        "frontier_root_ordinals": [
            root for root, result in zip(roots, results)
            if not bool(getattr(result, "complete", False))
        ],
        "rows": rows,
        "all_root_claimed": (
            start == 0
            and stop == PLAN11_ROOT_COUNT
            and all(bool(getattr(result, "complete", False))
                    for result in results)
        ),
        "partial_bucket_execution_counts_transportable": False,
        "caps_are_mathematical_misses": False,
    }


def _documented_root300_evidence():
    """Load the measured root-300 sidecar; this never launches a producer."""

    from u3_plan11_campaign import documented_root300_pilot

    return documented_root300_pilot()


def campaign_summary_report() -> dict[str, object]:
    """Return the measured current campaign state without starting a run."""

    import u3_plan11_campaign as campaign_module

    evidence = _documented_root300_evidence()
    summary = campaign_module.campaign_summary_report(evidence)
    root0_loader = getattr(campaign_module, "documented_root0_pilot", None)
    root0 = None if not callable(root0_loader) else root0_loader()
    representative_loader = getattr(
        campaign_module, "documented_representative_pilots", None,
    )
    representatives = (
        None if not callable(representative_loader)
        else representative_loader()
    )
    return {
        "kind": "plan11_current_campaign_summary",
        "status": "measured_pilot_only",
        "manifest_id": current_manifest().manifest_id,
        "documented_pilot": summary,
        "documented_root0_full_join": root0,
        "documented_representative_pilots": representatives,
        "completed_raw_root_count": (
            1 + int(root0 is not None)
            + (0 if representatives is None else len(representatives["rows"]))
        ),
        "required_raw_root_count": PLAN11_ROOT_COUNT,
        "representative_campaign_started": False,
        "representative_campaign_complete": False,
        "family_miss_claimed": False,
        "final_campaign_constants_guessed": False,
        "repeated_port_h8": REPEATED_PORT_STATUS,
    }


def atlas_report(start: int = 300, stop: int = 301) -> dict[str, object]:
    """Build the strict atlas for complete selected pilots.

    Native aggregate-bucket frontiers remain campaign frontiers.  They are
    never forged into concrete-core intervals merely to satisfy an atlas
    codec.
    """

    _root_interval(start, stop)
    from u3_plan11_atlas import (
        atlas_summary,
        build_plan11_atlas,
        build_plan11_steering,
    )
    from u3_plan11_campaign import (
        campaign_summary_report as summarize_campaign,
        run_root_pilot,
    )

    campaigns = tuple(run_root_pilot(root) for root in range(start, stop))
    summaries = [summarize_campaign(result) for result in campaigns]
    incomplete = tuple(
        _campaign_root_ordinal(result) for result in campaigns
        if not bool(getattr(result, "complete", False))
    )
    if incomplete:
        return {
            "kind": "plan11_atlas_report",
            "manifest_id": current_manifest().manifest_id,
            "root_interval": [start, stop],
            "status": "campaign_frontier",
            "frontier_root_ordinals": list(incomplete),
            "campaign_rows": summaries,
            "atlas": None,
            "reason": (
                "aggregate bucket frontiers remain native campaign records; "
                "no incomplete root is promoted into an exact atlas result"
            ),
            "decision": "continue_two_buffer_backend",
            "scientific_miss_claimed": False,
        }
    records = tuple(_campaign_support_result(result) for result in campaigns)
    atlas = build_plan11_atlas(records)
    roots = tuple(range(start, stop))
    steering = build_plan11_steering(
        current_manifest(), atlas,
    )
    return {
        "kind": "plan11_atlas_report",
        "manifest_id": current_manifest().manifest_id,
        "root_interval": [start, stop],
        "status": "complete_selected_pilots",
        "frontier_root_ordinals": [],
        "campaign_rows": summaries,
        "atlas": atlas.to_data(),
        "atlas_summary": atlas_summary(atlas),
        "steering": steering.to_data(),
        "scientific_miss_claimed": (
            steering.coverage_kind == "complete_j1m8_2b"
            and steering.decision
            in {"verified_rational_two_buffer_miss", "prefer_repeated_port_h8"}
        ),
    }


def _current_read_only_evidence() -> tuple[dict[str, object], object, object]:
    """Build the measured pilot atlas/decision without invoking a producer."""

    from u3_plan11_atlas import build_plan11_atlas, build_plan11_steering
    from u3_plan11_campaign import campaign_summary_report as summarize_campaign

    campaign = _documented_root300_evidence()
    summary = summarize_campaign(campaign)
    record = _campaign_support_result(campaign)
    _require(record.work_unit.root_ordinal == 300,
             "documented current pilot is no longer root 300")
    atlas = build_plan11_atlas((record,))
    steering = build_plan11_steering(
        current_manifest(), atlas,
    )
    _require(
        steering.decision == "continue_two_buffer_coverage"
        and steering.coverage_kind == "pilot",
        "current one-root evidence was promoted beyond its coverage",
    )
    return summary, atlas, steering


def status_report() -> dict[str, object]:
    """Report measured implementation state without running any producer."""

    campaign, atlas, steering = _current_read_only_evidence()
    from u3_plan11_campaign import (
        documented_representative_pilots,
        documented_root0_pilot,
    )
    root0 = documented_root0_pilot()
    representative_pilots = documented_representative_pilots()
    return {
        "kind": "plan11_status",
        "status": "pilot_complete_campaign_pending",
        "result": "no_scientific_miss_inferred",
        "manifest_id": current_manifest().manifest_id,
        "active_family": PLAN11_FAMILY,
        "active_h": PLAN11_H,
        "weight": PLAN11_WEIGHT,
        "residual_threshold": PLAN11_RESIDUAL_THRESHOLD,
        "eligible_residual_weights": list(PLAN11_ACCEPTED_WEIGHTS),
        "phase0": "implemented_and_replayable",
        "threshold18_core_engine": "implemented",
        "pair_compiler": "implemented_lossless_query_factor",
        "flexible_compiler": "implemented_full_25_power_5_factor",
        "sparse_convolution": "implemented",
        "campaign": campaign,
        "documented_root0_full_join": root0,
        "documented_representative_pilots": representative_pilots,
        "campaign_complete": False,
        "covered_raw_root_count": 2 + len(representative_pilots["rows"]),
        "required_raw_root_count": PLAN11_ROOT_COUNT,
        "GF2_support_word_count_on_complete_family": None,
        "retained_witness_sample_count_is_exact_support_count": False,
        "coefficient_router": "implemented_8_plus_5_support_gated",
        "atlas_level_counts_for_documented_pilot": dict(atlas.level_counts),
        "steering_decision": steering.decision,
        "next_action": "run_outcome_blind_representative_two_buffer_campaign",
        "repeated_port_h8": REPEATED_PORT_STATUS,
        "producer_started_by_status": False,
    }


def steering_report() -> dict[str, object]:
    """Emit exactly one evidence-bound current decision, read-only."""

    from u3_plan11_atlas import atlas_summary
    from u3_plan11_campaign import (
        documented_representative_pilots,
        documented_root0_pilot,
    )

    campaign, atlas, steering = _current_read_only_evidence()
    payload: dict[str, object] = {
        "kind": "plan11_report",
        "status": "pilot_complete_campaign_pending",
        "manifest": current_manifest().to_data(),
        "inherited_plan10": {
            "manifest_id": INHERITED_PLAN10_MANIFEST_ID,
            "campaign_sha256": INHERITED_PLAN10_CAMPAIGN_SHA256,
            "configuration_sha256": INHERITED_PLAN10_CONFIGURATION_SHA256,
            "live_replay_performed_this_call": False,
        },
        "campaign": campaign,
        "documented_root0_full_join": documented_root0_pilot(),
        "documented_representative_pilots": (
            documented_representative_pilots()
        ),
        "atlas": atlas.to_data(),
        "atlas_summary": atlas_summary(atlas),
        "coefficient_router": {
            "partition": list(PLAN11_PARTITION),
            "real_attempts_in_documented_pilot": 0,
            "unsupported_negative_control_is_scientific_evidence": False,
        },
        "steering": steering.to_data(),
        "decision_count": 1,
        "scientific_miss_claimed": False,
        "representative_campaign_started": False,
        "repeated_port_h8": REPEATED_PORT_STATUS,
        "producer_started_by_report": False,
    }
    payload["report_sha256"] = stable_digest(payload)
    return payload


# Natural programmatic alias for the CLI spelling.
report = steering_report


def check_report() -> dict[str, object]:
    """Run bounded integration controls and name every skipped large pass."""

    phase0 = phase0_report()
    manifest = current_manifest()
    _require(
        Plan11Manifest.from_data(manifest.to_data()) == manifest,
        "Plan-11 manifest failed its strict codec",
    )
    core300 = core_census_report(300, 301)
    pairs = pair_compiler_report(0)
    flexible = flexible_compiler_report(0)
    coefficients = coefficient_report()
    current = status_report()
    _require(
        core300["rows"][0]["retained_core_count"] == 0
        and pairs["direct_indexed_zero_xor_agree"] is True
        and flexible["augmentation"] == 25**5
        and coefficients["completion_partition"] == [8, 5]
        and current["steering_decision"] == "continue_two_buffer_coverage",
        "Plan-11 bounded integration controls changed",
    )
    return {
        "kind": "plan11_check",
        "status": "passed",
        "manifest": manifest.to_data(),
        "phase0": phase0,
        "root300": core300["rows"][0],
        "pair_compiler_sha256": pairs["pair_compiler_sha256"],
        "flexible_factor_sha256": flexible["factor_sha256"],
        "coefficient_partition": coefficients["completion_partition"],
        "current_steering_decision": current["steering_decision"],
        "all_root_threshold18_census_performed": False,
        "representative_campaign_performed": False,
        "all_root_campaign_performed": False,
        "repeated_port_h8_started": False,
    }


def conservation_report() -> dict[str, object]:
    """Run the exact all-root augmentation bridge and literal C/Z controls."""

    global_report = all_root_cz_conservation_report()
    controls = literal_cz_controls_report()
    _require(
        global_report["two_buffer_augmentation"]
        == PLAN10_TWO_BUFFER_AUGMENTATION
        and controls["status"] == "passed",
        "Plan-11 C x Z conservation bridge changed",
    )
    payload: dict[str, object] = {
        "kind": "plan11_conservation_report",
        "status": "passed",
        "all_root": global_report,
        "literal_controls": controls,
        "support_claimed": False,
    }
    payload["report_sha256"] = stable_digest(payload)
    return payload


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command",
        nargs="?",
        default="status",
        choices=(
            "phase0",
            "check",
            "manifest",
            "core-census",
            "pair-compiler",
            "conservation",
            "flexible-compiler",
            "pilot",
            "campaign-summary",
            "coefficients",
            "atlas",
            "report",
            "status",
        ),
    )
    parser.add_argument(
        "--start", type=int, default=0,
        help="first raw root for core-census, pilot, or atlas",
    )
    parser.add_argument(
        "--stop", type=int, default=1,
        help="exclusive raw-root bound for core-census, pilot, or atlas",
    )
    parser.add_argument(
        "--root", type=int, default=0,
        help="root ordinal for pair-compiler or flexible-compiler",
    )
    return parser


def main() -> None:
    args = _parser().parse_args()
    commands: dict[str, Callable[[], dict[str, object]]] = {
        "phase0": phase0_report,
        "check": check_report,
        "manifest": manifest_report,
        "core-census": lambda: core_census_report(args.start, args.stop),
        "pair-compiler": lambda: pair_compiler_report(args.root),
        "conservation": conservation_report,
        "flexible-compiler": lambda: flexible_compiler_report(args.root),
        "pilot": lambda: pilot_report(args.start, args.stop),
        "campaign-summary": campaign_summary_report,
        "coefficients": coefficient_report,
        "atlas": lambda: atlas_report(args.start, args.stop),
        "report": steering_report,
        "status": status_report,
    }
    print(json.dumps(
        commands[args.command](), sort_keys=True, indent=2, ensure_ascii=True,
    ))


if __name__ == "__main__":
    main()


__all__ = [
    "APOLY_COMMAND",
    "FROZEN_RESOURCE_CAPS",
    "PLAN10_MAXIMUM_NEAR_CORE_ROOT",
    "PLAN10_NEAR_CORE_COUNT",
    "PLAN10_REPEATED_PORT_AUGMENTATION",
    "PLAN10_TWO_BUFFER_AUGMENTATION",
    "Plan11CoordinatorError",
    "atlas_report",
    "campaign_summary_report",
    "conservation_report",
    "check_report",
    "coefficient_report",
    "core_census_report",
    "current_manifest",
    "flexible_compiler_report",
    "main",
    "manifest_report",
    "pair_compiler_report",
    "phase0_report",
    "pilot_report",
    "report",
    "status_report",
    "steering_report",
]
