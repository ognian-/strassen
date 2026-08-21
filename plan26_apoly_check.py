#!/usr/bin/env python3
"""Independent raw checker for Plan 26.

The checker never calls a Plan-26 producer.  It reconstructs the local U2
support table and affine GF(2) signing fibres through the independent Plan-23
raw machinery, then independently replays exact connector and occurrence
semantics.  Producer booleans and groupings are treated only as claims to
compare after reconstruction.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import product
from typing import Iterable, Mapping, Sequence

from plan17_records import TermWitness, term_sum
from plan26_fixture_data import (
    EXPECTED_CHART_COUNT, EXPECTED_CONTEXT_COUNT,
    EXPECTED_INCIDENT_SUPPORTS_PER_CORNER,
    EXPECTED_NONINCIDENT_SUPPORTS_PER_CORNER,
    EXPECTED_SERVICE_COUNT, EXPECTED_WEIGHT3_ATOM_COUNT,
    INVERSE_K4_OPERATION_ID, INVERSE_K4_SERVICE_ID,
    MINIMUM_OVERLAP_WORD, PROTECTED_M_OWNER, PROTECTED_M_WITNESS_ID,
    R2_WITNESS_ID, TARGET_COLUMN, TARGET_WITNESS_ID, X_WITNESS_ID,
)
from u3_branch import stable_digest
from u3_anchor import fixed_anchor

# These routines are checker-owned raw mathematics.  In particular they do
# not import u3_plan23_synthesis or any Plan-26 compiler/record constructor.
from plan23_apoly_check import (  # noqa: E402
    _add_sparse, _classify_endpoint, _full_class_id, _negate_sparse,
    _gf2_solutions, _overlap_word, _raw_u2, _relation_key,
    _sign_system, _solution_terms, _support_row_payload,
    _supporting_corners, _term_witness, _witness_sort_key,
)


MAX_PREFIX_PEAK_WEIGHT = 32
MATCH_DISPOSITIONS = (
    "exact_full_witness", "gauge_equivalent", "termkey_only",
    "support_only", "no_incidence",
)
PLAN27_RECOMMENDATIONS = {
    "P": "plan27_resume_literal_d602_grounding_cursor",
    "A": "plan27_integrate_complete_cominimal_grounded_k4_family",
    "B": "plan27_solve_grounded_post_k4_tail_frontier",
    "C": "plan27_solve_grounded_k4_input_frontier",
    "D": "plan27_test_bounded_supplier_k4_fused_critical_pairs",
    "E": "plan27_add_one_target_restricted_supplier_layer",
    "F": "plan27_test_rational_nonunit_d602_coefficient_fiber",
    "G": "plan27_widen_one_measured_d602_geometric_axis",
}


class Plan26ApolyCheckError(ValueError):
    """A raw reconstruction disagreed with a Plan-26 claim."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan26ApolyCheckError(message)


def _valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _field(value: object, name: str, default: object = None) -> object:
    if isinstance(value, Mapping):
        return value.get(name, default)
    return getattr(value, name, default)


def _freeze_check(value: object) -> object:
    if value is None or isinstance(value, (str, int, bool, float)):
        return value
    if isinstance(value, Mapping):
        return tuple(sorted((str(key), _freeze_check(item))
                            for key, item in value.items()))
    if isinstance(value, (tuple, list)):
        return tuple(_freeze_check(row) for row in value)
    method = getattr(value, "to_data", None)
    if method is not None:
        return _freeze_check(method())
    if hasattr(value, "term_sha256"):
        return (
            _field(value, "term_sha256"), _field(value, "column"),
            _freeze_check(_field(value, "factors")),
        )
    return repr(value)


def _identifier(value: object, *names: str) -> str:
    for name in names:
        result = _field(value, name)
        if _valid_id(result):
            return str(result)
    raise Plan26ApolyCheckError(
        f"{type(value).__name__} has no checked stable identity"
    )


def _operation(value: object) -> object:
    return _field(value, "operation", value)


def _terms(value: object, name: str) -> tuple[TermWitness, ...]:
    rows = tuple(_field(_operation(value), name, ()))
    _require(all(type(row) is TermWitness for row in rows),
             f"{name} omitted literal full-factor witnesses")
    return rows


def _canonical(values: Iterable[TermWitness]) -> tuple[TermWitness, ...]:
    return tuple(sorted(values, key=_witness_sort_key))


def _zero_sides(
    required: Sequence[TermWitness], produced: Sequence[TermWitness],
) -> bool:
    return not _add_sparse(
        term_sum(produced), _negate_sparse(term_sum(required)),
    )


def _source_bindings(handoff: object) -> tuple[object, ...]:
    rows = tuple(_field(handoff, "source_owner_bindings", ()))
    _require(rows and all(
        type(_field(row, "witness")) is TermWitness
        and tuple(_field(row, "owners", ()))
        for row in rows
    ), "handoff has no owner-coloured literal source")
    return rows


def _source_terms(handoff: object) -> tuple[TermWitness, ...]:
    return _canonical(_field(row, "witness")
                      for row in _source_bindings(handoff))


def _services(handoff: object) -> tuple[object, ...]:
    rows = tuple(_field(handoff, "services", ()))
    result = tuple(sorted(rows, key=lambda row: _identifier(row, "service_id")))
    _require(len({_identifier(row, "service_id") for row in result})
             == len(result), "service shelf repeats an identity")
    return result


def independent_handoff_report(
    handoff: object, *, strict_live_counts: bool = True,
) -> dict[str, object]:
    """Rebuild the literal target, corner, temporal, and operation boundary."""

    target = _field(handoff, "target_witness")
    _require(
        type(target) is TermWitness
        and (not strict_live_counts or target.term_sha256 == TARGET_WITNESS_ID)
        and (not strict_live_counts or target.column == TARGET_COLUMN),
        "handoff target is not the live literal d602 witness",
    )
    raw_corners = tuple(
        row for row in _supporting_corners(target)
        if _overlap_word(row) == MINIMUM_OVERLAP_WORD
    )
    supplied_corners = tuple(_field(handoff, "supporting_corners", ()))
    _require(raw_corners == supplied_corners and raw_corners,
             "minimum 221 corner family differs from raw factor supports")
    source = _source_bindings(handoff)
    _require(all(
        _field(row, "witness") != target
        and _field(row, "witness").column != target.column
        for row in source
    ), "formal d602 column is already source-live")
    protected = tuple(
        row for row in source
        if _field(row, "witness").term_sha256
        == (PROTECTED_M_WITNESS_ID if strict_live_counts
            else _field(handoff, "protected_m_witness").term_sha256)
    )
    _require(
        len(protected) == 1
        and _field(protected[0], "witness")
        == _field(handoff, "protected_m_witness")
        and tuple(_field(protected[0], "owners"))
        == ((PROTECTED_M_OWNER,) if strict_live_counts else
            (_field(handoff, "protected_m_owner"),)),
        "protected m witness/owner is not the unique source occurrence",
    )
    protected_occurrence = _field(handoff, "protected_source_occurrence")
    protected_payload = {
        "schema": "plan25_protected_source_occurrence_v1",
        "witness": _field(handoff, "protected_m_witness").to_data(),
        "owners": [_field(handoff, "protected_m_owner")],
        "origin": "named_source",
    }
    if strict_live_counts or protected_occurrence is not None:
        _require(
            _field(handoff, "protected_source_occurrence_id")
            == _field(protected_occurrence, "occurrence_id")
            and (not strict_live_counts or _field(
                protected_occurrence, "occurrence_id"
            ) == stable_digest(protected_payload)),
            "protected Plan-25 source occurrence identity was regenerated",
        )
    source_state = _field(handoff, "source_state")
    source_view = _field(source_state, "view", source_state)
    tagged = tuple(_field(source_view, "terms", ()))
    if tagged:
        _require(
            Counter((row.witness.term_sha256, tuple(row.owners))
                    for row in tagged)
            == Counter((_field(row, "witness").term_sha256,
                        tuple(_field(row, "owners"))) for row in source)
            and _field(handoff, "source_future_id")
            == _field(source_view, "source_future_id")
            and _field(handoff, "source_state_id")
            == _field(source_view, "source_state_id")
            and _field(handoff, "source_core_id")
            == _field(source_view, "core_id")
            and _field(handoff, "source_lane")
            == _field(source_view, "lane")
            and tuple(_field(handoff, "source_boundary_entries"))
            == tuple(_field(source_view, "boundary_entries"))
            and tuple(_field(handoff, "source_goal_pairs"))
            == tuple(_field(source_view, "goal_pairs"))
            and int(_field(handoff, "source_peak_weight"))
            == int(_field(source_view, "peak_weight")),
            "handoff lost the actual owner/boundary/goal source view",
        )
    formal = _field(handoff, "formal_obligation")
    _require(
        _field(formal, "witness") == target
        and _field(formal, "formal_owner_id")
        == _field(handoff, "formal_owner_id"),
        "formal obligation was detached from literal d602",
    )

    collapsed = _field(handoff, "collapsed_operation")
    required = _canonical(_terms(collapsed, "required_terms"))
    produced = _canonical(_terms(collapsed, "produced_terms"))
    _require(
        len(required) == 2 and len(produced) == 1
        and sum(row == target for row in required) == 1
        and _zero_sides(required, produced),
        "collapsed K4 is not the exact d602+R2 -> X relation",
    )
    r2 = next(row for row in required if row != target)
    x = produced[0]
    if strict_live_counts:
        _require(r2.term_sha256 == R2_WITNESS_ID
                 and x.term_sha256 == X_WITNESS_ID,
                 "collapsed K4 changed its exact R2/X calibration")

    repair_input = _field(handoff, "repair_input_witness")
    _require(
        type(repair_input) is TermWitness
        and (not strict_live_counts or repair_input.column == target.column)
        and repair_input != target,
        "formal d602 and later repair Q were conflated at column 61348",
    )
    _require(
        all(_field(row, "witness") != repair_input for row in source),
        "future chart repair input Q is already source-live",
    )
    charts = tuple(_field(handoff, "chart_operations", ()))
    _require(len(charts) == EXPECTED_CHART_COUNT,
             "chart population changed")
    for chart in charts:
        chart_required = _terms(chart, "required_terms")
        chart_produced = _terms(chart, "produced_terms")
        _require(
            sum(row == x for row in chart_required) == 1
            and sum(row == repair_input for row in chart_produced) == 1
            and _zero_sides(chart_required, chart_produced),
            "one chart lost exact X input or Q output",
        )
    repair = _field(handoff, "repair_operation",
                    _field(handoff, "fixed_repair"))
    _require(
        sum(row == repair_input for row in _terms(repair, "required_terms"))
        == 1 and _zero_sides(
            _terms(repair, "required_terms"),
            _terms(repair, "produced_terms"),
        ),
        "fixed repair does not consume the chart-produced Q witness",
    )
    contexts = tuple(_field(handoff, "contexts", ()))
    context_matrix = Counter((
        _field(row, "chart_operation_id"), _field(row, "mode")
    ) for row in contexts)
    expected_matrix = Counter(product(
        sorted(_identifier(row, "operation_id") for row in charts),
        ("R_then_X", "X_then_R", "atomic"),
    ))
    _require(context_matrix == expected_matrix
             and len(contexts) == EXPECTED_CONTEXT_COUNT,
             "12 chart/mode contexts are incomplete or duplicated")
    services = _services(handoff)
    if strict_live_counts:
        _require(len(services) == EXPECTED_SERVICE_COUNT,
                 "directed service shelf changed size")
        formal_controls = tuple(_field(
            handoff, "plan25_formal_controls", (),
        ))
        _require(
            len(formal_controls) == 144
            and tuple(sorted(_field(row, "control_id")
                             for row in formal_controls))
            == tuple(_field(handoff, "plan25_formal_control_ids")),
            "Plan-25 formal absence control shelf changed",
        )
        control_operations = tuple(_field(
            handoff, "plan25_control_operations", (),
        ))
        _require(
            tuple(sorted(_identifier(row, "operation_id")
                         for row in control_operations))
            == tuple(_field(handoff, "plan25_control_operation_ids")),
            "Plan-25 formal control operation shelf changed",
        )
        control_prefixes = tuple(_field(
            handoff, "plan25_control_prefixes", (),
        ))
        prefix_ids = tuple(sorted(
            (str(_field(row, "arm_id")), str(_field(row, "state_id")))
            for row in control_prefixes
        ))
        _require(
            len(control_prefixes) == 6
            and prefix_ids == tuple(_field(
                handoff, "plan25_control_prefix_ids",
            ))
            and {str(_field(row, "arm_id")) for row in formal_controls}
            == {arm_id for arm_id, _state_id in prefix_ids},
            "Plan-25 arm-relative control prefixes changed",
        )
        roots = tuple(_field(
            handoff, "plan25_reclassification_roots", (),
        ))
        _require(
            len(roots) == 24
            and tuple(sorted(str(_field(row, "root_id")) for row in roots))
            == tuple(_field(handoff, "plan25_reclassification_root_ids"))
            and all(_field(row, "mode") in {"R_then_X", "X_then_R"}
                    for row in roots),
            "exceptional reclassification roots changed",
        )
    report = {
        "kind": "plan26_independent_handoff",
        "status": "passed",
        "target_witness_id": target.term_sha256,
        "target_column": target.column,
        "minimum_corner_count": len(raw_corners),
        "collapsed_exact": True,
        "repair_input_distinct_same_column": True,
        "chart_count": len(charts),
        "context_count": len(contexts),
        "service_count": len(services),
        "formal_control_count": len(tuple(_field(
            handoff, "plan25_formal_controls", (),
        ))),
        "control_prefix_count": len(tuple(_field(
            handoff, "plan25_control_prefixes", (),
        ))),
        "reclassification_root_count": len(tuple(_field(
            handoff, "plan25_reclassification_roots", (),
        ))),
    }
    report["report_sha256"] = stable_digest(report)
    return report


def _signed_term_data(value: object) -> tuple[object, ...]:
    return (
        int(_field(value, "presentation_sign")),
        int(_field(value, "column_index", _field(value, "column"))),
        tuple(tuple(int(item) for item in factor)
              for factor in _field(value, "factors")),
        tuple(tuple(int(item) for item in entry)
              for entry in _field(value, "unsigned_entries")),
    )


def _raw_oriented_terms(
    terms: Sequence[object], orientation: int,
) -> tuple[tuple[object, ...], ...]:
    result = []
    for row in terms:
        sign, column, factors, entries = _signed_term_data(row)
        result.append((sign * orientation, column, factors, entries))
    return tuple(sorted(result, key=lambda row: (
        row[0], row[1], row[2], row[3],
    )))


