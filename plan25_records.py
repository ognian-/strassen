#!/usr/bin/env python3
"""Small immutable records for the Plan-25 protected transaction locus.

The records retain the literal payload used by replay.  Digests are only
deterministic addresses for those payloads; no scientific result is accepted
from a digest.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable, Mapping, Sequence

from plan17_records import TermWitness
from u3_branch import stable_digest


PLAN25_MODES = frozenset({"R_then_X", "X_then_R", "atomic"})


class Plan25RecordError(ValueError):
    """A protected-effect record is malformed or no longer payload-bound."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan25RecordError(message)


def valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _ids(values: Iterable[str], *, empty: bool = True) -> tuple[str, ...]:
    rows = tuple(sorted(set(values)))
    _require((empty or bool(rows)) and all(valid_id(row) for row in rows),
             "stable-ID ledger is malformed")
    return rows


def _labels(values: Iterable[str], *, empty: bool = True) -> tuple[str, ...]:
    rows = tuple(sorted(set(values)))
    _require((empty or bool(rows)) and all(type(row) is str and row for row in rows),
             "label ledger is malformed")
    return rows


def _create(cls, identifier: str, values: Mapping[str, object]):
    row = object.__new__(cls)
    for name in cls.__dataclass_fields__:
        if name != identifier:
            object.__setattr__(row, name, values[name])
    object.__setattr__(row, identifier, stable_digest(row._payload()))
    row.__post_init__()
    return row


@dataclass(frozen=True, slots=True)
class ProtectedSourceOccurrence:
    witness: TermWitness = field(compare=False, repr=False)
    owners: tuple[str, ...]
    origin: str
    occurrence_id: str

    def __post_init__(self) -> None:
        _require(
            type(self.witness) is TermWitness
            and self.owners == _labels(self.owners, empty=False)
            and self.origin == "named_source"
            and self.occurrence_id == stable_digest(self._payload()),
            "protected source occurrence is malformed",
        )

    @classmethod
    def create(cls, *, witness: TermWitness, owners: Sequence[str]):
        return _create(cls, "occurrence_id", {
            "witness": witness, "owners": _labels(owners, empty=False),
            "origin": "named_source",
        })

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan25_protected_source_occurrence_v1",
            "witness": self.witness.to_data(), "owners": list(self.owners),
            "origin": self.origin,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "occurrence_id": self.occurrence_id}


@dataclass(frozen=True, slots=True)
class TransactionRoot:
    entrance_operation_id: str
    expansion_operation_id: str
    consumer_row_id: str
    consumer_operation_id: str
    chart_row_id: str
    chart_operation_id: str
    pair_id: str
    mode: str
    native: bool
    interface_witness_ids: tuple[str, ...]
    interface_class_ids: tuple[str, ...]
    interface_columns: tuple[int, ...]
    root_id: str

    def __post_init__(self) -> None:
        _require(
            all(valid_id(value) for value in (
                self.entrance_operation_id, self.expansion_operation_id,
                self.consumer_row_id, self.consumer_operation_id,
                self.chart_row_id, self.chart_operation_id, self.pair_id,
                self.root_id,
            ))
            and self.mode in PLAN25_MODES and type(self.native) is bool
            and self.interface_witness_ids == _ids(self.interface_witness_ids)
            and self.interface_class_ids == _ids(self.interface_class_ids)
            and self.interface_columns == tuple(sorted(set(self.interface_columns)))
            # The compiled U3 dictionary has 91,125 columns.  A transaction
            # root deliberately binds the complete source/interface context,
            # not just the lower-column exceptional/K4 witnesses.
            and all(type(row) is int and 0 <= row < 91_125
                    for row in self.interface_columns)
            and self.root_id == stable_digest(self._payload()),
            "transaction root is incomplete",
        )

    @classmethod
    def create(cls, **values: object):
        values["interface_witness_ids"] = _ids(values["interface_witness_ids"])
        values["interface_class_ids"] = _ids(values["interface_class_ids"])
        values["interface_columns"] = tuple(sorted(set(values["interface_columns"])))
        return _create(cls, "root_id", values)

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan25_transaction_root_v1",
            "entrance_operation_id": self.entrance_operation_id,
            "expansion_operation_id": self.expansion_operation_id,
            "consumer_row_id": self.consumer_row_id,
            "consumer_operation_id": self.consumer_operation_id,
            "chart_row_id": self.chart_row_id,
            "chart_operation_id": self.chart_operation_id,
            "pair_id": self.pair_id, "mode": self.mode, "native": self.native,
            "interface_witness_ids": list(self.interface_witness_ids),
            "interface_class_ids": list(self.interface_class_ids),
            "interface_columns": list(self.interface_columns),
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "root_id": self.root_id}


