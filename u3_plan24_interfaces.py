#!/usr/bin/env python3
"""Live operand reconstruction for Plan 24's conditional ``R1/X`` diamond.

This module owns the finite, algebraic front of the campaign.  It rebuilds
the seven post-expansion presentations without ever materialising their
missing arm witness, adapts the four live ``R1`` rows and four singleton-X
charts to literal full-witness operands, and constructs the complete 3-by-4
dependency table.  Applicability to an arm is deliberately left to the lift
module; the rows here are exact interfaces, not claims that an operation can
already run in a coordinate state.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Iterable, Mapping, Sequence

from plan14_records import add_sparse
from plan17_records import TermWitness, term_sum
from plan22_records import full_witness_class_id
from plan24_fixture_data import (
    EXPECTED_ADMISSIBLE_PREFIX_COUNT,
    EXPECTED_ARM_COUNT,
    EXPECTED_BLOCKED_PREFIX_COUNT,
    EXPECTED_CHART_COUNT,
    EXPECTED_CLEAN_ARM_COUNT,
    EXPECTED_COOUTPUT_ARM_COUNT,
    EXPECTED_NONINVERSE_CONSUMER_COUNT,
    EXPECTED_NONINVERSE_FAILURE_COUNT,
    EXPECTED_PAIR_COUNT,
    EXPECTED_PLAN22_CONTEXT_FOUNDATION_ID,
    EXPECTED_PLAN22_INTERFACE_ATLAS_ID,
    EXPECTED_PLAN23_CUT_ATLAS_ID,
    EXPECTED_PLAN23_CONTRACT_ATLAS_ID,
    EXPECTED_PLAN23_CONTINUATION_COUNT,
    EXPECTED_INVERSE_FAILURE_COUNT,
    EXPECTED_SURVIVING_COOUTPUT_OCCURRENCE_COUNT,
    INVERSE_R1_CONSUMER_OPERATION_ID,
    NONINVERSE_R1_CONSUMER_OPERATION_IDS,
    PROTECTED_ANCHOR_COLUMNS,
    PROTECTED_M_COLUMN,
    SOURCE_FUTURE_ID,
)
from plan24_records import (
    ChartLeafResource,
    ChartResourceContext,
    FormalObligation,
    GaugeAdapter,
    PairCell,
    PrefixAdmissibility,
    RelativeOccurrence,
    RelativePostExpansionState,
    SuffixOperandRow,
    valid_id,
    witness_class_counter,
)
from u3_branch import stable_digest
from u3_plan22_context import ContextFoundation, literal_context_operation


class Plan24InterfaceError(ValueError):
    """The live handoff no longer realizes Plan 24's finite interface."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan24InterfaceError(message)


def _canonical_witnesses(
    values: Iterable[TermWitness],
) -> tuple[TermWitness, ...]:
    return tuple(sorted(values, key=lambda row: (
        row.term_key, full_witness_class_id(row), row.term_sha256,
    )))


def _counter(values: Sequence[TermWitness]) -> Counter[str]:
    return Counter(full_witness_class_id(row) for row in values)


def _counter_tuple(values: Counter[str]) -> tuple[tuple[str, int], ...]:
    return tuple(sorted((key, count) for key, count in values.items() if count))


def _factor_signs(
    source: TermWitness, target: TermWitness,
) -> tuple[int, int, int]:
    """Return the directed harmless gauge ``source -> target``."""

    signs = []
    for left, right in zip(source.factors, target.factors, strict=True):
        sign = next((
            1 if a == b else -1
            for a, b in zip(left, right, strict=True) if a or b
        ), 1)
        _require(tuple(sign * value for value in left) == right,
                 "prefix factors are not related by harmless sign gauge")
        signs.append(sign)
    result = tuple(signs)
    _require(len(result) == 3 and result[0] * result[1] * result[2] == 1,
             "prefix gauge changes the rank-one tensor")
    return result  # type: ignore[return-value]


def _prefix_adapter(
    actual: TermWitness, required: TermWitness,
) -> GaugeAdapter | None:
    if actual == required:
        return None
    _require(
        full_witness_class_id(actual) == full_witness_class_id(required),
        "prefix matched different full-witness classes",
    )
    return GaugeAdapter.create(
        source_witness=actual,
        target_witness=required,
        factor_signs=_factor_signs(actual, required),
    )


def _operation_id(value: object) -> str:
    for name in ("operation_id", "normal_form_id", "directed_id"):
        identifier = getattr(value, name, None)
        if type(identifier) is str and len(identifier) == 64:
            return identifier
    raise Plan24InterfaceError("literal operand has no stable operation ID")


