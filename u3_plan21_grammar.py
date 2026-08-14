#!/usr/bin/env python3
"""Exact constructor quotient and zero-relation closures for Plan 21.

This module keeps three questions separate:

* a projected term is in a directed SCC;
* an all-prerequisite hyperarc is grounded from the named source; and
* a full factor witness resolves to the literal registry representative.

The first is only a graph diagnostic.  The second is a conservative endpoint
closure.  Coordinate applicability, owners, and all 729 support cells belong
to :mod:`u3_plan21_context`.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from functools import lru_cache
from itertools import product
from typing import Iterable, Mapping, Sequence

from exact_linalg import Z
from plan14_records import SparseEntries, add_sparse, negate_sparse
from plan17_records import TermKey, TermWitness, term_sum
from tensor_scheme import MatrixFormat, RankOneTerm
from u3_branch import stable_digest
from u3_plan14_atoms import ExactPresentationTerm
from u3_plan18_cover import witness_from_rank_one
from u3_plan20_ports import (
    LiteralOperation, PortFoundation, TransportReadinessSpec,
    compile_port_foundation,
)

from plan21_fixture_data import (
    A_COLUMN, A_TERM_SHA256, EXPECTED_OLD_V_CELLS, M_COLUMN, M_TERM_SHA256,
    REPAIR_DIRECTION_ID, SOURCE_FUTURE_ID, T_COLUMN, TARGET_BOUNDARY,
    TARGET_TRANSPORT_ID, T_TERM_SHA256, replay_named_source,
)


EXPECTED_FOUNDATION_OPERATION_COUNT = 654
EXPECTED_Z1_OPERATION_COUNT = 20_736
EXPECTED_Z2_LEARNED_OPERATION_COUNT = 10_244
EXPECTED_Z2_OPERATION_COUNT = 30_980
EXPECTED_ZERO_LAYER_COUNTS = (9, 78, 97, 200, 185, 108, 18, 5, 1, 0)
EXPECTED_ZERO_FIXED_TERM_COUNT = 726
EXPECTED_A_Z1_PRODUCER_COUNT = 15


class Plan21GrammarError(ValueError):
    """A factor binding, hypergraph closure, or normal form is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan21GrammarError(message)


def _term_data(value: TermKey) -> list[object]:
    return [value[0], [list(row) for row in value[1]]]


def _canonical_witnesses(
    values: Iterable[TermWitness], *, allow_empty: bool = False,
) -> tuple[TermWitness, ...]:
    rows = tuple(sorted(values, key=lambda row: (
        row.term_key, witness_class(row).canonical_factors,
    )))
    _require(
        (allow_empty or bool(rows)) and all(type(row) is TermWitness for row in rows),
        "literal witness side is malformed",
    )
    return rows


def _operand_witness(term: ExactPresentationTerm) -> TermWitness:
    """Recover the positive live operand of either presentation side."""

    _require(type(term) is ExactPresentationTerm,
             "factor resolution needs an exact presentation term")
    space = MatrixFormat(3, 3, 3).tensor_space(Z)
    witness = witness_from_rank_one(
        term.column_index, RankOneTerm(space, term.factors),
    )
    _require(witness.entries == term.unsigned_entries,
             "presentation factors changed their live operand")
    return witness


@dataclass(frozen=True, slots=True, order=True)
class WitnessClass:
    """A tensor sign plus its rank-one factor gauge class."""

    column: int
    entries: SparseEntries
    tensor_sign: int
    canonical_factors: tuple[tuple[int, ...], ...]

    def to_data(self) -> dict[str, object]:
        return {
            "column": self.column,
            "entries": [list(row) for row in self.entries],
            "tensor_sign": self.tensor_sign,
            "canonical_factors": [list(row) for row in self.canonical_factors],
        }


@lru_cache(maxsize=8_192)
def witness_class(witness: TermWitness) -> WitnessClass:
    """Canonicalize factor gauge without forgetting the tensor's sign."""

    _require(type(witness) is TermWitness,
             "witness class requires a strict TermWitness")
    normalized = ExactPresentationTerm.from_factors(
        1, witness.column, witness.factors,
    )
    _require(normalized.signed_entries == witness.entries,
             "factor gauge does not expand to the witness TermKey")
    return WitnessClass(
        witness.column, witness.entries, normalized.presentation_sign,
        normalized.factors,
    )


def resolve_witness(
    value: TermWitness | ExactPresentationTerm,
    registry: Sequence[TermWitness],
) -> TermWitness:
    """Resolve one endpoint by TermKey *and* full factor-action class.

    A presentation term is interpreted as its positive source/target operand;
    its arrow sign is not a live decomposition coefficient.
    """

    witness = (value if type(value) is TermWitness else _operand_witness(value))
    _require(type(witness) is TermWitness,
             "endpoint cannot be resolved without literal factors")
    target_class = witness_class(witness)
    same_key = tuple(row for row in registry if row.term_key == witness.term_key)
    _require(same_key, "TermKey has no literal registry representative")
    matches = tuple(row for row in same_key
                    if witness_class(row) == target_class)
    _require(matches,
             "TermKey exists but its factor-action witness class is absent")
    # Registry literals, rather than a freshly invented gauge, remain the
    # application authority.  Identical classes may have gauge-equivalent
    # historical representatives; choose deterministically.
    return min(matches, key=lambda row: (row.term_sha256, row.factors))


def _make_named_witness(
    column: int, factors: tuple[tuple[int, ...], ...], expected_digest: str,
) -> TermWitness:
    space = MatrixFormat(3, 3, 3).tensor_space(Z)
    witness = witness_from_rank_one(column, RankOneTerm(space, factors))
    _require(witness.term_sha256 == expected_digest,
             "named factor witness digest changed")
    return witness


@dataclass(frozen=True, slots=True)
class NamedBindings:
    """Literal source and the three tensors at the chosen repair port."""

    source_state: object = field(compare=False, repr=False)
    source_terms: tuple[TermWitness, ...]
    source_owners: tuple[tuple[TermKey, tuple[str, ...]], ...]
    A: TermWitness
    m: TermWitness
    T: TermWitness
    boundary_entries: SparseEntries
    target_transport: TransportReadinessSpec
    repair_direction: LiteralOperation
    foundation: PortFoundation = field(compare=False, repr=False)

    def __post_init__(self) -> None:
        _require(
            getattr(self.source_state, "future_id", None) == SOURCE_FUTURE_ID
            and len(self.source_terms) == 25
            and tuple(row.term_key for row in self.source_terms)
            == tuple(sorted(row.term_key for row in self.source_terms))
            and add_sparse(self.A.entries, self.m.entries) == self.T.entries
            and self.boundary_entries == TARGET_BOUNDARY
            and self.target_transport.transport_id == TARGET_TRANSPORT_ID
            and self.target_transport.boundary_entries == TARGET_BOUNDARY
            and self.repair_direction.operation_id == REPAIR_DIRECTION_ID,
            "named repair-port binding failed literal replay",
        )
        live = {row.term_key: row for row in self.source_terms}
        owners = dict(self.source_owners)
        _require(
            live.get(self.m.term_key) == self.m
            and owners.get(self.m.term_key) == ("seed:0:61933",)
            and self.A.term_key not in live and self.T.term_key not in live,
            "named source does not have the expected m-only port state",
        )

    @property
    def source_term_keys(self) -> tuple[TermKey, ...]:
        return tuple(row.term_key for row in self.source_terms)

    @property
    def b(self) -> SparseEntries:
        """Short mathematical alias for the named target boundary."""

        return self.boundary_entries

    def to_data(self, *, include_literals: bool = True) -> dict[str, object]:
        state = self.source_state
        data: dict[str, object] = {
            "schema": "plan21_named_repair_port_v1",
            "source_future_id": getattr(state, "future_id"),
            "source_state_id": getattr(state, "state_id"),
            "source_core_id": getattr(state, "core_id"),
            "source_weight": len(self.source_terms),
            "source_goal_pairs": [list(row) for row in getattr(state, "goal_pairs")],
            "source_boundary": [list(row) for row in getattr(state, "boundary_entries")],
            "source_V": list(getattr(state, "defect").v_cells),
            "source_U0": list(getattr(state, "defect").u0_cells),
            "source_U1": list(getattr(state, "defect").u1_cells),
            "target_boundary": [list(row) for row in self.boundary_entries],
            "target_transport_id": self.target_transport.transport_id,
            "repair_direction_id": self.repair_direction.operation_id,
            "factor_identity_replays": add_sparse(
                self.A.entries, self.m.entries, negate_sparse(self.T.entries),
            ) == (),
            "foundation_sha256": self.foundation.foundation_sha256,
        }
        if include_literals:
            data.update({
                "A": self.A.to_data(), "m": self.m.to_data(),
                "T": self.T.to_data(),
                "source_terms": [row.to_data() for row in self.source_terms],
                "source_owners": [
                    [_term_data(key), list(owners)]
                    for key, owners in self.source_owners
                ],
                "target_transport": self.target_transport.to_data(),
                "repair_direction": self.repair_direction.to_data(),
            })
        data["binding_sha256"] = stable_digest(data)
        return data


@lru_cache(maxsize=1)
def compile_named_bindings() -> NamedBindings:
    """Replay and bind the one named source without the Plan-20 campaign."""

    A = _make_named_witness(A_COLUMN, (
        (0, 0, 0, 1, 1, 0, 0, 0, 0),
        (1, 0, -1, 0, 0, 0, 0, 0, 0),
        (1, 0, 0, 0, 0, 1, 0, 0, 0),
    ), A_TERM_SHA256)
    m = _make_named_witness(M_COLUMN, (
        (0, 0, 0, 1, 1, 0, 0, 0, 0),
        (0, 0, 1, 0, 0, 1, 0, 0, 0),
        (1, 0, 0, 0, 0, 1, 0, 0, 0),
    ), M_TERM_SHA256)
    T = _make_named_witness(T_COLUMN, (
        (0, 0, 0, 1, 1, 0, 0, 0, 0),
        (1, 0, 0, 0, 0, 1, 0, 0, 0),
        (1, 0, 0, 0, 0, 1, 0, 0, 0),
    ), T_TERM_SHA256)
    source = replay_named_source()
    source_terms = tuple(row.witness for row in getattr(source, "terms"))
    source_owners = tuple((row.term_key, row.owners)
                          for row in getattr(source, "terms"))
    foundation = compile_port_foundation()
    transport = next(
        row for row in foundation.transports
        if row.transport_id == TARGET_TRANSPORT_ID
    )
    repair = next(
        row for row in foundation.relations
        if row.operation_id == REPAIR_DIRECTION_ID
    )
    _require(
        tuple(row.column for row in transport.source_terms)
        == (6_170, 8_330, A_COLUMN)
        and transport.target_terms == (T,)
        and repair.required_terms == (T,)
        and tuple(row.column for row in repair.produced_terms)
        == (37_855, 39_880, A_COLUMN, 61_843, 62_171)
        and tuple(getattr(source, "defect").v_cells) == EXPECTED_OLD_V_CELLS,
        "target transport or repair direction changed literal sides",
    )
    return NamedBindings(
        source, source_terms, source_owners, A, m, T, TARGET_BOUNDARY,
        transport, repair, foundation,
    )


@dataclass(frozen=True, slots=True)
class ProducerRow:
    target_name: str
    operation: LiteralOperation
    live_required_terms: tuple[TermWitness, ...]
    missing_required_terms: tuple[TermWitness, ...]

    @property
    def grounded(self) -> bool:
        return not self.missing_required_terms

    def to_data(self) -> dict[str, object]:
        return {
            "target": self.target_name,
            "operation": self.operation.to_data(),
            "live_required_terms": [row.to_data()
                                    for row in self.live_required_terms],
            "missing_required_terms": [row.to_data()
                                       for row in self.missing_required_terms],
            "grounded": self.grounded,
        }