def _detailed_signing_classes(
    atom_index: int, corner: object,
) -> tuple[tuple[str, tuple[object, ...], int, int, int], ...]:
    """Independent classes retaining the affine metadata needed for IDs."""

    atoms, gadgets = _raw_u2()
    equations, descriptors, variable_count = _sign_system(
        atoms[atom_index], gadgets,
    )
    solutions, rank = _gf2_solutions(equations, variable_count)
    by_key: dict[object, tuple[int, tuple[object, ...]]] = {}
    counts: Counter[object] = Counter()
    for solution in solutions:
        terms = _solution_terms(
            atoms[atom_index], gadgets, descriptors, solution, corner,
        )
        key = _relation_key(terms)
        counts[key] += 1
        old = by_key.get(key)
        if old is None or solution < old[0]:
            by_key[key] = solution, terms
    _require(all(count == 2 for count in counts.values()),
             "whole reversal did not pair the raw signing fibre")
    rows = []
    for key, (solution, terms) in sorted(by_key.items()):
        class_id = stable_digest({
            "schema": "plan23_affine_weight3_signing_class_v1",
            "local_atom_index": atom_index,
            "corner": [list(pair) for pair in corner],
            "relation_modulo_reversal": [
                [list(item) for item in entries] for entries in key
            ],
        })
        rows.append((class_id, terms, solution, variable_count, rank))
    return tuple(rows)


def _raw_sides(
    terms: Sequence[tuple[object, ...]],
) -> tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    required = _canonical(
        _term_witness(int(row[1]), row[2]) for row in terms if row[0] == -1
    )
    produced = _canonical(
        _term_witness(int(row[1]), row[2]) for row in terms if row[0] == 1
    )
    _require(required and produced and len(required) + len(produced) == 3
             and _zero_sides(required, produced),
             "raw affine orientation failed exact 729 replay")
    return required, produced


def _exact_source_partition(
    required: Sequence[TermWitness], source: Sequence[object],
) -> tuple[tuple[object, ...], tuple[TermWitness, ...]]:
    used: set[int] = set()
    present = []
    missing = []
    for wanted in required:
        matches = tuple(
            index for index, binding in enumerate(source)
            if index not in used and _field(binding, "witness") == wanted
        )
        if matches:
            chosen = min(matches, key=lambda index: (
                tuple(_field(source[index], "owners")),
                str(_field(source[index], "origin")), index,
            ))
            used.add(chosen)
            present.append(source[chosen])
        else:
            missing.append(wanted)
    return (
        tuple(sorted(present, key=lambda row: (
            _witness_sort_key(_field(row, "witness")),
            tuple(_field(row, "owners")), str(_field(row, "origin")),
        ))),
        _canonical(missing),
    )


@dataclass(frozen=True, slots=True)
class IndependentSignedRelation:
    ordinal: int
    support_row_id: str
    corner: object
    atom_index: int
    signing_class_id: str
    signing_ordinal: int
    representative_solution: int
    variable_count: int
    equation_rank: int
    orientation: int
    terms: tuple[tuple[object, ...], ...]
    required: tuple[TermWitness, ...]
    produced: tuple[TermWitness, ...]
    disposition: str
    target_side: str
    source_present: tuple[object, ...]
    missing: tuple[TermWitness, ...]
    extras: tuple[TermWitness, ...]
    relation_id: str

    @property
    def exact_toward(self) -> bool:
        return self.disposition == "exact_full_witness" \
            and self.target_side == "produced"


def _presentation_data(row: tuple[object, ...]) -> dict[str, object]:
    sign, column, factors, entries = row
    signed = entries if sign == 1 else _negate_sparse(entries)
    from plan14_records import sparse_digest

    return {
        "presentation_sign": sign,
        "side": "target" if sign == 1 else "source",
        "column_index": column,
        "factors": [list(factor) for factor in factors],
        "unsigned_entries": [list(item) for item in entries],
        "exact_sha256": sparse_digest(signed),
    }


def _binding_data(row: object) -> dict[str, object]:
    witness = _field(row, "witness")
    return {
        "witness": witness.to_data(),
        "witness_class_id": _full_class_id(witness),
        "owners": list(_field(row, "owners")),
        "origin": str(_field(row, "origin")),
    }


def _relation_payload(
    *, shell_id: str, target: TermWitness, support_row_id: str,
    ordinal: int, corner: object, atom_index: int, class_id: str,
    signing_ordinal: int, representative_solution: int,
    variable_count: int, equation_rank: int, orientation: int,
    terms: Sequence[tuple[object, ...]], required: Sequence[TermWitness],
    produced: Sequence[TermWitness], disposition: str, target_side: str,
    present: Sequence[object], missing: Sequence[TermWitness],
    extras: Sequence[TermWitness], handoff_id: str,
) -> dict[str, object]:
    return {
        "schema": "plan26_signed_target_relation_v1",
        "shell_id": shell_id,
        "target_witness": target.to_data(),
        "schedule_row_id": support_row_id,
        "schedule_ordinal": ordinal,
        "corner": [list(pair) for pair in corner],
        "overlap_word": MINIMUM_OVERLAP_WORD,
        "local_atom_index": atom_index,
        "signing_class_id": class_id,
        "signing_ordinal": signing_ordinal,
        "representative_solution": representative_solution,
        "variable_count": variable_count,
        "equation_rank": equation_rank,
        "operational_orientation": orientation,
        "presentation_terms": [_presentation_data(row) for row in terms],
        "required_terms": [row.to_data() for row in required],
        "produced_terms": [row.to_data() for row in produced],
        "endpoint_disposition": disposition,
        "target_side": target_side,
        "target_multiplicity": 1,
        "source_present": [_binding_data(row) for row in present],
        "missing_from_source": [row.to_data() for row in missing],
        "extra_produced_terms": [row.to_data() for row in extras],
        "exact_zero": True,
        "provenance_ids": sorted((handoff_id, support_row_id, class_id)),
    }


def _producer_term_tuple(value: object) -> tuple[tuple[object, ...], ...]:
    return tuple(_signed_term_data(row)
                 for row in tuple(_field(value, "presentation_terms", ())))


def independent_shell_report(
    handoff: object, shell: object,
) -> tuple[dict[str, object], tuple[object, ...]]:
    """Rebuild every support, signing class, orientation, and endpoint cell."""

    target = _field(handoff, "target_witness")
    corners = tuple(_field(handoff, "supporting_corners"))
    source = _source_bindings(handoff)
    atoms, _gadgets = _raw_u2()
    support_payloads = []
    incident = []
    incident_specs = []
    from u3_moves import corner_embedding

    for corner in corners:
        embedding = corner_embedding(corner)
        for atom_index, atom in enumerate(atoms):
            columns = tuple(sorted(embedding[value] for value in atom))
            payload = _support_row_payload(
                cut_id=str(_field(handoff, "cut_id")), target=target,
                corner=corner, atom_index=atom_index, columns=columns,
            )
            row_id = stable_digest(payload)
            support_payloads.append({**payload, "row_id": row_id})
            if target.column not in columns:
                continue
            incident.append(row_id)
            incident_specs.append((row_id, corner, atom_index))
    expected_schedule_id = stable_digest(support_payloads)
    shell_payload = {
        "schema": "plan26_literal_shell_domain_v1",
        "handoff_id": _field(handoff, "handoff_id"),
        "target_witness": target.to_data(),
        "cut_id": _field(handoff, "cut_id"),
        "overlap_word": MINIMUM_OVERLAP_WORD,
        "supporting_corners": [
            [list(pair) for pair in corner] for corner in corners
        ],
        "support_schedule_id": expected_schedule_id,
        "relation_weight": 3,
        "signing_domain": "unit_integral",
        "orientation_scope": "both_operational_orientations",
    }
    expected_shell_id = stable_digest(shell_payload)
    raw_rows: list[IndependentSignedRelation] = []
    ordinal = 0
    for row_id, corner, atom_index in incident_specs:
        for signing_ordinal, (
            class_id, raw_terms, representative_solution,
            variable_count, equation_rank,
        ) in enumerate(_detailed_signing_classes(atom_index, corner)):
            for orientation in (-1, 1):
                terms = _raw_oriented_terms(raw_terms, orientation)
                required, produced = _raw_sides(terms)
                endpoints = tuple(row for row in required + produced
                                  if row.column == target.column)
                _require(len(endpoints) == 1,
                         "raw incident relation lost target multiplicity")
                endpoint = endpoints[0]
                disposition = _classify_endpoint(target, endpoint)
                target_side = (
                    "produced" if endpoint in produced else "required"
                )
                present, missing = _exact_source_partition(required, source)
                extras = _canonical(
                    row for row in produced
                    if not (target_side == "produced" and row is endpoint)
                )
                payload = _relation_payload(
                    shell_id=expected_shell_id, target=target,
                    support_row_id=row_id, ordinal=ordinal,
                    corner=corner, atom_index=atom_index,
                    class_id=class_id, signing_ordinal=signing_ordinal,
                    representative_solution=representative_solution,
                    variable_count=variable_count,
                    equation_rank=equation_rank,
                    orientation=orientation, terms=terms,
                    required=required, produced=produced,
                    disposition=disposition, target_side=target_side,
                    present=present, missing=missing, extras=extras,
                    handoff_id=str(_field(handoff, "handoff_id")),
                )
                raw_rows.append(IndependentSignedRelation(
                    ordinal, row_id, corner, atom_index, class_id,
                    signing_ordinal, representative_solution,
                    variable_count, equation_rank, orientation, terms,
                    required, produced,
                    disposition, target_side, present, missing, extras,
                    stable_digest(payload),
                ))
                ordinal += 1
    producer_schedule = tuple(_field(shell, "support_schedule", ()))
    _require(
        len(support_payloads) == EXPECTED_WEIGHT3_ATOM_COUNT * len(corners)
        and len(incident)
        == EXPECTED_INCIDENT_SUPPORTS_PER_CORNER * len(corners)
        and len(support_payloads) - len(incident)
        == EXPECTED_NONINCIDENT_SUPPORTS_PER_CORNER * len(corners)
        and len(producer_schedule) == len(support_payloads)
        and [row.to_data() for row in producer_schedule] == support_payloads
        and _field(shell, "support_schedule_id") == expected_schedule_id,
        "producer support schedule differs from raw 3,000-atom incidence",
    )
    _require(_field(shell, "shell_id") == expected_shell_id,
             "producer shell ID does not bind the raw minimum domain")
    producer_rows = tuple(_field(shell, "relations", ()))
    _require(len(producer_rows) <= len(raw_rows)
             and int(_field(shell, "total_relation_count")) == len(raw_rows),
             "producer relation population differs from raw affine solve")
    for expected, supplied in zip(
        raw_rows[:len(producer_rows)], producer_rows, strict=True,
    ):
        _require(
            int(_field(supplied, "schedule_ordinal")) == expected.ordinal
            and _field(supplied, "schedule_row_id") == expected.support_row_id
            and _field(supplied, "corner") == expected.corner
            and int(_field(supplied, "local_atom_index")) == expected.atom_index
            and _field(supplied, "signing_class_id")
            == expected.signing_class_id
            and int(_field(supplied, "signing_ordinal"))
            == expected.signing_ordinal
            and int(_field(supplied, "representative_solution"))
            == expected.representative_solution
            and int(_field(supplied, "variable_count"))
            == expected.variable_count
            and int(_field(supplied, "equation_rank"))
            == expected.equation_rank
            and int(_field(supplied, "operational_orientation"))
            == expected.orientation
            and _producer_term_tuple(supplied) == expected.terms
            and tuple(_field(supplied, "required_terms")) == expected.required
            and tuple(_field(supplied, "produced_terms")) == expected.produced
            and _field(supplied, "endpoint_disposition")
            == expected.disposition
            and _field(supplied, "target_side") == expected.target_side
            and tuple(_field(supplied, "source_present"))
            == expected.source_present
            and tuple(_field(supplied, "missing_from_source"))
            == expected.missing
            and tuple(_field(supplied, "extra_produced_terms"))
            == expected.extras
            and _field(supplied, "relation_id") == expected.relation_id,
            "producer signing row differs from raw GF(2)/factor replay",
        )
    cursor = _field(shell, "cursor")
    if len(producer_rows) < len(raw_rows):
        _require(
            cursor is not None
            and int(_field(cursor, "next_ordinal")) == len(producer_rows)
            and _field(cursor, "next_relation_id")
            == raw_rows[len(producer_rows)].relation_id
            and _field(cursor, "domain_id") == expected_shell_id,
            "producer cursor does not start at the first unvisited raw row",
        )
        # Relation IDs bind producer record payloads.  The scientific next
        # row was already reconstructed; compare it to a separately compiled
        # one only at resume time, while always checking the processed prefix.
        _require(
            _field(cursor, "processed_prefix_id") == stable_digest([
                _field(row, "relation_id") for row in producer_rows
            ]) and _field(cursor, "schedule_id") == expected_schedule_id,
            "cursor does not bind the checked processed prefix",
        )
    else:
        _require(cursor is None, "complete raw signing census retains a cursor")
    counts = Counter({name: 0 for name in MATCH_DISPOSITIONS})
    counts["no_incidence"] = len(support_payloads) - len(incident)
    counts.update(row.disposition for row in raw_rows[:len(producer_rows)])
    _require(tuple(sorted(counts.items()))
             == tuple(_field(shell, "disposition_counts")),
             "endpoint histogram differs from raw identity classification")
    exact_producer = tuple(
        supplied for expected, supplied in zip(
            raw_rows[:len(producer_rows)], producer_rows, strict=True,
        ) if expected.exact_toward
    )
    _require(tuple(_field(shell, "exact_toward_target", ())) == exact_producer,
             "producer E grouping is not the raw exact toward-target set")
    report = {
        "kind": "plan26_independent_literal_shell",
        "status": "passed",
        "support_schedule_count": len(support_payloads),
        "incident_support_count": len(incident),
        "affine_orientation_count": len(raw_rows),
        "retained_orientation_count": len(producer_rows),
        "exact_toward_target_count": len(exact_producer),
        "complete": cursor is None,
        "disposition_counts": dict(sorted(counts.items())),
    }
    report["report_sha256"] = stable_digest(report)
    return report, exact_producer


