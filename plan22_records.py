#!/usr/bin/env python3
"""Strict immutable records for Plan 22's pinned-interface census."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import Iterable, Mapping, Sequence

from plan17_records import TermKey, TermWitness, term_sum
from plan21_records import ExternalNormalForm, WitnessOperand, term_data
from u3_branch import stable_digest


ROLE_NAMES = {
    "A_plus", "m_plus", "T_minus", "X_plus", "R1_minus", "R2_plus",
}
CHART_CLASSIFICATIONS = {
    "joint_X_plus_R1_minus", "bypass_T_minus_R2_plus", "other_two_hole",
    "one_hole_X_plus",
}
TARGET_DIRECTIONS = {"consumer", "producer"}


class Plan22RecordError(ValueError):
    """A Plan-22 interface row lost literal identity or census context."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan22RecordError(message)


def valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _canonical_witnesses(
    values: Iterable[TermWitness], *, allow_empty: bool = False,
) -> tuple[TermWitness, ...]:
    rows = tuple(values)
    _require(
        (allow_empty or bool(rows))
        and all(type(row) is TermWitness for row in rows)
        and rows == tuple(sorted(rows, key=lambda row: (
            row.term_key, full_witness_class_id(row), row.term_sha256,
        ))),
        "literal witness side is empty, unresolved, or noncanonical",
    )
    return rows


def full_witness_class_payload(value: TermWitness | WitnessOperand) -> dict[str, object]:
    """Rebuild Plan 21's tensor-sign plus factor-gauge class."""

    _require(type(value) in {TermWitness, WitnessOperand},
             "full witness class needs a literal factor-bearing operand")
    leading_signs = tuple(
        next(coefficient for coefficient in factor if coefficient)
        for factor in value.factors
    )
    _require(all(sign in {-1, 1} for sign in leading_signs),
             "factor gauge has a non-unit leading coefficient")
    canonical_factors = tuple(
        tuple(sign * coefficient for coefficient in factor)
        for sign, factor in zip(leading_signs, value.factors, strict=True)
    )
    return {
        "column": value.term_key[0],
        "entries": [list(row) for row in value.term_key[1]],
        "tensor_sign": leading_signs[0] * leading_signs[1] * leading_signs[2],
        "canonical_factors": [list(row) for row in canonical_factors],
    }


_FULL_WITNESS_CLASS_IDS: dict[tuple[type[object], str], str] = {}


def full_witness_class_id(value: TermWitness | WitnessOperand) -> str:
    """Return the Plan-21 full-factor identity without re-expanding tensors.

    ``TermWitness`` and ``WitnessOperand`` already validate their literal
    factors against all expanded entries at construction.  Re-expanding each
    occurrence while scanning the 30,980-row registry is therefore both
    redundant and catastrophically expensive.  Their own literal IDs are
    safe memoization keys; the payload below still reproduces Plan 21's class
    schema byte-for-byte.
    """

    _require(type(value) in {TermWitness, WitnessOperand},
             "full witness class needs a literal factor-bearing operand")
    literal_id = (value.term_sha256 if type(value) is TermWitness
                  else value.witness_id)
    key = (type(value), literal_id)
    cached = _FULL_WITNESS_CLASS_IDS.get(key)
    if cached is not None:
        return cached
    result = stable_digest({
        "schema": "plan21_signed_k4_witness_class_v1",
        "witness_class": full_witness_class_payload(value),
    })
    _FULL_WITNESS_CLASS_IDS[key] = result
    return result


def _role_label(role: str, sign: int) -> str:
    return f"{role}_{'plus' if sign == 1 else 'minus'}"


@dataclass(frozen=True, slots=True)
class RoleWitness:
    name: str
    edge_role: str
    edge_sign: int
    witness: TermWitness
    witness_class_id: str
    record_id: str

    def __post_init__(self) -> None:
        payload = self._payload()
        _require(
            self.name in ROLE_NAMES
            and self.edge_role in {"A", "m", "T", "X", "R1", "R2"}
            and self.edge_sign in {-1, 1}
            and self.name == _role_label(self.edge_role, self.edge_sign)
            and type(self.witness) is TermWitness
            and self.witness_class_id == full_witness_class_id(self.witness)
            and valid_id(self.record_id)
            and self.record_id == stable_digest(payload),
            "role witness is not one exact signed K4 edge",
        )

    @classmethod
    def create(
        cls, name: str, edge_role: str, edge_sign: int, witness: TermWitness,
    ) -> "RoleWitness":
        class_id = full_witness_class_id(witness)
        payload = {
            "schema": "plan22_role_witness_v1",
            "name": name,
            "edge_role": edge_role,
            "edge_sign": edge_sign,
            "witness_class_id": class_id,
            "witness": witness.to_data(),
        }
        return cls(name, edge_role, edge_sign, witness, class_id,
                   stable_digest(payload))

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan22_role_witness_v1",
            "name": self.name,
            "edge_role": self.edge_role,
            "edge_sign": self.edge_sign,
            "witness_class_id": self.witness_class_id,
            "witness": self.witness.to_data(),
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "record_id": self.record_id}