@dataclass(frozen=True, slots=True)
class ExternalNormalForm:
    producer_id: str
    repair_id: str
    required_terms: tuple[TermWitness, ...]
    produced_terms: tuple[TermWitness, ...]
    alias_operation_ids: tuple[str, ...]
    normal_form_id: str

    @property
    def identity(self) -> bool:
        return not self.required_terms and not self.produced_terms

    @property
    def novel(self) -> bool:
        return not self.identity and not self.alias_operation_ids

    def to_data(self) -> dict[str, object]:
        return {
            "producer_id": self.producer_id,
            "repair_id": self.repair_id,
            "required_terms": [row.to_data() for row in self.required_terms],
            "produced_terms": [row.to_data() for row in self.produced_terms],
            "alias_operation_ids": list(self.alias_operation_ids),
            "identity": self.identity,
            "novel": self.novel,
            "normal_form_id": self.normal_form_id,
        }


def _side_class_key(
    values: Sequence[TermWitness],
) -> tuple[WitnessClass, ...]:
    return tuple(sorted(witness_class(row) for row in values))


def external_normal_form(
    producer: LiteralOperation, repair: LiteralOperation,
    inherited_operations: Sequence[LiteralOperation],
) -> ExternalNormalForm:
    """Compose two literal equalities and cancel full witness classes."""

    representatives: dict[WitnessClass, TermWitness] = {}
    balance: Counter[WitnessClass] = Counter()
    for sign, rows in (
        (-1, producer.required_terms), (1, producer.produced_terms),
        (-1, repair.required_terms), (1, repair.produced_terms),
    ):
        for witness in rows:
            key = witness_class(witness)
            representatives.setdefault(key, witness)
            balance[key] += sign
    required = _canonical_witnesses((
        representatives[key]
        for key, multiplicity in balance.items()
        for _ in range(max(0, -multiplicity))
    ), allow_empty=True)
    produced = _canonical_witnesses((
        representatives[key]
        for key, multiplicity in balance.items()
        for _ in range(max(0, multiplicity))
    ), allow_empty=True)
    _require(
        add_sparse(
            *(row.entries for row in produced),
            *(negate_sparse(row.entries) for row in required),
        ) == (),
        "producer/repair normal form is not an exact equality",
    )
    side_key = (_side_class_key(required), _side_class_key(produced))
    aliases = tuple(sorted(
        row.operation_id for row in inherited_operations
        if (_side_class_key(row.required_terms),
            _side_class_key(row.produced_terms)) == side_key
    )) if required and produced else ()
    payload = {
        "schema": "plan21_external_normal_form_v1",
        "producer": producer.operation_id,
        "repair": repair.operation_id,
        "required": [row.to_data() for row in required],
        "produced": [row.to_data() for row in produced],
        "aliases": list(aliases),
    }
    return ExternalNormalForm(
        producer.operation_id, repair.operation_id, required, produced,
        aliases, stable_digest(payload),
    )


def _all_foundation_operations(
    foundation: PortFoundation,
) -> tuple[LiteralOperation, ...]:
    rows = tuple(sorted(
        foundation.relations + foundation.terminal_shelf,
        key=lambda row: row.operation_id,
    ))
    _require(
        len(rows) == EXPECTED_FOUNDATION_OPERATION_COUNT
        and len({row.operation_id for row in rows}) == len(rows),
        "516+138 operation alphabet is incomplete or duplicated",
    )
    return rows


def _projected_sccs(
    operations: Sequence[LiteralOperation],
) -> tuple[tuple[TermKey, ...], ...]:
    """Iterative Kosaraju decomposition of the projected term graph."""

    adjacency: dict[TermKey, set[TermKey]] = defaultdict(set)
    reverse: dict[TermKey, set[TermKey]] = defaultdict(set)
    for operation in operations:
        for witness in operation.required_terms + operation.produced_terms:
            adjacency.setdefault(witness.term_key, set())
            reverse.setdefault(witness.term_key, set())
        # This is deliberately the lossy directed term projection: it forgets
        # the AND grouping of every tail, but retains exact signed TermKeys and
        # operation orientation.  It is a diagnostic, never a derivation.
        for source in operation.required_terms:
            for target in operation.produced_terms:
                adjacency[source.term_key].add(target.term_key)
                reverse[target.term_key].add(source.term_key)
    visited: set[TermKey] = set()
    finish: list[TermKey] = []
    for root in sorted(adjacency):
        if root in visited:
            continue
        visited.add(root)
        stack: list[tuple[TermKey, bool]] = [(root, False)]
        while stack:
            node, exiting = stack.pop()
            if exiting:
                finish.append(node)
                continue
            stack.append((node, True))
            for child in sorted(adjacency[node], reverse=True):
                if child not in visited:
                    visited.add(child)
                    stack.append((child, False))
    visited.clear()
    components = []
    for root in reversed(finish):
        if root in visited:
            continue
        visited.add(root)
        component = []
        stack = [root]
        while stack:
            node = stack.pop()
            component.append(node)
            for child in sorted(reverse[node], reverse=True):
                if child not in visited:
                    visited.add(child)
                    stack.append(child)
        components.append(tuple(sorted(component)))
    return tuple(sorted(components, key=lambda row: (row[0], len(row))))


def _and_closure(
    operations: Sequence[object], roots: Sequence[TermKey],
) -> tuple[tuple[tuple[TermKey, ...], ...], tuple[TermKey, ...], tuple[str, ...]]:
    def required_keys(row: object) -> tuple[TermKey, ...]:
        values = getattr(row, "required_term_keys", None)
        return (tuple(values) if values is not None else
                tuple(w.term_key for w in getattr(row, "required_terms")))

    def produced_keys(row: object) -> tuple[TermKey, ...]:
        values = getattr(row, "produced_term_keys", None)
        return (tuple(values) if values is not None else
                tuple(w.term_key for w in getattr(row, "produced_terms")))

    def row_id(row: object) -> str:
        value = getattr(row, "operation_id", None)
        return str(value if value is not None else getattr(row, "production_id"))

    seen = set(roots)
    layers = []
    grounded: set[str] = set()
    while True:
        eligible = tuple(
            row for row in operations
            if set(required_keys(row)) <= seen
        )
        grounded.update(row_id(row) for row in eligible)
        added = {
            key
            for row in eligible
            for key in produced_keys(row)
            if key not in seen
        }
        layer = tuple(sorted(added))
        layers.append(layer)
        if not layer:
            break
        seen.update(layer)
    return tuple(layers), tuple(sorted(seen)), tuple(sorted(grounded))


@dataclass(frozen=True, slots=True)
class ConstructorQuotient:
    operations: tuple[LiteralOperation, ...]
    A_producers: tuple[ProducerRow, ...]
    T_producers: tuple[ProducerRow, ...]
    projected_sccs: tuple[tuple[TermKey, ...], ...]
    named_scc: tuple[TermKey, ...]
    named_scc_live_terms: tuple[TermKey, ...]
    and_layers: tuple[tuple[TermKey, ...], ...]
    and_fixed_terms: tuple[TermKey, ...]
    grounded_operation_ids: tuple[str, ...]
    producer_repair_normal_forms: tuple[ExternalNormalForm, ...]

    @property
    def novel_normal_forms(self) -> tuple[ExternalNormalForm, ...]:
        return tuple(row for row in self.producer_repair_normal_forms
                     if row.novel)

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        data: dict[str, object] = {
            "schema": "plan21_constructor_absorption_quotient_v1",
            "operation_count": len(self.operations),
            "a_producer_count": len(self.A_producers),
            "t_producer_count": len(self.T_producers),
            "grounded_a_producer_count": sum(
                row.grounded for row in self.A_producers
            ),
            "A_producer_count": len(self.A_producers),
            "T_producer_count": len(self.T_producers),
            "A_grounded_producer_count": sum(row.grounded for row in self.A_producers),
            "T_best_missing_source_count": min(
                len(row.missing_required_terms) for row in self.T_producers
            ),
            "projected_scc_count": len(self.projected_sccs),
            "projected_named_scc_term_count": len(self.named_scc),
            "projected_named_scc_grounded_term_count": len(
                set(self.named_scc) & set(self.and_fixed_terms)
            ),
            "named_scc_term_count": len(self.named_scc),
            "named_scc_live_term_count": len(self.named_scc_live_terms),
            "named_scc_has_grounded_named_producer": any(
                row.operation.operation_id in self.grounded_operation_ids
                for row in self.A_producers + self.T_producers
            ),
            "and_layer_counts": [len(row) for row in self.and_layers],
            "foundation_and_layer_counts": [len(row)
                                            for row in self.and_layers],
            "and_fixed_term_count": len(self.and_fixed_terms),
            "foundation_and_fixed_term_count": len(self.and_fixed_terms),
            "normal_forms": [row.to_data()
                             for row in self.producer_repair_normal_forms],
            "novel_normal_form_count": len(self.novel_normal_forms),
        }
        if include_rows:
            data.update({
                "operations": [row.to_data() for row in self.operations],
                "A_producers": [row.to_data() for row in self.A_producers],
                "T_producers": [row.to_data() for row in self.T_producers],
                "projected_sccs": [
                    [_term_data(term) for term in component]
                    for component in self.projected_sccs
                ],
                "named_scc": [_term_data(row) for row in self.named_scc],
                "named_scc_live_terms": [
                    _term_data(row) for row in self.named_scc_live_terms
                ],
                "and_layers": [[_term_data(term) for term in layer]
                               for layer in self.and_layers],
                "and_fixed_terms": [_term_data(row)
                                    for row in self.and_fixed_terms],
                "grounded_operation_ids": list(self.grounded_operation_ids),
            })
        data["quotient_sha256"] = stable_digest(data)
        return data


@lru_cache(maxsize=1)
def compile_constructor_quotient() -> ConstructorQuotient:
    bindings = compile_named_bindings()
    operations = _all_foundation_operations(bindings.foundation)
    live = {witness_class(row): row for row in bindings.source_terms}

    def producers(name: str, target: TermWitness) -> tuple[ProducerRow, ...]:
        target_class = witness_class(target)
        rows = []
        for operation in operations:
            if target_class not in {
                witness_class(row) for row in operation.produced_terms
            }:
                continue
            live_required = tuple(row for row in operation.required_terms
                                  if witness_class(row) in live)
            missing = tuple(row for row in operation.required_terms
                            if witness_class(row) not in live)
            rows.append(ProducerRow(name, operation, live_required, missing))
        return tuple(sorted(rows, key=lambda row: row.operation.operation_id))

    A_producers = producers("A", bindings.A)
    T_producers = producers("T", bindings.T)
    _require(len(A_producers) == 3 and len(T_producers) == 3,
             "full-witness A/T producer population changed")
    components = _projected_sccs(operations)
    named = next(row for row in components if bindings.A.term_key in row)
    _require(bindings.T.term_key in named,
             "A and T left their projected constructor SCC")
    source_keys = set(bindings.source_term_keys)
    named_live = tuple(sorted(source_keys & set(named)))
    layers, fixed, grounded = _and_closure(
        operations, bindings.source_term_keys,
    )
    forms = tuple(
        external_normal_form(row.operation, bindings.repair_direction, operations)
        for row in T_producers
    )
    by_producer = {row.producer_id: row for row in forms}
    _require(
        len(named) == 38 and len(named_live) == 1
        and tuple(len(row) for row in layers) == (32, 4, 5, 0)
        and len(fixed) == 66
        and not any(row.grounded for row in A_producers)
        and min(len(row.missing_required_terms) for row in T_producers) == 1
        and not any(row.operation.operation_id in set(grounded)
                    for row in A_producers + T_producers)
        and by_producer[
            "289508ca00f33a2687e2962f09acd9b65f267d0f71fc8b42b16c7526b8845d4c"
        ].identity
        and any(alias.startswith("0a9dbacd") for alias in by_producer[
            "54b49a5c4d54a39aaa50ed8583e9a2f37cf1aed3881a2b403b6ff0b0cf5985da"
        ].alias_operation_ids)
        and any(alias.startswith("37baabcc") for alias in by_producer[
            "9b0124280f1e0582fa9199ba8587c44ed14231770f7a136af11c7ec5d147ca18"
        ].alias_operation_ids)
        and not any(row.novel for row in forms),
        "producer/repair absorption aliases changed",
    )
    return ConstructorQuotient(
        operations, A_producers, T_producers, components, named, named_live,
        layers, fixed, grounded, forms,
    )