def _consume_exact(
    available: Sequence[TermWitness], required: Sequence[TermWitness],
) -> tuple[tuple[TermWitness, ...] | None, tuple[TermWitness, ...]]:
    pending = list(available)
    missing = []
    for wanted in required:
        index = next((i for i, actual in enumerate(pending)
                      if actual == wanted), None)
        if index is None:
            missing.append(wanted)
        else:
            pending.pop(index)
    return ((None, _canonical(missing)) if missing else
            (_canonical(pending), ()))


def _apply(
    available: Sequence[TermWitness], operation: object,
) -> tuple[tuple[TermWitness, ...] | None, tuple[TermWitness, ...], int]:
    required = _terms(operation, "required_terms")
    produced = _terms(operation, "produced_terms")
    _require(_zero_sides(required, produced),
             "connector or atom is not an exact equality")
    remaining, missing = _consume_exact(available, required)
    if remaining is None:
        return None, missing, len(available)
    peak = len(remaining) + len(produced)
    if peak > MAX_PREFIX_PEAK_WEIGHT:
        return None, (), peak
    return _canonical((*remaining, *produced)), (), peak


def _checkpoint_failure(
    values: Sequence[TermWitness], target: TermWitness,
) -> str | None:
    if sum(row == target for row in values) != 1:
        return "literal_target_multiplicity"
    if tuple(row for row in values if row.column == target.column) != (target,):
        return "early_target_column_collision"
    return None


def _connector_static_failure(
    service: object, handoff: object, source: Sequence[TermWitness],
) -> str | None:
    from u3_anchor import fixed_anchor

    required = _terms(service, "required_terms")
    produced = _terms(service, "produced_terms")
    if not _zero_sides(required, produced):
        return "open_tensor_relation"
    protected = _field(handoff, "protected_m_witness")
    if type(protected) is TermWitness and any(
        row == protected for row in required
    ):
        return "consumes_protected_m"
    anchor_columns = set(fixed_anchor().indices)
    sealed_anchor = tuple(row for row in source
                          if row.column in anchor_columns)
    if any(row in sealed_anchor for row in required):
        return "consumes_sealed_anchor"
    source_ids = {row.term_sha256 for row in source}
    downstream = {
        row.term_sha256
        for operation in (
            *_field(handoff, "chart_operations", ()),
            _field(handoff, "repair_operation", _field(handoff, "fixed_repair")),
            _field(handoff, "collapsed_operation"),
        )
        for row in _terms(operation, "produced_terms")
    } - source_ids
    if any(row.term_sha256 in downstream for row in required):
        return "circular_downstream_dependency"
    return None


def _attempt_connector(
    relation: object, service: object, handoff: object,
    source: Sequence[TermWitness], target: TermWitness, r2: TermWitness,
) -> tuple[tuple[dict[str, object], ...], str]:
    static = _connector_static_failure(service, handoff, source)
    if static is not None:
        return (), static
    _unused, initial_missing = _consume_exact(
        source, _terms(relation, "required_terms")
    )
    relation_required = _terms(relation, "required_terms")
    baseline_r2 = (
        sum(row == r2 for row in source)
        - min(sum(row == r2 for row in source),
              sum(row == r2 for row in relation_required))
        + sum(row == r2 for row in _terms(relation, "produced_terms"))
    )
    successes = []
    failures = []
    after_c, missing_c, peak_c = _apply(source, service)
    if after_c is None:
        failures.append("connector_required_multiset_absent" if missing_c
                        else "positive_expansion_frontier")
    else:
        after_g, missing_g, peak_g = _apply(after_c, relation)
        if after_g is None:
            failures.append("atom_required_multiset_absent_after_connector"
                            if missing_g else "positive_expansion_frontier")
        else:
            contribution = []
            if any(row in initial_missing
                   for row in _terms(service, "produced_terms")):
                contribution.append("companion")
            if sum(row == r2 for row in after_g) > baseline_r2:
                contribution.append("R2")
            if not contribution:
                failures.append("cannot_supply_measured_demand")
            else:
                successes.append({
                    "order": ("connector", "atom"),
                    "contribution": tuple(sorted(set(contribution))),
                    "checkpoint": tuple(sorted(Counter(
                        row.term_sha256 for row in after_g
                    ).items())),
                    "peak": max(peak_c, peak_g),
                })
    after_g0, missing_g0, peak_g0 = _apply(source, relation)
    if after_g0 is not None:
        after_c0, missing_c0, peak_c0 = _apply(after_g0, service)
        if after_c0 is None:
            failures.append("connector_required_multiset_absent_after_atom"
                            if missing_c0 else "positive_expansion_frontier")
        else:
            before = any(row == r2 for row in after_g0)
            after = any(row == r2 for row in after_c0)
            if before or not after:
                failures.append("cannot_supply_measured_demand")
            else:
                successes.append({
                    "order": ("atom", "connector"),
                    "contribution": ("R2",),
                    "checkpoint": tuple(sorted(Counter(
                        row.term_sha256 for row in after_c0
                    ).items())),
                    "peak": max(peak_g0, peak_c0),
                })
    elif missing_g0:
        failures.append("atom_required_multiset_absent")
    if successes:
        unique = {stable_digest(row): row for row in successes}
        return tuple(unique[key] for key in sorted(unique)), "ready"
    priority = (
        "consumes_protected_m", "consumes_sealed_anchor",
        "circular_downstream_dependency", "open_tensor_relation",
        "connector_consumes_materialized_target",
        "early_target_column_collision", "literal_target_multiplicity",
        "positive_expansion_frontier", "cannot_supply_measured_demand",
        "connector_required_multiset_absent",
        "atom_required_multiset_absent_after_connector",
        "connector_required_multiset_absent_after_atom",
        "atom_required_multiset_absent",
    )
    return (), next((row for row in priority if row in failures),
                    failures[0] if failures else "no_legal_causal_order")


def _checked_atomic_pair_audit(
    relation: object, service: object, source: Sequence[TermWitness],
    target: TermWitness, r2: TermWitness,
    protected: TermWitness | None,
    sealed_anchor: Sequence[TermWitness],
) -> tuple[dict[str, object], ...]:
    relation_id = _identifier(relation, "relation_id")
    service_id = _identifier(service, "service_id")
    gr = Counter(_terms(relation, "required_terms"))
    gp = Counter(_terms(relation, "produced_terms"))
    cr = Counter(_terms(service, "required_terms"))
    cp = Counter(_terms(service, "produced_terms"))
    source_counter = Counter(source)
    seam_rows = tuple(sorted((
        (direction, witness, maximum)
        for direction, counter in (
            ("G_to_C", gp & cr), ("C_to_G", cp & gr),
        )
        for witness, maximum in counter.items()
    ), key=lambda row: (row[0], row[1].term_sha256)))
    output = []
    for counts in product(*(range(maximum + 1)
                            for _direction, _witness, maximum in seam_rows)):
        if not any(counts):
            continue
        g_to_c: Counter[TermWitness] = Counter()
        c_to_g: Counter[TermWitness] = Counter()
        cancellation = []
        for (direction, witness, _maximum), count in zip(
            seam_rows, counts, strict=True,
        ):
            if not count:
                continue
            (g_to_c if direction == "G_to_C" else c_to_g)[witness] = count
            cancellation.append((direction, witness.term_sha256, count))
        cancellation_tuple = tuple(sorted(cancellation))
        external_required_counter = (gr - c_to_g) + (cr - g_to_c)
        external_produced_counter = (gp - g_to_c) + (cp - c_to_g)
        external_required = _canonical(
            witness for witness, count in external_required_counter.items()
            for _ordinal in range(count)
        )
        external_produced = _canonical(
            witness for witness, count in external_produced_counter.items()
            for _ordinal in range(count)
        )
        required_counter = tuple(sorted(Counter(
            row.term_sha256 for row in external_required
        ).items()))
        produced_counter = tuple(sorted(Counter(
            row.term_sha256 for row in external_produced
        ).items()))
        remaining, missing = _consume_exact(source, external_required)
        if (gp - g_to_c)[target] != 1 or cp[target]:
            disposition = "atomic_target_not_from_G"
        elif not external_required:
            disposition = "atomic_ownerless_closed_component"
        elif protected is not None and protected in external_required:
            disposition = "atomic_consumes_protected_m"
        elif any(row in sealed_anchor for row in external_required):
            disposition = "atomic_consumes_sealed_anchor"
        elif missing or remaining is None:
            disposition = "atomic_external_required_multiset_absent"
        elif len(remaining) + len(external_produced) > MAX_PREFIX_PEAK_WEIGHT:
            disposition = "positive_expansion_frontier"
        else:
            checkpoint = _canonical((*remaining, *external_produced))
            target_failure = _checkpoint_failure(checkpoint, target)
            collisions = tuple(sorted(
                column for column, count in Counter(
                    row.column for row in checkpoint
                ).items() if count > 1
            ))
            _unused, initially_missing = _consume_exact(
                source, _terms(relation, "required_terms"),
            )
            companion = any(witness in initially_missing
                            for witness in c_to_g)
            baseline_r2 = (
                source_counter[r2]
                - min(source_counter[r2], gr[r2]) + gp[r2]
            )
            supplies_r2 = Counter(checkpoint)[r2] > baseline_r2
            if target_failure is not None:
                disposition = target_failure
            elif collisions:
                disposition = "atomic_checkpoint_column_collision"
            elif not (companion or supplies_r2):
                disposition = "cannot_supply_measured_demand"
            else:
                disposition = "ready"
        serialized = {
            "relation_id": relation_id, "service_id": service_id,
            "cancellation_counter": [list(row)
                                     for row in cancellation_tuple],
            "external_required_counter": [list(row)
                                          for row in required_counter],
            "external_produced_counter": [list(row)
                                          for row in produced_counter],
            "disposition": disposition,
        }
        output.append({
            "relation_id": relation_id, "service_id": service_id,
            "cancellation_counter": cancellation_tuple,
            "external_required_counter": required_counter,
            "external_produced_counter": produced_counter,
            "disposition": disposition,
            "audit_id": stable_digest({
                "schema": "plan26_atomic_pair_audit_v1", **serialized,
            }),
        })
    return tuple(output)