@dataclass(frozen=True, slots=True)
class LeafResourceBinding:
    presentation_id: str
    orientation: int
    goal_pair: tuple[int, int]
    active_columns: tuple[int, ...]
    resource_ids: tuple[str, ...]
    context_id: str
    binding_id: str

    def __post_init__(self) -> None:
        _require(
            valid_id(self.presentation_id) and self.orientation in {-1, 1}
            and self.goal_pair == (266, 374)
            and self.active_columns == tuple(sorted(set(self.active_columns)))
            and self.resource_ids == tuple(sorted(set(self.resource_ids)))
            and bool(self.resource_ids) and valid_id(self.context_id)
            and valid_id(self.binding_id)
            and self.binding_id == stable_digest(self._payload()),
            "chart leaf lost its goal, orientation, or resource context",
        )

    @classmethod
    def create(cls, row: object, orientation: int) -> "LeafResourceBinding":
        payload = {
            "schema": "plan22_leaf_resource_binding_v1",
            "presentation_id": getattr(row, "presentation_id"),
            "orientation": orientation,
            "goal_pair": list(getattr(row, "goal_pair")),
            "active_columns": list(getattr(row, "active_columns")),
            "resource_ids": list(getattr(row, "resource_ids")),
            "context_id": getattr(row, "context_id"),
        }
        return cls(
            getattr(row, "presentation_id"), orientation,
            getattr(row, "goal_pair"), getattr(row, "active_columns"),
            getattr(row, "resource_ids"), getattr(row, "context_id"),
            stable_digest(payload),
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan22_leaf_resource_binding_v1",
            "presentation_id": self.presentation_id,
            "orientation": self.orientation,
            "goal_pair": list(self.goal_pair),
            "active_columns": list(self.active_columns),
            "resource_ids": list(self.resource_ids),
            "context_id": self.context_id,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "binding_id": self.binding_id}


@dataclass(frozen=True, slots=True)
class ZeroStepBinding:
    descriptor_id: str
    operation_id: str
    tier: str
    orientation: int
    side: str

    def __post_init__(self) -> None:
        _require(
            valid_id(self.descriptor_id) and valid_id(self.operation_id)
            and self.tier in {"Z1", "Z2-learned"}
            and self.orientation in {-1, 1}
            and self.side in {"required", "produced"},
            "chart zero step is not a bound Plan-21 descriptor",
        )

    @classmethod
    def create(cls, row: object) -> "ZeroStepBinding":
        return cls(
            getattr(row, "descriptor_id"), getattr(row, "operation_id"),
            getattr(row, "tier"), getattr(row, "orientation"),
            getattr(row, "side"),
        )

    def to_data(self) -> dict[str, object]:
        return {
            "descriptor_id": self.descriptor_id,
            "operation_id": self.operation_id,
            "tier": self.tier,
            "orientation": self.orientation,
            "side": self.side,
        }


