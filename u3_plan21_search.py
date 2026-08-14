#!/usr/bin/env python3
"""Deterministic bounded constructor chart for Plan 21.

The chart never applies an open presentation to coordinates.  Its roots are
closed same-boundary differences, unary steps are exact full-factor zero
relations, and a separate final agenda asks the named coordinate context
whether a nonalias external equality is literally applicable.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import Callable, Iterable, Mapping, Sequence

from plan14_records import SparseEntries
from plan21_records import (
    AbstractConstructorItem, ApplicableConstructorItem, ConstructorCursor,
    ExternalNormalForm, TermKey, WitnessOperand, canonical_term, term_data,
    valid_id,
)
from u3_branch import stable_digest
from u3_plan21_boundary import BoundaryAtlas, _cancel_external


MAX_PROPOSALS = 500_000
MAX_ABSTRACT_ITEMS = 100_000
MAX_APPLICABLE_ITEMS = 50_000
MAX_NORMAL_FORM_REPLAYS = 25_000
MAX_ZERO_STEPS = 2
MAX_EXTERNAL_JUNCTION_WITNESSES = 8


class Plan21SearchError(ValueError):
    """The constructor agenda, exact rewrite, or cursor is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan21SearchError(message)


def _operand(value: object) -> WitnessOperand:
    if type(value) is WitnessOperand:
        return value  # type: ignore[return-value]
    key = getattr(value, "term_key", None)
    factors = getattr(value, "factors", None)
    _require(key is not None and factors is not None,
             "chart endpoint lacks a full factor witness")
    return WitnessOperand.create(
        key, tuple(tuple(row) for row in factors),
    )


def _operand_rows(values: Iterable[object]) -> tuple[WitnessOperand, ...]:
    return tuple(sorted((_operand(row) for row in values), key=lambda row: (
        row.term_key, row.witness_id,
    )))


def _operation_id(value: object) -> str:
    identifier = getattr(
        value, "operation_id", getattr(value, "production_id", None),
    )
    _require(valid_id(identifier), "zero operation has no stable exact ID")
    return identifier  # type: ignore[return-value]


def _side_key(
    required: Sequence[WitnessOperand], produced: Sequence[WitnessOperand],
) -> tuple[tuple[WitnessOperand, ...], tuple[WitnessOperand, ...]]:
    return tuple(required), tuple(produced)


def _equality_id(
    required: Sequence[WitnessOperand], produced: Sequence[WitnessOperand],
) -> str:
    return stable_digest({
        "schema": "plan21_external_equality_key_v1",
        "boundary": [],
        "required": [row.to_data() for row in required],
        "produced": [row.to_data() for row in produced],
    })


def _junction_count(normal: ExternalNormalForm) -> int:
    from u3_anchor import spatial_class
    from u3_compiler import compile_columns

    columns = compile_columns()
    return sum(
        spatial_class(columns[row.column]) == "junction"
        for row in normal.required_operands + normal.produced_operands
    )


def _target_multiplicity(
    normal: ExternalNormalForm, target: WitnessOperand,
) -> int:
    return sum(row == target for row in normal.produced_operands)


@dataclass(frozen=True, slots=True)
class ConstructorProposal:
    proposal_id: str
    stage: str
    payload: tuple[object, ...]

    def __post_init__(self) -> None:
        _require(
            valid_id(self.proposal_id)
            and self.stage in {"substitute", "coordinate"}
            and type(self.payload) is tuple and self.payload
            and self.proposal_id == stable_digest(self._payload()),
            "constructor proposal is malformed",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan21_constructor_proposal_v1",
            "stage": self.stage,
            "payload": list(self.payload),
        }

    @classmethod
    def create(
        cls, stage: str, payload: tuple[object, ...],
    ) -> "ConstructorProposal":
        body = {
            "schema": "plan21_constructor_proposal_v1",
            "stage": stage,
            "payload": list(payload),
        }
        return cls(stable_digest(body), stage, payload)

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "proposal_id": self.proposal_id}


@dataclass(frozen=True, slots=True)
class ZeroStepDescriptor:
    descriptor_id: str
    operation_id: str
    tier: str
    orientation: int
    side: str

    def __post_init__(self) -> None:
        _require(
            valid_id(self.descriptor_id) and valid_id(self.operation_id)
            and self.orientation in {-1, 1}
            and self.side in {"required", "produced"}
            and self.descriptor_id == stable_digest(self._payload()),
            "zero-step descriptor is malformed",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan21_zero_step_descriptor_v1",
            "operation_id": self.operation_id,
            "tier": self.tier,
            "orientation": self.orientation,
            "side": self.side,
        }

    @classmethod
    def create(
        cls, operation_id: str, tier: str, orientation: int, side: str,
    ) -> "ZeroStepDescriptor":
        payload = {
            "schema": "plan21_zero_step_descriptor_v1",
            "operation_id": operation_id, "tier": tier,
            "orientation": orientation, "side": side,
        }
        return cls(stable_digest(payload), operation_id, tier,
                   orientation, side)

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "descriptor_id": self.descriptor_id}


@dataclass(frozen=True, slots=True)
class CoordinateAttempt:
    abstract_item_id: str
    reason: str
    context_result_id: str
    missing_required_terms: tuple[TermKey, ...] = ()
    missing_required_operands: tuple[WitnessOperand, ...] = ()
    alias_operation_ids: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        _require(valid_id(self.abstract_item_id)
                 and type(self.reason) is str and self.reason
                 and valid_id(self.context_result_id)
                 and self.missing_required_terms == tuple(sorted(set(
                     canonical_term(row) for row in self.missing_required_terms
                 )))
                 and self.missing_required_operands == tuple(sorted(
                     self.missing_required_operands,
                     key=lambda row: (row.term_key, row.witness_id),
                 ))
                 and tuple(row.term_key
                           for row in self.missing_required_operands)
                 == self.missing_required_terms
                 and self.alias_operation_ids == tuple(sorted(set(
                     self.alias_operation_ids
                 )))
                 and all(valid_id(row) for row in self.alias_operation_ids),
                 "coordinate-attempt record is malformed")

    def to_data(self) -> dict[str, object]:
        return {
            "abstract_item_id": self.abstract_item_id,
            "reason": self.reason,
            "context_result_id": self.context_result_id,
            "missing_required_terms": [term_data(row)
                                       for row in self.missing_required_terms],
            "missing_required_operands": [row.to_data()
                                          for row in self.missing_required_operands],
            "alias_operation_ids": list(self.alias_operation_ids),
        }