def independent_connector_report(
    handoff: object, exact_relations: Sequence[object], connectors: object,
    *, strict_live_counts: bool = True,
) -> dict[str, object]:
    """Replay the complete E x (services + identity) logical product."""

    source = _source_terms(handoff)
    target = _field(handoff, "target_witness")
    collapsed_required = _terms(_field(handoff, "collapsed_operation"),
                                "required_terms")
    r2 = next(row for row in collapsed_required if row != target)
    services = _services(handoff)
    if strict_live_counts:
        _require(len(services) == EXPECTED_SERVICE_COUNT,
                 "connector check received a truncated service shelf")
    service_by_id = {
        _identifier(service, "service_id"): service for service in services
    }
    service_ids = tuple(sorted(service_by_id))
    static: dict[str, list[str]] = defaultdict(list)
    dynamic_ids = []
    source_ready_ids = set()
    missing_term_index: dict[str, set[str]] = defaultdict(set)
    atomic_required_index: dict[str, set[str]] = defaultdict(set)
    atomic_produced_index: dict[str, set[str]] = defaultdict(set)
    atomic_eligible_ids = set()
    for service_id in service_ids:
        service = service_by_id[service_id]
        failure = _connector_static_failure(service, handoff, source)
        if failure != "open_tensor_relation":
            atomic_eligible_ids.add(service_id)
            for witness in _terms(service, "required_terms"):
                atomic_required_index[witness.term_sha256].add(service_id)
            for witness in _terms(service, "produced_terms"):
                atomic_produced_index[witness.term_sha256].add(service_id)
        if failure is not None:
            static[failure].append(service_id)
            continue
        dynamic_ids.append(service_id)
        _remaining, missing = _consume_exact(
            source, _terms(service, "required_terms"),
        )
        if not missing:
            source_ready_ids.add(service_id)
        else:
            for witness_id in {row.term_sha256 for row in missing}:
                missing_term_index[witness_id].add(service_id)
    expected_static = {
        reason: tuple(sorted(ids)) for reason, ids in sorted(static.items())
    }
    expected_joins = []
    expected_coverage = {}
    expected_demands = []
    expected_atomic_audits = []
    protected = _field(handoff, "protected_m_witness")
    if type(protected) is not TermWitness:
        protected = None
    from u3_anchor import fixed_anchor
    anchor_columns = set(fixed_anchor().indices)
    sealed_anchor = tuple(row for row in source if row.column in anchor_columns)
    exclusions: Counter[str] = Counter()
    for relation in exact_relations:
        relation_id = _identifier(relation, "relation_id")
        _remaining_demand, missing_demand = _consume_exact(
            source, _terms(relation, "required_terms"),
        )
        produced_demand = _canonical(_terms(relation, "produced_terms"))
        cooutputs_demand = tuple(row for row in produced_demand
                                 if row != target)
        demand_values = {
            "relation_id": relation_id,
            "required": [row.term_sha256 for row in _canonical(
                _terms(relation, "required_terms")
            )],
            "produced": [row.term_sha256 for row in produced_demand],
            "missing": [row.term_sha256 for row in missing_demand],
            "cooutputs": [row.term_sha256 for row in cooutputs_demand],
            "target_witness_id": target.term_sha256,
            "target_multiplicity": sum(row == target
                                       for row in produced_demand),
            "r2_witness_id": r2.term_sha256,
            "r2_initially_live": any(row == r2 for row in source),
        }
        expected_demands.append({
            **demand_values, "demand_id": stable_digest({
                "schema": "plan26_companion_demand_v1", **demand_values,
            }),
        })
        atomic_candidates = set()
        for witness in _terms(relation, "produced_terms"):
            atomic_candidates.update(atomic_required_index.get(
                witness.term_sha256, (),
            ))
        for witness in _terms(relation, "required_terms"):
            atomic_candidates.update(atomic_produced_index.get(
                witness.term_sha256, (),
            ))
        for service_id in sorted(atomic_candidates):
            expected_atomic_audits.extend(_checked_atomic_pair_audit(
                relation, service_by_id[service_id], source, target, r2,
                protected, sealed_anchor,
            ))
        relation_joins = []
        after_g, missing_g, peak_g = _apply(source, relation)
        identity_disposition = "ready"
        if after_g is None:
            identity_disposition = (
                "positive_expansion_frontier" if not missing_g
                else "atom_required_multiset_absent"
            )
            exclusions["identity:" + identity_disposition] += 1
        else:
            row = {
                "relation_id": relation_id, "service_id": None,
                "order": ("atom",), "contribution": (),
                "checkpoint": tuple(sorted(Counter(
                    item.term_sha256 for item in after_g
                ).items())), "peak": peak_g,
            }
            expected_joins.append(row)
            relation_joins.append(row)
        candidates = set(source_ready_ids)
        if after_g is not None:
            for witness in _terms(relation, "produced_terms"):
                for service_id in missing_term_index.get(
                    witness.term_sha256, (),
                ):
                    remaining, missing = _consume_exact(
                        after_g,
                        _terms(service_by_id[service_id], "required_terms"),
                    )
                    if remaining is not None and not missing:
                        candidates.add(service_id)
        excluded: dict[str, list[str]] = defaultdict(list)
        ready_service_ids = set()
        for service_id in sorted(candidates):
            service = service_by_id[service_id]
            successes, disposition = _attempt_connector(
                relation, service, handoff, source, target, r2,
            )
            if successes:
                for success in successes:
                    row = {
                        "relation_id": relation_id,
                        "service_id": service_id, **success,
                    }
                    expected_joins.append(row)
                    relation_joins.append(row)
                    ready_service_ids.add(service_id)
            else:
                if disposition != "connector_required_multiset_absent":
                    excluded[disposition].append(service_id)
        exceptional = {
            service_id for ids in excluded.values() for service_id in ids
        }
        default_count = (
            len(dynamic_ids) - len(ready_service_ids) - len(exceptional)
        )
        _require(default_count >= 0,
                 "independent compressed service partition overlaps")
        exclusions["connector_required_multiset_absent"] += default_count
        for reason, ids in excluded.items():
            exclusions[reason] += len(ids)
        for reason, ids in expected_static.items():
            exclusions[reason] += len(ids)
        expected_coverage[relation_id] = {
            "identity": identity_disposition,
            "default": "connector_required_multiset_absent",
            "dynamic_excluded": {key: tuple(sorted(value))
                                  for key, value in sorted(excluded.items())},
            "ready_service_ids": {
                row["service_id"] for row in relation_joins
                if row["service_id"] is not None
            },
            "join_rows": tuple(relation_joins),
        }
    supplied_joins = tuple(_field(connectors, "joins", ()))
    relation_by_id = {
        _identifier(row, "relation_id"): row for row in exact_relations
    }
    service_by_id_checked = {
        _identifier(row, "service_id"): row for row in services
    }
    for row in supplied_joins:
        relation_id = str(_field(row, "relation_id"))
        relation_pointer = _field(row, "relation")
        _require(
            relation_id in relation_by_id
            and relation_pointer is relation_by_id[relation_id]
            and _identifier(relation_pointer, "relation_id") == relation_id
            and _terms(relation_pointer, "required_terms")
            == _terms(relation_by_id[relation_id], "required_terms")
            and _terms(relation_pointer, "produced_terms")
            == _terms(relation_by_id[relation_id], "produced_terms"),
            "connector join substituted its runtime atom object",
        )
        service_id = _field(row, "connector_service_id")
        connector_pointer = _field(row, "connector")
        _require(
            service_id is None and connector_pointer is None
            or service_id in service_by_id_checked
            and connector_pointer is service_by_id_checked[service_id]
            and _identifier(connector_pointer, "service_id") == service_id
            and _identifier(_operation(connector_pointer), "operation_id")
            == _identifier(_operation(service_by_id_checked[service_id]),
                           "operation_id")
            and _terms(connector_pointer, "required_terms")
            == _terms(service_by_id_checked[service_id], "required_terms")
            and _terms(connector_pointer, "produced_terms")
            == _terms(service_by_id_checked[service_id], "produced_terms"),
            "connector join substituted its runtime service object",
        )
    supplied_join_rows = [{
        "relation_id": _field(row, "relation_id"),
        "service_id": _field(row, "connector_service_id"),
        "order": tuple(_field(row, "order")),
        "contribution": tuple(_field(row, "contribution")),
        "checkpoint": tuple(_field(row, "checkpoint_counter")),
        "peak": int(_field(row, "peak_weight")),
    } for row in supplied_joins]
    key = lambda row: repr((
        row["relation_id"], row["service_id"], row["order"],
        row["contribution"], row["checkpoint"], row["peak"],
    ))
    _require(sorted(expected_joins, key=key) == sorted(supplied_join_rows, key=key),
             "connector joins differ from independent exact DAG replay")
    expected_join_ids_by_relation: dict[str, tuple[str, ...]] = {}
    for relation_id, coverage_values in expected_coverage.items():
        join_ids = []
        for row in coverage_values.pop("join_rows"):
            join_ids.append(stable_digest({
                "schema": "plan26_connector_join_v1",
                "relation_id": row["relation_id"],
                "connector_service_id": row["service_id"],
                "order": list(row["order"]),
                "contribution": list(row["contribution"]),
                "checkpoint_counter": [list(item)
                                       for item in row["checkpoint"]],
                "peak_weight": row["peak"],
            }))
        expected_join_ids_by_relation[relation_id] = tuple(sorted(join_ids))
    supplied_coverage = {
        _field(row, "relation_id"): {
            "identity": _field(row, "identity_disposition"),
            "default": _field(row, "default_exclusion_reason"),
            "dynamic_excluded": {
                reason: tuple(ids) for reason, ids in
                tuple(_field(row, "dynamic_excluded_service_ids_by_reason"))
            },
            "ready_service_ids": {
                _field(join, "connector_service_id")
                for join in supplied_joins
                if _field(join, "relation_id") == _field(row, "relation_id")
                and _field(join, "connector_service_id") is not None
            },
            "join_ids": tuple(_field(row, "join_ids", ())),
        } for row in tuple(_field(connectors, "coverage", ()))
    }
    expected_coverage_with_ids = {
        relation_id: {**values, "join_ids":
                      expected_join_ids_by_relation[relation_id]}
        for relation_id, values in expected_coverage.items()
    }
    _require(supplied_coverage == expected_coverage_with_ids,
             "connector exclusion partition loses a logical service row")
    supplied_demands = []
    for demand in tuple(_field(connectors, "demands", ())):
        supplied_demands.append({
            "relation_id": _field(demand, "relation_id"),
            "required": [row.term_sha256 for row in _field(
                demand, "required_terms", ()
            )],
            "produced": [row.term_sha256 for row in _field(
                demand, "produced_terms", ()
            )],
            "missing": [row.term_sha256 for row in _field(
                demand, "missing_companions", ()
            )],
            "cooutputs": [row.term_sha256 for row in _field(
                demand, "cooutputs", ()
            )],
            "target_witness_id": _field(demand, "target_witness_id"),
            "target_multiplicity": int(_field(
                demand, "target_multiplicity",
            )),
            "r2_witness_id": _field(demand, "r2_witness_id"),
            "r2_initially_live": bool(_field(
                demand, "r2_initially_live",
            )),
            "demand_id": _field(demand, "demand_id"),
        })
    expected_demands.sort(key=lambda row: row["relation_id"])
    _require(supplied_demands == expected_demands,
             "connector demand ledger differs from exact source deficits")
    expected_atomic_audits.sort(
        key=lambda row: (row["relation_id"], row["service_id"]),
    )
    supplied_atomic_audits = [{
        "relation_id": _field(row, "relation_id"),
        "service_id": _field(row, "service_id"),
        "cancellation_counter": tuple(_field(
            row, "cancellation_counter",
        )),
        "external_required_counter": tuple(_field(
            row, "external_required_counter",
        )),
        "external_produced_counter": tuple(_field(
            row, "external_produced_counter",
        )),
        "disposition": _field(row, "disposition"),
        "audit_id": _field(row, "audit_id"),
    } for row in tuple(_field(connectors, "atomic_variant_audits", ()))]
    expected_atomic_seam_pairs = len({
        (row["relation_id"], row["service_id"])
        for row in expected_atomic_audits
    })
    expected_atomic_default = (
        len(exact_relations) * len(atomic_eligible_ids)
        - expected_atomic_seam_pairs
    )
    expected_atomic_ineligible = len(services) - len(atomic_eligible_ids)
    expected_atomic_viable = sum(
        row["disposition"] == "ready" for row in expected_atomic_audits
    )
    _require(
        supplied_atomic_audits == expected_atomic_audits
        and int(_field(connectors, "atomic_eligible_service_count"))
        == len(atomic_eligible_ids)
        and int(_field(
            connectors, "atomic_globally_ineligible_service_count",
        )) == expected_atomic_ineligible
        and int(_field(connectors, "atomic_seam_pair_count"))
        == expected_atomic_seam_pairs
        and int(_field(connectors, "atomic_default_no_seam_pair_count"))
        == expected_atomic_default
        and int(_field(connectors, "atomic_viable_variant_count"))
        == expected_atomic_viable == 0,
        "atomic G/C cancellation audit is incomplete or has a live variant",
    )
    supplied_static = {
        reason: tuple(ids) for reason, ids in tuple(_field(
            connectors, "static_excluded_service_ids_by_reason", (),
        ))
    }
    _require(
        tuple(_field(connectors, "service_ids", ())) == service_ids
        and supplied_static == expected_static,
        "connector service universe or static partition changed",
    )
    logical = len(exact_relations) * (len(services) + 1)
    _require(
        int(_field(connectors, "service_count")) == len(services)
        and int(_field(connectors, "logical_row_count")) == logical
        and bool(_field(connectors, "complete"))
        and tuple(_field(connectors, "exclusion_counts"))
        == tuple(sorted(exclusions.items())),
        "connector totals or completion claim differ from logical product",
    )
    expected_connector_atlas_id = stable_digest({
        "schema": "plan26_connector_atlas_identity_v1",
        "demand_ids": [row["demand_id"] for row in expected_demands],
        "join_ids": sorted(
            identifier for ids in expected_join_ids_by_relation.values()
            for identifier in ids
        ),
        "coverage": [{
            "relation_id": _field(row, "relation_id"),
            "identity_disposition": _field(row, "identity_disposition"),
            "default_exclusion_reason": _field(
                row, "default_exclusion_reason",
            ),
            "dynamic_excluded_service_ids_by_reason": {
                reason: list(ids) for reason, ids in tuple(_field(
                    row, "dynamic_excluded_service_ids_by_reason", (),
                ))
            },
            "join_ids": list(_field(row, "join_ids", ())),
        } for row in tuple(_field(connectors, "coverage", ()))],
        "service_ids": list(service_ids),
        "static_exclusions": [[reason, list(ids)]
                              for reason, ids in expected_static.items()],
        "service_count": len(services), "logical_row_count": logical,
        "exclusion_counts": [list(row)
                             for row in sorted(exclusions.items())],
        "atomic_variant_audit_ids": [row["audit_id"]
                                     for row in expected_atomic_audits],
        "atomic_eligible_service_count": len(atomic_eligible_ids),
        "atomic_globally_ineligible_service_count": expected_atomic_ineligible,
        "atomic_seam_pair_count": expected_atomic_seam_pairs,
        "atomic_default_no_seam_pair_count": expected_atomic_default,
        "atomic_viable_variant_count": expected_atomic_viable,
        "complete": True,
    })
    _require(_field(connectors, "atlas_id") == expected_connector_atlas_id,
             "connector atlas content identity changed")
    report = {
        "kind": "plan26_independent_connector_atlas",
        "status": "passed", "relation_count": len(exact_relations),
        "service_count": len(services), "logical_row_count": logical,
        "join_count": len(expected_joins),
        "atomic_variant_audit_count": len(expected_atomic_audits),
        "atomic_eligible_service_count": len(atomic_eligible_ids),
        "atomic_globally_ineligible_service_count": expected_atomic_ineligible,
        "atomic_seam_pair_count": expected_atomic_seam_pairs,
        "atomic_default_no_seam_pair_count": expected_atomic_default,
        "atomic_viable_variant_count": expected_atomic_viable,
        "exclusion_counts": dict(sorted(exclusions.items())),
    }
    report["report_sha256"] = stable_digest(report)
    return report


def _term_collision_columns(values: Sequence[TermWitness]) -> tuple[int, ...]:
    counts = Counter(row.column for row in values)
    return tuple(sorted(column for column, count in counts.items() if count > 1))


def _checked_occurrence(
    witness: TermWitness, owners: Sequence[str], origin: str,
    producer_id: str, ordinal: int, *, parents: Sequence[str] = (),
    upstream_id: str | None = None,
) -> dict[str, object]:
    owner_rows = tuple(sorted(set(str(row) for row in owners)))
    parent_rows = tuple(sorted(set(parents)))
    payload = {
        "schema": "plan26_grounded_occurrence_v1",
        "witness": witness.to_data(), "owners": list(owner_rows),
        "origin": origin, "producer_id": producer_id,
        "parent_occurrence_ids": list(parent_rows),
        "upstream_occurrence_id": upstream_id, "ordinal": ordinal,
    }
    return {
        "witness": witness, "owners": owner_rows, "origin": origin,
        "producer_id": producer_id, "parent_occurrence_ids": parent_rows,
        "upstream_occurrence_id": upstream_id, "ordinal": ordinal,
        "occurrence_id": stable_digest(payload),
    }


def _checked_occurrence_data(row: Mapping[str, object]) -> dict[str, object]:
    return {
        "witness": _field(row, "witness").to_data(),
        "owners": list(_field(row, "owners")),
        "origin": _field(row, "origin"),
        "producer_id": _field(row, "producer_id"),
        "parent_occurrence_ids": list(_field(row, "parent_occurrence_ids")),
        "upstream_occurrence_id": _field(row, "upstream_occurrence_id"),
        "ordinal": _field(row, "ordinal"),
        "occurrence_id": _field(row, "occurrence_id"),
    }


def _checked_occurrences(
    values: Iterable[Mapping[str, object]],
) -> tuple[Mapping[str, object], ...]:
    return tuple(sorted(values, key=lambda row: (
        _witness_sort_key(_field(row, "witness")),
        tuple(_field(row, "owners")), _field(row, "occurrence_id"),
    )))


