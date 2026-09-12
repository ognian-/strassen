#!/usr/bin/env python3
"""Bounded independent checker for the compact Plan-28 campaign.

The checker accepts the in-memory campaign objects assembled by the Plan-28
orchestrator.  It opens the paused Plan-27 SQLite files only through immutable,
metadata-only connections; it never imports a Plan-27 population loader.

Checks in this module deliberately reconstruct inner mathematical data.  A
matching outer digest is useful corruption detection, but is never accepted as
a substitute for an exact tensor, decoder, bridge, replay, or chart check.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from io import BytesIO
from itertools import permutations, product
import json
from math import prod
import os
from pathlib import Path
import pickle
import sqlite3
from typing import Iterable, Mapping, Sequence
from urllib.parse import quote

from plan28_fixture_data import (
    EXPECTED_SELECTOR_COUNT, EXPECTED_SERVICE_COUNT,
    MAX_BRIDGE_NODES, MAX_LIVE_STATES, MAX_PIVOT_WIDTH,
    PLAN27_ANALYSIS_COUNTS, PLAN27_AUTHORITIES, PLAN27_COMMIT,
    PLAN27_CAMPAIGN_ROOT, PLAN27_DATABASES, PLAN27_PAUSE_TIMESTAMP,
    PLAN27_POPULATIONS, PLAN27_RECOVERY_SCHEDULE, PLAN27_REPLAY_FAILURES,
    PLAN27_SCIENTIFIC_IDS,
)


_BRIDGE_NODE_ROLES = (
    "target_relation", "fixed_service", "decoded_family",
    "relative_molecule", "zero_relation", "flexible_closure",
)
_SUPPLIER_ROLES = tuple(
    role for role in _BRIDGE_NODE_ROLES if role != "target_relation"
)
_FRONTIER_GUARD_ORDER = (
    "source_multiset_complete", "execution_order_ready",
    "target_from_designated_g", "protected_preserved",
    "anchor_preserved", "resource_unique", "collision_free",
    "peak_ceiling", "r2_ready",
)
_RESOURCE_EXIT_METRICS = {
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
_RESOURCE_EXIT_KINDS = frozenset(_RESOURCE_EXIT_METRICS)


class Plan28CheckError(ValueError):
    """A bounded Plan-28 artifact failed independent reconstruction."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan28CheckError(message)


def _field(row: object, name: str, default: object = None) -> object:
    return row.get(name, default) if isinstance(row, Mapping) else getattr(
        row, name, default,
    )


def _rows(row: object, *names: str) -> tuple[object, ...]:
    for name in names:
        value = _field(row, name)
        if isinstance(value, Sequence) and not isinstance(
            value, (str, bytes, bytearray)
        ):
            return tuple(value)
    return ()


def _valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _canonical(value: object) -> object:
    if value is None or type(value) in (str, int, bool, float):
        return value
    if isinstance(value, Fraction):
        return [value.numerator, value.denominator]
    if isinstance(value, bytes):
        return {"bytes_hex": value.hex()}
    if isinstance(value, Mapping):
        return {
            str(key): _canonical(item)
            for key, item in sorted(value.items(), key=lambda pair: str(pair[0]))
        }
    if isinstance(value, (tuple, list)):
        return [_canonical(item) for item in value]
    method = getattr(value, "to_data", None)
    if callable(method):
        return _canonical(method())
    raise Plan28CheckError(
        f"cannot canonically encode {type(value).__name__}"
    )


def _stable(value: object) -> str:
    encoded = json.dumps(
        _canonical(value), sort_keys=True, separators=(",", ":"),
        ensure_ascii=True,
    )
    return sha256(encoded.encode("ascii")).hexdigest()


def _counter_data(values: Iterable[str]) -> tuple[tuple[str, int], ...]:
    return tuple(sorted(Counter(values).items()))


def _canonical_counter(value: object, label: str) -> tuple[tuple[str, int], ...]:
    try:
        rows = tuple((str(key), int(count)) for key, count in value)  # type: ignore[union-attr]
    except (TypeError, ValueError) as error:
        raise Plan28CheckError(f"{label} is not a counter") from error
    _require(
        rows == tuple(sorted(rows))
        and len({key for key, _count in rows}) == len(rows)
        and all(_valid_id(key) and type(count) is int and count > 0
                for key, count in rows),
        f"{label} is noncanonical",
    )
    return rows


def _json_payload(encoded: object, label: str) -> Mapping[str, object]:
    _require(type(encoded) is str, f"{label} is not canonical JSON text")
    try:
        value = json.loads(encoded)
    except json.JSONDecodeError as error:
        raise Plan28CheckError(f"{label} is malformed JSON") from error
    _require(isinstance(value, Mapping), f"{label} is not a JSON object")
    recoded = json.dumps(
        _canonical(value), sort_keys=True, separators=(",", ":"),
        ensure_ascii=True,
    )
    _require(recoded == encoded, f"{label} is not canonical JSON")
    return value


# ---------------------------------------------------------------------------
# Literal witnesses and sparse tensors


def _term_data(row: object) -> dict[str, object]:
    return {
        "column": int(_field(row, "column")),
        "entries": [list(pair) for pair in _field(row, "entries", ())],
        "factors": [list(factor) for factor in _field(row, "factors", ())],
        "spatial_class": str(_field(row, "spatial_class", "")),
        "profile": str(_field(row, "profile", "")),
        "flexible": _field(row, "flexible"),
        "term_sha256": str(_field(row, "term_sha256", "")),
    }


def _check_term(row: object, *, dictionary: Sequence[object] | None = None) -> str:
    data = _term_data(row)
    column = data["column"]
    entries = tuple(tuple(pair) for pair in data["entries"])  # type: ignore[arg-type]
    factors = tuple(tuple(factor) for factor in data["factors"])  # type: ignore[arg-type]
    _require(
        type(column) is int and 0 <= column < 91_125
        and len(factors) == 3
        and all(len(factor) == 9 and any(factor)
                and all(type(value) is int for value in factor)
                for factor in factors)
        and entries == tuple(sorted(entries))
        and len({cell for cell, _coefficient in entries}) == len(entries)
        and all(type(cell) is int and 0 <= cell < 729
                and type(coefficient) is int and coefficient
                for cell, coefficient in entries)
        and type(data["flexible"]) is bool,
        "literal term has malformed factors, entries, or typing",
    )
    expanded: dict[int, int] = {}
    for first, second, third in product(range(9), repeat=3):
        coefficient = (
            factors[0][first] * factors[1][second] * factors[2][third]
        )
        if coefficient:
            expanded[(first * 9 + second) * 9 + third] = coefficient
    _require(tuple(sorted(expanded.items())) == entries,
             "literal term factors do not expand to its inner entries")
    masks = tuple(sum(1 << index for index, value in enumerate(factor) if value)
                  for factor in factors)
    if dictionary is not None:
        record = dictionary[column]
        _require(tuple(_field(record, "factor_support_masks")) == masks,
                 "literal term column disagrees with its factor support")
        _require(str(_field(record, "profile")) == data["profile"],
                 "literal term profile disagrees with its dictionary column")
        try:
            from u3_anchor import spatial_class
            _require(spatial_class(record) == data["spatial_class"],
                     "literal term spatial class changed")
        except ImportError:
            pass
    payload = {
        "schema": "plan17_literal_term_witness_v1",
        "column": column,
        "entries": [list(pair) for pair in entries],
        "factors": [list(factor) for factor in factors],
        "spatial_class": data["spatial_class"],
        "profile": data["profile"],
        "flexible": data["flexible"],
    }
    identifier = str(data["term_sha256"])
    _require(_valid_id(identifier) and identifier == _stable(payload),
             "literal term digest does not bind its inner witness")
    return identifier


def _sum_terms(values: Iterable[object]) -> tuple[tuple[int, int], ...]:
    total: Counter[int] = Counter()
    for row in values:
        _check_term(row)
        total.update(dict(tuple(tuple(pair) for pair in _field(row, "entries", ()))))
    return tuple(sorted((cell, value) for cell, value in total.items() if value))


def _term_counter(values: Iterable[object]) -> Counter[str]:
    result: Counter[str] = Counter()
    for row in values:
        result[_check_term(row)] += 1
    return result


def _term_from_data(row: object) -> object:
    """Return JSON witness data after validating it as a literal witness."""

    _check_term(row)
    return row


# ---------------------------------------------------------------------------
# Metadata-only paused handoff reconstruction


_METADATA_TABLES = frozenset({
    "sqlite_master", "sqlite_schema", "plan27_meta", "metadata",
    "plan27_spool_tables",
})


class _PrimitiveUnpickler(pickle.Unpickler):
    def find_class(self, module: str, name: str) -> object:
        raise pickle.UnpicklingError(
            f"metadata requested forbidden global {module}.{name}"
        )


def _primitive_pickle(payload: object) -> object:
    if isinstance(payload, memoryview):
        payload = payload.tobytes()
    _require(isinstance(payload, (bytes, bytearray)),
             "metadata pickle is not bytes")
    try:
        return _PrimitiveUnpickler(BytesIO(bytes(payload))).load()
    except (pickle.PickleError, EOFError, ValueError) as error:
        raise Plan28CheckError("metadata pickle is not primitive") from error


def _metadata_authorizer(
    action: int, argument1: str | None, _argument2: str | None,
    _database: str | None, _trigger: str | None,
) -> int:
    if action == sqlite3.SQLITE_READ and argument1 not in _METADATA_TABLES:
        return sqlite3.SQLITE_DENY
    forbidden = {
        getattr(sqlite3, name) for name in (
            "SQLITE_INSERT", "SQLITE_UPDATE", "SQLITE_DELETE",
            "SQLITE_CREATE_INDEX", "SQLITE_CREATE_TABLE",
            "SQLITE_CREATE_TEMP_INDEX", "SQLITE_CREATE_TEMP_TABLE",
            "SQLITE_CREATE_TEMP_TRIGGER", "SQLITE_CREATE_TEMP_VIEW",
            "SQLITE_CREATE_TRIGGER", "SQLITE_CREATE_VIEW",
            "SQLITE_DROP_INDEX", "SQLITE_DROP_TABLE",
            "SQLITE_DROP_TEMP_INDEX", "SQLITE_DROP_TEMP_TABLE",
            "SQLITE_DROP_TEMP_TRIGGER", "SQLITE_DROP_TEMP_VIEW",
            "SQLITE_DROP_TRIGGER", "SQLITE_DROP_VIEW", "SQLITE_ALTER_TABLE",
            "SQLITE_REINDEX", "SQLITE_ANALYZE", "SQLITE_ATTACH",
            "SQLITE_DETACH", "SQLITE_TRANSACTION", "SQLITE_SAVEPOINT",
        ) if hasattr(sqlite3, name)
    }
    return sqlite3.SQLITE_DENY if action in forbidden else sqlite3.SQLITE_OK


def _stat(path: Path) -> tuple[int, int, int, int]:
    value = path.stat()
    return value.st_dev, value.st_ino, value.st_size, value.st_mtime_ns


def _read_metadata_only(path_value: object) -> dict[str, object]:
    path = Path(str(path_value)).resolve(strict=True)
    before = _stat(path)
    uri = f"file:{quote(str(path), safe='/')}?mode=ro&immutable=1"
    connection = sqlite3.connect(uri, uri=True)
    try:
        connection.execute("PRAGMA query_only=ON")
        connection.set_authorizer(_metadata_authorizer)
        schema_rows = tuple(connection.execute(
            "SELECT type,name,tbl_name,sql FROM sqlite_schema "
            "WHERE sql IS NOT NULL ORDER BY type,name"
        ))
        names = {str(row[1]) for row in schema_rows if row[0] == "table"}
        _require("plan27_spool_tables" in names,
                 "paused database has no lifecycle catalog")
        table_rows = tuple(connection.execute(
            "SELECT table_name,lifecycle,generation,row_count "
            "FROM plan27_spool_tables ORDER BY table_name"
        ))
        if "plan27_meta" in names:
            raw = tuple(connection.execute(
                "SELECT scope,key,value FROM plan27_meta ORDER BY scope,key"
            ))
            _require(len({str(scope) for scope, _key, _value in raw}) == 1,
                     "JSON metadata contains multiple scopes")
            metadata = {}
            for _scope, key, value in raw:
                try:
                    metadata[str(key)] = json.loads(str(value))
                except json.JSONDecodeError as error:
                    raise Plan28CheckError("JSON metadata is malformed") from error
        elif "metadata" in names:
            raw = tuple(connection.execute(
                "SELECT key,value FROM metadata ORDER BY key"
            ))
            metadata = {str(key): _primitive_pickle(value)
                        for key, value in raw}
        else:
            raise Plan28CheckError("paused database has no metadata table")
    except sqlite3.Error as error:
        raise Plan28CheckError("immutable metadata inspection failed") from error
    finally:
        connection.close()
    after = _stat(path)
    _require(before == after, "paused database changed during inspection")
    return {
        "stat": before,
        "schema_rows": tuple(tuple(str(value) for value in row)
                             for row in schema_rows),
        "tables": tuple((str(name), str(lifecycle), int(generation),
                         None if count is None else int(count))
                        for name, lifecycle, generation, count in table_rows),
        "metadata": metadata,
    }


def _database_payload(row: object) -> dict[str, object]:
    return {
        "schema": "plan28_frozen_database_v1",
        "logical_name": str(_field(row, "logical_name")),
        "byte_count": int(_field(row, "byte_count")),
        "database_schema": str(_field(row, "schema")),
        "complete": _field(row, "complete"),
        "tables": [{
            "name": str(_field(table, "name")),
            "lifecycle": str(_field(table, "lifecycle")),
            "generation": int(_field(table, "generation")),
            "row_count": _field(table, "row_count"),
        } for table in _rows(row, "tables")],
        "scientific_ids": dict(_rows(row, "scientific_ids")),
        "metadata_sha256": str(_field(row, "metadata_sha256")),
        "sqlite_schema_sha256": str(_field(row, "sqlite_schema_sha256")),
    }


def _check_database(row: object) -> dict[str, object]:
    live = _read_metadata_only(_field(row, "path"))
    stat = tuple(_field(row, "observed_stat", ()))
    _require(stat == live["stat"] and int(_field(row, "byte_count")) == stat[2],
             "frozen database stat or byte count changed")
    metadata = live["metadata"]
    tables = live["tables"]
    frozen_tables = tuple(
        (str(_field(table, "name")), str(_field(table, "lifecycle")),
         int(_field(table, "generation")), _field(table, "row_count"))
        for table in _rows(row, "tables")
    )
    _require(frozen_tables == tables,
             "frozen database lifecycle metadata changed")
    _require(
        str(_field(row, "schema")) == str(metadata.get("schema", ""))
        and _field(row, "complete") is metadata.get("complete"),
        "frozen database schema/completion metadata changed",
    )
    science = tuple(sorted(
        (str(key), str(value)) for key, value in metadata.items()
        if ((str(key).endswith("_id") or str(key) in {
            "atlas_id", "analysis_id", "universe_id", "schedule_id",
        }) and _valid_id(value))
    ))
    _require(science == tuple(_rows(row, "scientific_ids")),
             "frozen database scientific IDs changed")
    _require(str(_field(row, "metadata_sha256")) == _stable(metadata),
             "frozen database metadata digest changed")
    normalized_schema = [list(values) for values in live["schema_rows"]]
    _require(str(_field(row, "sqlite_schema_sha256")) == _stable(normalized_schema),
             "frozen SQLite schema changed")
    payload = _database_payload(row)
    _require(str(_field(row, "database_id")) == _stable(payload),
             "frozen database identity does not bind its metadata")
    return live


def _ids_from_json(values: object) -> tuple[str, ...]:
    result = []
    for value in values if isinstance(values, Sequence) else ():
        identifier = _field(value, "term_sha256", value)
        _require(_valid_id(identifier), "compact payload contains a malformed ID")
        result.append(str(identifier))
    return tuple(result)


def _check_frozen_demand(row: object) -> Mapping[str, object]:
    payload = _json_payload(_field(row, "payload_json"), "frozen demand")
    encoded = str(_field(row, "payload_json"))
    _require(sha256(encoded.encode("ascii")).hexdigest()
             == _field(row, "payload_sha256"),
             "frozen demand payload digest changed")
    for name in ("relation_id", "demand_id", "interface_id"):
        _require(_valid_id(_field(row, name))
                 and payload.get(name) == _field(row, name),
                 f"frozen demand {name} changed")
    required = tuple(payload.get("required_terms", ()))
    produced = tuple(payload.get("produced_terms", ()))
    if required or produced:
        _require(required and produced, "demand lost one literal equality side")
        for witness in (*required, *produced):
            _term_from_data(witness)
        _require(_sum_terms(required) == _sum_terms(produced),
                 "frozen demand is not an exact tensor equality")
        expected_required = _counter_data(_ids_from_json(required))
        expected_produced = _counter_data(_ids_from_json(produced))
        if "required_counter" in payload:
            _require(tuple(tuple(value) for value in payload["required_counter"])
                     == expected_required,
                     "demand required counter differs from literal terms")
        if "produced_counter" in payload:
            _require(tuple(tuple(value) for value in payload["produced_counter"])
                     == expected_produced,
                     "demand produced counter differs from literal terms")
        target = payload.get("target_witness")
        if target is not None:
            target_id = _check_term(target)
            _require(expected_produced.count((target_id, 1)) == 1
                     and target_id not in dict(expected_required),
                     "demand target is not a unique produced witness")
    return payload


def _selector_payload(row: object) -> dict[str, object]:
    original = _json_payload(
        _field(row, "original_payload_json"), "frozen selector payload",
    )
    return {
        "schema": "plan28_frozen_selector_v1",
        "relation_id": str(_field(row, "relation_id")),
        "demand_id": str(_field(row, "demand_id")),
        "residual_id": str(_field(row, "residual_id")),
        "lift_id": str(_field(row, "lift_id")),
        "scope": str(_field(row, "scope")),
        "first_failure": str(_field(row, "first_failure")),
        "logical_count": int(_field(row, "logical_count")),
        "missing_counter": [list(value) for value in _field(
            row, "missing_counter", (),
        )],
        "cooutput_counter": [list(value) for value in _field(
            row, "cooutput_counter", (),
        )],
        "original_payload": original,
        "membership_encoding": "little_endian_bitset_over_service_universe",
        "membership_hex": bytes(_field(row, "membership_bitmap", b"")).hex(),
        "membership_sha256": str(_field(row, "membership_sha256", "")),
    }


