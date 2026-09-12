#!/usr/bin/env python3
"""Immutable records for Plan 28's compact, paused Plan-27 handoff.

Only compact metadata and selected Plan-26 objects enter these records.  A
database path and the time at which a process check was made are operational
provenance; neither is allowed to become a scientific identity input.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from hashlib import sha256
import json
from typing import Mapping, Sequence


class Plan28HandoffRecordError(ValueError):
    """A frozen database, demand, selector, or pause record is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan28HandoffRecordError(message)


def valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def canonical_data(value: object) -> object:
    """Convert selected scientific data to a deterministic JSON value."""

    if value is None or type(value) in (str, int, bool, float):
        return value
    if isinstance(value, bytes):
        return {"bytes_hex": value.hex()}
    if isinstance(value, Mapping):
        return {
            str(key): canonical_data(item)
            for key, item in sorted(value.items(), key=lambda row: str(row[0]))
        }
    if isinstance(value, (tuple, list)):
        return [canonical_data(row) for row in value]
    method = getattr(value, "to_data", None)
    if callable(method):
        return canonical_data(method())
    raise Plan28HandoffRecordError(
        f"unsupported compact handoff value {type(value).__name__}"
    )


def canonical_json(value: object) -> str:
    return json.dumps(
        canonical_data(value), sort_keys=True, separators=(",", ":"),
        ensure_ascii=True,
    )


def stable_digest(value: object) -> str:
    return sha256(canonical_json(value).encode("ascii")).hexdigest()


@dataclass(frozen=True, slots=True)
class FrozenTable:
    name: str
    lifecycle: str
    generation: int
    row_count: int | None

    def __post_init__(self) -> None:
        _require(
            bool(self.name) and self.lifecycle in {"FINALIZED", "APPENDING"}
            and type(self.generation) is int and self.generation > 0
            and (self.row_count is None or (
                type(self.row_count) is int and self.row_count >= 0
            ))
            and ((self.lifecycle == "FINALIZED") ==
                 (self.row_count is not None)),
            "frozen table has an invalid lifecycle or count",
        )

    def to_data(self) -> dict[str, object]:
        return {
            "name": self.name, "lifecycle": self.lifecycle,
            "generation": self.generation, "row_count": self.row_count,
        }


