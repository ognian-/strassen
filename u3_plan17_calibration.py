#!/usr/bin/env python3
"""Block-portability and chart-normal controls for Plan 17.

An exact factorization identity is portable as tensor algebra even when the
rooted derivation that exposes its four source terms is not portable.  This
module reports those facts separately for the coordinate and sheared block
teachers and preserves Plan 14's six chart-normal families as annotations,
never rounded dictionary moves.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Sequence

from plan14_records import SparseEntries, add_sparse, negate_sparse
from u3_branch import stable_digest
from u3_plan14_atoms import ExactPresentationTerm


class Plan17CalibrationError(ValueError):
    """A block route or chart-normal control was misclassified."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan17CalibrationError(message)


TermKey = tuple[int, SparseEntries]


def _term_key(term: ExactPresentationTerm) -> TermKey:
    return term.column_index, term.signed_entries


def _witness_term(value: object) -> ExactPresentationTerm:
    if isinstance(value, ExactPresentationTerm):
        return value
    for name in ("term", "exact_term", "presentation_term"):
        term = getattr(value, name, None)
        if isinstance(term, ExactPresentationTerm):
            return term
    if (isinstance(getattr(value, "column", None), int)
            and getattr(value, "factors", None) is not None
            and getattr(value, "entries", None) is not None):
        rebuilt = ExactPresentationTerm.from_factors(
            1, value.column, value.factors,
        )
        _require(rebuilt.signed_entries == value.entries,
                 "term witness factors disagree with signed entries")
        return rebuilt
    raise Plan17CalibrationError("record exposes no exact factor-bearing term")


def _factorization_terms(value: object) -> tuple[ExactPresentationTerm, ...]:
    for name in ("refinement_terms", "f4_terms", "source_terms"):
        rows = getattr(value, name, None)
        if rows is not None:
            return tuple(_witness_term(row) for row in rows)
    raise Plan17CalibrationError("factorization exposes no refinement terms")


def _factorization_seed(value: object) -> ExactPresentationTerm:
    for name in ("primitive_seed", "seed_term", "target_term"):
        row = getattr(value, name, None)
        if row is not None:
            return _witness_term(row)
    raise Plan17CalibrationError("factorization exposes no primitive seed")


def _factorization_id(value: object) -> str:
    for name in ("factorization_id", "relation_id", "seed_factorization_id"):
        identifier = getattr(value, name, None)
        if isinstance(identifier, str):
            return identifier
    return stable_digest({
        "schema": "plan17_factorization_fallback_id_v1",
        "source": [_term_key(row) for row in _factorization_terms(value)],
        "target": _term_key(_factorization_seed(value)),
    })


def _entry_context(value: object) -> tuple[str, ...]:
    for name in ("result_derivation_ids", "result_derivation",
                 "derivation_context", "operation_ids", "production_ids"):
        rows = getattr(value, name, None)
        if rows is not None:
            data = tuple(rows)
            if data and isinstance(data[0], tuple):
                return min(data, key=lambda row: (len(row), row))
            return data
    contexts = getattr(value, "derivation_contexts", None)
    if contexts is not None:
        return min(tuple(contexts), key=lambda row: (len(row), row))
    state = getattr(value, "result_state", None)
    if state is not None:
        return min(state.derivation_contexts, key=lambda row: (len(row), row))
    raise Plan17CalibrationError("rooted entry exposes no derivation context")


def _entry_id(value: object) -> str:
    for name in ("replay_id", "entry_id", "result_state_id", "state_id"):
        identifier = getattr(value, name, None)
        if isinstance(identifier, str):
            return identifier
    return stable_digest({"schema": "plan17_entry_fallback_id_v1",
                          "record": value.to_data()})


def _block_terms(control: object) -> tuple[TermKey, ...]:
    return tuple(sorted(
        _term_key(ExactPresentationTerm.from_factors(1, column, term.factors))
        for column, term in zip(control.indices, control.decomposition.terms)
    ))


