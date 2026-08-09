#!/usr/bin/env python3
"""Optimization-safe acceptance gates for Plan-5 Phase-2 PROP v2."""

from __future__ import annotations

from copy import deepcopy
from dataclasses import replace
from hashlib import sha256
import json
import os
from pathlib import Path
from random import Random
import stat
import subprocess
from tempfile import TemporaryDirectory

import gadget_prop as gadget_prop_module
from brent import naive_decomposition, strassen_decomposition
from exact_linalg import BaseRing, Q, Z
from gadget_prop import (
    GadgetAtom,
    GadgetEvaluationCertificate,
    GadgetHub,
    GadgetHubFeed,
    GadgetKronecker,
    GadgetParallel,
    GadgetPropError,
    GadgetRewrite,
    IMPLEMENTED_REWRITE_KINDS,
    MAX_PROP_AST_DEPTH,
    MAX_PROP_VALIDATION_WORK,
    PROP_SOUNDNESS_THEOREM_V1_TAG,
    PROP_SOUNDNESS_THEOREM_V2_TAG,
    distribution_inverse_rewrite,
    evaluate_gadget_expression,
    evaluation_certificate,
    expression_resource_profile,
    expression_space,
    hub_augmented_residual,
    hub_closure_profile,
    hub_collapse_rewrite,
    hub_expand_rewrite,
    hub_feed,
    kronecker_left_collect_rewrite,
    kronecker_left_distribution_rewrite,
    kronecker_right_collect_rewrite,
    kronecker_right_distribution_rewrite,
    linear_cost,
    multiplication_cost,
)
from tensor_scheme import MatrixFormat, RankOneTerm, Tensor
from validate_claims import (
    validate_evidence_registry,
    validate_finding_domains,
    validate_review_registry,
)
from p5_phase7_checks import (
    EXPECTED_NORMATIVE_ROWS_SHA256 as PHASE7_TAXONOMY_ROWS_SHA256,
    validate_live_unsigned_phase7_successor,
)
from verification import require, require_rejected


ROOT = Path(__file__).resolve().parent
REPORT_PATH = ROOT / "evidence" / "p5-phase-2-prop-signature.json"
REPORT_SHA256 = "1cbf800f45157b051fd8bb21a81c5f85f9a822600865e7aa7aa1e50112088be3"
MAX_PHASE2_REPORT_BYTES = 64 * 1024
MAX_PHASE2_JSON_INTEGER_DIGITS = 20
MAX_PHASE2_JSON_DEPTH = 32
MAX_PHASE2_JSON_NODES = 4096
FORMAT_111 = MatrixFormat(1, 1, 1)
FORMAT_222 = MatrixFormat(2, 2, 2)
RANDOM_SEED = 0x503502
RANDOM_FIXTURE_COUNT_PER_DIRECTION = 24


class Phase2VerificationError(ValueError):
    """A Phase-2 report or bounded input is malformed."""


def _p2_require(condition: bool, message: str) -> None:
    if not condition:
        raise Phase2VerificationError(message)


def _algorithm_expression() -> GadgetParallel:
    decomposition = strassen_decomposition(Q)
    return GadgetParallel(tuple(
        GadgetAtom(FORMAT_222, term, f"S{index + 1}")
        for index, term in enumerate(decomposition.terms)
    ))


def _require_coefficientwise_equal(
    left: Tensor, right: Tensor, label: str
) -> None:
    require(left.space == right.space, f"{label}: tensor spaces differ")
    require(left.dense_coefficients() == right.dense_coefficients(),
            f"{label}: a tensor coefficient changed")


def _closed_feeds(
    expression: GadgetParallel | GadgetAtom | GadgetHub | GadgetKronecker,
    side: str,
    endpoint_slot: int,
    prefix: str,
    *,
    characteristic_two: bool = False,
) -> tuple[GadgetHubFeed, GadgetHubFeed]:
    negative = 1 if characteristic_two else -1
    return (
        hub_feed(expression, side, endpoint_slot, 1, f"{prefix}-positive"),
        hub_feed(expression, side, endpoint_slot, negative, f"{prefix}-negative"),
    )