def _provenance_ids(value: object, operation_id: str) -> tuple[str, ...]:
    raw = tuple(getattr(value, "provenance_ids", ()))
    raw += tuple(getattr(value, "derivation_ids", ()))
    raw += tuple(getattr(value, "zero_step_ids", ()))
    raw += tuple(getattr(value, "source_adaptation_ids", ()))
    # The operation itself is valid literal provenance and prevents a chart
    # normal form with no registry ancestry from becoming provenance-free.
    # Older source atlases also expose descriptive labels in their provenance
    # arrays.  Plan 24's occurrence ledger is deliberately stable-ID-only, so
    # retain the replayable digests and let the literal operation ID provide a
    # nonempty root when an upstream row has labels only.
    return tuple(sorted({
        identifier for identifier in raw + (operation_id,)
        if valid_id(identifier)
    }))


def _subtract_once(
    available: Sequence[TermWitness], required: Sequence[TermWitness],
) -> tuple[TermWitness, ...]:
    """Subtract a full-witness-class multiset, preserving literal survivors."""

    pending = list(available)
    for wanted in required:
        wanted_class = full_witness_class_id(wanted)
        index = next((
            position for position, actual in enumerate(pending)
            if actual.term_sha256 == wanted.term_sha256
        ), None)
        if index is None:
            index = next((
                position for position, actual in enumerate(pending)
                if full_witness_class_id(actual) == wanted_class
            ), None)
        _require(index is not None, "conditional prefix lacks a required occurrence")
        pending.pop(index)
    return _canonical_witnesses(pending)


def _missing(
    required: Sequence[TermWitness], available: Sequence[TermWitness],
) -> tuple[TermWitness, ...]:
    counts = _counter(available)
    output = []
    for witness in required:
        key = full_witness_class_id(witness)
        if counts[key]:
            counts[key] -= 1
        else:
            output.append(witness)
    return _canonical_witnesses(output)


def _apply_abstract(
    available: Sequence[TermWitness], operand: SuffixOperandRow,
) -> tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    missing = _missing(operand.required_terms, available)
    if missing:
        return _canonical_witnesses(available), missing
    remaining = _subtract_once(available, operand.required_terms)
    return _canonical_witnesses(remaining + operand.produced_terms), ()


def _route_missing(
    first: SuffixOperandRow, second: SuffixOperandRow,
    initial: Sequence[TermWitness],
) -> tuple[TermWitness, ...]:
    after_first, missing = _apply_abstract(initial, first)
    if missing:
        return missing
    _after_second, missing = _apply_abstract(after_first, second)
    return missing


def _source_view(foundation: ContextFoundation) -> object:
    return foundation.source_state.view


def _occurrences(
    rows: Sequence[tuple[
        TermWitness, tuple[str, ...], str, str | None, tuple[str, ...]
    ]],
) -> tuple[RelativeOccurrence, ...]:
    """Assign stable multiplicity ordinals after all live rows are known."""

    ordered = tuple(sorted(rows, key=lambda row: (
        row[0].term_key, full_witness_class_id(row[0]), row[0].term_sha256,
        row[2], "" if row[3] is None else row[3], row[1], row[4],
    )))
    ordinals: defaultdict[str, int] = defaultdict(int)
    output = []
    for witness, owners, origin, operation_id, provenance_ids in ordered:
        witness_class = full_witness_class_id(witness)
        ordinal = ordinals[witness_class]
        ordinals[witness_class] += 1
        output.append(RelativeOccurrence.create(
            instance_ordinal=ordinal,
            witness=witness,
            owners=tuple(sorted(set(owners))),
            origin=origin,
            operation_id=operation_id,
            provenance_ids=tuple(sorted(set(provenance_ids))),
        ))
    return tuple(sorted(output, key=lambda row: (
        row.witness.term_key, full_witness_class_id(row.witness),
        row.instance_ordinal, row.occurrence_id,
    )))


def _protected_literal_map(
    rows: Sequence[object], *, tuple_rows: bool = False,
) -> dict[int, tuple[TermWitness, tuple[str, ...]]]:
    protected = set(PROTECTED_ANCHOR_COLUMNS) | {PROTECTED_M_COLUMN}
    output: dict[int, tuple[TermWitness, tuple[str, ...]]] = {}
    for row in rows:
        witness = row[0] if tuple_rows else getattr(row, "witness")
        owners = row[1] if tuple_rows else getattr(row, "owners")
        if witness.column in protected:
            _require(witness.column not in output,
                     "protected column has multiple live occurrences")
            output[witness.column] = (witness, tuple(owners))
    return output


