#!/usr/bin/env python3
"""Neutral producer-side evidence adapters for the Plan-24 checker.

The functions in this module serialize literal producer records.  They do
not import the independent checker and deliberately recompute all summary
digests from those records instead of copying checker-owned objects.
"""

from __future__ import annotations

from collections import Counter, defaultdict
import hashlib
import json
from typing import Iterable, Mapping, Sequence

from plan24_fixture_data import (
    EXPECTED_ADMISSIBLE_PREFIX_COUNT,
    EXPECTED_ALGEBRAIC_ONLY_INVERSE_CONTROL_COUNT,
    EXPECTED_BLOCKED_PREFIX_COUNT,
    EXPECTED_COORDINATE_APPLICABLE_INVERSE_CONTROL_COUNT,
    EXPECTED_EXPANDED_INVERSE_CONTROL_COUNT,
)
from plan24_records import (
    SERVICE_SEAMS, literal_witness_counter, valid_id,
    witness_class_counter,
)
from u3_branch import stable_digest


class Plan24EvidenceError(ValueError):
    """Producer records are incomplete or cannot form neutral evidence."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan24EvidenceError(message)


def _ids(values: Iterable[str], *, unique: bool = True) -> tuple[str, ...]:
    rows = tuple(sorted(set(values) if unique else values))
    _require(all(valid_id(row) for row in rows),
             "neutral evidence contains a malformed stable ID")
    return rows


def _stable_provenance(
    operation_id: str, *ledgers: Iterable[str],
) -> tuple[str, ...]:
    """Canonicalize raw ancestry to replayable IDs rooted at its operation."""

    _require(valid_id(operation_id),
             "neutral evidence provenance has no stable operation root")
    identifiers = {operation_id}
    for ledger in ledgers:
        identifiers.update(
            identifier for identifier in ledger if valid_id(identifier)
        )
    return tuple(sorted(identifiers))


def _labels(values: Iterable[str]) -> tuple[str, ...]:
    rows = tuple(sorted(set(values)))
    _require(all(type(row) is str and bool(row) for row in rows),
             "neutral evidence contains an empty label")
    return rows


def _counter(values: Sequence[object]) -> tuple[tuple[str, int], ...]:
    return tuple(witness_class_counter(values))  # type: ignore[arg-type]


def _counter_difference(
    raw_required: Sequence[object], raw_produced: Sequence[object],
    external_required: Sequence[object], external_produced: Sequence[object],
) -> tuple[tuple[str, int], ...]:
    raw = Counter(dict(_counter(raw_required)))
    raw.update(dict(_counter(raw_produced)))
    external = Counter(dict(_counter(external_required)))
    external.update(dict(_counter(external_produced)))
    difference = raw - external
    _require(sum(difference.values()) == sum(raw.values()) - sum(external.values()),
             "atomic exterior contains a class absent from its raw sum")
    return tuple(sorted(difference.items()))


def _stream_digest(schema: str, rows: Iterable[Mapping[str, object]]) -> str:
    digest = hashlib.sha256()
    digest.update(schema.encode("utf-8"))
    digest.update(b"\n")
    for row in rows:
        digest.update(json.dumps(
            dict(row), sort_keys=True, separators=(",", ":"),
        ).encode("utf-8"))
        digest.update(b"\n")
    return digest.hexdigest()


def producer_handoff_summary(interface: object) -> dict[str, object]:
    """Rebuild the checker's compact raw-handoff commitment from producers."""

    foundation = getattr(interface, "foundation")
    upstream = getattr(foundation, "interface_atlas")
    cuts = tuple(sorted(
        tuple(getattr(getattr(interface, "source_cut_atlas"), "cuts")),
        key=lambda row: str(getattr(row, "cut_id")),
    ))
    consumers = tuple(getattr(interface, "consumer_operands"))
    inverse = getattr(interface, "inverse_operand")
    charts = tuple(getattr(interface, "chart_operands"))
    prefix_admissibilities = tuple(sorted(
        tuple(getattr(interface, "prefix_admissibilities")),
        key=lambda row: str(getattr(row, "arm_id")),
    ))
    _require(len(cuts) == 7 and len(consumers) == 3 and len(charts) == 4,
             "producer handoff lost the 7-by-3-by-4 domain")
    _require(
        len(prefix_admissibilities) == len(cuts)
        and {row.arm_id for row in prefix_admissibilities}
        == {row.cut_id for row in cuts},
        "producer handoff lost one arm's prefix-admissibility row",
    )
    prefix_admissibility_rows = [
        row.to_data() for row in prefix_admissibilities
    ]
    prefix_admissibility_payload = {
        "schema": "plan24_prefix_admissibility_ledger_v1",
        "rows": prefix_admissibility_rows,
    }
    prefix_admissibility_digest = stable_digest(
        prefix_admissibility_payload
    )
    admissible_prefix_count = sum(
        row.status == "admissible" for row in prefix_admissibilities
    )
    blocked_prefix_count = sum(
        row.status == "context_blocked" for row in prefix_admissibilities
    )

    a_plus = getattr(upstream, "witness_for")("A_plus")
    x_plus = getattr(upstream, "witness_for")("X_plus")
    r1_minus = getattr(upstream, "witness_for")("R1_minus")
    from plan22_records import full_witness_class_id

    entrance_ids = tuple(sorted(
        str(getattr(row, "operation_id")) for row in cuts
    ))
    cooutput_histogram = Counter(
        len(tuple(getattr(row, "visible_cooutput_terms")))
        for row in cuts
    )
    consumer_ids = tuple(sorted(str(getattr(row, "operation_id"))
                                for row in consumers))
    chart_ids = tuple(sorted(str(getattr(row, "operation_id"))
                             for row in charts))
    inverse_id = str(getattr(inverse, "operation_id"))
    expansion_id = str(getattr(interface, "expansion_operation_id"))
    raw_a_count = len(tuple(getattr(upstream, "a_plus_producers")))
    source = getattr(getattr(foundation, "source_state"), "view")
    source_future_id = str(getattr(source, "source_future_id"))
    source_boundary = [list(row) for row in tuple(
        getattr(source, "boundary_entries")
    )]
    source_goals = [list(row) for row in tuple(getattr(source, "goal_pairs"))]
    from plan24_fixture_data import (
        PROTECTED_ANCHOR_COLUMNS, PROTECTED_M_COLUMN,
    )

    source_terms = tuple(sorted(
        tuple(getattr(source, "terms")),
        key=lambda row: (
            row.witness.term_key,
            full_witness_class_id(row.witness),
            row.witness.term_sha256,
            tuple(row.owners),
            str(getattr(row, "origin", "")),
        ),
    ))
    source_occurrences = []
    source_occurrence_by_key = {}
    protected_columns = set(PROTECTED_ANCHOR_COLUMNS) | {PROTECTED_M_COLUMN}
    for ordinal, row in enumerate(source_terms):
        occurrence_payload = {
            "schema": "plan24_raw_source_occurrence_v1",
            "ordinal": ordinal,
            "witness": row.witness.to_data(),
            "owners": list(row.owners),
        }
        occurrence_id = stable_digest(occurrence_payload)
        key = (row.witness.term_sha256, tuple(row.owners))
        _require(key not in source_occurrence_by_key,
                 "raw handoff repeats one literal source occurrence")
        source_occurrence_by_key[key] = occurrence_id
        source_occurrences.append({
            "source_occurrence_id": occurrence_id,
            "witness": row.witness.to_data(),
            "owners": list(row.owners),
            "protected": row.witness.column in protected_columns,
        })
    entrances = []
    for cut in cuts:
        source_present = []
        for binding in tuple(getattr(cut, "source_present")):
            key = (binding.witness.term_sha256, tuple(binding.owners))
            _require(key in source_occurrence_by_key,
                     "entrance source binding is absent from named source")
            source_present.append({
                "witness": binding.witness.to_data(),
                "owners": list(binding.owners),
                "source_occurrence_id": source_occurrence_by_key[key],
            })
        entrances.append({
            "cut_id": cut.cut_id,
            "operation_id": cut.operation_id,
            "required_terms": [
                row.to_data() for row in cut.required_terms
            ],
            "produced_terms": [
                row.to_data() for row in cut.produced_terms
            ],
            "source_present": source_present,
            "missing_witness": cut.missing_witness.to_data(),
            "a_plus_witness": cut.a_plus_witness.to_data(),
            "visible_cooutput_terms": [
                row.to_data() for row in cut.visible_cooutput_terms
            ],
            "provenance_ids": list(_stable_provenance(
                cut.operation_id, cut.provenance_ids,
            )),
        })
    chart_contracts = []
    for chart in sorted(charts, key=lambda row: str(row.operation_id)):
        context = getattr(chart, "chart_resources")
        leaves = sorted(
            (leaf.to_data() for leaf in tuple(getattr(context, "leaves"))),
            key=lambda row: (
                str(row["presentation_id"]), int(row["orientation"]),
                str(row["leaf_id"]),
            ),
        )
        resources = sorted(
            resource for leaf in leaves for resource in leaf["resource_ids"]
        )
        contract_payload = {
            "schema": "plan24_independent_chart_resource_contract_v1",
            "chart_id": chart.operation_id,
            "leaves": leaves, "resource_ids": resources,
        }
        chart_contracts.append({
            "chart_id": chart.operation_id,
            "leaves": leaves, "resource_ids": resources,
            "contract_id": stable_digest(contract_payload),
        })
    from u3_plan22_context import literal_context_operation

    raw_expansion = foundation.operation_by_id[
        foundation.direct_a_expansion_operation_id
    ]
    expansion = literal_context_operation(raw_expansion)
    _require(expansion.operation_id == expansion_id,
             "fixed expansion ID differs from its literal equation")
    expansion_provenance = _stable_provenance(
        expansion.operation_id,
        *(tuple(getattr(raw_expansion, name, ())) for name in (
            "provenance_ids", "derivation_ids", "zero_step_ids",
            "source_adaptation_ids",
        )),
    )
    expansion_equation = {
        "operation_id": expansion.operation_id,
        "required_terms": [
            row.to_data() for row in expansion.required_terms
        ],
        "produced_terms": [
            row.to_data() for row in expansion.produced_terms
        ],
        "provenance_ids": list(expansion_provenance),
    }

    def operand_equation(row: object) -> dict[str, object]:
        return {
            "operation_id": str(getattr(row, "operation_id")),
            "operand_kind": str(getattr(row, "operand_kind")),
            "required_terms": [
                witness.to_data()
                for witness in tuple(getattr(row, "required_terms"))
            ],
            "produced_terms": [
                witness.to_data()
                for witness in tuple(getattr(row, "produced_terms"))
            ],
            "distinguished_required_class_id": str(getattr(
                row, "distinguished_required_class_id",
            )),
            "provenance_ids": list(_stable_provenance(
                str(getattr(row, "operation_id")),
                tuple(getattr(row, "provenance_ids")),
            )),
        }

    consumer_equations = [
        operand_equation(row)
        for row in sorted(consumers, key=lambda row: str(row.operation_id))
    ]
    inverse_equation = operand_equation(inverse)
    chart_equations = [
        operand_equation(row)
        for row in sorted(charts, key=lambda row: str(row.operation_id))
    ]
    repair = literal_context_operation(foundation.operation_by_id[
        foundation.repair_operation_id
    ])
    payload = {
        "schema": "plan24_independent_raw_handoff_v1",
        "A_plus_class_id": full_witness_class_id(a_plus),
        "raw_A_producer_count": raw_a_count,
        "entrance_operation_ids": list(entrance_ids),
        "expansion_operation_id": expansion_id,
        "expansion_equation": expansion_equation,
        "X_plus_class_id": full_witness_class_id(x_plus),
        "R1_minus_class_id": full_witness_class_id(r1_minus),
        "noninverse_consumer_ids": list(consumer_ids),
        "consumer_equations": consumer_equations,
        "inverse_consumer_id": inverse_id,
        "inverse_equation": inverse_equation,
        "chart_ids": list(chart_ids),
        "chart_equations": chart_equations,
        "source_future_id": source_future_id,
        "source_boundary_entries": source_boundary,
        "source_goal_pairs": source_goals,
        "source_occurrences": source_occurrences,
        "entrances": entrances,
        "prefix_admissibilities": prefix_admissibility_rows,
        "prefix_admissibility_count": len(prefix_admissibilities),
        "admissible_prefix_count": admissible_prefix_count,
        "blocked_prefix_count": blocked_prefix_count,
        "prefix_admissibility_digest": prefix_admissibility_digest,
        "chart_resource_contracts": chart_contracts,
        "repair_operation_id": repair.operation_id,
        "repair_required_terms": [
            row.to_data() for row in repair.required_terms
        ],
        "repair_produced_terms": [
            row.to_data() for row in repair.produced_terms
        ],
    }
    return {
        "raw_A_producer_count": raw_a_count,
        "entrance_count": len(cuts),
        "entrance_operation_ids": list(entrance_ids),
        "cooutput_count_histogram": {
            str(key): value for key, value in sorted(cooutput_histogram.items())
        },
        "expansion_operation_id": expansion_id,
        "expansion_equation": expansion_equation,
        "noninverse_consumer_ids": list(consumer_ids),
        "consumer_equations": consumer_equations,
        "inverse_consumer_id": inverse_id,
        "inverse_equation": inverse_equation,
        "chart_ids": list(chart_ids),
        "chart_equations": chart_equations,
        "source_future_id": source_future_id,
        "source_boundary_entries": source_boundary,
        "source_goal_pairs": source_goals,
        "source_occurrences": source_occurrences,
        "entrances": entrances,
        "prefix_admissibilities": prefix_admissibility_rows,
        "prefix_admissibility_count": len(prefix_admissibilities),
        "admissible_prefix_count": admissible_prefix_count,
        "blocked_prefix_count": blocked_prefix_count,
        "prefix_admissibility_digest": prefix_admissibility_digest,
        "chart_resource_contracts": chart_contracts,
        "repair_operation_id": repair.operation_id,
        "repair_required_terms": [
            row.to_data() for row in repair.required_terms
        ],
        "repair_produced_terms": [
            row.to_data() for row in repair.produced_terms
        ],
        "pair_count": len(consumers) * len(charts),
        "abstract_mode_count": len(consumers) * len(charts) * 3,
        "direct_arm_trial_count": len(consumers) * len(charts) * 3 * 7,
        "mode_expanded_inverse_control_count": len(charts) * 3 * 7,
        "handoff_id": stable_digest(payload),
    }


