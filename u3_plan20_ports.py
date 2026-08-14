#!/usr/bin/env python3
"""Exact Plan-20 operation shelves, readiness rows, and support effects.

This module deliberately does not know how the Plan-20 economy components are
constructed.  Its public compiler accepts exact :class:`CoordinateState`
objects and treats their algebraic presentations as the authority.  For every
declared state it accounts for all 516 directed relations, all 99 active
forward terminal macros, and all 96 signed Plan-15 transports.  The remaining
39 mathematical terminals are frozen as a producer shelf, not silently
promoted to active operations.

An exact incidence is never inferred from a box intersection.  The literal
source occurrences and owners are removed, literal factors are inserted,
inverse cancellation is replayed, the open boundary and sealed anchor are
checked, and the complete 729-cell defect profile is recomputed.  Repeated
cell-effect arrays are deduplicated by a digest, while every exact effect row
binds its source and result traces.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field, replace
from fractions import Fraction
from functools import lru_cache
from typing import Iterable, Mapping, Sequence

from exact_linalg import Z
from plan14_records import SparseEntries, add_sparse, negate_sparse
from plan17_records import TermKey, TermWitness, term_sum
from plan19_records import ExactTerminalMacro
from tensor_scheme import MatrixFormat, RankOneTerm
from u3_anchor import fixed_anchor
from u3_branch import stable_digest
from u3_compiler import compile_columns
from u3_plan18_cover import (
    DefectProfile, TaggedTerm, _normalize_with_cancellation, defect_profile,
    witness_from_rank_one,
)


EXPECTED_RELATION_COUNT = 516
EXPECTED_ACTIVE_MACRO_COUNT = 99
EXPECTED_TERMINAL_SHELF_COUNT = 138
EXPECTED_INACTIVE_MACRO_COUNT = 39
EXPECTED_TRANSPORT_COUNT = 96
EXPECTED_INACTIVE_MACRO_ORDER_SHA256 = (
    "891f16e25b3fa2610aaee2148afdc30a9988316e1e8cd1df66379139e716dfee"
)
EXPECTED_INACTIVE_MACRO_PAYLOAD_SHA256 = (
    "8e8fc7115a3b189da3282530021b9f7755356cf54b72d42598af94e6059f40ae"
)
EXPECTED_TRANSPORT_DIRECTION_HISTOGRAM = ((0, 60), (4, 12), (6, 24))

BEST_ENDPOINT_CORE_ID = (
    "08792ab6d915aff2247570617aacf14773070704ab53a057dd2c0732df597e72"
)
BEST_ENDPOINT_FINAL_RELATION_ID = (
    "acf1cab7fc484af7f8ee60b5e3f3e7ec8f5ccafbd47688fb2137bc0e16a94a22"
)
BEST_ENDPOINT_PROPOSAL_ID = (
    "7aa9a105213148e9ccab26848ba04da864bf0eb5e59330762cfd302077210751"
)
BEST_ENDPOINT_V_CELLS = (
    262, 276, 277, 285, 286, 289, 293, 330, 331,
    339, 340, 343, 347, 370, 493, 501, 601, 609,
)


class Plan20PortError(ValueError):
    """A shelf, exact incidence, effect trace, or ranking is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan20PortError(message)


def _valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _term_data(value: TermKey) -> list[object]:
    return [value[0], [list(row) for row in value[1]]]


def _fraction_data(value: Fraction) -> list[int]:
    return [value.numerator, value.denominator]


def _canonical_witnesses(values: Iterable[TermWitness]) -> tuple[TermWitness, ...]:
    rows = tuple(sorted(values, key=lambda row: row.term_key))
    _require(
        rows and len({row.term_key for row in rows}) == len(rows)
        and len({row.column for row in rows}) == len(rows),
        "operation side is empty, duplicated, or support-colliding",
    )
    return rows


def _profile_trace_sha256(profile: DefectProfile) -> str:
    return stable_digest({
        "schema": "plan20_full_defect_trace_v1",
        "input_binding": profile.input_binding,
        "incidence": list(profile.incidence_multiplicities),
        "flexible": list(profile.flexible_multiplicities),
        "residual": [_fraction_data(row) for row in profile.nonlinear_residuals],
        "V": list(profile.v_cells),
        "U0": list(profile.u0_cells),
        "U1": list(profile.u1_cells),
    })


def _presentation_witness(term: object) -> TermWitness:
    """Convert a Plan-15 side annotation to its positive live operand."""

    factors = tuple(tuple(int(value) for value in row)
                    for row in getattr(term, "factors"))
    witness = witness_from_rank_one(
        int(getattr(term, "column_index")),
        RankOneTerm(MatrixFormat(3, 3, 3).tensor_space(Z), factors),
    )
    _require(
        witness.entries == tuple(getattr(term, "unsigned_entries")),
        "transport presentation did not reconstruct its live operand",
    )
    return witness


@dataclass(frozen=True, slots=True)
class LiteralOperation:
    """One executable forward equality, independent of historical routes."""

    operation_id: str
    operation_kind: str
    family_id: str
    required_terms: tuple[TermWitness, ...]
    produced_terms: tuple[TermWitness, ...]
    authority: str
    goal_pair: tuple[int, int] | None = None
    registry_object: object = field(default=None, compare=False, repr=False)

    def __post_init__(self) -> None:
        required = _canonical_witnesses(self.required_terms)
        produced = _canonical_witnesses(self.produced_terms)
        _require(
            _valid_id(self.operation_id) and _valid_id(self.family_id)
            and self.operation_kind in {
                "directed_relation", "forward_terminal_macro",
                "tier1_producer_transport_composite",
            }
            and required == self.required_terms
            and produced == self.produced_terms
            and term_sum(required) == term_sum(produced)
            and type(self.authority) is str and self.authority,
            "literal operation is not a canonical exact forward equality",
        )
        _require(
            self.goal_pair is None
            or (len(self.goal_pair) == 2 and self.goal_pair[0] < self.goal_pair[1]),
            "literal operation goal pair is malformed",
        )

    @property
    def source_cost(self) -> int:
        return len(self.required_terms)

    @property
    def target_cost(self) -> int:
        return len(self.produced_terms)

    def to_data(self) -> dict[str, object]:
        return {
            "operation_id": self.operation_id,
            "operation_kind": self.operation_kind,
            "family_id": self.family_id,
            "required_terms": [row.to_data() for row in self.required_terms],
            "produced_terms": [row.to_data() for row in self.produced_terms],
            "authority": self.authority,
            "goal_pair": None if self.goal_pair is None else list(self.goal_pair),
            "source_cost": self.source_cost,
            "target_cost": self.target_cost,
        }


@dataclass(frozen=True, slots=True)
class TransportReadinessSpec:
    """One signed open arrow plus its lawful zero-boundary directions.

    The raw Plan-15 ``3 -> 1`` presentation has nonzero relative boundary and
    is therefore *not* a decomposition equality.  Executability is delegated
    only to frozen 516-registry relative-exchange directions whose provenance
    names this transport.
    """

    transport_id: str
    lift_id: str
    source_terms: tuple[TermWitness, ...]
    target_terms: tuple[TermWitness, ...]
    boundary_entries: SparseEntries
    goal_pair: tuple[int, int]
    registered_direction_ids: tuple[str, ...]
    registry_object: object = field(default=None, compare=False, repr=False)

    def __post_init__(self) -> None:
        source = _canonical_witnesses(self.source_terms)
        target = _canonical_witnesses(self.target_terms)
        _require(
            _valid_id(self.transport_id) and _valid_id(self.lift_id)
            and source == self.source_terms and target == self.target_terms
            and add_sparse(term_sum(target), negate_sparse(term_sum(source)))
            == self.boundary_entries
            and bool(self.boundary_entries)
            and len(self.goal_pair) == 2 and self.goal_pair[0] < self.goal_pair[1]
            and self.registered_direction_ids
            == tuple(sorted(set(self.registered_direction_ids)))
            and all(_valid_id(row) for row in self.registered_direction_ids),
            "transport readiness spec lost its signed boundary or registry binding",
        )

    def to_data(self) -> dict[str, object]:
        return {
            "transport_id": self.transport_id,
            "lift_id": self.lift_id,
            "source_terms": [row.to_data() for row in self.source_terms],
            "target_terms": [row.to_data() for row in self.target_terms],
            "boundary_entries": [list(row) for row in self.boundary_entries],
            "goal_pair": list(self.goal_pair),
            "registered_direction_ids": list(self.registered_direction_ids),
            "raw_arrow_is_zero_boundary": False,
            "raw_arrow_promoted_to_equality": False,
        }


@dataclass(frozen=True, slots=True)
class PortFoundation:
    """The complete frozen relation/macro/transport alphabet."""

    relations: tuple[LiteralOperation, ...]
    active_macros: tuple[LiteralOperation, ...]
    terminal_shelf: tuple[LiteralOperation, ...]
    inactive_macro_ids: tuple[str, ...]
    transports: tuple[TransportReadinessSpec, ...]
    relation_order_sha256: str
    relation_payload_sha256: str
    active_macro_order_sha256: str
    terminal_shelf_order_sha256: str
    terminal_shelf_payload_sha256: str
    inactive_macro_order_sha256: str
    inactive_macro_payload_sha256: str
    transport_order_sha256: str
    transport_payload_sha256: str
    foundation_sha256: str

    def __post_init__(self) -> None:
        _require(
            len(self.relations) == EXPECTED_RELATION_COUNT
            and len(self.active_macros) == EXPECTED_ACTIVE_MACRO_COUNT
            and len(self.terminal_shelf) == EXPECTED_TERMINAL_SHELF_COUNT
            and len(self.inactive_macro_ids) == EXPECTED_INACTIVE_MACRO_COUNT
            and len(self.transports) == EXPECTED_TRANSPORT_COUNT,
            "Plan-20 operation shelf population changed",
        )
        for rows in (self.relations, self.active_macros,
                     self.terminal_shelf):
            _require(
                tuple(row.operation_id for row in rows)
                == tuple(sorted({row.operation_id for row in rows})),
                "operation shelf IDs are duplicated or unordered",
            )
        _require(
            tuple(row.transport_id for row in self.transports)
            == tuple(sorted({row.transport_id for row in self.transports})),
            "transport readiness IDs are duplicated or unordered",
        )
        relation_ids = {row.operation_id for row in self.relations}
        _require(
            all(set(row.registered_direction_ids) <= relation_ids
                and row.boundary_entries for row in self.transports),
            "transport readiness escaped its exact relative-exchange registry",
        )
        active = {row.operation_id for row in self.active_macros}
        shelf = {row.operation_id for row in self.terminal_shelf}
        _require(
            active < shelf
            and self.inactive_macro_ids == tuple(sorted(shelf - active))
            and all(_valid_id(row) for row in self.inactive_macro_ids),
            "inactive 39-row terminal shelf is not the exact complement",
        )
        _require(
            self.inactive_macro_order_sha256
            == EXPECTED_INACTIVE_MACRO_ORDER_SHA256
            and self.inactive_macro_payload_sha256
            == EXPECTED_INACTIVE_MACRO_PAYLOAD_SHA256
            and tuple(sorted(Counter(
                len(row.registered_direction_ids) for row in self.transports
            ).items())) == EXPECTED_TRANSPORT_DIRECTION_HISTOGRAM,
            "inactive shelf or certified transport-direction census changed",
        )
        _require(
            self.foundation_sha256 == stable_digest(self._payload()),
            "Plan-20 operation shelf digest is stale",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan20_port_foundation_v1",
            "relation_count": len(self.relations),
            "relation_order_sha256": self.relation_order_sha256,
            "relation_payload_sha256": self.relation_payload_sha256,
            "active_macro_count": len(self.active_macros),
            "active_macro_order_sha256": self.active_macro_order_sha256,
            "terminal_shelf_count": len(self.terminal_shelf),
            "terminal_shelf_order_sha256": self.terminal_shelf_order_sha256,
            "terminal_shelf_payload_sha256": self.terminal_shelf_payload_sha256,
            "inactive_macro_count": len(self.inactive_macro_ids),
            "inactive_macro_order_sha256": self.inactive_macro_order_sha256,
            "inactive_macro_payload_sha256": self.inactive_macro_payload_sha256,
            "transport_count": len(self.transports),
            "transport_with_registered_direction_count": sum(
                bool(row.registered_direction_ids) for row in self.transports
            ),
            "registered_transport_direction_count": sum(
                len(row.registered_direction_ids) for row in self.transports
            ),
            "transport_direction_histogram": dict(sorted(Counter(
                len(row.registered_direction_ids) for row in self.transports
            ).items())),
            "transport_order_sha256": self.transport_order_sha256,
            "transport_payload_sha256": self.transport_payload_sha256,
            "reverse_terminal_macros_added": 0,
            "companion_annotations_promoted": 0,
        }

    def to_data(self, *, include_inactive_ids: bool = True) -> dict[str, object]:
        result = {**self._payload(), "foundation_sha256": self.foundation_sha256}
        result["inactive_macro_ids"] = (
            list(self.inactive_macro_ids) if include_inactive_ids else []
        )
        return result


