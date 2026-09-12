#!/usr/bin/env python3
"""Freeze Plan 27 through compact Plan-26 objects and SQLite metadata only."""

from __future__ import annotations

from collections import Counter
from datetime import datetime
from io import BytesIO
import json
import os
from pathlib import Path
import pickle
import sqlite3
from typing import Mapping, Sequence

from plan28_fixture_data import (
    PLAN27_ANALYSIS_COUNTS,
    PLAN27_AUTHORITIES,
    PLAN27_CAMPAIGN_ROOT,
    PLAN27_COMMIT,
    PLAN27_DATABASES,
    PLAN27_PAUSE_TIMESTAMP,
    PLAN27_POPULATIONS,
    PLAN27_RECOVERY_SCHEDULE,
    PLAN27_REPLAY_FAILURES,
    PLAN27_SCIENTIFIC_IDS,
)
from plan28_handoff_records import (
    FrozenDatabase,
    FrozenDemand,
    FrozenSelector,
    FrozenTable,
    Plan27PausedHandoff,
    Plan28HandoffRecordError,
    canonical_json,
    stable_digest,
    valid_id,
)


class Plan28HandoffError(ValueError):
    """The frozen Plan-27 metadata or compact Plan-26 cut changed."""


_METADATA_TABLES = frozenset({
    "sqlite_master", "sqlite_schema", "plan27_meta", "metadata",
    "plan27_spool_tables",
})


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan28HandoffError(message)


def _field(value: object, name: str, default: object = None) -> object:
    if isinstance(value, Mapping):
        return value.get(name, default)
    return getattr(value, name, default)


def _rows(value: object, *names: str) -> tuple[object, ...]:
    for name in names:
        raw = _field(value, name)
        if isinstance(raw, Sequence) and not isinstance(
            raw, (str, bytes, bytearray)
        ):
            return tuple(raw)
    return ()


def _identifier(value: object, *names: str) -> str:
    for name in names:
        identifier = _field(value, name)
        if valid_id(identifier):
            return str(identifier)
    raise Plan28HandoffError(
        f"{type(value).__name__} has no stable identity in {names}"
    )


class _PrimitiveUnpickler(pickle.Unpickler):
    """Decode metadata containers without importing or constructing classes."""

    def find_class(self, module: str, name: str) -> object:
        raise pickle.UnpicklingError(
            f"metadata requested forbidden global {module}.{name}"
        )


def _primitive_pickle(payload: object) -> object:
    if isinstance(payload, memoryview):
        payload = payload.tobytes()
    _require(isinstance(payload, (bytes, bytearray)),
             "pickled metadata is not a byte string")
    try:
        return _PrimitiveUnpickler(BytesIO(bytes(payload))).load()
    except (pickle.PickleError, EOFError, ValueError) as error:
        raise Plan28HandoffError("metadata pickle is not primitive") from error


def _authorizer(
    action: int, argument1: str | None, _argument2: str | None,
    _database: str | None, _trigger: str | None,
) -> int:
    if action == sqlite3.SQLITE_READ and argument1 not in _METADATA_TABLES:
        return sqlite3.SQLITE_DENY
    write_actions = {
        sqlite3.SQLITE_INSERT, sqlite3.SQLITE_UPDATE, sqlite3.SQLITE_DELETE,
        sqlite3.SQLITE_CREATE_INDEX, sqlite3.SQLITE_CREATE_TABLE,
        sqlite3.SQLITE_CREATE_TEMP_INDEX, sqlite3.SQLITE_CREATE_TEMP_TABLE,
        sqlite3.SQLITE_DROP_INDEX, sqlite3.SQLITE_DROP_TABLE,
        sqlite3.SQLITE_DROP_TEMP_INDEX, sqlite3.SQLITE_DROP_TEMP_TABLE,
        sqlite3.SQLITE_ALTER_TABLE, sqlite3.SQLITE_REINDEX,
    }
    return sqlite3.SQLITE_DENY if action in write_actions else sqlite3.SQLITE_OK


def _stat(path: Path) -> tuple[int, int, int, int]:
    result = path.stat()
    return (result.st_dev, result.st_ino, result.st_size, result.st_mtime_ns)