def _protected_bindings(
    values: Mapping[int, tuple[TermWitness, tuple[str, ...]]],
) -> tuple[tuple[TermWitness, tuple[str, ...]], ...]:
    return tuple(values[column] for column in sorted(values))


def _post_expansion_state(
    cut: object, foundation: ContextFoundation,
) -> tuple[RelativePostExpansionState, PrefixAdmissibility]:
    """Replay one entrance and the direct expansion with a non-live hole."""

    cut_id = str(getattr(cut, "cut_id"))
    entrance_id = str(getattr(cut, "operation_id"))
    missing = getattr(cut, "missing_witness")
    formal_owner = f"formal-hole:{cut_id}"
    cut_provenance = tuple(sorted(row for row in {
        cut_id, entrance_id, *tuple(getattr(cut, "provenance_ids")),
    } if valid_id(row)))
    source_bindings = tuple(getattr(cut, "source_present"))
    source_rows = tuple(foundation.source_state.view.terms)
    pending_source = list(source_rows)
    retained: list[tuple[
        TermWitness, tuple[str, ...], str, str | None, tuple[str, ...]
    ]] = []
    consumed_owners: set[str] = {formal_owner}
    prefix_adapters: list[GaugeAdapter] = []
    for binding in source_bindings:
        wanted = binding.witness
        index = next((i for i, row in enumerate(pending_source)
                      if row.witness == wanted), None)
        if index is None:
            wanted_class = full_witness_class_id(wanted)
            index = next((
                i for i, row in enumerate(pending_source)
                if full_witness_class_id(row.witness) == wanted_class
            ), None)
        _require(index is not None, "conditional entrance lacks a required occurrence")
        actual = pending_source.pop(index)
        consumed_owners.update(tuple(actual.owners))
        adapter = _prefix_adapter(actual.witness, wanted)
        if adapter is not None:
            prefix_adapters.append(adapter)
    for row in pending_source:
        retained.append((
            row.witness, tuple(row.owners), "named_source", None, (),
        ))
    prefix_adapter_ids = tuple(sorted(
        adapter.adapter_id for adapter in prefix_adapters
    ))
    obligation = FormalObligation.create(
        witness=missing,
        formal_owner_id=formal_owner,
        cut_id=cut_id,
        entrance_operation_id=entrance_id,
        provenance_ids=tuple(sorted(set(cut_provenance + prefix_adapter_ids))),
    )

    a_class = full_witness_class_id(getattr(cut, "a_plus_witness"))
    entrance_outputs = tuple(getattr(cut, "produced_terms"))
    a_outputs = tuple(row for row in entrance_outputs
                      if full_witness_class_id(row) == a_class)
    _require(len(a_outputs) == 1, "entrance lost its unique alternate A output")
    for witness in entrance_outputs:
        retained.append((
            witness, tuple(sorted(consumed_owners)),
            "formal_arm" if witness is a_outputs[0] else "arm_cooutput",
            entrance_id, tuple(sorted(set(cut_provenance + prefix_adapter_ids))),
        ))
    source_protected = _protected_literal_map(source_rows)
    entrance_protected = _protected_literal_map(retained, tuple_rows=True)
    changed_protected_columns = tuple(sorted(
        column
        for column in set(source_protected) | set(entrance_protected)
        if source_protected.get(column) != entrance_protected.get(column)
    ))
    _require(
        all(
            source_protected.get(column) == entrance_protected.get(column)
            for column in PROTECTED_ANCHOR_COLUMNS
        ),
        "formal entrance changes a sealed anchor",
    )
    protected_status = "admissible"
    protected_reason = "ready"
    if changed_protected_columns:
        _require(
            changed_protected_columns == (PROTECTED_M_COLUMN,)
            and PROTECTED_M_COLUMN in source_protected
            and PROTECTED_M_COLUMN not in entrance_protected,
            "formal entrance has an unclassified protected-context delta",
        )
        protected_status = "context_blocked"
        protected_reason = "protected_m_consumed_by_entrance"

    direct_raw = foundation.operation_by_id[
        foundation.direct_a_expansion_operation_id
    ]
    direct = literal_context_operation(direct_raw)
    direct_id = direct.operation_id
    _require(
        len(direct.required_terms) == 1
        and full_witness_class_id(direct.required_terms[0]) == a_class,
        "direct expansion no longer consumes the alternate A class",
    )
    direct_required = direct.required_terms[0]
    a_index = next((index for index, row in enumerate(retained)
                    if row[0] == direct_required), None)
    if a_index is None:
        a_index = next((
            index for index, row in enumerate(retained)
            if full_witness_class_id(row[0]) == a_class
        ), None)
    _require(a_index is not None, "conditional entrance did not expose A")
    a_row = retained.pop(a_index)
    direct_adapter = _prefix_adapter(a_row[0], direct_required)
    if direct_adapter is not None:
        prefix_adapters.append(direct_adapter)
    direct_provenance = tuple(sorted(set(
        _provenance_ids(direct_raw, direct_id)
        + tuple(adapter.adapter_id for adapter in prefix_adapters)
    )))
    for witness in direct.produced_terms:
        retained.append((
            witness, a_row[1], "A_expansion", direct_id, direct_provenance,
        ))

    occurrences = _occurrences(retained)
    _require(
        entrance_protected == _protected_literal_map(occurrences),
        "direct expansion changes a sealed anchor or protected m transaction",
    )
    source_witnesses = tuple(row.witness for row in source_rows)
    source_entries = term_sum(source_witnesses)
    conditional_entries = term_sum(tuple(row.witness for row in occurrences))
    _require(
        conditional_entries == add_sparse(source_entries, missing.entries),
        "conditional post-expansion tensor does not equal source plus hole",
    )
    state = RelativePostExpansionState.create(
        arm_id=cut_id,
        source_future_id=str(getattr(_source_view(foundation),
                                     "source_future_id")),
        live_occurrences=occurrences,
        formal_obligation=obligation,
        source_tensor_entries=source_entries,
        conditional_tensor_entries=conditional_entries,
        boundary_entries=tuple(getattr(_source_view(foundation),
                                       "boundary_entries")),
        goal_pairs=tuple(getattr(_source_view(foundation), "goal_pairs")),
        remaining_resource_ids=(),
        used_resource_ids=(),
        path_ids=(entrance_id, direct_id),
        step_kinds=("relative", "macro"),
        step_roles=("formal_A_entrance", "direct_A_expansion"),
        peak_weight=max(
            len(source_rows),
            len(source_rows) - len(source_bindings) + len(entrance_outputs),
            len(source_rows) - len(source_bindings)
            + len(entrance_outputs) - 1 + len(direct.produced_terms),
        ),
    )
    admissibility = PrefixAdmissibility.create(
        arm_id=cut_id,
        prefix_state_id=state.state_id,
        entrance_operation_id=entrance_id,
        source_protected_bindings=_protected_bindings(source_protected),
        post_protected_bindings=_protected_bindings(entrance_protected),
        changed_protected_columns=changed_protected_columns,
        status=protected_status,
        reason=protected_reason,
    )
    return state, admissibility