def _relation_operation(row: object) -> LiteralOperation:
    return LiteralOperation(
        getattr(row, "directed_id"), "directed_relation",
        getattr(row, "relation_id"), tuple(getattr(row, "required_terms")),
        tuple(getattr(row, "produced_terms")),
        "frozen_516_directed_exact_relation", None, row,
    )


def _macro_operation(macro: ExactTerminalMacro) -> LiteralOperation:
    return LiteralOperation(
        macro.terminal_id, "forward_terminal_macro", macro.terminal_id,
        (macro.seed_term,), macro.endpoint_terms,
        "direct_coordinate_forward_equality", macro.goal_pair, macro,
    )


def _transport_spec(
    row: object, registered_direction_ids: Sequence[str],
) -> TransportReadinessSpec:
    required = _canonical_witnesses(
        _presentation_witness(term) for term in getattr(row, "source_terms")
    )
    produced = _canonical_witnesses(
        _presentation_witness(term) for term in getattr(row, "target_terms")
    )
    return TransportReadinessSpec(
        getattr(row, "transport_id"), getattr(row, "lift_id"),
        required, produced, tuple(getattr(row, "boundary_entries")),
        tuple(getattr(row, "goal_pair")),
        tuple(sorted(set(registered_direction_ids))), row,
    )


@lru_cache(maxsize=1)
def compile_port_foundation() -> PortFoundation:
    """Rebuild and bind the exact finite Plan-20 operation shelves."""

    from u3_plan15_signing import regenerated_junction_transports
    from u3_plan18_terminals import compile_terminal_atlas
    from u3_plan19_demands import compile_context_demands

    atlas = compile_terminal_atlas()
    relation_objects = tuple(sorted(
        atlas.directed_relations, key=lambda row: row.directed_id,
    ))
    relations = tuple(_relation_operation(row) for row in relation_objects)

    active_objects = tuple(sorted(
        compile_context_demands().macros, key=lambda row: row.terminal_id,
    ))
    active = tuple(_macro_operation(row) for row in active_objects)
    shelf_macros = tuple(sorted(
        (ExactTerminalMacro.from_terminal(row) for row in atlas.terminals),
        key=lambda row: row.terminal_id,
    ))
    shelf = tuple(_macro_operation(row) for row in shelf_macros)
    active_ids = {row.operation_id for row in active}
    inactive_ids = tuple(row.operation_id for row in shelf
                         if row.operation_id not in active_ids)
    inactive_rows = tuple(row.to_data() for row in shelf
                          if row.operation_id in set(inactive_ids))

    transport_objects = tuple(sorted(
        regenerated_junction_transports(), key=lambda row: row.transport_id,
    ))
    # Relation provenance is quotient provenance: only six representative
    # transport IDs occur literally, while the relation rows are saturated by
    # H_root.  Transport the full signed presentation and resolve its acted
    # 96-row identity before attaching a registered direction.
    from plan15_records import relation_key
    from u3_plan17_orbits import (
        derive_root_stabilizer, symmetry_id, transform_exact_terms,
        transform_sparse,
    )

    def transport_signature(row: object) -> tuple[object, ...]:
        return (
            tuple(getattr(row, "goal_pair")),
            tuple(getattr(row, "boundary_entries")),
            relation_key(tuple(getattr(row, "terms"))),
        )

    transport_by_id = {row.transport_id: row for row in transport_objects}
    transport_by_signature = {
        transport_signature(row): row.transport_id for row in transport_objects
    }
    _require(len(transport_by_signature) == len(transport_objects),
             "signed transport presentation signature collision")
    actions = {symmetry_id(row): row for row in derive_root_stabilizer()}
    relative_by_transport: dict[str, set[str]] = defaultdict(set)
    for relation in relation_objects:
        base_ids = tuple(provenance.split(":", 2)[2]
                         for provenance in relation.provenance_ids
                         if provenance.startswith("open:transport:"))
        action_ids = tuple(provenance.split(":", 1)[1]
                           for provenance in relation.provenance_ids
                           if provenance.startswith("root-symmetry:"))
        for base_id in base_ids:
            _require(base_id in transport_by_id,
                     "relative relation names an unknown transport")
            base = transport_by_id[base_id]
            # A row without an action provenance is already in its literal
            # frame; otherwise every aggregated action image is a valid
            # certificate provenance for this same exact relation.
            if not action_ids:
                relative_by_transport[base_id].add(relation.directed_id)
                continue
            for action_id in action_ids:
                _require(action_id in actions,
                         "relative relation names an action outside H_root")
                action = actions[action_id]
                image_terms = transform_exact_terms(base.terms, action)
                image_goal = tuple(sorted(
                    action.cell_permutation()[cell] for cell in base.goal_pair
                ))
                image_boundary = transform_sparse(base.boundary_entries, action)
                target_id = transport_by_signature.get((
                    image_goal, image_boundary, relation_key(image_terms),
                ))
                _require(target_id is not None,
                         "acted relative provenance left the 96 transports")
                relative_by_transport[target_id].add(relation.directed_id)
    transports = tuple(_transport_spec(
        row, tuple(relative_by_transport.get(row.transport_id, ())),
    ) for row in transport_objects)

    def order_digest(rows: Sequence[object]) -> str:
        return stable_digest([
            getattr(row, "operation_id", getattr(row, "transport_id", None))
            for row in rows
        ])

    def payload_digest(rows: Sequence[object]) -> str:
        return stable_digest([row.to_data() for row in rows])

    fields = (
        relations, active, shelf, inactive_ids, transports,
        order_digest(relations), payload_digest(relations),
        order_digest(active), order_digest(shelf), payload_digest(shelf),
        stable_digest(list(inactive_ids)), stable_digest(list(inactive_rows)),
        order_digest(transports), payload_digest(transports),
    )
    payload = {
        "schema": "plan20_port_foundation_v1",
        "relation_count": len(relations),
        "relation_order_sha256": fields[5],
        "relation_payload_sha256": fields[6],
        "active_macro_count": len(active),
        "active_macro_order_sha256": fields[7],
        "terminal_shelf_count": len(shelf),
        "terminal_shelf_order_sha256": fields[8],
        "terminal_shelf_payload_sha256": fields[9],
        "inactive_macro_count": len(inactive_ids),
        "inactive_macro_order_sha256": fields[10],
        "inactive_macro_payload_sha256": fields[11],
        "transport_count": len(transports),
        "transport_with_registered_direction_count": sum(
            bool(row.registered_direction_ids) for row in transports
        ),
        "registered_transport_direction_count": sum(
            len(row.registered_direction_ids) for row in transports
        ),
        "transport_direction_histogram": dict(sorted(Counter(
            len(row.registered_direction_ids) for row in transports
        ).items())),
        "transport_order_sha256": fields[12],
        "transport_payload_sha256": fields[13],
        "reverse_terminal_macros_added": 0,
        "companion_annotations_promoted": 0,
    }
    return PortFoundation(*fields, stable_digest(payload))


@dataclass(frozen=True, slots=True)
class StateView:
    source_future_id: str
    source_state_id: str
    core_id: str
    lane: str
    goal_pairs: tuple[tuple[int, int], ...]
    boundary_entries: SparseEntries
    terms: tuple[TaggedTerm, ...]
    peak_weight: int
    profile: DefectProfile
    trace_sha256: str
    coordinate_state: object = field(compare=False, repr=False)

    @property
    def weight(self) -> int:
        return len(self.terms)


def _state_view(state: object) -> StateView:
    terms = tuple(getattr(state, "terms", ()))
    _require(
        terms and all(type(row) is TaggedTerm for row in terms)
        and terms == tuple(sorted(terms, key=lambda row: row.term_key))
        and len({row.term_key for row in terms}) == len(terms)
        and len({row.witness.column for row in terms}) == len(terms),
        "effect census input is not a canonical exact coordinate state",
    )
    boundary = tuple(getattr(state, "boundary_entries", ()))
    profile = defect_profile(terms, boundary_entries=boundary)
    compact = getattr(state, "defect", None)
    if compact is not None:
        _require(
            tuple(getattr(compact, "v_cells")) == profile.v_cells
            and tuple(getattr(compact, "u0_cells")) == profile.u0_cells
            and tuple(getattr(compact, "u1_cells")) == profile.u1_cells,
            "state compact defect disagrees with the complete 729-cell trace",
        )
    future_id = getattr(state, "future_id", None)
    state_id = getattr(state, "state_id", future_id)
    _require(_valid_id(future_id) and _valid_id(state_id),
             "effect census state has no exact identity")
    goal_pairs = tuple(getattr(state, "goal_pairs", ()))
    return StateView(
        future_id, state_id, str(getattr(state, "core_id")),
        str(getattr(state, "lane")), goal_pairs, boundary, terms,
        int(getattr(state, "peak_weight")), profile,
        _profile_trace_sha256(profile), state,
    )


@dataclass(frozen=True, slots=True)
class CellEffectTrace:
    """All 729 incidence/flexible/nonlinear changes for one equality."""

    operation_id: str
    incidence_delta: tuple[int, ...]
    flexible_delta: tuple[int, ...]
    nonlinear_residual_delta: tuple[Fraction, ...]
    trace_id: str

    def __post_init__(self) -> None:
        _require(
            _valid_id(self.operation_id)
            and len(self.incidence_delta) == 729
            and len(self.flexible_delta) == 729
            and len(self.nonlinear_residual_delta) == 729
            and all(type(row) is int for row in self.incidence_delta)
            and all(type(row) is int for row in self.flexible_delta)
            and all(type(row) is Fraction for row in self.nonlinear_residual_delta)
            and self.trace_id == stable_digest(self._payload()),
            "cell-effect trace is incomplete or stale",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan20_729_cell_effect_trace_v1",
            "operation_id": self.operation_id,
            "incidence_delta": list(self.incidence_delta),
            "flexible_delta": list(self.flexible_delta),
            "nonlinear_residual_delta": [
                _fraction_data(row) for row in self.nonlinear_residual_delta
            ],
        }

    def to_data(self, *, include_entries: bool = False) -> dict[str, object]:
        data: dict[str, object] = {
            "operation_id": self.operation_id,
            "trace_id": self.trace_id,
            "cell_count": 729,
            "nonzero_incidence_cells": sum(bool(row) for row in self.incidence_delta),
            "nonzero_flexible_cells": sum(bool(row) for row in self.flexible_delta),
            "nonzero_residual_cells": sum(
                bool(row) for row in self.nonlinear_residual_delta
            ),
        }
        if include_entries:
            data.update(self._payload())
        return data