@dataclass(frozen=True, slots=True)
class ChartInterfaceItem:
    item_id: str
    context_result_id: str
    reason: str
    normal_form: ExternalNormalForm
    missing_operands: tuple[WitnessOperand, ...]
    leaf_resources: tuple[LeafResourceBinding, ...]
    zero_steps: tuple[ZeroStepBinding, ...]
    depth: int
    junction_witness_count: int
    derivation_ids: tuple[str, ...]
    alias_operation_ids: tuple[str, ...]
    classification: str
    record_id: str

    def __post_init__(self) -> None:
        payload = self._payload()
        missing = tuple(sorted(self.missing_operands, key=lambda row: (
            row.term_key, row.witness_id,
        )))
        required = Counter(self.normal_form.required_operands)
        _require(
            valid_id(self.item_id) and valid_id(self.context_result_id)
            and self.reason in {
                "required_exact_source_absent", "required_exact_source_partial",
                "repeated_required_endpoint_not_coordinate_applicable",
                "repeated_produced_endpoint_collision",
            }
            and type(self.normal_form) is ExternalNormalForm
            and self.normal_form.boundary_entries == ()
            and len(self.missing_operands) in {1, 2}
            and self.missing_operands == missing
            and all(required[row] >= 1 for row in self.missing_operands)
            and self.leaf_resources == tuple(sorted(
                self.leaf_resources, key=lambda row: row.presentation_id,
            ))
            and tuple(row.presentation_id for row in self.leaf_resources)
            == tuple(sorted(row for row, _
                            in self.normal_form.leaf_orientations))
            and tuple((row.presentation_id, row.orientation)
                      for row in self.leaf_resources)
            == tuple(sorted(self.normal_form.leaf_orientations))
            and len(self.zero_steps) == self.depth
            and self.depth == len(self.normal_form.zero_step_ids)
            and tuple(row.descriptor_id for row in self.zero_steps)
            == self.normal_form.zero_step_ids
            and 0 <= self.junction_witness_count <= 8
            and self.derivation_ids == tuple(sorted(set(self.derivation_ids)))
            and self.derivation_ids and all(valid_id(row)
                                            for row in self.derivation_ids)
            and self.alias_operation_ids == tuple(sorted(set(
                self.alias_operation_ids
            )))
            and all(valid_id(row) for row in self.alias_operation_ids)
            and self.classification in CHART_CLASSIFICATIONS
            and ((len(self.missing_operands) == 1
                  and self.classification == "one_hole_X_plus")
                 or (len(self.missing_operands) == 2
                     and self.classification != "one_hole_X_plus"))
            and valid_id(self.record_id)
            and self.record_id == stable_digest(payload),
            "chart interface item lost an exact operand or derivation context",
        )

    @property
    def pair_columns(self) -> tuple[int, ...]:
        return tuple(sorted(row.column for row in self.missing_operands))

    @property
    def missing_witness_class_ids(self) -> tuple[str, ...]:
        return tuple(sorted(full_witness_class_id(row)
                            for row in self.missing_operands))

    @classmethod
    def create(
        cls, *, item_id: str, context_result_id: str, reason: str,
        normal_form: ExternalNormalForm,
        missing_operands: tuple[WitnessOperand, ...],
        leaf_resources: tuple[LeafResourceBinding, ...],
        zero_steps: tuple[ZeroStepBinding, ...], depth: int,
        junction_witness_count: int, derivation_ids: tuple[str, ...],
        alias_operation_ids: tuple[str, ...], classification: str,
    ) -> "ChartInterfaceItem":
        return create_chart_interface_item(
            item_id=item_id, context_result_id=context_result_id,
            reason=reason, normal_form=normal_form,
            missing_operands=missing_operands,
            leaf_resources=leaf_resources, zero_steps=zero_steps,
            depth=depth, junction_witness_count=junction_witness_count,
            derivation_ids=derivation_ids,
            alias_operation_ids=alias_operation_ids,
            classification=classification,
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan22_chart_interface_item_v1",
            "item_id": self.item_id,
            "context_result_id": self.context_result_id,
            "reason": self.reason,
            "normal_form": self.normal_form.to_data(),
            "missing_operands": [row.to_data() for row in self.missing_operands],
            "leaf_resources": [row.to_data() for row in self.leaf_resources],
            "zero_steps": [row.to_data() for row in self.zero_steps],
            "depth": self.depth,
            "junction_witness_count": self.junction_witness_count,
            "derivation_ids": list(self.derivation_ids),
            "alias_operation_ids": list(self.alias_operation_ids),
            "classification": self.classification,
        }

    def to_data(self) -> dict[str, object]:
        return {
            **self._payload(),
            "pair_columns": list(self.pair_columns),
            "missing_witness_class_ids": list(
                self.missing_witness_class_ids
            ),
            "record_id": self.record_id,
        }


# Public semantic aliases.  The common record deliberately retains the exact
# missing cardinality so consumers cannot feed a one-hole row into a two-hole
# join unnoticed.
TwoHoleChartItem = ChartInterfaceItem
OneHoleChartItem = ChartInterfaceItem


