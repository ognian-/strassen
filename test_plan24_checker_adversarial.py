#!/usr/bin/env python3
"""Focused hostile checks for independently rebuilt Plan-24 schedule facts."""

from __future__ import annotations

from collections import Counter
from copy import deepcopy
from types import SimpleNamespace
import unittest

import plan24_apoly_check as checker
from plan24_fixture_data import PROTECTED_M_COLUMN
from plan24_records import PrefixAdmissibility
from test_plan24_apoly import (
    _bind_residual_descriptors,
    _identifier,
    _literal_witness,
    _named_a_m_t,
    _operation,
    _replay_fixture,
    _refresh_top_level_evidence_digests,
    _route_replay,
    _refresh_residual_evidence_digests,
    _service_context_snapshot,
    _synthetic_defect_annotations,
    _synthetic_diagnostics,
    _synthetic_residual_frontier,
    _synthetic_checked_domain,
    _valid_independent_evidence,
    _witness_from_factors,
)
from test_plan24_lift import (
    Plan24LiftTests, _id as _lift_id, _witness as _lift_witness,
)
from u3_branch import stable_digest
from u3_plan24_lift import Plan24LiftError, prefix_context_block_attempt


def _context_id(causal, snapshot):
    compact = [[
        row["occurrence_id"], row["witness"]["term_sha256"],
        row["owners"], row["protected"],
    ] for row in snapshot["live_occurrences"]]
    return stable_digest({
        "schema": "plan24_service_seam_context_v1",
        "residual_id": causal["residual_id"],
        "pair_id": causal["pair_id"], "arm_id": causal["arm_id"],
        "mode": causal["mode"], "seam": causal["seam"],
        "normal_form_id": snapshot["normal_form_id"],
        "atomic_variant_id": causal["atomic_variant_id"],
        "before_state_id": snapshot["before_state_id"],
        "live_occurrences": compact,
        "formal_hole_witness_id": snapshot[
            "formal_hole_witness"
        ]["term_sha256"],
        "later_output_class_ids": snapshot["later_output_class_ids"],
        "circular_service_ids": snapshot["circular_service_ids"],
        "future_inverse_effect_ids": snapshot["future_inverse_effect_ids"],
        "forbidden_columns": snapshot["forbidden_columns"],
        "inherited_service_count": snapshot["inherited_service_count"],
        "peak_weight": snapshot["peak_weight"],
        "source_future_id": snapshot["source_future_id"],
        "boundary_entries": snapshot["boundary_entries"],
        "goal_pairs": snapshot["goal_pairs"],
        "remaining_resource_ids": snapshot["remaining_resource_ids"],
        "used_resource_ids": snapshot["used_resource_ids"],
    })