@lru_cache(maxsize=1_024)
def _cell_effect_trace(operation: LiteralOperation) -> CellEffectTrace:
    """Return the raw, pre-normalization footprint of one literal equality."""
    records = compile_columns()
    incidence = [0] * 729
    flexible = [0] * 729
    residual = [Fraction(0)] * 729
    for sign, rows in ((-1, operation.required_terms),
                       (1, operation.produced_terms)):
        for witness in rows:
            record = records[witness.column]
            for cell in record.box_cells:
                incidence[cell] += sign
                if witness.flexible:
                    flexible[cell] += sign
            if not witness.flexible:
                # residual = target - nonlinear sum
                for cell, coefficient in witness.entries:
                    residual[cell] -= sign * Fraction(coefficient)
    payload = {
        "schema": "plan20_729_cell_effect_trace_v1",
        "operation_id": operation.operation_id,
        "incidence_delta": incidence,
        "flexible_delta": flexible,
        "nonlinear_residual_delta": [_fraction_data(row) for row in residual],
    }
    return CellEffectTrace(
        operation.operation_id, tuple(incidence), tuple(flexible),
        tuple(residual), stable_digest(payload),
    )


def _normalized_cell_effect_trace(
    operation: LiteralOperation, source: DefectProfile,
    result: DefectProfile,
) -> CellEffectTrace:
    """Return the authoritative post-normalization ``result - source`` trace.

    A produced term may cancel an inverse term already present in the source.
    In that case the raw operation footprint omits the removal of that live
    inverse.  The incidence attached to an executable effect must therefore
    be the actual normalized difference, while ``ExactEffectRow`` separately
    retains the literal cancellation pairs.
    """

    incidence = tuple(new - old for old, new in zip(
        source.incidence_multiplicities, result.incidence_multiplicities,
    ))
    flexible = tuple(new - old for old, new in zip(
        source.flexible_multiplicities, result.flexible_multiplicities,
    ))
    residual = tuple(new - old for old, new in zip(
        source.nonlinear_residuals, result.nonlinear_residuals,
    ))
    payload = {
        "schema": "plan20_729_cell_effect_trace_v1",
        "operation_id": operation.operation_id,
        "incidence_delta": list(incidence),
        "flexible_delta": list(flexible),
        "nonlinear_residual_delta": [_fraction_data(row) for row in residual],
    }
    return CellEffectTrace(
        operation.operation_id, incidence, flexible, residual,
        stable_digest(payload),
    )


@dataclass(frozen=True, slots=True)
class LiteralPostState:
    source_future_id: str
    result_future_id: str
    terms: tuple[TaggedTerm, ...]
    boundary_entries: SparseEntries
    peak_weight: int
    profile: DefectProfile
    trace_sha256: str
    coordinate_result: object | None = field(default=None, compare=False, repr=False)


@dataclass(frozen=True, slots=True)
class ExactEffectRow:
    incidence_id: str
    source_future_id: str
    result_future_id: str
    operation_id: str
    operation_kind: str
    family_id: str
    effect_trace_id: str
    source_trace_sha256: str
    result_trace_sha256: str
    owner_assignment: tuple[tuple[TermKey, tuple[str, ...]], ...]
    consumed_terms: tuple[TermKey, ...]
    produced_terms: tuple[TermKey, ...]
    source_v_cells: tuple[int, ...]
    result_v_cells: tuple[int, ...]
    repaired_v_cells: tuple[int, ...]
    damaged_v_cells: tuple[int, ...]
    source_u0_cells: tuple[int, ...]
    result_u0_cells: tuple[int, ...]
    repaired_u0_cells: tuple[int, ...]
    damaged_u0_cells: tuple[int, ...]
    source_u1_cells: tuple[int, ...]
    result_u1_cells: tuple[int, ...]
    repaired_u1_cells: tuple[int, ...]
    damaged_u1_cells: tuple[int, ...]
    source_weight: int
    result_weight: int
    peak_weight: int
    canceled_pairs: tuple[tuple[TermKey, TermKey], ...]
    poststate: LiteralPostState = field(compare=False, repr=False)
    source_profile: DefectProfile = field(compare=False, repr=False)
    cell_trace: CellEffectTrace = field(compare=False, repr=False)

    @property
    def eligible(self) -> bool:
        return bool(self.repaired_v_cells)

    @property
    def net_saving(self) -> int:
        return self.source_weight - self.result_weight

    @property
    def rank_prefix(self) -> tuple[int, int, int, int, int, int, int]:
        return (
            len(self.result_v_cells), len(self.result_u0_cells),
            len(self.result_u1_cells), self.result_weight, self.peak_weight,
            len(self.damaged_v_cells), -len(self.repaired_v_cells),
        )

    def to_data(self, *, include_terms: bool = False) -> dict[str, object]:
        data: dict[str, object] = {
            "incidence_id": self.incidence_id,
            "source_future_id": self.source_future_id,
            "result_future_id": self.result_future_id,
            "operation_id": self.operation_id,
            "operation_kind": self.operation_kind,
            "family_id": self.family_id,
            "effect_trace_id": self.effect_trace_id,
            "source_trace_sha256": self.source_trace_sha256,
            "result_trace_sha256": self.result_trace_sha256,
            "source_V": list(self.source_v_cells),
            "result_V": list(self.result_v_cells),
            "repaired_V": list(self.repaired_v_cells),
            "damaged_V": list(self.damaged_v_cells),
            "source_U0": list(self.source_u0_cells),
            "result_U0": list(self.result_u0_cells),
            "repaired_U0": list(self.repaired_u0_cells),
            "damaged_U0": list(self.damaged_u0_cells),
            "source_U1": list(self.source_u1_cells),
            "result_U1": list(self.result_u1_cells),
            "repaired_U1": list(self.repaired_u1_cells),
            "damaged_U1": list(self.damaged_u1_cells),
            "source_weight": self.source_weight,
            "result_weight": self.result_weight,
            "peak_weight": self.peak_weight,
            "net_saving": self.net_saving,
            "cancellation_pair_count": len(self.canceled_pairs),
            "eligible": self.eligible,
        }
        if include_terms:
            data["owner_assignment"] = [
                [_term_data(key), list(owners)]
                for key, owners in self.owner_assignment
            ]
            data["consumed_terms"] = [_term_data(row) for row in self.consumed_terms]
            data["produced_terms"] = [_term_data(row) for row in self.produced_terms]
            data["canceled_pairs"] = [
                [_term_data(left), _term_data(right)]
                for left, right in self.canceled_pairs
            ]
        return data

    def as_record(self) -> object:
        """Return the strict Plan-20 interchange row for this live effect."""

        from plan20_records import ExactEffectRow as InterchangeEffect

        source = self.poststate.profile
        # The rich executable row retains both profiles and the deduplicated
        # cell trace; the interchange row expands those references literally.
        source_profile = self.source_profile
        trace = self.cell_trace
        source_flexible = stable_digest(list(
            source_profile.flexible_multiplicities
        ))
        result_flexible = stable_digest(list(
            source.flexible_multiplicities
        ))
        source_nonlinear = stable_digest([
            _fraction_data(row) for row in source_profile.nonlinear_residuals
        ])
        result_nonlinear = stable_digest([
            _fraction_data(row) for row in source.nonlinear_residuals
        ])
        return InterchangeEffect(
            self.source_future_id, self.result_future_id, self.operation_id,
            source_profile.incidence_multiplicities, trace.incidence_delta,
            source.incidence_multiplicities,
            self.source_v_cells, self.result_v_cells,
            self.source_u0_cells, self.result_u0_cells,
            self.source_u1_cells, self.result_u1_cells,
            self.repaired_v_cells, self.damaged_v_cells,
            source_flexible, result_flexible,
            source_nonlinear, result_nonlinear,
            self.source_weight, self.result_weight, self.peak_weight,
            len(self.canceled_pairs), (),
            "inverse_cancelled" if self.canceled_pairs else "none",
            True, True,
        )


def _future_id(view: StateView, terms: Sequence[TaggedTerm]) -> str:
    return stable_digest({
        "schema": "plan19_algebraic_future_state_v1",
        "core": view.core_id,
        "lane": view.lane,
        "goal_pairs": [list(row) for row in view.goal_pairs],
        "boundary": [list(row) for row in view.boundary_entries],
        "terms": [[row.witness.term_sha256, list(row.owners)] for row in terms],
        "sealed_anchor": list(sorted(fixed_anchor().indices)),
    })


def _profile_difference(
    old: Sequence[int], new: Sequence[int],
) -> tuple[tuple[int, ...], tuple[int, ...]]:
    return tuple(sorted(set(old) - set(new))), tuple(sorted(set(new) - set(old)))


def _cross_check_registered_application(
    view: StateView, operation: LiteralOperation,
    owners: Mapping[TermKey, Sequence[str]], generic_terms: tuple[TaggedTerm, ...],
    maximum_weight: int,
) -> tuple[object | None, str]:
    """Use the Plan-19 public operation when the kind has one."""

    # Import locally to keep the foundation compiler independent of the
    # coordinate campaign and to allow small synthetic exact-state tests.
    from u3_plan19_context import CoordinateState

    if type(view.coordinate_state) is not CoordinateState:
        return None, "generic_exact_replay_only"
    if operation.operation_kind == "directed_relation":
        from u3_plan19_context import apply_named_relation
        result, reason = apply_named_relation(
            view.coordinate_state, operation.registry_object,
            expected_required_owners=owners,
            maximum_weight=maximum_weight,
        )
    elif operation.operation_kind == "forward_terminal_macro":
        from u3_plan19_context import apply_direct_macros
        result, reason = apply_direct_macros(
            view.coordinate_state, (operation.registry_object,),
            maximum_weight=maximum_weight,
        )
    else:
        return None, "generic_exact_replay_only"
    if reason != "applied" or result is None:
        return None, reason
    _require(
        tuple((row.witness, row.owners) for row in getattr(result, "terms"))
        == tuple((row.witness, row.owners) for row in generic_terms),
             "registered and generic exact result presentations differ")
    return result, "applied"