@dataclass(frozen=True, slots=True)
class FrozenDatabase:
    logical_name: str
    path: str = field(compare=False)
    byte_count: int
    schema: str
    complete: bool
    tables: tuple[FrozenTable, ...]
    scientific_ids: tuple[tuple[str, str], ...]
    metadata_sha256: str
    sqlite_schema_sha256: str
    observed_stat: tuple[int, int, int, int] = field(compare=False, repr=False)
    database_id: str = ""

    @classmethod
    def create(cls, **values: object) -> "FrozenDatabase":
        row = object.__new__(cls)
        for name in cls.__dataclass_fields__:  # type: ignore[attr-defined]
            if name != "database_id":
                object.__setattr__(row, name, values[name])
        object.__setattr__(row, "database_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    def __post_init__(self) -> None:
        _require(
            bool(self.logical_name) and bool(self.path)
            and type(self.byte_count) is int and self.byte_count > 0
            and bool(self.schema) and type(self.complete) is bool
            and self.tables == tuple(sorted(
                self.tables, key=lambda row: row.name,
            ))
            and len({row.name for row in self.tables}) == len(self.tables)
            and self.scientific_ids == tuple(sorted(self.scientific_ids))
            and all(bool(name) and valid_id(identifier)
                    for name, identifier in self.scientific_ids)
            and valid_id(self.metadata_sha256)
            and valid_id(self.sqlite_schema_sha256)
            and len(self.observed_stat) == 4
            and self.observed_stat[2] == self.byte_count
            and self.database_id == stable_digest(self._payload()),
            "frozen database lost compact metadata or identity",
        )

    def _payload(self) -> dict[str, object]:
        # The path, inode, device, and mtime are operational.  The logical
        # bytes, declared schema, lifecycle rows, and scientific IDs bind the
        # compact scientific object without hashing the SQLite file.
        return {
            "schema": "plan28_frozen_database_v1",
            "logical_name": self.logical_name,
            "byte_count": self.byte_count,
            "database_schema": self.schema,
            "complete": self.complete,
            "tables": [row.to_data() for row in self.tables],
            "scientific_ids": dict(self.scientific_ids),
            "metadata_sha256": self.metadata_sha256,
            "sqlite_schema_sha256": self.sqlite_schema_sha256,
        }

    def to_data(self) -> dict[str, object]:
        return {
            **self._payload(), "path": self.path,
            "observed_stat": {
                "device": self.observed_stat[0],
                "inode": self.observed_stat[1],
                "byte_count": self.observed_stat[2],
                "mtime_ns": self.observed_stat[3],
            },
            "path_is_scientific_identity_input": False,
            "physical_database_bytes_hashed": False,
            "database_id": self.database_id,
        }


@dataclass(frozen=True, slots=True)
class FrozenDemand:
    relation_id: str
    demand_id: str
    interface_id: str
    payload_json: str
    payload_sha256: str

    @classmethod
    def create(cls, payload: Mapping[str, object]) -> "FrozenDemand":
        encoded = canonical_json(payload)
        relation_id = str(payload.get("relation_id", ""))
        demand_id = str(payload.get("demand_id", ""))
        interface_id = str(payload.get("interface_id", ""))
        return cls(
            relation_id, demand_id, interface_id, encoded,
            sha256(encoded.encode("ascii")).hexdigest(),
        )

    def __post_init__(self) -> None:
        _require(
            all(valid_id(row) for row in (
                self.relation_id, self.demand_id, self.interface_id,
                self.payload_sha256,
            ))
            and sha256(self.payload_json.encode("ascii")).hexdigest()
            == self.payload_sha256,
            "frozen demand lost its complete exact payload",
        )

    def to_data(self) -> dict[str, object]:
        return {
            "relation_id": self.relation_id, "demand_id": self.demand_id,
            "interface_id": self.interface_id,
            "payload": json.loads(self.payload_json),
            "payload_sha256": self.payload_sha256,
        }


@dataclass(frozen=True, slots=True)
class FrozenSelector:
    relation_id: str
    demand_id: str
    residual_id: str
    lift_id: str
    scope: str
    first_failure: str
    logical_count: int
    missing_counter: tuple[tuple[str, int], ...]
    cooutput_counter: tuple[tuple[str, int], ...]
    original_payload_json: str
    membership_bitmap: bytes = field(repr=False)
    membership_sha256: str
    selector_id: str = ""

    @classmethod
    def create(cls, **values: object) -> "FrozenSelector":
        row = object.__new__(cls)
        for name in cls.__dataclass_fields__:  # type: ignore[attr-defined]
            if name != "selector_id":
                object.__setattr__(row, name, values[name])
        object.__setattr__(row, "selector_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    @property
    def member_count(self) -> int:
        return sum(byte.bit_count() for byte in self.membership_bitmap)

    def member_ordinals(self, universe_size: int) -> tuple[int, ...]:
        _require(
            len(self.membership_bitmap) == (universe_size + 7) // 8,
            "selector bitmap has the wrong universe width",
        )
        return tuple(
            ordinal for ordinal in range(universe_size)
            if self.membership_bitmap[ordinal // 8]
            & (1 << (ordinal % 8))
        )

    def __post_init__(self) -> None:
        _require(
            all(valid_id(row) for row in (
                self.relation_id, self.demand_id, self.residual_id,
                self.lift_id, self.membership_sha256, self.selector_id,
            ))
            and bool(self.scope) and bool(self.first_failure)
            and type(self.logical_count) is int and self.logical_count > 0
            and self.missing_counter == tuple(sorted(self.missing_counter))
            and self.cooutput_counter == tuple(sorted(self.cooutput_counter))
            and all(valid_id(identifier) and count > 0
                    for identifier, count in (
                        *self.missing_counter, *self.cooutput_counter,
                    ))
            and sha256(self.membership_bitmap).hexdigest()
            == self.membership_sha256
            and ((self.scope == "identity" and self.logical_count == 1
                  and self.member_count == 0)
                 or (self.scope != "identity"
                     and self.logical_count == self.member_count))
            and self.selector_id == stable_digest(self._payload()),
            "frozen selector lost its original record or exact membership",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan28_frozen_selector_v1",
            "relation_id": self.relation_id, "demand_id": self.demand_id,
            "residual_id": self.residual_id, "lift_id": self.lift_id,
            "scope": self.scope, "first_failure": self.first_failure,
            "logical_count": self.logical_count,
            "missing_counter": [list(row) for row in self.missing_counter],
            "cooutput_counter": [list(row) for row in self.cooutput_counter],
            "original_payload": json.loads(self.original_payload_json),
            "membership_encoding": "little_endian_bitset_over_service_universe",
            "membership_hex": self.membership_bitmap.hex(),
            "membership_sha256": self.membership_sha256,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "member_count": self.member_count,
                "selector_id": self.selector_id}


def id_counter(values: Sequence[str]) -> tuple[tuple[str, int], ...]:
    return tuple(sorted(Counter(values).items()))


@dataclass(frozen=True, slots=True)
class Plan27PausedHandoff:
    pause_date: str
    partial_commit: str
    compact_source_ids: tuple[tuple[str, str], ...]
    databases: tuple[FrozenDatabase, ...]
    recovery_schedule: FrozenDatabase
    populations: tuple[tuple[str, int], ...]
    authority_counts: tuple[tuple[str, int], ...]
    replay_failure_counts: tuple[tuple[str, int], ...]
    analysis_counts: tuple[tuple[str, int], ...]
    service_ids: tuple[str, ...]
    service_universe_id: str
    demands: tuple[FrozenDemand, ...]
    selectors: tuple[FrozenSelector, ...]
    strict_depth_three_status: str
    checker_boundary: str
    observed_at: str = field(compare=False)
    active_plan27_processes: tuple[tuple[int, tuple[str, ...]], ...] = field(
        compare=False, repr=False,
    )
    handoff_id: str = ""

    @classmethod
    def create(cls, **values: object) -> "Plan27PausedHandoff":
        row = object.__new__(cls)
        for name in cls.__dataclass_fields__:  # type: ignore[attr-defined]
            if name != "handoff_id":
                object.__setattr__(row, name, values[name])
        object.__setattr__(row, "handoff_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    def __post_init__(self) -> None:
        demand_ids = tuple(row.demand_id for row in self.demands)
        selector_demands = {row.demand_id for row in self.selectors}
        universe_size = len(self.service_ids)
        _require(
            self.pause_date == "2026-09-12"
            and 7 <= len(self.partial_commit) <= 40
            and all(character in "0123456789abcdef"
                    for character in self.partial_commit)
            and self.compact_source_ids == tuple(sorted(
                self.compact_source_ids,
            ))
            and all(bool(name) and valid_id(identifier)
                    for name, identifier in self.compact_source_ids)
            and self.databases == tuple(sorted(
                self.databases, key=lambda row: row.logical_name,
            ))
            and len({row.logical_name for row in self.databases})
            == len(self.databases)
            and self.populations == tuple(self.populations)
            and all(type(count) is int and count >= 0
                    for _name, count in self.populations)
            and self.authority_counts == tuple(sorted(self.authority_counts))
            and self.replay_failure_counts
            == tuple(sorted(self.replay_failure_counts))
            and self.analysis_counts == tuple(sorted(self.analysis_counts))
            and self.service_ids == tuple(sorted(set(self.service_ids)))
            and all(valid_id(row) for row in self.service_ids)
            and self.service_universe_id == stable_digest(self.service_ids)
            and self.demands == tuple(sorted(
                self.demands, key=lambda row: row.demand_id,
            ))
            and len(set(demand_ids)) == len(self.demands)
            and selector_demands == set(demand_ids)
            and self.selectors == tuple(sorted(
                self.selectors, key=lambda row: (row.demand_id, row.selector_id),
            ))
            and all(len(row.membership_bitmap) == (universe_size + 7) // 8
                    for row in self.selectors)
            and self.strict_depth_three_status
            == "inherited_provisional_not_independently_checked"
            and self.checker_boundary
            == "producer_complete_checker_incomplete_zero_completed_rows"
            and bool(self.observed_at)
            and self.handoff_id == stable_digest(self._payload()),
            "paused Plan-27 handoff lost a compact frozen boundary",
        )
        for demand_id in demand_ids:
            rows = tuple(row for row in self.selectors
                         if row.demand_id == demand_id)
            identities = tuple(row for row in rows if row.scope == "identity")
            _require(
                len(identities) == 1
                and sum(row.logical_count for row in rows) == universe_size + 1,
                "one demand's selectors lost identity or logical coverage",
            )
            seen: set[int] = set()
            for selector in rows:
                ordinals = set(selector.member_ordinals(universe_size))
                _require(not (seen & ordinals),
                         "one demand's selector memberships overlap")
                seen.update(ordinals)
            _require(seen == set(range(universe_size)),
                     "one demand's selector memberships omit services")

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan28_plan27_paused_handoff_v1",
            "pause_date": self.pause_date,
            "partial_commit": self.partial_commit,
            "partial_commit_is_plan27_acceptance": False,
            "compact_source_ids": dict(self.compact_source_ids),
            "database_ids": {
                row.logical_name: row.database_id for row in self.databases
            },
            "recovery_schedule_id": self.recovery_schedule.database_id,
            "populations": dict(self.populations),
            "authority_counts": dict(self.authority_counts),
            "replay_failure_counts": dict(self.replay_failure_counts),
            "analysis_counts": dict(self.analysis_counts),
            "service_universe_id": self.service_universe_id,
            "service_ids": list(self.service_ids),
            "demand_ids": [row.payload_sha256 for row in self.demands],
            "selector_ids": [row.selector_id for row in self.selectors],
            "strict_depth_three_status": self.strict_depth_three_status,
            "checker_boundary": self.checker_boundary,
            "plan27_final_report_exists": False,
            "large_database_bytes_hashed": False,
        }

    def to_data(self, *, include_rows: bool = True) -> dict[str, object]:
        return {
            **self._payload(),
            "databases": [row.to_data() for row in self.databases],
            "recovery_schedule": self.recovery_schedule.to_data(),
            "service_count": len(self.service_ids),
            "demand_count": len(self.demands),
            "selector_count": len(self.selectors),
            "demands": [row.to_data() for row in self.demands]
            if include_rows else [],
            "selectors": [row.to_data() for row in self.selectors]
            if include_rows else [],
            "operational_observation": {
                "observed_at": self.observed_at,
                "active_plan27_processes": [
                    [pid, list(argv)]
                    for pid, argv in self.active_plan27_processes
                ],
                "no_plan27_process_observed": not self.active_plan27_processes,
                "enters_scientific_identity": False,
            },
            "handoff_id": self.handoff_id,
        }


__all__ = [
    "FrozenDatabase", "FrozenDemand", "FrozenSelector", "FrozenTable",
    "Plan27PausedHandoff", "Plan28HandoffRecordError", "canonical_data",
    "canonical_json", "id_counter", "stable_digest", "valid_id",
]