def _inspect_database(
    logical_name: str, path: str | os.PathLike[str],
) -> tuple[FrozenDatabase, dict[str, object]]:
    """Read schema, lifecycle, and metadata with population reads denied."""

    checked = Path(path).resolve(strict=True)
    _require(checked.is_file(), f"{logical_name} database is not a file")
    before = _stat(checked)
    uri = f"file:{checked}?mode=ro&immutable=1"
    try:
        connection = sqlite3.connect(uri, uri=True)
        connection.execute("PRAGMA query_only=ON")
        connection.set_authorizer(_authorizer)
        schema_rows = tuple(connection.execute(
            "SELECT type,name,tbl_name,sql FROM sqlite_schema "
            "WHERE sql IS NOT NULL ORDER BY type,name"
        ))
        table_names = {
            str(name) for kind, name, _table, _sql in schema_rows
            if kind == "table"
        }
        _require("plan27_spool_tables" in table_names,
                 f"{logical_name} lost its lifecycle catalog")
        lifecycle_rows = tuple(connection.execute(
            "SELECT table_name,lifecycle,generation,row_count "
            "FROM plan27_spool_tables ORDER BY table_name"
        ))
        tables = tuple(FrozenTable(
            str(name), str(lifecycle), int(generation),
            None if count is None else int(count),
        ) for name, lifecycle, generation, count in lifecycle_rows)
        if "plan27_meta" in table_names:
            raw = tuple(connection.execute(
                "SELECT scope,key,value FROM plan27_meta ORDER BY scope,key"
            ))
            scopes = {str(scope) for scope, _key, _value in raw}
            _require(len(scopes) == 1,
                     f"{logical_name} metadata has multiple scopes")
            metadata = {}
            for _scope, key, value in raw:
                try:
                    metadata[str(key)] = json.loads(str(value))
                except json.JSONDecodeError as error:
                    raise Plan28HandoffError(
                        f"{logical_name} JSON metadata is malformed"
                    ) from error
        elif "metadata" in table_names:
            raw = tuple(connection.execute(
                "SELECT key,value FROM metadata ORDER BY key"
            ))
            metadata = {
                str(key): _primitive_pickle(value) for key, value in raw
            }
        else:
            raise Plan28HandoffError(
                f"{logical_name} has no compact metadata table"
            )
    except sqlite3.Error as error:
        raise Plan28HandoffError(
            f"read-only metadata inspection failed for {logical_name}"
        ) from error
    finally:
        if "connection" in locals():
            connection.close()
    after = _stat(checked)
    _require(before == after,
             f"{logical_name} changed during metadata inspection")
    schema = str(metadata.get("schema", ""))
    complete = metadata.get("complete")
    _require(schema and type(complete) is bool,
             f"{logical_name} lost schema or completion metadata")
    scientific_ids = tuple(sorted(
        (str(key), str(value)) for key, value in metadata.items()
        if (str(key).endswith("_id") or str(key) in {
            "atlas_id", "analysis_id", "universe_id", "schedule_id",
        }) and valid_id(value)
    ))
    normalized_schema = [
        [str(kind), str(name), str(table), str(sql)]
        for kind, name, table, sql in schema_rows
    ]
    database = FrozenDatabase.create(
        logical_name=logical_name, path=str(checked), byte_count=before[2],
        schema=schema, complete=complete, tables=tables,
        scientific_ids=scientific_ids,
        metadata_sha256=stable_digest(metadata),
        sqlite_schema_sha256=stable_digest(normalized_schema),
        observed_stat=before,
    )
    return database, metadata


def inspect_frozen_database(
    logical_name: str, path: str | os.PathLike[str],
) -> FrozenDatabase:
    """Public metadata-only reader used by the independent checker."""

    return _inspect_database(logical_name, path)[0]


def observe_plan27_processes() -> tuple[str, tuple[tuple[int, tuple[str, ...]], ...]]:
    """Inspect exact producer/checker argv tokens, avoiding grep self-matches."""

    observed_at = datetime.now().astimezone().isoformat(timespec="seconds")
    own = {os.getpid(), os.getppid()}
    hits: list[tuple[int, tuple[str, ...]]] = []
    try:
        names = os.listdir("/proc")
    except OSError as error:
        raise Plan28HandoffError("cannot inspect the process table") from error
    for name in names:
        if not name.isdigit() or int(name) in own:
            continue
        try:
            payload = Path("/proc", name, "cmdline").read_bytes()
        except (OSError, PermissionError):
            continue
        argv = tuple(
            item.decode("utf-8", errors="replace")
            for item in payload.split(b"\0") if item
        )
        basenames = {os.path.basename(item) for item in argv}
        direct = any(
            item in {"u3_plan27.py", "plan27_apoly_check.py"}
            or item.startswith("test_plan27")
            for item in basenames
        )
        module = any(
            item in {"u3_plan27", "plan27_apoly_check"}
            or item.startswith("test_plan27")
            for item in argv
        )
        if direct or module:
            hits.append((int(name), argv))
    return observed_at, tuple(sorted(hits))