def apply_literal_operation(
    state: object | StateView, operation: LiteralOperation, *,
    maximum_weight: int = 32,
) -> tuple[ExactEffectRow | None, str]:
    """Apply one exact forward operation and recompute every defect cell."""

    view = state if type(state) is StateView else _state_view(state)
    _require(type(operation) is LiteralOperation
             and type(maximum_weight) is int and maximum_weight >= 0,
             "literal application input is malformed")
    if (operation.goal_pair is not None
            and operation.operation_kind == "signed_transport"
            and operation.goal_pair not in view.goal_pairs):
        return None, "goal_binding_mismatch"
    live = {row.term_key: row for row in view.terms}
    required_keys = tuple(row.term_key for row in operation.required_terms)
    present = sum(key in live for key in required_keys)
    if present != len(required_keys):
        return None, ("required_exact_source_absent" if not present
                      else "required_exact_source_partial")
    selected = tuple(live[key] for key in required_keys)
    if any(row.witness != witness
           for row, witness in zip(selected, operation.required_terms)):
        return None, "required_exact_source_signing_mismatch"
    anchor = set(fixed_anchor().indices)
    if any(row.witness.column in anchor for row in selected):
        return None, "sealed_anchor_consumption"
    inherited = tuple(sorted({owner for row in selected for owner in row.owners}))
    if not inherited:
        return None, "tagged_owner_assignment_empty"
    owners = tuple((key, live[key].owners) for key in required_keys)
    remaining = tuple(row for row in view.terms
                      if row.term_key not in set(required_keys))
    produced = tuple(TaggedTerm(
        witness, inherited, f"plan20:{operation.operation_kind}:{operation.operation_id}",
    ) for witness in operation.produced_terms)
    pre_weight = len(remaining) + len(produced)
    peak = max(view.peak_weight, pre_weight)
    if peak > maximum_weight:
        return None, "positive_expansion_frontier"
    try:
        normalized, canceled, _, _ = _normalize_with_cancellation(
            remaining + produced, anchor_columns=anchor,
        )
    except ValueError as exc:
        return None, str(exc)
    if add_sparse(term_sum(tuple(row.witness for row in normalized)),
                  negate_sparse(term_sum(tuple(row.witness for row in view.terms)))):
        return None, "open_tensor_boundary_changed"
    old_anchor = {row.witness.column: row.witness for row in view.terms
                  if row.witness.column in anchor}
    new_anchor = {row.witness.column: row.witness for row in normalized
                  if row.witness.column in anchor}
    if old_anchor != new_anchor:
        return None, "sealed_anchor_changed"

    result_profile = defect_profile(
        normalized, boundary_entries=view.boundary_entries,
    )
    trace = _normalized_cell_effect_trace(
        operation, view.profile, result_profile,
    )
    _require(
        tuple(old + delta for old, delta in zip(
            view.profile.incidence_multiplicities, trace.incidence_delta,
        )) == result_profile.incidence_multiplicities
        and tuple(old + delta for old, delta in zip(
            view.profile.flexible_multiplicities, trace.flexible_delta,
        )) == result_profile.flexible_multiplicities
        and tuple(old + delta for old, delta in zip(
            view.profile.nonlinear_residuals,
            trace.nonlinear_residual_delta,
        )) == result_profile.nonlinear_residuals,
        "predicted 729-cell effect differs from reconstructed poststate",
    )
    registered, registered_reason = _cross_check_registered_application(
        view, operation, dict(owners), normalized, maximum_weight,
    )
    if (operation.operation_kind in {"directed_relation", "forward_terminal_macro"}
            and registered_reason != "applied"):
        return None, registered_reason
    result_id = (_future_id(view, normalized) if registered is None
                 else getattr(registered, "future_id"))
    _require(result_id == _future_id(view, normalized),
             "registered result future identity changed")
    result_trace = _profile_trace_sha256(result_profile)
    repaired_v, damaged_v = _profile_difference(
        view.profile.v_cells, result_profile.v_cells,
    )
    repaired_u0, damaged_u0 = _profile_difference(
        view.profile.u0_cells, result_profile.u0_cells,
    )
    repaired_u1, damaged_u1 = _profile_difference(
        view.profile.u1_cells, result_profile.u1_cells,
    )
    incidence_payload = {
        "schema": "plan20_exact_effect_incidence_v1",
        "source": view.source_future_id,
        "result": result_id,
        "operation": operation.operation_id,
        "owners": [[_term_data(key), list(values)] for key, values in owners],
        "effect_trace": trace.trace_id,
    }
    poststate = LiteralPostState(
        view.source_future_id, result_id, normalized, view.boundary_entries,
        peak, result_profile, result_trace, registered,
    )
    return ExactEffectRow(
        stable_digest(incidence_payload), view.source_future_id, result_id,
        operation.operation_id, operation.operation_kind, operation.family_id,
        trace.trace_id, view.trace_sha256, result_trace, owners,
        required_keys, tuple(row.term_key for row in operation.produced_terms),
        view.profile.v_cells, result_profile.v_cells, repaired_v, damaged_v,
        view.profile.u0_cells, result_profile.u0_cells,
        repaired_u0, damaged_u0,
        view.profile.u1_cells, result_profile.u1_cells,
        repaired_u1, damaged_u1,
        view.weight, len(normalized), peak, canceled, poststate,
        view.profile, trace,
    ), "applied"


def _box_hits(keys: Sequence[TermKey], cells: Sequence[int]) -> tuple[int, ...]:
    records = compile_columns()
    wanted = set(cells)
    return tuple(sorted({cell for key in keys
                         for cell in records[key[0]].box_cells if cell in wanted}))


@lru_cache(maxsize=1)
def _companion_index() -> Mapping[TermKey, tuple[TermKey, ...]]:
    from u3_plan15_signing import regenerated_junction_transports
    from u3_plan17_factorizations import transport_companion_index
    return transport_companion_index(regenerated_junction_transports())


@dataclass(frozen=True, slots=True)
class PortDisposition:
    source_future_id: str
    scope: str
    operation_id: str
    operation_kind: str
    disposition: str
    present_source_count: int
    required_source_count: int
    missing_source_terms: tuple[TermKey, ...]
    support_shadow_v_cells: tuple[int, ...]
    companion_terms: tuple[TermKey, ...]
    companion_v_hit_cells: tuple[int, ...]
    exact_effect_id: str | None
    related_effect_ids: tuple[str, ...]
    ready_direction_ids: tuple[str, ...]
    disposition_id: str

    def __post_init__(self) -> None:
        _require(
            _valid_id(self.source_future_id) and self.scope in {"tied", "ancestry"}
            and _valid_id(self.operation_id)
            and self.operation_kind in {
                "directed_relation", "forward_terminal_macro", "signed_transport",
                "tier1_producer_transport_composite",
            }
            and type(self.disposition) is str and self.disposition
            and 0 <= self.present_source_count <= self.required_source_count
            and (self.required_source_count >= 1
                 or (self.operation_kind == "signed_transport"
                     and self.disposition
                     == "transport_direction_unregistered"
                     and self.required_source_count == 0))
            and self.missing_source_terms == tuple(sorted(set(self.missing_source_terms)))
            and self.support_shadow_v_cells
            == tuple(sorted(set(self.support_shadow_v_cells)))
            and self.companion_terms == tuple(sorted(set(self.companion_terms)))
            and self.companion_v_hit_cells
            == tuple(sorted(set(self.companion_v_hit_cells)))
            and (self.exact_effect_id is None or _valid_id(self.exact_effect_id))
            and self.related_effect_ids
            == tuple(sorted(set(self.related_effect_ids)))
            and all(_valid_id(row) for row in self.related_effect_ids)
            and self.ready_direction_ids
            == tuple(sorted(set(self.ready_direction_ids)))
            and all(_valid_id(row) for row in self.ready_direction_ids)
            and ((self.exact_effect_id is None and not self.related_effect_ids)
                 or self.exact_effect_id in self.related_effect_ids)
            and self.disposition_id == stable_digest(self._payload()),
            "port disposition is malformed or stale",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan20_port_disposition_v1",
            "source": self.source_future_id,
            "scope": self.scope,
            "operation": self.operation_id,
            "kind": self.operation_kind,
            "disposition": self.disposition,
            "present_source_count": self.present_source_count,
            "required_source_count": self.required_source_count,
            "missing": [_term_data(row) for row in self.missing_source_terms],
            "support_shadow_V": list(self.support_shadow_v_cells),
            "diagnostic_raw_companions": [
                _term_data(row) for row in self.companion_terms
            ],
            "diagnostic_raw_companion_V_hits": list(
                self.companion_v_hit_cells
            ),
            "exact_effect_id": self.exact_effect_id,
            "related_effect_ids": list(self.related_effect_ids),
            "ready_direction_ids": list(self.ready_direction_ids),
        }

    def to_data(self, *, include_terms: bool = False) -> dict[str, object]:
        data = {
            "disposition_id": self.disposition_id,
            "source_future_id": self.source_future_id,
            "scope": self.scope,
            "operation_id": self.operation_id,
            "operation_kind": self.operation_kind,
            "disposition": self.disposition,
            "present_source_count": self.present_source_count,
            "required_source_count": self.required_source_count,
            "missing_source_count": len(self.missing_source_terms),
            "support_shadow_V": list(self.support_shadow_v_cells),
            "diagnostic_raw_companion_count": len(self.companion_terms),
            "diagnostic_raw_companion_V_hits": list(
                self.companion_v_hit_cells
            ),
            "exact_effect_id": self.exact_effect_id,
            "related_effect_ids": list(self.related_effect_ids),
            "ready_direction_ids": list(self.ready_direction_ids),
        }
        if include_terms:
            data["missing_source_terms"] = [
                _term_data(row) for row in self.missing_source_terms
            ]
            data["diagnostic_raw_companion_terms"] = [
                _term_data(row) for row in self.companion_terms
            ]
        return data


def _operation_disposition(
    view: StateView, scope: str, operation: LiteralOperation,
) -> tuple[PortDisposition, ExactEffectRow | None]:
    live = {row.term_key: row for row in view.terms}
    required = tuple(row.term_key for row in operation.required_terms)
    present = tuple(key for key in required if key in live)
    missing = tuple(sorted(set(required) - set(present)))
    shadow = _box_hits(required, view.profile.v_cells)
    companions: tuple[TermKey, ...] = ()
    if operation.operation_kind == "directed_relation":
        companions = tuple(sorted({
            companion
            for produced in operation.produced_terms
            for companion in _companion_index().get(produced.term_key, ())
        }))
    companion_hits = _box_hits(companions, view.profile.v_cells)
    effect = None
    if len(present) == len(required):
        effect, reason = apply_literal_operation(view, operation)
        if effect is None:
            disposition = (
                "collision_or_owner_conflict" if operation.operation_kind
                == "signed_transport" else "full_but_invalid:" + reason
            )
        elif (operation.operation_kind == "signed_transport"
              and effect.result_v_cells == effect.source_v_cells):
            disposition = "defect_inert_exact_application"
        else:
            disposition = "exact_applied"
    elif present:
        if operation.operation_kind == "signed_transport":
            disposition = ("one_companion_hole" if len(missing) == 1
                           else "multiple_exact_source_holes")
        else:
            disposition = "partial"
    elif shadow:
        disposition = "support_shadow_only"
    else:
        disposition = "absent"
    payload = {
        "schema": "plan20_port_disposition_v1",
        "source": view.source_future_id,
        "scope": scope,
        "operation": operation.operation_id,
        "kind": operation.operation_kind,
        "disposition": disposition,
        "present_source_count": len(present),
        "required_source_count": len(required),
        "missing": [_term_data(row) for row in missing],
        "support_shadow_V": list(shadow),
        "diagnostic_raw_companions": [
            _term_data(row) for row in companions
        ],
        "diagnostic_raw_companion_V_hits": list(companion_hits),
        "exact_effect_id": None if effect is None else effect.incidence_id,
        "related_effect_ids": ([] if effect is None else [effect.incidence_id]),
        "ready_direction_ids": [],
    }
    return PortDisposition(
        view.source_future_id, scope, operation.operation_id,
        operation.operation_kind, disposition, len(present), len(required),
        missing, shadow, companions, companion_hits,
        None if effect is None else effect.incidence_id,
        () if effect is None else (effect.incidence_id,), (),
        stable_digest(payload),
    ), effect


def _transport_disposition(
    view: StateView, scope: str, spec: TransportReadinessSpec,
    relation_by_id: Mapping[str, LiteralOperation],
) -> tuple[PortDisposition, tuple[ExactEffectRow, ...]]:
    """Classify one open-arrow readiness row through registered directions."""

    live = {row.term_key for row in view.terms}
    raw_required = tuple(row.term_key for row in spec.source_terms)
    junction = tuple(row.term_key for row in spec.source_terms
                     if row.spatial_class == "junction")
    _require(len(junction) == 1,
             "transport readiness lost its unique junction source")
    companions = tuple(sorted(set(raw_required) - set(junction)))
    companion_hits = _box_hits(companions, view.profile.v_cells)

    ready_directions = []
    ready_effects = []
    direction_invalid = False
    direction_sources = []
    for direction_id in spec.registered_direction_ids:
        operation = relation_by_id[direction_id]
        required = tuple(row.term_key for row in operation.required_terms)
        present = tuple(key for key in required if key in live)
        missing = tuple(sorted(set(required) - set(present)))
        direction_sources.append((direction_id, required, present, missing))
        if spec.goal_pair in view.goal_pairs:
            if not missing:
                effect, reason = apply_literal_operation(view, operation)
                if effect is None:
                    direction_invalid = True
                else:
                    ready_directions.append(direction_id)
                    ready_effects.append(effect)

    # A transport is only a provenance/readiness group.  Its raw three-term
    # side is open and therefore cannot define the executable source count or
    # a producer hole.  Choose the smallest exact source gap among its frozen
    # registered zero-boundary directions for the aggregate diagnostic.
    preferred = min(
        direction_sources,
        key=lambda row: (len(row[3]), row[0]),
        default=None,
    )
    if preferred is None:
        present = ()
        missing = ()
        required = ()
        required_count = 0
    else:
        _, required, present, missing = preferred
        required_count = len(required)
    shadow = _box_hits(required, view.profile.v_cells)

    if not spec.registered_direction_ids:
        disposition = "transport_direction_unregistered"
    elif ready_effects:
        disposition = (
            "defect_inert_exact_application"
            if all(row.result_v_cells == row.source_v_cells
                   for row in ready_effects)
            else "exact_context_ready"
        )
    elif spec.goal_pair not in view.goal_pairs:
        disposition = "collision_or_owner_conflict"
    elif direction_invalid:
        disposition = "collision_or_owner_conflict"
    elif len(missing) == 1:
        disposition = "one_companion_hole"
    elif present:
        disposition = "multiple_exact_source_holes"
    elif shadow:
        disposition = "support_shadow_only"
    else:
        disposition = "absent"
    ready_effects_tuple = tuple(sorted(
        {row.incidence_id: row for row in ready_effects}.values(),
        key=lambda row: row.incidence_id,
    ))
    effect_ids = tuple(row.incidence_id for row in ready_effects_tuple)
    first_effect = None if not effect_ids else effect_ids[0]
    payload = {
        "schema": "plan20_port_disposition_v1",
        "source": view.source_future_id,
        "scope": scope,
        "operation": spec.transport_id,
        "kind": "signed_transport",
        "disposition": disposition,
        "present_source_count": len(present),
        "required_source_count": required_count,
        "missing": [_term_data(row) for row in missing],
        "support_shadow_V": list(shadow),
        "diagnostic_raw_companions": [
            _term_data(row) for row in companions
        ],
        "diagnostic_raw_companion_V_hits": list(companion_hits),
        "exact_effect_id": first_effect,
        "related_effect_ids": list(effect_ids),
        "ready_direction_ids": sorted(ready_directions),
    }
    return PortDisposition(
        view.source_future_id, scope, spec.transport_id, "signed_transport",
        disposition, len(present), required_count, missing, shadow,
        companions, companion_hits, first_effect, effect_ids,
        tuple(sorted(ready_directions)), stable_digest(payload),
    ), ready_effects_tuple