def _check_hub_signature() -> dict[str, object]:
    strassen = _algorithm_expression()
    decomposition = strassen_decomposition(Q)
    base_tensor = evaluate_gadget_expression(strassen)
    side_cases = (("A", 0), ("B", 1), ("C", 2))
    side_profiles: dict[str, dict[str, object]] = {}
    for side, producer_slot in side_cases:
        feeds = _closed_feeds(
            strassen, side, producer_slot, f"Strassen-{side}"
        )
        expansion = hub_expand_rewrite(
            strassen, side, producer_slot, feeds,
            f"Strassen_{side}_actual_factor_hub",
        )
        require(type(expansion.target) is GadgetHub,
                f"{side}-hub expansion did not build canonical syntax")
        hub = expansion.target
        side_index = {"A": 0, "B": 1, "C": 2}[side]
        actual_factor = decomposition.terms[producer_slot].factors[side_index]
        require(hub.producer_factor == actual_factor,
                f"{side}-hub is not bound to its named Strassen factor")
        require(all(feed.companion_factors == tuple(
                    decomposition.terms[feed.endpoint_slot].factors[index]
                    for index in range(3) if index != side_index)
                    for feed in hub.feeds),
                f"{side}-hub feeds are not bound to actual companion contexts")
        profile = hub_closure_profile(hub)
        expected_linear = profile["producer_factor_support"] - 1 + len(feeds)
        require(profile["closed_coefficientwise"] is True
                and profile["augmented_residual_nonzero_coefficients"] == 0
                and profile["projected_residual_nonzero_coefficients"] == 0
                and profile["hub_multiplicative_cost"] == 0
                and profile["hub_linear_cost"] == expected_linear,
                f"{side}-hub closure or incidence-derived costs changed")
        require(multiplication_cost(hub) == multiplication_cost(strassen) == 7
                and expansion.cost_effect == 0
                and expansion.linear_cost_effect == expected_linear,
                f"{side}-hub changed complete multiplicative cost")
        _require_coefficientwise_equal(
            evaluate_gadget_expression(hub), base_tensor,
            f"{side}-hub feed-modified evaluation",
        )
        collapse = hub_collapse_rewrite(hub)
        require(collapse.target == strassen and collapse.cost_effect == 0
                and collapse.linear_cost_effect == -expected_linear,
                f"{side}-hub collapse did not invert signed incidence costs")
        require(expansion.to_data()["soundness_theorem"]
                == PROP_SOUNDNESS_THEOREM_V2_TAG,
                "hub rewrite did not bind the v2 theorem")
        side_profiles[side] = profile

    # The named R1 analog uses S1's actual A factor, not a free side vector.
    r1 = hub_expand_rewrite(
        strassen, "A", 0, _closed_feeds(strassen, "A", 0, "R1-S1"),
        "R1_analog_on_actual_S1_A_factor",
    )
    require(type(r1.target) is GadgetHub
            and tuple(str(value) for value in r1.target.producer_factor)
            == ("1", "0", "0", "1"),
            "R1 analog lost the actual named S1 A factor")
    require(tuple(feed.endpoint_slot for feed in r1.target.feeds) == (0, 0),
            "R1 analog feeds are not actual S1 endpoint occurrences")

    # Exact counterexample mandated by P5A2-MATH-002: the scalar coefficients
    # cancel on the side, but distinct companion contexts leave two augmented
    # tensor coefficients, so construction must reject it.
    space = FORMAT_222.tensor_space(Q)
    e0 = (1, 0, 0, 0)
    e1 = (0, 1, 0, 0)
    c0 = (1, 0, 0, 0)
    counterexample = GadgetParallel((
        GadgetAtom(FORMAT_222, RankOneTerm(space, (e0, e0, c0)), "producer_b0"),
        GadgetAtom(FORMAT_222, RankOneTerm(space, (e1, e1, c0)), "endpoint_b1"),
    ))
    bad_feeds = (
        hub_feed(counterexample, "A", 0, 1, "distinct-b-positive"),
        hub_feed(counterexample, "A", 1, -1, "distinct-b-negative"),
    )
    require(Q.add(bad_feeds[0].coefficient, bad_feeds[1].coefficient) == Q.zero,
            "counterexample coefficients do not cancel in the side space")
    bad_residual = hub_augmented_residual(counterexample, "A", bad_feeds)
    require(len(bad_residual.entries) == 2,
            "distinct-companion mutation does not have two nonzero residuals")
    require_rejected(
        lambda: GadgetHub(
            counterexample, "A", 0,
            counterexample.operands[0].term.factors[0],
            bad_feeds, bad_residual, "side_zero_tensor_nonzero",
        ),
        label="side-vector-zero but augmented-tensor-nonzero hub",
        error=GadgetPropError,
    )
    require_rejected(
        lambda: hub_expand_rewrite(
            counterexample, "A", 0, bad_feeds,
            "side_zero_tensor_nonzero_factory",
        ),
        label="factory rejects full augmented residual",
        error=GadgetPropError,
    )

    first = r1.target
    nested = hub_expand_rewrite(
        first, "B", 0, _closed_feeds(first, "B", 0, "nested-B"),
        "nested_real_B_factor",
    ).target
    require(type(nested) is GadgetHub and linear_cost(nested) > linear_cost(first),
            "nested hub did not bind its current canonical presentation")
    _require_coefficientwise_equal(
        evaluate_gadget_expression(nested), base_tensor,
        "nested feed-modified hub evaluation",
    )

    fixed = strassen.operands[2]
    composed_base = GadgetKronecker(strassen, fixed)
    composed_hub = GadgetKronecker(first, fixed)
    require(multiplication_cost(composed_hub) == multiplication_cost(composed_base)
            and linear_cost(composed_hub) > linear_cost(composed_base),
            "hub incidence cost did not propagate through Kronecker")
    _require_coefficientwise_equal(
        evaluate_gadget_expression(composed_hub),
        evaluate_gadget_expression(composed_base),
        "hub nested inside Kronecker",
    )
    outer = hub_expand_rewrite(
        composed_base, "A", 0,
        _closed_feeds(composed_base, "A", 0, "Kronecker-outer"),
        "hub_on_Kronecker_composite",
    )
    require(outer.cost_effect == 0 and outer.linear_cost_effect > 0,
            "Kronecker-composite hub has wrong signed costs")
    _require_coefficientwise_equal(
        evaluate_gadget_expression(outer.source),
        evaluate_gadget_expression(outer.target),
        "hub expanded on Kronecker composite",
    )

    # Valid exact-ring coverage includes characteristic two, where +1=-1.
    ring_profiles: dict[str, int] = {}
    for ring in (Q, Z, BaseRing.prime_field(2), BaseRing.prime_field(3)):
        atom = GadgetAtom(
            FORMAT_111, naive_decomposition(FORMAT_111, ring).terms[0],
            f"unit-{ring.label}",
        )
        feeds = _closed_feeds(
            atom, "A", 0, f"ring-{ring.label}",
            characteristic_two=ring.characteristic == 2,
        )
        hub = hub_expand_rewrite(atom, "A", 0, feeds, f"hub-{ring.label}").target
        require(type(hub) is GadgetHub
                and hub_closure_profile(hub)["closed_coefficientwise"] is True,
                f"valid {ring.label} hub failed")
        ring_profiles[ring.label] = hub.hub_linear_cost

    return {
        "declared_sides": list(side_profiles),
        "side_profiles": side_profiles,
        "named_r1_producer_factor": ["1", "0", "0", "1"],
        "named_r1_feed_endpoint_slots": [0, 0],
        "side_zero_tensor_nonzero_mutation_residual_coefficients": 2,
        "nested_hub_depth_tested": 2,
        "Kronecker_contexts_tested": ["inner-left", "outer-composite"],
        "valid_ring_linear_costs": ring_profiles,
        "all_hub_multiplicative_effects_coefficientwise_zero": True,
    }