@dataclass(frozen=True, slots=True)
class ZeroOperation:
    operation_id: str
    tier: str
    required_terms: tuple[TermWitness, ...]
    produced_terms: tuple[TermWitness, ...]
    provenance_ids: tuple[str, ...]
    registry_object: object = field(compare=False, repr=False)

    @property
    def production_id(self) -> str:
        return self.operation_id

    @property
    def required_term_keys(self) -> tuple[TermKey, ...]:
        return tuple(row.term_key for row in self.required_terms)

    @property
    def produced_term_keys(self) -> tuple[TermKey, ...]:
        return tuple(row.term_key for row in self.produced_terms)

    def __post_init__(self) -> None:
        _require(
            self.tier in {"Z1", "Z2-learned"}
            and self.required_terms and self.produced_terms
            and term_sum(self.required_terms) == term_sum(self.produced_terms),
            "zero-relation row lost its literal exact equality",
        )

    def to_data(self) -> dict[str, object]:
        return {
            "operation_id": self.operation_id,
            "tier": self.tier,
            "required_terms": [row.to_data() for row in self.required_terms],
            "produced_terms": [row.to_data() for row in self.produced_terms],
            "provenance_ids": list(self.provenance_ids),
        }


def _zero_operation(
    value: object, tier: str,
    intern: dict[tuple[object, ...], TermWitness] | None = None,
) -> ZeroOperation:
    grammar = getattr(value, "grammar_production", value)
    terms = tuple(getattr(grammar, "terms"))

    def operand(term: ExactPresentationTerm) -> TermWitness:
        key = (term.column_index, term.unsigned_entries, term.factors)
        if intern is not None and key in intern:
            return intern[key]
        witness = _operand_witness(term)
        if intern is None:
            return witness
        intern[key] = witness
        return witness

    required = _canonical_witnesses(
        operand(row) for row in terms
        if row.presentation_sign == -1
    )
    produced = _canonical_witnesses(
        operand(row) for row in terms
        if row.presentation_sign == 1
    )
    operation_id = str(getattr(value, "production_id"))
    _require(
        tuple(row.term_key for row in required)
        == tuple(getattr(value, "required_terms"))
        and tuple(row.term_key for row in produced)
        == tuple(getattr(value, "produced_terms"))
        and tuple(getattr(value, "boundary_entries")) == (),
        "zero-relation factors disagree with its TermKey sides",
    )
    return ZeroOperation(
        operation_id, tier, required, produced,
        tuple(getattr(value, "provenance_ids")), value,
    )


@dataclass(frozen=True, slots=True)
class ProducerCutRow:
    target_name: str
    operation_id: str
    required_terms: tuple[TermWitness, ...]
    produced_terms: tuple[TermWitness, ...]
    missing_prerequisites: tuple[TermKey, ...]
    missing_outside_fixed_point: tuple[TermKey, ...]

    @property
    def endpoint_reachable(self) -> bool:
        return not self.missing_prerequisites

    def to_data(self) -> dict[str, object]:
        return {
            "target": self.target_name,
            "operation_id": self.operation_id,
            "required_terms": [row.to_data() for row in self.required_terms],
            "produced_terms": [row.to_data() for row in self.produced_terms],
            "missing_prerequisites": [
                _term_data(row) for row in self.missing_prerequisites
            ],
            "missing_outside_fixed_point": [
                _term_data(row) for row in self.missing_outside_fixed_point
            ],
            "endpoint_reachable": self.endpoint_reachable,
        }


@dataclass(frozen=True, slots=True)
class ZeroClosureTier:
    name: str
    operations: tuple[ZeroOperation, ...]
    new_operations: tuple[ZeroOperation, ...]
    source_terms: tuple[TermKey, ...]
    layers: tuple[tuple[TermKey, ...], ...]
    fixed_terms: tuple[TermKey, ...]
    grounded_operation_ids: tuple[str, ...]
    source_ready_operations: tuple[ZeroOperation, ...]
    producer_cut: tuple[ProducerCutRow, ...]

    @property
    def layer_counts(self) -> tuple[int, ...]:
        return tuple(len(row) for row in self.layers)

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        data: dict[str, object] = {
            "name": self.name,
            "operation_count": len(self.operations),
            "new_operation_count": len(self.new_operations),
            "source_term_count": len(self.source_terms),
            "layer_counts": list(self.layer_counts),
            "fixed_term_count": len(self.fixed_terms),
            "grounded_operation_count": len(self.grounded_operation_ids),
            "source_ready_operation_count": len(self.source_ready_operations),
            "A_producer_count": sum(row.target_name == "A"
                                    for row in self.producer_cut),
            "T_producer_count": sum(row.target_name == "T"
                                    for row in self.producer_cut),
            "reached_A": any(row.target_name == "A" and row.endpoint_reachable
                             for row in self.producer_cut),
            "reached_T": any(row.target_name == "T" and row.endpoint_reachable
                             for row in self.producer_cut),
        }
        if include_rows:
            data.update({
                "operations": [row.to_data() for row in self.operations],
                "new_operations": [row.to_data() for row in self.new_operations],
                "source_terms": [_term_data(row) for row in self.source_terms],
                "layers": [[_term_data(term) for term in layer]
                           for layer in self.layers],
                "fixed_terms": [_term_data(row) for row in self.fixed_terms],
                "grounded_operation_ids": list(self.grounded_operation_ids),
                "source_ready_operations": [
                    row.to_data() for row in self.source_ready_operations
                ],
                "producer_cut": [row.to_data() for row in self.producer_cut],
            })
        data["closure_sha256"] = stable_digest(data)
        return data


@dataclass(frozen=True, slots=True)
class ZeroClosureAtlas:
    z1: ZeroClosureTier
    z2: ZeroClosureTier

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        data = {
            "schema": "plan21_zero_relation_closure_atlas_v1",
            "z1": self.z1.to_data(include_rows=include_rows),
            "z2": self.z2.to_data(include_rows=include_rows),
            "z2_adds_reached_terms": tuple(self.z2.fixed_terms)
            != tuple(self.z1.fixed_terms),
        }
        data["atlas_sha256"] = stable_digest(data)
        return data


@dataclass(frozen=True, slots=True)
class ChartOneHoleRow:
    """One exact chart item blocked only by the common 61258 operand."""

    item_id: str
    context_result_id: str
    normal_form_id: str
    open_leaf_ids: tuple[str, ...]
    zero_step_ids: tuple[str, ...]

    def __post_init__(self) -> None:
        _require(
            all(type(value) is str and len(value) == 64 for value in (
                self.item_id, self.context_result_id, self.normal_form_id,
                *self.open_leaf_ids, *self.zero_step_ids,
            ))
            and len(self.open_leaf_ids) == len(self.zero_step_ids) == 2,
            "chart one-hole provenance is malformed",
        )

    def to_data(self) -> dict[str, object]:
        return {
            "item_id": self.item_id,
            "context_result_id": self.context_result_id,
            "normal_form_id": self.normal_form_id,
            "open_leaf_ids": list(self.open_leaf_ids),
            "zero_step_ids": list(self.zero_step_ids),
            "required_side_size": 1,
            "zero_step_depth": 2,
            "reason": "required_exact_source_absent",
        }


@dataclass(frozen=True, slots=True)
class ContextIncidence:
    """One literal full-factor incidence of the chart obstruction."""

    relation_id: str
    family: str
    kind: str
    side: str
    required_terms: tuple[TermWitness, ...]
    produced_terms: tuple[TermWitness, ...]
    boundary_entries: SparseEntries
    goal_pair: tuple[int, int] | None
    provenance_ids: tuple[str, ...]
    obstruction: TermWitness
    registry_object: object = field(compare=False, repr=False)

    def __post_init__(self) -> None:
        _require(
            type(self.relation_id) is str and len(self.relation_id) == 64
            and self.family in {"open", "zero"}
            and self.side in {"required", "produced"}
            and self.required_terms and self.produced_terms
            and self.provenance_ids == tuple(sorted(set(self.provenance_ids)))
            and add_sparse(
                *(row.entries for row in self.produced_terms),
                *(negate_sparse(row.entries) for row in self.required_terms),
            ) == self.boundary_entries,
            "context incidence lost its literal equality",
        )
        side = (self.required_terms if self.side == "required"
                else self.produced_terms)
        _require(
            sum(witness_class(row) == witness_class(self.obstruction)
                for row in side) >= 1,
            "context incidence does not contain the obstruction factor class",
        )
        _require(
            (self.family == "open" and bool(self.boundary_entries)
             and self.goal_pair is not None
             and self.kind in {
                 "primitive_open", "plan14_open_variant",
                 "junction_transport",
             })
            or (self.family == "zero" and not self.boundary_entries
                and self.goal_pair is None
                and self.kind in {"Z1", "Z2-learned"}),
            "context incidence family metadata is inconsistent",
        )

    def to_data(self) -> dict[str, object]:
        return {
            "relation_id": self.relation_id,
            "family": self.family,
            "kind": self.kind,
            "side": self.side,
            "required_terms": [row.to_data() for row in self.required_terms],
            "produced_terms": [row.to_data() for row in self.produced_terms],
            "boundary_entries": [list(row) for row in self.boundary_entries],
            "goal_pair": (None if self.goal_pair is None
                          else list(self.goal_pair)),
            "provenance_ids": list(self.provenance_ids),
        }


def _unoriented_witness_pair_payload(
    required: Sequence[TermWitness], produced: Sequence[TermWitness],
    *, schema: str = "plan21_unoriented_zero_interface_pair_v1",
) -> dict[str, object]:
    directed = (_side_class_key(required), _side_class_key(produced))
    left, right = min(directed, tuple(reversed(directed)))
    return {
        "schema": schema,
        "endpoint_sides": [
            [row.to_data() for row in left],
            [row.to_data() for row in right],
        ],
    }


@dataclass(frozen=True, slots=True)
class ZeroInterfacePair:
    """The two exact orientations of one 61258 zero-interface equality."""

    pair_id: str
    relation_family_id: str
    producer: ContextIncidence
    consumer: ContextIncidence
    missing_prerequisites: tuple[TermWitness, ...]
    immediate_named_dependencies: tuple[str, ...]
    paired_consumer_is_a_cut: bool

    @staticmethod
    def _canonical_payload(
        producer: ContextIncidence, consumer: ContextIncidence,
    ) -> dict[str, object]:
        producer_sides = (
            _side_class_key(producer.required_terms),
            _side_class_key(producer.produced_terms),
        )
        consumer_sides = (
            _side_class_key(consumer.required_terms),
            _side_class_key(consumer.produced_terms),
        )
        _require(producer_sides == tuple(reversed(consumer_sides)),
                 "zero-interface orientations are not exact inverses")
        return _unoriented_witness_pair_payload(
            producer.required_terms, producer.produced_terms,
        )

    def __post_init__(self) -> None:
        _require(
            type(self.relation_family_id) is str
            and len(self.relation_family_id) == 64
            and type(self.pair_id) is str and len(self.pair_id) == 64
            and self.pair_id == stable_digest(self._canonical_payload(
                self.producer, self.consumer
            ))
            and self.producer.family == self.consumer.family == "zero"
            and self.producer.side == "produced"
            and self.consumer.side == "required"
            and _side_class_key(self.producer.required_terms)
            == _side_class_key(self.consumer.produced_terms)
            and _side_class_key(self.producer.produced_terms)
            == _side_class_key(self.consumer.required_terms)
            and self.missing_prerequisites
            == tuple(sorted(self.missing_prerequisites,
                            key=lambda row: row.term_key))
            and self.immediate_named_dependencies
            == tuple(sorted(set(self.immediate_named_dependencies)))
            and set(self.immediate_named_dependencies)
            <= {"A", "T", "61258"},
            "zero-interface inverse pair is malformed",
        )

    @property
    def target_independent_at_immediate_cut(self) -> bool:
        return (not self.immediate_named_dependencies
                and not self.paired_consumer_is_a_cut)

    def to_data(self) -> dict[str, object]:
        return {
            "pair_id": self.pair_id,
            "relation_family_id": self.relation_family_id,
            "producer_id": self.producer.relation_id,
            "consumer_id": self.consumer.relation_id,
            "producer_required_columns": [
                row.column for row in self.producer.required_terms
            ],
            "producer_produced_columns": [
                row.column for row in self.producer.produced_terms
            ],
            "missing_prerequisites": [
                row.to_data() for row in self.missing_prerequisites
            ],
            "missing_prerequisite_count": len(self.missing_prerequisites),
            "grounding_depth": None,
            "endpoint_reachable": False,
            "immediate_named_dependencies": list(
                self.immediate_named_dependencies
            ),
            "paired_consumer_is_a_cut": self.paired_consumer_is_a_cut,
            "target_independent_at_immediate_cut": (
                self.target_independent_at_immediate_cut
            ),
        }


