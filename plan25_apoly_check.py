#!/usr/bin/env python3
"""Independent semantic replay for Plan 25.

The checker consumes the producer's in-memory ``SeamAtlas`` and
``AttemptAtlas`` objects.  It compares mathematical states and outcomes, not
their serialization or self-hashes.  Stable identifiers are used only where
they name an inherited operation, service, or Plan-24 atomic variant.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field, replace
from functools import lru_cache
from itertools import combinations
from typing import Iterable, Mapping, Sequence, cast

from plan17_records import TermWitness, term_sum
from plan22_records import full_witness_class_id
from plan24_apoly_check import (
    IndependentDirectAlgebra,
    IndependentOperation,
    IndependentServiceClass,
    RawHandoff,
    ServiceQuotient,
    add_sparse,
    reconstruct_live_direct_algebra,
    reconstruct_live_handoff,
    reconstruct_live_service_quotient,
    zero_sides,
)
from plan24_fixture_data import (
    EXPECTED_SERVICE_COUNT,
    MAX_PEAK_WEIGHT,
    NONINVERSE_R1_CONSUMER_OPERATION_IDS,
    PROTECTED_ANCHOR_COLUMNS,
    PROTECTED_M_COLUMN,
    PROTECTED_M_OWNER,
    REPAIR_COLLISION_COLUMN,
)
from plan25_fixture_data import (
    EXCEPTIONAL_ARM_ID,
    EXCEPTIONAL_ENTRANCE_OPERATION_ID,
    NATIVE_M_CONSUMER_OPERATION_ID,
    NO_M_CONSUMER_OPERATION_ID,
    PROTECTED_M_WITNESS_ID,
    SIGNED_K4_RIGHT_FACE_OPERATION_ID,
    WRONG_M_CONSUMER_OPERATION_ID,
)
from u3_branch import stable_digest


NATIVE_CONSUMER_ID = NATIVE_M_CONSUMER_OPERATION_ID
WRONG_WITNESS_CONSUMER_ID = WRONG_M_CONSUMER_OPERATION_ID
NO_PROTECTED_OUTPUT_CONSUMER_ID = NO_M_CONSUMER_OPERATION_ID
K4_RELATION_ID = SIGNED_K4_RIGHT_FACE_OPERATION_ID
PLAN25_MODES = ("R_then_X", "X_then_R", "atomic")
FORMAL_OWNER = f"formal-hole:{EXCEPTIONAL_ARM_ID}"

EXPECTED_ROOT_COUNT = 36
EXPECTED_NATIVE_ROOT_COUNT = 12
EXPECTED_CONTROL_COUNT = 216
EXPECTED_READY_PAIR_COUNT = 2_151
EXPECTED_READY_HISTOGRAM = Counter({41: 24, 97: 9, 98: 3})


class Plan25ApolyCheckError(ValueError):
    """A producer object differs from independent semantic replay."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan25ApolyCheckError(message)


def _field(value: object, name: str, default: object = None) -> object:
    if isinstance(value, Mapping):
        return value.get(name, default)
    return getattr(value, name, default)


def _witness_key(witness: TermWitness) -> tuple[object, ...]:
    return (
        witness.column,
        witness.entries,
        witness.factors,
        witness.spatial_class,
        witness.profile,
        witness.flexible,
        witness.term_sha256,
    )


def _canonical_witnesses(values: Iterable[TermWitness]) -> tuple[TermWitness, ...]:
    rows = tuple(sorted(values, key=_witness_key))
    _require(all(type(row) is TermWitness for row in rows),
             "a literal operation side lost its TermWitness values")
    return rows


def _counter(
    values: Iterable[TermWitness], *, classes: bool,
) -> tuple[tuple[str, int], ...]:
    key = full_witness_class_id if classes else lambda row: row.term_sha256
    return tuple(sorted(Counter(key(row) for row in values).items()))


def _contains(
    available: Sequence[tuple[str, int]],
    required: Sequence[tuple[str, int]],
) -> bool:
    counts = dict(available)
    return all(counts.get(name, 0) >= multiplicity
               for name, multiplicity in required)


def _operation_external_sides(
    operations: Sequence[object],
) -> tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    """Reduce an exact operation sum by full-witness multiplicity."""

    _require(bool(operations), "operation sum is empty")
    net: Counter[str] = Counter()
    required: dict[str, list[TermWitness]] = defaultdict(list)
    produced: dict[str, list[TermWitness]] = defaultdict(list)
    for operation in operations:
        left = tuple(cast(Sequence[TermWitness], _field(
            operation, "required_terms", (),
        )))
        right = tuple(cast(Sequence[TermWitness], _field(
            operation, "produced_terms", (),
        )))
        _require(left and right and zero_sides(left, right),
                 "operation sum contains a non-exact equality")
        for witness in left:
            name = full_witness_class_id(witness)
            net[name] += 1
            required[name].append(witness)
        for witness in right:
            name = full_witness_class_id(witness)
            net[name] -= 1
            produced[name].append(witness)
    exterior_left: list[TermWitness] = []
    exterior_right: list[TermWitness] = []
    for name, multiplicity in sorted(net.items()):
        if multiplicity > 0:
            exterior_left.extend(sorted(required[name], key=_witness_key)[
                :multiplicity
            ])
        elif multiplicity < 0:
            exterior_right.extend(sorted(produced[name], key=_witness_key)[
                :-multiplicity
            ])

    def cancel_opposites(rows: Sequence[TermWitness]) -> tuple[TermWitness, ...]:
        pending = list(_canonical_witnesses(rows))
        output: list[TermWitness] = []
        while pending:
            witness = pending.pop(0)
            opposite = next((index for index, other in enumerate(pending)
                             if other.column == witness.column
                             and not add_sparse(other.entries, witness.entries)),
                            None)
            if opposite is None:
                output.append(witness)
            else:
                pending.pop(opposite)
        return _canonical_witnesses(output)

    left = cancel_opposites(exterior_left)
    right = cancel_opposites(exterior_right)
    _require(zero_sides(left, right),
             "full-witness reduction changed the 729-coordinate equality")
    return left, right


@dataclass(frozen=True, slots=True, order=True)
class RootKey:
    consumer_operation_id: str
    chart_operation_id: str
    mode: str

    def __post_init__(self) -> None:
        _require(self.mode in PLAN25_MODES,
                 "semantic root has an unknown composition mode")


@dataclass(frozen=True, slots=True)
class IndependentRoot:
    key: RootKey
    native: bool
    interface_class_ids: tuple[str, ...]
    interface_columns: tuple[int, ...]

    @property
    def consumer_operation_id(self) -> str:
        return self.key.consumer_operation_id

    @property
    def chart_operation_id(self) -> str:
        return self.key.chart_operation_id

    @property
    def mode(self) -> str:
        return self.key.mode


@dataclass(frozen=True, slots=True, order=True)
class IndependentControl:
    entrance_operation_id: str
    consumer_operation_id: str
    chart_operation_id: str
    mode: str


@dataclass(frozen=True, slots=True)
class IndependentK4Fact:
    required_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    produced_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    relation_service_id: str | None
    exact_729_replay: bool
    algebraic_alias: bool


@dataclass(frozen=True, slots=True)
class IndependentOwnerNoGo:
    source_owner: str
    formal_owner: str
    entrance_owner_union: tuple[str, ...]
    proof_path_operation_ids: tuple[str, ...]
    singleton_restoration_impossible: bool


@dataclass(frozen=True, slots=True)
class IndependentDomain:
    handoff: RawHandoff = field(compare=False, repr=False)
    algebra: IndependentDirectAlgebra = field(compare=False, repr=False)
    services: ServiceQuotient = field(compare=False, repr=False)
    exceptional_entrance: object = field(compare=False, repr=False)
    protected_source_occurrence: object = field(compare=False, repr=False)
    roots: tuple[IndependentRoot, ...]
    controls: tuple[IndependentControl, ...]
    k4: IndependentK4Fact
    owner_no_go: IndependentOwnerNoGo

    @property
    def native_roots(self) -> tuple[IndependentRoot, ...]:
        return tuple(row for row in self.roots if row.native)

    def summary(self) -> dict[str, object]:
        return {
            "exceptional_arm_id": EXCEPTIONAL_ARM_ID,
            "exceptional_entrance_operation_id": _field(
                self.exceptional_entrance, "operation_id"
            ),
            "formal_owner": self.owner_no_go.formal_owner,
            "root_count": len(self.roots),
            "native_root_count": len(self.native_roots),
            "control_count": len(self.controls),
            "service_count": len(self.services.services),
            "k4_exact": self.k4.exact_729_replay,
            "k4_alias": self.k4.algebraic_alias,
            "owner_no_go": self.owner_no_go.singleton_restoration_impossible,
        }


def _operation_by_id(
    values: Sequence[IndependentOperation],
) -> dict[str, IndependentOperation]:
    result = {row.operation_id: row for row in values}
    _require(len(result) == len(values), "operation shelf repeats an identity")
    return result


def _interface(
    handoff: RawHandoff, entrance: object, consumer: IndependentOperation,
    chart: IndependentOperation,
) -> tuple[tuple[str, ...], tuple[int, ...]]:
    protected = tuple(
        row.witness for row in handoff.source_occurrences
        if row.witness.column in {*PROTECTED_ANCHOR_COLUMNS, PROTECTED_M_COLUMN}
    )
    witnesses = (
        protected
        + tuple(cast(Sequence[TermWitness], _field(entrance, "required_terms")))
        + tuple(cast(Sequence[TermWitness], _field(entrance, "produced_terms")))
        + handoff.expansion_operation.required_terms
        + handoff.expansion_operation.produced_terms
        + consumer.required_terms + consumer.produced_terms
        + chart.required_terms + chart.produced_terms
        + handoff.repair_operation.required_terms
        + handoff.repair_operation.produced_terms
    )
    return (
        tuple(sorted({full_witness_class_id(row) for row in witnesses})),
        tuple(sorted({row.column for row in witnesses})),
    )


def reconstruct_domain(
    *, handoff: RawHandoff, algebra: IndependentDirectAlgebra,
    services: ServiceQuotient, require_live_counts: bool = False,
) -> IndependentDomain:
    """Reconstruct the bounded locus from raw Plan-24 objects."""

    _require(type(handoff) is RawHandoff, "raw handoff type changed")
    _require(type(algebra) is IndependentDirectAlgebra,
             "raw direct algebra type changed")
    _require(type(services) is ServiceQuotient,
             "raw service quotient type changed")
    entrances = {row.operation_id: row for row in handoff.entrances}
    _require(len(entrances) == len(handoff.entrances),
             "entrance shelf repeats an operation")
    exceptional = entrances.get(EXCEPTIONAL_ENTRANCE_OPERATION_ID)
    _require(exceptional is not None,
             "executable exceptional entrance e92... is absent")
    _require(EXCEPTIONAL_ARM_ID != EXCEPTIONAL_ENTRANCE_OPERATION_ID,
             "exceptional cut and executable operation were conflated")

    protected_rows = tuple(
        row for row in handoff.source_occurrences
        if row.witness.column == PROTECTED_M_COLUMN
    )
    _require(len(protected_rows) == 1,
             "source has no unique protected-m occurrence")
    protected = protected_rows[0]
    _require(
        protected.witness.term_sha256 == PROTECTED_M_WITNESS_ID
        and protected.owners == (PROTECTED_M_OWNER,)
        and protected.protected,
        "protected-m literal, owner, or protected flag changed",
    )
    _require(
        sum(row == protected.witness for row in exceptional.required_terms) == 1
        and all(row != protected.witness for row in exceptional.produced_terms),
        "e92... does not consume exactly the protected source m",
    )

    consumers = _operation_by_id(handoff.consumer_operations)
    noninverse = tuple(consumers[name] for name in handoff.noninverse_consumer_ids)
    _require(
        set(handoff.noninverse_consumer_ids)
        == set(NONINVERSE_R1_CONSUMER_OPERATION_IDS),
        "three noninverse consumer identities changed",
    )
    native = consumers[NATIVE_CONSUMER_ID]
    wrong = consumers[WRONG_WITNESS_CONSUMER_ID]
    absent = consumers[NO_PROTECTED_OUTPUT_CONSUMER_ID]
    _require(
        sum(row == protected.witness for row in native.produced_terms) == 1
        and all(row != protected.witness for row in wrong.produced_terms)
        and all(row != protected.witness for row in absent.produced_terms)
        and any(row.column == PROTECTED_M_COLUMN for row in wrong.produced_terms)
        and all(row.column != PROTECTED_M_COLUMN for row in absent.produced_terms),
        "native/wrong/absent protected consumer charges changed",
    )

    roots: list[IndependentRoot] = []
    charts = tuple(sorted(handoff.chart_operations,
                          key=lambda row: row.operation_id))
    for consumer in noninverse:
        for chart in charts:
            classes, columns = _interface(handoff, exceptional, consumer, chart)
            for mode in PLAN25_MODES:
                roots.append(IndependentRoot(
                    RootKey(consumer.operation_id, chart.operation_id, mode),
                    consumer.operation_id == NATIVE_CONSUMER_ID,
                    classes, columns,
                ))
    root_rows = tuple(sorted(roots, key=lambda row: row.key))
    controls = tuple(sorted(
        IndependentControl(
            entrance.operation_id, consumer.operation_id,
            chart.operation_id, mode,
        )
        for entrance in handoff.entrances
        if entrance.operation_id != EXCEPTIONAL_ENTRANCE_OPERATION_ID
        for consumer in noninverse
        for chart in charts
        for mode in PLAN25_MODES
    ))

    chain_required, chain_produced = _operation_external_sides((
        IndependentOperation(
            exceptional.operation_id, exceptional.required_terms,
            exceptional.produced_terms, exceptional.provenance_ids,
        ),
        handoff.expansion_operation,
        native,
    ))
    k4_rows = tuple(
        service for service in services.services
        if K4_RELATION_ID in service.provenance_ids
        and _counter(service.operation.required_terms, classes=True)
        == _counter(chain_required, classes=True)
        and _counter(service.operation.produced_terms, classes=True)
        == _counter(chain_produced, classes=True)
    )
    _require(len(k4_rows) <= 1, "signed-K4 face is not unique")
    k4 = IndependentK4Fact(
        chain_required, chain_produced,
        None if not k4_rows else k4_rows[0].service_id,
        zero_sides(chain_required, chain_produced), bool(k4_rows),
    )

    consumed_owners = {
        owner
        for source in handoff.source_occurrences
        if any(source.witness == wanted
               for wanted in exceptional.source_present_witnesses)
        for owner in source.owners
    }
    entrance_owners = tuple(sorted({FORMAL_OWNER, *consumed_owners}))
    owner = IndependentOwnerNoGo(
        PROTECTED_M_OWNER, FORMAL_OWNER, entrance_owners,
        (
            EXCEPTIONAL_ENTRANCE_OPERATION_ID,
            handoff.expansion_operation.operation_id,
            NATIVE_CONSUMER_ID,
        ),
        FORMAL_OWNER in entrance_owners
        and entrance_owners != (PROTECTED_M_OWNER,),
    )
    _require(owner.formal_owner == f"formal-hole:{EXCEPTIONAL_ARM_ID}",
             "formal owner must bind d540... cut, not e92... operation")

    if require_live_counts:
        _require(
            len(handoff.entrances) == 7
            and len(root_rows) == EXPECTED_ROOT_COUNT
            and sum(row.native for row in root_rows) == EXPECTED_NATIVE_ROOT_COUNT
            and len(controls) == EXPECTED_CONTROL_COUNT
            and len(services.services) == EXPECTED_SERVICE_COUNT
            and k4.algebraic_alias,
            "live handoff differs from the 7/36/12/216/37030/K4 locus",
        )
    return IndependentDomain(
        handoff, algebra, services, exceptional, protected,
        root_rows, controls, k4, owner,
    )


@lru_cache(maxsize=1)
def reconstruct_live_domain() -> IndependentDomain:
    return reconstruct_domain(
        handoff=reconstruct_live_handoff(),
        algebra=reconstruct_live_direct_algebra(),
        services=reconstruct_live_service_quotient(),
        require_live_counts=True,
    )


@dataclass(frozen=True, slots=True)
class _Occurrence:
    witness: TermWitness = field(compare=False, repr=False)
    owners: tuple[str, ...]
    origin: str
    operation_id: str | None
    source_id: str | None
    protected_lineage: bool
    instance_ordinal: int
    provenance_ids: tuple[str, ...]

    @property
    def occurrence_id(self) -> str:
        """Independently derive the Plan-24 occurrence identity."""

        return stable_digest({
            "schema": "plan24_relative_occurrence_v1",
            "instance_ordinal": self.instance_ordinal,
            "witness": self.witness.to_data(),
            "witness_class_id": full_witness_class_id(self.witness),
            "owners": list(self.owners),
            "origin": self.origin,
            "operation_id": self.operation_id,
            "provenance_ids": list(self.provenance_ids),
        })

    @property
    def semantic_key(self) -> tuple[object, ...]:
        return (
            _witness_key(self.witness), self.owners, self.origin,
            self.operation_id, self.protected_lineage,
            self.instance_ordinal, self.provenance_ids,
        )

    @property
    def canonical_key(self) -> tuple[object, ...]:
        """The literal Plan-24 live-multiset order, derived independently."""

        return (
            self.witness.term_key, full_witness_class_id(self.witness),
            self.instance_ordinal, self.occurrence_id,
        )


@dataclass(frozen=True, slots=True)
class _State:
    occurrences: tuple[_Occurrence, ...]
    formal_witness: TermWitness = field(compare=False, repr=False)
    formal_owner: str
    formal_cut: str
    remaining_resources: tuple[str, ...]
    used_resources: tuple[str, ...]
    boundary_entries: tuple[tuple[int, int], ...]
    goal_pairs: tuple[tuple[int, int], ...]
    peak_weight: int

    @property
    def literal_counter(self) -> tuple[tuple[str, int], ...]:
        return _counter((row.witness for row in self.occurrences), classes=False)

    @property
    def class_counter(self) -> tuple[tuple[str, int], ...]:
        return _counter((row.witness for row in self.occurrences), classes=True)

    @property
    def semantic_key(self) -> tuple[object, ...]:
        occurrence_counts = Counter(row.semantic_key for row in self.occurrences)
        return (
            tuple(sorted(occurrence_counts.items())),
            _witness_key(self.formal_witness), self.formal_owner,
            self.formal_cut, self.remaining_resources, self.used_resources,
            self.boundary_entries, self.goal_pairs, self.peak_weight,
        )


@dataclass(frozen=True, slots=True, order=True)
class SeamKey:
    root: RootKey
    seam: str
    ordinal: int
    atomic_variant_ids: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class IndependentSeam:
    key: SeamKey
    state: _State = field(compare=False, repr=False)


@dataclass(frozen=True, slots=True)
class IndependentPartition:
    root: RootKey
    included_service_ids: tuple[str, ...]
    excluded_service_ids: tuple[str, ...]
    ready_seams_by_service: tuple[tuple[str, tuple[SeamKey, ...]], ...]


def _valid_digest(value: object) -> bool:
    return (type(value) is str and len(value) == 64
            and all(character in "0123456789abcdef" for character in value))


def _operation_provenance(operation_id: str, value: object) -> tuple[str, ...]:
    rows = {operation_id}
    for name in (
        "provenance_ids", "derivation_ids", "zero_step_ids",
        "source_adaptation_ids",
    ):
        rows.update(cast(Sequence[str], _field(value, name, ())))
    return tuple(sorted(row for row in rows if _valid_digest(row)))


def _next_occurrence_ordinal(
    rows: Sequence[_Occurrence], witness: TermWitness,
) -> int:
    wanted = full_witness_class_id(witness)
    ordinals = tuple(
        row.instance_ordinal for row in rows
        if full_witness_class_id(row.witness) == wanted
    )
    return 0 if not ordinals else max(ordinals) + 1


def _source_state(domain: IndependentDomain) -> _State:
    made: list[_Occurrence] = []
    ordinals: Counter[str] = Counter()
    for source in domain.handoff.source_occurrences:
        witness_class = full_witness_class_id(source.witness)
        made.append(_Occurrence(
            source.witness, tuple(source.owners), "named_source", None,
            source.source_occurrence_id,
            source.source_occurrence_id
            == domain.protected_source_occurrence.source_occurrence_id,
            ordinals[witness_class], (),
        ))
        ordinals[witness_class] += 1
    rows = tuple(sorted(made, key=lambda row: row.canonical_key))
    missing = cast(TermWitness, _field(
        domain.exceptional_entrance, "missing_witness"
    ))
    return _State(
        rows, missing, FORMAL_OWNER, EXCEPTIONAL_ARM_ID, (), (),
        tuple(domain.handoff.source_boundary_entries),
        tuple(domain.handoff.source_goal_pairs), len(rows),
    )


def _opposite(entries: tuple[tuple[int, int], ...]) -> tuple[tuple[int, int], ...]:
    return tuple((index, -value) for index, value in entries)


def _normalize_detailed(
    rows: Sequence[_Occurrence],
) -> tuple[
    tuple[_Occurrence, ...] | None,
    tuple[tuple[str, str], ...],
    tuple[int, ...],
    tuple[int, ...],
]:
    by_column: dict[int, list[_Occurrence]] = defaultdict(list)
    for row in rows:
        by_column[row.witness.column].append(row)
    output: list[_Occurrence] = []
    canceled: list[tuple[str, str]] = []
    collisions: list[int] = []
    ambiguities: list[int] = []
    for column, column_rows in sorted(by_column.items()):
        by_orbit: dict[
            tuple[tuple[int, int], ...],
            dict[tuple[tuple[int, int], ...], list[_Occurrence]],
        ] = defaultdict(lambda: defaultdict(list))
        for row in column_rows:
            entries = row.witness.entries
            by_orbit[min(entries, _opposite(entries))][entries].append(row)
        survivors: list[_Occurrence] = []
        ambiguous = False
        for orbit, sides in sorted(by_orbit.items()):
            left = sorted(sides.get(orbit, ()), key=lambda row: (
                _witness_key(row.witness), row.owners, row.origin,
                "" if row.operation_id is None else row.operation_id,
                row.provenance_ids, row.instance_ordinal,
            ))
            right = sorted(sides.get(_opposite(orbit), ()),
                           key=lambda row: (
                               _witness_key(row.witness), row.owners,
                               row.origin,
                               "" if row.operation_id is None
                               else row.operation_id,
                               row.provenance_ids, row.instance_ordinal,
                           ))
            if len(left) == len(right):
                paired_left, paired_right = left, right
            else:
                majority, minority = ((left, right) if len(left) > len(right)
                                      else (right, left))
                surplus = len(majority) - len(minority)
                if minority and any(
                    (
                        row.witness, row.owners, row.origin,
                        row.operation_id, row.provenance_ids,
                    ) != (
                        majority[0].witness, majority[0].owners,
                        majority[0].origin, majority[0].operation_id,
                        majority[0].provenance_ids,
                    ) for row in majority[1:]
                ):
                    ambiguous = True
                    # The transaction is already blocked, but later opposite
                    # orbits in this column still have a uniquely determined
                    # cancellation ledger.  Retain those attempted pairs just
                    # as the literal producer replay does.
                    continue
                survivors.extend(majority[:surplus])
                paired_left, paired_right = majority[surplus:], minority
            canceled.extend(tuple(sorted((left_row.occurrence_id,
                                          right_row.occurrence_id)))
                            for left_row, right_row in zip(
                                paired_left, paired_right, strict=True,
                            ))
        if ambiguous or len(survivors) > 1:
            collisions.append(column)
            if ambiguous:
                ambiguities.append(column)
        elif survivors:
            output.append(survivors[0])
    if collisions:
        return (
            None, tuple(sorted(canceled)), tuple(sorted(collisions)),
            tuple(sorted(ambiguities)),
        )
    return (tuple(sorted(output, key=lambda row: row.canonical_key)),
            tuple(sorted(canceled)), (), ())


def _normalize(
    rows: Sequence[_Occurrence],
) -> tuple[
    tuple[_Occurrence, ...] | None,
    tuple[tuple[str, str], ...],
    tuple[int, ...],
]:
    """Return the public reduction triple while retaining detailed internals."""

    normalized, canceled, collisions, _ambiguities = _normalize_detailed(rows)
    return normalized, canceled, collisions


def _apply_operation(
    state: _State, operation: object, *, origin: str,
    omit_formal: bool = False, chart_resources: Sequence[str] = (),
    force_protected_source: str | None = None,
    execution_id: str | None = None,
    provenance_source: object | None = None,
    a_plus_witness: TermWitness | None = None,
    normalize_before_capacity: bool = False,
) -> tuple[
    _State | None, str | None, tuple[_Occurrence, ...],
    tuple[tuple[str, str], ...], tuple[_Occurrence, ...],
]:
    required = list(cast(Sequence[TermWitness], _field(
        operation, "required_terms", (),
    )))
    produced = tuple(cast(Sequence[TermWitness], _field(
        operation, "produced_terms", (),
    )))
    if omit_formal:
        matches = [index for index, row in enumerate(required)
                   if row == state.formal_witness]
        _require(len(matches) == 1,
                 "exceptional operation lost its unique formal operand")
        required.pop(matches[0])
    if not omit_formal and any(
        full_witness_class_id(row)
        == full_witness_class_id(state.formal_witness)
        for row in (*required, *produced)
    ):
        # The formal obligation is a non-live port.  Binding it is the same
        # concrete support-column collision charged by both producer replay
        # engines, and is detected before source availability is considered.
        return (
            None,
            f"formal_obligation_contamination:{state.formal_witness.column}",
            (), (), (),
        )
    pending = list(state.occurrences)
    selected: list[_Occurrence] = []
    for wanted in sorted(required, key=_witness_key):
        candidates = [
            (index, row) for index, row in enumerate(pending)
            if row.witness == wanted
        ]
        if not candidates:
            wanted_class = full_witness_class_id(wanted)
            candidates = [
                (index, row) for index, row in enumerate(pending)
                if full_witness_class_id(row.witness) == wanted_class
            ]
        if force_protected_source is not None \
                and wanted.term_sha256 == PROTECTED_M_WITNESS_ID:
            candidates = [(index, row) for index, row in candidates
                          if row.source_id == force_protected_source]
        if not candidates:
            return None, "required_exact_source_absent", (), (), ()
        index, row = min(candidates, key=lambda item: item[1].canonical_key)
        selected.append(row)
        pending.pop(index)
    owners = tuple(sorted({
        owner for row in selected for owner in row.owners
    } | ({state.formal_owner} if omit_formal else set())))
    _require(bool(owners), "applied operation has no inherited owners")
    lineage = any(row.protected_lineage for row in selected)
    operation_id = (cast(str, _field(operation, "operation_id"))
                    if execution_id is None else execution_id)
    provenance = _operation_provenance(
        operation_id,
        operation if provenance_source is None else provenance_source,
    )
    new_rows_list: list[_Occurrence] = []
    ordinal_working = list(pending)
    for witness in produced:
        row_origin = (
            origin if a_plus_witness is None or witness == a_plus_witness
            else "arm_cooutput"
        )
        row = _Occurrence(
            witness, owners, row_origin, operation_id, None, lineage,
            _next_occurrence_ordinal(ordinal_working, witness), provenance,
        )
        new_rows_list.append(row)
        ordinal_working.append(row)
    new_rows = tuple(new_rows_list)
    frontier = len(pending) + len(new_rows)
    if frontier > MAX_PEAK_WEIGHT and not normalize_before_capacity:
        return None, "positive_expansion_frontier", (), (), new_rows
    normalized, canceled, collisions, ambiguities = _normalize_detailed(
        (*pending, *new_rows),
    )
    if normalize_before_capacity and (
        frontier > MAX_PEAK_WEIGHT or normalized is None
    ):
        if ambiguities:
            reason = "ambiguous_owner_cancellation:" + ",".join(
                map(str, collisions)
            )
        elif frontier > MAX_PEAK_WEIGHT:
            # Preserve collision columns independently of the capacity label;
            # a non-ambiguous repeated column loses to the producer's peak
            # predicate but remains part of the attempted event ledger.
            reason = "positive_expansion_frontier:" + ",".join(
                map(str, collisions)
            )
        else:
            reason = "repeated_support_column:" + ",".join(
                map(str, collisions)
            )
        return None, reason, (), canceled, new_rows
    if normalized is None:
        marker = (
            "ambiguous_owner_cancellation" if ambiguities
            else "repeated_support_column"
        )
        return (None, marker + ":" + ",".join(map(str, collisions)), (),
                canceled, new_rows)
    remaining = state.remaining_resources
    used = state.used_resources
    if chart_resources:
        wanted = tuple(sorted(chart_resources))
        if tuple(sorted(remaining)) != wanted or used:
            return None, "chart_resource_mismatch", (), canceled, new_rows
        remaining, used = (), wanted
    result = _State(
        normalized, state.formal_witness, state.formal_owner,
        state.formal_cut, tuple(remaining), tuple(used),
        state.boundary_entries, state.goal_pairs,
        max(state.peak_weight, frontier, len(normalized)),
    )
    new_object_ids = {id(row) for row in new_rows}
    surviving_new = tuple(
        row for row in normalized if id(row) in new_object_ids
    )
    return result, None, surviving_new, canceled, new_rows


