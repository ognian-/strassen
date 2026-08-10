"""Exact analysis and chart contexts for mathematical experiment outputs."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
import json

from exact_linalg import BaseRing
from scheme_io import (
    LiftMetadata,
    MAX_SCALAR_BITS,
    MAX_TERMS,
    SchemeDocument,
    SourceMetadata,
    scheme_from_data,
    scheme_to_data,
)
from tensor_scheme import (
    AnalysisContext,
    Decomposition,
    FactorSpace,
    MatrixFormat,
    RankOneTerm,
    TensorSpace,
)


MAX_CONTEXT_TEXT_LENGTH = 512

class ChartContextError(ValueError):
    """An analysis context, chart context, or source document is malformed."""


def _bounded_text(value: object, label: str) -> str:
    if (type(value) is not str or not value.strip()
            or len(value) > MAX_CONTEXT_TEXT_LENGTH):
        raise ChartContextError(f"{label} must be a nonempty bounded exact string")
    return value


def _sha256_text(value: object, label: str) -> str:
    digest = _bounded_text(value, label)
    if len(digest) != 64 or any(character not in "0123456789abcdef"
                                for character in digest):
        raise ChartContextError(f"{label} must be a lowercase hexadecimal SHA-256 digest")
    return digest


def _canonical_ring(value: object) -> BaseRing:
    if (type(value) is not BaseRing or type(value.kind) is not str
            or value.modulus is not None and type(value.modulus) is not int):
        raise ChartContextError("scheme-document ring storage is noncanonical")
    try:
        return BaseRing(value.kind, value.modulus)
    except (TypeError, ValueError, AttributeError) as exc:
        raise ChartContextError("scheme-document ring reconstruction failed") from exc


def _require_scalar_storage(value: object, ring: BaseRing, label: str) -> None:
    if ring.kind == "Q":
        if type(value) is not Fraction:
            raise ChartContextError(f"{label} must be an exact Fraction")
        if (value.numerator.bit_length() > MAX_SCALAR_BITS
                or value.denominator.bit_length() > MAX_SCALAR_BITS):
            raise ChartContextError(f"{label} exceeds the exact-scalar bit bound")
        return
    if type(value) is not int:
        raise ChartContextError(f"{label} must be an exact integer")
    if value.bit_length() > MAX_SCALAR_BITS:
        raise ChartContextError(f"{label} exceeds the exact-scalar bit bound")
    if ring.kind == "GF" and not 0 <= value < ring.characteristic:
        raise ChartContextError(f"{label} is not a canonical finite-field residue")


def canonical_scheme_document(value: object) -> SchemeDocument:
    """Rebuild an exact scheme document before deriving any chart identity.

    The normal interchange constructors intentionally accept compatible
    subclasses at some older boundaries.  Chart-bearing reports are stricter:
    every nested shell and scalar is checked before serialization, then the
    payload is decoded again through the public strict interchange format.
    """

    if (type(value) is not SchemeDocument
            or type(value.decomposition) is not Decomposition
            or type(value.matrix_format) is not MatrixFormat
            or type(value.context) is not AnalysisContext
            or type(value.source) is not SourceMetadata
            or type(value.lift) is not LiftMetadata):
        raise ChartContextError("chart identity requires an exact SchemeDocument")
    matrix_format = value.matrix_format
    if any(type(item) is not int for item in (
        matrix_format.m, matrix_format.n, matrix_format.p
    )):
        raise ChartContextError("scheme-document matrix-format storage is noncanonical")
    try:
        rebuilt_format = MatrixFormat(
            matrix_format.m, matrix_format.n, matrix_format.p
        )
    except (TypeError, ValueError, AttributeError) as exc:
        raise ChartContextError("scheme-document matrix format is malformed") from exc
    canonical_analysis_context(value.context)
    _bounded_text(value.source.label, "declared external source label")
    _sha256_text(value.source.sha256, "declared external source SHA-256")
    _bounded_text(value.lift.status, "scheme-document lift status")
    if value.lift.witness_sha256 is not None:
        _sha256_text(value.lift.witness_sha256, "scheme-document lift witness SHA-256")
    if value.lift.target_ring is not None:
        _canonical_ring(value.lift.target_ring)

    decomposition = value.decomposition
    if (type(decomposition.space) is not TensorSpace
            or type(decomposition.terms) is not tuple
            or len(decomposition.terms) > MAX_TERMS):
        raise ChartContextError("scheme-document decomposition storage is noncanonical")
    space = decomposition.space
    ring = _canonical_ring(space.ring)
    if (type(space.name) is not str or type(space.factors) is not tuple
            or len(space.factors) != 3):
        raise ChartContextError("scheme-document tensor-space storage is noncanonical")
    _bounded_text(space.name, "scheme-document tensor-space name")
    for factor_index, factor_space in enumerate(space.factors):
        if (type(factor_space) is not FactorSpace
                or type(factor_space.name) is not str
                or type(factor_space.basis) is not tuple):
            raise ChartContextError("scheme-document factor-space storage is noncanonical")
        _bounded_text(factor_space.name, f"factor-space {factor_index} name")
        for basis_index, basis_label in enumerate(factor_space.basis):
            _bounded_text(
                basis_label,
                f"factor-space {factor_index} basis label {basis_index}",
            )
    if space != rebuilt_format.tensor_space(ring):
        raise ChartContextError("scheme-document tensor space disagrees with its matrix format")
    for term_index, term in enumerate(decomposition.terms):
        if (type(term) is not RankOneTerm or type(term.space) is not TensorSpace
                or term.space != space or type(term.factors) is not tuple
                or len(term.factors) != 3):
            raise ChartContextError("scheme-document rank-one term storage is noncanonical")
        for factor_index, (factor, factor_space) in enumerate(
            zip(term.factors, space.factors)
        ):
            if type(factor) is not tuple or len(factor) != factor_space.dimension:
                raise ChartContextError("scheme-document factor-vector storage is noncanonical")
            for coefficient_index, coefficient in enumerate(factor):
                _require_scalar_storage(
                    coefficient,
                    ring,
                    f"term {term_index} factor {factor_index} coefficient {coefficient_index}",
                )
    try:
        data = scheme_to_data(value)
        rebuilt = scheme_from_data(data)
        if scheme_to_data(rebuilt) != data:
            raise ChartContextError("scheme-document round trip changed canonical storage")
    except ChartContextError:
        raise
    except (TypeError, ValueError, AttributeError, OverflowError) as exc:
        raise ChartContextError("scheme-document reconstruction failed") from exc
    return rebuilt


def _payload_sha256(value: object, label: str) -> str:
    try:
        payload = json.dumps(
            value,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=True,
            allow_nan=False,
        ).encode("utf-8")
        return sha256(payload).hexdigest()
    except (TypeError, ValueError, AttributeError, OverflowError, UnicodeError) as exc:
        raise ChartContextError(f"{label} digest construction failed") from exc


@dataclass(frozen=True)
class SchemeDocumentIdentity:
    """Verified internal identity, separate from declared source metadata."""

    verified_internal_document_sha256: str
    verified_internal_ordered_decomposition_sha256: str
    declared_external_source_label: str
    declared_external_source_sha256: str
    ordered_slot_count: int

    def __post_init__(self) -> None:
        document_digest = _sha256_text(
            self.verified_internal_document_sha256,
            "verified internal document SHA-256",
        )
        decomposition_digest = _sha256_text(
            self.verified_internal_ordered_decomposition_sha256,
            "verified internal ordered-decomposition SHA-256",
        )
        source_label = _bounded_text(
            self.declared_external_source_label,
            "declared external source label",
        )
        source_digest = _sha256_text(
            self.declared_external_source_sha256,
            "declared external source SHA-256",
        )
        if type(self.ordered_slot_count) is not int or self.ordered_slot_count < 0:
            raise ChartContextError("ordered slot count must be an exact nonnegative integer")
        object.__setattr__(self, "verified_internal_document_sha256", document_digest)
        object.__setattr__(
            self,
            "verified_internal_ordered_decomposition_sha256",
            decomposition_digest,
        )
        object.__setattr__(self, "declared_external_source_label", source_label)
        object.__setattr__(self, "declared_external_source_sha256", source_digest)

    def to_data(self) -> dict[str, object]:
        identity = canonical_scheme_document_identity(self)
        return {
            "verified_internal_document_sha256":
                identity.verified_internal_document_sha256,
            "verified_internal_ordered_decomposition_sha256":
                identity.verified_internal_ordered_decomposition_sha256,
            "declared_external_source_label":
                identity.declared_external_source_label,
            "declared_external_source_sha256":
                identity.declared_external_source_sha256,
            "ordered_slot_count": identity.ordered_slot_count,
        }

    @classmethod
    def from_data(cls, value: object) -> "SchemeDocumentIdentity":
        keys = {
            "verified_internal_document_sha256",
            "verified_internal_ordered_decomposition_sha256",
            "declared_external_source_label",
            "declared_external_source_sha256",
            "ordered_slot_count",
        }
        if type(value) is not dict or set(value) != keys:
            raise ChartContextError("source binding has missing or extra fields")
        try:
            return cls(
                value["verified_internal_document_sha256"],
                value["verified_internal_ordered_decomposition_sha256"],
                value["declared_external_source_label"],
                value["declared_external_source_sha256"],
                value["ordered_slot_count"],
            )
        except ChartContextError:
            raise
        except (TypeError, ValueError, AttributeError) as exc:
            raise ChartContextError("source-binding storage is malformed") from exc


def canonical_scheme_document_identity(value: object) -> SchemeDocumentIdentity:
    if type(value) is not SchemeDocumentIdentity:
        raise ChartContextError("source binding requires the exact identity type")
    try:
        return SchemeDocumentIdentity(
            value.verified_internal_document_sha256,
            value.verified_internal_ordered_decomposition_sha256,
            value.declared_external_source_label,
            value.declared_external_source_sha256,
            value.ordered_slot_count,
        )
    except ChartContextError:
        raise
    except (TypeError, ValueError, AttributeError) as exc:
        raise ChartContextError("source-binding storage is malformed") from exc


def scheme_document_identity(value: object) -> SchemeDocumentIdentity:
    """Hash the exact full document and its ordered decomposition separately."""

    document = canonical_scheme_document(value)
    try:
        data = scheme_to_data(document)
        decomposition_payload = {
            "kind": "ordered_matrix_multiplication_decomposition_identity",
            "schema_version": 1,
            "matrix_format": data["matrix_format"],
            "ring": data["ring"],
            "terms": data["terms"],
        }
    except (TypeError, ValueError, AttributeError) as exc:
        raise ChartContextError("scheme-document identity payload failed") from exc
    return SchemeDocumentIdentity(
        _payload_sha256(data, "full scheme document"),
        _payload_sha256(decomposition_payload, "ordered decomposition"),
        document.source.label,
        document.source.sha256,
        document.decomposition.slot_count,
    )


def canonical_analysis_context(value: object) -> AnalysisContext:
    """Rebuild an ``AnalysisContext`` from exact primitive storage.

    ``tensor_scheme.AnalysisContext`` predates the hostile-subclass boundary
    used by later phases and therefore accepts ``str`` subclasses.  Phase 7
    never trusts that permissive constructor directly at a verification
    boundary.
    """

    if type(value) is not AnalysisContext:
        raise ChartContextError("chart context requires the exact AnalysisContext type")
    fields: dict[str, object] = {}
    try:
        for key in AnalysisContext._KEYS:
            item = getattr(value, key)
            if key == "characteristic":
                if type(item) is int and item >= 0:
                    fields[key] = item
                    continue
                fields[key] = _bounded_text(item, "analysis-context characteristic")
                continue
            fields[key] = _bounded_text(item, f"analysis-context {key}")
    except (AttributeError, TypeError, ValueError) as exc:
        if isinstance(exc, ChartContextError):
            raise
        raise ChartContextError("analysis-context storage is malformed") from exc
    try:
        return AnalysisContext(**fields)  # type: ignore[arg-type]
    except (TypeError, ValueError, AttributeError) as exc:
        raise ChartContextError("analysis-context reconstruction failed") from exc


@dataclass(frozen=True)
class ChartContext:
    """Strict identity and coverage wrapper for representative-level data.

    ``AnalysisContext`` records the algebraic domain.  These additional fields
    make it impossible to omit which coordinate chart produced the data, how
    it was obtained, what support ceiling applies, or what population was (or
    was not) enumerated.
    """

    analysis_context: AnalysisContext
    chart_id: str
    provenance: str
    support_cap: int | str
    population_kind: str
    coverage_scope: str
    population_complete: bool
    syndrome_enforced: bool
    chart_only: bool = True
    descends_to_algorithm_equivalence: bool = False

    def __post_init__(self) -> None:
        analysis = canonical_analysis_context(self.analysis_context)
        chart_id = _bounded_text(self.chart_id, "chart ID")
        if not all(character.isalnum() or character in "._-" for character in chart_id):
            raise ChartContextError("chart ID contains an unsupported character")
        provenance = _bounded_text(self.provenance, "chart provenance")
        coverage = _bounded_text(self.coverage_scope, "chart coverage scope")
        cap = self.support_cap
        if type(cap) is int:
            if cap < 1:
                raise ChartContextError("integer support cap must be positive")
        elif type(cap) is str:
            if cap not in {"mixed_scoped_sections", "runtime_declared", "unrestricted"}:
                raise ChartContextError("unsupported symbolic support-cap declaration")
        else:
            raise ChartContextError("support cap must be an exact integer or explicit label")
        population = _bounded_text(self.population_kind, "population kind")
        if population not in {
            "finite_chart_subsets",
            "finite_field_orbits",
            "infinite_field_moduli_strata",
            "mixed_scoped_sections",
            "representative_support",
            "syndrome_valid_algorithms",
        }:
            raise ChartContextError("unsupported chart population kind")
        if (type(self.population_complete) is not bool
                or type(self.syndrome_enforced) is not bool
                or type(self.chart_only) is not bool
                or type(self.descends_to_algorithm_equivalence) is not bool):
            raise ChartContextError("chart coverage flags must be exact booleans")
        if self.chart_only is not True:
            raise ChartContextError("support-derived context must carry chart_only=true")
        if self.descends_to_algorithm_equivalence is not False:
            raise ChartContextError(
                "support-derived context cannot claim algorithm-equivalence descent"
            )
        if population == "syndrome_valid_algorithms" and not self.syndrome_enforced:
            raise ChartContextError("syndrome-valid population requires syndrome enforcement")
        if population == "finite_chart_subsets" and self.syndrome_enforced:
            raise ChartContextError("arbitrary chart-subset populations cannot imply a syndrome")
        object.__setattr__(self, "analysis_context", analysis)
        object.__setattr__(self, "chart_id", chart_id)
        object.__setattr__(self, "provenance", provenance)
        object.__setattr__(self, "support_cap", cap)
        object.__setattr__(self, "population_kind", population)
        object.__setattr__(self, "coverage_scope", coverage)

    def to_data(self) -> dict[str, object]:
        context = canonical_chart_context(self)
        return {
            "analysis_context": context.analysis_context.to_json(),
            "chart_id": context.chart_id,
            "provenance": context.provenance,
            "support_cap": context.support_cap,
            "population_kind": context.population_kind,
            "coverage_scope": context.coverage_scope,
            "population_complete": context.population_complete,
            "syndrome_enforced": context.syndrome_enforced,
            "chart_only": True,
            "descends_to_algorithm_equivalence": False,
        }


def canonical_chart_context(value: object) -> ChartContext:
    if type(value) is not ChartContext:
        raise ChartContextError("chart boundary requires the exact ChartContext type")
    try:
        return ChartContext(
            value.analysis_context,
            value.chart_id,
            value.provenance,
            value.support_cap,
            value.population_kind,
            value.coverage_scope,
            value.population_complete,
            value.syndrome_enforced,
            value.chart_only,
            value.descends_to_algorithm_equivalence,
        )
    except ChartContextError:
        raise
    except (AttributeError, TypeError, ValueError) as exc:
        raise ChartContextError("chart-context storage is malformed") from exc


def chart_context_from_data(value: object) -> ChartContext:
    """Decode a serialized chart context without accepting extensible shells."""

    keys = {
        "analysis_context",
        "chart_id",
        "provenance",
        "support_cap",
        "population_kind",
        "coverage_scope",
        "population_complete",
        "syndrome_enforced",
        "chart_only",
        "descends_to_algorithm_equivalence",
    }
    if type(value) is not dict or set(value) != keys:
        raise ChartContextError("serialized chart context has missing or extra fields")
    analysis_raw = value["analysis_context"]
    if type(analysis_raw) is not dict or set(analysis_raw) != set(AnalysisContext._KEYS):
        raise ChartContextError("serialized analysis context has missing or extra fields")
    try:
        analysis = canonical_analysis_context(AnalysisContext.from_json(analysis_raw))
        return ChartContext(
            analysis,
            value["chart_id"],
            value["provenance"],
            value["support_cap"],
            value["population_kind"],
            value["coverage_scope"],
            value["population_complete"],
            value["syndrome_enforced"],
            value["chart_only"],
            value["descends_to_algorithm_equivalence"],
        )
    except ChartContextError:
        raise
    except (TypeError, ValueError, AttributeError) as exc:
        raise ChartContextError("serialized chart-context reconstruction failed") from exc



__all__ = [
    "ChartContext", "ChartContextError", "MAX_CONTEXT_TEXT_LENGTH",
    "SchemeDocumentIdentity", "canonical_analysis_context",
    "canonical_chart_context", "canonical_scheme_document",
    "canonical_scheme_document_identity", "chart_context_from_data",
    "scheme_document_identity",
]