def _chart_resource_context(chart: object) -> ChartResourceContext:
    leaves = tuple(sorted((
        ChartLeafResource.create(
            presentation_id=str(getattr(leaf, "presentation_id")),
            orientation=int(getattr(leaf, "orientation")),
            goal_pair=tuple(getattr(leaf, "goal_pair")),
            active_columns=tuple(getattr(leaf, "active_columns")),
            resource_ids=tuple(getattr(leaf, "resource_ids")),
            source_context_id=str(getattr(leaf, "context_id")),
            effect="consume_once",
        )
        for leaf in tuple(getattr(chart, "leaf_resources"))
    ), key=lambda row: (row.presentation_id, row.orientation, row.leaf_id)))
    resources = tuple(sorted(set(
        resource for leaf in leaves for resource in leaf.resource_ids
    )))
    _require(
        sum(len(leaf.resource_ids) for leaf in leaves) == len(resources),
        "chart repeats a one-use leaf resource",
    )
    return ChartResourceContext.create(
        chart_item_id=str(getattr(chart, "item_id")),
        leaves=leaves,
        remaining_resource_ids=resources,
        used_resource_ids=(),
        transaction_status="available",
    )


def _operand_rows(
    foundation: ContextFoundation,
) -> tuple[
    tuple[SuffixOperandRow, ...], SuffixOperandRow,
    tuple[SuffixOperandRow, ...],
]:
    interface = foundation.interface_atlas
    x_class = full_witness_class_id(interface.witness_for("X_plus"))
    r1_class = full_witness_class_id(interface.witness_for("R1_minus"))
    a_class = full_witness_class_id(interface.witness_for("A_plus"))

    consumers = []
    inverse_rows = []
    for source in tuple(interface.r1_consumers):
        literal = literal_context_operation(source.registry_object)
        structural_inverse = (
            _counter(literal.required_terms) == Counter((x_class, r1_class))
            and _counter(literal.produced_terms) == Counter((a_class,))
        )
        row = SuffixOperandRow.create(
            operation_id=literal.operation_id,
            operand_kind="R1_inverse" if structural_inverse else "R1_consumer",
            required_terms=_canonical_witnesses(literal.required_terms),
            produced_terms=_canonical_witnesses(literal.produced_terms),
            distinguished_required_class_id=r1_class,
            orientation=1,
            chart_resources=None,
            provenance_ids=_provenance_ids(source, literal.operation_id),
        )
        (inverse_rows if structural_inverse else consumers).append(row)
    consumer_rows = tuple(sorted(consumers, key=lambda row: row.operation_id))
    _require(
        len(consumer_rows) == EXPECTED_NONINVERSE_CONSUMER_COUNT
        and tuple(row.operation_id for row in consumer_rows)
        == NONINVERSE_R1_CONSUMER_OPERATION_IDS
        and len(inverse_rows) == 1
        and inverse_rows[0].operation_id == INVERSE_R1_CONSUMER_OPERATION_ID,
        "structural R1 inverse/noninverse partition changed",
    )

    repair = literal_context_operation(
        foundation.operation_by_id[foundation.repair_operation_id]
    )
    repair_required = Counter(row.term_sha256 for row in repair.required_terms)
    charts = []
    for source in tuple(foundation.one_hole_x_items):
        literal = literal_context_operation(getattr(source, "normal_form"))
        produced_literals = Counter(
            row.term_sha256 for row in literal.produced_terms
        )
        _require(
            _counter(literal.required_terms) == Counter((x_class,))
            and all(produced_literals[key] >= count
                    for key, count in repair_required.items()),
            "singleton-X chart lost X or an exact named repair endpoint",
        )
        charts.append(SuffixOperandRow.create(
            operation_id=str(getattr(source, "item_id")),
            operand_kind="X_chart",
            required_terms=_canonical_witnesses(literal.required_terms),
            produced_terms=_canonical_witnesses(literal.produced_terms),
            distinguished_required_class_id=x_class,
            orientation=1,
            chart_resources=_chart_resource_context(source),
            provenance_ids=_provenance_ids(source, str(getattr(source, "item_id"))),
        ))
    chart_rows = tuple(sorted(charts, key=lambda row: row.operation_id))
    _require(len(chart_rows) == EXPECTED_CHART_COUNT,
             "singleton-X chart domain changed")
    return consumer_rows, inverse_rows[0], chart_rows


