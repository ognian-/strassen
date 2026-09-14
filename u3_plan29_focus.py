#!/usr/bin/env python3
"""Focused operational experiments for Plan 29.

The module deliberately has no broad-search entry point.  It evaluates the
one named fourth-node continuation, the finite ``b478`` atomic joint, and a
three-layer dependency cone around the clean ``7f8`` port.  The inherited
37,030-service shelf is indexed in memory; no Plan-27 SQLite population is
opened.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import asdict
from itertools import permutations
from math import factorial
from types import SimpleNamespace
from typing import Iterable, Mapping, Sequence

from plan17_records import TermWitness, term_sum
from plan28_bridge_records import BridgeNode, canonical_terms, witness_counter
from plan29_fixture_data import (
    B478_DEMAND_ID, CLEAN_DEMAND_ID, CLEAN_WITNESS_ID,
    EXTERIOR_CONSUMED_WITNESS_ID, EXTERIOR_DEMAND_ID,
    EXTERIOR_FRONTIER_ID, EXTERIOR_SELECTOR_ID, MAX_FRONTIER_SECONDS,
    MAX_LIVE_STATES,
)
from u3_branch import stable_digest
from plan29_input import hydrate_bridge_presentation
from u3_plan28_bridge import (
    BridgeSearchLimits, _columns_after_exterior, _compile_templates,
    _guard_results, _materialize_supplier_nodes, _missing, _node,
    _presentations, _reduced_exterior, _simulate_order,
    synthesize_demand_bridges,
)


class Plan29FocusError(ValueError):
    """A named context, exact production, or bounded cone is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan29FocusError(message)


def _field(row: object, name: str, default: object = None) -> object:
    return row.get(name, default) if isinstance(row, Mapping) else getattr(
        row, name, default,
    )


def _rows(row: object, *names: str) -> tuple[object, ...]:
    for name in names:
        value = _field(row, name)
        if isinstance(value, Sequence) and not isinstance(
            value, (str, bytes, bytearray),
        ):
            return tuple(value)
    return ()


def _identifier(row: object, *names: str) -> str:
    for name in names:
        value = _field(row, name)
        if type(value) is str and len(value) == 64:
            return value
    raise Plan29FocusError(f"{type(row).__name__} has no identity in {names}")


def _to_data(value: object) -> object:
    if value is None or type(value) in (str, int, bool, float):
        return value
    if isinstance(value, Mapping):
        return {str(key): _to_data(child) for key, child in sorted(
            value.items(), key=lambda item: str(item[0]),
        )}
    if isinstance(value, (tuple, list, set, frozenset)):
        return [_to_data(child) for child in value]
    method = getattr(value, "to_data", None)
    if callable(method):
        return _to_data(method())
    raise Plan29FocusError(f"cannot serialize {type(value).__name__}")


def _counter_terms(values: Counter[TermWitness]) -> tuple[TermWitness, ...]:
    return canonical_terms(
        witness for witness, count in values.items() for _ in range(count)
    )


def _id_counter(values: object) -> Counter[str]:
    """Parse one serialized witness counter without losing multiplicity."""

    rows = _rows({"rows": values}, "rows")
    result: Counter[str] = Counter()
    for row in rows:
        _require(
            isinstance(row, Sequence) and not isinstance(
                row, (str, bytes, bytearray),
            ) and len(row) == 2 and type(row[0]) is str
            and type(row[1]) is int and row[1] > 0,
            "serialized witness counter is malformed",
        )
        result[str(row[0])] += int(row[1])
    return result


def _id_counter_rows(values: Counter[str]) -> list[list[object]]:
    return [[identifier, count] for identifier, count in sorted(
        values.items(),
    ) if count > 0]


def _cancel(
    required: Iterable[TermWitness], produced: Iterable[TermWitness],
) -> tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    left, right = Counter(required), Counter(produced)
    common = left & right
    return _counter_terms(left - common), _counter_terms(right - common)


def _interface_by_id(interfaces: object, demand_id: str) -> object:
    matches = tuple(row for row in _rows(interfaces, "interfaces", "demands")
                    if _identifier(row, "demand_id") == demand_id)
    _require(len(matches) == 1, f"demand {demand_id[:8]} is not unique")
    return matches[0]


def _service_id(row: object) -> str:
    return _identifier(row, "service_id")


def _operation(row: object) -> object:
    return _field(row, "operation", row)


def _operation_terms(row: object, side: str) -> tuple[TermWitness, ...]:
    values = tuple(_field(_operation(row), side, ()))
    _require(values and all(type(value) is TermWitness for value in values),
             f"service {side} lost literal witnesses")
    return canonical_terms(values)


def _dependency_only_order(
    source: Sequence[TermWitness], nodes: Sequence[BridgeNode],
) -> tuple[bool, int]:
    """Replay prerequisites while deliberately ignoring column collisions."""

    state = Counter(source)
    peak = sum(state.values())
    for node in nodes:
        needed = Counter(node.required_terms)
        if needed - state:
            return False, peak
        state.subtract(needed)
        state += Counter(node.produced_terms)
        peak = max(peak, sum(state.values()))
    return True, peak