@dataclass(frozen=True, slots=True)
class SignedK4Edge:
    """One middle-factor edge and every full signing used at that edge."""

    role: str
    vertices: tuple[int, int]
    column: int
    base_witness: TermWitness
    variant_witnesses: tuple[TermWitness, ...]

    def __post_init__(self) -> None:
        witnesses = (self.base_witness,) + self.variant_witnesses
        expected_mask = (1 << self.vertices[0]) | (1 << self.vertices[1])
        _require(
            self.role in {"A", "m", "T", "X", "R1", "R2"}
            and self.vertices[0] < self.vertices[1]
            and set(self.vertices) <= {0, 2, 3, 5}
            and all(row.column == self.column for row in witnesses)
            and all(row.support_masks[1] == expected_mask
                    for row in witnesses)
            and len({witness_class(row) for row in witnesses})
            == len(witnesses)
            and len(witnesses) == 2
            and {_signed_k4_edge_sign(row, self.vertices)
                 for row in witnesses} == {-1, 1},
            "signed K4 edge lost its support or full signing classes",
        )

    @property
    def witnesses(self) -> tuple[TermWitness, ...]:
        return (self.base_witness,) + self.variant_witnesses

    @property
    def signed_witnesses(self) -> tuple[tuple[int, TermWitness], ...]:
        return tuple(sorted(
            ((_signed_k4_edge_sign(row, self.vertices), row)
             for row in self.witnesses),
            key=lambda pair: pair[0],
        ))

    def to_data(self) -> dict[str, object]:
        return {
            "role": self.role,
            "vertices": list(self.vertices),
            "column": self.column,
            "base_witness": self.base_witness.to_data(),
            "variant_witnesses": [
                row.to_data() for row in self.variant_witnesses
            ],
            "signed_witnesses": [
                {
                    "edge_sign": sign,
                    "witness_class_id": _signed_k4_witness_id(row),
                    "witness": row.to_data(),
                }
                for sign, row in self.signed_witnesses
            ],
            "witness_count": len(self.witnesses),
        }


_SIGNED_K4_EDGE_SPECS: tuple[
    tuple[str, tuple[int, int], int], ...
] = (
    ("A", (0, 2), 61_213),
    ("m", (2, 5), 61_933),
    ("T", (0, 5), 61_348),
    ("X", (0, 3), 61_258),
    ("R1", (2, 3), 61_843),
    ("R2", (3, 5), 62_158),
)
_SIGNED_K4_FACE_SPECS: tuple[
    tuple[str, tuple[int, int, int], tuple[str, str, str]], ...
] = (
    ("outer_A_m_T", (0, 2, 5), ("A", "m", "T")),
    ("left_A_X_R1", (0, 2, 3), ("A", "X", "R1")),
    ("right_T_X_R2", (0, 3, 5), ("T", "X", "R2")),
    ("remaining_m_R1_R2", (2, 3, 5), ("m", "R1", "R2")),
)
_SIGNED_K4_ROLE_BY_MASK = {
    (1 << vertices[0]) | (1 << vertices[1]): role
    for role, vertices, _ in _SIGNED_K4_EDGE_SPECS
}
_SIGNED_K4_VERTICES_BY_ROLE = {
    role: vertices for role, vertices, _ in _SIGNED_K4_EDGE_SPECS
}
_SIGNED_K4_ROLE_BY_VERTICES = {
    vertices: role for role, vertices, _ in _SIGNED_K4_EDGE_SPECS
}
_SIGNED_K4_ROLE_ORDER = {
    role: index for index, (role, _, _) in enumerate(_SIGNED_K4_EDGE_SPECS)
}


def _signed_k4_edge_sign(
    witness: TermWitness, vertices: tuple[int, int] | None = None,
) -> int:
    """Return the literal +/- sign joining the two middle vertices."""

    role = _SIGNED_K4_ROLE_BY_MASK.get(witness.support_masks[1])
    _require(role is not None, "witness is not an edge of the signed K4")
    expected = _SIGNED_K4_VERTICES_BY_ROLE[role]
    _require(vertices is None or vertices == expected,
             "signed K4 edge role and vertices disagree")
    middle = witness_class(witness).canonical_factors[1]
    left, right = expected
    _require(
        middle[left] == 1 and middle[right] in {-1, 1}
        and all(value == 0 for index, value in enumerate(middle)
                if index not in expected),
        "signed K4 middle factor is not a normalized binary edge",
    )
    return middle[right]


def _signed_k4_witness_id(witness: TermWitness) -> str:
    return stable_digest({
        "schema": "plan21_signed_k4_witness_class_v1",
        "witness_class": witness_class(witness).to_data(),
    })


def _signed_k4_edge_signs(
    witnesses: Sequence[TermWitness],
) -> tuple[tuple[str, int], ...]:
    rows = []
    for witness in witnesses:
        role = _SIGNED_K4_ROLE_BY_MASK.get(witness.support_masks[1])
        _require(role is not None, "face contains a non-K4 witness")
        rows.append((role, _signed_k4_edge_sign(witness)))
    _require(len(rows) == 3 and len({role for role, _ in rows}) == 3,
             "signed K4 face must use three distinct edges")
    return tuple(sorted(rows, key=lambda row: _SIGNED_K4_ROLE_ORDER[row[0]]))


def _signed_k4_signing_name(signs: Sequence[tuple[str, int]]) -> str:
    return "__".join(
        f"{role}_{'plus' if sign == 1 else 'minus'}"
        for role, sign in signs
    )


def _signed_k4_face_defect(
    vertices: tuple[int, int, int], signs: Mapping[str, int],
) -> int:
    """Return +1 precisely for a locally flat triangular signing."""

    left, middle, right = vertices
    role_lm = _SIGNED_K4_ROLE_BY_VERTICES[(left, middle)]
    role_mr = _SIGNED_K4_ROLE_BY_VERTICES[(middle, right)]
    role_lr = _SIGNED_K4_ROLE_BY_VERTICES[(left, right)]
    return -signs[role_lm] * signs[role_mr] * signs[role_lr]


@dataclass(frozen=True, slots=True)
class SignedK4FaceFamily:
    """One signed triangular identity and all registered orientations."""

    face_name: str
    variant_name: str
    edge_signs: tuple[tuple[str, int], ...]
    relation_pair_id: str
    relation_family_ids: tuple[str, ...]
    forward_operation_ids: tuple[str, ...]
    reverse_operation_ids: tuple[str, ...]
    required_terms: tuple[TermWitness, ...]
    produced_terms: tuple[TermWitness, ...]

    def __post_init__(self) -> None:
        expected = stable_digest(_unoriented_witness_pair_payload(
            self.required_terms, self.produced_terms,
        ))
        computed_signs = _signed_k4_edge_signs(
            self.required_terms + self.produced_terms
        )
        _require(
            self.face_name in {
                "outer_A_m_T", "left_A_X_R1", "right_T_X_R2",
                "remaining_m_R1_R2",
            }
            and self.variant_name == _signed_k4_signing_name(computed_signs)
            and self.edge_signs == computed_signs
            and self.relation_pair_id == expected
            and self.relation_family_ids
            == tuple(sorted(set(self.relation_family_ids)))
            and self.forward_operation_ids
            == tuple(sorted(set(self.forward_operation_ids)))
            and self.reverse_operation_ids
            == tuple(sorted(set(self.reverse_operation_ids)))
            and self.forward_operation_ids and self.reverse_operation_ids
            and len(self.required_terms) == 2
            and len(self.produced_terms) == 1
            and term_sum(self.required_terms) == term_sum(self.produced_terms),
            "signed K4 face family is not a replayable inverse pair",
        )

    def to_data(self) -> dict[str, object]:
        return {
            "face_name": self.face_name,
            "variant_name": self.variant_name,
            "edge_signs": [[role, sign] for role, sign in self.edge_signs],
            "relation_pair_id": self.relation_pair_id,
            "relation_family_ids": list(self.relation_family_ids),
            "forward_operation_ids": list(self.forward_operation_ids),
            "reverse_operation_ids": list(self.reverse_operation_ids),
            "required_terms": [row.to_data() for row in self.required_terms],
            "produced_terms": [row.to_data() for row in self.produced_terms],
        }


@dataclass(frozen=True, slots=True)
class SignedK4Face:
    name: str
    vertices: tuple[int, int, int]
    edge_roles: tuple[str, str, str]
    families: tuple[SignedK4FaceFamily, ...]
    face_id: str

    def __post_init__(self) -> None:
        payload = {
            "schema": "plan21_signed_k4_face_v1",
            "name": self.name,
            "vertices": list(self.vertices),
            "edge_roles": list(self.edge_roles),
            "family_pair_ids": [row.relation_pair_id
                                for row in self.families],
        }
        _require(
            self.name in {
                "outer_A_m_T", "left_A_X_R1", "right_T_X_R2",
                "remaining_m_R1_R2",
            }
            and self.vertices == tuple(sorted(self.vertices))
            and len(set(self.vertices)) == 3
            and set(self.vertices) <= {0, 2, 3, 5}
            and len(set(self.edge_roles)) == 3
            and all(row.face_name == self.name for row in self.families)
            and len(self.families) == 4
            and self.families == tuple(sorted(
                self.families, key=lambda row: row.relation_pair_id,
            ))
            and len({row.relation_pair_id for row in self.families}) == 4
            and all(
                set(dict(row.edge_signs)) == set(self.edge_roles)
                and _signed_k4_face_defect(
                    self.vertices, dict(row.edge_signs),
                ) == 1
                for row in self.families
            )
            and len({row.edge_signs for row in self.families}) == 4
            and self.face_id == stable_digest(payload),
            "signed K4 face is malformed",
        )

    @classmethod
    def create(
        cls, name: str, vertices: tuple[int, int, int],
        edge_roles: tuple[str, str, str],
        families: tuple[SignedK4FaceFamily, ...],
    ) -> "SignedK4Face":
        payload = {
            "schema": "plan21_signed_k4_face_v1",
            "name": name,
            "vertices": list(vertices),
            "edge_roles": list(edge_roles),
            "family_pair_ids": [row.relation_pair_id for row in families],
        }
        return cls(name, vertices, edge_roles, families,
                   stable_digest(payload))

    def to_data(self) -> dict[str, object]:
        return {
            "name": self.name,
            "vertices": list(self.vertices),
            "edge_roles": list(self.edge_roles),
            "families": [row.to_data() for row in self.families],
            "face_id": self.face_id,
        }