def _relation_replay(factorization: object) -> dict[str, object]:
    source = _factorization_terms(factorization)
    target = _factorization_seed(factorization)
    difference = add_sparse(
        *(term.signed_entries for term in source),
        negate_sparse(target.signed_entries),
    )
    _require(not difference,
             "factorization identity fails coefficientwise replay")
    return {
        "factorization_id": _factorization_id(factorization),
        "source_cost": len(source),
        "target_cost": 1,
        "relation_boundary_entry_count": len(difference),
        "coefficientwise_identity_verified": True,
        "equations_checked": 729,
    }


def _primitive_route_disposition(
    root_terms: Sequence[TermKey], singleton_terms: Sequence[TermKey],
    seed_term: TermKey,
) -> tuple[str, tuple[TermKey, ...]]:
    live = set(root_terms)
    missing = tuple(sorted(set(singleton_terms) - live))
    if missing:
        return "missing_exact_singleton_source", missing
    remaining = live - set(singleton_terms)
    if seed_term in remaining:
        return "primitive_seed_exact_target_collision", ()
    if any(column == seed_term[0] for column, _ in remaining):
        return "primitive_seed_support_collision", ()
    return "applicable", ()


def _patch_singletons(patch: object) -> tuple[ExactPresentationTerm, ...]:
    for name in ("missing_singletons", "missing_root_singletons",
                 "singleton_terms", "removed_singletons"):
        rows = getattr(patch, name, None)
        if rows is not None:
            return tuple(_witness_term(row) for row in rows)
    raise Plan17CalibrationError("rooted patch exposes no singleton pair")


def _patch_factorization_id(patch: object) -> str | None:
    for name in ("factorization_id", "seed_factorization_id"):
        value = getattr(patch, name, None)
        if isinstance(value, str):
            return value
    return None


def _entry_by_factorization(atlas: object) -> dict[str, object]:
    output: dict[str, object] = {}
    entries = tuple(atlas.entries)
    factorizations = tuple(atlas.factorizations)
    # Prefer an explicit binding.
    by_entry_id = {_entry_id(entry): entry for entry in entries}
    for factorization in factorizations:
        entry_id = getattr(factorization, "entry_id", None)
        if entry_id in by_entry_id:
            output[_factorization_id(factorization)] = by_entry_id[entry_id]
    for entry in entries:
        for name in ("factorization_id", "seed_factorization_id"):
            value = getattr(entry, name, None)
            if isinstance(value, str):
                output[value] = entry
    # Plan-17 replay records are canonically aligned if no explicit binding is
    # exposed; verify rather than silently truncate.
    if not output:
        _require(len(entries) == len(factorizations),
                 "entry/factorization populations do not align")
        output = {_factorization_id(factorization): entry
                  for factorization, entry in zip(factorizations, entries)}
    return output


def _patch_by_factorization(atlas: object) -> dict[str, object]:
    factorizations = tuple(atlas.factorizations)
    patches = tuple(atlas.patches)
    by_entry_id = {getattr(patch, "entry_id", None): patch
                   for patch in patches}
    explicit = {
        _factorization_id(factorization): by_entry_id[factorization.entry_id]
        for factorization in factorizations
        if getattr(factorization, "entry_id", None) in by_entry_id
    }
    explicit.update({key: patch for patch in patches
                     if (key := _patch_factorization_id(patch)) is not None})
    if explicit:
        return explicit
    _require(len(patches) == len(factorizations),
             "patch/factorization populations do not align")
    return {_factorization_id(factorization): patch
            for factorization, patch in zip(factorizations, patches)}