@dataclass(frozen=True, slots=True)
class OpenLeafContext:
    presentation_id: str
    goal_pair: tuple[int, int]
    active_columns: tuple[int, ...]
    resource_ids: tuple[str, ...]
    context_id: str

    def __post_init__(self) -> None:
        _require(
            valid_id(self.presentation_id)
            and self.goal_pair == (266, 374)
            and self.active_columns
            == tuple(sorted(set(self.active_columns)))
            and self.resource_ids == tuple(sorted(set(self.resource_ids)))
            and bool(self.resource_ids)
            and valid_id(self.context_id)
            and self.context_id == stable_digest(self._payload()),
            "open-leaf context is malformed",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan21_open_leaf_context_v1",
            "presentation_id": self.presentation_id,
            "goal_pair": list(self.goal_pair),
            "active_columns": list(self.active_columns),
            "resource_ids": list(self.resource_ids),
        }

    @classmethod
    def create(cls, row: object) -> "OpenLeafContext":
        payload = {
            "schema": "plan21_open_leaf_context_v1",
            "presentation_id": getattr(row, "presentation_id"),
            "goal_pair": list(getattr(row, "goal_pair")),
            "active_columns": list(getattr(row, "active_columns")),
            "resource_ids": list(getattr(row, "context_resource_ids")),
        }
        return cls(
            getattr(row, "presentation_id"), getattr(row, "goal_pair"),
            getattr(row, "active_columns"),
            getattr(row, "context_resource_ids"), stable_digest(payload),
        )

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "context_id": self.context_id}


@dataclass(slots=True)
class _EqualityState:
    equality_id: str
    normal_form: ExternalNormalForm
    depth: int
    derivation_ids: set[str]
    alias_operation_ids: set[str] = field(default_factory=set)


@dataclass(frozen=True, slots=True)
class _Rewrite:
    operation_id: str
    tier: str
    orientation: int
    source: tuple[WitnessOperand, ...]
    replacement: tuple[WitnessOperand, ...]


@dataclass(frozen=True, slots=True)
class _CoordinateEvaluation:
    applicable: ApplicableConstructorItem | None
    reason: str
    context_result_id: str
    missing_required_terms: tuple[TermKey, ...]
    missing_required_operands: tuple[WitnessOperand, ...]
    application: object | None = field(compare=False, repr=False)


