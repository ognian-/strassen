#!/usr/bin/env python3
"""Literal records for Plan 29's finite grammar-hole signing shell.

The shell is deliberately smaller than the Plan-26 signing census from which
it is cut.  Every record retains its full :class:`TermWitness` sides; term and
record digests are indices, never substitutes for coefficientwise replay.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import Iterable, Sequence

from plan17_records import TermWitness, term_sum
from plan28_bridge_records import canonical_terms, valid_id, witness_counter
from u3_branch import stable_digest


EXPECTED_GRAMMAR_HOLE_OUTCOMES = 40
EXPECTED_GRAMMAR_HOLE_DEMANDS = 8
EXPECTED_GRAMMAR_HOLE_WITNESSES = 12
EXPECTED_PLAN26_SHELL_ROWS = 240
EXPECTED_SUPPORT_ONLY_COMPLEMENT = 210
EXPECTED_DEMAND_FACING_ROWS = 12
EXPECTED_UNDIRECTED_PRIMITIVES = 8
EXPECTED_DIRECTED_PRIMITIVES = 16
EXPECTED_PRIVATE_SEAMS = 2
EXPECTED_RAW_SEAM_DERIVATIONS = 28
EXPECTED_TRIVIAL_SEAM_DERIVATIONS = 2
EXPECTED_DIRECTED_COMPOSITES = 26
EXPECTED_UNDIRECTED_COMPOSITES = 13
EXPECTED_HOLE_PRODUCING_COMPOSITES = 24
EXPECTED_ISOLATED_COLLISION_CLEAN_COMPOSITES = 22
EXPECTED_B478_SOURCE_PRODUCERS = 2


class Plan29ShellRecordError(ValueError):
    """A finite shell, seam closure, or target-inclusive joint is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan29ShellRecordError(message)


def _counter_ok(values: tuple[tuple[str, int], ...]) -> bool:
    return (
        values == tuple(sorted(values))
        and len({identifier for identifier, _count in values}) == len(values)
        and all(valid_id(identifier) and type(count) is int and count > 0
                for identifier, count in values)
    )


def _ids(values: Iterable[str], *, nonempty: bool = False) -> tuple[str, ...]:
    result = tuple(sorted(set(values)))
    _require(
        (not nonempty or bool(result)) and all(valid_id(value) for value in result),
        "shell identity vector is malformed",
    )
    return result


def _term_payload(values: Sequence[TermWitness]) -> list[dict[str, object]]:
    return [row.to_data() for row in canonical_terms(values)]


def _counter_payload(values: Sequence[TermWitness]) -> list[list[object]]:
    return [list(row) for row in witness_counter(values)]


def side_collision_columns(values: Sequence[TermWitness]) -> tuple[int, ...]:
    counts = Counter(row.column for row in values)
    return tuple(sorted(column for column, count in counts.items() if count > 1))


def _counter_terms(counter: Counter[TermWitness]) -> tuple[TermWitness, ...]:
    return canonical_terms(
        witness for witness, count in counter.items()
        for _ordinal in range(count)
    )


def _cancel_sides(
    required: Sequence[TermWitness], produced: Sequence[TermWitness],
) -> tuple[tuple[TermWitness, ...], tuple[TermWitness, ...],
           tuple[TermWitness, ...]]:
    left, right = Counter(required), Counter(produced)
    common = left & right
    left.subtract(common)
    right.subtract(common)
    return _counter_terms(+left), _counter_terms(+right), _counter_terms(common)


def undirected_relation_id(
    required: Sequence[TermWitness], produced: Sequence[TermWitness], *,
    schema: str,
) -> str:
    sides = sorted((_term_payload(required), _term_payload(produced)), key=repr)
    return stable_digest({"schema": schema, "sides": sides})


@dataclass(frozen=True, slots=True)
class HoleDemand:
    demand_id: str
    selector_ids: tuple[str, ...]
    missing_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    record_id: str = ""

    @classmethod
    def create(
        cls, *, demand_id: str, selector_ids: Sequence[str],
        missing_terms: Sequence[TermWitness],
    ) -> "HoleDemand":
        selectors = _ids(selector_ids, nonempty=True)
        missing = canonical_terms(missing_terms)
        payload = {
            "schema": "plan29_grammar_hole_demand_v1",
            "demand_id": demand_id,
            "selector_ids": list(selectors),
            "missing_terms": _term_payload(missing),
        }
        return cls(demand_id, selectors, missing, stable_digest(payload))

    def __post_init__(self) -> None:
        _require(
            valid_id(self.demand_id) and self.selector_ids == _ids(
                self.selector_ids, nonempty=True,
            )
            and len(self.selector_ids) == 5
            and self.missing_terms == canonical_terms(self.missing_terms)
            and bool(self.missing_terms)
            and self.record_id == stable_digest(self._payload()),
            "grammar-hole demand lost a selector or literal missing witness",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan29_grammar_hole_demand_v1",
            "demand_id": self.demand_id,
            "selector_ids": list(self.selector_ids),
            "missing_terms": _term_payload(self.missing_terms),
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "record_id": self.record_id}