@dataclass(frozen=True, slots=True)
class SourceOwnerBinding:
    witness: TermWitness
    owners: tuple[str, ...]
    origin: str

    def __post_init__(self) -> None:
        _require(
            type(self.witness) is TermWitness
            and self.owners == tuple(sorted(set(self.owners)))
            and bool(self.owners)
            and type(self.origin) is str and self.origin,
            "source prerequisite lost its exact owner occurrence",
        )

    def to_data(self) -> dict[str, object]:
        return {
            "witness": self.witness.to_data(),
            "witness_class_id": full_witness_class_id(self.witness),
            "owners": list(self.owners),
            "origin": self.origin,
        }


@dataclass(frozen=True, slots=True)
class InterfaceIncidenceRow:
    target_role: str
    direction: str
    target_witness: TermWitness
    operation_id: str
    tier: str
    required_terms: tuple[TermWitness, ...]
    produced_terms: tuple[TermWitness, ...]
    provenance_ids: tuple[str, ...]
    source_present: tuple[SourceOwnerBinding, ...]
    missing_from_source: tuple[TermWitness, ...]
    missing_outside_exact_fixed: tuple[TermWitness, ...]
    termkey_fixed_but_full_witness_missing: tuple[TermWitness, ...]
    inverse_operation_ids: tuple[str, ...]
    coemits_r1_minus: bool
    coemits_column_61843: bool
    signed_k4_face_operation: bool
    registry_object: object = field(compare=False, repr=False)
    row_id: str = ""

    def __post_init__(self) -> None:
        required = _canonical_witnesses(self.required_terms)
        produced = _canonical_witnesses(self.produced_terms)
        target_side = required if self.direction == "consumer" else produced
        target_class = full_witness_class_id(self.target_witness)
        source_classes = {
            full_witness_class_id(row.witness) for row in self.source_present
        }
        missing_classes = {
            full_witness_class_id(row) for row in self.missing_from_source
        }
        _require(
            self.target_role in {
                "R1_minus", "R2_plus", "A_plus", "T_minus",
            }
            and self.direction in TARGET_DIRECTIONS
            and type(self.target_witness) is TermWitness
            and valid_id(self.operation_id)
            and self.tier in {"Z1", "Z2-learned"}
            and term_sum(required) == term_sum(produced)
            and self.provenance_ids == tuple(sorted(set(self.provenance_ids)))
            and self.source_present == tuple(sorted(
                self.source_present,
                key=lambda row: (row.witness.term_key,
                                 full_witness_class_id(row.witness)),
            ))
            and source_classes.isdisjoint(missing_classes)
            and len(source_classes) + len(missing_classes)
            == len({full_witness_class_id(row) for row in required})
            and self.missing_from_source == _canonical_witnesses(
                self.missing_from_source, allow_empty=True,
            )
            and self.missing_outside_exact_fixed == _canonical_witnesses(
                self.missing_outside_exact_fixed, allow_empty=True,
            )
            and set(self.missing_outside_exact_fixed)
            <= set(self.missing_from_source)
            and self.termkey_fixed_but_full_witness_missing
            == _canonical_witnesses(
                self.termkey_fixed_but_full_witness_missing,
                allow_empty=True,
            )
            and set(self.termkey_fixed_but_full_witness_missing)
            <= set(self.missing_outside_exact_fixed)
            and self.inverse_operation_ids == tuple(sorted(set(
                self.inverse_operation_ids
            )))
            and all(valid_id(row) and row != self.operation_id
                    for row in self.inverse_operation_ids)
            and type(self.coemits_r1_minus) is bool
            and type(self.coemits_column_61843) is bool
            and (not self.coemits_r1_minus or self.coemits_column_61843)
            and type(self.signed_k4_face_operation) is bool
            and any(full_witness_class_id(row) == target_class
                    for row in target_side)
            and getattr(self.registry_object, "operation_id", None)
            == self.operation_id
            and getattr(self.registry_object, "tier", None) == self.tier
            and tuple(getattr(self.registry_object, "required_terms", ()))
            == self.required_terms
            and tuple(getattr(self.registry_object, "produced_terms", ()))
            == self.produced_terms
            and tuple(getattr(self.registry_object, "provenance_ids", ()))
            == self.provenance_ids
            and valid_id(self.row_id)
            and self.row_id == stable_digest(self._payload()),
            "interface incidence lost a side, prerequisite, or exact owner",
        )

    @classmethod
    def create(
        cls, *, target_role: str, direction: str,
        target_witness: TermWitness, operation_id: str, tier: str,
        required_terms: tuple[TermWitness, ...],
        produced_terms: tuple[TermWitness, ...],
        provenance_ids: tuple[str, ...],
        source_present: tuple[SourceOwnerBinding, ...],
        missing_from_source: tuple[TermWitness, ...],
        missing_outside_exact_fixed: tuple[TermWitness, ...],
        termkey_fixed_but_full_witness_missing: tuple[TermWitness, ...],
        inverse_operation_ids: tuple[str, ...], coemits_r1_minus: bool,
        coemits_column_61843: bool, signed_k4_face_operation: bool,
        registry_object: object,
    ) -> "InterfaceIncidenceRow":
        row = object.__new__(cls)
        values = locals()
        for name in (
            "target_role", "direction", "target_witness", "operation_id",
            "tier", "required_terms", "produced_terms", "provenance_ids",
            "source_present", "missing_from_source",
            "missing_outside_exact_fixed",
            "termkey_fixed_but_full_witness_missing",
            "inverse_operation_ids", "coemits_r1_minus",
            "coemits_column_61843", "signed_k4_face_operation",
            "registry_object",
        ):
            object.__setattr__(row, name, values[name])
        object.__setattr__(row, "row_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    @property
    def source_ready(self) -> bool:
        return not self.missing_from_source

    @property
    def exact_fixed_reachable(self) -> bool:
        return not self.missing_outside_exact_fixed

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan22_interface_incidence_v1",
            "target_role": self.target_role,
            "direction": self.direction,
            "target_witness": self.target_witness.to_data(),
            "target_witness_class_id": full_witness_class_id(
                self.target_witness
            ),
            "operation_id": self.operation_id,
            "tier": self.tier,
            "required_terms": [row.to_data() for row in self.required_terms],
            "produced_terms": [row.to_data() for row in self.produced_terms],
            "provenance_ids": list(self.provenance_ids),
            "source_present": [row.to_data() for row in self.source_present],
            "missing_from_source": [row.to_data()
                                    for row in self.missing_from_source],
            "missing_outside_exact_fixed": [
                row.to_data() for row in self.missing_outside_exact_fixed
            ],
            "termkey_fixed_but_full_witness_missing": [
                row.to_data()
                for row in self.termkey_fixed_but_full_witness_missing
            ],
            "inverse_operation_ids": list(self.inverse_operation_ids),
            "coemits_r1_minus": self.coemits_r1_minus,
            "coemits_column_61843": self.coemits_column_61843,
            "signed_k4_face_operation": self.signed_k4_face_operation,
        }

    def to_data(self) -> dict[str, object]:
        return {
            **self._payload(),
            "source_ready": self.source_ready,
            "exact_fixed_reachable": self.exact_fixed_reachable,
            "row_id": self.row_id,
        }


