#!/usr/bin/env python3
"""Complete minimum-shell unit-signing census for literal ``d602``.

This compiler deliberately bypasses Plan 23's suffix-compatibility gate.  It
reuses only the certified U2 support/sign mathematics, under Plan 26's new
literal-grounding contract.
"""

from __future__ import annotations

from collections import Counter
from types import SimpleNamespace
from typing import Sequence

from exact_linalg import Z
from plan14_records import add_sparse
from plan22_records import SourceOwnerBinding, full_witness_class_id
from plan26_fixture_data import (
    EXPECTED_INCIDENT_SUPPORTS_PER_CORNER,
    EXPECTED_NONINCIDENT_SUPPORTS_PER_CORNER,
    EXPECTED_WEIGHT3_ATOM_COUNT,
    MAX_RETAINED_INCIDENT_SUPPORTS,
    MAX_SIGNING_CANDIDATES,
    MAX_SUPPORT_ROWS,
    MINIMUM_OVERLAP_WORD,
)
from plan26_records import (
    LiteralShellCursor, LiteralShellResult, MATCH_DISPOSITIONS,
    SignedTargetRelation,
)
from tensor_scheme import MatrixFormat, RankOneTerm
from u3_branch import stable_digest
from u3_plan14_atoms import ExactPresentationTerm
from u3_plan18_cover import witness_from_rank_one
from u3_plan23_synthesis import (
    affine_signing_classes, classify_endpoint, target_support_schedule,
)