@dataclass(frozen=True, slots=True)
class ShellPrimitive:
    """One actual orientation of an eight-relation Plan-26 shell cut."""

    primitive_id: str
    undirected_id: str
    shell_id: str
    schedule_row_id: str
    schedule_ordinal: int
    corner: tuple[tuple[int, int], tuple[int, int], tuple[int, int]]
    local_atom_index: int
    signing_class_id: str
    signing_ordinal: int
    representative_solution: int
    operational_orientation: int
    required_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    produced_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    provenance_ids: tuple[str, ...]
    produced_hole_ids: tuple[str, ...]
    private_required_ids: tuple[str, ...]
    private_produced_ids: tuple[str, ...]
    primitive_cost: int = 1

    @classmethod
    def create(
        cls, *, shell_id: str, schedule_row_id: str, schedule_ordinal: int,
        corner: Sequence[Sequence[int]], local_atom_index: int,
        signing_class_id: str, signing_ordinal: int,
        representative_solution: int, operational_orientation: int,
        required_terms: Sequence[TermWitness],
        produced_terms: Sequence[TermWitness],
        provenance_ids: Sequence[str], produced_hole_ids: Sequence[str],
        private_required_ids: Sequence[str],
        private_produced_ids: Sequence[str],
    ) -> "ShellPrimitive":
        required = canonical_terms(required_terms)
        produced = canonical_terms(produced_terms)
        normal_corner = tuple(tuple(pair) for pair in corner)
        undirected = undirected_relation_id(
            required, produced, schema="plan29_shell_primitive_undirected_v1",
        )
        payload = {
            "schema": "plan29_shell_primitive_v1",
            "undirected_id": undirected,
            "shell_id": shell_id,
            "schedule_row_id": schedule_row_id,
            "schedule_ordinal": schedule_ordinal,
            "corner": [list(pair) for pair in normal_corner],
            "local_atom_index": local_atom_index,
            "signing_class_id": signing_class_id,
            "signing_ordinal": signing_ordinal,
            "representative_solution": representative_solution,
            "operational_orientation": operational_orientation,
            "required_terms": _term_payload(required),
            "produced_terms": _term_payload(produced),
            "provenance_ids": list(_ids(provenance_ids, nonempty=True)),
            "produced_hole_ids": list(_ids(produced_hole_ids)),
            "private_required_ids": list(_ids(private_required_ids)),
            "private_produced_ids": list(_ids(private_produced_ids)),
            "primitive_cost": 1,
        }
        return cls(
            stable_digest(payload), undirected, shell_id, schedule_row_id,
            schedule_ordinal, normal_corner, local_atom_index,
            signing_class_id, signing_ordinal, representative_solution,
            operational_orientation, required, produced,
            _ids(provenance_ids, nonempty=True), _ids(produced_hole_ids),
            _ids(private_required_ids), _ids(private_produced_ids), 1,
        )

    def __post_init__(self) -> None:
        all_ids = {row.term_sha256 for row in self.required_terms
                   + self.produced_terms}
        _require(
            valid_id(self.primitive_id) and valid_id(self.undirected_id)
            and valid_id(self.shell_id) and valid_id(self.schedule_row_id)
            and type(self.schedule_ordinal) is int and self.schedule_ordinal >= 0
            and len(self.corner) == 3
            and all(len(pair) == 2 and all(type(value) is int for value in pair)
                    for pair in self.corner)
            and type(self.local_atom_index) is int
            and 0 <= self.local_atom_index < 3_000
            and valid_id(self.signing_class_id)
            and type(self.signing_ordinal) is int and self.signing_ordinal >= 0
            and type(self.representative_solution) is int
            and self.representative_solution >= 0
            and self.operational_orientation in {-1, 1}
            and self.required_terms == canonical_terms(self.required_terms)
            and self.produced_terms == canonical_terms(self.produced_terms)
            and bool(self.required_terms) and bool(self.produced_terms)
            and term_sum(self.required_terms) == term_sum(self.produced_terms)
            and self.provenance_ids == _ids(self.provenance_ids, nonempty=True)
            and self.produced_hole_ids == _ids(self.produced_hole_ids)
            and set(self.produced_hole_ids) <= {
                row.term_sha256 for row in self.produced_terms
            }
            and self.private_required_ids == _ids(self.private_required_ids)
            and self.private_produced_ids == _ids(self.private_produced_ids)
            and set(self.private_required_ids) <= all_ids
            and set(self.private_produced_ids) <= all_ids
            and set(self.private_required_ids) <= {
                row.term_sha256 for row in self.required_terms
            }
            and set(self.private_produced_ids) <= {
                row.term_sha256 for row in self.produced_terms
            }
            and self.primitive_cost == 1
            and self.undirected_id == undirected_relation_id(
                self.required_terms, self.produced_terms,
                schema="plan29_shell_primitive_undirected_v1",
            )
            and self.primitive_id == stable_digest(self._payload()),
            "shell primitive lost an exact side, signing, or private port",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan29_shell_primitive_v1",
            "undirected_id": self.undirected_id,
            "shell_id": self.shell_id,
            "schedule_row_id": self.schedule_row_id,
            "schedule_ordinal": self.schedule_ordinal,
            "corner": [list(pair) for pair in self.corner],
            "local_atom_index": self.local_atom_index,
            "signing_class_id": self.signing_class_id,
            "signing_ordinal": self.signing_ordinal,
            "representative_solution": self.representative_solution,
            "operational_orientation": self.operational_orientation,
            "required_terms": _term_payload(self.required_terms),
            "produced_terms": _term_payload(self.produced_terms),
            "provenance_ids": list(self.provenance_ids),
            "produced_hole_ids": list(self.produced_hole_ids),
            "private_required_ids": list(self.private_required_ids),
            "private_produced_ids": list(self.private_produced_ids),
            "primitive_cost": self.primitive_cost,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "required_counter": _counter_payload(
            self.required_terms,
        ), "produced_counter": _counter_payload(self.produced_terms),
                "primitive_id": self.primitive_id}


