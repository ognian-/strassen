#!/usr/bin/env python3
"""Symbolic suffix contracts for Plan 23's seven exact entrance holes.

The compiler deliberately does *not* turn a missing witness into a coordinate
state.  It runs the fixed post-hole operations on a small owner-coloured
symbolic presentation, retaining the hole owner as a formal variable.  A
contract is therefore a co-context which a real supplier must satisfy later,
not a certificate that the hole already exists.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from functools import lru_cache
from itertools import product
from typing import Iterable, Mapping, Sequence

from plan14_records import add_sparse, negate_sparse
from plan17_records import TermKey, TermWitness, term_sum
from plan22_records import full_witness_class_id
from u3_anchor import fixed_anchor
from u3_branch import stable_digest
from u3_plan22_context import (
    REPAIR_COLLISION_COLUMN,
    ContextFoundation,
    literal_context_operation,
)


MAX_HOLE_CONTRACTS = 112
MAX_CONTRACT_FRONTIER_WEIGHT = 32


class Plan23ContractError(ValueError):
    """A symbolic hole contract or suffix replay is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan23ContractError(message)


def _valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _operation_id(value: object) -> str:
    for name in ("operation_id", "directed_id", "normal_form_id"):
        identifier = getattr(value, name, None)
        if _valid_id(identifier):
            return identifier
    return stable_digest({
        "schema": "plan23_symbolic_operation_identity_v1",
        "required": [row.to_data() for row in getattr(value, "required_terms")],
        "produced": [row.to_data() for row in getattr(value, "produced_terms")],
    })


def _item_id(value: object) -> str:
    for name in ("item_id", "chart_item_id", "abstract_item_id"):
        identifier = getattr(value, name, None)
        if _valid_id(identifier):
            return identifier
    raise Plan23ContractError("one-hole chart item has no exact identity")


@dataclass(frozen=True, slots=True)
class SymbolicOccurrence:
    witness: TermWitness
    owners: tuple[str, ...]
    origin: str

    def __post_init__(self) -> None:
        _require(
            type(self.witness) is TermWitness
            and self.owners == tuple(sorted(set(self.owners)))
            and bool(self.owners)
            and all(type(row) is str and row for row in self.owners)
            and type(self.origin) is str and bool(self.origin),
            "symbolic occurrence lost its literal witness, owner, or origin",
        )


@dataclass(frozen=True, slots=True)
class SymbolicStep:
    operation_id: str
    kind: str
    status: str
    required_witness_ids: tuple[str, ...]
    produced_witness_ids: tuple[str, ...]
    missing_witness_ids: tuple[str, ...]
    gauge_resolutions: tuple[tuple[str, str], ...]
    inherited_owners: tuple[str, ...]
    canceled_pair_count: int
    frontier_weight: int
    live_weight: int
    live_columns: tuple[int, ...]

    def __post_init__(self) -> None:
        _require(
            _valid_id(self.operation_id)
            and self.kind in {"A_entrance", "A_expansion", "R1_consumer",
                              "X_chart", "repair"}
            and self.status in {
                "applied", "required_exact_source_absent",
                "required_exact_source_partial",
                "required_exact_source_signing_mismatch",
                "sealed_anchor_consumption", "repeated_support_column",
                "open_tensor_relation", "resource_mismatch",
                "positive_expansion_frontier",
            }
            and self.required_witness_ids
            == tuple(sorted(self.required_witness_ids))
            and self.produced_witness_ids
            == tuple(sorted(self.produced_witness_ids))
            and self.missing_witness_ids
            == tuple(sorted(set(self.missing_witness_ids)))
            and self.gauge_resolutions
            == tuple(sorted(set(self.gauge_resolutions)))
            and all(
                len(row) == 2 and all(_valid_id(value) for value in row)
                and row[0] != row[1]
                for row in self.gauge_resolutions
            )
            and self.inherited_owners
            == tuple(sorted(set(self.inherited_owners)))
            and self.canceled_pair_count >= 0
            and self.frontier_weight >= 0
            and self.live_weight >= 0
            and self.live_columns == tuple(sorted(set(self.live_columns))),
            "symbolic suffix step is malformed",
        )

    def to_data(self) -> dict[str, object]:
        return {
            "operation_id": self.operation_id,
            "kind": self.kind,
            "status": self.status,
            "required_witness_ids": list(self.required_witness_ids),
            "produced_witness_ids": list(self.produced_witness_ids),
            "missing_witness_ids": list(self.missing_witness_ids),
            "gauge_resolutions": [list(row)
                                  for row in self.gauge_resolutions],
            "inherited_owners": list(self.inherited_owners),
            "canceled_pair_count": self.canceled_pair_count,
            "frontier_weight": self.frontier_weight,
            "live_weight": self.live_weight,
            "live_columns": list(self.live_columns),
        }


