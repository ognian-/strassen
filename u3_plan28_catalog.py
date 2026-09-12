#!/usr/bin/env python3
"""Bounded genuine port alphabet and fixed decoded-sector bridge nodes."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from fractions import Fraction
from functools import lru_cache
from itertools import permutations
from typing import Iterable, Mapping, Sequence

from brent import matrix_multiplication_target
from exact_linalg import Z
from plan14_records import flatten_tensor_entries
from plan17_records import TermWitness, term_sum
from plan28_bridge_records import BridgeNode, canonical_terms
from plan28_flexible_records import (
    FLEXIBLE_CLOSURE_REASONS, FlexibleClosureAttempt,
    aggregate_flexible_closure_attempts, flexible_attempt_reason_counts,
    verify_flexible_closure_attempt,
)
from plan28_port_records import CausalDecoder, PortFamily
from tensor_scheme import MatrixFormat, RankOneTerm
from u3_branch import stable_digest
from u3_compiler import compile_columns
from u3_flexible_lift import FLEXIBLE_PROFILES, FlexibleLiftError, flexible_lift
from u3_plan14_molecules import open_seed_molecules
from u3_plan18_cover import witness_from_rank_one
from u3_plan28_controls import (
    NONCORNER_NONSCALE_SECTORS, block26_shear_family,
    corpus_fixed_point_control, rectangular_sector_family,
)
from u3_plan28_decoder import (
    decode_observation, scalar_decoder, tagged_observation, verify_decoder,
)
from u3_plan28_ports import (
    find_profile_column, fixed_molecule_family, fixed_service_family,
    term_torus_family, verify_port_family,
)


TERM_PROFILES = ("111", "112", "121", "211", "122", "212", "221")

# This is a support-sensitive sign chart, not an assertion that three points
# exhaust a shear orbit.  It contains the coordinate degeneration and the two
# smallest nonzero integral specializations occurring in the signed Plan-27
# term universe.
RECTANGULAR_SIGN_CHART = (-1, 0, 1)


class Plan28CatalogError(ValueError):
    """The selected bounded family alphabet or specialization is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan28CatalogError(message)


def _fraction_pairs(values: Sequence[int | Fraction]) -> tuple[tuple[int, int], ...]:
    return tuple((Fraction(value).numerator, Fraction(value).denominator)
                 for value in values)


@lru_cache(maxsize=1)
def _column_by_support() -> Mapping[tuple[int, int, int], int]:
    return {row.factor_support_masks: row.index for row in compile_columns()}


def _integral_slot_witnesses(
    family: PortFamily, point: Sequence[int | Fraction],
) -> tuple[tuple[str, TermWitness], ...]:
    """Specialize every named physical slot without losing its factor lift."""

    terms = family.specialize_terms(point)
    output = []
    used_columns = set()
    space = MatrixFormat(3, 3, 3).tensor_space(Z)
    lookup = _column_by_support()
    for symbolic, term in zip(family.terms, terms, strict=True):
        factors = []
        for factor in term.factors:
            _require(all(Fraction(value).denominator == 1 for value in factor),
                     "decoded specialization is not integral")
            factors.append(tuple(int(Fraction(value)) for value in factor))
        masks = tuple(sum(1 << index for index, value in enumerate(factor)
                          if value) for factor in factors)
        _require(masks in lookup, "decoded specialization left the dictionary")
        column = lookup[masks]
        _require(column not in used_columns,
                 "decoded specialization repeats a dictionary support")
        used_columns.add(column)
        output.append((symbolic.slot_id, witness_from_rank_one(
            column, RankOneTerm(space, tuple(factors)),
        )))
    return tuple(output)


def recovered_integral_specialization(
    family: PortFamily, decoder: CausalDecoder,
    point: Sequence[int | Fraction],
) -> tuple[tuple[str, TermWitness], ...]:
    """Decode a literal observation and reconstruct every physical slot.

    Equality here includes the displayed factors, not merely the aggregate
    tensor boundary.  Consequently this is strong enough to bind an
    executable bridge endpoint.
    """

    exact_point = tuple(Fraction(value) for value in point)
    _require(verify_decoder(family, decoder), "family decoder did not verify")
    recovered = decode_observation(
        family, decoder, tagged_observation(family, exact_point),
    )
    _require(recovered == exact_point,
             "causal decoder recovered a different specialization")
    direct = _integral_slot_witnesses(family, exact_point)
    reconstructed = _integral_slot_witnesses(family, recovered)
    _require(direct == reconstructed,
             "decoded parameters did not reconstruct every joint slot")
    return reconstructed