def _restored(rows: Sequence[_Occurrence]) -> bool:
    return any(row.witness.term_sha256 == PROTECTED_M_WITNESS_ID
               and row.protected_lineage for row in rows)


def _chart_resources(domain: IndependentDomain, chart_id: str) -> tuple[str, ...]:
    rows = tuple(row for row in domain.handoff.chart_resource_contracts
                 if row.chart_id == chart_id)
    _require(len(rows) == 1, "chart has no unique resource contract")
    return tuple(rows[0].resource_ids)


def reconstruct_canonical_seam_states(
    domain: IndependentDomain,
    *, atomic_variants: Mapping[RootKey, Sequence[object]] | None = None,
) -> tuple[IndependentSeam, ...]:
    """Replay all reached no-service states before first restoration."""

    atomic_variants = {} if atomic_variants is None else atomic_variants
    operation_by_id = {
        row.operation_id: row for row in (
            domain.handoff.expansion_operation,
            *domain.handoff.consumer_operations,
            *domain.handoff.chart_operations,
        )
    }
    source = _source_state(domain)
    entrance_provenance = {
        "provenance_ids": (
            source.formal_cut,
            cast(str, _field(domain.exceptional_entrance, "operation_id")),
        ),
    }
    entrance, failure, _, _, _ = _apply_operation(
        source, domain.exceptional_entrance, origin="formal_arm",
        omit_formal=True,
        force_protected_source=domain.protected_source_occurrence.source_occurrence_id,
        provenance_source=entrance_provenance,
        a_plus_witness=cast(TermWitness, _field(
            domain.exceptional_entrance, "a_plus_witness",
        )),
    )
    _require(entrance is not None and failure is None,
             "raw exceptional entrance is not reachable")
    expanded, failure, _, _, _ = _apply_operation(
        entrance, domain.handoff.expansion_operation, origin="A_expansion",
    )
    _require(expanded is not None and failure is None,
             "raw direct expansion is not reachable")

    output: list[IndependentSeam] = []
    for root in domain.roots:
        key = root.key
        resources = tuple(sorted(_chart_resources(
            domain, key.chart_operation_id,
        )))
        root_source = replace(
            source, remaining_resources=resources,
        )
        root_entrance = replace(
            entrance, remaining_resources=resources,
        )
        states: list[tuple[str, _State, tuple[str, ...]]] = [
            ("before_formal_entrance", root_source, ()),
            ("before_A_expansion", root_entrance, ()),
        ]
        pair_state = _State(
            expanded.occurrences, expanded.formal_witness,
            expanded.formal_owner, expanded.formal_cut,
            resources, (), expanded.boundary_entries,
            expanded.goal_pairs, expanded.peak_weight,
        )
        if key.mode == "atomic":
            variants = tuple(atomic_variants.get(key, ()))
            states.append((
                "before_atomic", pair_state,
                tuple(sorted(cast(str, _field(row, "variant_id"))
                             for row in variants)),
            ))
        else:
            states.append(("before_first_pair_step", pair_state, ()))
            consumer = operation_by_id[key.consumer_operation_id]
            chart = operation_by_id[key.chart_operation_id]
            sequence = ((consumer, "R1_consumer"), (chart, "X_chart")) \
                if key.mode == "R_then_X" else \
                ((chart, "X_chart"), (consumer, "R1_consumer"))
            current = pair_state
            for index, (operation, origin) in enumerate(sequence):
                current, failure, produced, _canceled, _made = _apply_operation(
                    current, operation, origin=origin,
                    chart_resources=(resources if origin == "X_chart" else ()),
                    normalize_before_capacity=True,
                )
                if current is None or failure is not None or _restored(produced):
                    break
                seam = "between_pair_steps" if index == 0 \
                    else "before_conditional_repair"
                states.append((seam, current, ()))
        for ordinal, (seam, state, variant_ids) in enumerate(states):
            output.append(IndependentSeam(
                SeamKey(key, seam, ordinal, variant_ids), state,
            ))
    return tuple(sorted(output, key=lambda row: (
        row.key.root, row.key.ordinal, row.key.seam,
        row.key.atomic_variant_ids,
    )))


def reconstruct_effect_partitions(
    domain: IndependentDomain,
    *, seams: Sequence[IndependentSeam] | None = None,
) -> tuple[IndependentPartition, ...]:
    seam_rows = tuple(seams or reconstruct_canonical_seam_states(domain))
    by_root: dict[RootKey, list[IndependentSeam]] = defaultdict(list)
    for seam in seam_rows:
        by_root[seam.key.root].append(seam)
    rows: list[IndependentPartition] = []
    for root in domain.roots:
        ready: list[tuple[str, tuple[SeamKey, ...]]] = []
        excluded: list[str] = []
        for service in domain.services.services:
            literal = _counter(service.operation.required_terms, classes=False)
            classes = _counter(service.operation.required_terms, classes=True)
            matches = tuple(
                seam.key for seam in by_root[root.key]
                if _contains(seam.state.literal_counter, literal)
                or _contains(seam.state.class_counter, classes)
            )
            if matches:
                ready.append((service.service_id, matches))
            else:
                excluded.append(service.service_id)
        rows.append(IndependentPartition(
            root.key,
            tuple(service_id for service_id, _ in ready),
            tuple(sorted(excluded)), tuple(ready),
        ))
    return tuple(sorted(rows, key=lambda row: row.root))


def effect_partition_summary(
    domain: IndependentDomain,
    partitions: Sequence[IndependentPartition] | None = None,
) -> dict[str, object]:
    rows = tuple(partitions or reconstruct_effect_partitions(domain))
    histogram = Counter(len(row.included_service_ids) for row in rows)
    included = sum(len(row.included_service_ids) for row in rows)
    if len(domain.roots) == 36 and len(domain.services.services) == 37_030:
        _require(histogram == EXPECTED_READY_HISTOGRAM
                 and included == EXPECTED_READY_PAIR_COUNT,
                 "live readiness lost 24x41 + 9x97 + 3x98 = 2,151")
    return {
        "root_count": len(rows),
        "service_count": len(domain.services.services),
        "included_pair_count": included,
        "excluded_pair_count": len(rows) * len(domain.services.services) - included,
        "included_count_histogram": dict(sorted(histogram.items())),
        "examined_logical_row_count": len(rows) + included,
    }


def _producer_root_key(value: object) -> RootKey:
    root = _field(value, "root", value)
    return RootKey(
        cast(str, _field(root, "consumer_operation_id")),
        cast(str, _field(root, "chart_operation_id")),
        cast(str, _field(root, "mode")),
    )


def _producer_state(value: object) -> _State:
    state = _field(value, "state", value)
    raw_occurrences = tuple(cast(Sequence[object], _field(
        state, "live_occurrences", (),
    )))
    occurrences = tuple(sorted((
        _Occurrence(
            cast(TermWitness, _field(row, "witness")),
            tuple(cast(Sequence[str], _field(row, "owners", ()))),
            cast(str, _field(row, "origin")),
            cast(str | None, _field(row, "operation_id")),
            None,
            # Before restoration, every non-source descendant of the formal
            # arm lies on the protected lineage.  This is independently
            # checked again on complete attempts.
            (_field(row, "origin") != "named_source"
             or cast(TermWitness, _field(row, "witness")).term_sha256
             == PROTECTED_M_WITNESS_ID),
            cast(int, _field(row, "instance_ordinal", 0)),
            tuple(cast(Sequence[str], _field(row, "provenance_ids", ()))),
        ) for row in raw_occurrences
    ), key=lambda row: row.semantic_key))
    formal = _field(state, "formal_obligation")
    formal_witness = cast(TermWitness, _field(formal, "witness"))
    remaining = tuple(cast(Sequence[str], (
        _field(value, "available_resource_ids")
        if _field(value, "available_resource_ids") is not None
        else _field(state, "remaining_resource_ids", ())
    )))
    used = tuple(cast(Sequence[str], (
        _field(value, "used_resource_ids")
        if _field(value, "used_resource_ids") is not None
        else _field(state, "used_resource_ids", ())
    )))
    return _State(
        occurrences, formal_witness,
        cast(str, _field(formal, "formal_owner_id")),
        cast(str, _field(formal, "cut_id")),
        tuple(sorted(remaining)), tuple(sorted(used)),
        tuple(cast(Sequence[tuple[int, int]], _field(
            state, "boundary_entries", (),
        ))),
        tuple(cast(Sequence[tuple[int, int]], _field(state, "goal_pairs", ()))),
        cast(int, _field(state, "peak_weight")),
    )


def _operation_semantics(value: object) -> tuple[object, ...]:
    return (
        cast(str, _field(value, "operation_id")),
        tuple(_witness_key(row) for row in _canonical_witnesses(cast(
            Sequence[TermWitness], _field(value, "required_terms", ())
        ))),
        tuple(_witness_key(row) for row in _canonical_witnesses(cast(
            Sequence[TermWitness], _field(value, "produced_terms", ())
        ))),
    )


def _check_atomic_variants(
    variants: Sequence[object], *, root: RootKey,
    consumer: IndependentOperation, chart: IndependentOperation,
) -> None:
    from plan24_records import maximum_legal_cancellation_pairings

    rows = tuple(variants)
    _require(rows, "atomic seam has no inherited Plan-24 variants")
    endpoints = tuple(cast(Sequence[object], _field(rows[0], "endpoints", ())))
    _require(endpoints and all(tuple(cast(Sequence[object], _field(
        row, "endpoints", (),
    ))) == endpoints for row in rows),
             "atomic variants disagree on their endpoint shelf")
    operation_ids = {
        cast(str, _field(endpoint, "operation_id")) for endpoint in endpoints
    }
    _require(operation_ids == {
        root.consumer_operation_id, root.chart_operation_id,
    }, "atomic variants belong to another consumer/chart cell")
    raw_required = _canonical_witnesses(cast(Sequence[TermWitness], (
        consumer.required_terms + chart.required_terms
    )))
    raw_produced = _canonical_witnesses(cast(Sequence[TermWitness], (
        consumer.produced_terms + chart.produced_terms
    )))
    endpoint_required = _canonical_witnesses(
        cast(TermWitness, _field(row, "witness")) for row in endpoints
        if _field(row, "side") == "required"
    )
    endpoint_produced = _canonical_witnesses(
        cast(TermWitness, _field(row, "witness")) for row in endpoints
        if _field(row, "side") == "produced"
    )
    _require(endpoint_required == raw_required
             and endpoint_produced == raw_produced,
             "atomic variant endpoints change the raw pair equations")
    expected_pairings = maximum_legal_cancellation_pairings(endpoints)
    actual_pairings = tuple(sorted(
        tuple(sorted((
            cast(str, _field(edge, "left_endpoint_id")),
            cast(str, _field(edge, "right_endpoint_id")),
        ) for edge in cast(Sequence[object], _field(
            variant, "cancellation_edges", (),
        ))))
        for variant in rows
    ))
    _require(actual_pairings == expected_pairings,
             "atomic seam omits or invents a cancellation variant")
    _require(all(zero_sides(
        tuple(cast(Sequence[TermWitness], _field(
            row, "external_required_terms", (),
        ))),
        tuple(cast(Sequence[TermWitness], _field(
            row, "external_produced_terms", (),
        ))),
    ) for row in rows), "atomic variant is not exact in 729 coordinates")


def _reconstruct_control_prefix(
    domain: IndependentDomain, *, arm_id: str, entrance_operation_id: str,
) -> _State:
    """Rebuild one admissible post-expansion prefix from raw operations."""

    entrances = {
        cast(str, _field(row, "operation_id")): row
        for row in domain.handoff.entrances
    }
    _require(entrance_operation_id in entrances,
             "control admissibility names no raw entrance")
    entrance = entrances[entrance_operation_id]
    missing = cast(TermWitness, _field(entrance, "missing_witness"))
    source = replace(
        _source_state(domain), formal_witness=missing,
        formal_owner=f"formal-hole:{arm_id}", formal_cut=arm_id,
    )
    entered, reason, _produced, _canceled, _made = _apply_operation(
        source, entrance, origin="formal_arm", omit_formal=True,
        force_protected_source=(
            domain.protected_source_occurrence.source_occurrence_id
        ),
        provenance_source={
            "provenance_ids": (arm_id, entrance_operation_id),
        },
        a_plus_witness=cast(TermWitness, _field(
            entrance, "a_plus_witness",
        )),
    )
    _require(entered is not None and reason is None,
             "admissible control entrance is not reachable from raw source")
    a_plus = cast(TermWitness, _field(entrance, "a_plus_witness"))
    entered = replace(entered, occurrences=tuple(sorted(
        entered.occurrences, key=lambda row: row.canonical_key,
    )))
    expanded, reason, _produced, _canceled, _made = _apply_operation(
        entered, domain.handoff.expansion_operation, origin="A_expansion",
    )
    _require(expanded is not None and reason is None,
             "admissible control prefix cannot execute raw A expansion")
    # Producer prefix records treat every formal-arm descendant as directed
    # lineage at this pre-restoration stage.  Rebuild that semantic flag from
    # origins instead of trusting occurrence IDs or provenance digests.
    return replace(expanded, occurrences=tuple(sorted((
        replace(row, protected_lineage=(
            row.origin != "named_source"
            or row.witness.term_sha256 == PROTECTED_M_WITNESS_ID
        )) for row in expanded.occurrences
    ), key=lambda row: row.canonical_key)))


def _check_rowwise_controls(
    atlas: object, *, domain: IndependentDomain,
    variants_by_root: Mapping[RootKey, Sequence[object]],
) -> int:
    """Rebuild and execute every nonexceptional arm/root control row.

    Control IDs and their declared labels are not evidence.  The independent
    checker takes the six admissible Plan-24 prefix states, forms their full
    Cartesian product with the raw 36-root locus, and replays the first exact
    ordered/atomic requirement on every row.
    """

    alias = _field(atlas, "alias_atlas")
    if alias is None:
        # Focused seam-only test doubles predate the alias surface.  Real
        # producer SeamAtlas objects always retain it.
        return 0
    producer_controls = tuple(cast(Sequence[object], _field(
        alias, "controls", (),
    )))
    interface = _field(alias, "source_interface")
    admissibilities = tuple(cast(Sequence[object], _field(
        interface, "prefix_admissibilities", (),
    )))
    prefixes = tuple(cast(Sequence[object], _field(
        interface, "prefixes", (),
    )))
    if not producer_controls and not domain.controls:
        return 0
    _require(admissibilities and prefixes,
             "row-wise controls lost their Plan-24 prefix states")
    prefix_by_arm = {
        cast(str, _field(row, "arm_id")): row for row in prefixes
    }
    _require(len(prefix_by_arm) == len(prefixes),
             "control prefixes repeat an arm")
    admissible = tuple(sorted(
        (row for row in admissibilities
         if _field(row, "status") == "admissible"),
        key=lambda row: cast(str, _field(row, "arm_id")),
    ))
    admissible_arms = tuple(cast(str, _field(row, "arm_id"))
                            for row in admissible)
    entrance_by_arm = {
        cast(str, _field(row, "arm_id")):
        cast(str, _field(row, "entrance_operation_id"))
        for row in admissible
    }
    _require(
        len(entrance_by_arm) == len(admissible)
        and len(set(entrance_by_arm.values())) == len(entrance_by_arm)
        and set(entrance_by_arm.values()) == {
            cast(str, _field(row, "operation_id"))
            for row in domain.handoff.entrances
            if _field(row, "operation_id")
            != EXCEPTIONAL_ENTRANCE_OPERATION_ID
        },
        "control arms are not a bijection with the six raw entrances",
    )
    _require(
        set(admissible_arms) <= set(prefix_by_arm)
        and all(
            _field(row, "prefix_state_id")
            == _field(prefix_by_arm[cast(str, _field(row, "arm_id"))],
                      "state_id")
            for row in admissible
        ),
        "admissible control arm is not bound to its exact prefix state",
    )

    expected = {
        (arm_id, root.consumer_operation_id, root.chart_operation_id,
         root.mode): (
            "atomic_required_exact_source_absent"
            if root.mode == "atomic"
            else "required_exact_source_absent"
        )
        for arm_id in admissible_arms for root in domain.roots
    }
    actual: dict[tuple[str, str, str, str], object] = {}
    for row in producer_controls:
        key = (
            cast(str, _field(row, "arm_id")),
            cast(str, _field(row, "consumer_operation_id")),
            cast(str, _field(row, "chart_operation_id")),
            cast(str, _field(row, "mode")),
        )
        _require(key not in actual, "row-wise controls duplicate a row")
        actual[key] = row
    _require(set(actual) == set(expected),
             "row-wise controls omit or invent an arm/root row")
    _require(len(expected) == len(domain.controls),
             "raw control Cartesian product changed")

    consumers = domain.handoff.consumer_operation_by_id
    charts = domain.handoff.chart_operation_by_id
    roots = {row.key: row for row in domain.roots}
    for key, expected_failure in expected.items():
        row = actual[key]
        _require(_field(row, "expected_failure") == expected_failure,
                 "control row changed its exact expected failure")
        arm_id, consumer_id, chart_id, mode = key
        producer_state = _producer_state(prefix_by_arm[arm_id])
        state = _reconstruct_control_prefix(
            domain, arm_id=arm_id,
            entrance_operation_id=entrance_by_arm[arm_id],
        )
        _require(
            state.semantic_key == producer_state.semantic_key,
            "admissible control prefix differs from raw source replay",
        )
        resources = tuple(sorted(_chart_resources(domain, chart_id)))
        state = replace(
            state, remaining_resources=resources, used_resources=(),
        )
        root_key = RootKey(consumer_id, chart_id, mode)
        _require(root_key in roots,
                 "control row is outside the raw root locus")
        if mode == "atomic":
            variants = tuple(variants_by_root.get(root_key, ()))
            _require(variants, "atomic control has no inherited variants")
            replayed = 0
            for variant in variants:
                if _field(variant, "status") == "obstructed":
                    continue
                replayed += 1
                (
                    after, reason, _produced, _canceled, _made,
                    _component_edges,
                ) = _apply_atomic_variant(state, variant)
                _require(
                    after is None and _parse_failure(reason)[0] == "source",
                    "atomic control is not an exact-source-absence replay",
                )
            _require(replayed > 0,
                     "atomic control retained only obstructed variants")
        else:
            if mode == "R_then_X":
                after, reason, _produced, _canceled, _made = _apply_operation(
                    state, consumers[consumer_id], origin="R1_consumer",
                    normalize_before_capacity=True,
                )
                _require(
                    after is None and _parse_failure(reason)[0] == "source",
                    "R-then-X control is not a first-step source absence",
                )
            else:
                after_chart, chart_reason, _produced, _canceled, _made = _apply_operation(
                    state, charts[chart_id], origin="X_chart",
                    chart_resources=resources,
                    normalize_before_capacity=True,
                )
                _require(
                    after_chart is not None and chart_reason is None,
                    "X-then-R control did not replay its successful chart",
                )
                after, reason, _produced, _canceled, _made = _apply_operation(
                    after_chart, consumers[consumer_id],
                    origin="R1_consumer",
                    normalize_before_capacity=True,
                )
                _require(
                    after is None and _parse_failure(reason)[0] == "source",
                    "X-then-R control is not a post-chart source absence",
                )
    return len(expected)


@dataclass(frozen=True, slots=True)
class CheckedSeamAtlas:
    root_count: int
    reached_seam_count: int
    included_pair_count: int
    excluded_pair_count: int
    included_count_histogram: tuple[tuple[int, int], ...]
    seams: tuple[IndependentSeam, ...] = field(compare=False, repr=False)
    partitions: tuple[IndependentPartition, ...] = field(compare=False, repr=False)
    atomic_variants: tuple[tuple[RootKey, tuple[object, ...]], ...] = field(
        compare=False, repr=False,
    )
    control_count: int = 0


def check_seam_atlas(
    atlas: object, *, domain: IndependentDomain,
) -> CheckedSeamAtlas:
    """Compare a producer ``SeamAtlas`` directly with raw semantic replay."""

    producer_roots = tuple(cast(Sequence[object], _field(atlas, "roots", ())))
    producer_partitions = tuple(cast(Sequence[object], _field(
        atlas, "partitions", (),
    )))
    _require(len(producer_roots) == len(domain.roots),
             "seam atlas omits a semantic root")
    expected_root_keys = tuple(row.key for row in domain.roots)
    actual_root_keys = tuple(sorted(_producer_root_key(row)
                                    for row in producer_roots))
    _require(actual_root_keys == expected_root_keys,
             "seam atlas changes the consumer/chart/mode Cartesian product")
    service_ids = tuple(sorted(cast(Sequence[str], _field(
        atlas, "service_ids", (),
    ))))
    expected_service_ids = tuple(sorted(row.service_id
                                        for row in domain.services.services))
    _require(service_ids == expected_service_ids,
             "seam atlas changes the raw directed service shelf")

    roots_by_key = {_producer_root_key(row): row for row in producer_roots}
    raw_consumers = _operation_by_id(domain.handoff.consumer_operations)
    raw_charts = _operation_by_id(domain.handoff.chart_operations)
    variants_by_root: dict[RootKey, tuple[object, ...]] = {}
    for root in domain.roots:
        producer = roots_by_key[root.key]
        _require(
            _operation_semantics(_field(producer, "consumer"))
            == _operation_semantics(raw_consumers[root.consumer_operation_id])
            and _operation_semantics(_field(producer, "chart"))
            == _operation_semantics(raw_charts[root.chart_operation_id]),
            "seam root changes its raw consumer or chart operation",
        )
        states = tuple(cast(Sequence[object], _field(producer, "states", ())))
        if root.mode == "atomic":
            atomic_rows = tuple(row for row in states
                                if _field(_field(row, "key"), "seam")
                                == "before_atomic")
            _require(len(atomic_rows) == 1,
                     "atomic root has no unique pre-envelope seam")
            variants = tuple(cast(Sequence[object], _field(
                atomic_rows[0], "atomic_variants", (),
            )))
            _check_atomic_variants(
                variants, root=root.key,
                consumer=raw_consumers[root.consumer_operation_id],
                chart=raw_charts[root.chart_operation_id],
            )
            variants_by_root[root.key] = variants

    expected_seams = reconstruct_canonical_seam_states(
        domain, atomic_variants=variants_by_root,
    )
    expected_by_key = {row.key: row for row in expected_seams}
    actual_by_key: dict[SeamKey, object] = {}
    for producer_root in producer_roots:
        root = _producer_root_key(producer_root)
        for state in cast(Sequence[object], _field(producer_root, "states", ())):
            key_value = _field(state, "key")
            key = SeamKey(
                root, cast(str, _field(key_value, "seam")),
                cast(int, _field(key_value, "ordinal")),
                tuple(cast(Sequence[str], _field(
                    key_value, "atomic_variant_ids", (),
                ))),
            )
            _require(key not in actual_by_key,
                     "seam atlas duplicates one semantic state")
            actual_by_key[key] = state
    _require(set(actual_by_key) == set(expected_by_key),
             "seam atlas omits or invents a reached legal seam")
    for key, expected in expected_by_key.items():
        actual = _producer_state(actual_by_key[key])
        _require(actual.semantic_key == expected.state.semantic_key,
                 f"seam state differs at {key}")

    partitions = reconstruct_effect_partitions(domain, seams=expected_seams)
    expected_partitions = {row.root: row for row in partitions}
    actual_partition_by_root = {
        _producer_root_key(row): row for row in producer_partitions
    }
    _require(set(actual_partition_by_root) == set(expected_partitions),
             "readiness partition omits a semantic root")
    for root, expected in expected_partitions.items():
        actual = actual_partition_by_root[root]
        included_rows = tuple(cast(Sequence[object], _field(
            actual, "included", (),
        )))
        actual_included = tuple(cast(str, _field(row, "service_id"))
                                for row in included_rows)
        actual_excluded = tuple(cast(Sequence[str], _field(
            actual, "excluded_service_ids", (),
        )))
        _require(actual_included == expected.included_service_ids
                 and actual_excluded == expected.excluded_service_ids,
                 "readiness partition changes its exact source-match split")
        ready_expected = dict(expected.ready_seams_by_service)
        for readiness in included_rows:
            service_id = cast(str, _field(readiness, "service_id"))
            matches = tuple(cast(Sequence[object], _field(
                readiness, "matches", (),
            )))
            actual_keys = tuple(
                SeamKey(
                    root,
                    cast(str, _field(_field(match, "seam"), "seam")),
                    cast(int, _field(_field(match, "seam"), "ordinal")),
                    tuple(cast(Sequence[str], _field(
                        _field(match, "seam"), "atomic_variant_ids", (),
                    ))),
                ) for match in matches
            )
            _require(actual_keys == ready_expected[service_id],
                     "ready service changes its complete matching seam set")
            service = next(row for row in domain.services.services
                           if row.service_id == service_id)
            required_literal = _counter(
                service.operation.required_terms, classes=False,
            )
            required_class = _counter(
                service.operation.required_terms, classes=True,
            )
            for match, key in zip(matches, actual_keys, strict=True):
                seam = expected_by_key[key]
                literal = _contains(seam.state.literal_counter,
                                    required_literal)
                classes = _contains(seam.state.class_counter, required_class)
                _require(_field(match, "literal_ready") == literal
                         and _field(match, "class_ready") == classes,
                         "readiness flags differ from witness multiplicities")

    control_count = _check_rowwise_controls(
        atlas, domain=domain, variants_by_root=variants_by_root,
    )
    summary = effect_partition_summary(domain, partitions)
    return CheckedSeamAtlas(
        len(domain.roots), len(expected_seams),
        cast(int, summary["included_pair_count"]),
        cast(int, summary["excluded_pair_count"]),
        tuple(sorted(cast(Mapping[int, int], summary[
            "included_count_histogram"
        ]).items())), expected_seams, partitions,
        tuple(sorted(variants_by_root.items())), control_count,
    )


@dataclass(frozen=True, slots=True)
class FailureCharge:
    predicate: str
    seam: str
    atomic_variant_id: str | None
    required_counter: tuple[tuple[str, int], ...]
    available_counter: tuple[tuple[str, int], ...]
    protected_port_state: tuple[object, ...]
    boundary_entries: tuple[tuple[int, int], ...]
    goal_pairs: tuple[tuple[int, int], ...]
    remaining_resources: tuple[str, ...]
    used_resources: tuple[str, ...]
    collision_columns: tuple[int, ...]
    required_literal_counter: tuple[tuple[str, int], ...] = ()
    available_literal_counter: tuple[tuple[str, int], ...] = ()
    exact_reason: str = ""


@dataclass(frozen=True, slots=True, order=True)
class AttemptKey:
    """One member of the declared root/service/seam/variant grammar."""

    root: RootKey
    service_id: str | None
    seam: str
    atomic_variant_id: str | None
    realization_ordinal: int = 0


@dataclass(frozen=True, slots=True)
class _ReplayEvent:
    operation_id: str
    role: str
    applied: bool
    consumed_occurrence_ids: tuple[str, ...]
    produced_occurrence_ids: tuple[str, ...]
    canceled_occurrence_pairs: tuple[tuple[str, str], ...]
    missing_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    collision_columns: tuple[int, ...] = ()
    reason: str = "applied"
    # Ordinary operations have one owner-flow component and therefore use
    # their consumed/produced Cartesian product.  Atomic variants can have
    # several disconnected components; those events carry this exact ledger.
    causal_occurrence_edges: tuple[tuple[str, str], ...] = ()
    # Exact objects are retained internally for the independent macro
    # boundary replay.  They are intentionally absent from the public trace
    # semantic above, where IDs plus state replay remain the contract.
    produced_occurrences: tuple[_Occurrence, ...] = field(
        default=(), compare=False, repr=False,
    )
    canceled_occurrence_bindings: tuple[
        tuple[_Occurrence, _Occurrence], ...
    ] = field(default=(), compare=False, repr=False)


