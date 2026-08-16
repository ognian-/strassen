#!/usr/bin/env python3
"""Cheap independent and hostile checks for the Plan-24 checker scaffold."""

from __future__ import annotations

import ast
from collections import Counter
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
import unittest

import plan24_apoly_check as checker
from u3_branch import stable_digest


def _identifier(label: str) -> str:
    return stable_digest({"plan24-apoly-test": label})


def _witness_from_factors(column: int, factors):
    from exact_linalg import Z
    from tensor_scheme import MatrixFormat, RankOneTerm
    from u3_plan18_cover import witness_from_rank_one

    return witness_from_rank_one(
        column,
        RankOneTerm(MatrixFormat(3, 3, 3).tensor_space(Z), factors),
    )


def _literal_witness(column: int):
    from u3_compiler import compile_columns

    record = compile_columns()[column]
    factors = tuple(tuple(
        1 if support & (1 << index) else 0 for index in range(9)
    ) for support in record.factor_support_masks)
    return _witness_from_factors(column, factors)


def _named_a_m_t():
    from u3_compiler import compile_columns

    by_masks = {row.factor_support_masks: row.index
                for row in compile_columns()}
    first = (1, 0, 0, 0, 0, 0, 0, 0, 0)
    third = (1, 0, 0, 0, 0, 0, 0, 0, 0)
    common = (1, 1 << 0, 1)
    a = _witness_from_factors(by_masks[common], (
        first, (1, 0, 0, 0, 0, 0, 0, 0, 0), third,
    ))
    m_masks = (1, 1 << 2, 1)
    m = _witness_from_factors(by_masks[m_masks], (
        first, (0, 0, 1, 0, 0, 0, 0, 0, 0), third,
    ))
    t_masks = (1, (1 << 0) | (1 << 2), 1)
    t = _witness_from_factors(by_masks[t_masks], (
        first, (1, 0, 1, 0, 0, 0, 0, 0, 0), third,
    ))
    if not checker.zero_sides((a, m), (t,)):
        raise AssertionError("synthetic named relation A+m=T changed")
    return a, m, t


def _operation(label: str, required, produced):
    return SimpleNamespace(
        operation_id=_identifier(label),
        required_terms=tuple(sorted(required, key=checker._witness_sort_key)),
        produced_terms=tuple(sorted(produced, key=checker._witness_sort_key)),
        boundary_entries=(), identity=False, provenance_ids=(),
    )


def _synthetic_checked_domain():
    from u3_plan18_cover import negate_witness
    from u3_compiler import compile_columns

    a, m, t = _named_a_m_t()
    column_by_masks = {
        row.factor_support_masks: row.index for row in compile_columns()
    }
    outer_masks = (
        sum(1 << index for index, value in enumerate(a.factors[0]) if value),
        sum(1 << index for index, value in enumerate(a.factors[2]) if value),
    )
    b_middle = (0, 1, 0, 0, 0, 0, 0, 0, 0)
    b = _witness_from_factors(
        column_by_masks[(outer_masks[0], 1 << 1, outer_masks[1])],
        (a.factors[0], b_middle, a.factors[2]),
    )
    clean_missing_middle = (-1, -1, 0, 0, 0, 0, 0, 0, 0)
    clean_missing = _witness_from_factors(
        column_by_masks[(outer_masks[0], (1 << 0) | (1 << 1),
                         outer_masks[1])],
        (a.factors[0], clean_missing_middle, a.factors[2]),
    )
    decorated_pairs = []
    for coordinate in (3, 4, 5, 6, 7, 8):
        middle_missing = tuple(
            (-1 if index == 1 else 1 if index == coordinate else 0)
            for index in range(9)
        )
        middle_output = tuple(
            (1 if index in {0, coordinate} else 0)
            for index in range(9)
        )
        missing_masks = (
            outer_masks[0], (1 << 1) | (1 << coordinate), outer_masks[1],
        )
        output_masks = (
            missing_masks[0], (1 << 0) | (1 << coordinate), missing_masks[2],
        )
        missing_witness = _witness_from_factors(
            column_by_masks[missing_masks],
            (a.factors[0], middle_missing, a.factors[2]),
        )
        cooutput = _witness_from_factors(
            column_by_masks[output_masks],
            (a.factors[0], middle_output, a.factors[2]),
        )
        if checker.term_sum((a, b, missing_witness)) != cooutput.entries:
            raise AssertionError("synthetic decorated line is not exact")
        decorated_pairs.append((missing_witness, cooutput))
    clean = _operation(
        "evidence-clean-entrance", (a, b, t, clean_missing), (t,),
    )
    decorated = tuple(
        _operation(
            f"evidence-decorated-entrance-{index}",
            (a, b, t, witness), (t, cooutput),
        )
        for index, (witness, cooutput) in enumerate(decorated_pairs)
    )
    signed_k4 = SimpleNamespace(
        flat_sectors=(SimpleNamespace(
            pinned_label="alternate", edge_signs=(("A", 1),),
        ),),
        edges=(SimpleNamespace(role="A", signed_witnesses=((1, t),)),),
    )
    expansion = _operation("evidence-expansion", (t,), (a, m))
    inverse = _operation("evidence-inverse", (a, m), (t,))
    bridge_middle = (0, 1, 1, 0, 0, 0, 0, 0, 0)
    bridge = _witness_from_factors(
        column_by_masks[(outer_masks[0], (1 << 1) | (1 << 2),
                         outer_masks[1])],
        (a.factors[0], bridge_middle, a.factors[2]),
    )
    repair_witness = t
    repair = _operation(
        "evidence-repair", (repair_witness,), (repair_witness,),
    )
    consumers = (inverse,) + tuple(
        _operation(
            f"evidence-consumer-{index}", (m, negate_witness(a)),
            (bridge, negate_witness(b), negate_witness(a)),
        )
        for index in range(3)
    )
    if checker.term_sum((a,)) != checker.term_sum((
        t, negate_witness(bridge), b,
    )):
        raise AssertionError("synthetic chart split A=t-bridge+b changed")
    charts = tuple(SimpleNamespace(
        item_id=_identifier(f"evidence-chart-item-{index}"),
        normal_form=_operation(
            f"evidence-chart-{index}", (a,),
            (t, negate_witness(bridge), b),
        ),
        leaf_resources=(SimpleNamespace(
            presentation_id=_identifier(
                f"evidence-chart-presentation-{index}"
            ),
            orientation=1, goal_pair=(0, 1), active_columns=(index,),
            resource_ids=(_identifier(f"evidence-chart-resource-{index}"),),
            context_id=_identifier(f"evidence-chart-context-{index}"),
        ),),
    ) for index in range(4))
    source_future_id = _identifier("evidence-source-future")
    handoff = checker.reconstruct_raw_handoff(
        source_terms=(a, b, t), signed_k4_context=signed_k4,
        z2_operations=(clean,) + decorated, direct_expansion=expansion,
        r1_consumers=consumers, charts=charts, exposed_a_plus=t,
        source_future_id=source_future_id, source_boundary_entries=(),
        source_goal_pairs=((0, 1),),
        repair_operation=repair,
    )
    algebra = checker.reconstruct_direct_algebra(
        handoff=handoff, r1_consumers=consumers, charts=charts,
        direct_expansion=expansion,
    )
    service_source = _operation("evidence-service-a", (a,), (a,))
    service_m = _operation("evidence-service-m", (m,), (m,))
    service_minus_a = _operation(
        "evidence-service-minus-a",
        (negate_witness(a),), (negate_witness(a),),
    )
    services = checker.reconstruct_service_quotient({
        "synthetic": (service_source, service_m, service_minus_a),
    })
    return handoff, algebra, services


def _bind_residual_descriptors(residual_rows, outcomes, witness_rows):
    """Populate the neutral residual keys from literal direct replay rows."""

    outcome_by_id = {row["outcome_id"]: row for row in outcomes}
    witnesses = {
        row["term_sha256"]: checker._literal_witness(row)
        for row in witness_rows
    }
    interfaces = {}
    for residual in residual_rows:
        descriptors = tuple(
            checker._expected_residual_descriptors(
                residual_id=residual["residual_id"],
                outcome=outcome_by_id[outcome_id], witnesses=witnesses,
            )
            for outcome_id in residual["outcome_ids"]
        )
        if not descriptors or any(row != descriptors[0]
                                  for row in descriptors):
            raise AssertionError("synthetic residual merged distinct contexts")
        context, interface = descriptors[0]
        residual["operational_context_id"] = context[
            "operational_context_id"
        ]
        residual["interface_id"] = interface["interface_id"]
        residual["operational_context"] = context
        residual["interface"] = interface
        interfaces[residual["residual_id"]] = interface
    return interfaces


def _synthetic_residual_frontier(residual_rows, interfaces, *, deferred):
    """Mirror the finite Pareto projection without producer-side helpers."""

    by_context = {}
    by_id = {row["residual_id"]: row for row in residual_rows}
    for row in residual_rows:
        by_context.setdefault(row["operational_context_id"], []).append(row)
    operational = set()
    for rows in by_context.values():
        for row in rows:
            missing = tuple(row["missing_witness_ids"])
            if not any(
                checker._counter_leq(
                    tuple(other["missing_witness_ids"]), missing,
                )
                and Counter(other["missing_witness_ids"]) != Counter(missing)
                for other in rows
            ):
                operational.add(row["residual_id"])
    maps = (
        [] if deferred else checker._expected_residual_interface_maps(
            interfaces, operational,
        )
    )
    dominated = set()
    for row in maps:
        left_id = row["source_residual_id"]
        right_id = row["destination_residual_id"]
        if checker._scientifically_dominates(
            by_id[left_id], by_id[right_id],
        ):
            dominated.add(right_id)
        elif checker._scientifically_dominates(
            by_id[right_id], by_id[left_id],
        ):
            dominated.add(left_id)
    frontier = [] if deferred else sorted(operational - dominated)
    return tuple(sorted(operational)), maps, frontier


def _replay_fixture(handoff):
    excluded = {handoff.x_plus_class_id, handoff.r1_minus_class_id}
    rows = []
    for column in range(10, 40):
        witness = _literal_witness(column)
        if checker.full_witness_class_id(witness) not in excluded:
            rows.append(witness)
        if len(rows) == 2:
            break
    if len(rows) != 2:
        raise AssertionError("could not find neutral replay witnesses")
    return tuple(rows)


def _synthetic_prefix_peak(handoff, arm_id):
    entrance = next(
        row for row in handoff.entrances if row.operation_id == arm_id
    )
    source_count = len(handoff.source_occurrences)
    post_entrance = (
        source_count - len(entrance.source_present_witnesses)
        + len(entrance.produced_terms)
    )
    return max(
        source_count, post_entrance,
        post_entrance - 1
        + len(handoff.expansion_operation.produced_terms),
    )


def _route_replay(
    *, handoff, arm_id, live_witness, formal_witness, mode, consumer_operation,
    chart_operation, chart_contract, atomic_variant=None,
    force_first_failure=False,
):
    route_label = stable_digest({
        "mode": mode, "consumer": consumer_operation.operation_id,
        "chart": chart_operation.operation_id,
        "variant": None if atomic_variant is None else atomic_variant["variant_id"],
        "failed": force_first_failure,
    })
    formal_owner = f"formal-hole:{arm_id}"
    def occurrence(
        label, witness, owners, *, protected=False, origin="named_source",
        operation_id=None, provenance_ids=(), instance_ordinal=0,
    ):
        del label
        payload = {
            "schema": "plan24_relative_occurrence_v1",
            "instance_ordinal": instance_ordinal,
            "witness": witness.to_data(),
            "witness_class_id": checker.full_witness_class_id(witness),
            "owners": sorted(owners), "origin": origin,
            "operation_id": operation_id,
            "provenance_ids": sorted(provenance_ids),
        }
        del protected
        return {**payload, "occurrence_id": stable_digest(payload),
                "protected": witness.column in {
                    *checker._PROTECTED_ANCHOR_COLUMNS,
                    checker._PROTECTED_M_COLUMN,
                }}

    def witness_id(row):
        return row["witness"]["term_sha256"]

    normalized_handoff = checker._normalize_raw_handoff_evidence(
        handoff.summary(), handoff,
    )
    pre_rows, expected_formal_owner, _cut_provenance = (
        checker._expected_arm_prestate(
            cut_id=arm_id, handoff=handoff,
            raw_handoff=normalized_handoff,
        )
    )
    if formal_owner != expected_formal_owner:
        raise AssertionError("synthetic formal owner replay changed")
    a = handoff.chart_operation_by_id[
        chart_operation.operation_id
    ].required_terms[0]
    m = next(
        row for row in handoff.expansion_operation.produced_terms
        if checker.full_witness_class_id(row) == handoff.r1_minus_class_id
    )
    pre_rows = [dict(row) for row in pre_rows]
    current = {row["occurrence_id"]: dict(row) for row in pre_rows}
    witness_lookup = {
        row.term_sha256: row for row in (
            live_witness, formal_witness, a, m,
            *(checker._literal_witness(row["witness"]) for row in pre_rows),
            *consumer_operation.required_terms,
            *consumer_operation.produced_terms,
            *chart_operation.required_terms,
            *chart_operation.produced_terms,
            *handoff.repair_operation.required_terms,
            *handoff.repair_operation.produced_terms,
        )
    }
    if atomic_variant is not None:
        for endpoint in atomic_variant["endpoints"]:
            witness = checker._literal_witness(endpoint["witness"])
            witness_lookup[witness.term_sha256] = witness
    column_states = [sorted(
        witness_lookup[witness_id(row)].column for row in current.values()
    )]

    def selected_for(required):
        pending = sorted(current, key=lambda occurrence_id: (
            witness_lookup[witness_id(current[occurrence_id])].term_key,
            checker.full_witness_class_id(
                witness_lookup[witness_id(current[occurrence_id])]
            ),
            int(current[occurrence_id]["instance_ordinal"]), occurrence_id,
        ))
        selected = []
        missing = []
        for wanted in sorted(required, key=checker._witness_sort_key):
            exact = next((row for row in pending
                          if witness_id(current[row]) == wanted.term_sha256), None)
            if exact is None:
                wanted_class = checker.full_witness_class_id(wanted)
                exact = next((row for row in pending
                              if checker.full_witness_class_id(
                                  witness_lookup[witness_id(current[row])]
                              ) == wanted_class), None)
            if exact is None:
                missing.append(wanted)
            else:
                pending.remove(exact)
                selected.append(exact)
        return sorted(selected), sorted(missing, key=checker._witness_sort_key)

    steps = []
    if mode == "atomic":
        operations = ((
            "atomic_R1_X", atomic_variant["variant_id"],
            tuple(checker._literal_witness(row)
                  for row in atomic_variant["external_required_terms"]),
            tuple(checker._literal_witness(row)
                  for row in atomic_variant["external_produced_terms"]),
        ),)
    else:
        operations = (
            (("R1_consumer", consumer_operation),
             ("X_chart", chart_operation))
            if mode == "R_then_X" else
            (("X_chart", chart_operation),
             ("R1_consumer", consumer_operation))
        )
        operations = tuple((role, operation.operation_id,
                            operation.required_terms, operation.produced_terms)
                           for role, operation in operations)

    for step_index, (role, operation_id, required, produced) in enumerate(operations):
        current_before = {key: dict(row) for key, row in current.items()}
        selected, missing = selected_for(required)
        status = (
            "rolled_back" if force_first_failure and step_index == 0
            else "blocked" if missing else "committed"
        )
        transient_columns = [
            witness_lookup[witness_id(row)].column
            for occurrence_id, row in current_before.items()
            if occurrence_id not in set(selected)
        ]
        if not missing:
            transient_columns.extend(row.column for row in produced)
        output_rows = []
        owner_sources = []
        canceled = []
        if status == "committed":
            atomic_output_sources = {}
            if role == "atomic_R1_X":
                endpoint_by_id = {
                    row["endpoint_id"]: row
                    for row in atomic_variant["endpoints"]
                }
                pending_selected = list(selected)
                endpoint_inputs = {}
                for endpoint_id in atomic_variant[
                    "external_required_endpoint_ids"
                ]:
                    wanted = checker._literal_witness(
                        endpoint_by_id[endpoint_id]["witness"]
                    )
                    match = next((
                        index for index, occurrence_id
                        in enumerate(pending_selected)
                        if witness_id(current_before[occurrence_id])
                        == wanted.term_sha256
                    ), None)
                    if match is None:
                        wanted_class = checker.full_witness_class_id(wanted)
                        match = next((
                            index for index, occurrence_id
                            in enumerate(pending_selected)
                            if checker.full_witness_class_id(
                                witness_lookup[witness_id(
                                    current_before[occurrence_id]
                                )]
                            ) == wanted_class
                        ), None)
                    if match is None:
                        raise AssertionError(
                            "synthetic atomic owner input disappeared"
                        )
                    endpoint_inputs[endpoint_id] = pending_selected.pop(match)
                for component in atomic_variant["owner_components"]:
                    sources = sorted(
                        endpoint_inputs[endpoint_id]
                        for endpoint_id, _owners
                        in component["input_owner_bindings"]
                    )
                    for endpoint_id, _owners in component[
                        "output_owner_bindings"
                    ]:
                        output_witness = checker._literal_witness(
                            endpoint_by_id[endpoint_id]["witness"]
                        )
                        atomic_output_sources[
                            output_witness.term_sha256
                        ] = sources
            for occurrence_id in selected:
                current.pop(occurrence_id)
            for output_index, witness in enumerate(sorted(
                produced, key=checker._witness_sort_key,
            )):
                source_ids = (
                    atomic_output_sources[witness.term_sha256]
                    if role == "atomic_R1_X" else selected
                )
                inherited = sorted({
                    owner for occurrence_id in source_ids
                    for owner in current_before[occurrence_id]["owners"]
                })
                wanted_class = checker.full_witness_class_id(witness)
                ordinals = [
                    int(actual["instance_ordinal"])
                    for actual in current.values()
                    if checker.full_witness_class_id(
                        checker._literal_witness(actual["witness"])
                    ) == wanted_class
                ]
                expected_provenance = (
                    tuple(sorted({
                        atomic_variant["variant_id"], atomic_variant["pair_id"],
                        *(row["operation_id"]
                          for row in atomic_variant["endpoints"]),
                    })) if role == "atomic_R1_X" else
                    (consumer_operation.provenance_ids
                     if role == "R1_consumer"
                     else chart_operation.provenance_ids)
                )
                output = occurrence(
                    f"step-{step_index}-output-{output_index}", witness,
                    inherited, origin=role, operation_id=operation_id,
                    provenance_ids=expected_provenance,
                    instance_ordinal=(0 if not ordinals else max(ordinals) + 1),
                )
                output_rows.append(output)
                current[output["occurrence_id"]] = output
                owner_sources.append({
                    "output_occurrence_id": output["occurrence_id"],
                    "source_occurrence_ids": list(source_ids),
                })
            cancellation_rows, collision_columns, ambiguities, normalized = (
                checker._maximal_occurrence_cancellation(
                    tuple(current.values())
                )
            )
            if ambiguities or collision_columns or normalized is None:
                raise AssertionError(
                    "synthetic route hit an ambiguous cancellation orbit"
                )
            canceled = [list(row) for row in cancellation_rows]
            current = {
                row["occurrence_id"]: dict(row) for row in normalized
            }
        steps.append({
            "operation_id": operation_id, "step_role": role,
            "status": status,
            "required_witness_ids": sorted(row.term_sha256 for row in required),
            "produced_witness_ids": sorted(row.term_sha256 for row in produced),
            "selected_occurrence_ids": selected,
            "missing_witness_ids": sorted(row.term_sha256 for row in missing),
            "gauge_adapters": [],
            "output_occurrences": sorted(output_rows,
                                         key=lambda row: row["occurrence_id"]),
            "output_owner_sources": sorted(
                owner_sources, key=lambda row: row["output_occurrence_id"],
            ),
            "canceled_occurrence_pairs": sorted(canceled),
        })
        column_states.append(sorted(transient_columns))
        column_states.append(sorted(
            witness_lookup[witness_id(row)].column for row in current.values()
        ))
        if status != "committed":
            break

    success = all(row["status"] == "committed" for row in steps)
    live_rows = sorted(current.values(), key=lambda row: row["occurrence_id"])
    live_by_id = {row["occurrence_id"]: row for row in live_rows}
    attempted = sorted({row for step in steps
                        for row in step["selected_occurrence_ids"]})
    committed = sorted({row for step in steps if step["status"] == "committed"
                        for row in step["selected_occurrence_ids"]})
    rolled_back = sorted(set(attempted) - set(committed))
    failed_step = None if success else steps[-1]
    final_required = (
        [] if failed_step is None else failed_step["required_witness_ids"]
    )
    final_missing = (
        [] if failed_step is None else failed_step["missing_witness_ids"]
    )
    final_present = (
        [] if failed_step is None else failed_step["selected_occurrence_ids"]
    )
    final_present_set = set(final_present)
    final_extra = sorted(
        witness_id(row) for row in live_rows
        if row["occurrence_id"] not in final_present_set
    )
    resource_ids = list(chart_contract.resource_ids)
    chart_committed = any(
        row["step_role"] in {"X_chart", "atomic_R1_X"}
        and row["status"] == "committed" for row in steps
    )
    repair_required = sorted(
        row.term_sha256 for row in handoff.repair_operation.required_terms
    )
    repair_produced = sorted(
        row.term_sha256 for row in handoff.repair_operation.produced_terms
    )
    repair_present = []
    repair_missing = []
    pending_live = sorted(live_by_id)
    for wanted_id in repair_required:
        found = next((row for row in pending_live
                      if witness_id(live_by_id[row]) == wanted_id), None)
        if found is None:
            repair_missing.append(wanted_id)
        else:
            pending_live.remove(found)
            repair_present.append(found)
    repair_attempted = success
    repair = {
        "attempted": repair_attempted,
        "operation_id": handoff.repair_operation.operation_id,
        "required_witness_ids": repair_required,
        "produced_witness_ids": repair_produced,
        "present_occurrence_ids": sorted(repair_present),
        "missing_witness_ids": sorted(repair_missing),
        "gauge_adapters": [],
        "ready": repair_attempted and not repair_missing,
    }
    return {
        "required_witness_ids": list(final_required),
        "present_occurrence_ids": final_present,
        "missing_witness_ids": list(final_missing),
        "extra_witness_ids": final_extra,
        "gauge_adapters": [],
        "pre_occurrences": pre_rows, "live_occurrences": live_rows,
        "steps": steps,
        "transaction": {
            "attempted_occurrence_ids": attempted,
            "committed_occurrence_ids": committed,
            "rolled_back_occurrence_ids": rolled_back,
        },
        "resources": {
            "chart_id": chart_contract.chart_id,
            "contract_id": chart_contract.contract_id,
            "universe_ids": resource_ids,
            "remaining_ids": [] if chart_committed else resource_ids,
            "used_ids": resource_ids if chart_committed else [],
            "attempted_ids": resource_ids if chart_committed else [],
            "committed_ids": resource_ids if chart_committed else [],
            "rolled_back_ids": [],
            "status": "committed" if chart_committed else "available",
        },
        "formal_obligation": {
            "witness_id": formal_witness.term_sha256,
            "owner": formal_owner, "visible": True,
        },
        "protected_rows": sorted(({
            "occurrence_id": row["occurrence_id"],
            "witness_id": witness_id(row), "owners": row["owners"],
        } for row in live_rows if row["protected"]),
            key=lambda row: row["occurrence_id"]),
        "column_states": column_states,
        "collision_columns": [],
        "source_future_id": handoff.source_future_id,
        "boundary_entries": [list(row) for row in handoff.source_boundary_entries],
        "goal_pairs": [list(row) for row in handoff.source_goal_pairs],
        "repair": repair,
    }