def _integral_witnesses(
    family: PortFamily, point: Sequence[int],
) -> tuple[TermWitness, ...]:
    return canonical_terms(
        witness for _slot, witness in _integral_slot_witnesses(family, point)
    )


def _cancel_common(
    required: Sequence[TermWitness], produced: Sequence[TermWitness],
) -> tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    left, right = Counter(required), Counter(produced)
    common = left & right
    left.subtract(common)
    right.subtract(common)
    return canonical_terms(left.elements()), canonical_terms(right.elements())


@lru_cache(maxsize=1)
def _m3_target_entries() -> tuple[tuple[int, int], ...]:
    return flatten_tensor_entries(matrix_multiplication_target(
        MatrixFormat(3, 3, 3), Z,
    ).tensor)


def _rank_one_from_witness(witness: TermWitness) -> RankOneTerm:
    return RankOneTerm(
        MatrixFormat(3, 3, 3).tensor_space(Z), witness.factors,
    )


def _integral_witness_from_q(column: int, term: RankOneTerm) -> TermWitness:
    factors = []
    for factor in term.factors:
        _require(all(Fraction(value).denominator == 1 for value in factor),
                 "flexible lift produced a nonintegral factor")
        factors.append(tuple(int(Fraction(value)) for value in factor))
    return witness_from_rank_one(column, RankOneTerm(
        MatrixFormat(3, 3, 3).tensor_space(Z), tuple(factors),
    ))