@dataclass(frozen=True, slots=True)
class SeamDerivation:
    derivation_id: str
    first_primitive_id: str
    second_primitive_id: str
    seam_term: TermWitness = field(compare=False, repr=False)
    schedule_ordinals: tuple[int, int]

    @classmethod
    def create(
        cls, *, first: ShellPrimitive, second: ShellPrimitive,
        seam_term: TermWitness,
    ) -> "SeamDerivation":
        payload = {
            "schema": "plan29_private_seam_derivation_v1",
            "first_primitive_id": first.primitive_id,
            "second_primitive_id": second.primitive_id,
            "seam_term": seam_term.to_data(),
            "schedule_ordinals": [first.schedule_ordinal,
                                  second.schedule_ordinal],
        }
        return cls(
            stable_digest(payload), first.primitive_id, second.primitive_id,
            seam_term, (first.schedule_ordinal, second.schedule_ordinal),
        )

    def __post_init__(self) -> None:
        _require(
            valid_id(self.derivation_id)
            and valid_id(self.first_primitive_id)
            and valid_id(self.second_primitive_id)
            and type(self.seam_term) is TermWitness
            and len(self.schedule_ordinals) == 2
            and all(type(value) is int and value >= 0
                    for value in self.schedule_ordinals)
            and self.derivation_id == stable_digest(self._payload()),
            "private-seam derivation lost its ordered primitive path",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan29_private_seam_derivation_v1",
            "first_primitive_id": self.first_primitive_id,
            "second_primitive_id": self.second_primitive_id,
            "seam_term": self.seam_term.to_data(),
            "schedule_ordinals": list(self.schedule_ordinals),
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "derivation_id": self.derivation_id}


@dataclass(frozen=True, slots=True)
class ShellComposite:
    composite_id: str
    undirected_id: str
    required_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    produced_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    derivations: tuple[SeamDerivation, ...]
    produced_hole_ids: tuple[str, ...]
    collision_columns: tuple[int, ...]
    primitive_cost: int
    interface_width: int

    @classmethod
    def create(
        cls, *, required_terms: Sequence[TermWitness],
        produced_terms: Sequence[TermWitness],
        derivations: Sequence[SeamDerivation],
        produced_hole_ids: Sequence[str],
    ) -> "ShellComposite":
        required = canonical_terms(required_terms)
        produced = canonical_terms(produced_terms)
        paths = tuple(sorted(derivations, key=lambda row: row.derivation_id))
        holes = _ids(produced_hole_ids)
        collisions = tuple(sorted(set(
            side_collision_columns(required) + side_collision_columns(produced)
        )))
        undirected = undirected_relation_id(
            required, produced, schema="plan29_shell_composite_undirected_v1",
        )
        payload = {
            "schema": "plan29_shell_composite_v1",
            "undirected_id": undirected,
            "required_terms": _term_payload(required),
            "produced_terms": _term_payload(produced),
            "derivations": [row.to_data() for row in paths],
            "produced_hole_ids": list(holes),
            "collision_columns": list(collisions),
            "primitive_cost": 2,
            "interface_width": 1,
        }
        return cls(
            stable_digest(payload), undirected, required, produced, paths,
            holes, collisions, 2, 1,
        )

    def __post_init__(self) -> None:
        _require(
            valid_id(self.composite_id) and valid_id(self.undirected_id)
            and self.required_terms == canonical_terms(self.required_terms)
            and self.produced_terms == canonical_terms(self.produced_terms)
            and bool(self.required_terms) and bool(self.produced_terms)
            and term_sum(self.required_terms) == term_sum(self.produced_terms)
            and self.derivations == tuple(sorted(
                self.derivations, key=lambda row: row.derivation_id,
            ))
            and bool(self.derivations)
            and len({row.derivation_id for row in self.derivations})
            == len(self.derivations)
            and self.produced_hole_ids == _ids(self.produced_hole_ids)
            and set(self.produced_hole_ids) <= {
                row.term_sha256 for row in self.produced_terms
            }
            and self.collision_columns == tuple(sorted(set(
                side_collision_columns(self.required_terms)
                + side_collision_columns(self.produced_terms)
            )))
            and self.primitive_cost == 2 and self.interface_width == 1
            and self.undirected_id == undirected_relation_id(
                self.required_terms, self.produced_terms,
                schema="plan29_shell_composite_undirected_v1",
            )
            and self.composite_id == stable_digest(self._payload()),
            "private-seam composite lost its literal exterior or derivation",
        )

    @property
    def isolated_collision_clean(self) -> bool:
        return not self.collision_columns

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan29_shell_composite_v1",
            "undirected_id": self.undirected_id,
            "required_terms": _term_payload(self.required_terms),
            "produced_terms": _term_payload(self.produced_terms),
            "derivations": [row.to_data() for row in self.derivations],
            "produced_hole_ids": list(self.produced_hole_ids),
            "collision_columns": list(self.collision_columns),
            "primitive_cost": self.primitive_cost,
            "interface_width": self.interface_width,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "required_counter": _counter_payload(
            self.required_terms,
        ), "produced_counter": _counter_payload(self.produced_terms),
                "isolated_collision_clean": self.isolated_collision_clean,
                "composite_id": self.composite_id}