def _checked_state(
    occurrences: Sequence[Mapping[str, object]], *, formal: bool,
    remaining: Sequence[str], used: Sequence[str], peak: int,
    paths: Sequence[str], handoff: object,
) -> dict[str, object]:
    rows = _checked_occurrences(occurrences)
    remaining_rows = tuple(sorted(set(remaining)))
    used_rows = tuple(sorted(set(used)))
    boundary = tuple(_field(handoff, "source_boundary_entries", ()))
    goals = tuple(_field(handoff, "source_goal_pairs", ()))
    tensor = tuple(term_sum(_field(row, "witness") for row in rows))
    source_tensor = tuple(term_sum(_source_terms(handoff)))
    _require(tensor == source_tensor,
             "independent occurrence state changed the source tensor")
    trace = stable_digest({
        "schema": "plan26_coordinate_trace_v1",
        "source_future_id": _field(handoff, "source_future_id"),
        "source_state_id": _field(handoff, "source_state_id"),
        "core_id": _field(handoff, "source_core_id"),
        "lane": _field(handoff, "source_lane"),
        "boundary_entries": [list(row) for row in boundary],
        "goal_pairs": [list(row) for row in goals],
        "tensor_entries": [list(row) for row in tensor],
        "owner_occurrences": [[
            _field(row, "occurrence_id"),
            _field(row, "witness").term_sha256,
            list(_field(row, "owners")),
        ] for row in rows],
    })
    payload = {
        "schema": "plan26_grounding_state_v1",
        "occurrence_ids": [_field(row, "occurrence_id") for row in rows],
        "formal_discharged": formal,
        "remaining_resources": list(remaining_rows),
        "used_resources": list(used_rows), "peak_weight": peak,
        "path_ids": list(paths), "coordinate_trace_id": trace,
    }
    return {
        "occurrences": rows, "formal": formal,
        "remaining": remaining_rows, "used": used_rows,
        "peak": peak, "paths": tuple(paths), "tensor": tensor,
        "coordinate_trace_id": trace, "state_id": stable_digest(payload),
    }


def _checked_state_data(
    state: Mapping[str, object], handoff: object,
) -> dict[str, object]:
    rows = tuple(_field(state, "occurrences"))
    tensor = tuple(_field(state, "tensor"))
    return {
        "state_id": _field(state, "state_id"), "weight": len(rows),
        "formal_discharged": _field(state, "formal"),
        "remaining_resources": list(_field(state, "remaining")),
        "used_resources": list(_field(state, "used")),
        "peak_weight": _field(state, "peak"),
        "path_ids": list(_field(state, "paths")),
        "source_future_id": _field(handoff, "source_future_id"),
        "source_state_id": _field(handoff, "source_state_id"),
        "core_id": _field(handoff, "source_core_id"),
        "lane": _field(handoff, "source_lane"),
        "boundary_entries": [list(row) for row in _field(
            handoff, "source_boundary_entries", (),
        )],
        "goal_pairs": [list(row) for row in _field(
            handoff, "source_goal_pairs", (),
        )],
        "source_tensor_entries": [list(row) for row in tuple(
            term_sum(_source_terms(handoff))
        )],
        "current_tensor_entries": [list(row) for row in tensor],
        "coordinate_trace_id": _field(state, "coordinate_trace_id"),
        "occurrence_ids": [_field(row, "occurrence_id") for row in rows],
        "occurrences": [_checked_occurrence_data(row) for row in rows],
    }


def _checked_source_state(handoff: object) -> tuple[dict[str, object], str, tuple[str, ...]]:
    bindings = _source_bindings(handoff)
    protected = _field(handoff, "protected_m_witness")
    protected_upstream = str(_field(handoff, "protected_source_occurrence_id"))
    source_state_id = str(_field(handoff, "source_state_id"))
    rows = []
    for ordinal, binding in enumerate(bindings):
        witness = _field(binding, "witness")
        upstream = protected_upstream if witness == protected else stable_digest({
            "schema": "plan26_source_occurrence_binding_v1",
            "source_state_id": source_state_id,
            "witness_id": witness.term_sha256,
            "owners": list(_field(binding, "owners")),
            "origin": str(_field(binding, "origin")),
        })
        rows.append(_checked_occurrence(
            witness, tuple(_field(binding, "owners")),
            str(_field(binding, "origin")), source_state_id, ordinal,
            upstream_id=upstream,
        ))
    state = _checked_state(
        rows, formal=False, remaining=(), used=(),
        peak=int(_field(handoff, "source_peak_weight", len(rows))),
        paths=(), handoff=handoff,
    )
    protected_rows = tuple(row for row in rows
                           if _field(row, "witness") == protected)
    _require(len(protected_rows) == 1,
             "independent source lost the protected occurrence")
    anchor_columns = set(fixed_anchor().indices)
    anchor_ids = tuple(sorted(
        str(_field(row, "occurrence_id")) for row in rows
        if _field(row, "witness").column in anchor_columns
    ))
    return state, str(_field(protected_rows[0], "occurrence_id")), anchor_ids


def _checked_stage(
    name: str, operation_id: str, before_id: str,
    after_id: str | None, consumed: Sequence[str], produced: Sequence[str],
    missing: Sequence[str], collisions: Sequence[int], reason: str,
    owner_assignments: Sequence[
        tuple[str, tuple[str, ...], tuple[str, ...]]
    ] = (),
    attempted_frontier: Sequence[Mapping[str, object]] = (),
) -> dict[str, object]:
    return {
        "name": name, "operation_id": operation_id,
        "before_state_id": before_id, "after_state_id": after_id,
        "consumed_occurrence_ids": list(consumed),
        "produced_occurrence_ids": list(produced),
        "missing_witness_ids": list(missing),
        "collision_columns": list(collisions), "reason": reason,
        "canceled_occurrence_pairs": [],
        "produced_owner_assignments": [[
            occurrence_id, list(owners), list(parents)
        ] for occurrence_id, owners, parents in owner_assignments],
        "attempted_frontier": [
            _checked_occurrence_data(row) for row in attempted_frontier
        ],
    }


def _checked_apply(
    state: Mapping[str, object], operation: object, *, name: str,
    operation_id: str, handoff: object, resources: Sequence[str] = (),
    allow_collisions: bool = False,
) -> tuple[dict[str, object] | None, dict[str, object]]:
    required = _terms(operation, "required_terms")
    produced = _terms(operation, "produced_terms")
    _require(_zero_sides(required, produced),
             "independent continuation received an open operation")
    remaining = list(_field(state, "occurrences"))
    selected = []
    missing = []
    required_groups: list[tuple[TermWitness, int]] = []
    for wanted in required:
        group = next((index for index, (row, _count) in enumerate(
            required_groups
        ) if row == wanted), None)
        if group is None:
            required_groups.append((wanted, 1))
        else:
            row, count = required_groups[group]
            required_groups[group] = (row, count + 1)
    for wanted, needed in required_groups:
        matches = [index for index, row in enumerate(remaining)
                   if _field(row, "witness") == wanted]
        if len(matches) > needed:
            return None, _checked_stage(
                name, operation_id, str(_field(state, "state_id")), None,
                (), (), (), (), "ambiguous_occurrence_binding",
            )
        if len(matches) < needed:
            missing.extend((wanted.term_sha256,) * (needed - len(matches)))
        for index in reversed(matches):
            selected.append(remaining.pop(index))
    if missing:
        return None, _checked_stage(
            name, operation_id, str(_field(state, "state_id")), None,
            tuple(_field(row, "occurrence_id") for row in selected), (),
            missing, (), "source_prerequisite_absent",
        )
    requested = tuple(sorted(set(resources)))
    if requested and (
        tuple(_field(state, "remaining")) != requested
        or tuple(_field(state, "used"))
    ):
        return None, _checked_stage(
            name, operation_id, str(_field(state, "state_id")), None,
            tuple(_field(row, "occurrence_id") for row in selected), (),
            (), (), "chart_resource_mismatch",
        )
    owners = tuple(sorted({owner for row in selected
                           for owner in _field(row, "owners")}))
    parents = tuple(sorted(_field(row, "occurrence_id") for row in selected))
    outputs = tuple(_checked_occurrence(
        witness, owners, name, operation_id, ordinal, parents=parents,
    ) for ordinal, witness in enumerate(produced))
    assignments = tuple(sorted((
        str(_field(row, "occurrence_id")), tuple(_field(row, "owners")),
        tuple(_field(row, "parent_occurrence_ids")),
    ) for row in outputs))
    working = tuple((*remaining, *outputs))
    peak = max(int(_field(state, "peak")), len(working))
    if len(working) > MAX_PREFIX_PEAK_WEIGHT:
        return None, _checked_stage(
            name, operation_id, str(_field(state, "state_id")), None,
            parents, tuple(_field(row, "occurrence_id") for row in outputs),
            (), (), "positive_expansion_frontier",
            assignments, outputs,
        )
    collisions = _term_collision_columns(tuple(
        _field(row, "witness") for row in working
    ))
    if collisions and not allow_collisions:
        return None, _checked_stage(
            name, operation_id, str(_field(state, "state_id")), None,
            parents, tuple(_field(row, "occurrence_id") for row in outputs),
            (), collisions, "column_collision",
            assignments, outputs,
        )
    after = _checked_state(
        working, formal=bool(_field(state, "formal")),
        remaining=(() if requested else tuple(_field(state, "remaining"))),
        used=(requested if requested else tuple(_field(state, "used"))),
        peak=peak, paths=(*tuple(_field(state, "paths")), operation_id),
        handoff=handoff,
    )
    return after, _checked_stage(
        name, operation_id, str(_field(state, "state_id")),
        str(_field(after, "state_id")), parents,
        tuple(_field(row, "occurrence_id") for row in outputs), (), (),
        "applied_atomic_frontier" if collisions else "applied", assignments,
        outputs,
    )


def _expected_continuation(
    handoff: object, join: object, context: object,
) -> dict[str, object]:
    """Rebuild owner-coloured occurrences and every coordinate stage."""

    state, protected_id, anchor_ids = _checked_source_state(handoff)
    relation = _field(join, "relation")
    connector = _field(join, "connector")
    operations = {"atom": relation, "connector": connector}
    stages = []
    target_occurrence_id = None
    materialized = committed = success = False
    checkpoint_state = None
    prefix_stages: tuple[Mapping[str, object], ...] = ()
    k_state = None
    failure = None
    final_state = None
    for name in tuple(_field(join, "order")):
        operation = operations[name]
        _require(operation is not None, "join order names no operation")
        identifier = (str(_field(join, "relation_id")) if name == "atom"
                      else str(_field(join, "connector_service_id")))
        after, stage = _checked_apply(
            state, operation, name=name, operation_id=identifier,
            handoff=handoff,
        )
        stages.append(stage)
        if after is None:
            failure = str(stage["reason"])
            final_state = state
            break
        state = after
    if failure is None:
        target = _field(handoff, "target_witness")
        target_rows = tuple(row for row in _field(state, "occurrences")
                            if _field(row, "witness") == target)
        occupants = tuple(row for row in _field(state, "occurrences")
                          if _field(row, "witness").column == target.column)
        if len(target_rows) != 1:
            failure = "literal_target_multiplicity"
            final_state = state
        elif occupants != target_rows:
            target_occurrence_id = str(_field(target_rows[0], "occurrence_id"))
            failure = "early_target_column_collision"
            final_state = state
        else:
            target_occurrence_id = str(_field(target_rows[0], "occurrence_id"))
            state = _checked_state(
                tuple(_field(state, "occurrences")), formal=True,
                remaining=tuple(_field(state, "remaining")),
                used=tuple(_field(state, "used")),
                peak=int(_field(state, "peak")),
                paths=tuple(_field(state, "paths")), handoff=handoff,
            )
            live_ids = {_field(row, "occurrence_id")
                        for row in _field(state, "occurrences")}
            if protected_id not in live_ids:
                failure = "protected_m_changed"
                final_state = state
            elif not set(anchor_ids) <= live_ids:
                failure = "sealed_anchor_changed"
                final_state = state
            else:
                materialized = True
                checkpoint_state = state
                prefix_stages = tuple(stages)
    if not prefix_stages:
        prefix_stages = tuple(stages)
    if failure is None:
        collapsed = _field(handoff, "collapsed_operation")
        after_k, stage = _checked_apply(
            state, collapsed, name="collapsed_k4",
            operation_id=_identifier(collapsed, "operation_id"),
            handoff=handoff,
        )
        stages.append(stage)
        if after_k is None:
            failure = "collapsed_k4:" + str(stage["reason"])
            final_state = state
        else:
            committed = True
            state = after_k
            k_state = after_k
    if failure is None:
        chart_id = str(_field(context, "chart_operation_id"))
        charts = tuple(row for row in _field(handoff, "chart_operations", ())
                       if _identifier(row, "operation_id") == chart_id)
        _require(len(charts) == 1, "context names no unique chart")
        operands = tuple(row for row in _field(handoff, "chart_operands", ())
                         if _field(row, "operation_id") == chart_id)
        _require(len(operands) == 1, "chart has no checked resource operand")
        resources = tuple(sorted(set(_field(
            _field(operands[0], "chart_resources"), "resource_ids", (),
        ))))
        state = _checked_state(
            tuple(_field(state, "occurrences")), formal=True,
            remaining=resources, used=(), peak=int(_field(state, "peak")),
            paths=tuple(_field(state, "paths")), handoff=handoff,
        )
        after_chart, stage = _checked_apply(
            state, charts[0], name="chart", operation_id=chart_id,
            handoff=handoff, resources=resources,
        )
        stages.append(stage)
        if after_chart is None:
            failure = "chart:" + str(stage["reason"])
            final_state = k_state
        else:
            state = after_chart
    if failure is None:
        q = _field(handoff, "repair_input_witness")
        q_rows = tuple(row for row in _field(state, "occurrences")
                       if _field(row, "witness") == q)
        occupants = tuple(row for row in _field(state, "occurrences")
                          if _field(row, "witness").column == q.column)
        if len(q_rows) != 1 or occupants != q_rows:
            failure = "chart_repair_input_temporal_collision"
            final_state = state
    if failure is None:
        repair = _field(handoff, "repair_operation")
        after_repair, stage = _checked_apply(
            state, repair, name="repair",
            operation_id=_identifier(repair, "operation_id"), handoff=handoff,
        )
        stages.append(stage)
        if after_repair is None:
            failure = "repair:" + str(stage["reason"])
            final_state = state
        else:
            state = after_repair
            live_ids = {_field(row, "occurrence_id")
                        for row in _field(state, "occurrences")}
            success = bool(
                protected_id in live_ids and set(anchor_ids) <= live_ids
                and not _term_collision_columns(tuple(
                    _field(row, "witness")
                    for row in _field(state, "occurrences")
                ))
                and bool(_field(state, "formal"))
                and not tuple(_field(state, "remaining"))
                and tuple(_field(state, "used")) == resources
            )
            if not success:
                failure = "final_coordinate_gate"
            final_state = state
    protected = bool(final_state is not None and protected_id in {
        _field(row, "occurrence_id") for row in _field(
            final_state, "occurrences", (),
        )
    })
    anchor = bool(final_state is not None and set(anchor_ids) <= {
        _field(row, "occurrence_id") for row in _field(
            final_state, "occurrences", (),
        )
    })
    return {
        "materialized": materialized, "committed": committed,
        "success": success, "failure": failure,
        "target_occurrence_id": target_occurrence_id,
        "protected": protected, "anchor": anchor,
        "stages": tuple(stages), "final_state": final_state,
        "checkpoint_state": checkpoint_state,
        "prefix_stages": prefix_stages,
    }