def _pair_cell(
    consumer: SuffixOperandRow, chart: SuffixOperandRow,
    initial: Sequence[TermWitness], repair_required_witness_ids: frozenset[str],
) -> PairCell:
    consumer_required = _counter(consumer.required_terms)
    consumer_produced = _counter(consumer.produced_terms)
    chart_required = _counter(chart.required_terms)
    chart_produced = _counter(chart.produced_terms)
    shared = consumer_required & chart_required
    chart_feed = chart_produced & consumer_required
    consumer_feed = consumer_produced & chart_required
    initial_counts = _counter(initial)
    shared_unique = tuple(sorted(
        key for key, count in (consumer_required + chart_required).items()
        if key in shared and count > initial_counts[key]
    ))
    r_first_missing = _missing(consumer.required_terms, initial)
    x_first_missing = _missing(chart.required_terms, initial)
    r_missing = _route_missing(consumer, chart, initial)
    x_missing = _route_missing(chart, consumer, initial)
    if shared_unique:
        forced = "conflict"
    elif not r_first_missing and x_first_missing:
        forced = "R_then_X"
    elif not x_first_missing and r_first_missing:
        forced = "X_then_R"
    else:
        forced = "none"

    column_counts = Counter(
        row.column for row in consumer.produced_terms + chart.produced_terms
    )
    collisions = tuple(sorted(column for column, count in column_counts.items()
                              if count > 1))
    repair_facing = tuple(sorted(set(
        row.term_sha256
        for row in consumer.produced_terms + chart.produced_terms
        if row.term_sha256 in repair_required_witness_ids
    )))
    return PairCell.create(
        consumer_row_id=consumer.row_id,
        chart_row_id=chart.row_id,
        shared_prerequisite_counts=_counter_tuple(shared),
        chart_feeds_consumer_counts=_counter_tuple(chart_feed),
        consumer_feeds_chart_counts=_counter_tuple(consumer_feed),
        forced_order=forced,
        shared_unique_input_class_ids=shared_unique,
        collision_columns=collisions,
        repair_facing_witness_ids=repair_facing,
        resource_interaction="chart_only",
        baseline_r_then_x_missing=r_missing,
        baseline_x_then_r_missing=x_missing,
    )