def _check_nested_hub_complexity() -> dict[str, object]:
    """Deterministically exclude the former recursive 2^depth rebuild path."""

    atom = GadgetAtom(
        FORMAT_111,
        naive_decomposition(FORMAT_111, Q).terms[0],
        "complexity-unit",
    )
    shared = GadgetParallel((atom, atom))
    shared_profile = expression_resource_profile(shared)
    require(
        shared_profile["ast_node_count"] == 3
        and shared_profile["multiplicative_cost"] == 2,
        "shared DAG occurrences were not independently charged",
    )
    _require_coefficientwise_equal(
        evaluate_gadget_expression(shared),
        atom.term.expand().scale(2),
        "shared DAG occurrence evaluation",
    )
    corrupted_child = GadgetAtom(
        FORMAT_111,
        naive_decomposition(FORMAT_111, Q).terms[0],
        "shared-corruption-child",
    )
    corrupted_shared = GadgetParallel((corrupted_child, corrupted_child))
    object.__setattr__(
        corrupted_child,
        "term",
        RankOneTerm(corrupted_child.term.space, ((0,), (1,), (1,))),
    )
    require_rejected(
        lambda: evaluate_gadget_expression(corrupted_shared),
        label="post-init-corrupted shared DAG child",
        error=GadgetPropError,
    )
    feeds = _closed_feeds(atom, "A", 0, "complexity")
    witness = hub_augmented_residual(atom, "A", feeds)
    names = (
        "_validate_expression_tree_with_decomposition",
        "_canonicalize_hub_node",
        "_apply_hub_feeds_to_decomposition",
        "_expression_decomposition_unchecked",
    )
    originals = {
        name: getattr(gadget_prop_module, name) for name in names
    }
    counts = {name: 0 for name in names}
    validation_name = "_validate_expression_tree_with_decomposition"
    local_name = "_canonicalize_hub_node"
    presentation_name = "_apply_hub_feeds_to_decomposition"
    unchecked_name = "_expression_decomposition_unchecked"
    validation_bound = MAX_PROP_AST_DEPTH + 8
    local_bound = MAX_PROP_AST_DEPTH * MAX_PROP_AST_DEPTH
    call_bounds = {
        validation_name: validation_bound,
        local_name: local_bound,
        presentation_name: local_bound,
        unchecked_name: 0,
    }

    def counted(name: str):
        original = originals[name]

        def wrapper(*args: object, **kwargs: object) -> object:
            counts[name] += 1
            _p2_require(
                counts[name] <= call_bounds[name],
                f"nested-hub {name} exceeded its deterministic call ceiling",
            )
            return original(*args, **kwargs)

        return wrapper

    final_hub: GadgetHub | None = None
    construction_counts: dict[str, int] = {}
    profile_delta: dict[str, int] = {}
    evaluation_delta: dict[str, int] = {}
    profile: dict[str, object] = {}
    try:
        for name in names:
            setattr(gadget_prop_module, name, counted(name))

        expression: GadgetAtom | GadgetHub = atom
        direct_levels = MAX_PROP_AST_DEPTH - 2
        for level in range(direct_levels):
            expression = GadgetHub(
                expression,
                "A",
                0,
                atom.term.factors[0],
                feeds,
                witness,
                f"complexity-direct-{level}",
            )

        final_feeds = _closed_feeds(
            expression, "A", 0, "complexity-boundary"
        )
        final_rewrite = hub_expand_rewrite(
            expression,
            "A",
            0,
            final_feeds,
            "complexity-supported-depth-boundary",
        )
        require(type(final_rewrite.target) is GadgetHub,
                "complexity boundary expansion did not produce a hub")
        final_hub = final_rewrite.target
        construction_counts = dict(counts)

        before_profile = dict(counts)
        profile = expression_resource_profile(final_hub)
        profile_delta = {
            name: counts[name] - before_profile[name] for name in names
        }

        before_evaluation = dict(counts)
        evaluated = evaluate_gadget_expression(final_hub)
        evaluation_delta = {
            name: counts[name] - before_evaluation[name] for name in names
        }
        _require_coefficientwise_equal(
            evaluated,
            atom.term.expand(),
            "supported-depth nested-hub evaluation",
        )
    finally:
        for name, original in originals.items():
            setattr(gadget_prop_module, name, original)

    require(final_hub is not None, "complexity fixture did not reach its boundary")
    hub_levels = MAX_PROP_AST_DEPTH - 1
    require(
        construction_counts[validation_name] <= validation_bound
        and construction_counts[local_name] <= local_bound
        and construction_counts[presentation_name] <= local_bound
        and construction_counts[unchecked_name] == 0,
        "nested-hub construction exceeded its deterministic polynomial bound",
    )
    require(
        profile_delta == {
            validation_name: 1,
            local_name: hub_levels,
            presentation_name: hub_levels,
            unchecked_name: 0,
        }
        and evaluation_delta == {
            validation_name: 1,
            local_name: hub_levels,
            presentation_name: hub_levels,
            unchecked_name: 0,
        },
        "nested-hub public validation/evaluation was not one postorder pass",
    )
    require(
        profile["ast_node_count"] == MAX_PROP_AST_DEPTH
        and profile["ast_depth"] == MAX_PROP_AST_DEPTH
        and profile["evaluation_work"] == 1 + 4 * hub_levels
        and profile["validation_work"] == 1 + 8 * hub_levels
        and profile["validation_work_ceiling"] == MAX_PROP_VALIDATION_WORK,
        "nested-hub depth/work accounting is not exact",
    )
    require_rejected(
        lambda: GadgetHub(
            final_hub,
            "A",
            0,
            atom.term.factors[0],
            feeds,
            witness,
            "complexity-over-depth-boundary",
        ),
        label="hub beyond the supported AST-depth boundary",
        error=GadgetPropError,
    )
    return {
        "supported_ast_depth": MAX_PROP_AST_DEPTH,
        "nested_hub_levels": hub_levels,
        "shared_dag_occurrences_charged": 2,
        "construction_call_counts": construction_counts,
        "construction_call_bounds": call_bounds,
        "single_profile_call_counts": profile_delta,
        "single_evaluation_call_counts": evaluation_delta,
        "resource_profile": {
            "ast_node_count": profile["ast_node_count"],
            "ast_depth": profile["ast_depth"],
            "evaluation_work": profile["evaluation_work"],
            "validation_work": profile["validation_work"],
            "validation_work_ceiling": profile["validation_work_ceiling"],
        },
        "over_depth_boundary_rejected": True,
        "wall_clock_used_as_gate": False,
    }


def _random_hub(expression: GadgetAtom, fixture_index: int) -> GadgetHub:
    side = ("A", "B", "C")[fixture_index % 3]
    feeds = _closed_feeds(expression, side, 0, f"random-{fixture_index}")
    result = hub_expand_rewrite(
        expression, side, 0, feeds, f"random_fixture_hub_{fixture_index}"
    ).target
    require(type(result) is GadgetHub, "random fixture hub construction failed")
    return result