@dataclass(frozen=True, slots=True)
class _ReplayTrace:
    protected_input_occurrence_id: str
    transition_events: tuple[_ReplayEvent, ...]
    causal_edges: tuple[tuple[str, str], ...]
    restoration_operation_id: str | None
    restored_occurrence_id: str | None
    checkpoint_present: bool
    remaining_suffix_operation_ids: tuple[str, ...]
    checkpoint_remaining_resource_ids: tuple[str, ...] = ()
    checkpoint_used_resource_ids: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class AttemptOutcome:
    root: RootKey
    service_id: str | None
    seam: str
    atomic_variant_id: str | None
    status: str
    typed_effect: object | None
    cost7: tuple[int, ...]
    failure_class: str | None = None
    failure_charge: FailureCharge | None = None
    effect_compatible: bool = False
    algebraic_complement: bool = False
    exact_witness_restored: bool = False
    directed_lineage_valid: bool = False
    nonowner_context_tail_repair_valid: bool = False
    inherited_owner_tuple_equal: bool = False
    excess_owners: tuple[str, ...] = ()
    presentation_kind: str = "nonnative"
    alias_class: str = "not_compared"
    paired_collapsed: object | None = field(default=None, compare=False)
    trace: object | None = field(default=None, compare=False)
    checkpoint_state: _State | None = field(default=None, compare=False)
    terminal_state: _State | None = field(default=None, compare=False)
    shadow_terminal_state: _State | None = field(default=None, compare=False)


@dataclass(frozen=True, slots=True)
class PairedCollapsedOutcome:
    """Operational replay of the same service against the collapsed K4 face.

    This is deliberately a semantic sub-outcome, not an attestation attached
    to the expanded route.  In particular its failure charge and Pareto cost
    are independently computed and later enter the frontier in their own
    right.
    """

    root: RootKey
    service_id: str | None
    seam: str
    status: str
    typed_effect: object
    cost7: tuple[int, ...]
    failure_class: str | None
    failure_charge: FailureCharge | None
    effect_compatible: bool
    algebraic_complement: bool
    coordinate_success: bool
    exact_729_replay: bool
    original_protected_m_untouched: bool
    comparison_charges_second_service: bool
    classification: str
    trace: tuple[str, ...] = field(compare=False)
    expanded_terminal_owner_counter: object | None = None
    collapsed_terminal_owner_counter: object = ()
    inherited_owner_agreement: bool | None = None


def _failure_charge(
    predicate: str, *, seam: str, variant_id: str | None,
    state: _State, required: Sequence[TermWitness] = (),
    collisions: Sequence[int] = (), protected_source_id: str | None = None,
    protected_witness: TermWitness | None = None,
    exact_reason: str | None = None,
) -> FailureCharge:
    exact_rows = tuple(
        row for row in state.occurrences
        if row.witness.term_sha256 == PROTECTED_M_WITNESS_ID
    )
    source_live = any(row.source_id == protected_source_id
                      for row in exact_rows)
    lineage_count = sum(state.formal_owner in row.owners
                        for row in exact_rows)
    protected_template = protected_witness or (
        exact_rows[0].witness if exact_rows else None
    )
    opposite = bool(protected_template is not None and any(
        row.witness.column == protected_template.column
        and row.witness.entries == _opposite(protected_template.entries)
        for row in state.occurrences
    ))
    label = (
        "duplicate" if len(exact_rows) > 1 else
        "source_live" if len(exact_rows) == 1 and source_live else
        "restored_lineage" if len(exact_rows) == 1
        and lineage_count == 1 else
        "restored_disconnected" if len(exact_rows) == 1 else
        "opposite" if opposite else "open"
    )
    return FailureCharge(
        predicate, seam, variant_id,
        _counter(required, classes=True), state.class_counter,
        (
            label, len(exact_rows), source_live, lineage_count,
            tuple(sorted({row.owners for row in exact_rows})),
        ),
        state.boundary_entries, state.goal_pairs,
        state.remaining_resources, state.used_resources,
        tuple(sorted(set(collisions))),
        _counter(required, classes=False), state.literal_counter,
        predicate if exact_reason is None else exact_reason,
    )


def _parse_failure(value: str | None) -> tuple[str, tuple[int, ...]]:
    if value is None:
        return "none", ()
    if value.startswith((
        "collision", "ambiguous_owner_cancellation",
        "repeated_support_column", "owner_ambiguous_or_column_collision",
        "column_collision",
    )):
        _, _, suffix = value.partition(":")
        return "collision", tuple(
            int(row) for row in suffix.split(",") if row
        )
    if value.startswith(("capacity", "positive_expansion_frontier")):
        _, _, suffix = value.partition(":")
        return "capacity", tuple(
            int(row) for row in suffix.split(",") if row
        )
    if value.startswith(("formal_hole", "formal_obligation_contamination")):
        _, _, suffix = value.partition(":")
        return "formal_hole", tuple(
            int(row) for row in suffix.split(",") if row
        )
    return cast(str, _failure_semantic(value)), ()


def _operation_exact_reason(
    value: str | None, *, service_step: bool = False,
    prefix_step: bool = False,
) -> str:
    """Translate an independently derived transaction result to its API label.

    The checker retains more column diagnostics than the producer on a few
    paths.  This function removes only those diagnostics and mirrors the
    producer's distinct transaction vocabularies; it never merges two
    scientific first-failure predicates.
    """

    _require(value is not None, "failed operation has no exact reason")
    text = str(value)
    marker = text.partition(":")[0]
    if service_step:
        return {
            "required_exact_source_absent": "source_prerequisite_absent",
            "formal_obligation_contamination": (
                "formal_hole_binding_or_collision"
            ),
            "ambiguous_owner_cancellation": (
                "owner_ambiguous_or_column_collision"
            ),
            "repeated_support_column": (
                "owner_ambiguous_or_column_collision"
            ),
        }.get(marker, marker)
    if prefix_step and marker in {
        "ambiguous_owner_cancellation", "repeated_support_column",
    }:
        return "column_collision"
    return marker


def _select_occurrences(
    state: _State, required: Sequence[tuple[object, TermWitness]],
) -> tuple[dict[object, _Occurrence], tuple[TermWitness, ...]]:
    pending = list(state.occurrences)
    selected: dict[object, _Occurrence] = {}
    missing: list[TermWitness] = []
    for label, wanted in required:
        candidates = [(index, row) for index, row in enumerate(pending)
                      if row.witness == wanted]
        if not candidates:
            wanted_class = full_witness_class_id(wanted)
            candidates = [(index, row) for index, row in enumerate(pending)
                          if full_witness_class_id(row.witness) == wanted_class]
        if not candidates:
            missing.append(wanted)
            continue
        index, occurrence = min(
            candidates, key=lambda item: item[1].canonical_key,
        )
        selected[label] = occurrence
        pending.pop(index)
    return selected, tuple(sorted(missing, key=_witness_key))


def _apply_atomic_variant(
    state: _State, variant: object,
) -> tuple[
    _State | None, str | None, tuple[_Occurrence, ...],
    tuple[tuple[str, str], ...], tuple[_Occurrence, ...],
    tuple[tuple[str, str], ...],
]:
    """Replay one inherited atomic cancellation/owner/resource variant."""

    if _field(variant, "status") == "obstructed":
        reasons = tuple(cast(Sequence[str], _field(
            variant, "obstruction_reasons", (),
        )))
        return None, "atomic_structure:" + ",".join(reasons), (), (), (), ()
    endpoints = {
        _field(row, "endpoint_id"): row
        for row in cast(Sequence[object], _field(variant, "endpoints", ()))
    }
    required_ids = tuple(cast(Sequence[str], _field(
        variant, "external_required_endpoint_ids", (),
    )))
    produced_ids = tuple(cast(Sequence[str], _field(
        variant, "external_produced_endpoint_ids", (),
    )))
    required_terms = tuple(sorted((
        cast(TermWitness, _field(endpoints[endpoint_id], "witness"))
        for endpoint_id in required_ids
    ), key=_witness_key))
    selected_ordered, missing = _select_occurrences(
        state, tuple(enumerate(required_terms)),
    )
    if missing:
        return None, "atomic_required_exact_source_absent", (), (), (), ()
    # Plan-24 first resolves the canonical witness multiset (including gauge
    # substitutions), then binds those selected occurrences back to endpoint
    # identities.  Binding endpoint-first can swap two gauge-equivalent rows
    # and therefore change owner flow.
    selected_pending = [
        (wanted, selected_ordered[index])
        for index, wanted in enumerate(required_terms)
    ]
    selected: dict[str, _Occurrence] = {}
    for endpoint_id in required_ids:
        wanted = cast(TermWitness, _field(endpoints[endpoint_id], "witness"))
        position = next((
            index for index, (required, _row)
            in enumerate(selected_pending) if required == wanted
        ), None)
        _require(position is not None,
                 "atomic endpoint lost its canonical selected input")
        _required, selected[endpoint_id] = selected_pending.pop(position)
    _require(not selected_pending,
             "atomic selection retained an unbound external input")
    before_resources = _field(variant, "resource_before")
    after_resources = _field(variant, "resource_after")
    wanted_resources = tuple(sorted(cast(Sequence[str], _field(
        before_resources, "resource_ids", (),
    ))))
    if state.remaining_resources != wanted_resources or state.used_resources:
        return None, "chart_resource_mismatch", (), (), (), ()

    owners_by_output: dict[str, tuple[str, ...]] = {}
    lineage_by_output: dict[str, bool] = {}
    component_ports: list[tuple[tuple[str, ...], tuple[str, ...]]] = []
    for component in cast(Sequence[object], _field(
        variant, "owner_components", (),
    )):
        input_ids = tuple(
            cast(str, binding[0])
            for binding in cast(Sequence[tuple[object, object]], _field(
                component, "input_owner_bindings", (),
            ))
        )
        output_ids = tuple(
            cast(str, binding[0])
            for binding in cast(Sequence[tuple[object, object]], _field(
                component, "output_owner_bindings", (),
            ))
        )
        component_ports.append((input_ids, output_ids))
        owners = tuple(sorted({
            owner for endpoint_id in input_ids
            for owner in selected[endpoint_id].owners
        }))
        lineage = any(selected[endpoint_id].protected_lineage
                      for endpoint_id in input_ids)
        for endpoint_id in output_ids:
            owners_by_output[endpoint_id] = owners
            lineage_by_output[endpoint_id] = lineage
    if any(not owners_by_output.get(endpoint_id)
           for endpoint_id in produced_ids):
        return (
            None, "atomic_ownerless_external_output_component", (), (), (),
            (),
        )

    # ``_Occurrence.witness`` is intentionally excluded from dataclass
    # equality, so value-set subtraction would conflate two witness-distinct
    # rows carrying the same metadata.  Selection returns the actual objects
    # from this state; remove those exact objects only.
    selected_object_ids = {id(row) for row in selected.values()}
    pending = [row for row in state.occurrences
               if id(row) not in selected_object_ids]
    operation_id = cast(str, _field(variant, "variant_id"))
    provenance = tuple(sorted({
        operation_id, cast(str, _field(variant, "pair_id")),
        *(cast(str, _field(row, "operation_id"))
          for row in endpoints.values()),
    }))
    new_rows_list: list[_Occurrence] = []
    new_by_endpoint: dict[str, _Occurrence] = {}
    ordinal_working = list(pending)
    for endpoint_id in produced_ids:
        witness = cast(TermWitness, _field(endpoints[endpoint_id], "witness"))
        row = _Occurrence(
            witness, owners_by_output[endpoint_id], "atomic_R1_X",
            operation_id, None, lineage_by_output[endpoint_id],
            _next_occurrence_ordinal(ordinal_working, witness), provenance,
        )
        new_rows_list.append(row)
        new_by_endpoint[endpoint_id] = row
        ordinal_working.append(row)
    new_rows = tuple(new_rows_list)
    component_edges = tuple(sorted({
        (selected[input_id].occurrence_id,
         new_by_endpoint[output_id].occurrence_id)
        for input_ids, output_ids in component_ports
        for input_id in input_ids
        for output_id in output_ids
        if input_id in selected and output_id in new_by_endpoint
    }))
    _require(
        all(left in {row.occurrence_id for row in selected.values()}
            for left, _right in component_edges)
        and all(right in {row.occurrence_id for row in new_rows}
                for _left, right in component_edges),
        "atomic causal edge escaped its external endpoint ledger",
    )
    if any(full_witness_class_id(row.witness)
           == full_witness_class_id(state.formal_witness)
           for row in new_rows):
        return (
            None,
            f"formal_obligation_contamination:{state.formal_witness.column}",
            (), (), new_rows, component_edges,
        )
    frontier = len(pending) + len(new_rows)
    normalized, canceled, collisions, ambiguities = _normalize_detailed(
        (*pending, *new_rows),
    )
    if frontier > MAX_PEAK_WEIGHT or normalized is None:
        if ambiguities:
            reason = "ambiguous_owner_cancellation:" + ",".join(
                map(str, collisions)
            )
        elif frontier > MAX_PEAK_WEIGHT:
            reason = "positive_expansion_frontier:" + ",".join(
                map(str, collisions)
            )
        else:
            reason = "repeated_support_column:" + ",".join(
                map(str, collisions)
            )
        return None, reason, (), canceled, new_rows, component_edges
    used = tuple(sorted(cast(Sequence[str], _field(
        after_resources, "resource_ids", wanted_resources,
    ))))
    result = _State(
        normalized, state.formal_witness, state.formal_owner,
        state.formal_cut, (), used, state.boundary_entries,
        state.goal_pairs, max(state.peak_weight, frontier, len(normalized)),
    )
    protected_failure = _protected_transition_failure(
        state, result, producer_reason=True,
    )
    if protected_failure is not None:
        return (
            None, protected_failure, (), canceled, new_rows,
            component_edges,
        )
    new_object_ids = {id(row) for row in new_rows}
    return result, None, tuple(
        row for row in normalized if id(row) in new_object_ids
    ), canceled, new_rows, component_edges


def _anchor_valid(source: _State, terminal: _State) -> bool:
    columns = set(PROTECTED_ANCHOR_COLUMNS)
    left = Counter(
        (row.witness.column, _witness_key(row.witness), row.owners)
        for row in source.occurrences if row.witness.column in columns
    )
    right = Counter(
        (row.witness.column, _witness_key(row.witness), row.owners)
        for row in terminal.occurrences if row.witness.column in columns
    )
    return left == right


def _protected_transition_failure(
    before: _State, after: _State, *, producer_reason: bool = False,
) -> str | None:
    """Rebuild the literal protected-column transaction guard.

    A protected column which is not live before a transition imposes no
    condition on a newly created row.  Once a row is live, however, its full
    witness and owner colour must survive the transition.  Occurrence identity
    is intentionally checked later: a same-owner consume/recreate operation is
    algebraically legal but does not preserve the earliest restoration.
    """

    before_by_column = {row.witness.column: row for row in before.occurrences}
    after_by_column = {row.witness.column: row for row in after.occurrences}
    for column in (*PROTECTED_ANCHOR_COLUMNS, PROTECTED_M_COLUMN):
        left = before_by_column.get(column)
        if left is None:
            continue
        right = after_by_column.get(column)
        if right is None or (right.witness, right.owners) != (
            left.witness, left.owners,
        ):
            if producer_reason:
                return (
                    "protected_m_owner_changed"
                    if column == PROTECTED_M_COLUMN else "sealed_anchor_changed"
                )
            return "owner" if column == PROTECTED_M_COLUMN else "context"
    return None


def _service_protected_failure(
    before: _State, after: _State, *, before_entrance: bool,
) -> str | None:
    """Apply the producer's content guard before committing a service.

    At every seam the seven anchor columns are sealed.  At the pre-entrance
    seam the protected M column is sealed as well; its *source occurrence*
    has a second, stricter identity guard in ``_replay_attempt``.
    """

    columns = set(PROTECTED_ANCHOR_COLUMNS)
    if before_entrance:
        columns.add(PROTECTED_M_COLUMN)
    for old in before.occurrences:
        if old.witness.column not in columns:
            continue
        multiplicity = sum(
            row.witness == old.witness and row.owners == old.owners
            for row in after.occurrences
        )
        if multiplicity != 1:
            return "context"
    return None


def _atomic_suffix_event_reason(
    domain: IndependentDomain, root: IndependentRoot, state: _State,
) -> tuple[str, tuple[TermWitness, ...]]:
    """Replay the atomic envelope's embedded suffix preflight for its event.

    The atomic transition event is causal input to checkpoint discovery, so it
    must be appended before the route-level restoration verdict.  Its reason,
    however, describes the already-computed pair-clearance/repair preflight.
    This pure replay supplies that reason without mutating the route state or
    borrowing the producer's result object.
    """

    forbidden = {
        domain.handoff.r1_minus_class_id,
        full_witness_class_id(
            domain.handoff.chart_operation_by_id[
                root.chart_operation_id
            ].required_terms[0]
        ),
    }
    if any(full_witness_class_id(row.witness) in forbidden
           for row in state.occurrences):
        return "unconsumed_pair_prerequisite", ()

    repair = domain.handoff.repair_operation
    required = tuple(repair.required_terms)
    _selected, missing = _select_occurrences(
        state, tuple(enumerate(required)),
    )
    if missing:
        return "repair_required_exact_source_absent", missing

    source = _source_state(domain)
    source_by_column = {row.witness.column: row for row in source.occurrences}
    state_by_column = {row.witness.column: row for row in state.occurrences}
    source_m = source_by_column.get(PROTECTED_M_COLUMN)
    state_m = state_by_column.get(PROTECTED_M_COLUMN)
    if state.boundary_entries != source.boundary_entries:
        return "open_boundary_changed", ()
    if state.goal_pairs != source.goal_pairs:
        return "goal_partition_changed", ()
    if not any(state.formal_owner in row.owners for row in state.occurrences):
        return "formal_owner_not_visible", ()
    if source_m is None:
        return "protected_m_source_absent", ()
    if state_m is None or (state_m.witness, state_m.owners) != (
        source_m.witness, source_m.owners,
    ):
        return "protected_m_owner_changed", ()
    if not _anchor_valid(source, state):
        return "sealed_anchor_changed", ()
    if any(row.witness.column == REPAIR_COLLISION_COLUMN
           for row in state.occurrences):
        return "repair_collision_column_live", ()
    if state.remaining_resources:
        return "open_chart_resources", ()

    after, raw_failure, _new, _canceled, _made = _apply_operation(
        state, repair, origin="fixed_repair",
    )
    if after is None:
        return _operation_exact_reason(raw_failure), ()
    protected_failure = _protected_transition_failure(
        state, after, producer_reason=True,
    )
    if protected_failure is not None:
        return protected_failure, ()
    if not any(after.formal_owner in row.owners for row in after.occurrences):
        return "formal_owner_not_visible", ()
    if term_sum(tuple(row.witness for row in after.occurrences)) \
            != term_sum(tuple(row.witness for row in state.occurrences)):
        return "repair_symbolic_replay_changed_tensor", ()
    return "conditional_suffix", ()


def _terminal_owner_counter(state: _State) -> tuple[
    tuple[tuple[object, ...], tuple[str, ...], int], ...
]:
    """Canonical multiplicity of exact terminal witnesses and owner tuples."""

    counts = Counter(
        (_witness_key(row.witness), row.owners) for row in state.occurrences
    )
    return tuple(sorted(
        ((witness, owners, multiplicity)
         for (witness, owners), multiplicity in counts.items()),
        key=repr,
    ))


def _typed_effect(
    root: RootKey, service: IndependentServiceClass | None,
) -> tuple[object, ...]:
    del root  # root is already an independent field of every outcome.
    operation = None if service is None else service.operation
    return (
        () if operation is None else tuple(
            _witness_key(row) for row in operation.required_terms
        ),
        () if operation is None else tuple(
            _witness_key(row) for row in operation.produced_terms
        ),
    )


def _signed_effect_counter(
    required: Sequence[TermWitness], produced: Sequence[TermWitness],
) -> Counter[tuple[object, ...]]:
    """Return the exact directed witness effect ``produced-required``."""

    result: Counter[tuple[object, ...]] = Counter(
        _witness_key(row) for row in produced
    )
    result.subtract(_witness_key(row) for row in required)
    for key in tuple(result):
        if result[key] == 0:
            del result[key]
    return result


def _relative_signed_effect_counter(
    domain: IndependentDomain, required: Sequence[TermWitness],
    produced: Sequence[TermWitness],
) -> Counter[tuple[object, ...]]:
    """Project a signed effect modulo the fixed formal-hole obligation."""

    formal_class = full_witness_class_id(_source_state(domain).formal_witness)
    return _signed_effect_counter(
        tuple(row for row in required
              if full_witness_class_id(row) != formal_class),
        tuple(row for row in produced
              if full_witness_class_id(row) != formal_class),
    )


def _root_signed_effect(
    domain: IndependentDomain, root: IndependentRoot,
) -> Counter[tuple[object, ...]]:
    consumer = domain.handoff.consumer_operation_by_id[
        root.consumer_operation_id
    ]
    required, produced = _operation_external_sides((
        domain.exceptional_entrance,
        domain.handoff.expansion_operation,
        consumer,
    ))
    return _relative_signed_effect_counter(domain, required, produced)


def _effect_flags(
    domain: IndependentDomain, root: IndependentRoot,
    service: IndependentServiceClass | None,
    *, root_effect: Counter[tuple[object, ...]] | None = None,
) -> tuple[bool, bool, int]:
    """Classify the literal signed effect independently of causal replay.

    Compatibility means that the optional operation strictly reduces the
    exact exterior L1 charge.  Complementarity is the stronger zero-sum
    condition.  The no-service native face is the one calibrated exception:
    its already-proved collapsed K4 presentation supplies the comparison
    complement without consuming a service.
    """

    root_effect = (_root_signed_effect(domain, root)
                   if root_effect is None else root_effect)
    combined = root_effect.copy()
    if service is not None:
        combined.update(_relative_signed_effect_counter(
            domain,
            service.operation.required_terms,
            service.operation.produced_terms,
        ))
    root_size = sum(abs(value) for value in root_effect.values())
    combined_size = sum(abs(value) for value in combined.values())
    complement = not any(combined.values())
    if root.native and service is None:
        complement = domain.k4.exact_729_replay
    compatible = complement or combined_size < root_size
    return compatible, complement, 0 if complement else combined_size


@dataclass(frozen=True, slots=True)
class _ReplayOperation:
    operation_id: str
    required_terms: tuple[TermWitness, ...]
    produced_terms: tuple[TermWitness, ...]


def _visible_collapsed_required(
    domain: IndependentDomain,
) -> tuple[TermWitness, ...]:
    rows = list(domain.k4.required_terms)
    matches = [index for index, row in enumerate(rows)
               if row == _source_state(domain).formal_witness]
    _require(len(matches) == 1,
             "collapsed K4 face lost its unique formal operand")
    rows.pop(matches[0])
    return tuple(rows)


def _collapsed_service_stage(
    domain: IndependentDomain, root: IndependentRoot, seam: str,
    service: IndependentServiceClass | None,
) -> tuple[str, str | None]:
    """Factor one expanded service through the collapsed K4 dependency DAG."""

    if service is None:
        return "none", None
    required_classes = Counter(
        full_witness_class_id(row) for row in service.operation.required_terms
    )
    a_class = full_witness_class_id(domain.handoff.a_plus_witness)
    r1_class = domain.handoff.r1_minus_class_id
    x_class = domain.handoff.x_plus_class_id

    if seam == "before_A_expansion":
        if required_classes.get(a_class, 0):
            return (
                "nonfactorable",
                "collapsed_internal_A_source_not_factorable",
            )
        return "before_k4", None
    if seam in {"before_atomic", "before_first_pair_step"}:
        if required_classes.get(r1_class, 0):
            return (
                "nonfactorable",
                "collapsed_internal_R1_source_not_factorable",
            )
        if required_classes.get(x_class, 0):
            return "after_k4", None
        return "before_k4", None
    if seam == "between_pair_steps" and root.mode == "R_then_X":
        return "after_k4", None
    if seam == "between_pair_steps" and root.mode == "X_then_R":
        if required_classes.get(r1_class, 0):
            return (
                "nonfactorable",
                "collapsed_internal_R1_source_not_factorable",
            )
        return "after_chart", None
    if seam == "before_conditional_repair":
        return "after_chart", None
    return "before_k4", None


def _replay_collapsed(
    *, domain: IndependentDomain, root: IndependentRoot,
    source: _State, seam: str,
    service: IndependentServiceClass | None,
    atomic_variant_id: str | None,
    effect_flags: tuple[bool, bool, int],
    expanded_terminal: _State | None,
) -> PairedCollapsedOutcome:
    """Replay ``same service + collapsed K4 + chart + repair`` literally."""

    _require(root.native, "only a native K4 root has a collapsed comparison")
    state = source
    expected_resources = tuple(sorted(_chart_resources(
        domain, root.chart_operation_id,
    )))
    _require(
        state.remaining_resources == expected_resources
        and not state.used_resources,
        "collapsed replay did not start with the root's exact chart resources",
    )
    plain_source = _source_state(domain)
    source_weight = len(plain_source.occurrences)
    original_source_id = cast(
        str, domain.protected_source_occurrence.source_occurrence_id,
    )
    service_id = None if service is None else service.service_id
    effect_compatible, complement, exterior_residual = effect_flags
    collapsed = _ReplayOperation(
        K4_RELATION_ID, domain.k4.required_terms, domain.k4.produced_terms,
    )
    chart = domain.handoff.chart_operation_by_id[root.chart_operation_id]
    operations: list[str] = []
    service_committed = False
    attempted_peak = state.peak_weight
    failure: str | None = None
    exact_failure_reason: str | None = None
    failed_required: tuple[TermWitness, ...] = ()
    collision_columns: tuple[int, ...] = ()
    core_checkpoint = False
    continuation_missing = 0

    def apply(
        operation: object, *, origin: str, omit_formal: bool = False,
        chart_step: bool = False,
        circular_sources: Sequence[TermWitness] = (),
        trace_id: str | None = None, service_step: bool = False,
    ) -> bool:
        nonlocal state, failure, exact_failure_reason
        nonlocal failed_required, collision_columns
        nonlocal attempted_peak
        nonlocal continuation_missing
        before = state
        required = tuple(cast(Sequence[TermWitness], _field(
            operation, "required_terms", (),
        )))
        visible_required = (
            _visible_collapsed_required(domain) if omit_formal else required
        )
        selected, missing = _select_occurrences(
            state, tuple(enumerate(visible_required)),
        )
        protected = next((
            row for row in before.occurrences
            if row.source_id == original_source_id
        ), None) if service_step else None
        if (
            service_step and not missing and protected is not None
            and id(protected) in {id(row) for row in selected.values()}
        ):
            failure = "source"
            exact_failure_reason = (
                "protected_source_consumed_before_entrance"
            )
            failed_required = visible_required
            collision_columns = ()
            return False
        formal_class = full_witness_class_id(state.formal_witness)
        formal_output = any(
            full_witness_class_id(row) == formal_class
            for row in cast(Sequence[TermWitness], _field(
                operation, "produced_terms", (),
            ))
        )
        # Once exact inputs have been selected, the proposed output frontier
        # is an attempted cost even if a later semantic gate rejects it.
        if not missing and not formal_output:
            attempted_peak = max(
                attempted_peak,
                len(state.occurrences) - len(visible_required)
                + len(cast(Sequence[TermWitness], _field(
                    operation, "produced_terms", (),
                ))),
            )
        after, raw_failure, _produced, _canceled, _made = _apply_operation(
            state, operation, origin=origin, omit_formal=omit_formal,
            chart_resources=(
                _chart_resources(domain, root.chart_operation_id)
                if chart_step else ()
            ),
            execution_id=trace_id,
        )
        if after is None:
            failure, collision_columns = _parse_failure(raw_failure)
            exact_failure_reason = {
                "source": "source_prerequisite_absent",
                "formal_hole": "formal_hole_binding_or_collision",
                "capacity": "positive_expansion_frontier",
                "collision": "owner_ambiguous_or_column_collision",
                "resource": "chart_resource_mismatch",
            }.get(failure, str(_exact_reason_semantic(raw_failure)))
            failed_required = visible_required
            if failure == "source" and missing:
                future_classes = {
                    full_witness_class_id(row) for row in circular_sources
                }
                if any(full_witness_class_id(row) in future_classes
                       for row in missing):
                    failure = "circular"
                    exact_failure_reason = "circular_downstream_dependency"
            if core_checkpoint:
                continuation_missing = len(missing)
            state = before
            return False
        if service_step:
            if protected is not None and not any(
                row.source_id == original_source_id
                for row in after.occurrences
            ):
                # A quotient service may not capture and recreate the named
                # protected input.  Reject transactionally at its induced
                # stage; the collapsed K4 face itself remains a separate step.
                failure = "source"
                exact_failure_reason = (
                    "protected_source_consumed_before_entrance"
                )
                failed_required = visible_required
                collision_columns = ()
                state = before
                return False
        state = after
        operations.append(
            cast(str, _field(operation, "operation_id"))
            if trace_id is None else trace_id
        )
        return True

    service_stage, factor_failure = _collapsed_service_stage(
        domain, root, seam, service,
    )
    if factor_failure is not None:
        failure = "source"
        exact_failure_reason = factor_failure
        _require(service is not None,
                 "collapsed factorability failed without a service")
        failed_required = service.operation.required_terms
    if failure is None and service is not None \
            and service_stage == "before_k4":
        service_committed = apply(
            service.operation, origin="inherited_service",
            trace_id=service.service_id,
            circular_sources=(
                *collapsed.produced_terms, *chart.produced_terms,
                *domain.handoff.repair_operation.produced_terms,
            ), service_step=True,
        )
    if failure is None:
        if apply(collapsed, origin="collapsed_K4", omit_formal=True):
            core_checkpoint = True
    if failure is None and service is not None \
            and service_stage == "after_k4":
        service_committed = apply(
            service.operation, origin="inherited_service",
            trace_id=service.service_id,
            circular_sources=(
                *chart.produced_terms,
                *domain.handoff.repair_operation.produced_terms,
            ), service_step=True,
        )
    if failure is None:
        apply(chart, origin="X_chart", chart_step=True)
    if failure is None and service is not None \
            and service_stage == "after_chart":
        service_committed = apply(
            service.operation, origin="inherited_service",
            trace_id=service.service_id,
            circular_sources=domain.handoff.repair_operation.produced_terms,
            service_step=True,
        )
    if failure is None:
        if not apply(domain.handoff.repair_operation, origin="fixed_repair"):
            _require(exact_failure_reason is not None,
                     "collapsed repair failed without an exact reason")
            exact_failure_reason = "repair:" + exact_failure_reason
            failure = "repair"

    exact_rows = tuple(
        row for row in state.occurrences
        if row.witness.term_sha256 == PROTECTED_M_WITNESS_ID
    )
    original_id = original_source_id
    source_owners = tuple(domain.protected_source_occurrence.owners)
    untouched = bool(
        len(exact_rows) == 1
        and exact_rows[0].source_id == original_id
        and exact_rows[0].owners == source_owners
        and exact_rows[0].origin == "named_source"
        and exact_rows[0].operation_id is None
        and exact_rows[0].protected_lineage
    )
    resources_valid = not state.remaining_resources
    anchor = _anchor_valid(plain_source, state)
    context = bool(
        state.boundary_entries == plain_source.boundary_entries
        and state.goal_pairs == plain_source.goal_pairs
    )
    if failure is None:
        if not untouched:
            failure = "exact_witness"
            exact_failure_reason = "exact_protected_witness_not_untouched"
        elif not anchor or not context:
            failure = "context"
            exact_failure_reason = (
                "sealed_anchor_changed" if not anchor
                else "boundary_or_goal_changed"
            )
        elif not resources_valid:
            failure = "resource"
            exact_failure_reason = "open_chart_resources"
    coordinate = failure is None
    charge = None if coordinate else _failure_charge(
        cast(str, failure), seam=f"collapsed:{seam}",
        variant_id=atomic_variant_id,
        state=state, required=failed_required,
        collisions=collision_columns, protected_source_id=original_id,
        protected_witness=domain.protected_source_occurrence.witness,
        exact_reason=exact_failure_reason,
    )
    unmatched_required = sum(
        max(0, multiplicity - dict(state.class_counter).get(name, 0))
        for name, multiplicity in _counter(failed_required, classes=True)
    )
    cost = (
        int(service_committed),
        max(0, attempted_peak - source_weight),
        unmatched_required,
        exterior_residual,
        continuation_missing,
        len(state.remaining_resources),
        len(collision_columns),
    )
    expanded_owners = (
        None if expanded_terminal is None
        else _terminal_owner_counter(expanded_terminal)
    )
    collapsed_owners = _terminal_owner_counter(state)
    owner_agreement = (
        None if expanded_owners is None
        or Counter(_witness_key(row.witness)
                   for row in expanded_terminal.occurrences)
        != Counter(_witness_key(row.witness)
                   for row in state.occurrences)
        else expanded_owners == collapsed_owners
    )
    return PairedCollapsedOutcome(
        root.key, service_id, f"collapsed:{seam}",
        "coordinate" if coordinate else "failed",
        _typed_effect(root.key, service), cost, failure, charge,
        effect_compatible, complement, coordinate,
        domain.k4.exact_729_replay, untouched, False,
        "known_k4_collapsed", tuple(operations),
        expanded_owners, collapsed_owners, owner_agreement,
    )


