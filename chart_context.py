"""Strict analysis contexts for every support-driven repository instrument.

The historical scripts listed here are evidence-bearing artifacts, not a
second public API.  Consumers must use the named import-safe entry point and
must retain the analysis context when serializing any support-derived output.
The manifest is deliberately closed: adding or removing a support instrument
requires an explicit source change and a Phase-7 review.
"""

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
MANIFEST_SCHEMA_VERSION = 1


class ChartContextError(ValueError):
    """A chart context or support-script manifest is malformed."""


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


@dataclass(frozen=True)
class SupportScriptContext:
    """Closed manifest row for one support-derived instrument."""

    filename: str
    canonical_module: str
    canonical_api: str
    instrument_kind: str
    chart_context: ChartContext
    runtime_specialization_required: bool
    historical_executable: bool
    support_outputs_chart_only: bool = True
    descends_to_quotient: bool = False
    topology_bridge_status: str = "not_applicable"

    def __post_init__(self) -> None:
        filename = _bounded_text(self.filename, "support-script filename")
        if ("/" in filename or "\\" in filename or not filename.endswith(".py")
                or filename in {".py", "..py"}):
            raise ChartContextError("support-script filename must be a plain Python basename")
        module = _bounded_text(self.canonical_module, "canonical module")
        api = _bounded_text(self.canonical_api, "canonical API")
        if (not module.replace("_", "a").isalnum()
                or not api.replace("_", "a").isalnum()):
            raise ChartContextError("canonical module and API must be simple identifiers")
        kind = _bounded_text(self.instrument_kind, "instrument kind")
        if kind not in {
            "bounded_chart_search",
            "chart_census",
            "chart_descent_witness",
            "chart_geometry",
            "chart_support_statistics",
            "finite_field_chart_action",
            "fixed_coset_instrument",
            "lift_instrument",
            "support_filtration",
            "support_gram_visualization",
        }:
            raise ChartContextError("unsupported support-instrument kind")
        context = canonical_chart_context(self.chart_context)
        for flag, label in (
            (self.runtime_specialization_required, "runtime-specialization flag"),
            (self.historical_executable, "historical-executable flag"),
            (self.support_outputs_chart_only, "chart-only flag"),
            (self.descends_to_quotient, "quotient-descent flag"),
        ):
            if type(flag) is not bool:
                raise ChartContextError(f"{label} must be an exact boolean")
        if self.support_outputs_chart_only is not True:
            raise ChartContextError("support-derived outputs must remain chart-only")
        if self.descends_to_quotient is not False:
            raise ChartContextError("support-derived outputs cannot claim quotient descent")
        topology = _bounded_text(self.topology_bridge_status, "topology bridge status")
        if topology not in {"OPEN", "not_applicable"}:
            raise ChartContextError("topology bridge status must be OPEN or not_applicable")
        if kind == "support_gram_visualization" and topology != "OPEN":
            raise ChartContextError("support-Gram visualization requires topology status OPEN")
        object.__setattr__(self, "filename", filename)
        object.__setattr__(self, "canonical_module", module)
        object.__setattr__(self, "canonical_api", api)
        object.__setattr__(self, "instrument_kind", kind)
        object.__setattr__(self, "chart_context", context)
        object.__setattr__(self, "topology_bridge_status", topology)

    @property
    def analysis_context(self) -> AnalysisContext:
        """Compatibility view; new callers should retain ``chart_context``."""

        return self.chart_context.analysis_context

    def to_data(self) -> dict[str, object]:
        row = _canonical_script_context(self)
        return {
            "filename": row.filename,
            "canonical_entrypoint": f"{row.canonical_module}.{row.canonical_api}",
            "instrument_kind": row.instrument_kind,
            "chart_context": row.chart_context.to_data(),
            "runtime_specialization_required": row.runtime_specialization_required,
            "historical_executable": row.historical_executable,
            "support_outputs_chart_only": True,
            "descends_to_quotient": False,
            "topology_bridge_status": row.topology_bridge_status,
        }


