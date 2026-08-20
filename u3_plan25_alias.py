#!/usr/bin/env python3
"""Plan-25 exceptional roots and signed-K4 paired normal forms."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Iterable, Mapping, Sequence

from plan17_records import TermWitness, term_sum
from plan22_records import full_witness_class_id
from plan25_fixture_data import (
    DIRECT_A_EXPANSION_OPERATION_ID, EXCEPTIONAL_ARM_ID,
    EXCEPTIONAL_ENTRANCE_OPERATION_ID,
    EXPECTED_CONTROL_ROW_COUNT, EXPECTED_EXCEPTIONAL_ROOT_COUNT,
    EXPECTED_K4_COMPARISON_COUNT, EXPECTED_NATIVE_ROOT_COUNT,
    NATIVE_M_CONSUMER_OPERATION_ID, PLAN25_MODES, PROTECTED_M_COLUMN,
    PROTECTED_M_OWNER, PROTECTED_M_WITNESS_ID,
    SIGNED_K4_RIGHT_FACE_OPERATION_ID,
)
from plan25_records import (
    ControlRow, OwnerNoGoProof, ProtectedSourceOccurrence, TransactionRoot,
)
from u3_branch import stable_digest


class Plan25AliasError(ValueError):
    """The live Plan-24 handoff no longer has the protected K4 locus."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan25AliasError(message)


def _witnesses(values: Iterable[TermWitness]) -> tuple[TermWitness, ...]:
    rows = tuple(sorted(values, key=lambda row: (
        row.term_key, full_witness_class_id(row), row.term_sha256,
    )))
    _require(all(type(row) is TermWitness for row in rows),
             "operation side lost a literal witness")
    return rows


def _external_sides(
    operations: Sequence[object],
) -> tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    required_by_id: dict[str, list[TermWitness]] = {}
    produced_by_id: dict[str, list[TermWitness]] = {}
    for operation in operations:
        for witness in tuple(getattr(operation, "required_terms")):
            required_by_id.setdefault(witness.term_sha256, []).append(witness)
        for witness in tuple(getattr(operation, "produced_terms")):
            produced_by_id.setdefault(witness.term_sha256, []).append(witness)
    required = []
    produced = []
    for identifier in sorted(set(required_by_id) | set(produced_by_id)):
        left = required_by_id.get(identifier, [])
        right = produced_by_id.get(identifier, [])
        cancel = min(len(left), len(right))
        required.extend(left[cancel:])
        produced.extend(right[cancel:])
    result = _witnesses(required), _witnesses(produced)
    _require(term_sum(result[0]) == term_sum(result[1]),
             "operation composition changed its 729-cell tensor")
    return result


def _operation(value: object) -> object:
    from u3_plan22_context import literal_context_operation

    return literal_context_operation(value)


@dataclass(frozen=True, slots=True)
class K4Comparison:
    root_id: str
    expanded_operation_ids: tuple[str, ...]
    collapsed_operation_id: str
    external_required_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    external_produced_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    exact_729_equal: bool
    paired_same_service_required: bool
    inherited_owner_coherent: bool
    prior_repair_collision_column: int
    prior_bypass_circular: bool
    classification: str
    comparison_id: str

    def __post_init__(self) -> None:
        payload = self._payload()
        _require(
            len(self.root_id) == 64
            and self.expanded_operation_ids
            == tuple(sorted(set(self.expanded_operation_ids)))
            and len(self.collapsed_operation_id) == 64
            and self.exact_729_equal is True
            and self.paired_same_service_required is True
            and self.inherited_owner_coherent is False
            and self.prior_repair_collision_column == 61_843
            and self.prior_bypass_circular is True
            and self.classification == "known_k4_whiskering_owner_incoherent"
            and self.comparison_id == stable_digest(payload),
            "K4 comparison lost its paired-presentation contract",
        )

    @classmethod
    def create(cls, **values: object):
        values["expanded_operation_ids"] = tuple(sorted(set(
            values["expanded_operation_ids"]
        )))
        row = object.__new__(cls)
        for name in cls.__dataclass_fields__:
            if name != "comparison_id":
                object.__setattr__(row, name, values[name])
        object.__setattr__(row, "comparison_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan25_k4_comparison_v1", "root_id": self.root_id,
            "expanded_operation_ids": list(self.expanded_operation_ids),
            "collapsed_operation_id": self.collapsed_operation_id,
            "external_required_terms": [row.to_data()
                                        for row in self.external_required_terms],
            "external_produced_terms": [row.to_data()
                                        for row in self.external_produced_terms],
            "exact_729_equal": self.exact_729_equal,
            "paired_same_service_required": self.paired_same_service_required,
            "inherited_owner_coherent": self.inherited_owner_coherent,
            "prior_repair_collision_column": self.prior_repair_collision_column,
            "prior_bypass_circular": self.prior_bypass_circular,
            "classification": self.classification,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "comparison_id": self.comparison_id}