def _presentation_trial(
    *, label: str, interface: object, source: Sequence[TermWitness],
    nodes: Sequence[BridgeNode], selector_ids: Sequence[str],
    input_frontier_id: str | None = None,
) -> dict[str, object]:
    target = _field(interface, "target_witness")
    r2 = _field(interface, "r2_witness")
    _require(type(target) is TermWitness and type(r2) is TermWitness,
             "named interface lost target or R2")
    peak_ceiling = int(_field(interface, "peak_ceiling"))
    ordered = tuple(permutations(nodes))
    dependency_ready = tuple(
        order for order in ordered if _dependency_only_order(source, order)[0]
    )
    executable = tuple(
        order for order in ordered if _simulate_order(source, order)[0]
    )
    external_required, external_produced = _reduced_exterior(nodes)
    _require(term_sum(external_required) == term_sum(external_produced),
             "focused network does not replay in 729 coordinates")
    supplier_count = sum(row.role != "target_relation" for row in nodes)
    if supplier_count <= 3:
        rows = _presentations(
            interface=interface,
            demand_id=_identifier(interface, "demand_id"),
            selector_ids=selector_ids, nodes=nodes, source=source,
            target=target, r2=r2,
        )
        best = min(rows, key=lambda row: (
            -sum(passed for _name, passed in _guard_results(
                row, peak_ceiling,
            )), row.peak_weight, row.bridge_id,
        ))
        guards = _guard_results(best, peak_ceiling)
        selected = best.to_data()
        missing_counter = best.missing_source_counter
        collision_columns = best.collision_columns
        target_from_g = best.target_from_g
        source_ready = best.source_ready
        applicable = best.applicable
    else:
        missing_terms = _missing(source, external_required)
        missing_counter = witness_counter(missing_terms)
        final_collisions = _columns_after_exterior(
            source, external_required, external_produced,
        )
        order_rows = tuple(
            (_simulate_order(source, order), order) for order in ordered
        )
        best_profile, best_order = min(order_rows, key=lambda item: (
            not item[0][0], len(item[0][2]), item[0][1],
            tuple(row.node_id for row in item[1]),
        ))
        execution_ready, peak, transient = best_profile
        collision_columns = tuple(sorted(set(final_collisions) | set(transient)))
        resources_expanded = tuple(identifier for node in nodes
                                   for identifier in node.resource_ids)
        resources = tuple(sorted(set(resources_expanded)))
        suppliers = tuple(row for row in nodes
                          if row.role != "target_relation")
        target_untouched = not any(
            witness == target for node in suppliers
            for witness in node.required_terms + node.produced_terms
        )
        target_count = sum(row == target for row in external_produced)
        target_from_g = target_untouched and target_count == 1
        protected = not any(
            row.term_sha256 == _field(interface, "protected_m_witness_id")
            for row in external_required
        )
        sealed = set(_field(interface, "sealed_anchor_witness_ids", ()))
        anchors = not any(row.term_sha256 in sealed
                          for row in external_required)
        resource_unique = len(resources_expanded) == len(resources)
        source_ready = not missing_counter and target_from_g
        r2_ready = any(row == r2 for row in external_produced)
        guards = (
            ("source_multiset_complete", not missing_counter),
            ("execution_order_ready", execution_ready),
            ("target_from_designated_g", target_from_g),
            ("protected_preserved", protected),
            ("anchor_preserved", anchors),
            ("resource_unique", resource_unique),
            ("collision_free", not collision_columns),
            ("peak_ceiling", peak <= peak_ceiling),
            ("r2_ready", r2_ready),
        )
        applicable = source_ready and all(passed for _name, passed in guards)
        selected = {
            "schema": "plan29_four_supplier_presentation_v1",
            "demand_id": _identifier(interface, "demand_id"),
            "relation_id": _identifier(interface, "relation_id"),
            "selector_ids": list(sorted(set(selector_ids))),
            "execution_nodes": [row.to_data() for row in nodes],
            "execution_order": [row.node_id for row in best_order],
            "external_required_terms": [row.to_data()
                                        for row in external_required],
            "external_produced_terms": [row.to_data()
                                        for row in external_produced],
            "missing_source_counter": [list(row) for row in missing_counter],
            "collision_columns": list(collision_columns),
            "resource_ids": list(resources),
            "resource_reuse": not resource_unique,
            "peak_weight": peak,
            "target_external_multiplicity": target_count,
            "target_from_g": target_from_g,
            "protected_preserved": protected,
            "anchor_preserved": anchors, "r2_ready": r2_ready,
            "execution_ready": execution_ready,
            "source_ready": source_ready, "applicable": applicable,
            "scope_exception": "one_named_frontier_fourth_supplier",
        }
        selected["presentation_id"] = stable_digest(selected)
    failed = next((name for name, passed in guards if not passed), None)
    status = (
        "complete_route" if applicable
        else "context_blocked_relation"
    )
    payload = {
        "schema": "plan29_focused_presentation_trial_v1",
        "label": label,
        "demand_id": _identifier(interface, "demand_id"),
        "selector_ids": list(sorted(set(selector_ids))),
        "input_frontier_id": input_frontier_id,
        "node_ids": [row.node_id for row in nodes],
        "operation_ids": [row.operation_id for row in nodes],
        "orders_checked": len(ordered),
        "dependency_ready_order_count": len(dependency_ready),
        "collision_free_executable_order_count": len(executable),
        "external_required_terms": [row.to_data()
                                    for row in external_required],
        "external_produced_terms": [row.to_data()
                                    for row in external_produced],
        "missing_source_counter": [list(row) for row in missing_counter],
        "collision_columns": list(collision_columns),
        "guard_vector": [list(row) for row in guards],
        "first_failed_gate": failed,
        "selected_presentation": selected,
        "exact_729_replay": True,
        "status": status,
    }
    payload["trial_id"] = stable_digest(payload)
    return payload


def compile_exterior_fourth_node(
    *, binding: object, live_handoff: object, interfaces: object,
) -> dict[str, object]:
    """Append only the unique exact consumer at the named exterior frontier."""

    frontier = _field(binding, "exterior_frontier")
    _require(_identifier(frontier, "frontier_id") == EXTERIOR_FRONTIER_ID,
             "wrong exterior frontier")
    unresolved = _field(frontier, "unresolved_witness")
    _require(type(unresolved) is TermWitness and unresolved.term_sha256
             == EXTERIOR_CONSUMED_WITNESS_ID,
             "exterior frontier lost the named consumer port")
    postings = _field(interfaces, "postings")
    ports = tuple(postings.required_for(unresolved))
    service_ids = {str(_field(row, "service_id")) for row in ports}
    services = tuple(row for row in _rows(live_handoff, "services")
                     if _service_id(row) in service_ids)
    templates = tuple(row for row in _compile_templates(services, ())
                      if unresolved in row.required_terms)
    _require(len(templates) == 1,
             "named exterior port no longer has one semantic consumer")
    original = tuple(_field(frontier, "presentation").execution_nodes)
    _require(len(original) == 4,
             "named exterior frontier is not G plus three suppliers")
    candidate = _node(templates[0], 4)
    nodes = (*original, candidate)
    interface = _interface_by_id(interfaces, EXTERIOR_DEMAND_ID)
    trial = _presentation_trial(
        label="exterior_unique_fourth_consumer", interface=interface,
        source=tuple(_field(live_handoff, "source_terms")), nodes=nodes,
        selector_ids=(EXTERIOR_SELECTOR_ID,),
        input_frontier_id=EXTERIOR_FRONTIER_ID,
    )
    _require(trial["orders_checked"] == factorial(5),
             "fourth-node trial did not check all 5! schedules")
    trial.update({
        "unresolved_witness_id": unresolved.term_sha256,
        "candidate_template_count": len(templates),
        "candidate_template_id": templates[0].template_id,
        "candidate_service_ids": list(templates[0].represented_service_ids),
        "supplier_limit_scope": "exactly_this_frontier_only",
    })
    trial["trial_id"] = stable_digest({
        key: value for key, value in trial.items() if key != "trial_id"
    })
    return trial


def _joint_step(
    state: Counter[TermWitness], required: Sequence[TermWitness],
    produced: Sequence[TermWitness],
) -> tuple[bool, Counter[TermWitness], tuple[int, ...]]:
    needed = Counter(required)
    if needed - state:
        return False, state, ()
    result = state - needed
    result += Counter(produced)
    columns = Counter(witness.column for witness, count in result.items()
                      for _ in range(count))
    collisions = tuple(sorted(column for column, count in columns.items()
                              if count > 1))
    return not collisions, result, collisions