def _canonical_script_context(value: object) -> SupportScriptContext:
    if type(value) is not SupportScriptContext:
        raise ChartContextError("manifest row requires the exact SupportScriptContext type")
    try:
        return SupportScriptContext(
            value.filename,
            value.canonical_module,
            value.canonical_api,
            value.instrument_kind,
            value.chart_context,
            value.runtime_specialization_required,
            value.historical_executable,
            value.support_outputs_chart_only,
            value.descends_to_quotient,
            value.topology_bridge_status,
        )
    except ChartContextError:
        raise
    except (AttributeError, TypeError, ValueError) as exc:
        raise ChartContextError("support-script context storage is malformed") from exc


# This is the reviewed, exhaustive Phase-7 support-instrument inventory.  It
# intentionally includes import-safe newer modules as well as historical
# executables: the obligation attaches to support-derived output, not to age.
SUPPORT_SCRIPT_FILENAMES = (
    "audit1_factor_matroids.py",
    "chart_statistics.py",
    "coset_macwilliams.py",
    "delsarte_lp.py",
    "finite_normal_form.py",
    "gadget_group.py",
    "gadget_isotropy.py",
    "gadget_prop.py",
    "gadget_universe.py",
    "geometry_score.py",
    "hub_composition.py",
    "hub_uniform.py",
    "intrinsic_report.py",
    "isd_decode.py",
    "knot_invariants.py",
    "laderman_link.py",
    "lift_check.py",
    "linking_signed.py",
    "matrix_complex.py",
    "mixing_bound.py",
    "n3_experiment.py",
    "n3_sparse_tangent.py",
    "operad_dp.py",
    "orbit_census.py",
    "realization.py",
    "secondary_syzygies.py",
    "strassen_cube.py",
    "sufficiency.py",
    "support_filtration.py",
    "syzygy_basis.py",
    "syzygy_complex.py",
    "syzygy_graph.py",
    "terry_form_check.py",
    "tower_meinardus.py",
    "u2_classification.py",
    "uniform_search.py",
)


def _context(
    *,
    base_ring: str,
    characteristic: int | str,
    rank_kind: str,
    matrix_format: str,
    coefficient_locus: str,
    support_locus: str,
    term_locus: str,
    equivalence_group: str,
    relation_kind: str,
) -> AnalysisContext:
    return canonical_analysis_context(AnalysisContext(
        base_ring,
        characteristic,
        rank_kind,
        matrix_format,
        coefficient_locus,
        support_locus,
        term_locus,
        equivalence_group,
        relation_kind,
    ))


_GF2_U2_CONTEXT = _context(
    base_ring="GF(2)",
    characteristic=2,
    rank_kind="finite coordinate-dictionary presentation weight",
    matrix_format="<2,2,2>",
    coefficient_locus="binary coefficients in the enumerated chart dictionary",
    support_locus="declared U2 coordinate-support cap, usually at most two per factor",
    term_locus="finite subsets of enumerated nonzero rank-one chart columns",
    equivalence_group="identity or the declared 16-element cube-induced chart subgroup",
    relation_kind="coordinate-chart statistic or syndrome transition; not quotient equivalence",
)

_EXACT_U2_CONTEXT = _context(
    base_ring="declared exact ring (Z, Q, or GF(p))",
    characteristic="declared by invocation",
    rank_kind="ordered rank-one presentation slots",
    matrix_format="<2,2,2>",
    coefficient_locus="exact coefficients in the declared ring",
    support_locus="declared U2 coordinate chart; support is basis-dependent",
    term_locus="declared nonzero rank-one presentation locus",
    equivalence_group="declared generated tensor action; support data does not descend",
    relation_kind="representative-level support analysis",
)

_EXACT_GENERAL_CONTEXT = _context(
    base_ring="declared exact ring (Z, Q, or GF(p))",
    characteristic="declared by invocation",
    rank_kind="ordered rank-one presentation slots",
    matrix_format="declared <m,n,p> input",
    coefficient_locus="exact coefficients in the declared ring",
    support_locus="declared coordinate chart; support is basis-dependent",
    term_locus="declared rank-one presentation locus",
    equivalence_group="declared generated tensor action; support data does not descend",
    relation_kind="representative-level support analysis",
)