@dataclass(frozen=True, slots=True)
class AliasAtlas:
    interface_atlas_id: str
    composition_atlas_id: str
    protected_source_occurrence: ProtectedSourceOccurrence
    exceptional_prefix_id: str
    exceptional_admissibility_id: str
    entrance_operation_id: str
    expansion_operation_id: str
    roots: tuple[TransactionRoot, ...]
    controls: tuple[ControlRow, ...]
    native_root_ids: tuple[str, ...]
    k4_comparisons: tuple[K4Comparison, ...]
    owner_no_go: OwnerNoGoProof
    source_interface: object = field(compare=False, repr=False)
    source_composition: object = field(compare=False, repr=False)
    operation_by_id: Mapping[str, object] = field(compare=False, repr=False)
    exceptional_cut: object = field(compare=False, repr=False)
    atlas_id: str = ""

    def __post_init__(self) -> None:
        _require(
            len(self.roots) == EXPECTED_EXCEPTIONAL_ROOT_COUNT
            and len({row.root_id for row in self.roots}) == len(self.roots)
            and len(self.native_root_ids) == EXPECTED_NATIVE_ROOT_COUNT
            and self.native_root_ids == tuple(sorted(self.native_root_ids))
            and set(self.native_root_ids)
            == {row.root_id for row in self.roots if row.native}
            and len(self.controls) == EXPECTED_CONTROL_ROW_COUNT
            and len(self.k4_comparisons) == EXPECTED_K4_COMPARISON_COUNT
            and {row.root_id for row in self.k4_comparisons}
            == set(self.native_root_ids)
            and self.owner_no_go.singleton_restoration_impossible
            and self.atlas_id == stable_digest(self._payload()),
            "alias atlas lost roots, controls, K4 pairs, or owner theorem",
        )

    def operation(self, operation_id: str) -> object:
        _require(operation_id in self.operation_by_id,
                 "alias atlas does not contain the requested operation")
        return self.operation_by_id[operation_id]

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan25_alias_atlas_v1",
            "interface_atlas_id": self.interface_atlas_id,
            "composition_atlas_id": self.composition_atlas_id,
            "protected_source_occurrence": self.protected_source_occurrence.to_data(),
            "exceptional_prefix_id": self.exceptional_prefix_id,
            "exceptional_admissibility_id": self.exceptional_admissibility_id,
            "entrance_operation_id": self.entrance_operation_id,
            "expansion_operation_id": self.expansion_operation_id,
            "root_ids": [row.root_id for row in self.roots],
            "control_ids": [row.control_id for row in self.controls],
            "native_root_ids": list(self.native_root_ids),
            "k4_comparison_ids": [row.comparison_id
                                  for row in self.k4_comparisons],
            "owner_no_go_id": self.owner_no_go.proof_id,
        }

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        result = {
            **self._payload(), "atlas_id": self.atlas_id,
            "root_count": len(self.roots),
            "exceptional_root_count": len(self.roots),
            "native_root_count": len(self.native_root_ids),
            "control_count": len(self.controls),
            "control_row_count": len(self.controls),
            "k4_comparison_count": len(self.k4_comparisons),
            "owner_no_go": self.owner_no_go.to_data(),
        }
        if include_rows:
            result.update({
                "roots": [row.to_data() for row in self.roots],
                "controls": [row.to_data() for row in self.controls],
                "k4_comparisons": [row.to_data()
                                    for row in self.k4_comparisons],
            })
        return result