@dataclass(frozen=True, slots=True)
class TierOneCompositeDisposition:
    """One inactive-producer attempt against one registered source gap."""

    source_future_id: str
    scope: str
    transport_id: str
    transport_direction_id: str | None
    producer_id: str
    missing_transport_sources: tuple[TermKey, ...]
    missing_transport_v_hit_cells: tuple[int, ...]
    producer_missing_sources: tuple[TermKey, ...]
    producer_source_v_hit_cells: tuple[int, ...]
    disposition: str
    producer_effect_id: str | None
    transport_effect_id: str | None
    composite_effect_id: str | None
    disposition_id: str

    def __post_init__(self) -> None:
        _require(
            _valid_id(self.source_future_id) and self.scope in {"tied", "ancestry"}
            and _valid_id(self.transport_id)
            and (self.transport_direction_id is None
                 or _valid_id(self.transport_direction_id))
            and _valid_id(self.producer_id)
            and self.missing_transport_sources
            == tuple(sorted(set(self.missing_transport_sources)))
            and bool(self.missing_transport_sources)
            and self.missing_transport_v_hit_cells
            == tuple(sorted(set(self.missing_transport_v_hit_cells)))
            and self.producer_missing_sources
            == tuple(sorted(set(self.producer_missing_sources)))
            and self.producer_source_v_hit_cells
            == tuple(sorted(set(self.producer_source_v_hit_cells)))
            and self.disposition in {
                "producer_source_absent", "producer_source_shadow_only",
                "producer_invalid", "producer_does_not_supply_missing_source",
                "producer_output_cancelled",
                "producer_destroys_required_transport_source",
                "transport_goal_mismatch", "transport_owner_or_collision_failure",
                "transport_direction_unregistered", "exact_composite_applied",
            }
            and all(value is None or _valid_id(value) for value in (
                self.producer_effect_id, self.transport_effect_id,
                self.composite_effect_id,
            ))
            and self.disposition_id == stable_digest(self._payload()),
            "tier-1 composite disposition is malformed or stale",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan20_tier1_composite_disposition_v1",
            "source": self.source_future_id,
            "scope": self.scope,
            "transport": self.transport_id,
            "transport_direction": self.transport_direction_id,
            "producer": self.producer_id,
            "missing_transport_sources": [
                _term_data(row) for row in self.missing_transport_sources
            ],
            "missing_transport_V_hits": list(
                self.missing_transport_v_hit_cells
            ),
            "producer_missing_sources": [
                _term_data(row) for row in self.producer_missing_sources
            ],
            "producer_source_V_hits": list(
                self.producer_source_v_hit_cells
            ),
            "disposition": self.disposition,
            "producer_effect_id": self.producer_effect_id,
            "transport_effect_id": self.transport_effect_id,
            "composite_effect_id": self.composite_effect_id,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "disposition_id": self.disposition_id}


@dataclass(frozen=True, slots=True)
class TierOneCoverageSummary:
    """Static 39-producer coverage census for one registered source gap."""

    source_future_id: str
    scope: str
    transport_id: str
    transport_direction_id: str
    missing_transport_sources: tuple[TermKey, ...]
    missing_transport_v_hit_cells: tuple[int, ...]
    producer_shelf_count: int
    covering_producer_ids: tuple[str, ...]
    coverage_payload_sha256: str
    summary_id: str

    def __post_init__(self) -> None:
        _require(
            _valid_id(self.source_future_id) and self.scope in {"tied", "ancestry"}
            and _valid_id(self.transport_id)
            and _valid_id(self.transport_direction_id)
            and self.missing_transport_sources
            == tuple(sorted(set(self.missing_transport_sources)))
            and bool(self.missing_transport_sources)
            and self.missing_transport_v_hit_cells
            == tuple(sorted(set(self.missing_transport_v_hit_cells)))
            and self.producer_shelf_count == EXPECTED_INACTIVE_MACRO_COUNT
            and self.covering_producer_ids
            == tuple(sorted(set(self.covering_producer_ids)))
            and all(_valid_id(row) for row in self.covering_producer_ids)
            and _valid_id(self.coverage_payload_sha256)
            and self.summary_id == stable_digest(self._payload()),
            "tier-1 static coverage summary is malformed or stale",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan20_tier1_static_coverage_summary_v1",
            "source": self.source_future_id,
            "scope": self.scope,
            "transport": self.transport_id,
            "transport_direction": self.transport_direction_id,
            "missing_transport_sources": [
                _term_data(row) for row in self.missing_transport_sources
            ],
            "missing_transport_V_hits": list(
                self.missing_transport_v_hit_cells
            ),
            "producer_shelf_count": self.producer_shelf_count,
            "covering_producer_ids": list(self.covering_producer_ids),
            "coverage_payload_sha256": self.coverage_payload_sha256,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "summary_id": self.summary_id}


def _post_view(parent: StateView, poststate: LiteralPostState) -> StateView:
    coordinate = (poststate.coordinate_result if poststate.coordinate_result is not None
                  else poststate)
    state_id = getattr(coordinate, "state_id", poststate.result_future_id)
    return StateView(
        poststate.result_future_id, state_id, parent.core_id, parent.lane,
        parent.goal_pairs, parent.boundary_entries, poststate.terms,
        poststate.peak_weight, poststate.profile, poststate.trace_sha256,
        coordinate,
    )


def _compose_tier1_effect(
    source: StateView, producer: LiteralOperation,
    transport: LiteralOperation, producer_effect: ExactEffectRow,
    transport_effect: ExactEffectRow,
) -> tuple[ExactEffectRow, CellEffectTrace]:
    """Bind the sequential producer/consumer equality without flattening it."""

    operation_id = stable_digest({
        "schema": "plan20_tier1_composite_operation_v1",
        "producer": producer.operation_id,
        "transport": transport.operation_id,
        "missing_source_supplied": True,
    })
    family_id = stable_digest({
        "schema": "plan20_tier1_composite_family_v1",
        "producer_family": producer.family_id,
        "transport_family": transport.family_id,
    })
    producer_trace = producer_effect.cell_trace
    transport_trace = transport_effect.cell_trace
    incidence = tuple(a + b for a, b in zip(
        producer_trace.incidence_delta, transport_trace.incidence_delta,
    ))
    flexible = tuple(a + b for a, b in zip(
        producer_trace.flexible_delta, transport_trace.flexible_delta,
    ))
    residual = tuple(a + b for a, b in zip(
        producer_trace.nonlinear_residual_delta,
        transport_trace.nonlinear_residual_delta,
    ))
    trace_payload = {
        "schema": "plan20_729_cell_effect_trace_v1",
        "operation_id": operation_id,
        "incidence_delta": list(incidence),
        "flexible_delta": list(flexible),
        "nonlinear_residual_delta": [_fraction_data(row) for row in residual],
    }
    trace = CellEffectTrace(
        operation_id, incidence, flexible, residual, stable_digest(trace_payload),
    )
    final = transport_effect.poststate
    _require(
        tuple(a + b for a, b in zip(
            source.profile.incidence_multiplicities, incidence,
        )) == final.profile.incidence_multiplicities
        and tuple(a + b for a, b in zip(
            source.profile.flexible_multiplicities, flexible,
        )) == final.profile.flexible_multiplicities
        and tuple(a + b for a, b in zip(
            source.profile.nonlinear_residuals, residual,
        )) == final.profile.nonlinear_residuals,
        "tier-1 sequential poststate disagrees with its combined 729-cell trace",
    )
    repaired_v, damaged_v = _profile_difference(
        source.profile.v_cells, final.profile.v_cells,
    )
    repaired_u0, damaged_u0 = _profile_difference(
        source.profile.u0_cells, final.profile.u0_cells,
    )
    repaired_u1, damaged_u1 = _profile_difference(
        source.profile.u1_cells, final.profile.u1_cells,
    )
    owners = producer_effect.owner_assignment + transport_effect.owner_assignment
    payload = {
        "schema": "plan20_exact_effect_incidence_v1",
        "source": source.source_future_id,
        "result": final.result_future_id,
        "operation": operation_id,
        "owners": [[_term_data(key), list(values)] for key, values in owners],
        "effect_trace": trace.trace_id,
    }
    effect = ExactEffectRow(
        stable_digest(payload), source.source_future_id, final.result_future_id,
        operation_id, "tier1_producer_transport_composite", family_id,
        trace.trace_id, source.trace_sha256, final.trace_sha256, owners,
        producer_effect.consumed_terms + transport_effect.consumed_terms,
        producer_effect.produced_terms + transport_effect.produced_terms,
        source.profile.v_cells, final.profile.v_cells, repaired_v, damaged_v,
        source.profile.u0_cells, final.profile.u0_cells,
        repaired_u0, damaged_u0,
        source.profile.u1_cells, final.profile.u1_cells,
        repaired_u1, damaged_u1,
        source.weight, len(final.terms),
        max(producer_effect.peak_weight, transport_effect.peak_weight),
        producer_effect.canceled_pairs + transport_effect.canceled_pairs,
        final, source.profile, trace,
    )
    return effect, trace