def _event_edges(
    events: Sequence[_ReplayEvent],
) -> tuple[tuple[str, str], ...]:
    edges: set[tuple[str, str]] = set()
    for event in events:
        if not event.applied:
            continue
        if event.causal_occurrence_edges:
            edges.update(event.causal_occurrence_edges)
        else:
            edges.update(
                (left, right)
                for left in event.consumed_occurrence_ids
                for right in event.produced_occurrence_ids
            )
    return tuple(sorted(edges))


def _lineage_reaches(
    source_occurrence_id: str, target_occurrence_id: str,
    events: Sequence[_ReplayEvent],
) -> bool:
    adjacency: dict[str, set[str]] = defaultdict(set)
    for left, right in _event_edges(events):
        adjacency[left].add(right)
    pending = [source_occurrence_id]
    seen: set[str] = set()
    while pending:
        current = pending.pop()
        if current == target_occurrence_id:
            return True
        if current in seen:
            continue
        seen.add(current)
        pending.extend(sorted(adjacency.get(current, ()), reverse=True))
    return False


def _replay_canceled_bindings(
    before: _State, made: Sequence[_Occurrence],
    pairs: Sequence[tuple[str, str]],
) -> tuple[tuple[_Occurrence, _Occurrence], ...]:
    by_id = {row.occurrence_id: row
             for row in (*before.occurrences, *made)}
    _require(all(left in by_id and right in by_id for left, right in pairs),
             "replay lost a canceled occurrence object")
    return tuple((by_id[left], by_id[right]) for left, right in pairs)


def _history_events(
    domain: IndependentDomain, root: IndependentRoot, seam: str,
    target: _State,
) -> tuple[_ReplayEvent, ...]:
    """Independently replay the no-service causal prefix to one seam."""

    resources = tuple(sorted(_chart_resources(
        domain, root.chart_operation_id,
    )))
    current = replace(_source_state(domain), remaining_resources=resources)
    events: list[_ReplayEvent] = []

    def apply_history(
        operation: object, *, origin: str, role: str,
        omit_formal: bool = False, chart: bool = False,
        provenance_source: object | None = None,
        a_plus_witness: TermWitness | None = None,
    ) -> None:
        nonlocal current
        required = list(cast(Sequence[TermWitness], _field(
            operation, "required_terms", (),
        )))
        if omit_formal:
            matches = [index for index, row in enumerate(required)
                       if row == current.formal_witness]
            _require(len(matches) == 1,
                     "causal history lost its formal entrance operand")
            required.pop(matches[0])
        visible = tuple(required)
        selected, missing = _select_occurrences(
            current, tuple(enumerate(visible)),
        )
        _require(not missing, "causal history lost an exact source")
        before = current
        after, reason, _surviving, canceled, made = _apply_operation(
            current, operation, origin=origin, omit_formal=omit_formal,
            chart_resources=(resources if chart else ()),
            force_protected_source=(
                domain.protected_source_occurrence.source_occurrence_id
                if omit_formal else None
            ),
            provenance_source=provenance_source,
            a_plus_witness=a_plus_witness,
            normalize_before_capacity=role in {"R1_consumer", "X_chart"},
        )
        _require(after is not None and reason is None,
                 "causal history crossed a failed transition")
        gauge_used = any(
            selected[index].witness != wanted
            for index, wanted in enumerate(visible)
        )
        events.append(_ReplayEvent(
            cast(str, _field(operation, "operation_id")), role, True,
            tuple(sorted(row.occurrence_id for row in selected.values())),
            tuple(sorted(row.occurrence_id for row in made)), canceled, (), (),
            "applied_with_gauge" if gauge_used else "applied",
            produced_occurrences=made,
            canceled_occurrence_bindings=_replay_canceled_bindings(
                before, made, canceled,
            ),
        ))
        _require(before is not after,
                 "causal history transition did not advance state")
        current = after

    if seam != "before_formal_entrance":
        entrance_id = cast(str, _field(
            domain.exceptional_entrance, "operation_id",
        ))
        apply_history(
            domain.exceptional_entrance, origin="formal_arm",
            role="formal_A_entrance", omit_formal=True,
            provenance_source={
                "provenance_ids": (current.formal_cut, entrance_id),
            },
            a_plus_witness=cast(TermWitness, _field(
                domain.exceptional_entrance, "a_plus_witness",
            )),
        )
    if seam not in {"before_formal_entrance", "before_A_expansion"}:
        apply_history(
            domain.handoff.expansion_operation,
            origin="A_expansion", role="direct_A_expansion",
        )
    if seam in {"between_pair_steps", "before_conditional_repair"}:
        consumer = domain.handoff.consumer_operation_by_id[
            root.consumer_operation_id
        ]
        chart = domain.handoff.chart_operation_by_id[root.chart_operation_id]
        ordered = (
            ((consumer, "R1_consumer", False), (chart, "X_chart", True))
            if root.mode == "R_then_X" else
            ((chart, "X_chart", True), (consumer, "R1_consumer", False))
        )
        count = 1 if seam == "between_pair_steps" else 2
        for operation, role, chart_step in ordered[:count]:
            apply_history(
                operation, origin=role, role=role, chart=chart_step,
            )
    _require(
        _trace_state_semantic(current) == _trace_state_semantic(target),
        "independent causal history does not end at its declared seam",
    )
    return tuple(events)


def _replay_attempt(
    *, domain: IndependentDomain, root: IndependentRoot,
    initial: _State, collapsed_source: _State, seam: str,
    outcome_seam: str | None = None,
    service: IndependentServiceClass | None,
    atomic_variant: object | None,
    effect_flags: tuple[bool, bool, int],
) -> AttemptOutcome:
    """Replay one route with an explicit checkpoint/terminal ledger."""

    state = initial
    reported_seam = seam if outcome_seam is None else outcome_seam
    source = _source_state(domain)
    source_weight = len(source.occurrences)
    original_source_id = cast(
        str, domain.protected_source_occurrence.source_occurrence_id,
    )
    original_owners = tuple(domain.protected_source_occurrence.owners)
    service_id = None if service is None else service.service_id
    effect_compatible, algebraic_complement, exterior_residual = effect_flags
    variant_id = None if atomic_variant is None else cast(
        str, _field(atomic_variant, "variant_id")
    )
    consumer = domain.handoff.consumer_operation_by_id[
        root.consumer_operation_id
    ]
    chart = domain.handoff.chart_operation_by_id[root.chart_operation_id]
    ordered_pair = (
        ((consumer, "R1_consumer", False), (chart, "X_chart", True))
        if root.mode == "R_then_X" else
        ((chart, "X_chart", True), (consumer, "R1_consumer", False))
    )
    pair_start = (
        1 if seam == "between_pair_steps" else
        2 if seam == "before_conditional_repair" else 0
    )
    effective_pair = ordered_pair[pair_start:]
    scheduled_suffix_ids: list[str] = []
    if seam == "before_formal_entrance":
        scheduled_suffix_ids.append(cast(str, _field(
            domain.exceptional_entrance, "operation_id",
        )))
    if seam in {"before_formal_entrance", "before_A_expansion"}:
        scheduled_suffix_ids.append(
            domain.handoff.expansion_operation.operation_id
        )
    if root.mode == "atomic":
        scheduled_suffix_ids.append(variant_id or "")
    else:
        scheduled_suffix_ids.extend(cast(str, _field(operation, "operation_id"))
                                    for operation, _role, _chart in effective_pair)
    operations: list[str] = []
    events: list[_ReplayEvent] = list(_history_events(
        domain, root, seam, initial,
    ))
    service_committed = False
    route_started = service is None
    attempted_peak = state.peak_weight
    restored: _Occurrence | None = None
    checkpoint_state: _State | None = None
    restoration_operation_id: str | None = None
    remaining_suffix_ids: tuple[str, ...] = ()
    shadow_terminal: _State | None = None
    port_open = seam != "before_formal_entrance"
    post_expansion_reached = seam not in {
        "before_formal_entrance", "before_A_expansion",
    }
    failure: str | None = None
    exact_failure_reason: str | None = None
    failed_required: tuple[TermWitness, ...] = ()
    collision_columns: tuple[int, ...] = ()
    continuation_missing = 0
    repair_valid = False
    last_missing: tuple[TermWitness, ...] = ()
    checkpoint_remaining_resources: tuple[str, ...] = ()
    checkpoint_used_resources: tuple[str, ...] = ()

    def checkpoint_active() -> bool:
        return checkpoint_state is not None

    def observe_restoration(operation_id: str) -> None:
        nonlocal restored, checkpoint_state, failure, exact_failure_reason
        nonlocal restoration_operation_id, remaining_suffix_ids
        nonlocal checkpoint_remaining_resources, checkpoint_used_resources
        if not port_open or restored is not None:
            return
        rows = tuple(
            row for row in state.occurrences
            if row.witness.term_sha256 == PROTECTED_M_WITNESS_ID
            and row.source_id != original_source_id
        )
        opposite = any(
            row.witness.column == PROTECTED_M_COLUMN
            and row.witness.entries == _opposite(
                domain.protected_source_occurrence.witness.entries
            )
            for row in state.occurrences
        )
        if len(rows) > 1 or opposite:
            failure = "protected_multiplicity"
            exact_failure_reason = "protected_m_multiplicity"
            return
        if len(rows) == 1:
            restored = rows[0]
            restoration_operation_id = operation_id
            protected_input = next(
                row for row in source.occurrences
                if row.source_id == original_source_id
            )
            if (
                initial.formal_owner not in restored.owners
                or not _lineage_reaches(
                    protected_input.occurrence_id,
                    restored.occurrence_id, events,
                )
            ):
                failure = "lineage"
                exact_failure_reason = "directed_exceptional_lineage_absent"
            else:
                checkpoint_state = state
                remaining_suffix_ids = tuple(scheduled_suffix_ids)
                checkpoint_remaining_resources = tuple(sorted(
                    state.remaining_resources
                ))
                checkpoint_used_resources = tuple(sorted(
                    state.used_resources
                ))

    def apply(
        operation: object, *, origin: str, omit_formal: bool = False,
        chart: bool = False, force_source: bool = False,
        record_trace: bool = True, trace_id: str | None = None,
        service_step: bool = False, protect_existing: bool = False,
        continuation_step: bool = False, observe: bool = True,
        provenance_source: object | None = None,
        role: str | None = None,
        a_plus_witness: TermWitness | None = None,
    ) -> bool:
        """Apply one transaction and retain attempted, not only live, cost."""

        nonlocal state, failure, exact_failure_reason
        nonlocal failed_required, collision_columns
        nonlocal attempted_peak, port_open, continuation_missing, last_missing
        prior_restoration = restored
        before = state
        raw_required = tuple(cast(Sequence[TermWitness], _field(
            operation, "required_terms", (),
        )))
        produced_terms = tuple(cast(Sequence[TermWitness], _field(
            operation, "produced_terms", (),
        )))
        identifier = (
            cast(str, _field(operation, "operation_id"))
            if trace_id is None else trace_id
        )
        event_role = role or origin
        required = list(raw_required)
        if omit_formal:
            matches = [index for index, row in enumerate(required)
                       if row == state.formal_witness]
            _require(len(matches) == 1,
                     "exceptional operation lost its formal operand")
            required.pop(matches[0])
        visible_required = tuple(required)
        formal_class = full_witness_class_id(state.formal_witness)
        if service_step and any(
            full_witness_class_id(row) == formal_class
            or (seam == "before_formal_entrance"
                and row.column == state.formal_witness.column)
            for row in raw_required + produced_terms
        ):
            failure = "formal_hole"
            exact_failure_reason = "formal_hole_binding_or_collision"
            failed_required = raw_required
            collision_columns = (state.formal_witness.column,)
            last_missing = ()
            return False
        selected, missing = _select_occurrences(
            state, tuple(enumerate(visible_required)),
        )
        last_missing = missing
        if missing:
            failure = "source"
            exact_failure_reason = (
                "source_prerequisite_absent" if service_step
                else "required_exact_source_absent"
            )
            failed_required = visible_required
            collision_columns = ()
            if continuation_step and checkpoint_active():
                continuation_missing = len(missing)
            if record_trace and not service_step:
                events.append(_ReplayEvent(
                    identifier, event_role, False, (), (), (), missing, (),
                    "required_exact_source_absent",
                ))
            return False
        if service_step and seam == "before_formal_entrance":
            protected = next((
                row for row in before.occurrences
                if row.source_id == original_source_id
            ), None)
            if protected is not None and id(protected) in {
                id(row) for row in selected.values()
            }:
                failure = "source"
                exact_failure_reason = (
                    "protected_source_consumed_before_entrance"
                )
                failed_required = raw_required
                collision_columns = ()
                return False
        formal_output = any(
            full_witness_class_id(row) == formal_class
            for row in produced_terms
        )
        frontier = len(state.occurrences) - len(visible_required) \
            + len(produced_terms)
        if not formal_output:
            attempted_peak = max(attempted_peak, frontier)
        after, raw_failure, _new_rows, canceled, made = _apply_operation(
            state, operation, origin=origin, omit_formal=omit_formal,
            chart_resources=(
                _chart_resources(domain, root.chart_operation_id)
                if chart else ()
            ),
            force_protected_source=(original_source_id if force_source else None),
            execution_id=trace_id,
            provenance_source=provenance_source,
            a_plus_witness=a_plus_witness,
            normalize_before_capacity=(
                not service_step and origin in {"R1_consumer", "X_chart"}
            ),
        )
        if after is None:
            failure, collision_columns = _parse_failure(raw_failure)
            exact_failure_reason = _operation_exact_reason(
                raw_failure, service_step=service_step,
                prefix_step=origin in {"formal_arm", "A_expansion"},
            )
            failed_required = visible_required
            state = before
            if record_trace and not service_step:
                produced_ids = () if (
                    failure == "formal_hole"
                    or origin in {"formal_arm", "A_expansion"}
                    and failure == "capacity"
                ) else tuple(sorted(row.occurrence_id for row in made))
                events.append(_ReplayEvent(
                    identifier, event_role, False,
                    tuple(sorted(row.occurrence_id
                                 for row in selected.values())),
                    produced_ids, canceled, (), collision_columns,
                    str(raw_failure),
                ))
            return False
        if protect_existing:
            protected_failure = _protected_transition_failure(before, after)
            if protected_failure is not None:
                failure = protected_failure
                exact_failure_reason = cast(str, _protected_transition_failure(
                    before, after, producer_reason=True,
                ))
                failed_required = visible_required
                collision_columns = ()
                state = before
                if checkpoint_active() and protected_failure == "owner":
                    continuation_missing = 1
                if record_trace and not service_step:
                    events.append(_ReplayEvent(
                        identifier, event_role, False,
                        tuple(sorted(row.occurrence_id
                                     for row in selected.values())),
                        tuple(sorted(row.occurrence_id for row in made)),
                        canceled, (), (), cast(str, exact_failure_reason),
                    ))
                return False
        if service_step:
            protected_failure = _service_protected_failure(
                before, after,
                before_entrance=seam == "before_formal_entrance",
            )
            if protected_failure is not None:
                failure = protected_failure
                exact_failure_reason = "protected_context_changed"
                failed_required = raw_required
                collision_columns = ()
                state = before
                return False
            if seam == "before_formal_entrance" and not any(
                row.source_id == original_source_id
                for row in after.occurrences
            ):
                failure = "source"
                exact_failure_reason = (
                    "protected_source_consumed_before_entrance"
                )
                failed_required = raw_required
                collision_columns = ()
                state = before
                return False
        state = after
        attempted_peak = max(attempted_peak, state.peak_weight)
        if record_trace:
            operations.append(
                identifier
            )
            selected_by_index = cast(dict[int, _Occurrence], selected)
            gauge_used = any(
                selected_by_index[index].witness != wanted
                for index, wanted in enumerate(visible_required)
            )
            events.append(_ReplayEvent(
                identifier, event_role, True,
                tuple(sorted(row.occurrence_id
                             for row in selected.values())),
                tuple(sorted(row.occurrence_id for row in made)),
                canceled, (), (),
                "applied_with_gauge" if gauge_used else "applied",
                produced_occurrences=made,
                canceled_occurrence_bindings=_replay_canceled_bindings(
                    before, made, canceled,
                ),
            ))
        if continuation_step and scheduled_suffix_ids:
            _require(
                scheduled_suffix_ids[0] == identifier,
                "independent tail schedule lost its next operation",
            )
            scheduled_suffix_ids.pop(0)
        if omit_formal:
            port_open = True
        if observe:
            observe_restoration(identifier)
        if prior_restoration is not None and not any(
            row.occurrence_id == prior_restoration.occurrence_id
            and row.witness == prior_restoration.witness
            and row.owners == prior_restoration.owners
            for row in state.occurrences
        ):
            failure = "suffix"
            exact_failure_reason = (
                "restored_protected_occurrence_changed_in_continuation"
            )
            continuation_missing = 1
        return True

    def repair_tail(*, atomic_charge_required: tuple[TermWitness, ...] | None = None) -> None:
        """Replay repair or its labelled owner-only algebraic shadow."""

        nonlocal state, failure, exact_failure_reason
        nonlocal failed_required, collision_columns
        nonlocal continuation_missing, attempted_peak, repair_valid
        nonlocal shadow_terminal
        repair = domain.handoff.repair_operation
        required = tuple(repair.required_terms)
        produced = tuple(repair.produced_terms)
        selected, missing = _select_occurrences(
            state, tuple(enumerate(required)),
        )
        charge_required = required if atomic_charge_required is None \
            else atomic_charge_required
        if missing:
            failure = "repair"
            exact_failure_reason = "repair_required_exact_source_absent"
            failed_required = charge_required
            collision_columns = ()
            if checkpoint_active():
                continuation_missing = len(missing)
            return

        formal_class = full_witness_class_id(state.formal_witness)
        formal_output = any(full_witness_class_id(row) == formal_class
                            for row in produced)
        frontier = len(state.occurrences) - len(required) + len(produced)
        if not formal_output:
            attempted_peak = max(attempted_peak, frontier)

        exact_source = next(
            row for row in source.occurrences
            if row.witness.column == PROTECTED_M_COLUMN
        )
        current_by_column = {
            row.witness.column: row for row in state.occurrences
        }
        current_m = current_by_column.get(PROTECTED_M_COLUMN)
        formal_visible = any(state.formal_owner in row.owners
                             for row in state.occurrences)
        owner_mismatch = current_m is None or (
            current_m.witness, current_m.owners
        ) != (exact_source.witness, exact_source.owners)
        context_failure: str | None = None
        context_collisions: tuple[int, ...] = ()
        exact_context_failure: str | None = None
        if state.boundary_entries != source.boundary_entries:
            context_failure = "context"
            exact_context_failure = "open_boundary_changed"
        elif state.goal_pairs != source.goal_pairs:
            context_failure = "context"
            exact_context_failure = "goal_partition_changed"
        elif not formal_visible:
            context_failure = "context"
            exact_context_failure = "formal_owner_not_visible"
        elif owner_mismatch:
            context_failure = "owner"
            exact_context_failure = "protected_m_owner_changed"
        elif not _anchor_valid(source, state):
            context_failure = "context"
            exact_context_failure = "sealed_anchor_changed"
        elif any(row.witness.column == REPAIR_COLLISION_COLUMN
                 for row in state.occurrences):
            context_failure = "repair"
            exact_context_failure = "repair_collision_column_live"
            context_collisions = (REPAIR_COLLISION_COLUMN,)
        elif state.remaining_resources:
            context_failure = "resource"
            exact_context_failure = "open_chart_resources"

        if context_failure == "owner":
            # The algebraic shadow ignores only owner equality.  It retains a
            # separate post-repair terminal for paired endpoint comparison;
            # the authoritative expanded state and failure charge stay here.
            exact_rows = tuple(
                row for row in state.occurrences
                if row.witness == exact_source.witness
            )
            protected = exact_rows[0] if len(exact_rows) == 1 else None
            shadow_failure: str | None = None
            exact_shadow_failure: str | None = None
            shadow_collisions: tuple[int, ...] = ()
            if protected is None:
                shadow_failure = "protected_multiplicity"
                exact_shadow_failure = (
                    "exact_protected_witness_not_restored"
                    if not exact_rows else "protected_m_multiplicity"
                )
            elif not formal_visible:
                shadow_failure = "context"
                exact_shadow_failure = "formal_owner_not_visible"
            elif not _anchor_valid(source, state):
                shadow_failure = "context"
                exact_shadow_failure = "sealed_anchor_changed"
            elif any(row.witness.column == REPAIR_COLLISION_COLUMN
                     for row in state.occurrences):
                shadow_failure = "repair"
                exact_shadow_failure = "repair_collision_column_live"
                shadow_collisions = (REPAIR_COLLISION_COLUMN,)
            elif state.remaining_resources:
                shadow_failure = "resource"
                exact_shadow_failure = "open_chart_resources"
            elif id(protected) in {id(row) for row in selected.values()}:
                shadow_failure = "repair"
                exact_shadow_failure = (
                    "restored_protected_occurrence_consumed_by_repair"
                )
            if shadow_failure is None:
                after, raw_failure, _new, _canceled, _made = _apply_operation(
                    state, repair, origin="fixed_repair",
                )
                if after is None:
                    shadow_failure, shadow_collisions = _parse_failure(raw_failure)
                    raw_marker = _operation_exact_reason(raw_failure)
                    exact_shadow_failure = (
                        "repair_collision" if shadow_failure == "collision"
                        else raw_marker
                    )
                elif _protected_transition_failure(state, after) is not None:
                    shadow_failure = "owner"
                    exact_shadow_failure = (
                        "restored_protected_occurrence_changed"
                    )
                elif sum(id(row) == id(protected)
                         for row in after.occurrences) != 1:
                    shadow_failure = "suffix"
                    exact_shadow_failure = (
                        "restored_protected_occurrence_changed"
                    )
                elif not any(after.formal_owner in row.owners
                             for row in after.occurrences):
                    shadow_failure = "context"
                    exact_shadow_failure = "formal_owner_not_visible"
                elif not _anchor_valid(source, after):
                    shadow_failure = "context"
                    exact_shadow_failure = "sealed_anchor_changed"
                elif term_sum(tuple(row.witness for row in after.occurrences)) \
                        != term_sum(tuple(row.witness for row in state.occurrences)):
                    shadow_failure = "context"
                    exact_shadow_failure = "repair_shadow_changed_tensor"
                else:
                    shadow_terminal = after
            if shadow_failure is None:
                repair_valid = True
                failure = "owner"
                exact_failure_reason = "inherited_owner_tuple_mismatch"
                failed_required = ()
                collision_columns = ()
            else:
                failure = shadow_failure
                _require(exact_shadow_failure is not None,
                         "repair shadow failure lost its exact predicate")
                exact_failure_reason = exact_shadow_failure
                failed_required = charge_required
                collision_columns = shadow_collisions
            return

        if context_failure is not None:
            failure = context_failure
            _require(exact_context_failure is not None,
                     "repair context failure lost its exact predicate")
            exact_failure_reason = exact_context_failure
            failed_required = charge_required
            collision_columns = context_collisions
            return

        before = state
        after, raw_failure, _new, _canceled, _made = _apply_operation(
            state, repair, origin="fixed_repair",
        )
        if after is None:
            failure, collision_columns = _parse_failure(raw_failure)
            exact_failure_reason = _operation_exact_reason(raw_failure)
            failed_required = charge_required
            state = before
            return
        protected_failure = _protected_transition_failure(before, after)
        if protected_failure is not None:
            failure = protected_failure
            exact_failure_reason = cast(str, _protected_transition_failure(
                before, after, producer_reason=True,
            ))
            failed_required = charge_required
            collision_columns = ()
            state = before
            return
        if not any(after.formal_owner in row.owners
                   for row in after.occurrences):
            failure = "context"
            exact_failure_reason = "formal_owner_not_visible"
            failed_required = charge_required
            collision_columns = ()
            state = before
            return
        if term_sum(tuple(row.witness for row in after.occurrences)) \
                != term_sum(tuple(row.witness for row in before.occurrences)):
            failure = "context"
            exact_failure_reason = "repair_symbolic_replay_changed_tensor"
            failed_required = charge_required
            collision_columns = ()
            state = before
            return
        state = after
        attempted_peak = max(attempted_peak, state.peak_weight)
        repair_valid = True

    if service is not None:
        service_committed = apply(
            service.operation, origin="inherited_service",
            trace_id=service.service_id, service_step=True,
            provenance_source=service, role="inherited_service",
        )
        route_started = service_committed

    if failure is None and seam == "before_formal_entrance":
        apply(
            domain.exceptional_entrance, origin="formal_arm",
            omit_formal=True, force_source=True, continuation_step=True,
            role="formal_A_entrance",
            provenance_source={
                "provenance_ids": (
                    initial.formal_cut,
                    cast(str, _field(
                        domain.exceptional_entrance, "operation_id",
                    )),
                ),
            },
            a_plus_witness=cast(TermWitness, _field(
                domain.exceptional_entrance, "a_plus_witness",
            )),
        )
    if failure is None and seam in {
        "before_formal_entrance", "before_A_expansion", "identity",
    }:
        if apply(
            domain.handoff.expansion_operation, origin="A_expansion",
            continuation_step=True, role="direct_A_expansion",
        ):
            post_expansion_reached = True

    if root.mode == "atomic":
        if failure is None and seam != "before_conditional_repair":
            _require(atomic_variant is not None,
                     "atomic attempt has no inherited variant")
            before = state
            atomic_required = tuple(cast(Sequence[TermWitness], _field(
                atomic_variant, "external_required_terms", (),
            )))
            atomic_produced = tuple(cast(Sequence[TermWitness], _field(
                atomic_variant, "external_produced_terms", (),
            )))
            _selected, atomic_missing = _select_occurrences(
                state, tuple(enumerate(atomic_required)),
            )
            formal_output = any(
                full_witness_class_id(row)
                == full_witness_class_id(state.formal_witness)
                for row in atomic_produced
            )
            if _field(atomic_variant, "status") == "obstructed":
                attempted_peak = max(attempted_peak, cast(int, _field(
                    atomic_variant, "pre_normalization_frontier",
                    state.peak_weight,
                )))
            elif not atomic_missing and not formal_output:
                attempted_peak = max(
                    attempted_peak,
                    len(state.occurrences) - len(atomic_required)
                    + len(atomic_produced),
                )
            (
                after, raw_failure, _new, _canceled, _made,
                atomic_component_edges,
            ) = _apply_atomic_variant(state, atomic_variant)
            atomic_consumed = () if (
                atomic_missing
                or _field(atomic_variant, "status") == "obstructed"
                or after is None and not _made
            ) else tuple(sorted(
                row.occurrence_id for row in _selected.values()
            ))
            if after is None:
                failure, atomic_collision_columns = _parse_failure(raw_failure)
                exact_failure_reason = _operation_exact_reason(raw_failure)
                collision_columns = atomic_collision_columns
                failed_required = atomic_required
                if atomic_missing and checkpoint_active():
                    continuation_missing = len(atomic_missing)
                state = before
                atomic_reason = str(raw_failure)
                atomic_event_missing = atomic_missing
            else:
                state = after
                attempted_peak = max(attempted_peak, state.peak_weight)
                operations.append(variant_id or "atomic")
                if scheduled_suffix_ids:
                    _require(
                        scheduled_suffix_ids[0] == (variant_id or "atomic"),
                        "independent atomic schedule lost its selected variant",
                    )
                    scheduled_suffix_ids.pop(0)
                atomic_reason, atomic_event_missing = \
                    _atomic_suffix_event_reason(domain, root, state)
                atomic_collision_columns = ()

            # The atomic edge must exist before checkpoint observation: an
            # atomic output can itself be the first restored protected M.
            events.append(_ReplayEvent(
                variant_id or "atomic", "atomic_R1_X", after is not None,
                atomic_consumed,
                tuple(sorted(row.occurrence_id for row in _made)),
                _canceled, atomic_event_missing, atomic_collision_columns,
                atomic_reason,
                causal_occurrence_edges=(
                    atomic_component_edges if after is not None else ()
                ),
                produced_occurrences=(
                    _made if after is not None else ()
                ),
                canceled_occurrence_bindings=(
                    _replay_canceled_bindings(before, _made, _canceled)
                    if after is not None else ()
                ),
            ))
            if after is not None:
                observe_restoration(variant_id or "atomic")
                forbidden = {
                    domain.handoff.r1_minus_class_id,
                    full_witness_class_id(chart.required_terms[0]),
                }
                if failure is not None:
                    pass
                elif restored is None:
                    failure = "exact_witness"
                    exact_failure_reason = (
                        "exact_protected_witness_not_restored"
                    )
                    failed_required = ()
                    collision_columns = ()
                elif any(full_witness_class_id(row.witness) in forbidden
                         for row in state.occurrences):
                    failure = "context"
                    exact_failure_reason = "unconsumed_pair_prerequisite"
                    failed_required = atomic_required
                    collision_columns = ()
                else:
                    repair_tail(atomic_charge_required=atomic_required)
    else:
        effective_sequence = effective_pair
        for sequence_index, (operation, origin, is_chart) in enumerate(
            effective_sequence
        ):
            if failure is not None:
                break
            before_restoration = restored
            apply(
                operation, origin=origin, chart=is_chart,
                protect_existing=True, continuation_step=True, role=origin,
            )
        if failure is None:
            if restored is None:
                failure = "exact_witness"
                exact_failure_reason = "exact_protected_witness_not_restored"
                failed_required = ()
                collision_columns = ()
            else:
                repair_tail()

    terminal_state = state if route_started and post_expansion_reached else None
    if restored is not None and terminal_state is not None and failure is None:
        if sum(id(row) == id(restored)
               for row in terminal_state.occurrences) != 1:
            failure = "suffix"
            exact_failure_reason = (
                "restored_protected_occurrence_changed_in_continuation"
            )
            continuation_missing = max(continuation_missing, 1)

    exact_restored = restored is not None
    protected_input = next(
        row for row in source.occurrences
        if row.source_id == original_source_id
    )
    lineage = bool(
        restored is not None
        and initial.formal_owner in restored.owners
        and _lineage_reaches(
            protected_input.occurrence_id, restored.occurrence_id, events,
        )
    )
    owner_equal = bool(restored is not None
                       and restored.owners == original_owners)
    if failure is None:
        if not exact_restored:
            failure = "exact_witness"
            exact_failure_reason = "exact_protected_witness_not_restored"
        elif not lineage:
            failure = "lineage"
            exact_failure_reason = "directed_exceptional_lineage_absent"
        elif not owner_equal:
            failure = "owner"
            exact_failure_reason = "inherited_owner_tuple_mismatch"
    nonowner = repair_valid
    # ``identity`` is a display coordinate; charges retain the causal seam.
    if failure is not None:
        _require(
            exact_failure_reason is not None,
            f"{failure} failure lost its exact first predicate",
        )
    charge = None if failure is None else _failure_charge(
        failure, seam=seam, variant_id=variant_id, state=state,
        required=failed_required, collisions=collision_columns,
        protected_source_id=original_source_id,
        protected_witness=domain.protected_source_occurrence.witness,
        exact_reason=exact_failure_reason,
    )
    unmatched_required = sum(
        max(0, multiplicity - dict(state.class_counter).get(name, 0))
        for name, multiplicity in _counter(failed_required, classes=True)
    )
    cost = (
        int(service_committed),
        max(0, attempted_peak - source_weight),
        unmatched_required,
        exterior_residual,
        continuation_missing,
        1 if terminal_state is None else len(terminal_state.remaining_resources),
        len(set(collision_columns)),
    )
    restored_owners = () if restored is None else restored.owners
    excess = () if restored is None else tuple(sorted(
        set(restored_owners) - set(original_owners)
    ))
    trace: _ReplayTrace | None = None
    if restored is not None:
        causal_edges = _event_edges(events)
        trace = _ReplayTrace(
            protected_input.occurrence_id, tuple(events), causal_edges,
            restoration_operation_id, restored.occurrence_id,
            checkpoint_state is not None, remaining_suffix_ids,
            checkpoint_remaining_resources, checkpoint_used_resources,
        )
    outcome = AttemptOutcome(
        root.key, service_id, reported_seam, variant_id,
        "coordinate" if failure is None else
        "shadow" if failure == "owner" and nonowner else "failed",
        _typed_effect(root.key, service), cost, failure, charge,
        effect_compatible=effect_compatible,
        algebraic_complement=algebraic_complement,
        exact_witness_restored=exact_restored,
        directed_lineage_valid=lineage,
        nonowner_context_tail_repair_valid=nonowner,
        inherited_owner_tuple_equal=owner_equal,
        excess_owners=excess,
        presentation_kind=("native_k4" if root.native else "nonnative"),
        alias_class=("known_k4_whiskering" if root.native
                     else "not_compared"),
        trace=trace, checkpoint_state=checkpoint_state,
        terminal_state=terminal_state,
        shadow_terminal_state=shadow_terminal,
    )
    if root.native:
        # A validated algebraic shadow is not a coordinate terminal, but it is
        # the correct endpoint for the paired owner-colour comparison.
        comparison_terminal = shadow_terminal or terminal_state
        outcome = replace(outcome, paired_collapsed=_replay_collapsed(
            domain=domain, root=root, source=collapsed_source,
            seam=reported_seam, service=service,
            atomic_variant_id=variant_id,
            effect_flags=effect_flags,
            expanded_terminal=comparison_terminal,
        ))
    return outcome