def _service_context_snapshot(
    *, handoff, residual_id, pair_id, arm_id, mode, variant, seam,
    residual_row, outcome, raw_handoff, consumer_operation,
    chart_operation, chart_contract, atomic_variant, pair_variants,
):
    causal = {
        "residual_id": residual_id, "pair_id": pair_id,
        "arm_id": arm_id, "mode": mode,
        "atomic_variant_id": variant, "seam": seam,
    }
    expected = checker._derive_service_context_snapshot(
        causal=causal, residual_row=residual_row, outcome=outcome,
        handoff=handoff, raw_handoff=raw_handoff,
        entrance=raw_handoff["entrance_by_cut"][arm_id],
        consumer=consumer_operation, chart=chart_operation,
        chart_contract=chart_contract, atomic_variant=atomic_variant,
        pair_variants=pair_variants,
    )
    normal_form_id = expected["normal_form_id"]
    snapshot = {**expected, "normal_form_id": normal_form_id}
    compact = [[
        row["occurrence_id"], row["witness"]["term_sha256"],
        row["owners"], row["protected"],
    ] for row in snapshot["live_occurrences"]]
    context_payload = {
        "schema": "plan24_service_seam_context_v1",
        "residual_id": residual_id, "pair_id": pair_id,
        "arm_id": arm_id, "mode": mode, "seam": seam,
        "normal_form_id": normal_form_id,
        "atomic_variant_id": variant,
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
    }
    return stable_digest(context_payload), snapshot


def _diagnostic_occurrence(
    label, witness, owners, *, origin="named_source",
):
    payload = {
        "schema": "plan24_relative_occurrence_v1",
        "instance_ordinal": 0, "witness": witness.to_data(),
        "witness_class_id": checker.full_witness_class_id(witness),
        "owners": sorted(owners), "origin": origin,
        "operation_id": None,
        "provenance_ids": [_identifier(f"diagnostic-prov:{label}")],
    }
    return {**payload, "occurrence_id": stable_digest(payload)}


def _typed_state(arm_id, formal_id, witness):
    occurrence_id = _identifier(f"typed-occurrence:{arm_id}")
    live = [{**witness.to_data(), "owners": ["owner:diagnostic"]}]
    semantic = {
        "schema": "plan24_owner_resource_boundary_state_v1",
        "arm_id": arm_id, "formal_obligation_id": formal_id,
        "live_occurrences": live,
        "remaining_resource_ids": [], "used_resource_ids": [],
        "chart_resource": None, "boundary_entries": [],
        "goal_pairs": [[0, 1]],
        "tensor_entries": [list(row) for row in witness.entries],
    }
    semantic_id = stable_digest(semantic)
    presentation_rows = [{
        "instance_ordinal": 0, "origin": "named_source",
        "operation_id": None, "provenance_ids": [],
        "occurrence_id": occurrence_id,
    }]
    path_ids = [_identifier(f"typed-path:{arm_id}")]
    kinds = ["relative"]
    roles = ["formal_A_entrance"]
    presentation = {
        "schema": "plan24_presentation_enriched_state_v1",
        "semantic_state_id": semantic_id,
        "literal_occurrence_presentations": presentation_rows,
        "path_ids": path_ids, "step_kinds": kinds, "step_roles": roles,
    }
    return {
        **semantic,
        "literal_occurrence_presentations": presentation_rows,
        "path_ids": path_ids, "step_kinds": kinds, "step_roles": roles,
        "tensor_image_id": stable_digest({
            "schema": "plan24_typed_state_tensor_image_v1",
            "entries": semantic["tensor_entries"],
        }),
        "semantic_state_id": semantic_id,
        "presentation_state_id": stable_digest(presentation),
    }


def _synthetic_diagnostics(direct):
    from u3_plan18_cover import negate_witness

    anchor_witnesses = tuple(
        _literal_witness(column)
        for column in checker._PROTECTED_ANCHOR_COLUMNS
    )
    protected_m_witness = _literal_witness(checker._PROTECTED_M_COLUMN)
    cooutput_witness = _literal_witness(42)
    arm_ids = tuple(sorted({row["arm_id"] for row in direct["outcomes"]}))
    prefix_by_arm = {}
    for outcome in direct["outcomes"]:
        prefix_by_arm.setdefault(outcome["arm_id"], (
            outcome["prefix_admissibility_id"],
            outcome["prefix_admissibility_status"],
            outcome["prefix_admissibility_reason"],
        ))
    arm_rows = []
    formal_ids = {}
    for index, arm_id in enumerate(arm_ids):
        prefix_id, prefix_status, prefix_reason = prefix_by_arm[arm_id]
        formal_id = _identifier(f"diagnostic-formal:{arm_id}")
        formal_ids[arm_id] = formal_id
        live_witnesses = anchor_witnesses + (
            (protected_m_witness,)
            if prefix_status == "admissible" else ()
        ) + (
            (() if index == 0 else (cooutput_witness,))
        )
        occurrences = [
            _diagnostic_occurrence(
                f"{arm_id}:{ordinal}", witness,
                ("formal:diagnostic", f"owner:{ordinal}"),
                origin=(
                    "arm_cooutput"
                    if witness == cooutput_witness else "named_source"
                ),
            )
            for ordinal, witness in enumerate(live_witnesses)
        ]
        first = occurrences[0]
        first_witness = live_witnesses[0]
        seam_payload = {
            "schema": "plan24_witness_seam_audit_v1",
            "stage": "prefix_to_repair_port",
            "source_occurrence_id": first["occurrence_id"],
            "target_operation_id": _identifier("diagnostic-repair"),
            "source_witness": first_witness.to_data(),
            "target_witness": first_witness.to_data(),
            "source_owners": first["owners"],
            "match_kind": "exact", "factor_signs": None,
        }
        seam = {**seam_payload, "seam_id": stable_digest(seam_payload)}
        seams = [seam]
        if prefix_status == "context_blocked":
            source_owners = [
                "formal:diagnostic", f"owner:{len(anchor_witnesses)}",
            ]
            source_seam_payload = {
                "schema": "plan24_witness_seam_audit_v1",
                "stage": "source_to_entrance",
                "source_occurrence_id": _identifier(
                    f"diagnostic-source-m:{arm_id}",
                ),
                "target_operation_id": _identifier(
                    f"diagnostic-cut:{arm_id}",
                ),
                "source_witness": protected_m_witness.to_data(),
                "target_witness": protected_m_witness.to_data(),
                "source_owners": source_owners,
                "match_kind": "exact", "factor_signs": None,
            }
            seams.append({
                **source_seam_payload,
                "seam_id": stable_digest(source_seam_payload),
            })
        seams.sort(key=lambda row: row["seam_id"])
        companions = []
        for companion_index in range(3):
            consumer_row_id = _identifier(
                f"diagnostic-consumer:{companion_index}"
            )
            consumer_seam_payload = {
                "schema": "plan24_witness_seam_audit_v1",
                "stage": f"prefix_to_consumer:{consumer_row_id}",
                "source_occurrence_id": first["occurrence_id"],
                "target_operation_id": _identifier(
                    f"diagnostic-consumer-operation:{companion_index}"
                ),
                "source_witness": first_witness.to_data(),
                "target_witness": first_witness.to_data(),
                "source_owners": first["owners"],
                "match_kind": "exact", "factor_signs": None,
            }
            consumer_seam = {
                **consumer_seam_payload,
                "seam_id": stable_digest(consumer_seam_payload),
            }
            seams.append(consumer_seam)
            companion_payload = {
                "schema": "plan24_companion_audit_v1",
                "consumer_row_id": consumer_row_id,
                "distinguished_required_class_id": (
                    checker.full_witness_class_id(first_witness)
                ),
                "required_terms": [first_witness.to_data()],
                "matched_seam_ids": [consumer_seam["seam_id"]],
                "missing_terms": [],
            }
            companions.append({
                **companion_payload, "present_count": 1,
                "missing_count": 0,
                "audit_id": stable_digest(companion_payload),
            })
        companions.sort(key=lambda row: row["consumer_row_id"])
        seams.sort(key=lambda row: row["seam_id"])
        anchor_ids = [
            occurrence["occurrence_id"]
            for occurrence, witness in zip(
                occurrences, live_witnesses, strict=True,
            ) if witness.column in checker._PROTECTED_ANCHOR_COLUMNS
        ]
        m_ids = [
            occurrence["occurrence_id"]
            for occurrence, witness in zip(
                occurrences, live_witnesses, strict=True,
            ) if witness.column == checker._PROTECTED_M_COLUMN
        ]
        cooutputs = sorted(
            occurrence["occurrence_id"]
            for occurrence in occurrences
            if occurrence["origin"] == "arm_cooutput"
        )
        arm_payload = {
            "schema": "plan24_arm_context_audit_v1",
            "arm_id": arm_id,
            "prefix_admissibility_id": prefix_id,
            "prefix_admissibility_status": prefix_status,
            "prefix_admissibility_reason": prefix_reason,
            "cut_operation_id": _identifier(f"diagnostic-cut:{arm_id}"),
            "expansion_operation_id": _identifier("diagnostic-expansion"),
            "formal_obligation_id": formal_id,
            "live_occurrences": occurrences, "seam_audits": seams,
            "companion_audits": companions,
            "named_source_occurrence_ids": sorted(
                row["occurrence_id"] for row in occurrences
                if row["origin"] == "named_source"
            ),
            "protected_anchor_occurrence_ids": sorted(anchor_ids),
            "protected_m_occurrence_ids": sorted(m_ids),
            "repair_seam_ids": [seam["seam_id"]],
            "repair_missing_terms": [],
            "column_multiplicities": [
                [column, 1] for column in sorted(
                    witness.column for witness in live_witnesses
                )
            ],
            "cooutput_occurrence_ids": sorted(cooutputs),
            "boundary_entries": [], "goal_pairs": [[0, 1]],
            "conditional_tensor_entries": [
                list(row) for row in checker.term_sum(live_witnesses)
            ],
            "exact_729_replay": True,
        }
        arm_rows.append({
            **arm_payload, "audit_id": stable_digest(arm_payload),
        })
    arm_rows.sort(key=lambda row: row["arm_id"])

    stars = []
    edge_by_cuts = {}
    equality_witness = anchor_witnesses[0]
    # Give every arm a distinct literal presentation of the same tensor.
    # The q+(-q) pairs make every potential edge nonzero while preserving
    # exact 729-cell equality, so the cheap fixture exercises cocycle signs
    # and edge order instead of succeeding vacuously on empty counters.
    potential_by_arm = {}
    for index, arm_id in enumerate(arm_ids):
        gauge_pair = _literal_witness(100 + index)
        side = checker._canonical_multiset((
            equality_witness, gauge_pair, negate_witness(gauge_pair),
        ))
        if checker.term_sum(side) != equality_witness.entries:
            raise AssertionError("synthetic potential changed tensor image")
        potential_by_arm[arm_id] = side
    for left, right in __import__("itertools").combinations(arm_ids, 2):
        relation_id = _identifier(f"diagnostic-star:{left}:{right}")
        left_terms = potential_by_arm[left]
        right_terms = potential_by_arm[right]
        counter = checker._signed_witness_counter(left_terms, right_terms)
        if not counter:
            raise AssertionError("synthetic potential edge became trivial")
        payload = {
            "schema": "plan24_star_equality_audit_v1",
            "relation_id": relation_id, "cut_ids": [left, right],
            "left_terms": [row.to_data() for row in left_terms],
            "right_terms": [row.to_data() for row in right_terms],
            "algebraic_classification": "inherited_star",
            "exact_729_replay": True, "executable": False,
            "role": "comparison_only",
        }
        row = {**payload, "audit_id": stable_digest(payload)}
        stars.append(row)
        edge_by_cuts[(left, right)] = checker._potential_edge_id(
            (left, right), counter,
        )
        edge_by_cuts[(left, right)] = (
            edge_by_cuts[(left, right)], counter,
        )
    cocycles = []
    for left, middle, right in __import__("itertools").combinations(arm_ids, 3):
        payload = {
            "schema": "plan24_potential_cocycle_identity_v1",
            "cut_ids": [left, middle, right],
            "edge_ids": [
                edge_by_cuts[(left, middle)][0],
                edge_by_cuts[(middle, right)][0],
                edge_by_cuts[(left, right)][0],
            ],
            "composed_counter": [list(row) for row in (
                checker._add_signed_counters(
                    edge_by_cuts[(left, middle)][1],
                    edge_by_cuts[(middle, right)][1],
                )
            )],
            "direct_counter": [
                list(row) for row in edge_by_cuts[(left, right)][1]
            ],
            "tensor_difference_entries": [],
            "exact_729_replay": True, "executable": False,
            "role": "comparison_only",
        }
        cocycles.append({
            **payload, "cocycle_id": stable_digest(payload),
        })

    typed_states = sorted((
        _typed_state(arm_id, formal_ids[arm_id], equality_witness)
        for arm_id in arm_ids
    ), key=lambda row: row["presentation_state_id"])
    state_by_arm = {row["arm_id"]: row for row in typed_states}
    pair_ids = tuple(sorted(row["pair_id"] for row in direct["pairs"]))
    pair_metadata = [{
        "pair_id": pair_id, "forced_order": None,
        "shared_input_class_ids": [], "collision_columns": [],
    } for pair_id in pair_ids]
    cells = []
    bindings = []
    mode_histogram = {"R_then_X": 0, "X_then_R": 0, "atomic": 0}
    outcome_by_key = {
        (row["pair_id"], row["arm_id"], row["mode"],
         row["atomic_variant_id"]): row
        for row in direct["outcomes"]
    }
    classification_histogram = {}
    for pair in direct["pairs"]:
        pair_id = pair["pair_id"]
        for arm_id in arm_ids:
            state = state_by_arm[arm_id]
            observations = []
            modes = (
                [("R_then_X", None), ("X_then_R", None)]
                + [("atomic", variant) for variant in pair["variant_ids"]]
            )
            for mode, variant in modes:
                outcome = outcome_by_key[(pair_id, arm_id, mode, variant)]
                payload = {
                    "schema": "plan24_parse_observation_v1",
                    "pair_id": pair_id, "arm_id": arm_id, "mode": mode,
                    "atomic_variant_id": variant,
                    "status": outcome["status"],
                    "before_semantic_state_id": state["semantic_state_id"],
                    "before_presentation_state_id": state[
                        "presentation_state_id"
                    ],
                    "endpoint_semantic_state_id": state["semantic_state_id"],
                    "endpoint_presentation_state_id": state[
                        "presentation_state_id"
                    ],
                    "parse_path_ids": [_identifier(
                        f"diagnostic-parse:{pair_id}:{arm_id}:{mode}:{variant}"
                    )],
                    "missing_witness_ids": outcome["missing_witness_ids"],
                    "collision_columns": outcome["replay"][
                        "collision_columns"
                    ],
                    "failure_reason": outcome["failure_reason"],
                    "exact_729_replay": True,
                }
                observation_id = stable_digest(payload)
                observations.append({**payload, "observation_id": observation_id})
                bindings.append({
                    "observation_id": observation_id,
                    "before_presentation_state_id": state[
                        "presentation_state_id"
                    ],
                    "endpoint_presentation_state_id": state[
                        "presentation_state_id"
                    ],
                })
                mode_histogram[mode] += 1
            observations.sort(key=lambda row: (
                row["mode"], "" if row["atomic_variant_id"] is None
                else row["atomic_variant_id"], row["observation_id"],
            ))
            observation_ids = sorted(
                row["observation_id"] for row in observations
            )
            successful_ids = sorted(
                row["observation_id"] for row in observations
                if row["status"] == "conditional_suffix"
            )
            classifications = []
            if all(
                next(row for row in observations if row["mode"] == mode)[
                    "status"
                ] == "conditional_suffix"
                for mode in ("R_then_X", "X_then_R")
            ):
                classifications.append("commuting_same_typed_state")
            if any(
                row["status"] != "conditional_suffix"
                and row["missing_witness_ids"] for row in observations
            ):
                classifications.append("nonjoinable_with_exact_residual")
            if any(
                row["mode"] == "atomic"
                and row["status"] == "conditional_suffix"
                for row in observations
            ) and not any(
                row["mode"] != "atomic"
                and row["status"] == "conditional_suffix"
                for row in observations
            ):
                classifications.append("atomic_only")
            classifications.sort()
            for label in classifications:
                classification_histogram[label] = (
                    classification_histogram.get(label, 0) + 1
                )
            cell_payload = {
                "schema": "plan24_pair_arm_comparison_v1",
                "pair_id": pair_id, "arm_id": arm_id,
                "observation_ids": observation_ids,
                "classifications": classifications,
                "successful_observation_ids": successful_ids,
                "exact_729_replay": True,
            }
            cells.append({
                **cell_payload, "cell_id": stable_digest(cell_payload),
                "observations": observations,
            })
    cells.sort(key=lambda row: (row["pair_id"], row["arm_id"]))
    bindings.sort(key=lambda row: row["observation_id"])
    counts = {
        "arm_audit_count": 7, "companion_audit_count": 21,
        "star_equality_count": 21, "cocycle_identity_count": 35,
        "comparison_cell_count": 84,
        "parse_observation_count": sum(mode_histogram.values()),
        "ambiguity_relation_count": 0,
        "visible_cooutput_count_histogram": {"0": 1, "1": 6},
        "parse_mode_histogram": dict(sorted(mode_histogram.items())),
        "classification_histogram": dict(sorted(classification_histogram.items())),
    }
    payload = {
        "schema": "plan24_independent_diagnostic_evidence_v1",
        "arm_audits": arm_rows, "star_equalities": stars,
        "cocycles": cocycles, "typed_states": typed_states,
        "pair_metadata": pair_metadata, "observation_states": bindings,
        "comparison_cells": cells, "ambiguities": [], "counts": counts,
    }
    return {**payload, "digest": stable_digest(payload)}