@dataclass(frozen=True, slots=True)
class ConstructorChartResult:
    boundary_atlas_id: str
    source_atlas_id: str
    zero_operation_ids: tuple[str, ...]
    target_operand: WitnessOperand
    base_comparison_count: int
    base_equality_count: int
    leaf_contexts: tuple[OpenLeafContext, ...]
    zero_step_descriptors: tuple[ZeroStepDescriptor, ...]
    proposal_schedule: tuple[ConstructorProposal, ...]
    processed_proposal_ids: tuple[str, ...]
    outcome_counts: tuple[tuple[str, int], ...]
    abstract_items: tuple[AbstractConstructorItem, ...]
    applicable_items: tuple[ApplicableConstructorItem, ...]
    coordinate_attempts: tuple[CoordinateAttempt, ...]
    normal_form_replay_count: int
    ambiguity_replay_count: int
    coordinate_status: str
    cursor: ConstructorCursor | None
    selected_item_id: str | None
    selection_status: str
    selected_effect: object | None = field(compare=False, repr=False)
    result_id: str

    def __post_init__(self) -> None:
        schedule_ids = tuple(row.proposal_id for row in self.proposal_schedule)
        _require(
            valid_id(self.boundary_atlas_id)
            and valid_id(self.source_atlas_id)
            and self.zero_operation_ids
            == tuple(sorted(set(self.zero_operation_ids)))
            and all(valid_id(row) for row in self.zero_operation_ids)
            and type(self.target_operand) is WitnessOperand
            and self.base_comparison_count == 34
            and 1 <= self.base_equality_count <= self.base_comparison_count
            and self.leaf_contexts == tuple(sorted(
                self.leaf_contexts, key=lambda row: row.presentation_id,
            ))
            and all(set(item.open_leaf_ids) <= {
                row.presentation_id for row in self.leaf_contexts
            } for item in self.abstract_items)
            and self.zero_step_descriptors == tuple(sorted(
                self.zero_step_descriptors, key=lambda row: row.descriptor_id,
            ))
            and len(schedule_ids) == len(set(schedule_ids))
            and schedule_ids[:len(self.processed_proposal_ids)]
            == self.processed_proposal_ids
            and self.outcome_counts == tuple(sorted(self.outcome_counts))
            and all(count >= 0 for _, count in self.outcome_counts)
            and self.abstract_items == tuple(sorted(
                self.abstract_items, key=lambda row: row.item_id,
            ))
            and self.applicable_items == tuple(sorted(
                self.applicable_items, key=lambda row: row.item_id,
            ))
            and self.coordinate_attempts == tuple(sorted(
                self.coordinate_attempts,
                key=lambda row: (row.abstract_item_id, row.context_result_id),
            ))
            and self.normal_form_replay_count >= 0
            and self.ambiguity_replay_count >= 0
            and self.coordinate_status in {
                "complete", "capped", "not_requested",
            }
            and ((self.cursor is None and self.coordinate_status != "capped")
                 or (self.cursor is not None
                     and self.coordinate_status == "capped"))
            and self.selection_status in {
                "no_nonalias_coordinate_applicable", "chart_capped",
                "selected_replay_complete", "selected_replay_blocked",
            }
            and ((self.selected_effect is None
                  and self.selected_item_id is None)
                 or (self.selected_effect is not None
                     and valid_id(self.selected_item_id)
                     and self.selected_item_id in {
                         row.abstract_item_id for row in self.applicable_items
                     })),
            "constructor chart accounting is malformed",
        )
        _require(valid_id(self.result_id)
                 and self.result_id == stable_digest(self._payload()),
                 "constructor chart result ID is stale")

    @property
    def complete(self) -> bool:
        return self.cursor is None

    @property
    def scheduled_proposal_ids(self) -> tuple[str, ...]:
        return tuple(row.proposal_id for row in self.proposal_schedule)

    @property
    def absorbed_constructor_count(self) -> int:
        value = self.selected_effect
        if value is None:
            return 0
        protected = getattr(value, "final_protected", None)
        return int(
            getattr(protected, "m_lost", False)
            or getattr(value, "reason", "") == "constructed_T_did_not_survive"
        )

    @property
    def nonalias_abstract_count(self) -> int:
        return sum(row.reason != "known_external_equality_alias"
                   for row in self.coordinate_attempts)

    @property
    def blocked_reason_histogram(self) -> Mapping[str, int]:
        return dict(sorted(Counter(
            row.reason for row in self.coordinate_attempts
            if row.reason not in {
                "known_external_equality_alias", "applied",
                "applied_by_supplied_checker",
            }
        ).items()))

    @property
    def minimal_blocked_obstruction(self) -> Mapping[str, object] | None:
        by_id = {row.item_id: row for row in self.abstract_items}
        blocked = tuple(
            row for row in self.coordinate_attempts
            if row.reason not in {
                "known_external_equality_alias", "applied",
                "applied_by_supplied_checker",
            }
        )
        if not blocked:
            return None
        row = min(blocked, key=lambda value: (
            len(value.missing_required_terms),
            len(by_id[value.abstract_item_id].normal_form.required_operands),
            by_id[value.abstract_item_id].depth, value.abstract_item_id,
        ))
        item = by_id[row.abstract_item_id]
        return self._obstruction_data(row, item)

    @property
    def one_hole_obstructions(self) -> tuple[Mapping[str, object], ...]:
        by_id = {row.item_id: row for row in self.abstract_items}
        rows = tuple(
            row for row in self.coordinate_attempts
            if row.reason != "known_external_equality_alias"
            and len(row.missing_required_operands) == 1
        )
        return tuple(self._obstruction_data(row, by_id[row.abstract_item_id])
                     for row in sorted(rows, key=lambda value: (
                         len(by_id[value.abstract_item_id]
                             .normal_form.required_operands),
                         by_id[value.abstract_item_id].depth,
                         value.abstract_item_id,
                     )))

    @staticmethod
    def _obstruction_data(
        row: CoordinateAttempt, item: AbstractConstructorItem,
    ) -> Mapping[str, object]:
        return {
            **row.to_data(),
            "required_side_size": len(item.normal_form.required_operands),
            "zero_step_depth": item.depth,
            "normal_form_id": item.normal_form.normal_form_id,
            "open_leaf_ids": list(item.open_leaf_ids),
            "zero_step_descriptors": list(item.zero_step_descriptors),
            "derivation_ids": list(item.derivation_ids),
            "external_normal_form": item.normal_form.to_data(),
        }

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan21_constructor_chart_result_v1",
            "boundary_atlas_id": self.boundary_atlas_id,
            "source_atlas_id": self.source_atlas_id,
            "zero_operation_ids": list(self.zero_operation_ids),
            "target_operand": self.target_operand.to_data(),
            "base_comparison_count": self.base_comparison_count,
            "base_equality_count": self.base_equality_count,
            "leaf_contexts": [row.to_data() for row in self.leaf_contexts],
            "zero_step_descriptors": [row.to_data()
                                      for row in self.zero_step_descriptors],
            "proposal_schedule": [row.to_data()
                                  for row in self.proposal_schedule],
            "processed_proposal_ids": list(self.processed_proposal_ids),
            "outcome_counts": [list(row) for row in self.outcome_counts],
            "abstract_item_ids": [row.item_id for row in self.abstract_items],
            "applicable_item_ids": [row.item_id
                                    for row in self.applicable_items],
            "coordinate_attempts": [row.to_data()
                                    for row in self.coordinate_attempts],
            "normal_form_replay_count": self.normal_form_replay_count,
            "ambiguity_replay_count": self.ambiguity_replay_count,
            "coordinate_status": self.coordinate_status,
            "cursor": None if self.cursor is None else self.cursor.to_data(),
            "selected_item_id": self.selected_item_id,
            "selection_status": self.selection_status,
            "selected_effect": (None if self.selected_effect is None else
                                self.selected_effect.to_data()),
        }

    def to_data(self, *, include_items: bool = True) -> dict[str, object]:
        data = self._payload()
        if not include_items:
            data.update({
                "zero_operation_count": len(self.zero_operation_ids),
                "zero_operation_order_sha256": _digest_ids(
                    "plan21_zero_operation_order_v1",
                    self.zero_operation_ids,
                ),
                "zero_operation_ids": [],
                "zero_step_descriptor_count": len(
                    self.zero_step_descriptors
                ),
                "zero_step_descriptor_sha256": stable_digest({
                    "schema": "plan21_zero_step_descriptor_ledger_v1",
                    "rows": [row.to_data()
                             for row in self.zero_step_descriptors],
                }),
                "zero_step_descriptors": [],
                "leaf_context_count": len(self.leaf_contexts),
                "leaf_context_sha256": stable_digest({
                    "schema": "plan21_open_leaf_context_ledger_v1",
                    "rows": [row.to_data() for row in self.leaf_contexts],
                }),
                "leaf_contexts": [],
                "proposal_schedule_sha256": stable_digest({
                    "schema": "plan21_proposal_schedule_v1",
                    "rows": [row.to_data() for row in self.proposal_schedule],
                }),
                "proposal_schedule": [],
                "processed_prefix_sha256": _digest_ids(
                    "plan21_processed_prefix_v1",
                    self.processed_proposal_ids,
                ),
                "processed_proposal_ids": [],
                "coordinate_attempt_sha256": stable_digest({
                    "schema": "plan21_coordinate_attempt_ledger_v1",
                    "rows": [row.to_data()
                             for row in self.coordinate_attempts],
                }),
                "coordinate_attempts": [],
            })
        data.update({
            "status": "complete" if self.complete else "unknown",
            "complete": self.complete,
            "proposal_count": len(self.proposal_schedule),
            "processed_proposal_count": len(self.processed_proposal_ids),
            "abstract_item_count": len(self.abstract_items),
            "applicable_item_count": len(self.applicable_items),
            "nonalias_abstract_count": self.nonalias_abstract_count,
            "coordinate_attempt_count": sum(
                row.reason != "known_external_equality_alias"
                for row in self.coordinate_attempts
            ),
            "alias_attempt_count": sum(
                row.reason == "known_external_equality_alias"
                for row in self.coordinate_attempts
            ),
            "alias_operation_histogram": dict(sorted(Counter(
                operation_id
                for row in self.coordinate_attempts
                if row.reason == "known_external_equality_alias"
                for operation_id in row.alias_operation_ids
            ).items())),
            "alias_orientation_semantics": (
                "forward IDs are registered directions; reverse matches "
                "are known mathematical equalities only"
            ),
            "blocked_reason_histogram": self.blocked_reason_histogram,
            "missing_required_cardinality_histogram": dict(sorted(Counter(
                len(row.missing_required_terms)
                for row in self.coordinate_attempts
            ).items())),
            "minimal_blocked_obstruction": self.minimal_blocked_obstruction,
            "one_hole_obstructions": list(self.one_hole_obstructions),
            "absorbed_constructor_count": self.absorbed_constructor_count,
            "abstract_items": ([row.to_data() for row in self.abstract_items]
                               if include_items else []),
            "applicable_items": ([row.to_data()
                                  for row in self.applicable_items]
                                 if include_items else []),
            "result_id": self.result_id,
        })
        return data