def reconstruct_attempt_outcomes(
    domain: IndependentDomain, seams: CheckedSeamAtlas,
) -> dict[AttemptKey, AttemptOutcome]:
    """Independently enumerate every ready grammar member and replay it."""

    roots = {row.key: row for row in domain.roots}
    seam_by_key = {row.key: row for row in seams.seams}
    variants = {root: {cast(str, _field(row, "variant_id")): row
                       for row in values}
                for root, values in seams.atomic_variants}
    services = {row.service_id: row for row in domain.services.services}
    result: dict[AttemptKey, AttemptOutcome] = {}
    root_effects = {
        root_key: _root_signed_effect(domain, root)
        for root_key, root in roots.items()
    }
    effect_cache: dict[
        tuple[RootKey, str | None], tuple[bool, bool, int]
    ] = {}

    def flags_for(
        root: IndependentRoot, service: IndependentServiceClass | None,
    ) -> tuple[bool, bool, int]:
        cache_key = (
            root.key, None if service is None else service.service_id,
        )
        if cache_key not in effect_cache:
            effect_cache[cache_key] = _effect_flags(
                domain, root, service, root_effect=root_effects[root.key],
            )
        return effect_cache[cache_key]

    source_by_root = {
        root_key: next(
            seam.state for seam in seams.seams
            if seam.key.root == root_key
            and seam.key.seam == "before_formal_entrance"
        )
        for root_key in roots
    }

    for root_key, root in roots.items():
        variant_rows: tuple[object | None, ...] = (
            tuple(variants[root_key].values())
            if root.mode == "atomic" else (None,)
        )
        for variant in variant_rows:
            variant_id = None if variant is None else cast(
                str, _field(variant, "variant_id")
            )
            key = AttemptKey(root_key, None, "identity", variant_id, 0)
            # Identity always starts at the canonical source state for this
            # root, whose resource interface is chart-specific.
            result[key] = _replay_attempt(
                domain=domain, root=root,
                initial=source_by_root[root_key],
                collapsed_source=source_by_root[root_key],
                seam="before_formal_entrance", outcome_seam="identity",
                service=None,
                atomic_variant=variant,
                effect_flags=flags_for(root, None),
            )

    for partition in seams.partitions:
        root = roots[partition.root]
        for service_id, seam_keys in partition.ready_seams_by_service:
            service = services[service_id]
            for seam_key in seam_keys:
                variant_rows = (
                    tuple(variants[root.key].values())
                    if root.mode == "atomic" else (None,)
                )
                for variant in variant_rows:
                    variant_id = None if variant is None else cast(
                        str, _field(variant, "variant_id")
                    )
                    key = AttemptKey(
                        root.key, service_id, seam_key.seam, variant_id, 0,
                    )
                    _require(key not in result,
                             "attempt grammar generated a duplicate key")
                    result[key] = _replay_attempt(
                        domain=domain, root=root,
                        initial=seam_by_key[seam_key].state,
                        collapsed_source=source_by_root[root.key],
                        seam=seam_key.seam, service=service,
                        atomic_variant=variant,
                        effect_flags=flags_for(root, service),
                    )
    return result


def _outcome_field(row: object, name: str, default: object = None) -> object:
    return _field(row, name, default)


def _type_key(row: object) -> tuple[object, ...] | None:
    effect = _outcome_field(row, "typed_effect", _outcome_field(
        row, "typed_effect_id"
    ))
    cost = _outcome_field(row, "cost7", _outcome_field(row, "cost_vector"))
    failure = _outcome_field(row, "failure_class")
    charge = _outcome_field(row, "failure_charge")
    if (effect is None or not isinstance(cost, (tuple, list))
            or len(cost) != 7
            or not all(type(value) is int and value >= 0 for value in cost)
            or failure is not None and charge is None):
        return None
    return (
        _outcome_field(row, "root"), effect, failure, charge,
        _outcome_field(row, "effect_compatible", False),
        _outcome_field(row, "algebraic_complement", False),
        _outcome_field(row, "exact_witness_restored", False),
        _outcome_field(row, "directed_lineage_valid", False),
        _outcome_field(row, "nonowner_context_tail_repair_valid", False),
        _outcome_field(row, "inherited_owner_tuple_equal", False),
        tuple(cast(Sequence[str], _outcome_field(row, "excess_owners", ()))),
        _outcome_field(row, "presentation_kind", "nonnative"),
        _outcome_field(row, "alias_class", "not_compared"),
        _freeze_semantic(_outcome_field(
            row, "expanded_terminal_owner_counter",
        )),
        _freeze_semantic(_outcome_field(
            row, "collapsed_terminal_owner_counter",
        )),
        _outcome_field(row, "inherited_owner_agreement"),
    )


def typed_frontier(rows: Sequence[object]) -> tuple[object, ...]:
    """Return all exact-type cost-7 minima in original input order.

    Type and cost extraction is done once.  Rows are then partitioned by
    exact type and only distinct costs within a partition are compared.  This
    preserves duplicate nondominated presentations while avoiding the old
    all-pairs recomputation of large effect and charge objects.  Incomplete
    type data remains incomparable and is therefore retained.
    """

    values = tuple(rows)
    retained = [True] * len(values)
    groups: dict[tuple[object, ...], list[tuple[int, tuple[int, ...]]]] = {}
    # The campaign's records are frozen and hashable.  Keep a small equality
    # fallback so a synthetic mapping/object cannot turn the frontier helper
    # into a serialization contract.
    unhashable: list[
        tuple[tuple[object, ...], list[tuple[int, tuple[int, ...]]]]
    ] = []
    for index, row in enumerate(values):
        key = _type_key(row)
        if key is None:
            continue
        cost = tuple(cast(Sequence[int], _outcome_field(
            row, "cost7", _outcome_field(row, "cost_vector", ())
        )))
        try:
            groups.setdefault(key, []).append((index, cost))
        except TypeError:
            bucket = next((bucket for candidate, bucket in unhashable
                           if candidate == key), None)
            if bucket is None:
                bucket = []
                unhashable.append((key, bucket))
            bucket.append((index, cost))

    def mark_partition(entries: Sequence[tuple[int, tuple[int, ...]]]) -> None:
        distinct = tuple(dict.fromkeys(cost for _index, cost in entries))
        minimal: list[tuple[int, ...]] = []
        for cost in distinct:
            if any(
                all(left <= right for left, right in zip(other, cost))
                and any(left < right for left, right in zip(other, cost))
                for other in minimal
            ):
                continue
            minimal = [
                other for other in minimal
                if not (
                    all(left <= right
                        for left, right in zip(cost, other))
                    and any(left < right
                            for left, right in zip(cost, other))
                )
            ]
            minimal.append(cost)
        minimal_set = set(minimal)
        for index, cost in entries:
            retained[index] = cost in minimal_set

    for entries in groups.values():
        mark_partition(entries)
    for _key, entries in unhashable:
        mark_partition(entries)
    return tuple(row for index, row in enumerate(values) if retained[index])


def _paired(row: object, name: str, default: object = None) -> object:
    pair = _paired_object(row)
    return default if pair is None else _field(pair, name, default)


def _paired_object(row: object) -> object | None:
    return cast(object | None, _outcome_field(
        row, "paired_collapsed", _outcome_field(
        row, "paired_k4", _outcome_field(row, "paired_collapsed_k4")
    )))


def _scientific_rows(rows: Sequence[object]) -> tuple[object, ...]:
    """Flatten paired comparisons for science, never for grammar coverage."""

    expanded = tuple(rows)
    nested = tuple(
        pair for row in expanded if (pair := _paired_object(row)) is not None
        and not any(pair is existing for existing in expanded)
    )
    return (*expanded, *nested)


def select_plan26_decision(
    *, complete: bool | None = None,
    coverage: Mapping[str, object] | None = None,
    outcomes: Sequence[object] | None = None,
    transactions: Sequence[object] | None = None,
    effect_compatible_failure_count: int = 0,
) -> str:
    """Select the first P--F branch from the exact typed frontier."""

    del effect_compatible_failure_count  # display counts never steer.
    if complete is None:
        complete = bool(coverage and coverage.get("complete"))
    if not complete:
        return "P"
    rows = tuple(outcomes if outcomes is not None else transactions or ())
    # A paired collapsed replay is a nested comparison for transport, but a
    # first-class route for frontier selection.  Disposing the expanded alias
    # must never erase the collapsed route's independent charge.
    rows = _scientific_rows(rows)

    coordinate = typed_frontier(tuple(row for row in rows if (
        _outcome_field(row, "exact_witness_restored", False)
        and _outcome_field(row, "directed_lineage_valid", False)
        and _outcome_field(row, "nonowner_context_tail_repair_valid", False)
        and _outcome_field(row, "inherited_owner_tuple_equal", False)
        or _outcome_field(row, "coordinate_success", False)
        or _paired(row, "coordinate_success",
                   _paired(row, "collapsed_coordinate_success", False))
    )))
    if coordinate:
        return "A"

    known_aliases = {
        "known_relation", "signed_inverse", "known_k4_whiskering",
        "known_k4_expanded", "absorbed_known_alias",
    }
    new_pair_classes = {
        "same_tensor_new_typed_presentation",
        "new_external_normal_form_candidate",
    }
    owner = typed_frontier(tuple(row for row in rows if (
        _outcome_field(row, "exact_witness_restored", False)
        and _outcome_field(row, "directed_lineage_valid", False)
        and _outcome_field(row, "nonowner_context_tail_repair_valid", False)
        and not _outcome_field(row, "inherited_owner_tuple_equal", False)
        and (_outcome_field(row, "alias_class") not in known_aliases
             or _paired(row, "classification") in new_pair_classes)
    )))
    if owner:
        return "B"

    unresolved = tuple(row for row in rows if not (
        _outcome_field(row, "exact_witness_restored", False)
        and _outcome_field(row, "directed_lineage_valid", False)
        and _outcome_field(row, "nonowner_context_tail_repair_valid", False)
        and not _outcome_field(row, "inherited_owner_tuple_equal", False)
        and _outcome_field(row, "alias_class") in known_aliases
        and _outcome_field(row, "paired_collapsed") is not None
    ))
    frontier = typed_frontier(unresolved)
    failure_classes = tuple(cast(str, _failure_semantic(_outcome_field(
        row, "failure_class", "",
    ))) for row in frontier)
    continuation = {"suffix", "repair", "continuation"}
    if (frontier and any(
        _outcome_field(row, "exact_witness_restored", False)
        and _outcome_field(row, "directed_lineage_valid", False)
        for row in frontier
    ) and all(row in continuation for row in failure_classes)):
        return "C"
    noncausal = {
        "exact_witness", "protected_multiplicity",
        "earliest_restoration", "lineage",
    }
    if (frontier and all(_outcome_field(row, "algebraic_complement", False)
                         for row in frontier)
            and all(row in noncausal for row in failure_classes)):
        return "D"
    bounded = {"source", "context", "collision", "resource", "capacity"}
    if (frontier and all(_outcome_field(row, "effect_compatible", False)
                         for row in frontier)
            and all(row in bounded for row in failure_classes)):
        charges = {(failure, _outcome_field(row, "failure_charge"))
                   for row, failure in zip(frontier, failure_classes)}
        if len(charges) == 1 and next(iter(charges))[1] is not None:
            return "E"
    return "F"


@dataclass(frozen=True, slots=True)
class CheckedAttemptAtlas:
    complete: bool
    attempt_count: int
    frontier: tuple[object, ...]
    decision: str


def _normalize_attempt_key(value: object) -> AttemptKey:
    if isinstance(value, AttemptKey):
        return value
    if isinstance(value, tuple) and len(value) == 5:
        root, service_id, seam, variant_id, ordinal = value
        return AttemptKey(
            _producer_root_key(root), cast(str | None, service_id),
            cast(str, seam), cast(str | None, variant_id), cast(int, ordinal),
        )
    root = _producer_root_key(_field(value, "root"))
    return AttemptKey(
        root,
        cast(str | None, _field(value, "service_id")),
        cast(str, _field(value, "seam")),
        cast(str | None, _field(value, "atomic_variant_id")),
        cast(int, _field(value, "realization_ordinal", 0)),
    )


def _freeze_semantic(value: object) -> object:
    if isinstance(value, RootKey):
        return value
    if (hasattr(value, "consumer_operation_id")
            and hasattr(value, "chart_operation_id")
            and hasattr(value, "mode")):
        return _producer_root_key(value)
    if isinstance(value, Mapping):
        return tuple(sorted((str(key), _freeze_semantic(item))
                            for key, item in value.items()))
    if isinstance(value, (tuple, list, set, frozenset)):
        return tuple(_freeze_semantic(row) for row in value)
    return value


_FAILURE_ALIASES = {
    "required_exact_source_absent": "source",
    "source_prerequisite_absent": "source",
    "protected_source_consumed_before_entrance": "source",
    "collapsed_internal_A_source_not_factorable": "source",
    "collapsed_internal_R1_source_not_factorable": "source",
    "circular_downstream_dependency": "circular",
    "positive_expansion_frontier": "capacity",
    "formal_obligation_contamination": "formal_hole",
    "formal_hole_binding_or_collision": "formal_hole",
    "owner_ambiguous_or_column_collision": "collision",
    "column_collision": "collision",
    "exact_protected_witness_not_restored": "exact_witness",
    "directed_exceptional_lineage_absent": "lineage",
    "inherited_owner_tuple_mismatch": "owner",
    "protected_context_changed": "context",
    "restored_protected_occurrence_changed_in_continuation": "suffix",
}

_FAILURE_CLASSES = frozenset({
    "capacity", "circular", "collision", "context", "continuation",
    "earliest_restoration", "exact_witness", "formal_hole", "lineage",
    "owner", "protected_multiplicity", "repair", "resource", "source",
    "suffix",
})


def _failure_semantic(value: object | None) -> object | None:
    if value is None:
        return None
    text = str(value)
    if text in _FAILURE_CLASSES:
        return text
    if text.startswith("collision:"):
        return "collision"
    if text.startswith("capacity:"):
        return "capacity"
    if text.startswith("formal_hole:"):
        return "formal_hole"
    alias = _FAILURE_ALIASES.get(text)
    if alias is not None:
        return alias

    # Rebuild the producer's frozen scientific failure vocabulary from the
    # literal reason.  Attempt events retain exact diagnostics, whereas the
    # outcome and comparison contracts intentionally compare their semantic
    # class.  Keeping this classifier here avoids trusting either a producer
    # label or the checker's shorter internal spelling.
    lowered = text.lower()
    if "paired_collapsed" in lowered:
        return "continuation"
    if "circular" in lowered:
        return "circular"
    if "formal_hole" in lowered or "formal_obligation" in lowered:
        return "formal_hole"
    if "earliest" in lowered:
        return "earliest_restoration"
    if "lineage" in lowered:
        return "lineage"
    if "exact_protected" in lowered or "witness_not_restored" in lowered:
        return "exact_witness"
    if any(marker in lowered for marker in (
        "duplicate", "multiplicity", "opposite",
    )):
        return "protected_multiplicity"
    if "repair" in lowered or "protected_m_source_absent" in lowered:
        return "repair"
    if "resource" in lowered:
        return "resource"
    if any(marker in lowered for marker in (
        "collision", "repeated_support", "ambiguous", "canceled",
    )):
        return "collision"
    if "owner" in lowered:
        return "owner"
    if any(marker in lowered for marker in (
        "frontier", "capacity", "peak",
    )):
        return "capacity"
    if any(marker in lowered for marker in (
        "source_prerequisite", "required_exact_source_absent",
        "protected_source_consumed", "internal_r1_source_not_factorable",
    )):
        return "source"
    if any(marker in lowered for marker in (
        "suffix", "atomic_variant_contract", "pair_interface",
    )):
        return "suffix"
    return "context"


_EXACT_REASON_ALIASES: dict[str, str] = {}


def _exact_reason_semantic(value: object | None) -> object | None:
    """Normalize spelling only; never collapse two first-failure reasons."""

    if value is None:
        return None
    text = str(value)
    if text.startswith("repair:"):
        return "repair:" + str(_exact_reason_semantic(text.partition(":")[2]))
    prefix, separator, _columns = text.partition(":")
    if separator and prefix in {
        "formal_hole", "formal_obligation_contamination",
        "capacity", "positive_expansion_frontier", "collision",
        "ambiguous_owner_cancellation", "repeated_support_column",
        "owner_ambiguous_or_column_collision", "column_collision",
    }:
        text = prefix
    return _EXACT_REASON_ALIASES.get(text, text)


def _typed_effect_semantic(value: object) -> object:
    required = _field(value, "required_terms")
    produced = _field(value, "produced_terms")
    if required is not None and produced is not None:
        return (
            tuple(_witness_key(row) for row in cast(
                Sequence[TermWitness], required,
            )),
            tuple(_witness_key(row) for row in cast(
                Sequence[TermWitness], produced,
            )),
        )
    sides = _field(value, "full_witness_sides")
    if sides is not None:
        return _freeze_semantic(sides)
    return _freeze_semantic(value)


def _status_semantic(value: object) -> str:
    if _field(value, "coordinate_success") is not None:
        return "coordinate" if bool(_field(
            value, "coordinate_success",
        )) else "failed"
    exact = bool(_field(value, "exact_witness_restored", False))
    lineage = bool(_field(value, "directed_lineage_valid", False))
    context = bool(_field(
        value, "nonowner_context_tail_repair_valid", False,
    ))
    owner = bool(_field(value, "inherited_owner_tuple_equal", False))
    if exact and lineage and context and owner:
        return "coordinate"
    if exact and lineage and context:
        return "shadow"
    return "failed"


def _trace_state_semantic(value: object | None) -> object | None:
    """Compare checkpoint data without accepting a producer state digest."""

    if value is None:
        return None
    raw_rows = _field(value, "occurrences")
    if raw_rows is None:
        raw_rows = _field(value, "live_occurrences", ())
    rows = Counter((
        _witness_key(cast(TermWitness, _field(row, "witness"))),
        tuple(cast(Sequence[str], _field(row, "owners", ()))),
        _field(row, "origin"), _field(row, "operation_id"),
        cast(int, _field(row, "instance_ordinal", 0)),
        tuple(cast(Sequence[str], _field(row, "provenance_ids", ()))),
    ) for row in cast(Sequence[object], raw_rows))
    formal = _field(value, "formal_obligation")
    formal_witness = (
        _field(value, "formal_witness") if formal is None
        else _field(formal, "witness")
    )
    formal_owner = (
        _field(value, "formal_owner") if formal is None
        else _field(formal, "formal_owner_id")
    )
    formal_cut = (
        _field(value, "formal_cut") if formal is None
        else _field(formal, "cut_id")
    )
    return (
        tuple(sorted(rows.items(), key=repr)),
        _witness_key(cast(TermWitness, formal_witness)),
        formal_owner, formal_cut,
        tuple(sorted(cast(Sequence[str], _field(
            value, "remaining_resources",
            _field(value, "remaining_resource_ids", ()),
        )))),
        tuple(sorted(cast(Sequence[str], _field(
            value, "used_resources", _field(value, "used_resource_ids", ()),
        )))),
        tuple(cast(Sequence[tuple[int, int]], _field(
            value, "boundary_entries", (),
        ))),
        tuple(cast(Sequence[tuple[int, int]], _field(
            value, "goal_pairs", (),
        ))),
        cast(int, _field(value, "peak_weight", 0)),
    )


def _trace_reason_semantic(value: object) -> object:
    return _exact_reason_semantic(value)