_MIXED_U3_CONTEXT = _context(
    base_ring="Z for exact witnesses; GF(2) only where explicitly labeled",
    characteristic="0 or 2 as section-declared",
    rank_kind="ordered U3 rank-one presentation slots or bounded chart-search weight",
    matrix_format="<3,3,3>",
    coefficient_locus="section-declared exact integer or binary coefficients",
    support_locus="declared U3 coordinate chart and explicit support cap",
    term_locus="nonzero rank-one terms inside the declared bounded instrument",
    equivalence_group="fixed coordinate chart; no quotient classification",
    relation_kind="bounded witness or experiment; no general U3 lift theorem",
)

_FIXED_COSET_CONTEXT = _context(
    base_ring="GF(2) for the fixed coset; Q only for an exact rational certificate",
    characteristic="2 for code data; 0 for separately verified rational certificates",
    rank_kind="fixed-coset Hamming weight or certificate bound",
    matrix_format="<2,2,2>",
    coefficient_locus="binary fixed-coset data with separately typed rational certificates",
    support_locus="declared finite U2 chart universe",
    term_locus="finite subsets subject to an explicit syndrome when validity is claimed",
    equivalence_group="declared finite chart subgroup only",
    relation_kind="bounded fixed-coset instrument; not a quotient classification",
)


def _row(
    filename: str,
    canonical_module: str,
    canonical_api: str,
    instrument_kind: str,
    context: AnalysisContext,
    *,
    runtime: bool = False,
    historical: bool = True,
    topology: str = "not_applicable",
    support_cap: int | str = "runtime_declared",
    population_kind: str = "representative_support",
    coverage_scope: str = "bounded caller-supplied or generated representative only",
    population_complete: bool = False,
    syndrome_enforced: bool = False,
) -> SupportScriptContext:
    chart_id = f"{filename[:-3]}_registered_chart"
    chart = ChartContext(
        context,
        chart_id,
        f"Phase-7 closed manifest row for {filename}; use {canonical_module}.{canonical_api}",
        support_cap,
        population_kind,
        coverage_scope,
        population_complete,
        syndrome_enforced,
    )
    return SupportScriptContext(
        filename,
        canonical_module,
        canonical_api,
        instrument_kind,
        chart,
        runtime,
        historical,
        True,
        False,
        topology,
    )


