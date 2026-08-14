#!/usr/bin/env python3
"""Independent exact-arithmetic checks for Plan 22.

The checker deliberately reconstructs the chart slice, registry incidences,
and diagonal factor actions from the inherited literal objects.  It does not
accept report hashes in place of those finite replays.
"""

from __future__ import annotations

from collections import Counter
from itertools import product
from typing import Iterable, Mapping, Sequence

from plan17_records import TermWitness, term_sum
from plan22_records import full_witness_class_id, full_witness_class_payload
from u3_branch import stable_digest


class Plan22ApolyCheckError(ValueError):
    """An independently reconstructed Plan-22 claim disagreed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan22ApolyCheckError(message)


def _factor_maps(
    p: Sequence[int], q: Sequence[int], r: Sequence[int],
) -> tuple[tuple[int, ...], tuple[int, ...], tuple[int, ...]]:
    """Independent literal form of the diagonal sandwich action."""

    _require(
        all(len(row) == 3 and set(row) <= {-1, 1} for row in (p, q, r)),
        "diagonal action has a non-sign entry",
    )
    return (
        tuple(p[i] * q[j] for i in range(3) for j in range(3)),
        tuple(q[i] * r[j] for i in range(3) for j in range(3)),
        tuple(p[i] * r[j] for i in range(3) for j in range(3)),
    )


def _acted_factors(
    factors: Sequence[Sequence[int]], maps: Sequence[Sequence[int]],
) -> tuple[tuple[int, ...], tuple[int, ...], tuple[int, ...]]:
    _require(len(factors) == len(maps) == 3,
             "rank-one action requires three factors")
    rows = tuple(
        tuple(int(value) * int(sign)
              for value, sign in zip(factor, signs, strict=True))
        for factor, signs in zip(factors, maps, strict=True)
    )
    _require(all(len(row) == 9 for row in rows),
             "rank-one factor has the wrong coordinate count")
    return rows  # type: ignore[return-value]


def _acted_witness_matches(
    source: TermWitness, image: TermWitness,
    maps: Sequence[Sequence[int]],
) -> bool:
    """Compare the acted tensor and canonical factor gauge independently."""

    from u3_plan14_atoms import ExactPresentationTerm

    raw = _acted_factors(source.factors, maps)
    exact = ExactPresentationTerm.from_factors(1, source.column, raw)
    payload = full_witness_class_payload(image)
    return (
        tuple(tuple(row) for row in raw) == image.factors
        and exact.signed_entries == image.entries
        and payload["tensor_sign"] == exact.presentation_sign
        and tuple(tuple(row) for row in payload["canonical_factors"])
        == exact.factors
    )


def _mm_target_preserved(maps: Sequence[Sequence[int]]) -> bool:
    """Check all 27 nonzero M3 target coordinates, not sampled cells."""

    a, b, c = maps
    return all(
        a[3 * i + j] * b[3 * j + k] * c[3 * i + k] == 1
        for i in range(3) for j in range(3) for k in range(3)
    )


def _independent_closed_m3_state(state: object | None) -> bool:
    """Check literal closure and all 729 M3 coefficients without Brent APIs."""

    if state is None:
        return False
    view = getattr(state, "view", None)
    profile = getattr(view, "profile", None)
    terms = tuple(getattr(view, "terms", ()))
    if (view is None or profile is None or not terms
            or tuple(getattr(view, "boundary_entries", ()))
            or tuple(getattr(profile, "v_cells", ()))
            or tuple(getattr(profile, "u_c_cells", ()))
            or tuple(getattr(profile, "u0_cells", ()))
            or tuple(getattr(profile, "u1_cells", ()))
            or len(tuple(getattr(
                profile, "incidence_multiplicities", (),
            ))) != 729
            or len(tuple(getattr(
                profile, "flexible_multiplicities", (),
            ))) != 729
            or len(tuple(getattr(
                profile, "nonlinear_residuals", (),
            ))) != 729
            or any(value != 0 for value in getattr(
                profile, "nonlinear_residuals", (),
            ))):
        return False
    witnesses = tuple(row.witness for row in terms)
    if any(any(not any(factor) for factor in witness.factors)
           for witness in witnesses):
        return False
    target = tuple(sorted(
        (81 * (3 * i + j) + 9 * (3 * j + k) + (3 * i + k), 1)
        for i in range(3) for j in range(3) for k in range(3)
    ))
    return term_sum(witnesses) == target


def _role_classes(atlas: object) -> dict[str, str]:
    return {
        row.name: full_witness_class_id(row.witness)
        for row in getattr(atlas, "role_witnesses")
    }


def independent_interface_report(atlas: object) -> dict[str, object]:
    """Rebuild the complete 27-row join and four literal incidence cuts."""

    from u3_plan21_boundary import compile_boundary_atlas
    from u3_plan21_context import compile_protected_owner_ledger
    from u3_plan21_grammar import (
        compile_named_bindings, compile_next_context_steering,
        compile_zero_closures,
    )
    from u3_plan21_search import run_constructor_chart

    bindings = compile_named_bindings()
    closures = compile_zero_closures()
    chart = run_constructor_chart(
        compile_boundary_atlas(), closures, bindings,
        compile_protected_owner_ledger(),
    )
    steering = compile_next_context_steering(chart)
    signed_k4 = steering.signed_k4_context
    alternate = tuple(row for row in signed_k4.flat_sectors
                      if row.pinned_label == "alternate")
    _require(len(alternate) == 1,
             "independent K4 replay lost its alternate sector")
    alternate_signs = dict(alternate[0].edge_signs)
    edges = {row.role: row for row in signed_k4.edges}
    expected_roles: dict[str, TermWitness] = {}
    for role in ("A", "m", "T", "X", "R1", "R2"):
        sign = alternate_signs[role]
        matches = tuple(
            witness for witness_sign, witness
            in edges[role].signed_witnesses if witness_sign == sign
        )
        _require(len(matches) == 1,
                 "independent K4 role has no unique signed witness")
        expected_roles[f"{role}_{'plus' if sign == 1 else 'minus'}"] = (
            matches[0]
        )
    actual_roles = {row.name: row for row in atlas.role_witnesses}
    _require(
        set(actual_roles) == set(expected_roles)
        and all(
            actual_roles[name].witness == witness
            and actual_roles[name].witness_class_id
            == full_witness_class_id(witness)
            for name, witness in expected_roles.items()
        ),
        "interface roles differ from the live alternate signed K4 sector",
    )
    roles = {name: full_witness_class_id(witness)
             for name, witness in expected_roles.items()}
    attempts = tuple(
        row for row in chart.coordinate_attempts
        if row.reason != "known_external_equality_alias"
    )
    two = tuple(row for row in attempts
                if len(row.missing_required_operands) == 2)
    one = tuple(row for row in attempts
                if len(row.missing_required_operands) == 1)
    pair_classes = tuple(
        tuple(sorted(full_witness_class_id(value)
                     for value in row.missing_required_operands))
        for row in two
    )
    wanted_joint = tuple(sorted((roles["X_plus"], roles["R1_minus"])))
    wanted_bypass = tuple(sorted((roles["T_minus"], roles["R2_plus"])))
    pair_histogram = tuple(sorted(Counter(
        tuple(sorted(value.column
                     for value in row.missing_required_operands))
        for row in two
    ).items()))
    _require(
        chart.complete and chart.nonalias_abstract_count == 681
        and len(two) == 27 and len(one) == 4
        and sum(row == wanted_joint for row in pair_classes) == 0
        and sum(row == wanted_bypass for row in pair_classes) == 1
        and all(
            len(row.missing_required_operands) == 1
            and full_witness_class_id(row.missing_required_operands[0])
            == roles["X_plus"] for row in one
        ),
        "independent chart-interface classification changed",
    )

    item_by_id = {row.item_id: row for row in chart.abstract_items}
    attempt_by_id = {row.abstract_item_id: row
                     for row in chart.coordinate_attempts}
    expected_two_ids = {row.abstract_item_id for row in two}
    expected_one_ids = {row.abstract_item_id for row in one}
    actual_two = {row.item_id: row for row in atlas.two_hole_items}
    actual_one = {row.item_id: row for row in atlas.one_hole_x_items}
    _require(
        set(actual_two) == expected_two_ids
        and set(actual_one) == expected_one_ids,
        "interface chart rows do not equal the complete live 27+4 slice",
    )
    leaf_by_id = {row.presentation_id: row for row in chart.leaf_contexts}
    descriptor_by_id = {row.descriptor_id: row
                        for row in chart.zero_step_descriptors}
    for actual in tuple(actual_two.values()) + tuple(actual_one.values()):
        item = item_by_id[actual.item_id]
        attempt = attempt_by_id[actual.item_id]
        normal = item.normal_form
        orientations = dict(normal.leaf_orientations)
        expected_leaf_rows = tuple(sorted((
            (
                leaf_id, orientations[leaf_id], leaf_by_id[leaf_id].goal_pair,
                leaf_by_id[leaf_id].active_columns,
                leaf_by_id[leaf_id].resource_ids,
                leaf_by_id[leaf_id].context_id,
            ) for leaf_id in item.open_leaf_ids
        )))
        actual_leaf_rows = tuple((
            row.presentation_id, row.orientation, row.goal_pair,
            row.active_columns, row.resource_ids, row.context_id,
        ) for row in actual.leaf_resources)
        expected_zero_rows = tuple((
            descriptor_by_id[row].descriptor_id,
            descriptor_by_id[row].operation_id,
            descriptor_by_id[row].tier,
            descriptor_by_id[row].orientation,
            descriptor_by_id[row].side,
        ) for row in item.zero_step_descriptors)
        actual_zero_rows = tuple((
            row.descriptor_id, row.operation_id, row.tier,
            row.orientation, row.side,
        ) for row in actual.zero_steps)
        missing_classes = tuple(sorted(
            full_witness_class_id(row)
            for row in attempt.missing_required_operands
        ))
        if len(missing_classes) == 1:
            expected_classification = "one_hole_X_plus"
        elif missing_classes == wanted_joint:
            expected_classification = "joint_X_plus_R1_minus"
        elif missing_classes == wanted_bypass:
            expected_classification = "bypass_T_minus_R2_plus"
        else:
            expected_classification = "other_two_hole"
        _require(
            actual.context_result_id == attempt.context_result_id
            and actual.reason == attempt.reason
            and actual.normal_form == normal
            and actual.missing_operands
            == attempt.missing_required_operands
            and actual_leaf_rows == expected_leaf_rows
            and actual_zero_rows == expected_zero_rows
            and actual.depth == item.depth
            and actual.junction_witness_count
            == item.junction_witness_count
            and actual.derivation_ids == item.derivation_ids
            and actual.alias_operation_ids == attempt.alias_operation_ids
            and actual.classification == expected_classification,
            "factor-bearing chart interface payload differs from live chart",
        )

    operations = tuple(closures.z2.operations)
    role_witnesses = {
        name: atlas.witness_for(name) for name in (
            "R1_minus", "R2_plus", "A_plus", "T_minus",
        )
    }
    source_by_class = {}
    for tagged in bindings.source_state.terms:
        class_id = full_witness_class_id(tagged.witness)
        _require(class_id not in source_by_class,
                 "source repeats a full witness class")
        source_by_class[class_id] = tagged
    exact_fixed = set(source_by_class)
    while True:
        additions = set()
        for operation in operations:
            required = {full_witness_class_id(row)
                        for row in operation.required_terms}
            if required <= exact_fixed:
                additions.update(full_witness_class_id(row)
                                 for row in operation.produced_terms)
        additions -= exact_fixed
        if not additions:
            break
        exact_fixed.update(additions)
    termkey_fixed = set(closures.z2.fixed_terms)
    inverse_index: dict[tuple[tuple[str, ...], tuple[str, ...]], list[str]] = {}
    for operation in operations:
        signature = (
            tuple(sorted(full_witness_class_id(row)
                         for row in operation.required_terms)),
            tuple(sorted(full_witness_class_id(row)
                         for row in operation.produced_terms)),
        )
        inverse_index.setdefault(signature, []).append(operation.operation_id)
    k4_operation_ids = {
        operation_id
        for face in signed_k4.faces for family in face.families
        for operation_id in (
            tuple(family.forward_operation_ids)
            + tuple(family.reverse_operation_ids)
        )
    }
    expected_rows: dict[tuple[str, str], dict[str, object]] = {}
    for operation in operations:
        _require(term_sum(operation.required_terms)
                 == term_sum(operation.produced_terms),
                 "zero registry contains a nonzero literal relation")
        required = {full_witness_class_id(row)
                    for row in operation.required_terms}
        produced = {full_witness_class_id(row)
                    for row in operation.produced_terms}
        reversed_signature = (
            tuple(sorted(produced)), tuple(sorted(required)),
        )
        inverse_ids = tuple(sorted(
            operation_id
            for operation_id in inverse_index.get(reversed_signature, ())
            if operation_id != operation.operation_id
        ))
        for name, witness in role_witnesses.items():
            target = full_witness_class_id(witness)
            if ((name == "R1_minus" and target in required)
                    or (name != "R1_minus" and target in produced)):
                missing = tuple(sorted((
                    row for row in operation.required_terms
                    if full_witness_class_id(row) not in source_by_class
                ), key=lambda row: (
                    row.term_key, full_witness_class_id(row),
                    row.term_sha256,
                )))
                missing_fixed = tuple(row for row in missing
                                      if full_witness_class_id(row)
                                      not in exact_fixed)
                expected_rows[(name, operation.operation_id)] = {
                    "operation": operation,
                    "present": tuple(sorted((
                        source_by_class[full_witness_class_id(row)]
                        for row in operation.required_terms
                        if full_witness_class_id(row) in source_by_class
                    ), key=lambda row: (
                        row.term_key, full_witness_class_id(row.witness),
                    ))),
                    "missing": missing,
                    "missing_fixed": missing_fixed,
                    "termkey_only": tuple(row for row in missing_fixed
                                          if row.term_key in termkey_fixed),
                    "inverse_ids": inverse_ids,
                }
    actual_rows = {(row.target_role, row.operation_id): row
                   for row in atlas.incidences}
    _require(set(actual_rows) == set(expected_rows),
             "independent full-registry incidence cut changed")
    r1_class = roles["R1_minus"]
    for key, expected in expected_rows.items():
        actual = actual_rows[key]
        operation = expected["operation"]
        present_payload = tuple((row.witness, row.owners, row.origin)
                                for row in actual.source_present)
        expected_present_payload = tuple(
            (row.witness, tuple(row.owners), str(row.origin))
            for row in expected["present"]
        )
        _require(
            actual.registry_object == operation
            and actual.tier == operation.tier
            and actual.required_terms == operation.required_terms
            and actual.produced_terms == operation.produced_terms
            and actual.provenance_ids == operation.provenance_ids
            and present_payload == expected_present_payload
            and actual.missing_from_source == expected["missing"]
            and actual.missing_outside_exact_fixed
            == expected["missing_fixed"]
            and actual.termkey_fixed_but_full_witness_missing
            == expected["termkey_only"]
            and actual.inverse_operation_ids == expected["inverse_ids"]
            and actual.coemits_r1_minus is (
                r1_class in {
                    full_witness_class_id(row)
                    for row in operation.produced_terms
                }
            )
            and actual.coemits_column_61843 is any(
                row.column == 61_843 for row in operation.produced_terms
            )
            and actual.signed_k4_face_operation is (
                operation.operation_id in k4_operation_ids
            ),
            "interface incidence payload differs from live registry row",
        )
    clean = tuple(row for row in atlas.r2_suppliers
                  if not any(value.column == 61_843
                             for value in row.produced_terms))
    noncoemitting = tuple(row for row in atlas.r2_suppliers
                         if r1_class not in {
                             full_witness_class_id(value)
                             for value in row.produced_terms
                         })
    _require(
        clean == tuple(atlas.clean_r2_suppliers)
        and noncoemitting == tuple(atlas.noncoemitting_r2_suppliers),
        "R2 no-R1 and no-column-61843 filters changed",
    )

    report: dict[str, object] = {
        "kind": "plan22_independent_interface",
        "status": "passed",
        "source_future_id": bindings.source_state.future_id,
        "nonalias_chart_count": chart.nonalias_abstract_count,
        "two_hole_count": len(two),
        "one_hole_X_count": len(one),
        "joint_X_R1_count": sum(row == wanted_joint for row in pair_classes),
        "bypass_T_R2_count": sum(row == wanted_bypass
                                  for row in pair_classes),
        "pair_column_histogram": [
            [list(columns), count] for columns, count in pair_histogram
        ],
        "zero_operation_count": len(operations),
        "R1_consumer_count": sum(key[0] == "R1_minus"
                                 for key in expected_rows),
        "R2_supplier_count": sum(key[0] == "R2_plus"
                                 for key in expected_rows),
        "clean_R2_supplier_count": len(clean),
        "clean_R2_exact_fixed_reachable_count": sum(
            row.exact_fixed_reachable for row in clean
        ),
        "noncoemitting_R2_supplier_count": len(noncoemitting),
        "A_plus_producer_count": sum(key[0] == "A_plus"
                                     for key in expected_rows),
        "T_minus_producer_count": sum(key[0] == "T_minus"
                                      for key in expected_rows),
        "termkey_only_match_used": False,
    }
    report["control_sha256"] = stable_digest(report)
    return report


def independent_action_report(census: object) -> dict[str, object]:
    """Rebuild all 512 actions from raw signs and compare every stored fact."""

    from exact_linalg import Z
    from plan14_records import flatten_tensor_entries
    from tensor_scheme import MatrixFormat, RankOneTerm
    from u3_anchor import fixed_anchor
    from u3_plan18_cover import defect_profile, witness_from_rank_one
    from u3_plan21_grammar import (
        compile_named_bindings, compile_next_context_steering,
    )

    rows = tuple(getattr(census, "rows"))
    expected_signs = tuple(product((-1, 1), repeat=9))
    _require(len(rows) == len(expected_signs) == 512,
             "diagonal action population is incomplete")
    bindings = compile_named_bindings()
    k4 = compile_next_context_steering().signed_k4_context

    tagged = tuple(bindings.source_state.terms)
    tagged_by_key = {row.term_key: row for row in tagged}
    owner_by_key = dict(bindings.source_owners)
    _require(
        len(tagged) == len(tagged_by_key) == len(bindings.source_terms) == 25
        and set(tagged_by_key) == {row.term_key for row in bindings.source_terms}
        and set(owner_by_key) == set(tagged_by_key),
        "live named source is not a 25-occurrence owner authority",
    )
    source_rows = tuple(tagged_by_key[row.term_key]
                        for row in bindings.source_terms)
    _require(all(
        source.witness == witness
        and tuple(source.owners) == tuple(owner_by_key[witness.term_key])
        and type(source.origin) is str and bool(source.origin)
        for source, witness in zip(source_rows, bindings.source_terms,
                                   strict=True)
    ), "live source witness, owner, or origin binding changed")
    source_witnesses = tuple(row.witness for row in source_rows)
    source_boundary = tuple(bindings.source_state.boundary_entries)
    source_profile = defect_profile(
        source_witnesses, boundary_entries=source_boundary,
    )
    source_sum = term_sum(source_witnesses)

    k4_sources = tuple(
        witness for edge in k4.edges for _, witness in edge.signed_witnesses
    )
    k4_registry = {full_witness_class_id(row): row for row in k4_sources}
    _require(len(k4_sources) == len(k4_registry) == 12,
             "signed K4 witness registry is not class-distinct")

    def flat_witnesses(label: str) -> tuple[TermWitness, ...]:
        sectors = tuple(row for row in k4.flat_sectors
                        if row.pinned_label == label)
        _require(len(sectors) == 1,
                 "signed K4 lost a unique pinned flat sector")
        signs = dict(sectors[0].edge_signs)
        return tuple(
            next(witness for sign, witness in edge.signed_witnesses
                 if sign == signs[edge.role])
            for edge in k4.edges
        )

    base = flat_witnesses("base")
    alternate = flat_witnesses("alternate")
    anchor_columns = set(fixed_anchor().indices)
    repair = bindings.repair_direction
    space = MatrixFormat(3, 3, 3).tensor_space(Z)
    target = flatten_tensor_entries(
        MatrixFormat(3, 3, 3).canonical_target_tensor(Z)
    )

    def transform_sparse(
        entries: Sequence[tuple[int, int]], cell_signs: Sequence[int],
    ) -> tuple[tuple[int, int], ...]:
        return tuple((cell, coefficient * cell_signs[cell])
                     for cell, coefficient in entries)

    image_cache: dict[tuple[str, object], TermWitness] = {}

    def acted_witness(
        witness: TermWitness, maps: tuple[tuple[int, ...], ...],
        cell_signs: tuple[int, ...],
    ) -> TermWitness:
        key = (witness.term_sha256, maps)
        image = image_cache.get(key)
        if image is None:
            factors = _acted_factors(witness.factors, maps)
            image = witness_from_rank_one(
                witness.column, RankOneTerm(space, factors),
            )
            _require(
                image.factors == factors
                and image.entries == transform_sparse(
                    witness.entries, cell_signs,
                ),
                "independent factor and 729-cell images disagree",
            )
            image_cache[key] = image
        return image

    def class_sequence(values: Iterable[TermWitness]) -> tuple[str, ...]:
        return tuple(full_witness_class_id(row) for row in values)

    def class_side(values: Iterable[TermWitness]) -> tuple[str, ...]:
        return tuple(sorted(class_sequence(values)))

    semantic_cache: dict[object, dict[str, object]] = {}
    derived: list[dict[str, object]] = []
    factor_maps_seen: list[object] = []
    tensor_actions_seen: list[tuple[int, ...]] = []
    switch_vertices = set(k4.pinned_sector_switch_vertices)

    for ordinal, (row, signs) in enumerate(zip(rows, expected_signs,
                                                strict=True)):
        p = tuple(signs[:3])
        q = tuple(signs[3:6])
        r = tuple(signs[6:9])
        maps = _factor_maps(p, q, r)
        cell_signs = tuple(
            maps[0][ia] * maps[1][ib] * maps[2][ic]
            for ia in range(9) for ib in range(9) for ic in range(9)
        )
        factor_map_id = stable_digest({
            "schema": "plan22_diagonal_factor_map_v1",
            "factor_sign_maps": [list(value) for value in maps],
        })
        tensor_action_id = stable_digest({
            "schema": "plan22_diagonal_tensor_action_v1",
            "cell_signs": list(cell_signs),
        })
        action_payload = {
            "schema": "plan22_raw_diagonal_sandwich_action_v1",
            "ordinal": ordinal, "P": list(p), "Q": list(q), "R": list(r),
            "factor_map_id": factor_map_id,
            "tensor_action_id": tensor_action_id,
        }
        action_id = stable_digest(action_payload)
        action = row.action
        _require(
            action.ordinal == ordinal and action.p_signs == p
            and action.q_signs == q and action.r_signs == r
            and action.factor_sign_maps == maps
            and tuple(action.cell_signs) == cell_signs
            and action.factor_map_id == factor_map_id
            and action.tensor_action_id == tensor_action_id
            and action.action_id == action_id,
            "raw diagonal action identity or factor formula changed",
        )
        factor_maps_seen.append(maps)
        tensor_actions_seen.append(cell_signs)

        facts = semantic_cache.get(maps)
        if facts is None:
            target_preserved = transform_sparse(target, cell_signs) == target
            _require(target_preserved == _mm_target_preserved(maps),
                     "27-target and 729-cell target checks disagree")
            k4_images = tuple(acted_witness(value, maps, cell_signs)
                              for value in k4_sources)
            k4_image_classes = class_sequence(k4_images)
            match_ids = tuple(
                (k4_registry[value].term_sha256
                 if value in k4_registry else None)
                for value in k4_image_classes
            )
            full_bijection = (
                all(value is not None for value in match_ids)
                and len(set(k4_image_classes)) == 12
            )
            image_by_source = dict(zip(
                (row.term_sha256 for row in k4_sources), k4_images,
                strict=True,
            ))
            base_images = tuple(image_by_source[row.term_sha256]
                                for row in base)
            alternate_images = tuple(image_by_source[row.term_sha256]
                                     for row in alternate)
            base_to_alternate = (
                class_sequence(base_images) == class_sequence(alternate)
            )
            alternate_to_base = (
                class_sequence(alternate_images) == class_sequence(base)
            )
            desired = True
            cursor = 0
            for edge in k4.edges:
                left, right = edge.vertices
                toggles = ((left in switch_vertices)
                           != (right in switch_vertices))
                multiplier = -1 if toggles else 1
                for _, source in edge.signed_witnesses:
                    image = k4_images[cursor]
                    cursor += 1
                    _require(
                        all(value == 0 for index, value
                            in enumerate(source.factors[1])
                            if index not in edge.vertices)
                        and all(value == 0 for index, value
                                in enumerate(image.factors[1])
                                if index not in edge.vertices),
                        "signed K4 image changed its middle support",
                    )
                    desired &= (
                        image.factors[1][left] * image.factors[1][right]
                        == multiplier * source.factors[1][left]
                        * source.factors[1][right]
                    )
            full_switch = (full_bijection and base_to_alternate
                           and alternate_to_base)

            source_images = tuple(
                acted_witness(value, maps, cell_signs)
                for value in source_witnesses
            )
            _require(
                term_sum(source_images)
                == transform_sparse(source_sum, cell_signs),
                "25-term image failed its independent 729-cell replay",
            )
            changed = tuple(sorted(
                source.column for source, image
                in zip(source_witnesses, source_images, strict=True)
                if full_witness_class_id(source)
                != full_witness_class_id(image)
            ))
            outside_changed = tuple(sorted(
                source.column for source, image
                in zip(source_witnesses, source_images, strict=True)
                if (full_witness_class_id(source)
                    != full_witness_class_id(image)
                    and full_witness_class_id(source) not in k4_registry)
            ))
            anchor_changed = tuple(column for column in changed
                                   if column in anchor_columns)
            boundary_image = transform_sparse(source_boundary, cell_signs)
            boundary_fixed = boundary_image == source_boundary
            image_profile = defect_profile(
                source_images, boundary_entries=boundary_image,
            )
            _require(
                len(image_profile.incidence_multiplicities) == 729
                and len(image_profile.flexible_multiplicities) == 729
                and len(image_profile.nonlinear_residuals) == 729,
                "acted defect profile does not cover all 729 cells",
            )
            defect_sets_fixed = all(
                getattr(image_profile, name) == getattr(source_profile, name)
                for name in ("v_cells", "u_c_cells", "u0_cells", "u1_cells")
            )
            defect_covariant = (
                image_profile.incidence_multiplicities
                == source_profile.incidence_multiplicities
                and image_profile.flexible_multiplicities
                == source_profile.flexible_multiplicities
                and image_profile.nonlinear_residuals == tuple(
                    value * cell_signs[cell] for cell, value
                    in enumerate(source_profile.nonlinear_residuals)
                )
            )
            defect_fixed = (
                image_profile.incidence_multiplicities
                == source_profile.incidence_multiplicities
                and image_profile.flexible_multiplicities
                == source_profile.flexible_multiplicities
                and image_profile.nonlinear_residuals
                == source_profile.nonlinear_residuals
            )
            repair_required = tuple(
                acted_witness(value, maps, cell_signs)
                for value in repair.required_terms
            )
            repair_produced = tuple(
                acted_witness(value, maps, cell_signs)
                for value in repair.produced_terms
            )
            repair_replayed = (
                term_sum(repair_required) == term_sum(repair_produced)
            )
            repair_fixed = (
                class_side(repair_required) == class_side(repair.required_terms)
                and class_side(repair_produced)
                == class_side(repair.produced_terms)
            )
            port_fixed = (
                not changed and not anchor_changed and boundary_fixed
                and defect_fixed and repair_fixed
            )
            classification = (
                "full_port_stabilizer" if full_switch and port_fixed
                else "relative_lift" if full_switch else "incompatible"
            )
            damage_score = (
                len(outside_changed), len(anchor_changed), len(changed),
                0 if boundary_fixed else 1,
                0 if repair_fixed else 1,
            )
            facts = {
                "target_preserved": target_preserved,
                "desired": desired, "k4_images": k4_images,
                "match_ids": match_ids, "full_bijection": full_bijection,
                "base_to_alternate": base_to_alternate,
                "alternate_to_base": alternate_to_base,
                "full_switch": full_switch,
                "source_images": source_images, "changed": changed,
                "outside_changed": outside_changed,
                "anchor_changed": anchor_changed,
                "boundary_image": boundary_image,
                "boundary_fixed": boundary_fixed,
                "image_profile": image_profile,
                "defect_sets_fixed": defect_sets_fixed,
                "defect_covariant": defect_covariant,
                "defect_fixed": defect_fixed,
                "repair_required": repair_required,
                "repair_produced": repair_produced,
                "repair_replayed": repair_replayed,
                "repair_fixed": repair_fixed, "port_fixed": port_fixed,
                "classification": classification,
                "damage_score": damage_score,
            }
            semantic_cache[maps] = facts

        source_images = facts["source_images"]
        _require(
            len(row.source_images) == len(source_rows) == 25
            and all(
                owned.source == source.witness
                and owned.image == image
                and owned.owners == tuple(source.owners)
                and owned.origin == str(source.origin)
                for owned, source, image in zip(
                    row.source_images, source_rows, source_images, strict=True,
                )
            ),
            "stored source images differ from live witnesses or owner flow",
        )
        row_payload = {
            "schema": "plan22_diagonal_action_row_v1",
            "action_id": action_id,
            "target_preserved": facts["target_preserved"],
            "desired_middle_switch": facts["desired"],
            "k4_image_witness_ids": [
                value.term_sha256 for value in facts["k4_images"]
            ],
            "k4_image_match_ids": list(facts["match_ids"]),
            "full_k4_bijection": facts["full_bijection"],
            "maps_base_to_alternate": facts["base_to_alternate"],
            "maps_alternate_to_base": facts["alternate_to_base"],
            "source_image_witness_ids": [
                value.term_sha256 for value in source_images
            ],
            "source_owners": [list(value.owners) for value in source_rows],
            "source_origins": [str(value.origin) for value in source_rows],
            "source_changed_columns": list(facts["changed"]),
            "outside_k4_changed_columns": list(facts["outside_changed"]),
            "anchor_changed_columns": list(facts["anchor_changed"]),
            "boundary_image": [list(value)
                               for value in facts["boundary_image"]],
            "boundary_fixed": facts["boundary_fixed"],
            "image_profile_id": stable_digest({
                "schema": "plan22_diagonal_action_defect_profile_v1",
                "profile": facts["image_profile"].to_data(
                    include_trace=True
                ),
            }),
            "defect_cell_sets_fixed": facts["defect_sets_fixed"],
            "defect_trace_covariant": facts["defect_covariant"],
            "defect_trace_fixed": facts["defect_fixed"],
            "repair_required_image_ids": [
                value.term_sha256 for value in facts["repair_required"]
            ],
            "repair_produced_image_ids": [
                value.term_sha256 for value in facts["repair_produced"]
            ],
            "repair_equation_replayed": facts["repair_replayed"],
            "repair_fixed": facts["repair_fixed"],
            "port_context_fixed": facts["port_fixed"],
            "classification": facts["classification"],
        }
        _require(
            row.target_preserved is facts["target_preserved"]
            and row.desired_middle_switch is facts["desired"]
            and row.k4_images == facts["k4_images"]
            and row.k4_image_match_ids == facts["match_ids"]
            and row.full_k4_bijection is facts["full_bijection"]
            and row.maps_base_to_alternate is facts["base_to_alternate"]
            and row.maps_alternate_to_base is facts["alternate_to_base"]
            and row.full_k4_switch is facts["full_switch"]
            and row.source_changed_columns == facts["changed"]
            and row.outside_k4_changed_columns == facts["outside_changed"]
            and row.anchor_changed_columns == facts["anchor_changed"]
            and row.boundary_image == facts["boundary_image"]
            and row.boundary_fixed is facts["boundary_fixed"]
            and row.image_profile == facts["image_profile"]
            and row.defect_cell_sets_fixed is facts["defect_sets_fixed"]
            and row.defect_trace_covariant is facts["defect_covariant"]
            and row.defect_trace_fixed is facts["defect_fixed"]
            and row.repair_required_images == facts["repair_required"]
            and row.repair_produced_images == facts["repair_produced"]
            and row.repair_equation_replayed is facts["repair_replayed"]
            and row.repair_fixed is facts["repair_fixed"]
            and row.port_context_fixed is facts["port_fixed"]
            and row.classification == facts["classification"]
            and tuple(row.damage_score) == facts["damage_score"]
            and row.row_id == stable_digest(row_payload),
            "independent action/port row or damage score differs",
        )
        derived.append(facts)

    expected_desired = tuple(
        row for row, facts in zip(rows, derived, strict=True)
        if facts["desired"]
    )
    expected_full_switch = tuple(
        row for row, facts in zip(rows, derived, strict=True)
        if facts["full_switch"]
    )
    expected_full_port = tuple(
        row for row, facts in zip(rows, derived, strict=True)
        if facts["classification"] == "full_port_stabilizer"
    )
    expected_relative = tuple(
        row for row, facts in zip(rows, derived, strict=True)
        if facts["classification"] == "relative_lift"
    )
    expected_port = tuple(
        row for row, facts in zip(rows, derived, strict=True)
        if facts["port_fixed"]
    )
    damage_pool = expected_relative or expected_desired
    score_by_action = {
        row.action.action_id: facts["damage_score"]
        for row, facts in zip(rows, derived, strict=True)
    }
    minimum_score = min(
        (score_by_action[row.action.action_id] for row in damage_pool),
        default=None,
    )
    expected_minimum = tuple(
        row for row in damage_pool
        if score_by_action[row.action.action_id] == minimum_score
    )
    expected_negative = next(
        row for row in rows
        if row.action.p_signs == (-1, 1, 1)
        and row.action.q_signs == (1, 1, 1)
        and row.action.r_signs == (-1, 1, 1)
    )

    factor_count = len(set(factor_maps_seen))
    tensor_count = len(set(tensor_actions_seen))
    classification_histogram = dict(sorted(Counter(
        facts["classification"] for facts in derived
    ).items()))
    source_changed_histogram = dict(sorted(Counter(
        len(facts["changed"]) for facts in derived
    ).items()))
    anchor_changed_histogram = dict(sorted(Counter(
        len(facts["anchor_changed"]) for facts in derived
    ).items()))
    k4_match_histogram = dict(sorted(Counter(
        sum(value is not None for value in facts["match_ids"])
        for facts in derived
    ).items()))
    factor_multiplicity = dict(sorted(Counter(
        Counter(factor_maps_seen).values()
    ).items()))
    tensor_multiplicity = dict(sorted(Counter(
        Counter(tensor_actions_seen).values()
    ).items()))
    expected_authorizes = bool(expected_relative)
    census_payload = {
        "schema": "plan22_diagonal_action_census_v1",
        "raw_row_ids": [row.row_id for row in rows],
        "canonical_factor_map_count": factor_count,
        "canonical_witness_action_count": tensor_count,
        "desired_middle_switch_row_ids": [row.row_id
                                           for row in expected_desired],
        "full_k4_switch_row_ids": [row.row_id
                                    for row in expected_full_switch],
        "full_port_lift_row_ids": [row.row_id
                                    for row in expected_full_port],
        "relative_lift_row_ids": [row.row_id for row in expected_relative],
        "port_stabilizer_row_ids": [row.row_id for row in expected_port],
        "minimum_damage_row_ids": [row.row_id for row in expected_minimum],
        "minimum_damage_authorizes_synthesis": expected_authorizes,
        "evident_negative_control_row_id": expected_negative.row_id,
    }
    _require(
        census.canonical_factor_map_count == factor_count
        and census.canonical_witness_action_count == tensor_count
        and census.desired_middle_switch_rows == expected_desired
        and census.full_k4_switch_rows == expected_full_switch
        and census.full_port_lifts == expected_full_port
        and census.relative_lifts == expected_relative
        and census.port_stabilizer_rows == expected_port
        and census.minimum_damage_rows == expected_minimum
        and census.minimum_damage_authorizes_synthesis is expected_authorizes
        and census.evident_negative_control == expected_negative
        and census.classification_histogram == classification_histogram
        and census.source_changed_count_histogram == source_changed_histogram
        and census.anchor_changed_count_histogram == anchor_changed_histogram
        and census.k4_full_match_count_histogram == k4_match_histogram
        and census.census_id == stable_digest(census_payload),
        "independent action partitions, scores, or census ID changed",
    )
    negative_facts = derived[expected_negative.action.ordinal]
    _require(
        factor_count == 256 and tensor_count == 64
        and len(expected_desired) == 128
        and not expected_full_switch and not expected_full_port
        and not expected_relative and len(expected_port) == 16
        and len(expected_minimum) == 16
        and minimum_score == (0, 0, 1, 1, 1)
        and all(facts["changed"] == (61_933,)
                and not facts["outside_changed"]
                and not facts["anchor_changed"]
                for row, facts in zip(rows, derived, strict=True)
                if row in expected_minimum)
        and negative_facts["changed"] == (
            874, 8_606, 18_414, 22_684, 24_852,
            39_825, 60_780, 68_217, 73_338, 73_742,
        )
        and len(negative_facts["anchor_changed"]) == 7,
        "independent diagonal quotient or negative control changed",
    )
    report: dict[str, object] = {
        "kind": "plan22_independent_action_census", "status": "passed",
        "raw_action_count": len(rows),
        "canonical_factor_map_count": factor_count,
        "canonical_tensor_action_count": tensor_count,
        "factor_map_raw_multiplicity_histogram": factor_multiplicity,
        "tensor_action_raw_multiplicity_histogram": tensor_multiplicity,
        "classification_histogram": classification_histogram,
        "desired_middle_switch_count": len(expected_desired),
        "full_k4_bijection_count": sum(
            bool(facts["full_bijection"]) for facts in derived
        ),
        "base_to_alternate_count": sum(
            bool(facts["base_to_alternate"]) for facts in derived
        ),
        "alternate_to_base_count": sum(
            bool(facts["alternate_to_base"]) for facts in derived
        ),
        "full_k4_switch_count": len(expected_full_switch),
        "full_port_lift_count": len(expected_full_port),
        "relative_lift_count": len(expected_relative),
        "port_stabilizer_count": len(expected_port),
        "minimum_damage_count": len(expected_minimum),
        "minimum_damage_score": (None if minimum_score is None
                                  else list(minimum_score)),
        "source_changed_count_histogram": source_changed_histogram,
        "anchor_changed_count_histogram": anchor_changed_histogram,
        "k4_full_match_count_histogram": k4_match_histogram,
        "source_fixed_count": sum(not facts["changed"] for facts in derived),
        "anchor_fixed_count": sum(not facts["anchor_changed"]
                                  for facts in derived),
        "boundary_fixed_count": sum(bool(facts["boundary_fixed"])
                                    for facts in derived),
        "defect_trace_fixed_count": sum(bool(facts["defect_fixed"])
                                        for facts in derived),
        "repair_fixed_count": sum(bool(facts["repair_fixed"])
                                  for facts in derived),
        "evident_changed_columns": list(negative_facts["changed"]),
        "evident_anchor_damage_count": len(
            negative_facts["anchor_changed"]
        ),
        "middle_support_action_promoted": False,
    }
    report["control_sha256"] = stable_digest(report)
    return report


def independent_campaign_report(
    foundation: object, campaign: object,
) -> dict[str, object]:
    """Audit bounds, exact operation provenance, and the selected route."""

    from collections import Counter as Multiset
    from u3_plan18_cover import defect_profile
    from u3_plan22_context import (
        ExactContextState, apply_context_operation, apply_named_repair,
        literal_context_operation,
    )
    from u3_plan21_grammar import compile_named_bindings, witness_class

    _require(
        not (campaign.decision.startswith("F_")
             and not foundation.action_census
             .minimum_damage_authorizes_synthesis),
        "middle-support-only action incorrectly authorized Decision F",
    )
    proposals = tuple(campaign.proposals)
    processed = tuple(campaign.processed_proposal_ids)
    replays = tuple(campaign.replays)
    _require(
        len({row.proposal_id for row in proposals}) == len(proposals)
        and len(replays) == len(processed)
        and processed == tuple(row.proposal_id
                               for row in proposals[:len(processed)])
        and tuple(row.proposal_id for row in replays) == processed
        and 0 <= campaign.maximum_context_operations <= 2
        and 0 <= campaign.maximum_peak_weight <= 32
        and 0 <= campaign.maximum_proposals <= 50_000
        and 0 <= campaign.maximum_retained_states <= 10_000
        and len(proposals) <= 50_000
        and len(campaign.retained_states) <= 10_000,
        "route schedule, prefix, or finite bounds changed",
    )

    def operation_id(value: object) -> str:
        identifier = getattr(value, "operation_id", None)
        if type(identifier) is str:
            return identifier
        registry = getattr(value, "registry_object", None)
        identifier = getattr(registry, "operation_id", None)
        _require(type(identifier) is str,
                 "scheduled interface row has no literal operation ID")
        return identifier

    def item_id(value: object) -> str:
        identifier = getattr(value, "item_id", None)
        _require(type(identifier) is str,
                 "scheduled chart item has no literal item ID")
        return identifier

    def resources(value: object) -> tuple[str, ...]:
        raw = tuple(
            resource
            for leaf in tuple(getattr(value, "leaf_resources", ()))
            for resource in tuple(getattr(leaf, "resource_ids", ()))
        )
        _require(len(raw) == len(set(raw)),
                 "scheduled chart item repeats a leaf resource")
        return tuple(sorted(raw))

    def proposal_data(
        *, template: str, entrance_kind: str,
        context_operation_ids: Sequence[str], context_order: Sequence[int],
        macro_path_id: str | None, macro_operation_ids: Sequence[str],
        chart: object, chart_kind: str,
    ) -> dict[str, object]:
        payload: dict[str, object] = {
            "schema": "plan22_route_proposal_v1",
            "template": template,
            "entrance_kind": entrance_kind,
            "context_operation_ids": list(context_operation_ids),
            "context_order": list(context_order),
            "macro_path_id": macro_path_id,
            "macro_operation_ids": list(macro_operation_ids),
            "chart_item_id": item_id(chart),
            "chart_kind": chart_kind,
            "chart_resource_ids": list(resources(chart)),
        }
        return {**payload, "proposal_id": stable_digest(payload)}

    # Reconstruct the complete J/C/B Cartesian schedule from the independently
    # checked interface populations.  The supplied proposal list is not an
    # authority for its own completeness.
    atlas = foundation.interface_atlas
    t_producers = tuple(sorted(
        (row for row in atlas.t_minus_producers
         if row.direction == "producer"), key=operation_id,
    ))
    a_producers = tuple(sorted(
        (row for row in atlas.a_plus_producers
         if row.direction == "producer"), key=operation_id,
    ))
    r1_consumers = tuple(sorted(
        (row for row in atlas.r1_consumers
         if row.direction == "consumer"), key=operation_id,
    ))
    r2_suppliers = tuple(sorted(
        (row for row in atlas.clean_r2_suppliers
         if row.direction == "producer"), key=operation_id,
    ))
    joint_items = tuple(sorted(atlas.joint_x_r1_items, key=item_id))
    bypass_items = tuple(sorted(atlas.bypass_t_r2_items, key=item_id))
    one_hole_items = tuple(sorted(foundation.one_hole_x_items, key=item_id))
    live_paths = tuple(
        atlas.signed_k4_context.derived_critical_pair_macro.forward_paths
    )
    _require(
        tuple((row.path_id, tuple(row.operation_ids))
              for row in foundation.macro_paths)
        == tuple((row.path_id, tuple(row.operation_ids))
                 for row in live_paths),
        "context foundation omitted or substituted a signed-K4 macro path",
    )

    A_plus = atlas.witness_for("A_plus")
    X_plus = atlas.witness_for("X_plus")
    R1_minus = atlas.witness_for("R1_minus")
    direct_matches = []
    for identifier, candidate in foundation.operation_by_id.items():
        literal = literal_context_operation(candidate)
        if (tuple(literal.required_terms) == (A_plus,)
                and tuple(literal.produced_terms)
                == tuple(sorted((X_plus, R1_minus),
                                key=lambda row: row.term_key))):
            direct_matches.append(identifier)
    _require(
        len(direct_matches) == 1
        and foundation.direct_a_expansion_operation_id == direct_matches[0],
        "direct-A expansion is not independently unique in the live registry",
    )
    direct_operations = (direct_matches[0],)
    direct_path_id = stable_digest({
        "schema": "plan22_direct_A_path_v1",
        "operations": list(direct_operations),
    })

    expected_schedule: list[dict[str, object]] = []
    for entrance in t_producers:
        for path in live_paths:
            for chart in joint_items:
                expected_schedule.append(proposal_data(
                    template="J", entrance_kind="joint_macro",
                    context_operation_ids=(operation_id(entrance),),
                    context_order=(0,), macro_path_id=path.path_id,
                    macro_operation_ids=path.operation_ids, chart=chart,
                    chart_kind="joint",
                ))
    for entrance in t_producers:
        for supplier in r2_suppliers:
            entrance_id = operation_id(entrance)
            supplier_id = operation_id(supplier)
            operation_ids = ((entrance_id,) if entrance_id == supplier_id
                             else (entrance_id, supplier_id))
            orders = ((0,),) if len(operation_ids) == 1 else (
                (0, 1), (1, 0),
            )
            for order in orders:
                for chart in bypass_items:
                    expected_schedule.append(proposal_data(
                        template="B", entrance_kind="T_R2_bypass",
                        context_operation_ids=operation_ids,
                        context_order=order, macro_path_id=None,
                        macro_operation_ids=(), chart=chart,
                        chart_kind="bypass",
                    ))
    for entrance in a_producers:
        for consumer in r1_consumers:
            for chart in one_hole_items:
                expected_schedule.append(proposal_data(
                    template="C", entrance_kind="direct_A",
                    context_operation_ids=(operation_id(entrance),
                                           operation_id(consumer)),
                    context_order=(0, 1), macro_path_id=direct_path_id,
                    macro_operation_ids=direct_operations, chart=chart,
                    chart_kind="one_hole_X",
                ))
    for entrance in t_producers:
        for consumer in r1_consumers:
            for path in live_paths:
                for chart in one_hole_items:
                    expected_schedule.append(proposal_data(
                        template="C", entrance_kind="T_m_macro",
                        context_operation_ids=(operation_id(entrance),
                                               operation_id(consumer)),
                        context_order=(0, 1), macro_path_id=path.path_id,
                        macro_operation_ids=path.operation_ids, chart=chart,
                        chart_kind="one_hole_X",
                    ))
    lane_priority = {"J": 0, "C": 1, "B": 2}
    expected_schedule.sort(key=lambda row: (
        lane_priority[str(row["template"])], str(row["proposal_id"]),
    ))
    expected_template_counts = Counter(
        str(row["template"]) for row in expected_schedule
    )
    _require(
        tuple(row.to_data() for row in proposals)
        == tuple(expected_schedule)
        and expected_template_counts == Counter({"B": 111, "C": 368})
        and len(expected_schedule) == 479,
        "campaign proposals omit, substitute, duplicate, or reorder J/C/B products",
    )
    schedule_sha256 = stable_digest(expected_schedule)
    chart_by_id = {
        row.item_id: row for row in (
            tuple(foundation.one_hole_x_items)
            + tuple(foundation.two_hole_items)
        )
    }
    for proposal in proposals:
        chart = chart_by_id[proposal.chart_item_id]
        _require(not chart.normal_form.boundary_entries,
                 "route proposal contains a raw open chart carrier")
        _require(len(proposal.context_operation_ids) <= 2
                 and len(proposal.macro_operation_ids) <= 2,
                 "route proposal exceeds its typed template")

    operation_by_id = foundation.operation_by_id
    named = compile_named_bindings()
    one_hole_sides = set()

    def normalized_sides(values: Sequence[object]) -> tuple[
        tuple[TermWitness, ...], tuple[TermWitness, ...]
    ]:
        required: Multiset[TermWitness] = Multiset()
        produced: Multiset[TermWitness] = Multiset()
        for value in values:
            operation = literal_context_operation(value)
            required.update(operation.required_terms)
            produced.update(operation.produced_terms)
        common = required & produced
        required.subtract(common)
        produced.subtract(common)
        key = lambda row: (row.term_key, row.factors, row.term_sha256)
        return (
            tuple(sorted(required.elements(), key=key)),
            tuple(sorted(produced.elements(), key=key)),
        )

    for item in foundation.one_hole_x_items:
        one_hole_sides.add(normalized_sides((item.normal_form,)))

    def is_left_inverse(operation: object) -> bool:
        literal = literal_context_operation(operation)
        atlas = foundation.interface_atlas
        required = Multiset(full_witness_class_id(row)
                            for row in literal.required_terms)
        produced = Multiset(full_witness_class_id(row)
                            for row in literal.produced_terms)
        return (
            required == Multiset((
                full_witness_class_id(atlas.witness_for("X_plus")),
                full_witness_class_id(atlas.witness_for("R1_minus")),
            ))
            and produced == Multiset((
                full_witness_class_id(atlas.witness_for("A_plus")),
            ))
        )

    # Derive the measured all-negative entrance partition without calling the
    # producer's state-transition routine.  Exact TermKey presence is checked
    # first, and factor gauge is used only to distinguish a legal live
    # representative from a signing mismatch, matching the published trust
    # boundary but not its implementation path.
    source_live = {
        row.term_key: row.witness for row in foundation.source_state.view.terms
    }
    independent_outcomes: Multiset[str] = Multiset()
    for proposal, recorded in zip(
        proposals[:len(replays)], replays, strict=True,
    ):
        _require(
            recorded.proposal_id == proposal.proposal_id
            and recorded.template == proposal.template
            and recorded.entrance_kind == proposal.entrance_kind,
            "route replay label differs from its reconstructed proposal",
        )
        chart = chart_by_id[proposal.chart_item_id]
        expected_source = ExactContextState.create(
            foundation.source_state.view,
            remaining_resource_ids=proposal.chart_resource_ids,
        )
        if (proposal.template == "B"
                and len(proposal.context_operation_ids) == 1
                and normalized_sides((
                    operation_by_id[proposal.context_operation_ids[0]],
                    chart.normal_form,
                )) in one_hole_sides):
            expected_reason = "known_one_hole_inverse_padding_alias"
            expected_stage = "bypass_alias_control"
            expected_missing: tuple[str, ...] = ()
            expected_resolutions: tuple[tuple[str, str], ...] = ()
            _require(not recorded.transitions,
                     "inverse-padding control acquired a transition")
        else:
            first_position = (
                proposal.context_order[0]
                if proposal.template == "B" else 0
            )
            first_id = proposal.context_operation_ids[first_position]
            first = literal_context_operation(operation_by_id[first_id])
            if (proposal.template == "B"
                    and len(proposal.context_operation_ids) == 1
                    and X_plus in first.required_terms):
                expected_reason = "joint_supplier_requires_X_control"
                expected_stage = "bypass_X_dependency_control"
                expected_missing = ()
                expected_resolutions = ()
                _require(not recorded.transitions,
                         "X-dependent supplier control acquired a transition")
            else:
                present = sum(
                    witness.term_key in source_live
                    for witness in first.required_terms
                )
                expected_resolutions = tuple(
                    (witness.term_sha256,
                     source_live[witness.term_key].term_sha256)
                    for witness in first.required_terms
                    if witness.term_key in source_live
                    and source_live[witness.term_key] != witness
                    and witness_class(source_live[witness.term_key])
                    == witness_class(witness)
                )
                expected_missing = tuple(sorted(
                    witness.term_sha256 for witness in first.required_terms
                    if witness.term_key not in source_live
                    or witness_class(source_live[witness.term_key])
                    != witness_class(witness)
                ))
                if present == 0:
                    expected_reason = "required_exact_source_absent"
                elif present != len(first.required_terms):
                    expected_reason = "required_exact_source_partial"
                elif expected_missing:
                    expected_reason = "required_exact_source_signing_mismatch"
                else:
                    expected_reason = "independent_first_step_applicable"
                expected_stage = (
                    f"context:{first_position}"
                    if proposal.template == "B" else "entrance"
                )
                _require(
                    expected_reason in {
                        "required_exact_source_absent",
                        "required_exact_source_partial",
                    }
                    and len(recorded.transitions) == 1
                    and recorded.transitions[0].before.state_key_id
                    == expected_source.state_key_id
                    and recorded.transitions[0].after is None
                    and recorded.transitions[0].effect is None
                    and recorded.transitions[0].operation_id
                    == first.operation_id
                    and recorded.transitions[0].reason == expected_reason
                    and tuple(recorded.transitions[0].gauge_resolutions)
                    == expected_resolutions,
                    "producer disagrees with independent first-step source matching",
                )
        _require(
            recorded.reason == expected_reason
            and recorded.failed_stage == expected_stage
            and recorded.missing_required_witness_ids == expected_missing,
            "recorded negative route differs from independent entrance result",
        )
        independent_outcomes[expected_reason] += 1
    _require(
        tuple(sorted(independent_outcomes.items()))
        == tuple(campaign.outcome_counts),
        "campaign outcome partition is not independently reproduced",
    )
    if campaign.complete:
        _require(
            independent_outcomes == Multiset({
                "required_exact_source_absent": 462,
                "required_exact_source_partial": 16,
                "joint_supplier_requires_X_control": 1,
            }),
            "complete Plan-22 entrance partition changed",
        )

    checked_effect_count = 0
    expected_retained: dict[str, object] = {}
    replayed_transitions: dict[str, tuple[object, ...]] = {}
    replayed_finals: dict[str, object | None] = {}

    def check_effect(transition: object) -> None:
        nonlocal checked_effect_count
        effect = transition.effect
        if effect is None:
            return
        _require(transition.after is not None,
                 "accepted effect has no exact poststate")
        before = transition.before.view
        after = transition.after.view
        _require(
            effect.source_future_id == before.source_future_id
            and effect.result_future_id == after.source_future_id
            and term_sum(tuple(row.witness for row in before.terms))
            == term_sum(tuple(row.witness for row in after.terms))
            and effect.source_profile == before.profile
            and effect.poststate.profile == after.profile,
            "transition exact tensor or profile changed",
        )
        replayed = defect_profile(
            after.terms, boundary_entries=after.boundary_entries,
        )
        _require(
            replayed == after.profile
            and len(replayed.incidence_multiplicities) == 729
            and len(replayed.flexible_multiplicities) == 729
            and len(replayed.nonlinear_residuals) == 729,
            "transition did not independently replay all 729 cells",
        )
        inherited = tuple(sorted({
            owner for _, owners in effect.owner_assignment for owner in owners
        }))
        post_by_key = {row.term_key: row for row in after.terms}
        for key in effect.produced_terms:
            live = post_by_key.get(key)
            if live is not None:
                _require(live.owners == inherited,
                         "produced occurrence lost the literal owner union")
        checked_effect_count += 1

    def check_replay_summary(
        recorded: object, source: object, transitions: Sequence[object],
        *, reason: str, failed_stage: str | None,
        missing: Sequence[str], final_state: object | None,
    ) -> None:
        """Derive every steering summary from the replayed exact states."""

        applied_states = tuple(
            row.after for row in transitions if row.after is not None
        )
        retained = tuple(dict.fromkeys(
            row.state_key_id for row in applied_states
        ))
        for row in applied_states:
            expected_retained.setdefault(row.state_key_id, row)
        if final_state is None:
            repaired: tuple[int, ...] = ()
            damaged: tuple[int, ...] = ()
            result_weight = None
            peak_weight = max(
                (row.peak_weight for row in applied_states),
                default=source.peak_weight,
            )
            strict = False
        else:
            repaired = tuple(sorted(
                set(source.view.profile.v_cells)
                - set(final_state.view.profile.v_cells)
            ))
            damaged = tuple(sorted(
                set(final_state.view.profile.v_cells)
                - set(source.view.profile.v_cells)
            ))
            result_weight = final_state.weight
            peak_weight = final_state.peak_weight
            source_m = next(
                row for row in source.view.terms
                if row.term_key == named.m.term_key
            )
            final_m = next((
                row for row in final_state.view.terms
                if row.term_key == named.m.term_key
            ), None)
            strict = (
                bool(repaired) and final_state.repair_count == 1
                and final_m is not None
                and (final_m.witness, final_m.owners)
                == (source_m.witness, source_m.owners)
            )
        _require(
            recorded.reason == reason
            and recorded.failed_stage == failed_stage
            and recorded.missing_required_witness_ids
            == tuple(sorted(set(missing)))
            and recorded.retained_state_key_ids == retained
            and recorded.repaired_old_v_cells == repaired
            and recorded.damaged_v_cells == damaged
            and recorded.result_weight == result_weight
            and recorded.peak_weight == peak_weight
            and recorded.strict_old_v_repair is strict
            and ((recorded.final_state is None) == (final_state is None))
            and (final_state is None or (
                recorded.final_state.state_key_id == final_state.state_key_id
                and recorded.final_state.derivation_id
                == final_state.derivation_id
            )),
            "route replay summary was not derived from its exact transitions",
        )

    # Replay the schedule independently from each proposal's literal IDs.
    for proposal, recorded in zip(
        proposals[:len(replays)], replays, strict=True,
    ):
        chart = chart_by_id[proposal.chart_item_id]
        state = ExactContextState.create(
            foundation.source_state.view,
            remaining_resource_ids=proposal.chart_resource_ids,
        )
        transitions = []

        if (proposal.template == "B"
                and len(proposal.context_operation_ids) == 1
                and normalized_sides((
                    operation_by_id[proposal.context_operation_ids[0]],
                    chart.normal_form,
                )) in one_hole_sides):
            _require(
                recorded.reason == "known_one_hole_inverse_padding_alias"
                and recorded.failed_stage == "bypass_alias_control"
                and not recorded.transitions,
                "one-hole inverse padding was not retained as a control",
            )
            check_replay_summary(
                recorded, state, (),
                reason="known_one_hole_inverse_padding_alias",
                failed_stage="bypass_alias_control", missing=(),
                final_state=None,
            )
            replayed_transitions[proposal.proposal_id] = ()
            replayed_finals[proposal.proposal_id] = None
            continue
        if (proposal.template == "B"
                and len(proposal.context_operation_ids) == 1
                and foundation.interface_atlas.witness_for("X_plus")
                in literal_context_operation(
                    operation_by_id[proposal.context_operation_ids[0]]
                ).required_terms):
            _require(
                recorded.reason == "joint_supplier_requires_X_control"
                and recorded.failed_stage
                == "bypass_X_dependency_control"
                and not recorded.transitions,
                "X-dependent joint supplier was promoted as a bypass",
            )
            check_replay_summary(
                recorded, state, (),
                reason="joint_supplier_requires_X_control",
                failed_stage="bypass_X_dependency_control", missing=(),
                final_state=None,
            )
            replayed_transitions[proposal.proposal_id] = ()
            replayed_finals[proposal.proposal_id] = None
            continue

        reason = "applied"
        failed_stage = None
        missing: tuple[str, ...] = ()

        def apply(operation_id: str, kind: str,
                  resources: Sequence[str] = ()) -> bool:
            nonlocal state, reason, missing
            transition = apply_context_operation(
                state, operation_by_id[operation_id], step_kind=kind,
                consume_resource_ids=resources,
                maximum_context_operations=campaign.maximum_context_operations,
                maximum_peak_weight=campaign.maximum_peak_weight,
            )
            transitions.append(transition)
            check_effect(transition)
            if transition.after is None:
                reason = transition.reason
                missing = transition.missing_required_witness_ids
                return False
            state = transition.after
            return True

        stopped = False
        if proposal.template == "B":
            for position in proposal.context_order:
                if not apply(proposal.context_operation_ids[position],
                             "context"):
                    failed_stage = f"context:{position}"
                    stopped = True
                    break
        elif not apply(proposal.context_operation_ids[0], "context"):
            failed_stage = "entrance"
            stopped = True

        if not stopped:
            for index, operation_id in enumerate(
                proposal.macro_operation_ids
            ):
                if not apply(
                    operation_id,
                    "macro" if index == 0 else "macro_member",
                ):
                    failed_stage = f"macro:{index}"
                    stopped = True
                    break

        if not stopped and proposal.template == "C":
            consumer_id = proposal.context_operation_ids[1]
            if is_left_inverse(operation_by_id[consumer_id]):
                reason = "known_left_face_inverse_loop"
                failed_stage = "R1_absorption"
                stopped = True
            elif not apply(consumer_id, "context"):
                failed_stage = "R1_absorption"
                stopped = True

        if not stopped:
            transition = apply_context_operation(
                state, chart.normal_form, step_kind="chart",
                consume_resource_ids=proposal.chart_resource_ids,
                maximum_context_operations=campaign.maximum_context_operations,
                maximum_peak_weight=campaign.maximum_peak_weight,
            )
            transitions.append(transition)
            check_effect(transition)
            if transition.after is None:
                reason = transition.reason
                missing = transition.missing_required_witness_ids
                failed_stage = "chart"
                stopped = True
            else:
                state = transition.after

        if not stopped:
            transition = apply_named_repair(
                state, maximum_peak_weight=campaign.maximum_peak_weight,
            )
            transitions.append(transition)
            check_effect(transition)
            if transition.after is None:
                reason = transition.reason
                missing = transition.missing_required_witness_ids
                failed_stage = "repair"
                stopped = True
            else:
                state = transition.after

        _require(
            reason == recorded.reason
            and failed_stage == recorded.failed_stage
            and tuple(missing) == recorded.missing_required_witness_ids
            and tuple(
                (row.operation_id, row.step_kind, row.reason,
                 None if row.after is None else row.after.state_key_id,
                 None if row.after is None else row.after.derivation_id,
                 None if row.effect is None else row.effect.incidence_id,
                 tuple(row.gauge_resolutions))
                for row in transitions
            ) == tuple(
                (row.operation_id, row.step_kind, row.reason,
                 None if row.after is None else row.after.state_key_id,
                 None if row.after is None else row.after.derivation_id,
                 None if row.effect is None else row.effect.incidence_id,
                 tuple(row.gauge_resolutions))
                for row in recorded.transitions
            ),
            "independent route replay differs from the scheduled result",
        )
        check_replay_summary(
            recorded,
            ExactContextState.create(
                foundation.source_state.view,
                remaining_resource_ids=proposal.chart_resource_ids,
            ),
            transitions, reason=reason, failed_stage=failed_stage,
            missing=missing, final_state=None if stopped else state,
        )
        replayed_transitions[proposal.proposal_id] = tuple(transitions)
        replayed_finals[proposal.proposal_id] = (
            None if stopped else state
        )

    _require(
        tuple(row.state_key_id for row in campaign.retained_states)
        == tuple(sorted(expected_retained)),
        "campaign retained-state set differs from exact transition replay",
    )
    cursor = campaign.cursor
    _require(campaign.complete is (cursor is None),
             "campaign completeness disagrees with its cursor")
    if cursor is not None:
        cursor_payload = {
            "schema": "plan22_inclusive_route_cursor_v1",
            "foundation_id": foundation.foundation_id,
            "schedule_sha256": schedule_sha256,
            "next_proposal_index": len(processed),
            "next_proposal_id": proposals[len(processed)].proposal_id,
            "next_proposal_payload": proposals[len(processed)].to_data(),
            "processed_proposal_count": len(processed),
            "processed_prefix_sha256": stable_digest(list(processed)),
            "retained_state_count": len(expected_retained),
            "retained_state_sha256": stable_digest(sorted(expected_retained)),
            "maximum_proposals": campaign.maximum_proposals,
            "maximum_retained_states": campaign.maximum_retained_states,
            "maximum_context_operations": campaign.maximum_context_operations,
            "maximum_peak_weight": campaign.maximum_peak_weight,
            "stop_reason": cursor.stop_reason,
        }
        _require(
            cursor.next_proposal_index == len(processed)
            and cursor.next_proposal_index < len(proposals)
            and cursor.foundation_id == foundation.foundation_id
            and cursor.schedule_sha256 == schedule_sha256
            and cursor.next_proposal_id
            == proposals[cursor.next_proposal_index].proposal_id
            and dict(cursor.next_proposal_payload)
            == proposals[cursor.next_proposal_index].to_data()
            and cursor.processed_proposal_count == len(processed)
            and cursor.processed_prefix_sha256
            == stable_digest(list(processed))
            and cursor.retained_state_count == len(expected_retained)
            and cursor.retained_state_sha256
            == stable_digest(sorted(expected_retained))
            and cursor.maximum_proposals == campaign.maximum_proposals
            and cursor.maximum_retained_states
            == campaign.maximum_retained_states
            and cursor.maximum_context_operations
            == campaign.maximum_context_operations
            and cursor.maximum_peak_weight == campaign.maximum_peak_weight
            and 0 <= cursor.maximum_proposals <= 50_000
            and 0 <= cursor.maximum_retained_states <= 10_000
            and 0 <= cursor.maximum_context_operations <= 2
            and 0 <= cursor.maximum_peak_weight <= 32
            and (cursor.stop_reason != "maximum_proposals"
                 or len(processed) == cursor.maximum_proposals)
            and cursor.cursor_id == stable_digest(cursor_payload),
            "inclusive cursor does not bind the exact campaign prefix",
        )
    _require(
        campaign.outcome_counts
        == tuple(sorted(Multiset(row.reason for row in replays).items())),
        "campaign outcome histogram differs from exact route replay",
    )

    def positive_score(row: object) -> tuple[int, int, int, int, int]:
        final = replayed_finals[row.proposal_id]
        _require(final is not None,
                 "strict route has no independently replayed final state")
        return (
            len(final.view.profile.v_cells),
            -len(row.repaired_old_v_cells), len(row.damaged_v_cells),
            row.result_weight if row.result_weight is not None else 10**9,
            row.peak_weight,
        )

    def cut_score(row: object) -> tuple[int, int, int, int, int, int]:
        from u3_anchor import fixed_anchor

        transitions = replayed_transitions[row.proposal_id]
        _require(bool(transitions), "prerequisite cut has no failed step")
        current = transitions[-1].before
        source = foundation.source_state
        anchors = set(fixed_anchor().indices)
        source_anchor = {
            (term.witness, term.owners) for term in source.view.terms
            if term.witness.column in anchors
        }
        current_anchor = {
            (term.witness, term.owners) for term in current.view.terms
            if term.witness.column in anchors
        }
        source_m = next(
            term for term in source.view.terms
            if term.term_key == named.m.term_key
        )
        current_m = next((
            term for term in current.view.terms
            if term.term_key == named.m.term_key
        ), None)
        m_loss = int(
            current_m is None
            or (current_m.witness, current_m.owners)
            != (source_m.witness, source_m.owners)
        )
        damaged_v = len(
            set(current.view.profile.v_cells)
            - set(source.view.profile.v_cells)
        )
        return (
            len(row.missing_required_witness_ids),
            len(source_anchor ^ current_anchor), m_loss, damaged_v,
            current.weight, current.peak_weight,
        )

    proposal_by_id = {row.proposal_id: row for row in proposals}

    def failed_operation(
        proposal: object, failed_stage: str | None,
    ) -> str | None:
        stage = failed_stage or ""
        if stage == "entrance":
            return proposal.context_operation_ids[0]
        if stage == "R1_absorption":
            return proposal.context_operation_ids[1]
        if stage.startswith("context:"):
            return proposal.context_operation_ids[int(stage.split(":")[1])]
        if stage.startswith("macro:"):
            return proposal.macro_operation_ids[int(stage.split(":")[1])]
        if stage == "chart":
            return proposal.chart_item_id
        return None

    t_operation_ids = {
        row.operation_id for row in foundation.interface_atlas.t_minus_producers
    }

    def literal_cut_kind(proposal: object, replay: object) -> str:
        stage = replay.failed_stage or ""
        if proposal.template == "B":
            operation = failed_operation(proposal, stage)
            if stage.startswith("context:"):
                return ("T_minus_entrance"
                        if operation in t_operation_ids
                        else "clean_R2_plus_supplier")
            return "T_minus_R2_plus_joint_context"
        if stage == "entrance":
            return ("A_plus_entrance"
                    if proposal.entrance_kind == "direct_A"
                    else "T_minus_entrance")
        if stage == "R1_absorption":
            return "R1_minus_absorption"
        return "signed_K4_or_X_chart_context"

    def cut_groups(values: Sequence[object]) -> tuple[dict[str, object], ...]:
        grouped: dict[tuple[str, str, tuple[str, ...]], list[object]] = {}
        for replay in values:
            proposal = proposal_by_id[replay.proposal_id]
            operation = failed_operation(proposal, replay.failed_stage)
            _require(operation is not None
                     and replay.missing_required_witness_ids,
                     "co-minimal cut lacks a literal failed operation")
            key = (
                literal_cut_kind(proposal, replay), operation,
                replay.missing_required_witness_ids,
            )
            grouped.setdefault(key, []).append(replay)
        result = []
        for (kind, operation, witnesses), members in sorted(grouped.items()):
            embeddings = Multiset(
                (
                    proposal_by_id[row.proposal_id].template,
                    proposal_by_id[row.proposal_id].entrance_kind,
                    str(row.failed_stage),
                ) for row in members
            )
            payload: dict[str, object] = {
                "schema": "plan22_co_minimal_literal_cut_v1",
                "kind": kind,
                "operation_id": operation,
                "witness_ids": list(witnesses),
                "proposal_count": len(members),
                "proposal_ids": sorted(row.proposal_id for row in members),
                "embeddings": [
                    {
                        "template": template,
                        "entrance_kind": entrance_kind,
                        "failed_stage": failed_stage,
                        "proposal_count": count,
                    }
                    for (template, entrance_kind, failed_stage), count
                    in sorted(embeddings.items())
                ],
            }
            result.append({**payload, "cut_id": stable_digest(payload)})
        return tuple(result)

    strict = tuple(row for row in replays if row.strict_old_v_repair)
    expected_decision: str
    expected_selected = None
    expected_route_score = None
    expected_route_ties: tuple[str, ...] = ()
    expected_cut: tuple[str, ...] = ()
    expected_cut_kind = None
    expected_cut_proposal_id = None
    expected_cut_operation_id = None
    expected_cut_score = None
    expected_cut_ties: tuple[str, ...] = ()
    expected_cut_groups: tuple[dict[str, object], ...] = ()
    expected_selected_cut_group_id = None
    if campaign.cursor is not None:
        expected_decision = "H_resume_inclusive_cursor"
    elif strict:
        groups = (
            ("A_closed_M3_weight_at_most_23", tuple(
                row for row in strict
                if (row.result_weight or 10**9) <= 23
                and _independent_closed_m3_state(
                    replayed_finals[row.proposal_id]
                )
            )),
            ("B_strict_repair_weight_at_most_25", tuple(
                row for row in strict
                if not ((row.result_weight or 10**9) <= 23
                        and _independent_closed_m3_state(
                            replayed_finals[row.proposal_id]
                        ))
                and (row.result_weight or 10**9) <= 25
            )),
        )
        A_ids = {row.replay_id for row in groups[0][1]}
        B_ids = {row.replay_id for row in groups[1][1]}
        groups += (("C_strict_repair_weight_at_least_26", tuple(
            row for row in strict
            if row.replay_id not in A_ids | B_ids
        )),)
        expected_decision, population = next(
            (label, rows) for label, rows in groups if rows
        )
        expected_route_score = min(positive_score(row)
                                   for row in population)
        tied = tuple(sorted(
            (row for row in population
             if positive_score(row) == expected_route_score),
            key=lambda row: row.replay_id,
        ))
        expected_selected = tied[0]
        expected_route_ties = tuple(row.replay_id for row in tied)
    else:
        cuts = tuple(row for row in replays
                     if row.missing_required_witness_ids)
        if cuts:
            expected_cut_score = min(cut_score(row) for row in cuts)
            tied = tuple(row for row in cuts
                         if cut_score(row) == expected_cut_score)
            lane_priority = {"C": 0, "J": 0, "B": 1}
            best = min(tied, key=lambda row: (
                lane_priority[row.template], row.replay_id,
            ))
            expected_decision = (
                "E_T_or_clean_R2_prerequisite_cut"
                if best.template == "B"
                else "D_A_or_R1_absorption_prerequisite_cut"
            )
            expected_cut = best.missing_required_witness_ids
            expected_cut_proposal_id = best.proposal_id
            expected_cut_ties = tuple(sorted(
                row.proposal_id for row in tied
            ))
            expected_cut_groups = cut_groups(tied)
            expected_selected_cut_group_id = next(
                str(row["cut_id"]) for row in expected_cut_groups
                if best.proposal_id in row["proposal_ids"]
            )
            proposal = next(row for row in proposals
                            if row.proposal_id == best.proposal_id)
            if best.template == "B":
                if str(best.failed_stage).startswith("context:"):
                    position = int(str(best.failed_stage).rsplit(":", 1)[-1])
                    failed_operation = proposal.context_operation_ids[position]
                    t_ids = {
                        row.operation_id
                        for row in foundation.interface_atlas.t_minus_producers
                    }
                    expected_cut_kind = (
                        "T_minus_entrance"
                        if failed_operation in t_ids
                        else "clean_R2_plus_supplier"
                    )
                    expected_cut_operation_id = failed_operation
                else:
                    expected_cut_kind = "T_minus_R2_plus_joint_context"
            elif best.failed_stage == "entrance":
                expected_cut_kind = (
                    "A_plus_entrance"
                    if best.entrance_kind == "direct_A"
                    else "T_minus_entrance"
                )
                expected_cut_operation_id = proposal.context_operation_ids[0]
            elif best.failed_stage == "R1_absorption":
                expected_cut_kind = "R1_minus_absorption"
                expected_cut_operation_id = proposal.context_operation_ids[1]
            else:
                expected_cut_kind = "signed_K4_or_X_chart_context"
                if str(best.failed_stage).startswith("macro:"):
                    position = int(str(best.failed_stage).rsplit(":", 1)[-1])
                    expected_cut_operation_id = (
                        proposal.macro_operation_ids[position]
                    )
                elif best.failed_stage == "chart":
                    expected_cut_operation_id = proposal.chart_item_id
        elif (foundation.action_census.minimum_damage_rows
              and foundation.action_census
              .minimum_damage_authorizes_synthesis):
            expected_decision = "F_minimum_full_action_damage_cut"
            expected_cut_kind = "outside_k4_action_damage"
        else:
            expected_decision = "G_target_restricted_corner_relative_222"
            expected_cut_kind = "corner_relative_222_shell"

    selected = campaign.selected_route
    _require(
        campaign.decision == expected_decision
        and (None if selected is None else selected.replay_id)
        == (None if expected_selected is None
            else expected_selected.replay_id)
        and campaign.selected_route_score == expected_route_score
        and campaign.selected_route_tied_replay_ids == expected_route_ties
        and campaign.next_cut_witness_ids == expected_cut
        and campaign.selected_cut_kind == expected_cut_kind
        and campaign.selected_cut_proposal_id == expected_cut_proposal_id
        and campaign.selected_cut_operation_id
        == expected_cut_operation_id
        and campaign.selected_cut_score == expected_cut_score
        and campaign.selected_cut_tied_proposal_ids == expected_cut_ties
        and campaign.co_minimal_cut_groups == expected_cut_groups
        and campaign.selected_cut_group_id
        == expected_selected_cut_group_id
        and campaign.selected_cut_failed_stage == (
            None if expected_cut_proposal_id is None else next(
                row.failed_stage for row in replays
                if row.proposal_id == expected_cut_proposal_id
            )
        ),
        "campaign decision, scientific ties, or selected cut changed",
    )
    if selected is not None:
        _require(selected.final_state is not None
                 and selected.final_state.repair_count == 1
                 and selected.transitions[-1].step_kind == "repair"
                 and selected.transitions[-1].applied,
                 "selected route did not finish the named repair")
        before_repair = selected.transitions[-1].before
        _require(all(row.witness.column != 61_843
                     for row in before_repair.view.terms),
                 "selected route retained the repair collision port")
    minimum_action_ids = tuple(sorted(
        row.row_id for row in foundation.action_census.minimum_damage_rows
    ))
    campaign_payload = {
        "schema": "plan22_route_campaign_v1",
        "foundation_id": foundation.foundation_id,
        "proposal_ids": [row.proposal_id for row in proposals],
        "processed_proposal_ids": list(processed),
        "replay_ids": [row.replay_id for row in replays],
        "retained_state_key_ids": sorted(expected_retained),
        "outcome_counts": [list(row) for row in campaign.outcome_counts],
        "cursor_id": None if cursor is None else cursor.cursor_id,
        "selected_route_id": (
            None if selected is None else selected.replay_id
        ),
        "decision": expected_decision,
        "next_cut_witness_ids": list(expected_cut),
        "selected_cut_kind": expected_cut_kind,
        "selected_cut_proposal_id": expected_cut_proposal_id,
        "selected_cut_group_id": expected_selected_cut_group_id,
        "selected_cut_failed_stage": (
            None if expected_cut_proposal_id is None else next(
                row.failed_stage for row in replays
                if row.proposal_id == expected_cut_proposal_id
            )
        ),
        "selected_cut_score": (
            None if expected_cut_score is None else list(expected_cut_score)
        ),
        "selected_cut_tied_proposal_ids": list(expected_cut_ties),
        "co_minimal_literal_cuts": list(expected_cut_groups),
        "selected_route_score": (
            None if expected_route_score is None
            else list(expected_route_score)
        ),
        "selected_route_tied_replay_ids": list(expected_route_ties),
        "action_full_port_lift_count": len(
            foundation.action_census.full_port_lifts
        ),
        "action_minimum_damage_row_ids": list(minimum_action_ids),
        "maximum_proposals": campaign.maximum_proposals,
        "maximum_retained_states": campaign.maximum_retained_states,
        "maximum_context_operations": campaign.maximum_context_operations,
        "maximum_peak_weight": campaign.maximum_peak_weight,
    }
    _require(
        campaign.action_full_port_lift_count
        == len(foundation.action_census.full_port_lifts)
        and campaign.action_minimum_damage_row_ids == minimum_action_ids
        and campaign.campaign_id == stable_digest(campaign_payload),
        "campaign identity or inherited action controls changed",
    )
    report: dict[str, object] = {
        "kind": "plan22_independent_route_campaign",
        "status": "passed",
        "complete": campaign.complete,
        "proposal_count": len(proposals),
        "processed_proposal_count": len(processed),
        "retained_state_count": len(campaign.retained_states),
        "strict_repair_count": len(strict),
        "template_counts": dict(sorted(expected_template_counts.items())),
        "independent_outcome_counts": dict(sorted(
            independent_outcomes.items()
        )),
        "exact_transition_effect_count": checked_effect_count,
        "selected_route_id": None if selected is None else selected.replay_id,
        "decision": campaign.decision,
        "selected_cut_kind": campaign.selected_cut_kind,
        "selected_cut_proposal_id": campaign.selected_cut_proposal_id,
        "selected_cut_operation_id": campaign.selected_cut_operation_id,
        "selected_cut_score": (
            None if campaign.selected_cut_score is None
            else list(campaign.selected_cut_score)
        ),
        "selected_cut_scientific_tie_count": len(
            campaign.selected_cut_tied_proposal_ids
        ),
        "co_minimal_literal_cut_count": len(expected_cut_groups),
        "co_minimal_literal_cut_embedding_count": sum(
            len(row["embeddings"]) for row in expected_cut_groups
        ),
        "cursor": None if campaign.cursor is None else campaign.cursor.to_data(),
        "raw_open_presentation_promoted": False,
        "termkey_only_match_promoted": False,
        "live_R1_at_repair_accepted": False,
    }
    report["control_sha256"] = stable_digest(report)
    return report


def apoly_report(
    *, interface_atlas: object, action_census: object,
    context_foundation: object, route_campaign: object,
    environment_before: Mapping[str, object],
) -> dict[str, object]:
    """Run every independent finite check and compare read-only snapshots."""

    from plan22_environment import (
        compare_environment_snapshots, environment_snapshot,
    )

    interface = independent_interface_report(interface_atlas)
    action = independent_action_report(action_census)
    campaign = independent_campaign_report(context_foundation, route_campaign)
    environment_after = environment_snapshot()
    environment = compare_environment_snapshots(
        dict(environment_before), environment_after,
    )
    _require(environment["setup_binding_unchanged"]
             and environment["apoly_environment_unchanged"],
             "shared setup or apoly package inventory changed")
    report: dict[str, object] = {
        "kind": "plan22_independent_apoly_acceptance",
        "status": "passed",
        "interface": interface,
        "action_census": action,
        "route_campaign": campaign,
        "environment": environment,
        "neighbor_repository_writes": False,
        "environment_install_or_upgrade_performed": False,
    }
    report["acceptance_sha256"] = stable_digest(report)
    return report


__all__ = [
    "Plan22ApolyCheckError", "_acted_factors", "_acted_witness_matches",
    "_factor_maps",
    "_mm_target_preserved", "apoly_report", "independent_action_report",
    "independent_campaign_report", "independent_interface_report",
]