def compile_b478_joint_trials(
    *, shell: object, live_handoff: object, interfaces: object,
) -> dict[str, object]:
    """Test both exact source producers followed by the atomic shell+G joint."""

    joint = _field(shell, "b478_joint")
    producers = tuple(_field(shell, "b478_source_producers", ()))
    _require(_identifier(joint, "demand_id") == B478_DEMAND_ID
             and len(producers) == 2, "b478 bounded entrance changed")
    interface = _interface_by_id(interfaces, B478_DEMAND_ID)
    source_terms = tuple(_field(live_handoff, "source_terms"))
    source = Counter(source_terms)
    target = _field(interface, "target_witness")
    r2 = _field(interface, "r2_witness")
    selector_lifts = tuple(row for row in _rows(
        interfaces, "selector_lifts", "selectors",
    ) if _identifier(row, "demand_id") == B478_DEMAND_ID)
    _require(len(selector_lifts) == 5, "b478 lost its five selector classes")
    trials = []
    for producer in producers:
        required, produced = _cancel(
            (*_field(producer, "required_terms"),
             *_field(joint, "required_terms")),
            (*_field(producer, "produced_terms"),
             *_field(joint, "produced_terms")),
        )
        _require(term_sum(required) == term_sum(produced),
                 "producer plus b478 joint failed 729 replay")
        first_ok, after_producer, first_collisions = _joint_step(
            source, _field(producer, "required_terms"),
            _field(producer, "produced_terms"),
        )
        second_ok, final_state, second_collisions = _joint_step(
            after_producer, _field(joint, "required_terms"),
            _field(joint, "produced_terms"),
        ) if first_ok else (False, after_producer, ())
        missing = _counter_terms(Counter(required) - source)
        # Evaluate collisions and peak after the exact missing prerequisites
        # are supplied.  If the real source lacks the first prerequisite, the
        # unchanged source state must not make these guards vacuously true.
        augmented = Counter(source)
        augmented.update(Counter(required) - source)
        hypothetical_source = _counter_terms(augmented)
        final_collisions = _columns_after_exterior(
            hypothetical_source, required, produced,
        )
        hypothetical_peak = sum(augmented.values())
        after_hypothetical_producer = (
            augmented - Counter(_field(producer, "required_terms"))
        )
        after_hypothetical_producer += Counter(_field(
            producer, "produced_terms",
        ))
        hypothetical_peak = max(
            hypothetical_peak, sum(after_hypothetical_producer.values()),
        )
        after_hypothetical_joint = (
            after_hypothetical_producer
            - Counter(_field(joint, "required_terms"))
        )
        after_hypothetical_joint += Counter(_field(joint, "produced_terms"))
        hypothetical_peak = max(
            hypothetical_peak, sum(after_hypothetical_joint.values()),
        )
        represented = set(_field(producer, "represented_service_ids", ()))
        eligible_lifts = tuple(sorted(
            _identifier(row, "lift_id") for row in selector_lifts
            if bool(represented & set(_field(row, "service_ids", ())))
        ))
        protected = not any(
            row.term_sha256 == _field(interface, "protected_m_witness_id")
            for row in required
        )
        anchors = not any(
            row.term_sha256 in set(_field(
                interface, "sealed_anchor_witness_ids", (),
            )) for row in required
        )
        resource_ids = tuple(
            identifier for owner in (producer, joint)
            for identifier in _field(owner, "resource_ids", ())
        )
        resource_unique = len(resource_ids) == len(set(resource_ids))
        guards = (
            ("source_multiset_complete", not missing),
            ("execution_order_ready", first_ok and second_ok),
            ("target_from_designated_g", sum(row == target
                                              for row in produced) == 1),
            ("protected_preserved", protected),
            ("anchor_preserved", anchors),
            ("resource_unique", resource_unique),
            ("collision_free", not final_collisions),
            ("peak_ceiling", hypothetical_peak
             <= int(_field(interface, "peak_ceiling"))),
            ("r2_ready", any(row == r2 for row in produced)),
        )
        first_failed = next((name for name, passed in guards if not passed),
                            None)
        baseline_missing_size = len(tuple(_field(
            interface, "missing_companions", (),
        )))
        missing_size = sum(count for _identifier_, count
                           in witness_counter(missing))
        strict_boundary = missing_size < baseline_missing_size
        baseline_peak = len(source_terms)
        old_defect = (
            baseline_missing_size, 1, 0, 1, 0, baseline_peak,
        )
        new_defect = (
            missing_size, 0 if first_ok and second_ok else 1,
            len(final_collisions),
            0 if any(row == r2 for row in produced) else 1,
            int(_field(producer, "primitive_cost", 1))
            + int(_field(joint, "shell_primitive_cost", 2)),
            hypothetical_peak,
        )
        pareto_dominates = (
            all(new <= old for new, old in zip(
                new_defect, old_defect, strict=True,
            )) and any(new < old for new, old in zip(
                new_defect, old_defect, strict=True,
            ))
        )
        pareto_class = (
            "strict_dominance" if pareto_dominates
            else "guard_priority_tradeoff" if strict_boundary
            else "canonical_tie"
        )
        guarded = all(dict(guards)[name] for name in (
            "target_from_designated_g", "protected_preserved",
            "anchor_preserved", "resource_unique", "collision_free",
            "peak_ceiling",
        ))
        status = (
            "complete_route" if all(passed for _name, passed in guards)
            else "strict_operational_improvement"
            if pareto_dominates and guarded
            else "exact_port_hit_no_improvement"
            if strict_boundary else "context_blocked_relation"
        )
        row = {
            "schema": "plan29_b478_operational_trial_v1",
            "producer": _to_data(producer),
            "joint_id": _identifier(joint, "joint_id"),
            "eligible_lift_ids": list(eligible_lifts),
            "external_required_terms": [item.to_data() for item in required],
            "external_produced_terms": [item.to_data() for item in produced],
            "missing_source_counter": [list(item) for item in
                                       witness_counter(missing)],
            "baseline_missing_size": baseline_missing_size,
            "strict_missing_multiplicity_reduction": strict_boundary,
            "causal_deficit_reduction": strict_boundary,
            "missing_subcounter": not (
                Counter(dict(witness_counter(missing)))
                - Counter(row.term_sha256 for row in _field(
                    interface, "missing_companions", (),
                ))
            ),
            "old_defect_vector": list(old_defect),
            "new_defect_vector": list(new_defect),
            "pareto_class": pareto_class,
            "producer_step_collision_columns": list(first_collisions),
            "joint_step_collision_columns": list(second_collisions),
            "final_collision_columns": list(final_collisions),
            "resource_ids": sorted(set(resource_ids)),
            "resource_reuse": not resource_unique,
            "hypothetical_peak_weight": hypothetical_peak,
            "collision_source_counter": [list(item) for item in
                                           witness_counter(hypothetical_source)],
            "guard_vector": [list(item) for item in guards],
            "first_failed_gate": first_failed,
            "source_replay": not missing,
            "target_replay": sum(item == target for item in produced) == 1,
            "collapsed_k4_replay": any(item == r2 for item in produced),
            "exact_729_replay": True,
            "atomic_joint_not_false_sequentialized": bool(_field(
                joint, "atomic_joint_required",
            )),
            "status": status,
        }
        row["trial_id"] = stable_digest(row)
        trials.append(row)
    _require(len(trials) == 2, "b478 did not test both source producers")
    statuses = Counter(str(row["status"]) for row in trials)
    payload = {
        "schema": "plan29_b478_joint_trials_v1",
        "demand_id": B478_DEMAND_ID,
        "joint": _to_data(joint),
        "trial_count": len(trials),
        "status_counts": dict(sorted(statuses.items())),
        "trials": sorted(trials, key=lambda row: str(row["trial_id"])),
    }
    payload["result_id"] = stable_digest(payload)
    return payload


