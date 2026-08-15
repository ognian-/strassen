#!/usr/bin/env python3
"""Independent exact-arithmetic checks for Plan 23.

The checker starts from the named Plan-21 source, the raw 30,980 Z1/Z2
equalities, and the raw local U2 atom table.  It deliberately does not import
the Plan-23 cut, synthesis, search, ranking, or decision producers.  Stable
IDs are recomputed only after the corresponding literal mathematics has been
reconstructed.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations, product
from typing import Iterable, Mapping, Sequence

from plan17_records import TermWitness
from u3_branch import stable_digest


_EXPECTED_MANIFEST_SCHEMA_VERSION = 1
_EXPECTED_MANIFEST_SOURCE_FUTURE_ID = (
    "00073c6b5abf48f49c978f01c16454c8e873d2a84ece326856a335e271f4d29a"
)
_EXPECTED_MANIFEST_APOLY_COMMAND = (
    "/home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly "
    "python -B -m unittest -v test_plan23_apoly.py"
)
_EXPECTED_MANIFEST_STRUCTURAL_DOMAIN = {
    "A_entrance_cuts": 7,
    "pairwise_A_star_relations": 21,
    "hole_contracts": 112,
    "relation_weight": 3,
    "new_relations_per_route": 1,
    "existing_connectors_per_route": 1,
}
_EXPECTED_MANIFEST_RESOURCE_CEILINGS = {
    "support_rows": 24_000,
    "retained_incident_supports": 2_000,
    "signing_candidates": 250_000,
    "source_ready_supplier_arm_pairs": 10_000,
    "supplier_route_attempts": 160_000,
    "peak_live_weight": 32,
    "serialized_output_bytes": 1 << 30,
}
_EXPECTED_MANIFEST_EXCLUSIONS = (
    "weight4_relation_generation",
    "second_new_atom_composition",
    "same_shell_BFS",
    "unrestricted_221_211_111_shells",
    "native_U3_kernel_completeness",
    "post_hit_H_root_saturation",
    "rank23_absence",
    "generation_connectivity_confluence_or_optimality",
)


def _expected_manifest_payload() -> dict[str, object]:
    """Return the checker-owned, exact bounded experiment contract."""

    return {
        "kind": "plan23_manifest_report",
        "schema_version": _EXPECTED_MANIFEST_SCHEMA_VERSION,
        "status": "frozen_bounded_scope",
        "active_source_future_id": _EXPECTED_MANIFEST_SOURCE_FUTURE_ID,
        "structural_domain": dict(_EXPECTED_MANIFEST_STRUCTURAL_DOMAIN),
        "resource_ceilings": dict(_EXPECTED_MANIFEST_RESOURCE_CEILINGS),
        "excluded": list(_EXPECTED_MANIFEST_EXCLUSIONS),
        "apoly": {
            "command": _EXPECTED_MANIFEST_APOLY_COMMAND,
            "mode": "read_only_independent_checker",
            "neighbor_repository_writes_allowed": False,
        },
        "producer_started": False,
    }


class Plan23ApolyCheckError(ValueError):
    """An independently reconstructed Plan-23 claim disagreed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan23ApolyCheckError(message)


def _mapping(value: object, label: str) -> Mapping[str, object]:
    _require(isinstance(value, Mapping), f"{label} is not a mapping")
    return value


def _valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _bound_digest(
    value: Mapping[str, object], key: str, label: str,
) -> None:
    supplied = value.get(key)
    _require(_valid_id(supplied), f"{label} digest is malformed")
    payload = {name: row for name, row in value.items() if name != key}
    _require(supplied == stable_digest(payload),
             f"{label} digest does not bind its payload")


Sparse = tuple[tuple[int, int], ...]


def _add_sparse(*values: Sequence[tuple[int, int]]) -> Sparse:
    coefficients: dict[int, int] = {}
    for rows in values:
        for cell, coefficient in rows:
            coefficients[int(cell)] = (
                coefficients.get(int(cell), 0) + int(coefficient)
            )
    return tuple(sorted(
        (cell, coefficient) for cell, coefficient in coefficients.items()
        if coefficient
    ))


def _negate_sparse(value: Sequence[tuple[int, int]]) -> Sparse:
    return tuple((int(cell), -int(coefficient))
                 for cell, coefficient in value)


def _term_sum(values: Iterable[TermWitness]) -> Sparse:
    return _add_sparse(*(row.entries for row in values))


def _zero_sides(
    required: Sequence[TermWitness], produced: Sequence[TermWitness],
) -> bool:
    return not _add_sparse(
        _term_sum(produced), _negate_sparse(_term_sum(required)),
    )


def _full_class_payload(value: TermWitness) -> dict[str, object]:
    _require(type(value) is TermWitness,
             "full-witness identity needs literal factors")
    leading = tuple(next(coefficient for coefficient in factor if coefficient)
                    for factor in value.factors)
    _require(set(leading) <= {-1, 1},
             "full-witness factor gauge is not integral-unit")
    canonical = tuple(
        tuple(sign * coefficient for coefficient in factor)
        for sign, factor in zip(leading, value.factors, strict=True)
    )
    return {
        "column": value.column,
        "entries": [list(row) for row in value.entries],
        "tensor_sign": leading[0] * leading[1] * leading[2],
        "canonical_factors": [list(row) for row in canonical],
    }


def _full_class_id(value: TermWitness) -> str:
    return stable_digest({
        "schema": "plan21_signed_k4_witness_class_v1",
        "witness_class": _full_class_payload(value),
    })


def _witness_sort_key(value: TermWitness) -> tuple[object, ...]:
    return value.term_key, _full_class_id(value), value.term_sha256


def _operation_sides(
    value: object,
) -> tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    from u3_plan22_context import literal_context_operation

    literal = literal_context_operation(value)
    required = tuple(literal.required_terms)
    produced = tuple(literal.produced_terms)
    _require(
        required == tuple(sorted(required, key=_witness_sort_key))
        and produced == tuple(sorted(produced, key=_witness_sort_key)),
        "literal operation sides are not canonical",
    )
    return required, produced


def _operation_id(value: object) -> str:
    for name in ("operation_id", "directed_id", "normal_form_id"):
        identifier = getattr(value, name, None)
        if _valid_id(identifier):
            return identifier
    required, produced = _operation_sides(value)
    return stable_digest({
        "schema": "plan23_symbolic_operation_identity_v1",
        "required": [row.to_data() for row in required],
        "produced": [row.to_data() for row in produced],
    })


def _item_id(value: object) -> str:
    for name in ("item_id", "chart_item_id", "abstract_item_id"):
        identifier = getattr(value, name, None)
        if _valid_id(identifier):
            return identifier
    raise Plan23ApolyCheckError("one-hole chart has no exact identity")


def _coordinate_source(value: object) -> object:
    view = getattr(value, "view", None)
    if view is None:
        return value
    return getattr(view, "coordinate_state", view)


@dataclass(frozen=True, slots=True)
class IndependentCut:
    cut_id: str
    operation_id: str
    operation: object
    missing_witness: TermWitness
    source_present: tuple[object, ...]
    a_plus_witness: TermWitness
    visible_cooutputs: tuple[TermWitness, ...]


def _cancel_common_witness_multiset(
    left: Sequence[TermWitness], right: Sequence[TermWitness],
) -> tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    """Independently cancel equal full-witness classes with multiplicity."""

    def buckets(
        values: Sequence[TermWitness],
    ) -> dict[str, list[TermWitness]]:
        output: dict[str, list[TermWitness]] = {}
        for witness in values:
            output.setdefault(_full_class_id(witness), []).append(witness)
        for witnesses in output.values():
            witnesses.sort(key=_witness_sort_key)
        return output

    left_by_class = buckets(left)
    right_by_class = buckets(right)
    left_residual: list[TermWitness] = []
    right_residual: list[TermWitness] = []
    for witness_class in sorted(set(left_by_class) | set(right_by_class)):
        left_rows = left_by_class.get(witness_class, [])
        right_rows = right_by_class.get(witness_class, [])
        canceled = min(len(left_rows), len(right_rows))
        left_residual.extend(left_rows[canceled:])
        right_residual.extend(right_rows[canceled:])
    return (
        tuple(sorted(left_residual, key=_witness_sort_key)),
        tuple(sorted(right_residual, key=_witness_sort_key)),
    )


IndependentSignedClassCounter = tuple[tuple[str, int], ...]


def _independent_signed_class_counter(
    positive: Sequence[TermWitness], negative: Sequence[TermWitness],
) -> IndependentSignedClassCounter:
    values: Counter[str] = Counter(_full_class_id(row) for row in positive)
    values.subtract(_full_class_id(row) for row in negative)
    return tuple(sorted((key, value) for key, value in values.items() if value))


def _independent_add_class_counters(
    *values: IndependentSignedClassCounter,
) -> IndependentSignedClassCounter:
    result: Counter[str] = Counter()
    for rows in values:
        result.update(dict(rows))
    return tuple(sorted((key, value) for key, value in result.items() if value))


def _independent_negate_class_counter(
    value: IndependentSignedClassCounter,
) -> IndependentSignedClassCounter:
    return tuple((key, -coefficient) for key, coefficient in value)


def _independent_counter_digest(value: IndependentSignedClassCounter) -> str:
    return stable_digest({
        "schema": "plan23_signed_full_witness_counter_v1",
        "signed_counter": [[key, coefficient] for key, coefficient in value],
    })


def _independent_counter_tensor_image(
    value: IndependentSignedClassCounter,
    representatives: Mapping[str, TermWitness],
) -> tuple[tuple[int, int], ...]:
    coefficients: Counter[int] = Counter()
    for witness_class, multiplicity in value:
        _require(witness_class in representatives,
                 "independent potential lost a literal representative")
        for cell, coefficient in representatives[witness_class].entries:
            coefficients[cell] += multiplicity * coefficient
    return tuple(sorted(
        (cell, coefficient) for cell, coefficient in coefficients.items()
        if coefficient
    ))


def _independent_potential_cocycle_summary(
    cuts: Sequence[IndependentCut],
) -> dict[str, object]:
    """Rebuild the seven potentials without Plan-23 cut helpers."""

    ordered = tuple(sorted(cuts, key=lambda row: row.cut_id))
    _require(len(ordered) == len({row.cut_id for row in ordered}) == 7,
             "independent cocycle needs seven cuts")
    common_a_class = _full_class_id(ordered[0].a_plus_witness)
    common_image = ordered[0].a_plus_witness.entries
    potential_rows = []
    potentials: dict[str, IndependentSignedClassCounter] = {}
    for cut in ordered:
        _require(
            _full_class_id(cut.a_plus_witness) == common_a_class
            and cut.a_plus_witness.entries == common_image,
            "independent potentials do not share A+",
        )
        required = tuple(getattr(cut.operation, "required_terms"))
        representatives: dict[str, TermWitness] = {}
        for witness in required + cut.visible_cooutputs:
            witness_class = _full_class_id(witness)
            old = representatives.setdefault(witness_class, witness)
            _require(old.entries == witness.entries,
                     "independent class representatives disagree")
        counter = _independent_signed_class_counter(
            required, cut.visible_cooutputs,
        )
        image = _independent_counter_tensor_image(counter, representatives)
        _require(image == common_image,
                 "independent arm potential does not replay to A+")
        payload = {
            "schema": "plan23_A_cut_potential_counter_v1",
            "cut_id": cut.cut_id,
            "signed_counter": [[key, coefficient]
                               for key, coefficient in counter],
            "tensor_image_sha256": stable_digest({
                "schema": "plan23_A_cut_potential_tensor_image_v1",
                "entries": [list(row) for row in image],
            }),
        }
        potential_rows.append({
            **payload, "counter_row_sha256": stable_digest(payload),
        })
        potentials[cut.cut_id] = counter

    edge_rows = []
    edge_by_pair: dict[tuple[str, str], dict[str, object]] = {}
    for left, right in combinations(tuple(potentials), 2):
        counter = _independent_add_class_counters(
            potentials[left],
            _independent_negate_class_counter(potentials[right]),
        )
        payload = {
            "schema": "plan23_A_potential_difference_v1",
            "cut_ids": [left, right],
            "signed_counter": [[key, coefficient]
                               for key, coefficient in counter],
        }
        row = {**payload, "counter_row_sha256": stable_digest(payload)}
        edge_rows.append(row)
        edge_by_pair[(left, right)] = row

    triangle_rows = []
    for left, middle, right in combinations(tuple(potentials), 3):
        ij = edge_by_pair[(left, middle)]
        jk = edge_by_pair[(middle, right)]
        ik = edge_by_pair[(left, right)]
        ij_counter = tuple((str(key), int(coefficient))
                           for key, coefficient in ij["signed_counter"])
        jk_counter = tuple((str(key), int(coefficient))
                           for key, coefficient in jk["signed_counter"])
        ik_counter = tuple((str(key), int(coefficient))
                           for key, coefficient in ik["signed_counter"])
        composed = _independent_add_class_counters(ij_counter, jk_counter)
        _require(composed == ik_counter,
                 "independent triangle cocycle changed")
        payload = {
            "schema": "plan23_A_potential_triangle_v1",
            "cut_ids": [left, middle, right],
            "edge_counter_row_sha256s": [
                ij["counter_row_sha256"], jk["counter_row_sha256"],
                ik["counter_row_sha256"],
            ],
            "composed_counter_sha256": _independent_counter_digest(composed),
            "direct_counter_sha256": _independent_counter_digest(ik_counter),
            "counter_identity": True,
        }
        triangle_rows.append({
            **payload, "triangle_id": stable_digest(payload),
        })
    _require(len(edge_rows) == 21 and len(triangle_rows) == 35,
             "independent cocycle lost an edge or triangle")
    return {
        "potential_common_A_witness_class_id": common_a_class,
        "potential_counter_count": len(potential_rows),
        "potential_difference_count": len(edge_rows),
        "triangle_cocycle_count": len(triangle_rows),
        "potential_counter_rows": potential_rows,
        "potential_counter_rows_sha256": stable_digest(potential_rows),
        "potential_difference_rows_sha256": stable_digest(edge_rows),
        "triangle_cocycle_rows": triangle_rows,
        "triangle_cocycle_rows_sha256": stable_digest(triangle_rows),
    }


def _full_witness_closure(
    operations: Sequence[object], source: Sequence[object],
) -> frozenset[str]:
    fixed = {_full_class_id(row.witness) for row in source}
    changed = True
    while changed:
        changed = False
        for operation in operations:
            required = tuple(getattr(operation, "required_terms"))
            if not all(_full_class_id(row) in fixed for row in required):
                continue
            for produced in tuple(getattr(operation, "produced_terms")):
                identity = _full_class_id(produced)
                if identity not in fixed:
                    fixed.add(identity)
                    changed = True
    return frozenset(fixed)


def _independent_alternate_a_plus_witness(interface: object) -> TermWitness:
    """Reconstruct the pinned A+ role from the signed-K4 object itself.

    The named Plan-21 ``bindings.A`` is the *base-sector* A edge.  Plan 23's
    seven entrances instead land at the alternate flat sector's A+ edge.
    These have the same support column but distinct full-factor classes, so a
    TermKey- or column-level lookup silently selects the wrong finite cut.
    """

    context = getattr(interface, "signed_k4_context", None)
    _require(context is not None,
             "interface omitted the signed-K4 context")
    alternates = tuple(
        row for row in tuple(getattr(context, "flat_sectors", ()))
        if getattr(row, "pinned_label", None) == "alternate"
    )
    _require(len(alternates) == 1,
             "signed K4 lost its unique alternate flat sector")
    sign_rows = tuple(getattr(alternates[0], "edge_signs", ()))
    signs = dict(sign_rows)
    _require(len(sign_rows) == len(signs) and signs.get("A") == 1,
             "alternate flat sector no longer pins the A+ edge")

    a_edges = tuple(
        row for row in tuple(getattr(context, "edges", ()))
        if getattr(row, "role", None) == "A"
    )
    _require(len(a_edges) == 1,
             "signed K4 lost its unique A edge")
    candidates = tuple(
        witness
        for edge_sign, witness
        in tuple(getattr(a_edges[0], "signed_witnesses", ()))
        if edge_sign == signs["A"]
    )
    _require(len(candidates) == 1 and type(candidates[0]) is TermWitness,
             "alternate flat sector has no unique literal A+ witness")
    witness = candidates[0]

    exposed = getattr(interface, "witness_for")("A_plus")
    _require(
        type(exposed) is TermWitness and exposed == witness,
        "interface A_plus role disagrees with the raw alternate signed-K4 edge",
    )
    return witness


def _independent_raw_a_entrances(
    *, operations: Sequence[object], source_by_class: Mapping[str, object],
    target_class: str,
) -> tuple[
    int,
    tuple[tuple[object, TermWitness, tuple[object, ...], TermWitness,
                tuple[TermWitness, ...]], ...],
    tuple[tuple[tuple[int, int], int], ...],
]:
    """Scan the raw Z2 rows for exact one-hole entrances to one A class."""

    raw = []
    producer_count = 0
    shape_histogram: Counter[tuple[int, int]] = Counter()
    for operation in operations:
        required = tuple(getattr(operation, "required_terms"))
        produced = tuple(getattr(operation, "produced_terms"))
        a_outputs = tuple(
            row for row in produced if _full_class_id(row) == target_class
        )
        if not a_outputs:
            continue
        _require(len(a_outputs) == 1,
                 "raw A producer has an ambiguous A-class output")
        producer_count += 1
        missing = tuple(
            row for row in required
            if _full_class_id(row) not in source_by_class
        )
        shape_histogram[(len(missing), len(produced))] += 1
        if len(missing) != 1:
            continue
        _require(_zero_sides(required, produced),
                 "raw A producer is not a coefficientwise equality")
        present = tuple(sorted((
            source_by_class[_full_class_id(row)] for row in required
            if _full_class_id(row) in source_by_class
        ), key=lambda row: _witness_sort_key(row.witness)))
        _require(len(present) + 1 == len(required),
                 "A entrance did not have exactly one literal hole")
        visible_cooutputs = tuple(
            row for row in produced if row != a_outputs[0]
        )
        raw.append((
            operation, missing[0], present, a_outputs[0], visible_cooutputs,
        ))
    return (
        producer_count,
        tuple(sorted(raw, key=lambda row: row[0].operation_id)),
        tuple(sorted(shape_histogram.items())),
    )