def _protected_m_checked_domain():
    """Small exact 6+1 domain whose clean arm consumes literal column 61933."""

    from u3_compiler import compile_columns
    from u3_plan18_cover import negate_witness

    column_by_masks = {
        row.factor_support_masks: row.index for row in compile_columns()
    }
    protected_m = _literal_witness(PROTECTED_M_COLUMN)
    outer_left, _middle, outer_right = protected_m.factors
    outer_masks = (
        sum(1 << index for index, value in enumerate(outer_left) if value),
        sum(1 << index for index, value in enumerate(outer_right) if value),
    )

    def middle(values):
        values = tuple(values)
        support = sum(1 << index for index, value in enumerate(values) if value)
        return _witness_from_factors(
            column_by_masks[(outer_masks[0], support, outer_masks[1])],
            (outer_left, values, outer_right),
        )

    unit = tuple(
        tuple(1 if index == coordinate else 0 for index in range(9))
        for coordinate in range(9)
    )
    source_a = middle(tuple(-value for value in unit[2]))
    source_d = middle(unit[6])
    x_plus = middle(unit[0])
    r1_minus = middle(unit[1])
    a_plus = middle(tuple(
        left + right for left, right in zip(unit[0], unit[1], strict=True)
    ))
    self_protected = middle(tuple(
        left + right for left, right in zip(unit[2], unit[5], strict=True)
    ))
    if self_protected != protected_m:
        raise AssertionError("literal protected-m factorization changed")

    clean_missing = middle(tuple(-value for value in unit[5]))
    clean = _operation(
        "protected-m-clean-entrance",
        (source_a, protected_m, a_plus, clean_missing), (a_plus,),
    )
    decorated = []
    for coordinate in (0, 1, 3, 4, 7, 8):
        missing = middle(tuple(
            left + right
            for left, right in zip(unit[2], unit[coordinate], strict=True)
        ))
        cooutput = middle(tuple(
            left + right
            for left, right in zip(unit[6], unit[coordinate], strict=True)
        ))
        decorated.append(_operation(
            f"protected-m-decorated-entrance-{coordinate}",
            (source_a, source_d, a_plus, missing), (a_plus, cooutput),
        ))
    entrances = (clean, *decorated)
    if not all(checker.zero_sides(row.required_terms, row.produced_terms)
               for row in entrances):
        raise AssertionError("protected-m entrance fixture lost exactness")

    signed_k4 = SimpleNamespace(
        flat_sectors=(SimpleNamespace(
            pinned_label="alternate", edge_signs=(("A", 1),),
        ),),
        edges=(SimpleNamespace(
            role="A", signed_witnesses=((1, a_plus),),
        ),),
    )
    expansion = _operation(
        "protected-m-expansion", (a_plus,), (x_plus, r1_minus),
    )
    inverse = _operation(
        "protected-m-inverse", (x_plus, r1_minus), (a_plus,),
    )
    auxiliary = middle(unit[7])
    bridge = middle(tuple(
        left + right for left, right in zip(unit[1], unit[7], strict=True)
    ))
    consumers = (inverse,) + tuple(
        _operation(
            f"protected-m-consumer-{index}",
            (r1_minus, negate_witness(x_plus)),
            (bridge, negate_witness(auxiliary), negate_witness(x_plus)),
        )
        for index in range(3)
    )
    charts = tuple(SimpleNamespace(
        item_id=_identifier(f"protected-m-chart-item-{index}"),
        normal_form=_operation(
            f"protected-m-chart-{index}", (x_plus,),
            (a_plus, negate_witness(bridge), auxiliary),
        ),
        leaf_resources=(SimpleNamespace(
            presentation_id=_identifier(
                f"protected-m-chart-presentation-{index}"
            ),
            orientation=1, goal_pair=(0, 1), active_columns=(index,),
            resource_ids=(
                _identifier(f"protected-m-chart-resource-{index}"),
            ),
            context_id=_identifier(f"protected-m-chart-context-{index}"),
        ),),
    ) for index in range(4))
    repair = _operation("protected-m-repair", (a_plus,), (a_plus,))
    handoff = checker.reconstruct_raw_handoff(
        source_terms=(source_a, protected_m, source_d, a_plus),
        signed_k4_context=signed_k4, z2_operations=entrances,
        direct_expansion=expansion, r1_consumers=consumers, charts=charts,
        exposed_a_plus=a_plus,
        source_future_id=_identifier("protected-m-source-future"),
        source_goal_pairs=((0, 1),), repair_operation=repair,
    )
    algebra = checker.reconstruct_direct_algebra(
        handoff=handoff, r1_consumers=consumers, charts=charts,
        direct_expansion=expansion,
    )
    services = checker.reconstruct_service_quotient({
        "protected-m": (
            _operation("protected-m-service-x", (x_plus,), (x_plus,)),
            _operation("protected-m-service-r", (r1_minus,), (r1_minus,)),
            _operation(
                "protected-m-service-minus-x", (negate_witness(x_plus),),
                (negate_witness(x_plus),),
            ),
        ),
    })
    summary = handoff.summary()
    if (summary["admissible_prefix_count"], summary["blocked_prefix_count"]) != (6, 1):
        raise AssertionError("protected-m domain does not expose a 6+1 ledger")
    return handoff, algebra, services


def _blocked_replay(*, outcome, handoff, chart_contract):
    """Turn the generic synthetic route into the exact zero-step prefix cut."""

    replay = outcome["replay"]
    pre_rows = deepcopy(replay["pre_occurrences"])
    by_id = {row["occurrence_id"]: row for row in pre_rows}
    witnesses = {
        row["occurrence_id"]: checker._literal_witness(row["witness"])
        for row in pre_rows
    }
    repair_selected, repair_missing, repair_adapters = (
        checker._expected_trace_selection(
            pre_rows, handoff.repair_operation.required_terms,
        )
    )
    protected_rows = sorted(({
        "occurrence_id": row["occurrence_id"],
        "witness_id": row["witness"]["term_sha256"],
        "owners": row["owners"],
    } for row in pre_rows if row["protected"]),
        key=lambda row: row["occurrence_id"])
    columns = sorted(witness.column for witness in witnesses.values())
    collision_columns = sorted({
        column for column in columns if columns.count(column) > 1
    })
    replay.update({
        "required_witness_ids": [], "present_occurrence_ids": [],
        "missing_witness_ids": [],
        "extra_witness_ids": sorted(
            row["witness"]["term_sha256"] for row in pre_rows
        ),
        "gauge_adapters": [], "live_occurrences": pre_rows, "steps": [],
        "transaction": {
            "attempted_occurrence_ids": [],
            "committed_occurrence_ids": [],
            "rolled_back_occurrence_ids": [],
        },
        "resources": {
            "chart_id": chart_contract.chart_id,
            "contract_id": chart_contract.contract_id,
            "universe_ids": list(chart_contract.resource_ids),
            "remaining_ids": [], "used_ids": [], "attempted_ids": [],
            "committed_ids": [], "rolled_back_ids": [],
            "status": "not_attached",
        },
        "protected_rows": protected_rows,
        "column_states": [columns],
        "collision_columns": collision_columns,
        "repair": {
            "attempted": False,
            "operation_id": handoff.repair_operation.operation_id,
            "required_witness_ids": [
                row.term_sha256
                for row in handoff.repair_operation.required_terms
            ],
            "produced_witness_ids": [
                row.term_sha256
                for row in handoff.repair_operation.produced_terms
            ],
            "present_occurrence_ids": sorted(
                row[1]["occurrence_id"] for row in repair_selected
            ),
            "missing_witness_ids": [
                row.term_sha256 for row in repair_missing
            ],
            "gauge_adapters": repair_adapters, "ready": False,
        },
    })
    entrance = next(
        row for row in handoff.entrances
        if row.operation_id == outcome["arm_id"]
    )
    source_count = len(handoff.source_occurrences)
    prefix_peak = max(
        source_count,
        source_count - len(entrance.source_present_witnesses)
        + len(entrance.produced_terms),
        source_count - len(entrance.source_present_witnesses)
        + len(entrance.produced_terms) - 1
        + len(handoff.expansion_operation.produced_terms),
    )
    return replay, max(len(columns), prefix_peak)