def _trace_semantic(
    value: object | None, *, outcome: object | None = None,
) -> object | None:
    if value is None:
        return None
    events = _field(value, "transition_events")
    if events is not None:
        event_rows = tuple(cast(Sequence[object], events))
        normalized_events = tuple((
            cast(str, _field(row, "operation_id")),
            cast(str, _field(row, "role")),
            bool(
                _field(row, "applied")
                if _field(row, "applied") is not None
                else (
                    _field(row, "after_state_id") is not None
                    and _field(row, "after_state_id")
                    != _field(row, "before_state_id")
                )
            ),
            tuple(cast(Sequence[str], _field(
                row, "consumed_occurrence_ids", (),
            ))),
            tuple(cast(Sequence[str], _field(
                row, "produced_occurrence_ids", (),
            ))),
            tuple(cast(Sequence[tuple[str, str]], _field(
                row, "canceled_occurrence_pairs", (),
            ))),
            tuple(_witness_key(term) for term in cast(
                Sequence[TermWitness], _field(row, "missing_terms", ()),
            )),
            tuple(cast(Sequence[int], _field(
                row, "collision_columns", (),
            ))),
            _trace_reason_semantic(_field(row, "reason")),
            tuple(sorted(cast(
                Sequence[tuple[str, str]], _field(
                    row, "causal_occurrence_edges", (),
                ),
            ))),
        ) for row in event_rows)
        recomputed_edge_set: set[tuple[str, str]] = set()
        for row in normalized_events:
            if not cast(bool, row[2]):
                continue
            explicit = cast(tuple[tuple[str, str], ...], row[9])
            if explicit:
                recomputed_edge_set.update(explicit)
            else:
                recomputed_edge_set.update(
                    (left, right)
                    for left in cast(tuple[str, ...], row[3])
                    for right in cast(tuple[str, ...], row[4])
                )
        recomputed_edges = tuple(sorted(recomputed_edge_set))
        claimed_edges = tuple(sorted(cast(
            Sequence[tuple[str, str]], _field(value, "causal_edges", ()),
        )))
        checkpoint_state = (
            None if outcome is None else _field(outcome, "checkpoint_state")
        )
        checkpoint_id = _field(value, "checkpoint_state_id")
        checkpoint_present_field = _field(value, "checkpoint_present")
        checkpoint_present = bool(
            checkpoint_present_field
            if checkpoint_present_field is not None
            else checkpoint_id is not None
        )
        checkpoint_consistent = (
            checkpoint_present == (checkpoint_state is not None)
            and (
                checkpoint_id is None
                or checkpoint_state is not None
                and checkpoint_id == _field(checkpoint_state, "state_id")
            )
        )
        checkpoint_remaining = tuple(cast(Sequence[str], _field(
            value, "checkpoint_remaining_resource_ids", (),
        )))
        checkpoint_used = tuple(cast(Sequence[str], _field(
            value, "checkpoint_used_resource_ids", (),
        )))
        resource_ledger_canonical = (
            checkpoint_remaining == tuple(sorted(set(checkpoint_remaining)))
            and checkpoint_used == tuple(sorted(set(checkpoint_used)))
            and not (set(checkpoint_remaining) & set(checkpoint_used))
            and (checkpoint_present or not checkpoint_remaining
                 and not checkpoint_used)
        )
        checkpoint_semantic = _trace_state_semantic(checkpoint_state)
        if checkpoint_semantic is not None:
            checkpoint_fields = list(cast(tuple[object, ...],
                                          checkpoint_semantic))
            checkpoint_fields[4] = checkpoint_remaining
            checkpoint_fields[5] = checkpoint_used
            checkpoint_semantic = tuple(checkpoint_fields)
        return (
            _field(value, "protected_input_occurrence_id"),
            normalized_events, claimed_edges,
            claimed_edges == recomputed_edges,
            _field(value, "restoration_operation_id"),
            _field(value, "restored_occurrence_id"),
            checkpoint_present, checkpoint_consistent,
            checkpoint_semantic,
            tuple(cast(Sequence[str], _field(
                value, "remaining_suffix_operation_ids", (),
            ))),
            checkpoint_remaining, checkpoint_used,
            resource_ledger_canonical,
        )
    if isinstance(value, (tuple, list)):
        return tuple(value)
    return _freeze_semantic(value)


def _alias_semantic(value: object) -> str:
    return {
        "known_k4_expanded": "known_k4_whiskering",
        "not_alias": "not_compared",
    }.get(str(value), str(value))


def _charge_semantic(value: object | None) -> object | None:
    if value is None:
        return None
    return (
        _failure_semantic(_field(
            value, "predicate", _field(value, "first_predicate"),
        )),
        _field(value, "seam"),
        _field(value, "atomic_variant_id"),
        _freeze_semantic(_field(value, "required_literal_counter", ())),
        _freeze_semantic(_field(value, "available_literal_counter", ())),
        _freeze_semantic(_field(
            value, "required_counter",
            _field(value, "required_class_counter", ()),
        )),
        _freeze_semantic(_field(
            value, "available_counter",
            _field(value, "available_class_counter", ()),
        )),
        _freeze_semantic(_field(value, "protected_port_state")),
        _freeze_semantic(_field(value, "boundary_entries")),
        _freeze_semantic(_field(value, "goal_pairs")),
        _freeze_semantic(_field(
            value, "remaining_resources",
            _field(value, "remaining_resource_ids", ()),
        )),
        _freeze_semantic(_field(
            value, "used_resources",
            _field(value, "used_resource_ids", ()),
        )),
        _freeze_semantic(_field(value, "collision_columns")),
        _exact_reason_semantic(
            _field(
                value, "exact_reason",
                _field(value, "predicate", _field(value, "first_predicate")),
            ) or _field(
                value, "predicate", _field(value, "first_predicate"),
            )
        ),
    )


def _paired_semantic(value: object | None) -> object | None:
    if value is None:
        return None
    return (
        _producer_root_key(_field(value, "root")),
        _field(value, "service_id"),
        _field(value, "seam"),
        _status_semantic(value),
        _typed_effect_semantic(_field(value, "typed_effect")),
        tuple(cast(Sequence[int], _field(value, "cost7", ()))),
        _failure_semantic(_field(value, "failure_class")),
        _charge_semantic(_field(value, "failure_charge")),
        bool(_field(value, "effect_compatible", False)),
        bool(_field(value, "algebraic_complement", False)),
        bool(_field(value, "coordinate_success", False)),
        bool(_field(value, "exact_729_replay", False)),
        bool(_field(value, "original_protected_m_untouched", False)),
        bool(_field(value, "comparison_charges_second_service", True)),
        _field(value, "classification"),
        _freeze_semantic(_field(
            value, "expanded_terminal_owner_counter",
        )),
        _freeze_semantic(_field(
            value, "collapsed_terminal_owner_counter",
        )),
        _field(value, "inherited_owner_agreement"),
        (_trace_semantic(_field(value, "trace"), outcome=value)
         if bool(_field(value, "coordinate_success", False)) else None),
    )


def _outcome_semantic(value: object) -> tuple[object, ...]:
    root = _producer_root_key(_field(value, "root"))
    return (
        root,
        _field(value, "service_id"),
        _field(value, "seam"),
        _field(value, "atomic_variant_id"),
        _status_semantic(value),
        _typed_effect_semantic(_field(value, "typed_effect")),
        tuple(cast(Sequence[int], _field(value, "cost7", ()))),
        _failure_semantic(_field(value, "failure_class")),
        _charge_semantic(_field(value, "failure_charge")),
        bool(_field(value, "effect_compatible", False)),
        bool(_field(value, "algebraic_complement", False)),
        bool(_field(value, "exact_witness_restored", False)),
        bool(_field(value, "directed_lineage_valid", False)),
        bool(_field(value, "nonowner_context_tail_repair_valid", False)),
        bool(_field(value, "inherited_owner_tuple_equal", False)),
        tuple(cast(Sequence[str], _field(value, "excess_owners", ()))),
        ("native_k4" if _alias_semantic(_field(
            value, "alias_class", "not_compared",
        )) == "known_k4_whiskering" else "nonnative"),
        _alias_semantic(_field(value, "alias_class", "not_compared")),
        _paired_semantic(_field(value, "paired_collapsed")),
        (_trace_semantic(_field(value, "trace"), outcome=value) if bool(_field(
            value, "exact_witness_restored", False,
        )) else None),
    )


_OUTCOME_SEMANTIC_FIELDS = (
    "root", "service_id", "seam", "atomic_variant_id", "status",
    "typed_effect", "cost7", "failure_class", "failure_charge",
    "effect_compatible", "algebraic_complement", "exact_witness_restored",
    "directed_lineage_valid", "nonowner_context_tail_repair_valid",
    "inherited_owner_tuple_equal", "excess_owners", "presentation_kind",
    "alias_class", "paired_collapsed", "trace",
)
_COST7_FIELDS = (
    "service_executions", "peak_expansion", "missing_source",
    "exterior_residual", "continuation_missing", "open_resources",
    "collisions",
)
_PAIRED_SEMANTIC_FIELDS = (
    "root", "service_id", "seam", "status", "typed_effect", "cost7",
    "failure_class", "failure_charge", "effect_compatible",
    "algebraic_complement", "coordinate_success", "exact_729_replay",
    "original_protected_m_untouched", "comparison_charges_second_service",
    "classification", "expanded_terminal_owner_counter",
    "collapsed_terminal_owner_counter", "inherited_owner_agreement", "trace",
)


def _bounded_semantic_repr(value: object, *, limit: int = 180) -> str:
    rendered = repr(value)
    return rendered if len(rendered) <= limit else rendered[:limit - 3] + "..."


def _first_nested_difference(
    left: object, right: object, path: str = "",
) -> tuple[str, object, object]:
    """Locate one bounded semantic leaf instead of truncating its container."""

    if left == right:
        return path, left, right
    if isinstance(left, (tuple, list)) and isinstance(right, (tuple, list)):
        if len(left) != len(right):
            return path + ".length", len(left), len(right)
        for index, (left_row, right_row) in enumerate(
            zip(left, right, strict=True)
        ):
            if left_row != right_row:
                return _first_nested_difference(
                    left_row, right_row, path + f"[{index}]",
                )
    if isinstance(left, Mapping) and isinstance(right, Mapping):
        if set(left) != set(right):
            return (
                path + ".keys", tuple(sorted(left, key=repr)),
                tuple(sorted(right, key=repr)),
            )
        for key in sorted(left, key=repr):
            if left[key] != right[key]:
                return _first_nested_difference(
                    left[key], right[key], path + f"[{key!r}]",
                )
    return path, left, right


def _semantic_difference(actual: object, expected: object) -> str:
    """Name the first bounded producer/replay semantic divergence."""

    left = _outcome_semantic(actual)
    right = _outcome_semantic(expected)
    for index, (producer_value, replay_value) in enumerate(
        zip(left, right, strict=True)
    ):
        if producer_value == replay_value:
            continue
        field_name = _OUTCOME_SEMANTIC_FIELDS[index]
        if field_name == "cost7":
            for coordinate, (producer_cost, replay_cost) in enumerate(
                zip(cast(tuple[object, ...], producer_value),
                    cast(tuple[object, ...], replay_value), strict=False)
            ):
                if producer_cost != replay_cost:
                    field_name += "." + _COST7_FIELDS[coordinate]
                    producer_value, replay_value = producer_cost, replay_cost
                    break
        elif field_name == "paired_collapsed" \
                and isinstance(producer_value, tuple) \
                and isinstance(replay_value, tuple):
            for coordinate, (producer_part, replay_part) in enumerate(
                zip(producer_value, replay_value, strict=False)
            ):
                if producer_part != replay_part:
                    nested = _PAIRED_SEMANTIC_FIELDS[coordinate]
                    field_name += "." + nested
                    if nested == "cost7":
                        for cost_index, (producer_cost, replay_cost) in enumerate(
                            zip(cast(tuple[object, ...], producer_part),
                                cast(tuple[object, ...], replay_part),
                                strict=False)
                        ):
                            if producer_cost != replay_cost:
                                field_name += "." + _COST7_FIELDS[cost_index]
                                producer_part, replay_part = (
                                    producer_cost, replay_cost,
                                )
                                break
                    producer_value, replay_value = producer_part, replay_part
                    break
        suffix, producer_value, replay_value = _first_nested_difference(
            producer_value, replay_value,
        )
        field_name += suffix
        return (
            f"{field_name}: producer={_bounded_semantic_repr(producer_value)} "
            f"replay={_bounded_semantic_repr(replay_value)}"
        )
    return "no normalized semantic difference"


def check_attempt_atlas(
    atlas: object, *,
    domain: IndependentDomain | None = None,
    seams: CheckedSeamAtlas | None = None,
    expected_outcomes: Mapping[object, object] | None = None,
) -> CheckedAttemptAtlas:
    """Compare normalized in-memory attempts; grouping is compression only.

    Live checking always reconstructs outcomes from ``domain`` and checked
    ``seams``.  ``expected_outcomes`` exists solely as a small synthetic-test
    seam; it is never producer authority.  A failure group, when present, is
    expanded into the same semantic key-to-outcome mapping before comparison.
    """

    if expected_outcomes is None:
        _require(domain is not None and seams is not None,
                 "live attempt checking requires raw domain and checked seams")
        expected_outcomes = reconstruct_attempt_outcomes(domain, seams)
    expected = {
        _normalize_attempt_key(key): value
        for key, value in expected_outcomes.items()
    }
    raw_attempts = _field(atlas, "attempts")
    if raw_attempts is None:
        identities = tuple(cast(Sequence[object], _field(
            atlas, "identity_outcomes", (),
        )))
        groups = tuple(cast(Sequence[object], _field(
            atlas, "service_groups", (),
        )))
        attempts = tuple(
            row for identity in identities
            for row in cast(Sequence[object], _field(
                identity, "realizations", (),
            ))
        ) + tuple(
            row for group in groups
            for row in cast(Sequence[object], _field(group, "outcomes", ()))
        )
        if not attempts:
            attempts = tuple(
                row for row in cast(Sequence[object], _field(
                    atlas, "scientific_outcomes", (),
                )) if _field(row, "key") is not None
            )
        scientific = tuple(cast(Sequence[object], _field(
            atlas, "scientific_outcomes", (),
        )))
        if scientific:
            flat_pairs = tuple(
                row for row in scientific
                if not any(row is attempt for attempt in attempts)
            )
            nested_pairs = tuple(
                pair for row in attempts
                if (pair := _paired_object(row)) is not None
            )
            _require(
                Counter(_paired_semantic(row) for row in flat_pairs)
                == Counter(_paired_semantic(row) for row in nested_pairs),
                "scientific outcome surface lost or duplicated a paired replay",
            )
    else:
        attempts = tuple(cast(Sequence[object], raw_attempts))
    actual: dict[AttemptKey, object] = {}
    for row in attempts:
        raw_key = _field(row, "key")
        key = _normalize_attempt_key(row if raw_key is None else raw_key)
        _require(key not in actual, "attempt atlas duplicates a semantic key")
        actual[key] = _field(row, "outcome", row)
    for group in cast(Sequence[object], _field(atlas, "failure_groups", ())):
        outcome = _field(group, "outcome")
        for raw_key in cast(Sequence[object], _field(group, "keys", ())):
            key = _normalize_attempt_key(raw_key)
            _require(key not in actual,
                     "failure compression overlaps a literal attempt")
            actual[key] = outcome
    _require(set(actual) == set(expected),
             "attempt atlas omits or invents a ready grammar member")
    for key, expected_row in expected.items():
        if _outcome_semantic(actual[key]) != _outcome_semantic(expected_row):
            raise Plan25ApolyCheckError(
                "attempt outcome differs from exact replay at "
                f"{key!r}: {_semantic_difference(actual[key], expected_row)}"
            )
    # This checker reconstructs the uncapped finite grammar in full.  Once
    # exact key-set equality holds there is no producer-controlled cursor or
    # completeness boolean left to trust.
    complete = len(actual) == len(expected)
    _require(bool(_field(atlas, "complete", False)) == complete,
             "attempt atlas completeness contradicts exact grammar coverage")
    scientific_rows = _scientific_rows(tuple(actual.values()))
    frontier = typed_frontier(scientific_rows)
    return CheckedAttemptAtlas(
        complete, len(actual), frontier,
        select_plan26_decision(complete=complete, outcomes=scientific_rows),
    )


Phase5SignedCounter = tuple[tuple[str, int], ...]
Phase5PortCounter = tuple[tuple[str, str, int], ...]


@dataclass(frozen=True, slots=True)
class CheckedPhase5Atlas:
    effect_row_count: int
    strict_complement_count: int
    relative_complement_count: int
    eligible_outcome_count: int
    presentation_count: int
    ambiguity_count: int
    paired_k4_control_count: int


@dataclass(frozen=True, slots=True)
class _Phase5Operation:
    operation_id: str
    required_terms: tuple[TermWitness, ...]
    produced_terms: tuple[TermWitness, ...]


def _phase5_operation(value: object) -> object:
    return _field(value, "operation", value)


def _phase5_operation_id(value: object) -> str:
    operation = _phase5_operation(value)
    identifier = _field(operation, "operation_id")
    if not isinstance(identifier, str) or len(identifier) != 64:
        identifier = _field(value, "service_id")
    _require(isinstance(identifier, str) and len(identifier) == 64,
             "Phase-5 operation has no literal identity")
    return identifier


def _phase5_terms(value: object, side: str) -> tuple[TermWitness, ...]:
    rows = tuple(cast(Sequence[TermWitness], _field(
        _phase5_operation(value), side, (),
    )))
    _require(all(type(row) is TermWitness for row in rows),
             "Phase-5 operation side lost literal factor witnesses")
    return rows


def _phase5_counter(
    required: Iterable[TermWitness], produced: Iterable[TermWitness], *,
    classes: bool = False,
) -> Phase5SignedCounter:
    key = full_witness_class_id if classes else lambda row: row.term_sha256
    result: Counter[str] = Counter(key(row) for row in produced)
    result.subtract(key(row) for row in required)
    return tuple(sorted((name, value) for name, value in result.items()
                        if value))


def _phase5_l1(value: Sequence[tuple[str, int]]) -> int:
    return sum(abs(multiplicity) for _name, multiplicity in value)


def _phase5_split(
    value: Sequence[tuple[str, int]],
) -> tuple[Phase5SignedCounter, Phase5SignedCounter]:
    return (
        tuple((name, -multiplicity) for name, multiplicity in value
              if multiplicity < 0),
        tuple((name, multiplicity) for name, multiplicity in value
              if multiplicity > 0),
    )


def _phase5_reduce_pairs(
    pairs: Sequence[
        tuple[Sequence[TermWitness], Sequence[TermWitness]]
    ],
) -> tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    """Compose literal equations through the inherited harmless gauge law."""

    net: Counter[str] = Counter()
    required: dict[str, list[TermWitness]] = defaultdict(list)
    produced: dict[str, list[TermWitness]] = defaultdict(list)
    for left, right in pairs:
        for witness in sorted(left, key=_witness_key):
            name = full_witness_class_id(witness)
            net[name] += 1
            required[name].append(witness)
        for witness in sorted(right, key=_witness_key):
            name = full_witness_class_id(witness)
            net[name] -= 1
            produced[name].append(witness)
    exterior_left: list[TermWitness] = []
    exterior_right: list[TermWitness] = []
    for name, multiplicity in sorted(net.items()):
        if multiplicity > 0:
            exterior_left.extend(sorted(
                required[name], key=_witness_key,
            )[:multiplicity])
        elif multiplicity < 0:
            exterior_right.extend(sorted(
                produced[name], key=_witness_key,
            )[:-multiplicity])

    def cancel_opposites(
        values: Sequence[TermWitness],
    ) -> tuple[TermWitness, ...]:
        pending = list(sorted(values, key=_witness_key))
        result: list[TermWitness] = []
        while pending:
            witness = pending.pop(0)
            opposite = next((
                index for index, other in enumerate(pending)
                if other.column == witness.column
                and not add_sparse(other.entries, witness.entries)
            ), None)
            if opposite is None:
                result.append(witness)
            else:
                pending.pop(opposite)
        return tuple(sorted(result, key=_witness_key))

    return cancel_opposites(exterior_left), cancel_opposites(exterior_right)


def _phase5_reduce_operations(
    operations: Sequence[object],
) -> tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    pairs = tuple((
        _phase5_terms(operation, "required_terms"),
        _phase5_terms(operation, "produced_terms"),
    ) for operation in operations)
    _require(bool(pairs) and all(zero_sides(left, right)
                                 for left, right in pairs),
             "Phase-5 operation sum contains a non-exact equation")
    result = _phase5_reduce_pairs(pairs)
    _require(zero_sides(*result),
             "Phase-5 gauge reduction changed the 729 tensor")
    return result


def _phase5_literal_pairs(
    pairs: Sequence[
        tuple[Sequence[TermWitness], Sequence[TermWitness]]
    ],
) -> tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    required: dict[str, list[TermWitness]] = defaultdict(list)
    produced: dict[str, list[TermWitness]] = defaultdict(list)
    for left, right in pairs:
        for witness in left:
            required[witness.term_sha256].append(witness)
        for witness in right:
            produced[witness.term_sha256].append(witness)
    exterior_required = []
    exterior_produced = []
    for identifier in sorted(set(required) | set(produced)):
        left = sorted(required.get(identifier, ()), key=_witness_key)
        right = sorted(produced.get(identifier, ()), key=_witness_key)
        cancel = min(len(left), len(right))
        exterior_required.extend(left[cancel:])
        exterior_produced.extend(right[cancel:])
    return (tuple(sorted(exterior_required, key=_witness_key)),
            tuple(sorted(exterior_produced, key=_witness_key)))


def _phase5_relative_sides(
    required: Sequence[TermWitness], produced: Sequence[TermWitness],
    formal_witness_id: str,
) -> tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    pending = list(required)
    index = next((index for index, row in enumerate(pending)
                  if row.term_sha256 == formal_witness_id), None)
    _require(index is not None,
             "Phase-5 root lacks its one fixed formal representative")
    pending.pop(index)
    return tuple(pending), tuple(produced)


def _phase5_root_effects(
    domain: IndependentDomain,
) -> dict[str, dict[str, object]]:
    consumers = domain.handoff.consumer_operation_by_id
    result: dict[str, dict[str, object]] = {}
    source = _source_state(domain)
    protected = cast(TermWitness, _field(
        domain.protected_source_occurrence, "witness",
    ))
    protected_class = full_witness_class_id(protected)
    consumer_ids = tuple(sorted({
        root.consumer_operation_id for root in domain.roots
    }))
    for consumer_id in consumer_ids:
        consumer = consumers[consumer_id]
        operations = (
            domain.exceptional_entrance,
            domain.handoff.expansion_operation,
            consumer,
        )
        # Literal and harmless-gauge effects are deliberately independent.
        # Cancel only identical term IDs here; class cancellation is a
        # diagnostic and must never manufacture a literal complement.
        required, produced = _phase5_literal_pairs(tuple((
            _phase5_terms(operation, "required_terms"),
            _phase5_terms(operation, "produced_terms"),
        ) for operation in operations))
        _require(zero_sides(required, produced),
                 "Phase-5 consumer chain is not an exact raw equation")
        formal_id = source.formal_witness.term_sha256
        relative_required, relative_produced = _phase5_relative_sides(
            required, produced, formal_id,
        )
        outputs = tuple(sorted((
            row for row in consumer.produced_terms
            if row.column == protected.column
        ), key=_witness_key))
        output_ids = tuple(sorted(row.term_sha256 for row in outputs))
        output_classes = tuple(sorted(
            full_witness_class_id(row) for row in outputs
        ))
        result[consumer_id] = {
            "consumer_operation_id": consumer_id,
            "formal_witness_id": formal_id,
            "formal_witness_class_id": full_witness_class_id(
                source.formal_witness
            ),
            "operation_ids": tuple(_phase5_operation_id(row)
                                   for row in operations),
            "required_terms": tuple(_witness_key(row) for row in required),
            "produced_terms": tuple(_witness_key(row) for row in produced),
            "full_effect": _phase5_counter(required, produced),
            "relative_effect": _phase5_counter(
                relative_required, relative_produced,
            ),
            "full_class_effect": _phase5_counter(
                required, produced, classes=True,
            ),
            "relative_class_effect": _phase5_counter(
                relative_required, relative_produced, classes=True,
            ),
            "protected_input_witness_id": protected.term_sha256,
            "protected_input_class_id": protected_class,
            "protected_output_witness_ids": output_ids,
            "protected_output_class_ids": output_classes,
            "exact_through_port": protected.term_sha256 in output_ids,
            "strict_protected_port_charge": tuple(sorted((
                ("m_in", protected.term_sha256, -1),
                *(("m_out", name, 1) for name in output_ids),
            ))),
            "fixed_formal_boundary": (
                source.formal_cut, full_witness_class_id(
                    source.formal_witness
                ), -1,
            ),
            "known_collapsed_k4_normal_form": (
                consumer_id == NATIVE_CONSUMER_ID
            ),
            "required_objects": required,
            "produced_objects": produced,
            "relative_required_objects": relative_required,
            "relative_produced_objects": relative_produced,
        }
    return result


def _phase5_placement_semantic(value: object) -> tuple[object, ...]:
    return (
        _producer_root_key(_field(value, "root")),
        _field(value, "seam"), int(cast(int, _field(value, "ordinal"))),
        tuple(cast(Sequence[str], _field(value, "atomic_variant_ids", ()))),
    )


def _phase5_service_semantic(value: object) -> tuple[object, ...]:
    required = tuple(cast(Sequence[TermWitness], _field(
        value, "required_terms", (),
    )))
    produced = tuple(cast(Sequence[TermWitness], _field(
        value, "produced_terms", (),
    )))
    return (
        _field(value, "service_id"), _field(value, "operation_id"),
        tuple(_witness_key(row) for row in required),
        tuple(_witness_key(row) for row in produced),
        _freeze_semantic(_field(value, "signed_effect")),
        _freeze_semantic(_field(value, "class_effect")),
        bool(_field(value, "exact_729")),
    )


def _phase5_consumer_semantic(value: object) -> tuple[object, ...]:
    required = tuple(cast(Sequence[TermWitness], _field(
        value, "required_terms", (),
    )))
    produced = tuple(cast(Sequence[TermWitness], _field(
        value, "produced_terms", (),
    )))
    return (
        _field(value, "consumer_operation_id"),
        _field(value, "formal_witness_id"),
        _field(value, "formal_witness_class_id"),
        _freeze_semantic(_field(value, "operation_ids")),
        tuple(_witness_key(row) for row in required),
        tuple(_witness_key(row) for row in produced),
        *tuple(_freeze_semantic(_field(value, name)) for name in (
            "full_effect", "relative_effect", "full_class_effect",
            "relative_class_effect", "protected_input_witness_id",
            "protected_input_class_id", "protected_output_witness_ids",
            "protected_output_class_ids", "exact_through_port",
            "strict_protected_port_charge", "fixed_formal_boundary",
            "known_collapsed_k4_normal_form",
        )),
    )


def _phase5_expected_consumer_semantic(
    value: Mapping[str, object],
) -> tuple[object, ...]:
    return tuple(_freeze_semantic(value[name]) for name in (
        "consumer_operation_id", "formal_witness_id",
        "formal_witness_class_id", "operation_ids",
        "required_terms", "produced_terms", "full_effect",
        "relative_effect", "full_class_effect", "relative_class_effect",
        "protected_input_witness_id", "protected_input_class_id",
        "protected_output_witness_ids", "protected_output_class_ids",
        "exact_through_port", "strict_protected_port_charge",
        "fixed_formal_boundary", "known_collapsed_k4_normal_form",
    ))


def _phase5_effect_row_semantic(value: object) -> tuple[object, ...]:
    return (
        _field(value, "consumer_operation_id"),
        _field(value, "service_id"),
        *tuple(_freeze_semantic(_field(value, name)) for name in (
            "full_combined_effect", "relative_combined_effect",
            "full_combined_class_effect", "relative_combined_class_effect",
            "strict_protected_port_charge", "exact_through_port",
            "fixed_formal_boundary", "harmless_gauge_full_zero",
            "harmless_gauge_relative_zero", "formal_port_delta",
            "root_relative_l1", "combined_relative_l1",
            "relative_effect_compatible", "strict_full_complement",
            "formal_port_relative_complement",
        )),
        tuple(sorted(_phase5_placement_semantic(row) for row in cast(
            Sequence[object], _field(value, "ready_placements", ()),
        ))),
    )