def _rooted_path_disposition(
    root_terms: tuple[TermKey, ...], entry: object,
    operations: object,
) -> tuple[str, int, str | None]:
    """Replay a rooted path and return its first exact failed operation."""

    context = _entry_context(entry)
    _require(len(context) == 4,
             "portability control expected a four-step result derivation")
    live = set(root_terms)
    _require(len(live) == len(root_terms)
             and len({column for column, _ in live}) == len(live),
             "block teacher is not a distinct exact-term root")
    root_set = set(root_terms)
    boundary: SparseEntries = ()
    goals: set[int] = set()

    def relative_boundary(terms: set[TermKey]) -> SparseEntries:
        return add_sparse(
            *(entries for _, entries in terms),
            *(negate_sparse(entries) for _, entries in root_set),
        )

    for ordinal, production_id in enumerate(context):
        production = operations.get(production_id)
        if production is None:
            return "absent_compact_operation", ordinal, production_id
        required = {
            _term_key(_witness_term(row))
            for row in production.required_terms
        }
        if not required <= live:
            live_columns = {column for column, _ in live}
            if {column for column, _ in required} <= live_columns:
                return "factor_or_sign_mismatch", ordinal, production_id
            return "required_exact_source_absent", ordinal, production_id
        goal_pair = production.goal_pair
        if goal_pair is not None and set(goal_pair) & goals:
            return "residual_goal_overlap", ordinal, production_id
        remaining = live - required
        remaining_columns = {column for column, _ in remaining}
        produced = {
            _term_key(_witness_term(row))
            for row in production.produced_terms
        }
        if len(produced) != len(production.produced_terms):
            return "duplicate_exact_target", ordinal, production_id
        if any(column in remaining_columns for column, _ in produced):
            return "target_column_collision", ordinal, production_id
        new_live = remaining | produced
        if len({column for column, _ in new_live}) != len(new_live):
            return "target_support_collision", ordinal, production_id
        new_boundary = add_sparse(boundary, production.boundary_entries)
        if relative_boundary(new_live) != new_boundary:
            return "relative_boundary_mismatch", ordinal, production_id
        live = new_live
        boundary = new_boundary
        if goal_pair is not None:
            goals.update(goal_pair)
    return "applicable", len(context), None


@lru_cache(maxsize=1)
def block_portability_report() -> dict[str, object]:
    """Replay identities and rooted preconditions on both block teachers."""

    from u3_plan14_blocks import (
        coordinate_block26_control, sheared_block26_control,
        verify_block_control,
    )
    from u3_plan17_replay import compile_replay_atlas

    atlas = compile_replay_atlas()
    operations = atlas.fixture.operation_by_id
    factorizations = tuple(atlas.factorizations)
    _require(len(factorizations) == 5,
             "portability campaign is not the five factorization atlas")
    patches = _patch_by_factorization(atlas)
    entries = _entry_by_factorization(atlas)
    controls = (coordinate_block26_control(), sheared_block26_control())
    rows = []
    for control in controls:
        _require(verify_block_control(control),
                 "block teacher failed inherited 729-equation replay")
        root_terms = _block_terms(control)
        for factorization in factorizations:
            factorization_id = _factorization_id(factorization)
            _require(factorization_id in patches
                     and factorization_id in entries,
                     "factorization lacks its rooted patch or entry")
            patch = patches[factorization_id]
            singleton_terms = tuple(_term_key(term)
                                    for term in _patch_singletons(patch))
            seed_term = _term_key(_factorization_seed(factorization))
            primitive_status, missing = _primitive_route_disposition(
                root_terms, singleton_terms, seed_term,
            )
            long_status, failed_ordinal, failed_operation = (
                _rooted_path_disposition(
                    root_terms, entries[factorization_id], operations,
                )
            )
            relation = _relation_replay(factorization)
            rows.append({
                "block_name": control.name,
                "block_control_sha256": control.control_sha256,
                **relation,
                "primitive_route_status": primitive_status,
                "missing_singleton_columns": [column for column, _ in missing],
                "long_rooted_route_status": long_status,
                "long_rooted_first_failed_step": failed_ordinal,
                "long_rooted_first_failed_operation_id": failed_operation,
                "portable_tensor_identity": True,
                "coordinate_derivation_claimed": (
                    primitive_status == long_status == "applicable"
                ),
            })
    coordinate_rows = [row for row in rows
                       if row["block_name"] == "coordinate-block-26"]
    sheared_rows = [row for row in rows
                    if row["block_name"] == "sheared-block-26"]
    _require(len(coordinate_rows) == len(sheared_rows) == 5,
             "block portability table lost a factorization")
    _require(all(row["primitive_route_status"] == "applicable"
                 and row["long_rooted_route_status"] == "applicable"
                 for row in coordinate_rows),
             "coordinate teacher lost an inherited short or long route")
    payload = {
        "kind": "plan17_block_portability_controls",
        "status": "complete",
        "factorization_count": len(factorizations),
        "block_teacher_count": len(controls),
        "route_check_count": len(rows),
        "coordinate_primitive_success_count": sum(
            row["primitive_route_status"] == "applicable"
            for row in coordinate_rows
        ),
        "coordinate_long_success_count": sum(
            row["long_rooted_route_status"] == "applicable"
            for row in coordinate_rows
        ),
        "sheared_primitive_success_count": sum(
            row["primitive_route_status"] == "applicable"
            for row in sheared_rows
        ),
        "sheared_long_success_count": sum(
            row["long_rooted_route_status"] == "applicable"
            for row in sheared_rows
        ),
        "rows": rows,
        "support_resemblance_promoted": False,
        "portable_identity_implies_rooted_derivation": False,
    }
    payload["block_portability_sha256"] = stable_digest(payload)
    return payload


