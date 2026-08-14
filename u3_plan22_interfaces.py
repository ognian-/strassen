#!/usr/bin/env python3
"""Exact finite interface cuts inherited by Plan 22.

This module performs no coordinate search.  It rebuilds the completed
Plan-21 chart once, extracts its one- and two-hole slices, and scans the
complete 30,980-row zero registry for four pinned full-factor roles.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from functools import lru_cache
from typing import Mapping, Sequence

from plan17_records import TermWitness
from plan22_fixture_data import EXPECTED_ROLE_TERM_SHA256
from plan22_records import (
    ChartInterfaceItem, InterfaceIncidenceRow, LeafResourceBinding,
    Plan22InterfaceAtlas, RoleWitness, SourceOwnerBinding, ZeroStepBinding,
    create_chart_interface_item, full_witness_class_id,
)
from u3_branch import stable_digest


class Plan22InterfaceError(ValueError):
    """A live Plan-21 input no longer realizes the declared finite cut."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan22InterfaceError(message)


def _canonical_witnesses(
    values: Sequence[TermWitness],
) -> tuple[TermWitness, ...]:
    return tuple(sorted(values, key=lambda row: (
        row.term_key, full_witness_class_id(row), row.term_sha256,
    )))


def _role_witnesses(signed_k4: object) -> tuple[RoleWitness, ...]:
    sectors = tuple(getattr(signed_k4, "flat_sectors"))
    alternate = tuple(row for row in sectors
                      if getattr(row, "pinned_label") == "alternate")
    _require(len(alternate) == 1,
             "signed K4 lost its unique alternate pinned sector")
    signs = dict(getattr(alternate[0], "edge_signs"))
    edges = {getattr(row, "role"): row
             for row in getattr(signed_k4, "edges")}
    output = []
    for role in ("A", "m", "T", "X", "R1", "R2"):
        sign = signs[role]
        witnesses = tuple(
            witness for edge_sign, witness
            in getattr(edges[role], "signed_witnesses")
            if edge_sign == sign
        )
        _require(len(witnesses) == 1,
                 f"alternate K4 role {role} has no unique witness")
        name = f"{role}_{'plus' if sign == 1 else 'minus'}"
        row = RoleWitness.create(name, role, sign, witnesses[0])
        _require(
            row.witness.term_sha256 == EXPECTED_ROLE_TERM_SHA256[name],
            f"alternate K4 role {name} changed literal tensor",
        )
        output.append(row)
    return tuple(sorted(output, key=lambda row: row.name))


def _chart_item(
    item: object, attempt: object, *, leaf_by_id: Mapping[str, object],
    descriptor_by_id: Mapping[str, object], role_classes: Mapping[str, str],
) -> ChartInterfaceItem:
    normal = getattr(item, "normal_form")
    orientations = dict(getattr(normal, "leaf_orientations"))
    leaf_ids = tuple(getattr(item, "open_leaf_ids"))
    _require(set(leaf_ids) == set(orientations),
             "chart item leaf IDs and orientations disagree")
    leaves = tuple(sorted((
        LeafResourceBinding.create(leaf_by_id[row], orientations[row])
        for row in leaf_ids
    ), key=lambda row: row.presentation_id))
    descriptors = tuple(
        ZeroStepBinding.create(descriptor_by_id[row])
        for row in getattr(item, "zero_step_descriptors")
    )
    missing = tuple(getattr(attempt, "missing_required_operands"))
    missing_classes = Counter(full_witness_class_id(row) for row in missing)
    if len(missing) == 1:
        _require(
            missing_classes == Counter((role_classes["X_plus"],)),
            "one-hole chart slice contains a non-X full witness",
        )
        classification = "one_hole_X_plus"
    elif missing_classes == Counter((
        role_classes["X_plus"], role_classes["R1_minus"],
    )):
        classification = "joint_X_plus_R1_minus"
    elif missing_classes == Counter((
        role_classes["T_minus"], role_classes["R2_plus"],
    )):
        classification = "bypass_T_minus_R2_plus"
    else:
        classification = "other_two_hole"
    return create_chart_interface_item(
        item_id=getattr(item, "item_id"),
        context_result_id=getattr(attempt, "context_result_id"),
        reason=getattr(attempt, "reason"), normal_form=normal,
        missing_operands=missing, leaf_resources=leaves,
        zero_steps=descriptors, depth=getattr(item, "depth"),
        junction_witness_count=getattr(item, "junction_witness_count"),
        derivation_ids=tuple(getattr(item, "derivation_ids")),
        alias_operation_ids=tuple(getattr(attempt, "alias_operation_ids")),
        classification=classification,
    )