@dataclass(frozen=True, slots=True)
class RemainingSourceProducer:
    """One frozen Plan-28 fixed node producing the b478 joint's source port."""

    producer_id: str
    artifact_node_id: str
    operation_id: str
    required_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    produced_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    physical_cooutput_terms: tuple[TermWitness, ...] = field(
        compare=False, repr=False,
    )
    resource_ids: tuple[str, ...]
    provenance_ids: tuple[str, ...]
    represented_service_ids: tuple[str, ...]
    remaining_source_witness_id: str
    primitive_cost: int

    @classmethod
    def create(
        cls, *, artifact_node_id: str, operation_id: str,
        required_terms: Sequence[TermWitness],
        produced_terms: Sequence[TermWitness],
        physical_cooutput_terms: Sequence[TermWitness],
        resource_ids: Sequence[str], provenance_ids: Sequence[str],
        represented_service_ids: Sequence[str],
        remaining_source_witness_id: str,
    ) -> "RemainingSourceProducer":
        required = canonical_terms(required_terms)
        produced = canonical_terms(produced_terms)
        cooutputs = canonical_terms(physical_cooutput_terms)
        payload = {
            "schema": "plan29_remaining_source_producer_v1",
            "artifact_node_id": artifact_node_id,
            "operation_id": operation_id,
            "required_terms": _term_payload(required),
            "produced_terms": _term_payload(produced),
            "physical_cooutput_terms": _term_payload(cooutputs),
            "resource_ids": list(_ids(resource_ids)),
            "provenance_ids": list(_ids(provenance_ids)),
            "represented_service_ids": list(_ids(represented_service_ids)),
            "remaining_source_witness_id": remaining_source_witness_id,
            "primitive_cost": 1,
        }
        return cls(
            stable_digest(payload), artifact_node_id, operation_id,
            required, produced, cooutputs, _ids(resource_ids),
            _ids(provenance_ids), _ids(represented_service_ids),
            remaining_source_witness_id, 1,
        )

    def __post_init__(self) -> None:
        _require(
            valid_id(self.producer_id) and valid_id(self.artifact_node_id)
            and valid_id(self.operation_id)
            and self.required_terms == canonical_terms(self.required_terms)
            and self.produced_terms == canonical_terms(self.produced_terms)
            and bool(self.required_terms) and bool(self.produced_terms)
            and term_sum(self.required_terms) == term_sum(self.produced_terms)
            and self.physical_cooutput_terms
            == canonical_terms(self.physical_cooutput_terms)
            and self.resource_ids == _ids(self.resource_ids)
            and self.provenance_ids == _ids(self.provenance_ids)
            and self.represented_service_ids == _ids(
                self.represented_service_ids,
            )
            and valid_id(self.remaining_source_witness_id)
            and sum(row.term_sha256 == self.remaining_source_witness_id
                    for row in self.produced_terms) == 1
            and self.primitive_cost == 1
            and self.producer_id == stable_digest(self._payload()),
            "remaining-source producer lost an exact fixed-service body",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan29_remaining_source_producer_v1",
            "artifact_node_id": self.artifact_node_id,
            "operation_id": self.operation_id,
            "required_terms": _term_payload(self.required_terms),
            "produced_terms": _term_payload(self.produced_terms),
            "physical_cooutput_terms": _term_payload(
                self.physical_cooutput_terms,
            ),
            "resource_ids": list(self.resource_ids),
            "provenance_ids": list(self.provenance_ids),
            "represented_service_ids": list(self.represented_service_ids),
            "remaining_source_witness_id": self.remaining_source_witness_id,
            "primitive_cost": self.primitive_cost,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "required_counter": _counter_payload(
            self.required_terms,
        ), "produced_counter": _counter_payload(self.produced_terms),
                "producer_id": self.producer_id}