def _synthetic_defect_annotations(outcomes, handoff, witness_rows):
    from u3_plan18_cover import defect_profile

    witnesses = {
        row["term_sha256"]: checker._literal_witness(row)
        for row in witness_rows
    }
    source = defect_profile(
        handoff.source_witnesses,
        boundary_entries=handoff.source_boundary_entries,
    )
    rows = []
    for outcome in outcomes:
        seam = defect_profile(checker._canonical_multiset(
            witnesses[row["witness"]["term_sha256"]]
            for row in outcome["replay"]["live_occurrences"]
        ), boundary_entries=handoff.source_boundary_entries)
        payload = {
            "schema": "plan24_direct_defect_annotation_v1",
            "outcome_id": outcome["outcome_id"],
            "source_V": list(source.v_cells),
            "source_U0": list(source.u0_cells),
            "source_U1": list(source.u1_cells),
            "seam_V": list(seam.v_cells),
            "seam_U0": list(seam.u0_cells),
            "seam_U1": list(seam.u1_cells),
            "repaired_old_V": list(sorted(
                set(source.v_cells) - set(seam.v_cells)
            )),
            "damaged_V": list(sorted(
                set(seam.v_cells) - set(source.v_cells)
            )),
            "source_profile_id": source.input_binding,
            "seam_profile_id": seam.input_binding,
            "annotation_only": True,
        }
        rows.append({**payload, "annotation_id": stable_digest(payload)})
    return sorted(rows, key=lambda row: row["outcome_id"])


def _synthetic_inverse_and_inherited(handoff):
    """Build the complete 84-row inverse control and 112-row legacy atlas."""

    from plan24_records import (
        CausalStep, ChartLeafResource, ChartResourceContext, CooutputFate,
        FormalObligation, InverseControlDescriptor, InverseControlReplay,
        PairModeAttempt, RelativeOccurrence, RelativePostExpansionState,
    )

    disposition = {
        "R_then_X": "known_X_loss",
        "X_then_R": "shared_input_defect",
        "atomic": "missing_second_X",
    }
    raw_handoff = checker._normalize_raw_handoff_evidence(
        handoff.summary(), handoff,
    )
    prefix_admissibility_by_arm = raw_handoff[
        "prefix_admissibility_by_arm"
    ]
    descriptors = []
    replays = []
    legacy_by_key = {}
    for entrance in handoff.entrances:
        arm_id = entrance.operation_id
        raw_entrance = raw_handoff["entrance_by_cut"][arm_id]
        expected_pre, formal_owner, cut_provenance = (
            checker._expected_arm_prestate(
                cut_id=arm_id, handoff=handoff,
                raw_handoff=raw_handoff,
            )
        )
        formal = FormalObligation.create(
            witness=checker._literal_witness(raw_entrance["missing_witness"]),
            formal_owner_id=formal_owner, cut_id=arm_id,
            entrance_operation_id=raw_entrance["operation_id"],
            provenance_ids=tuple(cut_provenance),
        )
        occurrences = tuple(RelativeOccurrence.create(
            instance_ordinal=row["instance_ordinal"],
            witness=checker._literal_witness(row["witness"]),
            owners=tuple(row["owners"]), origin=row["origin"],
            operation_id=row["operation_id"],
            provenance_ids=tuple(row["provenance_ids"]),
        ) for row in checker._public_relative_rows(expected_pre))
        source = checker.term_sum(handoff.source_witnesses)
        conditional = checker.term_sum(tuple(
            row.witness for row in occurrences
        ))
        source_count = len(handoff.source_occurrences)
        source_binding_count = len(raw_entrance["source_present"])
        entrance_output_count = len(raw_entrance["produced_terms"])
        peak_weight = max(
            source_count,
            source_count - source_binding_count + entrance_output_count,
            source_count - source_binding_count + entrance_output_count - 1
            + len(handoff.expansion_operation.produced_terms),
        )
        for chart_id in handoff.chart_ids:
            contract = handoff.chart_contract_by_id[chart_id]
            leaves = tuple(ChartLeafResource.create(
                presentation_id=row.presentation_id,
                orientation=row.orientation, goal_pair=row.goal_pair,
                active_columns=row.active_columns,
                resource_ids=row.resource_ids,
                source_context_id=row.source_context_id,
                effect="consume_once",
            ) for row in contract.leaves)
            available = ChartResourceContext.create(
                chart_item_id=chart_id, leaves=leaves,
                remaining_resource_ids=contract.resource_ids,
                used_resource_ids=(), transaction_status="available",
            )
            committed = ChartResourceContext.create(
                chart_item_id=chart_id, leaves=leaves,
                remaining_resource_ids=(),
                used_resource_ids=contract.resource_ids,
                transaction_status="committed",
            )
            legacy_id = legacy_by_key.setdefault(
                (arm_id, chart_id),
                _identifier(f"legacy-inverse:{arm_id}:{chart_id}"),
            )
            pair_id = _identifier(f"inverse-pair:{chart_id}")
            inverse = handoff.consumer_operation_by_id[
                handoff.inverse_consumer_id
            ]
            chart = handoff.chart_operation_by_id[chart_id]
            for mode in ("R_then_X", "X_then_R", "atomic"):
                descriptor = InverseControlDescriptor.create(
                    arm_id=arm_id, chart_item_id=chart_id,
                    consumer_operation_id=handoff.inverse_consumer_id,
                    mode=mode, expected_disposition=disposition[mode],
                    legacy_regression_ids=(legacy_id,),
                )
                descriptors.append(descriptor.to_data())
                base_values = dict(
                    arm_id=arm_id, source_future_id=handoff.source_future_id,
                    live_occurrences=occurrences, formal_obligation=formal,
                    source_tensor_entries=source,
                    conditional_tensor_entries=conditional,
                    boundary_entries=handoff.source_boundary_entries,
                    goal_pairs=handoff.source_goal_pairs,
                    path_ids=(raw_entrance["operation_id"],
                              handoff.expansion_operation_id),
                    step_kinds=("relative", "macro"),
                    step_roles=("formal_A_entrance", "direct_A_expansion"),
                    peak_weight=peak_weight,
                )
                before = RelativePostExpansionState.create(
                    **base_values,
                    remaining_resource_ids=contract.resource_ids,
                    used_resource_ids=(),
                )
                steps = ()
                gauge_adapter_ids = ()
                cancellation_edge_ids = ()
                if mode != "atomic":
                    first_role, first_operation, second_role, second_operation = (
                        ("R1_consumer", inverse, "X_chart", chart)
                        if mode == "R_then_X" else
                        ("X_chart", chart, "R1_consumer", inverse)
                    )
                    seam_rows, consumed_ids, produced_ids, first_gauges, \
                        _cancellations, frontier = (
                            checker._replay_inverse_applied_step(
                                before.to_data()["live_occurrences"],
                                first_operation,
                                origin=("X_chart" if first_role == "X_chart"
                                        else "R1_consumer"),
                            )
                        )
                    seam_occurrences = tuple(RelativeOccurrence.create(
                        instance_ordinal=row["instance_ordinal"],
                        witness=checker._literal_witness(row["witness"]),
                        owners=tuple(row["owners"]), origin=row["origin"],
                        operation_id=row["operation_id"],
                        provenance_ids=tuple(row["provenance_ids"]),
                    ) for row in seam_rows)
                    chart_first = first_role == "X_chart"
                    seam = RelativePostExpansionState.create(
                        **{**base_values,
                           "live_occurrences": seam_occurrences,
                           "path_ids": base_values["path_ids"]
                           + (first_operation.operation_id,),
                           "step_kinds": base_values["step_kinds"]
                           + (("chart" if chart_first else "context"),),
                           "step_roles": base_values["step_roles"]
                           + (first_role,),
                           "peak_weight": max(peak_weight, frontier)},
                        remaining_resource_ids=(
                            () if chart_first else contract.resource_ids
                        ),
                        used_resource_ids=(
                            contract.resource_ids if chart_first else ()
                        ),
                    )
                    _selected, missing_terms, second_gauges = (
                        checker._expected_trace_selection(
                            seam.to_data()["live_occurrences"],
                            second_operation.required_terms,
                        )
                    )
                    if len(missing_terms) != 1:
                        raise AssertionError(
                            "synthetic inverse no longer exposes one X"
                        )
                    first = CausalStep.create(
                        operation_id=first_operation.operation_id,
                        step_role=first_role, status="applied",
                        required_terms=first_operation.required_terms,
                        produced_terms=first_operation.produced_terms,
                        missing_terms=(),
                        consumed_occurrence_ids=consumed_ids,
                        produced_occurrence_ids=produced_ids,
                        gauge_adapter_ids=first_gauges,
                        resource_before=(available if chart_first else None),
                        resource_after=(committed if chart_first else None),
                        before_state_id=before.state_id,
                        after_state_id=seam.state_id,
                        pre_frontier_weight=frontier,
                        post_live_weight=len(seam_rows),
                        collision_columns=(),
                    )
                    second = CausalStep.create(
                        operation_id=second_operation.operation_id,
                        step_role=second_role, status="blocked",
                        required_terms=second_operation.required_terms,
                        produced_terms=second_operation.produced_terms,
                        missing_terms=missing_terms,
                        consumed_occurrence_ids=(), produced_occurrence_ids=(),
                        gauge_adapter_ids=tuple(sorted(
                            row["adapter_id"] for row in second_gauges
                        )),
                        resource_before=(available
                                         if second_role == "X_chart" else None),
                        resource_after=None, before_state_id=seam.state_id,
                        after_state_id=None, pre_frontier_weight=len(seam_rows),
                        post_live_weight=None, collision_columns=(),
                    )
                    steps = (first, second)
                    failed_stage = ("X_chart" if mode == "R_then_X"
                                    else "R1_inverse")
                    atomic_slot_id = None
                    atomic_variants = ()
                    resource_before_id = available.resource_context_id
                    resource_after_id = (
                        committed.resource_context_id if chart_first else None
                    )
                    gauge_adapter_ids = tuple(sorted({
                        *first_gauges,
                        *(row["adapter_id"] for row in second_gauges),
                    }))
                    attempt_frontier = max(
                        peak_weight, frontier, len(seam_rows),
                    )
                    reduced_weight = len(seam_rows)
                    fate_rows = checker._expected_occurrence_cooutput_fates(
                        before_rows=before.to_data()["live_occurrences"],
                        terminal_rows=seam_rows,
                        consumed_occurrence_ids=consumed_ids,
                        canceled_occurrence_pairs=_cancellations,
                        required_terms=(
                            first_operation.required_terms
                            + second_operation.required_terms
                        ),
                    )
                else:
                    seam = before
                    atomic_slot_id = _identifier(f"inverse-slot:{chart_id}")
                    variant_rows = checker._producer_atomic_variant_rows(
                        pair_id, inverse, chart, contract,
                    )
                    atomic_variants = tuple(
                        row["variant_id"] for row in variant_rows
                    )
                    external_required = tuple(
                        checker._literal_witness(row)
                        for row in variant_rows[0]["external_required_terms"]
                    )
                    _selected, missing_terms, atomic_gauges = (
                        checker._expected_trace_selection(
                            before.to_data()["live_occurrences"],
                            external_required,
                        )
                    )
                    if len(missing_terms) != 1:
                        raise AssertionError(
                            "synthetic atomic inverse no longer misses one X"
                        )
                    failed_stage = "atomic_R1_X"
                    resource_before_id = available.resource_context_id
                    resource_after_id = None
                    cancellation_edge_ids = tuple(sorted({
                        edge["edge_id"] for row in variant_rows
                        for edge in row["cancellation_edges"]
                    }))
                    gauge_adapter_ids = tuple(sorted(
                        row["adapter_id"] for row in atomic_gauges
                    ))
                    attempt_frontier = max(
                        peak_weight, len(occurrences),
                        *(row["pre_normalization_frontier"]
                          for row in variant_rows),
                    )
                    reduced_weight = len(occurrences)
                    fate_rows = checker._expected_occurrence_cooutput_fates(
                        before_rows=before.to_data()["live_occurrences"],
                        terminal_rows=before.to_data()["live_occurrences"],
                        required_terms=external_required,
                    )
                cooutput_fates = tuple(sorted((
                    CooutputFate.create(
                        occurrence_id=row["occurrence_id"],
                        stage_roles=tuple(row["stage_roles"]),
                        terminal_disposition=row["terminal_disposition"],
                    ) for row in fate_rows
                ), key=lambda row: row.fate_id))
                attempt = PairModeAttempt.create(
                    pair_id=pair_id, arm_id=arm_id, mode=mode,
                    prefix_admissibility_id=prefix_admissibility_by_arm[
                        arm_id
                    ]["admissibility_id"],
                    before_state_id=before.state_id, after_state_id=None,
                    formal_obligation_id=formal.obligation_id,
                    common_trace_id=(descriptor.descriptor_id
                                     if mode != "atomic" else None),
                    atomic_slot_id=atomic_slot_id,
                    atomic_variant_ids=tuple(sorted(atomic_variants)),
                    step_ids=tuple(sorted(row.step_id for row in steps)),
                    missing_terms=missing_terms, extra_terms=(),
                    cancellation_edge_ids=cancellation_edge_ids,
                    gauge_adapter_ids=gauge_adapter_ids,
                    resource_before_id=resource_before_id,
                    resource_after_id=resource_after_id,
                    cooutput_fates=cooutput_fates, failed_stage=failed_stage,
                    collision_columns=(),
                    pre_frontier_weight=attempt_frontier,
                    reduced_live_weight=reduced_weight, status="blocked",
                    conditional_repair_ready=False,
                    exact_729_replay=True, inverse_control=True,
                )
                replay = InverseControlReplay.create(
                    descriptor_id=descriptor.descriptor_id,
                    expected_disposition=disposition[mode],
                    observed_disposition=disposition[mode], attempt=attempt,
                    before_state=before, seam_state=seam,
                    causal_steps=steps,
                    failure_reason="synthetic_one_X_control",
                    atomic_required_x_multiplicity=(2 if mode == "atomic"
                                                    else None),
                    exact_729_replay=True,
                )
                replays.append(replay.to_data())
    descriptors.sort(key=lambda row: row["descriptor_id"])
    replays.sort(key=lambda row: row["replay_id"])
    coordinate_applicable_replay_count = sum(
        prefix_admissibility_by_arm[row["attempt"]["arm_id"]]["status"]
        == "admissible"
        for row in replays
    )
    algebraic_only_replay_count = sum(
        prefix_admissibility_by_arm[row["attempt"]["arm_id"]]["status"]
        == "context_blocked"
        for row in replays
    )
    counts = {
        "descriptor_count": len(descriptors),
        "replay_count": len(replays),
        "coordinate_applicable_replay_count": (
            coordinate_applicable_replay_count
        ),
        "algebraic_only_replay_count": algebraic_only_replay_count,
        "mode_histogram": dict(sorted(Counter(
            row["attempt"]["mode"] for row in replays
        ).items())),
        "expected_disposition_histogram": dict(sorted(Counter(
            row["expected_disposition"] for row in replays
        ).items())),
        "observed_disposition_histogram": dict(sorted(Counter(
            row["observed_disposition"] for row in replays
        ).items())),
        "failure_reason_histogram": dict(sorted(Counter(
            row["failure_reason"] for row in replays
        ).items())),
    }
    inverse_payload = {
        "schema": "plan24_independent_inverse_control_evidence_v1",
        "descriptors": descriptors, "replays": replays, "counts": counts,
    }
    inverse_evidence = {
        **inverse_payload, "digest": stable_digest(inverse_payload),
    }

    inherited_rows = []
    for entrance in handoff.entrances:
        cooutputs = sorted(row.term_sha256
                           for row in entrance.visible_cooutputs)
        for consumer_id in sorted((*handoff.noninverse_consumer_ids,
                                   handoff.inverse_consumer_id)):
            for chart_id in handoff.chart_ids:
                expected = checker._expected_inherited_obstruction(
                    cut_id=entrance.operation_id,
                    consumer_id=consumer_id, chart_id=chart_id,
                    handoff=handoff, raw_handoff=raw_handoff,
                )
                contract_id = _identifier(
                    f"inherited:{entrance.operation_id}:{consumer_id}:{chart_id}"
                )
                row = {
                    "contract_id": contract_id,
                    "cut_id": entrance.operation_id,
                    "entrance_operation_id": entrance.operation_id,
                    "chart_item_id": chart_id,
                    "consumer_operation_id": consumer_id,
                    "failure_stage": expected["failure_stage"],
                    "reason": expected["reason"],
                    "status": "suffix_incompatible",
                    "entrance_cooutput_witness_ids": cooutputs,
                    "entrance_surviving_cooutput_witness_ids": list(
                        expected["survivors"]
                    ),
                    "entrance_cooutput_fate": expected["fate"],
                }
                binding_payload = {
                    "schema": "plan24_inherited_contract_row_v1", **row,
                }
                row["row_binding_id"] = stable_digest(binding_payload)
                inherited_rows.append(row)
    inherited_rows.sort(key=lambda row: row["contract_id"])
    inherited_counts = {
        "contract_count": len(inherited_rows),
        "noninverse_failure_count": sum(
            row["consumer_operation_id"] != handoff.inverse_consumer_id
            for row in inherited_rows
        ),
        "inverse_failure_count": sum(
            row["consumer_operation_id"] == handoff.inverse_consumer_id
            for row in inherited_rows
        ),
        "surviving_cooutput_occurrence_count": sum(
            len(row["entrance_surviving_cooutput_witness_ids"])
            for row in inherited_rows
        ),
    }
    inherited_payload = {
        "schema": "plan24_inherited_contract_evidence_v1",
        "rows": inherited_rows, "counts": inherited_counts,
    }
    inherited_evidence = {
        **inherited_payload, "digest": stable_digest(inherited_payload),
    }
    return inverse_evidence, inherited_evidence