def _replace_multiset(
    values: Sequence[WitnessOperand], source: Sequence[WitnessOperand],
    replacement: Sequence[WitnessOperand],
) -> tuple[WitnessOperand, ...] | None:
    have = Counter(values)
    need = Counter(source)
    if any(have[row] < count for row, count in need.items()):
        return None
    have.subtract(need)
    have.update(replacement)
    return tuple(sorted(
        (row for row, count in have.items() for _ in range(count)),
        key=lambda row: (row.term_key, row.witness_id),
    ))


def _materialize(
    states: Mapping[
        tuple[tuple[WitnessOperand, ...], tuple[WitnessOperand, ...]],
        _EqualityState,
    ],
) -> tuple[AbstractConstructorItem, ...]:
    output = []
    for state in sorted(states.values(), key=lambda row: row.equality_id):
        normal = state.normal_form
        leaves = tuple(sorted(row for row, _ in normal.leaf_orientations))
        output.append(AbstractConstructorItem.create(
            normal, leaves, normal.zero_step_ids, _junction_count(normal),
            state.depth, tuple(sorted(state.derivation_ids)),
        ))
    return tuple(sorted(output, key=lambda row: row.item_id))


def _digest_ids(schema: str, values: Sequence[str]) -> str:
    return stable_digest({"schema": schema, "ids": list(values)})


def _cursor(
    source_atlas_id: str, proposal: ConstructorProposal,
    processed: Sequence[str], abstract: Sequence[AbstractConstructorItem],
    applicable: Sequence[ApplicableConstructorItem], *,
    maximum_proposals: int, maximum_abstract_items: int,
    maximum_applicable_items: int, maximum_normal_form_replays: int,
    stop_reason: str,
) -> ConstructorCursor:
    abstract_ids = tuple(row.item_id for row in abstract)
    applicable_ids = tuple(row.item_id for row in applicable)
    return ConstructorCursor.create(
        source_atlas_id, proposal.proposal_id, proposal.payload,
        len(processed), _digest_ids("plan21_processed_prefix_v1", processed),
        len(abstract), _digest_ids("plan21_retained_abstract_v1", abstract_ids),
        len(applicable),
        _digest_ids("plan21_retained_applicable_v1", applicable_ids),
        maximum_proposals, maximum_abstract_items,
        maximum_applicable_items, maximum_normal_form_replays,
        MAX_ZERO_STEPS, stop_reason,
    )


def _zero_operations(value: object) -> tuple[object, ...]:
    z2 = getattr(value, "z2", None)
    rows = getattr(z2, "operations", None)
    if rows is None:
        rows = getattr(value, "operations", value)
    return tuple(rows)


_ALPHABET_CACHE: dict[tuple[int, int], tuple[
    object, object, tuple[object, ...], tuple[str, ...],
    Mapping[tuple[tuple[WitnessOperand, ...],
                  tuple[WitnessOperand, ...]], tuple[str, ...]],
    Mapping[WitnessOperand, tuple[_Rewrite, ...]],
]] = {}


def _compiled_alphabet(
    zero_closures: object, bindings: object,
) -> tuple[
    tuple[object, ...], tuple[str, ...],
    Mapping[tuple[tuple[WitnessOperand, ...],
                  tuple[WitnessOperand, ...]], tuple[str, ...]],
    Mapping[WitnessOperand, tuple[_Rewrite, ...]],
]:
    """Compile factor-resolved demand indices once per immutable live input."""

    key = id(zero_closures), id(bindings)
    cached = _ALPHABET_CACHE.get(key)
    if cached is not None and cached[0] is zero_closures \
            and cached[1] is bindings:
        return cached[2], cached[3], cached[4], cached[5]
    operations = tuple(sorted(
        _zero_operations(zero_closures), key=_operation_id,
    ))
    operation_ids = tuple(_operation_id(row) for row in operations)
    _require(len(operation_ids) == len(set(operation_ids)),
             "zero alphabet duplicated an operation ID")
    aliases = _alias_index(operations, bindings)
    index: dict[WitnessOperand, list[_Rewrite]] = defaultdict(list)
    for row in operations:
        required = _operand_rows(getattr(row, "required_terms"))
        produced = _operand_rows(getattr(row, "produced_terms"))
        _require(required and produced and _side_key(required, produced)
                 != _side_key(produced, required),
                 "zero operation is empty or tautologically oriented")
        tier = str(getattr(row, "tier", "Z1"))
        for orientation, source, replacement in (
            (1, required, produced), (-1, produced, required),
        ):
            rewrite = _Rewrite(
                _operation_id(row), tier, orientation, source, replacement,
            )
            index[min(source, key=lambda item: (
                item.term_key, item.witness_id,
            ))].append(rewrite)
    frozen_index = {row: tuple(values) for row, values in index.items()}
    _ALPHABET_CACHE[key] = (
        zero_closures, bindings, operations, operation_ids,
        aliases, frozen_index,
    )
    return operations, operation_ids, aliases, frozen_index