@dataclass(frozen=True, slots=True)
class ContractSemantics:
    """Explicit boundary, resource, supplier, and defect co-context."""

    source_boundary_entries: tuple[tuple[int, int], ...]
    final_boundary_entries: tuple[tuple[int, int], ...]
    source_goal_pairs: tuple[tuple[int, int], ...]
    final_goal_pairs: tuple[tuple[int, int], ...]
    initial_resource_ids: tuple[str, ...]
    consumed_resource_ids: tuple[str, ...]
    remaining_resource_ids: tuple[str, ...]
    allowed_supplier_source_witness_ids: tuple[str, ...]
    required_supplier_output_witness_id: str
    extra_output_policy: str
    predicted_final_v_cells: tuple[int, ...]
    predicted_repaired_old_v_cells: tuple[int, ...]
    predicted_new_v_cells: tuple[int, ...]
    semantics_id: str

    def __post_init__(self) -> None:
        resources = set(self.initial_resource_ids)
        _require(
            self.source_boundary_entries == self.final_boundary_entries
            and self.source_goal_pairs == self.final_goal_pairs
            and self.initial_resource_ids
            == tuple(sorted(set(self.initial_resource_ids)))
            and self.consumed_resource_ids
            == tuple(sorted(set(self.consumed_resource_ids)))
            and self.remaining_resource_ids
            == tuple(sorted(set(self.remaining_resource_ids)))
            and set(self.consumed_resource_ids).isdisjoint(
                self.remaining_resource_ids
            )
            and set(self.consumed_resource_ids) | set(
                self.remaining_resource_ids
            ) == resources
            and self.allowed_supplier_source_witness_ids
            == tuple(sorted(set(self.allowed_supplier_source_witness_ids)))
            and all(_valid_id(row) for row in (
                self.allowed_supplier_source_witness_ids
                + (self.required_supplier_output_witness_id,)
            ))
            and self.extra_output_policy
            == "retain_literal_outputs_and_reject_support_collisions"
            and self.predicted_final_v_cells
            == tuple(sorted(set(self.predicted_final_v_cells)))
            and self.predicted_repaired_old_v_cells
            == tuple(sorted(set(self.predicted_repaired_old_v_cells)))
            and self.predicted_new_v_cells
            == tuple(sorted(set(self.predicted_new_v_cells)))
            and set(self.predicted_repaired_old_v_cells).isdisjoint(
                self.predicted_new_v_cells
            )
            and _valid_id(self.semantics_id)
            and self.semantics_id == stable_digest(self._payload()),
            "hole contract lost boundary/resource/defect semantics",
        )

    @classmethod
    def create(cls, **values: object) -> "ContractSemantics":
        row = object.__new__(cls)
        for name in (
            "source_boundary_entries", "final_boundary_entries",
            "source_goal_pairs", "final_goal_pairs",
            "initial_resource_ids", "consumed_resource_ids",
            "remaining_resource_ids", "allowed_supplier_source_witness_ids",
            "required_supplier_output_witness_id", "extra_output_policy",
            "predicted_final_v_cells", "predicted_repaired_old_v_cells",
            "predicted_new_v_cells",
        ):
            object.__setattr__(row, name, values[name])
        object.__setattr__(row, "semantics_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan23_hole_contract_semantics_v1",
            "source_boundary_entries": [list(row)
                                        for row in self.source_boundary_entries],
            "final_boundary_entries": [list(row)
                                       for row in self.final_boundary_entries],
            "source_goal_pairs": [list(row) for row in self.source_goal_pairs],
            "final_goal_pairs": [list(row) for row in self.final_goal_pairs],
            "initial_resource_ids": list(self.initial_resource_ids),
            "consumed_resource_ids": list(self.consumed_resource_ids),
            "remaining_resource_ids": list(self.remaining_resource_ids),
            "allowed_supplier_source_witness_ids": list(
                self.allowed_supplier_source_witness_ids
            ),
            "required_supplier_output_witness_id": (
                self.required_supplier_output_witness_id
            ),
            "extra_output_policy": self.extra_output_policy,
            "predicted_final_v_cells": list(self.predicted_final_v_cells),
            "predicted_repaired_old_v_cells": list(
                self.predicted_repaired_old_v_cells
            ),
            "predicted_new_v_cells": list(self.predicted_new_v_cells),
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "semantics_id": self.semantics_id}