def dynamic_flexible_closure(
    *, reference_terms: Sequence[TermWitness],
    support_columns: Sequence[int],
    known_nonlinear_terms: Sequence[TermWitness],
    nonlinear_residual_complete: bool,
    demanded_terms: Sequence[TermWitness] = (),
    outstanding_physical_cooutputs: Sequence[TermWitness] = (),
    execution_ordinal: int = 0,
) -> FlexibleClosureAttempt:
    """Close a known nonlinear residual by the proved flexible lift.

    ``reference_terms`` is a literal complete M3 presentation supplying the
    other side of the exact operation.  ``known_nonlinear_terms`` fixes every
    non-flexible term in the proposed output support word.  ``demanded_terms``
    is the exact missing exterior multiset and must occur literally in the
    reconstructed presentation; aggregate boundary equality is insufficient.
    The lift is never called before completeness is asserted and never
    consumes an outstanding physical cooutput implicitly.
    """

    _require(all(type(row) is TermWitness for row in reference_terms)
             and all(type(row) is TermWitness for row in known_nonlinear_terms)
             and all(type(row) is TermWitness for row in demanded_terms)
             and all(type(row) is TermWitness
                     for row in outstanding_physical_cooutputs)
             and type(nonlinear_residual_complete) is bool
             and type(execution_ordinal) is int and execution_ordinal >= 0,
             "flexible closure inputs are malformed")
    reference = canonical_terms(reference_terms)
    known = canonical_terms(known_nonlinear_terms)
    demanded = canonical_terms(demanded_terms)
    cooutputs = canonical_terms(outstanding_physical_cooutputs)
    columns = tuple(support_columns)

    def outcome(
        reason: str, detail: str, *, invoked: bool = False,
        lift_sha256: str | None = None,
        lift_payload: Mapping[str, object] | None = None,
        node: BridgeNode | None = None,
    ) -> FlexibleClosureAttempt:
        return FlexibleClosureAttempt.create(
            residual_complete=nonlinear_residual_complete,
            lift_invoked=invoked, applicable=node is not None,
            reason=reason, detail=detail,
            reference_terms=reference,
            support_columns=columns,
            known_core_terms=known, demanded_terms=demanded,
            outstanding_physical_cooutputs=cooutputs,
            lift_sha256=lift_sha256, lift_payload=lift_payload, node=node,
        )

    if not nonlinear_residual_complete:
        return outcome(
            "nonlinear_residual_incomplete",
            "the complete nonlinear residual is not yet known",
        )
    if cooutputs:
        return outcome(
            "outstanding_physical_cooutputs",
            "physical cooutputs must be explicitly consumed before absorption",
        )
    if term_sum(reference) != _m3_target_entries():
        return outcome(
            "reference_not_exact_m3",
            "the literal reference side does not sum to the M3 target",
        )
    if (columns != tuple(sorted(set(columns)))
            or not columns
            or not all(type(column) is int and 0 <= column < 91_125
                       for column in columns)):
        return outcome(
            "support_word_not_canonical",
            "the proposed output support word is not sorted and distinct",
        )
    if any(row.column not in columns for row in known):
        return outcome(
            "known_core_outside_support",
            "a known nonlinear term lies outside the proposed support word",
        )
    if len({row.column for row in known}) != len(known):
        return outcome(
            "known_core_repeats_column",
            "the known nonlinear core repeats a dictionary column",
        )
    if any(row.profile in FLEXIBLE_PROFILES for row in known):
        return outcome(
            "known_core_contains_flexible_term",
            "flexible occurrences must be reconstructed, not pre-fixed as core",
        )
    if any(row.profile not in FLEXIBLE_PROFILES for row in demanded):
        return outcome(
            "demanded_residual_contains_nonflexible_term",
            "the flexible closing production cannot supply a non-flexible demand",
        )
    if any(row.column not in columns for row in demanded):
        return outcome(
            "demanded_term_outside_support",
            "a demanded flexible term lies outside the proposed support word",
        )

    known_map = {
        row.column: _rank_one_from_witness(row) for row in known
    }
    try:
        lifted = flexible_lift(columns, known_terms=known_map)
    except FlexibleLiftError as error:
        return outcome(
            "flexible_lift_inapplicable", str(error), invoked=True,
        )
    try:
        produced = canonical_terms(
            _integral_witness_from_q(column, term)
            for column, term in zip(
                lifted.indices, lifted.decomposition.terms, strict=True,
            )
        )
    except Plan28CatalogError as error:
        return outcome(
            "nonintegral_lift_not_bridge_representable", str(error),
            invoked=True, lift_sha256=lifted.lift_sha256,
            lift_payload=lifted.to_data(),
        )
    _require(term_sum(produced) == _m3_target_entries(),
             "flexible lift passed its theorem but failed literal M3 replay")
    if Counter(demanded) - Counter(produced):
        return outcome(
            "lift_does_not_realize_demanded_terms",
            "the exact lift does not contain every demanded flexible witness",
            invoked=True, lift_sha256=lifted.lift_sha256,
            lift_payload=lifted.to_data(),
        )
    required, output = _cancel_common(reference, produced)
    if not required or not output:
        return outcome(
            "closure_is_identity",
            "the lifted presentation equals the reference after cancellation",
            invoked=True, lift_sha256=lifted.lift_sha256,
            lift_payload=lifted.to_data(),
        )
    operation_id = stable_digest({
        "schema": "plan28_dynamic_flexible_closure_v1",
        "reference": [row.term_sha256 for row in reference],
        "support_columns": list(columns),
        "known_core": [row.term_sha256 for row in known],
        "lift_sha256": lifted.lift_sha256,
        "required": [row.term_sha256 for row in required],
        "produced": [row.term_sha256 for row in output],
    })
    node = BridgeNode.create(
        operation_id=operation_id, role="flexible_closure",
        required_terms=required, produced_terms=output,
        resource_ids=(stable_digest((
            "plan28-flexible-closure-resource", operation_id,
        )),),
        provenance_ids=(lifted.lift_sha256,),
        # Produced terms are the primary replacement presentation, not extra
        # cooutputs.  Any pre-existing physical cooutput was rejected above.
        physical_cooutput_terms=(), interface_width=0,
        execution_ordinal=execution_ordinal,
    )
    return outcome(
        "exact_flexible_closure",
        "the complete nonlinear core was closed and replayed exactly",
        invoked=True, lift_sha256=lifted.lift_sha256,
        lift_payload=lifted.to_data(), node=node,
    )


def flexible_closure_counts(
    attempts: Iterable[FlexibleClosureAttempt],
) -> tuple[tuple[str, int], ...]:
    """Expose every non-firing; an empty live hit set is not a fake node."""

    return flexible_attempt_reason_counts(attempts)


