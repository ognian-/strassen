#!/usr/bin/env python3
"""Complete identity-plus-one-connector atlas for literal Plan-26 suppliers.

This module deliberately works on exact ``TermWitness`` populations.  It is
the finite demand compiler between the signing census and the occurrence
replayer: no factor-gauge, TermKey, support, or aggregate-effect match is
accepted here.  The complete service product is retained as a replayable
partition while only source-ready dependency DAGs are expanded into joins.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from itertools import product
from typing import Iterable, Mapping, Sequence

from plan17_records import TermWitness, term_sum
from u3_anchor import fixed_anchor
from u3_branch import stable_digest


IDENTITY_CONNECTOR_ID = "identity"
MAX_PREFIX_PEAK_WEIGHT = 32


class Plan26ConnectorError(ValueError):
    """The exact companion demand or its finite service partition changed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan26ConnectorError(message)


def _valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _identifier(value: object, *names: str) -> str:
    for name in names:
        identifier = getattr(value, name, None)
        if _valid_id(identifier):
            return str(identifier)
    raise Plan26ConnectorError(f"{type(value).__name__} has no stable identity")


def _operation(value: object) -> object:
    return getattr(value, "operation", value)


def _terms(value: object, name: str) -> tuple[TermWitness, ...]:
    rows = tuple(getattr(_operation(value), name, ()))
    _require(all(type(row) is TermWitness for row in rows),
             f"{name} lost its complete term witnesses")
    return rows


def _witness_key(value: TermWitness) -> tuple[object, ...]:
    return value.term_key, value.term_sha256


def _canonical_terms(values: Iterable[TermWitness]) -> tuple[TermWitness, ...]:
    return tuple(sorted(values, key=_witness_key))


def _counter(values: Iterable[TermWitness]) -> tuple[tuple[str, int], ...]:
    return tuple(sorted(Counter(row.term_sha256 for row in values).items()))


def _consume_exact(
    available: Sequence[TermWitness], required: Sequence[TermWitness],
) -> tuple[tuple[TermWitness, ...] | None, tuple[TermWitness, ...]]:
    """Consume distinct literal occurrences, preserving multiplicity."""

    pending = list(available)
    missing = []
    for wanted in required:
        index = next((i for i, actual in enumerate(pending)
                      if actual == wanted), None)
        if index is None:
            missing.append(wanted)
        else:
            pending.pop(index)
    if missing:
        return None, _canonical_terms(missing)
    return _canonical_terms(pending), ()


def _apply_terms(
    available: Sequence[TermWitness], operation: object,
) -> tuple[tuple[TermWitness, ...] | None, tuple[TermWitness, ...], int]:
    required = _terms(operation, "required_terms")
    produced = _terms(operation, "produced_terms")
    _require(term_sum(required) == term_sum(produced),
             "connector/atom operation is not an exact 729-cell equality")
    remaining, missing = _consume_exact(available, required)
    if remaining is None:
        return None, missing, len(available)
    frontier = len(remaining) + len(produced)
    if frontier > MAX_PREFIX_PEAK_WEIGHT:
        return None, (), frontier
    return _canonical_terms((*remaining, *produced)), (), frontier


def _source_terms(handoff: object) -> tuple[TermWitness, ...]:
    rows = tuple(getattr(handoff, "source_occurrences", ()))
    if rows:
        return _canonical_terms(getattr(row, "witness") for row in rows)
    snapshot = getattr(handoff, "source_snapshot", None)
    if snapshot is not None:
        rows = tuple(getattr(snapshot, "live_occurrences", ()))
        if rows:
            return _canonical_terms(getattr(row, "witness") for row in rows)
    bindings = tuple(getattr(handoff, "source_owner_bindings", ()))
    _require(bool(bindings), "Plan-26 handoff has no literal source population")
    return _canonical_terms(getattr(row, "witness") for row in bindings)


def _services(handoff: object) -> tuple[object, ...]:
    candidates = getattr(handoff, "services", ())
    if hasattr(candidates, "services"):
        candidates = getattr(candidates, "services")
    if not candidates:
        shelf = getattr(handoff, "service_shelf", ())
        candidates = getattr(shelf, "services", shelf)
    rows = tuple(candidates)
    result = tuple(sorted(rows, key=lambda row: _identifier(row, "service_id")))
    _require(len({_identifier(row, "service_id") for row in result})
             == len(result), "inherited service shelf repeats an identity")
    return result