@dataclass(frozen=True, slots=True)
class HoleContract:
    contract_id: str
    cut_id: str
    entrance_operation_id: str
    missing_witness: TermWitness = field(compare=False, repr=False)
    missing_witness_class_id: str
    r1_consumer_operation_id: str
    chart_item_id: str
    chart_resource_ids: tuple[str, ...]
    repair_operation_id: str
    entrance_cooutput_witness_ids: tuple[str, ...]
    entrance_surviving_cooutput_witness_ids: tuple[str, ...]
    entrance_cooutput_fate: str
    status: str
    reason: str
    protected_source_witness_ids: tuple[str, ...]
    protected_source_columns: tuple[int, ...]
    forbidden_supplier_columns: tuple[int, ...]
    formal_hole_owner: str
    steps: tuple[SymbolicStep, ...]
    peak_weight: int
    final_live_witness_ids: tuple[str, ...]
    final_live_columns: tuple[int, ...]
    protected_m_preserved: bool
    sealed_anchor_preserved: bool
    repair_collision_clear: bool
    exact_zero_step_count: int
    semantics: ContractSemantics | None = field(
        default=None, compare=False, repr=False,
    )

    def __post_init__(self) -> None:
        _require(
            all(_valid_id(row) for row in (
                self.contract_id, self.cut_id, self.entrance_operation_id,
                self.missing_witness_class_id,
                self.r1_consumer_operation_id, self.chart_item_id,
                self.repair_operation_id,
            ))
            and type(self.missing_witness) is TermWitness
            and self.missing_witness_class_id
            == full_witness_class_id(self.missing_witness)
            and self.chart_resource_ids
            == tuple(sorted(set(self.chart_resource_ids)))
            and self.entrance_cooutput_witness_ids
            == tuple(sorted(set(self.entrance_cooutput_witness_ids)))
            and self.entrance_surviving_cooutput_witness_ids
            == tuple(sorted(set(
                self.entrance_surviving_cooutput_witness_ids
            )))
            and set(self.entrance_surviving_cooutput_witness_ids)
            <= set(self.entrance_cooutput_witness_ids)
            and all(_valid_id(row) for row in (
                self.entrance_cooutput_witness_ids
                + self.entrance_surviving_cooutput_witness_ids
            ))
            and self.entrance_cooutput_fate in {
                "no_visible_cooutputs", "not_reached", "entrance_failed",
                "support_collision", "all_survive", "partially_canceled",
                "all_canceled",
            }
            and (
                self.entrance_cooutput_fate != "no_visible_cooutputs"
                or not self.entrance_cooutput_witness_ids
            )
            and (
                self.entrance_cooutput_fate != "all_survive"
                or self.entrance_surviving_cooutput_witness_ids
                == self.entrance_cooutput_witness_ids
            )
            and (
                self.entrance_cooutput_fate != "all_canceled"
                or (
                    self.entrance_cooutput_witness_ids
                    and not self.entrance_surviving_cooutput_witness_ids
                )
            )
            and (
                self.entrance_cooutput_fate != "partially_canceled"
                or 0 < len(self.entrance_surviving_cooutput_witness_ids)
                < len(self.entrance_cooutput_witness_ids)
            )
            and self.status in {"suffix_compatible", "suffix_incompatible"}
            and type(self.reason) is str and bool(self.reason)
            and self.protected_source_witness_ids
            == tuple(sorted(set(self.protected_source_witness_ids)))
            and self.protected_source_columns
            == tuple(sorted(set(self.protected_source_columns)))
            and self.forbidden_supplier_columns
            == tuple(sorted(set(self.forbidden_supplier_columns)))
            and type(self.formal_hole_owner) is str
            and self.formal_hole_owner.startswith("formal-hole:")
            and 0 <= len(self.steps) <= 5
            and self.peak_weight >= 0
            and self.final_live_witness_ids
            == tuple(sorted(self.final_live_witness_ids))
            and self.final_live_columns
            == tuple(sorted(set(self.final_live_columns)))
            and all(type(row) is bool for row in (
                self.protected_m_preserved, self.sealed_anchor_preserved,
                self.repair_collision_clear,
            ))
            and self.exact_zero_step_count
            == sum(row.status == "applied" for row in self.steps)
            and type(self.semantics) is ContractSemantics
            and self.semantics.required_supplier_output_witness_id
            == self.missing_witness.term_sha256
            and self.semantics.initial_resource_ids
            == self.chart_resource_ids
            and (
                (self.status == "suffix_compatible"
                 and self.reason == "all_symbolic_suffix_steps_apply"
                 and len(self.steps) == 5
                 and all(row.status == "applied" for row in self.steps)
                 and self.protected_m_preserved
                 and self.sealed_anchor_preserved
                 and self.repair_collision_clear)
                or self.status == "suffix_incompatible"
            )
            and self.contract_id == stable_digest(self._payload()),
            "hole contract lost its exact symbolic suffix binding",
        )

    @property
    def suffix_compatible(self) -> bool:
        return self.status == "suffix_compatible"

    @property
    def continuation_key(self) -> tuple[str, str, str]:
        return (
            self.entrance_operation_id,
            self.r1_consumer_operation_id,
            self.chart_item_id,
        )

    @property
    def failure_stage(self) -> str | None:
        for step in self.steps:
            if step.status != "applied":
                return step.kind
        if self.suffix_compatible:
            return None
        if not self.steps:
            return "formal_hole_initialization"
        if self.reason == "repair_collision_column_live":
            return "repair"
        return "postcondition"

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan23_hole_contract_v1",
            "cut_id": self.cut_id,
            "entrance_operation_id": self.entrance_operation_id,
            "missing_witness_id": self.missing_witness.term_sha256,
            "missing_witness_class_id": self.missing_witness_class_id,
            "r1_consumer_operation_id": self.r1_consumer_operation_id,
            "chart_item_id": self.chart_item_id,
            "chart_resource_ids": list(self.chart_resource_ids),
            "repair_operation_id": self.repair_operation_id,
            "entrance_cooutput_witness_ids": list(
                self.entrance_cooutput_witness_ids
            ),
            "entrance_surviving_cooutput_witness_ids": list(
                self.entrance_surviving_cooutput_witness_ids
            ),
            "entrance_cooutput_fate": self.entrance_cooutput_fate,
            "status": self.status,
            "reason": self.reason,
            "protected_source_witness_ids": list(
                self.protected_source_witness_ids
            ),
            "protected_source_columns": list(self.protected_source_columns),
            "forbidden_supplier_columns": list(self.forbidden_supplier_columns),
            "formal_hole_owner": self.formal_hole_owner,
            "steps": [row.to_data() for row in self.steps],
            "peak_weight": self.peak_weight,
            "final_live_witness_ids": list(self.final_live_witness_ids),
            "final_live_columns": list(self.final_live_columns),
            "protected_m_preserved": self.protected_m_preserved,
            "sealed_anchor_preserved": self.sealed_anchor_preserved,
            "repair_collision_clear": self.repair_collision_clear,
            "exact_zero_step_count": self.exact_zero_step_count,
            "semantics": (
                None if self.semantics is None else self.semantics.to_data()
            ),
        }

    def to_data(self, *, include_steps: bool = True) -> dict[str, object]:
        data = {**self._payload(), "contract_id": self.contract_id}
        if not include_steps:
            data["steps"] = []
        return data


