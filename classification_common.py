"""Strict helpers shared by the Plan-5 Phase-6 classification attempts.

The Phase-6 reports are evidence candidates, not trust-bearing input.  Public
loaders therefore admit only a bounded, duplicate-free JSON value made from
exact built-in types before any caller-controlled comparison or arithmetic.
"""

from __future__ import annotations

from hashlib import sha256
import json
import os
from pathlib import Path
import stat
from typing import Mapping


MAX_PHASE6_JSON_BYTES = 16 * 1024 * 1024
MAX_PHASE6_JSON_DEPTH = 64
MAX_PHASE6_JSON_NODES = 400_000
MAX_PHASE6_JSON_INTEGER_DIGITS = 128
MAX_PHASE6_JSON_TEXT = 16_384
MAX_PHASE6_HASH_BYTES = 64 * 1024 * 1024
LEDGER_SCHEMA = "P5-COVERAGE-LEDGER-V1"
_PATH_TYPE = type(Path("."))


class Phase6SchemaError(ValueError):
    """A Phase-6 report, ledger, or certificate is malformed."""


def canonical_json_bytes(value: object) -> bytes:
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
        allow_nan=False,
    ).encode("ascii")


def canonical_sha256(value: object) -> str:
    return sha256(canonical_json_bytes(value)).hexdigest()


def file_sha256(path: Path) -> str:
    if type(path) is not _PATH_TYPE:
        raise Phase6SchemaError("SHA-256 path must be an exact Path")
    return sha256(_read_regular_nonsymlink(path, MAX_PHASE6_HASH_BYTES)).hexdigest()


def _bounded_int_token(token: str) -> int:
    digits = token.lstrip("-")
    if len(digits) > MAX_PHASE6_JSON_INTEGER_DIGITS:
        raise Phase6SchemaError("JSON integer exceeds the Phase-6 digit cap")
    return int(token)


def _reject_float(token: str) -> object:
    del token
    raise Phase6SchemaError("JSON floating-point values are forbidden")


def _reject_constant(token: str) -> object:
    del token
    raise Phase6SchemaError("JSON non-finite constants are forbidden")


def _reject_duplicates(pairs: list[tuple[str, object]]) -> dict[str, object]:
    output: dict[str, object] = {}
    for key, value in pairs:
        if key in output:
            raise Phase6SchemaError("duplicate JSON object key")
        output[key] = value
    return output


def normalize_json(
    value: object,
    *,
    max_depth: int = MAX_PHASE6_JSON_DEPTH,
    max_nodes: int = MAX_PHASE6_JSON_NODES,
) -> object:
    """Copy a strict bounded JSON tree, rejecting subclasses and iterators."""

    if (type(max_depth) is not int or max_depth < 0
            or type(max_nodes) is not int or max_nodes < 1):
        raise Phase6SchemaError("JSON normalization caps are malformed")
    nodes = 0

    def visit(item: object, depth: int) -> object:
        nonlocal nodes
        nodes += 1
        if nodes > max_nodes:
            raise Phase6SchemaError("JSON value exceeds the Phase-6 node cap")
        if depth > max_depth:
            raise Phase6SchemaError("JSON value exceeds the Phase-6 depth cap")
        if item is None or type(item) is bool:
            return item
        if type(item) is int:
            if len(str(abs(item))) > MAX_PHASE6_JSON_INTEGER_DIGITS:
                raise Phase6SchemaError("JSON integer exceeds the Phase-6 digit cap")
            return item
        if type(item) is str:
            if not item or len(item) > MAX_PHASE6_JSON_TEXT:
                raise Phase6SchemaError("JSON text is empty or oversized")
            return item
        if type(item) is list:
            return [visit(child, depth + 1) for child in item]
        if type(item) is dict:
            if len(item) > max_nodes:
                raise Phase6SchemaError("JSON object exceeds the Phase-6 field cap")
            output: dict[str, object] = {}
            for key, child in item.items():
                if type(key) is not str or not key or len(key) > 256:
                    raise Phase6SchemaError("JSON object key is malformed")
                output[key] = visit(child, depth + 1)
            return output
        raise Phase6SchemaError("Phase-6 JSON uses a noncanonical value type")

    return visit(value, 0)


def _read_regular_nonsymlink(path: Path, byte_cap: int) -> bytes:
    if type(path) is not _PATH_TYPE or type(byte_cap) is not int or byte_cap < 1:
        raise Phase6SchemaError("bounded report path or byte cap is malformed")
    try:
        before = path.lstat()
    except OSError as exc:
        raise Phase6SchemaError(f"cannot inspect Phase-6 JSON: {exc}") from exc
    if (not stat.S_ISREG(before.st_mode) or stat.S_ISLNK(before.st_mode)
            or before.st_size > byte_cap):
        raise Phase6SchemaError("Phase-6 JSON must be a bounded regular nonsymlink")
    flags = os.O_RDONLY | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOFOLLOW", 0)
    try:
        descriptor = os.open(path, flags)
    except OSError as exc:
        raise Phase6SchemaError(f"cannot safely open Phase-6 JSON: {exc}") from exc
    def identity(metadata: os.stat_result) -> tuple[int, int, int, int, int]:
        return (
            metadata.st_dev, metadata.st_ino, metadata.st_size,
            metadata.st_mtime_ns, metadata.st_ctime_ns,
        )

    try:
        opened = os.fstat(descriptor)
        if (not stat.S_ISREG(opened.st_mode)
                or identity(opened) != identity(before)
                or opened.st_size > byte_cap):
            raise Phase6SchemaError("Phase-6 JSON changed during safe open")
        chunks: list[bytes] = []
        remaining = byte_cap + 1
        while remaining:
            chunk = os.read(descriptor, min(65_536, remaining))
            if not chunk:
                break
            chunks.append(chunk)
            remaining -= len(chunk)
        raw = b"".join(chunks)
        if len(raw) > byte_cap or len(raw) != opened.st_size:
            raise Phase6SchemaError("Phase-6 JSON exceeds its byte cap or changed")
        after = os.fstat(descriptor)
        if (not stat.S_ISREG(after.st_mode)
                or identity(after) != identity(opened)):
            raise Phase6SchemaError("Phase-6 JSON changed while being read")
        final_path = path.lstat()
        if (not stat.S_ISREG(final_path.st_mode)
                or stat.S_ISLNK(final_path.st_mode)
                or identity(final_path) != identity(after)):
            raise Phase6SchemaError(
                "Phase-6 JSON pathname changed while being read")
        return raw
    except OSError as exc:
        raise Phase6SchemaError(f"cannot safely read Phase-6 JSON: {exc}") from exc
    finally:
        try:
            os.close(descriptor)
        except OSError:
            pass