@dataclass(frozen=True, slots=True)
class SuffixInterfaceAtlas:
    """Complete live-derived operand surface consumed by later Plan-24 phases."""

    source_future_id: str
    foundation_id: str
    cut_atlas_id: str
    contract_atlas_id: str
    expansion_operation_id: str
    prefixes: tuple[RelativePostExpansionState, ...]
    prefix_admissibilities: tuple[PrefixAdmissibility, ...]
    consumer_operands: tuple[SuffixOperandRow, ...]
    inverse_operand: SuffixOperandRow
    chart_operands: tuple[SuffixOperandRow, ...]
    pair_cells: tuple[PairCell, ...]
    surviving_cooutput_occurrence_count: int
    source_cut_atlas: object = field(compare=False, repr=False)
    source_contract_atlas: object = field(compare=False, repr=False)
    foundation: ContextFoundation = field(compare=False, repr=False)
    atlas_id: str = ""

    def __post_init__(self) -> None:
        payload = self._payload()
        admissibility_by_arm = {
            row.arm_id: row for row in self.prefix_admissibilities
        }
        _require(
            len(self.prefixes) == EXPECTED_ARM_COUNT
            and len({row.arm_id for row in self.prefixes}) == EXPECTED_ARM_COUNT
            and len(self.prefix_admissibilities) == EXPECTED_ARM_COUNT
            and len(admissibility_by_arm) == EXPECTED_ARM_COUNT
            and set(admissibility_by_arm)
            == {row.arm_id for row in self.prefixes}
            and all(
                admissibility_by_arm[row.arm_id].prefix_state_id
                == row.state_id for row in self.prefixes
            )
            and sum(
                row.status == "admissible"
                for row in self.prefix_admissibilities
            ) == EXPECTED_ADMISSIBLE_PREFIX_COUNT
            and sum(
                row.status == "context_blocked"
                for row in self.prefix_admissibilities
            ) == EXPECTED_BLOCKED_PREFIX_COUNT
            and tuple(
                (row.reason, row.changed_protected_columns)
                for row in self.prefix_admissibilities
                if row.status == "context_blocked"
            ) == (("protected_m_consumed_by_entrance",
                   (PROTECTED_M_COLUMN,)),)
            and sum(not any(
                occurrence.origin == "arm_cooutput"
                for occurrence in row.live_occurrences
            ) for row in self.prefixes) == EXPECTED_CLEAN_ARM_COUNT
            and sum(any(
                occurrence.origin == "arm_cooutput"
                for occurrence in row.live_occurrences
            ) for row in self.prefixes) == EXPECTED_COOUTPUT_ARM_COUNT
            and len(self.consumer_operands) == EXPECTED_NONINVERSE_CONSUMER_COUNT
            and self.inverse_operand.operand_kind == "R1_inverse"
            and len(self.chart_operands) == EXPECTED_CHART_COUNT
            and len(self.pair_cells) == EXPECTED_PAIR_COUNT
            and len({row.pair_id for row in self.pair_cells}) == EXPECTED_PAIR_COUNT
            and self.surviving_cooutput_occurrence_count
            == EXPECTED_SURVIVING_COOUTPUT_OCCURRENCE_COUNT
            and self.atlas_id == stable_digest(payload),
            "Plan-24 suffix interface atlas is incomplete",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_suffix_interface_atlas_v1",
            "source_future_id": self.source_future_id,
            "foundation_id": self.foundation_id,
            "cut_atlas_id": self.cut_atlas_id,
            "contract_atlas_id": self.contract_atlas_id,
            "expansion_operation_id": self.expansion_operation_id,
            "prefix_ids": [row.state_id for row in self.prefixes],
            "prefix_admissibility_ids": [
                row.admissibility_id for row in self.prefix_admissibilities
            ],
            "consumer_row_ids": [row.row_id for row in self.consumer_operands],
            "inverse_row_id": self.inverse_operand.row_id,
            "chart_row_ids": [row.row_id for row in self.chart_operands],
            "pair_ids": [row.pair_id for row in self.pair_cells],
            "surviving_cooutput_occurrence_count": (
                self.surviving_cooutput_occurrence_count
            ),
        }

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        data = {**self._payload(), "atlas_id": self.atlas_id}
        data.update({
            "arm_count": len(self.prefixes),
            "admissible_prefix_count": sum(
                row.status == "admissible"
                for row in self.prefix_admissibilities
            ),
            "blocked_prefix_count": sum(
                row.status == "context_blocked"
                for row in self.prefix_admissibilities
            ),
            "consumer_count": len(self.consumer_operands),
            "chart_count": len(self.chart_operands),
            "pair_count": len(self.pair_cells),
        })
        if include_rows:
            data.update({
                "prefixes": [row.to_data() for row in self.prefixes],
                "prefix_admissibilities": [
                    row.to_data() for row in self.prefix_admissibilities
                ],
                "consumers": [row.to_data() for row in self.consumer_operands],
                "inverse": self.inverse_operand.to_data(),
                "charts": [row.to_data() for row in self.chart_operands],
                "pairs": [row.to_data() for row in self.pair_cells],
            })
        return data