def _tier1_composite_census(
    view: StateView, scope: str, foundation: PortFoundation,
) -> tuple[
    tuple[TierOneCoverageSummary, ...],
    tuple[TierOneCompositeDisposition, ...],
    tuple[ExactEffectRow, ...], tuple[CellEffectTrace, ...],
]:
    """Test 39 producers against every incomplete registered direction.

    The raw Plan-15 transport side has nonzero boundary and never defines a
    coordinate source hole.  It only groups the registered relative-exchange
    equalities whose *complete literal sources* are tested here.
    """

    live = {row.term_key for row in view.terms}
    inactive = tuple(row for row in foundation.terminal_shelf
                     if row.operation_id in set(foundation.inactive_macro_ids))
    summaries = []
    rows = []
    effects = []
    traces = []
    relation_by_id = {row.operation_id: row for row in foundation.relations}
    for transport_spec in foundation.transports:
        if transport_spec.goal_pair not in view.goal_pairs:
            continue
        for direction_id in transport_spec.registered_direction_ids:
            transport = relation_by_id[direction_id]
            required = tuple(row.term_key for row in transport.required_terms)
            missing = tuple(key for key in required if key not in live)
            if not missing:
                continue
            missing_set = set(missing)
            missing_hits = _box_hits(missing, view.profile.v_cells)
            coverage_rows = tuple(
                (producer.operation_id, missing_set <= {
                    row.term_key for row in producer.produced_terms
                }) for producer in inactive
            )
            covering_ids = tuple(row for row, covers in coverage_rows if covers)
            covering_id_set = set(covering_ids)
            coverage_sha = stable_digest({
                "schema": "plan20_tier1_static_coverage_census_v1",
                "source": view.source_future_id,
                "transport": transport_spec.transport_id,
                "direction": direction_id,
                "missing": [_term_data(row) for row in missing],
                "checks": [[row, covers] for row, covers in coverage_rows],
            })
            summary_payload = {
                "schema": "plan20_tier1_static_coverage_summary_v1",
                "source": view.source_future_id,
                "scope": scope,
                "transport": transport_spec.transport_id,
                "transport_direction": direction_id,
                "missing_transport_sources": [
                    _term_data(row) for row in missing
                ],
                "missing_transport_V_hits": list(missing_hits),
                "producer_shelf_count": len(inactive),
                "covering_producer_ids": list(covering_ids),
                "coverage_payload_sha256": coverage_sha,
            }
            summaries.append(TierOneCoverageSummary(
                view.source_future_id, scope, transport_spec.transport_id,
                direction_id, missing, missing_hits, len(inactive),
                covering_ids, coverage_sha, stable_digest(summary_payload),
            ))
            for producer in inactive:
                if producer.operation_id not in covering_id_set:
                    continue
                producer_key = producer.required_terms[0].term_key
                producer_missing = (() if producer_key in live
                                    else (producer_key,))
                producer_hits = _box_hits(
                    producer_missing, view.profile.v_cells,
                )
                producer_effect = None
                transport_effect = None
                composite_effect = None
                if producer_key not in live:
                    disposition = (
                        "producer_source_shadow_only"
                        if producer_hits
                        else "producer_source_absent"
                    )
                else:
                    producer_effect, reason = apply_literal_operation(view, producer)
                    if producer_effect is None:
                        disposition = "producer_invalid"
                    elif not missing_set <= {
                        row.term_key for row in producer_effect.poststate.terms
                    }:
                        disposition = "producer_output_cancelled"
                    else:
                        intermediate = _post_view(view, producer_effect.poststate)
                        transport_effect, reason = apply_literal_operation(
                            intermediate, transport,
                        )
                        if transport_effect is None:
                            present_after = {
                                row.term_key for row in intermediate.terms
                            }
                            disposition = (
                                "producer_destroys_required_transport_source"
                                if not set(required) <= present_after
                                else "transport_owner_or_collision_failure"
                            )
                        else:
                            composite_effect, trace = _compose_tier1_effect(
                                view, producer, transport,
                                producer_effect, transport_effect,
                            )
                            disposition = "exact_composite_applied"
                            effects.append(composite_effect)
                            traces.append(trace)
                payload = {
                    "schema": "plan20_tier1_composite_disposition_v1",
                    "source": view.source_future_id,
                    "scope": scope,
                    "transport": transport_spec.transport_id,
                    "transport_direction": direction_id,
                    "producer": producer.operation_id,
                    "missing_transport_sources": [
                        _term_data(row) for row in missing
                    ],
                    "missing_transport_V_hits": list(missing_hits),
                    "producer_missing_sources": [
                        _term_data(row) for row in producer_missing
                    ],
                    "producer_source_V_hits": list(producer_hits),
                    "disposition": disposition,
                    "producer_effect_id": (
                        None if producer_effect is None else producer_effect.incidence_id
                    ),
                    "transport_effect_id": (
                        None if transport_effect is None else transport_effect.incidence_id
                    ),
                    "composite_effect_id": (
                        None if composite_effect is None else composite_effect.incidence_id
                    ),
                }
                rows.append(TierOneCompositeDisposition(
                    view.source_future_id, scope, transport_spec.transport_id,
                    direction_id, producer.operation_id, missing, missing_hits,
                    producer_missing, producer_hits, disposition,
                    None if producer_effect is None else producer_effect.incidence_id,
                    None if transport_effect is None else transport_effect.incidence_id,
                    None if composite_effect is None else composite_effect.incidence_id,
                    stable_digest(payload),
                ))
    return tuple(summaries), tuple(rows), tuple(effects), tuple(traces)


@dataclass(frozen=True, slots=True)
class CandidateFamily:
    decorated_family_id: str
    component_ids: tuple[str, ...]
    operation_orbit_id: str
    operation_kind: str
    algebraic_family_id: str
    operation_ids: tuple[str, ...]
    effect_ids: tuple[str, ...]
    best_effect_id: str
    tier: int
    missing_source_count: int
    rank_key: tuple[object, ...]

    def to_data(self) -> dict[str, object]:
        return {
            "decorated_family_id": self.decorated_family_id,
            "component_ids": list(self.component_ids),
            "operation_orbit_id": self.operation_orbit_id,
            "operation_kind": self.operation_kind,
            "algebraic_family_id": self.algebraic_family_id,
            "operation_ids": list(self.operation_ids),
            "effect_count": len(self.effect_ids),
            "effect_ids_sha256": stable_digest(list(self.effect_ids)),
            "best_effect_id": self.best_effect_id,
            "tier": self.tier,
            "missing_source_count": self.missing_source_count,
            "rank_key": list(self.rank_key),
            "eligibility": "exact_nonempty_old_V_repair",
        }

    def as_record(
        self, effects_by_id: Mapping[str, ExactEffectRow],
    ) -> object:
        from plan20_records import CandidateFamilyRow

        effects = tuple(effects_by_id[row] for row in self.effect_ids)
        best = effects_by_id[self.best_effect_id]
        record_effect_ids = tuple(sorted(
            row.as_record().effect_id for row in effects
        ))
        return CandidateFamilyRow(
            self.tier, self.operation_ids, self.component_ids, record_effect_ids,
            0 if self.tier == 0 else 1,
            self.missing_source_count,
            len(best.result_v_cells), len(best.result_u0_cells),
            len(best.result_u1_cells), best.result_weight, best.peak_weight,
            best.damaged_v_cells, best.repaired_v_cells,
            len(self.operation_ids),
        )


def _operation_orbits(
    foundation: PortFoundation,
    composite_dispositions: Sequence[TierOneCompositeDisposition],
) -> Mapping[str, tuple[str, ...]]:
    """Derive complete H_root operation orbits from literal signed sides."""

    from u3_plan17_orbits import derive_root_stabilizer
    from u3_plan19_context import _transport_witness

    all_literal = (*foundation.relations, *foundation.terminal_shelf)
    by_sides = {
        (tuple(row.term_key for row in operation.required_terms),
         tuple(row.term_key for row in operation.produced_terms)):
        operation.operation_id
        for operation in all_literal
    }
    by_id = {row.operation_id: row for row in all_literal}

    def image_id(operation_id: str, element: object) -> str:
        operation = by_id[operation_id]
        required = tuple(sorted(
            (_transport_witness(row, element)
             for row in operation.required_terms),
            key=lambda row: row.term_key,
        ))
        produced = tuple(sorted(
            (_transport_witness(row, element)
             for row in operation.produced_terms),
            key=lambda row: row.term_key,
        ))
        result = by_sides.get((
            tuple(row.term_key for row in required),
            tuple(row.term_key for row in produced),
        ))
        _require(result is not None,
                 "H_root operation image left the frozen literal shelves")
        return result

    group = tuple(derive_root_stabilizer())
    output: dict[str, tuple[str, ...]] = {}
    for operation in all_literal:
        output[operation.operation_id] = tuple(sorted({
            image_id(operation.operation_id, element) for element in group
        }))
    for row in composite_dispositions:
        if row.composite_effect_id is None:
            continue
        operation_id = stable_digest({
            "schema": "plan20_tier1_composite_operation_v1",
            "producer": row.producer_id,
            "transport": row.transport_direction_id,
            "missing_source_supplied": True,
        })
        images = set()
        for element in group:
            producer_image = image_id(row.producer_id, element)
            transport_image = image_id(row.transport_direction_id, element)
            images.add(stable_digest({
                "schema": "plan20_tier1_composite_operation_v1",
                "producer": producer_image,
                "transport": transport_image,
                "missing_source_supplied": True,
            }))
        output[operation_id] = tuple(sorted(images))
    return output


def _candidate_families(
    effects: Sequence[ExactEffectRow],
    composite_dispositions: Sequence[TierOneCompositeDisposition],
    foundation: PortFoundation,
    component_ids: frozenset[str],
    source_memberships: Mapping[str, tuple[str, ...]],
) -> tuple[CandidateFamily, ...]:
    missing_by_effect = {
        row.composite_effect_id: len(row.missing_transport_sources)
        for row in composite_dispositions if row.composite_effect_id is not None
    }
    eligible = tuple(effect for effect in effects if effect.eligible)
    if not eligible:
        return ()
    if eligible:
        _require(component_ids and all(
            effect.source_future_id in source_memberships
            and source_memberships[effect.source_future_id]
            for effect in eligible
        ), "eligible effects require explicit economy-component memberships")
    orbits = _operation_orbits(foundation, composite_dispositions)
    group_keys = set()
    for effect in eligible:
        operation_orbit = orbits.get(effect.operation_id)
        _require(operation_orbit is not None,
                 "eligible effect has no derived H_root operation orbit")
        for component_id in source_memberships[effect.source_future_id]:
            _require(component_id in component_ids,
                     "effect membership names an unknown economy component")
            group_keys.add((component_id, effect.operation_kind,
                            operation_orbit))
    grouped: dict[
        tuple[str, str, tuple[str, ...]], list[ExactEffectRow]
    ] = defaultdict(list)
    for effect in effects:
        operation_orbit = orbits.get(effect.operation_id)
        if operation_orbit is None:
            continue
        for component_id in source_memberships.get(effect.source_future_id, ()):
            key = (component_id, effect.operation_kind, operation_orbit)
            if key in group_keys:
                grouped[key].append(effect)
    output = []
    for (component_id, kind, operation_orbit), rows in sorted(grouped.items()):
        tier = 0 if kind in {"directed_relation", "forward_terminal_macro"} else 1
        eligible_rows = [row for row in rows if row.eligible]
        _require(eligible_rows,
                 "decorated operation orbit lost its repair witness")
        eligible_rows.sort(key=lambda row: (
            0 if tier == 0 else missing_by_effect[row.incidence_id],
            *row.rank_prefix, row.incidence_id,
        ))
        best = eligible_rows[0]
        operations = operation_orbit
        effect_ids = tuple(sorted(row.incidence_id for row in rows))
        algebraic_ids = tuple(sorted({row.family_id for row in rows}))
        algebraic = stable_digest({
            "schema": "plan20_hroot_algebraic_family_orbit_v1",
            "families": list(algebraic_ids),
        })
        operation_orbit_id = stable_digest({
            "schema": "plan20_hroot_operation_orbit_v1",
            "operations": list(operations),
        })
        missing_count = 0 if tier == 0 else missing_by_effect[best.incidence_id]
        family_payload = {
            "schema": "plan20_decorated_effect_family_v1",
            "component": component_id, "kind": kind,
            "operation_orbit": operation_orbit_id,
            "algebraic_family": algebraic,
            "operations": list(operations), "effects": list(effect_ids),
        }
        family_id = stable_digest(family_payload)
        # tier, new-orbit count, filled holes, post effects, orbit size, ID
        rank = (
            tier, 0 if tier == 0 else 1, missing_count,
            *best.rank_prefix, len(operations), family_id,
        )
        output.append(CandidateFamily(
            family_id, (component_id,), operation_orbit_id,
            kind, algebraic, operations, effect_ids,
            best.incidence_id, tier, missing_count, rank,
        ))
    return tuple(sorted(output, key=lambda row: row.rank_key))