def independent_cut_report(
    *, bindings: object, zero_closures: object, interface: object,
    foundation: object, producer: Mapping[str, object],
) -> tuple[dict[str, object], tuple[IndependentCut, ...]]:
    """Derive the literal seven-set without Plan-23 grouping code."""

    source_state = _coordinate_source(getattr(foundation, "source_state"))
    source = tuple(getattr(source_state, "terms"))
    operations = tuple(getattr(getattr(zero_closures, "z2"), "operations"))
    source_by_class = {
        _full_class_id(row.witness): row for row in source
    }
    _require(len(source) == len(source_by_class) == 25,
             "named source is not 25 distinct full witnesses")
    fixed = _full_witness_closure(operations, source)
    _require(len(fixed) == 726,
             "independent full-witness AND closure changed")
    target = _independent_alternate_a_plus_witness(interface)
    target_class = _full_class_id(target)
    named_base_class = _full_class_id(getattr(bindings, "A"))
    _require(target_class != named_base_class,
             "alternate A+ collapsed into the named base-sector A class")
    producer_count, raw, shape_histogram = _independent_raw_a_entrances(
        operations=operations, source_by_class=source_by_class,
        target_class=target_class,
    )
    _require(producer_count == 15 and len(raw) == 7,
             "raw alternate-A+-producer/source filter did not yield 15/7: "
             f"observed={producer_count}/{len(raw)}, "
             f"missing/output-shape-histogram={dict(shape_histogram)}")

    summaries = tuple(_mapping(row, "cut summary")
                      for row in producer.get("cut_summary_rows", ()))
    _require(len(summaries) == 7,
             "compact report omitted the observable seven-set")
    summary_by_operation = {str(row.get("operation_id")): row
                            for row in summaries}
    _require(len(summary_by_operation) == 7
             and set(summary_by_operation)
             == {row[0].operation_id for row in raw},
             "reported cut operations differ from raw reconstruction")
    cuts = []
    for operation, missing, present, a_output, cooutputs in raw:
        summary = summary_by_operation[operation.operation_id]
        cut_id = summary.get("cut_id")
        _require(
            _valid_id(cut_id)
            and summary.get("missing_witness_class_id")
            == _full_class_id(missing),
            "reported cut ID or missing full witness changed",
        )
        expected_cooutput_ids = [row.term_sha256 for row in cooutputs]
        _require(
            summary.get("A_plus_output_witness_id")
            == a_output.term_sha256
            and summary.get("A_plus_output_witness_class_id")
            == _full_class_id(a_output)
            and summary.get("visible_cooutput_count") == len(cooutputs)
            and summary.get("visible_cooutput_witness_ids")
            == expected_cooutput_ids,
            "compact cut report dropped or rewrote a visible cooutput",
        )
        cuts.append(IndependentCut(
            str(cut_id), operation.operation_id, operation, missing, present,
            a_output, cooutputs,
        ))
    cuts_tuple = tuple(sorted(cuts, key=lambda row: row.operation_id))

    pair_ids = []
    for left, right in combinations(cuts_tuple, 2):
        left_required = tuple(getattr(left.operation, "required_terms"))
        right_required = tuple(getattr(right.operation, "required_terms"))
        left_produced = tuple(getattr(left.operation, "produced_terms"))
        right_produced = tuple(getattr(right.operation, "produced_terms"))
        left_relative, right_relative = _cancel_common_witness_multiset(
            left_required + right_produced,
            right_required + left_produced,
        )
        _require(
            _term_sum(left_relative) == _term_sum(right_relative),
            "one A-star pair failed its literal 729-coordinate equality",
        )
        pair_ids.append(stable_digest({
            "schema": "plan23_independent_A_star_pair_v1",
            "operations": sorted((left.operation_id, right.operation_id)),
            "left": [row.to_data() for row in left_relative],
            "right": [row.to_data() for row in right_relative],
        }))
    r1_ids = tuple(sorted(row.operation_id
                          for row in getattr(interface, "r1_consumers")))
    chart_ids = tuple(sorted(_item_id(row)
                             for row in getattr(foundation,
                                                "one_hole_x_items")))
    _require(
        len(pair_ids) == 21 and len(r1_ids) == len(chart_ids) == 4
        and producer.get("cut_count") == 7
        and producer.get("pairwise_relation_count") == 21
        and producer.get("continuation_count") == 112,
        "reported seven-star structural census changed",
    )
    cooutput_histogram = dict(sorted(Counter(
        len(row.visible_cooutputs) for row in cuts_tuple
    ).items()))
    reported_histogram = producer.get("visible_cooutput_count_histogram")
    _require(
        reported_histogram
        == {str(count): multiplicity
            for count, multiplicity in cooutput_histogram.items()},
        "reported cooutput-count histogram differs from raw reconstruction",
    )
    cocycles = _independent_potential_cocycle_summary(cuts_tuple)
    cocycle_keys = (
        "potential_common_A_witness_class_id", "potential_counter_count",
        "potential_difference_count", "triangle_cocycle_count",
        "potential_counter_rows", "potential_counter_rows_sha256",
        "potential_difference_rows_sha256", "triangle_cocycle_rows",
        "triangle_cocycle_rows_sha256",
    )
    _require(
        all(producer.get(key) == cocycles[key] for key in cocycle_keys),
        "reported seven-potential triangle cocycle differs from raw cuts",
    )
    report = {
        "kind": "plan23_independent_cut_reconstruction",
        "status": "passed",
        "raw_A_producer_count": producer_count,
        "cut_count": len(cuts_tuple),
        "pairwise_relation_count": len(pair_ids),
        "continuation_count": len(cuts_tuple) * len(r1_ids) * len(chart_ids),
        "full_witness_fixed_count": len(fixed),
        "operation_ids": [row.operation_id for row in cuts_tuple],
        "A_plus_output_witness_ids": [
            row.a_plus_witness.term_sha256 for row in cuts_tuple
        ],
        "visible_cooutput_count_histogram": {
            str(count): multiplicity
            for count, multiplicity in cooutput_histogram.items()
        },
        "visible_cooutput_witness_ids": [
            [witness.term_sha256 for witness in row.visible_cooutputs]
            for row in cuts_tuple
        ],
        "potential_counter_count": cocycles["potential_counter_count"],
        "potential_difference_count": cocycles[
            "potential_difference_count"
        ],
        "triangle_cocycle_count": cocycles["triangle_cocycle_count"],
        "triangle_cocycle_rows_sha256": cocycles[
            "triangle_cocycle_rows_sha256"
        ],
        "missing_witness_class_ids": [
            _full_class_id(row.missing_witness) for row in cuts_tuple
        ],
        "pair_equations_sha256": stable_digest(sorted(pair_ids)),
        "termkey_only_match_promoted": False,
    }
    report["control_sha256"] = stable_digest(report)
    return report, cuts_tuple


@dataclass(frozen=True, slots=True)
class _Occurrence:
    witness: TermWitness
    owners: tuple[str, ...]
    origin: str


@dataclass(frozen=True, slots=True)
class IndependentContract:
    contract_id: str
    cut_id: str
    entrance_operation_id: str
    r1_consumer_operation_id: str
    chart_item_id: str
    suffix_compatible: bool
    status: str
    reason: str
    protected_source_witness_ids: tuple[str, ...]
    semantics: Mapping[str, object]
    payload: Mapping[str, object]


def _normalize_occurrences(
    values: Iterable[_Occurrence],
) -> tuple[tuple[_Occurrence, ...] | None, int]:
    by_column: dict[int, list[_Occurrence]] = {}
    for row in values:
        by_column.setdefault(row.witness.column, []).append(row)
    output = []
    canceled = 0
    for column in sorted(by_column):
        pending = list(by_column[column])
        while pending:
            left = pending.pop(0)
            opposite = next((
                index for index, right in enumerate(pending)
                if right.witness.entries == _negate_sparse(left.witness.entries)
            ), None)
            if opposite is not None:
                pending.pop(opposite)
                canceled += 1
                continue
            if pending:
                return None, canceled
            output.append(left)
    return tuple(sorted(output, key=lambda row: row.witness.term_key)), canceled


def _step(
    live: tuple[_Occurrence, ...], operation: object, kind: str,
) -> tuple[tuple[_Occurrence, ...], dict[str, object]]:
    from u3_anchor import fixed_anchor

    required, produced = _operation_sides(operation)
    operation_id = _operation_id(operation)
    required_ids = tuple(sorted(row.term_sha256 for row in required))
    produced_ids = tuple(sorted(row.term_sha256 for row in produced))

    def result(
        status: str, *, missing: Sequence[str] = (),
        gauge: Sequence[tuple[str, str]] = (),
        owners: Sequence[str] = (), canceled: int = 0,
        current: tuple[_Occurrence, ...] = live,
        frontier_weight: int | None = None,
    ) -> tuple[tuple[_Occurrence, ...], dict[str, object]]:
        return current, {
            "operation_id": operation_id, "kind": kind, "status": status,
            "required_witness_ids": list(required_ids),
            "produced_witness_ids": list(produced_ids),
            "missing_witness_ids": sorted(set(missing)),
            "gauge_resolutions": [list(row)
                                  for row in sorted(set(gauge))],
            "inherited_owners": sorted(set(owners)),
            "canceled_pair_count": canceled,
            "frontier_weight": (
                len(live) if frontier_weight is None else frontier_weight
            ),
            "live_weight": len(current),
            "live_columns": sorted({row.witness.column for row in current}),
        }

    if not _zero_sides(required, produced):
        return result("open_tensor_relation")
    by_key = {row.witness.term_key: row for row in live}
    missing = tuple(row for row in required if row.term_key not in by_key)
    if missing:
        status = ("required_exact_source_absent"
                  if len(missing) == len(required)
                  else "required_exact_source_partial")
        return result(status, missing=(row.term_sha256 for row in missing))
    selected = tuple(by_key[row.term_key] for row in required)
    mismatched = tuple(
        wanted for wanted, actual
        in zip(required, selected, strict=True)
        if (wanted != actual.witness
            and _full_class_id(wanted) != _full_class_id(actual.witness))
    )
    gauge = tuple(sorted(
        (wanted.term_sha256, actual.witness.term_sha256)
        for wanted, actual in zip(required, selected, strict=True)
        if wanted != actual.witness
        and _full_class_id(wanted) == _full_class_id(actual.witness)
    ))
    if mismatched:
        return result(
            "required_exact_source_signing_mismatch",
            missing=(row.term_sha256 for row in mismatched),
        )
    anchor = set(fixed_anchor().indices)
    if any(row.witness.column in anchor for row in selected):
        return result("sealed_anchor_consumption", gauge=gauge)
    owners = tuple(sorted({owner for row in selected for owner in row.owners}))
    selected_keys = {row.witness.term_key for row in selected}
    remaining = tuple(row for row in live
                      if row.witness.term_key not in selected_keys)
    additions = tuple(_Occurrence(
        row, owners, f"independent-formal-suffix:{kind}:{operation_id}",
    ) for row in produced)
    frontier_weight = len(remaining) + len(additions)
    if frontier_weight > 32:
        return result(
            "positive_expansion_frontier", owners=owners, gauge=gauge,
            frontier_weight=frontier_weight,
        )
    normalized, canceled = _normalize_occurrences(remaining + additions)
    if normalized is None:
        return result("repeated_support_column", owners=owners,
                      gauge=gauge, canceled=canceled,
                      frontier_weight=frontier_weight)
    return result("applied", owners=owners, gauge=gauge, canceled=canceled,
                  current=normalized,
                  frontier_weight=frontier_weight)


def _chart_resources(value: object) -> tuple[str, ...]:
    resources = tuple(
        resource
        for leaf in tuple(getattr(value, "leaf_resources", ()))
        for resource in tuple(getattr(leaf, "resource_ids", ()))
    )
    _require(len(resources) == len(set(resources)),
             "one-hole chart repeats a leaf resource")
    return tuple(sorted(resources))


def _compile_contract(
    cut: IndependentCut, r1: object, chart: object, foundation: object,
    bindings: object,
) -> IndependentContract:
    from u3_anchor import fixed_anchor
    from u3_plan22_context import REPAIR_COLLISION_COLUMN

    source = tuple(_Occurrence(
        row.witness, tuple(row.owners), str(row.origin),
    ) for row in foundation.source_state.view.terms)
    formal_owner = f"formal-hole:{cut.cut_id}"
    live, _ = _normalize_occurrences(source + (
        _Occurrence(cut.missing_witness, (formal_owner,), formal_owner),
    ))
    failure = None
    if live is None:
        live = source
        failure = "repeated_support_column"
    steps: list[dict[str, object]] = []
    peak = len(source) + 1
    initial_resources = _chart_resources(chart)
    resources = set(initial_resources)
    cooutput_ids = tuple(sorted(
        row.term_sha256 for row in cut.visible_cooutputs
    ))
    surviving_cooutput_ids: tuple[str, ...] = ()
    cooutput_fate = (
        "no_visible_cooutputs" if not cooutput_ids else "not_reached"
    )
    repair_clear = False
    sequence = (
        (cut.operation, "A_entrance"),
        (foundation.operation_by_id[
            foundation.direct_a_expansion_operation_id
        ], "A_expansion"),
        (r1.registry_object, "R1_consumer"),
        (chart.normal_form, "X_chart"),
        (foundation.operation_by_id[foundation.repair_operation_id], "repair"),
    )
    for operation, kind in sequence:
        if failure is not None:
            break
        if kind == "repair":
            repair_clear = REPAIR_COLLISION_COLUMN not in {
                row.witness.column for row in live
            }
            if not repair_clear:
                failure = "repair_collision_column_live"
                break
        live, step = _step(live, operation, kind)
        steps.append(step)
        peak = max(
            peak, int(step["frontier_weight"]), int(step["live_weight"]),
        )
        if kind == "A_entrance":
            if step["status"] == "applied":
                surviving_cooutput_ids = tuple(sorted(
                    row.witness.term_sha256 for row in live
                    if row.witness.term_sha256 in set(cooutput_ids)
                ))
                if not cooutput_ids:
                    cooutput_fate = "no_visible_cooutputs"
                elif len(surviving_cooutput_ids) == len(cooutput_ids):
                    cooutput_fate = "all_survive"
                elif surviving_cooutput_ids:
                    cooutput_fate = "partially_canceled"
                else:
                    cooutput_fate = "all_canceled"
            elif step["status"] == "repeated_support_column":
                cooutput_fate = "support_collision"
            else:
                cooutput_fate = "entrance_failed"
        if kind == "X_chart" and step["status"] == "applied":
            resources.clear()
        if step["status"] != "applied":
            failure = str(step["status"])

    wanted_m = getattr(bindings, "m")
    source_m = tuple(row for row in source
                     if row.witness.term_key == wanted_m.term_key)
    _require(len(source_m) == 1 and source_m[0].witness == wanted_m,
             "named source lost protected m")
    final_m = tuple(row for row in live
                    if row.witness.term_key == wanted_m.term_key)
    m_preserved = (
        len(final_m) == 1
        and (final_m[0].witness, final_m[0].owners)
        == (source_m[0].witness, source_m[0].owners)
    )
    anchor_columns = set(fixed_anchor().indices)
    source_anchor = {
        row.witness.column: (row.witness, row.owners)
        for row in source if row.witness.column in anchor_columns
    }
    final_anchor = {
        row.witness.column: (row.witness, row.owners)
        for row in live if row.witness.column in anchor_columns
    }
    anchor_preserved = source_anchor == final_anchor
    if failure is None and resources:
        failure = "resource_mismatch"
    if failure is None and not m_preserved:
        failure = "protected_m_owner_changed"
    if failure is None and not anchor_preserved:
        failure = "sealed_anchor_changed"
    status = "suffix_compatible" if failure is None else "suffix_incompatible"
    reason = "all_symbolic_suffix_steps_apply" if failure is None else failure
    protected_ids = tuple(sorted({
        row.witness.term_sha256 for row in source
        if any(row.witness.term_sha256 in step["required_witness_ids"]
               for step in steps)
    }))
    protected_columns = tuple(sorted({
        row.witness.column for row in source
        if row.witness.term_sha256 in set(protected_ids)
    }))
    forbidden_columns = tuple(sorted(
        set(protected_columns) | anchor_columns | {REPAIR_COLLISION_COLUMN}
    ))
    source_view = foundation.source_state.view
    boundary_entries = tuple(getattr(source_view, "boundary_entries", ()))
    goal_pairs = tuple(getattr(source_view, "goal_pairs", ()))
    from u3_plan18_cover import defect_profile

    final_v = tuple(defect_profile(
        tuple(row.witness for row in live),
        boundary_entries=boundary_entries,
    ).v_cells)
    old_v = tuple(source_view.profile.v_cells)
    semantics_payload = {
        "schema": "plan23_hole_contract_semantics_v1",
        "source_boundary_entries": [list(row) for row in boundary_entries],
        "final_boundary_entries": [list(row) for row in boundary_entries],
        "source_goal_pairs": [list(row) for row in goal_pairs],
        "final_goal_pairs": [list(row) for row in goal_pairs],
        "initial_resource_ids": list(initial_resources),
        "consumed_resource_ids": sorted(
            set(initial_resources) - resources
        ),
        "remaining_resource_ids": sorted(resources),
        "allowed_supplier_source_witness_ids": sorted(
            row.witness.term_sha256 for row in source
            if row.witness.term_sha256 not in set(protected_ids)
            and row.witness.column not in set(forbidden_columns)
            and row.witness.term_key != wanted_m.term_key
        ),
        "required_supplier_output_witness_id": (
            cut.missing_witness.term_sha256
        ),
        "extra_output_policy": (
            "retain_literal_outputs_and_reject_support_collisions"
        ),
        "predicted_final_v_cells": list(final_v),
        "predicted_repaired_old_v_cells": sorted(
            set(old_v) - set(final_v)
        ),
        "predicted_new_v_cells": sorted(set(final_v) - set(old_v)),
    }
    semantics = {
        **semantics_payload,
        "semantics_id": stable_digest(semantics_payload),
    }
    chart_id = _item_id(chart)
    r1_id = _operation_id(r1.registry_object)
    payload = {
        "schema": "plan23_hole_contract_v1",
        "cut_id": cut.cut_id,
        "entrance_operation_id": cut.operation_id,
        "missing_witness_id": cut.missing_witness.term_sha256,
        "missing_witness_class_id": _full_class_id(cut.missing_witness),
        "r1_consumer_operation_id": r1_id,
        "chart_item_id": chart_id,
        "chart_resource_ids": list(_chart_resources(chart)),
        "repair_operation_id": foundation.repair_operation_id,
        "entrance_cooutput_witness_ids": list(cooutput_ids),
        "entrance_surviving_cooutput_witness_ids": list(
            surviving_cooutput_ids
        ),
        "entrance_cooutput_fate": cooutput_fate,
        "status": status, "reason": reason,
        "protected_source_witness_ids": list(protected_ids),
        "protected_source_columns": list(protected_columns),
        "forbidden_supplier_columns": list(forbidden_columns),
        "formal_hole_owner": formal_owner,
        "steps": steps, "peak_weight": peak,
        "final_live_witness_ids": sorted(
            row.witness.term_sha256 for row in live
        ),
        "final_live_columns": sorted(row.witness.column for row in live),
        "protected_m_preserved": m_preserved,
        "sealed_anchor_preserved": anchor_preserved,
        "repair_collision_clear": repair_clear,
        "exact_zero_step_count": sum(
            step["status"] == "applied" for step in steps
        ),
        "semantics": semantics,
    }
    contract_id = stable_digest(payload)
    return IndependentContract(
        contract_id, cut.cut_id, cut.operation_id, r1_id, chart_id,
        status == "suffix_compatible", status, str(reason), protected_ids,
        semantics, payload,
    )


def independent_contract_report(
    *, cuts: Sequence[IndependentCut], foundation: object,
    bindings: object, producer: Mapping[str, object],
) -> tuple[dict[str, object], tuple[IndependentContract, ...]]:
    r1_rows = tuple(sorted(
        foundation.interface_atlas.r1_consumers,
        key=lambda row: row.operation_id,
    ))
    charts = tuple(sorted(foundation.one_hole_x_items, key=_item_id))
    contracts = tuple(sorted((
        _compile_contract(cut, r1, chart, foundation, bindings)
        for cut, r1, chart in product(cuts, r1_rows, charts)
    ), key=lambda row: row.contract_id))
    _require(
        len(contracts) == 112
        and len({row.contract_id for row in contracts}) == 112
        and all(_zero_sides(*_operation_sides(operation))
                for operation in (
                    *(row.operation for row in cuts),
                    *(row.registry_object for row in r1_rows),
                    *(row.normal_form for row in charts),
                    foundation.operation_by_id[
                        foundation.direct_a_expansion_operation_id
                    ],
                    foundation.operation_by_id[foundation.repair_operation_id],
                )),
        "independent 112-domain contains a missing or nonzero suffix",
    )
    summaries = tuple(_mapping(row, "contract summary")
                      for row in producer.get("contract_summary_rows", ()))

    def failure_stage(row: IndependentContract) -> str | None:
        for step in row.payload["steps"]:
            if step["status"] != "applied":
                return str(step["kind"])
        if row.suffix_compatible:
            return None
        if not row.payload["steps"]:
            return "formal_hole_initialization"
        if row.reason == "repair_collision_column_live":
            return "repair"
        return "postcondition"

    expected_summaries = tuple({
        "contract_id": row.contract_id,
        "cut_id": row.cut_id,
        "entrance_operation_id": row.entrance_operation_id,
        "R1_consumer_operation_id": row.r1_consumer_operation_id,
        "chart_item_id": row.chart_item_id,
        "status": row.status, "reason": row.reason,
        "failure_stage": failure_stage(row),
        "suffix_compatible": row.suffix_compatible,
        "entrance_cooutput_count": len(
            row.payload["entrance_cooutput_witness_ids"]
        ),
        "entrance_cooutput_witness_ids": list(
            row.payload["entrance_cooutput_witness_ids"]
        ),
        "entrance_surviving_cooutput_witness_ids": list(
            row.payload["entrance_surviving_cooutput_witness_ids"]
        ),
        "entrance_cooutput_fate": row.payload[
            "entrance_cooutput_fate"
        ],
        "peak_weight": row.payload["peak_weight"],
        "semantics_id": row.semantics["semantics_id"],
        "boundary_preserved": True,
        "goal_pairs_preserved": True,
        "remaining_resource_count": len(
            row.semantics["remaining_resource_ids"]
        ),
        "predicted_repaired_old_V_count": len(
            row.semantics["predicted_repaired_old_v_cells"]
        ),
        "predicted_new_V_count": len(
            row.semantics["predicted_new_v_cells"]
        ),
        "gauge_resolution_count": sum(
            len(step["gauge_resolutions"])
            for step in row.payload["steps"]
        ),
    } for row in contracts)
    _require(summaries == expected_summaries,
             "reported contract rows differ from independent symbolic replay")
    statuses = dict(sorted(Counter(row.status for row in contracts).items()))
    reasons = dict(sorted(Counter(row.reason for row in contracts).items()))
    _require(
        producer.get("contract_count") == 112
        and producer.get("cut_count") == 7
        and producer.get("r1_consumer_count") == 4
        and producer.get("one_hole_chart_count") == 4
        and producer.get("status_histogram") == statuses
        and producer.get("reason_histogram") == reasons
        and producer.get("all_holes_remain_formal") is True,
        "reported contract census or formal-hole boundary changed",
    )
    atlas_payload = {
        "schema": "plan23_hole_contract_atlas_v1",
        "cut_atlas_id": producer.get("cut_atlas_id"),
        "context_foundation_id": producer.get("context_foundation_id"),
        "contract_ids": [row.contract_id for row in contracts],
    }
    _require(producer.get("atlas_id") == stable_digest(atlas_payload),
             "contract atlas ID does not bind independent rows")
    report = {
        "kind": "plan23_independent_hole_contracts",
        "status": "passed", "contract_count": len(contracts),
        "compatible_count": sum(row.suffix_compatible for row in contracts),
        "status_histogram": statuses, "reason_histogram": reasons,
        "all_suffix_equations_zero": True,
        "hypothetical_hole_promoted": False,
    }
    report["control_sha256"] = stable_digest(report)
    return report, contracts


