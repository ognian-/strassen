#!/usr/bin/env python3
"""Demand-indexed, resource-bounded bridge synthesis for Plan 28.

This module never opens a Plan-27 SQLite file.  It works from the compact
15-demand/75-selector objects and the inherited 37,030-service shelf.  Search
is by exact reverse port incidence and stops honestly at its declared bounds.
"""

from __future__ import annotations

from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from itertools import permutations
import resource
import time
from typing import Callable, Mapping, Sequence

from plan17_records import TermWitness
from plan28_bridge_records import (
    BRIDGE_NODE_ROLES, SUPPLIER_ROLES, BridgeAtlas,
    BridgeGrammarManifest, BridgeNode, BridgeOutcome, BridgePresentation,
    ClosestFrontierRecord, canonical_terms, valid_id, witness_counter,
)
from plan28_flexible_records import (
    MAX_FLEXIBLE_LEDGER_ENTRIES, FlexibleClosureAttempt,
    aggregate_flexible_closure_attempts,
)
from plan28_fixture_data import (
    HARD_RSS_BYTES, MAX_BRIDGE_NODES, MAX_LIVE_STATES,
    MAX_SECONDS_PER_SELECTOR, SOFT_RSS_BYTES,
)
from u3_branch import stable_digest


class Plan28BridgeError(ValueError):
    """The bounded bridge alphabet or compact selector input is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan28BridgeError(message)


def _field(row: object, name: str, default: object = None) -> object:
    return row.get(name, default) if isinstance(row, Mapping) else getattr(
        row, name, default,
    )


def _rows(row: object, *names: str) -> tuple[object, ...]:
    for name in names:
        value = _field(row, name)
        if isinstance(value, Sequence) and not isinstance(value, (str, bytes)):
            return tuple(value)
    return ()


def _identifier(row: object, *names: str) -> str:
    for name in names:
        value = _field(row, name)
        if valid_id(value):
            return str(value)
    raise Plan28BridgeError(
        f"{type(row).__name__} has no stable identity in {names}"
    )


def _operation(row: object) -> object:
    return _field(row, "operation", row)


def _terms(row: object, name: str) -> tuple[TermWitness, ...]:
    values = tuple(_field(_operation(row), name, ()))
    _require(values and all(type(value) is TermWitness for value in values),
             f"{name} lost literal TermWitness values")
    return canonical_terms(values)


def _resource_ids(row: object) -> tuple[str, ...]:
    result = set()
    for candidate in (row, _operation(row)):
        for name in (
            "resource_ids", "linear_resource_ids", "consume_resource_ids",
            "chart_resource_ids",
        ):
            values = _field(candidate, name, ())
            if isinstance(values, (tuple, list, set, frozenset)):
                result.update(str(value) for value in values
                              if type(value) is str and value)
    return tuple(sorted(result))


def _rss_bytes() -> int:
    # Linux reports KiB.  Keeping this dependency-free also makes the budget
    # gate usable inside the Environment-A interpreter.
    return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss) * 1024


@dataclass(frozen=True, slots=True)
class BridgeSearchLimits:
    max_live_states: int = MAX_LIVE_STATES
    seconds_per_selector: float = MAX_SECONDS_PER_SELECTOR
    max_bridge_nodes: int = MAX_BRIDGE_NODES
    max_candidates_per_transition: int = 4_096
    max_retained_presentations_per_demand: int = 4_096
    max_flexible_attempt_entries: int = MAX_FLEXIBLE_LEDGER_ENTRIES
    soft_rss_bytes: int = SOFT_RSS_BYTES
    hard_rss_bytes: int = HARD_RSS_BYTES

    def __post_init__(self) -> None:
        _require(
            type(self.max_live_states) is int
            and 0 < self.max_live_states <= MAX_LIVE_STATES
            and type(self.max_bridge_nodes) is int
            and 0 <= self.max_bridge_nodes <= MAX_BRIDGE_NODES
            and type(self.max_candidates_per_transition) is int
            and self.max_candidates_per_transition > 0
            and type(self.max_retained_presentations_per_demand) is int
            and self.max_retained_presentations_per_demand > 0
            and type(self.max_flexible_attempt_entries) is int
            and 0 < self.max_flexible_attempt_entries
            <= MAX_FLEXIBLE_LEDGER_ENTRIES
            and self.seconds_per_selector > 0
            and 0 < self.soft_rss_bytes <= self.hard_rss_bytes,
            "bridge-search limits are invalid",
        )


@dataclass(frozen=True, slots=True)
class _Selector:
    selector_id: str
    lift_id: str
    demand_id: str
    scope: str
    logical_count: int
    member_service_ids: tuple[str, ...]
    baseline_missing: tuple[tuple[str, int], ...]


@dataclass(frozen=True, slots=True)
class _Template:
    template_id: str
    operation_id: str
    role: str
    required_terms: tuple[TermWitness, ...]
    produced_terms: tuple[TermWitness, ...]
    resource_ids: tuple[str, ...]
    provenance_ids: tuple[str, ...]
    represented_service_ids: tuple[str, ...]
    observational_byproducts: tuple[str, ...]
    physical_cooutput_terms: tuple[TermWitness, ...]
    joint_realization_id: str | None
    interface_width: int
    family_id: str | None
    decoder_id: str | None
    source_parameters: tuple[tuple[int, int], ...]
    target_parameters: tuple[tuple[int, int], ...]


@dataclass(frozen=True, slots=True)
class _SearchState:
    template_ids: tuple[str, ...]
    eligible_selector_ids: tuple[str, ...]
    represented_first_service_ids: tuple[str, ...]
    fixed_service_seen: bool


FAMILY_SUPPLIER_ROLES = frozenset(("decoded_family", "relative_molecule"))
GUARD_ORDER = (
    "source_multiset_complete",
    "execution_order_ready",
    "target_from_designated_g",
    "protected_preserved",
    "anchor_preserved",
    "resource_unique",
    "collision_free",
    "peak_ceiling",
    "r2_ready",
)


def _role_counts(nodes: Sequence[BridgeNode]) -> tuple[tuple[str, int], ...]:
    return tuple(sorted(Counter(
        row.role for row in nodes if row.role != "target_relation"
    ).items()))


def _decoded_side_data_ids(nodes: Sequence[BridgeNode]) -> tuple[str, ...]:
    observations = {
        value for node in nodes for value in node.observational_byproducts
    }
    observations.update(
        stable_digest({
            "schema": "plan28_bridge_causal_side_data_v1",
            "role": node.role,
            "joint_realization_id": node.joint_realization_id,
            "family_id": node.family_id,
            "decoder_id": node.decoder_id,
            "source_parameters": [list(row) for row in node.source_parameters],
            "target_parameters": [list(row) for row in node.target_parameters],
        })
        for node in nodes if node.role in FAMILY_SUPPLIER_ROLES
    )
    return tuple(sorted(observations))


def _guard_results(
    row: BridgePresentation, peak_ceiling: int | None,
) -> tuple[tuple[str, bool], ...]:
    """Return the ordered applicability proof obligations for one frontier."""

    values = {
        "source_multiset_complete": not bool(row.missing_source_counter),
        "execution_order_ready": bool(row.execution_ready),
        "target_from_designated_g": bool(row.target_from_g),
        "protected_preserved": bool(row.protected_preserved),
        "anchor_preserved": bool(row.anchor_preserved),
        "resource_unique": not bool(row.resource_reuse),
        "collision_free": not bool(row.collision_columns),
        "peak_ceiling": (
            peak_ceiling is None or row.peak_weight <= peak_ceiling
        ),
        "r2_ready": bool(row.r2_ready),
    }
    return tuple((name, values[name]) for name in GUARD_ORDER)


def _guard_score(values: Sequence[tuple[str, bool]]) -> tuple[int, int]:
    leading = 0
    for _name, passed in values:
        if not passed:
            break
        leading += 1
    return leading, sum(passed for _name, passed in values)


def _counter_terms(counter: Counter[TermWitness]) -> tuple[TermWitness, ...]:
    return canonical_terms(
        witness for witness, count in counter.items()
        for _ordinal in range(count)
    )


def _reduced_exterior(
    nodes: Sequence[BridgeNode],
) -> tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    required = Counter(witness for node in nodes
                       for witness in node.required_terms)
    produced = Counter(witness for node in nodes
                       for witness in node.produced_terms)
    for witness in tuple(required.keys() & produced.keys()):
        cancelled = min(required[witness], produced[witness])
        required[witness] -= cancelled
        produced[witness] -= cancelled
        if not required[witness]:
            del required[witness]
        if not produced[witness]:
            del produced[witness]
    return _counter_terms(required), _counter_terms(produced)


def _missing(
    source: Sequence[TermWitness], required: Sequence[TermWitness],
) -> tuple[TermWitness, ...]:
    return _counter_terms(Counter(required) - Counter(source))


def _strict_subcounter(
    candidate: tuple[tuple[str, int], ...],
    baseline: tuple[tuple[str, int], ...],
) -> bool:
    left, right = Counter(dict(candidate)), Counter(dict(baseline))
    return bool(right and left != right and not (left - right))


def _subcounter(
    candidate: tuple[tuple[str, int], ...],
    baseline: tuple[tuple[str, int], ...],
) -> bool:
    return not (
        Counter(dict(candidate)) - Counter(dict(baseline))
    )


def _columns_after_exterior(
    source: Sequence[TermWitness], required: Sequence[TermWitness],
    produced: Sequence[TermWitness],
) -> tuple[int, ...]:
    state = Counter(source)
    needed = Counter(required)
    if needed - state:
        return ()
    state.subtract(needed)
    state += Counter(produced)
    columns = Counter(
        witness.column for witness, count in state.items()
        for _ordinal in range(count)
    )
    return tuple(sorted(column for column, count in columns.items()
                        if count > 1))


def _simulate_order(
    source: Sequence[TermWitness], nodes: Sequence[BridgeNode],
) -> tuple[bool, int, tuple[int, ...]]:
    state = Counter(source)
    peak = sum(state.values())
    collisions = set()
    for node in nodes:
        needed = Counter(node.required_terms)
        if needed - state:
            return False, peak, tuple(sorted(collisions))
        state.subtract(needed)
        state += Counter(node.produced_terms)
        peak = max(peak, sum(state.values()))
        by_column = Counter(
            witness.column for witness, count in state.items()
            for _ordinal in range(count)
        )
        collisions.update(column for column, count in by_column.items()
                          if count > 1)
        # The literal replayer rejects a transient collision immediately.
        if collisions:
            return False, peak, tuple(sorted(collisions))
    return True, peak, ()


def _template_key(row: object, role: str) -> tuple[object, ...]:
    required, produced = _terms(row, "required_terms"), _terms(
        row, "produced_terms",
    )
    observations = tuple(sorted(str(value) for value in _field(
        row, "observational_byproducts", (),
    )))
    raw_cooutputs = tuple(_field(row, "physical_cooutput_terms", ()))
    cooutputs = canonical_terms(raw_cooutputs) if raw_cooutputs else ()
    joint = _field(row, "joint_realization_id")
    family_id = _field(row, "family_id")
    decoder_id = _field(row, "decoder_id")
    source_parameters = tuple(tuple(value) for value in _field(
        row, "source_parameters", (),
    ))
    target_parameters = tuple(tuple(value) for value in _field(
        row, "target_parameters", (),
    ))
    return (
        role, witness_counter(required), witness_counter(produced),
        _resource_ids(row), observations, witness_counter(cooutputs), joint,
        int(_field(row, "interface_width", 0) or 0), family_id, decoder_id,
        source_parameters, target_parameters,
    )


def _compile_templates(
    services: Sequence[object], extra_suppliers: Sequence[object],
) -> tuple[_Template, ...]:
    groups: dict[tuple[object, ...], list[object]] = defaultdict(list)
    for row in services:
        groups[_template_key(row, "fixed_service")].append(row)
    for row in extra_suppliers:
        role = str(_field(row, "role", "decoded_family"))
        _require(role in {
            "decoded_family", "relative_molecule", "zero_relation",
            "flexible_closure",
        },
                 "extra bridge supplier has an undeclared role")
        groups[_template_key(row, role)].append(row)
    output = []
    for key, members in sorted(groups.items(), key=lambda item: repr(item[0])):
        role, _required_counter, _produced_counter, resources, observations, \
            _cooutput_counter, joint, width, family_id, decoder_id, \
            source_parameters, target_parameters = key
        exemplar = members[0]
        service_ids = tuple(sorted({
            _identifier(row, "service_id")
            for row in members if valid_id(_field(row, "service_id"))
        }))
        provenance = tuple(sorted({
            str(identifier) for row in members
            for identifier in _field(row, "provenance_ids", ())
            if type(identifier) is str and identifier
        }))
        operation_id = _identifier(
            _operation(exemplar), "operation_id", "relation_id",
        )
        required = _terms(exemplar, "required_terms")
        produced = _terms(exemplar, "produced_terms")
        raw_cooutputs = tuple(_field(
            exemplar, "physical_cooutput_terms", (),
        ))
        cooutputs = canonical_terms(raw_cooutputs) if raw_cooutputs else ()
        template_values = {
            "role": role, "operation_id": operation_id,
            "required": witness_counter(required),
            "produced": witness_counter(produced),
            "resources": resources, "observations": observations,
            "cooutputs": witness_counter(cooutputs),
            "joint": joint, "width": width, "family_id": family_id,
            "decoder_id": decoder_id,
            "source_parameters": source_parameters,
            "target_parameters": target_parameters,
        }
        output.append(_Template(
            stable_digest({
                "schema": "plan28_bridge_template_v1", **template_values,
            }), operation_id, str(role), required, produced,
            tuple(resources), provenance, service_ids, tuple(observations),
            cooutputs, None if joint is None else str(joint), int(width),
            None if family_id is None else str(family_id),
            None if decoder_id is None else str(decoder_id),
            source_parameters, target_parameters,
        ))
    return tuple(sorted(output, key=lambda row: row.template_id))


def _selectors(
    interface_atlas: object, paused_handoff: object | None,
) -> tuple[_Selector, ...]:
    live = _rows(interface_atlas, "selector_lifts", "selectors")
    frozen_by_lift = {
        str(_field(row, "lift_id")): row
        for row in _rows(paused_handoff, "selectors")
    } if paused_handoff is not None else {}
    service_universe = tuple(str(value) for value in _field(
        paused_handoff, "service_ids", (),
    )) if paused_handoff is not None else ()
    result = []
    for row in live:
        lift_id = _identifier(row, "lift_id", "selector_id")
        frozen = frozen_by_lift.get(lift_id)
        selector_id = (
            _identifier(frozen, "selector_id") if frozen is not None
            else lift_id
        )
        service_ids = tuple(sorted(str(value) for value in _field(
            row, "service_ids", (),
        )))
        if not service_ids and frozen is not None and str(_field(
            frozen, "scope",
        )) != "identity":
            service_ids = tuple(
                service_universe[ordinal]
                for ordinal in frozen.member_ordinals(len(service_universe))
            )
        raw_baseline = _field(frozen, "missing_counter", None)
        if raw_baseline is None:
            raw_ids = tuple(str(value) for value in _field(
                row, "missing_companion_ids", (),
            ))
            baseline = tuple(sorted(Counter(raw_ids).items()))
        else:
            baseline = tuple((str(identifier), int(count))
                             for identifier, count in raw_baseline)
        result.append(_Selector(
            selector_id, lift_id, _identifier(row, "demand_id"),
            str(_field(row, "scope")), int(_field(row, "logical_count", 1)),
            service_ids, baseline,
        ))
    return tuple(sorted(result, key=lambda row: row.selector_id))


def _interface_rows(interface_atlas: object) -> tuple[object, ...]:
    rows = _rows(interface_atlas, "interfaces", "demands")
    _require(rows, "bridge compiler has no exact demand interfaces")
    return tuple(sorted(rows, key=lambda row: _identifier(row, "demand_id")))


def _node(template: _Template, ordinal: int,
          represented: Sequence[str] | None = None) -> BridgeNode:
    represented_ids = template.represented_service_ids \
        if represented is None else tuple(sorted(set(represented)))
    return BridgeNode.create(
        operation_id=template.operation_id, role=template.role,
        required_terms=template.required_terms,
        produced_terms=template.produced_terms,
        resource_ids=template.resource_ids,
        provenance_ids=template.provenance_ids,
        represented_service_ids=represented_ids,
        observational_byproducts=template.observational_byproducts,
        physical_cooutput_terms=template.physical_cooutput_terms,
        joint_realization_id=template.joint_realization_id,
        interface_width=template.interface_width,
        execution_ordinal=ordinal,
        family_id=template.family_id, decoder_id=template.decoder_id,
        source_parameters=template.source_parameters,
        target_parameters=template.target_parameters,
    )


def _materialize_supplier_nodes(
    template_ids: Sequence[str], template_by_id: Mapping[str, _Template],
) -> tuple[BridgeNode, ...]:
    """Assign canonical ordinals with the terminal flexible supplier last."""

    ordered = tuple(sorted(
        template_ids,
        key=lambda identifier: (
            template_by_id[identifier].role == "flexible_closure", identifier,
        ),
    ))
    return tuple(
        _node(template_by_id[identifier], ordinal + 1)
        for ordinal, identifier in enumerate(ordered)
    )


def _state_key(
    nodes: Sequence[BridgeNode], source: Sequence[TermWitness],
    target: TermWitness, r2: TermWitness,
) -> tuple[object, ...]:
    required, produced = _reduced_exterior(nodes)
    missing = _missing(source, required)
    resources = tuple(sorted(identifier for node in nodes
                             for identifier in node.resource_ids))
    collisions = _columns_after_exterior(source, required, produced)
    observations = _decoded_side_data_ids(nodes)
    physical = Counter(
        witness for node in nodes for witness in node.physical_cooutput_terms
    )
    exterior_physical = physical & Counter(produced)
    exterior_physical.subtract(Counter((target, r2)))
    # A decoded parameter, relative realization, or physical-cooutput label can
    # change which terminal closure is legal even when the net tensor exterior
    # agrees.  Keep that causal side state in the memo key rather than treating
    # it as derivation-only provenance.
    causal_side_data = tuple(sorted(
        (
            node.role, node.joint_realization_id, node.family_id,
            node.decoder_id, node.source_parameters, node.target_parameters,
            node.observational_byproducts,
        )
        for node in nodes
        if (
            node.joint_realization_id is not None or node.family_id is not None
            or node.decoder_id is not None or node.source_parameters
            or node.target_parameters or node.observational_byproducts
        )
    ))
    # Search is commutative, so there is no preferred prefix order.  The exact
    # multiset of attainable execution/peak profiles is the order-independent
    # current/peak datum needed by later peak and applicability guards.
    execution_profiles = tuple(sorted(Counter(
        _simulate_order(source, ordered) for ordered in permutations(nodes)
    ).items(), key=repr))
    formal_current_weight = len(source) - len(required) + len(produced)
    return (
        witness_counter(required), witness_counter(produced),
        witness_counter(missing), resources, collisions,
        sum(row == target for row in produced),
        sum(row == r2 for row in produced), observations,
        witness_counter(_counter_terms(physical)),
        witness_counter(_counter_terms(+exterior_physical)),
        causal_side_data, formal_current_weight, execution_profiles,
    )


def _semantic_search_key(
    state: _SearchState, nodes: Sequence[BridgeNode],
    source: Sequence[TermWitness], target: TermWitness, r2: TermWitness,
) -> tuple[object, ...]:
    """Key the complete bounded state while forgetting derivation history.

    Supplier depth and grammar-role counts remain semantic because they
    determine which productions are still legal.  The ordered template path
    does not: it is retained separately as a derivation preimage.
    """

    return (
        len(state.template_ids), state.eligible_selector_ids,
        state.represented_first_service_ids, state.fixed_service_seen,
        _role_counts(nodes), _state_key(nodes, source, target, r2),
    )


def _unresolved_witness(
    nodes: Sequence[BridgeNode], source: Sequence[TermWitness],
    target: TermWitness, r2: TermWitness,
    producer_templates: Mapping[str, tuple[str, ...]],
    consumer_templates: Mapping[str, tuple[str, ...]],
) -> tuple[TermWitness, str, tuple[str, ...]] | None:
    required, produced = _reduced_exterior(nodes)
    missing = _missing(source, required)
    candidates = []
    for witness in set(missing):
        identifiers = producer_templates.get(witness.term_sha256, ())
        candidates.append((len(identifiers), witness.term_sha256,
                           "producer", identifiers, witness))
    # A repeated final column is a physical-output problem.  Prefer consuming
    # one exposed output at that column rather than erasing it in a net sum.
    if not missing:
        collision_columns = set(_columns_after_exterior(
            source, required, produced,
        ))
        for witness in set(produced):
            if witness == target or witness == r2:
                continue
            if witness.column in collision_columns:
                identifiers = consumer_templates.get(witness.term_sha256, ())
                candidates.append((len(identifiers), witness.term_sha256,
                                   "consumer", identifiers, witness))
        if not any(row == r2 for row in produced):
            identifiers = producer_templates.get(r2.term_sha256, ())
            candidates.append((len(identifiers), r2.term_sha256,
                               "producer", identifiers, r2))
    if not candidates:
        return None
    _degree, _witness_id, direction, identifiers, witness = min(
        candidates, key=lambda row: row[:4],
    )
    return witness, direction, identifiers


def _target_and_source_guards(
    nodes: Sequence[BridgeNode], *, target: TermWitness,
    protected_id: str, sealed_ids: frozenset[str],
) -> tuple[bool, bool, bool]:
    suppliers = tuple(row for row in nodes if row.role != "target_relation")
    target_untouched = not any(
        witness == target for node in suppliers
        for witness in node.required_terms + node.produced_terms
    )
    external_required, _external_produced = _reduced_exterior(nodes)
    protected = not any(row.term_sha256 == protected_id
                        for row in external_required)
    anchors = not any(row.term_sha256 in sealed_ids
                      for row in external_required)
    return target_untouched, protected, anchors


def _presentations(
    *, interface: object, demand_id: str, selector_ids: Sequence[str],
    nodes: Sequence[BridgeNode], source: Sequence[TermWitness],
    target: TermWitness, r2: TermWitness,
) -> tuple[BridgePresentation, ...]:
    required, produced = _reduced_exterior(nodes)
    missing = _missing(source, required)
    missing_counter = witness_counter(missing)
    resources_expanded = tuple(identifier for node in nodes
                               for identifier in node.resource_ids)
    resources = tuple(sorted(set(resources_expanded)))
    target_ok, protected, anchors = _target_and_source_guards(
        nodes, target=target,
        protected_id=str(_field(interface, "protected_m_witness_id", "")),
        sealed_ids=frozenset(str(value) for value in _field(
            interface, "sealed_anchor_witness_ids", (),
        )),
    )
    target_count = sum(row == target for row in produced)
    target_from_g = target_ok and target_count == 1
    final_collisions = _columns_after_exterior(source, required, produced)
    observations = _decoded_side_data_ids(nodes)
    bag = tuple(sorted(identifier for identifier, count in missing_counter
                       for _ordinal in range(count)))
    width = max((node.interface_width for node in nodes), default=0)
    candidates = []
    for ordered in permutations(nodes):
        flexible_positions = tuple(
            index for index, node in enumerate(ordered)
            if node.role == "flexible_closure"
        )
        if flexible_positions and any(
            node.role != "target_relation"
            for node in ordered[flexible_positions[-1] + 1:]
        ):
            # Absorption is the final supplier production.  The designated G
            # target may consume its result afterwards, but no peer supplier
            # may execute after the flexible closure.
            continue
        ready, peak, transient_collisions = _simulate_order(source, ordered)
        if not ready:
            continue
        collision_columns = tuple(sorted(set(final_collisions)
                                         | set(transient_collisions)))
        source_ready = bool(not missing and target_from_g)
        candidates.append(BridgePresentation.create(
            demand_id=demand_id,
            relation_id=_identifier(interface, "relation_id"),
            selector_ids=tuple(sorted(set(selector_ids))),
            execution_nodes=tuple(nodes),
            execution_order=tuple(row.node_id for row in ordered),
            external_required_terms=required,
            external_produced_terms=produced,
            missing_source_counter=missing_counter,
            collision_columns=collision_columns,
            resource_ids=resources,
            resource_reuse=len(resources_expanded) != len(resources),
            peak_weight=peak,
            target_external_multiplicity=target_count,
            target_from_g=target_from_g,
            protected_preserved=protected, anchor_preserved=anchors,
            r2_ready=any(row == r2 for row in produced),
            execution_ready=True, source_ready=source_ready,
            decoded_side_data_ids=observations,
            unresolved_bag=bag, interface_width=width,
        ))
    if candidates:
        unique = {row.bridge_id: row for row in candidates}
        return tuple(unique[key] for key in sorted(unique))
    # Retain one exact exterior as a measured strict-improvement witness even
    # when no sequential order is presently executable.
    fallback_order = tuple(row.node_id for row in nodes)
    return (BridgePresentation.create(
        demand_id=demand_id,
        relation_id=_identifier(interface, "relation_id"),
        selector_ids=tuple(sorted(set(selector_ids))),
        execution_nodes=tuple(nodes),
        execution_order=fallback_order,
        external_required_terms=required, external_produced_terms=produced,
        missing_source_counter=missing_counter,
        collision_columns=final_collisions, resource_ids=resources,
        resource_reuse=len(resources_expanded) != len(resources),
        peak_weight=len(source), target_external_multiplicity=target_count,
        target_from_g=target_from_g,
        protected_preserved=protected, anchor_preserved=anchors,
        r2_ready=any(row == r2 for row in produced),
        execution_ready=False,
        source_ready=bool(not missing and target_from_g),
        decoded_side_data_ids=observations, unresolved_bag=bag,
        interface_width=width,
    ),)


def _diagnostic_outcome(
    selector: _Selector, diagnostics: Sequence[object],
) -> tuple[str, str, bool, bool, int | None] | None:
    relevant = tuple(row for row in diagnostics if _field(
        row, "demand_id", selector.demand_id,
    ) == selector.demand_id and _field(
        row, "selector_id", selector.selector_id,
    ) in (None, selector.selector_id))
    if any(bool(_field(row, "target_on_exceptional_divisor", False))
           for row in relevant):
        width = max((int(_field(row, "interface_width", 0) or 0)
                     for row in relevant), default=0)
        return (
            "algebraic_deficiency",
            "required boundary lies on a localized decoder's exceptional divisor",
            True, False, width,
        )
    if any(bool(_field(row, "family_wide_cokernel_separator", False))
           for row in relevant):
        width = max((int(_field(row, "interface_width", 0) or 0)
                     for row in relevant), default=0)
        return (
            "algebraic_deficiency",
            "exact cokernel separates the demand from the declared family",
            False, True, width,
        )
    widths = tuple(int(_field(row, "minimum_width", _field(
        row, "interface_width", 0,
    )) or 0) for row in relevant)
    if widths and min(widths) > 4:
        return (
            "interface_width_exit",
            "smallest proved causal interface bag exceeds width four",
            False, False, min(widths),
        )
    return None


def _attempt_flexible_closure(
    nodes: Sequence[BridgeNode], source: Sequence[TermWitness],
    target: TermWitness, r2: TermWitness,
) -> object | None:
    """Try the proved terminal lift only on a fully exposed flexible hole."""

    required, produced = _reduced_exterior(nodes)
    missing = _missing(source, required)
    if not missing or any(not row.flexible for row in missing):
        return None

    # A completion presentation must contain every exterior prerequisite and
    # every source occurrence untouched by those prerequisites.  Non-flexible
    # occurrences are the exact known core; flexible columns are solved by the
    # inherited absorption theorem.  Duplicate columns deliberately reach the
    # closure API's typed support-word rejection rather than being normalized.
    required_counter = Counter(required)
    source_counter = Counter(source)
    untouched = source_counter - (source_counter & required_counter)
    desired = _counter_terms(required_counter + untouched)
    support_columns = tuple(sorted(row.column for row in desired))
    known_core = tuple(row for row in desired if not row.flexible)

    physical = Counter(
        witness for node in nodes
        for witness in node.physical_cooutput_terms
    )
    exterior_physical = physical & Counter(produced)
    exterior_physical.subtract(Counter((target, r2)))
    outstanding = _counter_terms(+exterior_physical)

    from u3_plan28_catalog import dynamic_flexible_closure

    return dynamic_flexible_closure(
        reference_terms=source, support_columns=support_columns,
        known_nonlinear_terms=known_core,
        demanded_terms=missing,
        nonlinear_residual_complete=True,
        outstanding_physical_cooutputs=outstanding,
        execution_ordinal=len(nodes),
    )


def _flexible_closure_signature(
    nodes: Sequence[BridgeNode], source: Sequence[TermWitness],
    target: TermWitness, r2: TermWitness,
) -> tuple[object, ...]:
    """Bind every input on which the deterministic absorption oracle depends."""

    required, produced = _reduced_exterior(nodes)
    missing = _missing(source, required)
    required_counter = Counter(required)
    source_counter = Counter(source)
    untouched = source_counter - (source_counter & required_counter)
    desired = _counter_terms(required_counter + untouched)
    physical = Counter(
        witness for node in nodes for witness in node.physical_cooutput_terms
    )
    exterior_physical = physical & Counter(produced)
    exterior_physical.subtract(Counter((target, r2)))
    return (
        witness_counter(required), witness_counter(produced),
        witness_counter(missing),
        tuple(sorted(row.column for row in desired)),
        witness_counter(row for row in desired if not row.flexible),
        witness_counter(_counter_terms(+exterior_physical)),
    )


def synthesize_demand_bridges(
    handoff: object, interface_atlas: object, *,
    paused_handoff: object | None = None,
    extra_suppliers: Sequence[object] = (),
    family_diagnostics: Sequence[object] = (),
    limits: BridgeSearchLimits | None = None,
    checkpoint_callback: Callable[[
        str, tuple[BridgePresentation, ...], tuple[BridgeOutcome, ...],
    ], None] | None = None,
) -> BridgeAtlas:
    """Search every compact selector through exact reverse incidence.

    The function performs no I/O.  In particular, it cannot accidentally
    turn an indexed teacher lookup into a scan of Plan 27's large databases.
    """

    limits = limits or BridgeSearchLimits()
    _require(checkpoint_callback is None or callable(checkpoint_callback),
             "per-demand checkpoint callback is not callable")
    source = tuple(_field(interface_atlas, "source_terms", _field(
        handoff, "source_terms", (),
    )))
    services = tuple(_field(interface_atlas, "services", _field(
        handoff, "services", (),
    )))
    _require(source and all(type(row) is TermWitness for row in source),
             "bridge compiler lost the literal source multiset")
    _require(services, "bridge compiler lost the inherited service shelf")
    templates = _compile_templates(services, tuple(extra_suppliers))
    template_by_id = {row.template_id: row for row in templates}
    producer_templates: dict[str, list[str]] = defaultdict(list)
    consumer_templates: dict[str, list[str]] = defaultdict(list)
    for row in templates:
        for witness in set(row.produced_terms):
            producer_templates[witness.term_sha256].append(row.template_id)
        for witness in set(row.required_terms):
            consumer_templates[witness.term_sha256].append(row.template_id)
    producer_index = {key: tuple(sorted(set(values)))
                      for key, values in producer_templates.items()}
    consumer_index = {key: tuple(sorted(set(values)))
                      for key, values in consumer_templates.items()}
    selectors = _selectors(interface_atlas, paused_handoff)
    grammar_counts = {role: 0 for role in BRIDGE_NODE_ROLES}
    grammar_counts.update(Counter(row.role for row in templates))
    baseline_witness_ids = {
        identifier for selector in selectors
        for identifier, _count in selector.baseline_missing
    }
    initial_port_hit_counter = Counter(
        row.role for row in templates
        if any(witness.term_sha256 in baseline_witness_ids
               for witness in row.produced_terms)
    )
    initial_port_hits = tuple(sorted(
        (role, initial_port_hit_counter[role]) for role in SUPPLIER_ROLES
    ))
    interfaces = {
        _identifier(row, "demand_id"): row
        for row in _interface_rows(interface_atlas)
    }
    grammar_counts["target_relation"] = len(interfaces)
    _require(set(row.demand_id for row in selectors) == set(interfaces),
             "selector/demand incidence is incomplete")

    retained_bridges: dict[str, BridgePresentation] = {}
    outcomes = []
    closest_frontiers = []
    transition_roles: Counter[str] = Counter()
    flexible_attempt_counts: Counter[str] = Counter()
    flexible_eligible_states = 0
    flexible_admitted_template_ids: set[str] = set()
    # Aggregate online so the serialized ledger has an enforceable hard cap;
    # a novel (cap+1)-st attempt is an explicit resource exit, never an
    # exception during manifest construction or a silently dropped witness.
    flexible_attempt_rows: dict[str, FlexibleClosureAttempt] = {}
    selectors_by_demand = {
        demand_id: tuple(row for row in selectors
                         if row.demand_id == demand_id)
        for demand_id in sorted(interfaces)
    }
    for demand_id, demand_selectors in selectors_by_demand.items():
        started = time.monotonic()
        interface = interfaces[demand_id]
        relation = _field(interface, "relation", _field(
            interface, "primary_relation",
        ))
        _require(relation is not None,
                 "live demand interface lost its target relation")
        target = _field(interface, "target_witness")
        r2 = _field(interface, "r2_witness")
        _require(type(target) is TermWitness and type(r2) is TermWitness,
                 "demand lost literal target or R2")
        g = BridgeNode.create(
            operation_id=_identifier(relation, "relation_id", "operation_id"),
            role="target_relation", required_terms=_terms(
                relation, "required_terms",
            ), produced_terms=_terms(relation, "produced_terms"),
            provenance_ids=(_identifier(
                relation, "relation_id", "operation_id",
            ),), physical_cooutput_terms=tuple(_field(
            interface, "cooutputs", (),
            )), execution_ordinal=0,
        )
        selector_by_id = {row.selector_id: row for row in demand_selectors}
        all_selector_ids = tuple(sorted(selector_by_id))
        initial = _SearchState((), all_selector_ids, (), False)
        initial_nodes = (g,)
        initial_key = _semantic_search_key(
            initial, initial_nodes, source, target, r2,
        )
        queue: deque[tuple[object, ...]] = deque((initial_key,))
        # A semantic state is expanded once.  Its exact derivation paths are
        # retained separately and materialized only when the state is scored
        # or accepted.  Because depth is part of the key, breadth-first
        # traversal discovers every parent preimage before its child is
        # popped.
        state_preimages: dict[
            tuple[object, ...], list[_SearchState]
        ] = {initial_key: [initial]}
        state_path_keys: dict[
            tuple[object, ...], set[tuple[str, ...]]
        ] = {initial_key: {initial.template_ids}}
        generated = merged = rejected = 0
        rejection_counts: Counter[str] = Counter()
        stop_reason: str | None = None
        resource_exits: set[str] = set()
        queued_at_stop = 0
        solution_depth: int | None = None
        exact_rows = {row.selector_id: {} for row in demand_selectors}
        strict_rows = {row.selector_id: {} for row in demand_selectors}
        admitted_rows: dict[str, BridgePresentation] = {}
        improved_members = {row.selector_id: set()
                            for row in demand_selectors}
        best_missing = {row.selector_id: row.baseline_missing
                        for row in demand_selectors}
        best_missing_size = {
            row.selector_id: sum(count for _identifier_, count
                                 in row.baseline_missing)
            for row in demand_selectors
        }
        closest_rows: dict[str, BridgePresentation | None] = {
            row.selector_id: None for row in demand_selectors
        }
        closest_guards: dict[str, tuple[tuple[str, bool], ...]] = {
            row.selector_id: () for row in demand_selectors
        }
        closest_unresolved: dict[
            str, tuple[TermWitness, str, tuple[str, ...]] | None
        ] = {row.selector_id: None for row in demand_selectors}
        closest_ties = {row.selector_id: 0 for row in demand_selectors}
        grammar_boundary = False
        retention_exhausted = False
        maximum_candidate_count = 0
        maximum_preimage_count = 1
        maximum_flexible_attempt_entries = len(flexible_attempt_rows)

        def reject(gate: str, count: int = 1) -> None:
            nonlocal rejected
            rejected += count
            rejection_counts[gate] += count

        def admit_many(rows: Sequence[BridgePresentation]) -> bool:
            nonlocal retention_exhausted, stop_reason
            additions = {
                row.bridge_id: row for row in rows
                if row.bridge_id not in admitted_rows
            }
            if not additions:
                return True
            if (len(admitted_rows) + len(additions)
                    > limits.max_retained_presentations_per_demand):
                retention_exhausted = True
                stop_reason = "retained_presentation_limit"
                resource_exits.add(stop_reason)
                return False
            admitted_rows.update(additions)
            return True

        def admit(row: BridgePresentation) -> bool:
            return admit_many((row,))

        while queue:
            if time.monotonic() - started >= limits.seconds_per_selector:
                stop_reason = "wall_time_limit"
                resource_exits.add(stop_reason)
                queued_at_stop = len(queue)
                break
            rss_bytes = _rss_bytes()
            if rss_bytes >= limits.hard_rss_bytes:
                stop_reason = "hard_rss_limit"
                resource_exits.add(stop_reason)
                queued_at_stop = len(queue)
                break
            if rss_bytes >= limits.soft_rss_bytes:
                stop_reason = "soft_rss_limit"
                resource_exits.add(stop_reason)
                queued_at_stop = len(queue)
                break
            semantic_key = queue.popleft()
            preimages = tuple(state_preimages[semantic_key])
            state = preimages[0]
            nodes = (g,) + _materialize_supplier_nodes(
                state.template_ids, template_by_id,
            )
            generated += 1
            raw_peak_ceiling = _field(interface, "peak_ceiling")
            peak_ceiling = (
                None if raw_peak_ceiling is None else int(raw_peak_ceiling)
            )
            unresolved = _unresolved_witness(
                nodes, source, target, r2, producer_index, consumer_index,
            )
            if not any(row.role == "flexible_closure" for row in nodes):
                signatures = {
                    _flexible_closure_signature(
                        (g,) + _materialize_supplier_nodes(
                            path.template_ids, template_by_id,
                        ),
                        source, target, r2,
                    )
                    for path in preimages
                }
                _require(
                    len(signatures) == 1,
                    "memoized preimages disagree on flexible-closure inputs",
                )
                flexible_attempt = _attempt_flexible_closure(
                    nodes, source, target, r2,
                )
                if flexible_attempt is not None:
                    _require(type(flexible_attempt) is FlexibleClosureAttempt,
                             "flexible closure returned an untyped attempt")
                    attempt_key = flexible_attempt.aggregation_key()
                    previous_attempt = flexible_attempt_rows.get(attempt_key)
                    if (previous_attempt is None
                            and len(flexible_attempt_rows)
                            >= limits.max_flexible_attempt_entries):
                        retention_exhausted = True
                        stop_reason = "flexible_attempt_limit"
                        resource_exits.add(stop_reason)
                        maximum_flexible_attempt_entries = max(
                            maximum_flexible_attempt_entries,
                            len(flexible_attempt_rows) + 1,
                        )
                    else:
                        flexible_eligible_states += flexible_attempt.multiplicity
                        flexible_attempt_counts[str(_field(
                            flexible_attempt, "reason",
                        ))] += flexible_attempt.multiplicity
                        if previous_attempt is None:
                            flexible_attempt_rows[attempt_key] = flexible_attempt
                        else:
                            flexible_attempt_rows[attempt_key] = (
                                previous_attempt.with_multiplicity(
                                    previous_attempt.multiplicity
                                    + flexible_attempt.multiplicity
                                )
                            )
                        maximum_flexible_attempt_entries = max(
                            maximum_flexible_attempt_entries,
                            len(flexible_attempt_rows),
                        )
                    flexible_node = _field(flexible_attempt, "node")
                    if (not retention_exhausted
                            and type(flexible_node) is BridgeNode):
                        compiled = _compile_templates((), (flexible_node,))
                        _require(len(compiled) == 1,
                                 "dynamic flexible closure did not compile")
                        template = compiled[0]
                        if template.template_id not in template_by_id:
                            template_by_id[template.template_id] = template
                            flexible_admitted_template_ids.add(
                                template.template_id,
                            )
                            grammar_counts["flexible_closure"] += 1
                            for witness in set(template.produced_terms):
                                producer_index[witness.term_sha256] = tuple(
                                    sorted(set(producer_index.get(
                                        witness.term_sha256, (),
                                    )) | {template.template_id})
                                )
                            for witness in set(template.required_terms):
                                consumer_index[witness.term_sha256] = tuple(
                                    sorted(set(consumer_index.get(
                                        witness.term_sha256, (),
                                    )) | {template.template_id})
                                )
                        # Re-select after extending the exact reverse-incidence
                        # index so the frontier records the real candidate set.
                        unresolved = _unresolved_witness(
                            nodes, source, target, r2,
                            producer_index, consumer_index,
                        )

            # Materialize every derivation preimage before scoring.  If this
            # complete semantic state has more than one executable/fallback
            # DAG, expose the entire equality class to the filtered parser; a
            # deterministic closest-row counter is not an ambiguity witness.
            path_presentations = tuple(
                (
                    path,
                    _presentations(
                        interface=interface, demand_id=demand_id,
                        selector_ids=path.eligible_selector_ids,
                        nodes=(g,) + _materialize_supplier_nodes(
                            path.template_ids, template_by_id,
                        ),
                        source=source, target=target, r2=r2,
                    ),
                )
                for path in preimages
            )
            # Export one deterministic executable representative per distinct
            # compositional derivation.  Permutations of the same node class
            # are replay alternatives, not additional §10.3 algebraic
            # preimages; exporting all of them would spend the finite artifact
            # budget on factorial order aliases before reaching useful states.
            ambiguity_preimages = tuple(sorted({
                row.bridge_id: row for _path, presentations in path_presentations
                for row in (min(
                    presentations,
                    key=lambda value: (
                        not value.execution_ready, value.peak_weight,
                        value.execution_order, value.bridge_id,
                    ),
                ),)
            }.values(), key=lambda row: row.bridge_id)) if len(preimages) > 1 else ()
            if ambiguity_preimages and not admit_many(ambiguity_preimages):
                queued_at_stop = len(queue)
                queue.clear()
                break

            # Score every retained derivation preimage.  Only semantic states
            # are expanded once; no exact DAG is silently replaced by a
            # preferred representative.
            for path, presentations in path_presentations:
                row_missing = presentations[0].missing_source_counter
                row_missing_size = sum(
                    count for _identifier_, count in row_missing
                )
                for selector_id in path.eligible_selector_ids:
                    selector = selector_by_id[selector_id]
                    within_baseline = _subcounter(
                        row_missing, selector.baseline_missing,
                    )
                    if within_baseline:
                        if row_missing_size < best_missing_size[selector_id]:
                            best_missing[selector_id] = row_missing
                            best_missing_size[selector_id] = row_missing_size
                            closest_rows[selector_id] = None
                            closest_guards[selector_id] = ()
                            closest_ties[selector_id] = 0
                        if row_missing_size == best_missing_size[selector_id]:
                            closest_ties[selector_id] += len(presentations)
                            for row in presentations:
                                guards = _guard_results(row, peak_ceiling)
                                current = closest_rows[selector_id]
                                if (
                                    current is None
                                    or _guard_score(guards)
                                    > _guard_score(closest_guards[selector_id])
                                    or (
                                        _guard_score(guards)
                                        == _guard_score(
                                            closest_guards[selector_id]
                                        )
                                        and row.bridge_id < current.bridge_id
                                    )
                                ):
                                    closest_rows[selector_id] = row
                                    closest_guards[selector_id] = guards
                                    closest_unresolved[selector_id] = unresolved
                    strict_boundary = _strict_subcounter(
                        row_missing, selector.baseline_missing,
                    )
                    admitted_strict = False
                    for row in presentations:
                        guards = dict(_guard_results(row, peak_ceiling))
                        guarded = all(guards[name] for name in (
                            "target_from_designated_g",
                            "protected_preserved", "anchor_preserved",
                            "resource_unique", "collision_free",
                            "peak_ceiling",
                        ))
                        if strict_boundary and guarded and admit(row):
                            strict_rows[selector_id][row.bridge_id] = row
                            admitted_strict = True
                        if (all(guards.values()) and row.applicable
                                and admit(row)):
                            exact_rows[selector_id][row.bridge_id] = row
                    if admitted_strict:
                        if selector.scope == "identity":
                            improved_members[selector_id].add("identity")
                        elif path.fixed_service_seen:
                            improved_members[selector_id].update(
                                set(path.represented_first_service_ids)
                                & set(selector.member_service_ids)
                            )
                        else:
                            improved_members[selector_id].update(
                                selector.member_service_ids
                            )
            if retention_exhausted:
                queued_at_stop = len(queue)
                queue.clear()
                break
            if all(exact_rows[row.selector_id] for row in demand_selectors):
                # Drain every already scheduled path at the same minimum
                # supplier depth.  This retains alternative exact DAGs for
                # chart ambiguity without widening beyond the first answer.
                solution_depth = (
                    len(state.template_ids) if solution_depth is None
                    else min(solution_depth, len(state.template_ids))
                )
            if (solution_depth is not None
                    and len(state.template_ids) >= solution_depth):
                continue
            if len(state.template_ids) >= limits.max_bridge_nodes:
                reject("bridge_node_limit")
                stop_reason = stop_reason or "supplier_node_limit"
                resource_exits.add("supplier_node_limit")
                continue
            if unresolved is None:
                reject("closed_without_endpoint_readiness")
                continue
            _unresolved_term, _direction, candidate_ids = unresolved
            candidates = tuple(candidate_ids)
            maximum_candidate_count = max(
                maximum_candidate_count, len(candidates),
            )
            if not candidates:
                grammar_boundary = True
                reject("no_supplier_for_exact_port")
                continue
            if len(candidates) > limits.max_candidates_per_transition:
                stop_reason = "candidate_transition_limit"
                resource_exits.add(stop_reason)
                reject("candidate_transition_limit", (
                    len(candidates) - limits.max_candidates_per_transition
                ))
                candidates = candidates[:limits.max_candidates_per_transition]
            current_roles = Counter(
                row.role for row in nodes if row.role != "target_relation"
            )
            for template_id in candidates:
                template = template_by_id[template_id]
                transition_roles[template.role] += 1
                if (template.role in FAMILY_SUPPLIER_ROLES
                        and sum(current_roles[role]
                                for role in FAMILY_SUPPLIER_ROLES)):
                    reject("second_decoded_or_relative_family")
                    continue
                if (template.role == "zero_relation"
                        and current_roles["zero_relation"]):
                    reject("second_zero_relation")
                    continue
                if current_roles["flexible_closure"]:
                    reject("production_after_flexible_closure")
                    continue
                if any(witness == target for witness in (
                    template.required_terms + template.produced_terms
                )):
                    reject("target_provenance_touch")
                    continue
                used_resources = {
                    identifier for node in nodes
                    for identifier in node.resource_ids
                }
                if used_resources & set(template.resource_ids):
                    reject("resource_reuse")
                    continue
                next_selector_ids = state.eligible_selector_ids
                represented = state.represented_first_service_ids
                fixed_seen = state.fixed_service_seen
                if template.role == "fixed_service" and not fixed_seen:
                    eligible = []
                    for selector_id in state.eligible_selector_ids:
                        selector = selector_by_id[selector_id]
                        if selector.scope == "identity":
                            # Identity has an empty inherited first-service
                            # population.  It may use a fixed service only
                            # after a genuine extra node has opened the route.
                            if state.template_ids:
                                eligible.append(selector_id)
                        elif (set(template.represented_service_ids)
                              & set(selector.member_service_ids)):
                            eligible.append(selector_id)
                    next_selector_ids = tuple(eligible)
                    if not next_selector_ids:
                        reject("selector_first_service_ineligible")
                        continue
                    represented = template.represented_service_ids
                    fixed_seen = True
                child_rows = []
                for path in preimages:
                    child_rows.append(_SearchState(
                        tuple(sorted((*path.template_ids, template_id))),
                        next_selector_ids, represented, fixed_seen,
                    ))
                representative = child_rows[0]
                child_nodes = (g,) + _materialize_supplier_nodes(
                    representative.template_ids, template_by_id,
                )
                child_key = _semantic_search_key(
                    representative, child_nodes, source, target, r2,
                )
                if child_key not in state_preimages:
                    if len(state_preimages) >= limits.max_live_states:
                        stop_reason = "semantic_state_limit"
                        resource_exits.add(stop_reason)
                        queued_at_stop = len(queue)
                        queue.clear()
                        break
                    state_preimages[child_key] = []
                    state_path_keys[child_key] = set()
                    queue.append(child_key)
                target_rows = state_preimages[child_key]
                target_keys = state_path_keys[child_key]
                for child in child_rows:
                    if child.template_ids in target_keys:
                        reject("duplicate_derivation_path")
                        continue
                    if len(target_rows) >= (
                        limits.max_retained_presentations_per_demand
                    ):
                        retention_exhausted = True
                        stop_reason = "preimage_capacity_limit"
                        resource_exits.add(stop_reason)
                        queued_at_stop = len(queue)
                        queue.clear()
                        break
                    if target_rows:
                        merged += 1
                    target_rows.append(child)
                    target_keys.add(child.template_ids)
                    maximum_preimage_count = max(
                        maximum_preimage_count, len(target_rows),
                    )
                if retention_exhausted:
                    break
            if retention_exhausted:
                break

        elapsed = int((time.monotonic() - started) * 1000)
        scheduled = len(state_preimages)
        queued = queued_at_stop if queued_at_stop else len(queue)
        rejection_vector = tuple(sorted(rejection_counts.items()))
        resource_priority = (
            "hard_rss_limit", "soft_rss_limit", "wall_time_limit",
            "semantic_state_limit", "candidate_transition_limit",
            "flexible_attempt_limit",
            "preimage_capacity_limit", "retained_presentation_limit",
            "supplier_node_limit",
        )
        resource_exit = next(
            (kind for kind in resource_priority if kind in resource_exits),
            None,
        )

        def exit_evidence(
            kind: str,
        ) -> tuple[str | None, int | None, int | None]:
            if kind == "supplier_node_limit":
                return "supplier_nodes", limits.max_bridge_nodes, max(
                    limits.max_bridge_nodes,
                    max((len(row.template_ids)
                         for values in state_preimages.values()
                         for row in values), default=0),
                )
            if kind == "semantic_state_limit":
                return (
                    "scheduled_semantic_states", limits.max_live_states,
                    max(limits.max_live_states, scheduled),
                )
            if kind == "wall_time_limit":
                limit = int(limits.seconds_per_selector * 1_000)
                return "elapsed_milliseconds", limit, max(limit, elapsed)
            if kind == "soft_rss_limit":
                observed = _rss_bytes()
                return (
                    "peak_rss_bytes", limits.soft_rss_bytes,
                    max(limits.soft_rss_bytes, observed),
                )
            if kind == "hard_rss_limit":
                observed = _rss_bytes()
                return (
                    "peak_rss_bytes", limits.hard_rss_bytes,
                    max(limits.hard_rss_bytes, observed),
                )
            if kind == "candidate_transition_limit":
                return (
                    "candidate_count", limits.max_candidates_per_transition,
                    max(limits.max_candidates_per_transition,
                        maximum_candidate_count),
                )
            if kind == "retained_presentation_limit":
                return (
                    "retained_presentations",
                    limits.max_retained_presentations_per_demand,
                    max(limits.max_retained_presentations_per_demand,
                        len(admitted_rows)),
                )
            if kind == "preimage_capacity_limit":
                return (
                    "preimage_count",
                    limits.max_retained_presentations_per_demand,
                    max(limits.max_retained_presentations_per_demand,
                        maximum_preimage_count),
                )
            if kind == "flexible_attempt_limit":
                return (
                    "flexible_attempt_entries",
                    limits.max_flexible_attempt_entries,
                    max(limits.max_flexible_attempt_entries,
                        maximum_flexible_attempt_entries),
                )
            return None, None, None

        demand_outcomes = []
        for selector in demand_selectors:
            selector_id = selector.selector_id
            exact_values = tuple(sorted(
                exact_rows[selector_id].values(),
                key=lambda row: row.bridge_id,
            ))
            strict_values = tuple(sorted(
                strict_rows[selector_id].values(),
                key=lambda row: row.bridge_id,
            ))
            diagnostic = _diagnostic_outcome(selector, family_diagnostics)
            exceptional = separator = False
            width: int | None = None
            unresolved = closest_unresolved[selector_id]
            grammar_hole_candidate = bool(
                resource_exit is None and unresolved is not None
                and not unresolved[2]
            )
            if retention_exhausted:
                disposition = "budget_exhausted"
                reason = resource_exit or "retained_presentation_limit"
                search_exit_kind = resource_exit or "retained_presentation_limit"
            elif exact_values:
                disposition = "exact_bridge"
                reason = "literal source-ready bridge with exact R2 boundary"
                search_exit_kind = "scientific_disposition"
            elif strict_values:
                disposition = "strict_improvement"
                reason = (
                    "bridge strictly reduces the original missing multiset"
                )
                search_exit_kind = "scientific_disposition"
            elif diagnostic is not None:
                disposition, reason, exceptional, separator, width = diagnostic
                search_exit_kind = "scientific_disposition"
            elif resource_exit is not None:
                disposition = "budget_exhausted"
                reason = resource_exit
                search_exit_kind = resource_exit
            elif grammar_hole_candidate:
                disposition = "grammar_hole"
                reason = (
                    "declared_bridge_grammar_has_no_supplier_for_exact_port"
                )
                search_exit_kind = "grammar_hole"
            else:
                disposition = "algebraic_deficiency"
                reason = (
                    "declared_finite_bridge_grammar_exhausted_without_an_"
                    "applicable_route"
                )
                search_exit_kind = "finite_exhaustion"
            local_grammar_hole = search_exit_kind == "grammar_hole"
            represented_ids = tuple(sorted(
                identifier for identifier in improved_members[selector_id]
                if valid_id(identifier)
            ))
            full_stratum = bool(
                not retention_exhausted and strict_values and (
                    selector.scope == "identity"
                    or set(represented_ids) == set(
                        selector.member_service_ids
                    )
                )
            )
            represented_count = (
                1 if selector.scope == "identity" and strict_values
                else len(represented_ids)
            )
            selected_rows = (
                tuple(sorted(
                    {row.bridge_id: row for row in (
                        *exact_values, *strict_values,
                    )}.values(), key=lambda row: row.bridge_id,
                )) if retention_exhausted else
                exact_values or (
                    strict_values if full_stratum else strict_values[:1]
                )
            )
            for row in selected_rows:
                retained_bridges[row.bridge_id] = row
            closest = closest_rows[selector_id]
            _require(closest is not None,
                     "selector search did not retain its literal baseline")
            guards = closest_guards[selector_id]
            _require(tuple(name for name, _passed in guards) == GUARD_ORDER,
                     "closest frontier lost its ordered applicability guards")
            first_failed = next(
                (name for name, passed in guards if not passed),
                "all_guards_pass",
            )
            exit_metric, exit_limit, exit_observed = exit_evidence(
                search_exit_kind,
            )
            frontier = ClosestFrontierRecord.create(
                selector_id=selector.selector_id,
                demand_id=selector.demand_id, presentation=closest,
                baseline_missing_counter=selector.baseline_missing,
                best_missing_counter=best_missing[selector_id],
                baseline_relation=(
                    "equal" if best_missing[selector_id]
                    == selector.baseline_missing else "strict_subcounter"
                ),
                guard_vector=guards, first_failed_gate=first_failed,
                unresolved_witness=(None if unresolved is None
                                    else unresolved[0]),
                unresolved_direction=(None if unresolved is None
                                      else unresolved[1]),
                unresolved_candidate_count=(0 if unresolved is None
                                             else len(unresolved[2])),
                deterministic_tie_count=closest_ties[selector_id],
                grammar_boundary=local_grammar_hole,
                search_exit_kind=search_exit_kind,
                exit_metric=exit_metric, exit_limit=exit_limit,
                exit_observed=exit_observed,
                states_generated=generated, states_merged=merged,
                states_rejected=rejected, states_scheduled=scheduled,
                states_queued=queued, rejection_counts=rejection_vector,
            )
            closest_frontiers.append(frontier)
            outcome = BridgeOutcome.create(
                selector_id=selector.selector_id, lift_id=selector.lift_id,
                demand_id=selector.demand_id, disposition=disposition,
                reason=reason,
                bridge_ids=tuple(row.bridge_id for row in selected_rows),
                closest_frontier_id=frontier.frontier_id,
                best_missing_counter=best_missing[selector_id],
                represented_service_count=represented_count,
                represented_service_ids_sha256=stable_digest(represented_ids),
                strictly_improves_entire_stratum=full_stratum,
                target_on_exceptional_divisor=exceptional,
                family_wide_cokernel_separator=separator,
                finite_incidence_separator=local_grammar_hole,
                interface_width=width,
                states_generated=generated, states_merged=merged,
                states_rejected=rejected,
                states_scheduled=scheduled, states_queued=queued,
                rejection_counts=rejection_vector,
                retained_presentation_count=len(admitted_rows),
                retention_exhausted=bool(
                    search_exit_kind in {
                        "retained_presentation_limit",
                        "preimage_capacity_limit",
                        "flexible_attempt_limit",
                    }
                ),
                elapsed_milliseconds=elapsed,
                peak_rss_bytes=_rss_bytes(),
            )
            outcomes.append(outcome)
            demand_outcomes.append(outcome)
        for row in admitted_rows.values():
            retained_bridges[row.bridge_id] = row
        if checkpoint_callback is not None:
            checkpoint_callback(
                demand_id,
                tuple(sorted(admitted_rows.values(),
                             key=lambda row: row.bridge_id)),
                tuple(sorted(demand_outcomes,
                             key=lambda row: row.selector_id)),
            )

    handoff_id = _identifier(
        paused_handoff if paused_handoff is not None else handoff,
        "handoff_id",
    )
    return BridgeAtlas.create(
        handoff_id=handoff_id,
        bridges=tuple(sorted(retained_bridges.values(),
                             key=lambda row: row.bridge_id)),
        outcomes=tuple(sorted(outcomes, key=lambda row: row.selector_id)),
        closest_frontiers=tuple(sorted(
            closest_frontiers, key=lambda row: row.selector_id,
        )),
        grammar_manifest=BridgeGrammarManifest.create(
            role_counts=grammar_counts,
            maximum_supplier_nodes=limits.max_bridge_nodes,
            maximum_causal_family_nodes=1,
            maximum_zero_relation_nodes=1,
            maximum_flexible_closure_nodes=1,
            flexible_closure_last=True,
            flexible_eligible_states=flexible_eligible_states,
            flexible_attempt_counts=flexible_attempt_counts,
            flexible_nodes_admitted=len(flexible_admitted_template_ids),
            flexible_closure_attempts=aggregate_flexible_closure_attempts(
                flexible_attempt_rows.values(),
            ),
            initial_port_hit_counts=initial_port_hits,
            transition_role_counts=tuple(sorted(
                (role, transition_roles[role]) for role in SUPPLIER_ROLES
            )),
        ),
        selector_count=len(selectors), state_limit=limits.max_live_states,
        retained_presentation_limit_per_demand=(
            limits.max_retained_presentations_per_demand
        ),
        complete=True,
    )


compile_bridge_atlas = synthesize_demand_bridges


__all__ = [
    "BridgeSearchLimits", "Plan28BridgeError", "compile_bridge_atlas",
    "synthesize_demand_bridges",
]