@dataclass(frozen=True, slots=True)
class Plan22InterfaceAtlas:
    source_future_id: str
    zero_operation_count: int
    nonalias_chart_count: int
    source_full_witness_count: int
    termkey_fixed_count: int
    exact_full_witness_fixed_count: int
    role_witnesses: tuple[RoleWitness, ...]
    two_hole_items: tuple[ChartInterfaceItem, ...]
    one_hole_x_items: tuple[ChartInterfaceItem, ...]
    incidences: tuple[InterfaceIncidenceRow, ...]
    signed_k4_context: object = field(compare=False, repr=False)
    interface_atlas_id: str = ""

    def __post_init__(self) -> None:
        from plan22_fixture_data import (
            EXPECTED_A_PLUS_PRODUCER_COUNT,
            EXPECTED_BYPASS_T_R2_COUNT, EXPECTED_JOINT_X_R1_COUNT,
            EXPECTED_CLEAN_R2_SUPPLIER_COUNT,
            EXPECTED_EXACT_FULL_WITNESS_FIXED_COUNT,
            EXPECTED_INTERFACE_ATLAS_ID,
            EXPECTED_NONALIAS_CHART_COUNT, EXPECTED_ONE_HOLE_X_COUNT,
            EXPECTED_R1_CONSUMER_COUNT, EXPECTED_R2_SUPPLIER_COUNT,
            EXPECTED_T_MINUS_PRODUCER_COUNT,
            EXPECTED_TWO_HOLE_COUNT, EXPECTED_TWO_HOLE_COLUMN_HISTOGRAM,
            EXPECTED_ZERO_OPERATION_COUNT, SOURCE_FUTURE_ID,
        )

        _require(
            self.source_future_id == SOURCE_FUTURE_ID
            and self.zero_operation_count == EXPECTED_ZERO_OPERATION_COUNT
            and self.nonalias_chart_count == EXPECTED_NONALIAS_CHART_COUNT
            and self.source_full_witness_count == 25
            and self.termkey_fixed_count == 726
            and self.exact_full_witness_fixed_count
            == EXPECTED_EXACT_FULL_WITNESS_FIXED_COUNT
            and self.role_witnesses == tuple(sorted(
                self.role_witnesses, key=lambda row: row.name,
            ))
            and {row.name for row in self.role_witnesses} == ROLE_NAMES
            and self.two_hole_items == tuple(sorted(
                self.two_hole_items, key=lambda row: row.item_id,
            ))
            and len(self.two_hole_items) == EXPECTED_TWO_HOLE_COUNT
            and all(len(row.missing_operands) == 2
                    for row in self.two_hole_items)
            and self.one_hole_x_items == tuple(sorted(
                self.one_hole_x_items, key=lambda row: row.item_id,
            ))
            and len(self.one_hole_x_items) == EXPECTED_ONE_HOLE_X_COUNT
            and all(row.classification == "one_hole_X_plus"
                    for row in self.one_hole_x_items)
            and sum(row.classification == "joint_X_plus_R1_minus"
                    for row in self.two_hole_items)
            == EXPECTED_JOINT_X_R1_COUNT
            and sum(row.classification == "bypass_T_minus_R2_plus"
                    for row in self.two_hole_items)
            == EXPECTED_BYPASS_T_R2_COUNT
            and tuple(sorted(Counter(
                row.pair_columns for row in self.two_hole_items
            ).items())) == EXPECTED_TWO_HOLE_COLUMN_HISTOGRAM
            and self.incidences == tuple(sorted(
                self.incidences,
                key=lambda row: (row.target_role, row.operation_id),
            ))
            and len({row.row_id for row in self.incidences})
            == len(self.incidences)
            and len(self.r1_consumers) == EXPECTED_R1_CONSUMER_COUNT
            and len(self.r2_suppliers) == EXPECTED_R2_SUPPLIER_COUNT
            and len(self.clean_r2_suppliers)
            == EXPECTED_CLEAN_R2_SUPPLIER_COUNT
            and len(self.a_plus_producers)
            == EXPECTED_A_PLUS_PRODUCER_COUNT
            and len(self.t_minus_producers)
            == EXPECTED_T_MINUS_PRODUCER_COUNT
            and valid_id(self.interface_atlas_id)
            and self.interface_atlas_id == EXPECTED_INTERFACE_ATLAS_ID
            and self.interface_atlas_id == stable_digest(self._payload()),
            "Plan-22 interface atlas is incomplete or stale",
        )

    def witness_for(self, name: str) -> TermWitness:
        rows = tuple(row.witness for row in self.role_witnesses
                     if row.name == name)
        _require(len(rows) == 1, f"unknown or duplicate interface role {name}")
        return rows[0]

    @property
    def atlas_id(self) -> str:
        """Compatibility alias for coordinator/foundation bindings."""

        return self.interface_atlas_id

    def _rows(self, target: str) -> tuple[InterfaceIncidenceRow, ...]:
        return tuple(row for row in self.incidences
                     if row.target_role == target)

    @property
    def joint_x_r1_items(self) -> tuple[ChartInterfaceItem, ...]:
        return tuple(row for row in self.two_hole_items
                     if row.classification == "joint_X_plus_R1_minus")

    @property
    def bypass_t_r2_items(self) -> tuple[ChartInterfaceItem, ...]:
        return tuple(row for row in self.two_hole_items
                     if row.classification == "bypass_T_minus_R2_plus")

    @property
    def r1_consumers(self) -> tuple[InterfaceIncidenceRow, ...]:
        return self._rows("R1_minus")

    @property
    def r2_suppliers(self) -> tuple[InterfaceIncidenceRow, ...]:
        return self._rows("R2_plus")

    @property
    def clean_r2_suppliers(self) -> tuple[InterfaceIncidenceRow, ...]:
        return tuple(row for row in self.r2_suppliers
                     if not row.coemits_column_61843)

    @property
    def noncoemitting_r2_suppliers(self) -> tuple[InterfaceIncidenceRow, ...]:
        """R2 suppliers omitting exact R1-, before the column collision gate."""

        return tuple(row for row in self.r2_suppliers
                     if not row.coemits_r1_minus)

    @property
    def r2_without_r1_suppliers(self) -> tuple[InterfaceIncidenceRow, ...]:
        return self.noncoemitting_r2_suppliers

    @property
    def a_plus_producers(self) -> tuple[InterfaceIncidenceRow, ...]:
        return self._rows("A_plus")

    @property
    def t_minus_producers(self) -> tuple[InterfaceIncidenceRow, ...]:
        return self._rows("T_minus")

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan22_interface_atlas_v1",
            "source_future_id": self.source_future_id,
            "zero_operation_count": self.zero_operation_count,
            "nonalias_chart_count": self.nonalias_chart_count,
            "source_full_witness_count": self.source_full_witness_count,
            "termkey_fixed_count": self.termkey_fixed_count,
            "exact_full_witness_fixed_count": self.exact_full_witness_fixed_count,
            "role_witnesses": [row.to_data() for row in self.role_witnesses],
            "two_hole_items": [row.to_data() for row in self.two_hole_items],
            "one_hole_x_items": [row.to_data()
                                 for row in self.one_hole_x_items],
            "incidences": [row.to_data() for row in self.incidences],
            "signed_k4_context_id": getattr(
                self.signed_k4_context, "context_id", None,
            ),
        }

    def to_data(self, *, include_rows: bool = True) -> dict[str, object]:
        data = self._payload()
        data.update({
            "two_hole_count": len(self.two_hole_items),
            "one_hole_X_count": len(self.one_hole_x_items),
            "joint_X_R1_count": len(self.joint_x_r1_items),
            "bypass_T_R2_count": len(self.bypass_t_r2_items),
            "two_hole_column_histogram": [
                [list(columns), count] for columns, count in sorted(Counter(
                    row.pair_columns for row in self.two_hole_items
                ).items())
            ],
            "R1_consumer_count": len(self.r1_consumers),
            "R2_supplier_count": len(self.r2_suppliers),
            "clean_R2_supplier_count": len(self.clean_r2_suppliers),
            "clean_R2_exact_fixed_reachable_count": sum(
                row.exact_fixed_reachable for row in self.clean_r2_suppliers
            ),
            "noncoemitting_R2_supplier_count": len(
                self.noncoemitting_r2_suppliers
            ),
            "A_plus_producer_count": len(self.a_plus_producers),
            "T_minus_producer_count": len(self.t_minus_producers),
            "source_ready_histogram": dict(sorted(Counter(
                row.target_role for row in self.incidences if row.source_ready
            ).items())),
            "exact_fixed_reachable_histogram": dict(sorted(Counter(
                row.target_role for row in self.incidences
                if row.exact_fixed_reachable
            ).items())),
            "interface_atlas_id": self.interface_atlas_id,
        })
        if not include_rows:
            data.update({
                "role_witness_sha256": stable_digest(data["role_witnesses"]),
                "two_hole_sha256": stable_digest(data["two_hole_items"]),
                "one_hole_X_sha256": stable_digest(data["one_hole_x_items"]),
                "incidence_sha256": stable_digest(data["incidences"]),
                "role_witnesses": [], "two_hole_items": [],
                "one_hole_x_items": [], "incidences": [],
            })
        return data


def create_chart_interface_item(**values: object) -> ChartInterfaceItem:
    """Construct a strict chart row while binding its canonical digest."""

    row = object.__new__(ChartInterfaceItem)
    for name in (
        "item_id", "context_result_id", "reason", "normal_form",
        "missing_operands", "leaf_resources", "zero_steps", "depth",
        "junction_witness_count", "derivation_ids", "alias_operation_ids",
        "classification",
    ):
        object.__setattr__(row, name, values[name])
    object.__setattr__(row, "record_id", stable_digest(row._payload()))
    row.__post_init__()
    return row


__all__ = [
    "ChartInterfaceItem", "InterfaceIncidenceRow", "LeafResourceBinding",
    "OneHoleChartItem", "Plan22InterfaceAtlas", "Plan22RecordError",
    "RoleWitness", "SourceOwnerBinding", "TwoHoleChartItem",
    "ZeroStepBinding", "create_chart_interface_item",
    "full_witness_class_id", "full_witness_class_payload", "valid_id",
]