def _compile(
    foundation: ContextFoundation, cut_atlas: object,
    contract_atlas: object,
) -> SuffixInterfaceAtlas:
    from u3_anchor import fixed_anchor

    _require(
        foundation.foundation_id == EXPECTED_PLAN22_CONTEXT_FOUNDATION_ID
        and str(getattr(foundation.interface_atlas, "interface_atlas_id"))
        == EXPECTED_PLAN22_INTERFACE_ATLAS_ID
        and str(getattr(_source_view(foundation), "source_future_id"))
        == SOURCE_FUTURE_ID
        and str(getattr(cut_atlas, "atlas_id")) == EXPECTED_PLAN23_CUT_ATLAS_ID
        and str(getattr(contract_atlas, "atlas_id"))
        == EXPECTED_PLAN23_CONTRACT_ATLAS_ID,
        "Plan-23 handoff identity changed",
    )
    _require(
        tuple(sorted(fixed_anchor().indices)) == PROTECTED_ANCHOR_COLUMNS,
        "sealed anchor-column regression changed",
    )
    prefix_rows = tuple(sorted((
        _post_expansion_state(cut, foundation)
        for cut in tuple(getattr(cut_atlas, "cuts"))
    ), key=lambda row: row[0].arm_id))
    prefixes = tuple(row[0] for row in prefix_rows)
    prefix_admissibilities = tuple(row[1] for row in prefix_rows)
    consumers, inverse, charts = _operand_rows(foundation)
    expansion = literal_context_operation(foundation.operation_by_id[
        foundation.direct_a_expansion_operation_id
    ])
    clean_prefixes = tuple(prefix for prefix in prefixes if not any(
        row.origin == "arm_cooutput" for row in prefix.live_occurrences
    ))
    _require(len(clean_prefixes) == 1,
             "common dependency baseline has no unique clean arm")
    # Pair dependencies are measured in the complete retained coordinate
    # context.  Using only {X,R1} would overstate every companion residual
    # and would fail to reproduce Plan 23's three observed partial strata.
    initial = tuple(row.witness for row in clean_prefixes[0].live_occurrences)
    repair = literal_context_operation(
        foundation.operation_by_id[foundation.repair_operation_id]
    )
    repair_witness_ids = frozenset(
        row.term_sha256 for row in repair.required_terms
    )
    pairs = tuple(sorted((
        _pair_cell(consumer, chart, initial, repair_witness_ids)
        for consumer in consumers for chart in charts
    ), key=lambda row: row.pair_id))

    # Plan 23's 96 count is occurrence-level: each of the six literal
    # cooutputs appears in all 4x4 continuation contracts.  Recompute it from
    # live cuts and the contract Cartesian domain rather than copying a flag.
    inherited_contracts = tuple(getattr(contract_atlas, "contracts"))
    contract_count = len(inherited_contracts)
    _require(contract_count == EXPECTED_PLAN23_CONTINUATION_COUNT,
             "Plan-23 continuation product changed")
    inverse_contracts = tuple(
        row for row in inherited_contracts
        if getattr(row, "r1_consumer_operation_id")
        == INVERSE_R1_CONSUMER_OPERATION_ID
    )
    noninverse_contracts = tuple(
        row for row in inherited_contracts
        if getattr(row, "r1_consumer_operation_id")
        != INVERSE_R1_CONSUMER_OPERATION_ID
    )
    _require(
        len(inverse_contracts) == EXPECTED_INVERSE_FAILURE_COUNT
        and len(noninverse_contracts) == EXPECTED_NONINVERSE_FAILURE_COUNT
        and all(
            getattr(row, "failure_stage") == "X_chart"
            and getattr(row, "reason") == "required_exact_source_absent"
            for row in inverse_contracts
        )
        and all(
            getattr(row, "failure_stage") == "R1_consumer"
            and getattr(row, "reason") == "required_exact_source_partial"
            for row in noninverse_contracts
        ),
        "Plan-23 84/28 obstruction cross-tab changed",
    )
    _require(all(
        tuple(getattr(row, "entrance_surviving_cooutput_witness_ids"))
        == tuple(getattr(row, "entrance_cooutput_witness_ids"))
        for row in inherited_contracts
    ), "a Plan-23 visible cooutput disappeared before the suffix")
    surviving = sum(len(tuple(getattr(
        row, "entrance_surviving_cooutput_witness_ids",
    ))) for row in inherited_contracts)

    payload = {
        "schema": "plan24_suffix_interface_atlas_v1",
        "source_future_id": str(getattr(_source_view(foundation),
                                         "source_future_id")),
        "foundation_id": foundation.foundation_id,
        "cut_atlas_id": str(getattr(cut_atlas, "atlas_id")),
        "contract_atlas_id": str(getattr(contract_atlas, "atlas_id")),
        "expansion_operation_id": expansion.operation_id,
        "prefix_ids": [row.state_id for row in prefixes],
        "prefix_admissibility_ids": [
            row.admissibility_id for row in prefix_admissibilities
        ],
        "consumer_row_ids": [row.row_id for row in consumers],
        "inverse_row_id": inverse.row_id,
        "chart_row_ids": [row.row_id for row in charts],
        "pair_ids": [row.pair_id for row in pairs],
        "surviving_cooutput_occurrence_count": surviving,
    }
    return SuffixInterfaceAtlas(
        payload["source_future_id"], foundation.foundation_id,
        payload["cut_atlas_id"], payload["contract_atlas_id"],
        expansion.operation_id, prefixes, prefix_admissibilities,
        consumers, inverse, charts, pairs,
        surviving, cut_atlas, contract_atlas, foundation,
        stable_digest(payload),
    )