def inherited_contract_evidence(interface: object) -> dict[str, object]:
    """Expose the complete literal Plan-23 continuation handoff."""

    contracts = tuple(sorted(
        tuple(getattr(getattr(interface, "source_contract_atlas"),
                      "contracts")),
        key=lambda row: str(getattr(row, "contract_id")),
    ))
    inverse_id = str(getattr(getattr(interface, "inverse_operand"),
                             "operation_id"))
    rows = []
    for row in contracts:
        exposed = {
            "contract_id": row.contract_id,
            "cut_id": row.cut_id,
            "entrance_operation_id": row.entrance_operation_id,
            "chart_item_id": row.chart_item_id,
            "consumer_operation_id": row.r1_consumer_operation_id,
            "failure_stage": row.failure_stage,
            "reason": row.reason,
            "status": row.status,
            "entrance_cooutput_witness_ids": list(
                row.entrance_cooutput_witness_ids
            ),
            "entrance_surviving_cooutput_witness_ids": list(
                row.entrance_surviving_cooutput_witness_ids
            ),
            "entrance_cooutput_fate": row.entrance_cooutput_fate,
        }
        rows.append({
            **exposed,
            "row_binding_id": stable_digest({
                "schema": "plan24_inherited_contract_row_v1", **exposed,
            }),
        })
    inverse_count = sum(
        row.r1_consumer_operation_id == inverse_id for row in contracts
    )
    counts = {
        "contract_count": len(rows),
        "noninverse_failure_count": len(rows) - inverse_count,
        "inverse_failure_count": inverse_count,
        "surviving_cooutput_occurrence_count": sum(
            len(row.entrance_surviving_cooutput_witness_ids)
            for row in contracts
        ),
    }
    payload = {
        "schema": "plan24_inherited_contract_evidence_v1",
        "rows": rows, "counts": counts,
    }
    return {**payload, "digest": stable_digest(payload)}


def _producer_atomic_pair_rows(
    interface: object, composition: object,
) -> tuple[dict[str, object], ...]:
    operands = {
        str(getattr(row, "row_id")): row
        for row in (
            *tuple(getattr(interface, "consumer_operands")),
            *tuple(getattr(interface, "chart_operands")),
        )
    }
    rows = []
    for slot in tuple(getattr(composition, "pair_slots")):
        consumer = operands[str(getattr(slot, "consumer_row_id"))]
        chart = operands[str(getattr(slot, "chart_row_id"))]
        counters = {
            "raw_required_class_counts": _counter(slot.raw_required_terms),
            "raw_produced_class_counts": _counter(slot.raw_produced_terms),
            "required_class_counts": _counter(slot.external_required_terms),
            "produced_class_counts": _counter(slot.external_produced_terms),
            "canceled_class_counts": _counter_difference(
                slot.raw_required_terms, slot.raw_produced_terms,
                slot.external_required_terms, slot.external_produced_terms,
            ),
        }
        matching_count = len(tuple(getattr(slot, "variants")))
        pair_payload = {
            "schema": "plan24_independent_atomic_pair_v1",
            "consumer_operation_id": consumer.operation_id,
            "chart_operation_id": chart.operation_id,
            **{name: [list(value) for value in counts]
               for name, counts in counters.items()},
            "literal_cancellation_matching_count": matching_count,
        }
        rows.append({
            "pair_id": slot.pair_id,
            "consumer_operation_id": consumer.operation_id,
            "chart_operation_id": chart.operation_id,
            **{name: [list(value) for value in counts]
               for name, counts in counters.items()},
            "literal_cancellation_matching_count": matching_count,
            "variant_ids": list(_ids(
                variant.variant_id for variant in slot.variants
            )),
            "variants": [
                variant.to_data() for variant in sorted(
                    slot.variants, key=lambda item: item.variant_id,
                )
            ],
            "pair_key": stable_digest(pair_payload),
        })
    result = tuple(sorted(rows, key=lambda row: (
        str(row["consumer_operation_id"]), str(row["chart_operation_id"]),
    )))
    _require(len(result) == 12, "producer atomic evidence lost a pair")
    return result


def producer_direct_algebra_summary(
    interface: object, composition: object,
) -> dict[str, object]:
    """Rebuild the independent algebra summary from the atomic slots."""

    rows = _producer_atomic_pair_rows(interface, composition)
    inverse = tuple(sorted(tuple(getattr(
        composition, "inverse_atomic_x_multiplicities",
    ))))
    pair_keys = tuple(str(row["pair_key"]) for row in rows)
    payload = {
        "schema": "plan24_independent_direct_algebra_v1",
        "pair_keys": list(pair_keys),
        "inverse_x_multiplicities": [list(row) for row in inverse],
        "arm_count": len(tuple(getattr(interface, "prefixes"))),
    }
    arm_count = len(tuple(getattr(interface, "prefixes")))
    summaries = [{
        key: value for key, value in row.items()
        if key not in {"pair_id", "variant_ids", "variants"}
    } | {"exact_729_replay": True} for row in rows]
    # IndependentAtomicPair.summary places pair_key after exact_729_replay;
    # dict insertion order is irrelevant to stable_digest and equality.
    pair_count = len(rows)
    return {
        "atomic_pairs": summaries,
        "atomic_pair_count": pair_count,
        "literal_cancellation_matching_count": sum(
            int(row["literal_cancellation_matching_count"]) for row in rows
        ),
        "ordered_mode_count": 2 * pair_count,
        "atomic_mode_count": pair_count,
        "abstract_mode_count": 3 * pair_count,
        "sequential_direct_trial_count": 2 * pair_count * arm_count,
        "atomic_direct_trial_count": pair_count * arm_count,
        "direct_logical_trial_count": 3 * pair_count * arm_count,
        "inverse_x_multiplicities": [list(row) for row in inverse],
        "mode_expanded_inverse_control_count": len(inverse) * 3 * arm_count,
        "algebra_id": stable_digest(payload),
    }