def _target_operand(boundary: BoundaryAtlas, bindings: object) -> WitnessOperand:
    target = getattr(bindings, "T", None)
    if target is not None:
        return _operand(target)
    row = boundary.presentation_by_id[boundary.target_presentation_id]
    matches = tuple(item for item in row.produced_operands
                    if item.column == 61_348)
    _require(len(matches) == 1, "target presentation lost its unique T witness")
    return matches[0]


def _alias_index(
    operations: Sequence[object], bindings: object,
) -> Mapping[
    tuple[tuple[WitnessOperand, ...], tuple[WitnessOperand, ...]],
    tuple[str, ...],
]:
    output: dict[
        tuple[tuple[WitnessOperand, ...], tuple[WitnessOperand, ...]], set[str]
    ] = defaultdict(set)
    inherited = ()
    foundation = getattr(bindings, "foundation", None)
    if foundation is not None:
        inherited = tuple(getattr(foundation, "relations", ())) + tuple(
            getattr(foundation, "terminal_shelf", ())
        )
    for row in tuple(operations) + tuple(inherited):
        required = _operand_rows(getattr(row, "required_terms"))
        produced = _operand_rows(getattr(row, "produced_terms"))
        identifier = _operation_id(row)
        output[_side_key(required, produced)].add(identifier)
        output[_side_key(produced, required)].add(identifier)
    return {key: tuple(sorted(ids)) for key, ids in output.items()}


def _closed_candidate(item: AbstractConstructorItem) -> object:
    from tensor_scheme import MatrixFormat, RankOneTerm
    from exact_linalg import Z
    from u3_plan18_cover import witness_from_rank_one
    from u3_plan21_context import ClosedCandidate

    def witness(row: WitnessOperand) -> object:
        space = MatrixFormat(3, 3, 3).tensor_space(Z)
        value = witness_from_rank_one(
            row.column, RankOneTerm(space, row.factors),
        )
        _require(value.term_key == row.term_key,
                 "chart operand failed TermWitness reconstruction")
        return value

    normal = item.normal_form
    return ClosedCandidate(
        item.item_id,
        tuple(witness(row) for row in normal.required_operands),
        tuple(witness(row) for row in normal.produced_operands),
        (), item.derivation_ids,
    )


def _default_coordinate_checker(
    item: AbstractConstructorItem, boundary: BoundaryAtlas,
    bindings: object, owner_ledger: object,
) -> _CoordinateEvaluation:
    from u3_plan21_boundary import EXPECTED_TARGET_GOAL_PAIR
    from u3_plan21_context import apply_closed_candidate

    _require(
        getattr(owner_ledger, "source_future_id", None)
        == getattr(bindings, "source_state").future_id,
        "owner ledger belongs to a different named source",
    )
    rows = boundary.presentation_by_id
    leaf_rows = tuple(rows[row] for row in item.open_leaf_ids)
    _require(
        leaf_rows
        and {row.goal_pair for row in leaf_rows} == {EXPECTED_TARGET_GOAL_PAIR}
        and all(row.provenance_ids for row in leaf_rows),
        "open-leaf goal/resource context is incompatible",
    )
    candidate = _closed_candidate(item)
    result = apply_closed_candidate(
        candidate, getattr(bindings, "source_state"), maximum_weight=32,
    )
    context_result_id = stable_digest({
        "schema": "plan21_coordinate_attempt_v1",
        "application": result.to_data(include_terms=True),
    })
    live = {row.term_key for row in getattr(bindings, "source_terms")}
    # Coordinate applicability is keyed by exact source endpoints, not by
    # their multiplicity in the abstract equality.  In particular, the
    # repeated-endpoint rejection rows can contain the same missing operand
    # more than once.  Retain one literal factor witness per missing TermKey;
    # the normal form below still records the full multiset multiplicity.
    missing_by_term: dict[TermKey, WitnessOperand] = {}
    for row in item.normal_form.required_operands:
        if row.term_key not in live:
            old = missing_by_term.setdefault(row.term_key, row)
            _require(old == row,
                     "one missing TermKey acquired conflicting witnesses")
    missing_operands = tuple(sorted(
        missing_by_term.values(),
        key=lambda row: (row.term_key, row.witness_id),
    ))
    missing = tuple(row.term_key for row in missing_operands)
    if not result.applied:
        return _CoordinateEvaluation(
            None, result.reason, context_result_id,
            missing, missing_operands, result,
        )
    assert result.effect is not None
    protected = result.protected
    consumed = (() if protected is None else tuple(sorted(set(
        row.term_key for row in protected.consumed
    ))))
    restored = (() if protected is None else tuple(sorted(set(
        row.term_key for row in protected.restored_same_owner
    ))))
    applicable = ApplicableConstructorItem.create(
        item.item_id, result.effect.source_future_id,
        tuple(sorted(result.effect.owner_assignment)), consumed, restored,
        result.effect.incidence_id,
    )
    return _CoordinateEvaluation(
        applicable, "applied", context_result_id, (), (), result,
    )