@dataclass(frozen=True, slots=True)
class SignedK4FlatSector:
    """One literal globally flat edge signing; never an action quotient."""

    edge_signs: tuple[tuple[str, int], ...]
    witness_class_ids: tuple[tuple[str, str], ...]
    pinned_label: str | None
    sector_id: str

    def __post_init__(self) -> None:
        signs = dict(self.edge_signs)
        payload = {
            "schema": "plan21_signed_k4_flat_sector_v1",
            "edge_signs": [[role, sign] for role, sign in self.edge_signs],
            "witness_class_ids": [list(row)
                                  for row in self.witness_class_ids],
            "pinned_label": self.pinned_label,
        }
        _require(
            tuple(role for role, _ in self.edge_signs)
            == tuple(row[0] for row in _SIGNED_K4_EDGE_SPECS)
            and set(signs.values()) <= {-1, 1}
            and tuple(role for role, _ in self.witness_class_ids)
            == tuple(signs)
            and self.pinned_label in {None, "base", "alternate"}
            and all(
                _signed_k4_face_defect(vertices, signs) == 1
                for _, vertices, _ in _SIGNED_K4_FACE_SPECS
            )
            and self.sector_id == stable_digest(payload),
            "signed K4 flat sector is malformed",
        )

    @classmethod
    def create(
        cls, edge_signs: tuple[tuple[str, int], ...],
        witness_class_ids: tuple[tuple[str, str], ...],
        pinned_label: str | None,
    ) -> "SignedK4FlatSector":
        payload = {
            "schema": "plan21_signed_k4_flat_sector_v1",
            "edge_signs": [[role, sign] for role, sign in edge_signs],
            "witness_class_ids": [list(row) for row in witness_class_ids],
            "pinned_label": pinned_label,
        }
        return cls(edge_signs, witness_class_ids, pinned_label,
                   stable_digest(payload))

    def to_data(self) -> dict[str, object]:
        return {
            "edge_signs": [[role, sign] for role, sign in self.edge_signs],
            "witness_class_ids": [list(row)
                                  for row in self.witness_class_ids],
            "pinned_label": self.pinned_label,
            "sector_id": self.sector_id,
        }


@dataclass(frozen=True, slots=True)
class SignedK4MacroPath:
    """One exact two-step derivation of the pinned 2<->2 macro."""

    name: str
    direction: str
    operation_ids: tuple[str, str]
    term_count_trace: tuple[int, int, int]
    output_owner_sources: tuple[tuple[str, tuple[str, ...]], ...]
    path_id: str

    def __post_init__(self) -> None:
        payload = {
            "schema": "plan21_signed_k4_macro_path_v1",
            "name": self.name,
            "direction": self.direction,
            "operation_ids": list(self.operation_ids),
            "term_count_trace": list(self.term_count_trace),
            "output_owner_sources": [
                [role, list(sources)]
                for role, sources in self.output_owner_sources
            ],
        }
        _require(
            self.name in {
                "outer_then_left", "remaining_then_right",
                "left_then_outer_inverse", "right_then_remaining_inverse",
            }
            and self.direction in {"forward", "reverse"}
            and len(set(self.operation_ids)) == 2
            and self.term_count_trace in {(2, 1, 2), (2, 3, 2)}
            and self.output_owner_sources
            == tuple(sorted(self.output_owner_sources))
            and all(sources == tuple(sorted(set(sources)))
                    for _, sources in self.output_owner_sources)
            and self.path_id == stable_digest(payload),
            "signed K4 macro path is malformed",
        )

    @classmethod
    def create(
        cls, name: str, direction: str,
        operation_ids: tuple[str, str],
        term_count_trace: tuple[int, int, int],
        output_owner_sources: tuple[tuple[str, tuple[str, ...]], ...],
    ) -> "SignedK4MacroPath":
        ordered_owners = tuple(sorted(output_owner_sources))
        payload = {
            "schema": "plan21_signed_k4_macro_path_v1",
            "name": name,
            "direction": direction,
            "operation_ids": list(operation_ids),
            "term_count_trace": list(term_count_trace),
            "output_owner_sources": [
                [role, list(sources)] for role, sources in ordered_owners
            ],
        }
        return cls(name, direction, operation_ids, term_count_trace,
                   ordered_owners, stable_digest(payload))

    def to_data(self) -> dict[str, object]:
        return {
            "name": self.name,
            "direction": self.direction,
            "operation_ids": list(self.operation_ids),
            "term_count_trace": list(self.term_count_trace),
            "peak_local_arity": max(self.term_count_trace),
            "output_owner_sources": [
                [role, list(sources)]
                for role, sources in self.output_owner_sources
            ],
            "path_id": self.path_id,
        }


@dataclass(frozen=True, slots=True)
class SignedK4DerivedMacro:
    """The parser-derived equality shared by two K4 face schedules."""

    required_terms: tuple[TermWitness, TermWitness]
    produced_terms: tuple[TermWitness, TermWitness]
    forward_paths: tuple[SignedK4MacroPath, SignedK4MacroPath]
    reverse_paths: tuple[SignedK4MacroPath, SignedK4MacroPath]
    literal_registry_operation_ids: tuple[str, ...]
    source_expansion_operation_id: str
    owner_transport_path_dependent: bool
    macro_id: str

    def __post_init__(self) -> None:
        payload = {
            "schema": "plan21_signed_k4_derived_macro_v1",
            "required_witness_class_ids": [
                _signed_k4_witness_id(row) for row in self.required_terms
            ],
            "produced_witness_class_ids": [
                _signed_k4_witness_id(row) for row in self.produced_terms
            ],
            "forward_path_ids": [row.path_id for row in self.forward_paths],
            "reverse_path_ids": [row.path_id for row in self.reverse_paths],
            "literal_registry_operation_ids": list(
                self.literal_registry_operation_ids
            ),
            "source_expansion_operation_id": self.source_expansion_operation_id,
            "owner_transport_path_dependent": (
                self.owner_transport_path_dependent
            ),
        }
        _require(
            len(self.required_terms) == len(self.produced_terms) == 2
            and term_sum(self.required_terms) == term_sum(self.produced_terms)
            and tuple(row.name for row in self.forward_paths)
            == ("outer_then_left", "remaining_then_right")
            and tuple(row.name for row in self.reverse_paths)
            == ("left_then_outer_inverse", "right_then_remaining_inverse")
            and all(row.direction == "forward" for row in self.forward_paths)
            and all(row.direction == "reverse" for row in self.reverse_paths)
            and not self.literal_registry_operation_ids
            and self.source_expansion_operation_id
            in self.forward_paths[1].operation_ids
            and self.owner_transport_path_dependent is True
            and self.forward_paths[0].output_owner_sources
            != self.forward_paths[1].output_owner_sources
            and self.macro_id == stable_digest(payload),
            "signed K4 derived macro is malformed",
        )

    @classmethod
    def create(
        cls, required_terms: tuple[TermWitness, TermWitness],
        produced_terms: tuple[TermWitness, TermWitness],
        forward_paths: tuple[SignedK4MacroPath, SignedK4MacroPath],
        reverse_paths: tuple[SignedK4MacroPath, SignedK4MacroPath],
        literal_registry_operation_ids: tuple[str, ...],
        source_expansion_operation_id: str,
    ) -> "SignedK4DerivedMacro":
        payload = {
            "schema": "plan21_signed_k4_derived_macro_v1",
            "required_witness_class_ids": [
                _signed_k4_witness_id(row) for row in required_terms
            ],
            "produced_witness_class_ids": [
                _signed_k4_witness_id(row) for row in produced_terms
            ],
            "forward_path_ids": [row.path_id for row in forward_paths],
            "reverse_path_ids": [row.path_id for row in reverse_paths],
            "literal_registry_operation_ids": list(
                literal_registry_operation_ids
            ),
            "source_expansion_operation_id": source_expansion_operation_id,
            "owner_transport_path_dependent": True,
        }
        return cls(
            required_terms, produced_terms, forward_paths, reverse_paths,
            literal_registry_operation_ids, source_expansion_operation_id,
            True, stable_digest(payload),
        )

    def to_data(self) -> dict[str, object]:
        return {
            "schema": "plan21_signed_k4_derived_macro_v1",
            "required_terms": [row.to_data() for row in self.required_terms],
            "produced_terms": [row.to_data() for row in self.produced_terms],
            "forward_paths": [row.to_data() for row in self.forward_paths],
            "reverse_paths": [row.to_data() for row in self.reverse_paths],
            "literal_registry_operation_ids": list(
                self.literal_registry_operation_ids
            ),
            "literal_registry_operation_count": len(
                self.literal_registry_operation_ids
            ),
            "source_expansion_operation_id": self.source_expansion_operation_id,
            "coefficientwise_replayed": True,
            "owner_transport_path_dependent": (
                self.owner_transport_path_dependent
            ),
            "authorizes_coordinate_application": False,
            "macro_id": self.macro_id,
        }


@dataclass(frozen=True, slots=True)
class SignedK4Context:
    """The exact middle-factor tetrahedron exposed by the 61258 cut."""

    middle_vertices: tuple[int, int, int, int]
    middle_vertex_labels: tuple[str, str, str, str]
    common_outer_factors: tuple[tuple[int, ...], tuple[int, ...]]
    edges: tuple[SignedK4Edge, ...]
    faces: tuple[SignedK4Face, ...]
    pinned_family_pair_ids: tuple[str, ...]
    flat_sectors: tuple[SignedK4FlatSector, ...]
    pinned_sector_switch_vertices: tuple[int, int]
    derived_critical_pair_macro: SignedK4DerivedMacro
    context_id: str

    def __post_init__(self) -> None:
        edge_by_role = {row.role: row for row in self.edges}
        face_by_name = {row.name: row for row in self.faces}
        witnesses = tuple(row for edge in self.edges for row in edge.witnesses)
        payload = {
            "schema": "plan21_signed_middle_factor_k4_v2",
            "middle_vertices": list(self.middle_vertices),
            "middle_vertex_labels": list(self.middle_vertex_labels),
            "common_outer_factors": [list(row)
                                     for row in self.common_outer_factors],
            "edge_rows": [row.to_data() for row in self.edges],
            "face_ids": [row.face_id for row in self.faces],
            "pinned_family_pair_ids": list(self.pinned_family_pair_ids),
            "flat_sector_ids": [row.sector_id for row in self.flat_sectors],
            "pinned_sector_switch_vertices": list(
                self.pinned_sector_switch_vertices
            ),
            "derived_critical_pair_macro_id": (
                self.derived_critical_pair_macro.macro_id
            ),
        }
        operation_ids = tuple(
            value
            for face in self.faces
            for family in face.families
            for value in (family.forward_operation_ids
                          + family.reverse_operation_ids)
        )
        pinned_sectors = tuple(
            row for row in self.flat_sectors if row.pinned_label is not None
        )
        _require(
            self.middle_vertices == (0, 2, 3, 5)
            and self.middle_vertex_labels == ("00", "02", "10", "12")
            and tuple(row.role for row in self.edges)
            == ("A", "m", "T", "X", "R1", "R2")
            and set(edge_by_role) == {"A", "m", "T", "X", "R1", "R2"}
            and len({row.vertices for row in self.edges}) == 6
            and tuple(row.name for row in self.faces) == (
                "outer_A_m_T", "left_A_X_R1", "right_T_X_R2",
                "remaining_m_R1_R2",
            )
            and set(face_by_name) == {
                "outer_A_m_T", "left_A_X_R1", "right_T_X_R2",
                "remaining_m_R1_R2",
            }
            and all(
                (witness_class(row).canonical_factors[0],
                 witness_class(row).canonical_factors[2])
                == self.common_outer_factors
                for row in witnesses
            )
            and all(len(row.witnesses) == 2 for row in self.edges)
            and all(len(row.families) == 4 for row in self.faces)
            and len(operation_ids) == len(set(operation_ids)) == 32
            and self.pinned_family_pair_ids == tuple(sorted(set(
                self.pinned_family_pair_ids
            )))
            and len(self.pinned_family_pair_ids) == 8
            and len(self.flat_sectors) == 8
            and self.flat_sectors == tuple(sorted(
                self.flat_sectors, key=lambda row: row.sector_id,
            ))
            and len(pinned_sectors) == 2
            and {row.pinned_label for row in pinned_sectors}
            == {"base", "alternate"}
            and self.pinned_sector_switch_vertices == (0, 3)
            and type(self.derived_critical_pair_macro)
            is SignedK4DerivedMacro
            and self.context_id == stable_digest(payload),
            "signed K4 context is incomplete or not full-factor coherent",
        )

    def to_data(self) -> dict[str, object]:
        data = {
            "schema": "plan21_signed_middle_factor_k4_v2",
            "middle_vertices": list(self.middle_vertices),
            "middle_vertex_labels": list(self.middle_vertex_labels),
            "common_outer_factors": [list(row)
                                     for row in self.common_outer_factors],
            "edges": [row.to_data() for row in self.edges],
            "faces": [row.to_data() for row in self.faces],
            "face_count": len(self.faces),
            "edge_witness_count": sum(len(row.witnesses)
                                      for row in self.edges),
            "registered_face_family_count": sum(
                len(row.families) for row in self.faces
            ),
            "registered_oriented_operation_count": sum(
                len(family.forward_operation_ids)
                + len(family.reverse_operation_ids)
                for face in self.faces for family in face.families
            ),
            "pinned_family_pair_ids": list(self.pinned_family_pair_ids),
            "pinned_face_family_count": len(self.pinned_family_pair_ids),
            "raw_edge_signing_count": 64,
            "face_defect_pattern_count": 8,
            "all_signing_switch_orbit_count": 8,
            "flat_sector_switch_orbit_count": 1,
            "flat_sector_count": len(self.flat_sectors),
            "flat_sectors": [row.to_data() for row in self.flat_sectors],
            "pinned_flat_sector_count": sum(
                row.pinned_label is not None for row in self.flat_sectors
            ),
            "pinned_sector_switch_vertices": list(
                self.pinned_sector_switch_vertices
            ),
            "switching_is_annotation_only": True,
            "operational_switching_quotient_authorized": False,
            "derived_critical_pair_macro": (
                self.derived_critical_pair_macro.to_data()
            ),
            "complete_k4_support": True,
            "complete_literal_face_registry": True,
            "context_id": self.context_id,
        }
        return data


