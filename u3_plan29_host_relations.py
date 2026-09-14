#!/usr/bin/env python3
"""Exact host substitution census for Plan 29's relation grammar.

The forest is algebra, not a bag of free suppliers.  This module is the
small operational layer that asks whether either complete side of every
typed forest edge is literally present in either named Plan-28 host.  Only
those exact multiset matches are substituted and passed through the ordinary
presentation guards.
"""

from __future__ import annotations

from collections import Counter
from typing import Mapping, Sequence

from plan28_bridge_records import BridgeNode
from plan29_fixture_data import MAX_RELATION_APPLICATIONS
from plan29_input import hydrate_bridge_node
from u3_branch import stable_digest
from u3_plan29_focus import (
    _interface_by_id, _presentation_trial, _primitive_bridge_node,
)


class Plan29HostRelationError(ValueError):
    """A relation side, named host, or exact substitution was malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan29HostRelationError(message)


def _field(row: object, name: str, default: object = None) -> object:
    return row.get(name, default) if isinstance(row, Mapping) else getattr(
        row, name, default,
    )


def _rows(row: object, name: str) -> tuple[object, ...]:
    value = _field(row, name, ())
    return tuple(value) if isinstance(value, Sequence) and not isinstance(
        value, (str, bytes, bytearray),
    ) else ()


def _identifier(row: object, name: str) -> str:
    value = _field(row, name)
    _require(type(value) is str and len(value) == 64,
             f"{name} is not a stable identity")
    return value


def _counter(rows: object) -> Counter[str]:
    result: Counter[str] = Counter()
    for row in tuple(rows) if isinstance(rows, Sequence) else ():
        _require(isinstance(row, Sequence) and not isinstance(row, str)
                 and len(row) == 2 and type(row[0]) is str
                 and type(row[1]) is int and row[1] > 0,
                 "relation node counter is malformed")
        result[str(row[0])] += int(row[1])
    return result


def _node_registry(document: Mapping[str, object]) -> dict[str, BridgeNode]:
    bridges = _field(document, "bridges")
    presentations = [
        _field(row, "presentation", row) for row in _rows(bridges, "bridges")
    ]
    presentations.extend(
        _field(row, "presentation")
        for row in _rows(bridges, "closest_frontiers")
    )
    result: dict[str, BridgeNode] = {}
    for presentation in presentations:
        for raw in _rows(presentation, "execution_nodes"):
            node = hydrate_bridge_node(raw)
            known = result.get(node.node_id)
            _require(known is None or known == node,
                     "one node identity has conflicting literal bodies")
            result.setdefault(node.node_id, node)
    return result


def _selector_lift_services(
    binding: object, interfaces: object, selector_id: str,
) -> tuple[str, frozenset[str]]:
    frozen = tuple(
        row for row in _rows(_field(binding, "document")["handoff"],
                             "selectors")
        if _field(row, "selector_id") == selector_id
    )
    _require(len(frozen) == 1, "named host selector is not unique")
    lift_id = _identifier(frozen[0], "lift_id")
    live = tuple(
        row for row in _rows(interfaces, "selector_lifts")
        if _identifier(row, "lift_id") == lift_id
    )
    _require(len(live) == 1, "named host lift is absent from live interfaces")
    return lift_id, frozenset(str(value) for value in _field(
        live[0], "service_ids", (),
    ))


def _expand(counter: Counter[str], nodes: Mapping[str, BridgeNode]) -> tuple[BridgeNode, ...]:
    result = []
    for identifier, count in sorted(counter.items()):
        _require(identifier in nodes, "relation side references an unknown node")
        result.extend(nodes[identifier] for _ in range(count))
    return tuple(result)


def _replace(
    host: Sequence[BridgeNode], source: Counter[str], target: Counter[str],
    registry: Mapping[str, BridgeNode],
) -> tuple[BridgeNode, ...]:
    remaining = Counter(row.node_id for row in host) - source
    kept = []
    for row in host:
        if remaining[row.node_id]:
            kept.append(row)
            remaining[row.node_id] -= 1
    return tuple(kept) + _expand(target, registry)


def _defect_from_frontier(frontier: object) -> tuple[int, int, int, int, int, int]:
    presentation = _field(frontier, "presentation")
    missing = sum(int(count) for _identifier_, count in _field(
        presentation, "missing_source_counter", (),
    ))
    suppliers = sum(
        _field(row, "role") != "target_relation"
        for row in _field(presentation, "execution_nodes", ())
    )
    return (
        missing,
        0 if bool(_field(presentation, "execution_ready")) else 1,
        len(tuple(_field(presentation, "collision_columns", ()))),
        0 if bool(_field(presentation, "r2_ready")) else 1,
        suppliers,
        int(_field(presentation, "peak_weight")),
    )


def _defect_from_trial(
    trial: Mapping[str, object], nodes: Sequence[BridgeNode],
) -> tuple[int, int, int, int, int, int]:
    selected = _field(trial, "selected_presentation")
    guards = dict(tuple(row) for row in _field(trial, "guard_vector", ()))
    return (
        sum(int(count) for _identifier_, count in _field(
            trial, "missing_source_counter", (),
        )),
        0 if guards.get("execution_order_ready") is True else 1,
        len(tuple(_field(trial, "collision_columns", ()))),
        0 if guards.get("r2_ready") is True else 1,
        sum(row.role != "target_relation" for row in nodes),
        int(_field(selected, "peak_weight")),
    )


def _pareto(before: tuple[int, ...], after: tuple[int, ...]) -> str:
    if before == after:
        return "canonical_tie"
    if all(right <= left for left, right in zip(before, after, strict=True)):
        return "strict_dominance"
    if before[:4] == after[:4]:
        return "cost_only"
    return "guard_priority_tradeoff"


def _host_trial(
    *, edge: object, direction: str, source_side: Counter[str],
    target_side: Counter[str], frontier: object, registry: Mapping[str, BridgeNode],
    binding: object, interfaces: object, live_handoff: object,
) -> dict[str, object]:
    presentation = _field(frontier, "presentation")
    host_nodes = tuple(_field(presentation, "execution_nodes", ()))
    nodes = _replace(host_nodes, source_side, target_side, registry)
    _require(len({row.node_id for row in nodes}) == len(nodes),
             "relation substitution repeats a linear operation node")
    selector_id = _identifier(frontier, "selector_id")
    lift_id, allowed_services = _selector_lift_services(
        binding, interfaces, selector_id,
    )
    introduced = _expand(target_side, registry)
    selector_admissible = all(
        row.role not in {"fixed_service", "decoded_family"}
        or bool(set(row.represented_service_ids) & allowed_services)
        for row in introduced
    )
    interface = _interface_by_id(
        interfaces, _identifier(frontier, "demand_id"),
    )
    trial = _presentation_trial(
        label="typed_basis_host_substitution", interface=interface,
        source=tuple(_field(live_handoff, "source_terms")), nodes=nodes,
        selector_ids=(selector_id,),
        input_frontier_id=_identifier(frontier, "frontier_id"),
    )
    before = _defect_from_frontier(frontier)
    after = _defect_from_trial(trial, nodes)
    pareto = _pareto(before, after)
    candidate_guards = [list(row) for row in _field(trial, "guard_vector", ())]
    candidate_guards.append(["selector_membership", selector_admissible])
    first_failed = next((name for name, passed in candidate_guards
                         if not passed), None)
    disposition = (
        "complete_route" if trial["status"] == "complete_route"
        and selector_admissible
        else "strict_operational_improvement"
        if pareto == "strict_dominance" and selector_admissible
        else "context_blocked_relation"
    )
    payload = {
        "schema": "plan29_basis_host_application_v1",
        "edge_id": _identifier(edge, "edge_id"), "direction": direction,
        "frontier_id": _identifier(frontier, "frontier_id"),
        "selector_id": selector_id, "lift_id": lift_id,
        "source_node_counter": [list(row) for row in sorted(source_side.items())],
        "target_node_counter": [list(row) for row in sorted(target_side.items())],
        "result_node_ids": [row.node_id for row in nodes],
        "exact_host_multiset_match": True,
        "selector_membership": selector_admissible,
        "before_defect_vector": list(before),
        "after_defect_vector": list(after),
        "pareto_class": pareto,
        "guard_vector": candidate_guards,
        "first_failed_gate": first_failed,
        "literal_trial": trial,
        "application_authority": "this_exact_named_host_only",
        "free_supplier": False,
        "disposition": disposition,
    }
    payload["application_id"] = stable_digest(payload)
    return payload


def compile_basis_host_applications(
    *, basis: object, binding: object, live_handoff: object,
    interfaces: object,
) -> dict[str, object]:
    """Try both directions of every typed edge in both named hosts."""

    registry = _node_registry(_field(binding, "document"))
    edges = tuple(
        edge for fiber in _field(basis, "fibers", ())
        for edge in _field(fiber, "edges", ())
        if _field(edge, "reduction_classification")
        == "typed_local_relative_relation"
    )
    hosts = (
        _field(binding, "exterior_frontier"),
        _field(binding, "clean_shell_frontier"),
    )
    incidence_rows = []
    attempted_keys = []
    match_counts: Counter[str] = Counter()
    for frontier in hosts:
        host_id = _identifier(frontier, "frontier_id")
        host_counter = Counter(
            row.node_id for row in _field(
                _field(frontier, "presentation"), "execution_nodes", (),
            )
        )
        for edge in edges:
            left, right = (_counter(_field(edge, name, ())) for name in (
                "left_node_counter", "right_node_counter",
            ))
            for direction, source_side, target_side in (
                ("left_to_right", left, right),
                ("right_to_left", right, left),
            ):
                present = bool(source_side) and not (source_side - host_counter)
                attempted_keys.append((
                    host_id, _identifier(edge, "edge_id"), direction, present,
                ))
                if not present:
                    continue
                match_counts[host_id] += 1
                incidence_rows.append(_host_trial(
                    edge=edge, direction=direction, source_side=source_side,
                    target_side=target_side, frontier=frontier,
                    registry=registry, binding=binding, interfaces=interfaces,
                    live_handoff=live_handoff,
                ))
    attempted = len(attempted_keys)
    _require(attempted <= MAX_RELATION_APPLICATIONS,
             "typed basis host census exceeds the relation-application cap")
    dispositions = Counter(row["disposition"] for row in incidence_rows)
    payload = {
        "schema": "plan29_basis_host_application_census_v1",
        "typed_edge_count": len(edges), "named_host_count": len(hosts),
        "directed_host_incidence_checks": attempted,
        "exact_host_match_count": len(incidence_rows),
        "nonmatching_check_count": attempted - len(incidence_rows),
        "match_counts_by_frontier": dict(sorted(match_counts.items())),
        "attempt_key_digest": stable_digest(attempted_keys),
        "application_count": len(incidence_rows),
        "disposition_counts": dict(sorted(dispositions.items())),
        "applications": sorted(
            incidence_rows, key=lambda row: row["application_id"],
        ),
        "max_relation_applications_per_state": 1,
        "second_application_scope": "conditional_shell_tested_separately",
        "complete": True,
    }
    payload["census_id"] = stable_digest(payload)
    return payload


def compile_named_shell_applications(
    *, shell: object, binding: object, live_handoff: object,
    interfaces: object, exterior_result: Mapping[str, object],
) -> dict[str, object]:
    """Check every L1 orientation at both named hosts and after node four.

    A production is activated only by an exact produced-term hit on the
    host's current missing multiset.  This is the same causal posting rule as
    the bridge search; an unrelated zero relation is not appended merely
    because its tensor is zero.  The third context is the conditional second
    application requested after the unique exterior consumer.
    """

    primitives = tuple(_field(shell, "primitives", ()))
    _require(len(primitives) == 16, "selected L1 shell lost an orientation")
    exterior_frontier = _field(binding, "exterior_frontier")
    clean_frontier = _field(binding, "clean_shell_frontier")
    exterior_selected = _field(exterior_result, "selected_presentation")
    after_nodes = tuple(
        hydrate_bridge_node(row)
        for row in _rows(exterior_selected, "execution_nodes")
    )
    _require(len(after_nodes) == 5,
             "named exterior continuation is not G plus four suppliers")

    contexts = (
        {
            "name": "clean_frontier",
            "frontier": clean_frontier,
            "nodes": tuple(_field(
                _field(clean_frontier, "presentation"),
                "execution_nodes", (),
            )),
            "missing": Counter(dict(_field(
                _field(clean_frontier, "presentation"),
                "missing_source_counter", (),
            ))),
            "supplier_limit": 3,
            "before": _defect_from_frontier(clean_frontier),
        },
        {
            "name": "exterior_frontier",
            "frontier": exterior_frontier,
            "nodes": tuple(_field(
                _field(exterior_frontier, "presentation"),
                "execution_nodes", (),
            )),
            "missing": Counter(dict(_field(
                _field(exterior_frontier, "presentation"),
                "missing_source_counter", (),
            ))),
            "supplier_limit": 4,
            "before": _defect_from_frontier(exterior_frontier),
        },
        {
            "name": "exterior_after_unique_fourth_node",
            "frontier": exterior_frontier,
            "nodes": after_nodes,
            "missing": Counter(dict(_field(
                exterior_result, "missing_source_counter", (),
            ))),
            "supplier_limit": 4,
            "before": _defect_from_trial(exterior_result, after_nodes),
        },
    )
    rows = []
    for context in contexts:
        frontier = context["frontier"]
        nodes = tuple(context["nodes"])
        missing = Counter(context["missing"])
        supplier_count = sum(
            row.role != "target_relation" for row in nodes
        )
        interface = _interface_by_id(
            interfaces, _identifier(frontier, "demand_id"),
        )
        for primitive in primitives:
            produced = {
                row.term_sha256 for row in _field(
                    primitive, "produced_terms", (),
                )
            }
            hits = tuple(sorted(produced & set(missing)))
            triggered = bool(hits)
            within_bound = supplier_count + 1 <= int(
                context["supplier_limit"]
            )
            literal_trial = None
            pareto = "not_applicable"
            disposition = "exact_port_nonincidence"
            first_failed = "exact_missing_port_incidence"
            if triggered and within_bound:
                primitive_node = _primitive_bridge_node(
                    primitive, len(nodes),
                )
                candidate_nodes = (*nodes, primitive_node)
                literal_trial = _presentation_trial(
                    label="named_L1_shell_application", interface=interface,
                    source=tuple(_field(live_handoff, "source_terms")),
                    nodes=candidate_nodes,
                    selector_ids=(_identifier(frontier, "selector_id"),),
                    input_frontier_id=_identifier(frontier, "frontier_id"),
                )
                after = _defect_from_trial(literal_trial, candidate_nodes)
                pareto = _pareto(tuple(context["before"]), after)
                disposition = (
                    "complete_route"
                    if literal_trial["status"] == "complete_route"
                    else "strict_operational_improvement"
                    if pareto == "strict_dominance"
                    else "exact_port_hit_no_improvement"
                )
                first_failed = _field(literal_trial, "first_failed_gate")
            elif triggered:
                disposition = "context_blocked_relation"
                first_failed = "supplier_limit"
            payload = {
                "schema": "plan29_named_shell_application_v1",
                "context": context["name"],
                "frontier_id": _identifier(frontier, "frontier_id"),
                "primitive_id": _identifier(primitive, "primitive_id"),
                "missing_source_counter": [
                    [identifier, count]
                    for identifier, count in sorted(missing.items())
                ],
                "produced_missing_port_ids": list(hits),
                "exact_missing_port_incidence": triggered,
                "supplier_count_before": supplier_count,
                "supplier_limit": context["supplier_limit"],
                "within_supplier_limit_after_application": within_bound,
                "literal_trial": literal_trial,
                "pareto_class": pareto,
                "first_failed_gate": first_failed,
                "disposition": disposition,
            }
            payload["application_id"] = stable_digest(payload)
            rows.append(payload)
    _require(len(rows) == 48,
             "named shell census did not check 16 orientations in 3 contexts")
    contexts_count = Counter(row["context"] for row in rows)
    triggered = tuple(row for row in rows
                      if row["exact_missing_port_incidence"])
    payload = {
        "schema": "plan29_named_shell_application_census_v1",
        "primitive_orientation_count": len(primitives),
        "context_count": len(contexts),
        "application_checks": len(rows),
        "checks_by_context": dict(sorted(contexts_count.items())),
        "triggered_count": len(triggered),
        "conditional_second_application_triggered": any(
            row["context"] == "exterior_after_unique_fourth_node"
            and row["exact_missing_port_incidence"] for row in rows
        ),
        "rows": sorted(rows, key=lambda row: row["application_id"]),
        "complete": True,
    }
    payload["census_id"] = stable_digest(payload)
    return payload


__all__ = [
    "Plan29HostRelationError", "compile_basis_host_applications",
    "compile_named_shell_applications",
]