def _exact_and_closure(
    operations: Sequence[object], source_terms: Sequence[TermWitness],
) -> frozenset[str]:
    """Full-factor AND closure, deliberately distinct from TermKey closure."""

    reached = {full_witness_class_id(row) for row in source_terms}
    while True:
        added: set[str] = set()
        for operation in operations:
            required = {
                full_witness_class_id(row)
                for row in getattr(operation, "required_terms")
            }
            if required <= reached:
                added.update(
                    full_witness_class_id(row)
                    for row in getattr(operation, "produced_terms")
                    if full_witness_class_id(row) not in reached
                )
        if not added:
            return frozenset(reached)
        reached.update(added)


def _side_signature(values: Sequence[TermWitness]) -> tuple[str, ...]:
    return tuple(sorted(full_witness_class_id(row) for row in values))


def _incidences(
    *, operations: Sequence[object], source_state: object,
    exact_fixed: frozenset[str], termkey_fixed: frozenset[object],
    roles: Mapping[str, RoleWitness], signed_k4: object,
) -> tuple[InterfaceIncidenceRow, ...]:
    source_by_class: dict[str, SourceOwnerBinding] = {}
    for tagged in getattr(source_state, "terms"):
        binding = SourceOwnerBinding(
            tagged.witness, tuple(tagged.owners), str(tagged.origin),
        )
        key = full_witness_class_id(tagged.witness)
        _require(key not in source_by_class,
                 "named source repeats one full witness class")
        source_by_class[key] = binding

    inverse_index: dict[
        tuple[tuple[str, ...], tuple[str, ...]], list[str]
    ] = defaultdict(list)
    for operation in operations:
        key = (
            _side_signature(getattr(operation, "required_terms")),
            _side_signature(getattr(operation, "produced_terms")),
        )
        inverse_index[key].append(getattr(operation, "operation_id"))

    k4_operation_ids = {
        operation_id
        for face in getattr(signed_k4, "faces")
        for family in getattr(face, "families")
        for operation_id in (
            tuple(getattr(family, "forward_operation_ids"))
            + tuple(getattr(family, "reverse_operation_ids"))
        )
    }
    role_targets = (
        ("R1_minus", "consumer"),
        ("R2_plus", "producer"),
        ("A_plus", "producer"),
        ("T_minus", "producer"),
    )
    r1_class = roles["R1_minus"].witness_class_id
    rows = []
    for operation in operations:
        required = tuple(getattr(operation, "required_terms"))
        produced = tuple(getattr(operation, "produced_terms"))
        required_classes = tuple(full_witness_class_id(row)
                                 for row in required)
        produced_classes = tuple(full_witness_class_id(row)
                                 for row in produced)
        reversed_key = (
            _side_signature(produced), _side_signature(required),
        )
        inverse_ids = tuple(sorted(
            value for value in inverse_index.get(reversed_key, ())
            if value != getattr(operation, "operation_id")
        ))
        present = tuple(sorted((
            source_by_class[value]
            for value in required_classes if value in source_by_class
        ), key=lambda row: (
            row.witness.term_key, full_witness_class_id(row.witness),
        )))
        missing = _canonical_witnesses(tuple(
            row for row, value in zip(required, required_classes, strict=True)
            if value not in source_by_class
        ))
        missing_fixed = _canonical_witnesses(tuple(
            row for row in missing
            if full_witness_class_id(row) not in exact_fixed
        ))
        termkey_only = _canonical_witnesses(tuple(
            row for row in missing_fixed if row.term_key in termkey_fixed
        ))
        for target_role, direction in role_targets:
            target = roles[target_role]
            active_classes = (required_classes if direction == "consumer"
                              else produced_classes)
            if target.witness_class_id not in active_classes:
                continue
            rows.append(InterfaceIncidenceRow.create(
                target_role=target_role, direction=direction,
                target_witness=target.witness,
                operation_id=getattr(operation, "operation_id"),
                tier=getattr(operation, "tier"), required_terms=required,
                produced_terms=produced,
                provenance_ids=tuple(getattr(operation, "provenance_ids")),
                source_present=present, missing_from_source=missing,
                missing_outside_exact_fixed=missing_fixed,
                termkey_fixed_but_full_witness_missing=termkey_only,
                inverse_operation_ids=inverse_ids,
                coemits_r1_minus=r1_class in produced_classes,
                coemits_column_61843=any(row.column == 61_843
                                         for row in produced),
                signed_k4_face_operation=(
                    getattr(operation, "operation_id") in k4_operation_ids
                ),
                registry_object=operation,
            ))
    return tuple(sorted(rows, key=lambda row: (
        row.target_role, row.operation_id,
    )))