@dataclass(frozen=True, slots=True)
class B478JointRealization:
    """Target-inclusive atomic closure selected from the private-seam shell."""

    joint_id: str
    demand_id: str
    target_relation_id: str
    shell_composite_id: str
    shell_primitive_ids: tuple[str, str]
    target_relation_required_terms: tuple[TermWitness, ...] = field(
        compare=False, repr=False,
    )
    target_relation_produced_terms: tuple[TermWitness, ...] = field(
        compare=False, repr=False,
    )
    required_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    produced_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    physical_cooutput_terms: tuple[TermWitness, ...] = field(
        compare=False, repr=False,
    )
    internal_cancelled_terms: tuple[TermWitness, ...] = field(
        compare=False, repr=False,
    )
    target_witness_id: str
    remaining_source_witness_id: str
    sequential_collision_columns: tuple[int, ...]
    sequentially_executable: bool
    atomic_joint_required: bool
    shell_primitive_cost: int
    expanded_primitive_cost: int

    @classmethod
    def create(
        cls, *, demand_id: str, target_relation_id: str,
        shell_composite_id: str, shell_primitive_ids: Sequence[str],
        target_relation_required_terms: Sequence[TermWitness],
        target_relation_produced_terms: Sequence[TermWitness],
        required_terms: Sequence[TermWitness],
        produced_terms: Sequence[TermWitness],
        physical_cooutput_terms: Sequence[TermWitness],
        internal_cancelled_terms: Sequence[TermWitness],
        target_witness_id: str, remaining_source_witness_id: str,
        sequential_collision_columns: Sequence[int],
        sequentially_executable: bool,
    ) -> "B478JointRealization":
        primitive_ids = tuple(shell_primitive_ids)
        _require(len(primitive_ids) == 2,
                 "b478 joint needs exactly two shell primitives")
        target_required = canonical_terms(target_relation_required_terms)
        target_produced = canonical_terms(target_relation_produced_terms)
        required = canonical_terms(required_terms)
        produced = canonical_terms(produced_terms)
        cooutputs = canonical_terms(physical_cooutput_terms)
        internal = canonical_terms(internal_cancelled_terms)
        collisions = tuple(sorted(set(sequential_collision_columns)))
        payload = {
            "schema": "plan29_b478_target_joint_v1",
            "demand_id": demand_id,
            "target_relation_id": target_relation_id,
            "shell_composite_id": shell_composite_id,
            "shell_primitive_ids": list(primitive_ids),
            "target_relation_required_terms": _term_payload(target_required),
            "target_relation_produced_terms": _term_payload(target_produced),
            "required_terms": _term_payload(required),
            "produced_terms": _term_payload(produced),
            "physical_cooutput_terms": _term_payload(cooutputs),
            "internal_cancelled_terms": _term_payload(internal),
            "target_witness_id": target_witness_id,
            "remaining_source_witness_id": remaining_source_witness_id,
            "sequential_collision_columns": list(collisions),
            "sequentially_executable": sequentially_executable,
            "atomic_joint_required": not sequentially_executable,
            "shell_primitive_cost": 2,
            "expanded_primitive_cost": 3,
        }
        return cls(
            stable_digest(payload), demand_id, target_relation_id,
            shell_composite_id, primitive_ids, target_required,
            target_produced, required, produced, cooutputs, internal,
            target_witness_id, remaining_source_witness_id, collisions,
            sequentially_executable, not sequentially_executable, 2, 3,
        )

    def __post_init__(self) -> None:
        _require(
            valid_id(self.joint_id) and valid_id(self.demand_id)
            and valid_id(self.target_relation_id)
            and valid_id(self.shell_composite_id)
            and len(self.shell_primitive_ids) == 2
            and all(valid_id(value) for value in self.shell_primitive_ids)
            and len(set(self.shell_primitive_ids)) == 2
            and self.target_relation_required_terms
            == canonical_terms(self.target_relation_required_terms)
            and self.target_relation_produced_terms
            == canonical_terms(self.target_relation_produced_terms)
            and bool(self.target_relation_required_terms)
            and bool(self.target_relation_produced_terms)
            and term_sum(self.target_relation_required_terms)
            == term_sum(self.target_relation_produced_terms)
            and self.required_terms == canonical_terms(self.required_terms)
            and self.produced_terms == canonical_terms(self.produced_terms)
            and bool(self.required_terms) and bool(self.produced_terms)
            and term_sum(self.required_terms) == term_sum(self.produced_terms)
            and self.physical_cooutput_terms
            == canonical_terms(self.physical_cooutput_terms)
            and Counter(self.physical_cooutput_terms)
            <= Counter(self.produced_terms)
            and self.internal_cancelled_terms
            == canonical_terms(self.internal_cancelled_terms)
            and bool(self.internal_cancelled_terms)
            and valid_id(self.target_witness_id)
            and sum(row.term_sha256 == self.target_witness_id
                    for row in self.target_relation_produced_terms) == 1
            and sum(row.term_sha256 == self.target_witness_id
                    for row in self.produced_terms) == 1
            and valid_id(self.remaining_source_witness_id)
            and sum(row.term_sha256 == self.remaining_source_witness_id
                    for row in self.required_terms) == 1
            and self.sequential_collision_columns == tuple(sorted(set(
                self.sequential_collision_columns,
            )))
            and self.atomic_joint_required == (not self.sequentially_executable)
            and self.shell_primitive_cost == 2
            and self.expanded_primitive_cost == 3
            and not side_collision_columns(self.required_terms)
            and not side_collision_columns(self.produced_terms)
            and self.joint_id == stable_digest(self._payload()),
            "b478 joint lost target provenance, cost, or atomic endpoint",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan29_b478_target_joint_v1",
            "demand_id": self.demand_id,
            "target_relation_id": self.target_relation_id,
            "shell_composite_id": self.shell_composite_id,
            "shell_primitive_ids": list(self.shell_primitive_ids),
            "target_relation_required_terms": _term_payload(
                self.target_relation_required_terms,
            ),
            "target_relation_produced_terms": _term_payload(
                self.target_relation_produced_terms,
            ),
            "required_terms": _term_payload(self.required_terms),
            "produced_terms": _term_payload(self.produced_terms),
            "physical_cooutput_terms": _term_payload(
                self.physical_cooutput_terms,
            ),
            "internal_cancelled_terms": _term_payload(
                self.internal_cancelled_terms,
            ),
            "target_witness_id": self.target_witness_id,
            "remaining_source_witness_id": self.remaining_source_witness_id,
            "sequential_collision_columns": list(
                self.sequential_collision_columns,
            ),
            "sequentially_executable": self.sequentially_executable,
            "atomic_joint_required": self.atomic_joint_required,
            "shell_primitive_cost": self.shell_primitive_cost,
            "expanded_primitive_cost": self.expanded_primitive_cost,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "required_counter": _counter_payload(
            self.required_terms,
        ), "produced_counter": _counter_payload(self.produced_terms),
                "joint_id": self.joint_id}