@dataclass(frozen=True, slots=True)
class NextContextSteering:
    """Decision-E context cut around the exact one-hole chart operand."""

    obstruction: TermWitness
    obstruction_operand_id: str
    chart_rows: tuple[ChartOneHoleRow, ...]
    minimal_item_id: str
    nonalias_chart_count: int
    open_presentation_count: int
    zero_operation_count: int
    open_incidences: tuple[ContextIncidence, ...]
    zero_incidences: tuple[ContextIncidence, ...]
    zero_interface_pairs: tuple[ZeroInterfacePair, ...]
    signed_k4_context: SignedK4Context
    termkey_factor_mismatch_ids: tuple[str, ...]
    a_cut_operation_ids: tuple[str, ...]
    next_action: str

    def __post_init__(self) -> None:
        _require(
            self.obstruction_operand_id
            == "96f7d51da9f1909765cffa2778d2e4bc87668c71c7eae88b8c38217cd1d00bad"
            and len(self.chart_rows) == 4
            and self.chart_rows == tuple(sorted(
                self.chart_rows, key=lambda row: row.item_id,
            ))
            and self.minimal_item_id == self.chart_rows[0].item_id
            and self.nonalias_chart_count == 681
            and self.open_presentation_count == 8_946
            and self.zero_operation_count == 30_980
            and not self.open_incidences
            and len(self.zero_incidences) == 8
            and sum(row.side == "required"
                    for row in self.zero_incidences) == 4
            and sum(row.side == "produced"
                    for row in self.zero_incidences) == 4
            and len(self.zero_interface_pairs) == 4
            and self.zero_interface_pairs == tuple(sorted(
                self.zero_interface_pairs,
                key=lambda row: row.pair_id,
            ))
            and sum(row.target_independent_at_immediate_cut
                    for row in self.zero_interface_pairs) == 2
            and type(self.signed_k4_context) is SignedK4Context
            and next(row for row in self.signed_k4_context.edges
                     if row.role == "X").base_witness == self.obstruction
            and self.termkey_factor_mismatch_ids == tuple(sorted(set(
                self.termkey_factor_mismatch_ids
            )))
            and not self.termkey_factor_mismatch_ids
            and self.a_cut_operation_ids == tuple(sorted(set(
                self.a_cut_operation_ids
            )))
            and self.a_cut_operation_ids == (
                "bcac4ed12bbb0d8884d2fb2a7e6c8c0c84a409cc5c7edc1c6c3f968c4083979e",
            )
            and self.next_action
            == "materialize_owner_valid_repair_compatible_X_at_pinned_k4_interface",
            "next-context steering record is malformed",
        )

    def validate_chart(self, chart_result: object) -> None:
        """Bind the compact row ledger back to a live complete chart."""

        _require(getattr(chart_result, "complete", False)
                 and getattr(chart_result, "nonalias_abstract_count", None)
                 == self.nonalias_chart_count,
                 "context steering needs the complete 681-item chart")
        items = {row.item_id: row
                 for row in getattr(chart_result, "abstract_items")}
        attempts = {row.abstract_item_id: row
                    for row in getattr(chart_result, "coordinate_attempts")}
        one_hole_ids = tuple(sorted(
            row.abstract_item_id
            for row in getattr(chart_result, "coordinate_attempts")
            if len(row.missing_required_terms) == 1
        ))
        _require(
            one_hole_ids == tuple(row.item_id for row in self.chart_rows),
            "complete chart has an unrecorded one-hole obstruction",
        )
        for expected in self.chart_rows:
            item = items.get(expected.item_id)
            attempt = attempts.get(expected.item_id)
            _require(item is not None and attempt is not None
                     and item.normal_form.normal_form_id
                     == expected.normal_form_id
                     and item.open_leaf_ids == expected.open_leaf_ids
                     and item.zero_step_descriptors == expected.zero_step_ids
                     and item.depth == 2
                     and len(item.normal_form.required_operands) == 1
                     and item.normal_form.required_operands[0].witness_id
                     == self.obstruction_operand_id
                     and attempt.context_result_id
                     == expected.context_result_id
                     and attempt.reason == "required_exact_source_absent"
                     and attempt.missing_required_terms
                     == (self.obstruction.term_key,),
                     "one-hole chart row no longer binds the 61258 witness")

    def to_data(self) -> dict[str, object]:
        data = {
            "schema": "plan21_next_context_steering_v4",
            "decision": "E",
            "obstruction": self.obstruction.to_data(),
            "obstruction_operand_id": self.obstruction_operand_id,
            "chart_rows": [row.to_data() for row in self.chart_rows],
            "minimal_item_id": self.minimal_item_id,
            "nonalias_chart_count": self.nonalias_chart_count,
            "open_presentation_count": self.open_presentation_count,
            "zero_operation_count": self.zero_operation_count,
            "open_required_incidence_count": sum(
                row.side == "required" for row in self.open_incidences
            ),
            "open_produced_incidence_count": sum(
                row.side == "produced" for row in self.open_incidences
            ),
            "zero_consumer_incidence_count": sum(
                row.side == "required" for row in self.zero_incidences
            ),
            "zero_producer_incidence_count": sum(
                row.side == "produced" for row in self.zero_incidences
            ),
            "open_incidences": [row.to_data()
                                for row in self.open_incidences],
            "zero_incidences": [row.to_data()
                                for row in self.zero_incidences],
            "zero_interface_pairs": [
                row.to_data() for row in self.zero_interface_pairs
            ],
            "signed_k4_context": self.signed_k4_context.to_data(),
            "zero_interface_pair_count": len(self.zero_interface_pairs),
            "grounded_zero_supplier_ids": sorted(
                row.producer.relation_id for row in self.zero_interface_pairs
                if not row.missing_prerequisites
            ),
            "grounded_zero_supplier_count": sum(
                not row.missing_prerequisites
                for row in self.zero_interface_pairs
            ),
            "target_independent_zero_producer_ids": [
                value for value in sorted(
                    row.producer.relation_id
                    for row in self.zero_interface_pairs
                    if row.target_independent_at_immediate_cut
                )
            ],
            "target_dependent_zero_producer_ids": [
                value for value in sorted(
                    row.producer.relation_id
                    for row in self.zero_interface_pairs
                    if not row.target_independent_at_immediate_cut
                )
            ],
            "termkey_factor_mismatch_ids": list(
                self.termkey_factor_mismatch_ids
            ),
            "a_cut_operation_ids": list(self.a_cut_operation_ids),
            "a_cut_member": bool(self.a_cut_operation_ids),
            "exact_no_incidence": not (
                self.open_incidences or self.zero_incidences
            ),
            "next_action": self.next_action,
            "authorizes_coordinate_application": False,
            "authorizes_shell_expansion": False,
            "new_shell_expanded": False,
        }
        data["steering_sha256"] = stable_digest(data)
        return data


_CHART_OPEN_LEAVES = (
    "13d9326281684f5e7880b56614cb9ed219937a10cb413b1968ae1f036ed76384",
    "14319a4d7e937394759ce545facf617093f9d7f527f18179c6f85b6ce2969c14",
)
_CHART_COMMON_ZERO = (
    "aafdd58f3757345f5c047dad8c767c845b15ead3b2bd4006cb39680065c6174d"
)
_CHART_ONE_HOLE_ROWS = (
    ChartOneHoleRow(
        "1cfce39f39dc6777fbd5f0174bfca69e9904758ee5ea75705924f9cee932c90a",
        "3ffe230f3ee3a7b8cf9e59f0e45f980f160cad29a60b9ec1672b83b92848bb4c",
        "9bc5a4486537547d6f8f2b1a4933188e9facbfb414f54a92e9d9d11a6ed00f18",
        _CHART_OPEN_LEAVES,
        ("9e386c7994b79a1614133b39b3349b96c2ed90457d585cb6888896c02e86192b",
         _CHART_COMMON_ZERO),
    ),
    ChartOneHoleRow(
        "82e719d33b032976f747c49dcb000dd42ed9a589ec29d4314545ed8706beab35",
        "99c59b6c1b0b276e72c374813e27ecb98d51c5d922f5feda8f48ac0f324e9e1b",
        "911b82c850599e301e99e178a5a48f074fd85b200a04a326e4f8d6481d87986d",
        _CHART_OPEN_LEAVES,
        ("292fab6344daef2f0fa64a2c8156c725c079eb688ec6dd145ca5508f9be1cd83",
         _CHART_COMMON_ZERO),
    ),
    ChartOneHoleRow(
        "bba60ca744238093e683a0de0cf2835dc56fafecf0ba79cdbd225d5efdf1acb7",
        "fc8439d156e7b1f6c4799e1c63e6c3f97c67303e2390c4244ef27552e1f98dbc",
        "3607d9b6c1b5fd06bb4eb0c52d08a39e45a7a175f15971999fad87e75ecc93e0",
        _CHART_OPEN_LEAVES,
        ("f4bcbf44e8a96f21da19301da6d2ff59ae62a14c4ad13154772d01ecfca1848f",
         _CHART_COMMON_ZERO),
    ),
    ChartOneHoleRow(
        "e22d0b95b39fd7739fa83f1133b9a6a2c39a6a21555712e56950cf49beef66dd",
        "2a3751298ff9a1516b2d6800cbeb6cec4d86cb93a174109638f6ec0d89a23683",
        "ec56926b7782109adccd99829c4bb272714854c00721f6d4e0011c9d1861005b",
        _CHART_OPEN_LEAVES,
        ("3ee1c352e2645c5eddc94681dfbf5bb586a6759b6cc454c103e2feba7a60be92",
         _CHART_COMMON_ZERO),
    ),
)