def _check_distribution_collect_round_trips() -> dict[str, object]:
    strassen = _algorithm_expression()
    random = Random(RANDOM_SEED)
    direction_counts = {"left": 0, "right": 0}
    hub_bearing = 0
    for fixture_index in range(RANDOM_FIXTURE_COUNT_PER_DIRECTION):
        width = random.randint(2, 5)
        selected = tuple(
            strassen.operands[random.randrange(len(strassen.operands))]
            for _ in range(width)
        )
        fixed = strassen.operands[random.randrange(len(strassen.operands))]
        if fixture_index % 3 == 0:
            fixed = _random_hub(fixed, fixture_index)
            hub_bearing += 2
        parallel = GadgetParallel(selected)
        left_distribution = kronecker_left_distribution_rewrite(parallel, fixed)
        left_collect = kronecker_left_collect_rewrite(left_distribution.target)
        require(left_collect == distribution_inverse_rewrite(left_distribution)
                and left_collect.source == left_distribution.target
                and left_collect.target == left_distribution.source,
                "left collect-after-distribute did not round-trip exactly")
        require(distribution_inverse_rewrite(left_collect).target
                == left_collect.source,
                "left distribute-after-collect did not round-trip exactly")
        require(left_distribution.cost_effect == left_collect.cost_effect == 0
                and left_distribution.linear_cost_effect
                == -left_collect.linear_cost_effect,
                "left formal inverse did not negate tracked costs")
        direction_counts["left"] += 1

        right_distribution = kronecker_right_distribution_rewrite(fixed, parallel)
        right_collect = kronecker_right_collect_rewrite(right_distribution.target)
        require(right_collect == distribution_inverse_rewrite(right_distribution)
                and right_collect.source == right_distribution.target
                and right_collect.target == right_distribution.source,
                "right collect-after-distribute did not round-trip exactly")
        require(distribution_inverse_rewrite(right_collect).target
                == right_collect.source,
                "right distribute-after-collect did not round-trip exactly")
        require(right_distribution.cost_effect == right_collect.cost_effect == 0
                and right_distribution.linear_cost_effect
                == -right_collect.linear_cost_effect,
                "right formal inverse did not negate tracked costs")
        direction_counts["right"] += 1

    sample = kronecker_left_distribution_rewrite(
        GadgetParallel(strassen.operands[:2]), strassen.operands[2]
    )
    require_rejected(
        lambda: GadgetRewrite(
            sample.target, sample.source, sample.rewrite_kind,
            "hostile legacy reverse", sample.generator_witness,
        ),
        label="legacy distribution kind remains directed",
        error=GadgetPropError,
    )
    require_rejected(sample.reverse,
                     label="legacy distribution reverse API remains directed",
                     error=GadgetPropError)
    mismatched = GadgetParallel((
        GadgetKronecker(strassen.operands[0], strassen.operands[2]),
        GadgetKronecker(strassen.operands[1], strassen.operands[3]),
    ))
    require_rejected(
        lambda: kronecker_left_collect_rewrite(mismatched),
        label="collect with mismatched fixed factor", error=GadgetPropError,
    )
    hub_free_profile = expression_resource_profile(strassen)
    hub_free_evaluation = evaluation_certificate(strassen).to_data()
    hub_free_rewrite = sample.to_data()
    require("linear_cost" not in hub_free_profile
            and set(hub_free_evaluation) == {
                "kind", "matrix_format", "coefficient_ring",
                "multiplicative_cost", "evaluation_exact", "soundness_theorem",
            }
            and hub_free_evaluation["soundness_theorem"]
            == PROP_SOUNDNESS_THEOREM_V1_TAG
            and set(hub_free_rewrite) == {
                "kind", "rewrite_kind", "provenance", "generator_witness_type",
                "source_cost", "target_cost", "cost_effect", "well_typed",
                "evaluation_sound", "soundness_theorem",
            }
            and hub_free_rewrite["soundness_theorem"]
            == PROP_SOUNDNESS_THEOREM_V1_TAG,
            "hub-free v1 serialization/resource shapes changed")
    return {
        "seed": RANDOM_SEED,
        "fixture_count_per_direction": RANDOM_FIXTURE_COUNT_PER_DIRECTION,
        "direction_counts": direction_counts,
        "hub_bearing_directional_fixtures": hub_bearing,
        "exact_endpoint_round_trips": sum(direction_counts.values()),
        "legacy_distribution_direction_preserved": True,
    }


def _fresh_r1_rewrite() -> GadgetRewrite:
    expression = _algorithm_expression()
    return hub_expand_rewrite(
        expression, "A", 0, _closed_feeds(expression, "A", 0, "fresh-R1"),
        "fresh_R1",
    )


def _check_v2_boundary_revalidation() -> dict[str, object]:
    rewrite = _fresh_r1_rewrite()
    hub = rewrite.target
    require(type(hub) is GadgetHub, "fresh corruption fixture lacks a hub")
    expression = hub.body
    corrupt_feeds = (
        hub_feed(expression, "A", 0, 1, "cache-positive"),
        hub_feed(expression, "A", 1, -1, "cache-negative"),
    )
    object.__setattr__(hub, "feeds", corrupt_feeds)
    require_rejected(rewrite.to_data,
                     label="post-init hub closure-cache corruption serialization",
                     error=GadgetPropError)

    certificate_rewrite = _fresh_r1_rewrite()
    certificate_hub = certificate_rewrite.target
    require(type(certificate_hub) is GadgetHub, "certificate fixture lacks a hub")
    certificate = evaluation_certificate(certificate_hub)
    object.__setattr__(certificate_hub, "feeds", (
        hub_feed(certificate_hub.body, "A", 0, 1, "cert-positive"),
        hub_feed(certificate_hub.body, "A", 1, -1, "cert-negative"),
    ))
    require_rejected(certificate.to_data,
                     label="corrupted hub evaluation certificate serialization",
                     error=GadgetPropError)

    strassen = _algorithm_expression()
    distribution = kronecker_left_distribution_rewrite(
        GadgetParallel(strassen.operands[:2]), strassen.operands[2]
    )
    object.__setattr__(distribution, "generator_witness", None)
    require_rejected(
        lambda: distribution_inverse_rewrite(distribution),
        label="distribution witness smuggling", error=GadgetPropError,
    )
    malformed_provenance = kronecker_right_distribution_rewrite(
        strassen.operands[2], GadgetParallel(strassen.operands[:2])
    )
    object.__setattr__(malformed_provenance, "provenance", None)
    require_rejected(
        lambda: distribution_inverse_rewrite(malformed_provenance),
        label="distribution provenance smuggling", error=GadgetPropError,
    )

    canonical = _fresh_r1_rewrite().target
    require(type(canonical) is GadgetHub, "canonical shell fixture lacks hub")
    foreign_companions = hub_feed(
        canonical.body, "A", 1, 1, "foreign-context"
    ).companion_factors
    corrupted_witness = Tensor(
        canonical.augmented_closure_witness.space,
        {canonical.augmented_closure_witness.space.coordinates()[0]: Q.one},
    )

    class DerivedString(str):
        pass

    for action, label in (
        (lambda: GadgetHub(
            canonical.body, [], canonical.producer_slot,  # type: ignore[arg-type]
            canonical.producer_factor, canonical.feeds,
            canonical.augmented_closure_witness, canonical.label,
        ), "unhashable hub side"),
        (lambda: replace(canonical, side=DerivedString("A")),
         "string-subclass hub side"),
        (lambda: replace(canonical, label=DerivedString("derived")),
         "string-subclass hub label"),
        (lambda: replace(canonical, producer_factor=(1, 1, 0, 0)),
         "unrelated producer factor"),
        (lambda: GadgetHub(
            canonical.body, canonical.side, canonical.producer_slot,
            canonical.producer_factor, list(canonical.feeds),  # type: ignore[arg-type]
            canonical.augmented_closure_witness, canonical.label,
        ), "non-tuple hub feed shell"),
        (lambda: replace(
            canonical,
            feeds=(replace(canonical.feeds[0], feed_id=DerivedString("bad")),)
            + canonical.feeds[1:],
        ), "feed-ID string subclass"),
        (lambda: replace(
            canonical,
            feeds=(replace(
                canonical.feeds[0],
                companion_factors=foreign_companions,
            ),) + canonical.feeds[1:],
        ), "corrupted explicit companion context"),
        (lambda: replace(
            canonical,
            augmented_closure_witness=Tensor.zero(
                FORMAT_222.tensor_space(Q)
            ),
        ), "wrong-space augmented closure witness"),
        (lambda: replace(
            canonical, augmented_closure_witness=corrupted_witness
        ), "corrupted augmented closure coefficient"),
    ):
        require_rejected(action, label=label, error=GadgetPropError)

    corrupted_body = _algorithm_expression()
    valid_for_body = hub_expand_rewrite(
        corrupted_body, "A", 0,
        _closed_feeds(corrupted_body, "A", 0, "corrupted-body"),
        "corrupted_body_hub",
    ).target
    require(type(valid_for_body) is GadgetHub, "body fixture lacks hub")
    object.__setattr__(corrupted_body, "operands", corrupted_body.operands[:-1])
    require_rejected(
        lambda: GadgetHub(
            corrupted_body, "A", 0, valid_for_body.producer_factor,
            valid_for_body.feeds, valid_for_body.augmented_closure_witness,
            "reject_corrupted_body",
        ),
        label="hub construction around post-init-corrupted child",
        error=GadgetPropError,
    )
    return {
        "rewrite_serialization_revalidates_full_tree": True,
        "evaluation_serialization_revalidates_full_tree": True,
        "distribution_inverse_revalidates_witness_and_provenance": True,
        "canonical_hub_shell_mutations_rejected": 10,
    }