def producer_service_summary(foundation: object) -> dict[str, object]:
    """Compact the always-compiled producer service inventory."""

    adaptations = tuple(sorted(
        tuple(getattr(foundation, "adaptations")),
        key=lambda row: str(getattr(row, "adaptation_id")),
    ))
    services = tuple(sorted(
        tuple(getattr(foundation, "services")),
        key=lambda row: str(getattr(row, "service_id")),
    ))
    oriented = Counter(str(getattr(row, "source_kind"))
                       for row in adaptations)
    _require(all(count % 2 == 0 for count in oriented.values()),
             "oriented service adaptations do not pair by source")
    raw_counts = tuple(sorted((kind, count // 2)
                              for kind, count in oriented.items()))
    adaptation_ids = tuple(str(getattr(row, "adaptation_id"))
                           for row in adaptations)
    service_ids = tuple(str(getattr(row, "service_id")) for row in services)
    raw_hist = dict(sorted(Counter(
        str(getattr(row, "raw_shape_disposition")) for row in adaptations
    ).items()))
    reduced_hist = dict(sorted(Counter(
        str(getattr(row, "reduced_shape_disposition")) for row in adaptations
    ).items()))
    quotient_payload = {
        "schema": "plan24_independent_service_quotient_v1",
        "raw_source_counts": [list(row) for row in raw_counts],
        "adaptation_ids": list(adaptation_ids),
        "service_ids": list(service_ids),
    }
    return {
        "raw_source_counts": [list(row) for row in raw_counts],
        "raw_source_count": sum(count for _kind, count in raw_counts),
        "oriented_adaptation_count": len(adaptations),
        "coordinate_executable_adaptation_count": sum(
            bool(getattr(row, "coordinate_executable"))
            for row in adaptations
        ),
        "coordinate_blocked_adaptation_count": sum(
            not bool(getattr(row, "coordinate_executable"))
            for row in adaptations
        ),
        "service_count": len(services),
        "adaptation_ids_digest": stable_digest({
            "schema": "plan24_independent_adaptation_ids_v1",
            "ids": list(adaptation_ids),
        }),
        "service_ids_digest": stable_digest({
            "schema": "plan24_independent_service_ids_v1",
            "ids": list(service_ids),
        }),
        "raw_shape_histogram": raw_hist,
        "reduced_shape_histogram": reduced_hist,
        "quotient_id": stable_digest(quotient_payload),
    }


def _baseline_by_pair_arm(direct: object) -> dict[tuple[str, str], tuple[str, ...]]:
    grouped: dict[tuple[str, str], list[object]] = defaultdict(list)
    for outcome in tuple(getattr(direct, "outcomes")):
        if outcome.attempt.mode == "R_then_X":
            grouped[(outcome.attempt.pair_id, outcome.attempt.arm_id)].append(
                outcome
            )
    result = {}
    for key, rows in grouped.items():
        _require(len(rows) == 1,
                 "direct evidence has no unique ordered baseline")
        result[key] = _ids((row.term_sha256
                            for row in rows[0].missing_terms), unique=False)
    return result


def _baseline_charges_by_pair_arm(
    direct: object,
) -> dict[tuple[str, str], tuple[str, ...]]:
    rows = {}
    for outcome in tuple(getattr(direct, "outcomes")):
        if outcome.attempt.mode != "R_then_X":
            continue
        key = (outcome.attempt.pair_id, outcome.attempt.arm_id)
        _require(key not in rows,
                 "direct evidence has duplicate charge baselines")
        rows[key] = tuple(outcome.context_obstruction_charges)
    return rows


def _witness_key(row: object) -> tuple[object, ...]:
    from plan22_records import full_witness_class_id

    return (
        getattr(row, "term_key"), full_witness_class_id(row),
        getattr(row, "term_sha256"),
    )


def _register_witnesses(
    registry: dict[str, object], values: Iterable[object],
) -> None:
    for row in values:
        witness_id = str(getattr(row, "term_sha256"))
        previous = registry.setdefault(witness_id, row)
        _require(previous == row,
                 "one direct witness ID names two literal factors")


def _occurrence_evidence(
    values: Sequence[object], protected_ids: Sequence[str],
    registry: dict[str, object],
) -> list[dict[str, object]]:
    protected = set(protected_ids)
    rows = []
    for row in values:
        witness = getattr(row, "witness")
        _register_witnesses(registry, (witness,))
        literal = dict(row.to_data())
        _require(
            literal.get("occurrence_id") == getattr(row, "occurrence_id"),
            "direct occurrence serializer changed its payload-bound ID",
        )
        rows.append({
            **literal,
            "protected": getattr(row, "occurrence_id") in protected,
        })
    return sorted(rows, key=lambda item: str(item["occurrence_id"]))


def _adapter_evidence(values: Sequence[object]) -> list[dict[str, object]]:
    return [{
        "source_witness_id": row.source_witness.term_sha256,
        "target_witness_id": row.target_witness.term_sha256,
        "adapter_id": row.adapter_id,
    } for row in sorted(values, key=lambda item: item.adapter_id)]


def _select_direct_occurrences(
    values: Sequence[object], required: Sequence[object],
) -> tuple[tuple[str, ...], tuple[object, ...], tuple[object, ...]]:
    from plan24_records import GaugeAdapter
    from plan22_records import full_witness_class_id

    pending = list(values)
    selected = []
    missing = []
    adapters = []
    for wanted in sorted(required, key=_witness_key):
        index = next((position for position, actual in enumerate(pending)
                      if actual.witness == wanted), None)
        if index is None:
            wanted_class = full_witness_class_id(wanted)
            index = next((
                position for position, actual in enumerate(pending)
                if full_witness_class_id(actual.witness) == wanted_class
            ), None)
        if index is None:
            missing.append(wanted)
            continue
        actual = pending.pop(index)
        selected.append(actual.occurrence_id)
        if actual.witness != wanted:
            signs = []
            for left, right in zip(
                actual.witness.factors, wanted.factors, strict=True,
            ):
                sign = next(candidate for candidate in (-1, 1)
                            if tuple(candidate * value for value in left)
                            == right)
                signs.append(sign)
            adapters.append(GaugeAdapter.create(
                source_witness=actual.witness, target_witness=wanted,
                factor_signs=tuple(signs),
            ))
    return (
        tuple(sorted(selected)), tuple(sorted(missing, key=_witness_key)),
        tuple(sorted(adapters, key=lambda row: row.adapter_id)),
    )


def _state_columns(values: Sequence[object]) -> list[int]:
    return sorted(int(row.witness.column) for row in values)


def _atomic_owner_sources(
    variant: object, selected_ids: Sequence[str],
    before: Sequence[object], produced: Sequence[object],
) -> list[dict[str, object]]:
    from plan22_records import full_witness_class_id

    endpoint_by_id = {row.endpoint_id: row for row in variant.endpoints}
    before_by_id = {row.occurrence_id: row for row in before}
    pending_selected = list(selected_ids)
    endpoint_to_occurrence = {}
    for endpoint_id in variant.external_required_endpoint_ids:
        wanted = endpoint_by_id[endpoint_id].witness
        index = next((
            position for position, occurrence_id in enumerate(pending_selected)
            if before_by_id[occurrence_id].witness == wanted
        ), None)
        if index is None:
            wanted_class = full_witness_class_id(wanted)
            index = next((
                position for position, occurrence_id
                in enumerate(pending_selected)
                if full_witness_class_id(
                    before_by_id[occurrence_id].witness
                ) == wanted_class
            ), None)
        _require(index is not None,
                 "atomic evidence lost an external input owner")
        endpoint_to_occurrence[endpoint_id] = pending_selected.pop(index)
    pending_outputs = list(produced)
    endpoint_to_output = {}
    for endpoint_id in variant.external_produced_endpoint_ids:
        wanted = endpoint_by_id[endpoint_id].witness
        index = next((position for position, occurrence
                      in enumerate(pending_outputs)
                      if occurrence.witness == wanted), None)
        _require(index is not None,
                 "atomic evidence lost an external output owner")
        endpoint_to_output[endpoint_id] = pending_outputs.pop(index)
    rows = []
    for component in variant.owner_components:
        sources = tuple(sorted(
            endpoint_to_occurrence[endpoint_id]
            for endpoint_id, _owners in component.input_owner_bindings
        ))
        for endpoint_id, _owners in component.output_owner_bindings:
            rows.append({
                "output_occurrence_id": (
                    endpoint_to_output[endpoint_id].occurrence_id
                ),
                "source_occurrence_ids": list(sources),
            })
    return sorted(rows, key=lambda row: str(row["output_occurrence_id"]))


def _direct_replay_evidence(
    *, outcome: object, prefix: object, consumer: object, chart: object,
    detail: object, variant: object | None, registry: dict[str, object],
    foundation: object, prefix_blocked: bool = False,
) -> dict[str, object]:
    """Serialize one route from the same literal transition objects."""

    if prefix_blocked:
        pre_state = prefix
        transitions = ()
        atomic_result = None
        repair_result = None
    elif variant is None:
        pre_state = detail.before
        transitions = tuple(
            row for row in detail.transitions
            if row.step.status != "not_reached"
        )
        atomic_result = None
        repair_result = detail.repair
    else:
        pre_state = detail.before
        transitions = ()
        atomic_result = detail
        repair_result = detail.repair
    pre_occurrences = tuple(pre_state.live_occurrences)
    live_occurrences = tuple(outcome.seam_state.live_occurrences)
    protected_ids = tuple(outcome.protected_occurrence_ids)
    pre_rows = _occurrence_evidence(
        pre_occurrences, protected_ids, registry,
    )
    live_rows = _occurrence_evidence(
        live_occurrences, protected_ids, registry,
    )
    _register_witnesses(registry, outcome.required_terms)
    present_ids, derived_missing, route_adapters = (
        _select_direct_occurrences(live_occurrences, outcome.required_terms)
    )
    _require(
        tuple(row.term_sha256 for row in derived_missing)
        == tuple(row.term_sha256 for row in outcome.missing_terms),
        "direct route seam partition differs from its outcome",
    )
    present_set = set(present_ids)
    extra_witnesses = tuple(sorted((
        row.witness for row in live_occurrences
        if row.occurrence_id not in present_set
    ), key=_witness_key))
    _register_witnesses(registry, extra_witnesses)

    from types import SimpleNamespace
    from u3_plan24_service_lift import (
        _trace_atomic_step, _trace_operand_step,
    )

    steps = []
    attempted_ids: set[str] = set()
    committed_ids: set[str] = set()
    rolled_back_ids: set[str] = set()
    column_states = [_state_columns(pre_occurrences)]
    current_state = pre_state
    resource_attempted: set[str] = set()
    resource_committed: set[str] = set()
    resource_rolled_back: set[str] = set()
    resources = tuple(chart.chart_resources.resource_ids)
    sanctioned_collision_columns: set[int] = set()
    if prefix_blocked:
        trace_rows = ()
    elif variant is None:
        operands = {"R1_consumer": consumer, "X_chart": chart}
        trace_rows = []
        for transition in transitions:
            role = transition.step.step_role
            operand = operands[role]
            trace = _trace_operand_step(
                current_state, operand, transition, step_role=role,
            )
            trace_rows.append((trace, transition, operand))
            if transition.after is not None:
                current_state = transition.after
    else:
        trace = _trace_atomic_step(
            pre_state, SimpleNamespace(variant=variant), atomic_result,
        )
        trace_rows = ((trace, atomic_result, variant),)

    for trace, raw_result, operand in trace_rows:
        selected_ids, step_missing, step_adapters = (
            _select_direct_occurrences(
                trace.before_occurrences, trace.required_terms,
            )
        )
        committed = trace.status == "applied"
        status = "committed" if committed else (
            "blocked" if step_missing else "rolled_back"
        )
        produced_occurrences = (
            trace.produced_occurrences if committed else ()
        )
        _register_witnesses(registry, trace.required_terms)
        _register_witnesses(registry, trace.produced_terms)
        _register_witnesses(registry, step_missing)
        output_rows = _occurrence_evidence(
            produced_occurrences, (), registry,
        )
        if committed and variant is None:
            owner_sources = [{
                "output_occurrence_id": row.occurrence_id,
                "source_occurrence_ids": list(selected_ids),
            } for row in produced_occurrences]
        elif committed:
            owner_sources = _atomic_owner_sources(
                variant, selected_ids, trace.before_occurrences,
                produced_occurrences,
            )
        else:
            owner_sources = []
        owner_sources.sort(
            key=lambda row: str(row["output_occurrence_id"])
        )
        cancellation_pairs = (
            trace.canceled_occurrence_pairs if committed else ()
        )
        if committed and cancellation_pairs:
            occurrence_by_id = {
                row.occurrence_id: row for row in (
                    *trace.before_occurrences, *trace.produced_occurrences,
                )
            }
            sanctioned_collision_columns.update(
                occurrence_by_id[left].witness.column
                for left, _right in cancellation_pairs
            )
        steps.append({
            "operation_id": trace.operation_id,
            "step_role": trace.step_role, "status": status,
            "required_witness_ids": list(_ids(
                (row.term_sha256 for row in trace.required_terms),
                unique=False,
            )),
            "produced_witness_ids": list(_ids(
                (row.term_sha256 for row in trace.produced_terms),
                unique=False,
            )),
            "selected_occurrence_ids": list(selected_ids),
            "missing_witness_ids": list(_ids(
                (row.term_sha256 for row in step_missing), unique=False,
            )),
            "gauge_adapters": _adapter_evidence(step_adapters),
            "output_occurrences": output_rows,
            "output_owner_sources": owner_sources,
            "canceled_occurrence_pairs": [
                list(row) for row in cancellation_pairs
            ],
        })
        attempted_ids.update(selected_ids)
        if committed:
            committed_ids.update(selected_ids)
        else:
            rolled_back_ids.update(selected_ids)
        transient = [
            row.witness.column for row in trace.before_occurrences
            if row.occurrence_id not in set(selected_ids)
        ]
        if not step_missing:
            transient.extend(row.column for row in trace.produced_terms)
        column_states.append(sorted(transient))
        if committed and trace.after_occurrences is not None:
            column_states.append(_state_columns(trace.after_occurrences))
        else:
            column_states.append(_state_columns(trace.before_occurrences))
        if trace.step_role in {"X_chart", "atomic_R1_X"}:
            resource_attempted.update(resources)
            if committed:
                resource_committed.update(resources)
            else:
                resource_rolled_back.update(resources)

    if column_states[-1] != _state_columns(live_occurrences):
        column_states.append(_state_columns(live_occurrences))
    if variant is not None and not prefix_blocked:
        endpoint_by_id = {
            row.endpoint_id: row for row in variant.endpoints
        }
        sanctioned_collision_columns.update(
            endpoint_by_id[edge.left_endpoint_id].witness.column
            for edge in variant.cancellation_edges
        )
    collisions = tuple(sorted({
        column for state in column_states
        for column, count in Counter(state).items() if count > 1
        if column not in sanctioned_collision_columns
    }))

    final_remaining = tuple(outcome.seam_state.remaining_resource_ids)
    final_used = tuple(outcome.seam_state.used_resource_ids)
    resource_status = (
        "not_attached" if prefix_blocked else
        "committed" if final_used else "available"
    )
    formal = pre_state.formal_obligation
    _register_witnesses(registry, (formal.witness,))
    protected_multiset = Counter(
        (row.witness.term_sha256, tuple(row.owners))
        for row in pre_occurrences if row.occurrence_id in set(protected_ids)
    )
    protected_rows = []
    for row in live_occurrences:
        key = (row.witness.term_sha256, tuple(row.owners))
        if protected_multiset[key]:
            protected_rows.append({
                "occurrence_id": row.occurrence_id,
                "witness_id": row.witness.term_sha256,
                "owners": list(row.owners),
            })
            protected_multiset[key] -= 1
    protected_rows.sort(key=lambda row: str(row["occurrence_id"]))

    from u3_plan22_context import literal_context_operation
    repair_operation = literal_context_operation(
        foundation.operation_by_id[foundation.repair_operation_id]
    )
    _register_witnesses(registry, repair_operation.required_terms)
    _register_witnesses(registry, repair_operation.produced_terms)
    repair_present, repair_missing, repair_adapters = (
        _select_direct_occurrences(
            live_occurrences, repair_operation.required_terms,
        )
    )
    repair_attempted = repair_result is not None
    repair_ready = (
        bool(repair_result.ready) if repair_result is not None else False
    )
    if repair_result is not None:
        _require(
            tuple(row.term_sha256 for row in repair_result.missing_terms)
            == tuple(row.term_sha256 for row in repair_missing)
            and tuple(row.adapter_id for row in repair_result.gauge_adapters)
            == tuple(row.adapter_id for row in repair_adapters)
            and (
                repair_result.ready
                and repair_result.reason == "ready"
                and repair_result.state is not None
                or not repair_result.ready
                and repair_result.reason != "ready"
                and repair_result.state is None
            ),
            "direct repair evidence contradicts its symbolic preflight",
        )
    return {
        "required_witness_ids": list(_ids(
            (row.term_sha256 for row in outcome.required_terms),
            unique=False,
        )),
        "present_occurrence_ids": list(present_ids),
        "missing_witness_ids": list(_ids(
            (row.term_sha256 for row in outcome.missing_terms),
            unique=False,
        )),
        "extra_witness_ids": list(_ids(
            (row.term_sha256 for row in extra_witnesses), unique=False,
        )),
        "gauge_adapters": _adapter_evidence(route_adapters),
        "pre_occurrences": pre_rows, "live_occurrences": live_rows,
        "steps": steps,
        "transaction": {
            "attempted_occurrence_ids": sorted(attempted_ids),
            "committed_occurrence_ids": sorted(committed_ids),
            "rolled_back_occurrence_ids": sorted(rolled_back_ids),
        },
        "resources": {
            "chart_id": chart.operation_id,
            "contract_id": stable_digest({
                "schema": "plan24_independent_chart_resource_contract_v1",
                "chart_id": chart.operation_id,
                "leaves": sorted((
                    leaf.to_data() for leaf in chart.chart_resources.leaves
                ), key=lambda row: (
                    str(row["presentation_id"]), int(row["orientation"]),
                    str(row["leaf_id"]),
                )),
                "resource_ids": list(resources),
            }),
            "universe_ids": list(resources),
            "remaining_ids": list(final_remaining),
            "used_ids": list(final_used),
            "attempted_ids": sorted(resource_attempted),
            "committed_ids": sorted(resource_committed),
            "rolled_back_ids": sorted(resource_rolled_back),
            "status": resource_status,
        },
        "formal_obligation": {
            "witness_id": formal.witness.term_sha256,
            "owner": formal.formal_owner_id, "visible": True,
        },
        "protected_rows": protected_rows,
        "column_states": column_states,
        "collision_columns": list(collisions),
        "source_future_id": pre_state.source_future_id,
        "boundary_entries": [list(row) for row in pre_state.boundary_entries],
        "goal_pairs": [list(row) for row in pre_state.goal_pairs],
        "repair": {
            "attempted": repair_attempted,
            "operation_id": repair_operation.operation_id,
            "required_witness_ids": list(_ids(
                (row.term_sha256
                 for row in repair_operation.required_terms),
                unique=False,
            )),
            "produced_witness_ids": list(_ids(
                (row.term_sha256
                 for row in repair_operation.produced_terms),
                unique=False,
            )),
            "present_occurrence_ids": list(repair_present),
            "missing_witness_ids": list(_ids(
                (row.term_sha256 for row in repair_missing), unique=False,
            )),
            "gauge_adapters": _adapter_evidence(repair_adapters),
            "ready": repair_ready,
        },
    }


def direct_evidence(
    interface: object, composition: object, direct: object,
) -> dict[str, object]:
    """Serialize all pair variants and route outcomes without selection."""

    pair_rows = _producer_atomic_pair_rows(interface, composition)
    pairs = [{
        key: value for key, value in row.items() if key != "pair_key"
    } for row in pair_rows]
    pairs.sort(key=lambda row: str(row["pair_id"]))
    baselines = _baseline_by_pair_arm(direct)
    baseline_charges = _baseline_charges_by_pair_arm(direct)
    slots = {row.pair_id: row for row in tuple(getattr(
        composition, "pair_slots",
    ))}
    pair_cells = {row.pair_id: row for row in interface.pair_cells}
    consumers = {row.row_id: row for row in interface.consumer_operands}
    charts = {row.row_id: row for row in interface.chart_operands}
    prefixes = {row.arm_id: row for row in interface.prefixes}
    prefix_admissibilities = {
        row.arm_id: row for row in interface.prefix_admissibilities
    }
    ordered_traces = {
        (row.pair_id, row.order): row for row in composition.ordered_traces
    }
    foundation = interface.foundation
    registry: dict[str, object] = {}
    outcomes = []
    logical = set()
    for outcome in tuple(getattr(direct, "outcomes")):
        attempt = outcome.attempt
        key = (attempt.pair_id, attempt.arm_id)
        _require(key in baselines, "direct outcome lost its R-then-X baseline")
        cooutputs = len(tuple(outcome.cooutput_fates))
        atomic_arity = (
            len(slots[attempt.pair_id].external_required_terms)
            if attempt.mode == "atomic" else 0
        )
        pair = pair_cells[attempt.pair_id]
        consumer = consumers[pair.consumer_row_id]
        chart = charts[pair.chart_row_id]
        prefix = prefixes[attempt.arm_id]
        admissibility = prefix_admissibilities[attempt.arm_id]
        _require(
            attempt.prefix_admissibility_id
            == admissibility.admissibility_id,
            "direct outcome is rebound from its prefix admissibility",
        )
        prefix_blocked = admissibility.status == "context_blocked"
        variant = None
        if attempt.mode == "atomic":
            from u3_plan24_lift import replay_atomic_arm

            variant = next(
                row for row in slots[attempt.pair_id].variants
                if row.variant_id == outcome.atomic_variant_id
            )
            if not prefix_blocked:
                replay = replay_atomic_arm(
                    prefix, slots[attempt.pair_id], chart,
                    pair_id=attempt.pair_id,
                    prefix_admissibility=admissibility,
                    foundation=foundation,
                )
                detail = next(
                    row for row in replay.variants
                    if row.variant_id == outcome.atomic_variant_id
                )
        else:
            from u3_plan24_lift import replay_ordered_arm_detail

            if not prefix_blocked:
                trace = ordered_traces[(attempt.pair_id, attempt.mode)]
                detail = replay_ordered_arm_detail(
                    prefix, consumer, chart, order=attempt.mode,
                    pair_id=attempt.pair_id,
                    common_trace_id=trace.trace_id,
                    prefix_admissibility=admissibility,
                    foundation=foundation,
                )
        if prefix_blocked:
            from types import SimpleNamespace
            from u3_plan24_lift import prefix_context_block_attempt

            expected_attempt = prefix_context_block_attempt(
                prefix, admissibility, chart,
                pair_id=attempt.pair_id, mode=attempt.mode,
                common_trace_id=(
                    None if attempt.mode == "atomic"
                    else ordered_traces[
                        (attempt.pair_id, attempt.mode)
                    ].trace_id
                ),
                atomic_slot=(
                    slots[attempt.pair_id]
                    if attempt.mode == "atomic" else None
                ),
                foundation=foundation,
            )
            _require(
                expected_attempt.attempt_id == attempt.attempt_id
                and not attempt.step_ids
                and outcome.failing_stage
                == "prefix_context_admissibility"
                and outcome.failure_reason == admissibility.reason,
                "blocked prefix executed a pair step or lost its exact charge",
            )
            detail = SimpleNamespace(
                before=prefix, transitions=(), repair=None,
            )
        if prefix_blocked:
            _require(
                prefix.state_id == outcome.seam_state.state_id,
                "prefix block changed its algebraic seam",
            )
        else:
            _require(
                detail.seam_state.state_id == outcome.seam_state.state_id,
                "direct evidence replay reaches a different first seam",
            )
        replay_payload = _direct_replay_evidence(
            outcome=outcome, prefix=prefix, consumer=consumer, chart=chart,
            detail=detail, variant=variant, registry=registry,
            foundation=foundation, prefix_blocked=prefix_blocked,
        )
        outcomes.append({
            "outcome_id": outcome.outcome_id,
            "pair_id": attempt.pair_id, "arm_id": attempt.arm_id,
            "prefix_admissibility_id": admissibility.admissibility_id,
            "prefix_admissibility_status": admissibility.status,
            "prefix_admissibility_reason": admissibility.reason,
            "mode": attempt.mode,
            "atomic_variant_id": outcome.atomic_variant_id,
            "status": outcome.route_status,
            "missing_witness_ids": list(_ids(
                (row.term_sha256 for row in outcome.missing_terms),
                unique=False,
            )),
            "baseline_missing_witness_ids": list(baselines[key]),
            "baseline_context_obstruction_charges": list(
                baseline_charges[key]
            ),
            "context_obstruction_charges": list(_labels(
                outcome.context_obstruction_charges
            )),
            "failing_stage": outcome.failing_stage,
            "failure_reason": outcome.failure_reason,
            "remaining_suffix_roles": list(outcome.remaining_suffix_roles),
            "frontier_peak": outcome.frontier_weight,
            "cooutput_count": cooutputs,
            "cooutput_fates": [
                row.to_data() for row in sorted(
                    tuple(outcome.cooutput_fates),
                    key=lambda item: item.fate_id,
                )
            ],
            "atomic_interface_arity": atomic_arity,
            "replay": replay_payload,
        })
        logical.add((attempt.pair_id, attempt.mode, attempt.arm_id))
    outcomes.sort(key=lambda row: str(row["outcome_id"]))
    counts = {
        "pair_count": len(pairs),
        "abstract_mode_count": 3 * len(pairs),
        "logical_trial_count": len(logical),
        "sequential_logical_trial_count": sum(
            mode != "atomic" for _pair, mode, _arm in logical
        ),
        "atomic_logical_trial_count": sum(
            mode == "atomic" for _pair, mode, _arm in logical
        ),
        "prefix_blocked_logical_trial_count": len({
            (row["pair_id"], row["mode"], row["arm_id"])
            for row in outcomes
            if row["prefix_admissibility_status"] == "context_blocked"
        }),
        "materialized_prefix_logical_trial_count": len({
            (row["pair_id"], row["mode"], row["arm_id"])
            for row in outcomes
            if row["prefix_admissibility_status"] == "admissible"
        }),
        "route_outcome_count": len(outcomes),
        "atomic_variant_outcome_count": sum(
            row["mode"] == "atomic" for row in outcomes
        ),
        "success_outcome_count": sum(
            row["status"] == "conditional_suffix" for row in outcomes
        ),
    }
    witness_rows = [
        registry[key].to_data() for key in sorted(registry)
    ]
    annotations = [
        row.to_data() for row in sorted(
            tuple(getattr(direct, "defect_annotations")),
            key=lambda item: item.outcome_id,
        )
    ]
    payload = {
        "schema": "plan24_independent_direct_evidence_v1",
        "witnesses": witness_rows, "pairs": pairs,
        "outcomes": outcomes, "defect_annotations": annotations,
        "counts": counts,
    }
    return {**payload, "digest": stable_digest(payload)}


def _operational_contexts(direct: object) -> dict[str, str]:
    result = {}
    for cell in tuple(getattr(direct, "operational_antichain")):
        for residual_id in (
            *tuple(cell.residual_ids), *tuple(cell.dominated_residual_ids),
        ):
            previous = result.setdefault(residual_id,
                                         cell.operational_context_id)
            _require(previous == cell.operational_context_id,
                     "one residual appears in two operational contexts")
    return result


def _operational_context_evidence(
    residual: object, outcome: object, expected_id: str,
) -> dict[str, object]:
    """Serialize every coordinate used by the operational antichain key."""

    payload = {
        "schema": "plan24_operational_residual_context_v1",
        "pair_id": residual.pair_id,
        "mode": residual.mode,
        "arm_id": residual.arm_id,
        "failing_stage": residual.failing_stage,
        "required_literal_counter": [
            list(row) for row in literal_witness_counter(
                residual.required_terms
            )
        ],
        "extra_literal_counter": [
            list(row) for row in literal_witness_counter(residual.extra_terms)
        ],
        "owner_bindings": [
            [row, list(owners)] for row, owners in residual.owner_bindings
        ],
        "remaining_resource_ids": list(residual.remaining_resource_ids),
        "used_resource_ids": list(residual.used_resource_ids),
        "forbidden_columns": list(residual.forbidden_columns),
        "protected_occurrence_ids": list(
            residual.protected_occurrence_ids
        ),
        "boundary_entries": [list(row) for row in residual.boundary_entries],
        "goal_pairs": [list(row) for row in residual.goal_pairs],
        "remaining_suffix_roles": list(residual.remaining_suffix_roles),
        "repair_literal_counter": [
            list(row) for row in literal_witness_counter(
                residual.repair_required_terms
            )
        ],
        "context_obstruction_charges": list(
            residual.context_obstruction_charges
        ),
        "cooutput_fates": [
            [row.occurrence_id, list(row.stage_roles),
             row.terminal_disposition]
            for row in sorted(
                tuple(outcome.cooutput_fates),
                key=lambda item: (
                    item.occurrence_id, item.stage_roles,
                    item.terminal_disposition,
                ),
            )
        ],
    }
    context_id = stable_digest(payload)
    _require(
        context_id == expected_id,
        "serialized operational context differs from the antichain key",
    )
    return {**payload, "operational_context_id": context_id}


def residual_evidence_rows(
    direct: object, direct_section: Mapping[str, object], *,
    provider_rows: Mapping[str, Mapping[str, object]],
    interface_maps: Sequence[object], scientific_frontier: object | None,
) -> tuple[list[dict[str, object]], list[dict[str, object]], list[dict[str, object]]]:
    """Build literal residual, witness-registry, and map rows.

    Digesting is intentionally left to :func:`independent_evidence`; the
    checker-owned causal schema is versioned there as one unit.
    """

    outcomes_by_residual: dict[str, list[object]] = defaultdict(list)
    for outcome in tuple(getattr(direct, "outcomes")):
        if not outcome.success:
            outcomes_by_residual[outcome.to_residual().residual_id].append(
                outcome
            )
    contexts = _operational_contexts(direct)
    interfaces = {row.residual_id: row for row in tuple(
        getattr(direct, "interfaces")
    )}
    direct_outcomes = {
        str(row["outcome_id"]): row
        for row in direct_section["outcomes"]  # type: ignore[index]
    }
    witnesses = {}
    rows = []
    for residual in tuple(getattr(direct, "residuals")):
        outcome_rows = tuple(sorted(
            outcomes_by_residual[residual.residual_id],
            key=lambda row: row.outcome_id,
        ))
        _require(outcome_rows and residual.residual_id in contexts,
                 "residual evidence lost an outcome or typed context")
        for outcome in outcome_rows:
            for witness in (*outcome.missing_terms, *(
                # Baseline witnesses can differ from the residual itself.
                next(row for row in tuple(getattr(direct, "outcomes"))
                     if row.attempt.pair_id == outcome.attempt.pair_id
                     and row.attempt.arm_id == outcome.attempt.arm_id
                     and row.attempt.mode == "R_then_X").missing_terms
            )):
                previous = witnesses.setdefault(witness.term_sha256, witness)
                _require(previous == witness,
                         "one witness ID names two literal factors")
        first_direct = direct_outcomes[outcome_rows[0].outcome_id]
        provider = dict(provider_rows[residual.residual_id])
        operational_context = _operational_context_evidence(
            residual, outcome_rows[0], contexts[residual.residual_id],
        )
        interface = interfaces[residual.residual_id].to_data()
        rows.append({
            "residual_id": residual.residual_id,
            "outcome_ids": [row.outcome_id for row in outcome_rows],
            "pair_id": residual.pair_id, "arm_id": residual.arm_id,
            "mode": residual.mode,
            "operational_context_id": contexts[residual.residual_id],
            "interface_id": interfaces[residual.residual_id].interface_id,
            "operational_context": operational_context,
            "interface": interface,
            "missing_witness_ids": list(first_direct["missing_witness_ids"]),
            "baseline_missing_witness_ids": list(
                first_direct["baseline_missing_witness_ids"]
            ),
            "context_obstruction_charges": list(
                residual.context_obstruction_charges
            ),
            "baseline_context_obstruction_charges": list(
                first_direct["baseline_context_obstruction_charges"]
            ),
            "provider_readiness": provider["provider_readiness"],
            "provider_route_ids": list(provider["provider_route_ids"]),
            "provider_first_failures": list(
                provider["provider_first_failures"]
            ),
            "dominating_residual_id": provider.get(
                "dominating_residual_id"
            ),
            "frontier_peak": residual.frontier_weight,
            "atomic_interface_arity": first_direct[
                "atomic_interface_arity"
            ],
            "failing_stage": residual.failing_stage,
            "failure_reason": outcome_rows[0].failure_reason,
            "remaining_suffix_roles": list(residual.remaining_suffix_roles),
        })
    rows.sort(key=lambda row: str(row["residual_id"]))
    witness_rows = [witnesses[key].to_data() for key in sorted(witnesses)]
    maps = [
        row.to_data()
        for row in sorted(interface_maps, key=lambda row: row.map_id)
    ]
    return rows, witness_rows, maps


def diagnostic_evidence(
    diagnostics: object, composition: object,
) -> dict[str, object]:
    """Serialize the complete observational atlas for neutral replay.

    The producer exposes literal rows and typed-state registries only.  It
    deliberately does not import or reuse any checker normalization helper.
    """

    arms = sorted(
        (row.to_data() for row in tuple(getattr(diagnostics, "arm_audits"))),
        key=lambda row: str(row["arm_id"]),
    )
    stars = sorted(
        (row.to_data()
         for row in tuple(getattr(diagnostics, "star_equalities"))),
        key=lambda row: tuple(row["cut_ids"]),
    )
    cocycles = sorted(
        (row.to_data()
         for row in tuple(getattr(diagnostics, "cocycle_identities"))),
        key=lambda row: tuple(row["cut_ids"]),
    )
    cells_objects = tuple(getattr(diagnostics, "comparison_cells"))
    cells = sorted(
        (row.to_data(include_observations=True) for row in cells_objects),
        key=lambda row: (str(row["pair_id"]), str(row["arm_id"])),
    )
    ambiguities = sorted(
        (row.to_data()
         for row in tuple(getattr(diagnostics, "ambiguity_relations"))),
        key=lambda row: str(row["relation_id"]),
    )

    typed_state_by_id: dict[str, dict[str, object]] = {}
    observation_states = []
    mode_histogram: Counter[str] = Counter()
    classification_histogram: Counter[str] = Counter()
    for cell in cells_objects:
        classification_histogram.update(tuple(cell.classifications))
        for observation in tuple(cell.observations):
            mode_histogram[observation.mode] += 1
            for state in (observation.before_key, observation.endpoint_key):
                state_data = state.to_data()
                previous = typed_state_by_id.setdefault(
                    state.presentation_state_id, state_data,
                )
                _require(previous == state_data,
                         "one presentation ID names two typed states")
            observation_states.append({
                "observation_id": observation.observation_id,
                "before_presentation_state_id": (
                    observation.before_key.presentation_state_id
                ),
                "endpoint_presentation_state_id": (
                    observation.endpoint_key.presentation_state_id
                ),
            })
    typed_states = [typed_state_by_id[key]
                    for key in sorted(typed_state_by_id)]
    observation_states.sort(key=lambda row: str(row["observation_id"]))

    pair_metadata = []
    for pair in tuple(getattr(composition.source_interface, "pair_cells")):
        pair_metadata.append({
            "pair_id": pair.pair_id,
            "forced_order": pair.forced_order,
            "shared_input_class_ids": list(
                pair.shared_unique_input_class_ids
            ),
            "collision_columns": list(pair.collision_columns),
        })
    pair_metadata.sort(key=lambda row: str(row["pair_id"]))

    cooutput_histogram = Counter(
        len(row.cooutput_occurrence_ids)
        for row in tuple(getattr(diagnostics, "arm_audits"))
    )
    counts = {
        "arm_audit_count": len(arms),
        "companion_audit_count": sum(
            len(row.companion_audits)
            for row in tuple(getattr(diagnostics, "arm_audits"))
        ),
        "star_equality_count": len(stars),
        "cocycle_identity_count": len(cocycles),
        "comparison_cell_count": len(cells),
        "parse_observation_count": len(observation_states),
        "ambiguity_relation_count": len(ambiguities),
        "visible_cooutput_count_histogram": {
            str(key): value for key, value in sorted(
                cooutput_histogram.items()
            )
        },
        "parse_mode_histogram": dict(sorted(mode_histogram.items())),
        "classification_histogram": dict(sorted(
            classification_histogram.items()
        )),
    }
    payload = {
        "schema": "plan24_independent_diagnostic_evidence_v1",
        "arm_audits": arms, "star_equalities": stars,
        "cocycles": cocycles, "typed_states": typed_states,
        "pair_metadata": pair_metadata,
        "observation_states": observation_states,
        "comparison_cells": cells, "ambiguities": ambiguities,
        "counts": counts,
    }
    return {**payload, "digest": stable_digest(payload)}


def inverse_control_evidence(composition: object) -> dict[str, object]:
    """Bind all algebraic inverse replays and their coordinate denominator."""

    descriptors_obj = tuple(getattr(composition, "inverse_controls"))
    replays_obj = tuple(getattr(composition, "inverse_control_replays"))
    interface = getattr(composition, "source_interface", None)
    _require(interface is not None,
             "inverse controls lost their prefix-admissibility source")
    prefix_by_arm = {
        row.arm_id: row
        for row in tuple(getattr(interface, "prefix_admissibilities"))
    }
    _require(
        len(prefix_by_arm)
        == EXPECTED_ADMISSIBLE_PREFIX_COUNT + EXPECTED_BLOCKED_PREFIX_COUNT
        and sum(row.status == "admissible" for row in prefix_by_arm.values())
        == EXPECTED_ADMISSIBLE_PREFIX_COUNT
        and sum(row.status == "context_blocked"
                for row in prefix_by_arm.values())
        == EXPECTED_BLOCKED_PREFIX_COUNT,
        "inverse controls lost the measured 6+1 prefix partition",
    )
    descriptors = sorted(
        (row.to_data() for row in descriptors_obj),
        key=lambda row: str(row["descriptor_id"]),
    )
    replays = sorted(
        (row.to_data() for row in replays_obj),
        key=lambda row: str(row["replay_id"]),
    )
    descriptor_ids = {str(row["descriptor_id"]) for row in descriptors}
    replay_descriptor_ids = {
        str(row["descriptor_id"]) for row in replays
    }
    _require(
        len(descriptors) == len(replays)
        == EXPECTED_EXPANDED_INVERSE_CONTROL_COUNT
        and len(descriptor_ids) == len(descriptors)
        and replay_descriptor_ids == descriptor_ids
        and all(
            row["expected_disposition"] == row["observed_disposition"]
            and row["exact_729_replay"] is True
            and row["inverse_control"] is True
            for row in replays
        ),
        "inverse controls are descriptive expectations without 84 replays",
    )
    coordinate_applicable = 0
    algebraic_only = 0
    for replay in replays_obj:
        attempt = replay.attempt
        _require(
            attempt.arm_id in prefix_by_arm
            and attempt.prefix_admissibility_id
            == prefix_by_arm[attempt.arm_id].admissibility_id,
            "inverse replay is rebound from its prefix admissibility",
        )
        if prefix_by_arm[attempt.arm_id].status == "admissible":
            coordinate_applicable += 1
        else:
            algebraic_only += 1
    counts = {
        "descriptor_count": len(descriptors),
        "replay_count": len(replays),
        "coordinate_applicable_replay_count": coordinate_applicable,
        "algebraic_only_replay_count": algebraic_only,
        "mode_histogram": dict(sorted(Counter(
            str(row.attempt.mode) for row in replays_obj
        ).items())),
        "expected_disposition_histogram": dict(sorted(Counter(
            str(row.expected_disposition) for row in replays_obj
        ).items())),
        "observed_disposition_histogram": dict(sorted(Counter(
            str(row.observed_disposition) for row in replays_obj
        ).items())),
        "failure_reason_histogram": dict(sorted(Counter(
            str(row.failure_reason) for row in replays_obj
        ).items())),
    }
    _require(
        coordinate_applicable
        == EXPECTED_COORDINATE_APPLICABLE_INVERSE_CONTROL_COUNT
        and algebraic_only
        == EXPECTED_ALGEBRAIC_ONLY_INVERSE_CONTROL_COUNT
        and coordinate_applicable + algebraic_only == len(replays),
        "inverse replay denominator differs from the measured 72+12 split",
    )
    payload = {
        "schema": "plan24_independent_inverse_control_evidence_v1",
        "descriptors": descriptors, "replays": replays,
        "counts": counts,
    }
    return {**payload, "digest": stable_digest(payload)}


def result_runs(joins: Sequence[object]) -> list[dict[str, object]]:
    """Losslessly run-length encode an ordinal prefix by compact status."""

    ordered = tuple(sorted(joins, key=lambda row: row.schedule_ordinal))
    _require(all(row.schedule_ordinal == index
                 for index, row in enumerate(ordered)),
             "service results are not an ordinal prefix")
    runs = []
    for row in ordered:
        if runs and runs[-1]["status"] == row.status:
            runs[-1]["stop"] = row.schedule_ordinal + 1
        else:
            runs.append({
                "start": row.schedule_ordinal,
                "stop": row.schedule_ordinal + 1,
                "status": row.status,
            })
    return runs


def _descriptor_digest(schedule: object, ordinal: int) -> str:
    return stable_digest({
        "schema": "plan24_independent_schedule_descriptor_v1",
        "ordinal": ordinal,
        "descriptor": schedule.descriptor_at(ordinal),
    })


def schedule_core_evidence(
    *, service_atlas: object, schedule: object, execution: object,
    causal_seams: Sequence[Mapping[str, object]],
) -> dict[str, object]:
    """Serialize candidates, reached contexts, RLE results, and cursor."""

    candidates: dict[str, set[tuple[str, str]]] = {
        row.residual_id: set() for row in schedule.candidate_census
    }
    census_by_id = {
        row.residual_id: row for row in schedule.candidate_census
    }
    _require(
        len(census_by_id) == len(tuple(schedule.candidate_census)),
        "service schedule repeats an endpoint-census residual",
    )
    for group in schedule.groups:
        _require(
            group.residual.residual_id in census_by_id,
            "service schedule group has no endpoint-census row",
        )
        candidates[group.residual.residual_id].update(
            (match.service_id, match.choice_id) for match in group.matches
        )
    candidate_rows = []
    for residual_id, matches in sorted(candidates.items()):
        census = census_by_id[residual_id]
        candidate_rows.append({
            "residual_id": residual_id,
            "matches": [list(row) for row in sorted(matches)],
            "bucket_union_service_count": (
                census.bucket_union_service_count
            ),
            "full_coverage_service_count": (
                census.full_coverage_service_count
            ),
            "full_coverage_choice_count": (
                census.full_coverage_choice_count
            ),
            "partial_coverage_rejected_count": (
                census.partial_coverage_rejected_count
            ),
            "zero_witness_excluded": census.zero_witness_excluded,
        })
    cursor = None
    if execution.cursor is not None:
        ordinal = execution.cursor.next_service_ordinal
        cursor = {
            "cursor_id": execution.cursor.cursor_id,
            "next_ordinal": ordinal,
            "next_descriptor_digest": _descriptor_digest(schedule, ordinal),
        }
    causal_rows = [dict(row) for row in causal_seams]
    causal_rows.sort(key=lambda row: (
        str(row["residual_id"]), str(row["mode"]),
        "" if row["atomic_variant_id"] is None
        else str(row["atomic_variant_id"]),
        SERVICE_SEAMS.index(str(row["seam"])),
        "" if row["context_id"] is None else str(row["context_id"]),
    ))
    counts = {
        "candidate_set_count": len(candidate_rows),
        "context_count": sum(
            row["reachability"] == "reachable" for row in causal_rows
        ),
        "causal_seam_count": len(causal_rows),
        "total_rows": schedule.manifest.total_rows,
        "processed_rows": len(execution.joins),
        "join_result_count": len(execution.joins),
        "success_rows": sum(
            row.status == "conditional_suffix" for row in execution.joins
        ),
        "pending_residual_count": len({
            row["residual_id"] for row in causal_rows
            if not execution.complete
        }),
        "bucket_union_residual_service_incidence_count": sum(
            row.bucket_union_service_count
            for row in schedule.candidate_census
        ),
        "full_coverage_residual_service_incidence_count": sum(
            row.full_coverage_service_count
            for row in schedule.candidate_census
        ),
        "full_coverage_residual_choice_incidence_count": sum(
            row.full_coverage_choice_count
            for row in schedule.candidate_census
        ),
        "partial_coverage_rejected_residual_service_incidence_count": sum(
            row.partial_coverage_rejected_count
            for row in schedule.candidate_census
        ),
        "zero_witness_excluded_residual_count": sum(
            row.zero_witness_excluded
            for row in schedule.candidate_census
        ),
    }
    payload = {
        "schema": "plan24_independent_schedule_evidence_v1",
        "candidate_sets": candidate_rows,
        "causal_seams": causal_rows,
        "manifest": {
            "total_rows": schedule.manifest.total_rows,
            "ordering_rule": schedule.manifest.ordering_rule,
            "ordering_digest": schedule.manifest.ordering_digest,
            "payload_digest": schedule.manifest.payload_digest,
        },
        "result_runs": result_runs(execution.joins),
        "join_results": [
            {**join.to_data(), **trace.to_data()}
            for join, trace in zip(
                execution.joins, execution.join_traces, strict=True,
            )
        ],
        "cursor": cursor, "complete": execution.complete,
        "counts": counts,
    }
    return {**payload, "digest": stable_digest(payload)}


def causal_seam_evidence(
    direct: object, service_atlas: object,
) -> tuple[dict[str, object], ...]:
    """Account for all six seams, expanding only causally reached ones."""

    operational = set(getattr(service_atlas,
                              "operational_positive_residual_ids"))
    bindings = {
        (row.context.residual_id, row.context.atomic_variant_id,
         row.context.seam): row.context
        for row in tuple(getattr(service_atlas, "bindings"))
    }
    outcomes: dict[str, list[object]] = defaultdict(list)
    for outcome in tuple(getattr(direct, "outcomes")):
        if outcome.success:
            continue
        residual_id = outcome.to_residual().residual_id
        if residual_id in operational:
            outcomes[residual_id].append(outcome)
    rows = []
    for residual_id in sorted(operational):
        route_rows = tuple(sorted(outcomes[residual_id],
                                  key=lambda row: row.outcome_id))
        _require(route_rows, "positive operational residual lost its route")
        if route_rows[0].attempt.mode == "atomic":
            variants = tuple(sorted({row.atomic_variant_id
                                     for row in route_rows}))
        else:
            variants = (None,)
        source = route_rows[0]
        mode = source.attempt.mode
        sequence = (("R1_consumer", "X_chart")
                    if mode == "R_then_X" else
                    ("X_chart", "R1_consumer"))
        for variant in variants:
            variant_outcomes = tuple(
                row for row in route_rows
                if row.atomic_variant_id == variant
            )
            _require(len(variant_outcomes) == 1,
                     "causal seam ledger merged atomic variants")
            outcome = variant_outcomes[0]
            for seam in SERVICE_SEAMS:
                context = bindings.get((residual_id, variant, seam))
                if mode == "atomic" and seam in {
                    "before_first_pair_step", "between_pair_steps",
                }:
                    reachability = "mode_illegal"
                    blocked = None
                    reason = (
                        "atomic_has_no_ordered_pair_step"
                        if seam == "before_first_pair_step"
                        else "atomic_has_no_between_pair_step"
                    )
                elif mode != "atomic" and seam == "before_atomic":
                    reachability = "mode_illegal"
                    blocked = None
                    reason = "ordered_has_no_atomic_step"
                elif context is not None:
                    reachability = "reachable"
                    blocked = None
                    reason = None
                else:
                    # The producer has already replayed the mandatory prefix.
                    # Any later absent seam is exactly downstream of the
                    # retained first failure, never a nominal legal seam.
                    if seam in {"before_formal_entrance", "before_A_expansion"}:
                        raise Plan24EvidenceError(
                            "mandatory service prefix seam is unreachable"
                        )
                    if mode != "atomic" and seam == "before_first_pair_step":
                        raise Plan24EvidenceError(
                            "ordered pair entrance seam is unreachable"
                        )
                    if mode == "atomic" and seam == "before_atomic":
                        raise Plan24EvidenceError(
                            "atomic pair entrance seam is unreachable"
                        )
                    # Between-steps is reached unless the first ordered step
                    # is precisely the direct failing stage.
                    if (mode != "atomic" and seam == "between_pair_steps"
                            and outcome.failing_stage != sequence[0]):
                        raise Plan24EvidenceError(
                            "reachable between-pair seam is absent"
                        )
                    reachability = "unreachable"
                    blocked = outcome.failing_stage
                    reason = outcome.failure_reason
                rows.append({
                    "residual_id": residual_id,
                    "pair_id": outcome.attempt.pair_id,
                    "arm_id": outcome.attempt.arm_id,
                    "mode": mode, "atomic_variant_id": variant,
                    "seam": seam,
                    "context_id": None if context is None else context.context_id,
                    "reachability": reachability,
                    "blocked_after_stage": blocked,
                    "failure_reason": reason,
                    "context_snapshot": (
                        None if context is None else {
                            "normal_form_id": context.normal_form_id,
                            "before_state_id": context.before_state_id,
                            "live_occurrences": [{
                                "occurrence_id": row.occurrence_id,
                                "witness": row.witness.to_data(),
                                "owners": list(row.owners),
                                "protected": row.protected,
                            } for row in context.live_occurrences],
                            "formal_hole_witness": (
                                context.formal_hole_witness.to_data()
                            ),
                            "later_output_class_ids": list(
                                context.later_output_class_ids
                            ),
                            "circular_service_ids": list(
                                context.circular_service_ids
                            ),
                            "future_inverse_effect_ids": list(
                                context.future_inverse_effect_ids
                            ),
                            "forbidden_columns": list(
                                context.forbidden_columns
                            ),
                            "inherited_service_count": (
                                context.inherited_service_count
                            ),
                            "peak_weight": context.peak_weight,
                            "source_future_id": context.source_future_id,
                            "boundary_entries": [
                                list(cell) for cell in context.boundary_entries
                            ],
                            "goal_pairs": [
                                list(pair) for pair in context.goal_pairs
                            ],
                            "remaining_resource_ids": list(
                                context.remaining_resource_ids
                            ),
                            "used_resource_ids": list(
                                context.used_resource_ids
                            ),
                        }
                    ),
                })
    return tuple(sorted(rows, key=lambda row: (
        str(row["residual_id"]), str(row["mode"]),
        "" if row["atomic_variant_id"] is None
        else str(row["atomic_variant_id"]),
        SERVICE_SEAMS.index(str(row["seam"])),
        "" if row["context_id"] is None else str(row["context_id"]),
    )))


def independent_evidence(
    *, interface: object, composition: object, direct: object,
    diagnostics: object,
    ingress_foundation: object,
    provider_rows: Mapping[str, Mapping[str, object]],
    interface_maps: Sequence[object], scientific_frontier: object | None,
    service_atlas: object | None, schedule: object | None,
    execution: object | None, decision_code: str,
) -> dict[str, object]:
    """Build the complete neutral JSON contract consumed by Environment A."""

    direct_section = direct_evidence(interface, composition, direct)
    diagnostic_section = diagnostic_evidence(diagnostics, composition)
    inverse_section = inverse_control_evidence(composition)
    residual_rows, _witnesses, map_rows = residual_evidence_rows(
        direct, direct_section, provider_rows=provider_rows,
        interface_maps=interface_maps,
        scientific_frontier=scientific_frontier,
    )
    operational_ids = set(getattr(direct, "operational_residual_ids"))
    frontier_ids = (() if scientific_frontier is None else tuple(
        getattr(scientific_frontier, "residual_ids")
    ))
    strict_improvements = tuple(sorted(
        str(row["residual_id"]) for row in residual_rows
        if all(
            count <= Counter(row["baseline_missing_witness_ids"])[key]
            for key, count in Counter(row["missing_witness_ids"]).items()
        )
        and set(row["context_obstruction_charges"])
        <= set(row["baseline_context_obstruction_charges"])
        and (
            Counter(row["missing_witness_ids"])
            != Counter(row["baseline_missing_witness_ids"])
            or set(row["context_obstruction_charges"])
            != set(row["baseline_context_obstruction_charges"])
        )
        and (
            row["mode"] != "R_then_X"
            or any(
                next(direct_row for direct_row
                     in direct_section["outcomes"]
                     if direct_row["outcome_id"] == outcome_id)[
                         "cooutput_count"
                     ] > 0
                for outcome_id in row["outcome_ids"]
            )
        )
    ))
    deferred = any(
        row["residual_id"] in operational_ids
        and row["missing_witness_ids"]
        and row["provider_readiness"] in {
            "pending_cursor", "not_queried_direct_success",
            "not_queried_dominated", "source_ready",
        }
        for row in residual_rows
    )
    _require(not deferred or not map_rows and not frontier_ids,
             "scientific frontier was asserted from deferred measurements")
    residual_counts = {
        "residual_count": len(residual_rows),
        "operational_minimal_count": len(operational_ids),
        "scientific_frontier_count": len(frontier_ids),
        "positive_frontier_count": sum(
            bool(next(row for row in residual_rows
                      if row["residual_id"] == residual_id)[
                          "missing_witness_ids"
                      ]) for residual_id in frontier_ids
        ),
        "zero_witness_frontier_count": sum(
            not next(row for row in residual_rows
                     if row["residual_id"] == residual_id)[
                         "missing_witness_ids"
                     ] for residual_id in frontier_ids
        ),
        "strict_improvement_count": len(strict_improvements),
        "scientific_frontier_deferred": deferred,
    }
    residual_payload = {
        "schema": "plan24_independent_residual_evidence_v1",
        "rows": residual_rows,
        "interface_maps": map_rows,
        "scientific_frontier_ids": list(sorted(frontier_ids)),
        "strict_improvement_ids": list(strict_improvements),
        "counts": residual_counts,
    }
    residual_section = {
        **residual_payload, "digest": stable_digest(residual_payload),
    }
    schedule_section = None
    if service_atlas is not None:
        _require(schedule is not None and execution is not None,
                 "service evidence lost its schedule or execution")
        schedule_section = schedule_core_evidence(
            service_atlas=service_atlas, schedule=schedule,
            execution=execution,
            causal_seams=causal_seam_evidence(direct, service_atlas),
        )
    decision = {
        "code": decision_code,
        "digest": stable_digest({
            "schema": "plan24_independent_decision_evidence_v1",
            "code": decision_code,
            "direct_digest": direct_section["digest"],
            "residual_digest": residual_section["digest"],
            "schedule_digest": (
                None if schedule_section is None
                else schedule_section["digest"]
            ),
        }),
    }
    evidence = {
        "schema": "plan24_independent_evidence_v1",
        "raw_handoff": producer_handoff_summary(interface),
        "inherited_contract_rows": inherited_contract_evidence(interface),
        "raw_direct_algebra": producer_direct_algebra_summary(
            interface, composition
        ),
        "raw_service_quotient": producer_service_summary(
            ingress_foundation
        ),
        "inverse_controls": inverse_section,
        "diagnostics": diagnostic_section,
        "direct": direct_section, "residual": residual_section,
        "schedule": schedule_section, "decision": decision,
    }
    evidence["evidence_sha256"] = stable_digest({
        "schema": "plan24_independent_evidence_v1",
        "raw_handoff": evidence["raw_handoff"],
        "inherited_contract_digest": evidence[
            "inherited_contract_rows"
        ]["digest"],
        "raw_direct_algebra": evidence["raw_direct_algebra"],
        "raw_service_quotient": evidence["raw_service_quotient"],
        "inverse_control_digest": inverse_section["digest"],
        "diagnostic_digest": diagnostic_section["digest"],
        "direct_digest": direct_section["digest"],
        "residual_digest": residual_section["digest"],
        "schedule_digest": (
            None if schedule_section is None else schedule_section["digest"]
        ),
        "decision": decision,
    })
    return evidence


__all__ = [
    "Plan24EvidenceError", "causal_seam_evidence", "diagnostic_evidence",
    "direct_evidence",
    "independent_evidence", "inverse_control_evidence",
    "inherited_contract_evidence", "producer_direct_algebra_summary",
    "producer_handoff_summary", "producer_service_summary", "result_runs",
    "residual_evidence_rows", "schedule_core_evidence",
]