_SUPPORT_SCRIPT_ROWS = (
    _row("audit1_factor_matroids.py", "chart_statistics", "chart_statistics",
         "chart_descent_witness", _EXACT_U2_CONTEXT),
    _row("chart_statistics.py", "chart_statistics", "chart_statistics",
         "chart_support_statistics", _EXACT_GENERAL_CONTEXT, runtime=True,
         historical=False),
    _row("coset_macwilliams.py", "legacy_interfaces", "bounded_dual_shell",
         "fixed_coset_instrument", _FIXED_COSET_CONTEXT),
    _row("delsarte_lp.py", "legacy_interfaces", "delsarte_negative_result",
         "fixed_coset_instrument", _FIXED_COSET_CONTEXT),
    _row("finite_normal_form.py", "finite_normal_form", "finite_normal_form",
         "finite_field_chart_action", _GF2_U2_CONTEXT, historical=False,
         support_cap="unrestricted", population_kind="finite_field_orbits",
         coverage_scope="the declared finite GF(2) generated-action orbit of one input",
         population_complete=True),
    _row("gadget_group.py", "legacy_interfaces", "valid_syndrome_coset",
         "fixed_coset_instrument", _GF2_U2_CONTEXT, support_cap=2,
         population_kind="syndrome_valid_algorithms",
         coverage_scope="the declared finite U2 universe and explicit target syndrome",
         syndrome_enforced=True),
    _row("gadget_isotropy.py", "gadget_isotropy", "get_u2_isotropy",
         "finite_field_chart_action", _GF2_U2_CONTEXT, historical=False,
         support_cap=2, population_kind="finite_field_orbits",
         coverage_scope="all 16 elements of the verified cube-induced chart subgroup",
         population_complete=True),
    _row("gadget_prop.py", "gadget_prop", "evaluate_gadget_expression",
         "chart_geometry", _EXACT_GENERAL_CONTEXT, historical=False,
         support_cap="unrestricted"),
    _row("gadget_universe.py", "gadget_universe", "build_universe",
         "bounded_chart_search", _GF2_U2_CONTEXT, support_cap=2,
         population_kind="finite_chart_subsets",
         coverage_scope="all enumerated U2 support-cap-two chart columns",
         population_complete=True),
    _row("geometry_score.py", "chart_statistics", "chart_statistics",
         "chart_geometry", _GF2_U2_CONTEXT, support_cap=2),
    _row("hub_composition.py", "operations", "kronecker_product",
         "chart_geometry", _EXACT_GENERAL_CONTEXT),
    _row("hub_uniform.py", "gadget_prop", "evaluate_gadget_expression",
         "chart_geometry", _EXACT_U2_CONTEXT),
    _row("intrinsic_report.py", "intrinsic_report", "build_intrinsic_report",
         "chart_support_statistics", _EXACT_GENERAL_CONTEXT, runtime=True,
         historical=False,
         coverage_scope=(
             "all ordered slots of the supplied strict SchemeDocument when the "
             "optional final chart section is requested"
         ),
         population_complete=True),
    _row("isd_decode.py", "legacy_interfaces", "valid_syndrome_coset",
         "bounded_chart_search", _GF2_U2_CONTEXT, support_cap=2,
         population_kind="syndrome_valid_algorithms",
         coverage_scope="bounded Dumer search inside the declared U2 fixed syndrome coset",
         syndrome_enforced=True),
    _row("knot_invariants.py", "support_gram", "build_support_gram_visualization",
         "support_gram_visualization", _EXACT_U2_CONTEXT, topology="OPEN"),
    _row("laderman_link.py", "support_gram", "build_support_gram_visualization",
         "support_gram_visualization", _MIXED_U3_CONTEXT, topology="OPEN"),
    _row("lift_check.py", "u3_lift", "export_u3_lift_instance",
         "lift_instrument", _MIXED_U3_CONTEXT),
    _row("linking_signed.py", "support_gram", "build_support_gram_visualization",
         "support_gram_visualization", _EXACT_U2_CONTEXT, topology="OPEN"),
    _row("matrix_complex.py", "support_gram", "build_support_gram_visualization",
         "chart_geometry", _EXACT_GENERAL_CONTEXT, topology="OPEN"),
    _row("mixing_bound.py", "legacy_interfaces", "valid_syndrome_coset",
         "bounded_chart_search", _GF2_U2_CONTEXT, support_cap=2,
         population_kind="syndrome_valid_algorithms",
         coverage_scope="declared fixed-syndrome walk and bounded character sample",
         syndrome_enforced=True),
    _row("n3_experiment.py", "n3_experiment", "build_n3_corpus_report",
         "chart_support_statistics", _MIXED_U3_CONTEXT, runtime=True,
         historical=False, support_cap="unrestricted",
         coverage_scope="the four pinned cached U3 corpus entries when supplied"),
    _row("n3_sparse_tangent.py", "n3_sparse_tangent", "build_exact_q_tangent_report",
         "chart_geometry", _MIXED_U3_CONTEXT, runtime=True, historical=False,
         support_cap="unrestricted",
         coverage_scope=(
             "one decomposition-local U3 tangent input under explicit resource caps; "
             "unpinned and carrying no raw source identity"
         )),
    _row("operad_dp.py", "chart_statistics", "chart_statistics",
         "chart_support_statistics", _EXACT_GENERAL_CONTEXT, runtime=True,
         historical=False),
    _row("orbit_census.py", "legacy_interfaces", "valid_syndrome_coset",
         "chart_census", _GF2_U2_CONTEXT, support_cap=2,
         population_kind="finite_chart_subsets",
         coverage_scope="arbitrary subsets through declared weight cap under G16; no syndrome",
         population_complete=True),
    _row("realization.py", "realization", "realization_fingerprint",
         "chart_geometry", _EXACT_GENERAL_CONTEXT, runtime=True, historical=False,
         support_cap="unrestricted"),
    _row("secondary_syzygies.py", "secondary_syzygies", "higher_relation_certificate",
         "fixed_coset_instrument", _GF2_U2_CONTEXT, runtime=True, historical=False,
         support_cap=2, population_kind="finite_chart_subsets",
         coverage_scope="all 34,500 atoms of the fixed persisted short-move presentation",
         population_complete=True),
    _row("strassen_cube.py", "support_gram", "build_support_gram_visualization",
         "chart_geometry", _EXACT_U2_CONTEXT, topology="OPEN"),
    _row("sufficiency.py", "legacy_interfaces", "exact_conservation_profile",
         "bounded_chart_search", _GF2_U2_CONTEXT, support_cap=2,
         population_kind="finite_chart_subsets",
         coverage_scope="declared restriction scan of the finite U2 chart universe"),
    _row("support_filtration.py", "legacy_interfaces", "phase5_support_filtration",
         "support_filtration", _EXACT_U2_CONTEXT, runtime=True, historical=False),
    _row("syzygy_basis.py", "legacy_interfaces", "valid_syndrome_coset",
         "bounded_chart_search", _GF2_U2_CONTEXT, support_cap=2,
         population_kind="finite_chart_subsets",
         coverage_scope="all persisted weight-three/four moves plus a bounded beam"),
    _row("syzygy_complex.py", "secondary_syzygies", "higher_relation_certificate",
         "bounded_chart_search", _GF2_U2_CONTEXT, support_cap=2,
         population_kind="finite_chart_subsets",
         coverage_scope="low-weight skeleton of the fixed U2 support-cap-two presentation"),
    _row("syzygy_graph.py", "legacy_interfaces", "valid_syndrome_coset",
         "bounded_chart_search", _GF2_U2_CONTEXT, support_cap=2,
         population_kind="finite_chart_subsets",
         coverage_scope="complete persisted weight-three/four move set in the U2 chart",
         population_complete=True),
    _row("terry_form_check.py", "legacy_interfaces", "verify_lasserre_certificate",
         "fixed_coset_instrument", _FIXED_COSET_CONTEXT),
    _row("tower_meinardus.py", "legacy_interfaces", "syndrome_aware_tower",
         "chart_census", _GF2_U2_CONTEXT, support_cap=2,
         population_kind="finite_chart_subsets",
         coverage_scope="finite product-action arbitrary-subset counts for k=1..3 and weight<=14",
         population_complete=True),
    _row("u2_classification.py", "u2_classification", "classification_coverage",
         "chart_geometry", _EXACT_U2_CONTEXT, runtime=True, historical=False,
         support_cap="unrestricted",
         population_kind="infinite_field_moduli_strata",
         coverage_scope="bounded caller-supplied cases only; no complete moduli census"),
    _row("uniform_search.py", "legacy_interfaces", "valid_syndrome_coset",
         "bounded_chart_search", _GF2_U2_CONTEXT, support_cap=2,
         population_kind="syndrome_valid_algorithms",
         coverage_scope="bounded exact search in the finite U2 target syndrome coset",
         syndrome_enforced=True),
)