@dataclass(frozen=True, slots=True)
class HoleContractAtlas:
    cut_atlas_id: str
    context_foundation_id: str
    contracts: tuple[HoleContract, ...]
    atlas_id: str

    def __post_init__(self) -> None:
        _require(
            _valid_id(self.cut_atlas_id) and _valid_id(self.context_foundation_id)
            and len(self.contracts) == MAX_HOLE_CONTRACTS
            and self.contracts
            == tuple(sorted(self.contracts, key=lambda row: row.contract_id))
            and len({row.contract_id for row in self.contracts})
            == len(self.contracts)
            and len({row.cut_id for row in self.contracts}) == 7
            and set(Counter(row.cut_id for row in self.contracts).values())
            == {16}
            and all(
                len({row.continuation_key for row in self.contracts
                     if row.cut_id == cut_id}) == 16
                for cut_id in {row.cut_id for row in self.contracts}
            )
            and self.atlas_id == stable_digest(self._payload()),
            "hole-contract atlas is incomplete or malformed",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan23_hole_contract_atlas_v1",
            "cut_atlas_id": self.cut_atlas_id,
            "context_foundation_id": self.context_foundation_id,
            "contract_ids": [row.contract_id for row in self.contracts],
        }

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        statuses = Counter(row.status for row in self.contracts)
        reasons = Counter(row.reason for row in self.contracts)
        return {
            **self._payload(),
            "atlas_id": self.atlas_id,
            "contract_count": len(self.contracts),
            "cut_count": len({row.cut_id for row in self.contracts}),
            "r1_consumer_count": len({
                row.r1_consumer_operation_id for row in self.contracts
            }),
            "one_hole_chart_count": len({
                row.chart_item_id for row in self.contracts
            }),
            "status_histogram": dict(sorted(statuses.items())),
            "reason_histogram": dict(sorted(reasons.items())),
            "all_holes_remain_formal": True,
            "contract_summary_rows": [
                {
                    "contract_id": row.contract_id,
                    "cut_id": row.cut_id,
                    "entrance_operation_id": row.entrance_operation_id,
                    "R1_consumer_operation_id": (
                        row.r1_consumer_operation_id
                    ),
                    "chart_item_id": row.chart_item_id,
                    "status": row.status,
                    "reason": row.reason,
                    "failure_stage": row.failure_stage,
                    "suffix_compatible": row.suffix_compatible,
                    "entrance_cooutput_count": len(
                        row.entrance_cooutput_witness_ids
                    ),
                    "entrance_cooutput_witness_ids": list(
                        row.entrance_cooutput_witness_ids
                    ),
                    "entrance_surviving_cooutput_witness_ids": list(
                        row.entrance_surviving_cooutput_witness_ids
                    ),
                    "entrance_cooutput_fate": (
                        row.entrance_cooutput_fate
                    ),
                    "peak_weight": row.peak_weight,
                    "semantics_id": row.semantics.semantics_id,
                    "boundary_preserved": (
                        row.semantics.source_boundary_entries
                        == row.semantics.final_boundary_entries
                    ),
                    "goal_pairs_preserved": (
                        row.semantics.source_goal_pairs
                        == row.semantics.final_goal_pairs
                    ),
                    "remaining_resource_count": len(
                        row.semantics.remaining_resource_ids
                    ),
                    "predicted_repaired_old_V_count": len(
                        row.semantics.predicted_repaired_old_v_cells
                    ),
                    "predicted_new_V_count": len(
                        row.semantics.predicted_new_v_cells
                    ),
                    "gauge_resolution_count": sum(
                        len(step.gauge_resolutions) for step in row.steps
                    ),
                }
                for row in self.contracts
            ],
            "contracts": ([row.to_data() for row in self.contracts]
                          if include_rows else []),
        }