def _relations(shell: object) -> tuple[object, ...]:
    rows = tuple(getattr(shell, "exact_toward_target", ()))
    if not rows:
        rows = tuple(
            row for row in getattr(shell, "signed_relations", ())
            if getattr(row, "orientation", None) == "toward_target"
            and getattr(row, "match_disposition", None)
            == "exact_full_witness"
            and getattr(row, "exact_zero", False)
        )
    return tuple(sorted(rows, key=lambda row: _identifier(
        row, "relation_id", "candidate_id", "signed_relation_id",
    )))


def _target(handoff: object) -> TermWitness:
    value = getattr(handoff, "target_witness", None)
    _require(type(value) is TermWitness, "handoff lost literal d602 target")
    return value


def _collapsed_operation(handoff: object) -> object:
    value = getattr(handoff, "collapsed_operation", None)
    _require(value is not None, "handoff lost collapsed K4 operation")
    return value


def _r2(handoff: object) -> TermWitness:
    target = _target(handoff)
    rows = list(_terms(_collapsed_operation(handoff), "required_terms"))
    index = next((i for i, row in enumerate(rows) if row == target), None)
    _require(index is not None and len(rows) == 2,
             "collapsed K4 no longer has literal d602 plus one R2 input")
    rows.pop(index)
    return rows[0]


def _protected_witness(handoff: object) -> TermWitness | None:
    value = getattr(handoff, "protected_m_witness", None)
    if type(value) is TermWitness:
        return value
    identifier = getattr(handoff, "protected_m_witness_id", None)
    if _valid_id(identifier):
        return next((row for row in _source_terms(handoff)
                     if row.term_sha256 == identifier), None)
    return None


def _downstream_witness_ids(handoff: object) -> frozenset[str]:
    operations = [
        *tuple(getattr(handoff, "chart_operations", ())),
        getattr(handoff, "fixed_repair", None),
    ]
    result = set()
    for operation in operations:
        if operation is not None:
            result.update(row.term_sha256
                          for row in _terms(operation, "produced_terms"))
    result.update(row.term_sha256
                  for row in _terms(_collapsed_operation(handoff),
                                    "produced_terms"))
    return frozenset(result)


@dataclass(frozen=True, slots=True)
class CompanionDemand:
    relation_id: str
    required_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    produced_terms: tuple[TermWitness, ...] = field(compare=False, repr=False)
    missing_companions: tuple[TermWitness, ...] = field(compare=False, repr=False)
    cooutputs: tuple[TermWitness, ...] = field(compare=False, repr=False)
    target_witness_id: str
    target_multiplicity: int
    r2_witness_id: str
    r2_initially_live: bool
    demand_id: str

    @classmethod
    def create(
        cls, relation: object, *, source: Sequence[TermWitness],
        target: TermWitness, r2: TermWitness,
    ) -> "CompanionDemand":
        relation_id = _identifier(
            relation, "relation_id", "candidate_id", "signed_relation_id",
        )
        required = _canonical_terms(_terms(relation, "required_terms"))
        produced = _canonical_terms(_terms(relation, "produced_terms"))
        target_count = sum(row == target for row in produced)
        remaining, missing = _consume_exact(source, required)
        cooutputs = _canonical_terms(row for row in produced if row != target)
        payload = {
            "schema": "plan26_companion_demand_v1",
            "relation_id": relation_id,
            "required": [row.term_sha256 for row in required],
            "produced": [row.term_sha256 for row in produced],
            "missing": [row.term_sha256 for row in missing],
            "cooutputs": [row.term_sha256 for row in cooutputs],
            "target_witness_id": target.term_sha256,
            "target_multiplicity": target_count,
            "r2_witness_id": r2.term_sha256,
            "r2_initially_live": any(row == r2 for row in source),
        }
        return cls(
            relation_id, required, produced, missing, cooutputs,
            target.term_sha256, target_count, r2.term_sha256,
            any(row == r2 for row in source), stable_digest(payload),
        )

    def to_data(self) -> dict[str, object]:
        return {
            "relation_id": self.relation_id,
            "required_counter": [list(row) for row in _counter(self.required_terms)],
            "produced_counter": [list(row) for row in _counter(self.produced_terms)],
            "missing_companion_counter": [list(row) for row in _counter(
                self.missing_companions
            )],
            "cooutput_counter": [list(row) for row in _counter(self.cooutputs)],
            "target_witness_id": self.target_witness_id,
            "target_multiplicity": self.target_multiplicity,
            "r2_witness_id": self.r2_witness_id,
            "r2_initially_live": self.r2_initially_live,
            "demand_id": self.demand_id,
        }