@lru_cache(maxsize=1)
def _compile_default() -> SuffixInterfaceAtlas:
    from u3_plan22_actions import compile_action_census
    from u3_plan22_context import compile_context_foundation
    from u3_plan22_interfaces import compile_interface_atlas
    from u3_plan23_contracts import compile_hole_contracts
    from u3_plan23_cuts import compile_cut_atlas

    interface = compile_interface_atlas()
    foundation = compile_context_foundation(interface, compile_action_census())
    cuts = compile_cut_atlas(interface, foundation.source_state)
    contracts = compile_hole_contracts(cuts, foundation)
    return _compile(foundation, cuts, contracts)


def compile_suffix_interface_atlas(
    foundation: ContextFoundation | None = None,
    cut_atlas: object | None = None,
    contract_atlas: object | None = None,
) -> SuffixInterfaceAtlas:
    """Compile the seven live prefixes and complete 12-cell operand atlas."""

    if foundation is None and cut_atlas is None and contract_atlas is None:
        return _compile_default()
    if foundation is None:
        from u3_plan22_actions import compile_action_census
        from u3_plan22_context import compile_context_foundation
        from u3_plan22_interfaces import compile_interface_atlas
        foundation = compile_context_foundation(
            getattr(cut_atlas, "interface_atlas", compile_interface_atlas()),
            compile_action_census(),
        )
    if cut_atlas is None:
        from u3_plan23_cuts import compile_cut_atlas
        cut_atlas = compile_cut_atlas(
            foundation.interface_atlas, foundation.source_state,
        )
    if contract_atlas is None:
        from u3_plan23_contracts import compile_hole_contracts
        contract_atlas = compile_hole_contracts(cut_atlas, foundation)
    return _compile(foundation, cut_atlas, contract_atlas)


def suffix_interface_report(*, include_rows: bool = False) -> dict[str, object]:
    return compile_suffix_interface_atlas().to_data(include_rows=include_rows)


__all__ = [
    "Plan24InterfaceError", "SuffixInterfaceAtlas",
    "compile_suffix_interface_atlas", "suffix_interface_report",
]