@dataclass(frozen=True, slots=True)
class _SignedTerm:
    presentation_sign: int
    column: int
    factors: tuple[tuple[int, ...], tuple[int, ...], tuple[int, ...]]
    unsigned_entries: Sparse

    @property
    def signed_entries(self) -> Sparse:
        return (self.unsigned_entries if self.presentation_sign == 1
                else _negate_sparse(self.unsigned_entries))

    @property
    def canonical_key(self) -> tuple[object, ...]:
        return (
            self.presentation_sign, self.column,
            self.factors, self.unsigned_entries,
        )


@dataclass(frozen=True, slots=True)
class IndependentCandidate:
    candidate_id: str
    shell_id: str
    cut_ids: tuple[str, ...]
    target_witness: TermWitness
    required_terms: tuple[TermWitness, ...]
    produced_terms: tuple[TermWitness, ...]
    missing_from_source: tuple[TermWitness, ...]
    match_disposition: str
    orientation: str
    payload: Mapping[str, object]


def _expand_factors(factors: Sequence[Sequence[int]]) -> Sparse:
    nonzero = tuple(tuple(
        (index, int(value)) for index, value in enumerate(factor) if value
    ) for factor in factors)
    rows = []
    for (left, a), (middle, b), (right, c) in product(*nonzero):
        coefficient = a * b * c
        if coefficient:
            rows.append((81 * left + 9 * middle + right, coefficient))
    return tuple(sorted(rows))


def _signed_term(
    presentation_sign: int, column: int,
    factors: Sequence[Sequence[int]],
) -> _SignedTerm:
    supplied = tuple(tuple(int(value) for value in factor)
                     for factor in factors)
    _require(len(supplied) == 3
             and all(len(factor) == 9 and any(factor)
                     for factor in supplied),
             "embedded signing has malformed factors")
    leading = tuple(next(value for value in factor if value)
                    for factor in supplied)
    _require(set(leading) <= {-1, 1},
             "embedded signing has non-unit leading entries")
    canonical = tuple(
        tuple(sign * value for value in factor)
        for sign, factor in zip(leading, supplied, strict=True)
    )
    sign = presentation_sign * leading[0] * leading[1] * leading[2]
    return _SignedTerm(
        sign, column, canonical, _expand_factors(canonical),  # type: ignore[arg-type]
    )


@lru_cache(maxsize=32_768)
def _term_witness(
    column: int,
    factors: tuple[tuple[int, ...], tuple[int, ...], tuple[int, ...]],
) -> TermWitness:
    from u3_anchor import spatial_class
    from u3_compiler import compile_columns
    from u3_flexible_lift import FLEXIBLE_PROFILES

    record = compile_columns()[column]
    entries = _expand_factors(factors)
    place = spatial_class(record)
    flexible = record.profile in FLEXIBLE_PROFILES
    payload = {
        "schema": "plan17_literal_term_witness_v1", "column": column,
        "entries": [list(row) for row in entries],
        "factors": [list(row) for row in factors],
        "spatial_class": place, "profile": record.profile,
        "flexible": flexible,
    }
    return TermWitness(
        column, entries, factors, place, record.profile, flexible,
        stable_digest(payload),
    )


def _gf2_solutions(
    equations: Sequence[tuple[int, int]], variable_count: int,
) -> tuple[tuple[int, ...], int]:
    """Solve an affine GF(2) system by independent row elimination."""

    _require(type(variable_count) is int and 0 <= variable_count <= 20,
             "GF(2) system exceeds the independent local cap")
    basis: dict[int, tuple[int, int]] = {}
    for supplied_mask, supplied_rhs in equations:
        mask, rhs = int(supplied_mask), int(supplied_rhs)
        _require(mask >= 0 and rhs in {0, 1}
                 and mask < (1 << variable_count),
                 "GF(2) equation is malformed")
        while mask:
            pivot = mask.bit_length() - 1
            old = basis.get(pivot)
            if old is None:
                basis[pivot] = mask, rhs
                break
            mask ^= old[0]
            rhs ^= old[1]
        if not mask:
            _require(rhs == 0, "target signing system is inconsistent")
    pivots = frozenset(basis)
    free = tuple(index for index in range(variable_count)
                 if index not in pivots)
    solutions = []
    for assignment in range(1 << len(free)):
        value = sum(
            ((assignment >> ordinal) & 1) << variable
            for ordinal, variable in enumerate(free)
        )
        for pivot in sorted(pivots):
            mask, rhs = basis[pivot]
            bit = rhs ^ ((mask & ~(1 << pivot) & value).bit_count() & 1)
            value |= bit << pivot
        _require(all(((mask & value).bit_count() & 1) == rhs
                     for mask, rhs in equations),
                 "GF(2) back-substitution produced a false solution")
        solutions.append(value)
    return tuple(sorted(solutions)), len(pivots)


@lru_cache(maxsize=1)
def _raw_u2() -> tuple[tuple[tuple[int, ...], ...], tuple[object, ...]]:
    from gadget_universe import build_universe
    from transition_presentation import load_primary_atoms
    from u3_moves import U2_WEIGHT3_COUNT

    atoms = tuple(load_primary_atoms()[:U2_WEIGHT3_COUNT])
    gadgets, *_ = build_universe(2, cap=2)
    _require(len(atoms) == U2_WEIGHT3_COUNT == 3_000,
             "raw local weight-three atom table changed")
    return atoms, tuple(gadgets)


def _sign_system(
    atom: tuple[int, ...], gadgets: Sequence[object],
) -> tuple[tuple[tuple[int, int], ...], tuple[tuple[object, ...], ...], int]:
    variable_map: dict[tuple[int, object, object], int] = {}
    descriptors = []
    for slot, gadget_index in enumerate(atom):
        variable_map[(slot, "overall", None)] = len(descriptors)
        descriptors.append(("overall", slot, None))
        gadget = gadgets[gadget_index]
        for factor, side in enumerate(gadget):  # type: ignore[union-attr]
            for coordinate in sorted(side)[1:]:
                variable_map[(slot, factor, coordinate)] = len(descriptors)
                descriptors.append((factor, slot, coordinate))
    incidence: dict[tuple[object, ...], list[int]] = {}
    for slot, gadget_index in enumerate(atom):
        gadget = gadgets[gadget_index]
        for a, b, c in product(*(sorted(side) for side in gadget)):  # type: ignore[union-attr]
            row = 1 << variable_map[(slot, "overall", None)]
            for factor, coordinate in enumerate((a, b, c)):
                key = (slot, factor, coordinate)
                if key in variable_map:
                    row ^= 1 << variable_map[key]
            incidence.setdefault((a, b, c), []).append(row)
    _require(incidence and all(len(rows) == 2 for rows in incidence.values()),
             "raw weight-three atom lost paired cancellation incidence")
    equations = tuple((rows[0] ^ rows[1], 1)
                      for _, rows in sorted(incidence.items()))
    return equations, tuple(descriptors), len(descriptors)


def _map_coordinate(
    factor: int, coordinate: tuple[int, int],
    corner: tuple[tuple[int, int], tuple[int, int], tuple[int, int]],
) -> tuple[int, int]:
    i_values, j_values, k_values = corner
    if factor == 0:
        return i_values[coordinate[0]], j_values[coordinate[1]]
    if factor == 1:
        return j_values[coordinate[0]], k_values[coordinate[1]]
    _require(factor == 2, "local signing has an unknown factor")
    return i_values[coordinate[0]], k_values[coordinate[1]]


def _solution_terms(
    atom: tuple[int, ...], gadgets: Sequence[object],
    descriptors: Sequence[tuple[object, ...]], solution: int,
    corner: tuple[tuple[int, int], tuple[int, int], tuple[int, int]],
) -> tuple[_SignedTerm, _SignedTerm, _SignedTerm]:
    from u3_moves import corner_embedding

    descriptor_index = {tuple(row): index
                        for index, row in enumerate(descriptors)}
    embedding = corner_embedding(corner)
    terms = []
    for slot, local_column in enumerate(atom):
        overall = descriptor_index[("overall", slot, None)]
        coefficient = -1 if ((solution >> overall) & 1) else 1
        factors = [[0] * 9 for _ in range(3)]
        gadget = gadgets[local_column]
        for factor, side in enumerate(gadget):  # type: ignore[union-attr]
            for ordinal, coordinate in enumerate(sorted(side)):
                sign = 1
                if ordinal:
                    variable = descriptor_index[(factor, slot, coordinate)]
                    sign = -1 if ((solution >> variable) & 1) else 1
                row, column = _map_coordinate(factor, coordinate, corner)
                factors[factor][3 * row + column] = sign
        terms.append(_signed_term(coefficient, embedding[local_column], factors))
    result = tuple(sorted(terms, key=lambda row: row.canonical_key))
    _require(len(result) == 3
             and not _add_sparse(*(row.signed_entries for row in result)),
             "independent signing did not expand to zero")
    return result  # type: ignore[return-value]


def _relation_key(
    terms: Sequence[_SignedTerm],
) -> tuple[Sparse, ...]:
    direct = tuple(sorted(row.signed_entries for row in terms))
    reverse = tuple(sorted(_negate_sparse(row) for row in direct))
    return min(direct, reverse)


@lru_cache(maxsize=8_192)
def _signing_classes(
    atom_index: int,
    corner: tuple[tuple[int, int], tuple[int, int], tuple[int, int]],
) -> tuple[tuple[str, tuple[_SignedTerm, ...]], ...]:
    atoms, gadgets = _raw_u2()
    _require(0 <= atom_index < len(atoms),
             "signing atom index is outside the raw table")
    equations, descriptors, variable_count = _sign_system(
        atoms[atom_index], gadgets,
    )
    solutions, rank = _gf2_solutions(equations, variable_count)
    by_key: dict[tuple[Sparse, ...], tuple[int, tuple[_SignedTerm, ...]]] = {}
    counts: Counter[tuple[Sparse, ...]] = Counter()
    for solution in solutions:
        terms = _solution_terms(
            atoms[atom_index], gadgets, descriptors, solution, corner,
        )
        key = _relation_key(terms)
        counts[key] += 1
        old = by_key.get(key)
        if old is None or solution < old[0]:
            by_key[key] = solution, terms
    _require(
        all(count == 2 for count in counts.values())
        and len(by_key) == 1 << (variable_count - rank - 1),
        "whole reversal failed to pair the affine signing fibre",
    )
    rows = []
    for _, (key, (_, terms)) in enumerate(sorted(by_key.items())):
        payload = {
            "schema": "plan23_affine_weight3_signing_class_v1",
            "local_atom_index": atom_index,
            "corner": [list(pair) for pair in corner],
            "relation_modulo_reversal": [
                [list(item) for item in entries] for entries in key
            ],
        }
        rows.append((stable_digest(payload), terms))
    return tuple(rows)


def _supporting_corners(value: TermWitness) -> tuple[
    tuple[tuple[int, int], tuple[int, int], tuple[int, int]], ...
]:
    from u3_compiler import support_from_mask
    from u3_moves import corners

    supports = tuple(set(support_from_mask(mask))
                     for mask in value.support_masks)
    result = []
    for corner in corners():
        i_values, j_values, k_values = corner
        allowed = (
            set(product(i_values, j_values)),
            set(product(j_values, k_values)),
            set(product(i_values, k_values)),
        )
        if all(support <= domain
               for support, domain in zip(supports, allowed, strict=True)):
            result.append(corner)
    _require(result, "target witness belongs to no embedded U2 corner")
    return tuple(sorted(result))


def _overlap_word(
    corner: tuple[tuple[int, int], tuple[int, int], tuple[int, int]],
) -> str:
    from u3_anchor import BASE_CORNER

    return "".join("2" if row == base else "1"
                   for row, base in zip(corner, BASE_CORNER, strict=True))


def _classify_endpoint(target: TermWitness, candidate: TermWitness | None) -> str:
    if candidate is None or candidate.column != target.column:
        return "no_incidence"
    if candidate.term_key != target.term_key:
        return "support_only"
    if candidate == target:
        return "exact_full_witness"
    if _full_class_id(candidate) == _full_class_id(target):
        return "gauge_equivalent"
    return "termkey_only"


def _source_binding_data(value: object) -> dict[str, object]:
    return {
        "witness": value.witness.to_data(),
        "witness_class_id": _full_class_id(value.witness),
        "owners": list(value.owners), "origin": str(value.origin),
    }


def _source_disposition(
    required: Sequence[TermWitness], source: Sequence[object],
) -> tuple[tuple[object, ...], tuple[TermWitness, ...]]:
    source_terms = tuple(row.witness for row in source)
    present = []
    missing = []
    for wanted in required:
        exact = tuple(row for row in source_terms if row == wanted)
        gauge = tuple(row for row in source_terms
                      if row.term_key == wanted.term_key
                      and _full_class_id(row) == _full_class_id(wanted))
        if exact or gauge:
            chosen = min(exact or gauge, key=lambda row: row.term_sha256)
            present.append(next(row for row in source
                                if row.witness == chosen))
        else:
            missing.append(wanted)
    return (
        tuple(sorted(present, key=lambda row: _witness_sort_key(row.witness))),
        tuple(sorted(missing, key=_witness_sort_key)),
    )


def _support_row_payload(
    *, cut_id: str, target: TermWitness,
    corner: tuple[tuple[int, int], tuple[int, int], tuple[int, int]],
    atom_index: int, columns: Sequence[int],
) -> dict[str, object]:
    from u3_moves import corners

    ordered = tuple(sorted(set(int(value) for value in columns)))
    return {
        "schema": "plan23_target_support_row_v1", "cut_id": cut_id,
        "target_witness_class_id": _full_class_id(target),
        "corner": [list(pair) for pair in corner],
        "corner_ordinal": corners().index(corner),
        "corner_overlap_word": _overlap_word(corner),
        "local_atom_index": atom_index,
        "support_columns": list(ordered),
        "target_support_incident": target.column in ordered,
    }


def _candidate(
    *, cut: IndependentCut, shell_id: str, cut_atlas_id: str,
    corner: tuple[tuple[int, int], tuple[int, int], tuple[int, int]],
    atom_index: int, columns: Sequence[int], signing_class_id: str,
    supplied_terms: Sequence[_SignedTerm], direction: int,
    source: Sequence[object],
) -> IndependentCandidate:
    terms = tuple(sorted((
        row if direction == 1 else _SignedTerm(
            -row.presentation_sign, row.column, row.factors,
            row.unsigned_entries,
        ) for row in supplied_terms
    ), key=lambda row: row.canonical_key))
    _require(not _add_sparse(*(row.signed_entries for row in terms)),
             "oriented independent signing ceased to be exact")
    required = tuple(sorted((
        _term_witness(row.column, row.factors) for row in terms
        if row.presentation_sign == -1
    ), key=_witness_sort_key))
    produced = tuple(sorted((
        _term_witness(row.column, row.factors) for row in terms
        if row.presentation_sign == 1
    ), key=_witness_sort_key))
    _require(required and produced and len(required) + len(produced) == 3,
             "oriented signing has an empty side")
    endpoint = next(row for row in required + produced
                    if row.column == cut.missing_witness.column)
    disposition = _classify_endpoint(cut.missing_witness, endpoint)
    _require(disposition != "no_incidence",
             "incident support lost its target endpoint")
    present, missing = _source_disposition(required, source)
    target_produced = any(
        row.column == cut.missing_witness.column
        and _classify_endpoint(cut.missing_witness, row)
        in {"exact_full_witness", "gauge_equivalent"}
        for row in produced
    )
    extras = tuple(sorted((
        row for row in produced
        if not (target_produced and row.column == cut.missing_witness.column
                and _classify_endpoint(cut.missing_witness, row)
                in {"exact_full_witness", "gauge_equivalent"})
    ), key=_witness_sort_key))
    endpoint_term = next(row for row in terms
                         if row.column == cut.missing_witness.column)
    orientation = ("toward_target"
                   if endpoint_term.presentation_sign == 1
                   else "away_from_target")
    support_payload = _support_row_payload(
        cut_id=cut.cut_id, target=cut.missing_witness, corner=corner,
        atom_index=atom_index, columns=columns,
    )
    support_id = stable_digest(support_payload)
    signing = tuple(
        value for term in terms
        for value in (
            (term.presentation_sign,)
            + tuple(coefficient for factor in term.factors
                    for coefficient in factor if coefficient)
        )
    )
    payload = {
        "schema": "plan23_target_atom_incidence_v1",
        "shell_id": shell_id, "cut_ids": [cut.cut_id],
        "target_witness": cut.missing_witness.to_data(),
        "source_corner": [list(pair) for pair in corner],
        "overlap_word": _overlap_word(corner),
        "atom_index": atom_index, "relation_weight": 3,
        "support_id": support_id, "match_disposition": disposition,
        "required_terms": [row.to_data() for row in required],
        "produced_terms": [row.to_data() for row in produced],
        "source_present": [_source_binding_data(row) for row in present],
        "missing_from_source": [row.to_data() for row in missing],
        "extra_produced_terms": [row.to_data() for row in extras],
        "signing": list(signing), "orientation": orientation,
        "provenance_ids": sorted((
            cut_atlas_id, support_id, signing_class_id,
        )),
        "exact_zero": True,
    }
    return IndependentCandidate(
        stable_digest(payload), shell_id, (cut.cut_id,),
        cut.missing_witness, required, produced, missing,
        disposition, orientation, payload,
    )


def independent_synthesis_report(
    *, cuts: Sequence[IndependentCut],
    contracts: Sequence[IndependentContract], source: Sequence[object],
    cut_atlas_id: str, contract_atlas_id: str,
    producer: Mapping[str, object], maximum_support_rows: int,
    maximum_retained_supports: int, maximum_signing_candidates: int,
) -> tuple[dict[str, object], tuple[IndependentCandidate, ...]]:
    """Enumerate the target shell from raw atoms with a separate GF(2) solver."""

    compatible_ids = {row.cut_id for row in contracts
                      if row.suffix_compatible}
    eligible = tuple(row for row in cuts if row.cut_id in compatible_ids)
    considered = tuple(sorted(row.cut_id for row in cuts))
    if not eligible:
        payload = {
            "schema": "plan23_synthesis_not_run_v1",
            "cut_atlas_id": cut_atlas_id,
            "contract_atlas_id": contract_atlas_id,
            "considered_cut_ids": list(considered),
            "status": "not_run_no_suffix_compatible_cut",
            "reason": "phase2_found_no_compatible_hole_contract",
        }
        _require(
            producer.get("status") == payload["status"]
            and producer.get("reason") == payload["reason"]
            and producer.get("considered_cut_ids") == list(considered)
            and producer.get("result_id") == stable_digest(payload)
            and producer.get("complete") is True
            and producer.get("shells") == []
            and producer.get("incidences") == []
            and producer.get("cursor") is None,
            "reported no-synthesis Phase-2 stop changed",
        )
        report = {
            "kind": "plan23_independent_target_signing_shell",
            "status": "passed", "run": False,
            "reason": payload["reason"], "schedule_row_count": 0,
            "incident_support_count": 0, "candidate_count": 0,
            "selected_constructor_count": 0,
        }
        report["control_sha256"] = stable_digest(report)
        return report, ()

    groups: dict[str, list[IndependentCut]] = {}
    for cut in eligible:
        groups.setdefault(_full_class_id(cut.missing_witness), []).append(cut)
    expected_shell_payloads = []
    shell_by_cut: dict[str, str] = {}
    for _, members in sorted(groups.items()):
        target = min((row.missing_witness for row in members),
                     key=lambda row: (row.term_sha256, row.factors))
        cut_ids = tuple(sorted(row.cut_id for row in members))
        supporting = tuple(sorted({
            corner for row in members
            for corner in _supporting_corners(row.missing_witness)
        }))
        payload = {
            "schema": "plan23_target_shell_v1",
            "target_witness": target.to_data(),
            "target_witness_class_id": _full_class_id(target),
            "cut_ids": list(cut_ids),
            "supporting_corners": [
                [list(pair) for pair in corner] for corner in supporting
            ],
            "overlap_words": [_overlap_word(row) for row in supporting],
            "relation_weights": [3],
            "signing_domain": "unit_integral",
            "orientation_scope": "both_operational_orientations",
            "maximum_new_atoms": 1,
            "maximum_inherited_connectors": 1,
            "maximum_peak_weight": 32,
        }
        shell_id = stable_digest(payload)
        expected_shell_payloads.append({**payload, "shell_id": shell_id})
        for cut_id in cut_ids:
            shell_by_cut[cut_id] = shell_id
    expected_shells = tuple(sorted(
        expected_shell_payloads, key=lambda row: row["shell_id"],
    ))
    _require(tuple(producer.get("shells", ())) == expected_shells,
             "reported shell selection differs from raw target geometry")

    atoms, _ = _raw_u2()
    from u3_moves import corner_embedding

    schedule_count = 0
    no_incidence = 0
    incident_count = 0
    candidates = []
    for cut in sorted(eligible, key=lambda row: row.cut_id):
        for corner in _supporting_corners(cut.missing_witness):
            embedding = corner_embedding(corner)
            _require(cut.missing_witness.column in set(embedding),
                     "derived supporting corner omits its target")
            for atom_index, atom in enumerate(atoms):
                schedule_count += 1
                columns = tuple(sorted(embedding[value] for value in atom))
                if cut.missing_witness.column not in columns:
                    no_incidence += 1
                    continue
                incident_count += 1
                for signing_id, terms in _signing_classes(atom_index, corner):
                    for direction in (-1, 1):
                        candidates.append(_candidate(
                            cut=cut, shell_id=shell_by_cut[cut.cut_id],
                            cut_atlas_id=cut_atlas_id, corner=corner,
                            atom_index=atom_index, columns=columns,
                            signing_class_id=signing_id,
                            supplied_terms=terms, direction=direction,
                            source=source,
                        ))
    _require(
        schedule_count <= maximum_support_rows
        and incident_count <= maximum_retained_supports,
        "independent target support domain exceeds the declared cap",
    )
    all_candidates = tuple(sorted(candidates,
                                  key=lambda row: row.candidate_id))
    prefix = all_candidates[:maximum_signing_candidates]
    complete = len(prefix) == len(all_candidates)
    schedule_sha = stable_digest([row.candidate_id for row in all_candidates])
    cursor = None
    if not complete:
        next_row = all_candidates[len(prefix)]
        cursor_payload = {
            "schema": "plan23_synthesis_cursor_v1",
            "shell_id": next_row.shell_id,
            "schedule_sha256": schedule_sha,
            "next_ordinal": len(prefix),
            "next_candidate_id": next_row.candidate_id,
            "processed_count": len(prefix),
            "processed_prefix_sha256": stable_digest(
                [row.candidate_id for row in prefix]
            ),
            "maximum_candidates": maximum_signing_candidates,
            "stop_reason": "maximum_candidates",
        }
        cursor = {**cursor_payload,
                  "cursor_id": stable_digest(cursor_payload)}
    dispositions = Counter({
        name: 0 for name in (
            "exact_full_witness", "gauge_equivalent", "termkey_only",
            "support_only", "no_incidence",
        )
    })
    dispositions["no_incidence"] = no_incidence
    dispositions.update(row.match_disposition for row in prefix)
    disposition_rows = [list(row) for row in sorted(dispositions.items())]
    selected = tuple(sorted(
        row.candidate_id for row in prefix
        if row.match_disposition in {
            "exact_full_witness", "gauge_equivalent",
        }
        and row.orientation == "toward_target"
        and not row.missing_from_source
    ))
    incidence_data = [{**row.payload, "candidate_id": row.candidate_id}
                      for row in prefix]
    result_payload = {
        "schema": "plan23_target_synthesis_result_v1",
        "shells": list(expected_shells),
        "incidences": incidence_data,
        "disposition_counts": disposition_rows,
        "selected_candidate_ids": list(selected),
        "cursor": cursor,
    }
    _require(
        producer.get("complete") is complete
        and producer.get("disposition_counts") == disposition_rows
        and producer.get("selected_candidate_ids") == list(selected)
        and producer.get("cursor") == cursor
        and producer.get("incidence_rows_sha256")
        == stable_digest(incidence_data)
        and producer.get("result_id") == stable_digest(result_payload),
        "reported target-signing census differs from raw independent solve",
    )
    report = {
        "kind": "plan23_independent_target_signing_shell",
        "status": "passed", "run": True,
        "schedule_row_count": schedule_count,
        "incident_support_count": incident_count,
        "candidate_count": len(prefix), "complete": complete,
        "disposition_counts": disposition_rows,
        "selected_constructor_count": len(selected),
        "every_signing_expanded_coefficientwise": True,
        "whole_reversal_erased_operational_orientation": False,
    }
    report["control_sha256"] = stable_digest(report)
    return report, prefix