def independent_replay_report(
    handoff: object, connectors: object, replay: object,
) -> dict[str, object]:
    """Rebuild every join/context continuation and its control invariants."""

    joins = tuple(_field(connectors, "joins", ()))
    contexts = tuple(_field(handoff, "contexts", ()))
    rows = tuple(_field(replay, "replays", ()))
    expected_keys = {
        (_field(join, "join_id"), _field(context, "context_id"))
        for join in joins for context in contexts
    }
    supplied = {
        (_field(row, "join_id"), _field(row, "context_id")): row
        for row in rows
    }
    _require(len(supplied) == len(rows) and set(supplied) == expected_keys,
             "replay atlas omits or duplicates a join/context row")
    relation_by_join = {_field(row, "join_id"): row for row in joins}
    context_by_id = {_field(row, "context_id"): row for row in contexts}
    population_ids = {name: set() for name in ("S", "M", "K", "Z")}
    successes = 0
    expected_rows_for_discovery = []
    for (join_id, context_id), row in supplied.items():
        join = relation_by_join[join_id]
        context = context_by_id[context_id]
        expected = _expected_continuation(handoff, join, context)
        expected_rows_for_discovery.append((row, expected))
        materialized = bool(expected["materialized"])
        committed = bool(expected["committed"])
        success = bool(expected["success"])
        failure = expected["failure"]
        relation_id = _field(join, "relation_id")
        population_ids["S"].add(join_id)
        if materialized:
            population_ids["M"].add(join_id)
        if committed:
            population_ids["K"].add(join_id)
        if success:
            population_ids["Z"].add(_field(row, "replay_id"))
            successes += 1
        _require(
            _field(row, "relation_id") == relation_id
            and bool(_field(row, "source_ready"))
            and bool(_field(row, "materialized")) == materialized
            and bool(_field(row, "k4_committed")) == committed
            and bool(_field(row, "coordinate_success")) == success
            and _field(row, "first_failure") == failure
            and _field(row, "target_occurrence_id")
            == expected["target_occurrence_id"]
            and bool(_field(row, "protected_m_preserved"))
            == bool(expected["protected"])
            and bool(_field(row, "anchor_preserved"))
            == bool(expected["anchor"]),
            "producer replay flags differ from independent literal path",
        )
        stages = tuple(_field(row, "stages", ()))
        supplied_stage_data = tuple(_field(stage, "to_data")()
                                    for stage in stages)
        _require(
            supplied_stage_data == tuple(expected["stages"]),
            "producer occurrence bindings or state transition IDs differ",
        )
        expected_final = expected["final_state"]
        supplied_final = _field(row, "final_state")
        _require(
            (expected_final is None and supplied_final is None)
            or expected_final is not None and supplied_final is not None
            and _field(supplied_final, "to_data")(
                include_occurrences=True
            ) == _checked_state_data(expected_final, handoff),
            "producer final owner/resource/boundary state differs",
        )
        expected_missing = tuple(sorted({identifier
            for stage in expected["stages"]
            for identifier in stage["missing_witness_ids"]}))
        expected_collisions = tuple(sorted({column
            for stage in expected["stages"]
            for column in stage["collision_columns"]}))
        completed_repair = bool(
            expected["stages"]
            and expected["stages"][-1]["name"] == "repair"
            and expected["stages"][-1]["after_state_id"] is not None
        )
        if completed_repair:
            expected_cost = (
                0 if _field(join, "connector_service_id") is None else 1,
                max(0, int(_field(expected_final, "peak"))
                    - len(_field(_checked_source_state(handoff)[0],
                                 "occurrences"))),
                0, 0, 0 if success else 1,
            )
        else:
            expected_cost = (
                0 if _field(join, "connector_service_id") is None else 1,
                int(_field(join, "peak_weight")),
                len(expected_missing), len(expected_collisions),
                0 if committed else 1,
            )
        replay_values = {
            "join_id": join_id, "relation_id": relation_id,
            "connector_service_id": _field(
                join, "connector_service_id",
            ),
            "context_id": context_id, "source_ready": True,
            "materialized": materialized,
            "k4_committed": committed,
            "coordinate_success": success,
            "target_occurrence_id": expected["target_occurrence_id"],
            "first_failure": failure,
            "missing_witness_ids": list(expected_missing),
            "collision_columns": list(expected_collisions),
            "protected_m_preserved": bool(expected["protected"]),
            "anchor_preserved": bool(expected["anchor"]),
            "stages": list(expected["stages"]),
            "cost": list(expected_cost),
            "final_state_id": (None if expected_final is None else
                               _field(expected_final, "state_id")),
        }
        expected_replay_id = stable_digest({
            "schema": "plan26_grounding_replay_v1", **replay_values,
        })
        _require(
            tuple(_field(row, "missing_witness_ids")) == expected_missing
            and tuple(_field(row, "collision_columns"))
            == expected_collisions
            and tuple(_field(row, "cost")) == expected_cost
            and _field(row, "replay_id") == expected_replay_id,
            "grounding replay content identity or residual charges changed",
        )
        if materialized:
            names = tuple(_field(stage, "name") for stage in stages)
            _require("collapsed_k4" in names
                     and names.index("collapsed_k4")
                     > names.index("atom"),
                     "collapsed K4 did not consume a prior atom target")
        if success:
            _require(
                tuple(_field(stage, "name") for stage in stages)[-3:]
                == ("collapsed_k4", "chart", "repair")
                and bool(_field(row, "protected_m_preserved"))
                and bool(_field(row, "anchor_preserved")),
                "successful route lost temporal stages or protected context",
            )
    discovery_groups: dict[str, list[tuple[object, Mapping[str, object]]]] = {}
    for row, expected in expected_rows_for_discovery:
        state = expected["final_state"]
        if state is None:
            continue
        state_key = stable_digest({
            "schema": "plan26_owner_resource_boundary_state_v1",
            "terms": sorted(
                (_field(item, "witness").term_sha256,
                 list(_field(item, "owners")))
                for item in _field(state, "occurrences")
            ),
            "remaining_resources": list(_field(state, "remaining")),
            "used_resources": list(_field(state, "used")),
            "boundary_entries": [list(item) for item in _field(
                handoff, "source_boundary_entries", (),
            )],
            "goal_pairs": [list(item) for item in _field(
                handoff, "source_goal_pairs", (),
            )],
            "formal_discharged": bool(_field(state, "formal")),
        })
        discovery_groups.setdefault(state_key, []).append((row, expected))
    expected_discoveries = []
    for state_key, group in sorted(discovery_groups.items()):
        join_ids = tuple(sorted({_field(row, "join_id")
                                 for row, _expected in group}))
        paths = tuple(sorted({tuple(
            stage["operation_id"] for stage in expected["stages"]
        ) for _row, expected in group}))
        if len(join_ids) < 2 or len(paths) < 2:
            continue
        replay_ids = tuple(sorted(_field(row, "replay_id")
                                  for row, _expected in group))
        values = {
            "state_key": state_key, "replay_ids": replay_ids,
            "join_ids": join_ids, "presentation_paths": paths,
            "exact_difference_zero": True,
        }
        expected_discoveries.append({
            **values, "recursive_promotion": False,
            "discovery_id": stable_digest({
                "schema": "plan26_grounding_discovery_difference_v1",
                **values,
            }),
        })
    supplied_discoveries = [
        _field(row, "to_data")() for row in tuple(_field(
            replay, "discovery_differences", (),
        ))
    ]
    _require(
        supplied_discoveries == expected_discoveries,
        "grounding ambiguity/difference atlas changed or recursed",
    )
    controls = _field(replay, "controls")
    collapsed = _field(handoff, "collapsed_operation")
    expanded = tuple(_field(handoff, "expanded_operations", ()))

    def exterior(operations: Sequence[object]) -> Counter[str]:
        result: Counter[str] = Counter()
        for operation in operations:
            result.update(row.term_sha256 for row in _terms(operation, "required_terms"))
            result.subtract(row.term_sha256 for row in _terms(operation, "produced_terms"))
        for witness_id in tuple(result):
            if not result[witness_id]:
                del result[witness_id]
        return result

    expanded_controls = tuple(_field(controls, "expanded_rows", ()))
    external_expanded = tuple(sorted(exterior(expanded).items()))
    external_collapsed = tuple(sorted(exterior((collapsed,)).items()))
    owner_proof = _field(handoff, "owner_no_go")
    expected_owner_no_go = bool(
        _field(owner_proof, "induction_rule")
        == "output_owners_are_exact_union_of_consumed_component_owners"
        and bool(_field(owner_proof, "monotone_owner_union"))
        and bool(_field(owner_proof, "singleton_restoration_impossible"))
        and tuple(_field(owner_proof, "proof_path_operation_ids", ()))
        == tuple(sorted(_identifier(row, "operation_id")
                        for row in expanded))
        and bool(tuple(_field(owner_proof, "introduced_owner_ids", ())))
    )
    _checked_source, checked_protected_id, _checked_anchor_ids = \
        _checked_source_state(handoff)
    expected_expanded_rows = {}
    for join in joins:
        continuation = _expected_continuation(
            handoff, join, contexts[0],
        )
        checkpoint = continuation["checkpoint_state"]
        prefix_stages = tuple(continuation["prefix_stages"])
        failure = (None if checkpoint is not None
                   else continuation["failure"])
        expanded_stages = []
        state = checkpoint
        if state is not None and failure is None:
            for operation in expanded:
                state, stage = _checked_apply(
                    state, operation, name="expanded_control",
                    operation_id=_identifier(operation, "operation_id"),
                    handoff=handoff, allow_collisions=True,
                )
                expanded_stages.append(stage)
                if state is None:
                    failure = stage["reason"]
                    break
        original_consumed = bool(
            checkpoint is not None and state is not None
            and checked_protected_id in {
                _field(row, "occurrence_id")
                for row in _field(checkpoint, "occurrences")
            }
            and checked_protected_id not in {
                _field(row, "occurrence_id")
                for row in _field(state, "occurrences")
            }
        )
        singleton_impossible = bool(
            state is not None and original_consumed and all(
                tuple(_field(row, "owners"))
                != (_field(handoff, "protected_m_owner"),)
                for row in _field(state, "occurrences")
                if _field(row, "witness")
                == _field(handoff, "protected_m_witness")
            )
        )
        values = {
            "join_id": _field(join, "join_id"),
            "prefix_stage_ids": tuple(stable_digest({
                "schema": "plan26_stage_binding_v1", **stage,
            }) for stage in prefix_stages),
            "expanded_stage_ids": tuple(stable_digest({
                "schema": "plan26_stage_binding_v1", **stage,
            }) for stage in expanded_stages),
            "expanded_external_counter": external_expanded,
            "collapsed_external_counter": external_collapsed,
            "exact_tensor_equal": external_expanded == external_collapsed,
            "original_protected_consumed": original_consumed,
            "singleton_restoration_impossible": (
                singleton_impossible or expected_owner_no_go
            ),
            "status": (
                "owner_incoherent"
                if failure is None and singleton_impossible
                else "blocked:" + str(failure)
            ),
        }
        expected_expanded_rows[values["join_id"]] = {
            **values, "control_id": stable_digest({
                "schema": "plan26_expanded_control_v1", **values,
            }),
        }
    _require(
        len(expanded_controls) == len(expected_expanded_rows)
        and {
            _field(row, "join_id"): {
                "join_id": _field(row, "join_id"),
                "prefix_stage_ids": tuple(_field(
                    row, "prefix_stage_ids",
                )),
                "expanded_stage_ids": tuple(_field(
                    row, "expanded_stage_ids",
                )),
                "expanded_external_counter": tuple(_field(
                    row, "expanded_external_counter",
                )),
                "collapsed_external_counter": tuple(_field(
                    row, "collapsed_external_counter",
                )),
                "exact_tensor_equal": bool(_field(
                    row, "exact_tensor_equal",
                )),
                "original_protected_consumed": bool(_field(
                    row, "original_protected_consumed",
                )),
                "singleton_restoration_impossible": bool(_field(
                    row, "singleton_restoration_impossible",
                )),
                "status": _field(row, "status"),
                "control_id": _field(row, "control_id"),
            }
            for row in expanded_controls
        } == expected_expanded_rows,
        "expanded controls are not a complete bound prefix pairing",
    )
    inverse_controls = tuple(_field(controls, "inverse_rows", ()))
    service_shelf = _services(handoff)
    strict_controls = len(service_shelf) == EXPECTED_SERVICE_COUNT
    inverse_services = tuple(service for service in service_shelf if (
        _identifier(service, "service_id") == INVERSE_K4_SERVICE_ID
        if strict_controls else
        _terms(service, "required_terms")
        == _terms(collapsed, "produced_terms")
    ))
    _require(len(inverse_services) == 1,
             "independent control check found no unique inverse K4 service")
    inverse = inverse_services[0]
    inverse_service_id = _identifier(inverse, "service_id")
    inverse_operation_id = _identifier(_operation(inverse), "operation_id")
    inverse_required = _terms(inverse, "required_terms")
    inverse_produced = _terms(inverse, "produced_terms")
    _require(
        Counter(inverse_required)
        == Counter(_terms(collapsed, "produced_terms"))
        and Counter(inverse_produced)
        == Counter(_terms(collapsed, "required_terms"))
        and _zero_sides(inverse_required, inverse_produced),
        "inverse K4 lost the exact X -> d602+R2 identity",
    )
    source_counter = Counter(row.term_sha256 for row in _source_terms(handoff))
    inverse_missing_rows = []
    source_working = source_counter.copy()
    for wanted in inverse_required:
        if source_working[wanted.term_sha256]:
            source_working[wanted.term_sha256] -= 1
        else:
            inverse_missing_rows.append(wanted.term_sha256)
    inverse_missing = tuple(sorted(inverse_missing_rows))
    target = _field(handoff, "target_witness")
    r2 = next(row for row in _terms(collapsed, "required_terms")
              if row != target)
    inverse_bases = []
    for join in joins:
        expected = _expected_continuation(handoff, join, contexts[0])
        checkpoint = expected["checkpoint_state"]
        if checkpoint is None:
            continue
        after_k, _stage = _checked_apply(
            checkpoint, collapsed, name="inverse_control_post_k",
            operation_id=_identifier(collapsed, "operation_id"),
            handoff=handoff,
        )
        if after_k is not None:
            post_witnesses = tuple(_field(row, "witness") for row in _field(
                after_k, "occurrences",
            ))
            inverse_bases.append((
                str(_field(join, "join_id")),
                str(_field(after_k, "state_id")), post_witnesses,
                "live_post_k_state",
            ))
    if not inverse_bases:
        operation_id = _identifier(collapsed, "operation_id")
        post_witnesses = _terms(collapsed, "produced_terms")
        control_id = stable_digest({
            "schema": "plan26_collapsed_output_timing_control_v1",
            "collapsed_operation_id": operation_id,
            "produced_counter": [list(row) for row in sorted(Counter(
                witness.term_sha256 for witness in post_witnesses
            ).items())],
        })
        inverse_bases.append((
            None, control_id, post_witnesses, "collapsed_output_control",
        ))
    expected_inverse_rows = {}
    for join_id, post_k_state_id, post_witnesses, timing_basis in inverse_bases:
        post_counter = Counter(row.term_sha256 for row in post_witnesses)
        post_missing_rows = []
        for wanted in inverse_required:
            if post_counter[wanted.term_sha256]:
                post_counter[wanted.term_sha256] -= 1
            else:
                post_missing_rows.append(wanted.term_sha256)
        post_missing = tuple(sorted(post_missing_rows))
        for context in contexts:
            values = {
                "join_id": join_id,
                "context_id": _field(context, "context_id"),
                "timing_basis": timing_basis,
                "service_id": inverse_service_id,
                "operation_id": inverse_operation_id,
                "post_k_state_id": post_k_state_id,
                "source_missing_witness_ids": inverse_missing,
                "post_k_missing_witness_ids": post_missing,
                "required_x_witness_id": inverse_required[0].term_sha256,
                "produced_target_witness_id": target.term_sha256,
                "produced_r2_witness_id": r2.term_sha256,
                "source_ready": not inverse_missing,
                "post_k_ready": not post_missing,
                "downstream_only": bool(inverse_missing) and not post_missing,
            }
            expected_inverse_rows[(join_id, values["context_id"])] = {
                **values, "control_id": stable_digest({
                    "schema": "plan26_inverse_control_v2", **values,
                }),
            }
    supplied_inverse_rows = {
        (_field(row, "join_id"), _field(row, "context_id")): {
            "join_id": _field(row, "join_id"),
            "context_id": _field(row, "context_id"),
            "timing_basis": _field(row, "timing_basis"),
            "service_id": _field(row, "service_id"),
            "operation_id": _field(row, "operation_id"),
            "post_k_state_id": _field(row, "post_k_state_id"),
            "source_missing_witness_ids": tuple(_field(
                row, "source_missing_witness_ids",
            )),
            "post_k_missing_witness_ids": tuple(_field(
                row, "post_k_missing_witness_ids",
            )),
            "required_x_witness_id": _field(row, "required_x_witness_id"),
            "produced_target_witness_id": _field(
                row, "produced_target_witness_id",
            ),
            "produced_r2_witness_id": _field(
                row, "produced_r2_witness_id",
            ),
            "source_ready": bool(_field(row, "source_ready")),
            "post_k_ready": bool(_field(row, "post_k_ready")),
            "downstream_only": bool(_field(row, "downstream_only")),
            "control_id": _field(row, "control_id"),
        } for row in inverse_controls
    }
    _require(
        (not strict_controls or inverse_service_id == INVERSE_K4_SERVICE_ID)
        and (not strict_controls
             or inverse_operation_id == INVERSE_K4_OPERATION_ID)
        and supplied_inverse_rows == expected_inverse_rows,
        "inverse controls lost their named X -> d602+R2 timing",
    )
    formal_controls = tuple(_field(controls, "formal_rows", ()))
    formal_specs = tuple(_field(handoff, "plan25_formal_controls", ()))
    expected_formal_rows: dict[tuple[object, ...], object] = {}
    expected_reclassification_count = 0
    expected_formal_ok = all(
        _field(row, "witness") != _field(handoff, "target_witness")
        for row in _source_bindings(handoff)
    )
    if formal_specs:
        operation_by_id = {
            _identifier(row, "operation_id"): row
            for row in _field(handoff, "plan25_control_operations", ())
        }
        def control_path(
            available: Sequence[TermWitness], *, mode: str,
            consumer: object, chart: object,
        ) -> tuple[str, tuple[str, ...], tuple[str, ...]]:
            state = list(_canonical(available))
            path = []
            operations = ((consumer, chart) if mode == "R_then_X"
                          else (chart, consumer))
            for operation in operations:
                operation_id = _identifier(operation, "operation_id")
                path.append(operation_id)
                missing = []
                for wanted in _terms(operation, "required_terms"):
                    match = next((index for index, actual in enumerate(state)
                                  if actual == wanted), None)
                    if match is None:
                        missing.append(wanted)
                    else:
                        state.pop(match)
                if missing:
                    return (
                        "required_exact_source_absent",
                        tuple(row.term_sha256 for row in _canonical(missing)),
                        tuple(path),
                    )
                state = list(_canonical((
                    *state, *_terms(operation, "produced_terms"),
                )))
                if _term_collision_columns(state):
                    return "column_collision", (), tuple(path)
            return "ready", (), tuple(path)

        prefix_by_arm = {
            str(_field(row, "arm_id")): row
            for row in _field(handoff, "plan25_control_prefixes", ())
        }
        for spec in formal_specs:
            arm_id = str(_field(spec, "arm_id"))
            _require(arm_id in prefix_by_arm,
                     "formal control has no arm-relative prefix")
            prefix = prefix_by_arm[arm_id]
            mode = str(_field(spec, "mode"))
            consumer = operation_by_id[str(_field(
                spec, "consumer_operation_id",
            ))]
            chart = operation_by_id[str(_field(
                spec, "chart_operation_id",
            ))]
            available = tuple(_field(row, "witness") for row in _field(
                prefix, "live_occurrences", (),
            ))
            failure, missing_ids, path = control_path(
                available, mode=mode, consumer=consumer, chart=chart,
            )
            formal_witness = _field(
                _field(prefix, "formal_obligation"), "witness",
            )
            expected_failure = str(_field(spec, "expected_failure"))
            values = {
                "plan25_control_id": str(_field(spec, "control_id")),
                "control_kind": "plan25_arm_baseline",
                "root_id": None, "join_id": None,
                "checkpoint_state_id": None, "arm_id": arm_id,
                "mode": mode, "first_operation_id": path[0],
                "expected_failure": expected_failure,
                "formal_witness_id": formal_witness.term_sha256,
                "source_operation_ids": path,
                "source_first_failure": failure,
                "source_missing_witness_ids": missing_ids,
                "materialized_operation_ids": (),
                "materialized_first_failure": None,
                "materialized_missing_witness_ids": (),
                "source_target_absent": all(
                    row != formal_witness for row in available
                ),
                "replayed": failure == expected_failure,
                "materialized_replayed": False,
            }
            key = ("plan25_arm_baseline", None, None,
                   values["plan25_control_id"])
            expected_formal_rows[key] = {
                **values, "control_id": stable_digest({
                    "schema": "plan26_formal_absence_control_v3", **values,
                }),
            }

        source_checked, _protected_checked, _anchors_checked = \
            _checked_source_state(handoff)
        source_witnesses = tuple(_field(row, "witness") for row in _field(
            source_checked, "occurrences",
        ))
        checkpoint_rows = []
        for join in joins:
            expected = _expected_continuation(handoff, join, contexts[0])
            checkpoint = expected["checkpoint_state"]
            if checkpoint is not None:
                checkpoint_rows.append((_field(join, "join_id"), checkpoint))
        checkpoint_rows.sort(key=lambda item: item[0])
        roots = tuple(_field(
            handoff, "plan25_reclassification_roots", (),
        ))
        target_witness = _field(handoff, "target_witness")
        for join_id, checkpoint in checkpoint_rows:
            checkpoint_witnesses = tuple(
                _field(row, "witness")
                for row in _field(checkpoint, "occurrences")
            )
            for root in roots:
                root_id = str(_field(root, "root_id"))
                mode = str(_field(root, "mode"))
                consumer = operation_by_id[str(_field(
                    root, "consumer_operation_id",
                ))]
                chart = operation_by_id[str(_field(
                    root, "chart_operation_id",
                ))]
                source_failure, source_missing_ids, source_path = control_path(
                    source_witnesses, mode=mode,
                    consumer=consumer, chart=chart,
                )
                materialized_failure, materialized_missing_ids, \
                    materialized_path = control_path(
                        checkpoint_witnesses, mode=mode,
                        consumer=consumer, chart=chart,
                    )
                plan25_control_id = stable_digest({
                    "schema": "plan26_exceptional_context_control_v1",
                    "cut_id": _field(handoff, "cut_id"),
                    "root_id": root_id,
                })
                values = {
                    "plan25_control_id": plan25_control_id,
                    "control_kind": (
                        "exceptional_materialization_reclassification"
                    ),
                    "root_id": root_id,
                    "join_id": join_id,
                    "checkpoint_state_id": str(_field(checkpoint, "state_id")),
                    "arm_id": str(_field(handoff, "cut_id")),
                    "mode": mode,
                    "first_operation_id": source_path[0],
                    "expected_failure": "required_exact_source_absent",
                    "formal_witness_id": target_witness.term_sha256,
                    "source_operation_ids": source_path,
                    "source_first_failure": source_failure,
                    "source_missing_witness_ids": source_missing_ids,
                    "materialized_operation_ids": materialized_path,
                    "materialized_first_failure": materialized_failure,
                    "materialized_missing_witness_ids": materialized_missing_ids,
                    "source_target_absent": all(
                        row != target_witness for row in source_witnesses
                    ),
                    "replayed": (
                        source_failure == "required_exact_source_absent"
                    ),
                    "materialized_replayed": bool(
                        target_witness in checkpoint_witnesses
                        and target_witness.term_sha256
                        not in materialized_missing_ids
                    ),
                }
                key = (values["control_kind"], join_id, root_id,
                       plan25_control_id)
                expected_formal_rows[key] = {
                    **values, "control_id": stable_digest({
                        "schema": "plan26_formal_absence_control_v3", **values,
                    }),
                }
        expected_reclassification_count = len(checkpoint_rows) * len(roots)
        expected_formal_ok = all(
            bool(row["replayed"]) and bool(row["source_target_absent"])
            for key, row in expected_formal_rows.items()
            if key[0] == "plan25_arm_baseline"
        )
        supplied_formal_rows = {
            (_field(row, "control_kind"), _field(row, "join_id"),
             _field(row, "root_id"), _field(row, "plan25_control_id")):
            {
                "plan25_control_id": _field(row, "plan25_control_id"),
                "control_kind": _field(row, "control_kind"),
                "root_id": _field(row, "root_id"),
                "join_id": _field(row, "join_id"),
                "checkpoint_state_id": _field(row, "checkpoint_state_id"),
                "arm_id": _field(row, "arm_id"),
                "mode": _field(row, "mode"),
                "first_operation_id": _field(row, "first_operation_id"),
                "expected_failure": _field(row, "expected_failure"),
                "formal_witness_id": _field(row, "formal_witness_id"),
                "source_operation_ids": tuple(_field(
                    row, "source_operation_ids",
                )),
                "source_first_failure": _field(
                    row, "source_first_failure",
                ),
                "source_missing_witness_ids": tuple(_field(
                    row, "source_missing_witness_ids",
                )),
                "materialized_operation_ids": tuple(_field(
                    row, "materialized_operation_ids",
                )),
                "materialized_first_failure": _field(
                    row, "materialized_first_failure",
                ),
                "materialized_missing_witness_ids": tuple(_field(
                    row, "materialized_missing_witness_ids",
                )),
                "source_target_absent": bool(_field(
                    row, "source_target_absent",
                )),
                "replayed": bool(_field(row, "replayed")),
                "materialized_replayed": bool(_field(
                    row, "materialized_replayed",
                )),
                "control_id": _field(row, "control_id"),
            } for row in formal_controls
        }
        _require(
            len(formal_specs) == 144
            and supplied_formal_rows == expected_formal_rows,
            "formal absence/materialized reclassification controls changed",
        )
    _require(
        bool(_field(controls, "expanded_tensor_equal"))
        == (external_expanded == external_collapsed)
        and bool(_field(controls, "expanded_owner_no_go"))
        == expected_owner_no_go
        and int(_field(controls, "expanded_control_count"))
        == len(expanded_controls)
        and bool(_field(controls, "inverse_is_circular"))
        == all(bool(_field(row, "downstream_only"))
               for row in inverse_controls)
        and int(_field(controls, "inverse_context_control_count"))
        == len(inverse_controls)
        and int(_field(controls, "formal_absence_control_count")) == 144
        and int(_field(controls, "formal_reclassification_count"))
        == expected_reclassification_count
        and bool(_field(controls, "formal_controls_still_absent"))
        == expected_formal_ok,
        "paired expanded/inverse/formal control summary changed",
    )
    control_values = {
        "expanded_control_count": len(expanded_controls),
        "expanded_tensor_equal": external_expanded == external_collapsed,
        "expanded_owner_no_go": expected_owner_no_go,
        "inverse_context_control_count": len(inverse_controls),
        "inverse_is_circular": all(bool(_field(row, "downstream_only"))
                                   for row in inverse_controls),
        "formal_absence_control_count": 144,
        "formal_reclassification_count": expected_reclassification_count,
        "formal_controls_still_absent": expected_formal_ok,
    }
    expected_control_id = stable_digest({
        "schema": "plan26_grounding_controls_v2", **control_values,
        "expanded_row_ids": [_field(row, "control_id")
                             for row in expanded_controls],
        "inverse_row_ids": [_field(row, "control_id")
                            for row in inverse_controls],
        "formal_row_ids": [_field(row, "control_id")
                           for row in formal_controls],
    })
    _require(_field(controls, "control_id") == expected_control_id,
             "paired control atlas identity changed")
    _require(bool(_field(replay, "complete")), "replay reports an open cursor")
    expected_replay_atlas_id = stable_digest({
        "schema": "plan26_grounding_replay_atlas_identity_v1",
        "connector_atlas_id": _field(connectors, "atlas_id"),
        "replay_ids": [_field(row, "replay_id") for row in rows],
        "control_id": expected_control_id,
        "discovery_ids": [_field(row, "discovery_id") for row in tuple(
            _field(replay, "discovery_differences", ()),
        )],
        "complete": True,
    })
    _require(
        _field(replay, "connector_atlas_id") == _field(connectors, "atlas_id")
        and _field(replay, "atlas_id") == expected_replay_atlas_id,
        "grounding replay atlas identity changed",
    )
    report = {
        "kind": "plan26_independent_grounding_replay", "status": "passed",
        "replay_count": len(rows), "route_success_count": successes,
        "source_ready_prefix_ids": sorted(population_ids["S"]),
        "materialized_checkpoint_ids": sorted(population_ids["M"]),
        "k4_commit_prefix_ids": sorted(population_ids["K"]),
        "success_route_ids": sorted(population_ids["Z"]),
        "expanded_controls": len(expanded_controls),
        "inverse_controls": len(inverse_controls),
        "formal_controls": 144,
        "formal_reclassifications": int(_field(
            controls, "formal_reclassification_count",
        )),
    }
    report["report_sha256"] = stable_digest(report)
    return report