def _services_for_ids(
    services: Sequence[object], identifiers: set[str],
) -> tuple[object, ...]:
    return tuple(row for row in services if _service_id(row) in identifiers)


def _posting_service_ids(
    postings: object, side: str, witness: TermWitness,
) -> set[str]:
    method = postings.produced_for if side == "produced" else postings.required_for
    return {str(_field(row, "service_id")) for row in method(witness)}


def compile_clean_dependency_cone(
    *, live_handoff: object, interfaces: object, shell: object,
) -> dict[str, object]:
    """Build P0/P1/P2 around ``7f8`` using exact service port postings.

    P0 contains every producer of the named port.  P1 and P2 add exact
    producers for prerequisites and exact consumers for possible cooutput
    collisions.  The expansion is deliberately stopped after two shells;
    deeper services cannot occur in a three-supplier parse rooted at P0.
    """

    postings = _field(interfaces, "postings")
    services = tuple(_rows(live_handoff, "services"))
    by_id = {_service_id(row): row for row in services}
    _require(len(by_id) == len(services), "live service shelf repeats an ID")
    port_by_id = {str(_field(row, "port_id")): row
                  for row in _field(postings, "ports", ())}
    required_postings = dict(_field(postings, "required_postings", ()))
    produced_postings = dict(_field(postings, "produced_postings", ()))

    def posting_ids(side: str, witness: TermWitness | str) -> set[str]:
        identifier = witness if isinstance(witness, str) else witness.term_sha256
        index = produced_postings if side == "produced" else required_postings
        return {str(_field(port_by_id[port_id], "service_id"))
                for port_id in index.get(identifier, ())}

    clean_ports = tuple(port_by_id[port_id]
                        for port_id in produced_postings.get(
                            CLEAN_WITNESS_ID, (),
                        ))
    _require(clean_ports, "clean witness is absent from shelf")
    clean = _field(clean_ports[0], "witness")
    _require(type(clean) is TermWitness
             and clean.term_sha256 == CLEAN_WITNESS_ID,
             "clean posting lost its literal witness")
    waves: list[set[str]] = []
    selected: set[str] = set()
    current = posting_ids("produced", clean)
    waves.append(set(current))
    selected.update(current)
    _require(len(_compile_templates(_services_for_ids(services, current), ())) == 8,
             "clean port no longer has eight semantic producer templates")
    for _depth in (1, 2):
        candidates: set[str] = set()
        for service_id in sorted(current):
            service = by_id[service_id]
            for witness in _operation_terms(service, "required_terms"):
                candidates.update(posting_ids("produced", witness))
            for witness in _operation_terms(service, "produced_terms"):
                candidates.update(posting_ids("required", witness))
        # Shell operations can occupy one of the remaining two positions.
        # Their prerequisites/cooutputs therefore seed the same finite cone.
        if _depth == 1:
            for primitive in _field(shell, "primitives", ()):
                for witness in _field(primitive, "required_terms", ()):
                    candidates.update(posting_ids("produced", witness))
                for witness in _field(primitive, "produced_terms", ()):
                    candidates.update(posting_ids("required", witness))
        current = candidates - selected
        waves.append(set(current))
        selected.update(current)
    selected_services = _services_for_ids(services, selected)
    payload = {
        "schema": "plan29_clean_dependency_cone_v1",
        "root_witness_id": CLEAN_WITNESS_ID,
        "wave_service_counts": [len(wave) for wave in waves],
        "root_semantic_template_count": 8,
        "selected_service_count": len(selected_services),
        "selected_service_ids_sha256": stable_digest(sorted(selected)),
        "depth_complete": 2,
        "deeper_services_admitted": False,
        # Runtime-only rows are returned separately by the private key and
        # are removed before artifact serialization.
        "_services": selected_services,
    }
    payload["cone_id"] = stable_digest({
        key: value for key, value in payload.items() if not key.startswith("_")
    })
    return payload


def _primitive_bridge_node(primitive: object, ordinal: int) -> BridgeNode:
    return BridgeNode.create(
        operation_id=_identifier(primitive, "primitive_id"),
        role="zero_relation",
        required_terms=tuple(_field(primitive, "required_terms")),
        produced_terms=tuple(_field(primitive, "produced_terms")),
        provenance_ids=tuple(_field(primitive, "provenance_ids", ())),
        interface_width=1, execution_ordinal=ordinal,
    )


def _serialized_defect_vector(presentation: object) -> tuple[int, ...]:
    """Plan-29's ordered host defect coordinates for one presentation."""

    missing = sum(
        count for _identifier_, count in _id_counter(
            _field(presentation, "missing_source_counter", ()),
        ).items()
    )
    nodes = tuple(_field(presentation, "execution_nodes", ()))
    suppliers = sum(_field(row, "role") != "target_relation" for row in nodes)
    return (
        missing,
        0 if bool(_field(presentation, "execution_ready", False)) else 1,
        len(tuple(_field(presentation, "collision_columns", ()))),
        0 if bool(_field(presentation, "r2_ready", False)) else 1,
        suppliers,
        int(_field(presentation, "peak_weight", 0)),
    )


def _pareto_class(
    old: Sequence[int], new: Sequence[int], *, causal_reduction: bool,
) -> str:
    _require(len(old) == len(new) == 6, "host defect vector changed arity")
    dominates = (
        all(right <= left for left, right in zip(old, new, strict=True))
        and any(right < left for left, right in zip(old, new, strict=True))
    )
    if dominates:
        return "strict_dominance"
    if tuple(old) == tuple(new):
        return "canonical_tie"
    # The first four coordinates are operational guards; the final two are
    # supplier/peak cost.  A change in any guard is a guard-priority
    # tradeoff, including a regression.  ``causal_reduction`` remains an
    # independently recorded fact, but it cannot be the sole test here.
    if tuple(old[:4]) != tuple(new[:4]):
        return "guard_priority_tradeoff"
    return "cost_only"


def _selector_lift_by_id(interfaces: object) -> dict[str, object]:
    lifts = tuple(_rows(interfaces, "selector_lifts", "selectors"))
    result = {_identifier(row, "lift_id"): row for row in lifts}
    _require(len(result) == len(lifts), "selector lift IDs are not unique")
    return result