def _duplicate_rejecting_object(
    pairs: list[tuple[str, object]],
) -> dict[str, object]:
    output: dict[str, object] = {}
    for key, value in pairs:
        if key in output:
            raise Phase2VerificationError(
                f"duplicate JSON object key in Phase-2 report: {key!r}"
            )
        output[key] = value
    return output


def _parse_bounded_int(token: str) -> int:
    digits = token[1:] if token.startswith("-") else token
    if len(digits) > MAX_PHASE2_JSON_INTEGER_DIGITS:
        raise Phase2VerificationError("Phase-2 report integer exceeds digit cap")
    try:
        return int(token)
    except ValueError as exc:
        raise Phase2VerificationError("malformed Phase-2 report integer") from exc


def _reject_float(token: str) -> object:
    raise Phase2VerificationError(
        f"floating JSON number is forbidden in Phase-2 report: {token!r}"
    )


def _reject_constant(token: str) -> object:
    raise Phase2VerificationError(
        f"nonfinite JSON number is forbidden in Phase-2 report: {token!r}"
    )


def _validate_json_tree(value: object) -> None:
    nodes = 0

    def visit(item: object, depth: int) -> None:
        nonlocal nodes
        nodes += 1
        _p2_require(nodes <= MAX_PHASE2_JSON_NODES,
                    "Phase-2 report exceeds JSON node cap")
        _p2_require(depth <= MAX_PHASE2_JSON_DEPTH,
                    "Phase-2 report exceeds JSON nesting cap")
        if type(item) is dict:
            for key, child in item.items():  # type: ignore[union-attr]
                _p2_require(type(key) is str,
                            "Phase-2 report object key is not an exact string")
                visit(child, depth + 1)
        elif type(item) is list:
            for child in item:  # type: ignore[union-attr]
                visit(child, depth + 1)
        else:
            _p2_require(type(item) in (str, int, bool) or item is None,
                        "Phase-2 report contains a forbidden JSON scalar type")

    visit(value, 0)


def _bounded_regular_bytes(path: Path) -> bytes:
    _p2_require(isinstance(path, Path), "Phase-2 report path must be a Path")
    try:
        metadata = path.lstat()
    except OSError as exc:
        raise Phase2VerificationError(
            f"could not inspect Phase-2 report {path}"
        ) from exc
    _p2_require(stat.S_ISREG(metadata.st_mode),
                "Phase-2 report must be a regular non-symlink file")
    _p2_require(metadata.st_size <= MAX_PHASE2_REPORT_BYTES,
                "Phase-2 report exceeds its byte cap")
    flags = os.O_RDONLY | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOFOLLOW", 0)
    try:
        descriptor = os.open(path, flags)
    except OSError as exc:
        raise Phase2VerificationError(f"could not open Phase-2 report {path}") from exc
    try:
        opened = os.fstat(descriptor)
        _p2_require(stat.S_ISREG(opened.st_mode),
                    "opened Phase-2 report is not a regular file")
        _p2_require(opened.st_size <= MAX_PHASE2_REPORT_BYTES,
                    "opened Phase-2 report exceeds its byte cap")
        chunks: list[bytes] = []
        count = 0
        while count <= MAX_PHASE2_REPORT_BYTES:
            chunk = os.read(
                descriptor, min(65_536, MAX_PHASE2_REPORT_BYTES + 1 - count)
            )
            if not chunk:
                break
            chunks.append(chunk)
            count += len(chunk)
        _p2_require(count <= MAX_PHASE2_REPORT_BYTES,
                    "Phase-2 report exceeds its byte cap")
        return b"".join(chunks)
    except OSError as exc:
        raise Phase2VerificationError(f"could not read Phase-2 report {path}") from exc
    finally:
        os.close(descriptor)


def load_phase2_report(path: Path = REPORT_PATH) -> dict[str, object]:
    try:
        payload = _bounded_regular_bytes(path)
        data = json.loads(
            payload.decode("utf-8", errors="strict"),
            object_pairs_hook=_duplicate_rejecting_object,
            parse_int=_parse_bounded_int,
            parse_float=_reject_float,
            parse_constant=_reject_constant,
        )
        _validate_json_tree(data)
    except Phase2VerificationError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError,
            TypeError, ValueError) as exc:
        raise Phase2VerificationError(
            f"could not decode Phase-2 report {path} as strict bounded JSON"
        ) from exc
    _p2_require(type(data) is dict, "Phase-2 report root must be an object")
    return data


def _strict_report_match(actual: object, expected: object, path: str = "$") -> None:
    _p2_require(type(actual) is type(expected),
                f"Phase-2 report type differs at {path}")
    if type(expected) is dict:
        actual_dict = actual  # type: ignore[assignment]
        expected_dict = expected  # type: ignore[assignment]
        _p2_require(set(actual_dict) == set(expected_dict),  # type: ignore[arg-type]
                    f"Phase-2 report keys differ at {path}")
        for key in expected_dict:  # type: ignore[union-attr]
            _strict_report_match(
                actual_dict[key], expected_dict[key], f"{path}.{key}"  # type: ignore[index]
            )
    elif type(expected) is list:
        actual_list = actual  # type: ignore[assignment]
        expected_list = expected  # type: ignore[assignment]
        _p2_require(len(actual_list) == len(expected_list),  # type: ignore[arg-type]
                    f"Phase-2 report list length differs at {path}")
        for index, (actual_item, expected_item) in enumerate(
            zip(actual_list, expected_list)  # type: ignore[arg-type]
        ):
            _strict_report_match(actual_item, expected_item, f"{path}[{index}]")
    else:
        _p2_require(actual == expected, f"Phase-2 report value differs at {path}")