def independent_sizing_report(
    cuts: Sequence[IndependentCut], producer: Mapping[str, object],
) -> dict[str, object]:
    """Count both raw atom weights without invoking signing generation."""

    from transition_presentation import load_primary_atoms
    from u3_moves import U2_ATOM_COUNT, U2_WEIGHT3_COUNT, corner_embedding

    atoms = tuple(load_primary_atoms())
    _require(len(atoms) == U2_ATOM_COUNT
             and U2_ATOM_COUNT - U2_WEIGHT3_COUNT == 31_500,
             "raw weight-three/four support table changed")
    weight3 = [0] * 1_000
    weight4 = [0] * 1_000
    for ordinal, atom in enumerate(atoms):
        counts = weight3 if ordinal < U2_WEIGHT3_COUNT else weight4
        for local_column in atom:
            counts[local_column] += 1
    rows = []
    for cut in sorted(cuts, key=lambda row: row.cut_id):
        for corner in _supporting_corners(cut.missing_witness):
            embedding = corner_embedding(corner)
            _require(cut.missing_witness.column in embedding,
                     "sizing corner omitted the demanded support")
            local = embedding.index(cut.missing_witness.column)
            rows.append({
                "cut_id": cut.cut_id,
                "missing_witness_class_id": _full_class_id(
                    cut.missing_witness
                ),
                "corner": [list(pair) for pair in corner],
                "overlap_word": _overlap_word(corner),
                "local_column": local,
                "weight3_support_incidence_count": weight3[local],
                "weight4_support_incidence_count": weight4[local],
            })
    rows.sort(key=lambda row: (
        str(row["cut_id"]), str(row["overlap_word"]), row["corner"],
    ))
    payload = {
        "schema": "plan23_target_incidence_sizing_v1",
        "weight3_atom_count": U2_WEIGHT3_COUNT,
        "weight4_atom_count": U2_ATOM_COUNT - U2_WEIGHT3_COUNT,
        "rows": rows, "generation_performed": False,
    }
    _require(dict(producer) == {
        **payload, "sizing_sha256": stable_digest(payload),
    }, "reported weight-three/four sizing differs from raw atoms")
    report = {
        "kind": "plan23_independent_target_incidence_sizing",
        "status": "passed", "row_count": len(rows),
        "weight3_atom_count": U2_WEIGHT3_COUNT,
        "weight4_atom_count": U2_ATOM_COUNT - U2_WEIGHT3_COUNT,
        "weight4_generation_performed": False,
    }
    report["control_sha256"] = stable_digest(report)
    return report


@dataclass(frozen=True, slots=True)
class IndependentServiceAdaptation:
    adaptation_id: str
    source_id: str
    source_kind: str
    orientation: int
    raw_required_terms: tuple[TermWitness, ...]
    raw_produced_terms: tuple[TermWitness, ...]
    reduced_required_terms: tuple[TermWitness, ...]
    reduced_produced_terms: tuple[TermWitness, ...]
    raw_required_side_id: str
    raw_produced_side_id: str
    reduced_required_side_id: str
    reduced_produced_side_id: str
    raw_required_collision_columns: tuple[tuple[int, int], ...]
    raw_produced_collision_columns: tuple[tuple[int, int], ...]
    reduced_required_collision_columns: tuple[tuple[int, int], ...]
    reduced_produced_collision_columns: tuple[tuple[int, int], ...]
    canceled_opposite_witness_pairs: tuple[tuple[str, str, str], ...]
    raw_shape_disposition: str
    reduced_shape_disposition: str
    service_id: str | None
    legacy_provenance_bindings: tuple[tuple[str, str], ...]
    provenance_ids: tuple[str, ...]

    @property
    def coordinate_executable(self) -> bool:
        return self.service_id is not None


@dataclass(frozen=True, slots=True)
class IndependentService:
    service_id: str
    source_id: str
    source_kind: str
    orientation: int
    operation: object
    required_side_id: str
    produced_side_id: str
    provenance_ids: tuple[str, ...]
    source_adaptation_ids: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class IndependentIngress:
    incidence_id: str
    cut_id: str
    contract_ids: tuple[str, ...]
    target: TermWitness
    service: IndependentService
    endpoint_classification: str
    source_status: str
    missing_source_witness_ids: tuple[str, ...]
    protected_context_conflict_ids: tuple[str, ...]
    circular_downstream_witness_ids: tuple[str, ...]
    source_gauge_resolutions: tuple[tuple[str, str], ...]
    context_application_reason: str
    extra_produced_witness_ids: tuple[str, ...]


def _side_id(values: Sequence[TermWitness]) -> str:
    return stable_digest({
        "schema": "plan23_existing_ingress_side_v1",
        "witnesses": [row.to_data() for row in values],
    })


def _canonical_ingress_multiset(
    values: Iterable[TermWitness],
) -> tuple[TermWitness, ...]:
    rows = tuple(sorted(values, key=_witness_sort_key))
    _require(all(type(row) is TermWitness for row in rows),
             "existing ingress side lost a literal full witness")
    return rows


def _ingress_shape_disposition(
    required: Sequence[TermWitness], produced: Sequence[TermWitness],
) -> str:
    if not required and not produced:
        return "identity_control"
    if not required or not produced:
        return "empty_nonidentity_endpoint"
    if (len({row.term_key for row in required}) != len(required)
            or len({row.column for row in required}) != len(required)):
        return "repeated_required_endpoint_not_coordinate_applicable"
    if (len({row.term_key for row in produced}) != len(produced)
            or len({row.column for row in produced}) != len(produced)):
        return "repeated_produced_endpoint_collision"
    return "coordinate_executable"


def _ingress_column_multiplicities(
    values: Sequence[TermWitness],
) -> tuple[tuple[int, int], ...]:
    return tuple(sorted(
        (column, multiplicity)
        for column, multiplicity in Counter(row.column for row in values).items()
        if multiplicity > 1
    ))


def _cancel_ingress_opposites(
    values: Sequence[TermWitness], *, side: str,
) -> tuple[tuple[TermWitness, ...], tuple[tuple[str, str, str], ...]]:
    """Cancel only exact additive inverse classes, with multiplicity."""

    from u3_plan18_cover import negate_witness

    rows = _canonical_ingress_multiset(values)
    live = [True] * len(rows)
    classes = tuple(_full_class_id(row) for row in rows)
    opposites = tuple(_full_class_id(negate_witness(row)) for row in rows)
    pairs = []
    for index, row in enumerate(rows):
        if not live[index]:
            continue
        match = next((
            candidate for candidate in range(index + 1, len(rows))
            if live[candidate] and classes[candidate] == opposites[index]
        ), None)
        if match is None:
            continue
        live[index] = False
        live[match] = False
        pairs.append((side, row.term_sha256, rows[match].term_sha256))
    reduced = _canonical_ingress_multiset(
        row for index, row in enumerate(rows) if live[index]
    )
    _require(_term_sum(rows) == _term_sum(reduced),
             "independent opposite-pair quotient changed a literal side")
    return reduced, tuple(sorted(pairs))


def _raw_ingress_sides(
    value: object,
) -> tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    """Recover the raw closed multiset without Plan-23 producer code."""

    from exact_linalg import Z
    from tensor_scheme import MatrixFormat, RankOneTerm
    from u3_plan18_cover import witness_from_rank_one

    def literal_witness(row: object) -> TermWitness:
        if type(row) is TermWitness:
            return row
        key = getattr(row, "term_key", None)
        factors = getattr(row, "factors", None)
        _require(
            type(key) is tuple and len(key) == 2
            and type(factors) is tuple and len(factors) == 3,
            "existing ingress operand has no independently resolvable factors",
        )
        witness = witness_from_rank_one(
            int(key[0]),
            RankOneTerm(MatrixFormat(3, 3, 3).tensor_space(Z), factors),
        )
        _require(
            witness.term_key == key,
            "existing ingress operand factors disagree with their TermKey",
        )
        return witness

    raw_required = getattr(value, "required_operands", None)
    raw_produced = getattr(value, "produced_operands", None)
    if raw_required is None:
        raw_required = getattr(value, "required_terms", None)
    if raw_produced is None:
        raw_produced = getattr(value, "produced_terms", None)
    _require(raw_required is not None and raw_produced is not None,
             "existing ingress source has no literal sides")
    if not tuple(raw_required) and not tuple(raw_produced):
        _require(
            not tuple(getattr(value, "boundary_entries", ()))
            and bool(getattr(value, "identity", False)),
            "empty inherited equality is not an explicit identity",
        )
        return (), ()
    _require(
        not tuple(getattr(value, "boundary_entries", ())),
        "raw open presentation entered the independent ingress service shelf",
    )
    required = _canonical_ingress_multiset(
        literal_witness(row) for row in tuple(raw_required)
    )
    produced = _canonical_ingress_multiset(
        literal_witness(row) for row in tuple(raw_produced)
    )
    _require(
        required and produced and _term_sum(required) == _term_sum(produced),
        "existing ingress source is not a closed literal multiset equality",
    )
    return required, produced


def _ingress_source_id(
    value: object, required: Sequence[TermWitness],
    produced: Sequence[TermWitness],
) -> str:
    for name in (
        "operation_id", "directed_id", "normal_form_id", "production_id",
        "candidate_id",
    ):
        identifier = getattr(value, name, None)
        if type(identifier) is str and identifier:
            if _valid_id(identifier):
                return identifier
            return stable_digest({
                "schema": "plan23_existing_source_identity_v1",
                "source_identifier": identifier,
                "required": [row.to_data() for row in required],
                "produced": [row.to_data() for row in produced],
            })
    return stable_digest({
        "schema": "plan23_existing_source_identity_v1",
        "required": [row.to_data() for row in required],
        "produced": [row.to_data() for row in produced],
    })


def _ingress_class_operation(
    required: tuple[TermWitness, ...], produced: tuple[TermWitness, ...],
) -> object:
    from u3_plan20_ports import LiteralOperation

    operation_id = stable_digest({
        "schema": "plan23_reduced_existing_operation_class_v1",
        "required": [row.to_data() for row in required],
        "produced": [row.to_data() for row in produced],
    })
    family_id = stable_digest({
        "schema": "plan23_reduced_existing_operation_family_v1",
        "required_classes": [_full_class_id(row) for row in required],
        "produced_classes": [_full_class_id(row) for row in produced],
    })
    return LiteralOperation(
        operation_id, "tier1_producer_transport_composite",
        family_id, required, produced,
        "plan23_reduced_existing_operation_class",
    )


def _ingress_service_class_id(operation: object) -> str:
    return stable_digest({
        "schema": "plan23_existing_service_class_v1",
        "operation_id": operation.operation_id,
        "required_side_id": _side_id(operation.required_terms),
        "produced_side_id": _side_id(operation.produced_terms),
    })


def _independent_legacy_provenance_id(raw_handle: str) -> str:
    return stable_digest({
        "schema": "plan23_legacy_provenance_handle_v1",
        "raw_handle": raw_handle,
    })


def _normalize_independent_provenance(
    values: Iterable[object],
) -> tuple[tuple[str, ...], tuple[tuple[str, str], ...]]:
    """Bind arbitrary inherited string handles without erasing their spelling."""

    normalized = set()
    bindings: dict[str, str] = {}
    for value in values:
        _require(type(value) is str and bool(value),
                 "existing ingress provenance handle is empty or non-string")
        if _valid_id(value):
            normalized.add(value)
            continue
        stable_id = _independent_legacy_provenance_id(value)
        old = bindings.setdefault(value, stable_id)
        _require(old == stable_id,
                 "one legacy provenance handle acquired two stable IDs")
        normalized.add(stable_id)
    return tuple(sorted(normalized)), tuple(sorted(bindings.items()))


def _direct_independent_provenance_handles(
    value: object,
) -> tuple[object, ...]:
    leaf_ids = tuple(
        row[0] for row in getattr(value, "leaf_orientations", ())
    )
    return (
        tuple(getattr(value, "provenance_ids", ()))
        + leaf_ids
        + tuple(getattr(value, "zero_step_ids", ()))
    )


def _independent_declared_provenance_handles(
    value: object,
) -> tuple[object, ...]:
    """Rebuild wrapper and registry lineage without producer helpers."""

    direct = _direct_independent_provenance_handles(value)
    registry = getattr(value, "registry_object", None)
    if registry is None or registry is value:
        return direct
    return direct + _direct_independent_provenance_handles(registry)


def _ingress_provenance(
    value: object, source_id: str,
) -> tuple[tuple[str, ...], tuple[tuple[str, str], ...]]:
    raw_provenance = (
        _independent_declared_provenance_handles(value) + (source_id,)
    )
    return _normalize_independent_provenance(raw_provenance)


def _adapt_independent_service(
    value: object, source_kind: str, orientation: int,
) -> IndependentServiceAdaptation:
    _require(orientation in {-1, 1},
             "existing ingress orientation is invalid")
    forward_required, forward_produced = _raw_ingress_sides(value)
    source_id = _ingress_source_id(
        value, forward_required, forward_produced,
    )
    if orientation == 1:
        raw_required, raw_produced = forward_required, forward_produced
    else:
        raw_required, raw_produced = forward_produced, forward_required
    reduced_required, required_pairs = _cancel_ingress_opposites(
        raw_required, side="required",
    )
    reduced_produced, produced_pairs = _cancel_ingress_opposites(
        raw_produced, side="produced",
    )
    canceled_pairs = tuple(sorted(required_pairs + produced_pairs))
    raw_disposition = _ingress_shape_disposition(
        raw_required, raw_produced,
    )
    reduced_disposition = _ingress_shape_disposition(
        reduced_required, reduced_produced,
    )
    operation = (
        _ingress_class_operation(reduced_required, reduced_produced)
        if reduced_disposition == "coordinate_executable" else None
    )
    service_id = (
        None if operation is None else _ingress_service_class_id(operation)
    )
    provenance, legacy_bindings = _ingress_provenance(value, source_id)
    raw_required_side_id = _side_id(raw_required)
    raw_produced_side_id = _side_id(raw_produced)
    reduced_required_side_id = _side_id(reduced_required)
    reduced_produced_side_id = _side_id(reduced_produced)
    raw_required_collisions = _ingress_column_multiplicities(raw_required)
    raw_produced_collisions = _ingress_column_multiplicities(raw_produced)
    reduced_required_collisions = _ingress_column_multiplicities(
        reduced_required
    )
    reduced_produced_collisions = _ingress_column_multiplicities(
        reduced_produced
    )
    payload = {
        "schema": "plan23_existing_service_adaptation_v2",
        "source_id": source_id,
        "source_kind": source_kind,
        "orientation": orientation,
        "raw_required_side_id": raw_required_side_id,
        "raw_produced_side_id": raw_produced_side_id,
        "reduced_required_side_id": reduced_required_side_id,
        "reduced_produced_side_id": reduced_produced_side_id,
        "raw_required_witness_ids": [
            row.term_sha256 for row in raw_required
        ],
        "raw_produced_witness_ids": [
            row.term_sha256 for row in raw_produced
        ],
        "reduced_required_witness_ids": [
            row.term_sha256 for row in reduced_required
        ],
        "reduced_produced_witness_ids": [
            row.term_sha256 for row in reduced_produced
        ],
        "raw_required_collision_columns": [
            list(row) for row in raw_required_collisions
        ],
        "raw_produced_collision_columns": [
            list(row) for row in raw_produced_collisions
        ],
        "reduced_required_collision_columns": [
            list(row) for row in reduced_required_collisions
        ],
        "reduced_produced_collision_columns": [
            list(row) for row in reduced_produced_collisions
        ],
        "canceled_opposite_witness_pairs": [
            list(row) for row in canceled_pairs
        ],
        "raw_shape_disposition": raw_disposition,
        "reduced_shape_disposition": reduced_disposition,
        "exact_729_replay": True,
        "service_id": service_id,
        "legacy_provenance_bindings": [
            list(row) for row in legacy_bindings
        ],
        "provenance_ids": list(provenance),
    }
    return IndependentServiceAdaptation(
        stable_digest(payload), source_id, source_kind, orientation,
        raw_required, raw_produced, reduced_required, reduced_produced,
        raw_required_side_id, raw_produced_side_id,
        reduced_required_side_id, reduced_produced_side_id,
        raw_required_collisions, raw_produced_collisions,
        reduced_required_collisions, reduced_produced_collisions,
        canceled_pairs, raw_disposition, reduced_disposition, service_id,
        legacy_bindings, provenance,
    )


def _independent_service_classes(
    adaptations: Sequence[IndependentServiceAdaptation],
) -> tuple[IndependentService, ...]:
    grouped: dict[str, list[IndependentServiceAdaptation]] = {}
    for row in adaptations:
        if row.service_id is not None:
            grouped.setdefault(row.service_id, []).append(row)
    services = []
    for service_id, source_rows in sorted(grouped.items()):
        first = source_rows[0]
        operation = _ingress_class_operation(
            first.reduced_required_terms, first.reduced_produced_terms,
        )
        _require(
            service_id == _ingress_service_class_id(operation)
            and all(
                row.reduced_required_terms == operation.required_terms
                and row.reduced_produced_terms == operation.produced_terms
                for row in source_rows
            ),
            "one independent service class merged unequal reduced sides",
        )
        adaptation_ids = tuple(sorted(
            row.adaptation_id for row in source_rows
        ))
        source_ids = tuple(sorted(set(row.source_id for row in source_rows)))
        provenance = tuple(sorted(set(
            value for row in source_rows for value in row.provenance_ids
        )))
        aggregate_source_id = stable_digest({
            "schema": "plan23_existing_service_source_class_v1",
            "service_id": service_id,
            "source_ids": list(source_ids),
            "adaptation_ids": list(adaptation_ids),
        })
        services.append(IndependentService(
            service_id, aggregate_source_id, "operation_class", 1,
            operation, _side_id(operation.required_terms),
            _side_id(operation.produced_terms), provenance, adaptation_ids,
        ))
    return tuple(services)