@dataclass(frozen=True)
class SupportScriptManifest:
    schema_version: int
    entries: tuple[SupportScriptContext, ...]
    complete: bool = True

    def __post_init__(self) -> None:
        if type(self.schema_version) is not int or self.schema_version != MANIFEST_SCHEMA_VERSION:
            raise ChartContextError("unsupported support-script manifest schema version")
        if type(self.entries) is not tuple:
            raise ChartContextError("support-script manifest entries must be a canonical tuple")
        entries = tuple(_canonical_script_context(item) for item in self.entries)
        filenames = tuple(item.filename for item in entries)
        if filenames != SUPPORT_SCRIPT_FILENAMES:
            raise ChartContextError("support-script manifest is missing, reordered, or expanded")
        if len(set(filenames)) != len(filenames):
            raise ChartContextError("support-script manifest contains duplicate filenames")
        if type(self.complete) is not bool or self.complete is not True:
            raise ChartContextError("support-script manifest must declare complete=true")
        object.__setattr__(self, "entries", entries)

    def to_data(self) -> dict[str, object]:
        manifest = _canonical_manifest(self)
        return {
            "schema_version": MANIFEST_SCHEMA_VERSION,
            "kind": "complete_support_script_chart_context_manifest",
            "complete": True,
            "entry_count": len(manifest.entries),
            "entries": [item.to_data() for item in manifest.entries],
        }


