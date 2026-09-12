#!/usr/bin/env python3
"""Small disk-backed row primitives for Plan 27's authoritative census.

The scientific records remain the existing immutable dataclasses.  This
module only changes their storage: rows are compressed independently in a
local SQLite file and decoded one at a time through a repeatable ``Sequence``
view.  Database paths, row ordinals, and storage settings never enter a
scientific content identity.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import pickle
import re
import sqlite3
from typing import Generic, TypeVar, overload
import zlib


T = TypeVar("T")
_TABLE = re.compile(r"[a-z][a-z0-9_]*\Z")
_COLUMN = re.compile(r"[a-z][a-z0-9_]*\Z")
_APPENDING = "APPENDING"
_FINALIZED = "FINALIZED"


class Plan27SpoolError(ValueError):
    """A local row spool or canonical streamed identity is malformed."""


def _table(name: str) -> str:
    if type(name) is not str or _TABLE.fullmatch(name) is None:
        raise Plan27SpoolError("spool table name is malformed")
    return name


def _column(name: str) -> str:
    if type(name) is not str or _COLUMN.fullmatch(name) is None:
        raise Plan27SpoolError("spool column name is malformed")
    return name


def _ensure_lifecycle_catalog(connection: sqlite3.Connection) -> None:
    connection.execute(
        "CREATE TABLE IF NOT EXISTS plan27_spool_tables ("
        "table_name TEXT PRIMARY KEY, lifecycle TEXT NOT NULL, "
        "generation INTEGER NOT NULL, row_count INTEGER)"
    )


def register_append_tables(
    connection: sqlite3.Connection, names: Sequence[str],
) -> None:
    """Register freshly created custom tables as append-only populations."""

    tables = tuple(_table(name) for name in names)
    if not tables or len(tables) != len(set(tables)):
        raise Plan27SpoolError("append table set is empty or repeated")
    connection.commit()
    try:
        connection.execute("BEGIN IMMEDIATE")
        _ensure_lifecycle_catalog(connection)
        for table in tables:
            exists = connection.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",
                (table,),
            ).fetchone()
            if exists is None:
                raise Plan27SpoolError(
                    f"cannot register absent spool table {table}"
                )
            prior = connection.execute(
                "SELECT generation FROM plan27_spool_tables "
                "WHERE table_name=?", (table,),
            ).fetchone()
            generation = 1 if prior is None else int(prior[0]) + 1
            connection.execute(
                "INSERT OR REPLACE INTO plan27_spool_tables"
                "(table_name,lifecycle,generation,row_count) VALUES(?,?,?,?)",
                (table, _APPENDING, generation, None),
            )
        connection.commit()
    except BaseException:
        connection.rollback()
        raise


def finalize_append_tables(
    connection: sqlite3.Connection,
    specifications: Mapping[
        str, tuple[Sequence[Sequence[str]], Sequence[Sequence[str]]]
    ],
) -> tuple[int, ...]:
    """Atomically validate and index custom append-only spool tables.

    Each value is ``(unique_column_groups, lookup_column_groups)``.  Indexes
    are absent during population and become visible only with every table's
    FINALIZED lifecycle transition.
    """

    tables = tuple(_table(name) for name in specifications)
    if not tables:
        raise Plan27SpoolError("finalize table set is empty")
    normalized: dict[str, tuple[tuple[tuple[str, ...], ...],
                                tuple[tuple[str, ...], ...]]] = {}
    for table, (unique_groups, lookup_groups) in specifications.items():
        unique = tuple(tuple(_column(column) for column in group)
                       for group in unique_groups)
        lookup = tuple(tuple(_column(column) for column in group)
                       for group in lookup_groups)
        if any(not group for group in (*unique, *lookup)):
            raise Plan27SpoolError("finalization contains an empty index")
        normalized[_table(table)] = (unique, lookup)
    connection.commit()
    try:
        connection.execute("BEGIN IMMEDIATE")
        _ensure_lifecycle_catalog(connection)
        counts = []
        for table in tables:
            state = connection.execute(
                "SELECT lifecycle FROM plan27_spool_tables "
                "WHERE table_name=?", (table,),
            ).fetchone()
            if state != (_APPENDING,):
                raise Plan27SpoolError(
                    f"spool table {table} is not awaiting finalization"
                )
            unique, lookup = normalized[table]
            for ordinal, columns in enumerate(unique):
                connection.execute(
                    f"CREATE UNIQUE INDEX {table}_final_u{ordinal} "
                    f"ON {table}({','.join(columns)})"
                )
            for ordinal, columns in enumerate(lookup):
                connection.execute(
                    f"CREATE INDEX {table}_final_i{ordinal} "
                    f"ON {table}({','.join(columns)})"
                )
            count = int(connection.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0])
            counts.append(count)
            connection.execute(
                "UPDATE plan27_spool_tables SET lifecycle=?,row_count=? "
                "WHERE table_name=?", (_FINALIZED, count, table),
            )
        connection.commit()
    except sqlite3.IntegrityError as error:
        connection.rollback()
        raise Plan27SpoolError(
            "one spool table repeats a finalized identity"
        ) from error
    except BaseException:
        connection.rollback()
        raise
    return tuple(counts)


def require_finalized_table(
    path: str | os.PathLike[str], table: str, *,
    connection: sqlite3.Connection | None = None,
) -> tuple[int, int]:
    """Return ``(generation,row_count)`` or reject a non-frozen table."""

    checked_table = _table(table)
    checked_path = str(Path(path).resolve())
    if not Path(checked_path).is_file():
        raise Plan27SpoolError("row-view spool path is absent")
    own_connection = connection is None
    checked = sqlite3.connect(checked_path) if own_connection else connection
    assert checked is not None
    try:
        try:
            row = checked.execute(
                "SELECT lifecycle,generation,row_count "
                "FROM plan27_spool_tables WHERE table_name=?",
                (checked_table,),
            ).fetchone()
        except sqlite3.Error as error:
            raise Plan27SpoolError(
                f"spool table {checked_table} has no finalized lifecycle"
            ) from error
    finally:
        if own_connection:
            checked.close()
    if row is None or str(row[0]) != _FINALIZED or row[2] is None:
        raise Plan27SpoolError(
            f"spool table {checked_table} is not finalized"
        )
    return int(row[1]), int(row[2])


def _canonical_json(value: object) -> bytes:
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
    ).encode("ascii")


def streamed_stable_digest(
    values: Mapping[str, object],
    *, sequences: Mapping[str, Callable[[], Iterable[object]]],
) -> str:
    """Hash a JSON mapping without materializing designated array values.

    The byte stream is exactly the one produced by ``stable_digest``'s
    canonical ``json.dumps`` invocation.  Keeping this helper independent of
    the row spool makes identity preservation directly testable.
    """

    overlap = set(values) & set(sequences)
    if overlap:
        raise Plan27SpoolError(
            f"streamed identity repeats mapping keys: {sorted(overlap)}"
        )
    digest = hashlib.sha256()
    digest.update(b"{")
    first_key = True
    for key in sorted((*values, *sequences)):
        if not first_key:
            digest.update(b",")
        first_key = False
        digest.update(_canonical_json(key))
        digest.update(b":")
        if key in sequences:
            digest.update(b"[")
            first_value = True
            for value in sequences[key]():
                if not first_value:
                    digest.update(b",")
                first_value = False
                digest.update(_canonical_json(value))
            digest.update(b"]")
        else:
            digest.update(_canonical_json(values[key]))
    digest.update(b"}")
    return digest.hexdigest()


def encode_row(value: object) -> bytes:
    """Encode one locally produced immutable row independently."""

    return zlib.compress(pickle.dumps(value, protocol=5), level=1)


def decode_row(value: bytes) -> object:
    """Decode one trusted row from the campaign-owned temporary spool."""

    return pickle.loads(zlib.decompress(value))


class SQLiteSpool:
    """A bounded writer for one coordinator-owned temporary SQLite file."""

    def __init__(
        self, path: str | os.PathLike[str], *, durable: bool = False,
    ) -> None:
        self.path = str(Path(path).resolve())
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(self.path)
        if durable:
            # A resumable spool is a cross-process checkpoint authority, not
            # disposable scratch.  A rollback journal plus FULL sync keeps
            # rows and their candidate-boundary metadata one atomic commit
            # even under abrupt process loss.
            self.connection.execute("PRAGMA journal_mode=DELETE")
            self.connection.execute("PRAGMA synchronous=FULL")
        else:
            self.connection.execute("PRAGMA journal_mode=OFF")
            self.connection.execute("PRAGMA synchronous=OFF")
        self.connection.execute("PRAGMA temp_store=FILE")
        self.connection.execute("PRAGMA cache_size=-8192")
        self.connection.execute(
            "CREATE TABLE IF NOT EXISTS plan27_meta ("
            "scope TEXT NOT NULL, key TEXT NOT NULL, value TEXT NOT NULL, "
            "PRIMARY KEY(scope,key))"
        )
        self.connection.execute(
            "CREATE TABLE IF NOT EXISTS plan27_spool_tables ("
            "table_name TEXT PRIMARY KEY, lifecycle TEXT NOT NULL, "
            "generation INTEGER NOT NULL, row_count INTEGER)"
        )
        self.connection.commit()
        self._states = {
            str(name): str(state) for name, state in self.connection.execute(
                "SELECT table_name,lifecycle FROM plan27_spool_tables"
            )
        }

    def _invalidate_completion(self) -> None:
        self.connection.execute(
            "UPDATE plan27_meta SET value='false' "
            "WHERE key IN ('complete','enumeration_complete',"
            "'scientific_complete')"
        )

    def reset(self, name: str) -> None:
        table = _table(name)
        try:
            self.connection.execute("BEGIN IMMEDIATE")
            self._invalidate_completion()
            prior = self.connection.execute(
                "SELECT generation FROM plan27_spool_tables "
                "WHERE table_name=?", (table,),
            ).fetchone()
            generation = 1 if prior is None else int(prior[0]) + 1
            self.connection.execute(
                "INSERT OR REPLACE INTO plan27_spool_tables"
                "(table_name,lifecycle,generation,row_count) VALUES(?,?,?,?)",
                (table, _APPENDING, generation, None),
            )
            self.connection.execute(f"DROP TABLE IF EXISTS {table}")
            # INTEGER PRIMARY KEY is the table's append ordinal/rowid, not a
            # secondary index.  Scientific hash IDs remain ordinary data
            # until the one-shot finalization pass.
            self.connection.execute(
                f"CREATE TABLE {table} ("
                "ordinal INTEGER PRIMARY KEY, row_id TEXT NOT NULL, "
                "parent_id TEXT, category TEXT, "
                "flag INTEGER NOT NULL DEFAULT 0, payload BLOB NOT NULL)"
            )
            self.connection.commit()
        except BaseException:
            self.connection.rollback()
            raise
        self._states[table] = _APPENDING

    def reset_projection(self, name: str) -> None:
        """Create a payload-free row-ID projection table.

        Projection rows name scientific objects which are deterministically
        reconstructed from a parent population.  Keeping only their IDs and
        parent links avoids a second copy of the parent-derived payload.
        """

        table = _table(name)
        try:
            self.connection.execute("BEGIN IMMEDIATE")
            self._invalidate_completion()
            prior = self.connection.execute(
                "SELECT generation FROM plan27_spool_tables "
                "WHERE table_name=?", (table,),
            ).fetchone()
            generation = 1 if prior is None else int(prior[0]) + 1
            self.connection.execute(
                "INSERT OR REPLACE INTO plan27_spool_tables"
                "(table_name,lifecycle,generation,row_count) VALUES(?,?,?,?)",
                (table, _APPENDING, generation, None),
            )
            self.connection.execute(f"DROP TABLE IF EXISTS {table}")
            self.connection.execute(
                f"CREATE TABLE {table} ("
                "ordinal INTEGER PRIMARY KEY, row_id TEXT NOT NULL, "
                "parent_id TEXT NOT NULL, category TEXT, "
                "flag INTEGER NOT NULL DEFAULT 0)"
            )
            self.connection.commit()
        except BaseException:
            self.connection.rollback()
            raise
        self._states[table] = _APPENDING

    def reset_regenerable(self, name: str) -> None:
        """Create a row table whose payload is an optional recovery cache."""

        table = _table(name)
        try:
            self.connection.execute("BEGIN IMMEDIATE")
            self._invalidate_completion()
            prior = self.connection.execute(
                "SELECT generation FROM plan27_spool_tables "
                "WHERE table_name=?", (table,),
            ).fetchone()
            generation = 1 if prior is None else int(prior[0]) + 1
            self.connection.execute(
                "INSERT OR REPLACE INTO plan27_spool_tables"
                "(table_name,lifecycle,generation,row_count) VALUES(?,?,?,?)",
                (table, _APPENDING, generation, None),
            )
            self.connection.execute(f"DROP TABLE IF EXISTS {table}")
            self.connection.execute(
                f"CREATE TABLE {table} ("
                "ordinal INTEGER PRIMARY KEY, row_id TEXT NOT NULL, "
                "parent_id TEXT NOT NULL, category TEXT, "
                "flag INTEGER NOT NULL DEFAULT 0, payload BLOB)"
            )
            self.connection.commit()
        except BaseException:
            self.connection.rollback()
            raise
        self._states[table] = _APPENDING

    def insert_regenerable(
        self, name: str, *, row_id: str, parent_id: str,
        category: str | None = None, flag: bool = False,
        payload: bytes | None = None,
    ) -> None:
        """Append a coordinate row, optionally retaining a recovery cache."""

        table = _table(name)
        if self._states.get(table) != _APPENDING:
            raise Plan27SpoolError(
                f"spool table {table} is not open for append"
            )
        self.connection.execute(
            f"INSERT INTO {table}"
            "(row_id,parent_id,category,flag,payload) VALUES(?,?,?,?,?)",
            (row_id, parent_id, category, int(flag), payload),
        )

    def insert_projection(
        self, name: str, *, row_id: str, parent_id: str,
        category: str | None = None, flag: bool = False,
    ) -> None:
        """Append one payload-free, parent-derived scientific identity."""

        table = _table(name)
        if self._states.get(table) != _APPENDING:
            raise Plan27SpoolError(
                f"spool table {table} is not open for append"
            )
        self.connection.execute(
            f"INSERT INTO {table}(row_id,parent_id,category,flag) "
            "VALUES(?,?,?,?)",
            (row_id, parent_id, category, int(flag)),
        )

    def insert(
        self, name: str, *, row_id: str, payload: bytes,
        parent_id: str | None = None, category: str | None = None,
        flag: bool = False,
    ) -> None:
        table = _table(name)
        if self._states.get(table) != _APPENDING:
            raise Plan27SpoolError(
                f"spool table {table} is not open for append"
            )
        self.connection.execute(
            f"INSERT INTO {table}"
            "(row_id,parent_id,category,flag,payload) VALUES(?,?,?,?,?)",
            (row_id, parent_id, category, int(flag), payload),
        )

    def finalize(self, name: str) -> int:
        """Freeze one append table and build its canonical lookup indexes.

        Unique-ID validation and both indexes are one SQLite transaction.  A
        duplicate or index failure leaves the table APPENDING, its stage
        completion false, and no partially published index set.
        """

        return self.finalize_many((name,))[0]

    def finalize_many(self, names: Sequence[str]) -> tuple[int, ...]:
        """Atomically freeze every table in one multi-table stage."""

        tables = tuple(_table(name) for name in names)
        if not tables or len(tables) != len(set(tables)):
            raise Plan27SpoolError("finalize table set is empty or repeated")
        for table in tables:
            if self._states.get(table) != _APPENDING:
                raise Plan27SpoolError(
                    f"spool table {table} is not awaiting finalization"
                )
        self.connection.commit()
        try:
            self.connection.execute("BEGIN IMMEDIATE")
            self._invalidate_completion()
            counts = []
            for table in tables:
                row = self.connection.execute(
                    "SELECT lifecycle FROM plan27_spool_tables "
                    "WHERE table_name=?", (table,),
                ).fetchone()
                if row != (_APPENDING,):
                    raise Plan27SpoolError(
                        f"spool table {table} lifecycle changed before finalize"
                    )
                self.connection.execute(
                    f"CREATE UNIQUE INDEX {table}_row_id ON {table}(row_id)"
                )
                self.connection.execute(
                    f"CREATE INDEX {table}_parent_row_id "
                    f"ON {table}(parent_id,row_id)"
                )
                count = int(self.connection.execute(
                    f"SELECT COUNT(*) FROM {table}"
                ).fetchone()[0])
                counts.append(count)
                self.connection.execute(
                    "UPDATE plan27_spool_tables SET lifecycle=?,row_count=? "
                    "WHERE table_name=?", (_FINALIZED, count, table),
                )
            self.connection.commit()
        except sqlite3.IntegrityError as error:
            self.connection.rollback()
            raise Plan27SpoolError(
                "one spool table repeats a row identity"
            ) from error
        except BaseException:
            self.connection.rollback()
            raise
        for table in tables:
            self._states[table] = _FINALIZED
        return tuple(counts)

    def commit(self) -> None:
        self.connection.commit()

    def set_meta(self, scope: str, **values: object) -> None:
        if values.get("complete") is True:
            unfinished = self.connection.execute(
                "SELECT table_name FROM plan27_spool_tables "
                "WHERE lifecycle != ? ORDER BY table_name LIMIT 1",
                (_FINALIZED,),
            ).fetchone()
            if unfinished is not None:
                raise Plan27SpoolError(
                    "cannot publish a complete stage with an unfinalized "
                    f"table: {unfinished[0]}"
                )
        rows = tuple((scope, key, _canonical_json(value).decode("ascii"))
                     for key, value in values.items())
        self.connection.executemany(
            "INSERT OR REPLACE INTO plan27_meta(scope,key,value) VALUES(?,?,?)",
            rows,
        )
        self.connection.commit()

    def close(self) -> None:
        self.connection.close()

    def __enter__(self) -> "SQLiteSpool":
        return self

    def __exit__(self, *_error: object) -> None:
        self.close()


class SQLiteRowView(Sequence[T], Generic[T]):
    """A repeatable canonical-order view which opens no persistent handle."""

    def __init__(
        self, path: str | os.PathLike[str], table: str,
        decoder: Callable[[bytes], T], *, limit: int | None = None,
        where_sql: str = "", where_parameters: Sequence[object] = (),
    ) -> None:
        self.path = str(Path(path).resolve())
        self.table = _table(table)
        self.decoder = decoder
        self.limit = limit
        self.where_sql = str(where_sql).strip()
        self.where_parameters = tuple(where_parameters)
        if self.limit is not None and (
            type(self.limit) is not int or self.limit < 0
        ):
            raise Plan27SpoolError("row-view limit is malformed")
        self._generation = self._check_finalized()

    def _check_finalized(
        self, connection: sqlite3.Connection | None = None,
    ) -> int:
        if not Path(self.path).is_file():
            raise Plan27SpoolError("row-view spool path is absent")
        own_connection = connection is None
        checked = sqlite3.connect(self.path) if own_connection else connection
        assert checked is not None
        try:
            row = checked.execute(
                "SELECT lifecycle,generation FROM plan27_spool_tables "
                "WHERE table_name=?", (self.table,),
            ).fetchone()
        except sqlite3.Error as error:
            raise Plan27SpoolError(
                f"spool table {self.table} has no finalized lifecycle"
            ) from error
        finally:
            if own_connection:
                checked.close()
        if row is None or str(row[0]) != _FINALIZED:
            raise Plan27SpoolError(
                f"spool table {self.table} is not finalized"
            )
        generation = int(row[1])
        previous = getattr(self, "_generation", generation)
        if generation != previous:
            raise Plan27SpoolError(
                f"spool table {self.table} was reset after view creation"
            )
        return generation

    @property
    def is_spooled(self) -> bool:
        return True

    def _selection(self, column: str) -> tuple[str, tuple[object, ...]]:
        if column not in {
            "row_id", "payload", "category", "flag", "row_id,payload",
        }:
            raise Plan27SpoolError("row-view selected an undeclared column")
        query = f"SELECT {column} FROM {self.table}"
        if self.where_sql:
            query += " WHERE " + self.where_sql
        query += " ORDER BY row_id"
        parameters = self.where_parameters
        if self.limit is not None:
            query += " LIMIT ?"
            parameters = (*parameters, self.limit)
        return query, parameters

    def __len__(self) -> int:
        inner, parameters = self._selection("row_id")
        query = "SELECT COUNT(*) FROM (" + inner + ")"
        with closing(sqlite3.connect(self.path)) as connection:
            self._check_finalized(connection)
            row = connection.execute(query, parameters).fetchone()
        return 0 if row is None else int(row[0])

    def __iter__(self) -> Iterator[T]:
        query, parameters = self._selection("payload")
        with closing(sqlite3.connect(self.path)) as connection:
            self._check_finalized(connection)
            cursor = connection.execute(query, parameters)
            for payload, in cursor:
                yield self.decoder(payload)

    def ids(self) -> Iterator[str]:
        query, parameters = self._selection("row_id")
        with closing(sqlite3.connect(self.path)) as connection:
            self._check_finalized(connection)
            cursor = connection.execute(query, parameters)
            for row_id, in cursor:
                yield str(row_id)

    def id_at(self, index: int) -> str:
        if type(index) is not int:
            raise TypeError("row index must be an integer")
        size = len(self)
        if index < 0:
            index += size
        if index < 0 or index >= size:
            raise IndexError(index)
        query = f"SELECT row_id FROM {self.table}"
        parameters: tuple[object, ...] = self.where_parameters
        if self.where_sql:
            query += " WHERE " + self.where_sql
        query += " ORDER BY row_id LIMIT 1 OFFSET ?"
        parameters = (*parameters, index)
        with closing(sqlite3.connect(self.path)) as connection:
            self._check_finalized(connection)
            row = connection.execute(query, parameters).fetchone()
        if row is None:
            raise IndexError(index)
        return str(row[0])

    def get_by_id(self, row_id: str) -> T:
        inner, parameters = self._selection("row_id,payload")
        query = "SELECT payload FROM (" + inner + ") WHERE row_id=?"
        with closing(sqlite3.connect(self.path)) as connection:
            self._check_finalized(connection)
            row = connection.execute(query, (*parameters, row_id)).fetchone()
        if row is None:
            raise KeyError(row_id)
        return self.decoder(row[0])

    def category_counts(self) -> tuple[tuple[str, int], ...]:
        inner, parameters = self._selection("category")
        query = (
            "SELECT category,COUNT(*) FROM (" + inner
            + ") GROUP BY category ORDER BY category"
        )
        with closing(sqlite3.connect(self.path)) as connection:
            self._check_finalized(connection)
            rows = connection.execute(query, parameters).fetchall()
        return tuple((str(category), int(count))
                     for category, count in rows)

    def flagged_category_counts(self) -> tuple[tuple[str, int], ...]:
        query = f"SELECT category,flag FROM {self.table}"
        parameters = self.where_parameters
        if self.where_sql:
            query += " WHERE " + self.where_sql
        query += " ORDER BY row_id"
        if self.limit is not None:
            query += " LIMIT ?"
            parameters = (*parameters, self.limit)
        outer = (
            "SELECT category,COUNT(*) FROM (" + query
            + ") WHERE flag != 0 GROUP BY category ORDER BY category"
        )
        with closing(sqlite3.connect(self.path)) as connection:
            self._check_finalized(connection)
            rows = connection.execute(outer, parameters).fetchall()
        return tuple((str(category), int(count))
                     for category, count in rows)

    @overload
    def __getitem__(self, index: int) -> T: ...

    @overload
    def __getitem__(self, index: slice) -> tuple[T, ...]: ...

    def __getitem__(self, index: int | slice) -> T | tuple[T, ...]:
        if isinstance(index, slice):
            return tuple(self)[index]
        size = len(self)
        if index < 0:
            index += size
        if index < 0 or index >= size:
            raise IndexError(index)
        row_id = self.id_at(index)
        try:
            return self.get_by_id(row_id)
        except KeyError as error:
            raise IndexError(index) from error


__all__ = [
    "Plan27SpoolError", "SQLiteRowView", "SQLiteSpool", "decode_row",
    "encode_row", "finalize_append_tables", "register_append_tables",
    "require_finalized_table", "streamed_stable_digest",
]