def _protected_m_independent_evidence(handoff, algebra, services):
    """Produce a valid full envelope with 36 zero-step blocked logical rows."""

    evidence = _valid_independent_evidence(handoff, algebra, services)
    raw = checker._normalize_raw_handoff_evidence(
        evidence["raw_handoff"], handoff,
    )
    blocked = next(
        row for row in raw["prefix_admissibilities"]
        if row["status"] == "context_blocked"
    )
    pair_chart = {
        row["pair_id"]: row["chart_operation_id"]
        for row in evidence["direct"]["pairs"]
    }
    for outcome in evidence["direct"]["outcomes"]:
        if outcome["arm_id"] != blocked["arm_id"]:
            continue
        contract = handoff.chart_contract_by_id[pair_chart[outcome["pair_id"]]]
        replay, peak = _blocked_replay(
            outcome=outcome, handoff=handoff, chart_contract=contract,
        )
        outcome.update({
            "prefix_admissibility_id": blocked["admissibility_id"],
            "prefix_admissibility_status": "context_blocked",
            "prefix_admissibility_reason": blocked["reason"],
            "status": "context_obstruction", "missing_witness_ids": [],
            "baseline_missing_witness_ids": [],
            "context_obstruction_charges": [f"reason:{blocked['reason']}"],
            "baseline_context_obstruction_charges": [
                f"reason:{blocked['reason']}"
            ],
            "failing_stage": "prefix_context_admissibility",
            "failure_reason": blocked["reason"],
            "remaining_suffix_roles": list(checker._expected_remaining_roles(
                outcome["mode"], "prefix_context_admissibility",
            )),
            "frontier_peak": peak, "replay": replay,
        })

    direct = evidence["direct"]
    logical = {
        (row["pair_id"], row["mode"], row["arm_id"])
        for row in direct["outcomes"]
    }
    direct["counts"].update({
        "prefix_blocked_logical_trial_count": sum(
            arm_id == blocked["arm_id"]
            for _pair_id, _mode, arm_id in logical
        ),
        "materialized_prefix_logical_trial_count": sum(
            arm_id != blocked["arm_id"]
            for _pair_id, _mode, arm_id in logical
        ),
        "success_outcome_count": sum(
            row["status"] == "conditional_suffix"
            for row in direct["outcomes"]
        ),
    })
    referenced_witness_ids = set()
    for outcome in direct["outcomes"]:
        replay = outcome["replay"]
        referenced_witness_ids.update(replay["required_witness_ids"])
        referenced_witness_ids.update(replay["missing_witness_ids"])
        referenced_witness_ids.update(replay["extra_witness_ids"])
        referenced_witness_ids.update(
            row["witness"]["term_sha256"]
            for name in ("pre_occurrences", "live_occurrences")
            for row in replay[name]
        )
        for step in replay["steps"]:
            referenced_witness_ids.update(step["required_witness_ids"])
            referenced_witness_ids.update(step["produced_witness_ids"])
            referenced_witness_ids.update(step["missing_witness_ids"])
            referenced_witness_ids.update(
                row["witness"]["term_sha256"]
                for row in step["output_occurrences"]
            )
        referenced_witness_ids.add(
            replay["formal_obligation"]["witness_id"]
        )
        referenced_witness_ids.update(
            replay["repair"]["required_witness_ids"]
        )
        referenced_witness_ids.update(
            replay["repair"]["produced_witness_ids"]
        )
        referenced_witness_ids.update(
            replay["repair"]["missing_witness_ids"]
        )
    direct["witnesses"] = [
        row for row in direct["witnesses"]
        if row["term_sha256"] in referenced_witness_ids
    ]
    direct["defect_annotations"] = _synthetic_defect_annotations(
        direct["outcomes"], handoff, direct["witnesses"],
    )
    evidence["diagnostics"] = _synthetic_diagnostics(direct)

    failed = [
        row for row in direct["outcomes"]
        if row["status"] != "conditional_suffix"
    ]
    residual_rows = [{
        "residual_id": stable_digest({
            "test": "evidence-residual", "outcome": row["outcome_id"],
        }),
        "outcome_ids": [row["outcome_id"]],
        "pair_id": row["pair_id"], "arm_id": row["arm_id"],
        "mode": row["mode"],
        "operational_context_id": stable_digest({
            "test": "operational-context", "outcome": row["outcome_id"],
        }),
        "interface_id": stable_digest({
            "test": "interface", "outcome": row["outcome_id"],
        }),
        "missing_witness_ids": row["missing_witness_ids"],
        "baseline_missing_witness_ids": row[
            "baseline_missing_witness_ids"
        ],
        "context_obstruction_charges": row[
            "context_obstruction_charges"
        ],
        "baseline_context_obstruction_charges": row[
            "baseline_context_obstruction_charges"
        ],
        "failing_stage": row["failing_stage"],
        "failure_reason": row["failure_reason"],
        "remaining_suffix_roles": row["remaining_suffix_roles"],
        "provider_readiness": (
            "not_queried_zero_witness"
            if not row["missing_witness_ids"]
            and row["context_obstruction_charges"]
            else "not_queried_direct_success"
        ),
        "provider_route_ids": [], "provider_first_failures": [],
        "dominating_residual_id": None,
        "frontier_peak": row["frontier_peak"],
        "atomic_interface_arity": row["atomic_interface_arity"],
    } for row in failed]
    residual_rows.sort(key=lambda row: row["residual_id"])
    interfaces = _bind_residual_descriptors(
        residual_rows, direct["outcomes"], direct["witnesses"],
    )
    operational_ids, interface_maps, frontier_ids = (
        _synthetic_residual_frontier(
            residual_rows, interfaces, deferred=bool(residual_rows),
        )
    )
    residual_counts = {
        "residual_count": len(residual_rows),
        "operational_minimal_count": len(operational_ids),
        "scientific_frontier_count": 0, "positive_frontier_count": 0,
        "zero_witness_frontier_count": 0,
        "strict_improvement_count": 0,
        "scientific_frontier_deferred": bool(residual_rows),
    }
    residual_payload = {
        "schema": "plan24_independent_residual_evidence_v1",
        "rows": residual_rows, "interface_maps": interface_maps,
        "scientific_frontier_ids": frontier_ids,
        "strict_improvement_ids": [],
        "counts": residual_counts,
    }
    evidence["residual"] = {
        **{key: value for key, value in residual_payload.items()
           if key != "schema"},
        "digest": stable_digest(residual_payload),
    }
    evidence["decision"]["code"] = "B"
    _refresh_top_level_evidence_digests(evidence)
    return evidence