def _check_selector(row: object, handoff: object) -> set[int]:
    original = _json_payload(
        _field(row, "original_payload_json"), "frozen selector payload",
    )
    for name in ("relation_id", "demand_id", "residual_id", "scope",
                 "first_failure"):
        _require(str(original.get(name, "")) == str(_field(row, name)),
                 f"selector original payload disagrees on {name}")
    logical = int(_field(row, "logical_count"))
    _require(int(original.get("service_count", logical)) == logical,
             "selector logical count changed from its original record")
    missing = _canonical_counter(_field(row, "missing_counter", ()),
                                 "selector missing counter")
    cooutput = _canonical_counter(_field(row, "cooutput_counter", ()),
                                  "selector cooutput counter")
    original_missing = _counter_data(_ids_from_json(
        original.get("missing_companion_ids", ()),
    ))
    original_cooutput = _counter_data(_ids_from_json(
        original.get("cooutput_ids", ()),
    ))
    _require(missing == original_missing and cooutput == original_cooutput,
             "selector counters differ from the original inner record")
    bitmap = bytes(_field(row, "membership_bitmap", b""))
    universe = _rows(handoff, "service_ids")
    _require(len(bitmap) == (len(universe) + 7) // 8,
             "selector bitmap has the wrong universe width")
    if len(universe) % 8:
        _require(not bitmap[-1] & ~((1 << (len(universe) % 8)) - 1),
                 "selector bitmap sets a padding bit")
    _require(sha256(bitmap).hexdigest() == _field(row, "membership_sha256"),
             "selector membership bytes changed")
    members = {
        ordinal for ordinal in range(len(universe))
        if bitmap[ordinal // 8] & (1 << (ordinal % 8))
    }
    scope = str(_field(row, "scope"))
    _require((scope == "identity" and logical == 1 and not members)
             or (scope != "identity" and logical == len(members)),
             "selector membership does not realize its logical count")
    payload = _selector_payload(row)
    _require(_valid_id(_field(row, "selector_id"))
             and _field(row, "selector_id") == _stable(payload),
             "selector identity does not bind its inner payload")
    return members


def _handoff_payload(row: object) -> dict[str, object]:
    return {
        "schema": "plan28_plan27_paused_handoff_v1",
        "pause_date": str(_field(row, "pause_date")),
        "partial_commit": str(_field(row, "partial_commit")),
        "partial_commit_is_plan27_acceptance": False,
        "compact_source_ids": dict(_rows(row, "compact_source_ids")),
        "database_ids": {
            str(_field(database, "logical_name")): str(_field(database, "database_id"))
            for database in _rows(row, "databases")
        },
        "recovery_schedule_id": str(_field(
            _field(row, "recovery_schedule"), "database_id",
        )),
        "populations": dict(_rows(row, "populations")),
        "authority_counts": dict(_rows(row, "authority_counts")),
        "replay_failure_counts": dict(_rows(row, "replay_failure_counts")),
        "analysis_counts": dict(_rows(row, "analysis_counts")),
        "service_universe_id": str(_field(row, "service_universe_id")),
        "service_ids": list(_rows(row, "service_ids")),
        "demand_ids": [str(_field(demand, "payload_sha256"))
                       for demand in _rows(row, "demands")],
        "selector_ids": [str(_field(selector, "selector_id"))
                         for selector in _rows(row, "selectors")],
        "strict_depth_three_status": str(_field(
            row, "strict_depth_three_status",
        )),
        "checker_boundary": str(_field(row, "checker_boundary")),
        "plan27_final_report_exists": False,
        "large_database_bytes_hashed": False,
    }


def _compact_mapping(row: object, label: str) -> Mapping[str, object]:
    """Read one already-in-memory compact row without producer helpers."""

    if isinstance(row, Mapping):
        result = row
    else:
        method = getattr(row, "to_data", None)
        _require(callable(method), f"{label} has no compact serialization")
        result = method()
    _require(isinstance(result, Mapping), f"{label} is not a compact mapping")
    return result


def _compact_identifier(row: object, *names: str) -> str:
    for name in names:
        value = _field(row, name)
        if _valid_id(value):
            return str(value)
    raise Plan28CheckError(
        f"compact {type(row).__name__} has no identity in {names}"
    )


def _compact_witness_ids(values: Sequence[object]) -> tuple[str, ...]:
    result = tuple(str(_field(row, "term_sha256", row)) for row in values)
    _require(all(_valid_id(value) for value in result),
             "compact selector contains a malformed witness identity")
    return result


def _original_selector_rows(live_handoff: object) -> tuple[object, ...]:
    explicit = _rows(live_handoff, "original_selectors")
    if explicit:
        return explicit
    analysis = _field(live_handoff, "analysis")
    matches = tuple(
        tuple(rows) for name, rows in _rows(analysis, "frontiers_by_layer")
        if str(name) == "source_demand"
    )
    _require(len(matches) == 1,
             "live compact handoff lost its source-demand selectors")
    return matches[0]


def _check_compact_handoff_sources(
    handoff: object, live_handoff: object, interface_atlas: object,
) -> None:
    """Rebuild the frozen 15/75 cut from its two compact source objects.

    This deliberately duplicates the extraction contract.  It never imports
    ``freeze_selected_objects`` and only traverses the finite objects already
    injected into the checker.
    """

    source_ids = dict(_rows(handoff, "compact_source_ids"))
    _require(source_ids == {
        "plan27_handoff": _compact_identifier(live_handoff, "handoff_id"),
        "demand_interfaces": _compact_identifier(interface_atlas, "atlas_id"),
    }, "paused handoff is not bound to the injected compact sources")

    interface_rows = _rows(interface_atlas, "interfaces", "demands")
    lift_rows = _rows(interface_atlas, "selector_lifts", "selectors")
    original_rows = _original_selector_rows(live_handoff)
    _require(len(interface_rows) == 15 and len(lift_rows) == 75
             and len(original_rows) == 75,
             "injected compact sources are not the complete 15/75 cut")

    postings = _field(interface_atlas, "postings")
    raw_services = _field(live_handoff, "service_ids", _field(
        postings, "service_ids", (),
    ))
    _require(isinstance(raw_services, Sequence)
             and not isinstance(raw_services, (str, bytes, bytearray)),
             "injected compact source has no service universe")
    service_ids = tuple(sorted(str(value) for value in raw_services))
    _require(service_ids == tuple(_rows(handoff, "service_ids"))
             and len(service_ids) == len(set(service_ids))
             and all(_valid_id(value) for value in service_ids),
             "paused service universe differs from the injected source")
    index = {identifier: ordinal for ordinal, identifier in enumerate(service_ids)}

    frozen_demands = {
        str(_field(row, "demand_id")): row for row in _rows(handoff, "demands")
    }
    expected_demand_ids: set[str] = set()
    for interface in interface_rows:
        data = _compact_mapping(interface, "demand interface")
        demand_id = _compact_identifier(interface, "demand_id")
        expected_demand_ids.add(demand_id)
        _require(demand_id in frozen_demands,
                 "injected demand is absent from the paused handoff")
        encoded = json.dumps(
            _canonical(data), sort_keys=True, separators=(",", ":"),
            ensure_ascii=True,
        )
        frozen = frozen_demands[demand_id]
        _require(
            str(_field(frozen, "payload_json")) == encoded
            and str(_field(frozen, "payload_sha256"))
            == sha256(encoded.encode("ascii")).hexdigest()
            and str(_field(frozen, "relation_id"))
            == _compact_identifier(interface, "relation_id")
            and str(_field(frozen, "interface_id"))
            == _compact_identifier(interface, "interface_id"),
            "paused demand payload differs from its injected interface",
        )
    _require(expected_demand_ids == set(frozen_demands),
             "paused handoff contains a demand absent from its interface atlas")

    originals: dict[str, tuple[object, Mapping[str, object]]] = {}
    for original in original_rows:
        data = _compact_mapping(original, "source-demand selector")
        residual_id = _compact_identifier(original, "residual_id")
        _require(residual_id not in originals,
                 "injected source repeats a selector residual")
        originals[residual_id] = (original, data)
    frozen_by_lift = {
        str(_field(row, "lift_id")): row for row in _rows(handoff, "selectors")
    }
    _require(len(frozen_by_lift) == len(lift_rows) == 75,
             "paused or injected selector population repeats a lift")
    expected_lifts: set[str] = set()
    for lift in lift_rows:
        lift_id = _compact_identifier(lift, "lift_id")
        residual_id = _compact_identifier(lift, "residual_id")
        _require(lift_id not in expected_lifts and residual_id in originals
                 and lift_id in frozen_by_lift,
                 "injected selector lift is duplicated, orphaned, or absent")
        expected_lifts.add(lift_id)
        original, data = originals[residual_id]
        frozen = frozen_by_lift[lift_id]
        relation_id = _compact_identifier(original, "relation_id")
        demand_id = _compact_identifier(original, "demand_id")
        members = tuple(str(value) for value in _rows(lift, "service_ids"))
        _require(members == tuple(sorted(set(members)))
                 and all(value in index for value in members),
                 "injected selector membership is noncanonical")
        bitmap = bytearray((len(service_ids) + 7) // 8)
        for identifier in members:
            ordinal = index[identifier]
            bitmap[ordinal // 8] |= 1 << (ordinal % 8)
        original_json = json.dumps(
            _canonical(data), sort_keys=True, separators=(",", ":"),
            ensure_ascii=True,
        )
        missing = _rows(original, "missing_companion_ids") or tuple(
            data.get("missing_companion_ids", ())
        )
        cooutputs = _rows(original, "cooutput_ids") or tuple(
            data.get("cooutput_ids", ())
        )
        logical = int(_field(original, "service_count", _field(
            lift, "logical_count", 0,
        )))
        _require(
            str(_field(frozen, "relation_id")) == relation_id
            and str(_field(frozen, "demand_id")) == demand_id
            and str(_field(frozen, "residual_id")) == residual_id
            and str(_field(frozen, "scope")) == str(_field(original, "scope"))
            and str(_field(frozen, "first_failure"))
            == str(_field(original, "first_failure"))
            and int(_field(frozen, "logical_count")) == logical
            and tuple(_field(frozen, "missing_counter", ()))
            == _counter_data(_compact_witness_ids(missing))
            and tuple(_field(frozen, "cooutput_counter", ()))
            == _counter_data(_compact_witness_ids(cooutputs))
            and str(_field(frozen, "original_payload_json")) == original_json
            and bytes(_field(frozen, "membership_bitmap", b"")) == bytes(bitmap)
            and _compact_identifier(lift, "relation_id") == relation_id
            and _compact_identifier(lift, "demand_id") == demand_id,
            "paused selector differs from its original row or lifted membership",
        )
    _require(expected_lifts == set(frozen_by_lift),
             "paused handoff contains a selector absent from its interface atlas")


def _check_frozen_plan27_contract(
    handoff: object, by_name: Mapping[str, object], recovery: object,
) -> None:
    expected_databases = {
        name: (filename, byte_count)
        for name, filename, byte_count in PLAN27_DATABASES
    }
    _require(set(by_name) == set(expected_databases),
             "frozen Plan-27 database registry changed")
    for name, (filename, byte_count) in expected_databases.items():
        row = by_name[name]
        _require(
            Path(str(_field(row, "path"))).resolve()
            == (PLAN27_CAMPAIGN_ROOT / filename).resolve()
            and int(_field(row, "byte_count")) == byte_count,
            f"frozen Plan-27 {name} database path or size changed",
        )
    expected_ids = dict(PLAN27_SCIENTIFIC_IDS)
    actual_ids = {
        "schedule_universe": dict(_rows(
            by_name["schedule"], "scientific_ids",
        )).get("universe_id"),
        "schedule": dict(_rows(
            by_name["schedule"], "scientific_ids",
        )).get("schedule_id"),
        "presentation": dict(_rows(
            by_name["presentations"], "scientific_ids",
        )).get("atlas_id"),
        "presentation_universe": dict(_rows(
            by_name["presentations"], "scientific_ids",
        )).get("universe_id"),
        "replay": dict(_rows(
            by_name["replay"], "scientific_ids",
        )).get("atlas_id"),
        "analysis": dict(_rows(
            by_name["analysis"], "scientific_ids",
        )).get("analysis_id"),
    }
    _require(actual_ids == expected_ids,
             "frozen Plan-27 scientific identities changed")
    _require(
        tuple(_rows(handoff, "populations")) == PLAN27_POPULATIONS
        and dict(_rows(handoff, "authority_counts"))
        == dict(PLAN27_AUTHORITIES)
        and dict(_rows(handoff, "replay_failure_counts"))
        == dict(PLAN27_REPLAY_FAILURES)
        and dict(_rows(handoff, "analysis_counts"))
        == dict(PLAN27_ANALYSIS_COUNTS)
        and len(_rows(handoff, "service_ids")) == EXPECTED_SERVICE_COUNT,
        "frozen Plan-27 population, authority, or analysis constants changed",
    )
    _require(
        str(_field(handoff, "pause_date")) == PLAN27_PAUSE_TIMESTAMP
        and str(_field(handoff, "partial_commit")) == PLAN27_COMMIT,
        "frozen Plan-27 pause or full partial-commit binding changed",
    )
    recovery_path = Path(str(_field(recovery, "path"))).resolve()
    _require(recovery_path == PLAN27_RECOVERY_SCHEDULE.resolve(),
             "frozen recovery schedule path changed")


def check_paused_handoff(
    handoff: object, *, live_handoff: object | None = None,
    interface_atlas: object | None = None,
    enforce_frozen_contract: bool = True,
) -> dict[str, object]:
    """Reconstruct the compact 15/75 handoff and metadata-only DB binding."""

    try:
        databases = _rows(handoff, "databases")
        _require({str(_field(row, "logical_name")) for row in databases}
                 == {"schedule", "presentations", "replay", "analysis", "checker"},
                 "paused handoff database registry changed")
        live = {str(_field(row, "logical_name")): _check_database(row)
                for row in databases}
        recovery = _field(handoff, "recovery_schedule")
        recovery_live = _check_database(recovery)
        by_name = {str(_field(row, "logical_name")): row for row in databases}
        table = lambda db, name: next(  # noqa: E731 - compact local lookup
            item for item in _rows(db, "tables")
            if _field(item, "name") == name
        )
        _require(all(bool(_field(by_name[name], "complete"))
                     for name in ("schedule", "presentations", "replay", "analysis"))
                 and not bool(_field(by_name["checker"], "complete"))
                 and _field(table(by_name["checker"], "checker_rows"), "lifecycle")
                 == "APPENDING",
                 "Plan-27 producer/checker lifecycle boundary changed")
        schedule_ids = dict(_rows(by_name["schedule"], "scientific_ids"))
        recovery_ids = dict(_rows(recovery, "scientific_ids"))
        _require(recovery_ids.get("schedule_id") == schedule_ids.get("schedule_id")
                 and recovery_ids.get("universe_id") == schedule_ids.get("universe_id")
                 and _field(table(recovery, "schedule_candidates"), "row_count")
                 == _field(table(by_name["schedule"], "schedule_candidates"), "row_count"),
                 "recovery schedule is not the same scientific population")
        if enforce_frozen_contract:
            _check_frozen_plan27_contract(handoff, by_name, recovery)
        del live, recovery_live

        _require(str(_field(handoff, "pause_date")) == PLAN27_PAUSE_TIMESTAMP
                 and str(_field(handoff, "partial_commit")) == PLAN27_COMMIT,
                 "Plan-27 pause date or partial commit changed")
        _require(str(_field(handoff, "strict_depth_three_status"))
                 == "inherited_provisional_not_independently_checked"
                 and str(_field(handoff, "checker_boundary"))
                 == "producer_complete_checker_incomplete_zero_completed_rows",
                 "paused Plan-27 evidence was promoted beyond its authority")
        _require(not _rows(handoff, "active_plan27_processes"),
                 "a Plan-27 process is still active")
        compact_ids = tuple(_rows(handoff, "compact_source_ids"))
        _require(tuple(sorted(compact_ids)) == compact_ids
                 and {name for name, _identifier in compact_ids}
                 == {"plan27_handoff", "demand_interfaces"}
                 and all(_valid_id(identifier) for _name, identifier in compact_ids),
                 "compact source identities changed")
        services = _rows(handoff, "service_ids")
        _require(services == tuple(sorted(set(services)))
                 and services and all(_valid_id(value) for value in services)
                 and _field(handoff, "service_universe_id") == _stable(services),
                 "service universe is noncanonical")
        demands = _rows(handoff, "demands")
        selectors = _rows(handoff, "selectors")
        _require(len(demands) == 15 and len(selectors) == EXPECTED_SELECTOR_COUNT,
                 "paused handoff is not the exact 15-demand/75-selector cut")
        demand_payloads = {
            str(_field(row, "demand_id")): _check_frozen_demand(row)
            for row in demands
        }
        _require(len(demand_payloads) == 15,
                 "paused handoff repeats a demand identity")
        selectors_by_demand: dict[str, list[object]] = {
            identifier: [] for identifier in demand_payloads
        }
        seen_lifts: set[str] = set()
        for selector in selectors:
            demand_id = str(_field(selector, "demand_id"))
            _require(demand_id in selectors_by_demand,
                     "selector names an absent demand")
            lift_id = str(_field(selector, "lift_id"))
            _require(_valid_id(lift_id) and lift_id not in seen_lifts,
                     "selector repeats a lift identity")
            seen_lifts.add(lift_id)
            selectors_by_demand[demand_id].append(selector)
        for demand_id, fibre in selectors_by_demand.items():
            _require(len(fibre) == 5,
                     "one demand does not have exactly five selector strata")
            seen: set[int] = set()
            identity_count = 0
            for selector in fibre:
                members = _check_selector(selector, handoff)
                _require(not seen & members,
                         "selector service memberships overlap")
                seen.update(members)
                identity_count += str(_field(selector, "scope")) == "identity"
                payload = demand_payloads[demand_id]
                _require(str(_field(selector, "relation_id"))
                         == str(payload["relation_id"]),
                         "selector relation disagrees with its demand")
            _require(identity_count == 1 and seen == set(range(len(services))),
                     "selector fibre omits identity or service membership")

        populations = dict(_rows(handoff, "populations"))
        authorities = dict(_rows(handoff, "authority_counts"))
        failures = dict(_rows(handoff, "replay_failure_counts"))
        analysis = dict(_rows(handoff, "analysis_counts"))
        _require(populations.get("D") == 15
                 and sum(authorities.values()) == populations.get("Q")
                 and sum(failures.values()) + populations.get("S", 0)
                 == populations.get("Q")
                 and populations.get("Z", 0) <= populations.get("K", 0)
                 <= populations.get("M", 0) <= populations.get("S", 0),
                 "paused population summaries are arithmetically inconsistent")
        _require(populations.get("Q") == _field(
            table(by_name["presentations"], "composition_presentations"),
            "row_count",
        ) and populations.get("L") == _field(
            table(by_name["analysis"], "ambiguities"), "row_count",
        ) and analysis.get("residuals") == _field(
            table(by_name["analysis"], "residuals"), "row_count",
        ) and analysis.get("frontier") == _field(
            table(by_name["analysis"], "frontier"), "row_count",
        ) and analysis.get("semantic_residual_keys") == _field(
            table(by_name["analysis"], "residual_keys"), "row_count",
        ), "paused summary counts disagree with lifecycle metadata")
        _require(_field(handoff, "handoff_id") == _stable(_handoff_payload(handoff)),
                 "paused handoff identity does not bind its inner data")
        _require((live_handoff is None) == (interface_atlas is None),
                 "paused handoff source binding requires both compact objects")
        if live_handoff is not None:
            _check_compact_handoff_sources(
                handoff, live_handoff, interface_atlas,
            )
        return {
            "handoff_id": str(_field(handoff, "handoff_id")),
            "database_count": len(databases), "demand_count": len(demands),
            "selector_count": len(selectors), "metadata_only": True,
            "plan27_checker_complete": False,
        }
    except Plan28CheckError:
        raise
    except Exception as error:
        raise Plan28CheckError(
            f"paused handoff reconstruction failed: {error}"
        ) from error


# ---------------------------------------------------------------------------
# Exact rational-function boundary families and causal decoders


Poly = dict[tuple[int, ...], Fraction]
RF = tuple[Poly, Poly]


def _poly(row: object, variable_count: int | None = None) -> Poly:
    count = int(_field(row, "variable_count", -1))
    _require(0 <= count <= 16 and (variable_count is None or count == variable_count),
             "polynomial changed its declared variable ring")
    raw = tuple(_field(row, "terms", ()))
    result: Poly = {}
    previous: tuple[int, ...] | None = None
    for exponent_raw, coefficient_raw in raw:
        exponent = tuple(exponent_raw)
        coefficient = Fraction(coefficient_raw)
        _require(len(exponent) == count
                 and all(type(value) is int and value >= 0 for value in exponent)
                 and sum(exponent) <= 16 and coefficient
                 and exponent not in result
                 and (previous is None or previous < exponent),
                 "polynomial support is noncanonical")
        result[exponent] = coefficient
        previous = exponent
    _require(len(result) <= 4096, "polynomial exceeds its declared support cap")
    return result


def _padd(left: Poly, right: Poly) -> Poly:
    result = dict(left)
    for exponent, value in right.items():
        result[exponent] = result.get(exponent, Fraction(0)) + value
        if not result[exponent]:
            del result[exponent]
    return result


def _pscale(value: Poly, coefficient: Fraction) -> Poly:
    return {exponent: coefficient * old for exponent, old in value.items()
            if coefficient * old}


def _pmul(left: Poly, right: Poly) -> Poly:
    result: Poly = {}
    for first, a in left.items():
        for second, b in right.items():
            exponent = tuple(x + y for x, y in zip(first, second))
            result[exponent] = result.get(exponent, Fraction(0)) + a * b
    return {exponent: value for exponent, value in result.items() if value}


def _rf(row: object, variable_count: int | None = None) -> RF:
    numerator = _poly(_field(row, "numerator"), variable_count)
    denominator = _poly(_field(row, "denominator"), variable_count)
    _require(bool(denominator), "rational function has a zero denominator")
    return numerator, denominator


def _rf_add(left: RF, right: RF) -> RF:
    return (
        _padd(_pmul(left[0], right[1]), _pmul(right[0], left[1])),
        _pmul(left[1], right[1]),
    )


def _rf_mul(left: RF, right: RF) -> RF:
    return _pmul(left[0], right[0]), _pmul(left[1], right[1])


def _rf_scale(value: RF, coefficient: Fraction) -> RF:
    return _pscale(value[0], coefficient), value[1]


def _rf_equal(left: RF, right: RF) -> bool:
    return _pmul(left[0], right[1]) == _pmul(right[0], left[1])


def _constant_rf(variable_count: int, value: int | Fraction) -> RF:
    exponent = (0,) * variable_count
    coefficient = Fraction(value)
    return (
        {} if not coefficient else {exponent: coefficient},
        {exponent: Fraction(1)},
    )


def _variable_rf(variable_count: int, ordinal: int) -> RF:
    exponent = [0] * variable_count
    exponent[ordinal] = 1
    return {tuple(exponent): Fraction(1)}, {(0,) * variable_count: Fraction(1)}


def _peval(value: Poly, point: Sequence[Fraction]) -> Fraction:
    return sum((coefficient * prod(
        (point[index] ** power for index, power in enumerate(exponent)),
        start=Fraction(1),
    ) for exponent, coefficient in value.items()), start=Fraction(0))


def _rfeval(value: RF, point: Sequence[Fraction]) -> Fraction:
    denominator = _peval(value[1], point)
    _require(bool(denominator), "decoder test point meets a rational pole")
    return _peval(value[0], point) / denominator


def _dependencies(value: RF) -> set[int]:
    return {
        index for polynomial in value for exponent in polynomial
        for index, power in enumerate(exponent) if power
    }


def _poly_data(row: object) -> dict[str, object]:
    value = _poly(row)
    return {
        "variable_count": int(_field(row, "variable_count")),
        "terms": [[list(exponent), [coefficient.numerator, coefficient.denominator]]
                  for exponent, coefficient in sorted(value.items())],
    }


def _rf_data(row: object) -> dict[str, object]:
    _rf(row)
    return {
        "numerator": _poly_data(_field(row, "numerator")),
        "denominator": _poly_data(_field(row, "denominator")),
    }


def _symbolic_term_data(row: object) -> dict[str, object]:
    factors = _rows(row, "factors")
    masks = tuple(sum(1 << index for index, value in enumerate(factor)
                      if bool(_rf(value)[0])) for factor in factors)
    return {
        "slot_id": str(_field(row, "slot_id")),
        "dictionary_column": _field(row, "dictionary_column"),
        "generic_support_profile": "".join(str(mask.bit_count()) for mask in masks),
        "factors": [[_rf_data(value) for value in factor] for factor in factors],
    }


def _gauge_data(row: object) -> dict[str, object]:
    return {
        "parameter_names": list(_rows(row, "parameter_names")),
        "normalized_factor_entries": [[
            slot, factor, entry,
            [Fraction(value).numerator, Fraction(value).denominator],
        ] for slot, factor, entry, value in _rows(
            row, "normalized_factor_entries",
        )],
        "nonzero_conditions": [_poly_data(value) for value in _rows(
            row, "nonzero_conditions",
        )],
        "localization_divisors": [_poly_data(value) for value in _rows(
            row, "localization_divisors",
        )],
        "claim": str(_field(row, "claim")),
    }


def _family_payload(row: object) -> dict[str, object]:
    return {
        "schema": "plan28_port_family_v1",
        "family_id": str(_field(row, "family_id")),
        "family_kind": str(_field(row, "family_kind")),
        "parameter_names": list(_rows(row, "parameter_names")),
        "terms": [_symbolic_term_data(term) for term in _rows(row, "terms")],
        "oriented_slots": [list(value) for value in _rows(row, "oriented_slots")],
        "gauge_slice": _gauge_data(_field(row, "gauge_slice")),
        "matrix_format_word": _field(row, "matrix_format_word"),
        "support_profile": _field(row, "support_profile"),
        "expected_entries": [[int(cell), _rf_data(value)] for cell, value in _rows(
            row, "expected_entries",
        )],
        "observational_byproducts": list(_rows(row, "observational_byproducts")),
        "physical_cooutput_slots": list(_rows(row, "physical_cooutput_slots")),
    }


@dataclass(frozen=True, slots=True)
class _FamilyCheck:
    family_id: str
    parameter_count: int
    tagged: Mapping[tuple[str, int], RF]
    aggregate: Mapping[int, RF]
    requires_localization: bool
    family_sha256: str


def _check_family(row: object, dictionary: Sequence[object]) -> _FamilyCheck:
    family_id = str(_field(row, "family_id", ""))
    kind = str(_field(row, "family_kind", ""))
    names = _rows(row, "parameter_names")
    terms = _rows(row, "terms")
    oriented = _rows(row, "oriented_slots")
    gauge = _field(row, "gauge_slice")
    _require(bool(family_id) and bool(kind) and terms
             and names == _rows(gauge, "parameter_names")
             and len(names) == len(set(names))
             and all(type(name) is str and name for name in names),
             "port family lost its ring, kind, or slots")
    count = len(names)
    slots = tuple(str(_field(term, "slot_id", "")) for term in terms)
    _require(slots == tuple(dict.fromkeys(slots))
             and tuple(str(slot) for slot, _sign in oriented) == slots
             and all(sign in (-1, 1) for _slot, sign in oriented),
             "port family has repeated or unoriented slots")
    tagged: dict[tuple[str, int], RF] = {}
    factor_denominators: set[tuple[tuple[tuple[int, ...], Fraction], ...]] = set()

    def associate_key(polynomial: Poly) -> tuple[
        tuple[tuple[int, ...], Fraction], ...
    ]:
        ordered = tuple(sorted(polynomial.items()))
        _require(bool(ordered), "localization polynomial is zero")
        scale = ordered[0][1]
        return tuple((exponent, coefficient / scale)
                     for exponent, coefficient in ordered)

    for term in terms:
        slot = str(_field(term, "slot_id"))
        factors = _rows(term, "factors")
        _require(len(factors) == 3 and all(len(tuple(factor)) == 9
                                           for factor in factors),
                 "symbolic rank-one term is not 9x9x9")
        parsed = tuple(tuple(_rf(value, count) for value in factor)
                       for factor in factors)
        for factor in parsed:
            for numerator, denominator in factor:
                if numerator and any(any(exponent) for exponent in denominator):
                    factor_denominators.add(associate_key(denominator))
        masks = tuple(sum(1 << index for index, value in enumerate(factor)
                          if bool(value[0])) for factor in parsed)
        column = _field(term, "dictionary_column")
        if column is not None:
            _require(type(column) is int and 0 <= column < len(dictionary)
                     and tuple(_field(dictionary[column], "factor_support_masks"))
                     == masks,
                     "symbolic slot dictionary column changed")
        for first, second, third in product(range(9), repeat=3):
            value = _rf_mul(_rf_mul(parsed[0][first], parsed[1][second]),
                            parsed[2][third])
            if value[0]:
                address = (slot, (first * 9 + second) * 9 + third)
                _require(address not in tagged, "tagged port occurrence repeated")
                tagged[address] = value
    signs = {str(slot): int(sign) for slot, sign in oriented}
    aggregate: dict[int, RF] = {}
    for (slot, cell), value in tagged.items():
        aggregate[cell] = _rf_add(
            aggregate.get(cell, _constant_rf(count, 0)),
            _rf_scale(value, Fraction(signs[slot])),
        )
    aggregate = {cell: value for cell, value in aggregate.items() if value[0]}
    expected_rows = _rows(row, "expected_entries")
    cells = tuple(int(cell) for cell, _value in expected_rows)
    _require(cells == tuple(sorted(set(cells)))
             and all(0 <= cell < 729 for cell in cells),
             "port family expected boundary is noncanonical")
    expected = {int(cell): _rf(value, count) for cell, value in expected_rows}
    _require(set(aggregate) == set(expected)
             and all(_rf_equal(aggregate[cell], expected[cell])
                     for cell in aggregate),
             "port family inner factors do not sum to its exact boundary")

    conditions = tuple(_poly(value, count) for value in _rows(
        gauge, "nonzero_conditions",
    ))
    divisors = tuple(_poly(value, count) for value in _rows(
        gauge, "localization_divisors",
    ))
    _require(all(value for value in conditions + divisors)
             and all(divisor in conditions for divisor in divisors)
             and all(any(any(exponent) for exponent in divisor)
                     for divisor in divisors)
             and bool(str(_field(gauge, "claim", ""))),
             "gauge localization declaration is malformed")
    declared_divisors = {associate_key(value) for value in divisors}
    _require(
        declared_divisors == factor_denominators,
        "gauge localization divisors do not equal the nonconstant factor denominators",
    )
    by_slot = {str(_field(term, "slot_id")): term for term in terms}
    for slot, factor, entry, expected_value in _rows(
        gauge, "normalized_factor_entries",
    ):
        _require(str(slot) in by_slot and type(factor) is int
                 and type(entry) is int and 0 <= factor < 3 and 0 <= entry < 9,
                 "gauge normalization names an absent factor entry")
        actual = _rf(_rows(by_slot[str(slot)], "factors")[factor][entry], count)
        _require(_rf_equal(actual, _constant_rf(count, Fraction(expected_value))),
                 "gauge normalized entry is not its declared constant")
    observations = _rows(row, "observational_byproducts")
    cooutputs = _rows(row, "physical_cooutput_slots")
    _require(set(cooutputs) <= set(slots) and not set(observations) & set(cooutputs),
             "observations were conflated with physical cooutputs")
    matrix_word = _field(row, "matrix_format_word")
    profile = _field(row, "support_profile")
    _require(not (matrix_word is not None and profile is not None
                  and matrix_word == profile),
             "format word was conflated with a term support profile")
    digest = _stable(_family_payload(row))
    claimed = _field(row, "family_sha256", digest)
    _require(claimed == digest, "port family identity does not bind inner data")
    return _FamilyCheck(family_id, count, tagged, aggregate,
                        bool(divisors), digest)


def _determinant(matrix: Sequence[Sequence[Fraction]]) -> Fraction:
    size = len(matrix)
    _require(size and all(len(row) == size for row in matrix),
             "decoder pivot is not square")
    total = Fraction(0)
    for order in permutations(range(size)):
        inversions = sum(order[left] > order[right]
                         for left in range(size)
                         for right in range(left + 1, size))
        value = Fraction(-1 if inversions & 1 else 1)
        for index in range(size):
            value *= matrix[index][order[index]]
        total += value
    return total


def _solve(matrix: Sequence[Sequence[Fraction]], rhs: Sequence[Fraction]) -> tuple[Fraction, ...]:
    size = len(matrix)
    work = [list(map(Fraction, row)) + [Fraction(value)]
            for row, value in zip(matrix, rhs)]
    _require(size == len(rhs) and bool(_determinant(matrix)),
             "decoder pivot is singular")
    for column in range(size):
        pivot = next((row for row in range(column, size)
                      if work[row][column]), None)
        _require(pivot is not None, "decoder elimination lost a pivot")
        work[column], work[pivot] = work[pivot], work[column]
        scale = work[column][column]
        work[column] = [value / scale for value in work[column]]
        for row in range(size):
            if row == column or not work[row][column]:
                continue
            scale = work[row][column]
            work[row] = [left - scale * right
                         for left, right in zip(work[row], work[column])]
    return tuple(work[index][-1] for index in range(size))


def _decoder_payload(row: object) -> dict[str, object]:
    blocks = []
    for block in _rows(row, "blocks"):
        blocks.append({
            "parameter_indices": list(_rows(block, "parameter_indices")),
            "visible_rows": [[[
                {"slot_id": str(_field(address, "slot_id")),
                 "cell": int(_field(address, "cell"))},
                [Fraction(coefficient).numerator, Fraction(coefficient).denominator],
            ] for address, coefficient in visible] for visible in _rows(
                block, "visible_rows",
            )],
            "matrix": [[
                [Fraction(value).numerator, Fraction(value).denominator]
                for value in matrix_row
            ] for matrix_row in _rows(block, "matrix")],
            "corrections": [_rf_data(value) for value in _rows(
                block, "corrections",
            )],
            "already_decoded": list(_rows(block, "already_decoded")),
            "strength": str(_field(block, "strength")),
            "scalar_refinable": bool(_field(block, "scalar_refinable", False)),
        })
    interface_width = max((len(_rows(block, "parameter_indices"))
                           for block in _rows(row, "blocks")), default=0)
    priorities = {
        "unimodular": 0, "constant-unit": 1, "localized": 2,
        "fixed-point": 3, "diagnostic": 4,
    }
    strength = max((str(_field(block, "strength"))
                    for block in _rows(row, "blocks")),
                   key=priorities.__getitem__, default="fixed-point")
    return {
        "schema": "plan28_causal_decoder_v1",
        "family_id": str(_field(row, "family_id")),
        "blocks": blocks,
        "minimum_width": int(_field(row, "minimum_width")),
        "interface_width": interface_width,
        "decoder_strength": strength,
    }


def _test_point(conditions: Sequence[Poly], count: int) -> tuple[Fraction, ...]:
    candidates = [
        tuple(Fraction(1) for _ in range(count)),
        tuple(Fraction(index + 1) for index in range(count)),
        tuple(Fraction(index + 2) for index in range(count)),
        tuple(Fraction((-1 if index & 1 else 1) * (index + 1))
              for index in range(count)),
    ]
    candidates.extend(tuple(Fraction(((index + shift) % 7) + 1)
                            for index in range(count)) for shift in range(1, 17))
    for point in candidates:
        if all(_peval(value, point) for value in conditions):
            return point
    raise Plan28CheckError("no bounded exact point realizes the declared gauge stratum")


@dataclass(frozen=True, slots=True)
class _DecoderCheck:
    family_id: str
    strength: str
    interface_width: int
    minimum_width: int
    decoder_sha256: str


def _check_decoder(row: object, family: object, checked: _FamilyCheck) -> _DecoderCheck:
    _require(str(_field(row, "family_id")) == checked.family_id,
             "decoder names the wrong family")
    blocks = _rows(row, "blocks")
    covered = tuple(index for block in blocks
                    for index in _rows(block, "parameter_indices"))
    _require(covered == tuple(range(checked.parameter_count)),
             "decoder does not cover every parameter exactly once")
    decoded: set[int] = set()
    parsed_blocks = []
    for block in blocks:
        parameters = tuple(int(value) for value in _rows(
            block, "parameter_indices",
        ))
        visible_rows = _rows(block, "visible_rows")
        matrix = tuple(tuple(Fraction(value) for value in matrix_row)
                       for matrix_row in _rows(block, "matrix"))
        corrections = tuple(_rf(value, checked.parameter_count)
                            for value in _rows(block, "corrections"))
        already = tuple(int(value) for value in _rows(block, "already_decoded"))
        strength = str(_field(block, "strength"))
        _require(1 <= len(parameters) <= MAX_PIVOT_WIDTH
                 and len(visible_rows) == len(matrix) == len(corrections)
                 == len(parameters)
                 and all(len(matrix_row) == len(parameters) for matrix_row in matrix)
                 and set(already) <= decoded,
                 "decoder block has a malformed causal interface")
        determinant = _determinant(matrix)
        _require(bool(determinant), "decoder pivot block is singular")
        if strength == "unimodular":
            _require(abs(determinant) == 1,
                     "unimodular decoder has a nonunit determinant")
        if strength == "localized":
            _require(checked.requires_localization,
                     "localized decoder has no declared exceptional divisor")
        _require(strength in {
            "unimodular", "constant-unit", "localized", "fixed-point",
            "diagnostic",
        }, "decoder block has an unknown strength")
        for ordinal, visible in enumerate(visible_rows):
            actual = _constant_rf(checked.parameter_count, 0)
            _require(bool(visible), "decoder has an empty visible row")
            for address, coefficient in visible:
                key = (str(_field(address, "slot_id")), int(_field(address, "cell")))
                _require(key in checked.tagged,
                         "decoder references a nonexistent tagged occurrence")
                actual = _rf_add(actual, _rf_scale(
                    checked.tagged[key], Fraction(coefficient),
                ))
            expected = corrections[ordinal]
            for coefficient, parameter in zip(matrix[ordinal], parameters):
                expected = _rf_add(expected, _rf_scale(
                    _variable_rf(checked.parameter_count, parameter), coefficient,
                ))
            _require(_rf_equal(actual, expected),
                     "decoder triangular identity fails coefficientwise")
            _require(_dependencies(corrections[ordinal]) <= set(already),
                     "decoder correction depends on an unresolved parameter")
        parsed_blocks.append((parameters, visible_rows, matrix, corrections))
        decoded.update(parameters)
    minimum = int(_field(row, "minimum_width"))
    width = max((len(value[0]) for value in parsed_blocks), default=0)
    declared_min = min((1 if bool(_field(block, "scalar_refinable", False))
                        else len(_rows(block, "parameter_indices"))
                        for block in blocks), default=0)
    _require(0 <= minimum <= MAX_PIVOT_WIDTH and minimum == declared_min,
             "decoder minimum width is not justified by its blocks")
    _require(not checked.requires_localization
             or _decoder_payload(row)["decoder_strength"] == "localized",
             "localized family was mislabeled as global")

    conditions = tuple(_poly(value, checked.parameter_count) for value in _rows(
        _field(family, "gauge_slice"), "nonzero_conditions",
    ))
    point = _test_point(conditions, checked.parameter_count)
    observation = {key: _rfeval(value, point)
                   for key, value in checked.tagged.items()}
    recovered: list[Fraction | None] = [None] * checked.parameter_count
    for parameters, visible_rows, matrix, corrections in parsed_blocks:
        visible_values = tuple(sum((
            Fraction(coefficient) * observation[(
                str(_field(address, "slot_id")), int(_field(address, "cell")),
            )] for address, coefficient in visible
        ), start=Fraction(0)) for visible in visible_rows)
        partial = tuple(Fraction(0) if value is None else value
                        for value in recovered)
        rhs = tuple(value - _rfeval(correction, partial)
                    for value, correction in zip(visible_values, corrections))
        solved = _solve(matrix, rhs)
        for parameter, value in zip(parameters, solved):
            _require(recovered[parameter] is None,
                     "decoder assigns one parameter twice")
            recovered[parameter] = value
    _require(tuple(recovered) == point,
             "decoder does not recover a bounded exact gauge point")
    payload = _decoder_payload(row)
    digest = _stable(payload)
    claimed = _field(row, "decoder_sha256", digest)
    _require(claimed == digest, "decoder identity does not bind its inner data")
    return _DecoderCheck(checked.family_id, str(payload["decoder_strength"]),
                         width, minimum, digest)


def _bridge_node_payload(row: object) -> dict[str, object]:
    return {
        "schema": "plan28_bridge_node_v2",
        "operation_id": str(_field(row, "operation_id")),
        "role": str(_field(row, "role")),
        "required_counter": [list(value) for value in _counter_data(
            _check_term(term) for term in _rows(row, "required_terms")
        )],
        "produced_counter": [list(value) for value in _counter_data(
            _check_term(term) for term in _rows(row, "produced_terms")
        )],
        "resource_ids": list(_rows(row, "resource_ids")),
        "provenance_ids": list(_rows(row, "provenance_ids")),
        "represented_service_ids": list(_rows(row, "represented_service_ids")),
        "observational_byproducts": list(_rows(row, "observational_byproducts")),
        "physical_cooutput_counter": [list(value) for value in _counter_data(
            _check_term(term) for term in _rows(row, "physical_cooutput_terms")
        )],
        "joint_realization_id": _field(row, "joint_realization_id"),
        "interface_width": int(_field(row, "interface_width", 0)),
        "execution_ordinal": int(_field(row, "execution_ordinal", 0)),
        "family_id": _field(row, "family_id"),
        "decoder_id": _field(row, "decoder_id"),
        "source_parameters": [list(value) for value in _rows(
            row, "source_parameters",
        )],
        "target_parameters": [list(value) for value in _rows(
            row, "target_parameters",
        )],
    }


def _canonical_parameter_point(
    row: object, name: str, count: int,
) -> tuple[Fraction, ...]:
    raw = _rows(row, name)
    values = []
    for pair in raw:
        _require(isinstance(pair, Sequence) and len(pair) == 2,
                 f"{name} contains a non-rational pair")
        numerator, denominator = pair
        _require(type(numerator) is int and type(denominator) is int
                 and denominator > 0,
                 f"{name} contains a malformed rational")
        value = Fraction(numerator, denominator)
        _require((value.numerator, value.denominator)
                 == (numerator, denominator),
                 f"{name} is not reduced canonically")
        values.append(value)
    _require(len(values) == count,
             f"{name} has the wrong family parameter dimension")
    return tuple(values)


def _specialized_family_side(
    family: object, point: Sequence[Fraction], dictionary: Sequence[object],
) -> Counter[tuple[int, tuple[tuple[int, ...], ...]]]:
    terms = _rows(family, "terms")
    signs = dict((str(slot), int(sign)) for slot, sign in _rows(
        family, "oriented_slots",
    ))
    by_support = {
        tuple(_field(record, "factor_support_masks")): int(_field(
            record, "index",
        )) for record in dictionary
    }
    result: Counter[tuple[int, tuple[tuple[int, ...], ...]]] = Counter()
    for term in terms:
        factors = []
        for factor in _rows(term, "factors"):
            values = tuple(_rfeval(_rf(value, len(point)), point)
                           for value in factor)
            _require(all(value.denominator == 1 for value in values),
                     "causal-node specialization is not an integral literal term")
            factors.append(tuple(int(value) for value in values))
        _require(len(factors) == 3 and all(any(factor) for factor in factors),
                 "causal-node specialization has a zero rank-one factor")
        sign = signs[str(_field(term, "slot_id"))]
        factors[0] = tuple(sign * value for value in factors[0])
        factor_tuple = tuple(factors)
        masks = tuple(sum(1 << index for index, value in enumerate(factor)
                          if value) for factor in factor_tuple)
        _require(masks in by_support,
                 "causal-node specialization left the cap-two dictionary")
        result[(by_support[masks], factor_tuple)] += 1
    return result


def _literal_side_keys(values: Sequence[object]) -> Counter[
    tuple[int, tuple[tuple[int, ...], ...]]
]:
    result: Counter[tuple[int, tuple[tuple[int, ...], ...]]] = Counter()
    for term in values:
        _check_term(term)
        result[(int(_field(term, "column")), tuple(tuple(factor) for factor in
                                                   _field(term, "factors")))] += 1
    return result


def _decode_specialized_observation(
    family: object, checked: _FamilyCheck, decoder: object,
    point: Sequence[Fraction],
) -> tuple[Fraction, ...]:
    observation = {key: _rfeval(value, point)
                   for key, value in checked.tagged.items()}
    recovered: list[Fraction | None] = [None] * checked.parameter_count
    for block in _rows(decoder, "blocks"):
        parameters = tuple(int(value) for value in _rows(
            block, "parameter_indices",
        ))
        visible_values = []
        for visible in _rows(block, "visible_rows"):
            value = Fraction(0)
            for address, coefficient in visible:
                key = (str(_field(address, "slot_id")),
                       int(_field(address, "cell")))
                _require(key in observation,
                         "specialized decoder references an absent observation")
                value += Fraction(coefficient) * observation[key]
            visible_values.append(value)
        partial = tuple(Fraction(0) if value is None else value
                        for value in recovered)
        corrections = tuple(_rf(value, checked.parameter_count)
                            for value in _rows(block, "corrections"))
        rhs = tuple(value - _rfeval(correction, partial)
                    for value, correction in zip(visible_values, corrections))
        matrix = tuple(tuple(Fraction(value) for value in matrix_row)
                       for matrix_row in _rows(block, "matrix"))
        solved = _solve(matrix, rhs)
        for parameter, value in zip(parameters, solved):
            _require(recovered[parameter] is None,
                     "specialized decoder assigned one parameter twice")
            recovered[parameter] = value
    _require(all(value is not None for value in recovered),
             "specialized decoder left an unresolved parameter")
    return tuple(value for value in recovered if value is not None)


def _check_bridge_node(
    row: object, *,
    family_bindings: Mapping[str, tuple[object, _FamilyCheck]] | None = None,
    decoder_bindings: Mapping[str, tuple[object, _DecoderCheck]] | None = None,
    dictionary: Sequence[object] | None = None,
) -> None:
    required = _rows(row, "required_terms")
    produced = _rows(row, "produced_terms")
    _require(required and produced and _sum_terms(required) == _sum_terms(produced),
             "bridge node is not an exact literal equality")
    role = str(_field(row, "role"))
    _require(role in _BRIDGE_NODE_ROLES,
             "bridge node has an undeclared role")
    for name in ("resource_ids", "provenance_ids", "represented_service_ids",
                 "observational_byproducts"):
        values = _rows(row, name)
        _require(values == tuple(sorted(set(values))),
                 f"bridge node {name} is noncanonical")
    cooutputs = _term_counter(_rows(row, "physical_cooutput_terms"))
    _require(not (cooutputs - _term_counter(produced)),
             "bridge physical cooutput is not literally produced")
    joint = _field(row, "joint_realization_id")
    family_id = _field(row, "family_id")
    decoder_id = _field(row, "decoder_id")
    source_parameters = _rows(row, "source_parameters")
    target_parameters = _rows(row, "target_parameters")
    _require((role != "decoded_family" or _valid_id(joint))
             and (joint is None or _valid_id(joint))
             and 0 <= int(_field(row, "interface_width", 0)) <= MAX_PIVOT_WIDTH,
             "decoded bridge node lost its joint realization or width")
    if role == "decoded_family":
        _require(family_bindings is not None and decoder_bindings is not None
                 and dictionary is not None
                 and type(family_id) is str and family_id in family_bindings
                 and _valid_id(decoder_id) and decoder_id in decoder_bindings,
                 "decoded bridge node names an absent catalog family or decoder")
        family, family_check = family_bindings[family_id]
        decoder, decoder_check = decoder_bindings[str(decoder_id)]
        _require(decoder_check.family_id == family_id
                 and str(_field(decoder, "family_id")) == family_id
                 and str(joint) == str(_field(family, "family_sha256"))
                 and int(_field(row, "interface_width", 0))
                 == decoder_check.interface_width,
                 "decoded bridge node changed its family realization or width")
        source_point = _canonical_parameter_point(
            row, "source_parameters", family_check.parameter_count,
        )
        target_point = _canonical_parameter_point(
            row, "target_parameters", family_check.parameter_count,
        )
        source_side = _specialized_family_side(
            family, source_point, dictionary,
        )
        target_side = _specialized_family_side(
            family, target_point, dictionary,
        )
        common = source_side & target_side
        source_side.subtract(common)
        target_side.subtract(common)
        _require(+source_side == _literal_side_keys(required)
                 and +target_side == _literal_side_keys(produced),
                 "decoded bridge node sides differ from its bound specializations")
        _require(_decode_specialized_observation(
            family, family_check, decoder, target_point,
        ) == target_point,
                 "decoded bridge node target observation does not decode")
        if str(_field(family, "family_kind")) == "rectangular_shear":
            suffix = family_id.removeprefix("rectangular-shear-")
            _require(len(suffix) == 3 and set(suffix) <= {"0", "1"},
                     "rectangular node has no exact sector address")
            expected_operation = _stable({
                "schema": "plan28_rectangular_specialization_transition_v2",
                "sector": [int(value) for value in suffix],
                "source_parameters": [list(value) for value in _rows(
                    row, "source_parameters",
                )],
                "target_parameters": [list(value) for value in _rows(
                    row, "target_parameters",
                )],
                "required": [_check_term(term) for term in required],
                "produced": [_check_term(term) for term in produced],
                "family_sha256": family_check.family_sha256,
                "decoder_sha256": decoder_check.decoder_sha256,
            })
            _require(str(_field(row, "operation_id")) == expected_operation,
                     "decoded bridge operation does not bind its endpoints")
    else:
        _require(family_id is None and decoder_id is None
                 and not source_parameters and not target_parameters,
                 "fixed bridge node carries unauthorized specialization data")
    if role == "relative_molecule":
        _require(_valid_id(joint),
                 "relative molecule has no exact joint realization")
    _require(_valid_id(_field(row, "operation_id"))
             and _field(row, "node_id") == _stable(_bridge_node_payload(row)),
             "bridge node identity does not bind its inner equality")


def _catalog_payload(row: object) -> dict[str, object]:
    corpus = _field(row, "corpus_teacher", {})
    return {
        "schema": "plan28_port_catalog_v2",
        "family_hashes": [_stable(_family_payload(value))
                          for value in _rows(row, "families")],
        "decoder_hashes": [_stable(_decoder_payload(value))
                           for value in _rows(row, "decoders")],
        "decoded_node_ids": [str(_field(value, "node_id"))
                             for value in _rows(row, "decoded_nodes")],
        "bridge_node_ids": [str(_field(value, "node_id"))
                            for value in _rows(row, "bridge_nodes")],
        "transition_discovery_id": str(_field(
            _field(row, "transition_discovery"), "discovery_id",
        )),
        "term_profile_columns": [list(value) for value in _rows(
            row, "term_profile_columns",
        )],
        "molecule_ids": list(_rows(row, "molecule_ids")),
        "target_relation_family_ids": list(_rows(
            row, "target_relation_family_ids",
        )),
        "corpus_teacher": {
            str(key): value for key, value in dict(corpus).items()
            if key != "family"
        },
        "fixed_service_adapter_available": bool(_field(
            row, "fixed_service_adapter_available", False,
        )),
    }


def _transition_evidence_payload(row: object) -> dict[str, object]:
    return {
        "schema": "plan28_rectangular_transition_evidence_v1",
        "node_id": str(_field(row, "node_id")),
        "sector": list(_rows(row, "sector")),
        "family_id": str(_field(row, "family_id")),
        "family_sha256": str(_field(row, "family_sha256")),
        "decoder_sha256": str(_field(row, "decoder_sha256")),
        "source_parameters": [list(value) for value in _rows(
            row, "source_parameters",
        )],
        "target_parameters": [list(value) for value in _rows(
            row, "target_parameters",
        )],
        "varying_slot_ids": list(_rows(row, "varying_slot_ids")),
        "source_match_ids": list(_rows(row, "source_match_ids")),
        "target_match_ids": list(_rows(row, "target_match_ids")),
        "target_demand_match_ids": list(_rows(
            row, "target_demand_match_ids",
        )),
        "source_exact_support": bool(_field(row, "source_exact_support")),
        "target_exact_support": bool(_field(row, "target_exact_support")),
        "joint_slot_count": int(_field(row, "joint_slot_count")),
    }


def _transition_discovery_payload(row: object) -> dict[str, object]:
    return {
        "schema": "plan28_rectangular_transition_discovery_v1",
        "parameter_chart": list(_rows(row, "parameter_chart")),
        "literal_witness_count": int(_field(row, "literal_witness_count")),
        "literal_witness_ids_sha256": str(_field(
            row, "literal_witness_ids_sha256",
        )),
        "demand_witness_ids": list(_rows(row, "demand_witness_ids")),
        "matched_points": [
            [list(sector), list(points)]
            for sector, points in _rows(row, "matched_points")
        ],
        "node_ids": [str(_field(node, "node_id"))
                     for node in _rows(row, "nodes")],
        "evidence_ids": [str(_field(value, "evidence_id"))
                         for value in _rows(row, "evidence")],
        "unmatched_demand_ids": list(_rows(row, "unmatched_demand_ids")),
    }


def _compact_literal_term_universe(
    live_handoff: object, interface_atlas: object,
) -> tuple[tuple[object, ...], tuple[object, ...]]:
    """Independently collect the finite live/demand witnesses in memory."""

    literal: dict[str, object] = {}
    demands: dict[str, object] = {}

    def retain(values: Sequence[object], *, demand: bool = False) -> None:
        for witness in values:
            identifier = _check_term(witness)
            previous = literal.get(identifier)
            if previous is not None:
                _require(_term_data(previous) == _term_data(witness),
                         "one live witness ID names unequal literal factors")
            literal[identifier] = witness
            if demand:
                demands[identifier] = witness

    retain(_rows(live_handoff, "source_terms"))
    for service in _rows(live_handoff, "services"):
        operation = _field(service, "operation", service)
        retain(_rows(operation, "required_terms"))
        retain(_rows(operation, "produced_terms"))
    for interface in _rows(interface_atlas, "interfaces", "demands"):
        relation = _field(interface, "relation", _field(
            interface, "primary_relation",
        ))
        if relation is None:
            # Compact test/mapping interfaces may inline their equality.
            relation = interface
        retain(_rows(relation, "required_terms"))
        retain(_rows(relation, "produced_terms"))
        retain(_rows(interface, "cooutputs"))
        retain(_rows(interface, "missing_companions"), demand=True)
        for name in ("target_witness", "r2_witness"):
            witness = _field(interface, name)
            if witness is not None:
                retain((witness,))
    return (
        tuple(literal[identifier] for identifier in sorted(literal)),
        tuple(demands[identifier] for identifier in sorted(demands)),
    )


def _specialized_slot_witnesses(
    family: object, point: Sequence[Fraction], dictionary: Sequence[object],
) -> tuple[tuple[str, Mapping[str, object]], ...]:
    """Rebuild physical-slot literal IDs, independently of catalog helpers."""

    by_support = {
        tuple(_field(record, "factor_support_masks")): record
        for record in dictionary
    }
    result = []
    used_columns: set[int] = set()
    for symbolic in _rows(family, "terms"):
        factors = tuple(tuple(
            _rfeval(_rf(value, len(point)), point) for value in factor
        ) for factor in _rows(symbolic, "factors"))
        _require(len(factors) == 3
                 and all(len(factor) == 9 and any(factor) for factor in factors)
                 and all(value.denominator == 1
                         for factor in factors for value in factor),
                 "live transition chart has a nonintegral or zero slot")
        integral = tuple(tuple(int(value) for value in factor)
                         for factor in factors)
        masks = tuple(sum(1 << index for index, value in enumerate(factor)
                          if value) for factor in integral)
        _require(masks in by_support,
                 "live transition chart left the cap-two dictionary")
        record = by_support[masks]
        column = int(_field(record, "index"))
        _require(column not in used_columns,
                 "live transition chart repeats a dictionary support")
        used_columns.add(column)
        entries = tuple(
            ((first * 9 + second) * 9 + third,
             integral[0][first] * integral[1][second] * integral[2][third])
            for first, second, third in product(range(9), repeat=3)
            if integral[0][first] * integral[1][second] * integral[2][third]
        )
        # These two classifications are simple functions of the compiled
        # dictionary and are repeated here rather than delegated to discovery.
        from u3_anchor import spatial_class
        profile = str(_field(record, "profile"))
        payload = {
            "schema": "plan17_literal_term_witness_v1",
            "column": column,
            "entries": [list(value) for value in entries],
            "factors": [list(value) for value in integral],
            "spatial_class": spatial_class(record),
            "profile": profile,
            "flexible": profile in {"111", "112", "121", "211"},
        }
        data = {**payload, "term_sha256": _stable(payload)}
        result.append((str(_field(symbolic, "slot_id")), data))
    return tuple(result)


def _specialized_slot_witness_ids(
    family: object, point: Sequence[Fraction], dictionary: Sequence[object],
) -> tuple[tuple[str, str], ...]:
    return tuple(
        (slot, str(witness["term_sha256"]))
        for slot, witness in _specialized_slot_witnesses(
            family, point, dictionary,
        )
    )


def _check_transition_discovery(
    catalog: object, *,
    family_bindings: Mapping[str, tuple[object, _FamilyCheck]],
    decoder_bindings: Mapping[str, tuple[object, _DecoderCheck]],
    dictionary: Sequence[object],
    literal_witnesses: Sequence[object] | None = None,
    demand_witnesses: Sequence[object] | None = None,
) -> dict[str, object]:
    """Check the finite live-transition index without trusting its IDs."""

    discovery = _field(catalog, "transition_discovery")
    _require(discovery is not None,
             "catalog lost its rectangular transition discovery")
    chart = tuple(int(value) for value in _rows(
        discovery, "parameter_chart",
    ))
    nodes = _rows(discovery, "nodes")
    evidence = _rows(discovery, "evidence")
    catalog_nodes = _rows(catalog, "bridge_nodes")
    decoded_nodes = _rows(catalog, "decoded_nodes")
    node_ids = tuple(str(_field(row, "node_id")) for row in nodes)
    evidence_ids = tuple(str(_field(row, "node_id")) for row in evidence)
    _require(
        chart == (-1, 0, 1)
        and nodes == tuple(sorted(nodes, key=lambda row: str(_field(
            row, "node_id",
        ))))
        and evidence == tuple(sorted(evidence, key=lambda row: str(_field(
            row, "node_id",
        ))))
        and node_ids == evidence_ids
        and node_ids == tuple(str(_field(row, "node_id"))
                              for row in catalog_nodes)
        == tuple(str(_field(row, "node_id")) for row in decoded_nodes),
        "transition discovery, decoded nodes, and grammar nodes diverge",
    )
    demand_ids = tuple(str(value) for value in _rows(
        discovery, "demand_witness_ids",
    ))
    unmatched = tuple(str(value) for value in _rows(
        discovery, "unmatched_demand_ids",
    ))
    matched_points = tuple(
        (tuple(int(value) for value in sector),
         tuple(int(value) for value in points))
        for sector, points in _rows(discovery, "matched_points")
    )
    _require(
        demand_ids == tuple(sorted(set(demand_ids)))
        and all(_valid_id(value) for value in demand_ids)
        and unmatched == tuple(sorted(set(unmatched)))
        and set(unmatched) <= set(demand_ids)
        and matched_points == tuple(sorted(matched_points))
        and all(points == tuple(sorted(set(points)))
                and set(points) <= set(chart)
                and len(sector) == 3
                and all(value in (0, 1) for value in sector)
                and sector != (0, 0, 0)
                and sum(sector) < 3
                for sector, points in matched_points),
        "transition discovery has a noncanonical chart or demand index",
    )
    matched_demand_ids: set[str] = set()
    evidence_by_node = {}

    expected_transitions: dict[
        tuple[str, tuple[tuple[int, int], ...], tuple[tuple[int, int], ...]],
        tuple[tuple[str, ...], tuple[str, ...], tuple[str, ...], tuple[str, ...]],
    ] | None = None
    if literal_witnesses is not None or demand_witnesses is not None:
        _require(literal_witnesses is not None and demand_witnesses is not None,
                 "live transition binding requires both witness universes")
        literal_ids = tuple(sorted({_check_term(value)
                                    for value in literal_witnesses}))
        exact_demand_ids = tuple(sorted({_check_term(value)
                                         for value in demand_witnesses}))
        _require(
            int(_field(discovery, "literal_witness_count")) == len(literal_ids)
            and str(_field(discovery, "literal_witness_ids_sha256"))
            == _stable(literal_ids)
            and demand_ids == exact_demand_ids
            and set(exact_demand_ids) <= set(literal_ids),
            "transition discovery is not bound to the injected live universe",
        )
        live_ids = set(literal_ids) | set(exact_demand_ids)
        demand_set = set(exact_demand_ids)
        expected_points = []
        expected_transitions = {}
        rectangular = tuple(sorted(
            (family_id, family) for family_id, (family, _checked) in
            family_bindings.items()
            if str(_field(family, "family_kind")) == "rectangular_shear"
        ))
        _require(len(rectangular) == 6,
                 "live transition discovery lost a rectangular sector")
        for family_id, family in rectangular:
            suffix = family_id.removeprefix("rectangular-shear-")
            _require(len(suffix) == 3 and set(suffix) <= {"0", "1"},
                     "rectangular family has no canonical sector")
            sector = tuple(int(value) for value in suffix)
            endpoints = {
                value: _specialized_slot_witness_ids(
                    family, (Fraction(value),), dictionary,
                ) for value in chart
            }
            slot_order = tuple(slot for slot, _identifier in next(
                iter(endpoints.values()),
            ))
            _require(all(tuple(slot for slot, _identifier in rows) == slot_order
                         for rows in endpoints.values()),
                     "rectangular chart changed its physical slot order")
            varying = tuple(sorted(
                slot for ordinal, slot in enumerate(slot_order)
                if len({rows[ordinal][1] for rows in endpoints.values()}) > 1
            ))
            point_matches = {
                value: tuple(sorted(
                    identifier for slot, identifier in rows
                    if slot in varying and identifier in live_ids
                )) for value, rows in endpoints.items()
            }
            eligible = tuple(value for value in chart if point_matches[value])
            expected_points.append((sector, eligible))
            for source_value, target_value in permutations(eligible, 2):
                source_counter = Counter(identifier for _slot, identifier
                                         in endpoints[source_value])
                target_counter = Counter(identifier for _slot, identifier
                                         in endpoints[target_value])
                common = source_counter & target_counter
                source_counter.subtract(common)
                target_counter.subtract(common)
                source_ids = tuple(sorted(identifier
                                          for identifier in source_counter.elements()
                                          if identifier in live_ids))
                target_ids = tuple(sorted(identifier
                                          for identifier in target_counter.elements()
                                          if identifier in live_ids))
                if not source_ids or not target_ids:
                    continue
                key = (
                    family_id, ((source_value, 1),), ((target_value, 1),),
                )
                expected_transitions[key] = (
                    varying, source_ids, target_ids,
                    tuple(sorted(set(target_ids) & demand_set)),
                )
        _require(tuple(sorted(expected_points)) == matched_points,
                 "transition matched points differ from the live witness chart")

    def exact_support_contains(
        family: object, point_pairs: Sequence[Sequence[int]],
    ) -> bool:
        point = tuple(Fraction(int(value[0]), int(value[1]))
                      for value in point_pairs)
        gauge = _field(family, "gauge_slice")
        conditions = (
            *_rows(gauge, "nonzero_conditions"),
            *_rows(gauge, "localization_divisors"),
        )
        return all(bool(_peval(_poly(value, len(point)), point))
                   for value in conditions)

    for row in evidence:
        identifier = str(_field(row, "node_id"))
        _require(identifier not in evidence_by_node,
                 "transition discovery repeats evidence for one node")
        evidence_by_node[identifier] = row
        node = next(value for value in nodes
                    if str(_field(value, "node_id")) == identifier)
        family_id = str(_field(row, "family_id"))
        decoder_id = str(_field(row, "decoder_sha256"))
        _require(family_id in family_bindings
                 and decoder_id in decoder_bindings,
                 "transition evidence names an absent family or decoder")
        family, family_check = family_bindings[family_id]
        _decoder, decoder_check = decoder_bindings[decoder_id]
        source = tuple(tuple(value) for value in _rows(
            row, "source_parameters",
        ))
        target = tuple(tuple(value) for value in _rows(
            row, "target_parameters",
        ))
        source_matches = tuple(str(value) for value in _rows(
            row, "source_match_ids",
        ))
        target_matches = tuple(str(value) for value in _rows(
            row, "target_match_ids",
        ))
        demand_matches = tuple(str(value) for value in _rows(
            row, "target_demand_match_ids",
        ))
        _require(
            str(_field(row, "family_sha256"))
            == family_check.family_sha256
            == str(_field(node, "joint_realization_id"))
            and family_id == str(_field(node, "family_id"))
            and decoder_id == decoder_check.decoder_sha256
            == str(_field(node, "decoder_id"))
            and source == tuple(_rows(node, "source_parameters"))
            and target == tuple(_rows(node, "target_parameters"))
            and source != target
            and int(_field(row, "joint_slot_count"))
            == len(_rows(family, "terms")) in (2, 4)
            and bool(_field(row, "source_exact_support"))
            == exact_support_contains(family, source)
            and bool(_field(row, "target_exact_support"))
            == exact_support_contains(family, target),
            "transition evidence changed its exact specialization binding",
        )
        required_ids = {_check_term(value)
                        for value in _rows(node, "required_terms")}
        produced_ids = {_check_term(value)
                        for value in _rows(node, "produced_terms")}
        for values, label in (
            (source_matches, "source"), (target_matches, "target"),
            (demand_matches, "demand"),
        ):
            _require(values == tuple(sorted(set(values))) and bool(values)
                     if label != "demand" else
                     values == tuple(sorted(set(values))),
                     f"transition {label} matches are noncanonical")
        _require(set(source_matches) <= required_ids
                 and set(target_matches) <= produced_ids
                 and set(demand_matches) == set(target_matches) & set(demand_ids),
                 "transition evidence match sets are not literal endpoint hits")
        matched_demand_ids.update(demand_matches)
        sector = tuple(int(value) for value in _rows(row, "sector"))
        _require(family_id == "rectangular-shear-" + "".join(map(str, sector))
                 and tuple(str(value) for value in _rows(
                     row, "varying_slot_ids",
                 )) == tuple(sorted(set(_rows(row, "varying_slot_ids"))))
                 and bool(_rows(row, "varying_slot_ids")),
                 "transition evidence changed its sector or varying slots")
        _require(str(_field(row, "evidence_id"))
                 == _stable(_transition_evidence_payload(row)),
                 "transition evidence identity does not bind its inner row")
        if expected_transitions is not None:
            key = (family_id, source, target)
            _require(key in expected_transitions,
                     "transition evidence is not a live chart transition")
            expected_varying, expected_source, expected_target, expected_demand = (
                expected_transitions[key]
            )
            _require(
                tuple(_rows(row, "varying_slot_ids")) == expected_varying
                and source_matches == expected_source
                and target_matches == expected_target
                and demand_matches == expected_demand,
                "transition evidence match data differs from literal specialization",
            )
    _require(set(unmatched) == set(demand_ids) - matched_demand_ids,
             "transition discovery unmatched demands are not the exact complement")
    if expected_transitions is not None:
        actual_transition_keys = {
            (
                str(_field(row, "family_id")),
                tuple(tuple(value) for value in _rows(row, "source_parameters")),
                tuple(tuple(value) for value in _rows(row, "target_parameters")),
            ) for row in evidence
        }
        _require(actual_transition_keys == set(expected_transitions),
                 "transition discovery omitted or added a live specialization")
    payload = _transition_discovery_payload(discovery)
    digest = _stable(payload)
    _require(str(_field(discovery, "discovery_id")) == digest,
             "transition discovery identity does not bind its inner rows")
    return {
        "discovery_id": digest, "node_count": len(nodes),
        "evidence_count": len(evidence),
    }


def check_port_catalog(
    catalog: object, *, literal_witnesses: Sequence[object] | None = None,
    demand_witnesses: Sequence[object] | None = None,
) -> dict[str, object]:
    """Independently expand every port family and causal decoder."""

    try:
        from u3_compiler import compile_columns
        dictionary = compile_columns()
        families = _rows(catalog, "families")
        decoders = _rows(catalog, "decoders")
        _require(families, "Plan-28 catalog contains no port families")
        checked = [_check_family(row, dictionary) for row in families]
        by_id = {value.family_id: (row, value)
                 for row, value in zip(families, checked)}
        _require(len(by_id) == len(families),
                 "Plan-28 catalog repeats a family identity")
        decoder_checks = []
        decoder_bindings = {}
        seen_decoders = set()
        for decoder in decoders:
            family_id = str(_field(decoder, "family_id"))
            _require(family_id in by_id and family_id not in seen_decoders,
                     "catalog decoder is duplicated or orphaned")
            family, family_check = by_id[family_id]
            decoder_check = _check_decoder(decoder, family, family_check)
            decoder_checks.append(decoder_check)
            decoder_bindings[decoder_check.decoder_sha256] = (
                decoder, decoder_check,
            )
            seen_decoders.add(family_id)
        _require(seen_decoders == {
            value.family_id for value in checked if value.parameter_count
        }, "catalog does not decode every parameterized family exactly once")
        bridge_nodes = _rows(catalog, "bridge_nodes") or _rows(
            catalog, "decoded_nodes",
        )
        for node in bridge_nodes:
            _check_bridge_node(
                node, family_bindings=by_id,
                decoder_bindings=decoder_bindings, dictionary=dictionary,
            )
        for node in _rows(catalog, "decoded_nodes"):
            _require(str(_field(node, "role")) == "decoded_family"
                     and any(str(_field(value, "node_id"))
                             == str(_field(node, "node_id"))
                             for value in bridge_nodes),
                     "catalog decoded node has the wrong role or no grammar entry")
        discovery_check = _check_transition_discovery(
            catalog, family_bindings=by_id,
            decoder_bindings=decoder_bindings, dictionary=dictionary,
            literal_witnesses=literal_witnesses,
            demand_witnesses=demand_witnesses,
        )
        profiles = _rows(catalog, "term_profile_columns")
        _require(profiles == tuple(sorted(profiles))
                 and len({str(profile) for profile, _column in profiles}) == len(profiles)
                 and all(str(_field(dictionary[int(column)], "profile")) == str(profile)
                         for profile, column in profiles),
                 "catalog profile-column registry changed")
        molecule_ids = _rows(catalog, "molecule_ids")
        _require(molecule_ids == tuple(dict.fromkeys(molecule_ids))
                 and all(type(value) is str and value for value in molecule_ids)
                 and set(_rows(catalog, "target_relation_family_ids"))
                 <= set(by_id)
                 and bool(_field(catalog, "fixed_service_adapter_available", False)),
                 "catalog lost its bounded molecule or service adapters")
        payload = _catalog_payload(catalog)
        digest = _stable(payload)
        _require(_field(catalog, "catalog_id", digest) == digest,
                 "catalog identity does not bind its inner rows")
        return {
            "catalog_id": digest, "family_count": len(families),
            "decoder_count": len(decoders),
            "decoded_node_count": len(_rows(catalog, "decoded_nodes")),
            "family_checks": tuple(checked),
            "decoder_checks": tuple(decoder_checks),
            "family_bindings": by_id,
            "decoder_bindings": decoder_bindings,
            "dictionary": dictionary,
            "bridge_nodes": bridge_nodes,
            "transition_discovery": discovery_check,
        }
    except Plan28CheckError:
        raise
    except Exception as error:
        raise Plan28CheckError(f"port catalog reconstruction failed: {error}") from error


# ---------------------------------------------------------------------------
# Closed relative molecules and exact initial demand incidence


def _sparse_entries(
    value: object, label: str, *, nonempty: bool = False,
) -> tuple[tuple[int, int], ...]:
    try:
        rows = tuple((int(cell), int(coefficient))
                     for cell, coefficient in value)  # type: ignore[union-attr]
    except (TypeError, ValueError) as error:
        raise Plan28CheckError(f"{label} is not a sparse tensor") from error
    _require(
        rows == tuple(sorted(rows))
        and len({cell for cell, _coefficient in rows}) == len(rows)
        and all(type(cell) is int and 0 <= cell < 729
                and type(coefficient) is int and coefficient
                for cell, coefficient in rows)
        and (not nonempty or bool(rows)),
        f"{label} is noncanonical",
    )
    return rows


def _sparse_id(entries: Sequence[tuple[int, int]]) -> str:
    return _stable({
        "schema": "plan14_sparse_integral_u3_tensor_v1",
        "entries": [list(value) for value in entries],
    })


def _presentation_term_data(
    row: object, dictionary: Sequence[object],
) -> tuple[dict[str, object], tuple[object, ...]]:
    sign = int(_field(row, "presentation_sign"))
    column = int(_field(row, "column_index"))
    factors = tuple(tuple(int(value) for value in factor)
                    for factor in _rows(row, "factors"))
    unsigned = _sparse_entries(
        _field(row, "unsigned_entries", ()), "presentation term", nonempty=True,
    )
    _require(
        sign in (-1, 1) and 0 <= column < len(dictionary)
        and len(factors) == 3
        and all(len(factor) == 9 and any(factor)
                and all(value in (-1, 0, 1) for value in factor)
                and next(value for value in factor if value) == 1
                for factor in factors),
        "relative presentation term lost its canonical sign factors",
    )
    expanded = tuple(sorted(
        (((first * 9 + second) * 9 + third,
          factors[0][first] * factors[1][second] * factors[2][third])
         for first, second, third in product(range(9), repeat=3)
         if factors[0][first] * factors[1][second] * factors[2][third]),
    ))
    masks = tuple(sum(1 << index for index, coefficient in enumerate(factor)
                      if coefficient) for factor in factors)
    _require(expanded == unsigned
             and masks == tuple(_field(
                 dictionary[column], "factor_support_masks",
             )), "relative presentation term does not expand in its column")
    signed = tuple((cell, sign * coefficient) for cell, coefficient in unsigned)
    data = {
        "presentation_sign": sign,
        "side": "target" if sign == 1 else "source",
        "column_index": column,
        "factors": [list(factor) for factor in factors],
        "unsigned_entries": [list(value) for value in unsigned],
        "exact_sha256": _sparse_id(signed),
    }
    key = (sign, column, factors, unsigned)
    return data, key


def _presentation_applicability(
    term_rows: Sequence[object], dictionary: Sequence[object],
) -> tuple[bool, str]:
    from u3_anchor import spatial_class
    from u3_plan14_blocks import coordinate_block26_control

    fixture = coordinate_block26_control()
    root = {
        int(column): tuple(tuple(int(value) for value in factor)
                           for factor in term.factors)
        for column, term in zip(
            fixture.indices, fixture.decomposition.terms, strict=True,
        )
    }
    source = tuple(row for row in term_rows
                   if int(_field(row, "presentation_sign")) == -1)
    target = tuple(row for row in term_rows
                   if int(_field(row, "presentation_sign")) == 1)
    source_columns = tuple(int(_field(row, "column_index")) for row in source)
    target_columns = tuple(int(_field(row, "column_index")) for row in target)
    if len(set(source_columns)) != len(source_columns):
        return False, "duplicate_source_column"
    if len(set(target_columns)) != len(target_columns):
        return False, "duplicate_target_column"
    for row in source:
        column = int(_field(row, "column_index"))
        factors = tuple(tuple(value) for value in _rows(row, "factors"))
        if column not in root or root[column] != factors:
            return False, "oriented_source_absent_from_coordinate_block"
        if spatial_class(dictionary[column]) == "pure":
            return False, "fixed_anchor_source_forbidden"
    untouched = set(root) - set(source_columns)
    if any(column in untouched for column in target_columns):
        return False, "target_collision_with_untouched_block"
    return True, "applicable"


def _check_presentation_node(
    row: object, dictionary: Sequence[object],
) -> dict[str, object]:
    terms = _rows(row, "terms")
    term_data_and_keys = tuple(
        _presentation_term_data(term, dictionary) for term in terms
    )
    term_data = tuple(value[0] for value in term_data_and_keys)
    keys = tuple(value[1] for value in term_data_and_keys)
    _require(terms and keys == tuple(sorted(keys)),
             "relative presentation terms are not canonical")
    total: Counter[int] = Counter()
    for term in terms:
        sign = int(_field(term, "presentation_sign"))
        total.update({int(cell): sign * int(coefficient)
                      for cell, coefficient in _field(
                          term, "unsigned_entries", (),
                      )})
    boundary = _sparse_entries(
        tuple(sorted((cell, coefficient) for cell, coefficient in total.items()
                     if coefficient)), "relative presentation boundary",
        nonempty=True,
    )
    declared_boundary = _sparse_entries(
        _field(row, "boundary_entries", ()),
        "relative declared presentation boundary", nonempty=True,
    )
    _require(boundary == declared_boundary,
             "relative presentation does not replay its exact boundary")
    origin = str(_field(row, "origin"))
    molecule_id = str(_field(row, "molecule_id"))
    node_id = str(_field(row, "node_id"))
    provenances = _rows(row, "provenances")
    provenance_data = tuple({
        "source_corner_ordinal": int(_field(value, "source_corner_ordinal")),
        "source_corner": [list(pair) for pair in _rows(
            value, "source_corner",
        )],
        "source_atom_index": int(_field(value, "source_atom_index")),
        "matched_atom_term_ordinal": int(_field(
            value, "matched_atom_term_ordinal",
        )),
        "matched_endpoint_role": str(_field(
            value, "matched_endpoint_role",
        )),
        "match_orientation": int(_field(value, "match_orientation")),
        "atom_relation_sha256": str(_field(value, "atom_relation_sha256")),
    } for value in provenances)
    provenance_keys = tuple(_stable(value) for value in provenance_data)
    _require(
        origin in {"primitive", "one_step"} and molecule_id
        and ((origin == "primitive" and not provenances)
             or (origin == "one_step" and bool(provenances)
                 and len(set(provenance_keys)) == len(provenances)))
        and all(
            0 <= int(value["source_corner_ordinal"]) < 7
            and 0 <= int(value["source_atom_index"]) < 3_000
            and 0 <= int(value["matched_atom_term_ordinal"]) < 3
            and value["matched_endpoint_role"] in {
                "seed_target", "goal_source_0", "goal_source_1",
            }
            and value["match_orientation"] in (-1, 1)
            and _valid_id(value["atom_relation_sha256"])
            for value in provenance_data
        ), "relative presentation provenance is malformed",
    )
    presentation_payload = {
        "schema": "plan14_exact_open_presentation_v1",
        "molecule_id": molecule_id,
        "terms": list(term_data),
        "boundary_sha256": _sparse_id(boundary),
    }
    presentation_id = _stable(presentation_payload)
    if origin == "primitive":
        _require(node_id == f"P-{molecule_id}",
                 "relative primitive node changed identity")
    else:
        expected_node = "V-" + _stable({
            "schema": "plan14_variant_node_id_v1",
            "molecule_id": molecule_id, "terms": list(term_data),
        })
        _require(node_id == expected_node,
                 "relative variant node identity does not bind its terms")
    _require(str(_field(row, "presentation_sha256")) == presentation_id,
             "relative presentation digest does not bind its terms")
    applicable, reason = _presentation_applicability(terms, dictionary)
    _require(_field(row, "coordinate_block_applicable") is applicable
             and str(_field(row, "applicability_reason")) == reason,
             "relative presentation applicability was not replayed")
    from u3_anchor import spatial_class
    junction_count = sum(
        spatial_class(dictionary[int(_field(term, "column_index"))])
        == "junction" for term in terms
    )
    _require(int(_field(row, "junction_term_count")) == junction_count,
             "relative presentation junction count changed")
    source_keys = tuple((key[1], key[2], key[3])
                        for key in keys if key[0] == -1)
    target_keys = tuple((key[1], key[2], key[3])
                        for key in keys if key[0] == 1)
    return {
        "node_id": node_id, "molecule_id": molecule_id,
        "boundary": boundary, "boundary_sha256": _sparse_id(boundary),
        "presentation_sha256": presentation_id, "origin": origin,
        "source_keys": source_keys, "target_keys": target_keys,
        "source_cost": len(source_keys), "target_cost": len(target_keys),
        "provenance_ids": tuple(sorted(_stable({
            "schema": "plan28_relative_substitution_provenance_v1",
            "provenance": value,
        }) for value in provenance_data)),
        "atom_ids": tuple(sorted({str(value["atom_relation_sha256"])
                                   for value in provenance_data})),
        "applicable": applicable, "junction_count": junction_count,
    }


def _relative_relation_id(
    left: Sequence[object], right: Sequence[object],
) -> str:
    sides = sorted((
        [list(value) for value in _counter_data(
            _check_term(term) for term in left
        )],
        [list(value) for value in _counter_data(
            _check_term(term) for term in right
        )],
    ))
    return _stable({
        "schema": "plan28_relative_undirected_relation_v1",
        "sides": sides,
    })


def _relative_operation_id(
    required: Sequence[object], produced: Sequence[object],
) -> str:
    return _stable({
        "schema": "plan28_relative_directed_relation_v1",
        "required": [list(value) for value in _counter_data(
            _check_term(term) for term in required
        )],
        "produced": [list(value) for value in _counter_data(
            _check_term(term) for term in produced
        )],
    })


def _relative_key_counter(values: Sequence[object]) -> Counter[tuple[object, ...]]:
    result: Counter[tuple[object, ...]] = Counter()
    for row in values:
        _check_term(row)
        result[(
            int(_field(row, "column")),
            tuple(tuple(value) for value in _field(row, "factors", ())),
            tuple(tuple(value) for value in _field(row, "entries", ())),
        )] += 1
    return result


def _relative_derivation_payload(row: object) -> dict[str, object]:
    return {
        "schema": "plan28_relative_derivation_v1",
        "fiber_id": str(_field(row, "fiber_id")),
        "molecule_id": str(_field(row, "molecule_id")),
        "primitive_node_id": str(_field(row, "primitive_node_id")),
        "primitive_presentation_sha256": str(_field(
            row, "primitive_presentation_sha256",
        )),
        "variant_node_id": str(_field(row, "variant_node_id")),
        "variant_presentation_sha256": str(_field(
            row, "variant_presentation_sha256",
        )),
        "orientation": int(_field(row, "orientation")),
        "boundary_sha256": str(_field(row, "boundary_sha256")),
        "required_counter": [list(value) for value in _counter_data(
            _check_term(term) for term in _rows(row, "required_terms")
        )],
        "produced_counter": [list(value) for value in _counter_data(
            _check_term(term) for term in _rows(row, "produced_terms")
        )],
        "undirected_relation_id": str(_field(
            row, "undirected_relation_id",
        )),
        "directed_operation_id": str(_field(row, "directed_operation_id")),
        "substitution_provenance_ids": list(_rows(
            row, "substitution_provenance_ids",
        )),
        "atom_relation_sha256s": list(_rows(
            row, "atom_relation_sha256s",
        )),
        "teacher_coordinate_block_applicable": bool(_field(
            row, "teacher_coordinate_block_applicable",
        )),
        "teacher_applicability_reason": str(_field(
            row, "teacher_applicability_reason",
        )),
        "teacher_junction_term_count": int(_field(
            row, "teacher_junction_term_count",
        )),
    }


def _relative_fiber_payload(row: object) -> dict[str, object]:
    return {
        "schema": "plan28_relative_boundary_fiber_v1",
        "molecule_ordinal": int(_field(row, "molecule_ordinal")),
        "molecule_id": str(_field(row, "molecule_id")),
        "profile": str(_field(row, "profile")),
        "spatial_class": str(_field(row, "spatial_class")),
        "boundary_sha256": str(_field(row, "boundary_sha256")),
        "primitive_node_id": str(_field(row, "primitive_node_id")),
        "primitive_presentation_sha256": str(_field(
            row, "primitive_presentation_sha256",
        )),
        "variant_node_ids": list(_rows(row, "variant_node_ids")),
        "variant_presentation_sha256s": list(_rows(
            row, "variant_presentation_sha256s",
        )),
        "applicable_variant_count": int(_field(
            row, "applicable_variant_count",
        )),
        "junction_variant_count": int(_field(
            row, "junction_variant_count",
        )),
    }


def _relative_audit_payload(row: object) -> dict[str, object]:
    names = (
        "selected_molecule_count", "boundary_fiber_count",
        "primitive_count", "variant_count", "applicable_variant_count",
        "junction_variant_count", "raw_nonzero_boundary_count",
        "raw_bridge_node_count", "natural_directed_relation_count",
        "undirected_relation_count", "reversible_node_count",
        "directed_derivation_count",
    )
    payload: dict[str, object] = {
        "schema": "plan28_relative_molecule_audit_v1",
        **{name: int(_field(row, name)) for name in names},
        "variant_cost_counts": [
            [list(cost), int(count)] for cost, count in _rows(
                row, "variant_cost_counts",
            )
        ],
        "node_cost_counts": [
            [list(cost), int(count)] for cost, count in _rows(
                row, "node_cost_counts",
            )
        ],
        "complete": bool(_field(row, "complete")),
    }
    return payload


def _relative_catalog_payload(row: object) -> dict[str, object]:
    return {
        "schema": "plan28_relative_molecule_catalog_v1",
        "fiber_ids": [str(_field(value, "fiber_id"))
                      for value in _rows(row, "fibers")],
        "primitive_presentation_sha256s": [str(_field(
            value, "presentation_sha256",
        )) for value in _rows(row, "primitive_nodes")],
        "variant_presentation_sha256s": [str(_field(
            value, "presentation_sha256",
        )) for value in _rows(row, "variant_nodes")],
        "derivation_ids": [str(_field(value, "derivation_id"))
                           for value in _rows(row, "derivations")],
        "relation_ids": [str(_field(value, "relation_id"))
                         for value in _rows(row, "relations")],
        "bridge_node_ids": [str(_field(value, "node_id"))
                            for value in _rows(row, "bridge_nodes")],
        "audit_id": str(_field(_field(row, "audit"), "audit_id")),
    }


def check_relative_catalog(
    catalog: object, *, dictionary: Sequence[object] | None = None,
) -> dict[str, object]:
    """Replay the complete finite 4/143 relative-molecule shelf."""

    try:
        if dictionary is None:
            from u3_compiler import compile_columns
            dictionary = compile_columns()
        fibers = _rows(catalog, "fibers")
        primitives = _rows(catalog, "primitive_nodes")
        variants = _rows(catalog, "variant_nodes")
        derivations = _rows(catalog, "derivations")
        relations = _rows(catalog, "relations")
        nodes = _rows(catalog, "bridge_nodes")
        _require((len(fibers), len(variants), len(relations), len(nodes),
                  len(derivations)) == (4, 143, 103, 206, 286)
                 and len(primitives) == 4,
                 "relative catalog is not the complete 4/143/103/206/286 shelf")
        _require(fibers == tuple(sorted(
            fibers, key=lambda row: str(_field(row, "fiber_id")),
        )) and variants == tuple(sorted(
            variants, key=lambda row: (
                str(_field(row, "molecule_id")),
                str(_field(row, "node_id")),
            ),
        )) and derivations == tuple(sorted(
            derivations, key=lambda row: str(_field(row, "derivation_id")),
        )) and nodes == tuple(sorted(
            nodes, key=lambda row: str(_field(row, "node_id")),
        )), "relative catalog rows are not canonically ordered")

        primitive_checks = {
            str(_field(row, "node_id")): _check_presentation_node(
                row, dictionary,
            ) for row in primitives
        }
        variant_checks = {
            str(_field(row, "node_id")): _check_presentation_node(
                row, dictionary,
            ) for row in variants
        }
        _require(len(primitive_checks) == 4 and len(variant_checks) == 143,
                 "relative catalog repeats a presentation node")
        fiber_by_id = {}
        for fiber in fibers:
            identifier = str(_field(fiber, "fiber_id"))
            boundary = _sparse_entries(
                _field(fiber, "boundary_entries", ()),
                "relative fiber boundary", nonempty=True,
            )
            molecule_id = str(_field(fiber, "molecule_id"))
            primitive_id = str(_field(fiber, "primitive_node_id"))
            variant_ids = tuple(str(value) for value in _rows(
                fiber, "variant_node_ids",
            ))
            variant_hashes = tuple(str(value) for value in _rows(
                fiber, "variant_presentation_sha256s",
            ))
            _require(identifier not in fiber_by_id
                     and primitive_id in primitive_checks
                     and primitive_checks[primitive_id]["molecule_id"] == molecule_id
                     and primitive_checks[primitive_id]["boundary"] == boundary
                     and str(_field(fiber, "primitive_presentation_sha256"))
                     == primitive_checks[primitive_id]["presentation_sha256"]
                     and variant_ids == tuple(sorted(
                         node_id for node_id, checked in variant_checks.items()
                         if checked["molecule_id"] == molecule_id
                     ))
                     and variant_hashes == tuple(sorted(
                         str(variant_checks[node_id]["presentation_sha256"])
                         for node_id in variant_ids
                     ))
                     and all(variant_checks[node_id]["boundary"] == boundary
                             for node_id in variant_ids)
                     and str(_field(fiber, "boundary_sha256"))
                     == _sparse_id(boundary)
                     and int(_field(fiber, "applicable_variant_count"))
                     == sum(bool(variant_checks[node_id]["applicable"])
                            for node_id in variant_ids)
                     and int(_field(fiber, "junction_variant_count"))
                     == sum(int(variant_checks[node_id]["junction_count"]) > 0
                            for node_id in variant_ids),
                     "relative fiber does not bind its primitive and variants")
            _require(identifier == _stable(_relative_fiber_payload(fiber)),
                     "relative fiber identity does not bind its inner rows")
            fiber_by_id[identifier] = fiber

        node_by_id = {}
        for node in nodes:
            _check_bridge_node(node)
            identifier = str(_field(node, "node_id"))
            _require(identifier not in node_by_id
                     and str(_field(node, "role")) == "relative_molecule",
                     "relative catalog repeats or mistypes a bridge node")
            node_by_id[identifier] = node

        derivation_by_id = {}
        derivations_by_node: dict[str, list[object]] = {}
        derivations_by_variant: dict[str, list[object]] = {}
        for derivation in derivations:
            identifier = str(_field(derivation, "derivation_id"))
            fiber_id = str(_field(derivation, "fiber_id"))
            primitive_id = str(_field(derivation, "primitive_node_id"))
            variant_id = str(_field(derivation, "variant_node_id"))
            node_id = str(_field(derivation, "bridge_node_id"))
            required = _rows(derivation, "required_terms")
            produced = _rows(derivation, "produced_terms")
            _require(identifier not in derivation_by_id
                     and fiber_id in fiber_by_id
                     and primitive_id in primitive_checks
                     and variant_id in variant_checks
                     and node_id in node_by_id,
                     "relative derivation names an absent fiber or node")
            primitive = primitive_checks[primitive_id]
            variant = variant_checks[variant_id]
            _require(primitive["molecule_id"] == variant["molecule_id"]
                     == str(_field(derivation, "molecule_id"))
                     and primitive["boundary"] == variant["boundary"]
                     and str(_field(derivation, "boundary_sha256"))
                     == primitive["boundary_sha256"]
                     and _sparse_entries(_field(
                         derivation, "boundary_entries", (),
                     ), "relative derivation boundary", nonempty=True)
                     == primitive["boundary"]
                     and str(_field(
                         derivation, "primitive_presentation_sha256",
                     )) == primitive["presentation_sha256"]
                     and str(_field(
                         derivation, "variant_presentation_sha256",
                     )) == variant["presentation_sha256"],
                     "relative derivation changed its common open boundary")
            natural_left = Counter(primitive["source_keys"])
            natural_left.update(variant["target_keys"])
            natural_right = Counter(primitive["target_keys"])
            natural_right.update(variant["source_keys"])
            common = natural_left & natural_right
            natural_left.subtract(common)
            natural_right.subtract(common)
            orientation = int(_field(derivation, "orientation"))
            expected_left, expected_right = (
                (+natural_left, +natural_right) if orientation == 1
                else (+natural_right, +natural_left)
            )
            _require(orientation in (-1, 1)
                     and _relative_key_counter(required) == expected_left
                     and _relative_key_counter(produced) == expected_right
                     and _sum_terms(required) == _sum_terms(produced),
                     "relative derivation is not primitive minus variant")
            relation_id = _relative_relation_id(required, produced)
            operation_id = _relative_operation_id(required, produced)
            node = node_by_id[node_id]
            provenance_rows = _rows(derivation, "substitution_provenances")
            provenance_ids = tuple(sorted(_stable({
                "schema": "plan28_relative_substitution_provenance_v1",
                "provenance": (_field(value, "to_data")()
                               if callable(_field(value, "to_data"))
                               else _canonical(value)),
            }) for value in provenance_rows))
            atom_ids = tuple(sorted({str(_field(
                value, "atom_relation_sha256",
            )) for value in provenance_rows}))
            _require(
                str(_field(derivation, "undirected_relation_id")) == relation_id
                and str(_field(derivation, "directed_operation_id"))
                == operation_id == str(_field(node, "operation_id"))
                and _relative_key_counter(required)
                == _relative_key_counter(_rows(node, "required_terms"))
                and _relative_key_counter(produced)
                == _relative_key_counter(_rows(node, "produced_terms"))
                and tuple(_rows(derivation, "substitution_provenance_ids"))
                == provenance_ids == variant["provenance_ids"]
                and tuple(_rows(derivation, "atom_relation_sha256s"))
                == atom_ids == variant["atom_ids"]
                and _field(derivation, "teacher_coordinate_block_applicable")
                is variant["applicable"]
                and str(_field(derivation, "teacher_applicability_reason"))
                == str(_field(next(row for row in variants
                                   if str(_field(row, "node_id")) == variant_id),
                              "applicability_reason"))
                and int(_field(derivation, "teacher_junction_term_count"))
                == variant["junction_count"],
                "relative derivation lost its node or substitution binding",
            )
            _require(identifier == _stable(_relative_derivation_payload(
                derivation,
            )), "relative derivation identity does not bind its literal rows")
            derivation_by_id[identifier] = derivation
            derivations_by_node.setdefault(node_id, []).append(derivation)
            derivations_by_variant.setdefault(variant_id, []).append(derivation)
        _require(all(
            {int(_field(row, "orientation")) for row in values} == {-1, 1}
            and len(values) == 2 for values in derivations_by_variant.values()
        ) and set(derivations_by_variant) == set(variant_checks),
                 "relative variants do not each retain both orientations")

        relation_by_id = {}
        referenced_derivations: set[str] = set()
        for relation in relations:
            relation_id = str(_field(relation, "relation_id"))
            side_a = _rows(relation, "side_a_terms")
            side_b = _rows(relation, "side_b_terms")
            node_ids = tuple(str(value) for value in _rows(
                relation, "directed_node_ids",
            ))
            mappings = tuple(
                (str(node_id), tuple(str(value) for value in ids))
                for node_id, ids in _rows(relation, "derivation_ids_by_node")
            )
            _require(relation_id not in relation_by_id
                     and relation_id == _relative_relation_id(side_a, side_b)
                     and _sum_terms(side_a) == _sum_terms(side_b)
                     and node_ids == tuple(sorted(set(node_ids)))
                     and len(node_ids) == 2
                     and tuple(node_id for node_id, _ids in mappings) == node_ids,
                     "relative relation is not one canonical reversible pair")
            first, second = (node_by_id[value] for value in node_ids)
            _require(_relative_key_counter(_rows(first, "required_terms"))
                     == _relative_key_counter(_rows(second, "produced_terms"))
                     and _relative_key_counter(_rows(first, "produced_terms"))
                     == _relative_key_counter(_rows(second, "required_terms"))
                     and str(_field(first, "joint_realization_id"))
                     == str(_field(second, "joint_realization_id"))
                     == relation_id,
                     "relative relation directions are not exact reverses")
            relation_derivations = []
            for node_id, ids in mappings:
                expected_ids = tuple(sorted(
                    str(_field(row, "derivation_id"))
                    for row in derivations_by_node[node_id]
                    if str(_field(row, "undirected_relation_id")) == relation_id
                ))
                _require(ids == expected_ids and ids,
                         "relative relation lost a directed derivation preimage")
                relation_derivations.extend(derivation_by_id[value]
                                            for value in ids)
                referenced_derivations.update(ids)
            _require(
                tuple(_rows(relation, "boundary_fiber_ids")) == tuple(sorted({
                    str(_field(row, "fiber_id")) for row in relation_derivations
                }))
                and tuple(_rows(relation, "molecule_ids")) == tuple(sorted({
                    str(_field(row, "molecule_id")) for row in relation_derivations
                }))
                and tuple(_rows(relation, "variant_node_ids")) == tuple(sorted({
                    str(_field(row, "variant_node_id"))
                    for row in relation_derivations
                })), "relative relation metadata does not derive from preimages",
            )
            relation_by_id[relation_id] = relation
        _require(referenced_derivations == set(derivation_by_id),
                 "relative relation atlas omits a derivation")

        for node_id, node in node_by_id.items():
            rows = derivations_by_node.get(node_id, [])
            _require(rows, "relative bridge node has no derivation")
            relation_ids = {str(_field(row, "undirected_relation_id"))
                            for row in rows}
            _require(len(relation_ids) == 1,
                     "relative node merges distinct joint realizations")
            relation_id = next(iter(relation_ids))
            expected_provenance = {
                relation_id,
                *(str(_field(row, "derivation_id")) for row in rows),
                *(str(_field(row, "fiber_id")) for row in rows),
                *(str(_field(row, "primitive_presentation_sha256"))
                  for row in rows),
                *(str(_field(row, "variant_presentation_sha256"))
                  for row in rows),
                *(value for row in rows for value in _rows(
                    row, "substitution_provenance_ids",
                )),
                *(value for row in rows for value in _rows(
                    row, "atom_relation_sha256s",
                )),
            }
            required = _rows(node, "required_terms")
            produced = _rows(node, "produced_terms")
            columns = {int(_field(term, "column"))
                       for term in (*required, *produced)}
            resource = _stable({
                "schema": "plan28_relative_relation_resource_v1",
                "relation_id": relation_id,
            })
            _require(tuple(_rows(node, "provenance_ids"))
                     == tuple(sorted(expected_provenance))
                     and tuple(_rows(node, "resource_ids")) == (resource,)
                     and _term_counter(_rows(node, "physical_cooutput_terms"))
                     == _term_counter(produced)
                     and int(_field(node, "interface_width")) == len(columns)
                     and len(columns) <= 4,
                     "relative bridge node lost its complete derivation binding")

        audit = _field(catalog, "audit")
        audit_expected = {
            "selected_molecule_count": len({str(_field(
                row, "molecule_id",
            )) for row in fibers}),
            "boundary_fiber_count": len(fibers),
            "primitive_count": len(primitives), "variant_count": len(variants),
            "applicable_variant_count": sum(bool(value["applicable"])
                                            for value in variant_checks.values()),
            "junction_variant_count": sum(int(value["junction_count"]) > 0
                                          for value in variant_checks.values()),
            "raw_nonzero_boundary_count": sum(bool(_field(
                row, "boundary_entries", (),
            )) for row in fibers),
            "raw_bridge_node_count": 0,
            "natural_directed_relation_count": len({
                (_counter_data(_check_term(term) for term in _rows(
                    row, "required_terms",
                )), _counter_data(_check_term(term) for term in _rows(
                    row, "produced_terms",
                ))) for row in derivations
                if int(_field(row, "orientation")) == 1
            }),
            "undirected_relation_count": len(relations),
            "reversible_node_count": len(nodes),
            "directed_derivation_count": len(derivations),
        }
        _require(all(int(_field(audit, name)) == value
                     for name, value in audit_expected.items())
                 and tuple(_rows(audit, "variant_cost_counts"))
                 == tuple(sorted(Counter(
                     (int(value["source_cost"]), int(value["target_cost"]))
                     for value in variant_checks.values()
                 ).items())) == (((2, 2), 122), ((3, 1), 21))
                 and tuple(_rows(audit, "node_cost_counts"))
                 == tuple(sorted(Counter(
                     (len(_rows(row, "required_terms")),
                      len(_rows(row, "produced_terms"))) for row in nodes
                 ).items())) == (((1, 2), 103), ((2, 1), 103))
                 and _field(audit, "complete") is True,
                 "relative audit counts do not derive from the literal shelf")
        audit_id = _stable(_relative_audit_payload(audit))
        _require(str(_field(audit, "audit_id")) == audit_id,
                 "relative audit identity does not bind its counts")
        catalog_id = _stable(_relative_catalog_payload(catalog))
        _require(str(_field(catalog, "catalog_id")) == catalog_id,
                 "relative catalog identity does not bind its rows")
        return {
            "catalog_id": catalog_id, "fiber_count": len(fibers),
            "variant_count": len(variants), "relation_count": len(relations),
            "bridge_node_count": len(nodes),
            "derivation_count": len(derivations),
            "nodes": nodes, "node_by_id": node_by_id,
            "derivations_by_node": {
                key: tuple(sorted(str(_field(row, "derivation_id"))
                                  for row in values))
                for key, values in derivations_by_node.items()
            },
        }
    except Plan28CheckError:
        raise
    except Exception as error:
        raise Plan28CheckError(
            f"relative molecule reconstruction failed: {error}"
        ) from error


def _relative_incidence_payload(row: object) -> dict[str, object]:
    return {
        "schema": "plan28_relative_initial_demand_incidence_v1",
        "demand_id": str(_field(row, "demand_id")),
        "bridge_node_id": str(_field(row, "bridge_node_id")),
        "directed_operation_id": str(_field(row, "directed_operation_id")),
        "produced_missing_counter": [list(value) for value in _counter_data(
            _check_term(term) for term in _rows(row, "produced_missing_terms")
        )],
        "required_cooutput_counter": [list(value) for value in _counter_data(
            _check_term(term) for term in _rows(row, "required_cooutput_terms")
        )],
        "derivation_ids": list(_rows(row, "derivation_ids")),
    }


def check_relative_incidence(
    handoff: object, relative_catalog: object,
    incidences: Sequence[object],
    relative_check: Mapping[str, object] | None = None,
) -> dict[str, object]:
    """Recompute every relative-node hit on the 15 frozen demands."""

    try:
        checked = (check_relative_catalog(relative_catalog)
                   if relative_check is None else relative_check)
        demand_payloads = _demand_payloads(handoff)
        demands = {}
        for demand_id, payload in demand_payloads.items():
            missing = tuple(payload.get(
                "missing_companions", payload.get("missing_terms", ()),
            ))
            cooutputs = tuple(payload.get("cooutputs", ()))
            for term in (*missing, *cooutputs):
                _check_term(term)
            demands[demand_id] = (missing, cooutputs)
        nodes = tuple(checked["nodes"])
        expected: dict[tuple[str, str], tuple[Counter[str], Counter[str]]] = {}
        for demand_id, (missing, cooutputs) in demands.items():
            missing_counter = _term_counter(missing)
            cooutput_counter = _term_counter(cooutputs)
            for node in nodes:
                produced = _term_counter(_rows(node, "produced_terms"))
                produced_hits = produced & missing_counter
                if produced_hits:
                    expected[(demand_id, str(_field(node, "node_id")))] = (
                        produced_hits,
                        _term_counter(_rows(node, "required_terms"))
                        & cooutput_counter,
                    )
        actual = {}
        for row in incidences:
            demand_id = str(_field(row, "demand_id"))
            node_id = str(_field(row, "bridge_node_id"))
            key = (demand_id, node_id)
            _require(key in expected and key not in actual,
                     "relative incidence is extra, duplicate, or demand-orphaned")
            node = checked["node_by_id"][node_id]
            produced = _term_counter(_rows(row, "produced_missing_terms"))
            required = _term_counter(_rows(row, "required_cooutput_terms"))
            expected_produced, expected_required = expected[key]
            derivation_ids = tuple(str(value) for value in _rows(
                row, "derivation_ids",
            ))
            _require(produced == expected_produced and bool(produced)
                     and required == expected_required
                     and str(_field(row, "directed_operation_id"))
                     == str(_field(node, "operation_id"))
                     and derivation_ids
                     == tuple(checked["derivations_by_node"][node_id]),
                     "relative incidence is not a literal producer hit")
            identifier = _stable(_relative_incidence_payload(row))
            _require(str(_field(row, "incidence_id")) == identifier,
                     "relative incidence identity does not bind its hit")
            actual[key] = identifier
        _require(set(actual) == set(expected),
                 "relative incidence omits a literal producer hit")
        return {
            "incidence_count": len(actual),
            "incidence_ids_sha256": _stable(tuple(
                actual[key] for key in sorted(actual)
            )),
        }
    except Plan28CheckError:
        raise
    except Exception as error:
        raise Plan28CheckError(
            f"relative demand-incidence reconstruction failed: {error}"
        ) from error


def _find_scalar_pivots(family_check: _FamilyCheck) -> tuple[int, ...]:
    result = []
    for parameter in range(family_check.parameter_count):
        variable = _variable_rf(family_check.parameter_count, parameter)
        candidates = []
        for (slot, cell), value in family_check.tagged.items():
            if _rf_equal(value, variable) or _rf_equal(
                value, _rf_scale(variable, Fraction(-1)),
            ):
                candidates.append((slot, cell))
        _require(candidates, f"control parameter {parameter} has no scalar pivot")
        result.append(sorted(candidates)[0][1])
    return tuple(result)


def _specialized_factors(family: object, point: Sequence[int]) -> dict[int, tuple[tuple[Fraction, ...], ...]]:
    values = tuple(map(Fraction, point))
    from u3_compiler import compile_columns
    by_support = {
        tuple(_field(record, "factor_support_masks")): int(_field(record, "index"))
        for record in compile_columns()
    }
    output = {}
    for term in _rows(family, "terms"):
        factors = tuple(tuple(_rfeval(_rf(entry), values) for entry in factor)
                        for factor in _rows(term, "factors"))
        masks = tuple(sum(1 << index for index, value in enumerate(factor) if value)
                      for factor in factors)
        _require(masks in by_support and all(mask.bit_count() <= 2 for mask in masks),
                 "control specialization left the cap-two dictionary")
        column = by_support[masks]
        _require(column not in output,
                 "control specialization lost a unique dictionary column")
        output[column] = factors
    return output


def check_controls(
    controls: Mapping[str, object], catalog: object,
    catalog_check: Mapping[str, object] | None = None,
) -> dict[str, object]:
    """Rebuild block-26, sheared, tagged-decoder, and corpus controls."""

    try:
        _require(isinstance(controls, Mapping), "control bundle is not a mapping")
        block = controls.get("block26", controls.get("block26_control"))
        corpus = controls.get("corpus", controls.get(
            "corpus_control", controls.get("corpus_fixed_teacher"),
        ))
        _require(block is not None and corpus is not None,
                 "block-26 or corpus positive control is absent")
        checked_catalog = (
            check_port_catalog(catalog) if catalog_check is None else catalog_check
        )
        families = _rows(catalog, "families")
        family_by_id = {str(_field(row, "family_id")): row for row in families}
        checks = {row.family_id: row for row in checked_catalog["family_checks"]}
        family_id = str(_field(block, "family_id", ""))
        _require(family_id in family_by_id and family_id in checks,
                 "block-26 control names an absent family")
        family = family_by_id[family_id]
        family_check = checks[family_id]
        expected_flags = {
            "parameter_count": 6, "slot_count": 26,
            "grouped_block_width": 2,
            "grouped_block_scalar_refinable": True,
            "minimum_decoder_width": 1, "interface_width": 2,
            "decoder_strength": "unimodular",
            "coordinate_specialization_matches": True,
            "sheared_specialization_matches": True,
            "mixed_equations_checked": 729,
            "tagged_observation_kind": "coefficient readout on physical slots",
            "tagged_parameters_recovered": True,
        }
        for name, expected in expected_flags.items():
            _require(_field(block, name) == expected,
                     f"block-26 control changed {name}")
        _require(len(_rows(family, "terms")) == 26
                 and family_check.parameter_count == 6
                 and tuple(_field(block, "scalar_pivot_cells", ()))
                 == _find_scalar_pivots(family_check)
                 == (263, 459, 479, 519, 539, 709),
                 "block-26 scalar pivot calibration changed")
        mixed = tuple(int(value) for value in _field(
            block, "mixed_specialization", (),
        ))
        _require(mixed == (-2, -1, 1, 2, 3, -3),
                 "block-26 mixed control point changed")
        dependencies = tuple(sorted({index for value in family_check.aggregate.values()
                                     for index in _dependencies(value)}))
        _require(tuple(_field(block, "aggregate_parameter_dependencies", ()))
                 == dependencies == ()
                 and tuple(_field(block, "observational_byproducts", ())) == ()
                 and tuple(_field(block, "physical_cooutput_slots", ())) == (),
                 "block-26 aggregation or byproduct semantics changed")

        coordinate = _specialized_factors(family, (0,) * 6)
        sheared = _specialized_factors(family, (1,) * 6)
        mixed_terms = _specialized_factors(family, mixed)
        from u3_plan14_blocks import (
            coordinate_block26_control, sheared_block26_control,
        )
        for actual, control in (
            (coordinate, coordinate_block26_control()),
            (sheared, sheared_block26_control()),
        ):
            expected = {
                int(column): tuple(tuple(Fraction(value) for value in factor)
                                   for factor in term.factors)
                for column, term in zip(control.indices, control.decomposition.terms)
            }
            _require(actual == expected,
                     "block-26 symbolic endpoint differs from its Plan-14 fixture")
        # The family boundary was checked symbolically; evaluate it again at
        # the mixed point to make the report's 729-coordinate claim literal.
        mixed_entries: Counter[int] = Counter()
        for factors in mixed_terms.values():
            for first, second, third in product(range(9), repeat=3):
                value = factors[0][first] * factors[1][second] * factors[2][third]
                if value:
                    mixed_entries[(first * 9 + second) * 9 + third] += value
        expected_entries = {
            int(cell): _rfeval(_rf(value), tuple(map(Fraction, mixed)))
            for cell, value in _rows(family, "expected_entries")
        }
        _require({cell: value for cell, value in mixed_entries.items() if value}
                 == {cell: value for cell, value in expected_entries.items() if value},
                 "mixed block-26 specialization fails an exact coordinate")

        corpus_family = _field(corpus, "family")
        corpus_id = str(_field(
            corpus_family, "family_id", _field(corpus, "family_id", ""),
        ))
        if corpus_family is None:
            corpus_family = family_by_id.get(corpus_id)
        _require(corpus_id in family_by_id
                 and _stable(_family_payload(corpus_family))
                 == _stable(_family_payload(family_by_id[corpus_id])),
                 "corpus control family is absent from the exact catalog")
        _require(int(_field(corpus, "active_slot_count", -1)) == 7
                 and int(_field(corpus, "pure_slot_count", -1)) == 2
                 and int(_field(corpus, "leaking_slot_count", -1)) == 5
                 and _field(corpus, "decoder_strength") == "fixed-point"
                 and _field(corpus, "canonical_m2_target_verified") is True
                 and _valid_id(_field(corpus, "parent_corpus_payload_sha256")),
                 "corpus teacher control changed its seven-slot leakage evidence")
        _check_family(corpus_family, __import__(
            "u3_compiler", fromlist=["compile_columns"]
        ).compile_columns())
        negative = _field(controls, "negative_mutations", {})
        for row in _rows(negative, "rows") or _rows(controls, "negative_controls"):
            _require(_field(row, "rejected") is True,
                     "a declared negative control did not reach its gate")
        if _field(controls, "schema") == "plan28_phase3_control_suite_v1":
            flexible = _field(controls, "flexible_111_and_absorption", {})
            disjoint = _field(controls, "disjoint_rectangular_decoders", {})
            _require(_field(controls, "bounded") is True
                     and _field(controls, "opens_plan27_databases") is False
                     and _field(controls, "complete") is True
                     and int(_field(controls, "positive_729_replay_count", 0)) == 4
                     and _field(flexible, "arbitrary_value_recovered") is True
                     and _field(flexible, "absorption_table_verified") is True
                     and int(_field(flexible, "equations_verified", 0)) == 729
                     and _field(disjoint, "mixed_parameters_recovered") is True
                     and int(_field(disjoint, "embedded_specializations_checked", 0)) == 6
                     and _field(negative, "all_rejected") is True
                     and int(_field(negative, "rejected_count", 0)) == 5,
                     "Phase-3 control-suite evidence is incomplete")
            raw = dict(controls)
            claimed = raw.pop("report_sha256", None)
            _require(claimed == _stable(raw),
                     "Phase-3 control-suite digest changed")
        return {
            "controls_complete": True,
            "block26_family_id": family_id,
            "corpus_family_id": corpus_id,
            "mixed_equations_checked": 729,
        }
    except Plan28CheckError:
        raise
    except Exception as error:
        raise Plan28CheckError(f"positive-control reconstruction failed: {error}") from error


def check_parser_controls(
    row: object, controls: Mapping[str, object], catalog: object,
    catalog_check: Mapping[str, object] | None = None,
) -> dict[str, object]:
    """Independently reconstruct the six-terminal parser positive control."""

    try:
        checked = (check_port_catalog(catalog) if catalog_check is None
                   else catalog_check)
        expected_base = {
            "schema": "plan28_parser_control_reconstruction_v1",
            "flexible_closing_production": (
                "exact_absorption_table_and_729_replay"
            ),
            "decoded_sector_terminal_count": 6,
            "disjoint_compositions_applied": 5,
            "composed_sector_count": 6,
            "expanded_preimage_count": 1,
            "recovered_decoder_count": 6,
            "coordinate_block26_replayed": True,
            "sheared_block26_replayed": True,
            "mixed_block26_replayed": True,
            "corpus_fixed_terminal_replayed": True,
            "complete": True,
        }

        flexible = _field(controls, "flexible_111_and_absorption", {})
        disjoint = _field(controls, "disjoint_rectangular_decoders", {})
        block = _field(controls, "block26", {})
        corpus = _field(controls, "corpus_fixed_teacher", _field(
            controls, "corpus", {},
        ))
        _require(
            _field(controls, "complete") is True
            and _field(flexible, "absorption_table_verified") is True
            and int(_field(flexible, "equations_verified", 0)) == 729
            and _field(disjoint, "mixed_parameters_recovered") is True
            and int(_field(disjoint, "sector_count", 0)) == 6
            and all(int(_field(block, name, 0)) == 729 for name in (
                "coordinate_equations_checked", "sheared_equations_checked",
                "mixed_equations_checked",
            ))
            and _field(corpus, "exact_fixed_presentation_replayed") is True,
            "parser-control claims are not backed by the Phase-3 controls",
        )

        family_bindings = checked["family_bindings"]
        decoder_bindings = checked["decoder_bindings"]
        dictionary = checked["dictionary"]
        rectangular = tuple(sorted((
            (family_id, family, family_check)
            for family_id, (family, family_check) in family_bindings.items()
            if str(_field(family, "family_kind")) == "rectangular_shear"
        ), key=lambda value: value[0]))
        _require(len(rectangular) == 6,
                 "parser control no longer has six rectangular sectors")
        endpoints = []
        decoder_ids = []
        terminal_node_ids = []
        for family_id, family, family_check in rectangular:
            decoder_row, decoder_check = next(
                value for value in decoder_bindings.values()
                if value[1].family_id == family_id
            )
            _require(family_check.parameter_count == 1
                     and decoder_check.interface_width == 1,
                     "parser sector is not a scalar decoded family")
            source = _specialized_family_side(
                family, (Fraction(0),), dictionary,
            )
            target = _specialized_family_side(
                family, (Fraction(1),), dictionary,
            )
            common = source & target
            source.subtract(common)
            target.subtract(common)
            _require(bool(source) and bool(target)
                     and _decode_specialized_observation(
                         family, family_check, decoder_row, (Fraction(1),),
                     ) == (Fraction(1),),
                     "parser sector endpoint is not an exact causal terminal")
            endpoint_set = frozenset((+source).keys()) | frozenset((+target).keys())
            _require(all(not endpoint_set & known for known in endpoints),
                     "parser sector controls are not endpoint-disjoint")
            endpoints.append(endpoint_set)
            decoder_ids.append(decoder_check.decoder_sha256)
            source_records = _specialized_slot_witnesses(
                family, (Fraction(0),), dictionary,
            )
            target_records = _specialized_slot_witnesses(
                family, (Fraction(1),), dictionary,
            )
            source_by_id = {
                str(value["term_sha256"]): value
                for _slot, value in source_records
            }
            target_by_id = {
                str(value["term_sha256"]): value
                for _slot, value in target_records
            }
            common_ids = set(source_by_id) & set(target_by_id)
            required_rows = tuple(sorted(
                (value for identifier, value in source_by_id.items()
                 if identifier not in common_ids),
                key=lambda value: (
                    int(value["column"]), tuple(tuple(row) for row in value["entries"]),
                ),
            ))
            produced_rows = tuple(sorted(
                (value for identifier, value in target_by_id.items()
                 if identifier not in common_ids),
                key=lambda value: (
                    int(value["column"]), tuple(tuple(row) for row in value["entries"]),
                ),
            ))
            required_ids = tuple(str(value["term_sha256"])
                                 for value in required_rows)
            produced_ids = tuple(str(value["term_sha256"])
                                 for value in produced_rows)
            suffix = family_id.removeprefix("rectangular-shear-")
            sector = tuple(int(value) for value in suffix)
            operation_id = _stable({
                "schema": "plan28_rectangular_specialization_transition_v2",
                "sector": list(sector),
                "source_parameters": [[0, 1]],
                "target_parameters": [[1, 1]],
                "required": list(required_ids),
                "produced": list(produced_ids),
                "family_sha256": family_check.family_sha256,
                "decoder_sha256": decoder_check.decoder_sha256,
            })
            resource_id = _stable(("plan28-decoded-sector-resource", sector))
            node_payload = {
                "schema": "plan28_bridge_node_v2",
                "operation_id": operation_id,
                "role": "decoded_family",
                "required_counter": [list(value) for value in _counter_data(
                    required_ids,
                )],
                "produced_counter": [list(value) for value in _counter_data(
                    produced_ids,
                )],
                "resource_ids": [resource_id],
                "provenance_ids": sorted((
                    family_check.family_sha256, decoder_check.decoder_sha256,
                )),
                "represented_service_ids": [],
                "observational_byproducts": [],
                "physical_cooutput_counter": [list(value) for value in
                                                _counter_data(produced_ids)],
                "joint_realization_id": family_check.family_sha256,
                "interface_width": decoder_check.interface_width,
                "execution_ordinal": 0,
                "family_id": family_id,
                "decoder_id": decoder_check.decoder_sha256,
                "source_parameters": [[0, 1]],
                "target_parameters": [[1, 1]],
            }
            terminal_node_ids.append(_stable(node_payload))
        terminal_node_ids = sorted(terminal_node_ids)
        decoder_ids = sorted(decoder_ids)
        _require(len(set(decoder_ids)) == len(set(terminal_node_ids)) == 6,
                 "parser control loses a terminal or decoder preimage")
        expected = {
            **expected_base,
            "decoded_terminal_node_ids": terminal_node_ids,
            "decoded_terminal_node_ids_sha256": _stable(tuple(terminal_node_ids)),
            "decoded_decoder_count": len(decoder_ids),
            "decoded_decoder_ids": decoder_ids,
            "decoded_decoder_ids_sha256": _stable(tuple(decoder_ids)),
            "composed_presentation_count": len(terminal_node_ids),
            "composed_presentation_ids": terminal_node_ids,
            "composed_presentation_ids_sha256": _stable(tuple(terminal_node_ids)),
        }
        supplied = {key: _field(row, key) for key in expected}
        _require(supplied == expected,
                 "parser-control payload differs from its declared v1 gate")
        report_id = _stable(expected)
        _require(str(_field(row, "report_sha256")) == report_id,
                 "parser-control digest does not bind its claims")
        return {
            "report_sha256": report_id,
            "terminal_count": 6, "composition_count": 5,
            "expanded_preimage_count": 1,
            "terminal_ids_sha256": _stable(tuple(terminal_node_ids)),
            "decoder_ids_sha256": _stable(tuple(sorted(decoder_ids))),
        }
    except Plan28CheckError:
        raise
    except Exception as error:
        raise Plan28CheckError(
            f"parser-control reconstruction failed: {error}"
        ) from error


# ---------------------------------------------------------------------------
# Demand-indexed bridges and bounded occurrence replay


def _demand_payloads(handoff: object) -> dict[str, Mapping[str, object]]:
    return {
        str(_field(row, "demand_id")): _json_payload(
            _field(row, "payload_json"), "frozen demand",
        ) for row in _rows(handoff, "demands")
    }


def _literal_source(literal_handoff: object | None) -> tuple[object, ...]:
    if literal_handoff is None:
        return ()
    base = _field(literal_handoff, "plan26_handoff", literal_handoff)
    bindings = _rows(base, "source_owner_bindings")
    if bindings:
        result = tuple(_field(row, "witness") for row in bindings)
    else:
        result = _rows(base, "source_terms") or _rows(literal_handoff, "source_terms")
    _require(result and all(_field(row, "term_sha256") is not None for row in result),
             "literal handoff lost its source witness multiset")
    for row in result:
        _check_term(row)
    return result


def _cancel_exterior(nodes: Sequence[object]) -> tuple[Counter[str], Counter[str]]:
    required = Counter(_check_term(term) for node in nodes
                       for term in _rows(node, "required_terms"))
    produced = Counter(_check_term(term) for node in nodes
                       for term in _rows(node, "produced_terms"))
    common = required & produced
    required.subtract(common)
    produced.subtract(common)
    return +required, +produced


def _bridge_payload(row: object) -> dict[str, object]:
    return {
        "schema": "plan28_bridge_presentation_v2",
        "demand_id": str(_field(row, "demand_id")),
        "relation_id": str(_field(row, "relation_id")),
        "selector_ids": list(_rows(row, "selector_ids")),
        "node_ids": [str(_field(node, "node_id"))
                     for node in _rows(row, "execution_nodes", "nodes")],
        "execution_order": list(_rows(row, "execution_order", "order")),
        "external_required_counter": [list(value) for value in _counter_data(
            _check_term(term) for term in _rows(row, "external_required_terms")
        )],
        "external_produced_counter": [list(value) for value in _counter_data(
            _check_term(term) for term in _rows(row, "external_produced_terms")
        )],
        "missing_source_counter": [list(value) for value in _field(
            row, "missing_source_counter", (),
        )],
        "collision_columns": list(_rows(row, "collision_columns")),
        "resource_ids": list(_rows(row, "resource_ids")),
        "resource_reuse": bool(_field(row, "resource_reuse")),
        "peak_weight": int(_field(row, "peak_weight")),
        "target_external_multiplicity": int(_field(
            row, "target_external_multiplicity",
        )),
        "target_from_g": bool(_field(row, "target_from_g")),
        "protected_preserved": bool(_field(row, "protected_preserved")),
        "anchor_preserved": bool(_field(row, "anchor_preserved")),
        "r2_ready": bool(_field(row, "r2_ready")),
        "execution_ready": bool(_field(row, "execution_ready")),
        "source_ready": bool(_field(row, "source_ready")),
        "decoded_side_data_ids": list(_rows(row, "decoded_side_data_ids")),
        "unresolved_bag": list(_rows(row, "unresolved_bag")),
        "interface_width": int(_field(row, "interface_width", 0)),
    }


def _json_term_id(payload: Mapping[str, object], name: str) -> str | None:
    value = payload.get(name)
    return None if value is None else _check_term(value)


def _check_bridge(
    row: object, *, selector_by_id: Mapping[str, object],
    demand_payloads: Mapping[str, Mapping[str, object]],
    source: Sequence[object],
    grammar_manifest: object | None = None,
    family_bindings: Mapping[str, tuple[object, _FamilyCheck]] | None = None,
    decoder_bindings: Mapping[str, tuple[object, _DecoderCheck]] | None = None,
    dictionary: Sequence[object] | None = None,
) -> None:
    nodes = _rows(row, "execution_nodes", "nodes")
    _require(1 <= len(nodes) <= MAX_BRIDGE_NODES + 1,
             "bridge exceeds the bounded node grammar")
    for node in nodes:
        _check_bridge_node(
            node, family_bindings=family_bindings,
            decoder_bindings=decoder_bindings, dictionary=dictionary,
        )
    node_ids = tuple(str(_field(node, "node_id")) for node in nodes)
    order = tuple(str(value) for value in _rows(row, "execution_order", "order"))
    ordinals = tuple(int(_field(node, "execution_ordinal")) for node in nodes)
    _require(len(set(node_ids)) == len(nodes)
             and len(order) == len(nodes) == len(set(order))
             and set(order) == set(node_ids)
             and tuple(sorted(ordinals)) == tuple(range(len(nodes)))
             and sum(str(_field(node, "role")) == "target_relation"
                     for node in nodes) == 1,
             "bridge execution DAG loses or duplicates a node")
    if grammar_manifest is not None:
        role_counts = dict(_rows(grammar_manifest, "role_counts"))
        supplier_nodes = tuple(node for node in nodes
                               if str(_field(node, "role")) != "target_relation")
        roles = Counter(str(_field(node, "role")) for node in supplier_nodes)
        _require(
            len(supplier_nodes) <= int(_field(
                grammar_manifest, "maximum_supplier_nodes",
            ))
            and roles["decoded_family"] + roles["relative_molecule"]
            <= int(_field(grammar_manifest, "maximum_causal_family_nodes"))
            and roles["zero_relation"] <= int(_field(
                grammar_manifest, "maximum_zero_relation_nodes",
            ))
            and roles["flexible_closure"] <= int(_field(
                grammar_manifest, "maximum_flexible_closure_nodes",
            ))
            and all(role_counts.get(role, 0) > 0 for role in roles),
            "bridge violates its declared grammar role limits",
        )
        flexible = tuple(node for node in supplier_nodes
                         if str(_field(node, "role")) == "flexible_closure")
        if flexible:
            _require(int(_field(flexible[0], "execution_ordinal"))
                     == max(int(_field(node, "execution_ordinal"))
                            for node in supplier_nodes),
                     "flexible closure is not the final supplier production")
    demand_id = str(_field(row, "demand_id"))
    _require(demand_id in demand_payloads,
             "bridge names an absent frozen demand")
    payload = demand_payloads[demand_id]
    relation_id = str(_field(row, "relation_id"))
    _require(relation_id == str(payload["relation_id"]),
             "bridge relation differs from its frozen demand")
    selectors = _rows(row, "selector_ids")
    _require(selectors == tuple(sorted(set(selectors))) and selectors
             and all(value in selector_by_id
                     and str(_field(selector_by_id[value], "demand_id")) == demand_id
                     for value in selectors),
             "bridge selector incidence changed")
    required, produced = _cancel_exterior(nodes)
    external_required = _term_counter(_rows(row, "external_required_terms"))
    external_produced = _term_counter(_rows(row, "external_produced_terms"))
    _require(required == external_required and produced == external_produced
             and _sum_terms(_rows(row, "external_required_terms"))
             == _sum_terms(_rows(row, "external_produced_terms")),
             "bridge exterior does not equal exact internal cancellation")
    source_counter = _term_counter(source) if source else Counter()
    missing = required - source_counter if source else Counter(dict(
        _field(row, "missing_source_counter", ()),
    ))
    claimed_missing = Counter(dict(_canonical_counter(
        _field(row, "missing_source_counter", ()), "bridge missing source",
    ))) if _field(row, "missing_source_counter", ()) else Counter()
    _require(missing == claimed_missing,
             "bridge missing counter differs from its literal source")
    resources_expanded = tuple(identifier for node in nodes
                               for identifier in _rows(node, "resource_ids"))
    resources = tuple(sorted(set(resources_expanded)))
    _require(tuple(_rows(row, "resource_ids")) == resources
             and bool(_field(row, "resource_reuse"))
             == (len(resources_expanded) != len(resources)),
             "bridge resource accounting changed")
    side_data = {
        str(identifier) for node in nodes for identifier in _rows(
            node, "observational_byproducts",
        )
    }
    for node in nodes:
        role = str(_field(node, "role"))
        if role in {"decoded_family", "relative_molecule"}:
            side_data.add(_stable({
                "schema": "plan28_bridge_causal_side_data_v1",
                "role": role,
                "joint_realization_id": _field(node, "joint_realization_id"),
                "family_id": _field(node, "family_id"),
                "decoder_id": _field(node, "decoder_id"),
                "source_parameters": [list(value) for value in _rows(
                    node, "source_parameters",
                )],
                "target_parameters": [list(value) for value in _rows(
                    node, "target_parameters",
                )],
            }))
    expected_side_data = tuple(sorted(side_data))
    _require(tuple(_rows(row, "decoded_side_data_ids")) == expected_side_data,
             "bridge lost causally recovered side data")
    bag = tuple(sorted(identifier for identifier, count in claimed_missing.items()
                       for _ordinal in range(count)))
    width = max((int(_field(node, "interface_width", 0)) for node in nodes),
                default=0)
    _require(tuple(_rows(row, "unresolved_bag")) == bag
             and int(_field(row, "interface_width", 0)) == width,
             "bridge unresolved bag or width changed")
    target_id = _json_term_id(payload, "target_witness")
    r2_id = _json_term_id(payload, "r2_witness")
    if target_id is not None:
        target_node = next(node for node in nodes
                           if str(_field(node, "role")) == "target_relation")
        target_untouched = all(
            target_id not in {
                _check_term(term) for term in (
                    *_rows(node, "required_terms"), *_rows(node, "produced_terms")
                )
            } for node in nodes if node is not target_node
        )
        target_count = produced[target_id]
        target_from_g = (
            str(_field(target_node, "operation_id")) == relation_id
            and sum(_check_term(term) == target_id
                    for term in _rows(target_node, "produced_terms")) == 1
            and target_untouched and target_count == 1
        )
        _require(int(_field(row, "target_external_multiplicity")) == target_count
                 and bool(_field(row, "target_from_g")) == target_from_g,
                 "bridge target multiplicity or designated provenance changed")
        if r2_id is not None:
            _require(bool(_field(row, "r2_ready")) == bool(produced[r2_id]),
                     "bridge R2 readiness changed")
        protected_id = str(payload.get("protected_m_witness_id", ""))
        anchor_ids = set(str(value) for value in payload.get(
            "sealed_anchor_witness_ids", (),
        ))
        _require(bool(_field(row, "protected_preserved"))
                 == (protected_id not in required)
                 and bool(_field(row, "anchor_preserved"))
                 == (not bool(anchor_ids & set(required))),
                 "bridge protected or anchor guard changed")
    else:
        target_from_g = bool(_field(row, "target_from_g"))
    source_ready = bool(source and not claimed_missing and target_from_g)
    if source:
        columns_by_id: dict[str, int] = {}
        for term in (*source, *(term for node in nodes for term in (
            *_rows(node, "required_terms"), *_rows(node, "produced_terms")
        ))):
            identifier = _check_term(term)
            column = int(_field(term, "column"))
            _require(identifier not in columns_by_id
                     or columns_by_id[identifier] == column,
                     "one witness identity was assigned two columns")
            columns_by_id[identifier] = column
        final_state = Counter(source_counter)
        if required - final_state:
            expected_collisions: tuple[int, ...] = ()
        else:
            final_state.subtract(required)
            final_state += produced
            column_counts: Counter[int] = Counter()
            for identifier, count in final_state.items():
                column_counts[columns_by_id[identifier]] += count
            expected_collisions = tuple(sorted(
                column for column, count in column_counts.items() if count > 1
            ))
        _require(tuple(_rows(row, "collision_columns")) == expected_collisions,
                 "bridge collision columns differ from its literal exterior")
        state = Counter(source_counter)
        peak = sum(state.values())
        by_id = {str(_field(node, "node_id")): node for node in nodes}
        executable = True
        for identifier in order:
            node = by_id[identifier]
            needed = _term_counter(_rows(node, "required_terms"))
            if needed - state:
                executable = False
                break
            state.subtract(needed)
            state += _term_counter(_rows(node, "produced_terms"))
            peak = max(peak, sum(state.values()))
            live_columns: Counter[int] = Counter()
            for witness_id, count in state.items():
                live_columns[columns_by_id[witness_id]] += count
            if any(count > 1 for count in live_columns.values()):
                executable = False
                break
        _require(bool(_field(row, "execution_ready")) == executable,
                 "bridge execution-ready claim differs from its literal order")
        _require(bool(_field(row, "source_ready")) == source_ready,
                 "bridge source-ready claim differs from its literal exterior")
        expected_peak = peak
        _require(int(_field(row, "peak_weight")) == expected_peak,
                 "bridge peak weight changed")
    _require(_field(row, "bridge_id") == _stable(_bridge_payload(row)),
             "bridge identity does not bind its inner presentation")


def _grammar_manifest_payload(row: object) -> dict[str, object]:
    attempt_rows = []
    for attempt in _rows(row, "flexible_closure_attempts"):
        method = getattr(attempt, "to_data", None)
        data = method() if callable(method) else attempt
        _require(isinstance(data, Mapping),
                 "flexible closure attempt has no serialized row")
        attempt_rows.append(data)
    return {
        "schema": "plan28_bridge_grammar_manifest_v2",
        "role_counts": [list(value) for value in _rows(row, "role_counts")],
        "maximum_supplier_nodes": int(_field(row, "maximum_supplier_nodes")),
        "maximum_causal_family_nodes": int(_field(
            row, "maximum_causal_family_nodes",
        )),
        "maximum_zero_relation_nodes": int(_field(
            row, "maximum_zero_relation_nodes",
        )),
        "maximum_flexible_closure_nodes": int(_field(
            row, "maximum_flexible_closure_nodes",
        )),
        "flexible_closure_last": bool(_field(row, "flexible_closure_last")),
        "flexible_eligible_states": int(_field(
            row, "flexible_eligible_states",
        )),
        "flexible_attempt_counts": [list(value) for value in _rows(
            row, "flexible_attempt_counts",
        )],
        "flexible_nodes_admitted": int(_field(
            row, "flexible_nodes_admitted",
        )),
        "flexible_closure_attempts": attempt_rows,
        "flexible_closure_reason_counts": [list(value) for value in _rows(
            row, "flexible_attempt_counts",
        )],
        "initial_port_hit_counts": [list(value) for value in _rows(
            row, "initial_port_hit_counts",
        )],
        "transition_role_counts": [list(value) for value in _rows(
            row, "transition_role_counts",
        )],
    }


def _operation_row(row: object) -> object:
    return _field(row, "operation", row)


def _template_resources(row: object) -> tuple[str, ...]:
    values = set()
    for candidate in (row, _operation_row(row)):
        for name in (
            "resource_ids", "linear_resource_ids", "consume_resource_ids",
            "chart_resource_ids",
        ):
            values.update(str(value) for value in _rows(candidate, name))
    return tuple(sorted(values))


def _template_signature(row: object, role: str) -> str:
    operation = _operation_row(row)
    required = _rows(operation, "required_terms")
    produced = _rows(operation, "produced_terms")
    _require(required and produced,
             "grammar template lost one literal equality side")
    observations = tuple(sorted(str(value) for value in _rows(
        row, "observational_byproducts",
    )))
    cooutputs = _rows(row, "physical_cooutput_terms")
    return _stable({
        "schema": "plan28_checker_template_signature_v1",
        "role": role,
        "required": [list(value) for value in _counter_data(
            _check_term(term) for term in required
        )],
        "produced": [list(value) for value in _counter_data(
            _check_term(term) for term in produced
        )],
        "resources": list(_template_resources(row)),
        "observations": list(observations),
        "cooutputs": [list(value) for value in _counter_data(
            _check_term(term) for term in cooutputs
        )],
        "joint": _field(row, "joint_realization_id"),
        "width": int(_field(row, "interface_width", 0) or 0),
        "family_id": _field(row, "family_id"),
        "decoder_id": _field(row, "decoder_id"),
        "source_parameters": [list(value) for value in _rows(
            row, "source_parameters",
        )],
        "target_parameters": [list(value) for value in _rows(
            row, "target_parameters",
        )],
    })


def _literal_services(literal_handoff: object | None) -> tuple[object, ...]:
    if literal_handoff is None:
        return ()
    base = _field(literal_handoff, "plan26_handoff", literal_handoff)
    return _rows(base, "services") or _rows(literal_handoff, "services")


def _catalog_bridge_nodes(catalog: object | None) -> tuple[object, ...]:
    if catalog is None:
        return ()
    return _rows(catalog, "bridge_nodes") or _rows(catalog, "decoded_nodes")


def _check_grammar_manifest(
    row: object, *, handoff: object, literal_handoff: object | None,
    catalog: object | None, relative_catalog: object | None = None,
) -> dict[str, object]:
    raw_counts = _rows(row, "role_counts")
    counts = tuple((str(role), int(count)) for role, count in raw_counts)
    _require(counts == tuple(sorted(counts))
             and tuple(role for role, _count in counts)
             == tuple(sorted(_BRIDGE_NODE_ROLES))
             and all(count >= 0 for _role, count in counts),
             "grammar role manifest is incomplete or noncanonical")
    expected = {role: 0 for role in _BRIDGE_NODE_ROLES}
    expected["target_relation"] = len(_rows(handoff, "demands"))
    services = _literal_services(literal_handoff)
    expected["fixed_service"] = len({
        _template_signature(service, "fixed_service") for service in services
    })
    supplier_nodes = (
        *_catalog_bridge_nodes(catalog),
        *_catalog_bridge_nodes(relative_catalog),
    )
    unique_by_role: dict[str, set[str]] = {
        role: set() for role in _SUPPLIER_ROLES if role != "fixed_service"
    }
    for node in supplier_nodes:
        role = str(_field(node, "role"))
        _require(role in unique_by_role,
                 "catalog bridge node has a non-supplier grammar role")
        unique_by_role[role].add(_template_signature(node, role))
    for role, identifiers in unique_by_role.items():
        expected[role] = len(identifiers)
    # Flexible closures are generated from complete typed live states rather
    # than predeclared by either static catalog.  Their finite attempt ledger
    # is therefore the authoritative executable-alphabet source.
    expected["flexible_closure"] = int(_field(
        row, "flexible_nodes_admitted",
    ))
    _require(dict(counts) == expected,
             "grammar role manifest differs from the executable alphabet")
    attempts = tuple((str(reason), int(count)) for reason, count in _rows(
        row, "flexible_attempt_counts",
    ))
    attempt_rows = _rows(row, "flexible_closure_attempts")
    eligible = int(_field(row, "flexible_eligible_states"))
    admitted = int(_field(row, "flexible_nodes_admitted"))
    _require(int(_field(row, "maximum_supplier_nodes")) == MAX_BRIDGE_NODES
             and int(_field(row, "maximum_causal_family_nodes")) == 1
             and int(_field(row, "maximum_zero_relation_nodes")) == 1
             and int(_field(row, "maximum_flexible_closure_nodes")) == 1
             and _field(row, "flexible_closure_last") is True,
             "grammar role restrictions differ from the frozen pilot")
    _require(eligible >= 0 and admitted >= 0 and admitted <= eligible
             and attempts == tuple(sorted(attempts))
             and len({reason for reason, _count in attempts}) == len(attempts)
             and all(reason and count > 0 for reason, count in attempts)
             and sum(count for _reason, count in attempts) == eligible
             and admitted == dict(counts)["flexible_closure"],
             "flexible closure ledger is not complete or canonical")
    from plan28_flexible_records import (
        aggregate_flexible_closure_attempts,
        flexible_attempt_reason_counts,
        verify_flexible_closure_attempt,
    )
    _require(
        attempt_rows == aggregate_flexible_closure_attempts(attempt_rows)
        and all(verify_flexible_closure_attempt(value)
                for value in attempt_rows)
        and attempts == flexible_attempt_reason_counts(attempt_rows)
        and eligible == sum(int(_field(value, "multiplicity"))
                            for value in attempt_rows)
        and admitted == len({
            str(_field(value, "operation_id")) for value in attempt_rows
            if bool(_field(value, "applicable"))
        }),
        "flexible closure attempt rows do not replay their aggregate ledger",
    )
    initial_hits = tuple((str(role), int(count)) for role, count in _rows(
        row, "initial_port_hit_counts",
    ))
    transition_roles = tuple((str(role), int(count)) for role, count in _rows(
        row, "transition_role_counts",
    ))
    expected_roles = tuple(sorted(_SUPPLIER_ROLES))
    _require(
        initial_hits == tuple(sorted(initial_hits))
        and transition_roles == tuple(sorted(transition_roles))
        and tuple(role for role, _count in initial_hits) == expected_roles
        and tuple(role for role, _count in transition_roles) == expected_roles
        and all(count >= 0 for _role, count in initial_hits + transition_roles),
        "grammar search-role accounting is incomplete or noncanonical",
    )
    baseline_ids = {
        str(identifier) for selector in _rows(handoff, "selectors")
        for identifier, _count in _field(selector, "missing_counter", ())
    }
    templates: dict[tuple[str, str], object] = {}
    for role, values in (
        ("fixed_service", services),
        ("decoded_family", tuple(
            value for value in supplier_nodes
            if str(_field(value, "role")) == "decoded_family"
        )),
        ("relative_molecule", tuple(
            value for value in supplier_nodes
            if str(_field(value, "role")) == "relative_molecule"
        )),
        ("zero_relation", tuple(
            value for value in supplier_nodes
            if str(_field(value, "role")) == "zero_relation"
        )),
        ("flexible_closure", tuple(
            value for value in supplier_nodes
            if str(_field(value, "role")) == "flexible_closure"
        )),
    ):
        for value in values:
            templates.setdefault((role, _template_signature(value, role)), value)
    rebuilt_hits = Counter()
    for (role, _signature), value in templates.items():
        operation = _operation_row(value)
        if any(_check_term(witness) in baseline_ids
               for witness in _rows(operation, "produced_terms")):
            rebuilt_hits[role] += 1
    _require(dict(initial_hits) == {
        role: rebuilt_hits[role] for role in expected_roles
    }, "initial port-hit counts differ from the exact frozen demands")
    digest = _stable(_grammar_manifest_payload(row))
    _require(str(_field(row, "manifest_id")) == digest,
             "grammar manifest identity does not bind its role counts")
    return {
        "manifest_id": digest, "role_counts": counts,
        "supplier_nodes": supplier_nodes, "services": services,
        "flexible_eligible_states": eligible,
        "flexible_nodes_admitted": admitted,
    }


def _frontier_payload(row: object) -> dict[str, object]:
    unresolved = _field(row, "unresolved_witness")
    return {
        "schema": "plan28_closest_frontier_v1",
        "selector_id": str(_field(row, "selector_id")),
        "demand_id": str(_field(row, "demand_id")),
        "presentation_id": str(_field(_field(row, "presentation"), "bridge_id")),
        "baseline_missing_counter": [list(value) for value in _field(
            row, "baseline_missing_counter", (),
        )],
        "best_missing_counter": [list(value) for value in _field(
            row, "best_missing_counter", (),
        )],
        "baseline_relation": str(_field(row, "baseline_relation")),
        "guard_vector": [list(value) for value in _field(
            row, "guard_vector", (),
        )],
        "first_failed_gate": str(_field(row, "first_failed_gate")),
        "unresolved_witness_id": (
            None if unresolved is None else str(_field(unresolved, "term_sha256"))
        ),
        "unresolved_direction": _field(row, "unresolved_direction"),
        "unresolved_candidate_count": int(_field(
            row, "unresolved_candidate_count",
        )),
        "deterministic_tie_count": int(_field(
            row, "deterministic_tie_count",
        )),
        "grammar_boundary": bool(_field(row, "grammar_boundary")),
        "search_exit_kind": str(_field(row, "search_exit_kind")),
        "exit_metric": _field(row, "exit_metric"),
        "exit_limit": _field(row, "exit_limit"),
        "exit_observed": _field(row, "exit_observed"),
        "states_generated": int(_field(row, "states_generated")),
        "states_merged": int(_field(row, "states_merged")),
        "states_rejected": int(_field(row, "states_rejected")),
        "states_scheduled": int(_field(row, "states_scheduled")),
        "states_queued": int(_field(row, "states_queued")),
        "rejection_counts": [list(value) for value in _field(
            row, "rejection_counts", (),
        )],
    }


def _supplier_incidence(
    services: Sequence[object], supplier_nodes: Sequence[object],
) -> tuple[Counter[str], Counter[str]]:
    signatures = {}
    for row, role in (
        *((row, "fixed_service") for row in services),
        *((row, str(_field(row, "role"))) for row in supplier_nodes),
    ):
        signature = _template_signature(row, role)
        signatures.setdefault(signature, (row, role))
    producers: Counter[str] = Counter()
    consumers: Counter[str] = Counter()
    for row, _role in signatures.values():
        operation = _operation_row(row)
        producers.update(set(_check_term(term)
                             for term in _rows(operation, "produced_terms")))
        consumers.update(set(_check_term(term)
                             for term in _rows(operation, "required_terms")))
    return producers, consumers


def _expected_unresolved(
    presentation: object, payload: Mapping[str, object],
    producers: Counter[str], consumers: Counter[str],
) -> tuple[object, str, int] | None:
    missing = Counter(dict(_field(presentation, "missing_source_counter", ())))
    witness_by_id = {
        _check_term(term): term
        for term in (
            *_rows(presentation, "external_required_terms"),
            *_rows(presentation, "external_produced_terms"),
        )
    }
    options = []
    for identifier in missing:
        options.append((producers[identifier], identifier, "producer",
                        witness_by_id[identifier]))
    if not missing:
        target_id = _json_term_id(payload, "target_witness")
        r2 = payload.get("r2_witness")
        r2_id = None if r2 is None else _check_term(r2)
        collisions = set(int(value) for value in _rows(
            presentation, "collision_columns",
        ))
        for term in _rows(presentation, "external_produced_terms"):
            identifier = _check_term(term)
            if identifier not in {target_id, r2_id} \
                    and int(_field(term, "column")) in collisions:
                options.append((consumers[identifier], identifier, "consumer", term))
        produced = _term_counter(_rows(presentation, "external_produced_terms"))
        if r2 is not None and not produced[r2_id]:
            options.append((producers[r2_id], r2_id, "producer", r2))
    if not options:
        return None
    count, _identifier, direction, witness = min(options)
    return witness, direction, int(count)


def _check_closest_frontier(
    row: object, *, selector: object, outcome: object,
    selector_by_id: Mapping[str, object],
    demand_payloads: Mapping[str, Mapping[str, object]],
    source: Sequence[object], grammar_manifest: object,
    family_bindings: Mapping[str, tuple[object, _FamilyCheck]],
    decoder_bindings: Mapping[str, tuple[object, _DecoderCheck]],
    dictionary: Sequence[object], producers: Counter[str],
    consumers: Counter[str], atlas: object,
) -> None:
    selector_id = str(_field(selector, "selector_id"))
    demand_id = str(_field(selector, "demand_id"))
    _require(str(_field(row, "selector_id")) == selector_id
             and str(_field(row, "demand_id")) == demand_id,
             "closest frontier changed its selector or demand")
    presentation = _field(row, "presentation")
    _check_bridge(
        presentation, selector_by_id=selector_by_id,
        demand_payloads=demand_payloads, source=source,
        grammar_manifest=grammar_manifest,
        family_bindings=family_bindings,
        decoder_bindings=decoder_bindings, dictionary=dictionary,
    )
    baseline = Counter(dict(_field(selector, "missing_counter", ())))
    declared_baseline = Counter(dict(_field(
        row, "baseline_missing_counter", (),
    )))
    best = Counter(dict(_field(row, "best_missing_counter", ())))
    presentation_best = Counter(dict(_field(
        presentation, "missing_source_counter", (),
    )))
    relation = "equal" if best == baseline else "strict_subcounter"
    _require(declared_baseline == baseline and best == presentation_best
             and not (best - baseline)
             and str(_field(row, "baseline_relation")) == relation,
             "closest frontier does not realize its baseline/best relation")
    payload = demand_payloads[demand_id]
    peak_ceiling = payload.get("peak_ceiling")
    guards = (
        ("source_multiset_complete", not bool(best)),
        ("execution_order_ready", bool(_field(presentation, "execution_ready"))),
        ("target_from_designated_g", bool(_field(presentation, "target_from_g"))),
        ("protected_preserved", bool(_field(presentation, "protected_preserved"))),
        ("anchor_preserved", bool(_field(presentation, "anchor_preserved"))),
        ("resource_unique", not bool(_field(presentation, "resource_reuse"))),
        ("collision_free", not bool(_rows(presentation, "collision_columns"))),
        ("peak_ceiling", peak_ceiling is None or int(_field(
            presentation, "peak_weight",
        )) <= int(peak_ceiling)),
        ("r2_ready", bool(_field(presentation, "r2_ready"))),
    )
    first_failed = next((name for name, passed in guards if not passed),
                        "all_guards_pass")
    _require(tuple(_field(row, "guard_vector", ())) == guards
             and str(_field(row, "first_failed_gate")) == first_failed,
             "closest frontier guard vector is not independently reproduced")
    expected_unresolved = _expected_unresolved(
        presentation, payload, producers, consumers,
    )
    unresolved = _field(row, "unresolved_witness")
    if expected_unresolved is None:
        _require(unresolved is None
                 and _field(row, "unresolved_direction") is None
                 and int(_field(row, "unresolved_candidate_count")) == 0,
                 "closed closest frontier invents an unresolved port")
    else:
        witness, direction, candidate_count = expected_unresolved
        _require(unresolved is not None
                 and _check_term(unresolved) == _check_term(witness)
                 and str(_field(row, "unresolved_direction")) == direction
                 and int(_field(row, "unresolved_candidate_count"))
                 == candidate_count,
                 "closest frontier unresolved incidence is not exact")
    rejection = tuple((str(name), int(count)) for name, count in _field(
        row, "rejection_counts", (),
    ))
    _require(rejection == tuple(sorted(rejection))
             and len({name for name, _count in rejection}) == len(rejection)
             and all(count >= 0 for _name, count in rejection)
             and sum(count for _name, count in rejection)
             == int(_field(row, "states_rejected"))
             and int(_field(row, "states_scheduled"))
             >= int(_field(row, "states_generated"))
             and 0 <= int(_field(row, "states_queued"))
             <= int(_field(row, "states_scheduled")),
             "closest frontier search accounting is not exact")
    exit_kind = str(_field(row, "search_exit_kind"))
    grammar_boundary = bool(_field(row, "grammar_boundary"))
    metric = _field(row, "exit_metric")
    limit = _field(row, "exit_limit")
    observed = _field(row, "exit_observed")
    expected_metric = _RESOURCE_EXIT_METRICS.get(exit_kind)
    _require(metric == expected_metric,
             "closest frontier exit metric does not match its exit kind")
    if expected_metric is None:
        _require(limit is None and observed is None,
                 "scientific frontier exit carries a fake resource bound")
    else:
        _require(type(limit) is int and type(observed) is int
                 and observed >= limit,
                 "resource frontier did not actually reach its declared limit")
        measured = {
            "supplier_nodes": sum(
                str(_field(node, "role")) != "target_relation"
                for node in _rows(presentation, "execution_nodes", "nodes")
            ),
            "scheduled_semantic_states": int(_field(row, "states_scheduled")),
            "elapsed_milliseconds": int(_field(outcome, "elapsed_milliseconds")),
            "peak_rss_bytes": int(_field(outcome, "peak_rss_bytes")),
            "candidate_count": int(_field(row, "unresolved_candidate_count")),
            "retained_presentations": int(_field(
                outcome, "retained_presentation_count",
            )),
            "interface_width": int(_field(presentation, "interface_width", 0)),
        }
        if expected_metric in {
            "scheduled_semantic_states", "elapsed_milliseconds",
            "retained_presentations", "interface_width",
        }:
            _require(observed == measured[expected_metric],
                     "resource exit observation differs from literal evidence")
        elif expected_metric == "peak_rss_bytes":
            _require(observed <= measured[expected_metric]
                     and measured[expected_metric] >= limit,
                     "RSS exit is not bounded by the recorded process peak")
        elif expected_metric == "supplier_nodes":
            # The cap is reached elsewhere in the completely explored demand
            # search; the deterministic closest state may be shallower.  Its
            # literal presentation is a lower bound, while the rejection
            # ledger proves that a depth-cap leaf was actually reached.
            _require(measured[expected_metric] <= observed == limit
                     and dict(rejection).get("bridge_node_limit", 0) > 0,
                     "supplier-depth exit lacks a reached capped leaf")
        elif expected_metric == "candidate_count":
            _require(measured[expected_metric] <= observed
                     and dict(rejection).get(
                         "candidate_transition_limit", 0,
                     ) > 0,
                     "candidate exit lacks a truncated incidence row")
        if exit_kind == "semantic_state_limit":
            _require(limit == int(_field(atlas, "state_limit")),
                     "semantic-state exit differs from the atlas cap")
        if exit_kind == "retained_presentation_limit":
            _require(limit == int(_field(
                atlas, "retained_presentation_limit_per_demand",
            )), "retention exit differs from the atlas cap")
        if exit_kind == "supplier_node_limit":
            _require(limit == int(_field(
                grammar_manifest, "maximum_supplier_nodes",
            )), "supplier-depth exit differs from the grammar cap")
    if grammar_boundary:
        _require(exit_kind == "grammar_hole" and expected_unresolved is not None
                 and int(_field(row, "unresolved_candidate_count")) == 0
                 and str(_field(outcome, "disposition"))
                 == "grammar_hole"
                 and bool(_field(outcome, "finite_incidence_separator")),
                 "no-supplier claim is not isolated as a grammar hole")
    else:
        _require(exit_kind != "grammar_hole"
                 and not bool(_field(outcome, "finite_incidence_separator")),
                 "non-grammar frontier claims a finite-incidence separator")
    if str(_field(outcome, "disposition")) == "budget_exhausted":
        _require(exit_kind in _RESOURCE_EXIT_KINDS,
                 "grammar or scientific frontier was mislabeled resource exhaustion")
    _require(int(_field(row, "deterministic_tie_count")) >= 1,
             "closest-frontier deterministic tie count is empty")
    _require(str(_field(row, "frontier_id")) == _stable(_frontier_payload(row)),
             "closest frontier identity does not bind its literal evidence")


def _outcome_payload(row: object) -> dict[str, object]:
    return {
        "schema": "plan28_bridge_outcome_v2",
        "selector_id": str(_field(row, "selector_id")),
        "lift_id": str(_field(row, "lift_id")),
        "demand_id": str(_field(row, "demand_id")),
        "disposition": str(_field(row, "disposition")),
        "reason": str(_field(row, "reason")),
        "bridge_ids": list(_rows(row, "bridge_ids")),
        "closest_frontier_id": str(_field(row, "closest_frontier_id")),
        "best_missing_counter": [list(value) for value in _field(
            row, "best_missing_counter", (),
        )],
        "represented_service_count": int(_field(
            row, "represented_service_count", 0,
        )),
        "represented_service_ids_sha256": str(_field(
            row, "represented_service_ids_sha256",
        )),
        "strictly_improves_entire_stratum": bool(_field(
            row, "strictly_improves_entire_stratum",
        )),
        "target_on_exceptional_divisor": bool(_field(
            row, "target_on_exceptional_divisor",
        )),
        "family_wide_cokernel_separator": bool(_field(
            row, "family_wide_cokernel_separator",
        )),
        "finite_incidence_separator": bool(_field(
            row, "finite_incidence_separator",
        )),
        "interface_width": _field(row, "interface_width"),
        "states_generated": int(_field(row, "states_generated", 0)),
        "states_merged": int(_field(row, "states_merged", 0)),
        "states_rejected": int(_field(row, "states_rejected", 0)),
        "states_scheduled": int(_field(row, "states_scheduled", 0)),
        "states_queued": int(_field(row, "states_queued", 0)),
        "rejection_counts": [list(value) for value in _field(
            row, "rejection_counts", (),
        )],
        "retained_presentation_count": int(_field(
            row, "retained_presentation_count", 0,
        )),
        "retention_exhausted": bool(_field(row, "retention_exhausted", False)),
        "elapsed_milliseconds": int(_field(row, "elapsed_milliseconds", 0)),
        "peak_rss_bytes": int(_field(row, "peak_rss_bytes", 0)),
    }


def _strict_subcounter(candidate: Counter[str], baseline: Counter[str]) -> bool:
    return bool(baseline and candidate != baseline and not (candidate - baseline))


def _check_outcome(
    row: object, selector: object, bridges: Mapping[str, object],
    service_ids: Sequence[str], frontier: object,
) -> None:
    _require(str(_field(row, "selector_id")) == str(_field(selector, "selector_id"))
             and str(_field(row, "lift_id")) == str(_field(selector, "lift_id"))
             and str(_field(row, "demand_id")) == str(_field(selector, "demand_id")),
             "bridge outcome changed its selector/lift/demand incidence")
    bridge_ids = _rows(row, "bridge_ids")
    _require(bridge_ids == tuple(sorted(set(bridge_ids)))
             and all(identifier in bridges
                     and _field(row, "selector_id") in _rows(
                         bridges[identifier], "selector_ids",
                     ) for identifier in bridge_ids),
             "bridge outcome names an absent or unrelated presentation")
    baseline = Counter(dict(_field(selector, "missing_counter", ())))
    best = Counter(dict(_field(row, "best_missing_counter", ())))
    _require(not (best - baseline),
             "outcome best missing interface is not within its baseline")
    _require(str(_field(row, "closest_frontier_id"))
             == str(_field(frontier, "frontier_id"))
             and best == Counter(dict(_field(
                 frontier, "best_missing_counter", (),
             ))),
             "outcome is not bound to its closest literal frontier")
    selected_strict = tuple(
        bridge for identifier in bridge_ids if _strict_subcounter(
            Counter(dict(_field((bridge := bridges[identifier]),
                                "missing_source_counter", ()))), baseline,
        ) and bool(_field(bridge, "target_from_g"))
        and bool(_field(bridge, "protected_preserved"))
        and bool(_field(bridge, "anchor_preserved"))
        and not bool(_field(bridge, "resource_reuse"))
        and not _rows(bridge, "collision_columns")
    )
    exact = any(bool(_field(bridges[identifier], "source_ready"))
                and bool(_field(bridges[identifier], "execution_ready"))
                and bool(_field(bridges[identifier], "r2_ready"))
                and not _rows(bridges[identifier], "collision_columns")
                and not bool(_field(bridges[identifier], "resource_reuse"))
                for identifier in bridge_ids)
    scope = str(_field(selector, "scope"))
    bitmap = bytes(_field(selector, "membership_bitmap"))
    members = tuple(service_ids[ordinal] for ordinal in range(len(service_ids))
                    if bitmap[ordinal // 8] & (1 << (ordinal % 8)))
    represented = tuple(sorted({
        identifier for bridge in selected_strict
        for node in _rows(bridge, "execution_nodes", "nodes")
        for identifier in _rows(node, "represented_service_ids")
        if identifier in set(members)
    }))
    retention_exhausted = bool(_field(row, "retention_exhausted", False))
    full = bool(not retention_exhausted and selected_strict and (
        scope == "identity" or set(represented) == set(members)
        or any(not any(_rows(node, "represented_service_ids")
                       for node in _rows(bridge, "execution_nodes", "nodes")
                       if str(_field(node, "role")) != "target_relation")
               for bridge in selected_strict)
    ))
    _require(bool(_field(row, "strictly_improves_entire_stratum")) == full,
             "outcome full-stratum improvement claim changed")
    represented_count = int(_field(row, "represented_service_count", 0))
    if full:
        expected_count = 1 if scope == "identity" else len(members)
        expected_ids = () if scope == "identity" else members
        _require(represented_count == expected_count
                 and _field(row, "represented_service_ids_sha256")
                 == _stable(tuple(sorted(expected_ids))),
                 "full-stratum outcome has incorrect represented membership")
    elif represented:
        _require(represented_count == len(represented)
                 and _field(row, "represented_service_ids_sha256")
                 == _stable(represented),
                 "partial outcome has incorrect represented membership")
    else:
        _require(represented_count == 0
                 and _field(row, "represented_service_ids_sha256") == _stable(()),
                 "empty outcome has nonempty represented membership")
    disposition = str(_field(row, "disposition"))
    exceptional = bool(_field(row, "target_on_exceptional_divisor"))
    separator = bool(_field(row, "family_wide_cokernel_separator"))
    finite_separator = bool(_field(row, "finite_incidence_separator"))
    width = _field(row, "interface_width")
    resource_exit = str(_field(frontier, "search_exit_kind")) \
        in _RESOURCE_EXIT_KINDS
    expected = (
        "budget_exhausted" if retention_exhausted else
        "exact_bridge" if exact else
        "strict_improvement" if selected_strict else
        "grammar_hole" if finite_separator else
        "algebraic_deficiency" if exceptional or separator else
        "interface_width_exit" if width is not None and int(width) > MAX_PIVOT_WIDTH else
        "budget_exhausted" if resource_exit else
        "algebraic_deficiency"
    )
    _require(disposition == expected and bool(str(_field(row, "reason", ""))),
             "bridge outcome disposition is not implied by its inner evidence")
    _require(int(_field(row, "retained_presentation_count", 0)) >= len(bridge_ids)
             and (not retention_exhausted or disposition == "budget_exhausted"),
             "outcome retention accounting is inconsistent")
    for name in (
        "states_generated", "states_merged", "states_rejected",
        "states_scheduled", "states_queued", "rejection_counts",
    ):
        _require(_field(row, name) == _field(frontier, name),
                 f"outcome {name} differs from its closest frontier")
    _require(_field(row, "outcome_id") == _stable(_outcome_payload(row)),
             "bridge outcome identity does not bind its evidence")


def _atlas_payload(row: object) -> dict[str, object]:
    return {
        "schema": "plan28_bridge_atlas_v2",
        "handoff_id": str(_field(row, "handoff_id")),
        "bridge_ids": [str(_field(value, "bridge_id"))
                       for value in _rows(row, "bridges")],
        "outcome_ids": [str(_field(value, "outcome_id"))
                        for value in _rows(row, "outcomes")],
        "closest_frontier_ids": [str(_field(value, "frontier_id"))
                                 for value in _rows(row, "closest_frontiers")],
        "grammar_manifest_id": str(_field(
            _field(row, "grammar_manifest"), "manifest_id",
        )),
        "selector_count": int(_field(row, "selector_count")),
        "state_limit": int(_field(row, "state_limit")),
        "retained_presentation_limit_per_demand": int(_field(
            row, "retained_presentation_limit_per_demand", 0,
        )),
        "complete": bool(_field(row, "complete")),
    }


def check_bridge_atlas(
    handoff: object, atlas: object, *, literal_handoff: object | None = None,
    catalog: object | None = None,
    catalog_check: Mapping[str, object] | None = None,
    relative_catalog: object | None = None,
) -> dict[str, object]:
    """Validate every one of the 75 outcomes and each retained exact bridge."""

    try:
        selectors = _rows(handoff, "selectors")
        selector_by_id = {str(_field(row, "selector_id")): row
                          for row in selectors}
        _require(len(selector_by_id) == EXPECTED_SELECTOR_COUNT,
                 "checker did not receive 75 distinct frozen selectors")
        bridges = _rows(atlas, "bridges")
        outcomes = _rows(atlas, "outcomes")
        bridge_by_id = {str(_field(row, "bridge_id")): row for row in bridges}
        _require(len(bridge_by_id) == len(bridges),
                 "bridge atlas repeats a bridge identity")
        source = _literal_source(literal_handoff)
        frontiers = _rows(atlas, "closest_frontiers")
        _require(source,
                 "frontier checking requires an injected literal handoff")
        if catalog_check is None:
            _require(catalog is not None,
                     "frontier checking requires the checked grammar catalog")
            catalog_check = check_port_catalog(catalog)
        family_bindings = _field(catalog_check, "family_bindings", {})
        decoder_bindings = _field(catalog_check, "decoder_bindings", {})
        dictionary = _field(catalog_check, "dictionary", ())
        payloads = _demand_payloads(handoff)
        grammar = _field(atlas, "grammar_manifest")
        grammar_result = _check_grammar_manifest(
            grammar, handoff=handoff, literal_handoff=literal_handoff,
            catalog=catalog, relative_catalog=relative_catalog,
        )
        observed_flexible_nodes = {
            str(_field(node, "node_id"))
            for presentation in (
                *bridges,
                *(_field(frontier, "presentation") for frontier in frontiers),
            )
            for node in _rows(presentation, "execution_nodes", "nodes")
            if str(_field(node, "role")) == "flexible_closure"
        }
        _require(len(observed_flexible_nodes)
                 <= int(grammar_result["flexible_nodes_admitted"])
                 and (int(grammar_result["flexible_nodes_admitted"]) != 0
                      or not observed_flexible_nodes),
                 "bridge rows contain an unreported flexible closure")
        for bridge in bridges:
            _check_bridge(bridge, selector_by_id=selector_by_id,
                          demand_payloads=payloads, source=source,
                          grammar_manifest=grammar,
                          family_bindings=family_bindings,
                          decoder_bindings=decoder_bindings,
                          dictionary=dictionary)
        outcome_by_selector = {
            str(_field(row, "selector_id")): row for row in outcomes
        }
        _require(len(outcomes) == EXPECTED_SELECTOR_COUNT
                 and set(outcome_by_selector) == set(selector_by_id),
                 "bridge atlas lacks exactly one outcome for every selector")
        frontier_by_selector = {
            str(_field(row, "selector_id")): row for row in frontiers
        }
        _require(len(frontiers) == EXPECTED_SELECTOR_COUNT
                 and set(frontier_by_selector) == set(selector_by_id),
                 "bridge atlas lacks exactly one closest frontier per selector")
        producers, consumers = _supplier_incidence(
            grammar_result["services"], grammar_result["supplier_nodes"],
        )
        for selector_id, selector in selector_by_id.items():
            frontier = frontier_by_selector[selector_id]
            outcome = outcome_by_selector[selector_id]
            _check_closest_frontier(
                frontier, selector=selector, outcome=outcome,
                selector_by_id=selector_by_id, demand_payloads=payloads,
                source=source, grammar_manifest=grammar,
                family_bindings=family_bindings,
                decoder_bindings=decoder_bindings, dictionary=dictionary,
                producers=producers, consumers=consumers, atlas=atlas,
            )
            _check_outcome(outcome_by_selector[selector_id], selector,
                           bridge_by_id, _rows(handoff, "service_ids"),
                           frontier)
        _require(str(_field(atlas, "handoff_id")) == str(_field(handoff, "handoff_id"))
                 and int(_field(atlas, "selector_count")) == EXPECTED_SELECTOR_COUNT
                 and 0 < int(_field(atlas, "state_limit")) <= MAX_LIVE_STATES
                 and int(_field(atlas, "retained_presentation_limit_per_demand", 0)) > 0
                 and _field(atlas, "complete") is True,
                 "bridge atlas lost its bounded complete handoff binding")
        _require(_field(atlas, "atlas_id") == _stable(_atlas_payload(atlas)),
                 "bridge atlas identity does not bind its rows")
        return {
            "atlas_id": str(_field(atlas, "atlas_id")),
            "bridge_count": len(bridges), "outcome_count": len(outcomes),
            "frontier_count": len(frontiers),
            "grammar_manifest_id": grammar_result["manifest_id"],
            "source_ready_count": sum(bool(_field(row, "source_ready"))
                                      for row in bridges),
        }
    except Plan28CheckError:
        raise
    except Exception as error:
        raise Plan28CheckError(f"bridge atlas reconstruction failed: {error}") from error


def _check_occurrence(row: object) -> str:
    witness = _field(row, "witness")
    _check_term(witness)
    owners = tuple(_field(row, "owners", ()))
    parents = tuple(_field(row, "parent_occurrence_ids", ()))
    upstream = _field(row, "upstream_occurrence_id")
    _require(owners == tuple(sorted(set(owners))) and owners
             and parents == tuple(sorted(set(parents)))
             and all(_valid_id(value) for value in parents)
             and (upstream is None or _valid_id(upstream)),
             "grounded occurrence lost owners or causal parents")
    payload = {
        "schema": "plan26_grounded_occurrence_v1",
        "witness": _term_data(witness), "owners": list(owners),
        "origin": str(_field(row, "origin")),
        "producer_id": str(_field(row, "producer_id")),
        "parent_occurrence_ids": list(parents),
        "upstream_occurrence_id": upstream,
        "ordinal": int(_field(row, "ordinal")),
    }
    identifier = str(_field(row, "occurrence_id"))
    _require(identifier == _stable(payload),
             "grounded occurrence identity does not bind its inner witness")
    return identifier


def _check_state(row: object) -> None:
    occurrences = _rows(row, "occurrences")
    occurrence_ids = tuple(_check_occurrence(value) for value in occurrences)
    _require(len(set(occurrence_ids)) == len(occurrences),
             "grounding state repeats an occurrence")
    current = _sum_terms(_field(value, "witness") for value in occurrences)
    source = tuple(tuple(value) for value in _field(
        row, "source_tensor_entries", (),
    ))
    claimed_current = tuple(tuple(value) for value in _field(
        row, "current_tensor_entries", (),
    ))
    _require(current == claimed_current == source,
             "grounding state fails exact tensor preservation")
    remaining = tuple(_field(row, "remaining_resources", ()))
    used = tuple(_field(row, "used_resources", ()))
    _require(remaining == tuple(sorted(set(remaining)))
             and used == tuple(sorted(set(used)))
             and not set(remaining) & set(used),
             "grounding state resource partition is malformed")
    owner_rows = sorted((
        str(_field(value, "occurrence_id")),
        str(_field(_field(value, "witness"), "term_sha256")),
        list(_field(value, "owners", ())),
    ) for value in occurrences)
    trace_payload = {
        "schema": "plan26_coordinate_trace_v1",
        "source_future_id": str(_field(row, "source_future_id")),
        "source_state_id": str(_field(row, "source_state_id")),
        "core_id": str(_field(row, "core_id")),
        "lane": str(_field(row, "lane")),
        "boundary_entries": [list(value) for value in _field(
            row, "boundary_entries", (),
        )],
        "goal_pairs": [list(value) for value in _field(row, "goal_pairs", ())],
        "tensor_entries": [list(value) for value in current],
        "owner_occurrences": owner_rows,
    }
    trace = _stable(trace_payload)
    _require(str(_field(row, "coordinate_trace_id")) == trace,
             "coordinate trace identity changed")
    payload = {
        "schema": "plan26_grounding_state_v1",
        "occurrence_ids": list(occurrence_ids),
        "formal_discharged": bool(_field(row, "formal_discharged")),
        "remaining_resources": list(remaining),
        "used_resources": list(used),
        "peak_weight": int(_field(row, "peak_weight")),
        "path_ids": list(_field(row, "path_ids", ())),
        "coordinate_trace_id": trace,
    }
    _require(str(_field(row, "state_id")) == _stable(payload),
             "grounding state identity does not bind its occurrences")


def _stage_data(row: object) -> dict[str, object]:
    return {
        "name": str(_field(row, "name")),
        "operation_id": str(_field(row, "operation_id")),
        "before_state_id": str(_field(row, "before_state_id")),
        "after_state_id": _field(row, "after_state_id"),
        "consumed_occurrence_ids": list(_field(
            row, "consumed_occurrence_ids", (),
        )),
        "produced_occurrence_ids": list(_field(
            row, "produced_occurrence_ids", (),
        )),
        "missing_witness_ids": list(_field(row, "missing_witness_ids", ())),
        "collision_columns": list(_field(row, "collision_columns", ())),
        "reason": str(_field(row, "reason")),
        "canceled_occurrence_pairs": [list(value) for value in _field(
            row, "canceled_occurrence_pairs", (),
        )],
        "produced_owner_assignments": [[
            occurrence, list(owners), list(parents)
        ] for occurrence, owners, parents in _field(
            row, "produced_owner_assignments", (),
        )],
        "attempted_frontier": [
            _occurrence_data(value) for value in _field(
                row, "attempted_frontier", (),
            )
        ],
    }


def _occurrence_data(row: object) -> dict[str, object]:
    _check_occurrence(row)
    return {
        "witness": _term_data(_field(row, "witness")),
        "owners": list(_field(row, "owners", ())),
        "origin": str(_field(row, "origin")),
        "producer_id": str(_field(row, "producer_id")),
        "parent_occurrence_ids": list(_field(row, "parent_occurrence_ids", ())),
        "upstream_occurrence_id": _field(row, "upstream_occurrence_id"),
        "ordinal": int(_field(row, "ordinal")),
        "occurrence_id": str(_field(row, "occurrence_id")),
    }


def _prefix_payload(row: object) -> dict[str, object]:
    checkpoint = _field(row, "checkpoint")
    return {
        "schema": "plan28_prefix_replay_v1",
        "bridge_id": str(_field(row, "bridge_id")),
        "presentation_id": str(_field(row, "presentation_id")),
        "relation_id": str(_field(row, "relation_id")),
        "demand_id": str(_field(row, "demand_id")),
        "authority": str(_field(row, "authority")),
        "source_ready": bool(_field(row, "source_ready")),
        "occurrence_applicable": bool(_field(row, "occurrence_applicable")),
        "materialized": bool(_field(row, "materialized")),
        "collapsed_boundary_ready": bool(_field(row, "collapsed_boundary_ready")),
        "first_failure": _field(row, "first_failure"),
        "target_occurrence_id": _field(row, "target_occurrence_id"),
        "protected_m_preserved": bool(_field(row, "protected_m_preserved")),
        "anchor_preserved": bool(_field(row, "anchor_preserved")),
        "collision_columns": list(_field(row, "collision_columns", ())),
        "supplier_resource_ids": list(_field(row, "supplier_resource_ids", ())),
        "stage_ids": [_stage_data(value) for value in _rows(row, "stages")],
        "checkpoint_state_id": None if checkpoint is None else str(_field(
            checkpoint, "state_id",
        )),
    }


def _check_prefix(row: object, bridge: object) -> None:
    _require(str(_field(row, "bridge_id")) == str(_field(bridge, "bridge_id"))
             == str(_field(row, "presentation_id"))
             and str(_field(row, "relation_id")) == str(_field(bridge, "relation_id"))
             and str(_field(row, "demand_id")) == str(_field(bridge, "demand_id"))
             and str(_field(row, "authority")) == "sequential_bounded_bridge",
             "prefix replay changed its bridge authority or incidence")
    stages = _rows(row, "stages")
    if stages:
        _require(tuple(str(_field(stage, "operation_id")) for stage in stages)
                 == tuple(str(value) for value in _rows(
                     bridge, "execution_order", "order",
                 )), "prefix stage order differs from the bridge execution order")
        for left, right in zip(stages, stages[1:]):
            _require(_field(left, "after_state_id") == _field(right, "before_state_id"),
                     "prefix stage state chain is broken")
    checkpoint = _field(row, "checkpoint")
    if checkpoint is not None:
        _check_state(checkpoint)
    materialized = bool(_field(row, "materialized"))
    applicable = bool(_field(row, "occurrence_applicable"))
    source_ready = bool(_field(row, "source_ready"))
    _require(not materialized or (
        source_ready and applicable and checkpoint is not None
        and bool(_field(row, "protected_m_preserved"))
        and bool(_field(row, "anchor_preserved"))
        and not _field(row, "collision_columns", ())
    ), "materialized prefix lost an occurrence-level gate")
    if materialized:
        target_id = str(_field(row, "target_occurrence_id"))
        occurrences = tuple(value for value in _rows(checkpoint, "occurrences")
                            if str(_field(value, "occurrence_id")) == target_id)
        _require(len(occurrences) == 1
                 and str(_field(occurrences[0], "producer_id"))
                 == str(_field(bridge, "relation_id")),
                 "materialized target lost designated G provenance")
    _require(str(_field(row, "replay_id")) == _stable(_prefix_payload(row)),
             "prefix replay identity does not bind its inner stages")


def _continuation_payload(row: object) -> dict[str, object]:
    final_state = _field(row, "final_state")
    values = {
        "presentation_replay_id": str(_field(row, "presentation_replay_id")),
        "presentation_id": str(_field(row, "presentation_id")),
        "authority": str(_field(row, "authority")),
        "context_id": str(_field(row, "context_id")),
        "k4_committed": bool(_field(row, "k4_committed")),
        "coordinate_success": bool(_field(row, "coordinate_success")),
        "first_failure": _field(row, "first_failure"),
        "stage_ids": [_stage_data(value) for value in _rows(row, "stages")],
        "final_state_id": None if final_state is None else str(_field(
            final_state, "state_id",
        )),
    }
    return {"schema": "plan27_continuation_replay_v1", **values}


def _check_continuation(row: object, prefix_ids: set[str], bridge_id: str) -> None:
    _require(str(_field(row, "presentation_replay_id")) in prefix_ids
             and str(_field(row, "presentation_id")) == bridge_id
             and str(_field(row, "authority")) == "sequential_bounded_bridge",
             "continuation lost its bounded prefix authority")
    stages = _rows(row, "stages")
    _require(not stages or str(_field(stages[0], "name")) == "collapsed_k4",
             "continuation did not begin at collapsed K4")
    for left, right in zip(stages, stages[1:]):
        _require(_field(left, "after_state_id") == _field(right, "before_state_id"),
                 "continuation stage state chain is broken")
    final_state = _field(row, "final_state")
    if final_state is not None:
        _check_state(final_state)
        if stages and _field(stages[-1], "after_state_id") is not None:
            _require(_field(stages[-1], "after_state_id") == _field(final_state, "state_id"),
                     "continuation final state differs from its stage chain")
    if bool(_field(row, "coordinate_success")):
        _require(bool(_field(row, "k4_committed")) and final_state is not None
                 and not _rows(final_state, "remaining_resources")
                 and tuple(_field(final_state, "current_tensor_entries", ()))
                 == tuple(_field(final_state, "source_tensor_entries", ())),
                 "successful continuation fails its exact coordinate gate")
    identifier = str(_field(row, "continuation_id"))
    _require(identifier == _stable(_continuation_payload(row)),
             "continuation identity does not bind its inner stages")


def check_replays(
    bridge_atlas: object, replays: Sequence[object],
) -> dict[str, object]:
    """Validate every retained replay atlas without touching Plan-27 tables."""

    try:
        bridges = {str(_field(row, "bridge_id")): row
                   for row in _rows(bridge_atlas, "bridges")}
        replay_by_bridge = {str(_field(row, "bridge_id")): row for row in replays}
        _require(len(replay_by_bridge) == len(replays)
                 and set(replay_by_bridge) <= set(bridges),
                 "replay atlas is duplicated or names an absent bridge")
        source_ready = {identifier for identifier, bridge in bridges.items()
                        if bool(_field(bridge, "source_ready"))}
        _require(source_ready <= set(replay_by_bridge),
                 "a source-ready bridge has no direct replay")
        materialized_ids = set()
        success_ids = set()
        for bridge_id, replay in replay_by_bridge.items():
            prefixes = _rows(replay, "prefixes", "prefix_replays")
            _require(prefixes, "retained bridge replay has no prefix result")
            for prefix in prefixes:
                _check_prefix(prefix, bridges[bridge_id])
            prefix_ids = {str(_field(prefix, "replay_id")) for prefix in prefixes}
            continuations = _rows(replay, "continuations")
            for continuation in continuations:
                _check_continuation(continuation, prefix_ids, bridge_id)
            if any(bool(_field(prefix, "materialized")) for prefix in prefixes):
                materialized_ids.add(bridge_id)
            successes = tuple(value for value in continuations
                              if bool(_field(value, "coordinate_success")))
            if successes:
                success_ids.add(bridge_id)
            source_is_m3 = bool(_field(replay, "source_tensor_is_m3"))
            all_729 = all(
                _field(value, "final_state") is not None
                and tuple(_field(_field(value, "final_state"),
                                 "current_tensor_entries", ()))
                == tuple(_field(_field(value, "final_state"),
                                "source_tensor_entries", ()))
                for value in successes
            )
            if source_is_m3 and successes:
                from brent import matrix_multiplication_target
                from exact_linalg import Z
                from plan14_records import flatten_tensor_entries
                from tensor_scheme import MatrixFormat
                target = flatten_tensor_entries(matrix_multiplication_target(
                    MatrixFormat(3, 3, 3), Z,
                ).tensor)
                all_729 &= all(tuple(_field(
                    _field(value, "final_state"), "current_tensor_entries", (),
                )) == target for value in successes)
            _require(bool(_field(replay, "all_coordinate_successes_replay_729"))
                     == bool(all_729),
                     "bridge replay atlas has an incorrect 729-coordinate claim")
            payload = {
                "schema": "plan28_bridge_replay_atlas_v1",
                "bridge_id": bridge_id,
                "prefix_ids": [str(_field(value, "replay_id")) for value in prefixes],
                "continuation_ids": [str(_field(value, "continuation_id"))
                                     for value in continuations],
                "source_tensor_is_m3": source_is_m3,
                "all_coordinate_successes_replay_729": bool(all_729),
                "branch_exhausted": bool(_field(replay, "branch_exhausted")),
            }
            _require(str(_field(replay, "replay_atlas_id")) == _stable(payload),
                     "bridge replay atlas identity does not bind its rows")
        return {
            "replay_count": len(replays),
            "materialized_bridge_ids": tuple(sorted(materialized_ids)),
            "complete_route_bridge_ids": tuple(sorted(success_ids)),
        }
    except Plan28CheckError:
        raise
    except Exception as error:
        raise Plan28CheckError(f"bridge replay reconstruction failed: {error}") from error


# ---------------------------------------------------------------------------
# Filtered chart and exact ambiguity reconstruction


def _walk_dag(dag: object) -> tuple[tuple[str, ...], int]:
    _require(isinstance(dag, (tuple, list)) and dag,
             "chart derivation DAG is malformed")
    if dag[0] == "terminal":
        _require(len(dag) == 2 and _valid_id(dag[1]),
                 "chart terminal has no bridge identity")
        return (str(dag[1]),), 1
    _require(dag[0] == "disjoint_add" and len(dag) == 3,
             "chart derivation uses an undeclared production")
    left, left_depth = _walk_dag(dag[1])
    right, right_depth = _walk_dag(dag[2])
    return tuple(sorted(left + right)), 1 + max(left_depth, right_depth)


def _preimage_payload(row: object) -> dict[str, object]:
    presentations = tuple(_field(row, "presentation_ids", ()))
    dag = _field(row, "derivation_dag")
    return {
        "schema": "plan28_chart_preimage_v1",
        "presentations": list(presentations), "dag": dag,
    }


def _expanded_bridge_fields(
    presentation_ids: Sequence[str], bridges: Mapping[str, object],
) -> dict[str, object]:
    rows = tuple(bridges[identifier] for identifier in presentation_ids)
    demands = tuple(sorted({str(_field(row, "demand_id")) for row in rows}))
    _require(len(demands) == len(rows),
             "chart preimage reuses one consumed demand")
    required = Counter(_check_term(term) for row in rows
                       for term in _rows(row, "external_required_terms"))
    produced = Counter(_check_term(term) for row in rows
                       for term in _rows(row, "external_produced_terms"))
    return {
        "demands": demands,
        "required": tuple(sorted(required.items())),
        "produced": tuple(sorted(produced.items())),
        "interface": "+".join(sorted(
            f"d602:{str(_field(row, 'demand_id'))}" for row in rows
        )),
        "deficit": sum(len(_rows(row, "external_required_terms"))
                       - len(_rows(row, "external_produced_terms"))
                       for row in rows),
        "columns": tuple(sorted({int(_field(term, "column")) for row in rows
                                 for term in (*_rows(row, "external_required_terms"),
                                              *_rows(row, "external_produced_terms"))})),
        "resources": tuple(sorted({identifier for row in rows
                                   for identifier in _rows(row, "resource_ids")})),
        "collisions": tuple(sorted({column for row in rows
                                    for column in _rows(row, "collision_columns")})),
        "side_data": tuple(sorted({identifier for row in rows for identifier in _rows(
            row, "decoded_side_data_ids",
        )})),
        "bag": tuple(sorted(identifier for row in rows
                            for identifier in _rows(row, "unresolved_bag"))),
        "provenance": tuple(sorted({str(_field(row, "relation_id")) for row in rows})),
    }


def _item_key_payload(row: object) -> dict[str, object]:
    abstract = (
        tuple(_field(row, "consumed_demands", ())),
        tuple(_field(row, "required_counter", ())),
        tuple(_field(row, "produced_counter", ())),
        str(_field(row, "interface_type")), int(_field(row, "deficit")),
        tuple(_field(row, "recovered_side_data_ids", ())),
        tuple(_field(row, "decoder_bag", ())),
    )
    applicable = abstract + (
        tuple(_field(row, "occupied_columns", ())),
        tuple(_field(row, "resource_ids", ())),
        tuple(_field(row, "collision_columns", ())),
        tuple(_field(row, "owner_state", ())),
        tuple(_field(row, "target_provenance_ids", ())),
    )
    return {
        "schema": "plan28_filtered_chart_item_v1",
        "view": "applicable" if bool(_field(row, "applicable")) else "abstract",
        "key": repr(applicable if bool(_field(row, "applicable")) else abstract),
    }


def _prefix_context(prefix: object) -> dict[str, object]:
    state = _field(prefix, "checkpoint")
    occurrences = _rows(state, "occurrences")
    return {
        "columns": tuple(sorted({int(_field(_field(row, "witness"), "column"))
                                 for row in occurrences})),
        "resources": tuple(sorted(_field(prefix, "supplier_resource_ids", ()))),
        "collisions": tuple(sorted(_field(prefix, "collision_columns", ()))),
        "owners": tuple(sorted((
            str(_field(row, "occurrence_id")),
            str(_field(_field(row, "witness"), "term_sha256")),
            tuple(sorted(_field(row, "owners", ()))),
            tuple(sorted(_field(row, "parent_occurrence_ids", ()))),
        ) for row in occurrences)),
        "provenance": tuple(sorted({str(_field(row, "producer_id"))
                                    for row in occurrences
                                    if str(_field(row, "occurrence_id"))
                                    == str(_field(prefix, "target_occurrence_id"))})),
    }


def _applicable_contexts(
    presentation_ids: Sequence[str], replay_by_bridge: Mapping[str, object],
    *, cap: int,
) -> set[tuple[object, ...]]:
    states = {((), (), (), (), ())}
    for identifier in presentation_ids:
        replay = replay_by_bridge.get(identifier)
        _require(replay is not None,
                 "applicable chart preimage has no bridge replay")
        contexts = tuple(_prefix_context(prefix) for prefix in _rows(
            replay, "prefixes", "prefix_replays",
        ) if bool(_field(prefix, "materialized"))
            and _field(prefix, "checkpoint") is not None)
        _require(contexts, "applicable chart preimage has no materialized prefix")
        next_states = set()
        for columns, resources, collisions, owners, provenance in states:
            for context in contexts:
                if (set(resources) & set(context["resources"])
                        or set(columns) & set(context["columns"])
                        or {value[0] for value in owners}
                        & {value[0] for value in context["owners"]}):
                    continue
                next_states.add((
                    tuple(sorted(set(columns) | set(context["columns"]))),
                    tuple(sorted(set(resources) | set(context["resources"]))),
                    tuple(sorted(set(collisions) | set(context["collisions"]))),
                    tuple(sorted(owners + context["owners"])),
                    tuple(sorted(set(provenance) | set(context["provenance"]))),
                ))
                _require(len(next_states) <= cap,
                         "applicable context reconstruction exceeds chart cap")
        states = next_states
    return states


def _check_chart_item(
    row: object, bridges: Mapping[str, object],
    replay_by_bridge: Mapping[str, object], *, state_limit: int,
) -> None:
    preimages = _rows(row, "preimages")
    _require(preimages, "chart item has no expanded preimage")
    depths = []
    reference = None
    contexts = set()
    abstract_columns: set[int] = set()
    abstract_resources: set[str] = set()
    abstract_collisions: set[int] = set()
    abstract_provenance: set[str] = set()
    for preimage in preimages:
        presentation_ids = tuple(_field(preimage, "presentation_ids", ()))
        leaves, depth = _walk_dag(_field(preimage, "derivation_dag"))
        _require(presentation_ids == tuple(sorted(presentation_ids)) == leaves
                 and all(identifier in bridges for identifier in presentation_ids),
                 "chart preimage DAG differs from its expanded presentations")
        _require(str(_field(preimage, "preimage_id"))
                 == _stable(_preimage_payload(preimage)),
                 "chart preimage identity does not bind its derivation")
        fields = _expanded_bridge_fields(presentation_ids, bridges)
        if reference is None:
            reference = fields
        else:
            for name in ("demands", "required", "produced", "interface",
                         "deficit", "side_data", "bag"):
                _require(fields[name] == reference[name],
                         "merged chart preimages do not share an exact state")
        depths.append(depth)
        abstract_columns.update(fields["columns"])
        abstract_resources.update(fields["resources"])
        abstract_collisions.update(fields["collisions"])
        abstract_provenance.update(fields["provenance"])
        if bool(_field(row, "applicable")):
            contexts.update(_applicable_contexts(
                presentation_ids, replay_by_bridge, cap=state_limit,
            ))
    assert reference is not None
    _require(tuple(_field(row, "consumed_demands", ())) == reference["demands"]
             and tuple(_field(row, "required_counter", ())) == reference["required"]
             and tuple(_field(row, "produced_counter", ())) == reference["produced"]
             and str(_field(row, "interface_type")) == reference["interface"]
             and int(_field(row, "deficit")) == reference["deficit"]
             and tuple(_field(row, "recovered_side_data_ids", ()))
             == reference["side_data"]
             and tuple(_field(row, "decoder_bag", ())) == reference["bag"]
             and int(_field(row, "depth")) == min(depths),
             "chart item fields do not reconstruct from its preimages")
    if bool(_field(row, "applicable")):
        key = (
            tuple(_field(row, "occupied_columns", ())),
            tuple(_field(row, "resource_ids", ())),
            tuple(_field(row, "collision_columns", ())),
            tuple(_field(row, "owner_state", ())),
            tuple(_field(row, "target_provenance_ids", ())),
        )
        _require(key in contexts,
                 "applicable chart context has no literal replay preimage")
    else:
        _require(tuple(_field(row, "occupied_columns", ()))
                 == tuple(sorted(abstract_columns))
                 and tuple(_field(row, "resource_ids", ()))
                 == tuple(sorted(abstract_resources))
                 and tuple(_field(row, "collision_columns", ()))
                 == tuple(sorted(abstract_collisions))
                 and not _field(row, "owner_state", ())
                 and tuple(_field(row, "target_provenance_ids", ()))
                 == tuple(sorted(abstract_provenance)),
                 "abstract chart annotations changed from their bridges")
    _require(str(_field(row, "item_id")) == _stable(_item_key_payload(row)),
             "chart item identity does not bind its exact key")


def _ambiguity_payload(row: object) -> dict[str, object]:
    return {
        "schema": "plan28_chart_ambiguity_v1",
        "item_id": str(_field(row, "item_id")),
        "left_preimage_id": str(_field(row, "left_preimage_id")),
        "right_preimage_id": str(_field(row, "right_preimage_id")),
        "presentation_ids": list(_field(row, "presentation_ids", ())),
        "classification": str(_field(row, "classification")),
        "exact_difference_zero": bool(_field(row, "exact_difference_zero")),
    }


def _preimage_sides(preimage: object, bridges: Mapping[str, object]) -> tuple[tuple[object, ...], tuple[object, ...]]:
    identifiers = tuple(_field(preimage, "presentation_ids", ()))
    return (
        tuple(term for identifier in identifiers
              for term in _rows(bridges[identifier], "external_required_terms")),
        tuple(term for identifier in identifiers
              for term in _rows(bridges[identifier], "external_produced_terms")),
    )


def _bridge_order_semantics(row: object) -> tuple[object, ...]:
    return (
        str(_field(row, "demand_id")), str(_field(row, "relation_id")),
        tuple(_rows(row, "selector_ids")),
        tuple(sorted(str(_field(node, "node_id"))
                     for node in _rows(row, "execution_nodes", "nodes"))),
        _counter_data(_check_term(term) for term in _rows(
            row, "external_required_terms",
        )),
        _counter_data(_check_term(term) for term in _rows(
            row, "external_produced_terms",
        )),
        tuple(_field(row, "missing_source_counter", ())),
    )


def _bridge_provenance_semantics(row: object) -> tuple[object, ...]:
    node_shapes = tuple(sorted((
        str(_field(node, "role")),
        _counter_data(_check_term(term) for term in _rows(
            node, "required_terms",
        )),
        _counter_data(_check_term(term) for term in _rows(
            node, "produced_terms",
        )),
        tuple(_rows(node, "resource_ids")),
        _counter_data(_check_term(term) for term in _rows(
            node, "physical_cooutput_terms",
        )),
        int(_field(node, "interface_width", 0)),
        _field(node, "family_id"),
        tuple(tuple(value) for value in _rows(node, "source_parameters")),
        tuple(tuple(value) for value in _rows(node, "target_parameters")),
    ) for node in _rows(row, "execution_nodes", "nodes")))
    return (
        str(_field(row, "demand_id")), node_shapes,
        _counter_data(_check_term(term) for term in _rows(
            row, "external_required_terms",
        )),
        _counter_data(_check_term(term) for term in _rows(
            row, "external_produced_terms",
        )),
        tuple(_field(row, "missing_source_counter", ())),
    )


def _preimage_semantic_counter(
    preimage: object, bridges: Mapping[str, object], key,
) -> Counter[tuple[object, ...]]:
    return Counter(key(bridges[str(identifier)]) for identifier in _rows(
        preimage, "presentation_ids",
    ))


def _expected_ambiguities(items: Sequence[object], bridges: Mapping[str, object]) -> set[tuple[object, ...]]:
    result = set()
    for item in items:
        preimages = _rows(item, "preimages")
        for left_index in range(len(preimages)):
            for right_index in range(left_index + 1, len(preimages)):
                left, right = preimages[left_index], preimages[right_index]
                ids = tuple(sorted(set(tuple(_field(left, "presentation_ids", ()))
                                       + tuple(_field(right, "presentation_ids", ())))))
                if len(ids) < 2:
                    continue
                if _preimage_semantic_counter(
                    left, bridges, _bridge_order_semantics,
                ) == _preimage_semantic_counter(
                    right, bridges, _bridge_order_semantics,
                ):
                    classification = "order_only"
                elif _preimage_semantic_counter(
                    left, bridges, _bridge_provenance_semantics,
                ) == _preimage_semantic_counter(
                    right, bridges, _bridge_provenance_semantics,
                ):
                    classification = "provenance_alias"
                else:
                    classification = "nontrivial_critical_pair"
                result.add((
                    str(_field(item, "item_id")),
                    min(str(_field(left, "preimage_id")),
                        str(_field(right, "preimage_id"))),
                    max(str(_field(left, "preimage_id")),
                        str(_field(right, "preimage_id"))),
                    ids, classification,
                ))
    return result


def check_filtered_chart(
    chart: object, bridge_atlas: object, replays: Sequence[object],
) -> dict[str, object]:
    """Validate all parser items, expanded DAGs, and exact ambiguities."""

    try:
        retained = {str(_field(row, "bridge_id")): row
                    for row in _rows(bridge_atlas, "bridges")}
        frontiers = _rows(bridge_atlas, "closest_frontiers")
        diagnostic: dict[str, object] = {}
        for frontier in frontiers:
            presentation = _field(frontier, "presentation")
            identifier = str(_field(presentation, "bridge_id"))
            previous = diagnostic.get(identifier)
            if previous is not None:
                # A closest semantic presentation can serve several selector
                # classes (normally the five symmetry scopes of one demand).
                # The chart is keyed by the presentation, not by the outcome
                # row, so this is one terminal rather than five derivations.
                # Reject only the impossible case in which one content ID was
                # reused for unequal expanded data.
                _require(
                    _bridge_payload(previous) == _bridge_payload(presentation),
                    "diagnostic presentations share an unequal ID",
                )
            else:
                diagnostic[identifier] = presentation
        _require(len(retained) == len(_rows(bridge_atlas, "bridges")),
                 "chart input repeats a retained bridge presentation")
        bridges = dict(retained)
        for identifier, presentation in diagnostic.items():
            if identifier in bridges:
                _require(_bridge_payload(bridges[identifier])
                         == _bridge_payload(presentation),
                         "retained and diagnostic presentations share an unequal ID")
            else:
                bridges[identifier] = presentation
        replay_by_bridge = {str(_field(row, "bridge_id")): row for row in replays}
        abstract = _rows(chart, "abstract_items")
        applicable = _rows(chart, "applicable_items")
        items = (*abstract, *applicable)
        state_limit = int(_field(chart, "state_limit"))
        _require(0 < state_limit <= MAX_LIVE_STATES
                 and len(items) <= state_limit
                 and all(not bool(_field(row, "applicable")) for row in abstract)
                 and all(bool(_field(row, "applicable")) for row in applicable),
                 "filtered chart exceeds its bounded two-view contract")
        for item in items:
            _check_chart_item(item, bridges, replay_by_bridge,
                              state_limit=state_limit)
            if bool(_field(item, "applicable")):
                _require(all(
                    set(_rows(preimage, "presentation_ids")) <= set(retained)
                    for preimage in _rows(item, "preimages")
                ), "diagnostic-only frontier entered the applicable chart")
        terminal_abstract = {
            tuple(_field(preimage, "presentation_ids", ()))[0]
            for item in abstract for preimage in _rows(item, "preimages")
            if _field(preimage, "derivation_dag", (None,))[0] == "terminal"
        }
        rejection = tuple(_field(chart, "rejection_counts", ()))
        rejection_map = dict(rejection)
        if rejection_map.get("terminal_preimage_capacity", 0) > 0:
            # Terminal insertion is atomic per presentation.  Exhausting that
            # budget therefore leaves a genuine proper prefix.  Exhaustion in
            # a later join or ambiguity pass is different: every terminal has
            # already been admitted and must remain visible to the checker.
            _require(bool(_field(chart, "budget_exhausted"))
                     and terminal_abstract <= set(bridges)
                     and bool(set(bridges) - terminal_abstract),
                     "terminal-exhausted abstract chart has an invalid prefix")
        else:
            _require(terminal_abstract == set(bridges),
                     "abstract chart omits a retained or closest-frontier terminal")
        expected = _expected_ambiguities(items, bridges)
        actual = set()
        item_by_id = {str(_field(row, "item_id")): row for row in items}
        for ambiguity in _rows(chart, "ambiguities"):
            item_id = str(_field(ambiguity, "item_id"))
            _require(item_id in item_by_id,
                     "ambiguity names an absent chart item")
            item = item_by_id[item_id]
            preimages = {str(_field(row, "preimage_id")): row
                         for row in _rows(item, "preimages")}
            left_id = str(_field(ambiguity, "left_preimage_id"))
            right_id = str(_field(ambiguity, "right_preimage_id"))
            _require(left_id in preimages and right_id in preimages
                     and left_id < right_id,
                     "ambiguity does not name two ordered item preimages")
            left_required, left_produced = _preimage_sides(preimages[left_id], bridges)
            right_required, right_produced = _preimage_sides(preimages[right_id], bridges)
            exact = _sum_terms((*left_required, *right_produced)) == _sum_terms(
                (*left_produced, *right_required)
            )
            key = (
                item_id, left_id, right_id,
                tuple(_field(ambiguity, "presentation_ids", ())),
                str(_field(ambiguity, "classification")),
            )
            _require(exact and _field(ambiguity, "exact_difference_zero") is True
                     and key in expected,
                     "ambiguity difference or classification is incorrect")
            _require(str(_field(ambiguity, "ambiguity_id"))
                     == _stable(_ambiguity_payload(ambiguity)),
                     "ambiguity identity does not bind its exact relation")
            actual.add(key)
        if not bool(_field(chart, "budget_exhausted")):
            _require(actual == expected,
                     "non-exhausted chart omitted an exact same-state ambiguity")
        _require(rejection == tuple(sorted(rejection))
                 and all(type(count) is int and count >= 0
                         for _name, count in rejection),
                 "chart rejection accounting is noncanonical")
        _require(
            (not bool(_field(chart, "budget_exhausted")))
            or rejection_map.get("terminal_preimage_capacity", 0) > 0
            or rejection_map.get("preimage_capacity", 0) > 0
            or rejection_map.get("ambiguity_capacity", 0) > 0,
            "chart claims exhaustion without a recorded capacity exit",
        )
        expected_closest = Counter(
            f"closest:{_field(row, 'first_failed_gate')}" for row in frontiers
        )
        expected_exits = Counter(
            f"search_exit:{_field(row, 'search_exit_kind')}" for row in frontiers
        )
        _require(
            sum(expected_closest.values()) == len(frontiers)
            and sum(expected_exits.values()) == len(frontiers)
            and all(rejection_map.get(name) == count
                    for name, count in (*expected_closest.items(),
                                        *expected_exits.items()))
            and sum(count for name, count in rejection
                    if str(name).startswith("closest:")) == len(frontiers)
            and sum(count for name, count in rejection
                    if str(name).startswith("search_exit:")) == len(frontiers),
            "chart does not retain exactly two explanations per frontier",
        )
        payload = {
            "schema": "plan28_filtered_chart_atlas_v1",
            "abstract_item_ids": [str(_field(row, "item_id")) for row in abstract],
            "applicable_item_ids": [str(_field(row, "item_id")) for row in applicable],
            "ambiguity_ids": [str(_field(row, "ambiguity_id"))
                              for row in _rows(chart, "ambiguities")],
            "rejection_counts": [list(value) for value in rejection],
            "generated_joins": int(_field(chart, "generated_joins")),
            "merged_preimages": int(_field(chart, "merged_preimages")),
            "budget_exhausted": bool(_field(chart, "budget_exhausted")),
            "state_limit": state_limit,
        }
        _require(str(_field(chart, "atlas_id")) == _stable(payload),
                 "filtered chart identity does not bind its items")
        return {
            "chart_id": str(_field(chart, "atlas_id")),
            "abstract_count": len(abstract), "applicable_count": len(applicable),
            "ambiguity_count": len(_rows(chart, "ambiguities")),
        }
    except Plan28CheckError:
        raise
    except Exception as error:
        raise Plan28CheckError(f"filtered chart reconstruction failed: {error}") from error


# ---------------------------------------------------------------------------
# Measurements and the unique Plan-29 decision


_RECOMMENDATIONS = {
    "P": "plan29_finish_causal_port_pilot",
    "A": "plan29_finalize_and_generalize_causal_bridge_route",
    "B": "plan29_solve_first_post_bridge_endpoint_frontier",
    "C": "plan29_extend_one_causal_bridge_interface_shell",
    "D": "plan29_solve_causal_decoder_exceptional_divisor",
    "E": "plan29_add_one_cokernel_hitting_molecule_family",
    "F": "plan29_build_tree_bag_parser_for_smallest_junction_core",
    "G": "plan29_optimize_or_retarget_bounded_causal_port_search",
    "H": "plan29_leave_d602_lane_and_select_another_plan8_constellation",
}


def _strength(row: object) -> str:
    value = _field(row, "decoder_strength", None)
    if value is not None:
        return str(value)
    blocks = _rows(row, "blocks")
    priority = {
        "unimodular": 0, "constant-unit": 1, "localized": 2,
        "fixed-point": 3, "diagnostic": 4,
    }
    return max((str(_field(block, "strength")) for block in blocks),
               key=priority.__getitem__, default="fixed-point")


def _measurement_values(
    catalog: object, bridge_atlas: object, replays: Sequence[object],
    chart: object,
) -> dict[str, object]:
    families = _rows(catalog, "families")
    decoders = _rows(catalog, "decoders")
    outcomes = _rows(bridge_atlas, "outcomes")
    bridges = _rows(bridge_atlas, "bridges")
    strengths = Counter(_strength(row) for row in decoders)
    dispositions = Counter(str(_field(row, "disposition")) for row in outcomes)
    successful_widths = tuple(
        int(value) for row in decoders
        if _strength(row) in {
            "globally_unit", "unimodular", "constant-unit", "localized",
        }
        and (value := _field(row, "interface_width", _field(row, "width")))
        is not None
    )
    failed_widths = tuple(
        int(value) for row in outcomes
        if str(_field(row, "disposition", "")) == "interface_width_exit"
        and (value := _field(row, "interface_width", _field(row, "width")))
        is not None
    )
    widths = successful_widths + failed_widths
    materialized = sum(any(bool(_field(prefix, "materialized"))
                           for prefix in _rows(row, "prefixes", "prefix_replays"))
                       for row in replays)
    routes = sum(any(bool(_field(continuation, "coordinate_success"))
                     for continuation in _rows(row, "continuations"))
                 for row in replays)
    return {
        "families": len(families),
        "unit_decoded": (strengths["globally_unit"]
                         + strengths["unimodular"]
                         + strengths["constant-unit"]),
        "localized": strengths["localized"],
        "deficient": strengths["rank_deficient"] + strengths["diagnostic"],
        "minimum_width": min(widths) if widths else None,
        "maximum_width": max(widths) if widths else None,
        "bridges": len(bridges),
        "source_ready": sum(bool(_field(
            row, "applicable", _field(row, "source_ready", False),
        )) for row in bridges),
        "materialized": materialized,
        "complete_routes": routes,
        "ambiguity_total": len(_rows(chart, "ambiguities")),
        "ambiguities": sum(
            str(_field(row, "classification", ""))
            == "nontrivial_critical_pair"
            for row in _rows(chart, "ambiguities")
        ),
        "replay_exhausted": sum(bool(_field(
            row, "branch_exhausted", False,
        )) for row in replays),
        "chart_exhausted": bool(_field(chart, "budget_exhausted", False)),
        "exhausted_selectors": dispositions["budget_exhausted"],
        "selector_outcomes": len(outcomes),
        "strict_full_strata": sum(bool(_field(
            row, "strictly_improves_entire_stratum",
        )) for row in outcomes),
        "exceptional_target_hits": sum(bool(_field(
            row, "target_on_exceptional_divisor",
        )) for row in outcomes),
        "family_separator_count": sum(bool(_field(
            row, "family_wide_cokernel_separator",
        )) for row in outcomes),
        "width_exit_count": dispositions["interface_width_exit"],
        "useful_compression_count": sum(
            int(_field(row, "represented_or_improved_count", _field(
                row, "represented_service_count", 0,
            ))) > 0 for row in (*families, *outcomes)
        ),
    }


def _measurement_payload(values: Mapping[str, object]) -> dict[str, object]:
    vector = (
        ("F", values["families"]), ("U", values["unit_decoded"]),
        ("R", values["localized"]), ("C", values["deficient"]),
        ("W", 0 if values["minimum_width"] is None else values["minimum_width"]),
        ("B", values["bridges"]), ("S", values["source_ready"]),
        ("M", values["materialized"]), ("Z", values["complete_routes"]),
        ("L", values["ambiguities"]), ("X", values["exhausted_selectors"]),
    )
    return {
        "schema": "plan28_measurements_v2",
        "vector": [list(value) for value in vector],
        "minimum_width": values["minimum_width"],
        "maximum_width": values["maximum_width"],
        "ambiguity_total": values["ambiguity_total"],
        "replay_exhausted": values["replay_exhausted"],
        "chart_exhausted": values["chart_exhausted"],
        "selector_outcomes": values["selector_outcomes"],
        "strict_full_strata": values["strict_full_strata"],
        "exceptional_target_hits": values["exceptional_target_hits"],
        "family_separator_count": values["family_separator_count"],
        "width_exit_count": values["width_exit_count"],
        "useful_compression_count": values["useful_compression_count"],
    }


def check_measurements(
    measurements: object, catalog: object, bridge_atlas: object,
    replays: Sequence[object], chart: object,
) -> dict[str, object]:
    """Recompute every reported Plan-28 population from literal rows."""

    values = _measurement_values(catalog, bridge_atlas, replays, chart)
    for name, expected in values.items():
        _require(_field(measurements, name) == expected,
                 f"Plan-28 measurement {name} was not recomputed correctly")
    _require(int(values["complete_routes"]) <= int(values["materialized"])
             <= int(values["source_ready"]) <= int(values["bridges"]),
             "Plan-28 endpoint populations are not nested")
    identifier = _stable(_measurement_payload(values))
    _require(str(_field(measurements, "measurement_id")) == identifier,
             "measurement identity does not bind its recomputed values")
    return {**values, "measurement_id": identifier}


def _decision_code(values: Mapping[str, object], *, complete: bool) -> tuple[str, str]:
    if not complete:
        return "P", "a required control, decoder, selector outcome, or checker is incomplete"
    if values["complete_routes"]:
        return "A", "an exact bridge reaches a complete coordinate-valid continuation"
    if values["replay_exhausted"]:
        return "G", "literal endpoint replay reached its declared branch boundary"
    if values["source_ready"]:
        return "B", "a source-ready bridge reaches the post-bridge endpoint frontier"
    if values["strict_full_strata"] or values["useful_compression_count"]:
        if values["strict_full_strata"]:
            return "C", "a unit-decoded family strictly improves an entire selector stratum"
        return "C", "the bounded decoder alphabet gives useful partial compression"
    if values["exceptional_target_hits"]:
        return "D", "the best localized decoder meets the target on its exceptional divisor"
    if values["family_separator_count"]:
        return "E", "an exact family-wide cokernel separates a declared demand direction"
    if values["width_exit_count"]:
        return "F", "the smallest measured unresolved junction exceeds pivot width four"
    if values["exhausted_selectors"] or values["chart_exhausted"]:
        if values["exhausted_selectors"]:
            return "G", "declared resource exits leave at least one selected class unresolved"
        return "G", "the filtered parser reached its declared chart boundary"
    return "H", "controls pass but the declared d602 alphabet yields no useful bounded steering signal"


def check_plan29_decision(
    decisions: Sequence[object], measurements: object,
    outcomes: Sequence[object], *, controls_complete: bool,
    decoders_complete: bool,
) -> dict[str, object]:
    """Require and independently derive exactly one Plan-29 recommendation."""

    _require(len(decisions) == 1,
             "Plan 28 must emit exactly one Plan-29 decision")
    decision = decisions[0]
    values = {name: _field(measurements, name) for name in (
        "complete_routes", "source_ready", "strict_full_strata",
        "exceptional_target_hits", "family_separator_count",
        "width_exit_count", "exhausted_selectors", "selector_outcomes",
        "useful_compression_count", "replay_exhausted",
        "chart_exhausted",
    )}
    outcome_ids = tuple(sorted(str(_field(row, "outcome_id")) for row in outcomes))
    complete = bool(
        controls_complete and decoders_complete
        and int(values["selector_outcomes"]) == EXPECTED_SELECTOR_COUNT
        and len(set(outcome_ids)) == EXPECTED_SELECTOR_COUNT
    )
    code, reason = _decision_code(values, complete=complete)
    measurement_id = str(_field(measurements, "measurement_id"))
    _require(str(_field(decision, "code")) == code
             and str(_field(decision, "recommendation")) == _RECOMMENDATIONS[code]
             and bool(_field(decision, "complete")) == complete
             and str(_field(decision, "reason")) == reason
             and str(_field(decision, "measurement_id")) == measurement_id
             and tuple(_field(decision, "outcome_ids", ())) == outcome_ids,
             "Plan-29 decision is not the unique result of the total ladder")
    payload = {
        "schema": "plan28_plan29_decision_v1",
        "code": code, "recommendation": _RECOMMENDATIONS[code],
        "complete": complete, "reason": reason,
        "measurement_id": measurement_id, "outcome_ids": list(outcome_ids),
    }
    identifier = _stable(payload)
    _require(str(_field(decision, "decision_id")) == identifier,
             "Plan-29 decision identity does not bind its recommendation")
    return {"decision_id": identifier, "code": code,
            "recommendation": _RECOMMENDATIONS[code], "complete": complete}


@dataclass(frozen=True, slots=True)
class Plan28CheckReport:
    handoff_id: str
    catalog_id: str
    relative_catalog_id: str | None
    bridge_atlas_id: str
    chart_atlas_id: str
    measurement_id: str
    decision_id: str
    parser_control_report_sha256: str | None
    families_checked: int
    decoders_checked: int
    selectors_checked: int
    bridges_checked: int
    frontiers_checked: int
    relative_incidences_checked: int
    replays_checked: int
    chart_items_checked: int
    ambiguities_checked: int
    plan27_checker_complete: bool
    metadata_only: bool
    passed: bool
    complete: bool
    report_id: str

    def to_data(self) -> dict[str, object]:
        return {
            "schema": "plan28_independent_check_v2",
            "handoff_id": self.handoff_id, "catalog_id": self.catalog_id,
            "relative_catalog_id": self.relative_catalog_id,
            "bridge_atlas_id": self.bridge_atlas_id,
            "chart_atlas_id": self.chart_atlas_id,
            "measurement_id": self.measurement_id,
            "decision_id": self.decision_id,
            "parser_control_report_sha256": (
                self.parser_control_report_sha256
            ),
            "families_checked": self.families_checked,
            "decoders_checked": self.decoders_checked,
            "selectors_checked": self.selectors_checked,
            "bridges_checked": self.bridges_checked,
            "frontiers_checked": self.frontiers_checked,
            "relative_incidences_checked": (
                self.relative_incidences_checked
            ),
            "replays_checked": self.replays_checked,
            "chart_items_checked": self.chart_items_checked,
            "ambiguities_checked": self.ambiguities_checked,
            "plan27_checker_complete": self.plan27_checker_complete,
            "metadata_only": self.metadata_only, "passed": self.passed,
            "complete": self.complete,
            "report_id": self.report_id,
        }


def check_plan28_campaign(
    *, handoff: object | None = None, paused_handoff: object | None = None,
    catalog: object, controls: Mapping[str, object],
    bridge_atlas: object, replays: Sequence[object], chart: object,
    measurements: object, decisions: Sequence[object] | None = None,
    decision: object | None = None,
    literal_handoff: object | None = None, live_handoff: object | None = None,
    interface_atlas: object | None = None,
    relative_catalog: object | None = None,
    relative_incidence: Sequence[object] = (),
    parser_controls: object | None = None,
) -> dict[str, object]:
    """Run the complete bounded checker over in-memory Plan-28 artifacts.

    ``live_handoff`` and ``interface_atlas`` are the finite compact source
    objects already held by the producer.  They are mandatory so this checker
    can independently bind the 15/75 freeze and the specialization discovery;
    neither authorizes a Plan-27 population-table read.
    """

    compact = handoff if handoff is not None else paused_handoff
    _require(compact is not None and not (
        handoff is not None and paused_handoff is not None
        and handoff is not paused_handoff
    ), "checker requires one unambiguous paused handoff")
    _require(live_handoff is not None and interface_atlas is not None,
             "complete checker requires both compact live source objects")
    _require(relative_catalog is not None,
             "complete checker requires the exact relative-molecule catalog")
    _require(parser_controls is not None,
             "complete checker requires the parser-control reconstruction")
    literal = live_handoff
    if literal_handoff is not None:
        _require(
            _term_counter(_literal_source(literal_handoff))
            == _term_counter(_literal_source(live_handoff)),
            "legacy literal_handoff disagrees with the bound live source",
        )
    decision_rows = tuple(decisions or (() if decision is None else (decision,)))
    handoff_result = check_paused_handoff(
        compact, live_handoff=live_handoff, interface_atlas=interface_atlas,
        enforce_frozen_contract=True,
    )
    literal_terms, demand_terms = _compact_literal_term_universe(
        live_handoff, interface_atlas,
    )
    catalog_result = check_port_catalog(
        catalog, literal_witnesses=literal_terms,
        demand_witnesses=demand_terms,
    )
    controls_result = check_controls(controls, catalog, catalog_result)
    relative_result = check_relative_catalog(
        relative_catalog, dictionary=catalog_result["dictionary"],
    )
    relative_incidence_result = check_relative_incidence(
        compact, relative_catalog, tuple(relative_incidence),
        relative_result,
    )
    parser_result = check_parser_controls(
        parser_controls, controls, catalog, catalog_result,
    )
    bridge_result = check_bridge_atlas(
        compact, bridge_atlas, literal_handoff=literal,
        catalog=catalog, catalog_check=catalog_result,
        relative_catalog=relative_catalog,
    )
    replay_result = check_replays(bridge_atlas, tuple(replays))
    chart_result = check_filtered_chart(chart, bridge_atlas, tuple(replays))
    measurement_result = check_measurements(
        measurements, catalog, bridge_atlas, tuple(replays), chart,
    )
    decision_result = check_plan29_decision(
        decision_rows, measurements, _rows(bridge_atlas, "outcomes"),
        controls_complete=bool(controls_result["controls_complete"]),
        decoders_complete=(catalog_result["decoder_count"]
                           == sum(bool(_rows(row, "parameter_names"))
                                  for row in _rows(catalog, "families"))),
    )
    payload = {
        "schema": "plan28_independent_check_v2",
        "handoff_id": handoff_result["handoff_id"],
        "catalog_id": catalog_result["catalog_id"],
        "relative_catalog_id": relative_result["catalog_id"],
        "bridge_atlas_id": bridge_result["atlas_id"],
        "chart_atlas_id": chart_result["chart_id"],
        "measurement_id": measurement_result["measurement_id"],
        "decision_id": decision_result["decision_id"],
        "parser_control_report_sha256": (
            parser_result["report_sha256"]
        ),
        "families_checked": catalog_result["family_count"],
        "decoders_checked": catalog_result["decoder_count"],
        "selectors_checked": handoff_result["selector_count"],
        "bridges_checked": bridge_result["bridge_count"],
        "frontiers_checked": bridge_result["frontier_count"],
        "relative_incidences_checked": relative_incidence_result[
            "incidence_count"
        ],
        "replays_checked": replay_result["replay_count"],
        "chart_items_checked": (chart_result["abstract_count"]
                                + chart_result["applicable_count"]),
        "ambiguities_checked": chart_result["ambiguity_count"],
        "plan27_checker_complete": False,
        "metadata_only": True, "passed": True, "complete": True,
    }
    values = {key: value for key, value in payload.items() if key != "schema"}
    report = Plan28CheckReport(
        **values, report_id=_stable(payload),  # type: ignore[arg-type]
    )
    return report.to_data()


check_campaign = check_plan28_campaign


__all__ = [
    "Plan28CheckError", "Plan28CheckReport", "check_bridge_atlas",
    "check_campaign", "check_controls", "check_filtered_chart",
    "check_measurements", "check_paused_handoff", "check_plan28_campaign",
    "check_parser_controls", "check_plan29_decision", "check_port_catalog",
    "check_relative_catalog", "check_relative_incidence", "check_replays",
]