def _valid_independent_evidence(handoff, algebra, services):
    live_witness, formal_witness = _replay_fixture(handoff)
    entrance_by_arm = {row.operation_id: row for row in handoff.entrances}
    pair_rows = []
    pair_ids = {}
    variants = {}
    variant_by_id = {}
    for index, row in enumerate(algebra.atomic_pairs):
        pair_id = _identifier(f"evidence-pair-{index}")
        pair_ids[(row.consumer_operation_id, row.chart_operation_id)] = pair_id
        count = row.counter.cancellation_pairing_count
        variant_rows = checker._producer_atomic_variant_rows(
            pair_id,
            handoff.consumer_operation_by_id[row.consumer_operation_id],
            handoff.chart_operation_by_id[row.chart_operation_id],
            handoff.chart_contract_by_id[row.chart_operation_id],
        )
        variant_ids = tuple(
            variant["variant_id"] for variant in variant_rows
        )
        variants[pair_id] = variant_ids
        variant_by_id.update({row["variant_id"]: row for row in variant_rows})
        summary = row.summary()
        pair_rows.append({
            "pair_id": pair_id,
            "consumer_operation_id": row.consumer_operation_id,
            "chart_operation_id": row.chart_operation_id,
            "raw_required_class_counts": summary["raw_required_class_counts"],
            "raw_produced_class_counts": summary["raw_produced_class_counts"],
            "required_class_counts": summary["required_class_counts"],
            "produced_class_counts": summary["produced_class_counts"],
            "canceled_class_counts": summary["canceled_class_counts"],
            "literal_cancellation_matching_count": count,
            "variant_ids": list(variant_ids),
            "variants": list(variant_rows),
        })
    pair_rows.sort(key=lambda row: row["pair_id"])
    arm_ids = tuple(sorted(row.operation_id for row in handoff.entrances))
    prefix_by_arm = {
        row["arm_id"]: row
        for row in handoff.summary()["prefix_admissibilities"]
    }
    clean_arm = next(
        row.operation_id for row in handoff.entrances
        if not row.visible_cooutputs
    )
    outcomes = []
    for pair in pair_rows:
        for mode in ("R_then_X", "X_then_R", "atomic"):
            route_variants = (
                pair["variant_ids"] if mode == "atomic" else (None,)
            )
            for arm_id in arm_ids:
                for variant in route_variants:
                    outcome_id = stable_digest({
                        "test": "evidence-outcome", "pair": pair["pair_id"],
                        "mode": mode, "arm": arm_id, "variant": variant,
                    })
                    success = mode == "atomic"
                    replay = _route_replay(
                        handoff=handoff, arm_id=arm_id,
                        live_witness=live_witness,
                        formal_witness=entrance_by_arm[
                            arm_id
                        ].missing_witness, mode=mode,
                        consumer_operation=handoff.consumer_operation_by_id[
                            pair["consumer_operation_id"]
                        ],
                        chart_operation=handoff.chart_operation_by_id[
                            pair["chart_operation_id"]
                        ],
                        chart_contract=handoff.chart_contract_by_id[
                            pair["chart_operation_id"]
                        ],
                        atomic_variant=(None if variant is None else
                                        variant_by_id[variant]),
                    )
                    replay_peak = max(
                        _synthetic_prefix_peak(handoff, arm_id),
                        *(len(state) for state in replay["column_states"]),
                    )
                    if variant is not None:
                        replay_peak = max(
                            replay_peak,
                            variant_by_id[variant][
                                "pre_normalization_frontier"
                            ],
                        )
                    missing_ids = replay["missing_witness_ids"]
                    if success:
                        status = "conditional_suffix"
                        charges = []
                        failing_stage = None
                        failure_reason = None
                        remaining_roles = []
                    elif missing_ids:
                        status = "blocked"
                        charges = []
                        failing_stage = replay["steps"][-1]["step_role"]
                        failure_reason = (
                            "atomic_required_exact_source_absent"
                            if mode == "atomic" else
                            "required_exact_source_absent"
                        )
                        sequence = (
                            ["R1_consumer", "X_chart"]
                            if mode == "R_then_X" else
                            ["X_chart", "R1_consumer"]
                        )
                        remaining_roles = sequence[
                            sequence.index(failing_stage):
                        ] + ["conditional_repair_preflight"]
                    else:
                        status = "context_obstruction"
                        failure_reason = "conditional_repair_missing"
                        charges = [f"reason:{failure_reason}"]
                        failing_stage = "conditional_repair_preflight"
                        remaining_roles = ["conditional_repair_preflight"]
                    outcomes.append({
                        "outcome_id": outcome_id,
                        "pair_id": pair["pair_id"], "arm_id": arm_id,
                        "prefix_admissibility_id": prefix_by_arm[arm_id][
                            "admissibility_id"
                        ],
                        "prefix_admissibility_status": prefix_by_arm[arm_id][
                            "status"
                        ],
                        "prefix_admissibility_reason": prefix_by_arm[arm_id][
                            "reason"
                        ],
                        "mode": mode, "atomic_variant_id": variant,
                        "status": status,
                        "missing_witness_ids": missing_ids,
                        "baseline_missing_witness_ids": [],
                        "context_obstruction_charges": charges,
                        "baseline_context_obstruction_charges": [],
                        "failing_stage": failing_stage,
                        "failure_reason": failure_reason,
                        "remaining_suffix_roles": remaining_roles,
                        "frontier_peak": replay_peak,
                        "cooutput_count": 0 if arm_id == clean_arm else 1,
                        "cooutput_fates": [],
                        "atomic_interface_arity": (
                            len(variant_by_id[variant][
                                "external_required_terms"
                            ]) if mode == "atomic" else 0
                        ),
                        "replay": replay,
                    })
    outcomes.sort(key=lambda row: row["outcome_id"])
    baseline_by_pair_arm = {
        (row["pair_id"], row["arm_id"]): (
            list(row["missing_witness_ids"]),
            list(row["context_obstruction_charges"]),
        )
        for row in outcomes if row["mode"] == "R_then_X"
    }
    for row in outcomes:
        baseline_missing, baseline_charges = baseline_by_pair_arm[
            (row["pair_id"], row["arm_id"])
        ]
        row["baseline_missing_witness_ids"] = list(baseline_missing)
        row["baseline_context_obstruction_charges"] = list(
            baseline_charges
        )
    direct_counts = {
        "pair_count": 12, "abstract_mode_count": 36,
        "logical_trial_count": 252,
        "sequential_logical_trial_count": 168,
        "atomic_logical_trial_count": 84,
        "prefix_blocked_logical_trial_count": 0,
        "materialized_prefix_logical_trial_count": 252,
        "route_outcome_count": len(outcomes),
        "atomic_variant_outcome_count": sum(
            row["mode"] == "atomic" for row in outcomes
        ),
        "success_outcome_count": sum(
            row["status"] == "conditional_suffix" for row in outcomes
        ),
    }
    witness_registry = {
        row.term_sha256: row for row in (
            *handoff.source_witnesses,
            *(term for entrance in handoff.entrances
              for term in (*entrance.required_terms,
                           *entrance.produced_terms)),
            *(row.missing_witness for row in handoff.entrances),
            *handoff.expansion_operation.required_terms,
            *handoff.expansion_operation.produced_terms,
            *handoff.repair_operation.required_terms,
            *handoff.repair_operation.produced_terms,
            *(term for operation in handoff.consumer_operations
              for term in (*operation.required_terms, *operation.produced_terms)),
            *(term for operation in handoff.chart_operations
              for term in (*operation.required_terms, *operation.produced_terms)),
        )
    }
    for outcome in outcomes:
        outcome["cooutput_fates"] = checker._expected_direct_cooutput_fates(
            outcome=outcome, replay=outcome["replay"],
            witnesses=witness_registry,
            atomic_variant=(
                None if outcome["atomic_variant_id"] is None else
                variant_by_id[outcome["atomic_variant_id"]]
            ),
        )
    witness_rows = sorted(
        (row.to_data() for row in witness_registry.values()),
        key=lambda row: row["term_sha256"],
    )
    annotations = _synthetic_defect_annotations(
        outcomes, handoff, witness_rows,
    )
    direct_payload = {
        "schema": "plan24_independent_direct_evidence_v1",
        "witnesses": witness_rows,
        "pairs": pair_rows, "outcomes": outcomes,
        "defect_annotations": annotations,
        "counts": direct_counts,
    }
    direct = {
        "witnesses": direct_payload["witnesses"],
        "pairs": pair_rows, "outcomes": outcomes,
        "defect_annotations": annotations, "counts": direct_counts,
        "digest": stable_digest(direct_payload),
    }
    diagnostics = _synthetic_diagnostics(direct)
    failed = [row for row in outcomes if row["status"] != "conditional_suffix"]
    residual_rows = []
    for outcome in failed:
        residual_rows.append({
            "residual_id": stable_digest({
                "test": "evidence-residual", "outcome": outcome["outcome_id"],
            }),
            "outcome_ids": [outcome["outcome_id"]],
            "pair_id": outcome["pair_id"], "arm_id": outcome["arm_id"],
            "mode": outcome["mode"],
            "operational_context_id": stable_digest({
                "test": "operational-context", "outcome": outcome["outcome_id"],
            }),
            "interface_id": stable_digest({
                "test": "interface", "outcome": outcome["outcome_id"],
            }),
            "missing_witness_ids": outcome["missing_witness_ids"],
            "baseline_missing_witness_ids": outcome[
                "baseline_missing_witness_ids"
            ],
            "context_obstruction_charges": outcome[
                "context_obstruction_charges"
            ],
            "baseline_context_obstruction_charges": outcome[
                "baseline_context_obstruction_charges"
            ],
            "failing_stage": outcome["failing_stage"],
            "failure_reason": outcome["failure_reason"],
            "remaining_suffix_roles": outcome["remaining_suffix_roles"],
            "provider_readiness": "not_queried_direct_success",
            "provider_route_ids": [], "provider_first_failures": [],
            "dominating_residual_id": None,
            "frontier_peak": outcome["frontier_peak"],
            "atomic_interface_arity": outcome["atomic_interface_arity"],
        })
    residual_rows.sort(key=lambda row: row["residual_id"])
    interfaces = _bind_residual_descriptors(
        residual_rows, outcomes, witness_rows,
    )
    operational_ids, interface_maps, frontier_ids = (
        _synthetic_residual_frontier(
            residual_rows, interfaces, deferred=bool(residual_rows),
        )
    )
    if interface_maps or frontier_ids:
        raise AssertionError("direct-success synthetic science was not deferred")
    residual_counts = {
        "residual_count": len(residual_rows),
        "operational_minimal_count": len(operational_ids),
        "scientific_frontier_count": 0, "positive_frontier_count": 0,
        "zero_witness_frontier_count": 0, "strict_improvement_count": 0,
        "scientific_frontier_deferred": bool(residual_rows),
    }
    residual_payload = {
        "schema": "plan24_independent_residual_evidence_v1",
        "rows": residual_rows, "interface_maps": interface_maps,
        "scientific_frontier_ids": frontier_ids,
        "strict_improvement_ids": [], "counts": residual_counts,
    }
    residual = {
        "rows": residual_rows, "interface_maps": interface_maps,
        "scientific_frontier_ids": frontier_ids,
        "strict_improvement_ids": [], "counts": residual_counts,
        "digest": stable_digest(residual_payload),
    }
    decision = {
        "code": "A",
        "digest": stable_digest({
            "schema": "plan24_independent_decision_evidence_v1",
            "code": "A", "direct_digest": direct["digest"],
            "residual_digest": residual["digest"], "schedule_digest": None,
        }),
    }
    inverse, inherited = _synthetic_inverse_and_inherited(handoff)
    evidence = {
        "schema": "plan24_independent_evidence_v1",
        "raw_handoff": handoff.summary(),
        "raw_direct_algebra": algebra.summary(),
        "raw_service_quotient": checker.compact_service_summary(services),
        "inverse_controls": inverse,
        "inherited_contract_rows": inherited,
        "diagnostics": diagnostics, "direct": direct,
        "residual": residual, "schedule": None,
        "decision": decision,
    }
    evidence["evidence_sha256"] = stable_digest({
        "schema": "plan24_independent_evidence_v1",
        "raw_handoff": evidence["raw_handoff"],
        "raw_direct_algebra": evidence["raw_direct_algebra"],
        "raw_service_quotient": evidence["raw_service_quotient"],
        "inverse_control_digest": inverse["digest"],
        "inherited_contract_digest": inherited["digest"],
        "diagnostic_digest": diagnostics["digest"],
        "direct_digest": direct["digest"],
        "residual_digest": residual["digest"],
        "schedule_digest": None, "decision": decision,
    })
    return evidence