def _check_phase5_effect_census(
    census: object, *, domain: IndependentDomain, seams: CheckedSeamAtlas,
) -> tuple[int, int, int]:
    raw_services = tuple(sorted(
        domain.services.services, key=lambda row: row.service_id,
    ))
    expected_services: dict[str, tuple[object, ...]] = {}
    service_objects: dict[str, _Phase5Operation] = {}
    witness_catalog: dict[str, tuple[object, ...]] = {}
    for service in raw_services:
        required = tuple(sorted(_phase5_terms(
            service, "required_terms",
        ), key=_witness_key))
        produced = tuple(sorted(_phase5_terms(
            service, "produced_terms",
        ), key=_witness_key))
        _require(zero_sides(required, produced),
                 "Phase-5 service is not an exact raw equation")
        operation_id = _phase5_operation_id(service)
        expected_services[service.service_id] = (
            service.service_id, operation_id,
            tuple(_witness_key(row) for row in required),
            tuple(_witness_key(row) for row in produced),
            _phase5_counter(required, produced),
            _phase5_counter(required, produced, classes=True), True,
        )
        service_objects[service.service_id] = _Phase5Operation(
            operation_id, required, produced,
        )
        for witness in (*required, *produced):
            semantic = _witness_key(witness)
            _require(witness_catalog.setdefault(
                witness.term_sha256, semantic,
            ) == semantic, "Phase-5 witness ID changes factor presentation")

    actual_service_rows = tuple(cast(Sequence[object], _field(
        census, "services", (),
    )))
    actual_services = {
        cast(str, _field(row, "service_id")): _phase5_service_semantic(row)
        for row in actual_service_rows
    }
    _require(len(actual_services) == len(actual_service_rows)
             and actual_services == expected_services,
             "Phase-5 service effect shelf differs from raw equations")

    expected_consumers = _phase5_root_effects(domain)
    actual_consumer_rows = tuple(cast(Sequence[object], _field(
        census, "consumers", (),
    )))
    actual_consumers = {
        cast(str, _field(row, "consumer_operation_id")):
        _phase5_consumer_semantic(row)
        for row in actual_consumer_rows
    }
    expected_consumer_semantics = {
        name: _phase5_expected_consumer_semantic(row)
        for name, row in expected_consumers.items()
    }
    _require(len(actual_consumers) == len(actual_consumer_rows)
             and actual_consumers == expected_consumer_semantics,
             "Phase-5 consumer effects or affine port charges differ")
    for consumer in expected_consumers.values():
        for witness in cast(tuple[TermWitness, ...], consumer[
            "required_objects"
        ]) + cast(tuple[TermWitness, ...], consumer["produced_objects"]):
            semantic = _witness_key(witness)
            _require(witness_catalog.setdefault(
                witness.term_sha256, semantic,
            ) == semantic, "Phase-5 consumer witness identity is ambiguous")

    readiness: dict[
        tuple[str, str], set[tuple[object, ...]]
    ] = defaultdict(set)
    for partition in seams.partitions:
        for service_id, seam_keys in partition.ready_seams_by_service:
            for seam_key in seam_keys:
                readiness[(
                    partition.root.consumer_operation_id, service_id,
                )].add((
                    partition.root, seam_key.seam, seam_key.ordinal,
                    seam_key.atomic_variant_ids,
                ))

    expected_rows: dict[tuple[str, str], tuple[object, ...]] = {}
    for consumer_id, consumer in expected_consumers.items():
        root_required = cast(tuple[TermWitness, ...],
                             consumer["required_objects"])
        root_produced = cast(tuple[TermWitness, ...],
                             consumer["produced_objects"])
        projected_required = cast(tuple[TermWitness, ...], consumer[
            "relative_required_objects"
        ])
        projected_produced = cast(tuple[TermWitness, ...], consumer[
            "relative_produced_objects"
        ])
        root_relative_l1 = _phase5_l1(cast(
            Phase5SignedCounter, consumer["relative_effect"],
        ))
        for service_id, service in service_objects.items():
            full_left = (*root_required, *service.required_terms)
            full_right = (*root_produced, *service.produced_terms)
            relative_left = (*projected_required, *service.required_terms)
            relative_right = (*projected_produced, *service.produced_terms)
            _require(zero_sides(full_left, full_right),
                     "Phase-5 full convolution changed its exact tensor")
            full = _phase5_counter(full_left, full_right)
            relative = _phase5_counter(relative_left, relative_right)
            full_class = _phase5_counter(
                full_left, full_right, classes=True,
            )
            relative_class = _phase5_counter(
                relative_left, relative_right, classes=True,
            )
            formal_delta = dict(full_class).get(cast(
                str, consumer["formal_witness_class_id"],
            ), 0)
            combined_l1 = _phase5_l1(relative)
            relative_complement = bool(
                consumer["exact_through_port"] and not relative
            )
            strict_charge = cast(
                Phase5PortCounter, consumer["strict_protected_port_charge"],
            )
            formal_boundary = cast(
                tuple[str, str, int], consumer["fixed_formal_boundary"],
            )
            semantic = (
                consumer_id, service_id, full, relative,
                full_class, relative_class, strict_charge,
                bool(consumer["exact_through_port"]), formal_boundary,
                not full_class, not relative_class, formal_delta,
                root_relative_l1, combined_l1,
                relative_complement or combined_l1 < root_relative_l1,
                not full and not strict_charge and not formal_boundary,
                relative_complement,
                tuple(sorted(readiness.get((consumer_id, service_id), ()))),
            )
            expected_rows[(consumer_id, service_id)] = semantic
            for witness in (*full_left, *full_right,
                            *relative_left, *relative_right):
                value = _witness_key(witness)
                _require(witness_catalog.setdefault(
                    witness.term_sha256, value,
                ) == value, "Phase-5 convolution witness ID is ambiguous")

    actual_row_values = tuple(cast(Sequence[object], _field(
        census, "rows", (),
    )))
    actual_rows = {
        (cast(str, _field(row, "consumer_operation_id")),
         cast(str, _field(row, "service_id"))):
        _phase5_effect_row_semantic(row)
        for row in actual_row_values
    }
    _require(len(actual_rows) == len(actual_row_values)
             and actual_rows == expected_rows,
             "Phase-5 effect census differs from complete raw convolution")

    actual_catalog_rows = tuple(cast(Sequence[TermWitness], _field(
        census, "witness_catalog", (),
    )))
    actual_catalog = {row.term_sha256: _witness_key(row)
                      for row in actual_catalog_rows}
    _require(len(actual_catalog) == len(actual_catalog_rows)
             and actual_catalog == witness_catalog,
             "Phase-5 witness catalog omits or invents a literal factor")
    return (
        len(expected_rows),
        sum(bool(row[15]) for row in expected_rows.values()),
        sum(bool(row[16]) for row in expected_rows.values()),
    )


Phase5AttemptKey = tuple[
    RootKey, str | None, str, str, str | None, int,
]


@dataclass(frozen=True, slots=True)
class _Phase5Occurrence:
    occurrence_id: str
    witness: TermWitness = field(compare=False, repr=False)
    owners: tuple[str, ...]
    origin: str
    operation_id: str | None
    provenance_ids: tuple[str, ...]
    instance_ordinal: int

    @property
    def semantic_key(self) -> tuple[object, ...]:
        return (
            _witness_key(self.witness), self.owners, self.origin,
            self.operation_id, self.provenance_ids, self.instance_ordinal,
        )


def _phase5_occurrence(value: object) -> _Phase5Occurrence:
    witness = cast(TermWitness, _field(value, "witness"))
    _require(type(witness) is TermWitness,
             "committed occurrence lost its literal witness")
    identifier = _field(value, "occurrence_id")
    _require(isinstance(identifier, str) and len(identifier) == 64,
             "committed occurrence lost its identity")
    return _Phase5Occurrence(
        identifier, witness,
        tuple(cast(Sequence[str], _field(value, "owners", ()))),
        cast(str, _field(value, "origin")),
        cast(str | None, _field(value, "operation_id")),
        tuple(cast(Sequence[str], _field(value, "provenance_ids", ()))),
        cast(int, _field(value, "instance_ordinal", 0)),
    )


@dataclass(frozen=True, slots=True)
class _Phase5Binding:
    occurrence_id: str
    declared: TermWitness = field(compare=False, repr=False)
    actual_occurrence: _Phase5Occurrence = field(compare=False, repr=False)
    factor_signs: tuple[int, int, int]

    @property
    def actual(self) -> TermWitness:
        return self.actual_occurrence.witness

    @property
    def literal_key(self) -> tuple[object, ...]:
        return (
            self.occurrence_id, _witness_key(self.declared),
            _witness_key(self.actual), self.factor_signs,
        )

    @property
    def normalized_key(self) -> tuple[object, ...]:
        return (
            _witness_key(self.declared), _witness_key(self.actual),
            self.factor_signs, *self.actual_occurrence.semantic_key[1:],
        )


@dataclass(frozen=True, slots=True)
class _Phase5Committed:
    execution_id: str
    operation_id: str
    role: str
    required: tuple[TermWitness, ...] = field(compare=False, repr=False)
    produced: tuple[TermWitness, ...] = field(compare=False, repr=False)
    bindings: tuple[_Phase5Binding, ...]
    unbound: tuple[TermWitness, ...] = field(compare=False, repr=False)
    produced_occurrences: tuple[_Phase5Occurrence, ...]
    consumed_ids: tuple[str, ...]
    produced_ids: tuple[str, ...]
    canceled_pairs: tuple[tuple[str, str], ...]
    canceled_bindings: tuple[
        tuple[_Phase5Occurrence, _Phase5Occurrence], ...
    ]
    causal_edges: tuple[tuple[str, str], ...]

    @property
    def literal_key(self) -> tuple[object, ...]:
        return (
            self.execution_id, self.operation_id, self.role,
            tuple(_witness_key(row) for row in self.required),
            tuple(_witness_key(row) for row in self.produced),
            tuple(row.literal_key for row in self.bindings),
            tuple(_witness_key(row) for row in self.unbound),
            tuple(row.semantic_key for row in self.produced_occurrences),
            self.consumed_ids, self.produced_ids,
            self.canceled_pairs, self.causal_edges, True,
        )

    @property
    def normalized_key(self) -> tuple[object, ...]:
        by_id = {row.occurrence_id: row.normalized_key
                 for row in self.bindings}
        neighborhoods: dict[str, list[tuple[object, ...]]] = defaultdict(list)
        for left, right in self.causal_edges:
            if left in by_id:
                neighborhoods[right].append(by_id[left])
        component_signature = tuple(sorted((
            tuple(sorted(values, key=repr))
            for values in neighborhoods.values()
        ), key=repr))
        cancellation_signature = tuple(sorted((
            tuple(sorted((left.semantic_key, right.semantic_key), key=repr))
            for left, right in self.canceled_bindings
        ), key=repr))
        output_signature = []
        for output in self.produced_occurrences:
            causal_inputs = tuple(sorted((
                by_id[left] for left, right in self.causal_edges
                if right == output.occurrence_id and left in by_id
            ), key=repr))
            partners = tuple(sorted((
                (right if left.occurrence_id == output.occurrence_id
                 else left).semantic_key
                for left, right in self.canceled_bindings
                if output.occurrence_id
                in {left.occurrence_id, right.occurrence_id}
            ), key=repr))
            output_signature.append((
                output.semantic_key, causal_inputs, partners,
            ))
        return (
            self.execution_id, self.operation_id, self.role,
            tuple(_witness_key(row) for row in self.required),
            tuple(_witness_key(row) for row in self.produced),
            tuple(sorted((row.normalized_key for row in self.bindings),
                         key=repr)),
            tuple(_witness_key(row) for row in self.unbound),
            len(self.consumed_ids), len(self.produced_ids),
            cancellation_signature, component_signature,
            tuple(sorted(output_signature, key=repr)),
        )


def _phase5_attempt_key(value: object) -> Phase5AttemptKey:
    return (
        _producer_root_key(_field(value, "root")),
        cast(str | None, _field(value, "service_id")),
        cast(str, _field(value, "presentation_kind",
                         "expanded_exceptional")),
        cast(str, _field(value, "seam")),
        cast(str | None, _field(value, "atomic_variant_id")),
        cast(int, _field(value, "realization_ordinal", 0)),
    )


def _phase5_attempt_sort_key(value: Phase5AttemptKey) -> tuple[object, ...]:
    root, service, kind, seam, variant, ordinal = value
    return (
        root.consumer_operation_id, root.chart_operation_id, root.mode,
        "" if service is None else service, kind, seam,
        "" if variant is None else variant, ordinal,
    )


def _phase5_factor_signs(
    actual: TermWitness, declared: TermWitness,
) -> tuple[int, int, int]:
    values = []
    for left, right in zip(actual.factors, declared.factors, strict=True):
        sign = next((1 if a == b else -1
                     for a, b in zip(left, right, strict=True)
                     if a or b), 1)
        _require(tuple(sign * entry for entry in left) == right,
                 "Phase-5 input is not its declared factor-sign gauge")
        values.append(sign)
    result = cast(tuple[int, int, int], tuple(values))
    _require(len(result) == 3 and result[0] * result[1] * result[2] == 1,
             "Phase-5 input gauge changes its rank-one tensor")
    return result


def _phase5_binding(value: object) -> _Phase5Binding:
    declared = cast(TermWitness, _field(value, "declared_witness"))
    occurrence_value = _field(value, "actual_occurrence")
    _require(occurrence_value is not None,
             "committed input omits its actual occurrence binding")
    occurrence = _phase5_occurrence(occurrence_value)
    actual = occurrence.witness
    _require(type(declared) is TermWitness and type(actual) is TermWitness,
             "committed input binding lost a literal witness")
    result = _Phase5Binding(
        cast(str, _field(value, "occurrence_id")), declared, occurrence,
        _phase5_factor_signs(actual, declared),
    )
    _require(result.occurrence_id == occurrence.occurrence_id,
             "input binding occurrence wrapper changed identity")
    _require(tuple(cast(Sequence[int], _field(value, "factor_signs", ())))
             == result.factor_signs,
             "committed input binding changed its factor signs")
    return result


def _phase5_committed(value: object) -> _Phase5Committed:
    required = _phase5_terms(value, "required_terms")
    produced = _phase5_terms(value, "produced_terms")
    bindings = tuple(_phase5_binding(row) for row in cast(
        Sequence[object], _field(value, "input_bindings", ()),
    ))
    unbound = tuple(cast(Sequence[TermWitness], _field(
        value, "unbound_formal_required_terms", (),
    )))
    consumed = tuple(cast(Sequence[str], _field(
        value, "consumed_occurrence_ids", (),
    )))
    produced_occurrences = tuple(_phase5_occurrence(row) for row in cast(
        Sequence[object], _field(value, "produced_occurrences", ()),
    ))
    canceled_bindings = tuple(
        (_phase5_occurrence(cast(Sequence[object], row)[0]),
         _phase5_occurrence(cast(Sequence[object], row)[1]))
        for row in cast(Sequence[object], _field(
            value, "canceled_occurrence_bindings", (),
        ))
    )
    result = _Phase5Committed(
        cast(str, _field(value, "execution_id")),
        cast(str, _field(value, "operation_id")),
        cast(str, _field(value, "role")), required, produced, bindings,
        unbound, produced_occurrences, consumed,
        tuple(cast(Sequence[str], _field(
            value, "produced_occurrence_ids", (),
        ))),
        tuple(cast(Sequence[tuple[str, str]], _field(
            value, "canceled_occurrence_pairs", (),
        ))), canceled_bindings,
        tuple(cast(Sequence[tuple[str, str]], _field(
            value, "causal_occurrence_edges", (),
        ))),
    )
    _require(
        tuple(sorted(row.occurrence_id for row in bindings))
        == tuple(sorted(consumed))
        and len(bindings) == len({row.occurrence_id for row in bindings})
        and len(bindings) + len(unbound) == len(required)
        and tuple(sorted(
            row.occurrence_id for row in produced_occurrences
        )) == tuple(sorted(result.produced_ids))
        and tuple(sorted(
            tuple(sorted((left.occurrence_id, right.occurrence_id)))
            for left, right in canceled_bindings
        )) == tuple(sorted(result.canceled_pairs))
        and zero_sides(required, produced)
        and bool(_field(value, "exact_729")),
        "committed operation lost an input, lineage, or exact equation",
    )
    return result


def _phase5_raw_operation_map(domain: IndependentDomain) -> dict[str, object]:
    values = (
        domain.exceptional_entrance,
        domain.handoff.expansion_operation, domain.handoff.repair_operation,
        *domain.handoff.consumer_operations, *domain.handoff.chart_operations,
    )
    result = {_phase5_operation_id(row): row for row in values}
    _require(len(result) == len(values),
             "raw Phase-5 operation shelf repeats an identity")
    return result


def _phase5_variant_map(seams: CheckedSeamAtlas) -> dict[str, object]:
    result: dict[str, object] = {}
    for _root, values in seams.atomic_variants:
        for value in values:
            identifier = cast(str, _field(value, "variant_id"))
            _require(identifier not in result,
                     "atomic variant shelf repeats an identity")
            result[identifier] = value
    return result


def _phase5_variant_sides(
    value: object,
) -> tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    required = tuple(cast(Sequence[TermWitness], _field(
        value, "external_required_terms", (),
    )))
    produced = tuple(cast(Sequence[TermWitness], _field(
        value, "external_produced_terms", (),
    )))
    _require(all(type(row) is TermWitness for row in (*required, *produced)),
             "atomic variant lost its literal exterior")
    return required, produced


def _phase5_occurrence_catalog(
    outcome: AttemptOutcome, *, domain: IndependentDomain,
    seams: CheckedSeamAtlas,
) -> dict[str, _Phase5Occurrence]:
    states: list[object] = [_source_state(domain)]
    states.extend(row.state for row in seams.seams
                  if row.key.root == outcome.root)
    states.extend(row for row in (
        outcome.checkpoint_state, outcome.terminal_state,
        outcome.shadow_terminal_state,
    ) if row is not None)
    result: dict[str, _Phase5Occurrence] = {}
    for state in states:
        occurrences = _field(state, "occurrences")
        if occurrences is None:
            occurrences = _field(state, "live_occurrences", ())
        for occurrence in cast(Sequence[object], occurrences):
            row = _phase5_occurrence(occurrence)
            identifier = row.occurrence_id
            previous = result.get(identifier)
            _require(previous is None or previous.semantic_key
                     == row.semantic_key,
                     "one occurrence ID names two Phase-5 witnesses")
            result[identifier] = row
    return result


def _phase5_cut_events(trace: object) -> tuple[object, ...]:
    restored = cast(str | None, _field(trace, "restored_occurrence_id"))
    _require(restored is not None,
             "macro-eligible trace has no restored occurrence")
    output = []
    for event in cast(Sequence[object], _field(
        trace, "transition_events", (),
    )):
        if bool(_field(event, "applied")):
            output.append(event)
        if restored in cast(Sequence[str], _field(
            event, "produced_occurrence_ids", (),
        )):
            return tuple(output)
    raise Plan25ApolyCheckError(
        "macro-eligible trace never produces its checkpoint occurrence"
    )


def _phase5_match_declared(
    actual: TermWitness, pending: list[TermWitness],
) -> TermWitness:
    index = next((i for i, row in enumerate(pending)
                  if row == actual), None)
    if index is None:
        wanted = full_witness_class_id(actual)
        index = next((i for i, row in enumerate(pending)
                      if full_witness_class_id(row) == wanted), None)
    _require(index is not None,
             "actual occurrence matches no declared factor witness")
    return pending.pop(cast(int, index))


def _phase5_expected_committed(
    outcome: AttemptOutcome, *, domain: IndependentDomain,
    seams: CheckedSeamAtlas,
) -> tuple[_Phase5Committed, ...]:
    operations = _phase5_raw_operation_map(domain)
    services = {row.service_id: row for row in domain.services.services}
    variants = _phase5_variant_map(seams)
    catalog = _phase5_occurrence_catalog(
        outcome, domain=domain, seams=seams,
    )
    formal_class = full_witness_class_id(_source_state(domain).formal_witness)
    output = []
    for event in _phase5_cut_events(outcome.trace):
        execution_id = cast(str, _field(event, "operation_id"))
        if execution_id in services:
            value = services[execution_id]
            operation_id = _phase5_operation_id(value)
            required = _phase5_terms(value, "required_terms")
            produced = _phase5_terms(value, "produced_terms")
        elif execution_id in variants:
            operation_id = execution_id
            required, produced = _phase5_variant_sides(variants[execution_id])
        else:
            _require(execution_id in operations,
                     "committed event names no raw operation")
            value = operations[execution_id]
            operation_id = _phase5_operation_id(value)
            required = _phase5_terms(value, "required_terms")
            produced = _phase5_terms(value, "produced_terms")

        operation_sort = lambda row: (
            row.term_key, full_witness_class_id(row), row.term_sha256,
        )
        required = tuple(sorted(required, key=operation_sort))
        produced = tuple(sorted(produced, key=operation_sort))

        consumed_ids = tuple(cast(Sequence[str], _field(
            event, "consumed_occurrence_ids", (),
        )))
        pending_actual = []
        for identifier in consumed_ids:
            actual = catalog.get(identifier)
            _require(actual is not None,
                     "transient input lacks its produced occurrence object")
            pending_actual.append(actual)
        pending_actual.sort(key=lambda row: (
            row.witness.term_key, full_witness_class_id(row.witness),
            row.instance_ordinal, row.occurrence_id,
        ))
        bindings = []
        unbound_values = []
        for declared in sorted(required, key=lambda row: (
            row.term_key, full_witness_class_id(row), row.term_sha256,
        )):
            index = next((i for i, actual in enumerate(pending_actual)
                          if actual.witness == declared), None)
            if index is None:
                wanted_class = full_witness_class_id(declared)
                index = next((i for i, actual in enumerate(pending_actual)
                              if full_witness_class_id(actual.witness)
                              == wanted_class), None)
            if index is None:
                unbound_values.append(declared)
                continue
            actual = pending_actual.pop(cast(int, index))
            bindings.append(_Phase5Binding(
                actual.occurrence_id, declared, actual,
                _phase5_factor_signs(actual.witness, declared),
            ))
        _require(not pending_actual,
                 "committed event consumed an undeclared occurrence")
        unbound = tuple(sorted(unbound_values, key=_witness_key))
        _require(all(full_witness_class_id(row) == formal_class
                     for row in unbound)
                 and (not unbound
                      or _field(event, "role") == "formal_A_entrance"),
                 "committed operation has an unbound non-formal input")

        produced_occurrences = tuple(_phase5_occurrence(row) for row in cast(
            Sequence[object], _field(event, "produced_occurrences", ()),
        ))
        produced_ids = tuple(cast(Sequence[str], _field(
            event, "produced_occurrence_ids", (),
        )))
        if not produced_occurrences:
            produced_occurrences = tuple(
                catalog[identifier] for identifier in produced_ids
                if identifier in catalog
            )
        _require(tuple(sorted(row.occurrence_id
                              for row in produced_occurrences))
                 == tuple(sorted(produced_ids)),
                 "produced occurrence binding is incomplete")
        pending_produced = list(sorted(produced, key=_witness_key))
        for occurrence in produced_occurrences:
            _phase5_match_declared(occurrence.witness, pending_produced)
            prior = catalog.get(occurrence.occurrence_id)
            _require(prior is None or prior.semantic_key
                     == occurrence.semantic_key,
                     "produced occurrence changes its replayed lineage")
            catalog[occurrence.occurrence_id] = occurrence
        _require(not pending_produced,
                 "declared output lacks a produced occurrence binding")
        canceled_bindings = tuple(
            (_phase5_occurrence(cast(Sequence[object], row)[0]),
             _phase5_occurrence(cast(Sequence[object], row)[1]))
            for row in cast(Sequence[object], _field(
                event, "canceled_occurrence_bindings", (),
            ))
        )
        canceled_pairs = tuple(cast(Sequence[tuple[str, str]], _field(
            event, "canceled_occurrence_pairs", (),
        )))
        if not canceled_bindings and canceled_pairs:
            _require(all(left in catalog and right in catalog
                         for left, right in canceled_pairs),
                     "cancellation has no occurrence witnesses")
            canceled_bindings = tuple((catalog[left], catalog[right])
                                      for left, right in canceled_pairs)
        _require(tuple(sorted(tuple(sorted((left.occurrence_id,
                                           right.occurrence_id)))
                              for left, right in canceled_bindings))
                 == tuple(sorted(canceled_pairs)),
                 "canceled occurrence binding is incomplete")
        causal = tuple(cast(Sequence[tuple[str, str]], _field(
            event, "causal_occurrence_edges", (),
        )))
        consumed = tuple(cast(Sequence[str], _field(
            event, "consumed_occurrence_ids", (),
        )))
        if not causal and _field(event, "role") != "atomic_R1_X":
            causal = tuple(sorted((left, right) for left in consumed
                                  for right in produced_ids))
        output.append(_Phase5Committed(
            execution_id, operation_id, cast(str, _field(event, "role")),
            required, produced,
            tuple(sorted(bindings, key=lambda row: row.occurrence_id)),
            unbound, produced_occurrences, consumed, produced_ids,
            canceled_pairs, canceled_bindings, causal,
        ))
    return tuple(output)


def _phase5_checkpoint_owner_counter(state: _State) -> tuple[object, ...]:
    values = Counter((row.witness.term_sha256, row.owners)
                     for row in state.occurrences)
    return tuple(sorted((identifier, owners, multiplicity)
                        for (identifier, owners), multiplicity
                        in values.items()))


def _phase5_causal_boundary(
    operations: Sequence[_Phase5Committed],
) -> tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    """Compute the actual-bound presentation exterior from occurrence flow."""

    produced: dict[str, _Phase5Occurrence] = {}
    consumed: dict[str, _Phase5Occurrence] = {}
    canceled_ids: set[str] = set()
    ambient: dict[str, _Phase5Occurrence] = {}
    formal: list[TermWitness] = []
    for operation in operations:
        for binding in operation.bindings:
            prior = consumed.get(binding.occurrence_id)
            _require(prior is None,
                     "one occurrence is consumed twice in a macro path")
            consumed[binding.occurrence_id] = binding.actual_occurrence
        for occurrence in operation.produced_occurrences:
            prior = produced.get(occurrence.occurrence_id)
            _require(prior is None,
                     "one occurrence is produced twice in a macro path")
            produced[occurrence.occurrence_id] = occurrence
        formal.extend(operation.unbound)
        for left, right in operation.canceled_bindings:
            canceled_ids.update((left.occurrence_id, right.occurrence_id))
            left_internal = left.occurrence_id in produced
            right_internal = right.occurrence_id in produced
            if left_internal != right_internal:
                row = right if left_internal else left
                prior = ambient.get(row.occurrence_id)
                _require(prior is None or prior.semantic_key
                         == row.semantic_key,
                         "ambient cancellation partner changed witness")
                ambient[row.occurrence_id] = row
            elif not left_internal and not right_internal:
                raise Plan25ApolyCheckError(
                    "macro cancellation has no produced-side endpoint"
                )
    internal_ids = set(produced) & set(consumed)
    external_consumed = tuple(
        occurrence for identifier, occurrence in consumed.items()
        if identifier not in produced
    )
    survivors = tuple(
        occurrence for identifier, occurrence in produced.items()
        if identifier not in consumed and identifier not in canceled_ids
    )
    accounted = internal_ids | canceled_ids | {
        row.occurrence_id for row in survivors
    }
    _require(set(produced) <= accounted,
             "produced occurrence is neither consumed, canceled, nor external")
    required = tuple(sorted((
        *(row.witness for row in external_consumed),
        *(row.witness for row in ambient.values()), *formal,
    ), key=_witness_key))
    output = tuple(sorted((row.witness for row in survivors),
                          key=_witness_key))
    _require(zero_sides(required, output),
             "actual causal macro boundary is not coefficientwise exact")
    return required, output