@lru_cache(maxsize=64)
def rectangular_specialization_transition(
    sector: tuple[int, int, int], source_value: int,
    target_value: int,
) -> BridgeNode:
    """Bind one exact rectangular transition to decoded parameter points."""

    _require(sector in NONCORNER_NONSCALE_SECTORS
             and type(source_value) is int and type(target_value) is int
             and source_value != target_value,
             "unknown or trivial decoded-sector transition")
    family = rectangular_sector_family(sector)
    decoder = scalar_decoder(family)
    source_slots = recovered_integral_specialization(
        family, decoder, (source_value,),
    )
    target_slots = recovered_integral_specialization(
        family, decoder, (target_value,),
    )
    required = canonical_terms(row for _slot, row in source_slots)
    produced = canonical_terms(row for _slot, row in target_slots)
    required, produced = _cancel_common(required, produced)
    _require(required and produced and term_sum(required) == term_sum(produced),
             "sector transition did not retain a nontrivial exact equality")
    operation_id = stable_digest({
        "schema": "plan28_rectangular_specialization_transition_v2",
        "sector": list(sector),
        "source_parameters": [[source_value, 1]],
        "target_parameters": [[target_value, 1]],
        "required": [row.term_sha256 for row in required],
        "produced": [row.term_sha256 for row in produced],
        "family_sha256": family.family_sha256,
        "decoder_sha256": decoder.decoder_sha256,
    })
    return BridgeNode.create(
        operation_id=operation_id, role="decoded_family",
        required_terms=required, produced_terms=produced,
        resource_ids=(stable_digest((
            "plan28-decoded-sector-resource", sector,
        )),),
        provenance_ids=(family.family_sha256, decoder.decoder_sha256),
        # The decoder identity is provenance, not a freely produced object.
        observational_byproducts=(),
        physical_cooutput_terms=produced,
        joint_realization_id=family.family_sha256,
        interface_width=decoder.interface_width,
        family_id=family.family_id, decoder_id=decoder.decoder_sha256,
        source_parameters=((source_value, 1),),
        target_parameters=((target_value, 1),),
    )


@lru_cache(maxsize=12)
def decoded_sector_transition(
    sector: tuple[int, int, int], orientation: int = 1,
) -> BridgeNode:
    """Compatibility name for the genuine t=0/t=1 control transition."""

    _require(orientation in (-1, 1), "decoded-sector orientation is invalid")
    return rectangular_specialization_transition(
        sector, 0 if orientation == 1 else 1,
        1 if orientation == 1 else 0,
    )


@dataclass(frozen=True, slots=True)
class RectangularTransitionEvidence:
    """Literal witness binding for one admitted specialization transition."""

    node_id: str
    sector: tuple[int, int, int]
    family_id: str
    family_sha256: str
    decoder_sha256: str
    source_parameters: tuple[tuple[int, int], ...]
    target_parameters: tuple[tuple[int, int], ...]
    varying_slot_ids: tuple[str, ...]
    source_match_ids: tuple[str, ...]
    target_match_ids: tuple[str, ...]
    target_demand_match_ids: tuple[str, ...]
    source_exact_support: bool
    target_exact_support: bool
    joint_slot_count: int
    evidence_id: str = ""

    @classmethod
    def create(cls, **values: object) -> "RectangularTransitionEvidence":
        provisional = cls(**values)  # type: ignore[arg-type]
        return cls(**values, evidence_id=stable_digest(
            provisional._payload()
        ))  # type: ignore[arg-type]

    def __post_init__(self) -> None:
        _require(
            len(self.node_id) == len(self.family_sha256)
            == len(self.decoder_sha256) == 64
            and self.sector in NONCORNER_NONSCALE_SECTORS
            and type(self.family_id) is str and self.family_id
            and self.source_parameters != self.target_parameters
            and all(len(row) == 2 and row[1] > 0
                    for row in self.source_parameters + self.target_parameters)
            and self.varying_slot_ids == tuple(sorted(set(
                self.varying_slot_ids
            ))) and bool(self.varying_slot_ids)
            and self.source_match_ids == tuple(sorted(set(
                self.source_match_ids
            ))) and bool(self.source_match_ids)
            and self.target_match_ids == tuple(sorted(set(
                self.target_match_ids
            ))) and bool(self.target_match_ids)
            and self.target_demand_match_ids == tuple(sorted(set(
                self.target_demand_match_ids
            )))
            and type(self.source_exact_support) is bool
            and type(self.target_exact_support) is bool
            and type(self.joint_slot_count) is int
            and self.joint_slot_count in (2, 4)
            and (not self.evidence_id
                 or self.evidence_id == stable_digest(self._payload())),
            "rectangular transition evidence is malformed",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan28_rectangular_transition_evidence_v1",
            "node_id": self.node_id, "sector": list(self.sector),
            "family_id": self.family_id,
            "family_sha256": self.family_sha256,
            "decoder_sha256": self.decoder_sha256,
            "source_parameters": [list(row) for row in self.source_parameters],
            "target_parameters": [list(row) for row in self.target_parameters],
            "varying_slot_ids": list(self.varying_slot_ids),
            "source_match_ids": list(self.source_match_ids),
            "target_match_ids": list(self.target_match_ids),
            "target_demand_match_ids": list(self.target_demand_match_ids),
            "source_exact_support": self.source_exact_support,
            "target_exact_support": self.target_exact_support,
            "joint_slot_count": self.joint_slot_count,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "evidence_id": self.evidence_id}