def _all_failed_evidence(handoff, algebra, services):
    evidence = _valid_independent_evidence(handoff, algebra, services)
    live_witness, formal_witness = _replay_fixture(handoff)
    raw_handoff = checker._normalize_raw_handoff_evidence(
        handoff.summary(), handoff,
    )
    entrance_by_arm = {row.operation_id: row for row in handoff.entrances}
    pair_by_id = {
        row["pair_id"]: row for row in evidence["direct"]["pairs"]
    }
    variant_by_id = {
        variant["variant_id"]: variant
        for pair in evidence["direct"]["pairs"]
        for variant in pair["variants"]
    }
    chart_by_pair = {
        pair_id: handoff.chart_contract_by_id[row["chart_operation_id"]]
        for pair_id, row in pair_by_id.items()
    }
    for row in evidence["direct"]["outcomes"]:
        pair = pair_by_id[row["pair_id"]]
        replay = _route_replay(
            handoff=handoff, arm_id=row["arm_id"],
            live_witness=live_witness,
            formal_witness=entrance_by_arm[row["arm_id"]].missing_witness,
            mode=row["mode"],
            consumer_operation=handoff.consumer_operation_by_id[
                pair["consumer_operation_id"]
            ],
            chart_operation=handoff.chart_operation_by_id[
                pair["chart_operation_id"]
            ],
            chart_contract=chart_by_pair[row["pair_id"]],
            atomic_variant=(None if row["atomic_variant_id"] is None else
                            variant_by_id[row["atomic_variant_id"]]),
            force_first_failure=True,
        )
        missing_ids = replay["missing_witness_ids"]
        failure_reason = (
            (
                "atomic_required_exact_source_absent"
                if row["mode"] == "atomic" else
                "required_exact_source_absent"
            ) if missing_ids
            else "synthetic_context_guard"
        )
        charges = ([] if missing_ids else [f"reason:{failure_reason}"])
        row["status"] = (
            "blocked" if missing_ids else "context_obstruction"
        )
        row["missing_witness_ids"] = missing_ids
        row["baseline_missing_witness_ids"] = missing_ids
        row["context_obstruction_charges"] = charges
        row["baseline_context_obstruction_charges"] = charges
        row["failure_reason"] = failure_reason
        row["failing_stage"] = (
            "atomic_R1_X" if row["mode"] == "atomic" else
            "R1_consumer" if row["mode"] == "R_then_X" else "X_chart"
        )
        row["remaining_suffix_roles"] = list(
            checker._expected_remaining_roles(
                row["mode"], row["failing_stage"],
            )
        )
        row["replay"] = replay
        row["frontier_peak"] = max(
            _synthetic_prefix_peak(handoff, row["arm_id"]),
            *(len(state) for state in replay["column_states"]),
            0 if row["atomic_variant_id"] is None else
            variant_by_id[row["atomic_variant_id"]][
                "pre_normalization_frontier"
            ],
        )
    baseline_by_pair_arm = {
        (row["pair_id"], row["arm_id"]): (
            list(row["missing_witness_ids"]),
            list(row["context_obstruction_charges"]),
        )
        for row in evidence["direct"]["outcomes"]
        if row["mode"] == "R_then_X"
    }
    for row in evidence["direct"]["outcomes"]:
        baseline_missing, baseline_charges = baseline_by_pair_arm[
            (row["pair_id"], row["arm_id"])
        ]
        row["baseline_missing_witness_ids"] = list(baseline_missing)
        row["baseline_context_obstruction_charges"] = list(
            baseline_charges
        )
    evidence["direct"]["counts"]["success_outcome_count"] = 0
    witness_registry = {
        row["term_sha256"]: row for row in evidence["direct"]["witnesses"]
    }
    witness_objects = {
        witness_id: checker._literal_witness(row)
        for witness_id, row in witness_registry.items()
    }
    for outcome in evidence["direct"]["outcomes"]:
        for step in outcome["replay"]["steps"]:
            for witness_id in (
                *step["required_witness_ids"],
                *step["produced_witness_ids"],
                *step["missing_witness_ids"],
            ):
                if witness_id not in witness_registry:
                    raise AssertionError("direct replay witness escaped registry")
        outcome["cooutput_fates"] = checker._expected_direct_cooutput_fates(
            outcome=outcome, replay=outcome["replay"],
            witnesses=witness_objects,
            atomic_variant=(
                None if outcome["atomic_variant_id"] is None else
                variant_by_id[outcome["atomic_variant_id"]]
            ),
        )
    direct_payload = {
        "schema": "plan24_independent_direct_evidence_v1",
        "witnesses": evidence["direct"]["witnesses"],
        "pairs": evidence["direct"]["pairs"],
        "outcomes": evidence["direct"]["outcomes"],
        "defect_annotations": _synthetic_defect_annotations(
            evidence["direct"]["outcomes"], handoff,
            evidence["direct"]["witnesses"],
        ),
        "counts": evidence["direct"]["counts"],
    }
    evidence["direct"]["defect_annotations"] = direct_payload[
        "defect_annotations"
    ]
    evidence["direct"]["digest"] = stable_digest(direct_payload)
    evidence["diagnostics"] = _synthetic_diagnostics(evidence["direct"])

    residual_rows = []
    candidate_sets = []
    causal_seams = []
    for outcome in evidence["direct"]["outcomes"]:
        residual_id = stable_digest({
            "test": "evidence-residual", "outcome": outcome["outcome_id"],
        })
        residual_rows.append({
            "residual_id": residual_id,
            "outcome_ids": [outcome["outcome_id"]],
            "pair_id": outcome["pair_id"], "arm_id": outcome["arm_id"],
            "mode": outcome["mode"],
            "operational_context_id": stable_digest({
                "test": "operational-context", "residual": residual_id,
            }),
            "interface_id": stable_digest({
                "test": "interface", "residual": residual_id,
            }),
            "missing_witness_ids": outcome["missing_witness_ids"],
            "baseline_missing_witness_ids": outcome[
                "baseline_missing_witness_ids"
            ],
            "context_obstruction_charges": outcome[
                "context_obstruction_charges"
            ],
            "baseline_context_obstruction_charges": outcome[
                "baseline_context_obstruction_charges"
            ],
            "failing_stage": outcome["failing_stage"],
            "failure_reason": outcome["failure_reason"],
            "remaining_suffix_roles": outcome["remaining_suffix_roles"],
            "provider_readiness": "context_blocked",
            "provider_route_ids": [_identifier(
                f"provider-route:{residual_id}"
            )],
            "provider_first_failures": ["endpoint_absent"],
            "dominating_residual_id": None,
            "frontier_peak": outcome["frontier_peak"],
            "atomic_interface_arity": outcome["atomic_interface_arity"],
        })
        missing = tuple(checker._literal_witness(
            witness_registry[witness_id]
        ) for witness_id in outcome["missing_witness_ids"])
        matches = []
        if missing:
            for service in services.services:
                matches.extend(
                    [service.service_id, stable_digest(payload)]
                    for payload in checker._independent_endpoint_match_payloads(
                        residual_id, missing, service,
                    )
                )
        if not missing:
            # The live coordinator sends only positive operational residuals
            # to the service scheduler.  Zero-witness context obstructions
            # stay in residual evidence and never acquire a candidate row.
            continue
        candidate_sets.append({
            "residual_id": residual_id,
            "matches": sorted(matches),
        })
        source = residual_rows[-1]
        for seam in checker._SERVICE_SEAMS:
            reachability, blocked_stage, reason = (
                checker._expected_seam_reachability(source, seam)
            )
            context_id = None
            context_snapshot = None
            if reachability == "reachable":
                pair = pair_by_id[outcome["pair_id"]]
                context_id, context_snapshot = _service_context_snapshot(
                    handoff=handoff, residual_id=residual_id,
                    pair_id=outcome["pair_id"], arm_id=outcome["arm_id"],
                    mode=outcome["mode"],
                    variant=outcome["atomic_variant_id"], seam=seam,
                    residual_row=source, outcome=outcome,
                    raw_handoff=raw_handoff,
                    consumer_operation=handoff.consumer_operation_by_id[
                        pair["consumer_operation_id"]
                    ],
                    chart_operation=handoff.chart_operation_by_id[
                        pair["chart_operation_id"]
                    ],
                    chart_contract=chart_by_pair[outcome["pair_id"]],
                    atomic_variant=(
                        None if outcome["atomic_variant_id"] is None else
                        variant_by_id[outcome["atomic_variant_id"]]
                    ),
                    pair_variants={
                        row["variant_id"]: row for row in pair["variants"]
                    },
                )
            causal_seams.append({
                "residual_id": residual_id, "pair_id": outcome["pair_id"],
                "arm_id": outcome["arm_id"], "mode": outcome["mode"],
                "atomic_variant_id": outcome["atomic_variant_id"],
                "seam": seam,
                "context_id": context_id,
                "reachability": reachability,
                "blocked_after_stage": blocked_stage,
                "failure_reason": reason,
                "context_snapshot": context_snapshot,
            })
    residual_index = {
        "witness_by_id": {
            witness_id: checker._literal_witness(row)
            for witness_id, row in witness_registry.items()
        },
        "by_id": {row["residual_id"]: row for row in residual_rows},
        "operational_ids": tuple(sorted(
            row["residual_id"] for row in residual_rows
        )),
    }
    expected_matches = checker._independent_candidate_sets(
        residual_index, services,
    )
    candidate_census = checker._independent_candidate_census(
        residual_index, services,
    )
    for candidate in candidate_sets:
        residual_id = candidate["residual_id"]
        if candidate["matches"] != [
            list(row) for row in expected_matches.get(residual_id, ())
        ]:
            raise AssertionError("synthetic candidate enumeration drifted")
        candidate.update(candidate_census[residual_id])
    residual_rows.sort(key=lambda row: row["residual_id"])
    interfaces = _bind_residual_descriptors(
        residual_rows, evidence["direct"]["outcomes"],
        evidence["direct"]["witnesses"],
    )
    operational_ids, interface_maps, frontier_ids = (
        _synthetic_residual_frontier(
            residual_rows, interfaces, deferred=False,
        )
    )
    if set(operational_ids) != {
        row["residual_id"] for row in residual_rows
    }:
        raise AssertionError("synthetic schedule contains dominated queries")
    positive_frontier_count = sum(
        bool(next(row for row in residual_rows
                  if row["residual_id"] == residual_id)[
                      "missing_witness_ids"
                  ]) for residual_id in frontier_ids
    )
    residual_counts = {
        "residual_count": len(residual_rows),
        "operational_minimal_count": len(operational_ids),
        "scientific_frontier_count": len(frontier_ids),
        "positive_frontier_count": positive_frontier_count,
        "zero_witness_frontier_count": (
            len(frontier_ids) - positive_frontier_count
        ),
        "strict_improvement_count": 0,
        "scientific_frontier_deferred": False,
    }
    residual_payload = {
        "schema": "plan24_independent_residual_evidence_v1",
        "rows": residual_rows, "interface_maps": interface_maps,
        "scientific_frontier_ids": frontier_ids,
        "strict_improvement_ids": [], "counts": residual_counts,
    }
    evidence["residual"] = {
        "rows": residual_rows, "interface_maps": interface_maps,
        "scientific_frontier_ids": frontier_ids,
        "strict_improvement_ids": [], "counts": residual_counts,
        "digest": stable_digest(residual_payload),
    }

    candidate_sets.sort(key=lambda row: row["residual_id"])
    causal_seams.sort(key=lambda row: (
        row["residual_id"], row["mode"],
        "" if row["atomic_variant_id"] is None
        else row["atomic_variant_id"],
        checker._SERVICE_SEAMS.index(row["seam"]), str(row["context_id"]),
    ))
    reachable = [{
        key: row[key] for key in (
            "residual_id", "pair_id", "arm_id", "mode",
            "atomic_variant_id", "seam", "context_id",
        )
    } for row in causal_seams if row["reachability"] == "reachable"]
    candidates_by_id = {
        row["residual_id"]: tuple(tuple(match) for match in row["matches"])
        for row in candidate_sets
    }
    descriptors = tuple(checker._schedule_descriptors(
        reachable, candidates_by_id,
    ))
    service_by_id = {row.service_id: row for row in services.services}
    context_by_id = {
        row["context_id"]: row["context_snapshot"]
        for row in causal_seams if row["context_id"] is not None
    }
    residual_by_id = {row["residual_id"]: row for row in residual_rows}
    joins = []
    joins_by_residual = {}
    join_statuses_by_residual = {}
    for ordinal, descriptor in enumerate(descriptors):
        service = service_by_id[descriptor["service_id"]]
        residual_row = residual_by_id[descriptor["residual_id"]]
        missing = tuple(checker._literal_witness(
            witness_registry[witness_id]
        ) for witness_id in residual_row["missing_witness_ids"])
        endpoint = next(
            payload for payload in checker._independent_endpoint_match_payloads(
                descriptor["residual_id"], missing, service,
            )
            if stable_digest(payload)
            == descriptor["produced_gauge_choice_id"]
        )
        context = context_by_id[descriptor["context_id"]]
        required = service.operation.required_terms
        produced = service.operation.produced_terms
        formal_context = checker._literal_witness(
            context["formal_hole_witness"]
        )
        formal_conflict = any(
            checker.full_witness_class_id(row)
            == checker.full_witness_class_id(formal_context)
            or descriptor["seam"] == "before_formal_entrance"
            and row.column == formal_context.column
            for row in (*required, *produced)
        )
        circular = (
            not formal_conflict
            and bool({
                checker.full_witness_class_id(row) for row in required
            } & set(context["later_output_class_ids"]))
        )
        status = (
            "protected_context_conflict" if formal_conflict
            else "circular_dependency" if circular
            else "source_prerequisite_absent"
        )
        join_missing = (
            missing if formal_conflict else required
        )
        conflict_ids = (
            [_identifier(f"formal-conflict:{ordinal}")]
            if formal_conflict else []
        )
        schedule_row_id = _identifier(f"schedule-row:{ordinal}")
        join_payload = {
            "schema": "plan24_service_join_v1",
            "schedule_row_id": schedule_row_id,
            "schedule_ordinal": ordinal,
            "service_id": service.service_id,
            "seam": descriptor["seam"],
            "required_terms": [row.to_data() for row in required],
            "produced_terms": [row.to_data() for row in produced],
            "gauge_adapter_ids": list(endpoint["gauge_adapter_ids"]),
            "before_state_id": context["before_state_id"],
            "after_state_id": None,
            "missing_terms": [row.to_data() for row in join_missing],
            "extra_output_terms": [
                next(row for row in produced
                     if row.term_sha256 == witness_id).to_data()
                for witness_id in endpoint["extra_output_witness_ids"]
            ],
            "context_conflict_ids": conflict_ids,
            "status": status,
            "circular": circular, "exact_729_replay": True,
            "conditional_suffix_success": False,
        }
        join_id = stable_digest(join_payload)
        pending_source = [
            checker._literal_witness(item["witness"])
            for item in context["live_occurrences"]
        ]
        source_missing = []
        for wanted in required:
            found = next((
                position for position, actual in enumerate(pending_source)
                if actual.term_sha256 == wanted.term_sha256
            ), None)
            if found is None:
                wanted_class = checker.full_witness_class_id(wanted)
                found = next((
                    position for position, actual
                    in enumerate(pending_source)
                    if checker.full_witness_class_id(actual) == wanted_class
                ), None)
            if found is None:
                source_missing.append(wanted.term_sha256)
            else:
                pending_source.pop(found)
        join = {
            **join_payload, "join_id": join_id,
            "selected_occurrence_ids": [],
            "source_missing_witness_ids": sorted(source_missing),
            "required_gauge_adapters": [],
            "source_transaction_status": "rolled_back",
            "applied_occurrences": [], "applied_state_id": None,
            "applied_peak_weight": None,
            "remaining_resource_ids_before": list(
                context["remaining_resource_ids"]
            ),
            "used_resource_ids_before": list(
                context["used_resource_ids"]
            ),
            "remaining_resource_ids_after": list(
                context["remaining_resource_ids"]
            ),
            "used_resource_ids_after": list(
                context["used_resource_ids"]
            ),
            "suffix_trace": None,
        }
        joins.append(join)
        joins_by_residual.setdefault(descriptor["residual_id"], []).append(
            join_id
        )
        join_statuses_by_residual.setdefault(
            descriptor["residual_id"], set()
        ).add(status)
    for row in residual_rows:
        route_ids = sorted(joins_by_residual.get(row["residual_id"], ()))
        if not row["missing_witness_ids"]:
            row["provider_readiness"] = "not_queried_zero_witness"
            row["provider_route_ids"] = []
            row["provider_first_failures"] = []
        elif route_ids:
            row["provider_readiness"] = "context_blocked"
            row["provider_route_ids"] = route_ids
            row["provider_first_failures"] = sorted({
                checker._PROVIDER_FAILURE_BY_JOIN_STATUS[status]
                for status in join_statuses_by_residual[row["residual_id"]]
            })
        else:
            row["provider_readiness"] = "no_provider"
            row["provider_route_ids"] = []
            row["provider_first_failures"] = []
    operational_ids, interface_maps, frontier_ids = (
        _synthetic_residual_frontier(
            residual_rows, interfaces, deferred=False,
        )
    )
    positive_frontier_count = sum(
        bool(next(row for row in residual_rows
                  if row["residual_id"] == residual_id)[
                      "missing_witness_ids"
                  ]) for residual_id in frontier_ids
    )
    residual_counts = {
        "residual_count": len(residual_rows),
        "operational_minimal_count": len(operational_ids),
        "scientific_frontier_count": len(frontier_ids),
        "positive_frontier_count": positive_frontier_count,
        "zero_witness_frontier_count": (
            len(frontier_ids) - positive_frontier_count
        ),
        "strict_improvement_count": 0,
        "scientific_frontier_deferred": False,
    }
    residual_payload = {
        "schema": "plan24_independent_residual_evidence_v1",
        "rows": residual_rows, "interface_maps": interface_maps,
        "scientific_frontier_ids": frontier_ids,
        "strict_improvement_ids": [], "counts": residual_counts,
    }
    evidence["residual"] = {
        "rows": residual_rows, "interface_maps": interface_maps,
        "scientific_frontier_ids": frontier_ids,
        "strict_improvement_ids": [], "counts": residual_counts,
        "digest": stable_digest(residual_payload),
    }
    ordering_digest = checker._stream_digest(
        "plan24_service_schedule_order_v1",
        ({"ordinal": index, "key": list(row.values())}
         for index, row in enumerate(descriptors)),
    )
    payload_digest = checker._stream_digest(
        "plan24_service_schedule_payload_v1", descriptors,
    )
    schedule_counts = {
        "candidate_set_count": len(candidate_sets),
        "context_count": len(reachable),
        "causal_seam_count": len(causal_seams),
        "total_rows": len(descriptors),
        "processed_rows": len(descriptors), "success_rows": 0,
        "pending_residual_count": 0,
        "join_result_count": len(joins),
        "bucket_union_residual_service_incidence_count": sum(
            row["bucket_union_service_count"] for row in candidate_sets
        ),
        "full_coverage_residual_service_incidence_count": sum(
            row["full_coverage_service_count"] for row in candidate_sets
        ),
        "full_coverage_residual_choice_incidence_count": sum(
            row["full_coverage_choice_count"] for row in candidate_sets
        ),
        "partial_coverage_rejected_residual_service_incidence_count": sum(
            row["partial_coverage_rejected_count"] for row in candidate_sets
        ),
        "zero_witness_excluded_residual_count": sum(
            row["zero_witness_excluded"] for row in candidate_sets
        ),
    }
    result_runs = []
    for index, join in enumerate(joins):
        if result_runs and result_runs[-1]["status"] == join["status"]:
            result_runs[-1]["stop"] = index + 1
        else:
            result_runs.append({
                "start": index, "stop": index + 1,
                "status": join["status"],
            })
    schedule_payload = {
        "schema": "plan24_independent_schedule_evidence_v1",
        "candidate_sets": candidate_sets, "causal_seams": causal_seams,
        "manifest": {
            "total_rows": len(descriptors),
            "ordering_rule": checker._SCHEDULE_ORDERING_RULE,
            "ordering_digest": ordering_digest,
            "payload_digest": payload_digest,
        },
        "result_runs": result_runs,
        "join_results": joins,
        "cursor": None, "complete": True,
        "counts": schedule_counts,
    }
    evidence["schedule"] = {
        **schedule_payload, "digest": stable_digest(schedule_payload),
    }
    evidence["decision"] = {
        "code": "E",
        "digest": stable_digest({
            "schema": "plan24_independent_decision_evidence_v1",
            "code": "E", "direct_digest": evidence["direct"]["digest"],
            "residual_digest": evidence["residual"]["digest"],
            "schedule_digest": evidence["schedule"]["digest"],
        }),
    }
    evidence["evidence_sha256"] = stable_digest({
        "schema": "plan24_independent_evidence_v1",
        "raw_handoff": evidence["raw_handoff"],
        "raw_direct_algebra": evidence["raw_direct_algebra"],
        "raw_service_quotient": evidence["raw_service_quotient"],
        "inverse_control_digest": evidence["inverse_controls"]["digest"],
        "inherited_contract_digest": evidence[
            "inherited_contract_rows"
        ]["digest"],
        "diagnostic_digest": evidence["diagnostics"]["digest"],
        "direct_digest": evidence["direct"]["digest"],
        "residual_digest": evidence["residual"]["digest"],
        "schedule_digest": evidence["schedule"]["digest"],
        "decision": evidence["decision"],
    })
    return evidence


def _refresh_top_level_evidence_digests(evidence):
    """Rebind enclosing digests after a hostile nested-payload mutation."""

    direct_payload = {
        "schema": "plan24_independent_direct_evidence_v1",
        "witnesses": evidence["direct"]["witnesses"],
        "pairs": evidence["direct"]["pairs"],
        "outcomes": evidence["direct"]["outcomes"],
        "defect_annotations": evidence["direct"]["defect_annotations"],
        "counts": evidence["direct"]["counts"],
    }
    evidence["direct"]["digest"] = stable_digest(direct_payload)
    evidence["decision"]["digest"] = stable_digest({
        "schema": "plan24_independent_decision_evidence_v1",
        "code": evidence["decision"]["code"],
        "direct_digest": evidence["direct"]["digest"],
        "residual_digest": evidence["residual"]["digest"],
        "schedule_digest": (
            None if evidence["schedule"] is None
            else evidence["schedule"]["digest"]
        ),
    })
    evidence["evidence_sha256"] = stable_digest({
        "schema": "plan24_independent_evidence_v1",
        "raw_handoff": evidence["raw_handoff"],
        "raw_direct_algebra": evidence["raw_direct_algebra"],
        "raw_service_quotient": evidence["raw_service_quotient"],
        "inverse_control_digest": evidence["inverse_controls"]["digest"],
        "inherited_contract_digest": evidence[
            "inherited_contract_rows"
        ]["digest"],
        "diagnostic_digest": evidence["diagnostics"]["digest"],
        "direct_digest": evidence["direct"]["digest"],
        "residual_digest": evidence["residual"]["digest"],
        "schedule_digest": (
            None if evidence["schedule"] is None
            else evidence["schedule"]["digest"]
        ),
        "decision": evidence["decision"],
    })


def _refresh_residual_evidence_digests(evidence):
    """Rebind a hostile residual payload through its enclosing envelopes."""

    residual = evidence["residual"]
    payload = {
        "schema": "plan24_independent_residual_evidence_v1",
        "rows": residual["rows"],
        "interface_maps": residual["interface_maps"],
        "scientific_frontier_ids": residual["scientific_frontier_ids"],
        "strict_improvement_ids": residual["strict_improvement_ids"],
        "counts": residual["counts"],
    }
    residual["digest"] = stable_digest(payload)
    _refresh_top_level_evidence_digests(evidence)


class Plan24ApolyRawOperandBoundaryTests(unittest.TestCase):
    def test_potential_edge_has_an_independent_identity_namespace(self) -> None:
        cuts = tuple(sorted((_identifier("edge-left"), _identifier("edge-right"))))
        relation_id = _identifier("inherited-star-relation")
        edge_id = checker._potential_edge_id(cuts, ())
        self.assertNotEqual(edge_id, relation_id)
        self.assertEqual(edge_id, stable_digest({
            "schema": "plan24_potential_edge_v1",
            "cut_ids": list(cuts), "signed_counter": [],
            "tensor_entries": [], "executable": False,
        }))

    def test_factor_operands_precede_termkey_projection(self) -> None:
        """A chart leaf projection cannot replace its literal factor side."""

        from plan21_records import WitnessOperand

        witness = _literal_witness(0)
        operand = WitnessOperand.create(witness.term_key, witness.factors)
        raw = SimpleNamespace(
            required_terms=(witness.term_key,),
            produced_terms=(witness.term_key,),
            required_operands=(operand,),
            produced_operands=(operand,),
        )
        required, produced = checker.operation_sides(raw)
        self.assertEqual(required, (witness,))
        self.assertEqual(produced, (witness,))

    def test_defect_profile_identity_uses_semantic_not_occurrence_id_order(
        self,
    ) -> None:
        from test_plan24_service_lift import _Fixture
        from u3_plan18_cover import defect_profile

        fixture = _Fixture()
        semantic = tuple(
            row.witness for row in fixture.prefix.live_occurrences
        )
        opaque = tuple(
            row.witness for row in sorted(
                fixture.prefix.live_occurrences,
                key=lambda row: row.occurrence_id,
            )
        )
        self.assertNotEqual(
            [row.term_sha256 for row in semantic],
            [row.term_sha256 for row in opaque],
        )
        semantic_profile = defect_profile(semantic)
        opaque_profile = defect_profile(opaque)
        self.assertEqual(semantic_profile.v_cells, opaque_profile.v_cells)
        self.assertEqual(semantic_profile.u0_cells, opaque_profile.u0_cells)
        self.assertEqual(semantic_profile.u1_cells, opaque_profile.u1_cells)
        self.assertNotEqual(
            semantic_profile.input_binding, opaque_profile.input_binding,
        )
        self.assertEqual(
            defect_profile(checker._canonical_multiset(opaque)),
            semantic_profile,
        )