class Plan26ShellError(ValueError):
    """The literal target shell is incomplete or outside Plan 26."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan26ShellError(message)


def _witness_key(row: object) -> tuple[object, ...]:
    return (
        getattr(row, "term_key"), full_witness_class_id(row),
        getattr(row, "term_sha256"),
    )


def _oriented_terms(
    signing: object, orientation: int,
) -> tuple[ExactPresentationTerm, ExactPresentationTerm,
           ExactPresentationTerm]:
    _require(orientation in {-1, 1}, "orientation must be plus or minus one")
    rows = tuple(sorted((
        row if orientation == 1
        else row.with_presentation_sign(-row.presentation_sign)
        for row in getattr(signing, "terms")
    ), key=lambda row: row.canonical_key))
    _require(
        len(rows) == 3
        and not add_sparse(*(row.signed_entries for row in rows)),
        "operational orientation changed the exact zero relation",
    )
    return rows  # type: ignore[return-value]


def _witness(term: ExactPresentationTerm) -> object:
    space = MatrixFormat(3, 3, 3).tensor_space(Z)
    row = witness_from_rank_one(
        term.column_index, RankOneTerm(space, term.factors),
    )
    _require(row.entries == term.unsigned_entries,
             "full endpoint factors changed during witness reconstruction")
    return row


def _sides(
    terms: Sequence[ExactPresentationTerm],
) -> tuple[tuple[object, ...], tuple[object, ...]]:
    required = tuple(sorted(
        (_witness(row) for row in terms if row.presentation_sign == -1),
        key=_witness_key,
    ))
    produced = tuple(sorted(
        (_witness(row) for row in terms if row.presentation_sign == 1),
        key=_witness_key,
    ))
    _require(required and produced and len(required) + len(produced) == 3,
             "oriented atom has an empty side")
    return required, produced


def _exact_source_partition(
    required: Sequence[object], source: Sequence[SourceOwnerBinding],
) -> tuple[tuple[SourceOwnerBinding, ...], tuple[object, ...]]:
    """Injectively bind literal witnesses; never consume a gauge proxy."""

    used: set[int] = set()
    present = []
    missing = []
    for wanted in required:
        matches = tuple(
            index for index, binding in enumerate(source)
            if index not in used and binding.witness == wanted
        )
        if matches:
            chosen = min(matches, key=lambda index: (
                source[index].owners, source[index].origin, index,
            ))
            used.add(chosen)
            present.append(source[chosen])
        else:
            missing.append(wanted)
    return (
        tuple(sorted(present, key=lambda row: (
            _witness_key(row.witness), row.owners, row.origin,
        ))),
        tuple(sorted(missing, key=_witness_key)),
    )


def compile_literal_shell(
    handoff: object | None = None, *,
    maximum_candidates: int = MAX_SIGNING_CANDIDATES,
    cursor: LiteralShellCursor | None = None,
) -> LiteralShellResult:
    """Enumerate all unit signings and both orientations in the 221 shell."""

    if handoff is None:
        from u3_plan26_handoff import compile_grounding_handoff

        handoff = compile_grounding_handoff()
    _require(
        getattr(handoff, "minimum_overlap_word", None) == MINIMUM_OVERLAP_WORD
        and tuple(getattr(handoff, "supporting_corners", ()))
        and type(maximum_candidates) is int
        and 0 <= maximum_candidates <= MAX_SIGNING_CANDIDATES,
        "literal shell handoff or candidate cap is malformed",
    )
    target = getattr(handoff, "target_witness")
    cut = SimpleNamespace(
        cut_id=getattr(handoff, "cut_id"),
        missing_witness=target,
        supporting_corners=tuple(getattr(handoff, "supporting_corners")),
    )
    schedule = target_support_schedule((cut,))
    corner_count = len(cut.supporting_corners)
    _require(
        len(schedule) == EXPECTED_WEIGHT3_ATOM_COUNT * corner_count
        and len(schedule) <= MAX_SUPPORT_ROWS,
        "minimum-shell support schedule changed size",
    )
    incident = tuple(row for row in schedule if row.target_support_incident)
    _require(
        len(incident) == EXPECTED_INCIDENT_SUPPORTS_PER_CORNER * corner_count
        and len(incident) <= MAX_RETAINED_INCIDENT_SUPPORTS
        and len(schedule) - len(incident)
        == EXPECTED_NONINCIDENT_SUPPORTS_PER_CORNER * corner_count,
        "target incidence no longer has nine weight-three supports per corner",
    )
    schedule_id = stable_digest([row.to_data() for row in schedule])
    shell_payload = {
        "schema": "plan26_literal_shell_domain_v1",
        "handoff_id": getattr(handoff, "handoff_id"),
        "target_witness": target.to_data(),
        "cut_id": cut.cut_id,
        "overlap_word": MINIMUM_OVERLAP_WORD,
        "supporting_corners": [
            [list(pair) for pair in corner]
            for corner in cut.supporting_corners
        ],
        "support_schedule_id": schedule_id,
        "relation_weight": 3,
        "signing_domain": "unit_integral",
        "orientation_scope": "both_operational_orientations",
    }
    shell_id = stable_digest(shell_payload)
    source = tuple(getattr(handoff, "source_owner_bindings"))
    all_relations = []
    ordinal = 0
    for support_row in incident:
        classes = affine_signing_classes(
            support_row.local_atom_index, support_row.corner,
        )
        for signing in classes:
            for orientation in (-1, 1):
                terms = _oriented_terms(signing, orientation)
                required, produced = _sides(terms)
                endpoints = tuple(
                    row for row in required + produced
                    if row.column == target.column
                )
                _require(len(endpoints) == 1,
                         "incident atom does not have one target-column endpoint")
                endpoint = endpoints[0]
                disposition = classify_endpoint(target, endpoint)
                _require(disposition != "no_incidence",
                         "target-incident signing lost its endpoint")
                target_side = "produced" if endpoint in produced else "required"
                present, missing = _exact_source_partition(required, source)
                extras = tuple(sorted((
                    row for row in produced
                    if not (target_side == "produced" and row is endpoint)
                ), key=_witness_key))
                row = SignedTargetRelation.create(
                    shell_id=shell_id,
                    target_witness=target,
                    schedule_row_id=support_row.row_id,
                    schedule_ordinal=ordinal,
                    corner=support_row.corner,
                    overlap_word=support_row.corner_overlap_word,
                    local_atom_index=support_row.local_atom_index,
                    signing_class_id=signing.class_id,
                    signing_ordinal=signing.signing_ordinal,
                    representative_solution=signing.representative_solution,
                    variable_count=signing.variable_count,
                    equation_rank=signing.equation_rank,
                    operational_orientation=orientation,
                    presentation_terms=terms,
                    required_terms=required,
                    produced_terms=produced,
                    endpoint_disposition=disposition,
                    target_side=target_side,
                    target_multiplicity=1,
                    source_present=present,
                    missing_from_source=missing,
                    extra_produced_terms=extras,
                    exact_zero=True,
                    provenance_ids=tuple(sorted((
                        getattr(handoff, "handoff_id"), support_row.row_id,
                        signing.class_id,
                    ))),
                )
                all_relations.append(row)
                ordinal += 1
    all_rows = tuple(all_relations)
    _require(
        len(all_rows) <= MAX_SIGNING_CANDIDATES
        and len({row.relation_id for row in all_rows}) == len(all_rows),
        "affine signing population exceeds its cap or repeats a row",
    )
    if cursor is not None:
        _require(
            type(cursor) is LiteralShellCursor
            and cursor.domain_id == shell_id
            and cursor.schedule_id == schedule_id
            and cursor.next_ordinal < len(all_rows)
            and all_rows[cursor.next_ordinal].relation_id
            == cursor.next_relation_id
            and stable_digest([
                row.relation_id for row in all_rows[:cursor.next_ordinal]
            ]) == cursor.processed_prefix_id
            and maximum_candidates >= cursor.next_ordinal,
            "resume cursor differs from the reconstructed signing prefix",
        )
    retained = all_rows[:maximum_candidates]
    next_cursor = None
    if len(retained) < len(all_rows):
        next_cursor = LiteralShellCursor.create(
            domain_id=shell_id,
            schedule_id=schedule_id,
            next_ordinal=len(retained),
            next_relation_id=all_rows[len(retained)].relation_id,
            processed_prefix_id=stable_digest([
                row.relation_id for row in retained
            ]),
            maximum_candidates=len(retained),
        )
    counts = Counter({name: 0 for name in MATCH_DISPOSITIONS})
    counts["no_incidence"] = len(schedule) - len(incident)
    counts.update(row.endpoint_disposition for row in retained)
    return LiteralShellResult.create(
        handoff_id=getattr(handoff, "handoff_id"),
        shell_id=shell_id,
        target_witness=target,
        support_schedule=schedule,
        support_schedule_id=schedule_id,
        relations=retained,
        total_relation_count=len(all_rows),
        disposition_counts=tuple(sorted(counts.items())),
        cursor=next_cursor,
    )


compile_target_grounding_shell = compile_literal_shell


__all__ = [
    "Plan26ShellError", "compile_literal_shell",
    "compile_target_grounding_shell",
]