@dataclass(frozen=True, slots=True)
class ConnectorJoin:
    relation_id: str
    connector_service_id: str | None
    order: tuple[str, ...]
    connector: object | None = field(compare=False, repr=False)
    relation: object = field(compare=False, repr=False)
    contribution: tuple[str, ...]
    checkpoint_counter: tuple[tuple[str, int], ...]
    peak_weight: int
    join_id: str

    @classmethod
    def create(
        cls, *, relation: object, connector: object | None,
        order: tuple[str, ...], contribution: Sequence[str],
        checkpoint: Sequence[TermWitness], peak_weight: int,
    ) -> "ConnectorJoin":
        relation_id = _identifier(
            relation, "relation_id", "candidate_id", "signed_relation_id",
        )
        service_id = None if connector is None else _identifier(
            connector, "service_id",
        )
        contribution_tuple = tuple(sorted(set(contribution)))
        checkpoint_counter = _counter(checkpoint)
        payload = {
            "schema": "plan26_connector_join_v1",
            "relation_id": relation_id,
            "connector_service_id": service_id,
            "order": list(order), "contribution": list(contribution_tuple),
            "checkpoint_counter": [list(row) for row in checkpoint_counter],
            "peak_weight": peak_weight,
        }
        return cls(
            relation_id, service_id, order, connector, relation,
            contribution_tuple, checkpoint_counter, peak_weight,
            stable_digest(payload),
        )

    def to_data(self) -> dict[str, object]:
        return {
            "relation_id": self.relation_id,
            "connector_service_id": self.connector_service_id,
            "order": list(self.order), "contribution": list(self.contribution),
            "checkpoint_counter": [list(row) for row in self.checkpoint_counter],
            "peak_weight": self.peak_weight, "join_id": self.join_id,
        }


@dataclass(frozen=True, slots=True)
class ConnectorCoverage:
    relation_id: str
    identity_disposition: str
    default_exclusion_reason: str
    dynamic_excluded_service_ids_by_reason: tuple[
        tuple[str, tuple[str, ...]], ...
    ]
    join_ids: tuple[str, ...]

    @property
    def excluded_service_count(self) -> int:
        return sum(
            len(ids) for _reason, ids
            in self.dynamic_excluded_service_ids_by_reason
        )

    def to_data(self) -> dict[str, object]:
        return {
            "relation_id": self.relation_id,
            "identity_disposition": self.identity_disposition,
            "default_exclusion_reason": self.default_exclusion_reason,
            "dynamic_excluded_service_ids_by_reason": {
                reason: list(ids)
                for reason, ids in self.dynamic_excluded_service_ids_by_reason
            },
            "join_ids": list(self.join_ids),
        }


@dataclass(frozen=True, slots=True)
class AtomicPairAudit:
    relation_id: str
    service_id: str
    cancellation_counter: tuple[tuple[str, str, int], ...]
    external_required_counter: tuple[tuple[str, int], ...]
    external_produced_counter: tuple[tuple[str, int], ...]
    disposition: str
    audit_id: str

    @classmethod
    def create(
        cls, *, relation_id: str, service_id: str,
        cancellation_counter: Sequence[tuple[str, str, int]],
        external_required: Sequence[TermWitness],
        external_produced: Sequence[TermWitness], disposition: str,
    ) -> "AtomicPairAudit":
        cancellation = tuple(sorted(cancellation_counter))
        required_counter = _counter(external_required)
        produced_counter = _counter(external_produced)
        values = {
            "relation_id": relation_id, "service_id": service_id,
            "cancellation_counter": [list(row) for row in cancellation],
            "external_required_counter": [list(row)
                                           for row in required_counter],
            "external_produced_counter": [list(row)
                                           for row in produced_counter],
            "disposition": disposition,
        }
        return cls(
            relation_id, service_id, cancellation, required_counter,
            produced_counter, disposition, stable_digest({
                "schema": "plan26_atomic_pair_audit_v1", **values,
            }),
        )

    def to_data(self) -> dict[str, object]:
        return {
            "relation_id": self.relation_id, "service_id": self.service_id,
            "cancellation_counter": [list(row)
                                      for row in self.cancellation_counter],
            "external_required_counter": [list(row)
                                           for row in self.external_required_counter],
            "external_produced_counter": [list(row)
                                           for row in self.external_produced_counter],
            "disposition": self.disposition, "audit_id": self.audit_id,
        }