def _service(
    value: object, source_kind: str, orientation: int,
) -> IndependentService:
    adaptation = _adapt_independent_service(
        value, source_kind, orientation,
    )
    _require(adaptation.coordinate_executable,
             "coordinate-inapplicable source has no service class")
    return _independent_service_classes((adaptation,))[0]


def _plan21_service_families() -> tuple[
    tuple[object, ...], tuple[object, ...]
]:
    from u3_plan21_boundary import (
        EXPECTED_TARGET_COMPARISONS, compile_boundary_atlas,
    )
    from u3_plan21_context import compile_protected_owner_ledger
    from u3_plan21_grammar import compile_named_bindings, compile_zero_closures
    from u3_plan21_search import run_constructor_chart

    zero = compile_zero_closures()
    boundary = compile_boundary_atlas()
    chart = run_constructor_chart(
        boundary, zero, compile_named_bindings(),
        compile_protected_owner_ledger(),
    )
    abstract = tuple(chart.abstract_items)
    attempts = {str(row.abstract_item_id): row
                for row in chart.coordinate_attempts}
    _require(
        getattr(chart, "complete", False)
        and len(boundary.comparisons) == EXPECTED_TARGET_COMPARISONS == 595
        and set(attempts) == {str(row.item_id) for row in abstract}
        and getattr(chart, "nonalias_abstract_count") == 681,
        "independent Plan-21 equality service shelves changed",
    )
    differences = tuple(sorted(
        (row.normal_form for row in boundary.comparisons),
        key=lambda row: row.normal_form_id,
    ))
    descendants = tuple(sorted((
        row.normal_form for row in abstract
        if attempts[str(row.item_id)].reason
        != "known_external_equality_alias"
    ), key=lambda row: row.normal_form_id))
    _require(len(differences) == 595 and len(descendants) == 681,
             "independent Plan-21 service families lost 595/681 coverage")
    return differences, descendants


def _independent_services(
    foundation: object,
) -> tuple[
    tuple[IndependentService, ...],
    tuple[IndependentServiceAdaptation, ...],
    tuple[tuple[str, int], ...],
]:
    from u3_plan20_ports import compile_port_foundation

    port = compile_port_foundation()
    differences, descendants = _plan21_service_families()
    raw = (
        ("z1_z2", tuple(foundation.operation_by_id.values())),
        ("plan20_relation", tuple(port.relations)),
        ("plan19_active_macro", tuple(port.active_macros)),
        ("plan18_terminal_shelf", tuple(port.terminal_shelf)),
        ("plan21_same_boundary_difference", differences),
        ("plan21_closed_normal_form", descendants),
    )
    rows = []
    counts = []
    for kind, values in raw:
        counts.append((kind, len(values)))
        for value in values:
            rows.extend((
                _adapt_independent_service(value, kind, 1),
                _adapt_independent_service(value, kind, -1),
            ))
    adaptations = tuple(sorted(rows, key=lambda row: row.adaptation_id))
    _require(
        len(adaptations) == 2 * sum(len(values) for _kind, values in raw)
        and len({
            (row.source_kind, row.source_id, row.orientation)
            for row in adaptations
        }) == len(adaptations),
        "independent source-adaptation ledger lost or merged a source row",
    )
    return (
        _independent_service_classes(adaptations), adaptations,
        tuple(sorted(counts)),
    )


def independent_ingress_report(
    *, cuts: Sequence[IndependentCut],
    contracts: Sequence[IndependentContract], foundation: object,
    cut_atlas_id: str, contract_atlas_id: str,
    producer: Mapping[str, object],
) -> tuple[dict[str, object], tuple[IndependentIngress, ...],
           tuple[IndependentService, ...]]:
    services, adaptations, raw_counts = _independent_services(foundation)
    source = tuple(foundation.source_state.view.terms)
    live = {row.witness.term_key: row for row in source}
    contracts_by_cut: dict[str, list[IndependentContract]] = {}
    for contract in contracts:
        if contract.suffix_compatible:
            contracts_by_cut.setdefault(contract.cut_id, []).append(contract)
    downstream = {
        _full_class_id(foundation.interface_atlas.witness_for(name))
        for name in ("A_plus", "X_plus", "R1_minus")
    }
    from u3_anchor import fixed_anchor
    from u3_plan22_context import ExactContextState, apply_context_operation

    def context_reason(
        service: IndependentService, contract: IndependentContract,
    ) -> str:
        resources = tuple(sorted(set(
            contract.semantics["initial_resource_ids"]
        )))
        context_source = ExactContextState.create(
            foundation.source_state.view,
            remaining_resource_ids=resources,
        )
        transition = apply_context_operation(
            context_source, service.operation, step_kind="context",
            maximum_context_operations=2, maximum_peak_weight=32,
        )
        if transition.after is None:
            return str(transition.reason)
        after = transition.after
        source_by_key = {row.term_key: row
                         for row in context_source.view.terms}
        after_by_key = {row.term_key: row for row in after.view.terms}
        from u3_plan21_grammar import compile_named_bindings

        m = compile_named_bindings().m
        if (m.term_key not in after_by_key
                or (after_by_key[m.term_key].witness,
                    after_by_key[m.term_key].owners)
                != (source_by_key[m.term_key].witness,
                    source_by_key[m.term_key].owners)):
            return "protected_m_owner_changed"
        anchor = set(fixed_anchor().indices)
        source_anchor = {
            row.witness.column: (row.witness, row.owners)
            for row in context_source.view.terms
            if row.witness.column in anchor
        }
        after_anchor = {
            row.witness.column: (row.witness, row.owners)
            for row in after.view.terms if row.witness.column in anchor
        }
        if source_anchor != after_anchor:
            return "sealed_anchor_changed"
        protected_ids = set(contract.protected_source_witness_ids)
        source_protected = tuple(
            row for row in context_source.view.terms
            if row.witness.term_sha256 in protected_ids
        )
        if len(source_protected) != len(protected_ids):
            return "protected_source_contract_mismatch"
        for expected in source_protected:
            images = tuple(
                row for row in after.view.terms
                if row.witness.term_key == expected.witness.term_key
                and _full_class_id(row.witness)
                == _full_class_id(expected.witness)
            )
            if (len(images) != 1
                    or tuple(images[0].owners) != tuple(expected.owners)):
                return "protected_source_owner_changed"
        return "applied"

    incidences = []
    for cut in cuts:
        cut_contracts = tuple(contracts_by_cut.get(cut.cut_id, ()))
        if not cut_contracts:
            continue
        for service in services:
            classifications = tuple(filter(None, (
                _classify_endpoint(cut.missing_witness, row)
                if row.column == cut.missing_witness.column else None
                for row in service.operation.produced_terms
            )))
            classifications = tuple(
                row for row in classifications if row in {
                    "exact_full_witness", "gauge_equivalent",
                }
            )
            if not classifications:
                continue
            classification = (
                "exact_full_witness"
                if "exact_full_witness" in classifications
                else "gauge_equivalent_full_witness"
            )
            extra_outputs = tuple(sorted({
                row.term_sha256 for row in service.operation.produced_terms
                if _endpoint_disposition(cut.missing_witness, row) is None
            }))
            source_resolution = tuple(
                (required, live.get(required.term_key))
                for required in service.operation.required_terms
            )
            missing = tuple(sorted(
                required.term_sha256
                for required, actual in source_resolution
                if actual is None
                or _full_class_id(actual.witness) != _full_class_id(required)
            ))
            source_gauge = tuple(sorted(
                (required.term_sha256, actual.witness.term_sha256)
                for required, actual in source_resolution
                if actual is not None
                and _full_class_id(actual.witness) == _full_class_id(required)
                and actual.witness != required
            ))
            circular = tuple(sorted(
                row.term_sha256 for row in service.operation.required_terms
                if _full_class_id(row) in downstream
            ))
            grouped: dict[
                tuple[
                    str, tuple[str, ...], tuple[str, ...], tuple[str, ...],
                    tuple[tuple[str, str], ...], str, tuple[str, ...],
                ],
                list[str],
            ] = {}
            for contract in cut_contracts:
                protected = set(contract.protected_source_witness_ids)
                conflict_rows = []
                for required, actual in source_resolution:
                    resolved = (
                        actual.witness if actual is not None
                        and _full_class_id(actual.witness)
                        == _full_class_id(required) else required
                    )
                    if resolved.term_sha256 not in protected:
                        continue
                    restored = any(
                        produced.term_key == resolved.term_key
                        and _full_class_id(produced) == _full_class_id(resolved)
                        for produced in service.operation.produced_terms
                    )
                    if not restored:
                        conflict_rows.append(resolved.term_sha256)
                conflicts = tuple(sorted(set(conflict_rows)))
                status = (
                    "circular_downstream_dependency" if circular
                    else "protected_context_conflict" if conflicts
                    else "source_missing" if missing else "source_ready"
                )
                if status == "source_ready":
                    application = context_reason(service, contract)
                    if application != "applied":
                        status = "coordinate_context_blocked"
                else:
                    application = f"not_run:{status}"
                grouped.setdefault(
                    (status, missing, conflicts, circular,
                     source_gauge, application, extra_outputs), [],
                ).append(contract.contract_id)
            for fields, contract_ids in sorted(grouped.items()):
                (status, missing_rows, conflicts, circular_rows,
                 gauge_rows, application, extra_rows) = fields
                contract_tuple = tuple(sorted(set(contract_ids)))
                payload = {
                    "schema": "plan23_existing_ingress_incidence_v1",
                    "cut_id": cut.cut_id,
                    "contract_ids": list(contract_tuple),
                    "missing_witness_id": cut.missing_witness.term_sha256,
                    "service_id": service.service_id,
                    "endpoint_classification": classification,
                    "source_status": status,
                    "missing_source_witness_ids": list(missing_rows),
                    "protected_context_conflict_ids": list(conflicts),
                    "circular_downstream_witness_ids": list(circular_rows),
                    "source_gauge_resolutions": [list(row)
                                                 for row in gauge_rows],
                    "context_application_reason": application,
                    "extra_produced_witness_ids": list(extra_rows),
                }
                incidences.append(IndependentIngress(
                    stable_digest(payload), cut.cut_id, contract_tuple,
                    cut.missing_witness, service, classification, status,
                    missing_rows, conflicts, circular_rows, gauge_rows,
                    application, extra_rows,
                ))
    incidence_rows = tuple(sorted(incidences,
                                  key=lambda row: row.incidence_id))
    service_ids = [row.service_id for row in services]
    adaptation_ids = [row.adaptation_id for row in adaptations]
    incidence_ids = [row.incidence_id for row in incidence_rows]
    source_id = foundation.source_state.view.source_future_id
    atlas_payload = {
        "schema": "plan23_existing_ingress_atlas_v1",
        "cut_atlas_id": cut_atlas_id,
        "contract_atlas_id": contract_atlas_id,
        "source_future_id": source_id,
        "service_ids": service_ids,
        "adaptation_ids": adaptation_ids,
        "incidence_ids": incidence_ids,
        "raw_source_counts": [list(row) for row in raw_counts],
    }
    statuses = dict(sorted(Counter(
        row.source_status for row in incidence_rows
    ).items()))
    endpoints = dict(sorted(Counter(
        row.endpoint_classification for row in incidence_rows
    ).items()))
    raw_shapes = dict(sorted(Counter(
        row.raw_shape_disposition for row in adaptations
    ).items()))
    reduced_shapes = dict(sorted(Counter(
        row.reduced_shape_disposition for row in adaptations
    ).items()))
    executable_adaptations = sum(
        row.coordinate_executable for row in adaptations
    )
    ready = tuple(row for row in incidence_rows
                  if row.source_status == "source_ready")
    _require(
        producer.get("service_ids") == service_ids
        and producer.get("adaptation_ids") == adaptation_ids
        and producer.get("incidence_ids") == incidence_ids
        and producer.get("raw_source_counts")
        == [list(row) for row in raw_counts]
        and producer.get("atlas_id") == stable_digest(atlas_payload)
        and producer.get("deduplicated_service_count") == len(services)
        and producer.get("oriented_source_adaptation_count")
        == len(adaptations)
        and producer.get("coordinate_executable_adaptation_count")
        == executable_adaptations
        and producer.get("coordinate_blocked_adaptation_count")
        == len(adaptations) - executable_adaptations
        and producer.get("raw_shape_disposition_histogram") == raw_shapes
        and producer.get("reduced_shape_disposition_histogram")
        == reduced_shapes
        and producer.get("target_incidence_count") == len(incidence_rows)
        and producer.get("cut_coverage_count")
        == len({row.cut_id for row in incidence_rows})
        and producer.get("source_ready_count") == len(ready)
        and producer.get("endpoint_histogram") == endpoints
        and producer.get("source_status_histogram") == statuses
        and producer.get("closure_search_performed") is False
        and producer.get("raw_open_presentation_promoted") is False,
        "reported existing-ingress index differs from raw services",
    )
    report = {
        "kind": "plan23_independent_existing_ingress",
        "status": "passed", "service_count": len(services),
        "source_adaptation_count": len(adaptations),
        "coordinate_executable_adaptation_count": executable_adaptations,
        "coordinate_blocked_adaptation_count": (
            len(adaptations) - executable_adaptations
        ),
        "raw_shape_disposition_histogram": raw_shapes,
        "reduced_shape_disposition_histogram": reduced_shapes,
        "incidence_count": len(incidence_rows),
        "source_ready_count": len(ready),
        "endpoint_histogram": endpoints,
        "source_status_histogram": statuses,
        "closure_search_performed": False,
    }
    report["control_sha256"] = stable_digest(report)
    return report, incidence_rows, services


def independent_handoff_report(
    *, bindings: object, zero_closures: object, interface: object,
    foundation: object, campaign: object, producer: Mapping[str, object],
    cut_operation_ids: Sequence[str],
) -> dict[str, object]:
    """Check the live Plan-21/22 handoff rather than trusting its fixture IDs."""

    from plan23_fixture_data import (
        EXPECTED_CO_MINIMAL_A_PLUS_CUT_COUNT,
        EXPECTED_CO_MINIMAL_CLEAN_R2_CUT_COUNT,
        EXPECTED_CO_MINIMAL_LITERAL_CUT_COUNT,
        EXPECTED_CO_MINIMAL_T_MINUS_CUT_COUNT,
        EXPECTED_EXACT_FULL_WITNESS_FIXED_COUNT,
        EXPECTED_OLD_V_CELLS,
        EXPECTED_ONE_HOLE_X_COUNT,
        EXPECTED_PLAN22_CONTEXT_FOUNDATION_ID,
        EXPECTED_PLAN22_INTERFACE_ATLAS_ID,
        EXPECTED_PLAN22_ROUTE_CAMPAIGN_ID,
        EXPECTED_ROUTE_PROPOSAL_COUNT,
        EXPECTED_R1_CONSUMER_COUNT,
        EXPECTED_SELECTED_CUT_SCIENTIFIC_TIE_COUNT,
        EXPECTED_SOURCE_WEIGHT,
        EXPECTED_ZERO_OPERATION_COUNT,
        SOURCE_FUTURE_ID,
    )

    source = foundation.source_state
    groups = tuple(campaign.co_minimal_cut_groups)
    histogram = dict(sorted(Counter(row["kind"] for row in groups).items()))
    a_operations = tuple(sorted(
        str(row["operation_id"]) for row in groups
        if row["kind"] == "A_plus_entrance"
    ))
    _require(
        interface.atlas_id == EXPECTED_PLAN22_INTERFACE_ATLAS_ID
        and foundation.foundation_id == EXPECTED_PLAN22_CONTEXT_FOUNDATION_ID
        and campaign.campaign_id == EXPECTED_PLAN22_ROUTE_CAMPAIGN_ID
        and campaign.complete is True
        and source.view.source_future_id == SOURCE_FUTURE_ID
        and source.weight == EXPECTED_SOURCE_WEIGHT
        and tuple(source.view.profile.v_cells) == EXPECTED_OLD_V_CELLS
        and len(tuple(zero_closures.z2.operations))
        == EXPECTED_ZERO_OPERATION_COUNT
        and interface.exact_full_witness_fixed_count
        == EXPECTED_EXACT_FULL_WITNESS_FIXED_COUNT
        and len(tuple(interface.r1_consumers)) == EXPECTED_R1_CONSUMER_COUNT
        and len(tuple(foundation.one_hole_x_items)) == EXPECTED_ONE_HOLE_X_COUNT
        and len(tuple(campaign.proposals)) == EXPECTED_ROUTE_PROPOSAL_COUNT
        and len(tuple(campaign.selected_cut_tied_proposal_ids))
        == EXPECTED_SELECTED_CUT_SCIENTIFIC_TIE_COUNT
        and len(groups) == EXPECTED_CO_MINIMAL_LITERAL_CUT_COUNT
        and histogram == {
            "A_plus_entrance": EXPECTED_CO_MINIMAL_A_PLUS_CUT_COUNT,
            "T_minus_entrance": EXPECTED_CO_MINIMAL_T_MINUS_CUT_COUNT,
            "clean_R2_plus_supplier": EXPECTED_CO_MINIMAL_CLEAN_R2_CUT_COUNT,
        }
        and a_operations == tuple(sorted(cut_operation_ids))
        and getattr(bindings, "source_state", None) is not None,
        "live Plan-21/22 handoff differs from its finite inherited controls",
    )
    expected = {
        "source_future_id": SOURCE_FUTURE_ID,
        "source_weight": EXPECTED_SOURCE_WEIGHT,
        "old_V": list(EXPECTED_OLD_V_CELLS),
        "zero_operation_count": EXPECTED_ZERO_OPERATION_COUNT,
        "exact_full_witness_fixed_count": (
            EXPECTED_EXACT_FULL_WITNESS_FIXED_COUNT
        ),
        "interface_atlas_id": EXPECTED_PLAN22_INTERFACE_ATLAS_ID,
        "context_foundation_id": EXPECTED_PLAN22_CONTEXT_FOUNDATION_ID,
        "route_campaign_id": EXPECTED_PLAN22_ROUTE_CAMPAIGN_ID,
        "route_proposal_count": EXPECTED_ROUTE_PROPOSAL_COUNT,
        "selected_cut_scientific_tie_count": (
            EXPECTED_SELECTED_CUT_SCIENTIFIC_TIE_COUNT
        ),
        "co_minimal_literal_cut_count": EXPECTED_CO_MINIMAL_LITERAL_CUT_COUNT,
        "co_minimal_cut_kind_histogram": histogram,
    }
    _require(dict(producer) == expected,
             "compact handoff summary differs from live upstream objects")
    report = {
        "kind": "plan23_independent_live_handoff", "status": "passed",
        "source_weight": source.weight,
        "zero_operation_count": len(tuple(zero_closures.z2.operations)),
        "route_proposal_count": len(tuple(campaign.proposals)),
        "co_minimal_cut_kind_histogram": histogram,
        "seven_A_operations_rebound": True,
    }
    report["control_sha256"] = stable_digest(report)
    return report


def _direct_binding_summaries(
    *, cuts: Sequence[IndependentCut],
    contracts: Sequence[IndependentContract],
    incidences: Sequence[IndependentIngress],
    candidates: Sequence[IndependentCandidate], synthesis_complete: bool,
) -> tuple[dict[str, object], ...]:
    """Reconstruct every non-composite supplier/contract pairing."""

    contracts_by_cut: dict[str, set[str]] = {}
    for contract in contracts:
        if contract.suffix_compatible:
            contracts_by_cut.setdefault(contract.cut_id, set()).add(
                contract.contract_id
            )
    cut_by_id = {row.cut_id: row for row in cuts}
    rows = []

    def add(
        *, kind: str, supplier_id: str, cut_id: str, contract_id: str,
        operation_id: str, endpoint: TermWitness, disposition: str,
    ) -> None:
        rows.append({
            "supplier_kind": kind,
            "route_kind": {
                "existing_service": "direct_existing_service",
                "weight3_atom": "direct_weight3_atom",
            }[kind],
            "supplier_id": supplier_id, "cut_id": cut_id,
            "contract_id": contract_id, "operation_id": operation_id,
            "operation_ids": [operation_id],
            "target_match_disposition": disposition,
            "target_endpoint_witness_id": endpoint.term_sha256,
            "connector_join_id": None, "connector_service_id": None,
            "connector_endpoint_disposition": None,
            "connector_extra_output_count": 0,
        })

    for incidence in incidences:
        if incidence.source_status != "source_ready":
            continue
        cut = cut_by_id[incidence.cut_id]
        endpoints = tuple(
            row for row in incidence.service.operation.produced_terms
            if _classify_endpoint(cut.missing_witness, row)
            in {"exact_full_witness", "gauge_equivalent"}
        )
        if len(endpoints) != 1:
            continue
        disposition = _classify_endpoint(cut.missing_witness, endpoints[0])
        for contract_id in sorted(
            contracts_by_cut.get(cut.cut_id, set())
            & set(incidence.contract_ids)
        ):
            add(
                kind="existing_service", supplier_id=incidence.service.service_id,
                cut_id=cut.cut_id, contract_id=contract_id,
                operation_id=_operation_id(incidence.service.operation),
                endpoint=endpoints[0], disposition=disposition,
            )
    if synthesis_complete:
        for candidate in candidates:
            if not (
                candidate.match_disposition
                in {"exact_full_witness", "gauge_equivalent"}
                and candidate.orientation == "toward_target"
                and not candidate.missing_from_source
            ):
                continue
            for cut_id in candidate.cut_ids:
                cut = cut_by_id.get(cut_id)
                if cut is None:
                    continue
                endpoints = tuple(
                    row for row in candidate.produced_terms
                    if _classify_endpoint(cut.missing_witness, row)
                    in {"exact_full_witness", "gauge_equivalent"}
                )
                if len(endpoints) != 1:
                    continue
                disposition = _classify_endpoint(
                    cut.missing_witness, endpoints[0]
                )
                for contract_id in sorted(contracts_by_cut.get(cut_id, ())):
                    add(
                        kind="weight3_atom", supplier_id=candidate.candidate_id,
                        cut_id=cut_id, contract_id=contract_id,
                        operation_id=candidate.candidate_id,
                        endpoint=endpoints[0], disposition=disposition,
                    )
    return tuple(sorted(rows, key=stable_digest))