def _check_report_loader_mutations(expected: dict[str, object]) -> dict[str, object]:
    for label, fixture in (
        ("boolean substituted for integer", {**deepcopy(expected), "phase": True}),
        ("float substituted for integer", {**deepcopy(expected), "phase": 2.0}),
        ("missing root key", {key: value for key, value in deepcopy(expected).items()
                              if key != "phase"}),
        ("extra root key", {**deepcopy(expected), "extra": 0}),
    ):
        require_rejected(
            lambda fixture=fixture: _strict_report_match(fixture, expected),
            label=label, error=Phase2VerificationError,
        )
    with TemporaryDirectory() as directory:
        root = Path(directory)

        def rejected(name: str, payload: bytes, label: str) -> None:
            path = root / name
            path.write_bytes(payload)
            require_rejected(lambda: load_phase2_report(path), label=label,
                             error=Phase2VerificationError)

        rejected("duplicate.json", b'{"phase":2,"phase":2}',
                 "duplicate object key")
        rejected("float.json", b'{"phase":2.0}', "floating JSON number")
        rejected("nonfinite.json", b'{"phase":NaN}', "nonfinite JSON number")
        rejected("integer.json", b'{"phase":' + b"1" * 21 + b'}',
                 "overlong JSON integer")
        rejected("utf8.json", b"\xff", "invalid UTF-8")
        rejected("malformed.json", b"{", "malformed JSON")
        rejected("deep.json", b'{"x":' + b"[" * 40 + b"0" + b"]" * 40 + b"}",
                 "deeply nested JSON")

        boundary = root / "boundary.json"
        boundary.write_bytes(b"{}" + b" " * (MAX_PHASE2_REPORT_BYTES - 2))
        require(load_phase2_report(boundary) == {},
                "exact byte-cap boundary report was not read safely")
        oversized = root / "oversized.json"
        with oversized.open("wb") as stream:
            stream.seek(MAX_PHASE2_REPORT_BYTES)
            stream.write(b"x")
        require_rejected(lambda: load_phase2_report(oversized),
                         label="oversized report", error=Phase2VerificationError)
        require_rejected(lambda: load_phase2_report(root),
                         label="directory report", error=Phase2VerificationError)
        require_rejected(lambda: load_phase2_report(root / "missing.json"),
                         label="missing report", error=Phase2VerificationError)
        target = root / "target.json"
        target.write_bytes(b"{}")
        if hasattr(os, "symlink"):
            link = root / "link.json"
            os.symlink(target, link)
            require_rejected(lambda: load_phase2_report(link),
                             label="symlink report", error=Phase2VerificationError)
        if hasattr(os, "mkfifo"):
            fifo = root / "fifo.json"
            os.mkfifo(fifo)
            require_rejected(lambda: load_phase2_report(fifo),
                             label="FIFO report", error=Phase2VerificationError)
    return {
        "maximum_bytes": MAX_PHASE2_REPORT_BYTES,
        "maximum_integer_digits": MAX_PHASE2_JSON_INTEGER_DIGITS,
        "maximum_nesting_depth": MAX_PHASE2_JSON_DEPTH,
        "maximum_json_nodes": MAX_PHASE2_JSON_NODES,
        "regular_non_symlink_file_required": True,
        "duplicate_keys_rejected": True,
        "exact_recursive_type_and_key_schema": True,
        "mutations": [
            "duplicate", "boolean/integer", "float/integer", "nonfinite",
            "missing", "extra", "deep nesting", "byte boundary", "oversized",
            "symlink", "directory", "FIFO",
        ],
    }


def _check_proof_and_scope() -> dict[str, object]:
    proof = (ROOT / "gadget_prop.md").read_text(encoding="utf-8")
    for required in (
        PROP_SOUNDNESS_THEOREM_V1_TAG,
        PROP_SOUNDNESS_THEOREM_V2_TAG,
        "RR-P4-PROP-KERNEL-COMPLETENESS", "RR-P4-COHERENCE",
    ):
        require(required in proof, f"PROP v2 proof omitted {required!r}")
    normalized = " ".join(proof.lower().split())
    for required in (
        "actual selected factor", "explicit companion factors",
        "formal hub coordinate", "full augmented tensor residual",
        "induction on hub-nesting depth", "coefficientwise bilinearity",
        "left distribution and left collect", "right distribution and right collect",
        "not a diagram move", "discharges no part of plan-5 phase 5",
        "remain **open**", "no topology", "interchange law",
    ):
        require(required in normalized, f"PROP v2 proof omitted {required!r}")
    taxonomy = json.loads((ROOT / "registry_taxonomy.json").read_text(encoding="utf-8"))
    rows = {row["id"]: row for row in taxonomy["normative_rows"]}
    for row_id in ("RR-P4-PROP-KERNEL-COMPLETENESS", "RR-P4-COHERENCE"):
        require(rows[row_id]["status"] == "OPEN"
                and rows[row_id]["role"] == "maximal_parent",
                f"{row_id} was promoted by signature completion")
    return {
        "v1_tag_retained": PROP_SOUNDNESS_THEOREM_V1_TAG,
        "v2_tag": PROP_SOUNDNESS_THEOREM_V2_TAG,
        "fixtures_are_proof": False,
        "open_parent_rows": [
            "RR-P4-PROP-KERNEL-COMPLETENESS", "RR-P4-COHERENCE",
        ],
        "forbidden_promotions": [
            "topology", "interchange", "kernel completeness", "coherence",
        ],
    }


def _expected_report(
    hub_report: dict[str, object], collect_report: dict[str, object],
    boundary_report: dict[str, object], loader_report: dict[str, object],
    proof_report: dict[str, object], complexity_report: dict[str, object],
) -> dict[str, object]:
    return {
        "schema_version": 2,
        "deliverable_id": "P5A-PROP-SIGNATURE",
        "phase": 2,
        "implementation_state": "implemented_pending_independent_rereview",
        "review_state": "round_2_math_clear_engineering_not_clear",
        "scope": "typed gadget PROP signature completion; evaluation soundness only",
        "implemented_rewrite_kinds": list(IMPLEMENTED_REWRITE_KINDS),
        "hub_signature": hub_report,
        "nested_hub_complexity": complexity_report,
        "distribution_collect": collect_report,
        "public_boundary_revalidation": boundary_report,
        "strict_report_contract": loader_report,
        "foundational_theorem": proof_report,
        "r1_analog": {
            "expression": "declared rational <2,2,2> seven-slot Strassen expression",
            "producer": "S1 ordered slot 0 actual A factor (1,0,0,1)",
            "feed_endpoints": ["S1:+1", "S1:-1"],
            "expressible": True,
            "non_claim": (
                "API expressibility is not a diagram move and discharges no part "
                "of Plan-5 Phase 5."
            ),
        },
        "cost_contract": {
            "complete_expressions_remain_positive_multiplicative_cost": True,
            "each_hub_multiplicative_cost": 0,
            "linear_cost_formula": "(|support(actual producer factor)| - 1) + feed_count",
            "feed_count_is_real_bound_incidence_count": True,
            "signed_expand_collapse_effects_recorded": True,
        },
        "closed_mathematics_findings": [
            "P5A2-MATH-001", "P5A2-MATH-002",
        ],
        "open_engineering_findings": [
            "P5A2-ENG-001", "P5A2-ENG-002", "P5A2-ENG-003",
            "P5A2-ENG-004", "P5A2-ENG-005",
        ],
        "artifacts": [
            "gadget_prop.py", "gadget_prop.md", "p5_phase2_checks.py",
            "evidence/p5-phase-2-prop-signature.json",
            "reviews/p5-phase-2-math-1.md", "reviews/p5-phase-2-eng-1.md",
            "reviews/p5-phase-2-math-2.md", "reviews/p5-phase-2-eng-2.md",
        ],
    }