def _rebind_raw_handoff_envelope(evidence, handoff):
    """Rehash a hostile raw ledger through its handoff and outer envelope."""

    raw = evidence["raw_handoff"]
    rows = raw["prefix_admissibilities"]
    raw["prefix_admissibility_count"] = len(rows)
    raw["admissible_prefix_count"] = sum(
        row["status"] == "admissible" for row in rows
    )
    raw["blocked_prefix_count"] = sum(
        row["status"] == "context_blocked" for row in rows
    )
    raw["prefix_admissibility_digest"] = stable_digest({
        "schema": "plan24_prefix_admissibility_ledger_v1", "rows": rows,
    })
    identity_payload = {
        "schema": "plan24_independent_raw_handoff_v1",
        "A_plus_class_id": checker.full_witness_class_id(
            handoff.a_plus_witness
        ),
        "raw_A_producer_count": raw["raw_A_producer_count"],
        "entrance_operation_ids": raw["entrance_operation_ids"],
        "expansion_operation_id": raw["expansion_operation_id"],
        "expansion_equation": raw["expansion_equation"],
        "X_plus_class_id": handoff.x_plus_class_id,
        "R1_minus_class_id": handoff.r1_minus_class_id,
        "noninverse_consumer_ids": raw["noninverse_consumer_ids"],
        "consumer_equations": raw["consumer_equations"],
        "inverse_consumer_id": raw["inverse_consumer_id"],
        "inverse_equation": raw["inverse_equation"],
        "chart_ids": raw["chart_ids"], "chart_equations": raw["chart_equations"],
        "source_future_id": raw["source_future_id"],
        "source_boundary_entries": raw["source_boundary_entries"],
        "source_goal_pairs": raw["source_goal_pairs"],
        "source_occurrences": raw["source_occurrences"],
        "entrances": raw["entrances"],
        "prefix_admissibilities": rows,
        "prefix_admissibility_count": raw["prefix_admissibility_count"],
        "admissible_prefix_count": raw["admissible_prefix_count"],
        "blocked_prefix_count": raw["blocked_prefix_count"],
        "prefix_admissibility_digest": raw[
            "prefix_admissibility_digest"
        ],
        "chart_resource_contracts": raw["chart_resource_contracts"],
        "repair_operation_id": raw["repair_operation_id"],
        "repair_required_terms": raw["repair_required_terms"],
        "repair_produced_terms": raw["repair_produced_terms"],
    }
    raw["handoff_id"] = stable_digest(identity_payload)
    _refresh_top_level_evidence_digests(evidence)


