"""Exact typed checker for one restriction/substitution step.

This verifies the finite algebra used by the classical substitution method:
apply typed factor maps to both a presentation and its target, remove precisely
the rank-one terms mapped to zero, and recheck the reduced presentation.  A
single checked step is not a universal elimination lemma or a lower-bound
certificate.

All report and verifier boundaries reconstruct exact objects from primitive
storage.  A source with a padded zero Brent slot is outside this checker's
declared nonzero-term locus and is rejected before applying the restriction.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from exact_linalg import BaseRing, ExactArithmeticError, Scalar
from operations import (
    ExactTensorPresentation,
    FactorRestriction,
    OperationError,
    RestrictionCertificate,
    factor_restriction_resource_preflight,
    restrict_presentation,
)
from relations import RelationError, RestrictionWitness
from scheme_io import canonical_matrix_format
from tensor_scheme import (
    AnalysisContext,
    Decomposition,
    FactorSpace,
    MatrixFormat,
    RankOneTerm,
    Tensor,
    TensorSpace,
)


U2_FORMAT = MatrixFormat(2, 2, 2)
U2_MATRIX_FORMAT_LABEL = canonical_matrix_format(U2_FORMAT)
MAX_SUBSTITUTION_SOURCE_SLOTS = 64
MAX_SUBSTITUTION_TEXT_LENGTH = 512
SUBSTITUTION_SCOPE = "single_exact_typed_restriction_step_only"
SUBSTITUTION_EQUIVALENCE_ACTION = (
    "none; a declared factor restriction is directional and is not an equivalence"
)
SUBSTITUTION_RELATION_KIND = "typed_factor_restriction"


class SubstitutionError(ValueError):
    """A substitution-step certificate is malformed or false."""


def _bounded_text(value: object, label: str) -> str:
    if (type(value) is not str or not value.strip()
            or len(value) > MAX_SUBSTITUTION_TEXT_LENGTH):
        raise SubstitutionError(f"{label} must be a nonempty bounded exact string")
    return value


def _canonical_ring(value: object) -> BaseRing:
    if type(value) is not BaseRing:
        raise SubstitutionError("substitution requires exact BaseRing storage")
    try:
        kind = value.kind
        modulus = value.modulus
    except AttributeError as exc:
        raise SubstitutionError("substitution coefficient-field fields are missing") from exc
    if (type(kind) is not str or kind not in {"Q", "GF"}
            or modulus is not None and type(modulus) is not int):
        raise SubstitutionError("substitution checker requires Q or GF(p)")
    try:
        return BaseRing(kind, modulus)
    except (ExactArithmeticError, TypeError, ValueError, AttributeError) as exc:
        raise SubstitutionError("substitution coefficient field is malformed") from exc


def _ring_key(ring: BaseRing) -> tuple[str, int | None]:
    return ring.kind, ring.modulus


def _canonical_scalar(value: object, ring: BaseRing, label: str) -> Scalar:
    expected_type = Fraction if ring.kind == "Q" else int
    if type(value) is not expected_type:
        raise SubstitutionError(f"{label} uses noncanonical scalar storage")
    try:
        canonical = ring.coerce(value)  # type: ignore[arg-type]
    except (ExactArithmeticError, TypeError, ValueError, AttributeError) as exc:
        raise SubstitutionError(f"{label} contains a malformed exact scalar") from exc
    if canonical != value:
        raise SubstitutionError(f"{label} changes under canonical field coercion")
    return canonical


def _canonical_format(value: object, label: str) -> MatrixFormat:
    if type(value) is not MatrixFormat:
        raise SubstitutionError(f"{label} requires exact MatrixFormat storage")
    try:
        dimensions = value.m, value.n, value.p
    except AttributeError as exc:
        raise SubstitutionError(f"{label} format fields are missing") from exc
    if any(type(dimension) is not int for dimension in dimensions):
        raise SubstitutionError(f"{label} format dimensions are noncanonical")
    try:
        return MatrixFormat(*dimensions)
    except (TypeError, ValueError, AttributeError) as exc:
        raise SubstitutionError(f"{label} format is malformed") from exc


def _format_key(value: MatrixFormat) -> tuple[int, int, int]:
    return value.m, value.n, value.p


def _space_key(space: object, label: str) -> tuple[object, ...]:
    if (type(space) is not TensorSpace
            or type(space.ring) is not BaseRing
            or type(space.factors) is not tuple
            or type(space.name) is not str):
        raise SubstitutionError(f"{label} tensor-space storage is noncanonical")
    ring = _canonical_ring(space.ring)
    factors = []
    for factor in space.factors:
        if (type(factor) is not FactorSpace
                or type(factor.name) is not str
                or type(factor.basis) is not tuple
                or any(type(item) is not str for item in factor.basis)):
            raise SubstitutionError(f"{label} factor-space storage is noncanonical")
        factors.append((factor.name, factor.basis))
    return _ring_key(ring), tuple(factors), space.name


def _canonical_decomposition(
    value: object,
    matrix_format: MatrixFormat,
    ring: BaseRing,
    *,
    label: str,
    require_nonzero: bool,
) -> Decomposition:
    if (type(value) is not Decomposition
            or type(value.space) is not TensorSpace
            or type(value.terms) is not tuple):
        raise SubstitutionError(f"{label} decomposition storage is noncanonical")
    if len(value.terms) > MAX_SUBSTITUTION_SOURCE_SLOTS:
        raise SubstitutionError(f"{label} exceeds the substitution slot ceiling")
    expected_space = matrix_format.tensor_space(ring)
    if _space_key(value.space, label) != _space_key(expected_space, label):
        raise SubstitutionError(f"{label} decomposition has the wrong ambient space")
    terms = []
    for term_index, term in enumerate(value.terms):
        if (type(term) is not RankOneTerm
                or type(term.space) is not TensorSpace
                or type(term.factors) is not tuple
                or len(term.factors) != 3
                or _space_key(term.space, label) != _space_key(expected_space, label)):
            raise SubstitutionError(f"{label} term storage is noncanonical")
        factors = []
        for factor_index, (factor, dimension) in enumerate(
            zip(term.factors, expected_space.dimensions)
        ):
            if type(factor) is not tuple or len(factor) != dimension:
                raise SubstitutionError(f"{label} factor storage is noncanonical")
            factors.append(tuple(
                _canonical_scalar(
                    scalar,
                    ring,
                    f"{label} term {term_index} factor {factor_index}",
                )
                for scalar in factor
            ))
        try:
            terms.append(RankOneTerm(expected_space, tuple(factors)))
        except (ExactArithmeticError, TypeError, ValueError, AttributeError) as exc:
            raise SubstitutionError(f"{label} term reconstruction failed") from exc
    try:
        rebuilt = Decomposition(expected_space, tuple(terms))
        if require_nonzero:
            rebuilt.require_nonzero_presentation()
    except (ExactArithmeticError, TypeError, ValueError, AttributeError) as exc:
        message = (
            f"{label} must contain only nonzero rank-one terms"
            if require_nonzero else f"{label} decomposition reconstruction failed"
        )
        raise SubstitutionError(message) from exc
    return rebuilt


def _tensor_key(value: Tensor) -> tuple[object, ...]:
    return _space_key(value.space, "tensor key"), value.entries


def _canonical_tensor(
    value: object,
    matrix_format: MatrixFormat,
    ring: BaseRing,
    *,
    label: str,
) -> Tensor:
    if type(value) is not Tensor:
        raise SubstitutionError(f"{label} requires exact Tensor storage")
    expected_space = matrix_format.tensor_space(ring)
    try:
        entries = value.entries
    except (TypeError, ValueError, AttributeError) as exc:
        raise SubstitutionError(f"{label} tensor entries are unavailable") from exc
    if (type(value.space) is not TensorSpace
            or _space_key(value.space, label) != _space_key(expected_space, label)
            or type(entries) is not tuple):
        raise SubstitutionError(f"{label} tensor storage is noncanonical")
    rebuilt_entries = []
    coordinates = set()
    for item in entries:
        if type(item) is not tuple or len(item) != 2:
            raise SubstitutionError(f"{label} tensor entry storage is noncanonical")
        coordinate, scalar = item
        if (type(coordinate) is not tuple
                or not expected_space.coordinate_is_valid(coordinate)
                or any(type(index) is not int for index in coordinate)
                or coordinate in coordinates):
            raise SubstitutionError(f"{label} tensor coordinate storage is noncanonical")
        coordinates.add(coordinate)
        coefficient = _canonical_scalar(scalar, ring, f"{label} coefficient")
        if ring.is_zero(coefficient):
            raise SubstitutionError(f"{label} stores an explicit zero coefficient")
        rebuilt_entries.append((coordinate, coefficient))
    try:
        rebuilt = Tensor(expected_space, dict(rebuilt_entries))
    except (ExactArithmeticError, TypeError, ValueError, AttributeError) as exc:
        raise SubstitutionError(f"{label} tensor reconstruction failed") from exc
    if tuple(rebuilt_entries) != rebuilt.entries:
        raise SubstitutionError(f"{label} tensor entries are not in canonical order")
    return rebuilt


def _canonical_presentation(
    value: object,
    *,
    label: str,
    expected_format: MatrixFormat | None = None,
    require_nonzero: bool,
    require_canonical_target: bool,
) -> ExactTensorPresentation:
    if type(value) is not ExactTensorPresentation:
        raise SubstitutionError(f"{label} must be an exact presentation")
    try:
        matrix_format = _canonical_format(value.matrix_format, label)
        if (expected_format is not None
                and _format_key(matrix_format) != _format_key(expected_format)):
            raise SubstitutionError(f"{label} has the wrong matrix format")
        if type(value.decomposition) is not Decomposition:
            raise SubstitutionError(f"{label} decomposition storage is noncanonical")
        ring = _canonical_ring(value.decomposition.space.ring)
        decomposition = _canonical_decomposition(
            value.decomposition,
            matrix_format,
            ring,
            label=label,
            require_nonzero=require_nonzero,
        )
        target = _canonical_tensor(
            value.target, matrix_format, ring, label=f"{label} target"
        )
        provenance = _bounded_text(value.provenance, f"{label} provenance")
        rebuilt = ExactTensorPresentation(
            decomposition, target, matrix_format, provenance
        )
        if require_canonical_target:
            canonical_target = matrix_format.canonical_target_tensor(ring)
            if _tensor_key(target) != _tensor_key(canonical_target):
                raise SubstitutionError(
                    f"{label} target is not canonical matrix multiplication"
                )
        return rebuilt
    except SubstitutionError:
        raise
    except (OperationError, ExactArithmeticError, TypeError, ValueError, AttributeError) as exc:
        raise SubstitutionError(f"{label} presentation is malformed") from exc


def _presentation_key(value: ExactTensorPresentation) -> tuple[object, ...]:
    return (
        _format_key(value.matrix_format),  # type: ignore[arg-type]
        _ring_key(value.ring),
        tuple(term.factors for term in value.decomposition.terms),
        _tensor_key(value.target),
        value.provenance,
    )


def _canonical_restriction(
    value: object,
    *,
    expected_ring: BaseRing | None = None,
    require_u2_source: bool,
) -> FactorRestriction:
    if type(value) is not FactorRestriction:
        raise SubstitutionError("substitution restriction must be exact FactorRestriction")
    try:
        source_format = _canonical_format(value.source_format, "restriction source")
        target_format = _canonical_format(value.target_format, "restriction target")
        ring = _canonical_ring(value.ring)
        factor_restriction_resource_preflight(source_format, target_format, ring)
        if require_u2_source and _format_key(source_format) != _format_key(U2_FORMAT):
            raise SubstitutionError("substitution restriction source must be canonical U2")
        if (expected_ring is not None
                and _ring_key(ring) != _ring_key(expected_ring)):
            raise SubstitutionError("restriction uses the wrong coefficient field")
        operation_id = _bounded_text(value.operation_id, "restriction operation ID")
        maps = value.factor_maps
        if type(maps) is not tuple or len(maps) != 3:
            raise SubstitutionError("restriction factor maps require an exact triple")
        rebuilt_maps = []
        for factor, matrix in enumerate(maps):
            rows = target_format.factor_dimensions[factor]
            columns = source_format.factor_dimensions[factor]
            if type(matrix) is not tuple or len(matrix) != rows:
                raise SubstitutionError("restriction factor-map rows are noncanonical")
            rebuilt_rows = []
            for row in matrix:
                if type(row) is not tuple or len(row) != columns:
                    raise SubstitutionError("restriction factor-map row is noncanonical")
                rebuilt_rows.append(tuple(
                    _canonical_scalar(value, ring, "restriction factor-map entry")
                    for value in row
                ))
            rebuilt_maps.append(tuple(rebuilt_rows))
        return FactorRestriction(
            source_format,
            target_format,
            ring,
            tuple(rebuilt_maps),  # type: ignore[arg-type]
            operation_id,
        )
    except SubstitutionError:
        raise
    except (OperationError, ExactArithmeticError, TypeError, ValueError, AttributeError) as exc:
        raise SubstitutionError("substitution restriction data are malformed") from exc


def _restriction_key(value: FactorRestriction) -> tuple[object, ...]:
    return (
        _format_key(value.source_format),
        _format_key(value.target_format),
        _ring_key(value.ring),
        value.factor_maps,
        value.operation_id,
    )


def _canonical_restriction_certificate(
    value: object,
) -> RestrictionCertificate:
    if type(value) is not RestrictionCertificate:
        raise SubstitutionError("restricted payload needs the exact certificate type")
    try:
        source = _canonical_presentation(
            value.source,
            label="restriction-certificate source",
            expected_format=U2_FORMAT,
            require_nonzero=True,
            require_canonical_target=True,
        )
        restriction = _canonical_restriction(
            value.restriction,
            expected_ring=source.ring,
            require_u2_source=True,
        )
        result = _canonical_presentation(
            value.result,
            label="restriction-certificate result",
            expected_format=restriction.target_format,
            require_nonzero=False,
            require_canonical_target=True,
        )
        witness = value.witness
        if type(witness) is not RestrictionWitness:
            raise SubstitutionError("restriction witness requires its exact type")
        source_tensor = _canonical_tensor(
            witness.source_tensor,
            U2_FORMAT,
            source.ring,
            label="restriction witness source",
        )
        target_tensor = _canonical_tensor(
            witness.target_tensor,
            restriction.target_format,
            source.ring,
            label="restriction witness target",
        )
        operation_id = _bounded_text(
            witness.operation_id, "restriction witness operation ID"
        )
        rebuilt_witness = RestrictionWitness(
            source_tensor, target_tensor, operation_id
        )
        return RestrictionCertificate(source, restriction, result, rebuilt_witness)
    except SubstitutionError:
        raise
    except (
        OperationError,
        RelationError,
        ExactArithmeticError,
        TypeError,
        ValueError,
        AttributeError,
    ) as exc:
        raise SubstitutionError("restricted certificate data are malformed") from exc


def _restriction_certificate_key(value: RestrictionCertificate) -> tuple[object, ...]:
    return (
        _presentation_key(value.source),
        _restriction_key(value.restriction),
        _presentation_key(value.result),
        (
            _tensor_key(value.witness.source_tensor),
            _tensor_key(value.witness.target_tensor),
            value.witness.operation_id,
        ),
    )


def _require_source(value: object) -> ExactTensorPresentation:
    source = _canonical_presentation(
        value,
        label="substitution source",
        expected_format=U2_FORMAT,
        require_nonzero=True,
        require_canonical_target=True,
    )
    if not 1 <= source.decomposition.slot_count <= MAX_SUBSTITUTION_SOURCE_SLOTS:
        raise SubstitutionError("substitution source exceeds its hard slot ceiling")
    return source


def _analysis_context(
    ring: BaseRing,
    source_format: MatrixFormat,
    target_format: MatrixFormat,
) -> AnalysisContext:
    canonical = _canonical_ring(ring)
    source = _canonical_format(source_format, "analysis-context source")
    target = _canonical_format(target_format, "analysis-context target")
    source_label = canonical_matrix_format(source)
    target_label = canonical_matrix_format(target)
    try:
        return AnalysisContext(
            base_ring=canonical.label,
            characteristic=canonical.characteristic,
            rank_kind="ordinary tensor-rank upper-bound under one restriction step",
            matrix_format=target_label,
            coefficient_locus=f"exact coefficients in {canonical.label}",
            support_locus="unrestricted source support; zero restriction images removed",
            term_locus="nonzero source rank-one terms",
            equivalence_group=SUBSTITUTION_EQUIVALENCE_ACTION,
            relation_kind=(
                f"{SUBSTITUTION_RELATION_KIND} {source_label} -> {target_label}"
            ),
        )
    except (TypeError, ValueError, AttributeError) as exc:
        raise SubstitutionError("substitution analysis context is malformed") from exc


@dataclass(frozen=True)
class SubstitutionStepCertificate:
    source: ExactTensorPresentation
    restriction: FactorRestriction
    restricted: RestrictionCertificate
    killed_slot_indices: tuple[int, ...]
    surviving_slot_indices: tuple[int, ...]
    reduced_result: ExactTensorPresentation
    scope: str = SUBSTITUTION_SCOPE

    def __post_init__(self) -> None:
        source = _require_source(self.source)
        restriction = _canonical_restriction(
            self.restriction,
            expected_ring=source.ring,
            require_u2_source=True,
        )
        restricted = _canonical_restriction_certificate(self.restricted)
        reduced = _canonical_presentation(
            self.reduced_result,
            label="substitution reduced result",
            expected_format=restriction.target_format,
            require_nonzero=True,
            require_canonical_target=True,
        )
        if (type(self.killed_slot_indices) is not tuple
                or type(self.surviving_slot_indices) is not tuple
                or any(type(index) is not int for index in
                       self.killed_slot_indices + self.surviving_slot_indices)
                or tuple(sorted(set(self.killed_slot_indices)))
                != self.killed_slot_indices
                or tuple(sorted(set(self.surviving_slot_indices)))
                != self.surviving_slot_indices
                or set(self.killed_slot_indices) & set(self.surviving_slot_indices)
                or set(self.killed_slot_indices) | set(self.surviving_slot_indices)
                != set(range(source.decomposition.slot_count))
                or type(self.scope) is not str or self.scope != SUBSTITUTION_SCOPE):
            raise SubstitutionError("substitution-step certificate schema is malformed")
        if (_format_key(restriction.source_format) != _format_key(U2_FORMAT)
                or _ring_key(restriction.ring) != _ring_key(source.ring)):
            raise SubstitutionError("substitution outer restriction invariants disagree")
        object.__setattr__(self, "source", source)
        object.__setattr__(self, "restriction", restriction)
        object.__setattr__(self, "restricted", restricted)
        object.__setattr__(self, "reduced_result", reduced)

    def to_data(self) -> dict[str, object]:
        certificate = _canonical_step(self)
        verification = verify_substitution_step(certificate)
        if not verification.valid:
            raise SubstitutionError("cannot serialize an unverified substitution step")
        return {
            "kind": "exact_typed_substitution_step",
            "analysis_context": _analysis_context(
                certificate.source.ring,
                certificate.restriction.source_format,
                certificate.restriction.target_format,
            ).to_json(),
            "source_format": certificate.restriction.source_format.to_json(),
            "target_format": certificate.restriction.target_format.to_json(),
            "source_slot_count": certificate.source.decomposition.slot_count,
            "killed_slot_count": len(certificate.killed_slot_indices),
            "surviving_slot_count": len(certificate.surviving_slot_indices),
            "restricted_presentation_upper_bound": (
                certificate.reduced_result.decomposition.slot_count
            ),
            "presentation_and_target_restricted": True,
            "zero_terms_removed_exactly": True,
            "scope": certificate.scope,
            "universal_elimination_lemma_proved": False,
            "source_lower_bound_proved": False,
        }


def _canonical_step(value: object) -> SubstitutionStepCertificate:
    if type(value) is not SubstitutionStepCertificate:
        raise SubstitutionError("substitution verifier requires the exact certificate type")
    try:
        return SubstitutionStepCertificate(
            value.source,
            value.restriction,
            value.restricted,
            value.killed_slot_indices,
            value.surviving_slot_indices,
            value.reduced_result,
            value.scope,
        )
    except SubstitutionError:
        raise
    except (TypeError, ValueError, AttributeError) as exc:
        raise SubstitutionError("substitution-step storage is malformed") from exc


@dataclass(frozen=True)
class SubstitutionStepVerification:
    valid: bool
    source_slot_count: int
    killed_slot_count: int
    surviving_slot_count: int
    restricted_target_verified: bool
    universal_elimination_lemma_proved: bool = False
    source_lower_bound_proved: bool = False

    def __post_init__(self) -> None:
        if (type(self.valid) is not bool
                or type(self.source_slot_count) is not int
                or self.source_slot_count < 0
                or type(self.killed_slot_count) is not int
                or self.killed_slot_count < 0
                or type(self.surviving_slot_count) is not int
                or self.surviving_slot_count < 0
                or type(self.restricted_target_verified) is not bool
                or type(self.universal_elimination_lemma_proved) is not bool
                or self.universal_elimination_lemma_proved is not False
                or type(self.source_lower_bound_proved) is not bool
                or self.source_lower_bound_proved is not False):
            raise SubstitutionError("substitution verification report is malformed")


def encode_substitution_step(
    source: ExactTensorPresentation,
    restriction: FactorRestriction,
) -> SubstitutionStepCertificate:
    typed_source = _require_source(source)
    typed_restriction = _canonical_restriction(
        restriction,
        expected_ring=typed_source.ring,
        require_u2_source=True,
    )
    try:
        restricted = restrict_presentation(typed_source, typed_restriction)
        mapped = restricted.result.decomposition
        killed = tuple(
            index for index, term in enumerate(mapped.terms) if not term.is_nonzero
        )
        surviving = tuple(
            index for index, term in enumerate(mapped.terms) if term.is_nonzero
        )
        reduced_decomposition = Decomposition(
            mapped.space, tuple(mapped.terms[index] for index in surviving)
        )
        reduced = ExactTensorPresentation(
            reduced_decomposition,
            restricted.result.target,
            restricted.result.matrix_format,
            f"substitution_reduced:{typed_restriction.operation_id}",
        )
        return SubstitutionStepCertificate(
            typed_source,
            typed_restriction,
            restricted,
            killed,
            surviving,
            reduced,
        )
    except SubstitutionError:
        raise
    except (OperationError, ExactArithmeticError, TypeError, ValueError, AttributeError) as exc:
        raise SubstitutionError("exact substitution-step construction failed") from exc


def verify_substitution_step(
    certificate: SubstitutionStepCertificate,
) -> SubstitutionStepVerification:
    canonical = _canonical_step(certificate)
    try:
        expected = encode_substitution_step(canonical.source, canonical.restriction)
    except SubstitutionError:
        return SubstitutionStepVerification(
            False,
            canonical.source.decomposition.slot_count,
            0,
            0,
            False,
        )
    try:
        expanded = expected.reduced_result.decomposition.expand()
        target_verified = (
            _tensor_key(expanded) == _tensor_key(expected.reduced_result.target)
            == _tensor_key(expected.restricted.result.target)
        )
        valid = (
            _presentation_key(canonical.source) == _presentation_key(expected.source)
            and _restriction_key(canonical.restriction)
            == _restriction_key(expected.restriction)
            and _restriction_certificate_key(canonical.restricted)
            == _restriction_certificate_key(expected.restricted)
            and canonical.killed_slot_indices == expected.killed_slot_indices
            and canonical.surviving_slot_indices == expected.surviving_slot_indices
            and _presentation_key(canonical.reduced_result)
            == _presentation_key(expected.reduced_result)
            and canonical.scope == expected.scope
            and target_verified
        )
        return SubstitutionStepVerification(
            valid,
            expected.source.decomposition.slot_count,
            len(expected.killed_slot_indices),
            len(expected.surviving_slot_indices),
            target_verified,
        )
    except (OperationError, ExactArithmeticError, TypeError, ValueError, AttributeError) as exc:
        raise SubstitutionError("substitution-step verification failed") from exc


__all__ = [
    "MAX_SUBSTITUTION_SOURCE_SLOTS", "SUBSTITUTION_EQUIVALENCE_ACTION",
    "SUBSTITUTION_RELATION_KIND", "SUBSTITUTION_SCOPE", "SubstitutionError",
    "SubstitutionStepCertificate", "SubstitutionStepVerification", "U2_FORMAT",
    "U2_MATRIX_FORMAT_LABEL", "encode_substitution_step",
    "verify_substitution_step",
]