@lru_cache(maxsize=1)
def chart_normal_control_report() -> dict[str, object]:
    """Reprice the six symbolic families as support-wall annotations only."""

    from u3_plan14_calibration import chart_flow_report

    inherited = chart_flow_report()
    records = tuple(inherited["records"])
    _require(
        inherited["status"] == "complete"
        and inherited["family_count"] == len(records) == 6
        and inherited["all_corner_pure"] is True
        and inherited["rounded_points_used"] is False,
        "Plan-14 chart-normal control changed",
    )
    _require(all(row["exceptional_parameters"] == [-1, 0]
                 and row["coefficientwise_target_verified"] is True
                 and row["all_supports_corner_pure"] is True
                 and row["rounded_points_used"] is False
                 for row in records),
             "one chart-normal family lost its exact support-wall contract")
    payload = {
        "kind": "plan17_chart_normal_negative_calibration",
        "status": "complete_annotations_only",
        "family_count": len(records),
        "family_ids": [stable_digest({
            "schema": "plan17_chart_normal_family_binding_v1",
            "operand": row["operand"],
            "off_diagonal": row["off_diagonal"],
            "record_sha256": row["record_sha256"],
        }) for row in records],
        "exceptional_parameter_set": sorted({
            point for row in records for point in row["exceptional_parameters"]
        }),
        "all_corner_pure": True,
        "generic_cap_two_count": inherited["generic_cap_two_count"],
        "coefficientwise_identity_ring": inherited[
            "coefficientwise_identity_ring"
        ],
        "rounded_points_used": False,
        "dictionary_generator_claimed": False,
        "junction_generator_claimed": False,
        "ambient_off_block_flow_claimed": False,
    }
    payload["chart_normal_calibration_sha256"] = stable_digest(payload)
    return payload


@lru_cache(maxsize=1)
def calibration_report() -> dict[str, object]:
    block = block_portability_report()
    normal = chart_normal_control_report()
    payload = {
        "kind": "plan17_portability_calibration",
        "block_teachers": block,
        "chart_normal": normal,
        "status": "complete",
    }
    payload["calibration_sha256"] = stable_digest(payload)
    return payload


__all__ = [
    "Plan17CalibrationError", "block_portability_report",
    "calibration_report", "chart_normal_control_report",
]