@dataclass(frozen=True, slots=True)
class IndependentConnectorJoin:
    candidate_id: str
    connector_service_id: str
    connector_operation: object
    target_operation: object
    residual_witness_id: str
    connector_endpoint_witness_id: str
    endpoint_disposition: str
    target_match_disposition: str
    extra_produced_witness_ids: tuple[str, ...]
    gauge_normalizations: tuple[Mapping[str, object], ...]
    provenance_ids: tuple[str, ...]
    source_population_sha256: str
    result_population_sha256: str
    peak_weight: int
    join_id: str

    def payload(self) -> dict[str, object]:
        return {
            "schema": "plan23_one_connector_join_v1",
            "candidate_id": self.candidate_id,
            "connector_service_id": self.connector_service_id,
            "operation_ids": [
                _operation_id(self.connector_operation),
                _operation_id(self.target_operation),
            ],
            "residual_witness_id": self.residual_witness_id,
            "connector_endpoint_witness_id": (
                self.connector_endpoint_witness_id
            ),
            "endpoint_disposition": self.endpoint_disposition,
            "target_match_disposition": self.target_match_disposition,
            "extra_produced_witness_ids": list(
                self.extra_produced_witness_ids
            ),
            "gauge_normalizations": [dict(row)
                                      for row in self.gauge_normalizations],
            "provenance_ids": list(self.provenance_ids),
            "source_population_sha256": self.source_population_sha256,
            "result_population_sha256": self.result_population_sha256,
            "peak_weight": self.peak_weight,
            "source_ready": True, "exact_zero_replayed": True,
        }

    def to_data(self) -> dict[str, object]:
        return {**self.payload(), "join_id": self.join_id}


@dataclass(frozen=True, slots=True)
class IndependentBinding:
    supplier_kind: str
    supplier_id: str
    cut_id: str
    contract_id: str
    operation: object
    target_witness_id: str
    target_endpoint_witness_id: str
    target_match_disposition: str
    connector_join: IndependentConnectorJoin | None
    binding_id: str

    @property
    def route_kind(self) -> str:
        return {
            "existing_service": "direct_existing_service",
            "weight3_atom": "direct_weight3_atom",
            "weight3_atom_one_connector": (
                "one_connector_then_weight3_atom"
            ),
        }[self.supplier_kind]

    @property
    def operation_sequence(self) -> tuple[object, ...]:
        if self.connector_join is None:
            return (self.operation,)
        return (
            self.connector_join.connector_operation,
            self.connector_join.target_operation,
        )

    def payload(self) -> dict[str, object]:
        return {
            "schema": "plan23_supplier_contract_binding_v2",
            "supplier_kind": self.supplier_kind,
            "route_kind": self.route_kind, "supplier_id": self.supplier_id,
            "cut_id": self.cut_id, "contract_id": self.contract_id,
            "operation_id": _operation_id(self.operation),
            "operation_ids": [_operation_id(row)
                              for row in self.operation_sequence],
            "target_witness_id": self.target_witness_id,
            "target_endpoint_witness_id": self.target_endpoint_witness_id,
            "target_match_disposition": self.target_match_disposition,
            "connector_join_id": (
                None if self.connector_join is None
                else self.connector_join.join_id
            ),
        }

    def to_data(self) -> dict[str, object]:
        return {
            **self.payload(),
            "connector_join": (
                None if self.connector_join is None
                else self.connector_join.to_data()
            ),
            "binding_id": self.binding_id,
        }

    def summary(self) -> dict[str, object]:
        return {
            key: value for key, value in self.payload().items()
            if key != "schema" and key != "target_witness_id"
        } | {
            "connector_service_id": (
                None if self.connector_join is None
                else self.connector_join.connector_service_id
            ),
            "connector_endpoint_disposition": (
                None if self.connector_join is None
                else self.connector_join.endpoint_disposition
            ),
            "connector_extra_output_count": (
                0 if self.connector_join is None
                else len(self.connector_join.extra_produced_witness_ids)
            ),
        }


@dataclass(frozen=True, slots=True)
class IndependentReplay:
    binding: IndependentBinding
    outcome: str
    failed_stage: str | None
    stages: tuple[Mapping[str, object], ...]
    entrance_cooutput_witness_ids: tuple[str, ...]
    entrance_surviving_cooutput_witness_ids: tuple[str, ...]
    entrance_cooutput_fate: str
    entrance_failure_reason: str | None
    prefix_state_key_id: str | None
    final_state: object | None
    repaired_old_v_cells: tuple[int, ...]
    damaged_v_cells: tuple[int, ...]
    result_weight: int | None
    peak_weight: int
    prefix_sealed_anchor_preserved: bool
    prefix_protected_m_preserved: bool
    strict_old_v_repair: bool
    closed_target: bool
    replay_id: str

    def payload(self) -> dict[str, object]:
        return {
            "schema": "plan23_supplier_route_replay_v1",
            "binding_id": self.binding.binding_id,
            "supplier_kind": self.binding.supplier_kind,
            "route_kind": self.binding.route_kind,
            "supplier_id": self.binding.supplier_id,
            "cut_id": self.binding.cut_id,
            "contract_id": self.binding.contract_id,
            "outcome": self.outcome, "failed_stage": self.failed_stage,
            "stages": [dict(row) for row in self.stages],
            "entrance_cooutput_witness_ids": list(
                self.entrance_cooutput_witness_ids
            ),
            "entrance_surviving_cooutput_witness_ids": list(
                self.entrance_surviving_cooutput_witness_ids
            ),
            "entrance_cooutput_fate": self.entrance_cooutput_fate,
            "entrance_failure_reason": self.entrance_failure_reason,
            "prefix_state_key_id": self.prefix_state_key_id,
            "final_state_key_id": (
                None if self.final_state is None
                else self.final_state.state_key_id
            ),
            "repaired_old_v_cells": list(self.repaired_old_v_cells),
            "damaged_v_cells": list(self.damaged_v_cells),
            "result_weight": self.result_weight,
            "peak_weight": self.peak_weight,
            "prefix_sealed_anchor_preserved": (
                self.prefix_sealed_anchor_preserved
            ),
            "prefix_protected_m_preserved": (
                self.prefix_protected_m_preserved
            ),
            "strict_old_v_repair": self.strict_old_v_repair,
            "closed_target": self.closed_target,
        }

    def summary(self) -> dict[str, object]:
        return {
            "binding_id": self.binding.binding_id,
            "supplier_kind": self.binding.supplier_kind,
            "route_kind": self.binding.route_kind,
            "cut_id": self.binding.cut_id,
            "contract_id": self.binding.contract_id,
            "outcome": self.outcome, "failed_stage": self.failed_stage,
            "entrance_cooutput_count": len(
                self.entrance_cooutput_witness_ids
            ),
            "entrance_cooutput_witness_ids": list(
                self.entrance_cooutput_witness_ids
            ),
            "entrance_surviving_cooutput_witness_ids": list(
                self.entrance_surviving_cooutput_witness_ids
            ),
            "entrance_cooutput_fate": self.entrance_cooutput_fate,
            "entrance_failure_reason": self.entrance_failure_reason,
            "prefix_applied": self.prefix_state_key_id is not None,
            "supplier_stage_count": sum(
                str(row["stage"]).startswith("supplier")
                for row in self.stages
            ),
            "gauge_resolution_count": sum(
                len(tuple(row["gauge_resolutions"])) for row in self.stages
            ),
            "result_weight": self.result_weight,
            "peak_weight": self.peak_weight,
            "prefix_sealed_anchor_preserved": (
                self.prefix_sealed_anchor_preserved
            ),
            "prefix_protected_m_preserved": (
                self.prefix_protected_m_preserved
            ),
            "strict_old_v_repair": self.strict_old_v_repair,
            "closed_target": self.closed_target,
        }


def _endpoint_disposition(
    demanded: TermWitness, supplied: TermWitness,
) -> str | None:
    if supplied == demanded:
        return "exact_full_witness"
    if (supplied.term_key == demanded.term_key
            and _full_class_id(supplied) == _full_class_id(demanded)):
        return "gauge_equivalent"
    return None


def _target_operation(candidate: IndependentCandidate) -> object:
    from u3_plan20_ports import LiteralOperation

    return LiteralOperation(
        candidate.candidate_id, "tier1_producer_transport_composite",
        candidate.shell_id, candidate.required_terms, candidate.produced_terms,
        "plan23_target_incident_weight3_relation", None, candidate,
    )


def _canonical_live_witnesses(
    values: Iterable[TermWitness],
) -> tuple[TermWitness, ...] | None:
    rows = tuple(sorted(values, key=_witness_sort_key))
    if (not rows or len({row.term_key for row in rows}) != len(rows)
            or len({row.column for row in rows}) != len(rows)):
        return None
    return rows


def _normalize_live_witnesses(
    values: Sequence[TermWitness], *, anchor_columns: set[int],
) -> tuple[TermWitness, ...] | None:
    pending: dict[tuple[int, Sparse], list[TermWitness]] = {}
    for witness in values:
        inverse = witness.column, _negate_sparse(witness.entries)
        if pending.get(inverse):
            if witness.column in anchor_columns:
                return None
            pending[inverse].pop()
            if not pending[inverse]:
                del pending[inverse]
        else:
            pending.setdefault(witness.term_key, []).append(witness)
    return _canonical_live_witnesses(
        witness for bucket in pending.values() for witness in bucket
    )


def _gauge_adapter(
    *, stage: str, operation_id: str,
    required: TermWitness, live: TermWitness,
) -> dict[str, object]:
    payload = {
        "schema": "plan23_connector_gauge_normalization_v1",
        "stage": stage, "operation_id": operation_id,
        "required_witness_id": required.term_sha256,
        "live_witness_id": live.term_sha256,
    }
    return {**payload, "adapter_id": stable_digest(payload)}


def _prefix_apply(
    live_terms: tuple[TermWitness, ...], peak: int,
    adapters: tuple[Mapping[str, object], ...], operation: object,
    *, stage: str,
) -> tuple[
    tuple[TermWitness, ...] | None, int,
    tuple[Mapping[str, object], ...], str,
]:
    from u3_anchor import fixed_anchor

    required, produced = _operation_sides(operation)
    operation_id = _operation_id(operation)
    if not _zero_sides(required, produced):
        return None, peak, adapters, "open_tensor_relation"
    live = {row.term_key: row for row in live_terms}
    selected = []
    added = []
    for wanted in required:
        present = live.get(wanted.term_key)
        if present is None:
            return None, peak, adapters, "required_exact_source_absent"
        disposition = _endpoint_disposition(wanted, present)
        if disposition is None:
            return (None, peak, adapters,
                    "required_exact_source_signing_mismatch")
        selected.append(present)
        if disposition == "gauge_equivalent":
            added.append(_gauge_adapter(
                stage=stage, operation_id=operation_id,
                required=wanted, live=present,
            ))
    anchor = set(fixed_anchor().indices)
    if any(row.column in anchor for row in selected):
        return None, peak, adapters, "sealed_anchor_consumption"
    selected_keys = {row.term_key for row in selected}
    remaining = tuple(row for row in live_terms
                      if row.term_key not in selected_keys)
    peak = max(peak, len(remaining) + len(produced))
    if peak > 32:
        return None, peak, adapters, "positive_expansion_frontier"
    normalized = _normalize_live_witnesses(
        remaining + produced, anchor_columns=anchor,
    )
    if normalized is None:
        return None, peak, adapters, "repeated_support_column"
    if _term_sum(normalized) != _term_sum(live_terms):
        return None, peak, adapters, "open_tensor_boundary_changed"
    return normalized, peak, adapters + tuple(added), "applied"


def _population_digest(values: Sequence[TermWitness], role: str) -> str:
    return stable_digest({
        "schema": "plan23_connector_population_v1", "role": role,
        "witness_ids": sorted(row.term_sha256 for row in values),
    })


def _one_connector_join(
    candidate: IndependentCandidate, service: IndependentService,
    source_terms: Sequence[TermWitness],
) -> IndependentConnectorJoin | None:
    from u3_plan20_ports import LiteralOperation

    if (candidate.match_disposition not in {
            "exact_full_witness", "gauge_equivalent"}
            or candidate.orientation != "toward_target"
            or len(candidate.required_terms) + len(candidate.produced_terms) != 3
            or len(candidate.missing_from_source) != 1
            or type(service.operation) is not LiteralOperation):
        return None
    residual = candidate.missing_from_source[0]
    connector = service.operation
    target = _target_operation(candidate)
    if not (_zero_sides(*_operation_sides(connector))
            and _zero_sides(*_operation_sides(target))):
        return None
    endpoint_matches = tuple(
        (row, _endpoint_disposition(residual, row))
        for row in connector.produced_terms
        if _endpoint_disposition(residual, row) is not None
    )
    if len(endpoint_matches) != 1:
        return None
    endpoint, endpoint_disposition = endpoint_matches[0]
    target_matches = tuple(
        (row, _endpoint_disposition(candidate.target_witness, row))
        for row in target.produced_terms
        if _endpoint_disposition(candidate.target_witness, row) is not None
    )
    if (len(target_matches) != 1
            or target_matches[0][1] != candidate.match_disposition):
        return None
    live = _canonical_live_witnesses(source_terms)
    if live is None:
        return None
    peak = len(live)
    adapters: tuple[Mapping[str, object], ...] = ()
    for stage, operation in (("connector", connector), ("target", target)):
        live, peak, adapters, reason = _prefix_apply(
            live, peak, adapters, operation, stage=stage,
        )
        if live is None or reason != "applied":
            return None
    if not any(_endpoint_disposition(candidate.target_witness, row)
               is not None for row in live):
        return None
    extra = tuple(sorted(set(
        row.term_sha256 for row in connector.produced_terms if row != endpoint
    ) | {
        row.term_sha256 for row in candidate.produced_terms
        if _endpoint_disposition(candidate.target_witness, row) is None
    }))
    provenance = {
        candidate.candidate_id, str(candidate.payload["support_id"]),
        service.service_id, service.source_id,
        _operation_id(connector), _operation_id(target),
    }
    provenance.update(str(row) for row in candidate.payload["provenance_ids"])
    provenance.update(service.provenance_ids)
    if not all(_valid_id(row) for row in provenance):
        return None
    values = dict(
        candidate_id=candidate.candidate_id,
        connector_service_id=service.service_id,
        connector_operation=connector, target_operation=target,
        residual_witness_id=residual.term_sha256,
        connector_endpoint_witness_id=endpoint.term_sha256,
        endpoint_disposition=str(endpoint_disposition),
        target_match_disposition=candidate.match_disposition,
        extra_produced_witness_ids=extra,
        gauge_normalizations=tuple(sorted(
            adapters, key=lambda row: str(row["adapter_id"])
        )),
        provenance_ids=tuple(sorted(provenance)),
        source_population_sha256=_population_digest(
            source_terms, "named_source"
        ),
        result_population_sha256=_population_digest(
            live, "joined_prefix_result"
        ),
        peak_weight=peak,
    )
    provisional = IndependentConnectorJoin(**values, join_id="")
    return IndependentConnectorJoin(
        **values, join_id=stable_digest(provisional.payload())
    )


def _make_binding(**values: object) -> IndependentBinding:
    provisional = IndependentBinding(**values, binding_id="")
    return IndependentBinding(
        **values, binding_id=stable_digest(provisional.payload())
    )


def _independent_bindings(
    *, cuts: Sequence[IndependentCut],
    contracts: Sequence[IndependentContract],
    incidences: Sequence[IndependentIngress],
    services: Sequence[IndependentService],
    candidates: Sequence[IndependentCandidate], synthesis_complete: bool,
    source_terms: Sequence[TermWitness],
) -> tuple[IndependentBinding, ...]:
    cuts_by_id = {row.cut_id: row for row in cuts}
    contracts_by_cut: dict[str, set[str]] = {}
    for row in contracts:
        if row.suffix_compatible:
            contracts_by_cut.setdefault(row.cut_id, set()).add(row.contract_id)
    rows = []

    def endpoint(operation: object, target: TermWitness) -> tuple[
        TermWitness, str,
    ] | None:
        matches = tuple(
            (row, _endpoint_disposition(target, row))
            for row in _operation_sides(operation)[1]
            if _endpoint_disposition(target, row) is not None
        )
        if len(matches) != 1:
            return None
        return matches[0][0], str(matches[0][1])

    for incidence in incidences:
        if incidence.source_status != "source_ready":
            continue
        cut = cuts_by_id[incidence.cut_id]
        found = endpoint(incidence.service.operation, cut.missing_witness)
        if found is None:
            continue
        witness, disposition = found
        allowed = set(incidence.contract_ids)
        for contract_id in sorted(
                contracts_by_cut.get(cut.cut_id, set()) & allowed):
            rows.append(_make_binding(
                supplier_kind="existing_service",
                supplier_id=incidence.service.service_id,
                cut_id=cut.cut_id, contract_id=contract_id,
                operation=incidence.service.operation,
                target_witness_id=cut.missing_witness.term_sha256,
                target_endpoint_witness_id=witness.term_sha256,
                target_match_disposition=disposition,
                connector_join=None,
            ))
    if synthesis_complete:
        constructors = tuple(row for row in candidates
                             if row.match_disposition in {
                                 "exact_full_witness", "gauge_equivalent"}
                             and row.orientation == "toward_target"
                             and not row.missing_from_source)
        for candidate in constructors:
            operation = _target_operation(candidate)
            for cut_id in candidate.cut_ids:
                cut = cuts_by_id.get(cut_id)
                if cut is None:
                    continue
                found = endpoint(operation, cut.missing_witness)
                if found is None:
                    continue
                witness, disposition = found
                for contract_id in sorted(contracts_by_cut.get(cut_id, ())):
                    rows.append(_make_binding(
                        supplier_kind="weight3_atom",
                        supplier_id=candidate.candidate_id,
                        cut_id=cut_id, contract_id=contract_id,
                        operation=operation,
                        target_witness_id=cut.missing_witness.term_sha256,
                        target_endpoint_witness_id=witness.term_sha256,
                        target_match_disposition=disposition,
                        connector_join=None,
                    ))
        by_output: dict[tuple[int, Sparse], list[IndependentService]] = {}
        for service in services:
            for produced in _operation_sides(service.operation)[1]:
                by_output.setdefault(produced.term_key, []).append(service)
        join_candidates = tuple(row for row in candidates
                                if row.match_disposition in {
                                    "exact_full_witness", "gauge_equivalent"}
                                and row.orientation == "toward_target"
                                and len(row.missing_from_source) == 1)
        joins: dict[str, IndependentConnectorJoin] = {}
        by_candidate = {row.candidate_id: row for row in join_candidates}
        for candidate in join_candidates:
            for service in by_output.get(
                    candidate.missing_from_source[0].term_key, ()):
                join = _one_connector_join(candidate, service, source_terms)
                if join is not None:
                    joins.setdefault(join.join_id, join)
        for join in sorted(joins.values(), key=lambda row: row.join_id):
            candidate = by_candidate[join.candidate_id]
            for cut_id in candidate.cut_ids:
                cut = cuts_by_id.get(cut_id)
                if cut is None:
                    continue
                found = endpoint(join.target_operation, cut.missing_witness)
                if found is None:
                    continue
                witness, disposition = found
                for contract_id in sorted(contracts_by_cut.get(cut_id, ())):
                    rows.append(_make_binding(
                        supplier_kind="weight3_atom_one_connector",
                        supplier_id=join.join_id, cut_id=cut_id,
                        contract_id=contract_id,
                        operation=join.target_operation,
                        target_witness_id=cut.missing_witness.term_sha256,
                        target_endpoint_witness_id=witness.term_sha256,
                        target_match_disposition=disposition,
                        connector_join=join,
                    ))
    return tuple(sorted({row.binding_id: row for row in rows}.values(),
                        key=lambda row: row.binding_id))


def _route_stage(stage: str, transition: object) -> dict[str, object]:
    return {
        "stage": stage, "operation_id": transition.operation_id,
        "reason": transition.reason,
        "source_state_key_id": transition.before.state_key_id,
        "result_state_key_id": (
            None if transition.after is None
            else transition.after.state_key_id
        ),
        "missing_witness_ids": list(sorted(set(
            transition.missing_required_witness_ids
        ))),
        "gauge_resolutions": [list(row) for row in sorted(set(
            transition.gauge_resolutions
        ))],
    }