def _phase5_seed(
    key: AttemptKey, outcome: AttemptOutcome, *, domain: IndependentDomain,
    seams: CheckedSeamAtlas,
) -> dict[str, object]:
    trace = outcome.trace
    checkpoint = outcome.checkpoint_state
    _require(trace is not None and checkpoint is not None
             and outcome.exact_witness_restored
             and outcome.directed_lineage_valid,
             "macro eligibility bypasses restoration or lineage")
    committed = _phase5_expected_committed(
        outcome, domain=domain, seams=seams,
    )
    raw_effect: Counter[str] = Counter()
    for operation in committed:
        raw_effect.update(dict(_phase5_counter(
            operation.required, operation.produced,
        )))
    raw_required, raw_produced = _phase5_split(tuple(sorted(
        (name, value) for name, value in raw_effect.items() if value
    )))
    boundary_required, boundary_produced = _phase5_causal_boundary(committed)
    reduced_effect = _phase5_counter(boundary_required, boundary_produced)
    required, produced = _phase5_split(reduced_effect)
    formal_class = full_witness_class_id(_source_state(domain).formal_witness)
    formal_delta = dict(_phase5_counter(
        boundary_required, boundary_produced, classes=True,
    )).get(formal_class, 0)
    catalog = _phase5_occurrence_catalog(
        outcome, domain=domain, seams=seams,
    )
    protected_in_id = cast(str, _field(
        trace, "protected_input_occurrence_id",
    ))
    restored_id = cast(str, _field(trace, "restored_occurrence_id"))
    protected = catalog.get(protected_in_id)
    restored = catalog.get(restored_id)
    _require(protected is not None and restored is not None
             and protected.witness.term_sha256
             == restored.witness.term_sha256,
             "macro protected port lacks exact witness restoration")
    pkey: Phase5AttemptKey = (
        key.root, key.service_id, "expanded_exceptional", key.seam,
        key.atomic_variant_id, key.realization_ordinal,
    )
    orientation = (
        "m_in", "m_out", protected.witness.term_sha256,
        full_witness_class_id(protected.witness),
        "forward_exact_full_witness_lineage",
    )
    decorated = (
        _phase5_checkpoint_owner_counter(checkpoint),
        checkpoint.boundary_entries, checkpoint.goal_pairs,
        tuple(cast(Sequence[str], _field(
            trace, "checkpoint_remaining_resource_ids", (),
        ))),
        tuple(cast(Sequence[str], _field(
            trace, "checkpoint_used_resource_ids", (),
        ))),
        tuple(cast(Sequence[str], _field(
            trace, "remaining_suffix_operation_ids", (),
        ))),
    )
    semantic = (
        EXCEPTIONAL_ARM_ID, key.root.consumer_operation_id,
        key.root.chart_operation_id,
        tuple(row.normalized_key for row in committed),
        raw_required, raw_produced, required, produced,
        _phase5_side_class_counter(boundary_required),
        _phase5_side_class_counter(boundary_produced),
        orientation, formal_delta, decorated,
        zero_sides(boundary_required, boundary_produced),
    )
    literal_payload = (
        EXCEPTIONAL_ARM_ID, key.root.consumer_operation_id,
        key.root.chart_operation_id,
        tuple(row.literal_key for row in committed),
        raw_required, raw_produced, required, produced,
        _phase5_side_class_counter(boundary_required),
        _phase5_side_class_counter(boundary_produced),
        (protected_in_id, restored_id,
         _field(trace, "restoration_operation_id"), True),
        protected.witness.term_sha256,
        full_witness_class_id(protected.witness),
        formal_delta, *decorated,
        zero_sides(boundary_required, boundary_produced),
    )
    algebraic = (
        EXCEPTIONAL_ARM_ID, key.root.consumer_operation_id,
        key.root.chart_operation_id, required, produced,
        orientation, formal_delta,
    )
    alias = "known_k4_expanded" if next(
        row for row in domain.roots if row.key == key.root
    ).native else "not_alias"
    return {
        "key": pkey, "operations": committed, "semantic": semantic,
        "literal_payload": literal_payload, "algebraic": algebraic,
        "decorated": decorated, "alias": alias,
    }


def _phase5_presentation(value: object) -> dict[str, object]:
    operations = tuple(_phase5_committed(row) for row in cast(
        Sequence[object], _field(value, "operations", ()),
    ))
    _require(bool(operations), "macro presentation has no committed path")
    raw_effect: Counter[str] = Counter()
    for operation in operations:
        raw_effect.update(dict(_phase5_counter(
            operation.required, operation.produced,
        )))
    raw = _phase5_split(tuple(sorted((name, multiplicity)
                                     for name, multiplicity
                                     in raw_effect.items() if multiplicity)))
    boundary_terms = _phase5_causal_boundary(operations)
    reduced = _phase5_split(_phase5_counter(*boundary_terms))
    claimed_raw = (
        _freeze_semantic(_field(value, "raw_external_required_counter")),
        _freeze_semantic(_field(value, "raw_external_produced_counter")),
    )
    claimed_reduced = (
        _freeze_semantic(_field(value, "external_required_counter")),
        _freeze_semantic(_field(value, "external_produced_counter")),
    )
    _require(claimed_raw == raw and claimed_reduced == reduced,
             "macro exterior differs from its committed equations")
    boundary_classes = (
        _phase5_side_class_counter(boundary_terms[0]),
        _phase5_side_class_counter(boundary_terms[1]),
    )
    _require(boundary_classes == (
        _freeze_semantic(_field(
            value, "external_required_class_counter",
        )),
        _freeze_semantic(_field(
            value, "external_produced_class_counter",
        )),
    ), "macro class counters differ from its actual causal boundary")
    _require(bool(_field(value, "exact_729"))
             == zero_sides(*boundary_terms),
             "macro exactness differs from its causal boundary")
    protected_id = cast(str, _field(value, "protected_witness_id"))
    protected_class = cast(str, _field(
        value, "protected_witness_class_id",
    ))
    orientation = (
        "m_in", "m_out", protected_id, protected_class,
        "forward_exact_full_witness_lineage",
    )
    decorated = (
        _freeze_semantic(_field(value, "checkpoint_owner_counter")),
        _freeze_semantic(_field(value, "checkpoint_boundary_entries")),
        _freeze_semantic(_field(value, "checkpoint_goal_pairs")),
        _freeze_semantic(_field(
            value, "checkpoint_remaining_resource_ids",
        )),
        _freeze_semantic(_field(value, "checkpoint_used_resource_ids")),
        _freeze_semantic(_field(value, "remaining_suffix_operation_ids")),
    )
    formal_delta = cast(int, _field(value, "formal_port_delta"))
    semantic = (
        _field(value, "source_arm_id"),
        _field(value, "consumer_operation_id"),
        _field(value, "chart_operation_id"),
        tuple(row.normalized_key for row in operations),
        *raw, *reduced, *boundary_classes,
        orientation, formal_delta, decorated,
        bool(_field(value, "exact_729")),
    )
    literal_payload = (
        _field(value, "source_arm_id"),
        _field(value, "consumer_operation_id"),
        _field(value, "chart_operation_id"),
        tuple(row.literal_key for row in operations),
        *raw, *reduced, *boundary_classes,
        _freeze_semantic(_field(value, "protected_port_state")),
        protected_id, protected_class, formal_delta, *decorated,
        bool(_field(value, "exact_729")),
    )
    return {
        "object": value, "ordinal": cast(int, _field(value, "ordinal")),
        "preimages": tuple(sorted((
            _phase5_attempt_key(row) for row in cast(
                Sequence[object], _field(value, "preimage_keys", ()),
            )
        ), key=_phase5_attempt_sort_key)),
        "aliases": tuple(cast(Sequence[str], _field(
            value, "alias_classes", (),
        ))),
        "operations": operations, "semantic": semantic,
        "literal_payload": literal_payload,
        "algebraic": (
            _field(value, "source_arm_id"),
            _field(value, "consumer_operation_id"),
            _field(value, "chart_operation_id"), *reduced,
            orientation, formal_delta,
        ),
        "decorated": decorated,
    }


def _phase5_negate(
    entries: Sequence[tuple[int, int]],
) -> tuple[tuple[int, int], ...]:
    return tuple((index, -coefficient) for index, coefficient in entries)


def _phase5_presentation_difference(
    left: Sequence[_Phase5Committed],
    right: Sequence[_Phase5Committed],
) -> tuple[tuple[int, int], ...]:
    values: list[tuple[tuple[int, int], ...]] = []
    for operation in left:
        values.extend(row.entries for row in operation.produced)
        values.extend(_phase5_negate(row.entries)
                      for row in operation.required)
    for operation in right:
        values.extend(row.entries for row in operation.required)
        values.extend(_phase5_negate(row.entries)
                      for row in operation.produced)
    return add_sparse(*values)


def _phase5_operation_equation_key(
    value: _Phase5Committed,
) -> tuple[object, ...]:
    return (
        value.execution_id, value.operation_id, value.role,
        tuple(_witness_key(row) for row in value.required),
        tuple(_witness_key(row) for row in value.produced),
    )


def _phase5_cancel_common_operations(
    left: Sequence[_Phase5Committed], right: Sequence[_Phase5Committed],
) -> tuple[tuple[_Phase5Committed, ...], tuple[_Phase5Committed, ...]]:
    pending = list(right)
    left_residual = []
    for operation in left:
        key = _phase5_operation_equation_key(operation)
        index = next((i for i, other in enumerate(pending)
                      if _phase5_operation_equation_key(other) == key), None)
        if index is None:
            left_residual.append(operation)
        else:
            pending.pop(cast(int, index))
    return tuple(left_residual), tuple(pending)


def _phase5_residual_k4_factorization(
    left: Sequence[_Phase5Committed], right: Sequence[_Phase5Committed],
    *, domain: IndependentDomain,
) -> bool:
    """Recognize K4 only after literal common-context cancellation."""

    expanded_ids = {
        EXCEPTIONAL_ENTRANCE_OPERATION_ID,
        domain.handoff.expansion_operation.operation_id,
        NATIVE_CONSUMER_ID,
    }
    for first, second in ((left, right), (right, left)):
        first, second = _phase5_cancel_common_operations(first, second)
        if ({row.operation_id for row in first} != expanded_ids
                or len(first) != 3
                or len(second) != 1
                or not (
                    second[0].operation_id == K4_RELATION_ID
                    or domain.k4.relation_service_id is not None
                    and second[0].execution_id
                    == domain.k4.relation_service_id
                )):
            continue
        first_sides = _phase5_reduce_pairs(tuple(
            (row.required, row.produced) for row in first
        ))
        second_sides = _phase5_reduce_pairs(tuple(
            (row.required, row.produced) for row in second
        ))
        if (
            _phase5_counter(*first_sides)
            == _phase5_counter(domain.k4.required_terms,
                               domain.k4.produced_terms)
            and _phase5_counter(*second_sides)
            == _phase5_counter(domain.k4.required_terms,
                               domain.k4.produced_terms)
        ):
            return True
    return False


def _phase5_ambiguity_semantic(
    value: object,
) -> tuple[object, ...]:
    left = tuple(_phase5_committed(row) for row in cast(
        Sequence[object], _field(value, "left_operations", ()),
    ))
    right = tuple(_phase5_committed(row) for row in cast(
        Sequence[object], _field(value, "right_operations", ()),
    ))
    left_residual = tuple(_phase5_committed(row) for row in cast(
        Sequence[object], _field(value, "left_residual_operations", ()),
    ))
    right_residual = tuple(_phase5_committed(row) for row in cast(
        Sequence[object], _field(value, "right_residual_operations", ()),
    ))
    rebuilt_residual = _phase5_cancel_common_operations(left, right)
    _require(
        tuple(row.literal_key for row in left_residual)
        == tuple(row.literal_key for row in rebuilt_residual[0])
        and tuple(row.literal_key for row in right_residual)
        == tuple(row.literal_key for row in rebuilt_residual[1]),
        "ambiguity residual does not follow common-context cancellation",
    )
    difference = _phase5_presentation_difference(left, right)
    _require(
        _freeze_semantic(_field(value, "coefficient_difference"))
        == difference,
        "ambiguity coefficient difference was not replayed",
    )
    return (
        cast(int, _field(value, "left_presentation_ordinal")),
        cast(int, _field(value, "right_presentation_ordinal")),
        _freeze_semantic(_field(value, "external_required_counter")),
        _freeze_semantic(_field(value, "external_produced_counter")),
        tuple(row.literal_key for row in left),
        tuple(row.literal_key for row in right),
        tuple(row.literal_key for row in left_residual),
        tuple(row.literal_key for row in right_residual), difference,
        bool(_field(value, "decorated_interfaces_equal")),
        _field(value, "classification_basis"),
        _field(value, "classification"),
    )


def _phase5_side_difference(
    left: Sequence[TermWitness], right: Sequence[TermWitness],
) -> tuple[tuple[int, int], ...]:
    return add_sparse(
        *(row.entries for row in left),
        *(_phase5_negate(row.entries) for row in right),
    )


def _phase5_k4_difference(
    expanded_required: Sequence[TermWitness],
    expanded_produced: Sequence[TermWitness],
    collapsed_required: Sequence[TermWitness],
    collapsed_produced: Sequence[TermWitness],
) -> tuple[tuple[int, int], ...]:
    return add_sparse(
        *(row.entries for row in expanded_produced),
        *(_phase5_negate(row.entries) for row in expanded_required),
        *(row.entries for row in collapsed_required),
        *(_phase5_negate(row.entries) for row in collapsed_produced),
    )


def _phase5_side_class_counter(
    values: Sequence[TermWitness],
) -> tuple[tuple[str, int], ...]:
    return tuple(sorted(Counter(full_witness_class_id(row)
                                for row in values).items()))


def _phase5_expected_k4_control(
    key: AttemptKey, outcome: AttemptOutcome, *, domain: IndependentDomain,
) -> tuple[object, ...]:
    pair = outcome.paired_collapsed
    _require(pair is not None,
             "native expanded realization lacks its collapsed join")
    _require(_producer_root_key(_field(pair, "root")) == key.root
             and _field(pair, "service_id") == key.service_id
             and _field(pair, "seam") == f"collapsed:{key.seam}",
             "collapsed K4 join changed root, service, or seam")
    consumer = _phase5_root_effects(domain)[key.root.consumer_operation_id]
    expanded_required = cast(tuple[TermWitness, ...],
                             consumer["required_objects"])
    expanded_produced = cast(tuple[TermWitness, ...],
                             consumer["produced_objects"])
    relation = next((
        row for row in domain.services.services
        if row.service_id == domain.k4.relation_service_id
    ), None)
    if relation is None:
        collapsed_required = domain.k4.required_terms
        collapsed_produced = domain.k4.produced_terms
    else:
        collapsed_required = tuple(sorted(_phase5_terms(
            relation, "required_terms",
        ), key=_witness_key))
        collapsed_produced = tuple(sorted(_phase5_terms(
            relation, "produced_terms",
        ), key=_witness_key))
    service_operation_id = None
    service_required: tuple[TermWitness, ...] = ()
    service_produced: tuple[TermWitness, ...] = ()
    if key.service_id is not None:
        services = {row.service_id: row for row in domain.services.services}
        _require(key.service_id in services,
                 "K4 join names no inherited service")
        service = services[key.service_id]
        service_operation_id = _phase5_operation_id(service)
        service_required = _phase5_terms(service, "required_terms")
        service_produced = _phase5_terms(service, "produced_terms")
        expanded_required, expanded_produced = _phase5_literal_pairs((
            (expanded_required, expanded_produced),
            (service_required, service_produced),
        ))
        collapsed_required, collapsed_produced = _phase5_literal_pairs((
            (collapsed_required, collapsed_produced),
            (service_required, service_produced),
        ))
    required_difference = _phase5_side_difference(
        expanded_required, collapsed_required,
    )
    produced_difference = _phase5_side_difference(
        expanded_produced, collapsed_produced,
    )
    coefficient_difference = _phase5_k4_difference(
        expanded_required, expanded_produced,
        collapsed_required, collapsed_produced,
    )
    literal_equal = (
        Counter(row.term_sha256 for row in expanded_required)
        == Counter(row.term_sha256 for row in collapsed_required)
        and Counter(row.term_sha256 for row in expanded_produced)
        == Counter(row.term_sha256 for row in collapsed_produced)
    )
    gauge_equal = (
        _phase5_side_class_counter(expanded_required)
        == _phase5_side_class_counter(collapsed_required)
        and _phase5_side_class_counter(expanded_produced)
        == _phase5_side_class_counter(collapsed_produced)
    )
    pkey: Phase5AttemptKey = (
        key.root, key.service_id, "expanded_exceptional", key.seam,
        key.atomic_variant_id, key.realization_ordinal,
    )
    return (
        pkey,
        (
            EXCEPTIONAL_ENTRANCE_OPERATION_ID,
            domain.handoff.expansion_operation.operation_id,
            key.root.consumer_operation_id,
        ),
        K4_RELATION_ID, key.service_id, service_operation_id,
        tuple(_witness_key(row) for row in service_required),
        tuple(_witness_key(row) for row in service_produced),
        tuple(_witness_key(row) for row in expanded_required),
        tuple(_witness_key(row) for row in expanded_produced),
        tuple(_witness_key(row) for row in collapsed_required),
        tuple(_witness_key(row) for row in collapsed_produced),
        literal_equal, gauge_equal, required_difference,
        produced_difference, coefficient_difference,
        _trace_semantic(outcome.trace),
        _failure_semantic(outcome.failure_class),
        _failure_semantic(_field(pair, "failure_class")),
        bool(_field(pair, "original_protected_m_untouched")),
        bool(_field(pair, "coordinate_success")),
        "known_k4_whiskering_or_absorption",
        # The operational join is retained independently of its algebraic
        # projection whenever the enriched record exposes it.
        _phase5_collapsed_outcome_semantic(pair),
    )


def _phase5_collapsed_outcome_semantic(value: object) -> tuple[object, ...]:
    original_seam = _field(value, "original_seam")
    if original_seam is None:
        seam = cast(str, _field(value, "seam"))
        original_seam = (seam.removeprefix("collapsed:")
                         if seam.startswith("collapsed:") else seam)
    return (
        _paired_semantic(value), original_seam,
        _freeze_semantic(_field(value, "trace", ())),
    )


def _phase5_k4_control_semantic(value: object) -> tuple[object, ...]:
    service_required = _phase5_terms(value, "service_required_terms")
    service_produced = _phase5_terms(value, "service_produced_terms")
    expanded_required = _phase5_terms(value, "expanded_required_terms")
    expanded_produced = _phase5_terms(value, "expanded_produced_terms")
    collapsed_required = _phase5_terms(value, "collapsed_required_terms")
    collapsed_produced = _phase5_terms(value, "collapsed_produced_terms")
    required_difference = _phase5_side_difference(
        expanded_required, collapsed_required,
    )
    produced_difference = _phase5_side_difference(
        expanded_produced, collapsed_produced,
    )
    difference = _phase5_k4_difference(
        expanded_required, expanded_produced,
        collapsed_required, collapsed_produced,
    )
    _require(
        _freeze_semantic(_field(value, "required_boundary_difference"))
        == required_difference
        and _freeze_semantic(_field(value, "produced_boundary_difference"))
        == produced_difference
        and _freeze_semantic(_field(value, "coefficient_difference"))
        == difference,
        "paired K4 control changed its literal boundary difference",
    )
    operational = _field(value, "collapsed_outcome")
    if operational is None:
        operational = _field(value, "paired_collapsed_outcome")
    return (
        _phase5_attempt_key(_field(value, "attempt_key")),
        tuple(cast(Sequence[str], _field(
            value, "expanded_operation_ids", (),
        ))),
        _field(value, "collapsed_operation_id"),
        _field(value, "service_id"),
        _field(value, "service_operation_id"),
        tuple(_witness_key(row) for row in service_required),
        tuple(_witness_key(row) for row in service_produced),
        tuple(_witness_key(row) for row in expanded_required),
        tuple(_witness_key(row) for row in expanded_produced),
        tuple(_witness_key(row) for row in collapsed_required),
        tuple(_witness_key(row) for row in collapsed_produced),
        bool(_field(value, "literal_exterior_equal")),
        bool(_field(value, "harmless_gauge_exterior_equal")),
        required_difference, produced_difference, difference,
        _trace_semantic(_field(value, "expanded_trace")),
        _failure_semantic(_field(value, "expanded_failure_class")),
        _failure_semantic(_field(value, "collapsed_failure_class")),
        bool(_field(value, "collapsed_original_m_untouched")),
        bool(_field(value, "collapsed_coordinate_success")),
        _field(value, "classification"),
        (None if operational is None
         else _phase5_collapsed_outcome_semantic(operational)),
    )


def _check_phase5_macro_atlas(
    macro: object, *, domain: IndependentDomain, seams: CheckedSeamAtlas,
    expected_outcomes: Mapping[AttemptKey, AttemptOutcome],
) -> tuple[int, int, int, int]:
    eligible = tuple(
        _phase5_seed(key, outcome, domain=domain, seams=seams)
        for key, outcome in expected_outcomes.items()
        if outcome.exact_witness_restored
        and outcome.directed_lineage_valid
        and outcome.trace is not None
        and outcome.checkpoint_state is not None
    )
    groups: dict[tuple[object, ...], list[dict[str, object]]] = defaultdict(list)
    for seed in eligible:
        groups[cast(tuple[object, ...], seed["semantic"])].append(seed)
    expected_presentations = []
    for ordinal, semantic in enumerate(sorted(groups, key=repr)):
        seeds = groups[semantic]
        expected_presentations.append({
            "ordinal": ordinal,
            "semantic": semantic,
            "preimages": tuple(sorted((cast(Phase5AttemptKey, row["key"])
                                        for row in seeds),
                                       key=_phase5_attempt_sort_key)),
            "aliases": tuple(sorted({cast(str, row["alias"])
                                      for row in seeds})),
            "literal_payloads": {row["literal_payload"] for row in seeds},
            "algebraic": seeds[0]["algebraic"],
            "decorated": seeds[0]["decorated"],
        })
    actual_values = tuple(cast(Sequence[object], _field(
        macro, "presentations", (),
    )))
    actual = tuple(_phase5_presentation(row) for row in actual_values)
    _require(cast(int, _field(macro, "eligible_outcome_count"))
             == len(eligible),
             "macro eligibility count differs from exact replay")
    _require(len(actual) == len(expected_presentations)
             and tuple(cast(int, row["ordinal"]) for row in actual)
             == tuple(range(len(actual))),
             "macro deduplication changed its canonical ordinal set")
    for observed, expected in zip(actual, expected_presentations, strict=True):
        _require(
            observed["semantic"] == expected["semantic"]
            and observed["preimages"] == expected["preimages"]
            and observed["aliases"] == expected["aliases"]
            and observed["literal_payload"] in expected["literal_payloads"],
            "macro presentation differs from exact committed replay",
        )

    by_algebraic: dict[tuple[object, ...], list[dict[str, object]]] = \
        defaultdict(list)
    for row in actual:
        by_algebraic[cast(tuple[object, ...], row["algebraic"])].append(row)
    expected_ambiguities = []
    for rows in by_algebraic.values():
        for left, right in combinations(sorted(
            rows, key=lambda row: cast(int, row["ordinal"]),
        ), 2):
            left_ops = cast(tuple[_Phase5Committed, ...], left["operations"])
            right_ops = cast(tuple[_Phase5Committed, ...], right["operations"])
            left_residual, right_residual = \
                _phase5_cancel_common_operations(left_ops, right_ops)
            difference = _phase5_presentation_difference(left_ops, right_ops)
            _require(not difference,
                     "equal-exterior committed paths differ in 729 coordinates")
            decorated_equal = left["decorated"] == right["decorated"]
            if _phase5_residual_k4_factorization(
                left_ops, right_ops, domain=domain,
            ):
                basis = "raw_k4_cell"
                classification = "known_k4_whiskering_or_absorption"
            elif not left_residual and not right_residual:
                basis = "common_context_reordering"
                classification = "same_tensor_new_typed_presentation"
            elif decorated_equal:
                basis = "decorated_interface_equal"
                classification = "same_tensor_new_typed_presentation"
            else:
                basis = "unregistered_residual"
                classification = "new_external_normal_form_candidate"
            expected_ambiguities.append((
                left["ordinal"], right["ordinal"],
                cast(tuple[object, ...], left["algebraic"])[3],
                cast(tuple[object, ...], left["algebraic"])[4],
                tuple(row.literal_key for row in left_ops),
                tuple(row.literal_key for row in right_ops),
                tuple(row.literal_key for row in left_residual),
                tuple(row.literal_key for row in right_residual), difference,
                decorated_equal, basis, classification,
            ))
    ambiguity_values = tuple(cast(Sequence[object], _field(
        macro, "ambiguities", _field(macro, "ambiguity_differences", ()),
    )))
    actual_ambiguities = tuple(_phase5_ambiguity_semantic(row)
                               for row in ambiguity_values)
    _require(Counter(actual_ambiguities) == Counter(expected_ambiguities),
             "macro ambiguity set or residual classification differs")

    native = tuple((key, outcome) for key, outcome
                   in expected_outcomes.items()
                   if next(row for row in domain.roots
                           if row.key == key.root).native)
    expected_controls = tuple(_phase5_expected_k4_control(
        key, outcome, domain=domain,
    ) for key, outcome in native)
    control_values = tuple(cast(Sequence[object], _field(
        macro, "paired_k4_controls", (),
    )))
    actual_controls = tuple(_phase5_k4_control_semantic(row)
                            for row in control_values)
    _require(all(row[-1] is not None for row in actual_controls)
             and Counter(actual_controls) == Counter(expected_controls),
             "paired K4 controls or operational joins differ from replay")
    return (len(eligible), len(actual), len(actual_ambiguities),
            len(actual_controls))


def check_phase5_atlas(
    atlas: object, *, domain: IndependentDomain, seams: CheckedSeamAtlas,
    expected_outcomes: Mapping[AttemptKey, AttemptOutcome],
) -> CheckedPhase5Atlas:
    """Independently replay the global complement and committed macro atlases."""

    effect_rows, strict, relative = _check_phase5_effect_census(
        _field(atlas, "global_effect_census"), domain=domain, seams=seams,
    )
    eligible, presentations, ambiguities, controls = \
        _check_phase5_macro_atlas(
            _field(atlas, "macro_atlas"), domain=domain, seams=seams,
            expected_outcomes=expected_outcomes,
        )
    return CheckedPhase5Atlas(
        effect_rows, strict, relative, eligible, presentations,
        ambiguities, controls,
    )


def check_plan25_atlases(
    seams: object, attempts: object, phase5: object | None = None, *,
    domain: IndependentDomain | None = None,
) -> dict[str, object]:
    """Direct coordinator seam: raw replay, semantic comparison, decision."""

    raw = reconstruct_live_domain() if domain is None else domain
    checked_seams = check_seam_atlas(seams, domain=raw)
    expected_outcomes = reconstruct_attempt_outcomes(raw, checked_seams)
    checked_attempts = check_attempt_atlas(
        attempts, expected_outcomes=expected_outcomes,
    )
    result: dict[str, object] = {
        "domain": raw.summary(),
        "seams": {
            "root_count": checked_seams.root_count,
            "control_count": checked_seams.control_count,
            "reached_seam_count": checked_seams.reached_seam_count,
            "included_pair_count": checked_seams.included_pair_count,
            "included_count_histogram": dict(
                checked_seams.included_count_histogram
            ),
        },
        "attempt_count": checked_attempts.attempt_count,
        "frontier_count": len(checked_attempts.frontier),
        "complete": checked_attempts.complete,
        "decision": checked_attempts.decision,
    }
    if phase5 is not None:
        checked_phase5 = check_phase5_atlas(
            phase5, domain=raw, seams=checked_seams,
            expected_outcomes=expected_outcomes,
        )
        result["phase5"] = {
            "effect_row_count": checked_phase5.effect_row_count,
            "strict_complement_count": checked_phase5.strict_complement_count,
            "relative_complement_count": (
                checked_phase5.relative_complement_count
            ),
            "eligible_outcome_count": checked_phase5.eligible_outcome_count,
            "presentation_count": checked_phase5.presentation_count,
            "ambiguity_count": checked_phase5.ambiguity_count,
            "paired_k4_control_count": (
                checked_phase5.paired_k4_control_count
            ),
        }
    return result


__all__ = [
    "AttemptKey", "AttemptOutcome", "CheckedAttemptAtlas", "CheckedPhase5Atlas",
    "CheckedSeamAtlas",
    "EXCEPTIONAL_ARM_ID", "EXCEPTIONAL_ENTRANCE_OPERATION_ID",
    "FailureCharge", "IndependentDomain", "IndependentPartition",
    "IndependentRoot", "IndependentSeam", "K4_RELATION_ID",
    "NATIVE_CONSUMER_ID", "NO_PROTECTED_OUTPUT_CONSUMER_ID",
    "PLAN25_MODES", "PROTECTED_M_COLUMN", "PROTECTED_M_OWNER",
    "PROTECTED_M_WITNESS_ID", "Plan25ApolyCheckError", "RootKey",
    "PairedCollapsedOutcome", "SeamKey", "WRONG_WITNESS_CONSUMER_ID",
    "check_attempt_atlas", "check_phase5_atlas",
    "check_plan25_atlases", "check_seam_atlas",
    "effect_partition_summary", "reconstruct_canonical_seam_states",
    "reconstruct_domain", "reconstruct_effect_partitions",
    "reconstruct_live_domain", "select_plan26_decision", "typed_frontier",
]