def _compile_l1_selector_frontiers(
    *, plan28_document: Mapping[str, object], shell: object,
    live_handoff: object, interfaces: object,
    expected_selector_count: int = 75,
    expected_primitive_count: int = 16,
    expected_affected_count: int = 50,
    expected_newly_affected_count: int = 10,
) -> dict[str, object]:
    """Bind the exact L1 grammar delta at every frozen selector frontier.

    The old/new reachability signatures describe continuation from the frozen
    closest frontier under the bridge engine's exact-current-port entrance
    rule.  If no L1 orientation produces an exact member of that frontier's
    missing multiset, the added grammar has no first transition and therefore
    cannot change the declared continuation from that frontier.
    """

    bridge_data = _field(plan28_document, "bridges")
    outcomes = tuple(_rows(bridge_data, "outcomes"))
    frontier_rows = tuple(_rows(bridge_data, "closest_frontiers"))
    _require(len(outcomes) == expected_selector_count,
             "frozen selector outcome count changed")
    frontiers = {
        _identifier(row, "frontier_id"): row for row in frontier_rows
    }
    _require(len(frontiers) == len(frontier_rows),
             "frozen frontier IDs are not unique")
    source = tuple(_field(live_handoff, "source_terms", ()))
    _require(source and all(type(row) is TermWitness for row in source),
             "L1 frontier evaluation lost the literal source")
    primitives = tuple(_field(shell, "primitives", ()))
    primitive_ids = {_identifier(row, "primitive_id") for row in primitives}
    _require(len(primitives) == len(primitive_ids) == expected_primitive_count,
             "L1 frontier evaluation lost a declared orientation")
    postings = _field(interfaces, "postings")
    produced_for = getattr(postings, "produced_for", None)
    _require(callable(produced_for), "exact produced-posting index is absent")
    lift_by_id = _selector_lift_by_id(interfaces)
    hydrated: dict[str, object] = {}
    signatures = []
    trials = []
    original_hole_selectors = {
        identifier for demand in _field(shell, "hole_demands", ())
        for identifier in _field(demand, "selector_ids", ())
    }

    for outcome in sorted(outcomes, key=lambda row: _identifier(
        row, "selector_id",
    )):
        selector_id = _identifier(outcome, "selector_id")
        demand_id = _identifier(outcome, "demand_id")
        lift_id = _identifier(outcome, "lift_id")
        _require(lift_id in lift_by_id,
                 "frozen selector has no live exact lift")
        frontier_id = _identifier(outcome, "closest_frontier_id")
        _require(frontier_id in frontiers,
                 "selector outcome lost its frozen closest frontier")
        raw_frontier = frontiers[frontier_id]
        presentation = hydrated.get(frontier_id)
        if presentation is None:
            presentation = hydrate_bridge_presentation(_field(
                raw_frontier, "presentation",
            ))
            hydrated[frontier_id] = presentation
        _require(_identifier(presentation, "demand_id") == demand_id,
                 "frozen frontier belongs to another demand")
        literal_missing = _missing(
            source, tuple(_field(presentation, "external_required_terms", ())),
        )
        baseline_counter = Counter(literal_missing)
        baseline_id_counter = Counter(
            row.term_sha256 for row in literal_missing
        )
        serialized_missing = _id_counter(_field(
            presentation, "missing_source_counter", (),
        ))
        outcome_missing = _id_counter(_field(
            outcome, "best_missing_counter", (),
        ))
        _require(
            baseline_id_counter == serialized_missing == outcome_missing,
            "frozen outcome/frontier/source missing counters disagree",
        )
        relevant = tuple(sorted((primitive for primitive in primitives if (
            Counter(_field(primitive, "produced_terms", ()))
            & baseline_counter
        )), key=lambda row: _identifier(row, "primitive_id")))

        posting_rows = []
        for witness, count in sorted(
            baseline_counter.items(), key=lambda row: row[0].term_sha256,
        ):
            fixed_services = tuple(sorted({
                _identifier(port, "service_id")
                for port in produced_for(witness)
            }))
            added = tuple(_identifier(row, "primitive_id") for row in relevant
                          if witness in _field(row, "produced_terms", ()))
            posting_rows.append({
                "witness_id": witness.term_sha256,
                "multiplicity": count,
                "fixed_service_ids": list(fixed_services),
                "l1_primitive_ids": list(added),
            })
        old_postings = tuple({**row, "l1_primitive_ids": []}
                             for row in posting_rows)
        new_postings = tuple(posting_rows)

        def posting_signature(rows: Sequence[Mapping[str, object]]) -> str:
            return stable_digest({
                "schema": "plan29_exact_frontier_posting_signature_v1",
                "rows": list(rows),
            })

        old_posting_id = posting_signature(old_postings)
        new_posting_id = posting_signature(new_postings)
        node_counter = tuple(sorted(Counter(
            row.node_id for row in _field(presentation, "execution_nodes", ())
        ).items()))
        supplier_count = sum(
            row.role != "target_relation" for row in _field(
                presentation, "execution_nodes", (),
            )
        )
        lift = lift_by_id[lift_id]

        def reachability_signature(posting_id: str) -> str:
            return stable_digest({
                "schema": "plan29_declared_frontier_reachability_v1",
                "entrance_policy": "exact_current_missing_port_only",
                "selector_id": selector_id, "demand_id": demand_id,
                "lift_id": lift_id, "selector_scope": _field(lift, "scope"),
                "member_service_ids": list(sorted(set(_field(
                    lift, "service_ids", (),
                )))),
                "frontier_id": frontier_id,
                "presentation_id": _identifier(presentation, "bridge_id"),
                "node_counter": [list(row) for row in node_counter],
                "baseline_missing_counter": _id_counter_rows(
                    baseline_id_counter,
                ),
                "remaining_supplier_capacity": 3 - supplier_count,
                "posting_signature_id": posting_id,
            })

        old_reachability_id = reachability_signature(old_posting_id)
        new_reachability_id = reachability_signature(new_posting_id)
        changed = old_reachability_id != new_reachability_id
        _require(changed == bool(relevant),
                 "L1 exact incidence and reachability signature disagree")
        signature = {
            "schema": "plan29_selector_frontier_delta_v1",
            "selector_id": selector_id, "demand_id": demand_id,
            "lift_id": lift_id, "frontier_id": frontier_id,
            "baseline_missing_counter": _id_counter_rows(
                baseline_id_counter,
            ),
            "supplier_count": supplier_count,
            "remaining_supplier_capacity": 3 - supplier_count,
            "old_posting_rows": list(old_postings),
            "new_posting_rows": list(new_postings),
            "old_posting_signature_id": old_posting_id,
            "new_posting_signature_id": new_posting_id,
            "old_declared_reachability_id": old_reachability_id,
            "new_declared_reachability_id": new_reachability_id,
            "l1_primitive_ids": [
                _identifier(row, "primitive_id") for row in relevant
            ],
            "posting_changed": old_posting_id != new_posting_id,
            "declared_reachability_changed": changed,
        }
        signature["signature_id"] = stable_digest(signature)
        signatures.append(signature)

        if not relevant:
            continue
        _require(supplier_count < 3,
                 "L1-affected frozen frontier has no ordinary supplier slot")
        interface = _interface_by_id(interfaces, demand_id)
        nodes = tuple(_field(presentation, "execution_nodes", ()))
        ordinal = max(row.execution_ordinal for row in nodes) + 1
        old_defect = _serialized_defect_vector(presentation)
        for primitive in relevant:
            evaluated = _presentation_trial(
                label="frozen_frontier_L1_application", interface=interface,
                source=source,
                nodes=(*nodes, _primitive_bridge_node(primitive, ordinal)),
                selector_ids=(selector_id,), input_frontier_id=frontier_id,
            )
            current_counter = _id_counter(evaluated[
                "missing_source_counter"
            ])
            subcounter = not (current_counter - baseline_id_counter)
            causal_reduction = (
                sum(current_counter.values()) < sum(baseline_id_counter.values())
            )
            new_defect = _serialized_defect_vector(
                evaluated["selected_presentation"],
            )
            pareto = _pareto_class(
                old_defect, new_defect, causal_reduction=causal_reduction,
            )
            guards = dict(evaluated["guard_vector"])
            guarded = all(guards[name] for name in (
                "target_from_designated_g", "protected_preserved",
                "anchor_preserved", "resource_unique", "collision_free",
                "peak_ceiling",
            ))
            if evaluated["status"] != "complete_route":
                evaluated["status"] = (
                    "strict_operational_improvement"
                    if pareto == "strict_dominance" and guarded
                    else "exact_port_hit_no_improvement"
                )
            evaluated.update({
                "primitive_id": _identifier(primitive, "primitive_id"),
                "produced_missing_ids": sorted({
                    row.term_sha256 for row in _field(
                        primitive, "produced_terms", (),
                    ) if row in baseline_counter
                }),
                "old_defect_vector": list(old_defect),
                "new_defect_vector": list(new_defect),
                "strict_missing_multiplicity_reduction": causal_reduction,
                "missing_subcounter": subcounter,
                "pareto_class": pareto,
            })
            evaluated["trial_id"] = stable_digest({
                key: value for key, value in evaluated.items()
                if key != "trial_id"
            })
            trials.append(evaluated)

    affected = tuple(row for row in signatures
                     if row["declared_reachability_changed"])
    newly_affected = tuple(row for row in affected
                           if row["selector_id"] not in original_hole_selectors)
    _require(
        len(signatures) == expected_selector_count
        and len(affected) == expected_affected_count
        and len(newly_affected) == expected_newly_affected_count,
        "frozen L1 selector incidence changed from its declared census",
    )
    payload = {
        "schema": "plan29_l1_selector_frontier_atlas_v1",
        "selector_count": len(signatures),
        "affected_selector_count": len(affected),
        "original_hole_selector_count": len(original_hole_selectors),
        "newly_affected_selector_count": len(newly_affected),
        "unaffected_selector_count": len(signatures) - len(affected),
        "trial_count": len(trials),
        "signatures": signatures,
        "trials": sorted(trials, key=lambda row: (
            str(row["selector_ids"][0]), str(row["primitive_id"]),
            str(row["trial_id"]),
        )),
        "complete": True,
    }
    payload["atlas_id"] = stable_digest(payload)
    return payload