@dataclass(frozen=True, slots=True)
class RectangularTransitionDiscovery:
    """Finite in-memory scan of the declared specialization chart."""

    parameter_chart: tuple[int, ...]
    literal_witness_count: int
    literal_witness_ids_sha256: str
    demand_witness_ids: tuple[str, ...]
    matched_points: tuple[tuple[tuple[int, int, int], tuple[int, ...]], ...]
    nodes: tuple[BridgeNode, ...] = field(compare=False, repr=False)
    evidence: tuple[RectangularTransitionEvidence, ...]
    unmatched_demand_ids: tuple[str, ...]
    discovery_id: str = ""

    @classmethod
    def create(cls, **values: object) -> "RectangularTransitionDiscovery":
        provisional = cls(**values)  # type: ignore[arg-type]
        return cls(**values, discovery_id=stable_digest(
            provisional._payload()
        ))  # type: ignore[arg-type]

    def __post_init__(self) -> None:
        _require(
            self.parameter_chart == tuple(sorted(set(self.parameter_chart)))
            and bool(self.parameter_chart)
            and type(self.literal_witness_count) is int
            and self.literal_witness_count >= 0
            and len(self.literal_witness_ids_sha256) == 64
            and self.demand_witness_ids == tuple(sorted(set(
                self.demand_witness_ids
            )))
            and self.matched_points == tuple(sorted(self.matched_points))
            and self.nodes == tuple(sorted(self.nodes, key=lambda row: row.node_id))
            and self.evidence == tuple(sorted(
                self.evidence, key=lambda row: row.node_id,
            ))
            and tuple(row.node_id for row in self.nodes)
            == tuple(row.node_id for row in self.evidence)
            and self.unmatched_demand_ids == tuple(sorted(set(
                self.unmatched_demand_ids
            )))
            and (not self.discovery_id
                 or self.discovery_id == stable_digest(self._payload())),
            "rectangular transition discovery is malformed",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan28_rectangular_transition_discovery_v1",
            "parameter_chart": list(self.parameter_chart),
            "literal_witness_count": self.literal_witness_count,
            "literal_witness_ids_sha256": self.literal_witness_ids_sha256,
            "demand_witness_ids": list(self.demand_witness_ids),
            "matched_points": [
                [list(sector), list(points)]
                for sector, points in self.matched_points
            ],
            "node_ids": [row.node_id for row in self.nodes],
            "evidence_ids": [row.evidence_id for row in self.evidence],
            "unmatched_demand_ids": list(self.unmatched_demand_ids),
        }

    def to_data(self, *, include_nodes: bool = False) -> dict[str, object]:
        return {
            **self._payload(), "discovery_id": self.discovery_id,
            "node_count": len(self.nodes),
            "evidence": [row.to_data() for row in self.evidence],
            "nodes": [row.to_data() for row in self.nodes]
            if include_nodes else [],
        }