@dataclass(frozen=True, slots=True)
class ConnectorAtlas:
    demands: tuple[CompanionDemand, ...]
    joins: tuple[ConnectorJoin, ...]
    coverage: tuple[ConnectorCoverage, ...]
    service_ids: tuple[str, ...]
    static_excluded_service_ids_by_reason: tuple[
        tuple[str, tuple[str, ...]], ...
    ]
    service_count: int
    logical_row_count: int
    exclusion_counts: tuple[tuple[str, int], ...]
    atomic_variant_audits: tuple[AtomicPairAudit, ...]
    atomic_eligible_service_count: int
    atomic_globally_ineligible_service_count: int
    atomic_seam_pair_count: int
    atomic_default_no_seam_pair_count: int
    atomic_viable_variant_count: int
    complete: bool
    atlas_id: str

    @property
    def source_ready_count(self) -> int:
        return len(self.joins)

    def to_data(self, *, include_joins: bool = True) -> dict[str, object]:
        return {
            "schema": "plan26_connector_atlas_v1",
            "complete": self.complete,
            "service_count": self.service_count,
            "service_ids": list(self.service_ids),
            "static_excluded_service_ids_by_reason": {
                reason: list(ids)
                for reason, ids in self.static_excluded_service_ids_by_reason
            },
            "logical_row_count": self.logical_row_count,
            "source_ready_count": self.source_ready_count,
            "exclusion_counts": dict(self.exclusion_counts),
            "atomic_variant_audit_count": len(self.atomic_variant_audits),
            "atomic_eligible_service_count": self.atomic_eligible_service_count,
            "atomic_globally_ineligible_service_count": (
                self.atomic_globally_ineligible_service_count
            ),
            "atomic_seam_pair_count": self.atomic_seam_pair_count,
            "atomic_default_no_seam_pair_count": (
                self.atomic_default_no_seam_pair_count
            ),
            "atomic_viable_variant_count": self.atomic_viable_variant_count,
            "atomic_variant_audits": ([row.to_data()
                                       for row in self.atomic_variant_audits]
                                      if include_joins else []),
            "demands": [row.to_data() for row in self.demands],
            "coverage": [row.to_data() for row in self.coverage],
            "joins": ([row.to_data() for row in self.joins]
                      if include_joins else []),
            "atlas_id": self.atlas_id,
        }


def _first_static_service_failure(
    service: object, *, source: Sequence[TermWitness], handoff: object,
) -> str | None:
    operation = _operation(service)
    required = _terms(operation, "required_terms")
    produced = _terms(operation, "produced_terms")
    if term_sum(required) != term_sum(produced):
        return "open_tensor_relation"
    protected = _protected_witness(handoff)
    if protected is not None and any(row == protected for row in required):
        return "consumes_protected_m"
    anchor_columns = set(fixed_anchor().indices)
    sealed_anchor = tuple(row for row in source
                          if row.column in anchor_columns)
    if any(row in sealed_anchor for row in required):
        return "consumes_sealed_anchor"
    source_ids = {row.term_sha256 for row in source}
    downstream = _downstream_witness_ids(handoff) - source_ids
    if any(row.term_sha256 in downstream for row in required):
        return "circular_downstream_dependency"
    return None


def _checkpoint_failure(
    values: Sequence[TermWitness], *, target: TermWitness,
) -> str | None:
    literal = sum(row == target for row in values)
    if literal != 1:
        return "literal_target_multiplicity"
    occupants = tuple(row for row in values if row.column == target.column)
    if occupants != (target,):
        return "early_target_column_collision"
    return None


