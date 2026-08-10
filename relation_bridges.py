#!/usr/bin/env python3
"""Typed relation-bridge records for the fixed U2/GF(2) presentation.

The six semantic branches contain seven concrete ``relations.py``
witness classes: orbit degeneration and border decomposition are both in the
DEGENERATION branch.  A bridge record never changes the type or semantics of
its primary witness.
"""

from __future__ import annotations

from dataclasses import dataclass

from brent import (
    matrix_multiplication_target, naive_decomposition, strassen_decomposition,
)
from equivalence import GaugeWitness, SandwichWitness
from exact_linalg import BaseRing
from gadget_universe import build_universe
from relations import (
    BorderDecompositionWitness,
    DirectedReductionWitness,
    IsotropyEquivalenceWitness,
    OrbitDegenerationWitness,
    PresentationGaugeWitness,
    RelationError,
    RestrictionWitness,
    ReversibleSyzygyWitness,
    relation_summary,
)
from laurent import LaurentPolynomial
from operations import (
    BorderDecompositionCertificate, LaurentRankOneTerm,
    OrbitDegenerationCertificate, border_decomposition, orbit_degeneration,
)
from tensor_scheme import Decomposition, MatrixFormat, RankOneTerm, Tensor
from transition_presentation import (
    PATH_LENGTH,
    TransitionVerificationError,
    load_primary_atoms,
    transition_bundle,
    verify_transition_bundle,
    weight3_atom_word_for_boundary,
)


GF2 = BaseRing.prime_field(2)
FORMAT_222 = MatrixFormat(2, 2, 2)
FORMAT_111 = MatrixFormat(1, 1, 1)
BRIDGE_SCOPE = "fixed U2 GF(2), support-cap-2 typed relation presentation"
SEMANTIC_BRANCHES = (
    "GAUGE", "ISOTROPY", "REVERSIBLE-SYZYGY", "DIRECTED-REDUCTION",
    "RESTRICTION", "DEGENERATION",
)
MAX_ATOM_WORD_LENGTH = 936