@dataclass(frozen=True, slots=True)
class ShellAudit:
    artifact_sha256: str
    grammar_hole_outcome_count: int
    grammar_hole_demand_count: int
    grammar_hole_witness_count: int
    plan26_shell_row_count: int
    support_only_complement_count: int
    demand_facing_row_count: int
    undirected_primitive_count: int
    directed_primitive_count: int
    private_seam_count: int
    raw_seam_derivation_count: int
    trivial_seam_derivation_count: int
    directed_composite_count: int
    undirected_composite_count: int
    hole_producing_composite_count: int
    isolated_collision_clean_composite_count: int
    hole_profile_counts: tuple[tuple[str, int], ...]
    hole_spatial_counts: tuple[tuple[str, int], ...]
    b478_source_producer_count: int
    complete: bool
    audit_id: str

    @classmethod
    def create(cls, **values: object) -> "ShellAudit":
        payload = {"schema": "plan29_shell_audit_v1", **values}
        payload["hole_profile_counts"] = [list(row) for row in values[
            "hole_profile_counts"
        ]]  # type: ignore[index]
        payload["hole_spatial_counts"] = [list(row) for row in values[
            "hole_spatial_counts"
        ]]  # type: ignore[index]
        return cls(**values, audit_id=stable_digest(payload))  # type: ignore[arg-type]

    def __post_init__(self) -> None:
        expected = (
            self.grammar_hole_outcome_count == EXPECTED_GRAMMAR_HOLE_OUTCOMES
            and self.grammar_hole_demand_count == EXPECTED_GRAMMAR_HOLE_DEMANDS
            and self.grammar_hole_witness_count
            == EXPECTED_GRAMMAR_HOLE_WITNESSES
            and self.plan26_shell_row_count == EXPECTED_PLAN26_SHELL_ROWS
            and self.support_only_complement_count
            == EXPECTED_SUPPORT_ONLY_COMPLEMENT
            and self.demand_facing_row_count == EXPECTED_DEMAND_FACING_ROWS
            and self.undirected_primitive_count
            == EXPECTED_UNDIRECTED_PRIMITIVES
            and self.directed_primitive_count == EXPECTED_DIRECTED_PRIMITIVES
            and self.private_seam_count == EXPECTED_PRIVATE_SEAMS
            and self.raw_seam_derivation_count
            == EXPECTED_RAW_SEAM_DERIVATIONS
            and self.trivial_seam_derivation_count
            == EXPECTED_TRIVIAL_SEAM_DERIVATIONS
            and self.directed_composite_count == EXPECTED_DIRECTED_COMPOSITES
            and self.undirected_composite_count
            == EXPECTED_UNDIRECTED_COMPOSITES
            and self.hole_producing_composite_count
            == EXPECTED_HOLE_PRODUCING_COMPOSITES
            and self.isolated_collision_clean_composite_count
            == EXPECTED_ISOLATED_COLLISION_CLEAN_COMPOSITES
            and self.b478_source_producer_count
            == EXPECTED_B478_SOURCE_PRODUCERS
            and self.hole_profile_counts
            == (("122", 2), ("221", 2), ("222", 8))
            and self.hole_spatial_counts == (("junction", 10), ("margin", 2))
        )
        _require(
            valid_id(self.artifact_sha256)
            and self.hole_profile_counts == tuple(sorted(
                self.hole_profile_counts,
            ))
            and self.hole_spatial_counts == tuple(sorted(
                self.hole_spatial_counts,
            ))
            and self.complete == expected
            and self.complete
            and self.audit_id == stable_digest(self._payload()),
            "Plan-29 shell audit is incomplete or changed census",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan29_shell_audit_v1",
            "artifact_sha256": self.artifact_sha256,
            "grammar_hole_outcome_count": self.grammar_hole_outcome_count,
            "grammar_hole_demand_count": self.grammar_hole_demand_count,
            "grammar_hole_witness_count": self.grammar_hole_witness_count,
            "plan26_shell_row_count": self.plan26_shell_row_count,
            "support_only_complement_count": self.support_only_complement_count,
            "demand_facing_row_count": self.demand_facing_row_count,
            "undirected_primitive_count": self.undirected_primitive_count,
            "directed_primitive_count": self.directed_primitive_count,
            "private_seam_count": self.private_seam_count,
            "raw_seam_derivation_count": self.raw_seam_derivation_count,
            "trivial_seam_derivation_count": self.trivial_seam_derivation_count,
            "directed_composite_count": self.directed_composite_count,
            "undirected_composite_count": self.undirected_composite_count,
            "hole_producing_composite_count": (
                self.hole_producing_composite_count
            ),
            "isolated_collision_clean_composite_count": (
                self.isolated_collision_clean_composite_count
            ),
            "hole_profile_counts": [list(row)
                                    for row in self.hole_profile_counts],
            "hole_spatial_counts": [list(row)
                                    for row in self.hole_spatial_counts],
            "b478_source_producer_count": self.b478_source_producer_count,
            "complete": self.complete,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "audit_id": self.audit_id}


