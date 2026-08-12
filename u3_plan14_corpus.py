"""Offline, checksum-gated corpus teachers for Plan 14.

The repository intentionally contains only the pinned manifest.  A caller may
name an external cache; all four schemes must import and pass their integral
Brent checks before any teacher is reported.  This module never fetches.
"""

from __future__ import annotations

from collections import Counter
from pathlib import Path

from brent import check_brent, matrix_multiplication_target
from n3_corpus import (
    CANONICAL_ENTRY_ORDER,
    N3CacheCorruptError,
    N3CacheMissingError,
    N3CorpusError,
    import_cached_scheme,
    load_n3_manifest,
)
from tensor_scheme import Decomposition, MatrixFormat, RankOneTerm
from u3_branch import stable_digest
from u3_compiler import compile_columns
from u3_moves import corners


class Plan14CorpusError(ValueError):
    """A requested complete corpus teacher replay failed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan14CorpusError(message)


def _restriction_factors(term, corner):
    i_values, j_values, k_values = corner
    coordinates = (
        tuple((i, j) for i in i_values for j in j_values),
        tuple((j, k) for j in j_values for k in k_values),
        tuple((i, k) for i in i_values for k in k_values),
    )
    return tuple(tuple(term.factors[factor][3 * row + column]
                       for row, column in coordinates[factor])
                 for factor in range(3))


def _global_support_masks(term) -> tuple[int, int, int]:
    return tuple(sum(1 << index for index, value in enumerate(factor) if value)
                 for factor in term.factors)  # type: ignore[return-value]


def _matrix2_rank(factor) -> int:
    """Exact rank of a row-major two-by-two restricted factor."""

    _require(len(factor) == 4, "restricted factor is not two by two")
    if not any(factor):
        return 0
    determinant = factor[0] * factor[3] - factor[1] * factor[2]
    return 2 if determinant else 1


def _corner_teacher_rows(entry_id: str, decomposition) -> tuple[dict[str, object], ...]:
    key_to_column = {record.factor_support_masks: record.index
                     for record in compile_columns()}
    rows = []
    for corner_ordinal, corner in enumerate(corners()):
        slots = []
        active_terms = []
        for slot, term in enumerate(decomposition.terms):
            restricted = _restriction_factors(term, corner)
            nonzero = all(any(value for value in factor) for factor in restricted)
            global_masks = _global_support_masks(term)
            cap_two = all(mask.bit_count() <= 2 for mask in global_masks)
            column = key_to_column.get(global_masks) if cap_two else None
            axes = (
                tuple(3 * i + j for i in corner[0] for j in corner[1]),
                tuple(3 * j + k for j in corner[1] for k in corner[2]),
                tuple(3 * i + k for i in corner[0] for k in corner[2]),
            )
            outside = tuple(tuple(
                (index, int(value)) for index, value in enumerate(term.factors[factor])
                if value and index not in set(axes[factor])
            ) for factor in range(3))
            has_leakage = nonzero and any(outside_factor for outside_factor in outside)
            spatial = "junction" if has_leakage else ("pure" if nonzero else "margin")
            slots.append({
                "slot": slot,
                "role": "leaking" if has_leakage else ("pure" if nonzero else "vanishing"),
                "spatial_class": spatial,
                "restricted_factors": [list(map(int, factor))
                                       for factor in restricted],
                "restricted_factor_ranks": [
                    _matrix2_rank(factor) for factor in restricted
                ],
                "global_factors": [list(map(int, factor)) for factor in term.factors],
                "exterior_factor_entries": [[list(item) for item in factor]
                                            for factor in outside],
                "global_factor_support_masks": list(global_masks),
                "cap_two_column": column,
            })
            if nonzero:
                active_terms.append(RankOneTerm(
                    MatrixFormat(2, 2, 2).tensor_space(decomposition.space.ring),
                    restricted,
                ))
        restricted_decomposition = Decomposition(
            MatrixFormat(2, 2, 2).tensor_space(decomposition.space.ring),
            tuple(active_terms),
        )
        _require(check_brent(
            restricted_decomposition,
            matrix_multiplication_target(
                MatrixFormat(2, 2, 2), decomposition.space.ring,
            ),
        ).valid, "corpus corner restriction failed exact M2 replay")
        rows.append({
            "entry_id": entry_id,
            "corner_ordinal": corner_ordinal,
            "corner": [list(pair) for pair in corner],
            "active_slot_count": len(active_terms),
            "slots": slots,
            "active_slot_ids": [row["slot"] for row in slots
                                if row["role"] != "vanishing"],
            "pure_slot_count": sum(row["role"] == "pure" for row in slots),
            "leaking_slot_count": sum(row["role"] == "leaking" for row in slots),
            "vanishing_slot_count": sum(row["role"] == "vanishing" for row in slots),
            "canonical_m2_target_verified": True,
            "seven_active": len(active_terms) == 7,
        })
    return tuple(rows)


def corpus_teacher_report(
    cache_dir: str | Path | None = None,
    *,
    require_complete_corpus: bool = False,
) -> dict[str, object]:
    """Return teachers only after all pinned payloads import successfully.

    With no cache, the scientifically neutral prerequisite-missing result is
    returned.  If ``require_complete_corpus`` is true, missing or corrupt data
    raises instead; partial teachers are never emitted.
    """

    _require(type(require_complete_corpus) is bool,
             "require-complete-corpus flag is malformed")
    manifest = load_n3_manifest()
    _require(tuple(entry.entry_id for entry in manifest.entries)
             == CANONICAL_ENTRY_ORDER,
             "pinned corpus entry order changed")
    if cache_dir is None:
        if require_complete_corpus:
            raise Plan14CorpusError("complete external corpus cache is required")
        return {
            "kind": "plan14_corpus_teacher_report",
            "corpus_status": "prerequisite_missing",
            "scientific_teacher_count": 0,
            "manifest_entry_count": len(manifest.entries),
            "network_accessed": False,
            "partial_claims_emitted": False,
        }

    imported = []
    try:
        for entry_id in CANONICAL_ENTRY_ORDER:
            imported.append(import_cached_scheme(entry_id, cache_dir))
    except (N3CacheMissingError, N3CacheCorruptError, N3CorpusError) as exc:
        if require_complete_corpus:
            raise Plan14CorpusError(
                "complete checksum-bound corpus replay failed"
            ) from exc
        return {
            "kind": "plan14_corpus_teacher_report",
            "corpus_status": "prerequisite_missing",
            "scientific_teacher_count": 0,
            "manifest_entry_count": len(manifest.entries),
            "network_accessed": False,
            "partial_claims_emitted": False,
        }

    rows = []
    seven = Counter()
    target = matrix_multiplication_target(MatrixFormat(3, 3, 3))
    for scheme in imported:
        _require(check_brent(scheme.decomposition, target).valid,
                 "cached corpus parent failed live Brent replay")
        entry_rows = _corner_teacher_rows(scheme.entry.entry_id, scheme.decomposition)
        rows.extend(entry_rows)
        seven[scheme.entry.entry_id] = sum(row["seven_active"] for row in entry_rows)
    payload = {
        "schema": "plan14_complete_corpus_teachers_v1",
        "entries": list(CANONICAL_ENTRY_ORDER),
        "seven_active_counts": dict(sorted(seven.items())),
        "rows": rows,
    }
    return {
        "kind": "plan14_corpus_teacher_report",
        "corpus_status": "complete",
        "scientific_teacher_count": len(rows),
        "scheme_count": len(imported),
        "corner_count_per_scheme": len(corners()),
        "seven_active_counts": dict(sorted(seven.items())),
        "rows": rows,
        "payload_sha256": stable_digest(payload),
        "network_accessed": False,
        "partial_claims_emitted": False,
        "local_factorization_claimed": False,
    }


__all__ = ["Plan14CorpusError", "corpus_teacher_report"]
