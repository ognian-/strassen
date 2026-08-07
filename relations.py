"""Strictly separated relation and transition witness types.

The types in this module are intentionally incompatible.  Tensor equality,
reversibility, directionality, restriction, and degeneration are different
relations even when two concrete fixtures happen to share endpoints.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from equivalence import FactorSymmetryWitness, GaugeWitness, SandwichWitness
from exact_linalg import BaseRing
from tensor_scheme import (
    Decomposition, FactorSpace, RankOneTerm, Tensor, TensorSpace,
)


class RelationError(ValueError):
    """A relation witness is malformed or used in the wrong relation API."""


def _require_note(value: str, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise RelationError(f"{label} must be a nonempty string")
    return value


def _canonical_ring(value: object, label: str) -> BaseRing:
    if (type(value) is not BaseRing
            or type(value.kind) is not str
            or (value.modulus is not None and type(value.modulus) is not int)):
        raise RelationError(f"{label} requires canonical base-ring storage")
    try:
        return BaseRing(value.kind, value.modulus)
    except (TypeError, ValueError, AttributeError) as exc:
        raise RelationError(f"{label} has malformed base-ring storage") from exc


def _canonical_space(value: object, label: str) -> TensorSpace:
    if (type(value) is not TensorSpace
            or type(value.factors) is not tuple
            or type(value.name) is not str):
        raise RelationError(f"{label} requires canonical tensor-space storage")
    factors: list[FactorSpace] = []
    for factor in value.factors:
        if (type(factor) is not FactorSpace
                or type(factor.name) is not str
                or type(factor.basis) is not tuple
                or any(type(item) is not str for item in factor.basis)):
            raise RelationError(f"{label} requires canonical factor-space storage")
        try:
            factors.append(FactorSpace(factor.name, factor.basis))
        except (TypeError, ValueError, AttributeError) as exc:
            raise RelationError(f"{label} has malformed factor-space storage") from exc
    try:
        return TensorSpace(
            _canonical_ring(value.ring, label), tuple(factors), value.name
        )
    except (TypeError, ValueError, AttributeError) as exc:
        raise RelationError(f"{label} has malformed tensor-space storage") from exc


def _space_data(space: TensorSpace) -> tuple[object, ...]:
    return (
        space.ring.kind,
        space.ring.modulus,
        tuple((factor.name, factor.basis) for factor in space.factors),
        space.name,
    )


def _scalar_is_canonical(value: object, ring: BaseRing) -> bool:
    if ring.kind == "Q":
        return type(value) is Fraction
    return type(value) is int


def _canonical_decomposition(value: object, label: str) -> Decomposition:
    """Rebuild an exact decomposition without invoking caller-defined methods."""

    if (type(value) is not Decomposition
            or type(value.terms) is not tuple):
        raise RelationError(f"{label} requires an exact canonical Decomposition")
    canonical_space = _canonical_space(value.space, label)
    canonical_terms: list[RankOneTerm] = []
    for term in value.terms:
        if (type(term) is not RankOneTerm
                or type(term.factors) is not tuple):
            raise RelationError(f"{label} requires canonical rank-one terms")
        term_space = _canonical_space(term.space, label)
        if _space_data(term_space) != _space_data(canonical_space):
            raise RelationError(f"{label} term inhabits a different tensor space")
        if (any(type(factor) is not tuple for factor in term.factors)
                or any(not _scalar_is_canonical(scalar, canonical_space.ring)
                       for factor in term.factors for scalar in factor)):
            raise RelationError(f"{label} requires canonical rank-one factor storage")
        try:
            canonical_term = RankOneTerm(canonical_space, term.factors)
        except (TypeError, ValueError, AttributeError) as exc:
            raise RelationError(f"{label} has malformed rank-one term data") from exc
        if canonical_term.factors != term.factors:
            raise RelationError(f"{label} rank-one factors are not canonical")
        canonical_terms.append(canonical_term)
    try:
        return Decomposition(canonical_space, tuple(canonical_terms))
    except (TypeError, ValueError, AttributeError) as exc:
        raise RelationError(f"{label} has malformed decomposition data") from exc


def _decomposition_data_equal(left: Decomposition, right: Decomposition) -> bool:
    return (
        _space_data(left.space) == _space_data(right.space)
        and tuple(term.factors for term in left.terms)
        == tuple(term.factors for term in right.terms)
    )


def _canonical_tensor(value: object, label: str) -> Tensor:
    """Rebuild an exact sparse tensor after validating its concrete payload."""

    if type(value) is not Tensor:
        raise RelationError(f"{label} requires an exact canonical Tensor")
    canonical_space = _canonical_space(value.space, label)
    entries = value.entries
    if type(entries) is not tuple:
        raise RelationError(f"{label} requires canonical tensor entry storage")
    for entry in entries:
        if type(entry) is not tuple or len(entry) != 2:
            raise RelationError(f"{label} requires canonical tensor entries")
        coordinate, scalar = entry
        if (type(coordinate) is not tuple
                or any(type(index) is not int for index in coordinate)
                or not _scalar_is_canonical(scalar, canonical_space.ring)):
            raise RelationError(f"{label} requires canonical tensor entry payloads")
    try:
        canonical = Tensor(canonical_space, dict(entries))
    except (TypeError, ValueError, AttributeError) as exc:
        raise RelationError(f"{label} has malformed tensor data") from exc
    if canonical.entries != entries:
        raise RelationError(f"{label} tensor entries are not canonical")
    return canonical


def _tensor_data_equal(left: Tensor, right: Tensor) -> bool:
    return (
        _space_data(left.space) == _space_data(right.space)
        and left.entries == right.entries
    )


@dataclass(frozen=True)
class PresentationGaugeWitness:
    source: Decomposition
    target: Decomposition
    gauge: GaugeWitness

    def __post_init__(self) -> None:
        if type(self.gauge) is not GaugeWitness:
            raise RelationError("presentation gauge requires typed endpoints and gauge")
        source = _canonical_decomposition(self.source, "presentation-gauge source")
        target = _canonical_decomposition(self.target, "presentation-gauge target")
        object.__setattr__(self, "source", source)
        object.__setattr__(self, "target", target)
        try:
            image = _canonical_decomposition(
                self.gauge.apply(source), "presentation-gauge image"
            )
        except ValueError as exc:
            raise RelationError(str(exc)) from exc
        if not _decomposition_data_equal(image, target):
            raise RelationError("presentation gauge does not carry source to target")

    @property
    def relation_kind(self) -> str:
        return "presentation_gauge_equivalence"

    def inverse(self) -> "PresentationGaugeWitness":
        return PresentationGaugeWitness(self.target, self.source, self.gauge.inverse())


@dataclass(frozen=True)
class IsotropyEquivalenceWitness:
    source: Decomposition
    target: Decomposition
    distinguished_tensor: Tensor
    action: SandwichWitness | FactorSymmetryWitness

    def __post_init__(self) -> None:
        if type(self.action) not in (SandwichWitness, FactorSymmetryWitness):
            raise RelationError("isotropy equivalence requires a strict ambient action")
        source = _canonical_decomposition(self.source, "isotropy source")
        target = _canonical_decomposition(self.target, "isotropy target")
        distinguished = _canonical_tensor(
            self.distinguished_tensor, "isotropy distinguished tensor"
        )
        object.__setattr__(self, "source", source)
        object.__setattr__(self, "target", target)
        object.__setattr__(self, "distinguished_tensor", distinguished)
        if (_space_data(source.space) != _space_data(target.space)
                or _space_data(source.space) != _space_data(distinguished.space)):
            raise RelationError("isotropy endpoints and tensor require one ambient space")
        try:
            image = _canonical_decomposition(
                self.action.apply(source), "isotropy action image"
            )
            tensor_image = _canonical_tensor(
                self.action.apply_tensor(distinguished), "isotropy tensor image"
            )
        except ValueError as exc:
            raise RelationError(str(exc)) from exc
        if (not _decomposition_data_equal(image, target)
                or not _tensor_data_equal(tensor_image, distinguished)):
            raise RelationError("action is not the declared source/target isotropy")

    @property
    def relation_kind(self) -> str:
        return "isotropy_equivalence"

    def inverse(self) -> "IsotropyEquivalenceWitness":
        return IsotropyEquivalenceWitness(
            self.target, self.source, self.distinguished_tensor, self.action.inverse()
        )


@dataclass(frozen=True)
class ReversibleSyzygyWitness:
    source: Decomposition
    target: Decomposition
    move_id: str

    def __post_init__(self) -> None:
        source = _canonical_decomposition(self.source, "reversible-syzygy source")
        target = _canonical_decomposition(self.target, "reversible-syzygy target")
        object.__setattr__(self, "source", source)
        object.__setattr__(self, "target", target)
        _require_note(self.move_id, "syzygy move ID")
        source_tensor = _canonical_tensor(source.expand(), "reversible-syzygy source image")
        target_tensor = _canonical_tensor(target.expand(), "reversible-syzygy target image")
        if (_space_data(source.space) != _space_data(target.space)
                or not _tensor_data_equal(source_tensor, target_tensor)):
            raise RelationError("reversible syzygy endpoints must evaluate to one tensor")

    @property
    def relation_kind(self) -> str:
        return "reversible_syzygy_transition"

    def reverse(self) -> "ReversibleSyzygyWitness":
        return ReversibleSyzygyWitness(self.target, self.source, self.move_id)


@dataclass(frozen=True)
class DirectedReductionWitness:
    source: Decomposition
    target: Decomposition
    reduction_id: str

    def __post_init__(self) -> None:
        source = _canonical_decomposition(self.source, "directed-reduction source")
        target = _canonical_decomposition(self.target, "directed-reduction target")
        object.__setattr__(self, "source", source)
        object.__setattr__(self, "target", target)
        _require_note(self.reduction_id, "directed reduction ID")
        source_tensor = _canonical_tensor(source.expand(), "directed-reduction source image")
        target_tensor = _canonical_tensor(target.expand(), "directed-reduction target image")
        if (_space_data(source.space) != _space_data(target.space)
                or not _tensor_data_equal(source_tensor, target_tensor)):
            raise RelationError("directed reduction must preserve the evaluated tensor")
        if target.slot_count >= source.slot_count:
            raise RelationError("directed reduction must strictly decrease the slot count")

    @property
    def relation_kind(self) -> str:
        return "directed_reduction"


@dataclass(frozen=True)
class RestrictionWitness:
    source_tensor: Tensor
    target_tensor: Tensor
    operation_id: str

    def __post_init__(self) -> None:
        source = _canonical_tensor(self.source_tensor, "restriction source")
        target = _canonical_tensor(self.target_tensor, "restriction target")
        object.__setattr__(self, "source_tensor", source)
        object.__setattr__(self, "target_tensor", target)
        _require_note(self.operation_id, "restriction operation ID")
        if _space_data(source.space)[:2] != _space_data(target.space)[:2]:
            raise RelationError("restriction endpoints must use one coefficient field")

    @property
    def relation_kind(self) -> str:
        return "typed_factor_restriction"


@dataclass(frozen=True)
class OrbitDegenerationWitness:
    source_tensor: Tensor
    target_tensor: Tensor
    family_id: str

    def __post_init__(self) -> None:
        source = _canonical_tensor(self.source_tensor, "orbit-degeneration source")
        target = _canonical_tensor(self.target_tensor, "orbit-degeneration target")
        object.__setattr__(self, "source_tensor", source)
        object.__setattr__(self, "target_tensor", target)
        _require_note(self.family_id, "orbit-degeneration family ID")
        if _space_data(source.space) != _space_data(target.space):
            raise RelationError("orbit degeneration remains in one fixed ambient space")

    @property
    def relation_kind(self) -> str:
        return "orbit_degeneration"


@dataclass(frozen=True)
class BorderDecompositionWitness:
    target_tensor: Tensor
    rank_bound: int
    leading_order: int
    family_id: str

    def __post_init__(self) -> None:
        target = _canonical_tensor(self.target_tensor, "border-decomposition target")
        object.__setattr__(self, "target_tensor", target)
        if not target.entries:
            raise RelationError("border decomposition requires a nonzero target tensor")
        if type(self.rank_bound) is not int or self.rank_bound < 0:
            raise RelationError("border rank bound must be a nonnegative integer")
        if type(self.leading_order) is not int:
            raise RelationError("border leading order must be an integer")
        _require_note(self.family_id, "border-decomposition family ID")

    @property
    def relation_kind(self) -> str:
        return "border_decomposition"


EquivalenceRelationWitness = PresentationGaugeWitness | IsotropyEquivalenceWitness
TransitionWitness = (
    ReversibleSyzygyWitness | DirectedReductionWitness | RestrictionWitness
    | OrbitDegenerationWitness | BorderDecompositionWitness
)


def require_equivalence_witness(
    witness: object,
) -> PresentationGaugeWitness | IsotropyEquivalenceWitness:
    """Accept only the two declared equivalence witness classes, by exact type."""

    if type(witness) not in (PresentationGaugeWitness, IsotropyEquivalenceWitness):
        raise RelationError("this API requires an equivalence witness, not a transition")
    return witness  # type: ignore[return-value]


def _revalidate_equivalence_witness(
    witness: PresentationGaugeWitness | IsotropyEquivalenceWitness,
) -> PresentationGaugeWitness | IsotropyEquivalenceWitness:
    """Re-run exact semantic construction at the application trust boundary."""

    try:
        if type(witness) is PresentationGaugeWitness:
            return PresentationGaugeWitness(
                witness.source, witness.target, witness.gauge
            )
        if type(witness) is IsotropyEquivalenceWitness:
            return IsotropyEquivalenceWitness(
                witness.source,
                witness.target,
                witness.distinguished_tensor,
                witness.action,
            )
    except AttributeError as exc:
        raise RelationError(
            "equivalence witness lacks its declared concrete fields"
        ) from exc
    raise RelationError("this API requires an exact equivalence witness")


def apply_equivalence_witness(
    source: Decomposition,
    witness: object,
) -> Decomposition:
    unvalidated = require_equivalence_witness(witness)
    requested = _canonical_decomposition(source, "equivalence request source")
    typed = _revalidate_equivalence_witness(unvalidated)
    declared_source = _canonical_decomposition(
        typed.source, "equivalence witness source"
    )
    declared_target = _canonical_decomposition(
        typed.target, "equivalence witness target"
    )
    if not _decomposition_data_equal(requested, declared_source):
        raise RelationError("equivalence witness source does not match the request")
    return declared_target


def relation_summary(witness: object) -> dict[str, object]:
    allowed = (
        PresentationGaugeWitness, IsotropyEquivalenceWitness,
        ReversibleSyzygyWitness, DirectedReductionWitness, RestrictionWitness,
        OrbitDegenerationWitness, BorderDecompositionWitness,
    )
    if type(witness) not in allowed:
        raise RelationError("relation summary requires a declared strict witness type")
    return {
        "witness_type": type(witness).__name__,
        "relation_kind": witness.relation_kind,  # type: ignore[attr-defined]
        "equivalence_api_compatible": type(witness) in (
            PresentationGaugeWitness, IsotropyEquivalenceWitness
        ),
    }


__all__ = [
    "BorderDecompositionWitness", "DirectedReductionWitness",
    "EquivalenceRelationWitness", "IsotropyEquivalenceWitness",
    "OrbitDegenerationWitness", "PresentationGaugeWitness",
    "RelationError", "RestrictionWitness", "ReversibleSyzygyWitness",
    "TransitionWitness", "apply_equivalence_witness", "relation_summary",
    "require_equivalence_witness",
]