def _check_report(expected: dict[str, object]) -> None:
    payload = _bounded_regular_bytes(REPORT_PATH)
    require(sha256(payload).hexdigest() == REPORT_SHA256,
            "Phase-2 pre-review report digest changed")
    report = load_phase2_report(REPORT_PATH)
    _strict_report_match(report, expected)


def _check_lifecycle() -> None:
    reviews = json.loads((ROOT / "reviews/reviews.json").read_text(encoding="utf-8"))
    domains = json.loads((ROOT / "reviews/finding-domains.json").read_text(encoding="utf-8"))
    taxonomy = json.loads(
        (ROOT / "registry_taxonomy.json").read_text(encoding="utf-8"))
    review_index = validate_review_registry(reviews)
    validate_finding_domains(domains, reviews, maximum_phase=2)
    require(review_index["P5A-P2-MATH-1"] == {
        "id": "P5A-P2-MATH-1", "phase": 2,
        "role": "mathematics_scope", "reviewer": "/root/phase2_math_review",
        "outcome": "not_clear",
        "counts": {"blockers": 1, "majors": 1, "minors": 0},
        "reviewed_deliverables": ["P5A-PROP-SIGNATURE"],
        "findings": ["P5A2-MATH-001", "P5A2-MATH-002"], "closes": [],
    }, "round-1 mathematics review was not registered exactly")
    require(review_index["P5A-P2-ENG-1"] == {
        "id": "P5A-P2-ENG-1", "phase": 2,
        "role": "engineering", "reviewer": "/root/phase2_eng_review",
        "outcome": "not_clear",
        "counts": {"blockers": 0, "majors": 2, "minors": 2},
        "reviewed_deliverables": ["P5A-PROP-SIGNATURE"],
        "findings": [
            "P5A2-ENG-001", "P5A2-ENG-002", "P5A2-ENG-003", "P5A2-ENG-004",
        ], "closes": [],
    }, "round-1 engineering review was not registered exactly")
    require(review_index["P5A-P2-MATH-2"] == {
        "id": "P5A-P2-MATH-2", "phase": 2,
        "role": "mathematics_scope", "reviewer": "/root/phase2_math_review",
        "outcome": "clear",
        "counts": {"blockers": 0, "majors": 0, "minors": 0},
        "reviewed_deliverables": ["P5A-PROP-SIGNATURE"],
        "findings": [], "closes": ["P5A2-MATH-001", "P5A2-MATH-002"],
    }, "round-2 mathematics CLEAR review was not registered exactly")
    require(review_index["P5A-P2-ENG-2"] == {
        "id": "P5A-P2-ENG-2", "phase": 2,
        "role": "engineering", "reviewer": "/root/phase2_eng_review",
        "outcome": "not_clear",
        "counts": {"blockers": 0, "majors": 1, "minors": 0},
        "reviewed_deliverables": ["P5A-PROP-SIGNATURE"],
        "findings": ["P5A2-ENG-005"], "closes": [],
    }, "round-2 engineering NOT CLEAR review was not registered exactly")
    require(review_index["P5A-P2-MATH-3"] == {
        "id": "P5A-P2-MATH-3", "phase": 2,
        "role": "mathematics_scope", "reviewer": "/root/phase2_math_review",
        "outcome": "clear",
        "counts": {"blockers": 0, "majors": 0, "minors": 0},
        "reviewed_deliverables": ["P5A-PROP-SIGNATURE"],
        "findings": [], "closes": [],
    }, "round-3 mathematics CLEAR review was not registered exactly")
    require(review_index["P5A-P2-ENG-3"] == {
        "id": "P5A-P2-ENG-3", "phase": 2,
        "role": "engineering", "reviewer": "/root/phase2_eng_final_review",
        "outcome": "clear",
        "counts": {"blockers": 0, "majors": 0, "minors": 0},
        "reviewed_deliverables": ["P5A-PROP-SIGNATURE"],
        "findings": [], "closes": [
            "P5A2-ENG-001", "P5A2-ENG-002", "P5A2-ENG-003",
            "P5A2-ENG-004", "P5A2-ENG-005",
        ],
    }, "round-3 engineering CLEAR review was not registered exactly")
    phase2_events = [{
        "sequence": 42, "event": "opened", "phase": 2,
        "role": "mathematics_scope",
        "reviewed_deliverables": ["P5A-PROP-SIGNATURE"],
        "review_id": "P5A-P2-MATH-1",
        "finding_ids": ["P5A2-MATH-001", "P5A2-MATH-002"],
        "disposition": "open",
    }, {
        "sequence": 43, "event": "opened", "phase": 2,
        "role": "engineering",
        "reviewed_deliverables": ["P5A-PROP-SIGNATURE"],
        "review_id": "P5A-P2-ENG-1",
        "finding_ids": [
            "P5A2-ENG-001", "P5A2-ENG-002", "P5A2-ENG-003", "P5A2-ENG-004",
        ],
        "disposition": "open",
    }, {
        "sequence": 44, "event": "closed", "phase": 2,
        "role": "mathematics_scope",
        "reviewed_deliverables": ["P5A-PROP-SIGNATURE"],
        "review_id": "P5A-P2-MATH-2",
        "finding_ids": ["P5A2-MATH-001", "P5A2-MATH-002"],
        "disposition": "closed",
    }, {
        "sequence": 45, "event": "opened", "phase": 2,
        "role": "engineering",
        "reviewed_deliverables": ["P5A-PROP-SIGNATURE"],
        "review_id": "P5A-P2-ENG-2",
        "finding_ids": ["P5A2-ENG-005"],
        "disposition": "open",
    }, {
        "sequence": 46, "event": "closed", "phase": 2,
        "role": "engineering",
        "reviewed_deliverables": ["P5A-PROP-SIGNATURE"],
        "review_id": "P5A-P2-ENG-3",
        "finding_ids": [
            "P5A2-ENG-001", "P5A2-ENG-002", "P5A2-ENG-003",
            "P5A2-ENG-004", "P5A2-ENG-005",
        ],
        "disposition": "closed",
    }]
    phase7_successor = (
        taxonomy["normative_rows_sha256"] == PHASE7_TAXONOMY_ROWS_SHA256)

    def require_phase2_event_block(events: object) -> None:
        require(type(events) is list
                and events[42:47] == phase2_events
                and [event for event in events
                     if type(event) is dict
                     and event.get("review_id") in {
                         "P5A-P2-MATH-1", "P5A-P2-ENG-1",
                         "P5A-P2-MATH-2", "P5A-P2-ENG-2",
                         "P5A-P2-ENG-3"}] == phase2_events
                and (phase7_successor or events[-5:] == phase2_events),
                "Phase-2 finding-domain lifecycle is not exactly closed")

    require_phase2_event_block(domains["events"])
    for label, mutate in (
        ("mutated Phase-2 historical event", lambda events:
            events[42]["finding_ids"].append("P5A2-FORGED")),
        ("reordered Phase-2 historical events", lambda events:
            events.__setitem__(slice(42, 47), reversed(events[42:47]))),
        ("duplicated Phase-2 historical event", lambda events:
            events.append(deepcopy(events[42]))),
    ):
        mutation = deepcopy(domains["events"])
        mutate(mutation)
        require_rejected(
            lambda mutation=mutation: require_phase2_event_block(mutation),
            label=label,
        )

    status = json.loads((ROOT / "implementation_status.json").read_text(encoding="utf-8"))
    rows = {row["id"]: row for row in status["deliverables"]}
    phase2 = rows["P5A-PROP-SIGNATURE"]
    require(phase2 == {
        "id": "P5A-PROP-SIGNATURE",
        "phase": 2,
        "required": True,
        "state": "complete",
        "artifacts": [
            "gadget_prop.py", "gadget_prop.md", "p5_phase2_checks.py",
            "evidence/p5-phase-2-prop-signature.json",
            "evidence/p5-phase-2.json",
            "implementation_status.json", "validate_claims.py",
            "reviews/reviews.json", "reviews/finding-domains.json",
            "reviews/p5-phase-2-math-1.md", "reviews/p5-phase-2-eng-1.md",
            "reviews/p5-phase-2-math-2.md", "reviews/p5-phase-2-eng-2.md",
            "reviews/p5-phase-2-math-3.md", "reviews/p5-phase-2-eng-3.md",
        ],
        "acceptance": [
            "python p5_phase2_checks.py", "python -O p5_phase2_checks.py",
        ],
        "evidence": ["evidence/p5-phase-2.json"],
        "review_ids": ["P5A-P2-MATH-3", "P5A-P2-ENG-3"],
        "waiver": None,
    }, "Phase-2 signed status row is not exact")
    aggregate = json.loads(
        (ROOT / "evidence/p5-phase-2.json").read_text(encoding="utf-8")
    )
    require(aggregate == {
        "schema_version": 1,
        "records": [{
            "deliverable_id": "P5A-PROP-SIGNATURE",
            "date": "2026-08-07",
            "result": "pass",
            "commands": [
                {"command": "python p5_phase2_checks.py", "result": "pass"},
                {"command": "python -O p5_phase2_checks.py", "result": "pass"},
            ],
            "frozen_report": {
                "path": "evidence/p5-phase-2-prop-signature.json",
                "sha256": REPORT_SHA256,
            },
            "review_ids": ["P5A-P2-MATH-3", "P5A-P2-ENG-3"],
        }],
    }, "Phase-2 aggregate evidence is not exact")
    evidence_index = validate_evidence_registry(
        aggregate, "evidence/p5-phase-2.json"
    )
    require(evidence_index["P5A-PROP-SIGNATURE"] == aggregate["records"][0],
            "Phase-2 aggregate evidence binding was not validated")
    mutated_aggregate = deepcopy(aggregate)
    mutated_aggregate["records"][0]["frozen_report"]["sha256"] = "0" * 64
    require_rejected(
        lambda: validate_evidence_registry(
            mutated_aggregate, "mutated evidence/p5-phase-2.json"
        ),
        label="aggregate evidence with wrong frozen-report digest",
    )
    later = (
        "P5A-TRANSITION-PRESENTATION", "P5A-SYNDROME-CENSUS",
        "P5A-DIAGRAM-MATROID", "P5A-CLASSIFICATION-ASSEMBLIES",
        "P5A-INTEGRATION",
    )
    if taxonomy["normative_rows_sha256"] == PHASE7_TAXONOMY_ROWS_SHA256:
        validate_live_unsigned_phase7_successor(taxonomy)
    else:
        require(all(rows[row_id]["state"] == "pending"
                    and rows[row_id]["artifacts"] == []
                    and rows[row_id]["evidence"] == []
                    and rows[row_id]["review_ids"] == []
                    and rows[row_id]["waiver"] is None for row_id in later),
                "a post-Phase-2 deliverable started early")