def run_clean_shell_search(
    *, live_handoff: object, interfaces: object, paused_handoff: object,
    shell: object, state_limit: int = MAX_LIVE_STATES,
    seconds: float = MAX_FRONTIER_SECONDS,
) -> dict[str, object]:
    """Exhaust or explicitly stop the clean demand's exact three-node cone."""

    cone = compile_clean_dependency_cone(
        live_handoff=live_handoff, interfaces=interfaces, shell=shell,
    )
    selected_services = tuple(cone.pop("_services"))
    interface = _interface_by_id(interfaces, CLEAN_DEMAND_ID)
    lifts = tuple(row for row in _rows(interfaces, "selector_lifts", "selectors")
                  if _identifier(row, "demand_id") == CLEAN_DEMAND_ID)
    frozen_selectors = tuple(row for row in _rows(paused_handoff, "selectors")
                             if _identifier(row, "demand_id")
                             == CLEAN_DEMAND_ID)
    _require(len(lifts) == len(frozen_selectors) == 5,
             "clean demand lost its selector partition")
    focus_interfaces = SimpleNamespace(
        source_terms=tuple(_field(interfaces, "source_terms")),
        services=selected_services, interfaces=(interface,),
        selector_lifts=lifts,
    )
    focus_paused = SimpleNamespace(
        handoff_id=_identifier(paused_handoff, "handoff_id"),
        selectors=frozen_selectors,
        service_ids=tuple(_field(paused_handoff, "service_ids", ())),
    )
    extras = tuple(
        _primitive_bridge_node(row, 0) for row in _field(shell, "primitives", ())
    )
    limits = BridgeSearchLimits(
        max_live_states=state_limit, seconds_per_selector=seconds,
        max_bridge_nodes=3, max_candidates_per_transition=4_096,
        max_retained_presentations_per_demand=50_000,
    )
    atlas = synthesize_demand_bridges(
        live_handoff, focus_interfaces, paused_handoff=focus_paused,
        extra_suppliers=extras, limits=limits,
    )
    outcomes = tuple(_field(atlas, "outcomes", ()))
    frontiers = tuple(_field(atlas, "closest_frontiers", ()))
    _require(len(outcomes) == len(frontiers) == 5,
             "clean focused search did not disposition five selectors")
    positive = tuple(row for row in _field(atlas, "bridges", ())
                     if bool(_field(row, "applicable", False)))
    reasons = Counter(str(_field(row, "reason")) for row in outcomes)
    queued = max(int(_field(row, "states_queued", 0)) for row in outcomes)
    scheduled = max(int(_field(row, "states_scheduled", 0)) for row in outcomes)
    resource_reasons = {
        "wall_time_limit", "semantic_state_limit", "soft_rss_limit",
        "hard_rss_limit", "candidate_transition_limit",
        "retained_presentation_limit", "preimage_capacity_limit",
        "flexible_attempt_limit",
    }
    budget_exit = next((reason for reason in sorted(reasons)
                        if reason in resource_reasons), None)
    if positive:
        status = "complete_route"
    elif budget_exit is not None:
        status = "budget_exhausted"
    elif queued:
        status = "incomplete_error"
    else:
        # The inherited engine calls the declared depth boundary a supplier
        # limit.  With a drained queue this is a complete depth<=3 cone, not a
        # claim about depth four.
        status = "scoped_exhaustive_miss"
    payload = {
        "schema": "plan29_clean_shell_search_v1",
        "demand_id": CLEAN_DEMAND_ID,
        "cone": cone,
        "limits": asdict(limits),
        "selector_count": len(outcomes),
        "outcomes": [_to_data(row) for row in outcomes],
        "closest_frontiers": [_to_data(row) for row in frontiers],
        "applicable_bridges": [_to_data(row) for row in positive],
        "states_scheduled": scheduled,
        "states_queued": queued,
        "queue_drained": queued == 0,
        "resource_exit": budget_exit,
        "status": status,
        "scope_statement": "complete only for P0/P1/P2 and <=3 suppliers",
    }
    payload["result_id"] = stable_digest(payload)
    return payload