def _chart_resource_ids(value: object) -> tuple[str, ...]:
    resources = []
    for leaf in tuple(getattr(value, "leaf_resources", ())):
        resources.extend(tuple(getattr(leaf, "resource_ids", ())))
    result = tuple(sorted(set(resources)))
    _require(len(result) == len(resources),
             "one-hole chart repeats a leaf resource")
    return result


def _zero_relation(operation: object) -> bool:
    literal = literal_context_operation(operation)
    return not add_sparse(
        term_sum(literal.produced_terms),
        negate_sparse(term_sum(literal.required_terms)),
    )


def _normalize_symbolic(
    values: Iterable[SymbolicOccurrence],
) -> tuple[tuple[SymbolicOccurrence, ...] | None, int]:
    """Cancel literal opposite tensors, then enforce one term per column."""

    by_column: dict[int, list[SymbolicOccurrence]] = {}
    for row in values:
        by_column.setdefault(row.witness.column, []).append(row)
    output = []
    canceled = 0
    for column in sorted(by_column):
        pending = list(by_column[column])
        while pending:
            left = pending.pop(0)
            opposite = next((index for index, right in enumerate(pending)
                             if right.witness.entries
                             == negate_sparse(left.witness.entries)), None)
            if opposite is not None:
                pending.pop(opposite)
                canceled += 1
                continue
            if pending:
                return None, canceled
            output.append(left)
    return tuple(sorted(output, key=lambda row: row.witness.term_key)), canceled


def _symbolic_step(
    live: tuple[SymbolicOccurrence, ...], operation: object, *, kind: str,
) -> tuple[tuple[SymbolicOccurrence, ...], SymbolicStep]:
    literal = literal_context_operation(operation)
    operation_id = _operation_id(literal)
    required_ids = tuple(sorted(row.term_sha256
                                for row in literal.required_terms))
    produced_ids = tuple(sorted(row.term_sha256
                                for row in literal.produced_terms))
    if not _zero_relation(literal):
        return live, SymbolicStep(
            operation_id, kind, "open_tensor_relation", required_ids,
            produced_ids, (), (), (), 0, len(live), len(live),
            tuple(sorted(row.witness.column for row in live)),
        )
    by_key = {row.witness.term_key: row for row in live}
    missing = tuple(row for row in literal.required_terms
                    if row.term_key not in by_key)
    if missing:
        present = len(literal.required_terms) - len(missing)
        status = ("required_exact_source_absent" if not present
                  else "required_exact_source_partial")
        return live, SymbolicStep(
            operation_id, kind, status, required_ids, produced_ids,
            tuple(sorted(row.term_sha256 for row in missing)), (), (), 0,
            len(live), len(live),
            tuple(sorted(row.witness.column for row in live)),
        )
    selected = tuple(by_key[row.term_key] for row in literal.required_terms)
    mismatched = tuple(
        wanted for wanted, actual
        in zip(literal.required_terms, selected, strict=True)
        if (actual.witness != wanted
            and full_witness_class_id(actual.witness)
            != full_witness_class_id(wanted))
    )
    gauge_resolutions = tuple(sorted(
        (wanted.term_sha256, actual.witness.term_sha256)
        for wanted, actual
        in zip(literal.required_terms, selected, strict=True)
        if actual.witness != wanted
        and full_witness_class_id(actual.witness)
        == full_witness_class_id(wanted)
    ))
    if mismatched:
        return live, SymbolicStep(
            operation_id, kind, "required_exact_source_signing_mismatch",
            required_ids, produced_ids,
            tuple(sorted(row.term_sha256 for row in mismatched)), (), (), 0,
            len(live), len(live),
            tuple(sorted(row.witness.column for row in live)),
        )
    anchor = set(fixed_anchor().indices)
    if any(row.witness.column in anchor for row in selected):
        return live, SymbolicStep(
            operation_id, kind, "sealed_anchor_consumption", required_ids,
            produced_ids, (), gauge_resolutions, (), 0, len(live), len(live),
            tuple(sorted(row.witness.column for row in live)),
        )
    owners = tuple(sorted({owner for row in selected for owner in row.owners}))
    selected_keys = {row.witness.term_key for row in selected}
    remaining = tuple(row for row in live
                      if row.witness.term_key not in selected_keys)
    produced = tuple(SymbolicOccurrence(
        row, owners, f"formal-suffix:{kind}:{operation_id}",
    ) for row in literal.produced_terms)
    frontier_weight = len(remaining) + len(produced)
    if frontier_weight > MAX_CONTRACT_FRONTIER_WEIGHT:
        return live, SymbolicStep(
            operation_id, kind, "positive_expansion_frontier", required_ids,
            produced_ids, (), gauge_resolutions, owners, 0,
            frontier_weight, len(live),
            tuple(sorted(row.witness.column for row in live)),
        )
    normalized, canceled = _normalize_symbolic(remaining + produced)
    if normalized is None:
        return live, SymbolicStep(
            operation_id, kind, "repeated_support_column", required_ids,
            produced_ids, (), gauge_resolutions, owners, canceled,
            frontier_weight, len(live),
            tuple(sorted(row.witness.column for row in live)),
        )
    return normalized, SymbolicStep(
        operation_id, kind, "applied", required_ids, produced_ids, (),
        gauge_resolutions, owners, canceled,
        frontier_weight, len(normalized),
        tuple(sorted(row.witness.column for row in normalized)),
    )