def _compile(
    chart_result: object, zero_closures: object, bindings: object,
    steering: object,
) -> Plan22InterfaceAtlas:
    _require(getattr(chart_result, "complete", False),
             "Plan 22 needs the completed Plan-21 chart")
    getattr(steering, "validate_chart")(chart_result)
    signed_k4 = getattr(steering, "signed_k4_context")
    role_rows = _role_witnesses(signed_k4)
    roles = {row.name: row for row in role_rows}
    role_classes = {name: row.witness_class_id
                    for name, row in roles.items()}

    items = {row.item_id: row for row in getattr(chart_result, "abstract_items")}
    leaf_by_id = {row.presentation_id: row
                  for row in getattr(chart_result, "leaf_contexts")}
    descriptor_by_id = {row.descriptor_id: row
                        for row in getattr(chart_result,
                                           "zero_step_descriptors")}
    two_hole = []
    one_hole = []
    for attempt in getattr(chart_result, "coordinate_attempts"):
        if getattr(attempt, "reason") == "known_external_equality_alias":
            continue
        count = len(getattr(attempt, "missing_required_operands"))
        if count not in {1, 2}:
            continue
        row = _chart_item(
            items[getattr(attempt, "abstract_item_id")], attempt,
            leaf_by_id=leaf_by_id, descriptor_by_id=descriptor_by_id,
            role_classes=role_classes,
        )
        (one_hole if count == 1 else two_hole).append(row)
    two_hole_rows = tuple(sorted(two_hole, key=lambda row: row.item_id))
    one_hole_rows = tuple(sorted(one_hole, key=lambda row: row.item_id))

    operations = tuple(getattr(getattr(zero_closures, "z2"), "operations"))
    source_terms = tuple(getattr(bindings, "source_terms"))
    exact_fixed = _exact_and_closure(operations, source_terms)
    termkey_fixed = frozenset(getattr(getattr(zero_closures, "z2"),
                                      "fixed_terms"))
    incidence_rows = _incidences(
        operations=operations, source_state=getattr(bindings, "source_state"),
        exact_fixed=exact_fixed, termkey_fixed=termkey_fixed,
        roles=roles, signed_k4=signed_k4,
    )
    payload = {
        "schema": "plan22_interface_atlas_v1",
        "source_future_id": getattr(getattr(bindings, "source_state"),
                                    "future_id"),
        "zero_operation_count": len(operations),
        "nonalias_chart_count": getattr(chart_result,
                                         "nonalias_abstract_count"),
        "source_full_witness_count": len(source_terms),
        "termkey_fixed_count": len(termkey_fixed),
        "exact_full_witness_fixed_count": len(exact_fixed),
        "role_witnesses": [row.to_data() for row in role_rows],
        "two_hole_items": [row.to_data() for row in two_hole_rows],
        "one_hole_x_items": [row.to_data() for row in one_hole_rows],
        "incidences": [row.to_data() for row in incidence_rows],
        "signed_k4_context_id": getattr(signed_k4, "context_id"),
    }
    return Plan22InterfaceAtlas(
        payload["source_future_id"], len(operations),
        getattr(chart_result, "nonalias_abstract_count"), len(source_terms),
        len(termkey_fixed), len(exact_fixed), role_rows, two_hole_rows,
        one_hole_rows, incidence_rows, signed_k4, stable_digest(payload),
    )


@lru_cache(maxsize=1)
def _compile_default() -> Plan22InterfaceAtlas:
    from u3_plan21_boundary import compile_boundary_atlas
    from u3_plan21_context import compile_protected_owner_ledger
    from u3_plan21_grammar import (
        compile_named_bindings, compile_next_context_steering,
        compile_zero_closures,
    )
    from u3_plan21_search import run_constructor_chart

    bindings = compile_named_bindings()
    zero_closures = compile_zero_closures()
    chart = run_constructor_chart(
        compile_boundary_atlas(), zero_closures, bindings,
        compile_protected_owner_ledger(),
    )
    steering = compile_next_context_steering(chart)
    return _compile(chart, zero_closures, bindings, steering)


def compile_interface_atlas(
    chart_result: object | None = None, zero_closures: object | None = None,
    bindings: object | None = None, steering: object | None = None,
) -> Plan22InterfaceAtlas:
    """Compile the complete declared interface slice from live Plan-21 rows."""

    if all(row is None for row in (
        chart_result, zero_closures, bindings, steering,
    )):
        return _compile_default()
    from u3_plan21_grammar import (
        compile_named_bindings, compile_next_context_steering,
        compile_zero_closures,
    )
    supplied_bindings = (compile_named_bindings()
                         if bindings is None else bindings)
    supplied_zero = (compile_zero_closures()
                     if zero_closures is None else zero_closures)
    if chart_result is None:
        from u3_plan21_boundary import compile_boundary_atlas
        from u3_plan21_context import compile_protected_owner_ledger
        from u3_plan21_search import run_constructor_chart
        chart_result = run_constructor_chart(
            compile_boundary_atlas(), supplied_zero, supplied_bindings,
            compile_protected_owner_ledger(),
        )
    supplied_steering = (
        compile_next_context_steering(chart_result)
        if steering is None else steering
    )
    return _compile(
        chart_result, supplied_zero, supplied_bindings, supplied_steering,
    )


def interface_atlas_report(*, include_rows: bool = False) -> dict[str, object]:
    return compile_interface_atlas().to_data(include_rows=include_rows)


__all__ = [
    "Plan22InterfaceError", "compile_interface_atlas",
    "interface_atlas_report",
]