def _run(
    boundary: BoundaryAtlas, zero_closures: object, bindings: object,
    owner_ledger: object, *, maximum_proposals: int,
    maximum_abstract_items: int, maximum_applicable_items: int,
    maximum_normal_form_replays: int,
    applicability_checker: Callable[[AbstractConstructorItem], object] | None,
) -> ConstructorChartResult:
    _require(type(boundary) is BoundaryAtlas,
             "constructor chart needs the strict boundary atlas")
    operations, operation_ids, alias_index, rewrite_index = \
        _compiled_alphabet(zero_closures, bindings)
    target = _target_operand(boundary, bindings)
    from u3_plan21_boundary import EXPECTED_TARGET_GOAL_PAIR
    _require(
        {row.goal_pair for row in boundary.target_presentations}
        == {EXPECTED_TARGET_GOAL_PAIR}
        and all(
            boundary.presentation_by_id[row.left_presentation_id].goal_pair
            == boundary.presentation_by_id[row.right_presentation_id].goal_pair
            == EXPECTED_TARGET_GOAL_PAIR
            for row in boundary.target_relative_comparisons
        ),
        "target-fiber leaves have incompatible goal/resource partitions",
    )
    leaf_contexts = tuple(sorted(
        (OpenLeafContext.create(row) for row in boundary.target_presentations),
        key=lambda row: row.presentation_id,
    ))
    source_atlas_id = stable_digest({
        "schema": "plan21_constructor_chart_source_v1",
        "boundary_atlas_id": boundary.atlas_id,
        "zero_operation_ids": list(operation_ids),
        "target_operand": target.to_data(),
        "source_future_id": getattr(bindings, "source_state").future_id,
    })

    states: dict[
        tuple[tuple[WitnessOperand, ...], tuple[WitnessOperand, ...]],
        _EqualityState,
    ] = {}
    frontier: list[_EqualityState] = []
    for comparison in boundary.target_relative_comparisons:
        normal = comparison.target_normal_form
        assert normal is not None
        _require(not normal.boundary_entries,
                 "raw boundary row entered the coordinate chart")
        if _target_multiplicity(normal, target) != 1:
            continue
        key = _side_key(normal.required_operands, normal.produced_operands)
        derivation = stable_digest({
            "schema": "plan21_base_comparison_derivation_v1",
            "comparison_id": comparison.comparison_id,
        })
        aliases = set(comparison.alias_operation_ids)
        aliases.update(alias_index.get(key, ()))
        old = states.get(key)
        if old is None:
            state = _EqualityState(
                _equality_id(*key), normal, 0, {derivation}, aliases,
            )
            states[key] = state
            frontier.append(state)
        else:
            old.derivation_ids.add(derivation)
            old.alias_operation_ids.update(aliases)
    _require(maximum_abstract_items >= len(states),
             "the fixed 34-row base fiber cannot be runtime-capped")

    schedule: list[ConstructorProposal] = []
    processed: list[str] = []
    outcomes: Counter[str] = Counter()
    normal_form_replays = 0
    ambiguity = 0
    cursor = None
    descriptors: dict[str, ZeroStepDescriptor] = {}

    for depth in range(MAX_ZERO_STEPS):
        candidates: dict[str, tuple[_EqualityState, _Rewrite, str]] = {}
        for state in sorted(frontier, key=lambda row: row.equality_id):
            for side_name, side in (
                ("required", state.normal_form.required_operands),
                ("produced", state.normal_form.produced_operands),
            ):
                for anchor in set(side):
                    for rewrite in rewrite_index.get(anchor, ()):
                        if _replace_multiset(side, rewrite.source,
                                             rewrite.replacement) is None:
                            continue
                        payload = (
                            "substitute", depth + 1, rewrite.tier,
                            state.equality_id, rewrite.operation_id,
                            rewrite.orientation, side_name,
                        )
                        proposal = ConstructorProposal.create(
                            "substitute", payload,
                        )
                        candidates[proposal.proposal_id] = (
                            state, rewrite, side_name,
                        )
        rank = tuple(sorted(
            ((ConstructorProposal.create("substitute", (
                "substitute", depth + 1, rewrite.tier,
                state.equality_id, rewrite.operation_id,
                rewrite.orientation, side_name,
            )), state, rewrite, side_name)
             for state, rewrite, side_name in candidates.values()),
            key=lambda row: row[0].payload,
        ))
        schedule.extend(row[0] for row in rank)
        next_frontier = []
        for proposal, state, rewrite, side_name in rank:
            if len(processed) >= maximum_proposals:
                abstract = _materialize(states)
                cursor = _cursor(
                    source_atlas_id, proposal, processed, abstract, (),
                    maximum_proposals=maximum_proposals,
                    maximum_abstract_items=maximum_abstract_items,
                    maximum_applicable_items=maximum_applicable_items,
                    maximum_normal_form_replays=maximum_normal_form_replays,
                    stop_reason="maximum_proposals",
                )
                break
            if normal_form_replays >= maximum_normal_form_replays:
                abstract = _materialize(states)
                cursor = _cursor(
                    source_atlas_id, proposal, processed, abstract, (),
                    maximum_proposals=maximum_proposals,
                    maximum_abstract_items=maximum_abstract_items,
                    maximum_applicable_items=maximum_applicable_items,
                    maximum_normal_form_replays=maximum_normal_form_replays,
                    stop_reason="maximum_normal_form_replays",
                )
                break
            normal_form_replays += 1
            required = state.normal_form.required_operands
            produced = state.normal_form.produced_operands
            if side_name == "required":
                replaced = _replace_multiset(
                    required, rewrite.source, rewrite.replacement,
                )
                assert replaced is not None
                required, produced = _cancel_external(replaced, produced)
            else:
                replaced = _replace_multiset(
                    produced, rewrite.source, rewrite.replacement,
                )
                assert replaced is not None
                required, produced = _cancel_external(required, replaced)
            descriptor_row = ZeroStepDescriptor.create(
                rewrite.operation_id, rewrite.tier,
                rewrite.orientation, side_name,
            )
            descriptor = descriptor_row.descriptor_id
            descriptors[descriptor] = descriptor_row
            try:
                normal = ExternalNormalForm.create(
                    (), required, produced,
                    state.normal_form.leaf_orientations,
                    state.normal_form.zero_step_ids + (descriptor,),
                )
            except ValueError:
                processed.append(proposal.proposal_id)
                outcomes["empty_side_rejected"] += 1
                continue
            if _target_multiplicity(normal, target) != 1:
                processed.append(proposal.proposal_id)
                outcomes["target_multiplicity_rejected"] += 1
                continue
            if _junction_count(normal) > MAX_EXTERNAL_JUNCTION_WITNESSES:
                processed.append(proposal.proposal_id)
                outcomes["junction_cap_rejected"] += 1
                continue
            key = _side_key(normal.required_operands, normal.produced_operands)
            old = states.get(key)
            new_derivations = {
                stable_digest({
                    "schema": "plan21_unary_derivation_v1",
                    "parent": parent,
                    "proposal_id": proposal.proposal_id,
                }) for parent in state.derivation_ids
            }
            novel_derivations = (
                new_derivations if old is None
                else new_derivations - old.derivation_ids
            )
            ambiguity_added = max(0, len(novel_derivations) - (old is None))
            if old is None and len(states) >= maximum_abstract_items:
                abstract = _materialize(states)
                cursor = _cursor(
                    source_atlas_id, proposal, processed, abstract, (),
                    maximum_proposals=maximum_proposals,
                    maximum_abstract_items=maximum_abstract_items,
                    maximum_applicable_items=maximum_applicable_items,
                    maximum_normal_form_replays=maximum_normal_form_replays,
                    stop_reason="maximum_abstract_items",
                )
                break
            if old is None:
                aliases = set(alias_index.get(key, ()))
                old = _EqualityState(
                    _equality_id(*key), normal, depth + 1,
                    set(novel_derivations), aliases,
                )
                states[key] = old
                next_frontier.append(old)
                outcomes["new_equality"] += 1
            elif novel_derivations:
                old.derivation_ids.update(novel_derivations)
                outcomes["ambiguity"] += 1
            else:
                outcomes["duplicate_derivation"] += 1
            ambiguity += ambiguity_added
            processed.append(proposal.proposal_id)
        if cursor is not None:
            break
        frontier = next_frontier
        if not frontier:
            break

    abstract = _materialize(states)
    applicable: list[ApplicableConstructorItem] = []
    attempts: list[CoordinateAttempt] = []
    applications_by_item: dict[str, object] = {}
    coordinate_status = "capped" if cursor is not None else "complete"
    if cursor is None and applicability_checker is not None:
        coordinate_candidates = []
        state_by_equality = {row.equality_id: row for row in states.values()}
        for item in abstract:
            equality = _equality_id(
                item.normal_form.required_operands,
                item.normal_form.produced_operands,
            )
            state = state_by_equality[equality]
            if state.alias_operation_ids or item.normal_form.identity:
                outcomes["known_alias_rejected"] += 1
                alias_result_id = stable_digest({
                    "schema": "plan21_known_alias_coordinate_stop_v1",
                    "item_id": item.item_id,
                    "alias_operation_ids": sorted(state.alias_operation_ids),
                })
                attempts.append(CoordinateAttempt(
                    item.item_id, "known_external_equality_alias",
                    alias_result_id, (), (),
                    tuple(sorted(state.alias_operation_ids)),
                ))
                continue
            proposal = ConstructorProposal.create(
                "coordinate", ("coordinate", item.item_id),
            )
            coordinate_candidates.append((proposal, item))
        schedule.extend(row[0] for row in coordinate_candidates)
        for proposal, item in coordinate_candidates:
            if len(processed) >= maximum_proposals:
                cursor = _cursor(
                    source_atlas_id, proposal, processed, abstract, applicable,
                    maximum_proposals=maximum_proposals,
                    maximum_abstract_items=maximum_abstract_items,
                    maximum_applicable_items=maximum_applicable_items,
                    maximum_normal_form_replays=maximum_normal_form_replays,
                    stop_reason="maximum_proposals",
                )
                coordinate_status = "capped"
                break
            raw_result = applicability_checker(item)
            if type(raw_result) is _CoordinateEvaluation:
                evaluation = raw_result
            elif type(raw_result) is ApplicableConstructorItem:
                evaluation = _CoordinateEvaluation(
                    raw_result, "applied_by_supplied_checker",
                    raw_result.context_result_id, (), (), raw_result,
                )
            elif raw_result is None:
                evaluation = _CoordinateEvaluation(
                    None, "blocked_by_supplied_checker", stable_digest({
                    "schema": "plan21_supplied_checker_block_v1",
                    "item_id": item.item_id,
                    }), (), (), None,
                )
            else:
                raise Plan21SearchError(
                    "coordinate checker returned an unsupported result"
                )
            result = evaluation.applicable
            if result is not None and len(applicable) >= maximum_applicable_items:
                cursor = _cursor(
                    source_atlas_id, proposal, processed, abstract, applicable,
                    maximum_proposals=maximum_proposals,
                    maximum_abstract_items=maximum_abstract_items,
                    maximum_applicable_items=maximum_applicable_items,
                    maximum_normal_form_replays=maximum_normal_form_replays,
                    stop_reason="maximum_applicable_items",
                )
                coordinate_status = "capped"
                break
            processed.append(proposal.proposal_id)
            attempts.append(CoordinateAttempt(
                item.item_id, evaluation.reason,
                evaluation.context_result_id,
                evaluation.missing_required_terms,
                evaluation.missing_required_operands,
            ))
            if result is None:
                outcomes["coordinate_blocked"] += 1
            else:
                _require(result.abstract_item_id == item.item_id,
                         "coordinate checker returned a foreign item")
                applicable.append(result)
                applications_by_item[item.item_id] = evaluation.application
                outcomes["coordinate_applied"] += 1
    elif cursor is None:
        coordinate_status = "not_requested"

    applicable_tuple = tuple(sorted(applicable, key=lambda row: row.item_id))
    selected_item_id = None
    selected_effect = None
    if cursor is not None:
        selection_status = "chart_capped"
    elif not applicable_tuple:
        selection_status = "no_nonalias_coordinate_applicable"
    else:
        item_by_id = {row.item_id: row for row in abstract}
        applicable_by_abstract = {
            row.abstract_item_id: row for row in applicable_tuple
        }

        def selection_rank(abstract_id: str) -> tuple[object, ...]:
            application = applications_by_item.get(abstract_id)
            effect = getattr(application, "effect", None)
            item = item_by_id[abstract_id]
            effect_rank = (
                len(getattr(effect, "result_v_cells", ())) if effect else 99,
                -len(getattr(effect, "repaired_v_cells", ())) if effect else 0,
                len(getattr(effect, "damaged_v_cells", ())) if effect else 99,
                len(getattr(effect, "result_u0_cells", ())) if effect else 99,
                len(getattr(effect, "result_u1_cells", ())) if effect else 99,
                getattr(effect, "result_weight", 99),
                getattr(effect, "peak_weight", 99),
            )
            return effect_rank + (
                len(item.open_leaf_ids), len(item.zero_step_descriptors),
                item.normal_form.normal_form_id,
            )

        selected_item_id = min(applicable_by_abstract, key=selection_rank)
        from u3_plan21_context import apply_constructor_then_repair

        selected_effect = apply_constructor_then_repair(
            _closed_candidate(item_by_id[selected_item_id]), maximum_weight=32,
        )
        selection_status = (
            "selected_replay_complete" if selected_effect.applied
            else "selected_replay_blocked"
        )
    attempts_tuple = tuple(sorted(
        attempts, key=lambda row: (row.abstract_item_id,
                                   row.context_result_id),
    ))
    payload = {
        "schema": "plan21_constructor_chart_result_v1",
        "boundary_atlas_id": boundary.atlas_id,
        "source_atlas_id": source_atlas_id,
        "zero_operation_ids": list(operation_ids),
        "target_operand": target.to_data(),
        "base_comparison_count": len(boundary.target_relative_comparisons),
        "base_equality_count": len({
            _side_key(row.target_normal_form.required_operands,
                      row.target_normal_form.produced_operands)
            for row in boundary.target_relative_comparisons
            if row.target_normal_form is not None
            and _target_multiplicity(row.target_normal_form, target) == 1
        }),
        "leaf_contexts": [row.to_data() for row in leaf_contexts],
        "zero_step_descriptors": [row.to_data() for row in sorted(
            descriptors.values(), key=lambda row: row.descriptor_id,
        )],
        "proposal_schedule": [row.to_data() for row in schedule],
        "processed_proposal_ids": list(processed),
        "outcome_counts": [list(row) for row in sorted(outcomes.items())],
        "abstract_item_ids": [row.item_id for row in abstract],
        "applicable_item_ids": [row.item_id for row in applicable_tuple],
        "coordinate_attempts": [row.to_data() for row in attempts_tuple],
        "normal_form_replay_count": normal_form_replays,
        "ambiguity_replay_count": ambiguity,
        "coordinate_status": coordinate_status,
        "cursor": None if cursor is None else cursor.to_data(),
        "selected_item_id": selected_item_id,
        "selection_status": selection_status,
        "selected_effect": (None if selected_effect is None else
                            selected_effect.to_data()),
    }
    return ConstructorChartResult(
        boundary.atlas_id, source_atlas_id, operation_ids, target,
        len(boundary.target_relative_comparisons), payload["base_equality_count"],
        leaf_contexts,
        tuple(sorted(descriptors.values(), key=lambda row: row.descriptor_id)),
        tuple(schedule), tuple(processed), tuple(sorted(outcomes.items())),
        abstract, applicable_tuple, attempts_tuple,
        normal_form_replays, ambiguity, coordinate_status, cursor,
        selected_item_id, selection_status, selected_effect,
        stable_digest(payload),
    )


