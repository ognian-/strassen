#!/usr/bin/env python3
"""Small exact records for Plan 28's bounded bridge and filtered chart.

The records deliberately keep literal ``TermWitness`` values.  Counters and
digests are indices; neither is accepted as a replacement for an operation
side, a physical cooutput, or a derivation preimage.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from fractions import Fraction
from typing import Iterable, Sequence

from plan17_records import TermWitness, term_sum
from plan28_flexible_records import (
    FlexibleClosureAttempt, aggregate_flexible_closure_attempts,
    flexible_attempt_reason_counts, verify_flexible_closure_attempt,
)
from plan28_fixture_data import MAX_BRIDGE_NODES, MAX_LIVE_STATES
from u3_branch import stable_digest


BRIDGE_DISPOSITIONS = (
    "exact_bridge",
    "strict_improvement",
    "grammar_hole",
    "algebraic_deficiency",
    "interface_width_exit",
    "budget_exhausted",
)

BRIDGE_NODE_ROLES = (
    "target_relation", "fixed_service", "decoded_family",
    "relative_molecule", "zero_relation", "flexible_closure",
)

SUPPLIER_ROLES = tuple(
    role for role in BRIDGE_NODE_ROLES if role != "target_relation"
)

FRONTIER_GUARD_ORDER = (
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

FRONTIER_RELATIONS = ("equal", "strict_subcounter")

SEARCH_EXIT_KINDS = (
    "scientific_disposition",
    "grammar_hole",
    "finite_exhaustion",
    "supplier_node_limit",
    "semantic_state_limit",
    "wall_time_limit",
    "soft_rss_limit",
    "hard_rss_limit",
    "candidate_transition_limit",
    "retained_presentation_limit",
    "preimage_capacity_limit",
    "flexible_attempt_limit",
    "interface_width_limit",
    "symbolic_expansion_limit",
)

RESOURCE_EXIT_KINDS = frozenset({
    "supplier_node_limit", "semantic_state_limit", "wall_time_limit",
    "soft_rss_limit", "hard_rss_limit", "candidate_transition_limit",
    "retained_presentation_limit", "preimage_capacity_limit",
    "flexible_attempt_limit",
    "interface_width_limit", "symbolic_expansion_limit",
})


class Plan28BridgeRecordError(ValueError):
    """A bounded bridge, search state, or chart row is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan28BridgeRecordError(message)


def valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def canonical_terms(values: Iterable[TermWitness]) -> tuple[TermWitness, ...]:
    rows = tuple(values)
    _require(all(type(row) is TermWitness for row in rows),
             "literal bridge side lost a TermWitness")
    return tuple(sorted(rows, key=lambda row: (row.term_key, row.term_sha256)))


def witness_counter(
    values: Iterable[TermWitness],
) -> tuple[tuple[str, int], ...]:
    rows = tuple(values)
    _require(all(type(row) is TermWitness for row in rows),
             "bridge counter contains a non-witness")
    return tuple(sorted(Counter(row.term_sha256 for row in rows).items()))


def _counter_ok(values: tuple[tuple[str, int], ...]) -> bool:
    return (
        values == tuple(sorted(values))
        and len({identifier for identifier, _count in values}) == len(values)
        and all(valid_id(identifier) and type(count) is int and count > 0
                for identifier, count in values)
    )


def _rational_point_ok(values: tuple[tuple[int, int], ...]) -> bool:
    return all(
        type(numerator) is int and type(denominator) is int
        and denominator > 0
        and Fraction(numerator, denominator).numerator == numerator
        and Fraction(numerator, denominator).denominator == denominator
        for numerator, denominator in values
    )