def _parse_json_bytes(raw: bytes) -> object:
    try:
        text = raw.decode("utf-8", errors="strict")
        value = json.loads(
            text,
            object_pairs_hook=_reject_duplicates,
            parse_int=_bounded_int_token,
            parse_float=_reject_float,
            parse_constant=_reject_constant,
        )
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise Phase6SchemaError("Phase-6 JSON is not strict UTF-8 JSON") from exc
    return normalize_json(value)


def load_json(path: Path, *, byte_cap: int = MAX_PHASE6_JSON_BYTES) -> object:
    return _parse_json_bytes(_read_regular_nonsymlink(path, byte_cap))


def load_json_with_sha256(
    path: Path, *, byte_cap: int = MAX_PHASE6_JSON_BYTES,
) -> tuple[object, str]:
    """Parse and hash one post-read-reconciled descriptor snapshot."""

    raw = _read_regular_nonsymlink(path, byte_cap)
    return _parse_json_bytes(raw), sha256(raw).hexdigest()


def load_text_with_sha256(
    path: Path, *, byte_cap: int = MAX_PHASE6_HASH_BYTES,
) -> tuple[str, str]:
    """Decode and hash one post-read-reconciled UTF-8 text snapshot."""

    raw = _read_regular_nonsymlink(path, byte_cap)
    try:
        return raw.decode("utf-8", errors="strict"), sha256(raw).hexdigest()
    except UnicodeError as exc:
        raise Phase6SchemaError("Phase-6 text is not strict UTF-8") from exc


def require_exact(value: object, expected: object, label: str) -> dict[str, object]:
    if type(label) is not str or not label:
        raise Phase6SchemaError("exact-report label is malformed")
    normalized = normalize_json(value)
    canonical_expected = normalize_json(expected)
    if canonical_json_bytes(normalized) != canonical_json_bytes(canonical_expected):
        raise Phase6SchemaError(f"{label} differs from deterministic recomputation")
    if type(normalized) is not dict:
        raise Phase6SchemaError(f"{label} root must be an object")
    return normalized


def ledger_entry(
    *,
    row_id: str,
    universe_id: str,
    branch_id: str,
    disposition: str,
    cap: str | None,
    evidence: list[str],
    unexplored: list[str],
) -> dict[str, object]:
    if type(disposition) is not str or disposition not in {
        "exact-positive", "exact-negative", "capped-inconclusive", "open"
    }:
        raise Phase6SchemaError("coverage entry has an illegal disposition")
    for text in (row_id, universe_id, branch_id):
        if type(text) is not str or not text:
            raise Phase6SchemaError("coverage identity is malformed")
    if cap is not None and (type(cap) is not str or not cap):
        raise Phase6SchemaError("coverage cap is malformed")
    if (type(evidence) is not list or type(unexplored) is not list
            or any(type(item) is not str or not item for item in evidence + unexplored)):
        raise Phase6SchemaError("coverage evidence/frontier is malformed")
    return {
        "row_id": row_id,
        "universe_id": universe_id,
        "branch_id": branch_id,
        "disposition": disposition,
        "cap": cap,
        "evidence": evidence,
        "unexplored": unexplored,
    }


def taxonomy_phase6_rows(path: Path) -> tuple[dict[str, object], ...]:
    value = load_json(path)
    if type(value) is not dict or type(value.get("normative_rows")) is not list:
        raise Phase6SchemaError("taxonomy lacks normative rows")
    rows = tuple(
        row for row in value["normative_rows"]
        if type(row) is dict and row.get("phase") == 6
    )
    if not rows or any(type(row.get("id")) is not str for row in rows):
        raise Phase6SchemaError("taxonomy Phase-6 row domain is malformed")
    return rows


def phase6_row_index(path: Path) -> Mapping[str, dict[str, object]]:
    rows = taxonomy_phase6_rows(path)
    output = {str(row["id"]): row for row in rows}
    if len(output) != len(rows):
        raise Phase6SchemaError("taxonomy has duplicate Phase-6 rows")
    return output


__all__ = [
    "LEDGER_SCHEMA", "MAX_PHASE6_JSON_BYTES", "Phase6SchemaError",
    "canonical_json_bytes", "canonical_sha256", "file_sha256", "ledger_entry",
    "load_json", "load_json_with_sha256", "load_text_with_sha256",
    "normalize_json", "phase6_row_index", "require_exact",
    "taxonomy_phase6_rows",
]