class RelationBridgeError(ValueError):
    """A bridge record conflates witness kinds or lacks exact evidence."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise RelationBridgeError(message)


WITNESS_TYPES = (
    PresentationGaugeWitness,
    IsotropyEquivalenceWitness,
    ReversibleSyzygyWitness,
    DirectedReductionWitness,
    RestrictionWitness,
    OrbitDegenerationWitness,
    BorderDecompositionWitness,
)

EXPECTED_KIND = {
    PresentationGaugeWitness: "presentation_gauge_equivalence",
    IsotropyEquivalenceWitness: "isotropy_equivalence",
    ReversibleSyzygyWitness: "reversible_syzygy_transition",
    DirectedReductionWitness: "directed_reduction",
    RestrictionWitness: "typed_factor_restriction",
    OrbitDegenerationWitness: "orbit_degeneration",
    BorderDecompositionWitness: "border_decomposition",
}

EXPECTED_BRANCH = {
    PresentationGaugeWitness: "GAUGE",
    IsotropyEquivalenceWitness: "ISOTROPY",
    ReversibleSyzygyWitness: "REVERSIBLE-SYZYGY",
    DirectedReductionWitness: "DIRECTED-REDUCTION",
    RestrictionWitness: "RESTRICTION",
    OrbitDegenerationWitness: "DEGENERATION",
    BorderDecompositionWitness: "DEGENERATION",
}


@dataclass(frozen=True)
class RelationBridgeRecord:
    record_id: str
    branch_id: str
    disposition: str
    declared_relation_kind: str
    primary_witness: object
    counterpart_witness: object | None
    operation_certificate: object | None
    atom_word: tuple[int, ...]
    statement: str


def _gadget_term(gadget_index: int) -> RankOneTerm:
    gadgets, *_ = build_universe(2, cap=2)
    if type(gadget_index) is not int or not 0 <= gadget_index < len(gadgets):
        raise RelationBridgeError("gadget term index is invalid")
    gadget = gadgets[gadget_index]
    space = FORMAT_222.tensor_space(GF2)
    factors = []
    for side_index, side in enumerate(gadget):
        vector = [0] * FORMAT_222.factor_dimensions[side_index]
        for row, column in side:
            vector[FORMAT_222.flat_index(side_index, row, column)] = 1
        factors.append(tuple(vector))
    return RankOneTerm(space, tuple(factors))


def _atom_split_fixture() -> tuple[
    tuple[int, ...], Decomposition, Decomposition, int
]:
    atom = load_primary_atoms()[0]
    _require(len(atom) == 3, "first primary atom is no longer weight three")
    terms = tuple(_gadget_term(index) for index in atom)
    one = Decomposition(terms[0].space, (terms[0],))
    two = Decomposition(terms[0].space, (terms[1], terms[2]))
    _require(one.expand() == two.expand(),
             "primary weight-three atom does not give a reversible split")
    boundary = sum(1 << index for index in atom)
    return atom, one, two, boundary


def _chart_state(decomposition: Decomposition) -> int:
    gadgets, *_ = build_universe(2, cap=2)
    gadget_index = {gadget: index for index, gadget in enumerate(gadgets)}
    state = 0
    for term in decomposition.terms:
        _require(term.space == FORMAT_222.tensor_space(GF2),
                 "chart decomposition has the wrong ambient space")
        support = []
        for side_index, factor in enumerate(term.factors):
            _require(all(value in (0, 1) for value in factor),
                     "GF(2) chart factor is not binary")
            side = frozenset(
                FORMAT_222.unflatten(side_index, index)
                for index, value in enumerate(factor) if value
            )
            _require(1 <= len(side) <= 2,
                     "decomposition term is outside the cap-two chart")
            support.append(side)
        key = tuple(support)
        _require(key in gadget_index, "chart term is outside the pinned dictionary")
        state ^= 1 << gadget_index[key]
    return state


def _laurent_scalar_matrix(exponent: int) -> tuple[
    tuple[LaurentPolynomial, ...], ...
]:
    zero = LaurentPolynomial.zero(GF2)
    diagonal = LaurentPolynomial.monomial(GF2, exponent)
    return tuple(tuple(diagonal if row == column else zero
                       for column in range(4)) for row in range(4))


def _constant_laurent_term(term: RankOneTerm) -> LaurentRankOneTerm:
    return LaurentRankOneTerm(term.space, tuple(tuple(
        LaurentPolynomial.constant(GF2, value) for value in factor
    ) for factor in term.factors))


def bridge_records() -> tuple[RelationBridgeRecord, ...]:
    _, one, two, boundary = _atom_split_fixture()
    naive = naive_decomposition(FORMAT_222, GF2)
    target = matrix_multiplication_target(FORMAT_222, GF2).tensor

    gauge = PresentationGaugeWitness(
        naive, naive, GaugeWitness.identity(GF2, naive.slot_count)
    )
    gauge_syzygy = ReversibleSyzygyWitness(
        naive, naive, "empty-word-image-of-the-unique-GF2-slot-gauge"
    )
    # A nontrivial fixed-target action: swap the two row/inner bases and keep
    # the output-column basis fixed.  Its chart states differ in 14 gadgets.
    swap = ((0, 1), (1, 0))
    identity = ((1, 0), (0, 1))
    isotropy_action = SandwichWitness(
        FORMAT_222, GF2, swap, swap, identity
    )
    strassen = strassen_decomposition(GF2)
    isotropy_target = isotropy_action.apply(strassen)
    isotropy = IsotropyEquivalenceWitness(
        strassen, isotropy_target, target, isotropy_action
    )
    isotropy_boundary = _chart_state(strassen) ^ _chart_state(isotropy_target)
    isotropy_word = weight3_atom_word_for_boundary(isotropy_boundary)
    _require(isotropy_boundary.bit_count() == 14 and isotropy_word,
             "nontrivial isotropy did not produce the declared chart difference")
    isotropy_syzygy = ReversibleSyzygyWitness(
        strassen, isotropy_target,
        "fifty-weight-three-atoms-image-of-nontrivial-isotropy",
    )
    reversible = ReversibleSyzygyWitness(
        one, two, "primary-weight-three-atom-0"
    )
    directed = DirectedReductionWitness(
        two, one, "reverse-primary-weight-three-split"
    )
    restriction = RestrictionWitness(
        target,
        matrix_multiplication_target(FORMAT_111, GF2).tensor,
        "coordinate-factor-restriction-222-to-111",
    )
    orbit = OrbitDegenerationWitness(
        one.expand(), Tensor.zero(one.space),
        "formal-family-t-times-primary-gadget",
    )
    border = BorderDecompositionWitness(
        one.expand(), 1, 0, "constant-rank-one-border-family"
    )
    orbit_certificate = orbit_degeneration(
        orbit, (_laurent_scalar_matrix(1),
                _laurent_scalar_matrix(0), _laurent_scalar_matrix(0))
    )
    border_certificate = border_decomposition(
        border, (_constant_laurent_term(one.terms[0]),)
    )

    return (
        RelationBridgeRecord(
            "BRIDGE-GAUGE-TO-SYZYGY", "GAUGE", "certified_implication",
            gauge.relation_kind, gauge, gauge_syzygy, None, (),
            "The unique GF(2) slot gauge maps to the empty reversible word.",
        ),
        RelationBridgeRecord(
            "BRIDGE-ISOTROPY-TO-SYZYGY", "ISOTROPY", "certified_implication",
            isotropy.relation_kind, isotropy, isotropy_syzygy, None, isotropy_word,
            "A nontrivial GF(2) isotropy maps to a 50-atom reversible word.",
        ),
        RelationBridgeRecord(
            "COUNTEREXAMPLE-SYZYGY-NOT-ISOTROPY", "REVERSIBLE-SYZYGY",
            "certified_non_implication", reversible.relation_kind,
            reversible, None, None, (boundary,),
            "The one-slot/two-slot syzygy cannot be an ambient isotropy action.",
        ),
        RelationBridgeRecord(
            "BRIDGE-DIRECTED-NET-COBOUNDARY", "DIRECTED-REDUCTION",
            "certified_implication", directed.relation_kind,
            directed, None, None, (boundary,),
            "The directed split-collapse has endpoint coboundary -1.",
        ),
        RelationBridgeRecord(
            "TYPED-RESTRICTION-DISPOSITION", "RESTRICTION",
            "typed_no_implication_claim", restriction.relation_kind,
            restriction, None, None, (),
            "The typed restriction is recorded without an equivalence claim.",
        ),
        RelationBridgeRecord(
            "COUNTEREXAMPLE-DEGENERATION-NOT-EQUIVALENCE", "DEGENERATION",
            "certified_non_implication", orbit.relation_kind,
            orbit, None, orbit_certificate, (),
            "The exact family t*T specializes nonzero T to zero; equivalence fails.",
        ),
        RelationBridgeRecord(
            "TYPED-BORDER-DECOMPOSITION-DISPOSITION", "DEGENERATION",
            "typed_no_implication_claim", border.relation_kind,
            border, None, border_certificate, (),
            "The rank-one constant border family is typed separately from orbit degeneration.",
        ),
    )


def _revalidate_witness(witness: object) -> object:
    """Re-run the corresponding public ``relations.py`` constructor."""

    try:
        if type(witness) is PresentationGaugeWitness:
            return PresentationGaugeWitness(
                witness.source, witness.target, witness.gauge
            )
        if type(witness) is IsotropyEquivalenceWitness:
            return IsotropyEquivalenceWitness(
                witness.source, witness.target, witness.distinguished_tensor,
                witness.action,
            )
        if type(witness) is ReversibleSyzygyWitness:
            return ReversibleSyzygyWitness(
                witness.source, witness.target, witness.move_id
            )
        if type(witness) is DirectedReductionWitness:
            return DirectedReductionWitness(
                witness.source, witness.target, witness.reduction_id
            )
        if type(witness) is RestrictionWitness:
            return RestrictionWitness(
                witness.source_tensor, witness.target_tensor, witness.operation_id
            )
        if type(witness) is OrbitDegenerationWitness:
            return OrbitDegenerationWitness(
                witness.source_tensor, witness.target_tensor, witness.family_id
            )
        if type(witness) is BorderDecompositionWitness:
            return BorderDecompositionWitness(
                witness.target_tensor, witness.rank_bound, witness.leading_order,
                witness.family_id,
            )
    except (AttributeError, RelationError, ValueError) as exc:
        raise RelationBridgeError("relation witness failed independent reconstruction") from exc
    raise RelationBridgeError("bridge uses an undeclared relation witness type")


def verify_bridge_record(record: RelationBridgeRecord) -> dict[str, object]:
    _require(type(record) is RelationBridgeRecord,
             "bridge verifier requires the exact record type")
    _require(type(record.record_id) is str and bool(record.record_id)
             and type(record.branch_id) is str
             and type(record.disposition) is str
             and type(record.declared_relation_kind) is str
             and (record.operation_certificate is None
                  or type(record.operation_certificate) in (
                      OrbitDegenerationCertificate,
                      BorderDecompositionCertificate,
                  ))
             and type(record.atom_word) is tuple
             and type(record.statement) is str and bool(record.statement),
             "bridge record schema is malformed")
    _require(len(record.atom_word) <= MAX_ATOM_WORD_LENGTH,
             "bridge atom word exceeds its fixed length cap")
    _require(all(type(word) is int for word in record.atom_word),
             "bridge atom word contains a non-exact integer")
    _require(all(0 < word < (1 << 1_000) for word in record.atom_word),
             "bridge atom word is zero or outside the gadget coordinate range")
    registered_words = frozenset(
        sum(1 << coordinate for coordinate in support)
        for support in load_primary_atoms()
    )
    _require(all(word in registered_words for word in record.atom_word),
             "bridge atom word contains an unregistered move")
    primary_type = type(record.primary_witness)
    _require(primary_type in WITNESS_TYPES,
             "bridge primary witness type is undeclared")
    _require(record.branch_id == EXPECTED_BRANCH[primary_type],
             "bridge branch does not match its witness class")
    _require(record.declared_relation_kind == EXPECTED_KIND[primary_type],
             "bridge relation-kind field does not match its witness class")
    primary = _revalidate_witness(record.primary_witness)
    summary = relation_summary(primary)
    _require(summary["relation_kind"] == record.declared_relation_kind,
             "relations.py independently reported a different relation kind")

    result: dict[str, object] = {
        "record_id": record.record_id,
        "branch_id": record.branch_id,
        "disposition": record.disposition,
        "witness_type": primary_type.__name__,
        "relation_kind": record.declared_relation_kind,
        "relations_py_rechecked": True,
    }
    if primary_type in (
        PresentationGaugeWitness, IsotropyEquivalenceWitness,
        ReversibleSyzygyWitness, DirectedReductionWitness,
    ):
        source_state = _chart_state(primary.source)
        target_state = _chart_state(primary.target)
        word_boundary = 0
        for word in record.atom_word:
            word_boundary ^= word
        _require(word_boundary == source_state ^ target_state,
                 "bridge atom word XOR does not match its chart endpoints")
        result.update({
            "atom_word_length": len(record.atom_word),
            "chart_boundary_weight": (source_state ^ target_state).bit_count(),
            "word_boundary_matches_endpoints": True,
        })
    if primary_type in (PresentationGaugeWitness, IsotropyEquivalenceWitness):
        _require(record.disposition == "certified_implication"
                 and type(record.counterpart_witness) is ReversibleSyzygyWitness
                 and record.operation_certificate is None,
                 "equivalence-to-syzygy bridge lacks its typed counterpart")
        counterpart = _revalidate_witness(record.counterpart_witness)
        _require(counterpart.source == primary.source
                 and counterpart.target == primary.target,
                 "declared GF(2) equivalence does not map to registered atoms")
        if primary_type is PresentationGaugeWitness:
            _require(primary.source == primary.target and record.atom_word == (),
                     "GF(2) gauge bridge is not the forced identity")
        else:
            _require(primary.source != primary.target
                     and (source_state ^ target_state).bit_count() == 14
                     and len(record.atom_word) == 50,
                     "nontrivial isotropy bridge lost its certified chart word")
        result.update({
            "counterpart_witness_type": "ReversibleSyzygyWitness",
            "counterpart_relation_kind": counterpart.relation_kind,
            "gf2_gauge_unit_group_trivial": (
                primary_type is PresentationGaugeWitness
            ),
        })
    elif primary_type is ReversibleSyzygyWitness:
        _require(record.disposition == "certified_non_implication"
                 and record.counterpart_witness is None
                 and record.operation_certificate is None
                 and len(record.atom_word) == 1
                 and primary.source.slot_count != primary.target.slot_count,
                 "syzygy/isotropy nonimplication counterexample is incomplete")
        # Sandwich and factor-symmetry actions preserve the ordered slot count.
        result.update({
            "syzygy_holds": True,
            "isotropy_fails": True,
            "failure_witness": "slot-count 1 versus 2",
        })
    elif primary_type is DirectedReductionWitness:
        _require(record.disposition == "certified_implication"
                 and record.counterpart_witness is None
                 and record.operation_certificate is None
                 and len(record.atom_word) == 1
                 and primary.source.slot_count == 2
                 and primary.target.slot_count == 1,
                 "directed-reduction bridge has the wrong endpoint data")
        result.update({
            "source_weight": 2,
            "target_weight": 1,
            "endpoint_coboundary": -1,
            "endpoint_net_nonincreasing": True,
            "every_arrow_in_general_nonincreasing_claimed": False,
        })
    elif primary_type is RestrictionWitness:
        _require(record.disposition == "typed_no_implication_claim"
                 and record.counterpart_witness is None
                 and record.operation_certificate is None
                 and record.atom_word == (),
                 "restriction disposition gained an unsupported bridge")
        result["implication_claimed"] = False
    elif primary_type is OrbitDegenerationWitness:
        _require(record.disposition == "certified_non_implication"
                 and record.counterpart_witness is None
                 and type(record.operation_certificate)
                     is OrbitDegenerationCertificate
                 and primary.source_tensor.entries
                 and not primary.target_tensor.entries,
                 "degeneration/equivalence counterexample is not nonzero-to-zero")
        operation = record.operation_certificate
        rebuilt_operation = orbit_degeneration(primary, operation.action_matrices)
        _require(rebuilt_operation == operation
                 and operation.to_data()["generic_action_maps_invertible"] is True
                 and operation.to_data()["finite_specialization_limit"] is True,
                 "orbit-degeneration operation certificate failed reconstruction")
        # Coefficientwise family F(t)=t*source has F(0)=0; an invertible linear
        # action cannot send a nonzero tensor to zero.
        result.update({
            "degeneration_preorder_holds": True,
            "family": "F(t)=t*source, coefficientwise",
            "specialization_at_zero_is_target": True,
            "equivalence_fails": True,
            "failure_witness": "invertible actions preserve zero/nonzero",
            "operations_certificate_rechecked": True,
        })
    elif primary_type is BorderDecompositionWitness:
        _require(record.disposition == "typed_no_implication_claim"
                 and record.counterpart_witness is None
                 and type(record.operation_certificate)
                     is BorderDecompositionCertificate
                 and primary.rank_bound == 1
                 and primary.leading_order == 0,
                 "border disposition has malformed rank/leading-order data")
        operation = record.operation_certificate
        rebuilt_operation = border_decomposition(primary, operation.terms)
        _require(rebuilt_operation == operation
                 and operation.to_data()["scaled_leading_target_verified"] is True,
                 "border operation certificate failed reconstruction")
        result.update({
            "border_rank_bound": 1,
            "implication_claimed": False,
            "operations_certificate_rechecked": True,
        })
    else:  # pragma: no cover - guarded by the exact type table above
        raise RelationBridgeError("unreachable relation witness dispatch")
    return result


def bridge_inventory() -> list[dict[str, object]]:
    records = bridge_records()
    verified = tuple(verify_bridge_record(record) for record in records)
    by_branch: dict[str, list[str]] = {branch: [] for branch in SEMANTIC_BRANCHES}
    for record in verified:
        by_branch[record["branch_id"]].append(record["record_id"])  # type: ignore[index]
    _require(all(by_branch.values())
             and len(by_branch["DEGENERATION"]) == 2,
             "six-branch relation coverage is incomplete")
    return [{
        "semantic_branch": branch,
        "verified_witnesses": by_branch[branch],
    } for branch in SEMANTIC_BRANCHES]


def bridge_coverage_ledger() -> list[dict[str, object]]:
    """Compatibility alias for the compact mathematical inventory."""

    return bridge_inventory()


def relation_bridge_report() -> dict[str, object]:
    records = tuple(verify_bridge_record(record) for record in bridge_records())
    transition = verify_transition_bundle(transition_bundle())
    _require(transition["path_length"] == PATH_LENGTH,
             "transition bundle lost its pinned path")
    return {
        "schema_version": 1,
        "scope": BRIDGE_SCOPE,
        "semantic_branch_count": len(SEMANTIC_BRANCHES),
        "concrete_witness_class_count": len(WITNESS_TYPES),
        "semantic_branches": list(SEMANTIC_BRANCHES),
        "concrete_witness_classes": [kind.__name__ for kind in WITNESS_TYPES],
        "records": list(records),
        "witness_inventory": bridge_inventory(),
        "gauge_isotropy_declared_pair_count": 2,
        "gauge_isotropy_pairs_with_reversible_words": 2,
        "certified_nonimplications": [
            "reversible_syzygy_does_not_imply_isotropy",
            "orbit_degeneration_does_not_imply_equivalence",
        ],
        "directed_cost_statement": {
            "kind": "endpoint_net_coboundary",
            "pinned_path_weight_profile": transition["path_weight_profile"],
            "pinned_path_total": transition["path_total_cost_effect"],
            "pinned_path_stepwise_monotone_claimed": False,
        },
        "fixed_u2_gf2_inventory_complete": True,
        "general_relation_bridge_theorem_claimed": False,
    }


def main() -> None:
    report = relation_bridge_report()
    print(
        "relation bridges: PASS; "
        f"{report['concrete_witness_class_count']} witness classes in "
        f"{report['semantic_branch_count']} semantic branches"
    )
    print("fixed U2/GF(2) inventory complete; general-field bridge theorem open")


if __name__ == "__main__":
    main()


__all__ = [
    "BRIDGE_SCOPE", "RelationBridgeError", "RelationBridgeRecord",
    "SEMANTIC_BRANCHES", "WITNESS_TYPES", "bridge_coverage_ledger",
    "bridge_inventory",
    "bridge_records", "relation_bridge_report", "verify_bridge_record",
]