@dataclass(frozen=True, slots=True)
class BridgeNode:
    """One executable node; useful internal names are not physical outputs."""

    node_id: str
    operation_id: str
    execution_ordinal: int
    role: str
    required_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    produced_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    resource_ids: tuple[str, ...]
    provenance_ids: tuple[str, ...]
    represented_service_ids: tuple[str, ...]
    observational_byproducts: tuple[str, ...]
    physical_cooutput_terms: tuple[TermWitness, ...] = field(
        compare=False, repr=False,
    )
    joint_realization_id: str | None = None
    interface_width: int = 0
    family_id: str | None = None
    decoder_id: str | None = None
    source_parameters: tuple[tuple[int, int], ...] = ()
    target_parameters: tuple[tuple[int, int], ...] = ()

    @classmethod
    def create(
        cls, *, operation_id: str, role: str,
        required_terms: Sequence[TermWitness],
        produced_terms: Sequence[TermWitness],
        resource_ids: Sequence[str] = (), provenance_ids: Sequence[str] = (),
        represented_service_ids: Sequence[str] = (),
        observational_byproducts: Sequence[str] = (),
        physical_cooutput_terms: Sequence[TermWitness] = (),
        joint_realization_id: str | None = None,
        interface_width: int = 0,
        execution_ordinal: int = 0,
        family_id: str | None = None,
        decoder_id: str | None = None,
        source_parameters: Sequence[tuple[int, int]] = (),
        target_parameters: Sequence[tuple[int, int]] = (),
    ) -> "BridgeNode":
        required = canonical_terms(required_terms)
        produced = canonical_terms(produced_terms)
        resources = tuple(sorted(set(resource_ids)))
        provenance = tuple(sorted(set(provenance_ids)))
        represented = tuple(sorted(set(represented_service_ids)))
        observations = tuple(sorted(set(observational_byproducts)))
        cooutputs = canonical_terms(physical_cooutput_terms)
        source_point = tuple(tuple(value) for value in source_parameters)
        target_point = tuple(tuple(value) for value in target_parameters)
        values = {
            "operation_id": operation_id, "role": role,
            "required_counter": [list(row) for row in witness_counter(required)],
            "produced_counter": [list(row) for row in witness_counter(produced)],
            "resource_ids": list(resources),
            "provenance_ids": list(provenance),
            "represented_service_ids": list(represented),
            "observational_byproducts": list(observations),
            "physical_cooutput_counter": [
                list(row) for row in witness_counter(cooutputs)
            ],
            "joint_realization_id": joint_realization_id,
            "interface_width": interface_width,
            "execution_ordinal": execution_ordinal,
            "family_id": family_id,
            "decoder_id": decoder_id,
            "source_parameters": [list(value) for value in source_point],
            "target_parameters": [list(value) for value in target_point],
        }
        return cls(
            stable_digest({"schema": "plan28_bridge_node_v2", **values}),
            operation_id, execution_ordinal, role, required, produced,
            resources, provenance,
            represented, observations, cooutputs, joint_realization_id,
            interface_width, family_id, decoder_id, source_point, target_point,
        )

    def __post_init__(self) -> None:
        _require(
            valid_id(self.node_id) and valid_id(self.operation_id)
            and type(self.execution_ordinal) is int
            and self.execution_ordinal >= 0
            and self.role in BRIDGE_NODE_ROLES
            and self.required_terms == canonical_terms(self.required_terms)
            and self.produced_terms == canonical_terms(self.produced_terms)
            and bool(self.required_terms) and bool(self.produced_terms)
            and term_sum(self.required_terms) == term_sum(self.produced_terms)
            and self.resource_ids == tuple(sorted(set(self.resource_ids)))
            and self.provenance_ids == tuple(sorted(set(self.provenance_ids)))
            and self.represented_service_ids
            == tuple(sorted(set(self.represented_service_ids)))
            and self.observational_byproducts
            == tuple(sorted(set(self.observational_byproducts)))
            and not set(self.observational_byproducts) & {
                row.term_sha256 for row in self.physical_cooutput_terms
            }
            and not (
                self.role == "decoded_family"
                and not valid_id(self.joint_realization_id)
            )
            and (
                self.joint_realization_id is None
                or valid_id(self.joint_realization_id)
            )
            and type(self.interface_width) is int
            and 0 <= self.interface_width <= 4
            and _rational_point_ok(self.source_parameters)
            and _rational_point_ok(self.target_parameters)
            and self.node_id == stable_digest(self._payload()),
            "bridge node lost exact sides, resources, or realization authority",
        )
        specialized = self.role == "decoded_family"
        _require(
            (
                specialized
                and type(self.family_id) is str and bool(self.family_id)
                and valid_id(self.decoder_id)
                and valid_id(self.joint_realization_id)
                and bool(self.source_parameters)
                and len(self.source_parameters) == len(self.target_parameters)
            ) or (
                not specialized and self.family_id is None
                and self.decoder_id is None
                and not self.source_parameters and not self.target_parameters
            ),
            "decoded bridge node lost its family/decoder specialization binding",
        )
        _require(
            self.role != "relative_molecule"
            or valid_id(self.joint_realization_id),
            "relative molecule lost its joint realization",
        )
        produced = Counter(self.produced_terms)
        _require(not (Counter(self.physical_cooutput_terms) - produced),
                 "physical cooutput is not a literal produced term")

    @property
    def unit_id(self) -> str:
        return self.node_id

    @property
    def member_slot_ids(self) -> tuple[str, ...]:
        # The target replayer uses the operation identity to preserve the
        # designated G producer.  Other nodes remain occurrence-distinct by
        # their node IDs.
        return ((self.operation_id,) if self.role == "target_relation"
                else (self.node_id,))

    @property
    def kind(self) -> str:
        return self.role

    @property
    def operation(self) -> "BridgeNode":
        return self

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan28_bridge_node_v2",
            "operation_id": self.operation_id, "role": self.role,
            "required_counter": [list(row) for row in witness_counter(
                self.required_terms,
            )],
            "produced_counter": [list(row) for row in witness_counter(
                self.produced_terms,
            )],
            "resource_ids": list(self.resource_ids),
            "provenance_ids": list(self.provenance_ids),
            "represented_service_ids": list(self.represented_service_ids),
            "observational_byproducts": list(self.observational_byproducts),
            "physical_cooutput_counter": [list(row) for row in witness_counter(
                self.physical_cooutput_terms,
            )],
            "joint_realization_id": self.joint_realization_id,
            "interface_width": self.interface_width,
            "execution_ordinal": self.execution_ordinal,
            "family_id": self.family_id,
            "decoder_id": self.decoder_id,
            "source_parameters": [list(value)
                                  for value in self.source_parameters],
            "target_parameters": [list(value)
                                  for value in self.target_parameters],
        }

    def to_data(self, *, include_terms: bool = True) -> dict[str, object]:
        return {
            "schema": "plan28_bridge_node_v2", "node_id": self.node_id,
            "unit_id": self.unit_id, "operation_id": self.operation_id,
            "execution_ordinal": self.execution_ordinal, "role": self.role,
            "required_counter": [list(row) for row in witness_counter(
                self.required_terms,
            )],
            "produced_counter": [list(row) for row in witness_counter(
                self.produced_terms,
            )],
            "required_terms": [row.to_data() for row in self.required_terms]
            if include_terms else [],
            "produced_terms": [row.to_data() for row in self.produced_terms]
            if include_terms else [],
            "resource_ids": list(self.resource_ids),
            "provenance_ids": list(self.provenance_ids),
            "represented_service_ids": list(self.represented_service_ids),
            "observational_byproducts": list(self.observational_byproducts),
            "physical_cooutput_counter": [list(row) for row in
                                           witness_counter(self.physical_cooutput_terms)],
            "joint_realization_id": self.joint_realization_id,
            "interface_width": self.interface_width,
            "family_id": self.family_id,
            "decoder_id": self.decoder_id,
            "source_parameters": [list(value)
                                  for value in self.source_parameters],
            "target_parameters": [list(value)
                                  for value in self.target_parameters],
            "member_slot_ids": list(self.member_slot_ids),
        }