def _varying_slot_ids(
    endpoints: Mapping[int, tuple[tuple[str, TermWitness], ...]],
) -> tuple[str, ...]:
    first = next(iter(endpoints.values()))
    _require(all(tuple(slot for slot, _witness in rows)
                 == tuple(slot for slot, _witness in first)
                 for rows in endpoints.values()),
             "specializations changed the physical slot order")
    return tuple(sorted(
        slot for ordinal, (slot, _witness) in enumerate(first)
        if len({rows[ordinal][1].term_sha256
                for rows in endpoints.values()}) > 1
    ))


def discover_rectangular_transitions(
    literal_terms: Sequence[TermWitness],
    demand_terms: Sequence[TermWitness], *,
    parameter_chart: Sequence[int] = RECTANGULAR_SIGN_CHART,
) -> RectangularTransitionDiscovery:
    """Compile only transitions whose changing slots meet live witnesses.

    This performs a bounded in-memory comparison against literal factors.  It
    neither opens nor queries a Plan-27 database.  Both endpoints must be
    witnessed on a slot that actually changes across the declared chart;
    invariant slots cannot make an otherwise irrelevant parameter point look
    live.
    """

    _require(all(type(row) is TermWitness for row in literal_terms)
             and all(type(row) is TermWitness for row in demand_terms),
             "live specialization inputs must be literal term witnesses")
    chart = tuple(parameter_chart)
    _require(chart == RECTANGULAR_SIGN_CHART,
             "rectangular discovery must use the declared -1/0/1 sign chart")
    literal_ids = tuple(sorted(set(
        row.term_sha256 for row in literal_terms
    )))
    demand_ids = tuple(sorted(set(row.term_sha256 for row in demand_terms)))
    live_ids = frozenset(literal_ids) | frozenset(demand_ids)
    demand_set = frozenset(demand_ids)
    nodes: dict[str, BridgeNode] = {}
    evidence: dict[str, RectangularTransitionEvidence] = {}
    matched_points = []
    matched_demand_ids: set[str] = set()

    for sector in NONCORNER_NONSCALE_SECTORS:
        family = rectangular_sector_family(sector)
        decoder = scalar_decoder(family)
        endpoints = {
            value: recovered_integral_specialization(
                family, decoder, (value,),
            ) for value in chart
        }
        varying = _varying_slot_ids(endpoints)
        point_matches = {
            value: tuple(sorted(
                witness.term_sha256 for slot, witness in rows
                if slot in varying and witness.term_sha256 in live_ids
            )) for value, rows in endpoints.items()
        }
        eligible = tuple(value for value in chart if point_matches[value])
        matched_points.append((sector, eligible))
        for source_value, target_value in permutations(eligible, 2):
            node = rectangular_specialization_transition(
                sector, source_value, target_value,
            )
            source_matches = tuple(sorted(
                row.term_sha256 for row in node.required_terms
                if row.term_sha256 in live_ids
            ))
            target_matches = tuple(sorted(
                row.term_sha256 for row in node.produced_terms
                if row.term_sha256 in live_ids
            ))
            # Cancellation should preserve the changing witness that admitted
            # each endpoint; if it does not, the transition is not live-bound.
            if not source_matches or not target_matches:
                continue
            demand_matches = tuple(sorted(
                identifier for identifier in target_matches
                if identifier in demand_set
            ))
            matched_demand_ids.update(demand_matches)
            row = RectangularTransitionEvidence.create(
                node_id=node.node_id, sector=sector,
                family_id=family.family_id,
                family_sha256=family.family_sha256,
                decoder_sha256=decoder.decoder_sha256,
                source_parameters=_fraction_pairs((source_value,)),
                target_parameters=_fraction_pairs((target_value,)),
                varying_slot_ids=varying,
                source_match_ids=source_matches,
                target_match_ids=target_matches,
                target_demand_match_ids=demand_matches,
                source_exact_support=family.gauge_slice.contains((
                    source_value,
                )),
                target_exact_support=family.gauge_slice.contains((
                    target_value,
                )),
                joint_slot_count=len(family.terms),
            )
            nodes[node.node_id] = node
            evidence[node.node_id] = row

    return RectangularTransitionDiscovery.create(
        parameter_chart=chart, literal_witness_count=len(literal_ids),
        literal_witness_ids_sha256=stable_digest(literal_ids),
        demand_witness_ids=demand_ids,
        matched_points=tuple(sorted(matched_points)),
        nodes=tuple(nodes[key] for key in sorted(nodes)),
        evidence=tuple(evidence[key] for key in sorted(evidence)),
        unmatched_demand_ids=tuple(sorted(demand_set - matched_demand_ids)),
    )