@dataclass(frozen=True, slots=True)
class BestEndpointRegression:
    source_future_id: str
    full_existing_port_count: int
    partial_existing_port_count: int
    full_result_count: int
    full_results_with_identical_v_count: int
    attached_companion_term_count: int
    attached_companion_box_incidence_count: int
    attached_companion_v_hit_cells: tuple[int, ...]
    regression_sha256: str

    def __post_init__(self) -> None:
        _require(
            self.full_existing_port_count == 12
            and self.partial_existing_port_count == 12
            and self.full_result_count == 12
            and self.full_results_with_identical_v_count == 12
            and self.attached_companion_term_count == 8
            and self.attached_companion_box_incidence_count == 8
            and not self.attached_companion_v_hit_cells
            and self.regression_sha256 == stable_digest(self._payload()),
            "recorded best endpoint port regression changed",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan20_best_endpoint_negative_port_regression_v1",
            "source": self.source_future_id,
            "full_existing_ports": self.full_existing_port_count,
            "partial_existing_ports": self.partial_existing_port_count,
            "full_results": self.full_result_count,
            "full_results_identical_V": self.full_results_with_identical_v_count,
            "attached_companion_terms": self.attached_companion_term_count,
            "attached_companion_box_incidences": (
                self.attached_companion_box_incidence_count
            ),
            "attached_companion_V_hit_cells": list(
                self.attached_companion_v_hit_cells
            ),
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "regression_sha256": self.regression_sha256}


def _is_recorded_best(view: StateView) -> bool:
    if (view.core_id != BEST_ENDPOINT_CORE_ID or view.weight != 25
            or view.profile.v_cells != BEST_ENDPOINT_V_CELLS):
        return False
    steps = tuple(getattr(view.coordinate_state, "steps", ()))
    if not steps:
        return False
    return (
        BEST_ENDPOINT_FINAL_RELATION_ID
        in tuple(getattr(steps[-1], "operation_ids", ()))
        and BEST_ENDPOINT_PROPOSAL_ID
        in tuple(getattr(steps[-1], "interaction_ids", ()))
    )


def _best_endpoint_regression(
    view: StateView, dispositions: Sequence[PortDisposition],
    effects: Mapping[str, ExactEffectRow],
) -> BestEndpointRegression:
    rows = tuple(row for row in dispositions
                 if row.source_future_id == view.source_future_id
                 and row.operation_kind == "directed_relation"
                 and row.present_source_count)
    full = tuple(row for row in rows
                 if row.present_source_count == row.required_source_count)
    partial = tuple(row for row in rows
                    if row.present_source_count < row.required_source_count)
    full_effects = tuple(effects[row.exact_effect_id] for row in full
                         if row.exact_effect_id is not None)
    companions = tuple(sorted({term for row in full for term in row.companion_terms}))
    records = compile_columns()
    box_incidences = sum(len(records[key[0]].box_cells) for key in companions)
    hits = tuple(sorted({cell for row in full for cell in row.companion_v_hit_cells}))
    payload = {
        "schema": "plan20_best_endpoint_negative_port_regression_v1",
        "source": view.source_future_id,
        "full_existing_ports": len(full),
        "partial_existing_ports": len(partial),
        "full_results": len(full_effects),
        "full_results_identical_V": sum(
            row.result_v_cells == row.source_v_cells for row in full_effects
        ),
        "attached_companion_terms": len(companions),
        "attached_companion_box_incidences": box_incidences,
        "attached_companion_V_hit_cells": list(hits),
    }
    return BestEndpointRegression(
        view.source_future_id, len(full), len(partial), len(full_effects),
        sum(row.result_v_cells == row.source_v_cells for row in full_effects),
        len(companions), box_incidences, hits, stable_digest(payload),
    )


@dataclass(frozen=True, slots=True)
class CensusLedger:
    """Streaming binding for a complete census with compact witness retention."""

    census_kind: str
    total_count: int
    retained_count: int
    disposition_histogram: tuple[tuple[str, int], ...]
    row_kind_histogram: tuple[tuple[str, int], ...]
    rolling_sha256: str
    ledger_id: str

    def __post_init__(self) -> None:
        _require(
            type(self.census_kind) is str and self.census_kind
            and type(self.total_count) is int and self.total_count >= 0
            and type(self.retained_count) is int
            and 0 <= self.retained_count <= self.total_count
            and self.disposition_histogram
            == tuple(sorted(self.disposition_histogram))
            and self.row_kind_histogram == tuple(sorted(self.row_kind_histogram))
            and all(type(key) is str and key and type(value) is int and value >= 0
                    for rows in (self.disposition_histogram,
                                 self.row_kind_histogram)
                    for key, value in rows)
            and sum(value for _, value in self.disposition_histogram)
            == self.total_count
            and (not self.row_kind_histogram
                 or sum(value for _, value in self.row_kind_histogram)
                 == self.total_count)
            and _valid_id(self.rolling_sha256)
            and self.ledger_id == stable_digest(self._payload()),
            "streaming census ledger is malformed or stale",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan20_streaming_census_ledger_v1",
            "census_kind": self.census_kind,
            "total_count": self.total_count,
            "retained_count": self.retained_count,
            "disposition_histogram": dict(self.disposition_histogram),
            "row_kind_histogram": dict(self.row_kind_histogram),
            "rolling_sha256": self.rolling_sha256,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "ledger_id": self.ledger_id}


def _census_seed(kind: str) -> str:
    return stable_digest({
        "schema": "plan20_streaming_census_seed_v1", "kind": kind,
    })


def _census_step(kind: str, prefix: str, index: int, row_id: str) -> str:
    return stable_digest({
        "schema": "plan20_streaming_census_step_v1", "kind": kind,
        "prefix": prefix, "index": index, "row_id": row_id,
    })


def _make_census_ledger(
    kind: str, total: int, retained: int, dispositions: Counter[str],
    row_kinds: Counter[str], rolling: str,
) -> CensusLedger:
    fields = (
        kind, total, retained, tuple(sorted(dispositions.items())),
        tuple(sorted(row_kinds.items())), rolling,
    )
    payload = {
        "schema": "plan20_streaming_census_ledger_v1",
        "census_kind": fields[0], "total_count": fields[1],
        "retained_count": fields[2],
        "disposition_histogram": dict(fields[3]),
        "row_kind_histogram": dict(fields[4]),
        "rolling_sha256": fields[5],
    }
    return CensusLedger(*fields, stable_digest(payload))


@dataclass(frozen=True, slots=True)
class EffectAtlas:
    foundation: PortFoundation
    tied_state_ids: tuple[str, ...]
    ancestry_state_ids: tuple[str, ...]
    component_ids: tuple[str, ...]
    source_component_memberships: tuple[tuple[str, tuple[str, ...]], ...]
    dispositions: tuple[PortDisposition, ...]
    port_census: CensusLedger
    tier1_coverage_summaries: tuple[TierOneCoverageSummary, ...]
    tier1_coverage_census: CensusLedger
    tier1_composite_dispositions: tuple[TierOneCompositeDisposition, ...]
    tier1_attempt_census: CensusLedger
    effects: tuple[ExactEffectRow, ...]
    cell_effect_traces: tuple[CellEffectTrace, ...]
    candidate_families: tuple[CandidateFamily, ...]
    selected_family_id: str | None
    best_endpoint_regression: BestEndpointRegression | None
    atlas_sha256: str = ""

    def __post_init__(self) -> None:
        state_count = len(self.tied_state_ids) + len(self.ancestry_state_ids)
        _require(
            self.tied_state_ids == tuple(sorted(set(self.tied_state_ids)))
            and self.ancestry_state_ids
            == tuple(sorted(set(self.ancestry_state_ids)))
            and not (set(self.tied_state_ids) & set(self.ancestry_state_ids))
            and self.component_ids == tuple(sorted(set(self.component_ids)))
            and self.source_component_memberships == tuple(sorted(
                self.source_component_memberships
            ))
            and all(component_ids
                    and component_ids == tuple(sorted(set(component_ids)))
                    and set(component_ids) <= set(self.component_ids)
                    for _, component_ids in self.source_component_memberships)
            and self.port_census.total_count == state_count * (
                EXPECTED_RELATION_COUNT + EXPECTED_ACTIVE_MACRO_COUNT
                + EXPECTED_TRANSPORT_COUNT
            )
            and self.port_census.retained_count == len(self.dispositions)
            and len({row.disposition_id for row in self.dispositions})
            == len(self.dispositions)
            and len({row.summary_id for row in self.tier1_coverage_summaries})
            == len(self.tier1_coverage_summaries)
            and self.tier1_coverage_census.retained_count
            == len(self.tier1_coverage_summaries)
            and self.tier1_attempt_census.total_count
            == len(self.tier1_composite_dispositions)
            and self.tier1_attempt_census.retained_count
            == len(self.tier1_composite_dispositions)
            and len({row.incidence_id for row in self.effects})
            == len(self.effects)
            and len({row.trace_id for row in self.cell_effect_traces})
            == len(self.cell_effect_traces)
            and self.candidate_families == tuple(sorted(
                self.candidate_families, key=lambda row: row.rank_key,
            ))
            and ((not self.candidate_families
                  and self.selected_family_id is None)
                 or (bool(self.candidate_families)
                     and self.selected_family_id
                     == self.candidate_families[0].decorated_family_id)),
            "effect atlas is incomplete, duplicated, or mis-ranked",
        )
        coverage = {
            (row.source_future_id, row.transport_id,
             row.transport_direction_id): set(row.covering_producer_ids)
            for row in self.tier1_coverage_summaries
        }
        _require(all(
            row.producer_id in coverage.get((
                row.source_future_id, row.transport_id,
                row.transport_direction_id or "",
            ), set())
            for row in self.tier1_composite_dispositions
        ), "tier-1 attempt was not statically covering")
        expected = stable_digest(self._payload())
        if self.atlas_sha256 == "":
            object.__setattr__(self, "atlas_sha256", expected)
        _require(self.atlas_sha256 == expected,
                 "effect atlas digest is stale")

    def _payload(self) -> dict[str, object]:
        effects_by_id = {row.incidence_id: row for row in self.effects}
        return {
            "schema": "plan20_exact_effect_atlas_v1",
            "foundation_sha256": self.foundation.foundation_sha256,
            "tied_state_ids": list(self.tied_state_ids),
            "ancestry_state_ids": list(self.ancestry_state_ids),
            "component_ids": list(self.component_ids),
            "source_component_membership_sha256": stable_digest([
                [source, list(component_ids)] for source, component_ids
                in self.source_component_memberships
            ]),
            "port_census": self.port_census.to_data(),
            "disposition_count": self.port_census.total_count,
            "retained_disposition_count": len(self.dispositions),
            "retained_disposition_sha256": stable_digest([
                row.disposition_id for row in self.dispositions
            ]),
            "tier1_composite_disposition_count": (
                self.tier1_attempt_census.total_count
            ),
            "tier1_attempt_census": self.tier1_attempt_census.to_data(),
            "tier1_coverage_summary_count": (
                self.tier1_coverage_census.total_count
            ),
            "retained_tier1_coverage_summary_count": len(
                self.tier1_coverage_summaries
            ),
            "tier1_coverage_census": self.tier1_coverage_census.to_data(),
            "retained_tier1_coverage_summary_sha256": stable_digest([
                row.summary_id for row in self.tier1_coverage_summaries
            ]),
            "tier1_static_coverage_check_count": (
                EXPECTED_INACTIVE_MACRO_COUNT
                * self.tier1_coverage_census.total_count
            ),
            "tier1_composite_census_complete": True,
            "effect_count": len(self.effects),
            "effect_sha256": stable_digest([
                row.as_record().to_data() for row in self.effects
            ]),
            "cell_effect_trace_ids": [row.trace_id
                                      for row in self.cell_effect_traces],
            "candidate_families": [row.to_data()
                                   for row in self.candidate_families],
            "candidate_family_records": [
                row.as_record(effects_by_id).to_data()
                for row in self.candidate_families
            ],
            "selected_family_id": self.selected_family_id,
            "best_endpoint_regression": (
                None if self.best_endpoint_regression is None
                else self.best_endpoint_regression.to_data()
            ),
            "eligibility_rule": "exact_nonempty_old_V_repair",
            "companion_annotations_promoted": 0,
            "reverse_terminal_macros_added": 0,
        }

    def to_data(
        self, *, include_dispositions: bool = False,
        include_effects: bool = False, include_cell_entries: bool = False,
    ) -> dict[str, object]:
        data = {**self._payload(), "atlas_sha256": self.atlas_sha256}
        data["disposition_histogram"] = dict(
            self.port_census.disposition_histogram
        )
        data["operation_kind_histogram"] = dict(
            self.port_census.row_kind_histogram
        )
        data["tier1_composite_disposition_histogram"] = dict(
            self.tier1_attempt_census.disposition_histogram
        )
        data["exact_effect_kind_histogram"] = dict(sorted(Counter(
            row.operation_kind for row in self.effects
        ).items()))
        data["eligible_effect_count"] = sum(row.eligible for row in self.effects)
        data["cell_effect_traces"] = [
            row.to_data(include_entries=include_cell_entries)
            for row in self.cell_effect_traces
        ]
        if include_dispositions:
            data["dispositions"] = [row.to_data(include_terms=True)
                                    for row in self.dispositions]
            data["tier1_composite_dispositions"] = [
                row.to_data() for row in self.tier1_composite_dispositions
            ]
            data["tier1_coverage_summaries"] = [
                row.to_data() for row in self.tier1_coverage_summaries
            ]
        if include_effects:
            data["effects"] = [row.as_record().to_data()
                               for row in self.effects]
            data["executable_effects"] = [row.to_data(include_terms=True)
                                          for row in self.effects]
        return data