def compile_shell_context_trials(
    *, shell: object, live_handoff: object, interfaces: object,
    plan28_document: Mapping[str, object] | None = None,
) -> dict[str, object]:
    """Apply every demanded L1 primitive directly at each hole baseline."""

    source = tuple(_field(live_handoff, "source_terms"))
    primitives = tuple(_field(shell, "primitives", ()))
    trials = []
    for demand in _field(shell, "hole_demands", ()):
        demand_id = _identifier(demand, "demand_id")
        interface = _interface_by_id(interfaces, demand_id)
        relation = _field(interface, "relation", _field(
            interface, "primary_relation",
        ))
        g = BridgeNode.create(
            operation_id=_identifier(relation, "relation_id", "operation_id"),
            role="target_relation",
            required_terms=tuple(_field(relation, "required_terms")),
            produced_terms=tuple(_field(relation, "produced_terms")),
            provenance_ids=(_identifier(
                relation, "relation_id", "operation_id",
            ),),
            physical_cooutput_terms=tuple(_field(interface, "cooutputs", ())),
            execution_ordinal=0,
        )
        missing_ids = {row.term_sha256 for row in _field(
            demand, "missing_terms", (),
        )}
        relevant = tuple(row for row in primitives
                         if set(_field(row, "produced_hole_ids", ()))
                         & missing_ids)
        _require(relevant, "hole demand has no selected L1 production")
        for primitive in relevant:
            node = _primitive_bridge_node(primitive, 1)
            trial = _presentation_trial(
                label="direct_L1_shell_application", interface=interface,
                source=source, nodes=(g, node),
                selector_ids=tuple(_field(demand, "selector_ids")),
            )
            trial["primitive_id"] = _identifier(primitive, "primitive_id")
            trial["produced_hole_ids"] = list(_field(
                primitive, "produced_hole_ids", (),
            ))
            baseline = Counter(row.term_sha256 for row in _field(
                demand, "missing_terms", (),
            ))
            current = Counter(dict(tuple(
                (str(identifier), int(count)) for identifier, count
                in trial["missing_source_counter"]
            )))
            strict = bool(baseline and current != baseline
                          and not (current - baseline))
            if trial["status"] != "complete_route":
                trial["status"] = (
                    "strict_operational_improvement" if strict
                    else "exact_port_hit_no_improvement"
                )
            trial["strict_missing_multiplicity_reduction"] = (
                sum(current.values()) < sum(baseline.values())
            )
            trial["missing_subcounter"] = strict
            trial["trial_id"] = stable_digest({
                key: value for key, value in trial.items()
                if key != "trial_id"
            })
            trials.append(trial)
    # The 12 demand-facing orientations give one exact producer per hole.
    hit_ids = Counter(
        identifier for row in trials for identifier in row["produced_hole_ids"]
    )
    _require(set(hit_ids) == {row.term_sha256 for row in _field(
        shell, "hole_terms", (),
    )} and set(hit_ids.values()) == {1},
             "direct L1 context trials lost complete unique hole coverage")
    selector_frontiers = (
        None if plan28_document is None
        else _compile_l1_selector_frontiers(
            plan28_document=plan28_document, shell=shell,
            live_handoff=live_handoff, interfaces=interfaces,
        )
    )
    payload = {
        "schema": "plan29_shell_context_trials_v1",
        "trial_count": len(trials),
        "demand_count": len({row["demand_id"] for row in trials}),
        "port_count": len(hit_ids),
        "status_counts": dict(sorted(Counter(
            str(row["status"]) for row in trials
        ).items())),
        "trials": sorted(trials, key=lambda row: (
            str(row["demand_id"]), str(row["primitive_id"]),
        )),
        "selector_frontiers": selector_frontiers,
    }
    payload["result_id"] = stable_digest(payload)
    return payload