class Plan24ApolyCheapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.checked_domain = _synthetic_checked_domain()

    def test_checker_import_boundary_is_structural(self) -> None:
        source = Path(checker.__file__).read_text(encoding="utf-8")
        tree = ast.parse(source)
        modules = []
        imported_names = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                modules.extend(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                modules.append(node.module or "")
                imported_names.extend(alias.name for alias in node.names)

        self.assertNotIn("u3_plan23_ingress", modules)
        self.assertNotIn("plan23_apoly_check", modules)
        self.assertFalse(any(
            module == "plan24_records" or module.startswith("u3_plan24")
            for module in modules
        ))
        for producer_helper in (
            "witness_class", "resolve_witness", "negate_witness",
            "witness_from_rank_one", "full_witness_class_id",
        ):
            self.assertNotIn(producer_helper, imported_names)

    def test_factor_gauge_is_rebuilt_from_raw_triples(self) -> None:
        witness = _literal_witness(0)
        self.assertEqual(
            checker.expand_factor_triple(witness.factors), witness.entries,
        )
        representatives = checker.enumerate_sign_gauges(witness)
        self.assertEqual(len(representatives), 4)
        self.assertEqual(len({row.factors for row in representatives}), 4)
        self.assertTrue(all(
            checker.expand_factor_triple(row.factors) == witness.entries
            for row in representatives
        ))

        alternate = next(
            row for row in representatives if row.factors != witness.factors
        )
        alternate_witness = _witness_from_factors(
            witness.column, alternate.factors,
        )
        self.assertNotEqual(witness.term_sha256,
                            alternate_witness.term_sha256)
        self.assertEqual(
            checker.full_witness_class_id(witness),
            checker.full_witness_class_id(alternate_witness),
        )
        self.assertNotEqual(
            checker.gauge_adapter_id(witness, alternate_witness),
            checker.gauge_adapter_id(alternate_witness, witness),
        )
        hostile = list(list(row) for row in witness.factors)
        leading_index = next(
            index for index, value in enumerate(hostile[0]) if value
        )
        hostile[0][leading_index] = 2
        with self.assertRaisesRegex(
            checker.Plan24ApolyCheckError, "non-unit",
        ):
            checker.normalize_factor_gauge(hostile)

    def test_atomic_counter_preserves_multiplicity_and_exactness(self) -> None:
        a, m, t = _named_a_m_t()
        inverse = _operation("inverse", (a, m), (t,))
        singleton_chart = _operation("singleton-chart", (a,), (a,))
        result = checker.compose_atomic_counter(inverse, singleton_chart)
        a_class = checker.full_witness_class_id(a)
        self.assertEqual(dict(result.raw_required_class_counts)[a_class], 2)
        self.assertEqual(dict(result.canceled_class_counts)[a_class], 2)
        self.assertEqual(dict(result.required_class_counts)[a_class], 1)
        self.assertEqual(result.cancellation_pairing_count, 1)
        self.assertTrue(result.exact_729_replay)

        malformed = _operation("malformed", (a,), (m,))
        with self.assertRaisesRegex(
            checker.Plan24ApolyCheckError, "not an exact",
        ):
            checker.compose_atomic_counter(inverse, malformed)

    def test_service_reduction_cancels_only_opposite_multiplicity(self) -> None:
        from u3_plan18_cover import negate_witness

        canceling = _literal_witness(1)
        survivor = _literal_witness(2)
        source = SimpleNamespace(
            normal_form_id=_identifier("canceling-source"),
            required_terms=(canceling, negate_witness(canceling), survivor),
            produced_terms=(survivor,), boundary_entries=(), identity=False,
            provenance_ids=(),
        )
        row = checker.adapt_raw_service(
            source, "plan21_closed_normal_form", 1,
        )
        self.assertEqual(
            row.raw_shape_disposition,
            "repeated_required_endpoint_not_coordinate_applicable",
        )
        self.assertEqual(row.raw_required_collision_columns,
                         ((canceling.column, 2),))
        self.assertEqual(len(row.canceled_opposite_witness_pairs), 1)
        self.assertEqual(row.reduced_required_terms, (survivor,))
        self.assertEqual(row.reduced_produced_terms, (survivor,))
        self.assertTrue(row.coordinate_executable)

        repeated = SimpleNamespace(
            normal_form_id=_identifier("same-sign-source"),
            required_terms=(survivor, survivor),
            produced_terms=(survivor, survivor), boundary_entries=(),
            identity=False, provenance_ids=(),
        )
        blocked = checker.adapt_raw_service(
            repeated, "plan21_closed_normal_form", 1,
        )
        self.assertFalse(blocked.canceled_opposite_witness_pairs)
        self.assertEqual(
            blocked.reduced_shape_disposition,
            "repeated_required_endpoint_not_coordinate_applicable",
        )
        self.assertFalse(blocked.coordinate_executable)

    def test_service_quotient_retains_raw_adaptation_membership(self) -> None:
        witness = _literal_witness(3)
        sources = tuple(
            _operation(f"identity-source-{index}", (witness,), (witness,))
            for index in range(2)
        )
        quotient = checker.reconstruct_service_quotient({
            "z1_z2": sources,
        })
        self.assertEqual(len(quotient.adaptations), 4)
        self.assertEqual(len(quotient.services), 1)
        self.assertEqual(
            quotient.services[0].source_adaptation_ids,
            tuple(sorted(row.adaptation_id for row in quotient.adaptations)),
        )
        summary = checker.compare_service_payload(
            quotient, quotient.summary(),
        )
        self.assertEqual(summary["service_count"], 1)
        forged = dict(summary)
        forged["service_count"] = 2
        with self.assertRaisesRegex(
            checker.Plan24ApolyCheckError, "differs",
        ):
            checker.compare_service_payload(quotient, forged)

    def test_raw_handoff_finds_seven_arms_inverse_and_12_pairs(self) -> None:
        a, m, t = _named_a_m_t()
        missing = tuple(_literal_witness(column) for column in range(4, 10))
        clean = _operation("clean-entrance", (a, m), (t,))
        decorated = tuple(
            _operation(
                f"decorated-entrance-{index}", (t, witness), (t, witness),
            )
            for index, witness in enumerate(missing)
        )
        alternate = SimpleNamespace(
            pinned_label="alternate", edge_signs=(("A", 1),),
        )
        edge = SimpleNamespace(role="A", signed_witnesses=((1, t),))
        signed_k4 = SimpleNamespace(
            flat_sectors=(alternate,), edges=(edge,),
        )
        expansion = _operation("direct-expansion", (t,), (a, m))
        inverse = _operation("structural-inverse", (a, m), (t,))
        consumers = (inverse,) + tuple(
            _operation(f"noninverse-{index}", (m,), (m,))
            for index in range(3)
        )
        charts = tuple(SimpleNamespace(
            item_id=_identifier(f"chart-item-{index}"),
            normal_form=_operation(f"chart-{index}", (a,), (a,)),
        ) for index in range(4))
        handoff = checker.reconstruct_raw_handoff(
            source_terms=(a, t), signed_k4_context=signed_k4,
            z2_operations=(clean,) + decorated,
            direct_expansion=expansion, r1_consumers=consumers,
            charts=charts, exposed_a_plus=t,
        )
        summary = handoff.summary()
        self.assertEqual(summary["entrance_count"], 7)
        self.assertEqual(summary["cooutput_count_histogram"], {"0": 1, "1": 6})
        self.assertEqual(summary["pair_count"], 12)
        self.assertEqual(summary["abstract_mode_count"], 36)
        self.assertEqual(summary["direct_arm_trial_count"], 252)
        self.assertEqual(summary["mode_expanded_inverse_control_count"], 84)
        self.assertEqual(handoff.inverse_consumer_id, inverse.operation_id)
        self.assertEqual(len(handoff.noninverse_consumer_ids), 3)
        checker.compare_handoff_payload(
            handoff, {"independent_handoff": summary},
        )

        forged = dict(summary)
        forged["pair_count"] = 16
        with self.assertRaisesRegex(
            checker.Plan24ApolyCheckError, "differs",
        ):
            checker.compare_handoff_payload(handoff, forged)

    def test_handoff_rejects_exposed_base_sector_substitution(self) -> None:
        a, _m, t = _named_a_m_t()
        alternate = SimpleNamespace(
            pinned_label="alternate", edge_signs=(("A", 1),),
        )
        context = SimpleNamespace(
            flat_sectors=(alternate,),
            edges=(SimpleNamespace(
                role="A", signed_witnesses=((1, t),),
            ),),
        )
        with self.assertRaisesRegex(
            checker.Plan24ApolyCheckError, "disagrees",
        ):
            checker._alternate_a_plus(context, a)

    def test_direct_exact_first_and_zero_witness_charge_contracts(self) -> None:
        base = _literal_witness(10)
        gauge = _witness_from_factors(
            base.column,
            (
                tuple(-value for value in base.factors[0]),
                tuple(-value for value in base.factors[1]),
                base.factors[2],
            ),
        )
        first, second = sorted((base, gauge), key=checker._witness_sort_key)
        live = checker._relative_occurrence_row(
            witness=second, owners=("owner:exact-first",),
            origin="named_source", operation_id=None, provenance_ids=(),
            instance_ordinal=0,
        )
        live_with_id = {**live, "witness_id": second.term_sha256}
        _selected, expected_missing, full_adapters = (
            checker._expected_trace_selection((live_with_id,), (first, second))
        )
        self.assertEqual(expected_missing, (second,))
        supplied_adapters = [{
            "source_witness_id": row["source_witness"]["term_sha256"],
            "target_witness_id": row["target_witness"]["term_sha256"],
            "adapter_id": row["adapter_id"],
        } for row in full_adapters]
        self.assertEqual(
            checker._partition_required_multiset(
                required_ids=tuple(sorted((
                    first.term_sha256, second.term_sha256,
                ))),
                present_occurrence_ids=(live["occurrence_id"],),
                missing_ids=(second.term_sha256,),
                occurrence_by_id={live["occurrence_id"]: live_with_id},
                witnesses={
                    first.term_sha256: first, second.term_sha256: second,
                },
                supplied_adapters=supplied_adapters,
                label="gauge multiplicity regression",
            ),
            supplied_adapters,
        )

        # Opaque-ID/insertion order must not choose the owner when two exact
        # instances exist; instance ordinal is earlier in the producer key.
        low = checker._relative_occurrence_row(
            witness=base, owners=("owner:low",), origin="named_source",
            operation_id=None, provenance_ids=(), instance_ordinal=0,
        )
        high = checker._relative_occurrence_row(
            witness=base, owners=("owner:high",), origin="named_source",
            operation_id=None, provenance_ids=(), instance_ordinal=1,
        )
        checker._partition_required_multiset(
            required_ids=(base.term_sha256,),
            present_occurrence_ids=(low["occurrence_id"],), missing_ids=(),
            occurrence_by_id={
                high["occurrence_id"]: {
                    **high, "witness_id": base.term_sha256,
                },
                low["occurrence_id"]: {
                    **low, "witness_id": base.term_sha256,
                },
            },
            witnesses={base.term_sha256: base}, supplied_adapters=(),
            label="canonical occurrence order regression",
        )

        zero_witness_outcome = {
            "prefix_admissibility_status": "admissible",
            "missing_witness_ids": [],
            "failing_stage": "R1_consumer",
            "status": "context_obstruction",
            "failure_reason": "repeated_support_column",
            "context_obstruction_charges": sorted((
                "reason:repeated_support_column",
                "reason:producer_added_charge",
            )),
        }
        self.assertEqual(
            (zero_witness_outcome["prefix_admissibility_status"],
             zero_witness_outcome["missing_witness_ids"]),
            ("admissible", []),
        )
        with self.assertRaisesRegex(
            checker.Plan24ApolyCheckError,
            "failure reason or charge set differs from its exact locus",
        ):
            checker._check_exact_direct_failure_contract(
                outcome=zero_witness_outcome,
                expected_reason="repeated_support_column",
                expected_collision_columns=(), expected_missing_ids=(),
                remaining_resource_ids=(), success=False,
            )

    def test_neutral_evidence_validates_literal_sections_and_decision(self) -> None:
        handoff, algebra, services = self.checked_domain
        evidence = _valid_independent_evidence(handoff, algebra, services)
        checked = checker.validate_independent_evidence(
            evidence, handoff=handoff, algebra=algebra, services=services,
        )
        self.assertEqual(checked["decision"], "A")
        self.assertEqual(
            checked["direct"]["counts"]["logical_trial_count"], 252,
        )
        compact = checker.compact_checked_evidence(checked)
        for section in (
            "inverse_controls", "inherited_contract_rows", "diagnostics",
            "direct", "residual",
        ):
            self.assertEqual(
                compact[section], {
                    "counts": checked[section]["counts"],
                    "digest": checked[section]["digest"],
                },
            )
        self.assertIsNone(compact["schedule"])
        self.assertEqual(compact["steering"]["decision"], "A")
        self.assertEqual(
            compact["steering"]["direct_success_outcome_ids"],
            sorted(
                row["outcome_id"] for row in checked["direct"]["outcomes"]
                if row["status"] == "conditional_suffix"
            ),
        )
        self.assertEqual(
            compact["steering"]["service_success_join_ids"], [],
        )
        self.assertEqual(
            algebra.summary()["mode_expanded_inverse_control_count"], 84,
        )
        self.assertTrue(all(
            count == 2 for _chart, count in algebra.inverse_x_multiplicities
        ))
        self.assertTrue(all(
            checker._signed_witness_counter(
                tuple(checker._literal_witness(row)
                      for row in star["left_terms"]),
                tuple(checker._literal_witness(row)
                      for row in star["right_terms"]),
            )
            for star in evidence["diagnostics"]["star_equalities"]
        ))

        handoff, algebra, services = self.checked_domain
        original = _valid_independent_evidence(handoff, algebra, services)

        rebound = deepcopy(original)
        row = rebound["residual"]["rows"][0]
        other_pair = next(
            pair["pair_id"] for pair in rebound["direct"]["pairs"]
            if pair["pair_id"] != row["pair_id"]
        )
        row["operational_context"]["pair_id"] = other_pair
        context_payload = {
            key: value for key, value in row["operational_context"].items()
            if key != "operational_context_id"
        }
        rebound_id = stable_digest(context_payload)
        row["operational_context"]["operational_context_id"] = rebound_id
        row["operational_context_id"] = rebound_id
        _refresh_residual_evidence_digests(rebound)
        with self.assertRaisesRegex(
            checker.Plan24ApolyCheckError,
            "context or interface differs",
        ):
            checker.validate_independent_evidence(
                rebound, handoff=handoff, algebra=algebra,
                services=services,
            )

        source = deepcopy(original["residual"]["rows"][0]["interface"])
        destination = deepcopy(source)
        destination["residual_id"] = _identifier(
            "hostile-compatible-destination",
        )
        interface_payload = {
            key: value for key, value in destination.items()
            if key != "interface_id"
        }
        destination["interface_id"] = stable_digest(interface_payload)
        interfaces = {
            source["residual_id"]: source,
            destination["residual_id"]: destination,
        }
        expected = checker._expected_residual_interface_maps(
            interfaces, interfaces,
        )
        self.assertEqual(len(expected), 1)
        self.assertEqual(
            checker._normalize_residual_interface_maps(
                expected, interfaces=interfaces,
                operational_ids=interfaces, deferred=False,
            ),
            expected,
        )
        with self.assertRaisesRegex(
            checker.Plan24ApolyCheckError, "map inventory differs",
        ):
            checker._normalize_residual_interface_maps(
                [], interfaces=interfaces,
                operational_ids=interfaces, deferred=False,
            )
        forged = deepcopy(expected)
        forged[0]["map_id"] = _identifier("forged-interface-map")
        with self.assertRaisesRegex(
            checker.Plan24ApolyCheckError, "map inventory differs",
        ):
            checker._normalize_residual_interface_maps(
                forged, interfaces=interfaces,
                operational_ids=interfaces, deferred=False,
            )

    def test_route_demand_and_ordered_baseline_are_not_rehashable(self) -> None:
        handoff, algebra, services = self.checked_domain
        original = _valid_independent_evidence(handoff, algebra, services)

        demand = deepcopy(original)
        outcome = next(
            row for row in demand["direct"]["outcomes"]
            if row["mode"] != "R_then_X" and row["status"] == "blocked"
            and row["replay"]["steps"][-1]["missing_witness_ids"]
        )
        actual_step_missing = tuple(
            outcome["replay"]["steps"][-1]["missing_witness_ids"]
        )
        witnesses = {
            row["term_sha256"]: checker._literal_witness(row)
            for row in demand["direct"]["witnesses"]
        }
        live = tuple(
            witnesses[row["witness"]["term_sha256"]]
            for row in outcome["replay"]["live_occurrences"]
        )
        forged_missing = next(
            witness_id for witness_id, witness in witnesses.items()
            if witness_id not in actual_step_missing and all(
                checker.full_witness_class_id(witness)
                != checker.full_witness_class_id(actual)
                for actual in live
            )
        )
        outcome["missing_witness_ids"] = [forged_missing]
        replay = outcome["replay"]
        replay["required_witness_ids"] = [forged_missing]
        replay["present_occurrence_ids"] = []
        replay["missing_witness_ids"] = [forged_missing]
        replay["gauge_adapters"] = []
        replay["extra_witness_ids"] = sorted(
            row["witness"]["term_sha256"]
            for row in replay["live_occurrences"]
        )
        residual = next(
            row for row in demand["residual"]["rows"]
            if row["outcome_ids"] == [outcome["outcome_id"]]
        )
        residual["missing_witness_ids"] = [forged_missing]
        interfaces = _bind_residual_descriptors(
            demand["residual"]["rows"], demand["direct"]["outcomes"],
            demand["direct"]["witnesses"],
        )
        operational, maps, frontier = _synthetic_residual_frontier(
            demand["residual"]["rows"], interfaces, deferred=True,
        )
        demand["residual"]["interface_maps"] = maps
        demand["residual"]["scientific_frontier_ids"] = frontier
        demand["residual"]["counts"][
            "operational_minimal_count"
        ] = len(operational)
        demand["diagnostics"] = _synthetic_diagnostics(demand["direct"])
        _refresh_residual_evidence_digests(demand)
        with self.assertRaisesRegex(
            checker.Plan24ApolyCheckError,
            "route demand differs from its checked failure locus",
        ):
            checker.validate_independent_evidence(
                demand, handoff=handoff, algebra=algebra, services=services,
            )

        baseline = deepcopy(original)
        baseline_outcome = next(
            row for row in baseline["direct"]["outcomes"]
            if row["mode"] != "R_then_X"
            and row["status"] != "conditional_suffix"
        )
        baseline_outcome[
            "baseline_context_obstruction_charges"
        ] = ["reason:forged_ordered_baseline"]
        baseline_residual = next(
            row for row in baseline["residual"]["rows"]
            if row["outcome_ids"] == [baseline_outcome["outcome_id"]]
        )
        baseline_residual[
            "baseline_context_obstruction_charges"
        ] = ["reason:forged_ordered_baseline"]
        _refresh_residual_evidence_digests(baseline)
        with self.assertRaisesRegex(
            checker.Plan24ApolyCheckError,
            "baseline differs from the checked R_then_X route",
        ):
            checker.validate_independent_evidence(
                baseline, handoff=handoff, algebra=algebra,
                services=services,
            )

        exact_first = deepcopy(original)
        exact_outcome = next(
            row for row in exact_first["direct"]["outcomes"]
            if row["status"] == "blocked"
            and row["replay"]["steps"][-1]["selected_occurrence_ids"]
        )
        exact_step = exact_outcome["replay"]["steps"][-1]
        occurrence_by_id = {
            row["occurrence_id"]: row
            for row in exact_outcome["replay"]["live_occurrences"]
        }
        witness_by_id = {
            row["term_sha256"]: checker._literal_witness(row)
            for row in exact_first["direct"]["witnesses"]
        }
        actual = witness_by_id[occurrence_by_id[
            exact_step["selected_occurrence_ids"][0]
        ]["witness"]["term_sha256"]]
        declared_missing = next(
            witness_id for witness_id in exact_step["required_witness_ids"]
            if checker.full_witness_class_id(witness_by_id[witness_id])
            == checker.full_witness_class_id(actual)
        )
        # The selected live occurrence remains in the step, but the producer
        # also declares its required endpoint missing and rehashes the whole
        # envelope.  Exact tensor partition alone cannot establish absence.
        exact_step["missing_witness_ids"] = sorted((
            *exact_step["missing_witness_ids"], declared_missing,
        ))
        _refresh_residual_evidence_digests(exact_first)
        with self.assertRaisesRegex(
            checker.Plan24ApolyCheckError,
            "independently replayed exact-first selection",
        ):
            checker.validate_independent_evidence(
                exact_first, handoff=handoff, algebra=algebra,
                services=services,
            )

        rebound_status = deepcopy(original)
        status_outcome = next(
            row for row in rebound_status["direct"]["outcomes"]
            if row["status"] == "blocked"
        )
        status_step = status_outcome["replay"]["steps"][-1]
        self.assertEqual(status_step["status"], "blocked")
        status_step["status"] = "rolled_back"
        _refresh_residual_evidence_digests(rebound_status)
        with self.assertRaisesRegex(
            checker.Plan24ApolyCheckError,
            "step status differs from its independently replayed gate",
        ):
            checker.validate_independent_evidence(
                rebound_status, handoff=handoff, algebra=algebra,
                services=services,
            )

    def test_arm_prefix_fact_cannot_be_rebound_away_from_direct_atlas(self):
        handoff, algebra, services = self.checked_domain
        hostile = deepcopy(_valid_independent_evidence(
            handoff, algebra, services,
        ))
        arm = hostile["diagnostics"]["arm_audits"][0]
        arm["prefix_admissibility_id"] = _identifier(
            "hostile-rebound-arm-prefix",
        )
        arm_payload = {
            key: value for key, value in arm.items() if key != "audit_id"
        }
        arm["audit_id"] = stable_digest(arm_payload)
        with self.assertRaisesRegex(
            checker.Plan24ApolyCheckError,
            "diagnostic arm domain",
        ):
            checker.validate_independent_evidence(
                hostile, handoff=handoff, algebra=algebra,
                services=services,
            )

    def test_hostile_pair_mode_variant_and_direct_count_mutations_fail(self) -> None:
        handoff, algebra, services = self.checked_domain
        original = _valid_independent_evidence(handoff, algebra, services)
        mutations = []

        missing_pair = deepcopy(original)
        missing_pair["direct"]["pairs"].pop()
        mutations.append(("pair", missing_pair))

        wrong_mode = deepcopy(original)
        wrong_mode["direct"]["outcomes"][0]["mode"] = "atomic"
        wrong_mode["direct"]["outcomes"][0]["atomic_variant_id"] = (
            wrong_mode["direct"]["pairs"][0]["variant_ids"][0]
        )
        mutations.append(("mode", wrong_mode))

        missing_variant = deepcopy(original)
        missing_variant["direct"]["pairs"][0]["variant_ids"].pop()
        mutations.append(("variant", missing_variant))

        missing_outcome = deepcopy(original)
        missing_outcome["direct"]["outcomes"].pop()
        mutations.append(("direct", missing_outcome))

        for label, mutated in mutations:
            with self.subTest(label=label), self.assertRaises(
                checker.Plan24ApolyCheckError,
            ):
                checker.validate_independent_evidence(
                    mutated, handoff=handoff, algebra=algebra,
                    services=services,
                )

    def test_hostile_atomic_multiplicity_and_service_census_fail(self) -> None:
        handoff, algebra, services = self.checked_domain
        original = _valid_independent_evidence(handoff, algebra, services)

        multiplicity = deepcopy(original)
        counter = multiplicity["direct"]["pairs"][0][
            "raw_required_class_counts"
        ]
        counter[0][1] += 1
        with self.assertRaisesRegex(
            checker.Plan24ApolyCheckError, "multiplicity",
        ):
            checker.validate_independent_evidence(
                multiplicity, handoff=handoff, algebra=algebra,
                services=services,
            )

        census = deepcopy(original)
        census["raw_service_quotient"]["service_count"] += 1
        with self.assertRaisesRegex(
            checker.Plan24ApolyCheckError, "raw/live",
        ):
            checker.validate_independent_evidence(
                census, handoff=handoff, algebra=algebra, services=services,
            )

    def test_hostile_rebound_cooutput_fates_fail_literal_replay(self) -> None:
        handoff, algebra, services = self.checked_domain

        direct = _valid_independent_evidence(handoff, algebra, services)
        outcome = next(
            row for row in direct["direct"]["outcomes"]
            if row["cooutput_fates"]
        )
        fate = outcome["cooutput_fates"][0]
        fate["stage_roles"] = ["available_companion", "catalyst"]
        fate["fate_id"] = stable_digest({
            "schema": "plan24_cooutput_fate_v1",
            "occurrence_id": fate["occurrence_id"],
            "stage_roles": fate["stage_roles"],
            "terminal_disposition": fate["terminal_disposition"],
        })
        _refresh_top_level_evidence_digests(direct)
        with self.assertRaisesRegex(
            checker.Plan24ApolyCheckError, "cooutput fates differ",
        ):
            checker.validate_independent_evidence(
                direct, handoff=handoff, algebra=algebra, services=services,
            )

        inverse = _valid_independent_evidence(handoff, algebra, services)
        replay = next(
            row for row in inverse["inverse_controls"]["replays"]
            if row["attempt"]["cooutput_fates"]
        )
        fate = replay["attempt"]["cooutput_fates"][0]
        fate["stage_roles"] = ["available_companion", "catalyst"]
        fate["fate_id"] = stable_digest({
            "schema": "plan24_cooutput_fate_v1",
            "occurrence_id": fate["occurrence_id"],
            "stage_roles": fate["stage_roles"],
            "terminal_disposition": fate["terminal_disposition"],
        })
        attempt_payload = {
            key: value for key, value in replay["attempt"].items()
            if key != "attempt_id"
        }
        replay["attempt"]["attempt_id"] = stable_digest(attempt_payload)
        replay_payload = {
            key: value for key, value in replay.items() if key != "replay_id"
        }
        replay["replay_id"] = stable_digest(replay_payload)
        inverse_payload = {
            "schema": "plan24_independent_inverse_control_evidence_v1",
            "descriptors": inverse["inverse_controls"]["descriptors"],
            "replays": inverse["inverse_controls"]["replays"],
            "counts": inverse["inverse_controls"]["counts"],
        }
        inverse["inverse_controls"]["digest"] = stable_digest(inverse_payload)
        _refresh_top_level_evidence_digests(inverse)
        with self.assertRaisesRegex(
            checker.Plan24ApolyCheckError, "cooutput fates differ",
        ):
            checker.validate_independent_evidence(
                inverse, handoff=handoff, algebra=algebra, services=services,
            )

    def test_admissible_route_cannot_hide_earlier_prefix_peak(self) -> None:
        handoff, algebra, services = self.checked_domain
        evidence = _valid_independent_evidence(handoff, algebra, services)
        hostile = deepcopy(evidence["direct"])
        candidate = next(
            row for row in hostile["outcomes"]
            if row["prefix_admissibility_status"] == "admissible"
            and row["mode"] != "atomic"
            and _synthetic_prefix_peak(handoff, row["arm_id"])
            > max(len(state) for state in row["replay"]["column_states"])
        )
        post_prefix_peak = max(
            len(state) for state in candidate["replay"]["column_states"]
        )
        self.assertLess(
            post_prefix_peak,
            _synthetic_prefix_peak(handoff, candidate["arm_id"]),
        )
        candidate["frontier_peak"] = post_prefix_peak
        hostile_payload = {
            "schema": "plan24_independent_direct_evidence_v1",
            "witnesses": hostile["witnesses"],
            "pairs": hostile["pairs"], "outcomes": hostile["outcomes"],
            "defect_annotations": hostile["defect_annotations"],
            "counts": hostile["counts"],
        }
        hostile["digest"] = stable_digest(hostile_payload)
        raw_handoff = checker._normalize_raw_handoff_evidence(
            evidence["raw_handoff"], handoff,
        )
        with self.assertRaisesRegex(
            checker.Plan24ApolyCheckError, "peak is false",
        ):
            checker._normalize_direct_evidence(
                hostile, algebra, handoff, raw_handoff,
            )

    def test_hostile_decision_mismatch_fails_even_with_rebound_digests(self) -> None:
        handoff, algebra, services = self.checked_domain
        evidence = _valid_independent_evidence(handoff, algebra, services)
        evidence["decision"] = {
            "code": "B",
            "digest": stable_digest({
                "schema": "plan24_independent_decision_evidence_v1",
                "code": "B",
                "direct_digest": evidence["direct"]["digest"],
                "residual_digest": evidence["residual"]["digest"],
                "schedule_digest": None,
            }),
        }
        evidence["evidence_sha256"] = stable_digest({
            "schema": "plan24_independent_evidence_v1",
            "raw_handoff": evidence["raw_handoff"],
            "raw_direct_algebra": evidence["raw_direct_algebra"],
            "raw_service_quotient": evidence["raw_service_quotient"],
            "direct_digest": evidence["direct"]["digest"],
            "residual_digest": evidence["residual"]["digest"],
            "schedule_digest": None, "decision": evidence["decision"],
        })
        with self.assertRaisesRegex(
            checker.Plan24ApolyCheckError, "decision differs",
        ):
            checker.validate_independent_evidence(
                evidence, handoff=handoff, algebra=algebra, services=services,
            )

    def test_committed_noncircular_service_suffix_replays_in_checker(self) -> None:
        """Drive one full-cover committed suffix through the neutral checker."""

        from unittest.mock import patch

        import u3_plan24_ingress as ingress
        from test_plan24_service_lift import (
            _Fixture, _id as service_id, _successful_repair,
        )
        from u3_plan24_service_lift import (
            ServiceReplayBindings, compile_service_context_atlas,
        )

        fixture = _Fixture()
        atlas = compile_service_context_atlas(
            fixture.direct, fixture.composition, fixture.interface,
        )
        provider = fixture.service(
            "checker-positive", (fixture.donor,),
            (fixture.missing, fixture.extra),
        )
        foundation = fixture.service_foundation(provider)
        residuals = tuple(
            row for row in fixture.direct.residuals
            if row.residual_id in atlas.operational_positive_residual_ids
        )
        schedule = ingress.compile_service_schedule(
            residuals=residuals, seam_contexts=atlas.contexts,
            foundation=foundation,
            static_manifest_id=service_id("checker-static"),
            atomic_variant_manifest_id=service_id("checker-atomic"),
            residual_atlas_id=fixture.direct.atlas_id,
        )
        ordinal = next(
            index for index in range(len(schedule))
            if schedule.row_at(index).seam == "before_formal_entrance"
        )
        with patch(
            "u3_plan24_lift.conditional_repair_preflight",
            _successful_repair,
        ), patch(
            "u3_plan24_service_lift.conditional_repair_preflight",
            _successful_repair,
        ):
            join, transaction = ingress._evaluate_service_join_detail(
                schedule, ordinal, replay=ServiceReplayBindings(atlas),
            )
        residual, context_record, endpoint_record, service = (
            schedule.objects_at(ordinal)
        )
        descriptor = schedule.descriptor_at(ordinal)
        context = {
            "normal_form_id": context_record.normal_form_id,
            "before_state_id": context_record.before_state_id,
            "live_occurrences": [{
                "occurrence_id": row.occurrence_id,
                "witness": row.witness.to_data(),
                "owners": list(row.owners), "protected": row.protected,
            } for row in context_record.live_occurrences],
            "formal_hole_witness": (
                context_record.formal_hole_witness.to_data()
            ),
            "later_output_class_ids": list(
                context_record.later_output_class_ids
            ),
            "circular_service_ids": list(
                context_record.circular_service_ids
            ),
            "future_inverse_effect_ids": list(
                context_record.future_inverse_effect_ids
            ),
            "forbidden_columns": list(context_record.forbidden_columns),
            "inherited_service_count": (
                context_record.inherited_service_count
            ),
            "peak_weight": context_record.peak_weight,
            "source_future_id": context_record.source_future_id,
            "boundary_entries": [
                list(row) for row in context_record.boundary_entries
            ],
            "goal_pairs": [list(row) for row in context_record.goal_pairs],
            "remaining_resource_ids": list(
                context_record.remaining_resource_ids
            ),
            "used_resource_ids": list(context_record.used_resource_ids),
        }
        endpoint = {
            "gauge_adapter_ids": [
                row.adapter_id for row in endpoint_record.gauge_adapters
            ],
            "extra_output_witness_ids": [
                row.term_sha256 for row in endpoint_record.extra_output_terms
            ],
        }
        entrance = {
            "operation_id": fixture.cut.operation_id,
            "source_present": [{
                "witness": row.witness.to_data()
            } for row in fixture.cut.source_present],
            "produced_terms": [
                row.to_data() for row in fixture.cut.produced_terms
            ],
            "a_plus_witness": fixture.cut.a_plus_witness.to_data(),
        }

        def operation(row):
            return SimpleNamespace(
                operation_id=row.operation_id,
                required_terms=row.required_terms,
                produced_terms=row.produced_terms,
                provenance_ids=(row.operation_id,),
            )

        handoff = SimpleNamespace(
            source_witnesses=tuple(
                row.witness
                for row in fixture.foundation.source_state.view.terms
            ),
            source_boundary_entries=(), source_goal_pairs=(),
            source_future_id=fixture.source_future_id,
            expansion_operation=operation(fixture.expansion),
            repair_operation=operation(fixture.repair),
        )
        normalized = checker._normalize_join_result(
            {**join.to_data(), **transaction.to_data()},
            ordinal=ordinal, descriptor=descriptor, context=context,
            residual_row=residual.to_data(), service=service,
            endpoint=endpoint,
            chart_contract=SimpleNamespace(
                resource_ids=fixture.chart.chart_resources.resource_ids,
            ),
            handoff=handoff, entrance=entrance,
            formal=fixture.obligation.to_data(),
            consumer_operation=operation(fixture.consumer),
            chart_operation=operation(fixture.chart), atomic_variant=None,
        )
        self.assertEqual(normalized["status"], "conditional_suffix")
        self.assertEqual(
            normalized["source_transaction_status"], "committed",
        )
        self.assertIsNotNone(normalized["suffix_trace"])
        self.assertEqual(len(normalized["suffix_trace"]["steps"]), 5)
        self.assertEqual(
            normalized["suffix_trace"]["repair"]["status"], "applied",
        )
        self.assertTrue(all(
            row["fate"] == "survives"
            for row in normalized["suffix_trace"]["extra_output_fates"]
        ))

    def test_committed_atomic_service_suffix_replays_in_checker(self) -> None:
        """Drive a producer-generated atomic commit through the checker."""

        from unittest.mock import patch

        import u3_plan24_ingress as ingress
        from test_plan24_service_lift import (
            _Fixture, _id as service_id, _successful_repair,
        )
        from u3_plan24_composition import _atomic_slot
        from u3_plan24_lift import replay_atomic_arm
        from u3_plan24_residuals import (
            DirectRouteOutcome, _pair_extras_at_seam, _present_at_seam,
            compile_direct_residual_atlas,
        )
        from u3_plan24_service_lift import (
            ServiceReplayBindings, compile_service_context_atlas,
        )

        fixture = _Fixture()
        slot = _atomic_slot(fixture.pair, fixture.consumer, fixture.chart)
        atomic_replay = replay_atomic_arm(
            fixture.prefix, slot, fixture.chart,
            pair_id=fixture.pair_id,
            prefix_admissibility=fixture.prefix_admissibility,
            foundation=fixture.foundation,
        )
        variant_replay = atomic_replay.variants[0]
        variant = next(
            row for row in slot.variants
            if row.variant_id == variant_replay.variant_id
        )
        present = _present_at_seam(
            variant.external_required_terms, variant_replay.seam_state,
        )
        outcome = DirectRouteOutcome.create(
            attempt=atomic_replay.attempt,
            seam_state=variant_replay.seam_state,
            atomic_variant_id=variant_replay.variant_id,
            required_terms=variant.external_required_terms,
            present_terms=present,
            missing_terms=variant_replay.missing_terms,
            extra_terms=_pair_extras_at_seam(
                variant_replay.seam_state, present,
            ),
            remaining_suffix_roles=(
                "atomic_R1_X", "conditional_repair_preflight",
            ),
            repair_required_terms=(fixture.spare,),
            protected_occurrence_ids=(), forbidden_columns=(),
            context_obstruction_charges=(),
            route_status=variant_replay.status,
            failing_stage="atomic_R1_X",
            failure_reason=variant_replay.reason,
            replay_result_id=variant_replay.result_id,
            cooutput_fates=variant_replay.cooutput_fates,
        )
        direct = compile_direct_residual_atlas(
            (outcome,), expected_logical_trials=1,
        )
        composition = SimpleNamespace(
            atlas_id=service_id("checker-atomic-composition"),
            source_interface=fixture.interface,
            ordered_traces=(), pair_slots=(slot,),
        )
        atlas = compile_service_context_atlas(
            direct, composition, fixture.interface,
        )
        provider = fixture.service(
            "checker-atomic-positive", (fixture.donor,),
            (fixture.missing, fixture.extra),
        )
        foundation = fixture.service_foundation(provider)
        schedule = ingress.compile_service_schedule(
            residuals=direct.residuals, seam_contexts=atlas.contexts,
            foundation=foundation,
            static_manifest_id=service_id("checker-atomic-static"),
            atomic_variant_manifest_id=service_id(
                "checker-atomic-variants"
            ),
            residual_atlas_id=direct.atlas_id,
        )
        ordinal = next(
            index for index in range(len(schedule))
            if schedule.row_at(index).seam == "before_atomic"
        )
        with patch(
            "u3_plan24_lift.conditional_repair_preflight",
            _successful_repair,
        ), patch(
            "u3_plan24_service_lift.conditional_repair_preflight",
            _successful_repair,
        ):
            join, transaction = ingress._evaluate_service_join_detail(
                schedule, ordinal, replay=ServiceReplayBindings(atlas),
            )
        residual, context_record, endpoint_record, service = (
            schedule.objects_at(ordinal)
        )
        descriptor = schedule.descriptor_at(ordinal)
        context = {
            "normal_form_id": context_record.normal_form_id,
            "before_state_id": context_record.before_state_id,
            "live_occurrences": [{
                "occurrence_id": row.occurrence_id,
                "witness": row.witness.to_data(),
                "owners": list(row.owners), "protected": row.protected,
            } for row in context_record.live_occurrences],
            "formal_hole_witness": (
                context_record.formal_hole_witness.to_data()
            ),
            "later_output_class_ids": list(
                context_record.later_output_class_ids
            ),
            "circular_service_ids": list(
                context_record.circular_service_ids
            ),
            "future_inverse_effect_ids": list(
                context_record.future_inverse_effect_ids
            ),
            "forbidden_columns": list(context_record.forbidden_columns),
            "inherited_service_count": (
                context_record.inherited_service_count
            ),
            "peak_weight": context_record.peak_weight,
            "source_future_id": context_record.source_future_id,
            "boundary_entries": [
                list(row) for row in context_record.boundary_entries
            ],
            "goal_pairs": [list(row) for row in context_record.goal_pairs],
            "remaining_resource_ids": list(
                context_record.remaining_resource_ids
            ),
            "used_resource_ids": list(context_record.used_resource_ids),
        }
        endpoint = {
            "gauge_adapter_ids": [
                row.adapter_id for row in endpoint_record.gauge_adapters
            ],
            "extra_output_witness_ids": [
                row.term_sha256 for row in endpoint_record.extra_output_terms
            ],
        }
        entrance = {
            "operation_id": fixture.cut.operation_id,
            "source_present": [{
                "witness": row.witness.to_data()
            } for row in fixture.cut.source_present],
            "produced_terms": [
                row.to_data() for row in fixture.cut.produced_terms
            ],
            "a_plus_witness": fixture.cut.a_plus_witness.to_data(),
        }

        def operation(row):
            return SimpleNamespace(
                operation_id=row.operation_id,
                required_terms=row.required_terms,
                produced_terms=row.produced_terms,
                provenance_ids=(row.operation_id,),
            )

        handoff = SimpleNamespace(
            source_witnesses=tuple(
                row.witness
                for row in fixture.foundation.source_state.view.terms
            ),
            source_boundary_entries=(), source_goal_pairs=(),
            source_future_id=fixture.source_future_id,
            expansion_operation=operation(fixture.expansion),
            repair_operation=operation(fixture.repair),
        )
        raw_join = {**join.to_data(), **transaction.to_data()}
        atomic_variant = variant.to_data()
        arguments = {
            "ordinal": ordinal, "descriptor": descriptor,
            "context": context, "residual_row": residual.to_data(),
            "service": service, "endpoint": endpoint,
            "chart_contract": SimpleNamespace(
                resource_ids=fixture.chart.chart_resources.resource_ids,
            ),
            "handoff": handoff, "entrance": entrance,
            "formal": fixture.obligation.to_data(),
            "consumer_operation": operation(fixture.consumer),
            "chart_operation": operation(fixture.chart),
        }
        normalized = checker._normalize_join_result(
            raw_join, **arguments, atomic_variant=atomic_variant,
        )
        self.assertEqual(normalized["status"], "conditional_suffix")
        self.assertEqual(
            normalized["source_transaction_status"], "committed",
        )
        self.assertIsNotNone(normalized["suffix_trace"])
        steps = normalized["suffix_trace"]["steps"]
        self.assertEqual(len(steps), 1)
        self.assertEqual(steps[0]["step_role"], "atomic_R1_X")
        self.assertEqual(steps[0]["status"], "applied")
        self.assertEqual(
            normalized["suffix_trace"]["repair"]["status"], "applied",
        )
        self.assertTrue(all(
            row["fate"] == "survives"
            for row in normalized["suffix_trace"]["extra_output_fates"]
        ))

        ownerless = deepcopy(atomic_variant)
        ownerless["owner_components"][0]["input_owner_bindings"] = []
        with self.assertRaisesRegex(
            checker.Plan24ApolyCheckError,
            "atomic suffix has ownerless external output component",
        ):
            checker._normalize_join_result(
                raw_join, **arguments, atomic_variant=ownerless,
            )

    def test_applied_suffix_accepts_and_binds_real_cancellation_pairs(
        self,
    ) -> None:
        """A producer cancellation is an exact two-ID ledger, not a map."""

        from plan14_records import add_sparse, negate_sparse
        from plan17_records import term_sum
        from plan22_records import full_witness_class_id
        from plan24_records import RelativePostExpansionState, SuffixOperandRow
        from test_plan24_service_lift import _Fixture, _occurrence
        from u3_plan18_cover import negate_witness
        from u3_plan24_lift import apply_relative_operand
        from u3_plan24_service_lift import _trace_operand_step

        fixture = _Fixture()
        negative_extra = negate_witness(fixture.extra)
        occurrences = tuple(sorted((
            _occurrence(
                fixture.missing, ("owner:chart",), "inherited_service",
                fixture.chart.operation_id, (fixture.chart.operation_id,),
            ),
            _occurrence(
                fixture.extra, ("owner:extra",), "inherited_service",
                fixture.chart.operation_id, (fixture.chart.operation_id,),
            ),
        ), key=lambda row: (
            row.witness.term_key, full_witness_class_id(row.witness),
            row.instance_ordinal, row.occurrence_id,
        )))
        conditional = term_sum(tuple(row.witness for row in occurrences))
        source = add_sparse(
            conditional, negate_sparse(fixture.hole.entries),
        )
        before = RelativePostExpansionState.create(
            arm_id=fixture.cut_id,
            source_future_id=fixture.source_future_id,
            live_occurrences=occurrences,
            formal_obligation=fixture.obligation,
            source_tensor_entries=source,
            conditional_tensor_entries=conditional,
            boundary_entries=(), goal_pairs=(),
            remaining_resource_ids=(
                fixture.chart.chart_resources.resource_ids
            ),
            used_resource_ids=(),
            path_ids=(fixture.entrance_id, fixture.expansion_id),
            step_kinds=("relative", "macro"),
            step_roles=("formal_A_entrance", "direct_A_expansion"),
            peak_weight=2,
        )
        operand = SuffixOperandRow.create(
            operation_id=fixture.chart.operation_id,
            operand_kind="X_chart", required_terms=(fixture.missing,),
            produced_terms=tuple(sorted(
                (fixture.donor, negative_extra),
                key=lambda row: row.term_key,
            )),
            distinguished_required_class_id=full_witness_class_id(
                fixture.missing
            ),
            orientation=1, chart_resources=fixture.chart.chart_resources,
            provenance_ids=(),
        )
        transition = apply_relative_operand(
            before, operand, step_role="X_chart",
        )
        self.assertIsNotNone(transition.after)
        self.assertEqual(len(transition.canceled_occurrence_pairs), 1)
        trace = _trace_operand_step(
            before, operand, transition, step_role="X_chart",
        )
        before_rows, _witnesses = checker._normalize_suffix_occurrences(
            [row.to_data() for row in before.live_occurrences],
            "test suffix before occurrences",
        )
        state = {
            "occurrences": before_rows, "state_id": before.state_id,
            "remaining": list(before.remaining_resource_ids),
            "used": list(before.used_resource_ids),
            "phase": "post_expansion", "paths": list(before.path_ids),
            "kinds": list(before.step_kinds),
            "roles": list(before.step_roles), "peak": before.peak_weight,
            "arm_id": before.arm_id,
            "source_future_id": before.source_future_id,
        }
        arguments = {
            "state": state, "role": "X_chart",
            "operation_id": operand.operation_id,
            "required": operand.required_terms,
            "produced": operand.produced_terms,
            "formal": fixture.obligation.to_data(),
            "a_plus_witness": None,
            "expected_provenance": (operand.operation_id,),
            "source": source, "boundary": (), "goals": (),
            "resource_universe": (
                fixture.chart.chart_resources.resource_ids
            ),
            "atomic_variant": None,
        }
        normalized, after = checker._normalize_suffix_step(
            trace.to_data(), **arguments,
        )
        self.assertEqual(normalized["status"], "applied")
        self.assertEqual(
            normalized["canceled_occurrence_pairs"],
            [list(transition.canceled_occurrence_pairs[0])],
        )
        self.assertEqual(after["state_id"], transition.after.state_id)

        malformed = deepcopy(trace.to_data())
        malformed["canceled_occurrence_pairs"][0].reverse()
        with self.assertRaisesRegex(
            checker.Plan24ApolyCheckError, "noncanonical pair",
        ):
            checker._normalize_suffix_step(malformed, **arguments)

        rebound = deepcopy(trace.to_data())
        actual_pair = set(rebound["canceled_occurrence_pairs"][0])
        replacement_id = next(
            row["occurrence_id"]
            for row in rebound["produced_occurrences"]
            if row["occurrence_id"] not in actual_pair
        )
        rebound["canceled_occurrence_pairs"][0] = sorted((
            rebound["canceled_occurrence_pairs"][0][0], replacement_id,
        ))
        with self.assertRaisesRegex(
            checker.Plan24ApolyCheckError,
            "cancellation ledger is incomplete or nonliteral",
        ):
            checker._normalize_suffix_step(rebound, **arguments)

    def test_direct_repair_and_step_boundaries_are_semantic(self) -> None:
        """Exercise repair and per-step success gates without summary bits."""

        from plan22_records import full_witness_class_id
        from test_plan24_service_lift import _Fixture
        from u3_plan18_cover import negate_witness

        fixture = _Fixture()
        formal_owner = fixture.obligation.formal_owner_id

        def row(witness, owners=(formal_owner,)):
            return checker._relative_occurrence_row(
                witness=witness, owners=owners, origin="named_source",
                operation_id=None, provenance_ids=(), instance_ordinal=0,
            )

        def operation(label, required, produced):
            return SimpleNamespace(
                operation_id=_identifier(label),
                required_terms=tuple(required),
                produced_terms=tuple(produced), provenance_ids=(),
            )

        def ready(rows, selected, repair):
            by_id = {item["occurrence_id"]: item for item in rows}
            return checker._independent_repair_ready(
                attempted=True, missing_ids=(), present_ids=selected,
                live_rows=rows, live_by_id=by_id, operation=repair,
                formal_witness=fixture.hole, formal_owner=formal_owner,
                remaining_ids=(),
            )

        positive = row(fixture.spare)
        identity = operation(
            "semantic-repair-identity", (fixture.spare,), (fixture.spare,),
        )
        self.assertTrue(ready(
            [positive], (positive["occurrence_id"],), identity,
        ))

        selected = row(fixture.missing)
        opposite_left = row(
            negate_witness(fixture.chart_output), ("owner:other",),
        )
        opposite_right = row(
            negate_witness(fixture.chart_extra), ("owner:other",),
        )
        splitting = operation(
            "semantic-repair-split", (fixture.missing,),
            (fixture.chart_output, fixture.chart_extra),
        )
        self.assertFalse(ready(
            [selected, opposite_left, opposite_right],
            (selected["occurrence_id"],), splitting,
        ))

        excluded_columns = {
            fixture.missing.column, fixture.chart_output.column,
            fixture.chart_extra.column, fixture.hole.column, 61_843,
            *checker._PROTECTED_ANCHOR_COLUMNS,
            checker._PROTECTED_M_COLUMN,
        }
        fillers = []
        candidate = 0
        while len(fillers) < 31:
            witness = _literal_witness(candidate)
            candidate += 1
            if witness.column in excluded_columns:
                continue
            fillers.append(row(witness, ("owner:filler",)))
        self.assertFalse(ready(
            [selected, *fillers], (selected["occurrence_id"],), splitting,
        ))

        protected = _literal_witness(checker._PROTECTED_M_COLUMN)
        gauge_protected = _witness_from_factors(
            protected.column,
            (
                tuple(-value for value in protected.factors[0]),
                tuple(-value for value in protected.factors[1]),
                protected.factors[2],
            ),
        )
        protected_before = row(protected)
        protected_after = row(gauge_protected)
        gauge_repair = operation(
            "semantic-repair-protected", (protected,),
            (gauge_protected,),
        )
        self.assertFalse(ready(
            [protected_before], (protected_before["occurrence_id"],),
            gauge_repair,
        ))

        checker._check_committed_direct_step_boundary(
            before_rows=(protected_before,), after_rows=(protected_before,),
            produced=(fixture.spare,), formal_witness=fixture.hole,
        )
        with self.assertRaisesRegex(
            checker.Plan24ApolyCheckError, "formal witness class",
        ):
            checker._check_committed_direct_step_boundary(
                before_rows=(), after_rows=(), produced=(fixture.hole,),
                formal_witness=fixture.hole,
            )
        with self.assertRaisesRegex(
            checker.Plan24ApolyCheckError, "protected witness owner",
        ):
            checker._check_committed_direct_step_boundary(
                before_rows=(protected_before,),
                after_rows=(protected_after,), produced=(gauge_protected,),
                formal_witness=fixture.hole,
            )

        ownerless = {
            key: value for key, value in positive.items()
            if key != "protected"
        }
        ownerless["owners"] = []
        ownerless_payload = {
            key: value for key, value in ownerless.items()
            if key != "occurrence_id"
        }
        ownerless["occurrence_id"] = stable_digest(ownerless_payload)
        with self.assertRaisesRegex(
            checker.Plan24ApolyCheckError, "payload-bound literal occurrence",
        ):
            checker._normalize_relative_occurrence(
                ownerless, "owner-erased occurrence",
            )

    def test_atomic_internal_gauge_adapter_is_part_of_suffix_contract(
        self,
    ) -> None:
        """Bind a real atomic-slot internal gauge edge into an applied step."""

        from unittest.mock import patch

        from exact_linalg import Z
        from plan14_records import add_sparse, negate_sparse
        from plan17_records import term_sum
        from plan22_records import full_witness_class_id
        from plan24_records import RelativePostExpansionState, SuffixOperandRow
        from tensor_scheme import MatrixFormat, RankOneTerm
        from test_plan24_service_lift import _Fixture, _id, _occurrence
        from u3_plan18_cover import witness_from_rank_one
        from u3_plan24_composition import _atomic_slot
        from u3_plan24_lift import (
            ConditionalRepairResult, apply_atomic_variant,
        )

        fixture = _Fixture()

        def gauge(witness):
            factors = (
                tuple(-value for value in witness.factors[0]),
                tuple(-value for value in witness.factors[1]),
                witness.factors[2],
            )
            return witness_from_rank_one(
                witness.column,
                RankOneTerm(
                    MatrixFormat(3, 3, 3).tensor_space(Z), factors,
                ),
            )

        gauge_missing = gauge(fixture.missing)
        consumer = SuffixOperandRow.create(
            operation_id=_id("internal-gauge-consumer"),
            operand_kind="R1_consumer", required_terms=(fixture.donor,),
            produced_terms=tuple(sorted(
                (fixture.missing, fixture.extra),
                key=lambda row: row.term_key,
            )),
            distinguished_required_class_id=full_witness_class_id(
                fixture.donor
            ),
            orientation=1, chart_resources=None, provenance_ids=(),
        )
        chart = SuffixOperandRow.create(
            operation_id=fixture.chart.operation_id,
            operand_kind="X_chart", required_terms=(gauge_missing,),
            produced_terms=tuple(sorted((
                gauge(fixture.chart_output),
                gauge(fixture.chart_extra),
            ), key=lambda row: row.term_key)),
            distinguished_required_class_id=full_witness_class_id(
                gauge_missing
            ),
            orientation=1, chart_resources=fixture.chart.chart_resources,
            provenance_ids=(),
        )
        pair = SimpleNamespace(
            pair_id=_id("internal-gauge-pair"),
            consumer_row_id=consumer.row_id, chart_row_id=chart.row_id,
        )
        variant = next(
            row for row in _atomic_slot(pair, consumer, chart).variants
            if any(edge.gauge_adapter is not None
                   for edge in row.cancellation_edges)
        )
        donor = _occurrence(
            fixture.donor, (fixture.obligation.formal_owner_id,),
            "inherited_service", _id("internal-gauge-service"),
            (_id("internal-gauge-service"),),
        )
        conditional = term_sum((fixture.donor,))
        source = add_sparse(
            conditional, negate_sparse(fixture.hole.entries),
        )
        before = RelativePostExpansionState.create(
            arm_id=fixture.cut_id,
            source_future_id=fixture.source_future_id,
            live_occurrences=(donor,),
            formal_obligation=fixture.obligation,
            source_tensor_entries=source,
            conditional_tensor_entries=conditional,
            boundary_entries=(), goal_pairs=(),
            remaining_resource_ids=(
                fixture.chart.chart_resources.resource_ids
            ),
            used_resource_ids=(),
            path_ids=(fixture.entrance_id, fixture.expansion_id),
            step_kinds=("relative", "macro"),
            step_roles=("formal_A_entrance", "direct_A_expansion"),
            peak_weight=1,
        )
        blocked_repair = ConditionalRepairResult(
            False, "formal_owner_not_visible", None, (), (),
            _id("internal-gauge-repair"),
        )
        with patch(
            "u3_plan24_lift.conditional_repair_preflight",
            return_value=blocked_repair,
        ):
            result = apply_atomic_variant(
                before, variant, foundation=fixture.foundation,
                forbidden_live_class_ids=(),
            )
        self.assertNotEqual(result.seam_state.state_id, before.state_id)
        self.assertTrue(result.gauge_adapters)
        after = result.seam_state
        step = {
            "step_role": "atomic_R1_X",
            "operation_id": variant.variant_id,
            "required_terms": [
                row.to_data() for row in variant.external_required_terms
            ],
            "produced_terms": [
                row.to_data() for row in variant.external_produced_terms
            ],
            "relative_formal_witness": None,
            "before_state_id": before.state_id,
            "before_occurrences": [
                row.to_data() for row in before.live_occurrences
            ],
            "selected_occurrence_ids": list(
                result.consumed_occurrence_ids
            ),
            "missing_terms": [],
            "gauge_adapters": [
                row.to_data() for row in result.gauge_adapters
            ],
            "produced_occurrences": [
                row.to_data() for row in after.live_occurrences
            ],
            "canceled_occurrence_pairs": [
                list(row) for row in result.canceled_occurrence_pairs
            ],
            "after_occurrences": [
                row.to_data() for row in after.live_occurrences
            ],
            "after_state_id": after.state_id,
            "resource_before": {
                "remaining_resource_ids": list(before.remaining_resource_ids),
                "used_resource_ids": [],
            },
            "resource_after": {
                "remaining_resource_ids": [],
                "used_resource_ids": list(after.used_resource_ids),
            },
            "status": "applied", "reason": "applied",
        }
        before_rows, _ = checker._normalize_suffix_occurrences(
            step["before_occurrences"], "internal gauge before",
        )
        state = {
            "occurrences": before_rows, "state_id": before.state_id,
            "remaining": list(before.remaining_resource_ids), "used": [],
            "phase": "post_expansion", "paths": list(before.path_ids),
            "kinds": list(before.step_kinds),
            "roles": list(before.step_roles), "peak": before.peak_weight,
            "arm_id": before.arm_id,
            "source_future_id": before.source_future_id,
        }
        arguments = {
            "state": state, "role": "atomic_R1_X",
            "operation_id": variant.variant_id,
            "required": variant.external_required_terms,
            "produced": variant.external_produced_terms,
            "formal": fixture.obligation.to_data(),
            "a_plus_witness": None,
            "expected_provenance": tuple(sorted({
                variant.variant_id, variant.pair_id,
                *(row.operation_id for row in variant.endpoints),
            })),
            "source": source, "boundary": (), "goals": (),
            "resource_universe": (
                fixture.chart.chart_resources.resource_ids
            ),
            "atomic_variant": variant.to_data(),
        }
        normalized, _after = checker._normalize_suffix_step(
            step, **arguments,
        )
        self.assertEqual(
            [row["adapter_id"] for row in normalized["gauge_adapters"]],
            [row.adapter_id for row in result.gauge_adapters],
        )
        missing_adapter = deepcopy(step)
        missing_adapter["gauge_adapters"] = []
        with self.assertRaisesRegex(
            checker.Plan24ApolyCheckError,
            "selection is not exact-first and transactional",
        ):
            checker._normalize_suffix_step(missing_adapter, **arguments)

    def test_fabricated_all_failed_schedule_is_rejected_at_first_locus(self) -> None:
        handoff, algebra, services = self.checked_domain
        evidence = _all_failed_evidence(handoff, algebra, services)
        # This fixture formerly manufactured Decision E by relabeling
        # independently applicable first steps as ``synthetic_context_guard``.
        # A producer-only, fully rehashed status/reason is not an obstruction.
        with self.assertRaisesRegex(
            checker.Plan24ApolyCheckError,
            "step status differs from its independently replayed gate",
        ):
            checker.validate_independent_evidence(
                evidence, handoff=handoff, algebra=algebra,
                services=services,
            )

# Keep the expensive live producer behind the explicit Environment-A module
# boundary while making the mandated ``test_plan24_apoly.py`` command include
# its three end-to-end acceptance checks exactly once.
from test_plan24_apoly_live import Plan24ApolyLiveAcceptanceTests


if __name__ == "__main__":
    unittest.main()