def _source_occurrences(foundation: ContextFoundation) -> tuple[SymbolicOccurrence, ...]:
    return tuple(SymbolicOccurrence(
        row.witness, tuple(row.owners), str(row.origin),
    ) for row in foundation.source_state.view.terms)


def _protected_m(foundation: ContextFoundation) -> SymbolicOccurrence:
    from u3_plan21_grammar import compile_named_bindings

    wanted = compile_named_bindings().m
    rows = tuple(row for row in _source_occurrences(foundation)
                 if row.witness.term_key == wanted.term_key)
    _require(len(rows) == 1 and rows[0].witness == wanted,
             "named source lost its unique protected m occurrence")
    return rows[0]


def _compile_one(
    cut: object, r1_row: object, chart: object,
    foundation: ContextFoundation,
) -> HoleContract:
    cut_id = str(getattr(cut, "cut_id"))
    missing = getattr(cut, "missing_witness")
    _require(type(missing) is TermWitness,
             "A-star cut has no literal missing witness")
    formal_owner = f"formal-hole:{cut_id}"
    source = _source_occurrences(foundation)
    live, _initial_canceled = _normalize_symbolic(source + (
        SymbolicOccurrence(missing, (formal_owner,), formal_owner),
    ))
    steps = []
    peak = len(source) + 1
    if live is None:
        # A formal hole colliding before the suffix is a real contract
        # obstruction, but still gets the full deterministic identity.
        live = source
        initial_status = "repeated_support_column"
    else:
        initial_status = "applied"

    operations = (
        (getattr(cut, "registry_object"), "A_entrance"),
        (foundation.operation_by_id[
            foundation.direct_a_expansion_operation_id
        ], "A_expansion"),
        (getattr(r1_row, "registry_object"), "R1_consumer"),
        (getattr(chart, "normal_form"), "X_chart"),
        (foundation.operation_by_id[foundation.repair_operation_id], "repair"),
    )
    resources = set(_chart_resource_ids(chart))
    cooutput_ids = tuple(sorted(
        row.term_sha256
        for row in tuple(getattr(cut, "visible_cooutput_terms", ()))
    ))
    surviving_cooutput_ids: tuple[str, ...] = ()
    cooutput_fate = (
        "no_visible_cooutputs" if not cooutput_ids else "not_reached"
    )
    failure = None if initial_status == "applied" else initial_status
    repair_preflight_clear = False
    for operation, kind in operations:
        if failure is not None:
            break
        if kind == "repair":
            repair_preflight_clear = REPAIR_COLLISION_COLUMN not in {
                row.witness.column for row in live
            }
            if not repair_preflight_clear:
                failure = "repair_collision_column_live"
                break
        live, step = _symbolic_step(live, operation, kind=kind)
        steps.append(step)
        peak = max(peak, step.frontier_weight, step.live_weight)
        if kind == "A_entrance":
            if step.status == "applied":
                surviving_cooutput_ids = tuple(sorted(
                    row.witness.term_sha256 for row in live
                    if row.witness.term_sha256 in set(cooutput_ids)
                ))
                if not cooutput_ids:
                    cooutput_fate = "no_visible_cooutputs"
                elif len(surviving_cooutput_ids) == len(cooutput_ids):
                    cooutput_fate = "all_survive"
                elif surviving_cooutput_ids:
                    cooutput_fate = "partially_canceled"
                else:
                    cooutput_fate = "all_canceled"
            elif step.status == "repeated_support_column":
                cooutput_fate = "support_collision"
            else:
                cooutput_fate = "entrance_failed"
        if kind == "X_chart" and step.status == "applied":
            resources.clear()
        if step.status != "applied":
            failure = step.status

    protected_m = _protected_m(foundation)
    live_by_key = {row.witness.term_key: row for row in live}
    current_m = live_by_key.get(protected_m.witness.term_key)
    m_preserved = (
        current_m is not None
        and (current_m.witness, current_m.owners)
        == (protected_m.witness, protected_m.owners)
    )
    anchor_columns = set(fixed_anchor().indices)
    source_anchor = {
        row.witness.column: (row.witness, row.owners)
        for row in source if row.witness.column in anchor_columns
    }
    final_anchor = {
        row.witness.column: (row.witness, row.owners)
        for row in live if row.witness.column in anchor_columns
    }
    anchor_preserved = source_anchor == final_anchor
    repair_clear = repair_preflight_clear
    if failure is None and resources:
        failure = "resource_mismatch"
    if failure is None and not m_preserved:
        failure = "protected_m_owner_changed"
    if failure is None and not anchor_preserved:
        failure = "sealed_anchor_changed"
    # A successfully applied repair may itself produce column 61843.  The
    # preflight requirement is represented by the input to the repair step;
    # the final live column is therefore not used as a failure condition.
    status = "suffix_compatible" if failure is None else "suffix_incompatible"
    reason = "all_symbolic_suffix_steps_apply" if failure is None else failure
    protected_ids = tuple(sorted({
        row.witness.term_sha256
        for row in source
        if any(row.witness.term_sha256 in step.required_witness_ids
               for step in steps)
    }))
    protected_columns = tuple(sorted({
        row.witness.column for row in source
        if row.witness.term_sha256 in set(protected_ids)
    }))
    forbidden_columns = tuple(sorted(
        set(protected_columns) | anchor_columns | {REPAIR_COLLISION_COLUMN}
    ))
    source_view = foundation.source_state.view
    boundary_entries = tuple(getattr(source_view, "boundary_entries", ()))
    goal_pairs = tuple(getattr(source_view, "goal_pairs", ()))
    from u3_plan18_cover import defect_profile

    final_v = tuple(defect_profile(
        tuple(row.witness for row in live),
        boundary_entries=boundary_entries,
    ).v_cells)
    old_v = tuple(getattr(source_view, "profile").v_cells)
    semantics = ContractSemantics.create(
        source_boundary_entries=boundary_entries,
        final_boundary_entries=boundary_entries,
        source_goal_pairs=goal_pairs,
        final_goal_pairs=goal_pairs,
        initial_resource_ids=_chart_resource_ids(chart),
        consumed_resource_ids=tuple(sorted(
            set(_chart_resource_ids(chart)) - resources
        )),
        remaining_resource_ids=tuple(sorted(resources)),
        allowed_supplier_source_witness_ids=tuple(sorted(
            row.witness.term_sha256 for row in source
            if row.witness.term_sha256 not in set(protected_ids)
            and row.witness.column not in set(forbidden_columns)
            and row.witness.term_key != protected_m.witness.term_key
        )),
        required_supplier_output_witness_id=missing.term_sha256,
        extra_output_policy=(
            "retain_literal_outputs_and_reject_support_collisions"
        ),
        predicted_final_v_cells=final_v,
        predicted_repaired_old_v_cells=tuple(sorted(
            set(old_v) - set(final_v)
        )),
        predicted_new_v_cells=tuple(sorted(set(final_v) - set(old_v))),
    )
    chart_id = _item_id(chart)
    r1_id = _operation_id(getattr(r1_row, "registry_object"))
    entrance_id = str(getattr(cut, "operation_id"))
    repair_id = foundation.repair_operation_id
    payload = {
        "schema": "plan23_hole_contract_v1",
        "cut_id": cut_id,
        "entrance_operation_id": entrance_id,
        "missing_witness_id": missing.term_sha256,
        "missing_witness_class_id": full_witness_class_id(missing),
        "r1_consumer_operation_id": r1_id,
        "chart_item_id": chart_id,
        "chart_resource_ids": list(_chart_resource_ids(chart)),
        "repair_operation_id": repair_id,
        "entrance_cooutput_witness_ids": list(cooutput_ids),
        "entrance_surviving_cooutput_witness_ids": list(
            surviving_cooutput_ids
        ),
        "entrance_cooutput_fate": cooutput_fate,
        "status": status,
        "reason": reason,
        "protected_source_witness_ids": list(protected_ids),
        "protected_source_columns": list(protected_columns),
        "forbidden_supplier_columns": list(forbidden_columns),
        "formal_hole_owner": formal_owner,
        "steps": [row.to_data() for row in steps],
        "peak_weight": peak,
        "final_live_witness_ids": sorted(
            row.witness.term_sha256 for row in live
        ),
        "final_live_columns": sorted(row.witness.column for row in live),
        "protected_m_preserved": m_preserved,
        "sealed_anchor_preserved": anchor_preserved,
        "repair_collision_clear": repair_clear,
        "exact_zero_step_count": sum(row.status == "applied" for row in steps),
        "semantics": semantics.to_data(),
    }
    return HoleContract(
        stable_digest(payload), cut_id, entrance_id, missing,
        full_witness_class_id(missing), r1_id, chart_id,
        _chart_resource_ids(chart), repair_id,
        cooutput_ids, surviving_cooutput_ids, cooutput_fate, status, reason,
        protected_ids, protected_columns, forbidden_columns, formal_owner,
        tuple(steps), peak,
        tuple(sorted(row.witness.term_sha256 for row in live)),
        tuple(sorted(row.witness.column for row in live)),
        m_preserved, anchor_preserved, repair_clear,
        sum(row.status == "applied" for row in steps),
        semantics,
    )