def _attempt_identity(
    relation: object, *, source: Sequence[TermWitness], target: TermWitness,
) -> tuple[ConnectorJoin | None, str]:
    post, missing, peak = _apply_terms(source, relation)
    if post is None:
        return None, ("positive_expansion_frontier" if not missing
                      else "atom_required_multiset_absent")
    return ConnectorJoin.create(
        relation=relation, connector=None, order=("atom",),
        contribution=(), checkpoint=post, peak_weight=peak,
    ), "ready"


def _attempt_service_orders(
    relation: object, service: object, *, source: Sequence[TermWitness],
    target: TermWitness, r2: TermWitness, handoff: object,
    static_failure: str | None | object = ...,
) -> tuple[tuple[ConnectorJoin, ...], str]:
    static = (_first_static_service_failure(
        service, source=source, handoff=handoff,
    ) if static_failure is ... else static_failure)
    if static is not None:
        return (), static
    relation_required = _terms(relation, "required_terms")
    _unused, initially_missing = _consume_exact(source, relation_required)
    baseline_r2 = (
        sum(row == r2 for row in source)
        - min(sum(row == r2 for row in source),
              sum(row == r2 for row in relation_required))
        + sum(row == r2 for row in _terms(relation, "produced_terms"))
    )
    results = []
    failures = []

    # C -> G: the connector may fill one or several exact companions and/or
    # leave R2 ready for the downstream collapsed face.
    after_c, missing_c, peak_c = _apply_terms(source, service)
    if after_c is None:
        failures.append("connector_required_multiset_absent" if missing_c
                        else "positive_expansion_frontier")
    else:
        after_g, missing_g, peak_g = _apply_terms(after_c, relation)
        if after_g is None:
            failures.append("atom_required_multiset_absent_after_connector"
                            if missing_g else "positive_expansion_frontier")
        else:
            contribution = []
            service_produced = _terms(service, "produced_terms")
            if any(row in initially_missing for row in service_produced):
                contribution.append("companion")
            if sum(row == r2 for row in after_g) > baseline_r2:
                contribution.append("R2")
            if not contribution:
                failures.append("cannot_supply_measured_demand")
            else:
                results.append(ConnectorJoin.create(
                    relation=relation, connector=service,
                    order=("connector", "atom"),
                    contribution=contribution, checkpoint=after_g,
                    peak_weight=max(peak_c, peak_g),
                ))

    # G -> C: useful only when the connector turns an atom exterior into the
    # exact R2 demand without consuming the committed target.
    after_g0, missing_g0, peak_g0 = _apply_terms(source, relation)
    if after_g0 is not None:
        after_c0, missing_c0, peak_c0 = _apply_terms(after_g0, service)
        if after_c0 is None:
            failures.append("connector_required_multiset_absent_after_atom"
                            if missing_c0 else "positive_expansion_frontier")
        else:
            r2_before = any(row == r2 for row in after_g0)
            r2_after = any(row == r2 for row in after_c0)
            if r2_before or not r2_after:
                failures.append("cannot_supply_measured_demand")
            else:
                results.append(ConnectorJoin.create(
                    relation=relation, connector=service,
                    order=("atom", "connector"), contribution=("R2",),
                    checkpoint=after_c0,
                    peak_weight=max(peak_g0, peak_c0),
                ))
    elif missing_g0:
        failures.append("atom_required_multiset_absent")

    if results:
        unique = {row.join_id: row for row in results}
        return tuple(sorted(unique.values(), key=lambda row: row.join_id)), "ready"
    priority = (
        "consumes_protected_m", "consumes_sealed_anchor",
        "circular_downstream_dependency", "open_tensor_relation",
        "connector_consumes_materialized_target",
        "early_target_column_collision", "literal_target_multiplicity",
        "positive_expansion_frontier", "cannot_supply_measured_demand",
        "connector_required_multiset_absent",
        "atom_required_multiset_absent_after_connector",
        "connector_required_multiset_absent_after_atom",
        "atom_required_multiset_absent",
    )
    return (), next((row for row in priority if row in failures),
                    failures[0] if failures else "no_legal_causal_order")