def _protected_m_state(state: object) -> tuple[TermWitness, tuple[str, ...]]:
    from u3_plan21_grammar import compile_named_bindings

    wanted = compile_named_bindings().m
    rows = tuple(row for row in state.view.terms
                 if row.witness.term_key == wanted.term_key)
    _require(len(rows) == 1 and rows[0].witness == wanted,
             "route source lost protected m")
    return rows[0].witness, rows[0].owners


def _same_protected_m_state(
    state: object, expected: tuple[TermWitness, tuple[str, ...]],
) -> bool:
    rows = tuple(row for row in state.view.terms
                 if row.witness.term_key == expected[0].term_key)
    return len(rows) == 1 and (rows[0].witness, rows[0].owners) == expected


def _same_anchor_state(state: object, source: object) -> bool:
    from u3_anchor import fixed_anchor

    columns = set(fixed_anchor().indices)

    def rows(value: object) -> dict[int, tuple[TermWitness, tuple[str, ...]]]:
        return {
            row.witness.column: (row.witness, row.owners)
            for row in value.view.terms if row.witness.column in columns
        }
    return rows(state) == rows(source)


def _known_r1_inverse(foundation: object, operation: object) -> bool:
    atlas = foundation.interface_atlas
    required, produced = _operation_sides(operation)
    return (
        required == tuple(sorted((
            atlas.witness_for("X_plus"), atlas.witness_for("R1_minus"),
        ), key=lambda row: row.term_key))
        and produced == (atlas.witness_for("A_plus"),)
    )


def _independent_replay(
    binding: IndependentBinding, cut: IndependentCut,
    contract: IndependentContract, foundation: object,
) -> IndependentReplay:
    from u3_plan22_context import (
        ExactContextState, apply_context_operation, apply_named_repair,
    )
    from u3_plan22_search import closed_target_state

    chart_by_id = {_item_id(row): row for row in foundation.one_hole_x_items}
    chart = chart_by_id[contract.chart_item_id]
    resources = _chart_resources(chart)
    source = ExactContextState.create(
        foundation.source_state.view, remaining_resource_ids=resources,
    )
    source_m = _protected_m_state(source)
    transitions: list[tuple[str, object]] = []

    def apply(
        state: object, operation: object, stage: str, kind: str,
        consume: Sequence[str] = (),
    ) -> object:
        transition = apply_context_operation(
            state, operation, step_kind=kind,
            consume_resource_ids=consume,
            maximum_context_operations=2, maximum_peak_weight=32,
        )
        transitions.append((stage, transition))
        return transition

    failure = None
    outcome = "applied"
    final = None
    supplier_steps = (
        ((binding.operation, "supplier"),)
        if binding.connector_join is None else (
            (binding.connector_join.connector_operation,
             "supplier_connector"),
            (binding.connector_join.target_operation, "supplier_target"),
        )
    )
    state = source
    prefix_state = None
    for operation, stage in supplier_steps:
        transition = apply(state, operation, stage, "context")
        if transition.after is None:
            failure, outcome = stage, "prefix_blocked"
            break
        state = transition.after
        if not _same_protected_m_state(state, source_m):
            failure, outcome = stage, "protected_m_changed"
            break
    else:
        prefix_state = state

    if prefix_state is not None:
        state = ExactContextState.create(
            prefix_state.view, remaining_resource_ids=resources,
        )
        sequence = (
            (cut.operation, "A_entrance", "context", ()),
            (foundation.operation_by_id[
                foundation.direct_a_expansion_operation_id
            ], "A_expansion", "macro", ()),
            (foundation.operation_by_id[
                contract.r1_consumer_operation_id
            ], "R1_consumer", "context", ()),
            (chart.normal_form, "X_chart", "chart", resources),
        )
        for operation, stage, kind, consume in sequence:
            if stage == "R1_consumer" and _known_r1_inverse(
                    foundation, operation):
                failure, outcome = stage, "known_R1_inverse_loop"
                break
            transition = apply(state, operation, stage, kind, consume)
            if (stage == "A_entrance"
                    and binding.target_match_disposition
                    == "gauge_equivalent"):
                _require(
                    (binding.target_witness_id,
                     binding.target_endpoint_witness_id)
                    in transition.gauge_resolutions,
                    "gauge target reached A without explicit resolution",
                )
            if transition.after is None:
                failure, outcome = stage, "suffix_blocked"
                break
            state = transition.after
        else:
            repair = apply_named_repair(state, maximum_peak_weight=32)
            transitions.append(("repair", repair))
            if repair.after is None:
                failure, outcome = "repair", "suffix_blocked"
            else:
                final = repair.after

    stages = tuple(_route_stage(stage, transition)
                   for stage, transition in transitions)
    cooutput_ids = tuple(sorted(
        row.term_sha256 for row in cut.visible_cooutputs
    ))
    entrance_transitions = tuple(
        transition for stage, transition in transitions
        if stage == "A_entrance"
    )
    surviving_cooutput_ids: tuple[str, ...] = ()
    entrance_failure_reason = None
    if not entrance_transitions:
        entrance_cooutput_fate = "not_reached"
    else:
        entrance_transition = entrance_transitions[-1]
        if entrance_transition.after is None:
            entrance_cooutput_fate = "entrance_blocked"
            entrance_failure_reason = entrance_transition.reason
        else:
            live_ids = {
                row.witness.term_sha256
                for row in entrance_transition.after.view.terms
            }
            surviving_cooutput_ids = tuple(sorted(
                set(cooutput_ids) & live_ids
            ))
            if not cooutput_ids:
                entrance_cooutput_fate = "no_visible_cooutputs"
            elif len(surviving_cooutput_ids) == len(cooutput_ids):
                entrance_cooutput_fate = "all_survive"
            elif surviving_cooutput_ids:
                entrance_cooutput_fate = "partially_canceled"
            else:
                entrance_cooutput_fate = "all_canceled"
    prefix_anchor = (
        prefix_state is not None and _same_anchor_state(prefix_state, source)
    )
    prefix_m = (
        prefix_state is not None
        and _same_protected_m_state(prefix_state, source_m)
    )
    old_v = set(source.view.profile.v_cells)
    if final is None:
        repaired = damaged = ()
        result_weight = None
        peak = max((
            transition.after.peak_weight
            for _, transition in transitions if transition.after is not None
        ), default=source.peak_weight)
        strict = closed = False
    else:
        new_v = set(final.view.profile.v_cells)
        repaired = tuple(sorted(old_v - new_v))
        damaged = tuple(sorted(new_v - old_v))
        result_weight = final.weight
        peak = final.peak_weight
        strict = bool(repaired) and _same_protected_m_state(final, source_m)
        closed = closed_target_state(final)
    provisional = IndependentReplay(
        binding, outcome, failure, stages,
        cooutput_ids, surviving_cooutput_ids, entrance_cooutput_fate,
        entrance_failure_reason,
        None if prefix_state is None else prefix_state.state_key_id,
        final, repaired, damaged, result_weight, peak,
        prefix_anchor, prefix_m, strict, closed, "",
    )
    return IndependentReplay(
        binding, outcome, failure, stages,
        cooutput_ids, surviving_cooutput_ids, entrance_cooutput_fate,
        entrance_failure_reason,
        provisional.prefix_state_key_id, final, repaired, damaged,
        result_weight, peak, prefix_anchor, prefix_m, strict, closed,
        stable_digest(provisional.payload()),
    )


def independent_route_report(
    *, producer: Mapping[str, object], cuts: Sequence[IndependentCut],
    contracts: Sequence[IndependentContract],
    incidences: Sequence[IndependentIngress],
    services: Sequence[IndependentService],
    candidates: Sequence[IndependentCandidate], synthesis_complete: bool,
    source_terms: Sequence[TermWitness], foundation: object,
    cut_atlas_id: str, contract_atlas_id: str, ingress_atlas_id: str,
    synthesis_result_id: str, maximum_attempts: int,
) -> tuple[dict[str, object], tuple[IndependentBinding, ...],
           tuple[IndependentReplay, ...]]:
    bindings = _independent_bindings(
        cuts=cuts, contracts=contracts, incidences=incidences,
        services=services, candidates=candidates,
        synthesis_complete=synthesis_complete, source_terms=source_terms,
    )
    schedule = stable_digest([row.to_data() for row in bindings])
    cut_by_id = {row.cut_id: row for row in cuts}
    contract_by_id = {row.contract_id: row for row in contracts}
    replays = tuple(sorted((
        _independent_replay(
            row, cut_by_id[row.cut_id], contract_by_id[row.contract_id],
            foundation,
        ) for row in bindings[:maximum_attempts]
    ), key=lambda row: row.binding.binding_id))
    cursor = None
    if len(bindings) > maximum_attempts:
        next_row = bindings[maximum_attempts]
        cursor_payload = {
            "schema": "plan23_supplier_route_cursor_v1",
            "schedule_sha256": schedule,
            "next_ordinal": maximum_attempts,
            "next_binding_id": next_row.binding_id,
            "processed_prefix_sha256": stable_digest([
                row.binding.binding_id for row in replays
            ]),
            "processed_result_prefix_sha256": stable_digest([
                [row.binding.binding_id, row.replay_id] for row in replays
            ]),
            "maximum_attempts": maximum_attempts,
        }
        cursor = {**cursor_payload,
                  "cursor_id": stable_digest(cursor_payload)}
    campaign_payload = {
        "schema": "plan23_supplier_route_campaign_v1",
        "cut_atlas_id": cut_atlas_id,
        "contract_atlas_id": contract_atlas_id,
        "existing_ingress_atlas_id": ingress_atlas_id,
        "synthesis_result_id": synthesis_result_id,
        "binding_ids": [row.binding_id for row in bindings],
        "replay_ids": [row.replay_id for row in replays],
        "cursor": cursor,
        "upstream_synthesis_complete": synthesis_complete,
    }
    binding_summaries = [row.summary() for row in bindings]
    replay_summaries = [row.summary() for row in replays]
    connector_hist = dict(sorted(Counter(
        row.connector_join.endpoint_disposition for row in bindings
        if row.connector_join is not None
    ).items()))
    pair_schedule = _supplier_arm_schedule(bindings)
    expected = {
        **campaign_payload, "campaign_id": stable_digest(campaign_payload),
        "complete": cursor is None and synthesis_complete,
        "binding_count": len(bindings),
        "processed_binding_count": len(replays),
        "outcome_histogram": dict(sorted(Counter(
            row.outcome for row in replays
        ).items())),
        "failed_stage_histogram": dict(sorted(Counter(
            str(row.failed_stage) for row in replays
            if row.failed_stage is not None
        ).items())),
        "binding_route_kind_histogram": dict(sorted(Counter(
            row.route_kind for row in bindings
        ).items())),
        "replay_route_kind_histogram": dict(sorted(Counter(
            row.binding.route_kind for row in replays
        ).items())),
        "one_connector_binding_count": sum(
            row.connector_join is not None for row in bindings
        ),
        "source_ready_supplier_arm_pair_count": len(pair_schedule),
        "supplier_arm_pair_schedule_sha256": stable_digest(pair_schedule),
        "maximum_contracts_per_supplier_arm_pair": max((
            len(row["contract_ids"]) for row in pair_schedule
        ), default=0),
        "one_connector_replay_count": sum(
            row.binding.supplier_kind == "weight3_atom_one_connector"
            for row in replays
        ),
        "connector_endpoint_histogram": connector_hist,
        "declared_connector_gauge_adapter_count": sum(
            len(row.connector_join.gauge_normalizations)
            for row in bindings if row.connector_join is not None
        ),
        "applied_route_gauge_resolution_count": sum(
            len(tuple(stage["gauge_resolutions"]))
            for row in replays for stage in row.stages
        ),
        "strict_repair_count": sum(row.strict_old_v_repair for row in replays),
        "closed_target_count": sum(row.closed_target for row in replays),
        "binding_summary_rows": binding_summaries,
        "replay_summary_rows": replay_summaries,
        "bindings": [], "replays": [],
    }
    _require(dict(producer) == expected,
             "supplier routes differ from independent reverse-index/replay")
    report = {
        "kind": "plan23_independent_literal_routes", "status": "passed",
        "binding_count": len(bindings),
        "one_connector_binding_count": sum(
            row.connector_join is not None for row in bindings
        ),
        "processed_binding_count": len(replays),
        "full_connector_literal_replay_performed": True,
        "all_binding_ids_reconstructed": True,
        "all_replay_ids_reconstructed": True,
    }
    report["control_sha256"] = stable_digest(report)
    return report, bindings, replays


def _supplier_arm_schedule(values: Sequence[object]) -> list[dict[str, object]]:
    pair_contracts: dict[tuple[str, str, str], set[str]] = {}
    for row in values:
        pair_contracts.setdefault((
            str(getattr(row, "supplier_kind")),
            str(getattr(row, "supplier_id")), str(getattr(row, "cut_id")),
        ), set()).add(str(getattr(row, "contract_id")))
    result = [{
        "supplier_kind": key[0], "supplier_id": key[1], "cut_id": key[2],
        "contract_ids": sorted(contract_ids),
    } for key, contract_ids in sorted(pair_contracts.items())]
    _require(
        len(result) <= 10_000
        and all(len(row["contract_ids"]) <= 16 for row in result),
        "independent supplier/arm schedule exceeds the declared finite cap",
    )
    return result


def independent_residual_report(
    *, producer: Mapping[str, object],
    candidates: Sequence[IndependentCandidate],
    synthesis_result_id: str, synthesis_complete: bool,
) -> dict[str, object]:
    exact_rows = tuple(row for row in candidates
                       if row.orientation == "toward_target"
                       and row.match_disposition
                       in {"exact_full_witness", "gauge_equivalent"})
    rows = tuple(row for row in exact_rows if row.missing_from_source)

    def context_id(row: IndependentCandidate) -> str:
        return stable_digest({
            "schema": "plan23_residual_required_context_v1",
            "required_witness_classes": [
                _full_class_id(witness) for witness in row.required_terms
            ],
            "source_owner_bindings": list(row.payload["source_present"]),
        })

    candidate_residual_rows = []
    for row in exact_rows:
        row_payload = {
            "schema": "plan23_candidate_residual_multiset_v1",
            "candidate_id": row.candidate_id,
            "cut_ids": sorted(set(row.cut_ids)),
            "missing_witness_ids": sorted(
                witness.term_sha256 for witness in row.missing_from_source
            ),
            "missing_full_witness_class_ids": sorted(
                _full_class_id(witness)
                for witness in row.missing_from_source
            ),
            "missing_companion_count": len(row.missing_from_source),
            "required_context_id": context_id(row),
        }
        candidate_residual_rows.append({
            **row_payload, "row_id": stable_digest(row_payload),
        })
    candidate_residual_rows.sort(key=lambda row: row["row_id"])
    minimum = min((len(row.missing_from_source) for row in rows), default=None)
    co_minimal = tuple(row for row in rows
                       if len(row.missing_from_source) == minimum) \
        if minimum is not None else ()
    grouped: dict[tuple[str, ...], list[IndependentCandidate]] = {}
    for row in co_minimal:
        signature = tuple(sorted(_full_class_id(witness)
                                 for witness in row.missing_from_source))
        grouped.setdefault(signature, []).append(row)
    classes = []
    candidate_context: dict[str, str] = {}
    candidate_arm_coverage: dict[str, tuple[str, ...]] = {}
    for signature, members in sorted(grouped.items()):
        candidate_ids = tuple(sorted(row.candidate_id for row in members))
        cut_ids = tuple(sorted({cut_id for row in members
                                for cut_id in row.cut_ids}))
        contexts = tuple(sorted({
            context_id(row) for row in members
        }))
        for row in members:
            candidate_context[row.candidate_id] = context_id(row)
            candidate_arm_coverage[row.candidate_id] = tuple(sorted(
                set(row.cut_ids)
            ))
        payload = {
            "schema": "plan23_residual_companion_class_v1",
            "residual_full_witness_class_ids": list(signature),
            "candidate_ids": list(candidate_ids), "cut_ids": list(cut_ids),
            "required_context_ids": list(contexts),
        }
        classes.append({**payload, "class_id": stable_digest(payload)})
    classes.sort(key=lambda row: row["class_id"])
    family_groups: dict[
        tuple[tuple[str, ...], str, tuple[str, ...]], list[str]
    ] = {}
    for row in co_minimal:
        signature = tuple(sorted(_full_class_id(witness)
                                 for witness in row.missing_from_source))
        family_groups.setdefault((
            signature, candidate_context[row.candidate_id],
            candidate_arm_coverage[row.candidate_id],
        ), []).append(row.candidate_id)
    families = []
    for (signature, context_id, cut_ids), candidate_ids in sorted(
            family_groups.items()):
        family_payload = {
            "schema": "plan23_residual_companion_family_v1",
            "residual_full_witness_class_ids": list(signature),
            "required_context_id": context_id, "cut_ids": list(cut_ids),
            "candidate_ids": sorted(candidate_ids),
        }
        families.append({
            **family_payload, "family_id": stable_digest(family_payload),
        })
    families.sort(key=lambda row: row["family_id"])
    payload = {
        "schema": "plan23_residual_companion_atlas_v1",
        "synthesis_result_id": synthesis_result_id,
        "synthesis_complete": synthesis_complete,
        "exact_target_candidate_count": len(exact_rows),
        "exact_residual_candidate_count": len(rows),
        "minimum_missing_companion_count": minimum,
        "co_minimal_candidate_count": len(co_minimal),
        "full_witness_quotient_count": len(classes),
        "context_quotient_count": len({
            context for row in classes
            for context in row["required_context_ids"]
        }),
        "arm_coverage_quotient_count": len({
            tuple(row["cut_ids"]) for row in classes
        }),
        "co_minimal_family_count": len(families),
        "classes": classes, "families": families,
        "candidate_residual_rows": candidate_residual_rows,
    }
    expected = {**payload, "atlas_sha256": stable_digest(payload)}
    _require(dict(producer) == expected,
             "residual companion atlas differs from exact candidates")
    return expected


def independent_ambiguity_report(
    *, producer: Mapping[str, object], campaign_id: str,
    bindings: Sequence[IndependentBinding],
    replays: Sequence[IndependentReplay],
) -> dict[str, object]:
    by_binding = {row.binding_id: row for row in bindings}
    groups: dict[tuple[str, str], dict[str, IndependentBinding]] = {}
    for replay in replays:
        if replay.prefix_state_key_id is None:
            continue
        binding = by_binding[replay.binding.binding_id]
        groups.setdefault(
            (binding.cut_id, replay.prefix_state_key_id), {}
        ).setdefault(binding.supplier_id, binding)
    rows = []
    for (cut_id, state_id), by_supplier in sorted(groups.items()):
        members = tuple(sorted(by_supplier.values(),
                               key=lambda row: row.binding_id))
        if len(members) < 2:
            continue
        leader = members[0]
        for other in members[1:]:
            leader_required = tuple(
                witness for operation in leader.operation_sequence
                for witness in _operation_sides(operation)[0]
            )
            leader_produced = tuple(
                witness for operation in leader.operation_sequence
                for witness in _operation_sides(operation)[1]
            )
            other_required = tuple(
                witness for operation in other.operation_sequence
                for witness in _operation_sides(operation)[0]
            )
            other_produced = tuple(
                witness for operation in other.operation_sequence
                for witness in _operation_sides(operation)[1]
            )
            difference_produced = leader_produced + other_required
            difference_required = leader_required + other_produced
            difference_boundary = _add_sparse(
                _term_sum(difference_produced),
                _negate_sparse(_term_sum(difference_required)),
            )
            _require(all(_zero_sides(*_operation_sides(operation))
                         for operation in leader.operation_sequence
                         + other.operation_sequence)
                     and not difference_boundary,
                     "parse ambiguity contains an open relation")
            payload = {
                "schema": "plan23_prefix_ambiguity_v1", "cut_id": cut_id,
                "prefix_state_key_id": state_id,
                "binding_ids": [leader.binding_id, other.binding_id],
                "supplier_ids": [leader.supplier_id, other.supplier_id],
                "operation_sequences": [[_operation_id(operation)
                    for operation in binding.operation_sequence]
                    for binding in (leader, other)],
                "difference_required_witness_ids": sorted(
                    witness.term_sha256 for witness in difference_required
                ),
                "difference_produced_witness_ids": sorted(
                    witness.term_sha256 for witness in difference_produced
                ),
                "difference_boundary_nonzero_cell_count": len(
                    difference_boundary
                ),
                "coefficientwise_zero": True,
            }
            rows.append({**payload, "ambiguity_id": stable_digest(payload)})
    rows.sort(key=lambda row: row["ambiguity_id"])
    payload = {
        "schema": "plan23_ambiguity_atlas_v1",
        "route_campaign_id": campaign_id,
        "spanning_relation_count": len(rows),
        "recursive_grammar_feed": False, "rows": rows,
    }
    expected = {**payload, "atlas_sha256": stable_digest(payload)}
    _require(dict(producer) == expected,
             "parse ambiguity atlas differs from exact replay collisions")
    return expected


def _dominates(left: Sequence[int], right: Sequence[int]) -> bool:
    return all(a <= b for a, b in zip(left, right, strict=True)) and any(
        a < b for a, b in zip(left, right, strict=True)
    )