def _original_selectors(handoff: object) -> tuple[object, ...]:
    explicit = _rows(handoff, "original_selectors")
    if explicit:
        return explicit
    analysis = _field(handoff, "analysis")
    matches = tuple(
        tuple(rows) for name, rows in _rows(analysis, "frontiers_by_layer")
        if name == "source_demand"
    )
    _require(len(matches) == 1,
             "compact Plan-26 handoff lost its source-demand selectors")
    return matches[0]


def _data(value: object) -> Mapping[str, object]:
    method = getattr(value, "to_data", None)
    result = method() if callable(method) else value
    _require(isinstance(result, Mapping),
             "compact selected object has no mapping serialization")
    return result


def _id_counter(values: Sequence[object]) -> tuple[tuple[str, int], ...]:
    identifiers = [
        str(_field(row, "term_sha256", row)) for row in values
    ]
    _require(all(valid_id(row) for row in identifiers),
             "selector counter contains a malformed witness identity")
    return tuple(sorted(Counter(identifiers).items()))


def _bitmap(
    service_ids: Sequence[str], universe_index: Mapping[str, int],
) -> bytes:
    result = bytearray((len(universe_index) + 7) // 8)
    _require(len(service_ids) == len(set(service_ids)),
             "selector repeats one service identity")
    for identifier in service_ids:
        try:
            ordinal = universe_index[identifier]
        except KeyError as error:
            raise Plan28HandoffError(
                "selector names a service outside the frozen universe"
            ) from error
        result[ordinal // 8] |= 1 << (ordinal % 8)
    return bytes(result)


def freeze_selected_objects(
    handoff: object, interfaces: object,
) -> tuple[
    tuple[tuple[str, str], ...], tuple[str, ...],
    tuple[FrozenDemand, ...], tuple[FrozenSelector, ...],
]:
    """Freeze 15 exact demands and 75 original selector records compactly."""

    demand_rows = _rows(interfaces, "interfaces", "demands")
    lift_rows = _rows(interfaces, "selector_lifts", "selectors")
    original_rows = _original_selectors(handoff)
    service_ids = tuple(sorted(str(row) for row in _field(
        handoff, "service_ids", _field(
            _field(interfaces, "postings"), "service_ids", (),
        ),
    )))
    _require(service_ids and len(service_ids) == len(set(service_ids))
             and all(valid_id(row) for row in service_ids),
             "compact handoff lost the exact service universe")
    universe_index = {identifier: ordinal
                      for ordinal, identifier in enumerate(service_ids)}
    demands = tuple(sorted(
        (FrozenDemand.create(_data(row)) for row in demand_rows),
        key=lambda row: row.demand_id,
    ))
    originals = {
        _identifier(row, "residual_id"): row for row in original_rows
    }
    _require(len(originals) == len(original_rows),
             "original selector records repeat a residual identity")
    selectors = []
    for lift in lift_rows:
        residual_id = _identifier(lift, "residual_id")
        _require(residual_id in originals,
                 "selector lift has no original Plan-26 record")
        original = originals[residual_id]
        original_data = _data(original)
        membership = _bitmap(
            tuple(str(row) for row in _field(lift, "service_ids", ())),
            universe_index,
        )
        missing = _rows(original, "missing_companion_ids") or _rows(
            original_data, "missing_companion_ids",
        )
        cooutputs = _rows(original, "cooutput_ids") or _rows(
            original_data, "cooutput_ids",
        )
        selectors.append(FrozenSelector.create(
            relation_id=_identifier(original, "relation_id"),
            demand_id=_identifier(original, "demand_id"),
            residual_id=residual_id,
            lift_id=_identifier(lift, "lift_id"),
            scope=str(_field(original, "scope")),
            first_failure=str(_field(original, "first_failure")),
            logical_count=int(_field(
                original, "service_count", _field(lift, "logical_count", 0),
            )),
            missing_counter=_id_counter(missing),
            cooutput_counter=_id_counter(cooutputs),
            original_payload_json=canonical_json(original_data),
            membership_bitmap=membership,
            membership_sha256=__import__("hashlib").sha256(
                membership,
            ).hexdigest(),
        ))
    _require(len(selectors) == len(originals),
             "original and lifted selector populations differ")
    compact_ids = []
    for name, value, identity_names in (
        ("plan27_handoff", handoff, ("handoff_id",)),
        ("demand_interfaces", interfaces, ("atlas_id",)),
    ):
        compact_ids.append((name, _identifier(value, *identity_names)))
    return (
        tuple(sorted(compact_ids)), service_ids, demands,
        tuple(sorted(selectors, key=lambda row: (
            row.demand_id, row.selector_id,
        ))),
    )


def _table(database: FrozenDatabase, name: str) -> FrozenTable:
    matches = tuple(row for row in database.tables if row.name == name)
    _require(len(matches) == 1,
             f"{database.logical_name} lost table {name}")
    return matches[0]


def _validate_live(
    result: Plan27PausedHandoff,
) -> None:
    expected_sizes = {name: size for name, _filename, size in PLAN27_DATABASES}
    databases = {row.logical_name: row for row in result.databases}
    _require(set(databases) == set(expected_sizes),
             "live Plan-27 database registry changed")
    _require(all(databases[name].byte_count == size
                 for name, size in expected_sizes.items()),
             "live Plan-27 database size changed")
    ids = {}
    ids.update(dict(databases["schedule"].scientific_ids))
    ids.update({"presentation": dict(
        databases["presentations"].scientific_ids,
    ).get("atlas_id", "")})
    ids.update({"presentation_universe": dict(
        databases["presentations"].scientific_ids,
    ).get("universe_id", "")})
    ids.update({"replay": dict(
        databases["replay"].scientific_ids,
    ).get("atlas_id", "")})
    ids.update({"analysis": dict(
        databases["analysis"].scientific_ids,
    ).get("analysis_id", "")})
    expected_ids = dict(PLAN27_SCIENTIFIC_IDS)
    _require(
        ids.get("universe_id") == expected_ids["schedule_universe"]
        and ids.get("schedule_id") == expected_ids["schedule"]
        and ids.get("presentation") == expected_ids["presentation"]
        and ids.get("presentation_universe")
        == expected_ids["presentation_universe"]
        and ids.get("replay") == expected_ids["replay"]
        and ids.get("analysis") == expected_ids["analysis"],
        "live Plan-27 scientific identity changed",
    )
    _require(
        result.populations == PLAN27_POPULATIONS
        and result.authority_counts == tuple(sorted(PLAN27_AUTHORITIES))
        and result.replay_failure_counts
        == tuple(sorted(PLAN27_REPLAY_FAILURES))
        and result.analysis_counts == tuple(sorted(PLAN27_ANALYSIS_COUNTS)),
        "live Plan-27 compact population changed",
    )
    _require(result.partial_commit == PLAN27_COMMIT,
             "Plan-27 partial commit binding changed")
    _require(not result.active_plan27_processes,
             "a Plan-27 process is still active")


def compile_paused_handoff(
    handoff: object | None = None,
    interfaces: object | None = None,
    *,
    campaign_root: str | os.PathLike[str] = PLAN27_CAMPAIGN_ROOT,
    recovery_schedule_path: str | os.PathLike[str] = PLAN27_RECOVERY_SCHEDULE,
    partial_commit: str = PLAN27_COMMIT,
    pause_date: str = PLAN27_PAUSE_TIMESTAMP,
    process_observation: tuple[
        str, tuple[tuple[int, tuple[str, ...]], ...]
    ] | None = None,
    validate_live: bool = True,
) -> Plan27PausedHandoff:
    """Build the compact paused handoff without opening population tables.

    Supplying ``handoff`` and ``interfaces`` is the normal coordinator path
    and the fast test path.  Omitting both performs the expensive live
    Plan-26 reconstruction once; supplying only one is rejected.
    """

    _require((handoff is None) == (interfaces is None),
             "compact handoff injection requires both Plan-27 objects")
    if handoff is None:
        from u3_plan27_handoff import compile_plan27_handoff
        from u3_plan27_interfaces import compile_demand_interfaces

        handoff = compile_plan27_handoff()
        interfaces = compile_demand_interfaces(handoff)
    assert interfaces is not None
    root = Path(campaign_root).resolve(strict=True)
    expected_files = {
        name: filename for name, filename, _size in PLAN27_DATABASES
    }
    inspected: dict[str, tuple[FrozenDatabase, dict[str, object]]] = {}
    for name, filename in expected_files.items():
        inspected[name] = _inspect_database(name, root / filename)
    recovery, recovery_meta = _inspect_database(
        "recovery_schedule", recovery_schedule_path,
    )
    databases = tuple(sorted(
        (row[0] for row in inspected.values()),
        key=lambda row: row.logical_name,
    ))
    schedule = inspected["schedule"][0]
    schedule_meta = inspected["schedule"][1]
    presentations = inspected["presentations"][0]
    replay_meta = inspected["replay"][1]
    analysis = inspected["analysis"][0]
    analysis_meta = inspected["analysis"][1]
    checker = inspected["checker"][0]
    compact_ids, services, demands, selectors = freeze_selected_objects(
        handoff, interfaces,
    )
    replay_summary = replay_meta.get("summary")
    analysis_summary = analysis_meta.get("summary")
    _require(isinstance(replay_summary, Mapping)
             and isinstance(analysis_summary, Mapping),
             "Plan-27 replay or analysis summary is absent")
    authority = replay_summary.get("authority_counts")
    failures = replay_summary.get("failure_counts")
    layers = analysis_summary.get("layer_counts")
    _require(isinstance(authority, Mapping) and isinstance(failures, Mapping)
             and isinstance(layers, Mapping),
             "Plan-27 compact count dictionaries are malformed")
    populations = (
        ("D", len(demands)),
        ("A", int(_field(handoff, "first_stage_variant_count", 0))),
        ("Q", int(_table(presentations, "composition_presentations").row_count or 0)),
        ("S", int(replay_summary.get("source_ready_count", 0))),
        ("M", int(replay_summary.get("materialized_count", 0))),
        ("K", int(replay_summary.get("k4_commit_count", 0))),
        ("Z", int(replay_summary.get("success_count", 0))),
        ("L", int(_table(analysis, "ambiguities").row_count or 0)),
    )
    authority_counts = tuple(sorted(
        (str(name), int(_field(values, "replay_rows", 0)))
        for name, values in authority.items()
    ))
    replay_failures = tuple(sorted(
        (str(name), int(count)) for name, count in failures.items()
    ))
    analysis_counts = tuple(sorted((
        ("residuals", int(_table(analysis, "residuals").row_count or 0)),
        ("frontier", int(_table(analysis, "frontier").row_count or 0)),
        ("semantic_residual_keys", int(
            _table(analysis, "residual_keys").row_count or 0
        )),
        ("source_demand", int(layers.get("source_demand", 0))),
        ("occurrence_interface_conflict", int(
            layers.get("occurrence_materialization", 0)
        )),
        ("k4_or_continuation", int(layers.get("k4_readiness", 0))
         + int(layers.get("continuation_repair", 0))),
        ("ambiguity", int(layers.get("ambiguity", 0))),
    )))
    _require(
        schedule.complete and presentations.complete
        and inspected["replay"][0].complete
        and analysis.complete and not checker.complete
        and _table(checker, "checker_rows").lifecycle == "APPENDING",
        "producer finalization or checker-incomplete boundary changed",
    )
    _require(
        dict(recovery.scientific_ids).get("schedule_id")
        == schedule_meta.get("schedule_id")
        and dict(recovery.scientific_ids).get("universe_id")
        == schedule_meta.get("universe_id")
        and _table(recovery, "schedule_candidates").row_count
        == _table(schedule, "schedule_candidates").row_count
        and recovery_meta.get("complete") is True,
        "schedule recovery copy is not scientifically identical",
    )
    observed_at, active = (
        observe_plan27_processes()
        if process_observation is None else process_observation
    )
    try:
        result = Plan27PausedHandoff.create(
            pause_date=pause_date, partial_commit=partial_commit,
            compact_source_ids=compact_ids, databases=databases,
            recovery_schedule=recovery, populations=populations,
            authority_counts=authority_counts,
            replay_failure_counts=replay_failures,
            analysis_counts=analysis_counts,
            service_ids=services, service_universe_id=stable_digest(services),
            demands=demands, selectors=selectors,
            strict_depth_three_status=(
                "inherited_provisional_not_independently_checked"
            ),
            checker_boundary=(
                "producer_complete_checker_incomplete_zero_completed_rows"
            ),
            observed_at=observed_at, active_plan27_processes=active,
        )
    except Plan28HandoffRecordError as error:
        raise Plan28HandoffError(str(error)) from error
    if validate_live:
        _validate_live(result)
    return result


compile_plan28_handoff = compile_paused_handoff


__all__ = [
    "Plan28HandoffError", "compile_paused_handoff", "compile_plan28_handoff",
    "freeze_selected_objects", "inspect_frozen_database",
    "observe_plan27_processes",
]