@dataclass(frozen=True, slots=True)
class Plan29ShellCatalog:
    catalog_id: str
    artifact_sha256: str
    plan26_shell_id: str
    target_witness: TermWitness = field(compare=False, repr=False)
    hole_demands: tuple[HoleDemand, ...]
    hole_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    private_seam_terms: tuple[TermWitness, ...] = field(
        compare=False, repr=False,
    )
    primitives: tuple[ShellPrimitive, ...]
    composites: tuple[ShellComposite, ...]
    b478_joint: B478JointRealization
    b478_source_witness: TermWitness = field(compare=False, repr=False)
    b478_source_producers: tuple[RemainingSourceProducer, ...]
    audit: ShellAudit

    @classmethod
    def create(cls, **values: object) -> "Plan29ShellCatalog":
        row = object.__new__(cls)
        for name in cls.__dataclass_fields__:  # type: ignore[attr-defined]
            if name != "catalog_id":
                object.__setattr__(row, name, values[name])
        object.__setattr__(row, "catalog_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    def __post_init__(self) -> None:
        primitive_by_id = {row.primitive_id: row for row in self.primitives}
        primitive_ids = set(primitive_by_id)
        hole_ids = {row.term_sha256 for row in self.hole_terms}
        seam_ids = {row.term_sha256 for row in self.private_seam_terms}
        composite_undirected = Counter(row.undirected_id
                                       for row in self.composites)
        primitive_undirected = Counter(row.undirected_id
                                       for row in self.primitives)
        derivations_replay = True
        for composite in self.composites:
            for derivation in composite.derivations:
                first = primitive_by_id.get(derivation.first_primitive_id)
                second = primitive_by_id.get(derivation.second_primitive_id)
                if first is None or second is None:
                    derivations_replay = False
                    continue
                common = Counter(first.produced_terms) & Counter(
                    second.required_terms,
                )
                expected_common = Counter((derivation.seam_term,))
                first_remainder = Counter(first.produced_terms)
                second_remainder = Counter(second.required_terms)
                first_remainder.subtract(expected_common)
                second_remainder.subtract(expected_common)
                required, produced, _cancelled = _cancel_sides(
                    first.required_terms + _counter_terms(+second_remainder),
                    _counter_terms(+first_remainder) + second.produced_terms,
                )
                derivations_replay &= (
                    common == expected_common
                    and required == composite.required_terms
                    and produced == composite.produced_terms
                )
        composite_by_id = {
            row.composite_id: row for row in self.composites
        }
        joint_composite = composite_by_id.get(
            self.b478_joint.shell_composite_id,
        )
        joint_replays = False
        if joint_composite is not None:
            final_required, final_produced, target_common = _cancel_sides(
                joint_composite.required_terms
                + self.b478_joint.target_relation_required_terms,
                joint_composite.produced_terms
                + self.b478_joint.target_relation_produced_terms,
            )
            matching_paths = tuple(
                row for row in joint_composite.derivations
                if (row.first_primitive_id, row.second_primitive_id)
                == self.b478_joint.shell_primitive_ids
            )
            joint_replays = bool(
                len(matching_paths) == 1
                and final_required == self.b478_joint.required_terms
                and final_produced == self.b478_joint.produced_terms
                and canonical_terms((matching_paths[0].seam_term,)
                                    + target_common)
                == self.b478_joint.internal_cancelled_terms
                and Counter(self.b478_joint.physical_cooutput_terms)
                == Counter(self.b478_joint.produced_terms)
                - Counter((self.target_witness,))
            )
        _require(
            valid_id(self.catalog_id) and valid_id(self.artifact_sha256)
            and valid_id(self.plan26_shell_id)
            and type(self.target_witness) is TermWitness
            and self.hole_demands == tuple(sorted(
                self.hole_demands, key=lambda row: row.demand_id,
            ))
            and len(self.hole_demands) == EXPECTED_GRAMMAR_HOLE_DEMANDS
            and self.hole_terms == canonical_terms(self.hole_terms)
            and len(hole_ids) == len(self.hole_terms)
            == EXPECTED_GRAMMAR_HOLE_WITNESSES
            and hole_ids == {
                witness.term_sha256 for demand in self.hole_demands
                for witness in demand.missing_terms
            }
            and self.private_seam_terms
            == canonical_terms(self.private_seam_terms)
            and len(seam_ids) == len(self.private_seam_terms)
            == EXPECTED_PRIVATE_SEAMS
            and all(row.column == self.target_witness.column
                    and row != self.target_witness
                    for row in self.private_seam_terms)
            and self.primitives == tuple(sorted(
                self.primitives, key=lambda row: row.primitive_id,
            ))
            and len(primitive_ids) == len(self.primitives)
            == EXPECTED_DIRECTED_PRIMITIVES
            and set(primitive_undirected.values()) == {2}
            and len(primitive_undirected) == EXPECTED_UNDIRECTED_PRIMITIVES
            and all(not set(row.private_required_ids
                            + row.private_produced_ids) - seam_ids
                    for row in self.primitives)
            and self.composites == tuple(sorted(
                self.composites, key=lambda row: row.composite_id,
            ))
            and len({row.composite_id for row in self.composites})
            == len(self.composites) == EXPECTED_DIRECTED_COMPOSITES
            and set(composite_undirected.values()) == {2}
            and len(composite_undirected) == EXPECTED_UNDIRECTED_COMPOSITES
            and all(
                derivation.first_primitive_id in primitive_ids
                and derivation.second_primitive_id in primitive_ids
                and derivation.seam_term.term_sha256 in seam_ids
                for row in self.composites for derivation in row.derivations
            )
            and derivations_replay
            and self.b478_joint.shell_composite_id in {
                row.composite_id for row in self.composites
            }
            and set(self.b478_joint.shell_primitive_ids) <= primitive_ids
            and joint_replays
            and self.b478_source_witness.term_sha256
            == self.b478_joint.remaining_source_witness_id
            and self.b478_source_producers == tuple(sorted(
                self.b478_source_producers, key=lambda row: row.producer_id,
            ))
            and len(self.b478_source_producers)
            == EXPECTED_B478_SOURCE_PRODUCERS
            and all(row.remaining_source_witness_id
                    == self.b478_source_witness.term_sha256
                    for row in self.b478_source_producers)
            and self.audit.artifact_sha256 == self.artifact_sha256
            and self.audit.complete
            and self.catalog_id == stable_digest(self._payload()),
            "Plan-29 shell catalog lost coverage, reversibility, or b478 data",
        )

    @property
    def primitive_by_id(self) -> dict[str, ShellPrimitive]:
        return {row.primitive_id: row for row in self.primitives}

    @property
    def composite_by_id(self) -> dict[str, ShellComposite]:
        return {row.composite_id: row for row in self.composites}

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan29_smallest_shell_catalog_v1",
            "artifact_sha256": self.artifact_sha256,
            "plan26_shell_id": self.plan26_shell_id,
            "target_witness": self.target_witness.to_data(),
            "hole_demands": [row.to_data() for row in self.hole_demands],
            "hole_terms": _term_payload(self.hole_terms),
            "private_seam_terms": _term_payload(self.private_seam_terms),
            "primitives": [row.to_data() for row in self.primitives],
            "composites": [row.to_data() for row in self.composites],
            "b478_joint": self.b478_joint.to_data(),
            "b478_source_witness": self.b478_source_witness.to_data(),
            "b478_source_producers": [
                row.to_data() for row in self.b478_source_producers
            ],
            "audit": self.audit.to_data(),
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "catalog_id": self.catalog_id}


__all__ = [
    "B478JointRealization", "HoleDemand", "Plan29ShellCatalog",
    "Plan29ShellRecordError", "RemainingSourceProducer", "SeamDerivation",
    "ShellAudit", "ShellComposite", "ShellPrimitive",
    "side_collision_columns", "undirected_relation_id",
] + [name for name in globals() if name.startswith("EXPECTED_")]