@dataclass(frozen=True, slots=True)
class ControlRow:
    arm_id: str
    consumer_operation_id: str
    chart_operation_id: str
    mode: str
    expected_failure: str
    control_id: str

    def __post_init__(self) -> None:
        _require(
            all(valid_id(value) for value in (
                self.arm_id, self.consumer_operation_id,
                self.chart_operation_id, self.control_id,
            )) and self.mode in PLAN25_MODES
            and self.expected_failure in {
                "required_exact_source_absent",
                "atomic_required_exact_source_absent",
            }
            and self.control_id == stable_digest(self._payload()),
            "Plan-24 row-wise control is malformed",
        )

    @classmethod
    def create(cls, **values: object):
        return _create(cls, "control_id", values)

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan25_rowwise_control_v1", "arm_id": self.arm_id,
            "consumer_operation_id": self.consumer_operation_id,
            "chart_operation_id": self.chart_operation_id, "mode": self.mode,
            "expected_failure": self.expected_failure,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "control_id": self.control_id}


@dataclass(frozen=True, slots=True)
class OwnerNoGoProof:
    exceptional_arm_id: str
    entrance_operation_id: str
    source_owner: str
    introduced_owner_ids: tuple[str, ...]
    proof_path_operation_ids: tuple[str, ...]
    induction_rule: str
    monotone_owner_union: bool
    singleton_restoration_impossible: bool
    proof_id: str

    def __post_init__(self) -> None:
        _require(
            valid_id(self.exceptional_arm_id)
            and valid_id(self.entrance_operation_id)
            and type(self.source_owner) is str and self.source_owner
            and self.introduced_owner_ids == _labels(
                self.introduced_owner_ids, empty=False,
            )
            and self.proof_path_operation_ids == _ids(
                self.proof_path_operation_ids, empty=False,
            )
            and self.induction_rule
            == "output_owners_are_exact_union_of_consumed_component_owners"
            and self.monotone_owner_union is True
            and self.singleton_restoration_impossible
            == bool(self.introduced_owner_ids)
            and self.proof_id == stable_digest(self._payload()),
            "owner no-go is asserted rather than induced from the union rule",
        )

    @classmethod
    def create(cls, **values: object):
        values["introduced_owner_ids"] = _labels(
            values["introduced_owner_ids"], empty=False,
        )
        values["proof_path_operation_ids"] = _ids(
            values["proof_path_operation_ids"], empty=False,
        )
        values["induction_rule"] = (
            "output_owners_are_exact_union_of_consumed_component_owners"
        )
        values["monotone_owner_union"] = True
        values["singleton_restoration_impossible"] = True
        return _create(cls, "proof_id", values)

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan25_owner_no_go_v1",
            "exceptional_arm_id": self.exceptional_arm_id,
            "entrance_operation_id": self.entrance_operation_id,
            "source_owner": self.source_owner,
            "introduced_owner_ids": list(self.introduced_owner_ids),
            "proof_path_operation_ids": list(self.proof_path_operation_ids),
            "induction_rule": self.induction_rule,
            "monotone_owner_union": self.monotone_owner_union,
            "singleton_restoration_impossible": (
                self.singleton_restoration_impossible
            ),
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "proof_id": self.proof_id}


__all__ = [
    "ControlRow", "OwnerNoGoProof", "PLAN25_MODES", "Plan25RecordError",
    "ProtectedSourceOccurrence", "TransactionRoot", "valid_id",
]