def _rebind_inverse_envelope(evidence):
    section = evidence["inverse_controls"]
    for replay in section["replays"]:
        attempt_payload = {
            key: value for key, value in replay["attempt"].items()
            if key != "attempt_id"
        }
        replay["attempt"]["attempt_id"] = stable_digest(attempt_payload)
        replay_payload = {
            key: value for key, value in replay.items()
            if key != "replay_id"
        }
        replay["replay_id"] = stable_digest(replay_payload)
    payload = {
        "schema": "plan24_independent_inverse_control_evidence_v1",
        "descriptors": section["descriptors"],
        "replays": section["replays"], "counts": section["counts"],
    }
    section["digest"] = stable_digest(payload)
    _refresh_top_level_evidence_digests(evidence)


class Plan24CheckerAdversarialTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.protected_domain = _protected_m_checked_domain()

    def test_full_prefix_envelope_rejects_rebound_hostiles(self) -> None:
        handoff, algebra, services = self.protected_domain
        original = _protected_m_independent_evidence(
            handoff, algebra, services,
        )
        checked = checker.validate_independent_evidence(
            original, handoff=handoff, algebra=algebra, services=services,
        )
        self.assertEqual(checked["decision"], "B")
        self.assertEqual(
            original["raw_handoff"]["blocked_prefix_count"], 1,
        )
        self.assertEqual(
            checked["direct"]["counts"][
                "prefix_blocked_logical_trial_count"
            ],
            36,
        )
        blocked_outcomes = {
            row["outcome_id"]: row for row in original["direct"]["outcomes"]
            if row["prefix_admissibility_status"] == "context_blocked"
        }
        blocked_residuals = [
            row for row in original["residual"]["rows"]
            if set(row["outcome_ids"]) <= set(blocked_outcomes)
        ]
        self.assertEqual(len(blocked_outcomes), 36)
        self.assertEqual(len(blocked_residuals), 36)
        self.assertTrue(all(
            blocked_outcomes[outcome_id]["replay"]["extra_witness_ids"]
            for row in blocked_residuals for outcome_id in row["outcome_ids"]
        ))
        self.assertTrue(all(
            row["operational_context"]["extra_literal_counter"] == []
            for row in blocked_residuals
        ))
        witnesses = {
            row["term_sha256"]: checker._literal_witness(row)
            for row in original["direct"]["witnesses"]
        }
        wanted_id, byproduct_id = sorted(witnesses)[:2]
        multiplicity_probe = checker._residual_extra_witness_ids(
            outcome={"missing_witness_ids": [wanted_id]},
            replay={
                "required_witness_ids": [wanted_id, wanted_id],
                "live_occurrences": [
                    {
                        "origin": "source",
                        "witness": {"term_sha256": wanted_id},
                    },
                    *(
                        {
                            "origin": "R1_consumer",
                            "witness": {"term_sha256": wanted_id},
                        }
                        for _index in range(2)
                    ),
                    {
                        "origin": "X_chart",
                        "witness": {"term_sha256": byproduct_id},
                    },
                ],
            },
            witnesses=witnesses,
        )
        self.assertEqual(
            Counter(multiplicity_probe),
            Counter({wanted_id: 1, byproduct_id: 1}),
        )
        self.assertEqual(
            checked["inverse_controls"]["counts"][
                "coordinate_applicable_replay_count"
            ],
            72,
        )
        self.assertEqual(
            checked["inverse_controls"]["counts"][
                "algebraic_only_replay_count"
            ],
            12,
        )

        def ledger_row(evidence):
            return next(
                row for row in evidence["raw_handoff"][
                    "prefix_admissibilities"
                ]
                if row["status"] == "context_blocked"
            )

        def rebound_row_id(row):
            row["admissibility_id"] = stable_digest({
                key: value for key, value in row.items()
                if key != "admissibility_id"
            })

        def mutate_ledger_id(evidence):
            ledger_row(evidence)["admissibility_id"] = _identifier(
                "hostile-prefix-ledger-id"
            )
            _rebind_raw_handoff_envelope(evidence, handoff)

        def drop_ledger_row(evidence):
            rows = evidence["raw_handoff"]["prefix_admissibilities"]
            rows.remove(ledger_row(evidence))
            _rebind_raw_handoff_envelope(evidence, handoff)

        def rebind_ledger_consumers(evidence):
            row = ledger_row(evidence)
            arm_id, old_id = row["arm_id"], row["admissibility_id"]
            row["prefix_state_id"] = _identifier(
                "hostile-rebound-prefix-state"
            )
            rebound_row_id(row)
            new_id = row["admissibility_id"]
            for outcome in evidence["direct"]["outcomes"]:
                if outcome["arm_id"] == arm_id:
                    outcome["prefix_admissibility_id"] = new_id
            for replay in evidence["inverse_controls"]["replays"]:
                if replay["attempt"]["arm_id"] == arm_id:
                    self.assertEqual(
                        replay["attempt"]["prefix_admissibility_id"], old_id,
                    )
                    replay["attempt"]["prefix_admissibility_id"] = new_id
            _rebind_raw_handoff_envelope(evidence, handoff)
            _refresh_top_level_evidence_digests(evidence)
            _rebind_inverse_envelope(evidence)

        def flip_status_and_reason(evidence):
            row = ledger_row(evidence)
            row["status"] = "admissible"
            row["reason"] = "ready"
            rebound_row_id(row)
            _rebind_raw_handoff_envelope(evidence, handoff)

        def fabricate_post_m(evidence):
            row = ledger_row(evidence)
            row["post_protected_bindings"] = deepcopy(
                row["source_protected_bindings"]
            )
            row["changed_protected_columns"] = []
            row["status"] = "admissible"
            row["reason"] = "ready"
            rebound_row_id(row)
            _rebind_raw_handoff_envelope(evidence, handoff)

        def rebound_direct_attempt(evidence):
            blocked = ledger_row(evidence)
            admissible_id = next(
                row["admissibility_id"]
                for row in evidence["raw_handoff"][
                    "prefix_admissibilities"
                ]
                if row["status"] == "admissible"
            )
            outcome = next(
                row for row in evidence["direct"]["outcomes"]
                if row["arm_id"] == blocked["arm_id"]
            )
            outcome["prefix_admissibility_id"] = admissible_id
            _refresh_top_level_evidence_digests(evidence)

        def inject_blocked_step(evidence):
            blocked = ledger_row(evidence)
            outcome = next(
                row for row in evidence["direct"]["outcomes"]
                if row["arm_id"] == blocked["arm_id"]
            )
            donor = next(
                row for row in evidence["direct"]["outcomes"]
                if row["pair_id"] == outcome["pair_id"]
                and row["mode"] == outcome["mode"]
                and row["arm_id"] != blocked["arm_id"]
                and row["replay"]["steps"]
            )
            outcome["replay"]["steps"] = [
                deepcopy(donor["replay"]["steps"][0])
            ]
            _refresh_top_level_evidence_digests(evidence)

        def claim_blocked_resource(evidence):
            blocked = ledger_row(evidence)
            outcome = next(
                row for row in evidence["direct"]["outcomes"]
                if row["arm_id"] == blocked["arm_id"]
            )
            resources = outcome["replay"]["resources"]
            resources["remaining_ids"] = list(resources["universe_ids"])
            resources["status"] = "available"
            _refresh_top_level_evidence_digests(evidence)

        def rebind_inverse_attempt(evidence):
            blocked = ledger_row(evidence)
            admissible_id = next(
                row["admissibility_id"]
                for row in evidence["raw_handoff"][
                    "prefix_admissibilities"
                ]
                if row["status"] == "admissible"
            )
            replay = next(
                row for row in evidence["inverse_controls"]["replays"]
                if row["attempt"]["arm_id"] == blocked["arm_id"]
            )
            replay["attempt"]["prefix_admissibility_id"] = admissible_id
            _rebind_inverse_envelope(evidence)

        def substitute_ambient_replay_extras(evidence):
            outcomes = {
                row["outcome_id"]: row
                for row in evidence["direct"]["outcomes"]
            }
            row = next(
                residual for residual in evidence["residual"]["rows"]
                if all(
                    outcomes[outcome_id][
                        "prefix_admissibility_status"
                    ] == "context_blocked"
                    for outcome_id in residual["outcome_ids"]
                )
            )
            ambient_ids = tuple(
                witness_id
                for outcome_id in row["outcome_ids"]
                for witness_id in outcomes[outcome_id]["replay"][
                    "extra_witness_ids"
                ]
            )
            self.assertTrue(ambient_ids)
            context = row["operational_context"]
            context["extra_literal_counter"] = [
                [witness_id, count]
                for witness_id, count in sorted(Counter(ambient_ids).items())
            ]
            context_payload = {
                key: value for key, value in context.items()
                if key != "operational_context_id"
            }
            context_id = stable_digest(context_payload)
            context["operational_context_id"] = context_id
            row["operational_context_id"] = context_id
            _refresh_residual_evidence_digests(evidence)

        mutations = (
            ("ledger_id_mutated", mutate_ledger_id,
             "raw prefix admissibility ledger differs"),
            ("ledger_row_dropped", drop_ledger_row,
             "raw prefix admissibility ledger differs"),
            ("ledger_and_consumers_rebound", rebind_ledger_consumers,
             "raw prefix admissibility ledger differs"),
            ("d540_status_reason_flipped", flip_status_and_reason,
             "raw prefix admissibility ledger differs"),
            ("protected_m_post_fabricated", fabricate_post_m,
             "raw prefix admissibility ledger differs"),
            ("direct_prefix_rebound", rebound_direct_attempt,
             "direct outcome is rebound"),
            ("blocked_pair_step_injected", inject_blocked_step,
             "context-blocked prefix executed a pair step"),
            ("blocked_resource_claimed", claim_blocked_resource,
             "resource transaction is partial or falsely committed"),
            ("inverse_prefix_rebound", rebind_inverse_attempt,
             "inverse control is rebound"),
            ("ambient_extras_substituted", substitute_ambient_replay_extras,
             "residual context or interface differs"),
        )
        for label, mutate, message in mutations:
            hostile = deepcopy(original)
            mutate(hostile)
            with self.subTest(label=label), self.assertRaisesRegex(
                checker.Plan24ApolyCheckError, message,
            ):
                checker.validate_independent_evidence(
                    hostile, handoff=handoff, algebra=algebra,
                    services=services,
                )

    def test_prefix_block_rebuilds_fact_and_claims_no_resources(self) -> None:
        fixture = Plan24LiftTests(methodName="runTest")
        fixture.setUpClass()
        prefix = fixture.state()
        chart = fixture.operand(fixture.left, fixture.left, chart=True)
        protected_m = _lift_witness(
            "adversarial-protected-m", ((17, 1),), PROTECTED_M_COLUMN,
        )
        protected_owners = ("owner:protected-m",)
        foundation = SimpleNamespace(source_state=SimpleNamespace(
            view=SimpleNamespace(terms=(SimpleNamespace(
                witness=protected_m, owners=protected_owners,
            ),)),
        ))
        admissibility = PrefixAdmissibility.create(
            arm_id=prefix.arm_id, prefix_state_id=prefix.state_id,
            entrance_operation_id=(
                prefix.formal_obligation.entrance_operation_id
            ),
            source_protected_bindings=((protected_m, protected_owners),),
            post_protected_bindings=(),
            changed_protected_columns=(PROTECTED_M_COLUMN,),
            status="context_blocked",
            reason="protected_m_consumed_by_entrance",
        )
        attempt = prefix_context_block_attempt(
            prefix, admissibility, chart, pair_id=_lift_id("blocked-pair"),
            mode="R_then_X", common_trace_id=_lift_id("blocked-trace"),
            foundation=foundation,
        )
        self.assertEqual(attempt.prefix_admissibility_id,
                         admissibility.admissibility_id)
        self.assertEqual(attempt.step_ids, ())
        self.assertIsNone(attempt.resource_before_id)
        self.assertIsNone(attempt.resource_after_id)
        self.assertEqual(attempt.failed_stage,
                         "prefix_context_admissibility")

        forged_delta = PrefixAdmissibility.create(
            arm_id=prefix.arm_id, prefix_state_id=prefix.state_id,
            entrance_operation_id=(
                prefix.formal_obligation.entrance_operation_id
            ),
            source_protected_bindings=((protected_m, ("owner:forged",)),),
            post_protected_bindings=(),
            changed_protected_columns=(PROTECTED_M_COLUMN,),
            status="context_blocked",
            reason="protected_m_consumed_by_entrance",
        )
        with self.assertRaises(Plan24LiftError):
            prefix_context_block_attempt(
                prefix, forged_delta, chart,
                pair_id=_lift_id("blocked-pair"), mode="R_then_X",
                common_trace_id=_lift_id("blocked-trace"),
                foundation=foundation,
            )

        rebound = PrefixAdmissibility.create(
            arm_id=prefix.arm_id, prefix_state_id=prefix.state_id,
            entrance_operation_id=_lift_id("forged-entrance"),
            source_protected_bindings=((protected_m, protected_owners),),
            post_protected_bindings=(),
            changed_protected_columns=(PROTECTED_M_COLUMN,),
            status="context_blocked",
            reason="protected_m_consumed_by_entrance",
        )
        with self.assertRaises(Plan24LiftError):
            prefix_context_block_attempt(
                prefix, rebound, chart, pair_id=_lift_id("blocked-pair"),
                mode="R_then_X", common_trace_id=_lift_id("blocked-trace"),
                foundation=foundation,
            )

    def test_bucket_union_is_not_mistaken_for_full_cover(self) -> None:
        a_plus, r1_minus, x_plus = _named_a_m_t()
        services = checker.reconstruct_service_quotient({
            "census": (
                _operation(
                    "census-full-cover", (x_plus,), (a_plus, r1_minus),
                ),
                _operation("census-partial-cover", (a_plus,), (a_plus,)),
            ),
        })
        positive_id = _identifier("census-positive-residual")
        zero_id = _identifier("census-zero-residual")
        residual = {
            "witness_by_id": {
                a_plus.term_sha256: a_plus,
                r1_minus.term_sha256: r1_minus,
            },
            "by_id": {
                positive_id: {"missing_witness_ids": [
                    a_plus.term_sha256, r1_minus.term_sha256,
                ]},
                zero_id: {"missing_witness_ids": []},
            },
            "operational_ids": (positive_id, zero_id),
        }

        census = checker._independent_candidate_census(residual, services)
        candidates = checker._independent_candidate_sets(residual, services)

        self.assertEqual(census[positive_id], {
            "bucket_union_service_count": 2,
            "full_coverage_service_count": 1,
            "full_coverage_choice_count": 1,
            "partial_coverage_rejected_count": 1,
            "zero_witness_excluded": False,
        })
        self.assertEqual(len(candidates[positive_id]), 1)
        self.assertNotIn(zero_id, candidates)
        self.assertEqual(census[zero_id], {
            "bucket_union_service_count": 0,
            "full_coverage_service_count": 0,
            "full_coverage_choice_count": 0,
            "partial_coverage_rejected_count": 0,
            "zero_witness_excluded": True,
        })

    def test_rebound_context_cannot_forge_future_inverse_effect(self) -> None:
        handoff, _algebra, _services = _synthetic_checked_domain()
        consumer = handoff.consumer_operation_by_id[
            handoff.noninverse_consumer_ids[0]
        ]
        chart = handoff.chart_operations[0]
        contract = handoff.chart_contract_by_id[chart.operation_id]
        entrance = handoff.entrances[0]
        live_witness, _unused = _replay_fixture(handoff)
        pair_id = _identifier("adversarial-context-pair")
        pair_variants = {
            row["variant_id"]: row
            for row in checker._producer_atomic_variant_rows(
                pair_id, consumer, chart, contract,
            )
        }
        outcome = {
            "outcome_id": _identifier("adversarial-context-outcome"),
            "pair_id": pair_id, "arm_id": entrance.operation_id,
            "mode": "R_then_X", "atomic_variant_id": None,
            "replay": _route_replay(
                handoff=handoff, arm_id=entrance.operation_id,
                live_witness=live_witness,
                formal_witness=entrance.missing_witness,
                mode="R_then_X", consumer_operation=consumer,
                chart_operation=chart, chart_contract=contract,
            ),
        }
        raw_handoff = checker._normalize_raw_handoff_evidence(
            handoff.summary(), handoff,
        )
        residual_id = _identifier("adversarial-context-residual")
        residual_row = {
            "residual_id": residual_id,
            "outcome_ids": [outcome["outcome_id"]],
            "pair_id": outcome["pair_id"], "arm_id": outcome["arm_id"],
            "mode": outcome["mode"],
        }
        causal = {
            **residual_row, "atomic_variant_id": None,
            "seam": "before_formal_entrance",
        }
        expected = checker._derive_service_context_snapshot(
            causal=causal, residual_row=residual_row, outcome=outcome,
            handoff=handoff, raw_handoff=raw_handoff,
            entrance=raw_handoff["entrance_by_cut"][outcome["arm_id"]],
            consumer=consumer, chart=chart, chart_contract=contract,
            atomic_variant=None, pair_variants=pair_variants,
        )
        original_id, snapshot = _service_context_snapshot(
            handoff=handoff, residual_id=residual_id,
            pair_id=outcome["pair_id"], arm_id=outcome["arm_id"],
            mode=outcome["mode"], variant=None,
            seam="before_formal_entrance", residual_row=residual_row,
            outcome=outcome, raw_handoff=raw_handoff,
            consumer_operation=consumer, chart_operation=chart,
            chart_contract=contract, atomic_variant=None,
            pair_variants=pair_variants,
        )
        self.assertEqual(original_id, _context_id(causal, snapshot))
        checker._normalize_service_context_snapshot(
            snapshot, causal={**causal, "context_id": original_id},
            handoff=handoff, expected=expected,
        )

        swapped = deepcopy(snapshot)
        swapped["normal_form_id"] = checker._ordered_common_trace_id(
            pair_id=pair_id, mode="X_then_R", handoff=handoff,
            raw_handoff=raw_handoff, consumer=consumer, chart=chart,
            contract=contract, variants=pair_variants,
        )
        self.assertNotEqual(
            swapped["normal_form_id"], snapshot["normal_form_id"],
        )
        swapped_id = _context_id(causal, swapped)
        with self.assertRaises(checker.Plan24ApolyCheckError):
            checker._normalize_service_context_snapshot(
                swapped, causal={**causal, "context_id": swapped_id},
                handoff=handoff, expected=expected,
            )

        forged = deepcopy(snapshot)
        forged["future_inverse_effect_ids"] = sorted({
            *forged["future_inverse_effect_ids"],
            _identifier("forged-future-inverse-effect"),
        })
        forged_id = _context_id(causal, forged)
        with self.assertRaises(checker.Plan24ApolyCheckError):
            checker._normalize_service_context_snapshot(
                forged, causal={**causal, "context_id": forged_id},
                handoff=handoff, expected=expected,
            )


if __name__ == "__main__":
    unittest.main()