def run_constructor_chart(
    boundary: BoundaryAtlas, zero_closures: object, bindings: object,
    owner_ledger: object, *, maximum_proposals: int = MAX_PROPOSALS,
    maximum_abstract_items: int = MAX_ABSTRACT_ITEMS,
    maximum_applicable_items: int = MAX_APPLICABLE_ITEMS,
    maximum_normal_form_replays: int = MAX_NORMAL_FORM_REPLAYS,
    resume_cursor: ConstructorCursor | None = None,
    applicability_checker: Callable[[AbstractConstructorItem], object]
    | None = None,
) -> ConstructorChartResult:
    """Run or deterministically resume the complete bounded chart box.

    Passing ``applicability_checker=False`` is intentionally unsupported: use
    ``lambda item: None`` for a diagnostic abstract-only coordinate pass.
    When no checker is supplied, the strict named-source context is used.
    """

    _require(
        maximum_proposals >= 0 and maximum_abstract_items >= 1
        and maximum_applicable_items >= 0
        and maximum_normal_form_replays >= 0,
        "constructor budgets must be nonnegative",
    )
    checker = applicability_checker
    if checker is None:
        checker = lambda item: _default_coordinate_checker(
            item, boundary, bindings, owner_ledger,
        )
    if resume_cursor is not None:
        _require(type(resume_cursor) is ConstructorCursor,
                 "resume boundary is not a strict constructor cursor")
        old = _run(
            boundary, zero_closures, bindings, owner_ledger,
            maximum_proposals=resume_cursor.maximum_proposals,
            maximum_abstract_items=resume_cursor.maximum_abstract_items,
            maximum_applicable_items=resume_cursor.maximum_applicable_items,
            maximum_normal_form_replays=(
                resume_cursor.maximum_normal_form_replays
            ),
            applicability_checker=checker,
        )
        _require(old.cursor == resume_cursor,
                 "inclusive cursor does not replay from its exact prefix")
        _require(
            maximum_proposals >= resume_cursor.maximum_proposals
            and maximum_abstract_items >= resume_cursor.maximum_abstract_items
            and maximum_applicable_items
            >= resume_cursor.maximum_applicable_items
            and maximum_normal_form_replays
            >= resume_cursor.maximum_normal_form_replays,
            "resume budgets may not retreat behind the cursor",
        )
    return _run(
        boundary, zero_closures, bindings, owner_ledger,
        maximum_proposals=maximum_proposals,
        maximum_abstract_items=maximum_abstract_items,
        maximum_applicable_items=maximum_applicable_items,
        maximum_normal_form_replays=maximum_normal_form_replays,
        applicability_checker=checker,
    )


__all__ = [
    "ConstructorChartResult", "ConstructorProposal", "OpenLeafContext",
    "ZeroStepDescriptor",
    "MAX_ABSTRACT_ITEMS",
    "MAX_APPLICABLE_ITEMS", "MAX_NORMAL_FORM_REPLAYS",
    "MAX_EXTERNAL_JUNCTION_WITNESSES", "MAX_PROPOSALS", "MAX_ZERO_STEPS",
    "Plan21SearchError", "run_constructor_chart",
]