def _canonical_manifest(value: object) -> SupportScriptManifest:
    if type(value) is not SupportScriptManifest:
        raise ChartContextError("manifest verifier requires the exact manifest type")
    try:
        return SupportScriptManifest(value.schema_version, value.entries, value.complete)
    except ChartContextError:
        raise
    except (AttributeError, TypeError, ValueError) as exc:
        raise ChartContextError("support-script manifest storage is malformed") from exc


@dataclass(frozen=True)
class ChartContextVerification:
    valid: bool
    entry_count: int
    chart_only_count: int
    quotient_descent_count: int
    topology_open_count: int

    def __post_init__(self) -> None:
        if (type(self.valid) is not bool or self.valid is not True
                or type(self.entry_count) is not int or self.entry_count < 1
                or type(self.chart_only_count) is not int
                or type(self.quotient_descent_count) is not int
                or type(self.topology_open_count) is not int
                or self.chart_only_count != self.entry_count
                or self.quotient_descent_count != 0
                or not 0 <= self.topology_open_count <= self.entry_count):
            raise ChartContextError("chart-context verification result is malformed")


SUPPORT_SCRIPT_MANIFEST = SupportScriptManifest(
    MANIFEST_SCHEMA_VERSION,
    _SUPPORT_SCRIPT_ROWS,
)


def support_script_manifest() -> SupportScriptManifest:
    """Return a rebuilt immutable copy of the closed manifest."""

    return _canonical_manifest(SUPPORT_SCRIPT_MANIFEST)


def support_script_context(filename: object) -> SupportScriptContext:
    """Return the required context row for one exact historical basename."""

    name = _bounded_text(filename, "support-script filename")
    for entry in SUPPORT_SCRIPT_MANIFEST.entries:
        if entry.filename == name:
            return _canonical_script_context(entry)
    raise ChartContextError(f"unregistered support-based script {name!r}")


def chart_context_for(filename: object) -> ChartContext:
    """Return the strict identity/domain/coverage context for an instrument."""

    return canonical_chart_context(support_script_context(filename).chart_context)


def analysis_context_for(filename: object) -> AnalysisContext:
    """Return only the algebraic portion of a registered chart context."""

    return canonical_analysis_context(chart_context_for(filename).analysis_context)


def verify_support_script_manifest(value: object) -> ChartContextVerification:
    manifest = _canonical_manifest(value)
    return ChartContextVerification(
        True,
        len(manifest.entries),
        sum(item.support_outputs_chart_only for item in manifest.entries),
        sum(item.descends_to_quotient for item in manifest.entries),
        sum(item.topology_bridge_status == "OPEN" for item in manifest.entries),
    )


__all__ = [
    "ChartContext", "ChartContextError", "ChartContextVerification",
    "MANIFEST_SCHEMA_VERSION",
    "MAX_CONTEXT_TEXT_LENGTH", "SUPPORT_SCRIPT_FILENAMES",
    "SUPPORT_SCRIPT_MANIFEST", "SchemeDocumentIdentity", "SupportScriptContext",
    "SupportScriptManifest", "analysis_context_for", "canonical_analysis_context",
    "canonical_chart_context", "canonical_scheme_document",
    "canonical_scheme_document_identity", "chart_context_for",
    "chart_context_from_data", "scheme_document_identity", "support_script_context",
    "support_script_manifest", "verify_support_script_manifest",
]