@lru_cache(maxsize=1)
def _compile_next_context_steering() -> NextContextSteering:
    from u3_plan15_grammar import compile_grammar

    obstruction = _make_named_witness(61_258, (
        (0, 0, 0, 1, 1, 0, 0, 0, 0),
        (1, 0, 0, 1, 0, 0, 0, 0, 0),
        (1, 0, 0, 0, 0, 1, 0, 0, 0),
    ), "7f8b17c141cae0251a39ad77b53b09e6f1a4afe10e2773743b68fb4e5c694ddb")
    target_class = witness_class(obstruction)
    closures = compile_zero_closures()
    open_rows = tuple(
        row for row in compile_grammar().productions
        if row.kind != "targeted_zero_relation" and bool(row.boundary_entries)
    )
    witness_intern: dict[tuple[object, ...], TermWitness] = {}

    def operand(term: ExactPresentationTerm) -> TermWitness:
        key = (term.column_index, term.unsigned_entries, term.factors)
        if key not in witness_intern:
            witness_intern[key] = _operand_witness(term)
        return witness_intern[key]

    incidences: list[ContextIncidence] = []
    mismatch_ids: set[str] = set()

    def inspect(
        relation_id: str, family: str, kind: str,
        required: tuple[TermWitness, ...], produced: tuple[TermWitness, ...],
        boundary: SparseEntries, goal_pair: tuple[int, int] | None,
        provenance: tuple[str, ...], registry: object,
    ) -> None:
        for side_name, side in (("required", required),
                                ("produced", produced)):
            keyed = tuple(row for row in side
                          if row.term_key == obstruction.term_key)
            if not keyed:
                continue
            exact = tuple(row for row in keyed
                          if witness_class(row) == target_class)
            if len(exact) != len(keyed):
                mismatch_ids.add(relation_id)
            if exact:
                incidences.append(ContextIncidence(
                    relation_id, family, kind, side_name,
                    required, produced, boundary, goal_pair,
                    tuple(sorted(provenance)), obstruction, registry,
                ))

    for row in open_rows:
        required = _canonical_witnesses(
            operand(term) for term in row.terms
            if term.presentation_sign == -1
        )
        produced = _canonical_witnesses(
            operand(term) for term in row.terms
            if term.presentation_sign == 1
        )
        inspect(
            row.production_id, "open", row.kind, required, produced,
            row.boundary_entries, tuple(row.goal_pair),
            tuple(row.provenance_ids), row,
        )
    for row in closures.z2.operations:
        inspect(
            row.operation_id, "zero", row.tier,
            row.required_terms, row.produced_terms, (), None,
            row.provenance_ids, row,
        )
    ordered = tuple(sorted(incidences, key=lambda row: (
        row.family, row.relation_id, row.side,
    )))
    open_incidence = tuple(row for row in ordered if row.family == "open")
    zero_incidence = tuple(row for row in ordered if row.family == "zero")
    a_cut_ids = tuple(sorted({
        row.operation_id
        for row in closures.z2.producer_cut
        if row.target_name == "A"
        and obstruction.term_key in row.missing_prerequisites
        and any(witness_class(term) == target_class
                for term in row.required_terms)
    }))
    fixed = set(closures.z2.fixed_terms)
    bindings = compile_named_bindings()
    named_classes = {
        "A": witness_class(bindings.A),
        "T": witness_class(bindings.T),
        "61258": target_class,
    }
    by_unoriented_sides: dict[
        tuple[tuple[WitnessClass, ...], tuple[WitnessClass, ...]],
        list[ContextIncidence],
    ] = defaultdict(list)
    for incidence in zero_incidence:
        directed_sides = (
            _side_class_key(incidence.required_terms),
            _side_class_key(incidence.produced_terms),
        )
        key = min(directed_sides, tuple(reversed(directed_sides)))
        by_unoriented_sides[key].append(incidence)
    pairs = []
    for _, rows in by_unoriented_sides.items():
        producer = tuple(row for row in rows if row.side == "produced")
        consumer = tuple(row for row in rows if row.side == "required")
        _require(len(producer) == len(consumer) == 1,
                 "61258 zero family is not one inverse-oriented pair")
        provenance = producer[0].provenance_ids + consumer[0].provenance_ids
        _require(all(":" in value for value in provenance),
                 "61258 zero pair lost its orientation provenance")
        family_ids = {
            value.rsplit(":", 1)[0] for value in provenance
        }
        orientations = {
            value.rsplit(":", 1)[1] for value in provenance
        }
        _require(len(family_ids) == 1 and orientations == {"-1", "1"},
                 "full-class inverse pair disagrees with provenance")
        family_id = next(iter(family_ids))
        missing = tuple(sorted(
            (row for row in producer[0].required_terms
             if row.term_key not in fixed),
            key=lambda row: row.term_key,
        ))
        dependencies = tuple(sorted(
            name for name, target in named_classes.items()
            if any(witness_class(row) == target
                   for row in producer[0].required_terms)
        ))
        pair_id = stable_digest(ZeroInterfacePair._canonical_payload(
            producer[0], consumer[0],
        ))
        pairs.append(ZeroInterfacePair(
            pair_id, family_id, producer[0], consumer[0], missing, dependencies,
            consumer[0].relation_id in set(a_cut_ids),
        ))
    pair_tuple = tuple(sorted(pairs, key=lambda row: row.pair_id))
    eligible_ids = tuple(sorted(
        row.producer.relation_id for row in pair_tuple
        if row.target_independent_at_immediate_cut
    ))
    _require(
        eligible_ids == (
            "1b5d4c84059130fe6e46824e76395ddbb6f26b60ca06efc45235da3602e44108",
            "f375f54b395c052b6d56e50383ef6aa4b3006193e7ded0ee268d9cf4bf2bd051",
        )
        and all(len(row.missing_prerequisites) == 1 for row in pair_tuple),
        "inverse-pair quotient changed the two target-independent cuts",
    )
    pair_by_family = {row.relation_family_id: row for row in pair_tuple}
    left_base = pair_by_family[
        "1983a9f260e500a4087497fbf786f94776cc42aac25dc58be7e27ee899325d81"
    ]
    left_alternate = pair_by_family[
        "f7258b6b2f4578a0c4b7149b330b807bfe7f8cdbdfbb8e2f960ae12c0e06a4b6"
    ]
    right_base = pair_by_family[
        "4d1f31b0ccaed064b7bded23b71704f8a92ee1ed06705c41a43b91d2ddbfaec5"
    ]
    right_alternate = pair_by_family[
        "dd3a0dbe86234496fdfec5d12ee5f060469a9f64b32d671b5000a815506b15f6"
    ]

    def other_than(
        values: Sequence[TermWitness], excluded: Sequence[WitnessClass],
    ) -> TermWitness:
        rows = tuple(row for row in values
                     if witness_class(row) not in set(excluded))
        _require(len(rows) == 1,
                 "signed K4 face did not expose one opposite edge")
        return rows[0]

    A = bindings.A
    m = bindings.m
    T = bindings.T
    X = obstruction
    R1 = other_than(
        left_base.producer.required_terms + left_base.producer.produced_terms,
        (witness_class(A), target_class),
    )
    R2 = other_than(
        right_base.producer.required_terms + right_base.producer.produced_terms,
        (witness_class(T), target_class),
    )
    preferred = {"A": A, "m": m, "T": T, "X": X, "R1": R1, "R2": R2}
    common_outer = (
        witness_class(A).canonical_factors[0],
        witness_class(A).canonical_factors[2],
    )
    face_spec_by_roles = {
        frozenset(roles): (name, vertices, roles)
        for name, vertices, roles in _SIGNED_K4_FACE_SPECS
    }
    grouped_face_operations: dict[
        tuple[
            str,
            tuple[tuple[WitnessClass, ...], tuple[WitnessClass, ...]],
        ],
        list[ZeroOperation],
    ] = defaultdict(list)
    for operation in closures.z2.operations:
        terms = operation.required_terms + operation.produced_terms
        if (len(terms) != 3
                or {len(operation.required_terms),
                    len(operation.produced_terms)} != {1, 2}):
            continue
        if any(
            (witness_class(row).canonical_factors[0],
             witness_class(row).canonical_factors[2]) != common_outer
            for row in terms
        ):
            continue
        roles = tuple(
            _SIGNED_K4_ROLE_BY_MASK.get(row.support_masks[1])
            for row in terms
        )
        if None in roles or len(set(roles)) != 3:
            continue
        spec = face_spec_by_roles.get(frozenset(roles))
        if spec is None:
            continue
        directed = (
            _side_class_key(operation.required_terms),
            _side_class_key(operation.produced_terms),
        )
        grouped_face_operations[(
            spec[0], min(directed, tuple(reversed(directed))),
        )].append(operation)

    families_by_face: dict[str, list[SignedK4FaceFamily]] = defaultdict(list)
    for (face_name, _), values in sorted(
        grouped_face_operations.items(), key=lambda row: (row[0][0], row[0][1]),
    ):
        contractions = tuple(sorted(
            (row for row in values if len(row.required_terms) == 2),
            key=lambda row: row.operation_id,
        ))
        expansions = tuple(sorted(
            (row for row in values if len(row.required_terms) == 1),
            key=lambda row: row.operation_id,
        ))
        _require(
            contractions and expansions
            and _side_class_key(contractions[0].required_terms)
            == _side_class_key(expansions[0].produced_terms)
            and _side_class_key(contractions[0].produced_terms)
            == _side_class_key(expansions[0].required_terms),
            "signed K4 equality lacks an exact inverse orientation",
        )
        required = contractions[0].required_terms
        produced = contractions[0].produced_terms
        edge_signs = _signed_k4_edge_signs(required + produced)
        provenance = tuple(
            value for row in contractions + expansions
            for value in row.provenance_ids
        )
        family_ids = tuple(sorted({
            value.rsplit(":", 1)[0] if ":" in value else value
            for value in provenance
        }))
        pair_id = stable_digest(
            _unoriented_witness_pair_payload(required, produced)
        )
        families_by_face[face_name].append(SignedK4FaceFamily(
            face_name, _signed_k4_signing_name(edge_signs), edge_signs,
            pair_id, family_ids,
            tuple(row.operation_id for row in contractions),
            tuple(row.operation_id for row in expansions),
            required, produced,
        ))

    faces = tuple(
        SignedK4Face.create(
            name, vertices, roles,
            tuple(sorted(families_by_face[name],
                         key=lambda row: row.relation_pair_id)),
        )
        for name, vertices, roles in _SIGNED_K4_FACE_SPECS
    )
    representatives: dict[str, dict[WitnessClass, TermWitness]] = defaultdict(dict)
    for face in faces:
        for family in face.families:
            for witness in family.required_terms + family.produced_terms:
                role = _SIGNED_K4_ROLE_BY_MASK[witness.support_masks[1]]
                key = witness_class(witness)
                incumbent = representatives[role].get(key)
                if incumbent is None or (
                    witness.term_sha256, witness.factors
                ) < (incumbent.term_sha256, incumbent.factors):
                    representatives[role][key] = witness
    edges_list = []
    for role, vertices, column in _SIGNED_K4_EDGE_SPECS:
        values = representatives[role]
        base = preferred[role]
        base_class = witness_class(base)
        _require(
            len(values) == 2 and base_class in values
            and all(row.column == column for row in values.values()),
            f"signed K4 edge {role} did not expose exactly two signings",
        )
        variant = next(row for key, row in values.items() if key != base_class)
        edges_list.append(SignedK4Edge(role, vertices, column, base, (variant,)))
    edges = tuple(edges_list)

    base_sign_by_role = {
        edge.role: _signed_k4_edge_sign(edge.base_witness, edge.vertices)
        for edge in edges
    }
    pinned_pair_ids = tuple(sorted(
        family.relation_pair_id
        for face in faces
        for family in face.families
        if dict(family.edge_signs)["X" if "X" in face.edge_roles else "m"]
        == base_sign_by_role["X" if "X" in face.edge_roles else "m"]
    ))
    witness_id_by_role_sign = {
        (edge.role, sign): _signed_k4_witness_id(witness)
        for edge in edges for sign, witness in edge.signed_witnesses
    }
    base_assignment = tuple(
        (role, base_sign_by_role[role]) for role, _, _ in _SIGNED_K4_EDGE_SPECS
    )
    switch_vertices = (0, 3)
    switched_assignment = tuple(
        (
            role,
            sign * (-1 if ((vertices[0] in switch_vertices)
                           != (vertices[1] in switch_vertices)) else 1),
        )
        for (role, vertices, _), (_, sign)
        in zip(_SIGNED_K4_EDGE_SPECS, base_assignment, strict=True)
    )
    sectors = []
    roles_in_order = tuple(row[0] for row in _SIGNED_K4_EDGE_SPECS)
    for sign_values in product((-1, 1), repeat=len(roles_in_order)):
        assignment = tuple(zip(roles_in_order, sign_values, strict=True))
        signs = dict(assignment)
        if not all(
            _signed_k4_face_defect(vertices, signs) == 1
            for _, vertices, _ in _SIGNED_K4_FACE_SPECS
        ):
            continue
        pinned = (
            signs["m"] == base_sign_by_role["m"]
            and signs["X"] == base_sign_by_role["X"]
        )
        label = None
        if pinned and assignment == base_assignment:
            label = "base"
        elif pinned and assignment == switched_assignment:
            label = "alternate"
        witness_ids = tuple(
            (role, witness_id_by_role_sign[(role, sign)])
            for role, sign in assignment
        )
        sectors.append(SignedK4FlatSector.create(
            assignment, witness_ids, label,
        ))
    sectors_tuple = tuple(sorted(sectors, key=lambda row: row.sector_id))
    alternate_sector = next(
        row for row in sectors_tuple if row.pinned_label == "alternate"
    )
    alternate_signs = dict(alternate_sector.edge_signs)
    edge_by_role = {row.role: row for row in edges}

    def edge_witness(role: str, sign: int) -> TermWitness:
        return next(
            witness for edge_sign, witness
            in edge_by_role[role].signed_witnesses
            if edge_sign == sign
        )

    def alternate_family(face_name: str) -> SignedK4FaceFamily:
        face = next(row for row in faces if row.name == face_name)
        wanted = {role: alternate_signs[role] for role in face.edge_roles}
        rows = tuple(
            row for row in face.families if dict(row.edge_signs) == wanted
        )
        _require(len(rows) == 1,
                 f"alternate sector has no unique {face_name} family")
        return rows[0]

    outer_alt = alternate_family("outer_A_m_T")
    left_alt = alternate_family("left_A_X_R1")
    right_alt = alternate_family("right_T_X_R2")
    remaining_alt = alternate_family("remaining_m_R1_R2")
    _require(
        all(len(values) == 1 for family in (
            outer_alt, left_alt, right_alt, remaining_alt,
        ) for values in (
            family.forward_operation_ids, family.reverse_operation_ids,
        )),
        "pinned K4 macro paths lost their unique literal operations",
    )
    operation_by_id = {row.operation_id: row for row in closures.z2.operations}

    def replay_operation_path(
        start: Sequence[TermWitness], operation_ids: Sequence[str],
    ) -> tuple[WitnessClass, ...]:
        state: Counter[WitnessClass] = Counter(
            witness_class(row) for row in start
        )
        for operation_id in operation_ids:
            operation = operation_by_id[operation_id]
            required = Counter(witness_class(row)
                               for row in operation.required_terms)
            _require(required <= state,
                     f"signed K4 path cannot apply {operation_id}")
            state.subtract(required)
            state += Counter(witness_class(row)
                             for row in operation.produced_terms)
        return tuple(sorted(state.elements()))

    macro_required = _canonical_witnesses((
        edge_witness("T", alternate_signs["T"]),
        edge_witness("m", alternate_signs["m"]),
    ))
    macro_produced = _canonical_witnesses((
        edge_witness("X", alternate_signs["X"]),
        edge_witness("R1", alternate_signs["R1"]),
    ))
    forward_paths = (
        SignedK4MacroPath.create(
            "outer_then_left", "forward",
            (outer_alt.forward_operation_ids[0],
             left_alt.reverse_operation_ids[0]),
            (2, 1, 2),
            (("X", ("T", "m")), ("R1", ("T", "m"))),
        ),
        SignedK4MacroPath.create(
            "remaining_then_right", "forward",
            (remaining_alt.reverse_operation_ids[0],
             right_alt.forward_operation_ids[0]),
            (2, 3, 2),
            (("X", ("T", "m")), ("R1", ("m",))),
        ),
    )
    reverse_paths = (
        SignedK4MacroPath.create(
            "left_then_outer_inverse", "reverse",
            (left_alt.forward_operation_ids[0],
             outer_alt.reverse_operation_ids[0]),
            (2, 1, 2),
            (("T", ("R1", "X")), ("m", ("R1", "X"))),
        ),
        SignedK4MacroPath.create(
            "right_then_remaining_inverse", "reverse",
            (right_alt.reverse_operation_ids[0],
             remaining_alt.forward_operation_ids[0]),
            (2, 3, 2),
            (("T", ("X",)), ("m", ("R1", "X"))),
        ),
    )
    _require(
        all(replay_operation_path(macro_required, row.operation_ids)
            == _side_class_key(macro_produced) for row in forward_paths)
        and all(replay_operation_path(macro_produced, row.operation_ids)
                == _side_class_key(macro_required) for row in reverse_paths),
        "signed K4 critical-pair paths do not reach the same endpoints",
    )
    macro_sides = (
        _side_class_key(macro_required), _side_class_key(macro_produced),
    )
    direct_macro_ids = tuple(sorted(
        row.operation_id for row in closures.z2.operations
        if (
            _side_class_key(row.required_terms),
            _side_class_key(row.produced_terms),
        ) in {macro_sides, tuple(reversed(macro_sides))}
    ))
    derived_macro = SignedK4DerivedMacro.create(
        macro_required, macro_produced, forward_paths, reverse_paths,
        direct_macro_ids, remaining_alt.reverse_operation_ids[0],
    )
    k4_payload = {
        "schema": "plan21_signed_middle_factor_k4_v2",
        "middle_vertices": [0, 2, 3, 5],
        "middle_vertex_labels": ["00", "02", "10", "12"],
        "common_outer_factors": [list(row) for row in common_outer],
        "edge_rows": [row.to_data() for row in edges],
        "face_ids": [row.face_id for row in faces],
        "pinned_family_pair_ids": list(pinned_pair_ids),
        "flat_sector_ids": [row.sector_id for row in sectors_tuple],
        "pinned_sector_switch_vertices": list(switch_vertices),
        "derived_critical_pair_macro_id": derived_macro.macro_id,
    }
    signed_k4 = SignedK4Context(
        (0, 2, 3, 5), ("00", "02", "10", "12"),
        common_outer, edges, faces, pinned_pair_ids, sectors_tuple,
        switch_vertices, derived_macro, stable_digest(k4_payload),
    )
    next_action = "materialize_owner_valid_repair_compatible_X_at_pinned_k4_interface"
    return NextContextSteering(
        obstruction,
        "96f7d51da9f1909765cffa2778d2e4bc87668c71c7eae88b8c38217cd1d00bad",
        _CHART_ONE_HOLE_ROWS, _CHART_ONE_HOLE_ROWS[0].item_id, 681,
        len(open_rows), len(closures.z2.operations), open_incidence,
        zero_incidence, pair_tuple, signed_k4,
        tuple(sorted(mismatch_ids)), a_cut_ids, next_action,
    )