def compile_selector_impact_partition(
    *, plan28_document: Mapping[str, object], shell: object,
    shell_context: Mapping[str, object], b478: Mapping[str, object],
    clean: Mapping[str, object], exterior: Mapping[str, object],
) -> dict[str, object]:
    """Account for all 75 selectors by fresh result or exact nonimpact."""

    bridge_data = _field(plan28_document, "bridges")
    old_outcomes = tuple(_rows(bridge_data, "outcomes"))
    _require(len(old_outcomes) == 75, "Plan-28 outcome partition is incomplete")
    by_selector = {
        _identifier(row, "selector_id"): row for row in old_outcomes
    }
    _require(len(by_selector) == 75, "Plan-28 selector IDs are not unique")
    frontier_atlas = _field(shell_context, "selector_frontiers")
    _require(isinstance(frontier_atlas, Mapping)
             and _field(frontier_atlas, "complete") is True,
             "L1 selector-frontier atlas is absent or incomplete")
    signature_by_selector = {
        _identifier(row, "selector_id"): row
        for row in _rows(frontier_atlas, "signatures")
    }
    _require(len(signature_by_selector) == 75,
             "L1 selector-frontier signature partition is incomplete")
    shell_selectors = {
        selector_id for selector_id, row in signature_by_selector.items()
        if bool(_field(row, "declared_reachability_changed"))
    }
    clean_outcomes = tuple(_rows(clean, "outcomes"))
    clean_selectors = {
        _identifier(row, "selector_id") for row in clean_outcomes
    }
    exterior_selectors = {EXTERIOR_SELECTOR_ID}
    _require(len(shell_selectors) == 50 and len(clean_selectors) == 5,
             "fresh selector scopes changed")
    _require(not shell_selectors & clean_selectors
             and not shell_selectors & exterior_selectors
             and not clean_selectors & exterior_selectors,
             "named impact scopes unexpectedly overlap")
    affected = shell_selectors | clean_selectors | exterior_selectors
    shell_trials_by_selector: dict[str, list[Mapping[str, object]]] = defaultdict(list)
    for row in _rows(frontier_atlas, "trials"):
        selector_ids = tuple(_field(row, "selector_ids", ()))
        _require(len(selector_ids) == 1,
                 "frozen-frontier L1 trial is not selector-specific")
        shell_trials_by_selector[str(selector_ids[0])].append(row)
    clean_by_selector = {
        _identifier(row, "selector_id"): row for row in clean_outcomes
    }
    status_priority = (
        "complete_route", "strict_operational_improvement",
        "exact_port_hit_no_improvement", "context_blocked_relation",
    )
    b478_statuses = {
        str(_field(row, "status")) for row in _rows(b478, "trials")
    }
    b478_status = next(
        (value for value in status_priority if value in b478_statuses),
        "context_blocked_relation",
    )
    b478_eligible_lifts = {
        str(identifier) for row in _rows(b478, "trials")
        if bool(_field(row, "causal_deficit_reduction", False))
        for identifier in _field(row, "eligible_lift_ids", ())
    }
    rows = []
    for selector_id, old in sorted(by_selector.items()):
        demand_id = _identifier(old, "demand_id")
        inherited = str(_field(old, "disposition"))
        if selector_id in shell_selectors:
            trials = shell_trials_by_selector[selector_id]
            _require(trials, "affected shell selector has no direct trials")
            status = (
                b478_status if (
                    demand_id == B478_DEMAND_ID
                    and str(_field(old, "lift_id")) in b478_eligible_lifts
                )
                else next(value for value in status_priority if any(
                    str(_field(row, "status")) == value for row in trials
                ))
            )
            mode = "fresh_L1_context"
            signature = signature_by_selector[selector_id]
            proof = {
                "direct_trial_ids": sorted(str(_field(row, "trial_id"))
                                           for row in trials),
                "exact_missing_port_posting_changed": True,
                "old_posting_signature_id": _field(
                    signature, "old_posting_signature_id",
                ),
                "new_posting_signature_id": _field(
                    signature, "new_posting_signature_id",
                ),
                "old_declared_reachability_id": _field(
                    signature, "old_declared_reachability_id",
                ),
                "new_declared_reachability_id": _field(
                    signature, "new_declared_reachability_id",
                ),
            }
        elif selector_id in clean_selectors:
            fresh = clean_by_selector[selector_id]
            status = str(_field(clean, "status"))
            mode = "fresh_clean_cone"
            proof = {
                "outcome_id": _identifier(fresh, "outcome_id"),
                "exact_missing_port_posting_changed": False,
                "schedule_policy_changed": True,
            }
        elif selector_id in exterior_selectors:
            status = str(_field(exterior, "status"))
            mode = "fresh_named_fourth_node"
            proof = {
                "trial_id": str(_field(exterior, "trial_id")),
                "exact_missing_port_posting_changed": False,
                "fourth_node_scope_changed": True,
            }
        else:
            signature = signature_by_selector[selector_id]
            _require(
                _field(signature, "old_posting_signature_id")
                == _field(signature, "new_posting_signature_id")
                and _field(signature, "old_declared_reachability_id")
                == _field(signature, "new_declared_reachability_id")
                and _field(signature, "posting_changed") is False
                and _field(signature, "declared_reachability_changed") is False,
                "inherited selector lacks exact posting/reachability equality",
            )
            status = inherited
            mode = "proven_unaffected_inheritance"
            proof = {
                "selected_shell_port_incidence": False,
                "clean_schedule_scope": False,
                "named_fourth_node_scope": False,
                "admissible_postings_and_declared_reachable_states_unchanged":
                    True,
                "old_posting_signature_id": _field(
                    signature, "old_posting_signature_id",
                ),
                "new_posting_signature_id": _field(
                    signature, "new_posting_signature_id",
                ),
                "old_declared_reachability_id": _field(
                    signature, "old_declared_reachability_id",
                ),
                "new_declared_reachability_id": _field(
                    signature, "new_declared_reachability_id",
                ),
                "old_outcome_id": _identifier(old, "outcome_id"),
            }
        row = {
            "schema": "plan29_selector_impact_row_v1",
            "selector_id": selector_id, "demand_id": demand_id,
            "mode": mode, "old_disposition": inherited,
            "plan29_status": status, "proof": proof,
        }
        row["impact_id"] = stable_digest(row)
        rows.append(row)
    fresh = tuple(row for row in rows
                  if row["mode"] != "proven_unaffected_inheritance")
    inherited = tuple(row for row in rows
                      if row["mode"] == "proven_unaffected_inheritance")
    _require(
        len(rows) == 75 and len(fresh) + len(inherited) == len(rows)
        and len(fresh) == len(affected),
        "selector impact partition does not follow its derived scopes",
    )
    payload = {
        "schema": "plan29_selector_impact_partition_v1",
        "selector_count": len(rows), "fresh_count": len(fresh),
        "proven_unaffected_count": len(inherited),
        "fresh_scope_counts": dict(sorted(Counter(
            str(row["mode"]) for row in fresh
        ).items())),
        "rows": rows,
    }
    payload["partition_id"] = stable_digest(payload)
    return payload


def compile_focused_experiments(
    *, binding: object, live_handoff: object, interfaces: object,
    paused_handoff: object, shell: object,
    clean_state_limit: int = MAX_LIVE_STATES,
    clean_seconds: float = MAX_FRONTIER_SECONDS,
) -> dict[str, object]:
    """Run every Plan-29 operational experiment once and bind its result."""

    shell_context = compile_shell_context_trials(
        shell=shell, live_handoff=live_handoff, interfaces=interfaces,
        plan28_document=_field(binding, "document"),
    )
    b478 = compile_b478_joint_trials(
        shell=shell, live_handoff=live_handoff, interfaces=interfaces,
    )
    exterior = compile_exterior_fourth_node(
        binding=binding, live_handoff=live_handoff, interfaces=interfaces,
    )
    clean = run_clean_shell_search(
        live_handoff=live_handoff, interfaces=interfaces,
        paused_handoff=paused_handoff, shell=shell,
        state_limit=clean_state_limit, seconds=clean_seconds,
    )
    impact = compile_selector_impact_partition(
        plan28_document=_field(binding, "document"), shell=shell,
        shell_context=shell_context, b478=b478, clean=clean,
        exterior=exterior,
    )
    status_order = (
        "complete_route", "applicable_bridge_endpoint_open",
        "strict_operational_improvement", "exact_port_hit_no_improvement",
        "context_blocked_relation", "finite_incidence_hole",
        "scoped_exhaustive_miss", "budget_exhausted", "incomplete_error",
    )
    observed = {
        str(_field(exterior, "status")), str(_field(clean, "status")),
        *(str(_field(row, "status")) for row in _rows(b478, "trials")),
    }
    overall = next(value for value in status_order if value in observed)
    payload = {
        "schema": "plan29_focused_experiment_atlas_v1",
        "shell_context": shell_context, "b478": b478,
        "exterior": exterior, "clean": clean,
        "selector_impact": impact, "overall_status": overall,
    }
    payload["atlas_id"] = stable_digest(payload)
    return payload


__all__ = [
    "Plan29FocusError", "compile_b478_joint_trials",
    "compile_clean_dependency_cone", "compile_exterior_fourth_node",
    "compile_focused_experiments", "compile_selector_impact_partition",
    "compile_shell_context_trials", "run_clean_shell_search",
]