def _atomic_pair_audits(
    relation: object, service: object, *, source: Sequence[TermWitness],
    target: TermWitness, r2: TermWitness,
    protected: TermWitness | None = None,
    sealed_anchor: Sequence[TermWitness] = (),
) -> tuple[AtomicPairAudit, ...]:
    """Classify every nonempty exact G/C cancellation-count presentation.

    Equal witnesses cancel only across an output/input seam.  Occurrence
    permutations of repeated equal witnesses give the same count variant;
    all count vectors are retained because a maximal cancellation can erase
    the protected target while a nonmaximal presentation remains legal.
    """

    relation_id = _identifier(
        relation, "relation_id", "candidate_id", "signed_relation_id",
    )
    service_id = _identifier(service, "service_id")
    gr = Counter(_terms(relation, "required_terms"))
    gp = Counter(_terms(relation, "produced_terms"))
    cr = Counter(_terms(service, "required_terms"))
    cp = Counter(_terms(service, "produced_terms"))
    source_counter = Counter(source)
    seam_rows = tuple(sorted((
        (direction, witness, maximum)
        for direction, counter in (
            ("G_to_C", gp & cr), ("C_to_G", cp & gr),
        )
        for witness, maximum in counter.items()
    ), key=lambda row: (row[0], row[1].term_sha256)))
    result = []
    for counts in product(*(range(maximum + 1)
                            for _direction, _witness, maximum in seam_rows)):
        if not any(counts):
            continue
        g_to_c: Counter[TermWitness] = Counter()
        c_to_g: Counter[TermWitness] = Counter()
        cancellations = []
        for (direction, witness, _maximum), count in zip(
            seam_rows, counts, strict=True,
        ):
            if not count:
                continue
            (g_to_c if direction == "G_to_C" else c_to_g)[witness] = count
            cancellations.append((direction, witness.term_sha256, count))
        external_required_counter = (gr - c_to_g) + (cr - g_to_c)
        external_produced_counter = (gp - g_to_c) + (cp - c_to_g)
        external_required = _canonical_terms(
            witness for witness, count in external_required_counter.items()
            for _ordinal in range(count)
        )
        external_produced = _canonical_terms(
            witness for witness, count in external_produced_counter.items()
            for _ordinal in range(count)
        )
        remaining, missing = _consume_exact(source, external_required)
        if (gp - g_to_c)[target] != 1 or cp[target]:
            disposition = "atomic_target_not_from_G"
        elif not external_required:
            disposition = "atomic_ownerless_closed_component"
        elif protected is not None and protected in external_required:
            disposition = "atomic_consumes_protected_m"
        elif any(row in sealed_anchor for row in external_required):
            disposition = "atomic_consumes_sealed_anchor"
        elif missing or remaining is None:
            disposition = "atomic_external_required_multiset_absent"
        elif len(remaining) + len(external_produced) > MAX_PREFIX_PEAK_WEIGHT:
            disposition = "positive_expansion_frontier"
        else:
            checkpoint = _canonical_terms((*remaining, *external_produced))
            target_failure = _checkpoint_failure(checkpoint, target=target)
            collision_columns = tuple(sorted(
                column for column, count in Counter(
                    row.column for row in checkpoint
                ).items() if count > 1
            ))
            _unused, initially_missing = _consume_exact(
                source, _terms(relation, "required_terms"),
            )
            companion_supplied = any(
                witness in initially_missing for witness in c_to_g
            )
            baseline_r2 = (
                source_counter[r2]
                - min(source_counter[r2], gr[r2]) + gp[r2]
            )
            supplied_r2 = Counter(checkpoint)[r2] > baseline_r2
            if target_failure is not None:
                disposition = target_failure
            elif collision_columns:
                disposition = "atomic_checkpoint_column_collision"
            elif not (companion_supplied or supplied_r2):
                disposition = "cannot_supply_measured_demand"
            else:
                disposition = "ready"
        result.append(AtomicPairAudit.create(
            relation_id=relation_id, service_id=service_id,
            cancellation_counter=cancellations,
            external_required=external_required,
            external_produced=external_produced, disposition=disposition,
        ))
    return tuple(result)