def _rows(values: Iterable[object]) -> tuple[object, ...]:
    return tuple(sorted(values, key=lambda row: str(getattr(row, "operation_id"))))


def _compile(
    cut_atlas: object, foundation: ContextFoundation,
) -> HoleContractAtlas:
    cuts = tuple(sorted(getattr(cut_atlas, "cuts"),
                        key=lambda row: str(getattr(row, "cut_id"))))
    r1_rows = _rows(getattr(foundation.interface_atlas, "r1_consumers"))
    charts = tuple(sorted(foundation.one_hole_x_items, key=_item_id))
    _require(len(cuts) == 7 and len(r1_rows) == len(charts) == 4,
             "hole contract Cartesian domain changed")
    contracts = tuple(sorted((
        _compile_one(cut, r1, chart, foundation)
        for cut, r1, chart in product(cuts, r1_rows, charts)
    ), key=lambda row: row.contract_id))
    cut_atlas_id = str(getattr(cut_atlas, "atlas_id"))
    payload = {
        "schema": "plan23_hole_contract_atlas_v1",
        "cut_atlas_id": cut_atlas_id,
        "context_foundation_id": foundation.foundation_id,
        "contract_ids": [row.contract_id for row in contracts],
    }
    return HoleContractAtlas(
        cut_atlas_id, foundation.foundation_id, contracts,
        stable_digest(payload),
    )