def independent_pareto_report(
    *, producer: Mapping[str, object], campaign_id: str,
    cuts: Sequence[IndependentCut],
    bindings: Sequence[IndependentBinding],
    replays: Sequence[IndependentReplay],
) -> dict[str, object]:
    by_binding = {row.binding_id: row for row in bindings}
    cut_by_id = {row.cut_id: row for row in cuts}
    candidates = []
    for replay in replays:
        binding = by_binding[replay.binding.binding_id]
        cut = cut_by_id.get(binding.cut_id)
        _require(cut is not None,
                 "Pareto route refers to an unknown independent cut")
        cooutput_payload = {
            "schema": "plan23_entrance_cooutput_context_v1",
            "cut_id": binding.cut_id,
            "visible_cooutput_witness_ids": sorted(
                row.term_sha256 for row in cut.visible_cooutputs
            ),
            "visible_cooutput_full_witness_class_ids": sorted(
                _full_class_id(row) for row in cut.visible_cooutputs
            ),
        }
        cooutput_context_id = stable_digest(cooutput_payload)
        supplier_family_id = str(getattr(binding.operation, "family_id"))
        descriptor = stable_digest({
            "schema": "plan23_route_pareto_context_v1",
            "supplier_family_id": supplier_family_id,
            "cut_id": binding.cut_id,
            "contract_id": binding.contract_id,
            "entrance_cooutput_context_id": cooutput_context_id,
        })
        vector = (
            int(binding.supplier_kind != "existing_service"), 0,
            int(not replay.prefix_sealed_anchor_preserved),
            int(not replay.prefix_protected_m_preserved),
            len(replay.damaged_v_cells),
            1_000_000 if replay.result_weight is None else replay.result_weight,
            replay.peak_weight,
        )
        candidates.append((
            descriptor, vector, replay, binding, supplier_family_id,
            cooutput_context_id, cooutput_payload,
        ))
    retained = []
    for (descriptor, vector, replay, binding, supplier_family_id,
         cooutput_context_id, cooutput_payload) in candidates:
        if any(other_descriptor == descriptor
               and _dominates(other_vector, vector)
               for other_descriptor, other_vector, *_ in candidates):
            continue
        payload = {
            "schema": "plan23_route_pareto_row_v1",
            "binding_id": binding.binding_id, "replay_id": replay.replay_id,
            "shell_descriptor": descriptor,
            "supplier_family_id": supplier_family_id,
            "cut_id": binding.cut_id,
            "contract_id": binding.contract_id,
            "entrance_cooutput_context_id": cooutput_context_id,
            "entrance_cooutput_context": cooutput_payload,
            "new_relation_count": vector[0],
            "unresolved_companion_count": vector[1],
            "sealed_anchor_damage": vector[2],
            "protected_m_owner_loss": vector[3],
            "damaged_old_V_count": vector[4],
            "result_weight": replay.result_weight,
            "peak_weight": vector[6],
        }
        retained.append({**payload, "row_id": stable_digest(payload)})
    retained.sort(key=lambda row: row["row_id"])
    payload = {
        "schema": "plan23_route_pareto_atlas_v1",
        "route_campaign_id": campaign_id,
        "input_replay_count": len(candidates),
        "retained_count": len(retained),
        "scientific_ties_retained": True, "rows": retained,
    }
    expected = {**payload, "atlas_sha256": stable_digest(payload)}
    _require(dict(producer) == expected,
             "route Pareto atlas differs from independent dominance replay")
    return expected


def independent_compact_route_report(
    *, producer: Mapping[str, object], cuts: Sequence[IndependentCut],
    contracts: Sequence[IndependentContract],
    incidences: Sequence[IndependentIngress],
    candidates: Sequence[IndependentCandidate], synthesis_complete: bool,
) -> dict[str, object]:
    """Check the complete observable route schedule without importing it.

    Direct bindings are reconstructed exactly.  The newly evolving
    one-connector rows are checked structurally here; their full literal
    replay remains deliberately modular.
    """

    binding_ids = tuple(producer.get("binding_ids", ()))
    replay_ids = tuple(producer.get("replay_ids", ()))
    summaries = tuple(_mapping(row, "route binding summary")
                      for row in producer.get("binding_summary_rows", ()))
    replay_rows = tuple(_mapping(row, "route replay summary")
                        for row in producer.get("replay_summary_rows", ()))
    _require(
        all(_valid_id(row) for row in binding_ids + replay_ids)
        and len(binding_ids) == len(set(binding_ids)) == len(summaries)
        and len(replay_ids) == len(set(replay_ids)) == len(replay_rows)
        and producer.get("binding_count") == len(binding_ids)
        and producer.get("processed_binding_count") == len(replay_ids),
        "compact supplier-route ID population is malformed or incomplete",
    )
    direct = tuple(dict(row) for row in summaries
                   if row.get("supplier_kind") !=
                   "weight3_atom_one_connector")
    expected_direct = _direct_binding_summaries(
        cuts=cuts, contracts=contracts, incidences=incidences,
        candidates=candidates, synthesis_complete=synthesis_complete,
    )
    _require(
        tuple(sorted(direct, key=stable_digest)) == expected_direct,
        "direct route bindings differ from independent suppliers/contracts",
    )
    connector_rows = tuple(row for row in summaries
                           if row.get("supplier_kind") ==
                           "weight3_atom_one_connector")
    for row in connector_rows:
        operation_ids = tuple(row.get("operation_ids", ()))
        _require(
            row.get("route_kind") == "one_connector_then_weight3_atom"
            and len(operation_ids) == 2
            and all(_valid_id(value) for value in operation_ids)
            and row.get("operation_id") == operation_ids[-1]
            and all(_valid_id(row.get(name)) for name in (
                "supplier_id", "cut_id", "contract_id",
                "target_endpoint_witness_id", "connector_join_id",
                "connector_service_id",
            ))
            and row.get("target_match_disposition")
            in {"exact_full_witness", "gauge_equivalent"}
            and row.get("connector_endpoint_disposition")
            in {"exact_full_witness", "gauge_equivalent"}
            and type(row.get("connector_extra_output_count")) is int
            and int(row["connector_extra_output_count"]) >= 0,
            "one-connector compact binding is malformed",
        )
    binding_hist = dict(sorted(Counter(
        str(row.get("route_kind")) for row in summaries
    ).items()))
    replay_hist = dict(sorted(Counter(
        ({
            "existing_service": "direct_existing_service",
            "weight3_atom": "direct_weight3_atom",
            "weight3_atom_one_connector": (
                "one_connector_then_weight3_atom"
            ),
        }.get(str(row.get("supplier_kind")), "invalid"))
        for row in replay_rows
    ).items()))
    outcomes = dict(sorted(Counter(
        str(row.get("outcome")) for row in replay_rows
    ).items()))
    failed = dict(sorted(Counter(
        str(row.get("failed_stage")) for row in replay_rows
        if row.get("failed_stage") is not None
    ).items()))
    _require(
        producer.get("binding_route_kind_histogram") == binding_hist
        and producer.get("replay_route_kind_histogram") == replay_hist
        and producer.get("outcome_histogram") == outcomes
        and producer.get("failed_stage_histogram") == failed
        and producer.get("one_connector_binding_count")
        == len(connector_rows)
        and producer.get("one_connector_replay_count") == sum(
            row.get("supplier_kind") == "weight3_atom_one_connector"
            for row in replay_rows
        )
        and producer.get("strict_repair_count") == sum(
            row.get("strict_old_v_repair") is True for row in replay_rows
        )
        and producer.get("closed_target_count") == sum(
            row.get("closed_target") is True for row in replay_rows
        ),
        "compact supplier-route histograms do not replay their rows",
    )
    cursor = producer.get("cursor")
    if cursor is not None:
        cursor_row = _mapping(cursor, "route cursor")
        _bound_digest(cursor_row, "cursor_id", "route cursor")
    campaign_payload = {
        "schema": "plan23_supplier_route_campaign_v1",
        "cut_atlas_id": producer.get("cut_atlas_id"),
        "contract_atlas_id": producer.get("contract_atlas_id"),
        "existing_ingress_atlas_id": producer.get(
            "existing_ingress_atlas_id"
        ),
        "synthesis_result_id": producer.get("synthesis_result_id"),
        "binding_ids": list(binding_ids), "replay_ids": list(replay_ids),
        "cursor": cursor,
        "upstream_synthesis_complete": producer.get(
            "upstream_synthesis_complete"
        ),
    }
    _require(producer.get("campaign_id") == stable_digest(campaign_payload),
             "supplier-route campaign ID does not bind its compact schedule")
    report = {
        "kind": "plan23_independent_compact_routes", "status": "passed",
        "binding_count": len(binding_ids),
        "direct_binding_count": len(direct),
        "one_connector_binding_count": len(connector_rows),
        "processed_binding_count": len(replay_rows),
        "full_connector_literal_replay_performed": False,
    }
    report["control_sha256"] = stable_digest(report)
    return report


def _validate_manifest(value: Mapping[str, object]) -> None:
    _bound_digest(value, "manifest_sha256", "Plan-23 manifest")
    expected_payload = _expected_manifest_payload()
    expected = {
        **expected_payload,
        "manifest_sha256": stable_digest(expected_payload),
    }
    _require(
        dict(value) == expected,
        "manifest widened or changed the bounded Plan-23 experiment",
    )


def _compact_decision(
    *, compatible_count: int, synthesis: Mapping[str, object],
    candidates: Sequence[IndependentCandidate],
    incidences: Sequence[IndependentIngress], routes: Mapping[str, object],
    residuals: Mapping[str, object],
    contracts: Sequence[IndependentContract],
    route_bindings: Sequence[IndependentBinding],
    route_replays: Sequence[IndependentReplay],
) -> tuple[str, str]:
    if compatible_count == 0:
        return (
            "H_no_viable_ideal_suffix",
            "plan24_resolve_measured_hole_contract_obstruction_strata",
        )
    if synthesis.get("complete") is not True or routes.get("cursor") is not None:
        return "I_resume_inclusive_cursor", "plan24_resume_plan23_cursor_only"
    if any(row.closed_target and row.result_weight is not None
           and row.result_weight <= 23 for row in route_replays):
        return (
            "A_closed_M3_weight_at_most_23",
            "plan24_finalize_rigidity_orbits_and_independent_replay",
        )
    if any(row.strict_old_v_repair for row in route_replays):
        return (
            "B_strict_old_V_repair",
            "plan24_develop_positive_repair_family_and_critical_pairs",
        )
    compatible_by_cut: dict[str, set[str]] = {}
    for contract in contracts:
        if contract.suffix_compatible:
            compatible_by_cut.setdefault(contract.cut_id, set()).add(
                contract.contract_id
            )
    replay_by_binding = {
        row.binding.binding_id: row for row in route_replays
    }
    grouped: dict[tuple[str, str, str], list[IndependentBinding]] = {}
    for binding in route_bindings:
        grouped.setdefault((
            binding.supplier_kind, binding.supplier_id, binding.cut_id,
        ), []).append(binding)
    downstream = {
        "A_expansion", "R1_consumer", "X_chart", "repair",
    }

    def entrance_applied(replay: IndependentReplay) -> bool:
        return any(
            row.get("stage") == "A_entrance"
            and row.get("result_state_key_id") is not None
            for row in replay.stages
        )

    def failure_signature(
        replay: IndependentReplay,
    ) -> tuple[object, ...] | None:
        if replay.failed_stage not in downstream:
            return None
        matching = tuple(row for row in replay.stages
                         if row.get("stage") == replay.failed_stage)
        if matching:
            stage_row = matching[-1]
            fixed_operation = (
                stage_row.get("operation_id")
                if replay.failed_stage
                in {"A_entrance", "A_expansion", "repair"} else None
            )
            return (
                replay.failed_stage, fixed_operation,
                stage_row.get("reason"),
                tuple(sorted(stage_row.get("missing_witness_ids", ()))),
            )
        if replay.outcome == "known_R1_inverse_loop":
            return (
                replay.failed_stage, None, "known_R1_inverse_loop", (),
            )
        return None

    for (_, _, cut_id), group in sorted(grouped.items()):
        expected_contracts = compatible_by_cut.get(cut_id, set())
        scheduled = {row.contract_id for row in group}
        group_replays = tuple(
            replay_by_binding[row.binding_id] for row in group
            if row.binding_id in replay_by_binding
        )
        failed = {failure_signature(row) for row in group_replays}
        if (expected_contracts and scheduled == expected_contracts
                and len(group_replays) == len(group)
                and all(row.prefix_state_key_id is not None
                        for row in group_replays)
                and all(entrance_applied(row) for row in group_replays)
                and None not in failed and len(failed) == 1):
            return (
                "C_grounded_hole_with_downstream_outcome",
                "plan24_resolve_measured_post_entrance_suffix_cut",
            )
    exact = tuple(row for row in candidates
                  if row.match_disposition
                  in {"exact_full_witness", "gauge_equivalent"}
                  and row.orientation == "toward_target")
    blocked = tuple(row for row in incidences if row.source_status in {
        "protected_context_conflict", "coordinate_context_blocked",
    } and not row.missing_source_witness_ids
        and not row.circular_downstream_witness_ids)
    prefix_blocked = tuple(
        row for row in route_replays
        if row.failed_stage in {
            "supplier", "supplier_connector", "supplier_target",
        } and row.outcome in {"prefix_blocked", "protected_m_changed"}
    )
    entrance_blocked = tuple(
        row for row in route_replays
        if row.failed_stage == "A_entrance"
        and row.outcome == "suffix_blocked"
        and row.prefix_state_key_id is not None
    )
    compatible_cut_ids = set(compatible_by_cut)
    applied_entrance_cut_ids = {
        row.binding.cut_id for row in route_replays
        if any(
            stage.get("stage") == "A_entrance"
            and stage.get("result_state_key_id") is not None
            for stage in row.stages
        )
    }
    blocked_cut_ids = {
        row.cut_id for row in blocked
    } | {
        row.binding.cut_id for row in prefix_blocked + entrance_blocked
    }
    if (compatible_cut_ids and not applied_entrance_cut_ids
            and blocked_cut_ids >= compatible_cut_ids):
        return (
            "D_exact_supplier_context_obstruction",
            "plan24_resolve_cominimal_literal_context_cancellation_frontier_strata",
        )
    residual_minimum = residuals.get("minimum_missing_companion_count")
    if (exact and type(residual_minimum) is int and residual_minimum > 0
            and residuals.get("co_minimal_family_count") == 1):
        return (
            "E_target_relations_leave_companion_cut",
            "plan24_compose_second_target_restricted_atom_for_companion_family",
        )
    disposition = dict(synthesis.get("disposition_counts", ()))
    if sum(int(count) for name, count in disposition.items()
           if name != "no_incidence"):
        return (
            "F_support_incidence_without_unit_signing",
            "plan24_test_target_constrained_rational_signing_fiber",
        )
    return (
        "G_no_usable_weight3_support_incidence",
        "plan24_widen_one_measured_shell_axis",
    )


def apoly_report(producer_report: Mapping[str, object]) -> dict[str, object]:
    """Independently reconstruct every stable, observable Plan-23 layer."""

    supplied = _mapping(producer_report, "Plan-23 steering report")
    _bound_digest(supplied, "report_sha256", "Plan-23 steering report")
    _require(
        supplied.get("kind") == "plan23_steering_report"
        and supplied.get("producer_started") is True,
        "checker received no completed Plan-23 producer report",
    )
    manifest = _mapping(supplied.get("manifest"), "Plan-23 manifest")
    _validate_manifest(manifest)

    from u3_plan21_grammar import compile_named_bindings, compile_zero_closures
    from u3_plan22_actions import compile_action_census
    from u3_plan22_context import compile_context_foundation
    from u3_plan22_interfaces import compile_interface_atlas
    from u3_plan22_search import compile_route_campaign

    bindings = compile_named_bindings()
    zero = compile_zero_closures()
    interface = compile_interface_atlas(zero_closures=zero, bindings=bindings)
    foundation = compile_context_foundation(interface, compile_action_census())
    campaign = compile_route_campaign(foundation)

    cut_producer = _mapping(supplied.get("cut_atlas"), "cut atlas")
    cut_report, cuts = independent_cut_report(
        bindings=bindings, zero_closures=zero, interface=interface,
        foundation=foundation, producer=cut_producer,
    )
    handoff_report = independent_handoff_report(
        bindings=bindings, zero_closures=zero, interface=interface,
        foundation=foundation, campaign=campaign,
        producer=_mapping(supplied.get("handoff"), "handoff"),
        cut_operation_ids=[row.operation_id for row in cuts],
    )
    contract_producer = _mapping(
        supplied.get("hole_contracts"), "hole contracts"
    )
    contract_report, contracts = independent_contract_report(
        cuts=cuts, foundation=foundation, bindings=bindings,
        producer=contract_producer,
    )
    sizing_report = independent_sizing_report(
        cuts, _mapping(supplied.get("target_incidence_sizing"), "sizing"),
    )
    ceilings = _mapping(manifest["resource_ceilings"], "resource ceilings")
    synthesis_producer = _mapping(
        supplied.get("target_synthesis"), "target synthesis"
    )
    synthesis_report, candidates = independent_synthesis_report(
        cuts=cuts, contracts=contracts,
        source=tuple(foundation.source_state.view.terms),
        cut_atlas_id=str(cut_producer.get("atlas_id")),
        contract_atlas_id=str(contract_producer.get("atlas_id")),
        producer=synthesis_producer,
        maximum_support_rows=int(ceilings["support_rows"]),
        maximum_retained_supports=int(ceilings["retained_incident_supports"]),
        maximum_signing_candidates=int(ceilings["signing_candidates"]),
    )
    ingress_report, incidences, services = independent_ingress_report(
        cuts=cuts, contracts=contracts, foundation=foundation,
        cut_atlas_id=str(cut_producer.get("atlas_id")),
        contract_atlas_id=str(contract_producer.get("atlas_id")),
        producer=_mapping(supplied.get("existing_ingress"), "existing ingress"),
    )
    route_producer = _mapping(supplied.get("supplier_routes"), "routes")
    route_report, route_bindings, route_replays = independent_route_report(
        producer=route_producer, cuts=cuts, contracts=contracts,
        incidences=incidences, services=services, candidates=candidates,
        synthesis_complete=synthesis_producer.get("complete") is True,
        source_terms=tuple(row.witness
                           for row in foundation.source_state.view.terms),
        foundation=foundation,
        cut_atlas_id=str(cut_producer.get("atlas_id")),
        contract_atlas_id=str(contract_producer.get("atlas_id")),
        ingress_atlas_id=str(_mapping(
            supplied.get("existing_ingress"), "existing ingress"
        ).get("atlas_id")),
        synthesis_result_id=str(synthesis_producer.get("result_id")),
        maximum_attempts=int(ceilings["supplier_route_attempts"]),
    )
    residual_report = independent_residual_report(
        producer=_mapping(
            supplied.get("residual_companions"), "residual companions"
        ),
        candidates=candidates,
        synthesis_result_id=str(synthesis_producer.get("result_id")),
        synthesis_complete=synthesis_producer.get("complete") is True,
    )
    ambiguity_report = independent_ambiguity_report(
        producer=_mapping(
            supplied.get("parse_ambiguities"), "parse ambiguities"
        ),
        campaign_id=str(route_producer.get("campaign_id")),
        bindings=route_bindings, replays=route_replays,
    )
    pareto_report = independent_pareto_report(
        producer=_mapping(supplied.get("route_pareto"), "route Pareto"),
        campaign_id=str(route_producer.get("campaign_id")),
        cuts=cuts,
        bindings=route_bindings, replays=route_replays,
    )
    expected_decision = _compact_decision(
        compatible_count=sum(row.suffix_compatible for row in contracts),
        synthesis=synthesis_producer, candidates=candidates,
        incidences=incidences, routes=route_producer,
        residuals=residual_report,
        contracts=contracts, route_bindings=route_bindings,
        route_replays=route_replays,
    )
    _require(
        supplied.get("decision_count") == 1
        and (supplied.get("decision"), supplied.get("next_scope"))
        == expected_decision
        and supplied.get("status")
        == ("complete" if route_producer.get("complete") is True
            else "unknown_capped")
        and supplied.get("claim_boundary") == {
            "embedded_U2_weight3_target_shell_only": True,
            "native_U3_completeness_claimed": False,
            "rank23_absence_claimed": False,
            "generation_or_confluence_claimed": False,
            "post_hit_H_root_run": False,
        },
        "reported steering decision or claim boundary is not independently bound",
    )
    result = {
        "kind": "plan23_apoly_independent_report", "status": "passed",
        "producer_report_sha256": supplied["report_sha256"],
        "manifest_sha256": manifest["manifest_sha256"],
        "handoff": handoff_report, "cuts": cut_report,
        "contracts": contract_report, "sizing": sizing_report,
        "synthesis": synthesis_report, "ingress": ingress_report,
        "routes": route_report,
        "residual_companions_sha256": residual_report["atlas_sha256"],
        "parse_ambiguities_sha256": ambiguity_report["atlas_sha256"],
        "route_pareto_sha256": pareto_report["atlas_sha256"],
        "decision": expected_decision[0],
        "neighbor_repository_writes": False,
        "environment_install_or_upgrade_performed": False,
    }
    result["acceptance_sha256"] = stable_digest(result)
    return result


__all__ = [
    "Plan23ApolyCheckError", "apoly_report", "independent_compact_route_report",
    "independent_contract_report", "independent_cut_report",
    "independent_ingress_report", "independent_sizing_report",
    "independent_synthesis_report",
]