def verify_rectangular_transition_evidence(
    row: RectangularTransitionEvidence, node: BridgeNode,
    literal_terms: Sequence[TermWitness], demand_terms: Sequence[TermWitness],
) -> bool:
    """Rebuild an evidence row; semantic mutation returns ``False``."""

    try:
        discovery = discover_rectangular_transitions(
            literal_terms, demand_terms,
        )
    except (Plan28CatalogError, ValueError):
        return False
    expected = {item.node_id: item for item in discovery.evidence}.get(
        node.node_id
    )
    return expected == row and node in discovery.nodes


def _selected_molecules() -> tuple[object, ...]:
    """One exact delta-one teacher for every observed profile/interface type."""

    selected = {}
    for row in open_seed_molecules():
        key = (row.profile, row.spatial_class)
        selected.setdefault(key, row)
    return tuple(selected[key] for key in sorted(selected))


@dataclass(frozen=True, slots=True)
class Plan28PortCatalog:
    families: tuple[PortFamily, ...] = field(compare=False, repr=False)
    decoders: tuple[CausalDecoder, ...] = field(compare=False, repr=False)
    decoded_nodes: tuple[BridgeNode, ...] = field(compare=False, repr=False)
    bridge_nodes: tuple[BridgeNode, ...] = field(compare=False, repr=False)
    transition_discovery: RectangularTransitionDiscovery = field(
        compare=False, repr=False,
    )
    term_profile_columns: tuple[tuple[str, int], ...]
    molecule_ids: tuple[str, ...]
    target_relation_family_ids: tuple[str, ...]
    corpus_teacher: Mapping[str, object] = field(compare=False, repr=False)
    fixed_service_adapter_available: bool
    catalog_id: str

    def __post_init__(self) -> None:
        _require(
            self.families and len({row.family_id for row in self.families})
            == len(self.families)
            and len(self.decoders) == sum(bool(row.parameter_names)
                                          for row in self.families)
            and all(verify_port_family(row) for row in self.families)
            and all(verify_decoder(next(
                family for family in self.families
                if family.family_id == decoder.family_id
            ), decoder) for decoder in self.decoders)
            and self.decoded_nodes == self.transition_discovery.nodes
            and self.bridge_nodes == self.decoded_nodes
            and all(term_sum(row.required_terms) == term_sum(row.produced_terms)
                    for row in self.decoded_nodes)
            and all(row.role == "decoded_family"
                    and row.interface_width == 1
                    and not row.observational_byproducts
                    for row in self.decoded_nodes)
            and self.term_profile_columns == tuple(sorted(
                self.term_profile_columns,
            ))
            and self.fixed_service_adapter_available is True
            and self.catalog_id == stable_digest(self._payload()),
            "Plan-28 port catalog lost a family, decoder, or exact node",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan28_port_catalog_v2",
            "family_hashes": [row.family_sha256 for row in self.families],
            "decoder_hashes": [row.decoder_sha256 for row in self.decoders],
            "decoded_node_ids": [row.node_id for row in self.decoded_nodes],
            "bridge_node_ids": [row.node_id for row in self.bridge_nodes],
            "transition_discovery_id": self.transition_discovery.discovery_id,
            "term_profile_columns": [list(row)
                                     for row in self.term_profile_columns],
            "molecule_ids": list(self.molecule_ids),
            "target_relation_family_ids": list(
                self.target_relation_family_ids
            ),
            "corpus_teacher": {
                key: value for key, value in self.corpus_teacher.items()
                if key != "family"
            },
            "fixed_service_adapter_available": (
                self.fixed_service_adapter_available
            ),
        }

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        return {
            **self._payload(), "catalog_id": self.catalog_id,
            "family_count": len(self.families),
            "decoder_count": len(self.decoders),
            "decoded_node_count": len(self.decoded_nodes),
            "bridge_node_count": len(self.bridge_nodes),
            "transition_discovery": self.transition_discovery.to_data(
                include_nodes=include_rows,
            ),
            "families": [row.to_data() for row in self.families]
            if include_rows else [],
            "decoders": [row.to_data() for row in self.decoders]
            if include_rows else [],
            "decoded_nodes": [row.to_data() for row in self.decoded_nodes]
            if include_rows else [],
        }