def compile_effect_atlas(
    states: Sequence[object], *, ancestry_states: Sequence[object] = (),
    components: Sequence[object] = (),
    source_component_memberships: Sequence[
        tuple[str, tuple[str, ...]]
    ] = (),
) -> EffectAtlas:
    """Compile the complete exact effect census on a declared local locus."""

    _require(states and all(state is not None for state in states)
             and all(state is not None for state in ancestry_states),
             "effect atlas needs a nonempty exact tied frontier")
    foundation = compile_port_foundation()
    tied_views = {}
    for row in states:
        view = _state_view(row)
        old = tied_views.setdefault(view.source_future_id, view)
        _require(old.terms == view.terms,
                 "tied frontier repeats a future with unequal exact terms")
    ancestry_views = {}
    for row in ancestry_states:
        view = _state_view(row)
        old = ancestry_views.setdefault(view.source_future_id, view)
        _require(old.terms == view.terms,
                 "ancestry repeats a future with unequal exact terms")
    for key in set(tied_views) & set(ancestry_views):
        _require(tied_views[key].terms == ancestry_views[key].terms,
                 "tied/ancestry duplicate future has unequal exact terms")
        del ancestry_views[key]
    tied_ids = tuple(sorted(tied_views))
    ancestry_ids = tuple(sorted(ancestry_views))
    component_id_set = frozenset(
        getattr(row, "component_id", None) for row in components
    )
    _require(None not in component_id_set
             and len(component_id_set) == len(tuple(components)),
             "economy components are duplicated or unbound")
    membership = dict(source_component_memberships)
    _require(
        len(membership) == len(tuple(source_component_memberships))
        and all(_valid_id(source)
                and component_ids == tuple(sorted(set(component_ids)))
                and component_ids
                and set(component_ids) <= component_id_set
                for source, component_ids in membership.items())
        and (bool(component_id_set) == bool(membership)),
        "source-to-economy-component memberships are malformed",
    )

    retained_dispositions: dict[str, PortDisposition] = {}
    best_shadow_disposition = None
    port_total = 0
    port_histogram: Counter[str] = Counter()
    port_kind_histogram: Counter[str] = Counter()
    port_rolling = _census_seed("port_dispositions")
    retained_coverage: dict[str, TierOneCoverageSummary] = {}
    best_uncovered_summary = None
    coverage_total = 0
    coverage_histogram: Counter[str] = Counter()
    coverage_kind_histogram: Counter[str] = Counter()
    coverage_rolling = _census_seed("tier1_static_coverage_groups")
    composite_dispositions = []
    attempt_total = 0
    attempt_histogram: Counter[str] = Counter()
    attempt_kind_histogram: Counter[str] = Counter()
    attempt_rolling = _census_seed("tier1_covering_producer_attempts")
    effects_by_id: dict[str, ExactEffectRow] = {}
    trace_by_id: dict[str, CellEffectTrace] = {}
    best_view = None
    operations = (*foundation.relations, *foundation.active_macros)
    relation_by_id = {row.operation_id: row for row in foundation.relations}
    for scope, mapping in (("tied", tied_views), ("ancestry", ancestry_views)):
        for state_id in sorted(mapping):
            view = mapping[state_id]
            if _is_recorded_best(view):
                _require(best_view is None,
                         "recorded best endpoint appeared twice")
                best_view = view
            for operation in operations:
                disposition, effect = _operation_disposition(
                    view, scope, operation,
                )
                port_rolling = _census_step(
                    "port_dispositions", port_rolling, port_total,
                    disposition.disposition_id,
                )
                port_total += 1
                port_histogram[disposition.disposition] += 1
                port_kind_histogram[disposition.operation_kind] += 1
                if disposition.disposition not in {
                    "absent", "support_shadow_only",
                }:
                    retained_dispositions[disposition.disposition_id] = disposition
                elif (disposition.operation_kind == "directed_relation"
                      and disposition.support_shadow_v_cells):
                    rank = (
                        len(disposition.missing_source_terms),
                        -len(disposition.support_shadow_v_cells),
                        disposition.source_future_id, disposition.operation_id,
                        disposition.disposition_id,
                    )
                    if (best_shadow_disposition is None
                            or rank < best_shadow_disposition[0]):
                        best_shadow_disposition = (rank, disposition)
                if effect is not None:
                    _require(effect.incidence_id not in effects_by_id,
                             "exact effect incidence identity collision")
                    effects_by_id[effect.incidence_id] = effect
                    trace = effect.cell_trace
                    old = trace_by_id.setdefault(trace.trace_id, trace)
                    _require(old == trace, "cell-effect digest collision")
            for spec in foundation.transports:
                disposition, related_effects = _transport_disposition(
                    view, scope, spec, relation_by_id,
                )
                port_rolling = _census_step(
                    "port_dispositions", port_rolling, port_total,
                    disposition.disposition_id,
                )
                port_total += 1
                port_histogram[disposition.disposition] += 1
                port_kind_histogram[disposition.operation_kind] += 1
                if disposition.exact_effect_id is not None:
                    retained_dispositions[disposition.disposition_id] = disposition
                for effect in related_effects:
                    old_effect = effects_by_id.setdefault(
                        effect.incidence_id, effect,
                    )
                    _require(old_effect == effect,
                             "transport readiness disagrees with relation effect")
                    trace = effect.cell_trace
                    old_trace = trace_by_id.setdefault(trace.trace_id, trace)
                    _require(old_trace == trace,
                             "transport readiness cell-effect digest collision")
            (coverage_rows, tier1_rows, tier1_effects,
             tier1_traces) = _tier1_composite_census(
                view, scope, foundation,
            )
            for summary in coverage_rows:
                coverage_rolling = _census_step(
                    "tier1_static_coverage_groups", coverage_rolling,
                    coverage_total, summary.summary_id,
                )
                coverage_total += 1
                coverage_kind_histogram["registered_direction_gap"] += 1
                coverage_class = (
                    "covering_producer_present"
                    if summary.covering_producer_ids
                    else "no_covering_producer"
                )
                coverage_histogram[coverage_class] += 1
                if summary.covering_producer_ids:
                    retained_coverage[summary.summary_id] = summary
                else:
                    rank = (
                        len(summary.missing_transport_sources),
                        -len(summary.missing_transport_v_hit_cells),
                        summary.source_future_id, summary.transport_id,
                        summary.transport_direction_id, summary.summary_id,
                    )
                    if (best_uncovered_summary is None
                            or rank < best_uncovered_summary[0]):
                        best_uncovered_summary = (rank, summary)
            composite_dispositions.extend(tier1_rows)
            for attempt in tier1_rows:
                attempt_rolling = _census_step(
                    "tier1_covering_producer_attempts", attempt_rolling,
                    attempt_total, attempt.disposition_id,
                )
                attempt_total += 1
                attempt_histogram[attempt.disposition] += 1
                attempt_kind_histogram["covering_producer_attempt"] += 1
            for effect in tier1_effects:
                _require(effect.incidence_id not in effects_by_id,
                         "tier-1 exact effect incidence identity collision")
                effects_by_id[effect.incidence_id] = effect
            for trace in tier1_traces:
                old = trace_by_id.setdefault(trace.trace_id, trace)
                _require(old == trace, "tier-1 cell-effect digest collision")
    if best_shadow_disposition is not None:
        row = best_shadow_disposition[1]
        retained_dispositions[row.disposition_id] = row
    dispositions_tuple = tuple(sorted(
        retained_dispositions.values(),
        key=lambda row: (row.source_future_id,
                         row.operation_kind, row.operation_id),
    ))
    effects = tuple(effects_by_id[key] for key in sorted(effects_by_id))
    composite_dispositions_tuple = tuple(sorted(
        composite_dispositions,
        key=lambda row: (row.source_future_id, row.transport_id,
                         row.transport_direction_id, row.producer_id),
    ))
    if best_uncovered_summary is not None:
        row = best_uncovered_summary[1]
        retained_coverage[row.summary_id] = row
    coverage_summaries_tuple = tuple(sorted(
        retained_coverage.values(),
        key=lambda row: (row.source_future_id, row.transport_id,
                         row.transport_direction_id),
    ))
    port_census = _make_census_ledger(
        "port_dispositions", port_total, len(dispositions_tuple),
        port_histogram, port_kind_histogram, port_rolling,
    )
    coverage_census = _make_census_ledger(
        "tier1_static_coverage_groups", coverage_total,
        len(coverage_summaries_tuple), coverage_histogram,
        coverage_kind_histogram, coverage_rolling,
    )
    attempt_census = _make_census_ledger(
        "tier1_covering_producer_attempts", attempt_total,
        len(composite_dispositions_tuple), attempt_histogram,
        attempt_kind_histogram, attempt_rolling,
    )
    candidates = _candidate_families(
        effects, composite_dispositions_tuple, foundation,
        component_id_set, membership,
    )
    selected = None if not candidates else candidates[0].decorated_family_id
    regression = None
    if best_view is not None:
        regression = _best_endpoint_regression(
            best_view, dispositions_tuple, effects_by_id,
        )
    traces = tuple(trace_by_id[key] for key in sorted(trace_by_id))
    return EffectAtlas(
        foundation, tied_ids, ancestry_ids, tuple(sorted(component_id_set)),
        tuple(sorted(membership.items())), dispositions_tuple, port_census,
        coverage_summaries_tuple, coverage_census,
        composite_dispositions_tuple, attempt_census, effects,
        traces, candidates, selected, regression,
    )


def effect_atlas_report(
    states: Sequence[object], *, ancestry_states: Sequence[object] = (),
    components: Sequence[object] = (),
    source_component_memberships: Sequence[
        tuple[str, tuple[str, ...]]
    ] = (),
    include_dispositions: bool = False, include_effects: bool = False,
) -> dict[str, object]:
    return compile_effect_atlas(
        states, ancestry_states=ancestry_states,
        components=components,
        source_component_memberships=source_component_memberships,
    ).to_data(
        include_dispositions=include_dispositions,
        include_effects=include_effects,
    )


__all__ = [
    "BEST_ENDPOINT_CORE_ID", "BEST_ENDPOINT_FINAL_RELATION_ID",
    "BEST_ENDPOINT_PROPOSAL_ID",
    "BEST_ENDPOINT_V_CELLS", "BestEndpointRegression", "CandidateFamily",
    "CellEffectTrace", "CensusLedger", "EffectAtlas", "ExactEffectRow",
    "LiteralOperation",
    "LiteralPostState", "Plan20PortError", "PortDisposition",
    "PortFoundation", "StateView", "TierOneCompositeDisposition",
    "TierOneCoverageSummary",
    "TransportReadinessSpec",
    "apply_literal_operation",
    "compile_effect_atlas", "compile_port_foundation", "effect_atlas_report",
]