def compile_next_context_steering(
    chart_result: object | None = None,
) -> NextContextSteering:
    """Compile Decision-E's exact context cut without expanding a shell."""

    result = _compile_next_context_steering()
    if chart_result is not None:
        result.validate_chart(chart_result)
    return result


def compile_next_shell_steering(
    chart_result: object | None = None,
) -> NextContextSteering:
    """Compatibility alias for the pre-decision steering API name."""

    return compile_next_context_steering(chart_result)


def _producer_cut(
    operations: Sequence[ZeroOperation], fixed: Sequence[TermKey],
    bindings: NamedBindings,
) -> tuple[ProducerCutRow, ...]:
    fixed_set = set(fixed)
    rows = []
    for name, target in (("A", bindings.A), ("T", bindings.T)):
        for operation in operations:
            if target.term_key not in operation.produced_term_keys:
                continue
            missing = tuple(sorted(
                set(operation.required_term_keys) - fixed_set
            ))
            rows.append(ProducerCutRow(
                name, operation.operation_id, operation.required_terms,
                operation.produced_terms, missing, missing,
            ))
    return tuple(sorted(rows, key=lambda row: (row.target_name, row.operation_id)))


def _closure_tier(
    name: str, operations: tuple[ZeroOperation, ...],
    new_operations: tuple[ZeroOperation, ...], bindings: NamedBindings,
) -> ZeroClosureTier:
    layers, fixed, grounded = _and_closure(
        operations, bindings.source_term_keys,
    )
    roots = set(bindings.source_term_keys)
    ready = tuple(row for row in operations
                  if set(row.required_term_keys) <= roots)
    return ZeroClosureTier(
        name, operations, new_operations, bindings.source_term_keys,
        layers, fixed, grounded, ready,
        _producer_cut(operations, fixed, bindings),
    )


@lru_cache(maxsize=1)
def compile_zero_closures() -> ZeroClosureAtlas:
    """Close Z1 and Z2 separately with complete AND-prerequisite semantics."""

    from u3_plan15_grammar import compile_grammar
    from u3_plan16_resume import compile_g15_registry

    bindings = compile_named_bindings()
    # Presentation terms are already in their positive-leading gauge.  Intern
    # before constructing TermWitness objects so the 30,980 rows share their
    # few thousand literal endpoints rather than rebuilding each occurrence.
    witness_intern: dict[tuple[object, ...], TermWitness] = {}
    z1_rows = tuple(sorted((
        _zero_operation(row, "Z1", witness_intern)
        for row in compile_grammar().productions
        if row.kind == "targeted_zero_relation" and not row.boundary_entries
    ), key=lambda row: row.operation_id))
    _require(len(z1_rows) == EXPECTED_Z1_OPERATION_COUNT,
             "Z1 did not contain all 20,736 orientations")
    z1 = _closure_tier("Z1", z1_rows, z1_rows, bindings)

    learned_rows = tuple(sorted((
        _zero_operation(row, "Z2-learned", witness_intern)
        for row in compile_g15_registry().learned_productions
        if not row.boundary_entries
    ), key=lambda row: row.operation_id))
    _require(len(learned_rows) == EXPECTED_Z2_LEARNED_OPERATION_COUNT,
             "Z2 learned registry did not contain 10,244 zero rows")
    z2_rows = tuple(sorted(z1_rows + learned_rows,
                           key=lambda row: row.operation_id))
    _require(
        len(z2_rows) == EXPECTED_Z2_OPERATION_COUNT
        and len({row.operation_id for row in z2_rows}) == len(z2_rows),
        "Z2 union is incomplete or ID-colliding",
    )
    z2 = _closure_tier("Z2", z2_rows, learned_rows, bindings)
    _require(
        z1.layer_counts == EXPECTED_ZERO_LAYER_COUNTS
        and z2.layer_counts == EXPECTED_ZERO_LAYER_COUNTS
        and len(z1.fixed_terms) == len(z2.fixed_terms)
        == EXPECTED_ZERO_FIXED_TERM_COUNT
        and z1.fixed_terms == z2.fixed_terms
        and bindings.A.term_key not in set(z1.fixed_terms)
        and bindings.T.term_key not in set(z1.fixed_terms)
        and sum(row.target_name == "A" for row in z1.producer_cut)
        == EXPECTED_A_Z1_PRODUCER_COUNT,
        "Z1/Z2 complete closure or literal producer cut changed",
    )
    return ZeroClosureAtlas(z1, z2)


__all__ = [
    "ChartOneHoleRow", "ConstructorQuotient", "ContextIncidence",
    "ExternalNormalForm", "NextContextSteering", "NamedBindings",
    "Plan21GrammarError", "ProducerCutRow", "ProducerRow", "WitnessClass",
    "SignedK4Context", "SignedK4Edge", "SignedK4Face",
    "SignedK4DerivedMacro", "SignedK4FaceFamily", "SignedK4FlatSector",
    "SignedK4MacroPath",
    "ZeroClosureAtlas", "ZeroClosureTier", "ZeroInterfacePair",
    "ZeroOperation",
    "compile_constructor_quotient", "compile_named_bindings",
    "compile_next_context_steering", "compile_next_shell_steering",
    "compile_zero_closures",
    "external_normal_form", "resolve_witness", "witness_class",
]