def _decision_code(populations: Mapping[str, int], complete: bool) -> str:
    if not complete:
        return "P"
    for name, code in (("Z", "A"), ("K", "B"), ("M", "C"),
                       ("S", "D"), ("E", "E"), ("I", "F")):
        if populations[name]:
            return code
    return "G"


def check_plan26_atlases(
    handoff: object, shell: object, connectors: object, replay: object,
    analysis: object,
) -> dict[str, object]:
    """Check the full Plan-26 campaign without trusting its decision."""

    strict = len(_services(handoff)) == EXPECTED_SERVICE_COUNT
    handoff_report = independent_handoff_report(
        handoff, strict_live_counts=strict,
    )
    shell_report, exact = independent_shell_report(handoff, shell)
    connector_report = independent_connector_report(
        handoff, exact, connectors, strict_live_counts=strict,
    )
    replay_report = independent_replay_report(handoff, connectors, replay)
    populations = {
        "I": int(shell_report["incident_support_count"]),
        "E": int(shell_report["exact_toward_target_count"]),
        "S": len(replay_report["source_ready_prefix_ids"]),
        "M": len(replay_report["materialized_checkpoint_ids"]),
        "K": len(replay_report["k4_commit_prefix_ids"]),
        "Z": len(replay_report["success_route_ids"]),
    }
    complete = bool(
        shell_report["complete"] and _field(connectors, "complete")
        and _field(replay, "complete")
    )
    code = _decision_code(populations, complete)
    producer_decision = _field(analysis, "decision")
    producer_code = _field(producer_decision, "code",
                           _field(producer_decision, "decision"))
    producer_populations = dict(_field(
        analysis, "populations", _field(producer_decision, "populations", ())
    ))
    _require(producer_code == code and producer_populations == populations,
             "producer populations/decision differ from independent ladder")
    analysis_residuals = tuple(_field(analysis, "residuals", ()))
    failed_replays = tuple(
        row for row in _field(replay, "replays", ())
        if not bool(_field(row, "coordinate_success"))
    )
    replay_by_id = {_field(row, "replay_id"): row for row in failed_replays}
    supplied_replay_rows = tuple(
        row for row in analysis_residuals
        if _field(row, "replay_id") is not None
    )
    _require(
        len(supplied_replay_rows) == len(replay_by_id)
        and all(
            _field(row, "replay_id") in replay_by_id
            and row is replay_by_id[_field(row, "replay_id")]
            and isinstance(_field(row, "residual"), Mapping)
            and "exact_causal_dag" in _field(row, "residual")
            and "attempted_frontiers" in _field(row, "residual")
            and "unfinished_suffix" in _field(row, "residual")
            for row in supplied_replay_rows
        ),
        "analysis omitted or substituted a rich occurrence replay residual",
    )
    service_ids = tuple(_field(connectors, "service_ids", ()))
    static = tuple(_field(
        connectors, "static_excluded_service_ids_by_reason", (),
    ))
    static_ids = {identifier for _reason, ids in static for identifier in ids}
    joins = tuple(_field(connectors, "joins", ()))
    demands = {_field(row, "relation_id"): row for row in tuple(
        _field(connectors, "demands", ()))
    }
    universe_id = stable_digest({
        "schema": "plan26_service_universe_v1",
        "service_ids": list(service_ids),
    })
    static_partition_id = stable_digest({
        "schema": "plan26_static_service_partition_v1",
        "rows": [[reason, list(ids)] for reason, ids in static],
    })
    expected_connector_rows: dict[str, dict[str, object]] = {}

    def add_connector_residual(
        relation_id: str, scope: str, reason: str, count: int,
        selector: Sequence[object],
    ) -> None:
        if count <= 0:
            return
        demand = demands[relation_id]
        missing = tuple(row.term_sha256 for row in _field(
            demand, "missing_companions", (),
        ))
        cooutputs = tuple(row.term_sha256 for row in _field(
            demand, "cooutputs", (),
        ))
        values = {
            "relation_id": relation_id, "scope": scope,
            "first_failure": reason, "service_count": count,
            "service_selector": tuple(selector),
            "demand_id": str(_field(demand, "demand_id")),
            "missing_companion_ids": missing,
            "cooutput_ids": cooutputs,
            "cost": (0 if scope == "identity" else 1,
                     len(missing), len(cooutputs), 0, 1),
        }
        residual_id = stable_digest({
            "schema": "plan26_compressed_connector_residual_v1", **values,
        })
        expected_connector_rows[residual_id] = {
            **values, "residual_id": residual_id,
        }

    for coverage in tuple(_field(connectors, "coverage", ())):
        relation_id = _field(coverage, "relation_id")
        identity = _field(coverage, "identity_disposition")
        if identity != "ready":
            add_connector_residual(
                relation_id, "identity", "identity:" + str(identity), 1,
                ("identity",),
            )
        for reason, ids in static:
            add_connector_residual(
                relation_id, "static_service_class", reason, len(ids),
                ("service_universe", universe_id, "static_reason", reason),
            )
        dynamic = tuple(_field(
            coverage, "dynamic_excluded_service_ids_by_reason", (),
        ))
        dynamic_ids = {identifier for _reason, ids in dynamic
                       for identifier in ids}
        for reason, ids in dynamic:
            add_connector_residual(
                relation_id, "dynamic_service_class", reason, len(ids),
                ("explicit_service_ids", tuple(ids)),
            )
        ready = {_field(row, "connector_service_id") for row in joins
                 if _field(row, "relation_id") == relation_id
                 and _field(row, "connector_service_id") is not None}
        default_count = (len(service_ids) - len(static_ids)
                         - len(dynamic_ids) - len(ready))
        if default_count:
            add_connector_residual(
                relation_id, "default_service_class",
                str(_field(coverage, "default_exclusion_reason")),
                default_count,
                (
                    "service_universe", universe_id,
                    "minus_static_partition", static_partition_id,
                    "minus_dynamic_ids", tuple(sorted(dynamic_ids)),
                    "minus_ready_ids", tuple(sorted(ready)),
                ),
            )
    supplied_connector_rows = {
        _field(row, "residual_id"): {
            "relation_id": _field(row, "relation_id"),
            "scope": _field(row, "scope"),
            "first_failure": _field(row, "first_failure"),
            "service_count": int(_field(row, "service_count")),
            "service_selector": tuple(_field(row, "service_selector")),
            "demand_id": _field(row, "demand_id"),
            "missing_companion_ids": tuple(_field(
                row, "missing_companion_ids",
            )),
            "cooutput_ids": tuple(_field(row, "cooutput_ids")),
            "cost": tuple(_field(row, "cost")),
            "residual_id": _field(row, "residual_id"),
        }
        for row in analysis_residuals
        if _field(row, "scope") is not None
    }
    _require(
        supplied_connector_rows == expected_connector_rows
        and len(analysis_residuals)
        == len(expected_connector_rows) + len(failed_replays),
        "analysis changed a compressed connector residual payload",
    )

    def residual_key(row: object) -> tuple[object, ...]:
        residual = _field(row, "residual", {})
        if not isinstance(residual, Mapping):
            residual = {}
        if _field(row, "scope") is not None:
            return (
                "connector", _field(row, "relation_id"),
                _field(row, "scope"), _field(row, "first_failure"),
                _field(row, "demand_id"),
                _freeze_check(_field(row, "missing_companion_ids")),
                _freeze_check(_field(row, "cooutput_ids")),
            )
        owner_state = tuple(sorted(
            (_freeze_check(item[1]), _freeze_check(item[2]))
            for item in tuple(residual.get("owner_state", ()))
            if isinstance(item, (tuple, list)) and len(item) >= 3
        ))
        attempted = []
        for _stage, attempt_rows in tuple(
            residual.get("attempted_frontiers", ())
        ):
            attempted.extend((
                _freeze_check(_field(item, "witness")),
                _freeze_check(_field(item, "owners")),
            ) for item in attempt_rows)
        return (
            "replay", _field(row, "first_failure"),
            _freeze_check(_field(row, "missing_witness_ids")),
            _freeze_check(_field(row, "collision_columns")),
            _freeze_check(residual.get("unfinished_suffix", ())),
            owner_state, _freeze_check(residual.get("resource_state", ())),
            _freeze_check(residual.get("boundary_entries", ())),
            _freeze_check(residual.get("goal_pairs", ())),
            tuple(sorted(attempted, key=repr)),
        )

    def row_id(row: object) -> str:
        return str(_field(row, "replay_id", _field(row, "residual_id")))

    def cominimal(rows_value: Sequence[object]) -> tuple[object, ...]:
        groups: dict[tuple[object, ...], list[object]] = defaultdict(list)
        for row in rows_value:
            groups[residual_key(row)].append(row)
        result = []
        for key_value in sorted(groups, key=repr):
            group = groups[key_value]
            cost_rows = [(row, tuple(int(value) for value in _field(
                row, "cost",
            ))) for row in group]
            for row, cost in cost_rows:
                if not any(
                    all(left <= right for left, right in zip(other, cost))
                    and any(left < right for left, right in zip(other, cost))
                    for _other_row, other in cost_rows if other != cost
                ):
                    result.append(row)
        return tuple(result)

    connector_rows = tuple(sorted(
        (row for row in analysis_residuals if _field(row, "scope") is not None),
        key=lambda row: _field(row, "residual_id"),
    ))
    expected_residuals = (*connector_rows, *failed_replays)
    expected_frontier = cominimal(expected_residuals)
    _require(
        tuple(row_id(row) for row in _field(analysis, "frontier", ()))
        == tuple(row_id(row) for row in expected_frontier),
        "analysis global Pareto frontier differs from independent rebuild",
    )
    layer_inputs = (
        ("source_demand", connector_rows),
        ("materialization", tuple(row for row in failed_replays
                                  if not bool(_field(row, "materialized")))),
        ("k4_readiness", tuple(row for row in failed_replays
                               if bool(_field(row, "materialized"))
                               and not bool(_field(row, "k4_committed")))),
        ("continuation", tuple(row for row in failed_replays
                               if bool(_field(row, "k4_committed")))),
    )
    expected_frontiers = tuple(
        (name, cominimal(rows_value)) for name, rows_value in layer_inputs
    )
    frontiers = tuple(_field(analysis, "frontiers_by_layer", ()))
    _require(
        tuple((name, tuple(row_id(row) for row in rows_value))
              for name, rows_value in frontiers)
        == tuple((name, tuple(row_id(row) for row in rows_value))
                 for name, rows_value in expected_frontiers),
        "analysis stage-specific residual frontiers differ",
    )

    expected_frontier_ids = tuple(sorted({row_id(row)
                                          for row in expected_frontier}))
    expected_recommendation = PLAN27_RECOMMENDATIONS[code]
    decision_values = {
        "schema": "plan26_plan27_decision_v1", "code": code,
        "populations": [[name, populations[name]]
                        for name in ("I", "E", "S", "M", "K", "Z")],
        "recommendation": expected_recommendation,
        "complete": complete, "frontier_ids": list(expected_frontier_ids),
    }
    _require(
        bool(_field(analysis, "complete")) == complete
        and bool(_field(producer_decision, "complete")) == complete
        and _field(producer_decision, "recommendation")
        == expected_recommendation
        and tuple(_field(producer_decision, "frontier_ids"))
        == expected_frontier_ids
        and _field(producer_decision, "decision_id")
        == stable_digest(decision_values),
        "Plan-27 decision fields differ from independent ladder/frontier",
    )
    analysis_payload = {
        "schema": "plan26_analysis_atlas_v1",
        "populations": [[name, populations[name]]
                        for name in ("I", "E", "S", "M", "K", "Z")],
        "complete": complete,
        "frontier": [_freeze_check(row) for row in expected_frontier],
        "frontiers_by_layer": [[
            name, [_freeze_check(row) for row in rows_value]
        ] for name, rows_value in expected_frontiers],
        "decision": _field(producer_decision, "to_data")(),
    }
    _require(_field(analysis, "analysis_id") == stable_digest(analysis_payload),
             "analysis atlas content identity differs")
    report = {
        "kind": "plan26_independent_campaign_check", "passed": True,
        "complete": complete, "handoff": handoff_report,
        "shell": shell_report, "connectors": connector_report,
        "replay": replay_report, "populations": populations,
        "decision": code,
    }
    report["report_sha256"] = stable_digest(report)
    return report


def check_plan26_prefix(
    handoff: object, shell: object, connectors: object, *,
    strict_live_counts: bool = True,
) -> dict[str, object]:
    handoff_report = independent_handoff_report(
        handoff, strict_live_counts=strict_live_counts,
    )
    shell_report, exact = independent_shell_report(handoff, shell)
    connector_report = independent_connector_report(
        handoff, exact, connectors, strict_live_counts=strict_live_counts,
    )
    report = {
        "kind": "plan26_independent_prefix_check", "status": "passed",
        "handoff": handoff_report, "shell": shell_report,
        "connectors": connector_report,
    }
    report["report_sha256"] = stable_digest(report)
    return report


__all__ = [
    "Plan26ApolyCheckError", "check_plan26_atlases", "check_plan26_prefix",
    "independent_connector_report", "independent_handoff_report",
    "independent_replay_report", "independent_shell_report",
]