def compile_connector_atlas(handoff: object, shell: object) -> ConnectorAtlas:
    """Compile the complete exact ``E x (services + identity)`` partition."""

    source = _source_terms(handoff)
    target = _target(handoff)
    r2 = _r2(handoff)
    relations = _relations(shell)
    services = _services(handoff)
    static_failures = {
        _identifier(service, "service_id"): _first_static_service_failure(
            service, source=source, handoff=handoff,
        ) for service in services
    }
    service_by_id = {
        _identifier(service, "service_id"): service for service in services
    }
    service_ids = tuple(sorted(service_by_id))
    static_groups: dict[str, list[str]] = defaultdict(list)
    dynamic_services = []
    source_ready_ids = set()
    missing_term_index: dict[str, set[str]] = defaultdict(set)
    atomic_required_index: dict[str, set[str]] = defaultdict(set)
    atomic_produced_index: dict[str, set[str]] = defaultdict(set)
    atomic_eligible_ids = set()
    for service_id in service_ids:
        failure = static_failures[service_id]
        service = service_by_id[service_id]
        # Only failure of exact tensor equality survives arbitrary G/C seam
        # cancellation.  Protected, anchor, and downstream requirements are
        # classified from each variant's external occurrence demand below.
        if failure != "open_tensor_relation":
            atomic_eligible_ids.add(service_id)
            for witness in _terms(service, "required_terms"):
                atomic_required_index[witness.term_sha256].add(service_id)
            for witness in _terms(service, "produced_terms"):
                atomic_produced_index[witness.term_sha256].add(service_id)
        if failure is not None:
            static_groups[failure].append(service_id)
            continue
        _remaining, missing = _consume_exact(
            source, _terms(service, "required_terms"),
        )
        dynamic_services.append(service_id)
        if not missing:
            source_ready_ids.add(service_id)
        else:
            for witness_id in {row.term_sha256 for row in missing}:
                missing_term_index[witness_id].add(service_id)
    static_rows = tuple(
        (reason, tuple(sorted(ids)))
        for reason, ids in sorted(static_groups.items())
    )
    static_count = sum(len(ids) for _reason, ids in static_rows)
    joins = []
    coverages = []
    global_exclusions: Counter[str] = Counter()
    demands = []
    atomic_audits = []
    protected = _protected_witness(handoff)
    anchor_columns = set(fixed_anchor().indices)
    sealed_anchor = tuple(row for row in source if row.column in anchor_columns)

    for relation in relations:
        demand = CompanionDemand.create(
            relation, source=source, target=target, r2=r2,
        )
        _require(demand.target_multiplicity == 1,
                 "exact toward-target row does not produce one literal d602")
        demands.append(demand)
        atomic_candidates = set()
        for witness in _terms(relation, "produced_terms"):
            atomic_candidates.update(atomic_required_index.get(
                witness.term_sha256, (),
            ))
        for witness in _terms(relation, "required_terms"):
            atomic_candidates.update(atomic_produced_index.get(
                witness.term_sha256, (),
            ))
        for service_id in sorted(atomic_candidates):
            atomic_audits.extend(_atomic_pair_audits(
                relation, service_by_id[service_id], source=source,
                target=target, r2=r2, protected=protected,
                sealed_anchor=sealed_anchor,
            ))
        relation_joins = []
        identity, identity_disposition = _attempt_identity(
            relation, source=source, target=target,
        )
        if identity is not None:
            joins.append(identity)
            relation_joins.append(identity.join_id)
        else:
            global_exclusions["identity:" + identity_disposition] += 1

        # Every service which is neither source-ready nor made ready by an
        # atom output has the same exact first failure.  Indexing those
        # missing requirements makes the complete product sparse without
        # weakening it: the atlas stores the full service universe, the
        # global static partition, and the per-relation exceptions.
        after_g, _missing_g, _peak_g = _apply_terms(source, relation)
        candidates = set(source_ready_ids)
        if after_g is not None:
            for witness in _terms(relation, "produced_terms"):
                for service_id in missing_term_index.get(
                    witness.term_sha256, (),
                ):
                    remaining, missing = _consume_exact(
                        after_g,
                        _terms(service_by_id[service_id], "required_terms"),
                    )
                    if remaining is not None and not missing:
                        candidates.add(service_id)
        excluded: dict[str, list[str]] = defaultdict(list)
        ready_service_ids = set()
        for service_id in sorted(candidates):
            service = service_by_id[service_id]
            rows, disposition = _attempt_service_orders(
                relation, service, source=source, target=target,
                r2=r2, handoff=handoff,
                static_failure=None,
            )
            if rows:
                joins.extend(rows)
                relation_joins.extend(row.join_id for row in rows)
                ready_service_ids.add(service_id)
            else:
                if disposition != "connector_required_multiset_absent":
                    excluded[disposition].append(service_id)
        exceptional_ids = {
            service_id for ids in excluded.values() for service_id in ids
        }
        default_count = (
            len(dynamic_services) - len(ready_service_ids)
            - len(exceptional_ids)
        )
        _require(default_count >= 0,
                 "compressed connector partition overlaps service classes")
        global_exclusions["connector_required_multiset_absent"] += default_count
        for reason, ids in excluded.items():
            global_exclusions[reason] += len(ids)
        for reason, ids in static_rows:
            global_exclusions[reason] += len(ids)
        coverages.append(ConnectorCoverage(
            demand.relation_id, identity_disposition,
            "connector_required_multiset_absent",
            tuple((reason, tuple(sorted(ids)))
                  for reason, ids in sorted(excluded.items())),
            tuple(sorted(relation_joins)),
        ))

    joins = tuple(sorted({row.join_id: row for row in joins}.values(),
                         key=lambda row: row.join_id))
    logical = len(relations) * (len(services) + 1)
    covered = sum(
        1 + static_count + row.excluded_service_count
        + (len(dynamic_services) - row.excluded_service_count
           - len({join.connector_service_id for join in joins
               if join.relation_id == row.relation_id
               and join.connector_service_id is not None}))
        + len({join.connector_service_id for join in joins
               if join.relation_id == row.relation_id
               and join.connector_service_id is not None})
        for row in coverages
    )
    _require(covered == logical,
             "identity-plus-service coverage lost or duplicated a logical row")
    demand_rows = tuple(demands)
    coverage_rows = tuple(coverages)
    exclusion_rows = tuple(sorted(global_exclusions.items()))
    atomic_audit_rows = tuple(sorted(
        atomic_audits, key=lambda row: (row.relation_id, row.service_id),
    ))
    atomic_viable = sum(row.disposition == "ready"
                        for row in atomic_audit_rows)
    atomic_seam_pairs = len({(row.relation_id, row.service_id)
                             for row in atomic_audit_rows})
    atomic_ineligible_count = len(services) - len(atomic_eligible_ids)
    atomic_default = (
        len(relations) * len(atomic_eligible_ids) - atomic_seam_pairs
    )
    _require(atomic_default >= 0,
             "atomic cancellation audit exceeds the exact-service product")
    _require(
        atomic_viable == 0,
        "source-ready atomic G/C cancellations require explicit variants",
    )
    payload = {
        "schema": "plan26_connector_atlas_identity_v1",
        "demand_ids": [row.demand_id for row in demand_rows],
        "join_ids": [row.join_id for row in joins],
        "coverage": [row.to_data() for row in coverage_rows],
        "service_ids": list(service_ids),
        "static_exclusions": [
            [reason, list(ids)] for reason, ids in static_rows
        ],
        "service_count": len(services), "logical_row_count": logical,
        "exclusion_counts": [list(row) for row in exclusion_rows],
        "atomic_variant_audit_ids": [row.audit_id
                                     for row in atomic_audit_rows],
        "atomic_eligible_service_count": len(atomic_eligible_ids),
        "atomic_globally_ineligible_service_count": atomic_ineligible_count,
        "atomic_seam_pair_count": atomic_seam_pairs,
        "atomic_default_no_seam_pair_count": atomic_default,
        "atomic_viable_variant_count": atomic_viable,
        "complete": True,
    }
    return ConnectorAtlas(
        demand_rows, joins, coverage_rows, service_ids, static_rows,
        len(services), logical,
        exclusion_rows, atomic_audit_rows, len(atomic_eligible_ids),
        atomic_ineligible_count, atomic_seam_pairs, atomic_default,
        atomic_viable, True, stable_digest(payload),
    )


__all__ = [
    "AtomicPairAudit", "CompanionDemand", "ConnectorAtlas", "ConnectorCoverage",
    "ConnectorJoin", "IDENTITY_CONNECTOR_ID", "Plan26ConnectorError",
    "compile_connector_atlas",
]