def _run_regression(command: list[str], marker: str) -> None:
    completed = subprocess.run(
        command, cwd=ROOT, check=False, capture_output=True, text=True
    )
    require(completed.returncode == 0 and marker in completed.stdout,
            f"regression failed: {' '.join(command)}\n"
            f"stdout:\n{completed.stdout}\nstderr:\n{completed.stderr}")


def main() -> None:
    hub_report = _check_hub_signature()
    print("phase2 bound producer/feed augmented-hub and mutation gates [ok]")
    complexity_report = _check_nested_hub_complexity()
    print("phase2 polynomial nested-hub validation/work gates [ok]")
    collect_report = _check_distribution_collect_round_trips()
    print("phase2 deterministic distribute/collect inverse gates [ok]")
    boundary_report = _check_v2_boundary_revalidation()
    print("phase2 canonical shells and public-boundary revalidation gates [ok]")
    proof_report = _check_proof_and_scope()
    print("phase2 foundational proof and OPEN research-boundary gates [ok]")
    provisional_loader_report = {
        "maximum_bytes": MAX_PHASE2_REPORT_BYTES,
        "maximum_integer_digits": MAX_PHASE2_JSON_INTEGER_DIGITS,
        "maximum_nesting_depth": MAX_PHASE2_JSON_DEPTH,
        "maximum_json_nodes": MAX_PHASE2_JSON_NODES,
        "regular_non_symlink_file_required": True,
        "duplicate_keys_rejected": True,
        "exact_recursive_type_and_key_schema": True,
        "mutations": [
            "duplicate", "boolean/integer", "float/integer", "nonfinite",
            "missing", "extra", "deep nesting", "byte boundary", "oversized",
            "symlink", "directory", "FIFO",
        ],
    }
    expected = _expected_report(
        hub_report, collect_report, boundary_report,
        provisional_loader_report, proof_report, complexity_report,
    )
    loader_report = _check_report_loader_mutations(expected)
    require(loader_report == provisional_loader_report,
            "loader mutation report does not match its declared contract")
    _check_report(expected)
    _check_lifecycle()
    print("phase2 strict bounded report and review-lifecycle gates [ok]")
    for command, marker in (
        (["python", "phase4_checks.py"], "PHASE 4 CHECKS PASS"),
        (["python", "-O", "phase4_checks.py"], "PHASE 4 CHECKS PASS"),
        (["python", "validate_claims.py"], "claims/status/manifest: PASS"),
        (["python", "-O", "validate_claims.py"], "claims/status/manifest: PASS"),
    ):
        _run_regression(command, marker)
    print("phase2 unmodified Phase-4 and registry normal/-O regressions [ok]")
    print("P5 PHASE 2 CHECKS PASS")


if __name__ == "__main__":
    main()