def _compile(interface: object, composition: object) -> AliasAtlas:
    prefixes = tuple(getattr(interface, "prefixes"))
    admissibilities = tuple(getattr(interface, "prefix_admissibilities"))
    prefix = next((row for row in prefixes if row.arm_id == EXCEPTIONAL_ARM_ID), None)
    admissibility = next((row for row in admissibilities
                          if row.arm_id == EXCEPTIONAL_ARM_ID), None)
    _require(prefix is not None and admissibility is not None,
             "exceptional prefix is absent")
    _require(
        admissibility.status == "context_blocked"
        and admissibility.reason == "protected_m_consumed_by_entrance"
        and admissibility.changed_protected_columns == (PROTECTED_M_COLUMN,),
        "exceptional prefix no longer has the protected-m charge",
    )

    source_terms = tuple(interface.foundation.source_state.view.terms)
    protected_rows = tuple(
        row for row in source_terms
        if row.witness.column == PROTECTED_M_COLUMN
    )
    _require(len(protected_rows) == 1, "source has no unique protected m")
    protected = protected_rows[0]
    _require(
        protected.witness.term_sha256 == PROTECTED_M_WITNESS_ID
        and tuple(protected.owners) == (PROTECTED_M_OWNER,),
        "protected witness or owner changed",
    )
    protected_occurrence = ProtectedSourceOccurrence.create(
        witness=protected.witness, owners=protected.owners,
    )

    cuts = tuple(getattr(interface.source_cut_atlas, "cuts"))
    cut = next((row for row in cuts if row.cut_id == EXCEPTIONAL_ARM_ID), None)
    _require(cut is not None and cut.operation_id == admissibility.entrance_operation_id
             == EXCEPTIONAL_ENTRANCE_OPERATION_ID,
             "exceptional cut/entrance identity changed")
    entrance = _operation(cut)
    expansion = _operation(interface.foundation.operation_by_id[
        interface.foundation.direct_a_expansion_operation_id
    ])
    _require(expansion.operation_id == DIRECT_A_EXPANSION_OPERATION_ID,
             "direct A expansion changed")
    repair = _operation(interface.foundation.operation_by_id[
        interface.foundation.repair_operation_id
    ])
    consumers = {row.row_id: row for row in interface.consumer_operands}
    charts = {row.row_id: row for row in interface.chart_operands}
    operations: dict[str, object] = {
        entrance.operation_id: entrance, expansion.operation_id: expansion,
        repair.operation_id: repair,
    }
    operations.update((row.operation_id, row) for row in consumers.values())
    operations.update((row.operation_id, row) for row in charts.values())

    source_witnesses = tuple(row.witness for row in source_terms)
    source_interfaces = source_witnesses + tuple(cut.required_terms) + tuple(
        cut.produced_terms
    ) + tuple(expansion.required_terms) + tuple(expansion.produced_terms) + tuple(
        repair.required_terms
    ) + tuple(repair.produced_terms)
    roots = []
    pair_by_consumer_chart = {}
    for pair in interface.pair_cells:
        consumer = consumers[pair.consumer_row_id]
        chart = charts[pair.chart_row_id]
        pair_by_consumer_chart[(consumer.operation_id, chart.operation_id)] = pair
        witnesses = source_interfaces + consumer.required_terms + consumer.produced_terms \
            + chart.required_terms + chart.produced_terms
        for mode in PLAN25_MODES:
            roots.append(TransactionRoot.create(
                entrance_operation_id=entrance.operation_id,
                expansion_operation_id=expansion.operation_id,
                consumer_row_id=consumer.row_id,
                consumer_operation_id=consumer.operation_id,
                chart_row_id=chart.row_id,
                chart_operation_id=chart.operation_id,
                pair_id=pair.pair_id, mode=mode,
                native=consumer.operation_id == NATIVE_M_CONSUMER_OPERATION_ID,
                interface_witness_ids=tuple(row.term_sha256 for row in witnesses),
                interface_class_ids=tuple(full_witness_class_id(row)
                                          for row in witnesses),
                interface_columns=tuple(row.column for row in witnesses),
            ))
    root_rows = tuple(sorted(roots, key=lambda row: row.root_id))

    admissible_arms = tuple(sorted(
        (row for row in admissibilities if row.status == "admissible"),
        key=lambda row: row.arm_id,
    ))
    controls = tuple(sorted((
        ControlRow.create(
            arm_id=arm.arm_id,
            consumer_operation_id=root.consumer_operation_id,
            chart_operation_id=root.chart_operation_id, mode=root.mode,
            expected_failure=(
                "atomic_required_exact_source_absent"
                if root.mode == "atomic" else "required_exact_source_absent"
            ),
        )
        for arm in admissible_arms for root in root_rows
        if root.mode in PLAN25_MODES
    ), key=lambda row: row.control_id))
    # The root population repeats each pair over three modes.  Pairing it with
    # six arms gives the frozen 216 row-wise controls.
    _require(len(controls) == EXPECTED_CONTROL_ROW_COUNT,
             "row-wise Plan-24 control population changed")

    native_consumer = next(
        row for row in consumers.values()
        if row.operation_id == NATIVE_M_CONSUMER_OPERATION_ID
    )
    external_required, external_produced = _external_sides((
        entrance, expansion, native_consumer,
    ))
    k4_raw = interface.foundation.operation_by_id.get(
        SIGNED_K4_RIGHT_FACE_OPERATION_ID
    )
    _require(k4_raw is not None, "signed-K4 right face is absent")
    k4_operation = _operation(k4_raw)
    operations[k4_operation.operation_id] = k4_operation
    exact_equal = (
        tuple(row.term_sha256 for row in external_required)
        == tuple(row.term_sha256 for row in k4_operation.required_terms)
        and tuple(row.term_sha256 for row in external_produced)
        == tuple(row.term_sha256 for row in k4_operation.produced_terms)
    )
    if not exact_equal:
        exact_equal = (
            Counter(full_witness_class_id(row) for row in external_required)
            == Counter(full_witness_class_id(row)
                       for row in k4_operation.required_terms)
            and Counter(full_witness_class_id(row) for row in external_produced)
            == Counter(full_witness_class_id(row)
                       for row in k4_operation.produced_terms)
        )
    _require(exact_equal and term_sum(external_required) == term_sum(external_produced),
             "expanded K4 chain no longer equals the collapsed right face")

    native_roots = tuple(row for row in root_rows if row.native)
    comparisons = tuple(sorted((
        K4Comparison.create(
            root_id=root.root_id,
            expanded_operation_ids=(
                entrance.operation_id, expansion.operation_id,
                native_consumer.operation_id,
            ),
            collapsed_operation_id=k4_operation.operation_id,
            external_required_terms=external_required,
            external_produced_terms=external_produced,
            exact_729_equal=True, paired_same_service_required=True,
            inherited_owner_coherent=False,
            prior_repair_collision_column=61_843,
            prior_bypass_circular=True,
            classification="known_k4_whiskering_owner_incoherent",
        ) for root in native_roots
    ), key=lambda row: row.comparison_id))

    formal_owner = prefix.formal_obligation.formal_owner_id
    owner_no_go = OwnerNoGoProof.create(
        exceptional_arm_id=EXCEPTIONAL_ARM_ID,
        entrance_operation_id=entrance.operation_id,
        source_owner=PROTECTED_M_OWNER,
        introduced_owner_ids=(formal_owner,),
        proof_path_operation_ids=(
            entrance.operation_id, expansion.operation_id,
            native_consumer.operation_id,
        ),
    )
    payload = {
        "schema": "plan25_alias_atlas_v1",
        "interface_atlas_id": interface.atlas_id,
        "composition_atlas_id": composition.atlas_id,
        "protected_source_occurrence": protected_occurrence.to_data(),
        "exceptional_prefix_id": prefix.state_id,
        "exceptional_admissibility_id": admissibility.admissibility_id,
        "entrance_operation_id": entrance.operation_id,
        "expansion_operation_id": expansion.operation_id,
        "root_ids": [row.root_id for row in root_rows],
        "control_ids": [row.control_id for row in controls],
        "native_root_ids": [row.root_id for row in native_roots],
        "k4_comparison_ids": [row.comparison_id for row in comparisons],
        "owner_no_go_id": owner_no_go.proof_id,
    }
    return AliasAtlas(
        interface.atlas_id, composition.atlas_id, protected_occurrence,
        prefix.state_id, admissibility.admissibility_id,
        entrance.operation_id, expansion.operation_id,
        root_rows, controls, tuple(sorted(row.root_id for row in native_roots)),
        comparisons, owner_no_go, interface, composition, operations, cut,
        stable_digest(payload),
    )


@lru_cache(maxsize=1)
def _compile_default() -> AliasAtlas:
    from u3_plan24_composition import compile_composition_atlas
    from u3_plan24_interfaces import compile_suffix_interface_atlas

    interface = compile_suffix_interface_atlas()
    return _compile(interface, compile_composition_atlas(interface))


def compile_alias_atlas(
    interface: object | None = None, composition: object | None = None,
) -> AliasAtlas:
    if interface is None and composition is None:
        return _compile_default()
    if interface is None:
        interface = composition.source_interface
    if composition is None:
        from u3_plan24_composition import compile_composition_atlas
        composition = compile_composition_atlas(interface)
    return _compile(interface, composition)


def alias_report(*, include_rows: bool = False) -> dict[str, object]:
    return compile_alias_atlas().to_data(include_rows=include_rows)


__all__ = [
    "AliasAtlas", "K4Comparison", "Plan25AliasError", "alias_report",
    "compile_alias_atlas",
]