def compile_port_catalog(
    *, target_relations: Sequence[object] = (),
    service_probe: object | None = None,
    literal_terms: Sequence[TermWitness] = (),
    demand_terms: Sequence[TermWitness] = (),
) -> Plan28PortCatalog:
    """Compile the finite alphabet and live witness-bound transitions.

    ``literal_terms`` and ``demand_terms`` must already be in memory.  This
    adapter deliberately has no database path or reader API.
    """

    profile_columns = tuple(sorted(
        (profile, find_profile_column(profile)) for profile in TERM_PROFILES
    ))
    term_families = tuple(term_torus_family(column)
                          for _profile, column in profile_columns)
    sectors = tuple(rectangular_sector_family(row)
                    for row in NONCORNER_NONSCALE_SECTORS)
    block = block26_shear_family()
    molecules = _selected_molecules()
    molecule_families = tuple(fixed_molecule_family(row) for row in molecules)
    relation_families = tuple(fixed_service_family(row)
                              for row in target_relations)
    corpus = corpus_fixed_point_control()
    corpus_family = corpus["family"]
    _require(type(corpus_family) is PortFamily,
             "corpus teacher did not expose its fixed family")
    if service_probe is not None:
        verify_port_family(fixed_service_family(service_probe))
    families = tuple(sorted((
        *term_families, *sectors, block, *molecule_families,
        *relation_families, corpus_family,
    ), key=lambda row: row.family_id))
    decoders = tuple(sorted((
        scalar_decoder(row) for row in families if row.parameter_names
    ), key=lambda row: row.family_id))
    discovery = discover_rectangular_transitions(literal_terms, demand_terms)
    nodes = discovery.nodes
    values = {
        "families": families, "decoders": decoders,
        "decoded_nodes": nodes, "bridge_nodes": nodes,
        "transition_discovery": discovery,
        "term_profile_columns": profile_columns,
        "molecule_ids": tuple(str(getattr(row, "molecule_id"))
                              for row in molecules),
        "target_relation_family_ids": tuple(sorted(
            row.family_id for row in relation_families
        )),
        "corpus_teacher": corpus,
        "fixed_service_adapter_available": True,
    }
    provisional = object.__new__(Plan28PortCatalog)
    for name, value in values.items():
        object.__setattr__(provisional, name, value)
    digest_payload = {
        "schema": "plan28_port_catalog_v2",
        "family_hashes": [row.family_sha256 for row in families],
        "decoder_hashes": [row.decoder_sha256 for row in decoders],
        "decoded_node_ids": [row.node_id for row in nodes],
        "bridge_node_ids": [row.node_id for row in nodes],
        "transition_discovery_id": discovery.discovery_id,
        "term_profile_columns": [list(row) for row in profile_columns],
        "molecule_ids": list(values["molecule_ids"]),
        "target_relation_family_ids": list(values[
            "target_relation_family_ids"
        ]),
        "corpus_teacher": {key: value for key, value in corpus.items()
                           if key != "family"},
        "fixed_service_adapter_available": True,
    }
    return Plan28PortCatalog(
        **values, catalog_id=stable_digest(digest_payload),  # type: ignore[arg-type]
    )


__all__ = [
    "FLEXIBLE_CLOSURE_REASONS", "RECTANGULAR_SIGN_CHART",
    "FlexibleClosureAttempt", "Plan28CatalogError", "Plan28PortCatalog",
    "RectangularTransitionDiscovery", "RectangularTransitionEvidence",
    "TERM_PROFILES", "compile_port_catalog", "decoded_sector_transition",
    "discover_rectangular_transitions", "dynamic_flexible_closure",
    "aggregate_flexible_closure_attempts", "flexible_closure_counts",
    "recovered_integral_specialization",
    "rectangular_specialization_transition",
    "verify_flexible_closure_attempt",
    "verify_rectangular_transition_evidence",
]