@dataclass(frozen=True, slots=True)
class BridgePresentation:
    demand_id: str
    relation_id: str
    selector_ids: tuple[str, ...]
    execution_nodes: tuple[BridgeNode, ...]
    execution_order: tuple[str, ...]
    external_required_terms: tuple[TermWitness, ...] = field(
        compare=False, repr=False,
    )
    external_produced_terms: tuple[TermWitness, ...] = field(
        compare=False, repr=False,
    )
    missing_source_counter: tuple[tuple[str, int], ...]
    collision_columns: tuple[int, ...]
    resource_ids: tuple[str, ...]
    resource_reuse: bool
    peak_weight: int
    target_external_multiplicity: int
    target_from_g: bool
    protected_preserved: bool
    anchor_preserved: bool
    r2_ready: bool
    execution_ready: bool
    source_ready: bool
    decoded_side_data_ids: tuple[str, ...] = ()
    unresolved_bag: tuple[str, ...] = ()
    interface_width: int = 0
    bridge_id: str = ""

    @classmethod
    def create(cls, **values: object) -> "BridgePresentation":
        row = object.__new__(cls)
        for name in cls.__dataclass_fields__:  # type: ignore[attr-defined]
            if name != "bridge_id":
                object.__setattr__(row, name, values[name])
        object.__setattr__(row, "bridge_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    def __post_init__(self) -> None:
        node_ids = tuple(row.node_id for row in self.execution_nodes)
        supplier_count = sum(row.role != "target_relation"
                             for row in self.execution_nodes)
        resources = tuple(identifier for row in self.execution_nodes
                          for identifier in row.resource_ids)
        _require(
            valid_id(self.demand_id) and valid_id(self.relation_id)
            and bool(self.selector_ids)
            and self.selector_ids == tuple(sorted(set(self.selector_ids)))
            and all(valid_id(row) for row in self.selector_ids)
            and 1 <= len(self.execution_nodes) <= MAX_BRIDGE_NODES + 1
            and supplier_count <= MAX_BRIDGE_NODES
            and sum(row.role == "target_relation"
                    for row in self.execution_nodes) == 1
            and len(node_ids) == len(set(node_ids))
            and self.execution_order == tuple(self.execution_order)
            and len(self.execution_order) == len(set(self.execution_order))
            == len(node_ids) and set(self.execution_order) == set(node_ids)
            and self.external_required_terms
            == canonical_terms(self.external_required_terms)
            and self.external_produced_terms
            == canonical_terms(self.external_produced_terms)
            and term_sum(self.external_required_terms)
            == term_sum(self.external_produced_terms)
            and (_counter_ok(self.missing_source_counter)
                 or not self.missing_source_counter),
            "bridge presentation has malformed exact exterior or execution DAG",
        )
        _require(
            self.collision_columns == tuple(sorted(set(self.collision_columns)))
            and all(type(row) is int and 0 <= row < 91_125
                    for row in self.collision_columns)
            and self.resource_ids == tuple(sorted(set(self.resource_ids)))
            and set(self.resource_ids) == set(resources)
            and self.resource_reuse == (len(resources) != len(set(resources)))
            and type(self.peak_weight) is int and self.peak_weight >= 0
            and type(self.target_external_multiplicity) is int
            and self.target_external_multiplicity >= 0
            and type(self.interface_width) is int
            and 0 <= self.interface_width <= 4
            and type(self.execution_ready) is bool
            and type(self.source_ready) is bool
            and self.decoded_side_data_ids
            == tuple(sorted(set(self.decoded_side_data_ids)))
            and self.unresolved_bag == tuple(sorted(self.unresolved_bag))
            and self.source_ready == bool(
                not self.missing_source_counter and self.target_from_g
            )
            and self.bridge_id == stable_digest(self._payload()),
            "bridge presentation lost an applicability, resource, or target gate",
        )

    @property
    def presentation_id(self) -> str:
        return self.bridge_id

    @property
    def target_node_id(self) -> str:
        return self.relation_id

    @property
    def nodes(self) -> tuple[BridgeNode, ...]:
        return self.execution_nodes

    @property
    def order(self) -> tuple[str, ...]:
        return self.execution_order

    @property
    def authority(self) -> str:
        return "sequential_bounded_bridge"

    @property
    def applicable(self) -> bool:
        return bool(
            self.source_ready and self.execution_ready
            and not self.collision_columns
            and not self.resource_reuse
            and self.protected_preserved and self.anchor_preserved
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan28_bridge_presentation_v2",
            "demand_id": self.demand_id, "relation_id": self.relation_id,
            "selector_ids": list(self.selector_ids),
            "node_ids": [row.node_id for row in self.execution_nodes],
            "execution_order": list(self.execution_order),
            "external_required_counter": [list(row) for row in witness_counter(
                self.external_required_terms,
            )],
            "external_produced_counter": [list(row) for row in witness_counter(
                self.external_produced_terms,
            )],
            "missing_source_counter": [list(row)
                                       for row in self.missing_source_counter],
            "collision_columns": list(self.collision_columns),
            "resource_ids": list(self.resource_ids),
            "resource_reuse": self.resource_reuse,
            "peak_weight": self.peak_weight,
            "target_external_multiplicity": self.target_external_multiplicity,
            "target_from_g": self.target_from_g,
            "protected_preserved": self.protected_preserved,
            "anchor_preserved": self.anchor_preserved,
            "r2_ready": self.r2_ready,
            "execution_ready": self.execution_ready,
            "source_ready": self.source_ready,
            "decoded_side_data_ids": list(self.decoded_side_data_ids),
            "unresolved_bag": list(self.unresolved_bag),
            "interface_width": self.interface_width,
        }

    def to_data(self, *, include_terms: bool = True) -> dict[str, object]:
        return {
            **self._payload(), "bridge_id": self.bridge_id,
            "target_node_id": self.target_node_id,
            "authority": self.authority, "applicable": self.applicable,
            "execution_nodes": [row.to_data(include_terms=include_terms)
                                for row in self.execution_nodes],
            "external_required_terms": [row.to_data()
                                        for row in self.external_required_terms]
            if include_terms else [],
            "external_produced_terms": [row.to_data()
                                        for row in self.external_produced_terms]
            if include_terms else [],
        }


@dataclass(frozen=True, slots=True)
class BridgeGrammarManifest:
    """The executable terminal alphabet and its enforced cardinality rules."""

    role_counts: tuple[tuple[str, int], ...]
    maximum_supplier_nodes: int
    maximum_causal_family_nodes: int
    maximum_zero_relation_nodes: int
    maximum_flexible_closure_nodes: int
    flexible_closure_last: bool
    flexible_eligible_states: int
    flexible_attempt_counts: tuple[tuple[str, int], ...]
    flexible_nodes_admitted: int
    flexible_closure_attempts: tuple[FlexibleClosureAttempt, ...] = field(
        default=(), compare=False, repr=False,
    )
    initial_port_hit_counts: tuple[tuple[str, int], ...] = ()
    transition_role_counts: tuple[tuple[str, int], ...] = ()
    manifest_id: str = ""

    @classmethod
    def create(cls, **values: object) -> "BridgeGrammarManifest":
        role_counts = values["role_counts"]
        if isinstance(role_counts, dict):
            role_counts = tuple(sorted(role_counts.items()))
        else:
            role_counts = tuple(sorted(tuple(value) for value in role_counts))
        attempts = values["flexible_attempt_counts"]
        if isinstance(attempts, dict):
            attempts = tuple(sorted(attempts.items()))
        else:
            attempts = tuple(sorted(tuple(value) for value in attempts))
        normalized = {
            **values, "role_counts": role_counts,
            "flexible_attempt_counts": attempts,
            "flexible_closure_attempts": aggregate_flexible_closure_attempts(
                values.get("flexible_closure_attempts", ())
            ),
            "initial_port_hit_counts": tuple(sorted(tuple(row) for row in (
                values.get("initial_port_hit_counts", ())
            ))),
            "transition_role_counts": tuple(sorted(tuple(row) for row in (
                values.get("transition_role_counts", ())
            ))),
        }
        row = object.__new__(cls)
        for name in cls.__dataclass_fields__:  # type: ignore[attr-defined]
            if name != "manifest_id":
                object.__setattr__(row, name, normalized[name])
        object.__setattr__(row, "manifest_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    def __post_init__(self) -> None:
        _require(
            self.role_counts == tuple(sorted(self.role_counts))
            and tuple(role for role, _count in self.role_counts)
            == tuple(sorted(BRIDGE_NODE_ROLES))
            and all(type(count) is int and count >= 0
                    for _role, count in self.role_counts)
            and dict(self.role_counts)["target_relation"] > 0
            and 0 < self.maximum_supplier_nodes <= MAX_BRIDGE_NODES
            and self.maximum_causal_family_nodes == 1
            and self.maximum_zero_relation_nodes == 1
            and self.maximum_flexible_closure_nodes == 1
            and self.flexible_closure_last is True
            and type(self.flexible_eligible_states) is int
            and self.flexible_eligible_states >= 0
            and self.flexible_attempt_counts
            == tuple(sorted(self.flexible_attempt_counts))
            and len({reason for reason, _count
                     in self.flexible_attempt_counts})
            == len(self.flexible_attempt_counts)
            and all(type(reason) is str and reason
                    and type(count) is int and count > 0
                    for reason, count in self.flexible_attempt_counts)
            and sum(count for _reason, count in self.flexible_attempt_counts)
            == self.flexible_eligible_states
            and type(self.flexible_nodes_admitted) is int
            and 0 <= self.flexible_nodes_admitted
            <= self.flexible_eligible_states
            and self.flexible_nodes_admitted
            == dict(self.role_counts)["flexible_closure"]
            and self.flexible_closure_attempts
            == aggregate_flexible_closure_attempts(
                self.flexible_closure_attempts
            )
            and all(verify_flexible_closure_attempt(row)
                    for row in self.flexible_closure_attempts)
            and self.flexible_attempt_counts
            == flexible_attempt_reason_counts(self.flexible_closure_attempts)
            and self.flexible_eligible_states == sum(
                row.multiplicity for row in self.flexible_closure_attempts
            )
            and self.flexible_nodes_admitted == len({
                row.operation_id for row in self.flexible_closure_attempts
                if row.applicable
            })
            and self.initial_port_hit_counts == tuple(sorted(
                self.initial_port_hit_counts
            ))
            and tuple(role for role, _count in self.initial_port_hit_counts)
            == tuple(sorted(SUPPLIER_ROLES))
            and self.transition_role_counts == tuple(sorted(
                self.transition_role_counts
            ))
            and tuple(role for role, _count in self.transition_role_counts)
            == tuple(sorted(SUPPLIER_ROLES))
            and all(type(count) is int and count >= 0 for _role, count in (
                self.initial_port_hit_counts + self.transition_role_counts
            ))
            and self.manifest_id == stable_digest(self._payload()),
            "bridge grammar manifest is incomplete or noncanonical",
        )

    @property
    def template_count(self) -> int:
        return sum(count for _role, count in self.role_counts)

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan28_bridge_grammar_manifest_v2",
            "role_counts": [list(value) for value in self.role_counts],
            "maximum_supplier_nodes": self.maximum_supplier_nodes,
            "maximum_causal_family_nodes": self.maximum_causal_family_nodes,
            "maximum_zero_relation_nodes": self.maximum_zero_relation_nodes,
            "maximum_flexible_closure_nodes": (
                self.maximum_flexible_closure_nodes
            ),
            "flexible_closure_last": self.flexible_closure_last,
            "flexible_eligible_states": self.flexible_eligible_states,
            "flexible_attempt_counts": [
                list(value) for value in self.flexible_attempt_counts
            ],
            "flexible_nodes_admitted": self.flexible_nodes_admitted,
            "flexible_closure_attempts": [
                row.to_data() for row in self.flexible_closure_attempts
            ],
            "flexible_closure_reason_counts": [
                list(row) for row in self.flexible_attempt_counts
            ],
            "initial_port_hit_counts": [
                list(row) for row in self.initial_port_hit_counts
            ],
            "transition_role_counts": [
                list(row) for row in self.transition_role_counts
            ],
        }

    def to_data(self) -> dict[str, object]:
        return {
            **self._payload(), "manifest_id": self.manifest_id,
            "template_count": self.template_count,
        }


_EXIT_METRICS = {
    "supplier_node_limit": "supplier_nodes",
    "semantic_state_limit": "scheduled_semantic_states",
    "wall_time_limit": "elapsed_milliseconds",
    "soft_rss_limit": "peak_rss_bytes",
    "hard_rss_limit": "peak_rss_bytes",
    "candidate_transition_limit": "candidate_count",
    "retained_presentation_limit": "retained_presentations",
    "preimage_capacity_limit": "preimage_count",
    "flexible_attempt_limit": "flexible_attempt_entries",
    "interface_width_limit": "interface_width",
    "symbolic_expansion_limit": "symbolic_terms",
}


@dataclass(frozen=True, slots=True)
class ClosestFrontierRecord:
    """One replayable closest search state and its first failing exact gate."""

    selector_id: str
    demand_id: str
    presentation: BridgePresentation = field(compare=False, repr=False)
    baseline_missing_counter: tuple[tuple[str, int], ...]
    best_missing_counter: tuple[tuple[str, int], ...]
    baseline_relation: str
    guard_vector: tuple[tuple[str, bool], ...]
    first_failed_gate: str
    unresolved_witness: TermWitness | None = field(compare=False, repr=False)
    unresolved_direction: str | None
    unresolved_candidate_count: int
    deterministic_tie_count: int
    grammar_boundary: bool
    search_exit_kind: str
    exit_metric: str | None
    exit_limit: int | None
    exit_observed: int | None
    states_generated: int
    states_merged: int
    states_rejected: int
    states_scheduled: int
    states_queued: int
    rejection_counts: tuple[tuple[str, int], ...]
    frontier_id: str = ""

    @classmethod
    def create(cls, **values: object) -> "ClosestFrontierRecord":
        row = object.__new__(cls)
        for name in cls.__dataclass_fields__:  # type: ignore[attr-defined]
            if name != "frontier_id":
                object.__setattr__(row, name, values[name])
        object.__setattr__(row, "frontier_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    def __post_init__(self) -> None:
        baseline = Counter(dict(self.baseline_missing_counter))
        best = Counter(dict(self.best_missing_counter))
        expected_relation = (
            "equal" if best == baseline else "strict_subcounter"
        )
        expected_failure = next(
            (name for name, passed in self.guard_vector if not passed),
            "all_guards_pass",
        )
        expected_metric = _EXIT_METRICS.get(self.search_exit_kind)
        _require(
            valid_id(self.selector_id) and valid_id(self.demand_id)
            and type(self.presentation) is BridgePresentation
            and self.selector_id in self.presentation.selector_ids
            and self.demand_id == self.presentation.demand_id
            and _counter_ok(self.baseline_missing_counter)
            and (_counter_ok(self.best_missing_counter)
                 or not self.best_missing_counter)
            and not (best - baseline)
            and self.best_missing_counter
            == self.presentation.missing_source_counter
            and self.baseline_relation in FRONTIER_RELATIONS
            and self.baseline_relation == expected_relation
            and tuple(name for name, _passed in self.guard_vector)
            == FRONTIER_GUARD_ORDER
            and all(type(passed) is bool
                    for _name, passed in self.guard_vector)
            and self.first_failed_gate == expected_failure
            and (self.unresolved_witness is None
                 or type(self.unresolved_witness) is TermWitness)
            and self.unresolved_direction in {None, "producer", "consumer"}
            and (self.unresolved_witness is None)
            == (self.unresolved_direction is None)
            and type(self.unresolved_candidate_count) is int
            and self.unresolved_candidate_count >= 0
            and type(self.deterministic_tie_count) is int
            and self.deterministic_tie_count >= 1
            and type(self.grammar_boundary) is bool
            and self.search_exit_kind in SEARCH_EXIT_KINDS
            and self.exit_metric == expected_metric
            and (
                expected_metric is None
                and self.exit_limit is None and self.exit_observed is None
                or expected_metric is not None
                and type(self.exit_limit) is int and self.exit_limit >= 0
                and type(self.exit_observed) is int
                and self.exit_observed >= self.exit_limit
            )
            and all(type(value) is int and value >= 0 for value in (
                self.states_generated, self.states_merged,
                self.states_rejected, self.states_scheduled,
                self.states_queued,
            ))
            and self.states_scheduled >= self.states_generated
            and self.states_queued <= self.states_scheduled
            and self.rejection_counts == tuple(sorted(self.rejection_counts))
            and len({name for name, _count in self.rejection_counts})
            == len(self.rejection_counts)
            and all(type(name) is str and bool(name)
                    and type(count) is int and count >= 0
                    for name, count in self.rejection_counts)
            and sum(count for _name, count in self.rejection_counts)
            == self.states_rejected
            and self.grammar_boundary
            == (self.search_exit_kind == "grammar_hole")
            and (not self.grammar_boundary or (
                self.unresolved_witness is not None
                and self.unresolved_candidate_count == 0
            ))
            and self.frontier_id == stable_digest(self._payload()),
            "closest frontier lost its literal state, gate, or bounded exit",
        )

    @property
    def resource_exhausted(self) -> bool:
        return self.search_exit_kind in RESOURCE_EXIT_KINDS

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan28_closest_frontier_v1",
            "selector_id": self.selector_id,
            "demand_id": self.demand_id,
            "presentation_id": self.presentation.bridge_id,
            "baseline_missing_counter": [list(value)
                                         for value in self.baseline_missing_counter],
            "best_missing_counter": [list(value)
                                     for value in self.best_missing_counter],
            "baseline_relation": self.baseline_relation,
            "guard_vector": [list(value) for value in self.guard_vector],
            "first_failed_gate": self.first_failed_gate,
            "unresolved_witness_id": (
                None if self.unresolved_witness is None
                else self.unresolved_witness.term_sha256
            ),
            "unresolved_direction": self.unresolved_direction,
            "unresolved_candidate_count": self.unresolved_candidate_count,
            "deterministic_tie_count": self.deterministic_tie_count,
            "grammar_boundary": self.grammar_boundary,
            "search_exit_kind": self.search_exit_kind,
            "exit_metric": self.exit_metric,
            "exit_limit": self.exit_limit,
            "exit_observed": self.exit_observed,
            "states_generated": self.states_generated,
            "states_merged": self.states_merged,
            "states_rejected": self.states_rejected,
            "states_scheduled": self.states_scheduled,
            "states_queued": self.states_queued,
            "rejection_counts": [list(value)
                                 for value in self.rejection_counts],
        }

    def to_data(self) -> dict[str, object]:
        return {
            **self._payload(), "frontier_id": self.frontier_id,
            "resource_exhausted": self.resource_exhausted,
            "presentation": self.presentation.to_data(),
            "unresolved_witness": (
                None if self.unresolved_witness is None
                else self.unresolved_witness.to_data()
            ),
        }


@dataclass(frozen=True, slots=True)
class BridgeOutcome:
    selector_id: str
    lift_id: str
    demand_id: str
    disposition: str
    reason: str
    bridge_ids: tuple[str, ...]
    closest_frontier_id: str
    best_missing_counter: tuple[tuple[str, int], ...]
    represented_service_count: int
    represented_service_ids_sha256: str
    strictly_improves_entire_stratum: bool
    target_on_exceptional_divisor: bool
    family_wide_cokernel_separator: bool
    finite_incidence_separator: bool
    interface_width: int | None
    states_generated: int
    states_merged: int
    states_rejected: int
    states_scheduled: int
    states_queued: int
    rejection_counts: tuple[tuple[str, int], ...]
    retained_presentation_count: int
    retention_exhausted: bool
    elapsed_milliseconds: int
    peak_rss_bytes: int
    outcome_id: str = ""

    @classmethod
    def create(cls, **values: object) -> "BridgeOutcome":
        row = object.__new__(cls)
        for name in cls.__dataclass_fields__:  # type: ignore[attr-defined]
            if name != "outcome_id":
                object.__setattr__(row, name, values[name])
        object.__setattr__(row, "outcome_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    def __post_init__(self) -> None:
        _require(
            all(valid_id(row) for row in (
                self.selector_id, self.lift_id, self.demand_id,
                self.closest_frontier_id,
                self.represented_service_ids_sha256, self.outcome_id,
            ))
            and self.disposition in BRIDGE_DISPOSITIONS and bool(self.reason)
            and self.bridge_ids == tuple(sorted(set(self.bridge_ids)))
            and all(valid_id(row) for row in self.bridge_ids)
            and (_counter_ok(self.best_missing_counter)
                 or not self.best_missing_counter)
            and all(type(row) is int and row >= 0 for row in (
                self.represented_service_count, self.states_generated,
                self.states_merged, self.states_rejected,
                self.states_scheduled, self.states_queued,
                self.retained_presentation_count,
                self.elapsed_milliseconds, self.peak_rss_bytes,
            ))
            and type(self.retention_exhausted) is bool
            and type(self.finite_incidence_separator) is bool
            and self.states_scheduled >= self.states_generated
            and self.states_queued <= self.states_scheduled
            and self.rejection_counts == tuple(sorted(self.rejection_counts))
            and len({name for name, _count in self.rejection_counts})
            == len(self.rejection_counts)
            and all(type(name) is str and bool(name)
                    and type(count) is int and count >= 0
                    for name, count in self.rejection_counts)
            and sum(count for _name, count in self.rejection_counts)
            == self.states_rejected
            and (not self.retention_exhausted
                 or self.disposition == "budget_exhausted")
            and (self.interface_width is None
                 or type(self.interface_width) is int
                 and self.interface_width >= 0)
            and self.outcome_id == stable_digest(self._payload()),
            "selector outcome is incomplete or noncanonical",
        )

    @property
    def represented_or_improved_count(self) -> int:
        return self.represented_service_count

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan28_bridge_outcome_v2",
            "selector_id": self.selector_id, "lift_id": self.lift_id,
            "demand_id": self.demand_id, "disposition": self.disposition,
            "reason": self.reason, "bridge_ids": list(self.bridge_ids),
            "closest_frontier_id": self.closest_frontier_id,
            "best_missing_counter": [list(row)
                                     for row in self.best_missing_counter],
            "represented_service_count": self.represented_service_count,
            "represented_service_ids_sha256": (
                self.represented_service_ids_sha256
            ),
            "strictly_improves_entire_stratum": (
                self.strictly_improves_entire_stratum
            ),
            "target_on_exceptional_divisor": (
                self.target_on_exceptional_divisor
            ),
            "family_wide_cokernel_separator": (
                self.family_wide_cokernel_separator
            ),
            "finite_incidence_separator": self.finite_incidence_separator,
            "interface_width": self.interface_width,
            "states_generated": self.states_generated,
            "states_merged": self.states_merged,
            "states_rejected": self.states_rejected,
            "states_scheduled": self.states_scheduled,
            "states_queued": self.states_queued,
            "rejection_counts": [list(value)
                                 for value in self.rejection_counts],
            "retained_presentation_count": self.retained_presentation_count,
            "retention_exhausted": self.retention_exhausted,
            "elapsed_milliseconds": self.elapsed_milliseconds,
            "peak_rss_bytes": self.peak_rss_bytes,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "outcome_id": self.outcome_id,
                "represented_or_improved_count": self.represented_service_count}


@dataclass(frozen=True, slots=True)
class BridgeAtlas:
    handoff_id: str
    bridges: tuple[BridgePresentation, ...]
    outcomes: tuple[BridgeOutcome, ...]
    closest_frontiers: tuple[ClosestFrontierRecord, ...]
    grammar_manifest: BridgeGrammarManifest
    selector_count: int
    state_limit: int
    retained_presentation_limit_per_demand: int
    complete: bool
    atlas_id: str = ""

    @classmethod
    def create(cls, **values: object) -> "BridgeAtlas":
        row = object.__new__(cls)
        for name in cls.__dataclass_fields__:  # type: ignore[attr-defined]
            if name != "atlas_id":
                object.__setattr__(row, name, values[name])
        object.__setattr__(row, "atlas_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    def __post_init__(self) -> None:
        _require(
            valid_id(self.handoff_id)
            and self.bridges == tuple(sorted(
                self.bridges, key=lambda row: row.bridge_id,
            ))
            and self.outcomes == tuple(sorted(
                self.outcomes, key=lambda row: row.selector_id,
            ))
            and self.closest_frontiers == tuple(sorted(
                self.closest_frontiers, key=lambda row: row.selector_id,
            ))
            and self.selector_count == len(self.outcomes)
            == len(self.closest_frontiers)
            and len({row.selector_id for row in self.outcomes})
            == self.selector_count
            and {row.selector_id for row in self.closest_frontiers}
            == {row.selector_id for row in self.outcomes}
            and type(self.grammar_manifest) is BridgeGrammarManifest
            and 0 < self.state_limit <= MAX_LIVE_STATES
            and type(self.retained_presentation_limit_per_demand) is int
            and self.retained_presentation_limit_per_demand > 0
            and {
                identifier for row in self.outcomes
                for identifier in row.bridge_ids
            } <= {row.bridge_id for row in self.bridges}
            and all(
                outcome.closest_frontier_id == frontier.frontier_id
                and outcome.demand_id == frontier.demand_id
                and outcome.best_missing_counter
                == frontier.best_missing_counter
                and outcome.states_generated == frontier.states_generated
                and outcome.states_merged == frontier.states_merged
                and outcome.states_rejected == frontier.states_rejected
                and outcome.states_scheduled == frontier.states_scheduled
                and outcome.states_queued == frontier.states_queued
                and outcome.rejection_counts == frontier.rejection_counts
                and outcome.finite_incidence_separator
                == frontier.grammar_boundary
                and (not frontier.grammar_boundary
                     or outcome.disposition == "grammar_hole")
                and (outcome.disposition != "budget_exhausted"
                     or frontier.resource_exhausted)
                for outcome, frontier in zip(
                    self.outcomes, self.closest_frontiers, strict=True,
                )
            )
            and self.complete is True
            and self.atlas_id == stable_digest(self._payload()),
            "bridge atlas lost a selector outcome or bounded identity",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan28_bridge_atlas_v2", "handoff_id": self.handoff_id,
            "bridge_ids": [row.bridge_id for row in self.bridges],
            "outcome_ids": [row.outcome_id for row in self.outcomes],
            "closest_frontier_ids": [row.frontier_id
                                     for row in self.closest_frontiers],
            "grammar_manifest_id": self.grammar_manifest.manifest_id,
            "selector_count": self.selector_count,
            "state_limit": self.state_limit,
            "retained_presentation_limit_per_demand": (
                self.retained_presentation_limit_per_demand
            ),
            "complete": self.complete,
        }

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        return {
            **self._payload(), "atlas_id": self.atlas_id,
            "bridge_count": len(self.bridges),
            "disposition_counts": dict(sorted(Counter(
                row.disposition for row in self.outcomes
            ).items())),
            "bridges": [row.to_data() for row in self.bridges]
            if include_rows else [],
            "outcomes": [row.to_data() for row in self.outcomes]
            if include_rows else [],
            "closest_frontiers": [row.to_data()
                                  for row in self.closest_frontiers]
            if include_rows else [],
            "grammar_manifest": self.grammar_manifest.to_data(),
        }


@dataclass(frozen=True, slots=True, order=True)
class ChartPreimage:
    presentation_ids: tuple[str, ...]
    derivation_dag: tuple[object, ...] = field(compare=False)
    preimage_id: str

    @classmethod
    def terminal(cls, bridge_id: str) -> "ChartPreimage":
        dag = ("terminal", bridge_id)
        return cls((bridge_id,), dag, stable_digest({
            "schema": "plan28_chart_preimage_v1",
            "presentations": [bridge_id], "dag": dag,
        }))

    @classmethod
    def compose(
        cls, left: "ChartPreimage", right: "ChartPreimage",
    ) -> "ChartPreimage":
        children = tuple(sorted(
            (left.derivation_dag, right.derivation_dag), key=repr,
        ))
        presentations = tuple(sorted(
            left.presentation_ids + right.presentation_ids,
        ))
        dag = ("disjoint_add", *children)
        return cls(presentations, dag, stable_digest({
            "schema": "plan28_chart_preimage_v1",
            "presentations": list(presentations), "dag": dag,
        }))

    def __post_init__(self) -> None:
        _require(
            self.presentation_ids == tuple(sorted(self.presentation_ids))
            and self.presentation_ids
            and all(valid_id(row) for row in self.presentation_ids)
            and valid_id(self.preimage_id),
            "chart preimage is malformed",
        )


@dataclass(frozen=True, slots=True)
class FilteredChartItem:
    consumed_demands: tuple[str, ...]
    required_counter: tuple[tuple[str, int], ...]
    produced_counter: tuple[tuple[str, int], ...]
    interface_type: str
    deficit: int
    occupied_columns: tuple[int, ...]
    resource_ids: tuple[str, ...]
    collision_columns: tuple[int, ...]
    recovered_side_data_ids: tuple[str, ...]
    decoder_bag: tuple[str, ...]
    owner_state: tuple[
        tuple[str, str, tuple[str, ...], tuple[str, ...]], ...
    ]
    target_provenance_ids: tuple[str, ...]
    applicable: bool
    depth: int
    preimages: tuple[ChartPreimage, ...]
    item_id: str = ""

    @classmethod
    def create(cls, **values: object) -> "FilteredChartItem":
        row = object.__new__(cls)
        for name in cls.__dataclass_fields__:  # type: ignore[attr-defined]
            if name != "item_id":
                object.__setattr__(row, name, values[name])
        object.__setattr__(row, "item_id", stable_digest(row._key_payload()))
        row.__post_init__()
        return row

    def __post_init__(self) -> None:
        _require(
            self.consumed_demands == tuple(sorted(set(self.consumed_demands)))
            and all(valid_id(row) for row in self.consumed_demands)
            and (_counter_ok(self.required_counter)
                 or not self.required_counter)
            and (_counter_ok(self.produced_counter)
                 or not self.produced_counter)
            and bool(self.interface_type) and type(self.deficit) is int
            and self.occupied_columns
            == tuple(sorted(set(self.occupied_columns)))
            and self.resource_ids == tuple(sorted(set(self.resource_ids)))
            and self.collision_columns
            == tuple(sorted(set(self.collision_columns)))
            and self.recovered_side_data_ids
            == tuple(sorted(set(self.recovered_side_data_ids)))
            and self.decoder_bag == tuple(sorted(self.decoder_bag))
            and self.owner_state == tuple(sorted(self.owner_state))
            and all(
                valid_id(occurrence_id) and valid_id(witness_id)
                and owners == tuple(sorted(set(owners))) and owners
                and parents == tuple(sorted(set(parents)))
                and all(valid_id(parent) for parent in parents)
                for occurrence_id, witness_id, owners, parents
                in self.owner_state
            )
            and self.target_provenance_ids
            == tuple(sorted(set(self.target_provenance_ids)))
            and type(self.applicable) is bool
            and type(self.depth) is int and self.depth >= 1
            and self.preimages == tuple(sorted(
                set(self.preimages), key=lambda row: row.preimage_id,
            )) and self.preimages
            and self.item_id == stable_digest(self._key_payload()),
            "filtered chart item lost an equality or applicability key",
        )

    @property
    def abstract_key(self) -> tuple[object, ...]:
        return (
            self.consumed_demands, self.required_counter,
            self.produced_counter, self.interface_type, self.deficit,
            self.recovered_side_data_ids, self.decoder_bag,
        )

    @property
    def applicable_key(self) -> tuple[object, ...]:
        return self.abstract_key + (
            self.occupied_columns, self.resource_ids,
            self.collision_columns, self.owner_state,
            self.target_provenance_ids,
        )

    def _key_payload(self) -> dict[str, object]:
        return {
            "schema": "plan28_filtered_chart_item_v1",
            "view": "applicable" if self.applicable else "abstract",
            "key": repr(self.applicable_key if self.applicable
                        else self.abstract_key),
        }

    def to_data(self) -> dict[str, object]:
        return {
            **self._key_payload(), "item_id": self.item_id,
            "consumed_demands": list(self.consumed_demands),
            "required_counter": [list(row) for row in self.required_counter],
            "produced_counter": [list(row) for row in self.produced_counter],
            "interface_type": self.interface_type, "deficit": self.deficit,
            "occupied_columns": list(self.occupied_columns),
            "resource_ids": list(self.resource_ids),
            "collision_columns": list(self.collision_columns),
            "recovered_side_data_ids": list(self.recovered_side_data_ids),
            "decoder_bag": list(self.decoder_bag),
            "owner_state": [[occurrence, witness, list(owners), list(parents)]
                            for occurrence, witness, owners, parents
                            in self.owner_state],
            "target_provenance_ids": list(self.target_provenance_ids),
            "applicable": self.applicable, "depth": self.depth,
            "preimages": [{
                "preimage_id": row.preimage_id,
                "presentation_ids": list(row.presentation_ids),
                "derivation_dag": row.derivation_dag,
            } for row in self.preimages],
        }


@dataclass(frozen=True, slots=True)
class ChartAmbiguity:
    item_id: str
    left_preimage_id: str
    right_preimage_id: str
    presentation_ids: tuple[str, ...]
    classification: str
    exact_difference_zero: bool
    ambiguity_id: str = ""

    @classmethod
    def create(cls, **values: object) -> "ChartAmbiguity":
        row = object.__new__(cls)
        for name in cls.__dataclass_fields__:  # type: ignore[attr-defined]
            if name != "ambiguity_id":
                object.__setattr__(row, name, values[name])
        object.__setattr__(row, "ambiguity_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    def __post_init__(self) -> None:
        _require(
            all(valid_id(row) for row in (
                self.item_id, self.left_preimage_id,
                self.right_preimage_id, self.ambiguity_id,
            ))
            and self.left_preimage_id < self.right_preimage_id
            and self.presentation_ids == tuple(sorted(set(
                self.presentation_ids,
            ))) and len(self.presentation_ids) >= 2
            and self.classification in {
                "provenance_alias", "order_only", "nontrivial_critical_pair",
            }
            and type(self.exact_difference_zero) is bool
            and self.ambiguity_id == stable_digest(self._payload()),
            "chart ambiguity is malformed",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan28_chart_ambiguity_v1", "item_id": self.item_id,
            "left_preimage_id": self.left_preimage_id,
            "right_preimage_id": self.right_preimage_id,
            "presentation_ids": list(self.presentation_ids),
            "classification": self.classification,
            "exact_difference_zero": self.exact_difference_zero,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "ambiguity_id": self.ambiguity_id}


@dataclass(frozen=True, slots=True)
class FilteredChartAtlas:
    abstract_items: tuple[FilteredChartItem, ...]
    applicable_items: tuple[FilteredChartItem, ...]
    ambiguities: tuple[ChartAmbiguity, ...]
    rejection_counts: tuple[tuple[str, int], ...]
    generated_joins: int
    merged_preimages: int
    budget_exhausted: bool
    state_limit: int
    atlas_id: str = ""

    @classmethod
    def create(cls, **values: object) -> "FilteredChartAtlas":
        row = object.__new__(cls)
        for name in cls.__dataclass_fields__:  # type: ignore[attr-defined]
            if name != "atlas_id":
                object.__setattr__(row, name, values[name])
        object.__setattr__(row, "atlas_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    def __post_init__(self) -> None:
        _require(
            self.abstract_items == tuple(sorted(
                self.abstract_items, key=lambda row: row.item_id,
            ))
            and self.applicable_items == tuple(sorted(
                self.applicable_items, key=lambda row: row.item_id,
            ))
            and all(not row.applicable for row in self.abstract_items)
            and all(row.applicable for row in self.applicable_items)
            and self.ambiguities == tuple(sorted(
                self.ambiguities, key=lambda row: row.ambiguity_id,
            ))
            and self.rejection_counts == tuple(sorted(self.rejection_counts))
            and all(type(value) is int and value >= 0 for value in (
                self.generated_joins, self.merged_preimages,
            ))
            and 0 < self.state_limit <= MAX_LIVE_STATES
            and self.atlas_id == stable_digest(self._payload()),
            "filtered chart atlas is noncanonical or exceeds its declared cap",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan28_filtered_chart_atlas_v1",
            "abstract_item_ids": [row.item_id for row in self.abstract_items],
            "applicable_item_ids": [row.item_id
                                    for row in self.applicable_items],
            "ambiguity_ids": [row.ambiguity_id for row in self.ambiguities],
            "rejection_counts": [list(row) for row in self.rejection_counts],
            "generated_joins": self.generated_joins,
            "merged_preimages": self.merged_preimages,
            "budget_exhausted": self.budget_exhausted,
            "state_limit": self.state_limit,
        }

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        return {
            **self._payload(), "atlas_id": self.atlas_id,
            "abstract_count": len(self.abstract_items),
            "applicable_count": len(self.applicable_items),
            "ambiguity_count": len(self.ambiguities),
            "abstract_items": [row.to_data() for row in self.abstract_items]
            if include_rows else [],
            "applicable_items": [row.to_data()
                                 for row in self.applicable_items]
            if include_rows else [],
            "ambiguities": [row.to_data() for row in self.ambiguities]
            if include_rows else [],
        }


__all__ = [
    "BRIDGE_DISPOSITIONS", "BRIDGE_NODE_ROLES", "FRONTIER_GUARD_ORDER",
    "RESOURCE_EXIT_KINDS", "SEARCH_EXIT_KINDS", "SUPPLIER_ROLES",
    "BridgeAtlas", "BridgeGrammarManifest", "BridgeNode", "BridgeOutcome",
    "BridgePresentation", "ClosestFrontierRecord", "ChartAmbiguity", "ChartPreimage",
    "FilteredChartAtlas", "FilteredChartItem", "Plan28BridgeRecordError",
    "canonical_terms", "valid_id", "witness_counter",
]