@lru_cache(maxsize=1)
def _compile_default() -> HoleContractAtlas:
    from u3_plan22_actions import compile_action_census
    from u3_plan22_context import compile_context_foundation
    from u3_plan22_interfaces import compile_interface_atlas
    from u3_plan23_cuts import compile_cut_atlas

    interface = compile_interface_atlas()
    foundation = compile_context_foundation(interface, compile_action_census())
    cuts = compile_cut_atlas(
        interface_atlas=interface, source_state=foundation.source_state,
    )
    return _compile(cuts, foundation)


def compile_hole_contracts(
    cut_atlas: object | None = None,
    foundation: ContextFoundation | None = None,
) -> HoleContractAtlas:
    """Compile all `7 x 4 x 4` formal post-hole continuations."""

    if cut_atlas is None and foundation is None:
        return _compile_default()
    if foundation is None:
        from u3_plan22_actions import compile_action_census
        from u3_plan22_context import compile_context_foundation

        foundation = compile_context_foundation(
            getattr(cut_atlas, "interface_atlas", None),
            compile_action_census(),
        )
    if cut_atlas is None:
        from u3_plan23_cuts import compile_cut_atlas

        cut_atlas = compile_cut_atlas(
            interface_atlas=foundation.interface_atlas,
            source_state=foundation.source_state,
        )
    return _compile(cut_atlas, foundation)


def hole_contract_report(*, include_rows: bool = False) -> dict[str, object]:
    return compile_hole_contracts().to_data(include_rows=include_rows)


__all__ = [
    "ContractSemantics", "HoleContract", "HoleContractAtlas",
    "MAX_HOLE_CONTRACTS",
    "Plan23ContractError", "SymbolicOccurrence", "SymbolicStep",
    "compile_hole_contracts", "hole_contract_report",
]
