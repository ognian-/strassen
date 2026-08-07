"""Strict interchange for exact matrix-multiplication decompositions.

The JSON format is deliberately small and versioned.  It records the base
ring and every analysis-context field, plus source provenance and lift status.
Rational scalars are encoded as reduced ``{"numerator": n, "denominator": d}``
objects; integers and finite-field residues are JSON integers.

The publication parser accepts a bounded, non-executable grammar: every
nonblank line is exactly

    (integer linear form)*(integer linear form)*(integer linear form)

with the first, second, and third forms using ``aij``, ``bjk``, and ``cik``
variables respectively.  Formats with multidigit indices use an underscore,
for example ``a1_11`` and ``a11_1``.  No Python expression evaluation is used.

Before factor labels or coefficient vectors are allocated, interchange inputs
are checked against the exported factor-dimension and total-scalar bounds.
Before a verified relation expands any terms or constructs its canonical target,
the target support and total sparse-product counts are each capped at 25,000.
Every exact interchange scalar is also capped uniformly by bit length.  The cap
is derived from the existing 1,000-decimal-digit publication limit and applies
to integers, finite-field JSON representatives, and both rational components.
One payload validator guards document construction, verified-context helpers,
and serialization before coefficient expansion or output coercion.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
import json
from math import gcd
from pathlib import Path
import re
from typing import Mapping, Sequence

from exact_linalg import BaseRing, ExactArithmeticError, Q, Scalar, Z
from tensor_scheme import (
    AnalysisContext,
    Decomposition,
    MatrixFormat,
    RankOneTerm,
    TensorTypeError,
)


SCHEMA_VERSION = 1
SCHEMA_KIND = "matrix_multiplication_decomposition"
MAX_SOURCE_BYTES = 1_000_000
MAX_JSON_BYTES = 4_000_000
MAX_TERMS = 10_000
MAX_FORM_CHARACTERS = 16_384
MAX_MONOMIALS_PER_FORM = 4_096
MAX_INTEGER_DIGITS = 1_000
MAX_SCALAR_BITS = (10 ** MAX_INTEGER_DIGITS).bit_length() - 1
MAX_FACTOR_DIMENSION = 10_000
MAX_TOTAL_FACTOR_DIMENSION = 30_000
MAX_INTERCHANGE_SCALARS = 1_000_000
MAX_CANONICAL_TARGET_COEFFICIENTS = 25_000
MAX_VERIFICATION_PRODUCTS = 25_000
RANK_KIND_PRESENTATION = "ordered Brent presentation slot count"
TERM_LOCUS_NONZERO = "nonzero rank-one terms"
TERM_LOCUS_SLOTS = "all Brent slots (zero factors allowed)"
RELATION_VERIFIED = "canonical matrix-multiplication equality (coefficientwise verified)"
RELATION_CANDIDATE = "unchecked matrix-multiplication candidate"
_SHA256_RE = re.compile(r"[0-9a-f]{64}")
_TERM_RE = re.compile(r"^\(([^()]*)\)\*\(([^()]*)\)\*\(([^()]*)\)$")


class SchemeIOError(ValueError):
    """Malformed, inconsistent, or out-of-bounds scheme input."""


def _require_exact_keys(value: object, keys: set[str], label: str) -> Mapping[str, object]:
    if not isinstance(value, dict) or set(value) != keys:
        raise SchemeIOError(f"{label} must have exactly {sorted(keys)!r}")
    return value


def _validate_sha256(value: object, label: str) -> str:
    if not isinstance(value, str) or _SHA256_RE.fullmatch(value) is None:
        raise SchemeIOError(f"{label} must be a lowercase hexadecimal SHA-256 digest")
    return value


def _require_integer_magnitude(value: int, label: str) -> None:
    if abs(value).bit_length() > MAX_SCALAR_BITS:
        raise SchemeIOError(
            f"{label} exceeds the {MAX_SCALAR_BITS}-bit exact-scalar bound"
        )


def _require_payload_scalar_magnitude(
    value: Scalar,
    ring: BaseRing,
    label: str,
) -> None:
    if ring.kind == "Q":
        if not isinstance(value, Fraction):
            raise SchemeIOError(f"{label} is not a normalized rational coefficient")
        _require_integer_magnitude(value.numerator, f"{label} numerator")
        _require_integer_magnitude(value.denominator, f"{label} denominator")
        return
    if not isinstance(value, int) or isinstance(value, bool):
        raise SchemeIOError(f"{label} is not a normalized {ring.label} coefficient")
    _require_integer_magnitude(value, label)


def _require_decomposition_scalar_bounds(decomposition: Decomposition) -> None:
    """Validate every payload scalar before expansion, coercion, or serialization."""

    if not isinstance(decomposition, Decomposition):
        raise SchemeIOError("scheme payload must be a Decomposition")
    ring = decomposition.space.ring
    for term_index, term in enumerate(decomposition.terms):
        for factor_index, factor in enumerate(term.factors):
            for coefficient_index, coefficient in enumerate(factor):
                _require_payload_scalar_magnitude(
                    coefficient,
                    ring,
                    f"term {term_index} factor {factor_index} "
                    f"coefficient {coefficient_index}",
                )


def source_sha256(source: str | bytes) -> str:
    """Return the digest of the exact source bytes used for provenance."""

    raw = source.encode("utf-8") if isinstance(source, str) else source
    if not isinstance(raw, bytes):
        raise SchemeIOError("source must be text or bytes")
    return sha256(raw).hexdigest()


def verify_source_hash(metadata: "SourceMetadata", source: str | bytes) -> None:
    """Reject source bytes that do not match the document's recorded digest."""

    if source_sha256(source) != metadata.sha256:
        raise SchemeIOError("source bytes do not match the recorded SHA-256 digest")


@dataclass(frozen=True)
class SourceMetadata:
    label: str
    sha256: str

    def __post_init__(self) -> None:
        if not isinstance(self.label, str) or not self.label.strip():
            raise SchemeIOError("source label must be nonempty")
        _validate_sha256(self.sha256, "source hash")

    def to_json(self) -> dict[str, str]:
        return {"label": self.label, "sha256": self.sha256}

    @classmethod
    def from_json(cls, value: object) -> "SourceMetadata":
        data = _require_exact_keys(value, {"label", "sha256"}, "source metadata")
        return cls(data["label"], data["sha256"])  # type: ignore[arg-type]


@dataclass(frozen=True)
class LiftMetadata:
    """Per-scheme lift declaration; it is metadata, not a proof by itself."""

    status: str
    target_ring: BaseRing | None = None
    witness_sha256: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.status, str) or not self.status.strip():
            raise SchemeIOError("lift status must be nonempty")
        if self.target_ring is not None and not isinstance(self.target_ring, BaseRing):
            raise SchemeIOError("lift target must be a BaseRing or null")
        if self.witness_sha256 is not None:
            _validate_sha256(self.witness_sha256, "lift witness hash")

    def to_json(self) -> dict[str, object]:
        return {
            "status": self.status,
            "target_ring": None if self.target_ring is None else self.target_ring.to_json(),
            "witness_sha256": self.witness_sha256,
        }

    @classmethod
    def from_json(cls, value: object) -> "LiftMetadata":
        data = _require_exact_keys(
            value, {"status", "target_ring", "witness_sha256"}, "lift metadata"
        )
        target_raw = data["target_ring"]
        try:
            target = None if target_raw is None else BaseRing.from_json(target_raw)
        except ExactArithmeticError as exc:
            raise SchemeIOError(str(exc)) from exc
        witness = data["witness_sha256"]
        if witness is not None and not isinstance(witness, str):
            raise SchemeIOError("lift witness hash must be a string or null")
        return cls(data["status"], target, witness)  # type: ignore[arg-type]


def canonical_matrix_format(matrix_format: MatrixFormat) -> str:
    return f"<{matrix_format.m},{matrix_format.n},{matrix_format.p}>"


def _enforce_interchange_bounds(
    matrix_format: MatrixFormat,
    term_count: int | None = None,
) -> None:
    dimensions = matrix_format.factor_dimensions
    if any(dimension > MAX_FACTOR_DIMENSION for dimension in dimensions):
        raise SchemeIOError(
            f"matrix format exceeds the {MAX_FACTOR_DIMENSION}-coordinate factor bound"
        )
    total_dimension = sum(dimensions)
    if total_dimension > MAX_TOTAL_FACTOR_DIMENSION:
        raise SchemeIOError(
            "matrix format exceeds the total factor-coordinate interchange bound"
        )
    if term_count is not None:
        if (not isinstance(term_count, int) or isinstance(term_count, bool)
                or term_count < 0):
            raise SchemeIOError("term count must be a nonnegative integer")
        if term_count > MAX_TERMS:
            raise SchemeIOError(f"scheme exceeds the {MAX_TERMS}-term interchange bound")
        if term_count * total_dimension > MAX_INTERCHANGE_SCALARS:
            raise SchemeIOError(
                f"scheme exceeds the {MAX_INTERCHANGE_SCALARS}-scalar interchange bound"
            )


def default_analysis_context(
    matrix_format: MatrixFormat,
    ring: BaseRing,
    *,
    coefficient_locus: str = "full coefficient space",
    support_locus: str = "unrestricted support",
    equivalence_group: str = "declared generated action",
) -> AnalysisContext:
    """Construct conservative metadata for an unchecked candidate payload."""

    return AnalysisContext(
        base_ring=ring.label,
        characteristic=ring.characteristic,
        rank_kind=RANK_KIND_PRESENTATION,
        matrix_format=canonical_matrix_format(matrix_format),
        coefficient_locus=coefficient_locus,
        support_locus=support_locus,
        term_locus=TERM_LOCUS_SLOTS,
        equivalence_group=equivalence_group,
        relation_kind=RELATION_CANDIDATE,
    )


def _require_canonical_equality(
    decomposition: Decomposition,
    matrix_format: MatrixFormat,
) -> None:
    target_coefficient_count = matrix_format.m * matrix_format.n * matrix_format.p
    if target_coefficient_count > MAX_CANONICAL_TARGET_COEFFICIENTS:
        raise SchemeIOError(
            "canonical target exceeds the bounded coefficientwise verification budget"
        )
    ring = decomposition.space.ring
    expansion_products = 0
    for term in decomposition.terms:
        term_products = 1
        for factor in term.factors:
            term_products *= sum(not ring.is_zero(value) for value in factor)
        expansion_products += term_products
        if expansion_products > MAX_VERIFICATION_PRODUCTS:
            raise SchemeIOError(
                "candidate exceeds the bounded coefficientwise verification budget"
            )
    if decomposition.expand() != matrix_format.canonical_target_tensor(ring):
        raise SchemeIOError("candidate does not equal the canonical matrix-multiplication target")


def verified_analysis_context(
    decomposition: Decomposition,
    matrix_format: MatrixFormat,
    *,
    coefficient_locus: str = "full coefficient space",
    support_locus: str = "unrestricted support",
    equivalence_group: str = "declared generated action",
) -> AnalysisContext:
    """Verify the canonical target coefficientwise before claiming equality."""

    if not isinstance(matrix_format, MatrixFormat):
        raise SchemeIOError("verified context requires a MatrixFormat")
    _require_decomposition_scalar_bounds(decomposition)
    ring = decomposition.space.ring
    _enforce_interchange_bounds(matrix_format, decomposition.slot_count)
    if decomposition.space != matrix_format.tensor_space(ring):
        raise SchemeIOError("decomposition does not match the matrix format")
    _require_canonical_equality(decomposition, matrix_format)
    return AnalysisContext(
        base_ring=ring.label,
        characteristic=ring.characteristic,
        rank_kind=RANK_KIND_PRESENTATION,
        matrix_format=canonical_matrix_format(matrix_format),
        coefficient_locus=coefficient_locus,
        support_locus=support_locus,
        term_locus=(TERM_LOCUS_NONZERO if decomposition.is_nonzero_presentation
                    else TERM_LOCUS_SLOTS),
        equivalence_group=equivalence_group,
        relation_kind=RELATION_VERIFIED,
    )


@dataclass(frozen=True)
class SchemeDocument:
    decomposition: Decomposition
    matrix_format: MatrixFormat
    context: AnalysisContext
    source: SourceMetadata
    lift: LiftMetadata

    def __post_init__(self) -> None:
        if (not isinstance(self.decomposition, Decomposition)
                or not isinstance(self.matrix_format, MatrixFormat)
                or not isinstance(self.context, AnalysisContext)):
            raise SchemeIOError("scheme document has untyped payload fields")
        if not isinstance(self.source, SourceMetadata):
            raise SchemeIOError("scheme document source must be SourceMetadata")
        if not isinstance(self.lift, LiftMetadata):
            raise SchemeIOError("scheme document lift must be LiftMetadata")
        _require_decomposition_scalar_bounds(self.decomposition)
        _enforce_interchange_bounds(self.matrix_format, self.decomposition.slot_count)
        ring = self.decomposition.space.ring
        expected_space = self.matrix_format.tensor_space(ring)
        if self.decomposition.space != expected_space:
            raise SchemeIOError("decomposition does not match the declared matrix format")
        if self.decomposition.slot_count > MAX_TERMS:
            raise SchemeIOError(f"scheme exceeds the {MAX_TERMS}-term interchange bound")
        if self.context.base_ring != ring.label:
            raise SchemeIOError("analysis context base ring disagrees with the payload")
        if self.context.characteristic != ring.characteristic:
            raise SchemeIOError("analysis context characteristic disagrees with the payload")
        if self.context.matrix_format != canonical_matrix_format(self.matrix_format):
            raise SchemeIOError("analysis context matrix format disagrees with the payload")
        if self.context.rank_kind != RANK_KIND_PRESENTATION:
            raise SchemeIOError(
                "rank kind must describe ordered presentation slots, not tensor rank"
            )
        if self.context.term_locus not in {TERM_LOCUS_NONZERO, TERM_LOCUS_SLOTS}:
            raise SchemeIOError("analysis context has an unsupported term locus")
        if (self.context.term_locus == TERM_LOCUS_NONZERO
                and not self.decomposition.is_nonzero_presentation):
            raise SchemeIOError("analysis context falsely claims the nonzero-term locus")
        if self.context.relation_kind == RELATION_VERIFIED:
            _require_canonical_equality(self.decomposition, self.matrix_format)
        elif self.context.relation_kind != RELATION_CANDIDATE:
            raise SchemeIOError("analysis context has an unsupported relation kind")

    @property
    def ring(self) -> BaseRing:
        return self.decomposition.space.ring


def _scalar_to_json(value: Scalar, ring: BaseRing) -> object:
    normalized = ring.coerce(value)
    if ring.kind != "Q":
        return int(normalized)
    fraction = Fraction(normalized)
    return {"numerator": fraction.numerator, "denominator": fraction.denominator}


def _scalar_from_json(value: object, ring: BaseRing) -> Scalar:
    if ring.kind != "Q":
        if not isinstance(value, int) or isinstance(value, bool):
            raise SchemeIOError(f"{ring.label} scalar must be a JSON integer")
        _require_integer_magnitude(value, f"{ring.label} JSON scalar")
        if ring.kind == "GF" and not 0 <= value < ring.characteristic:
            raise SchemeIOError("finite-field JSON scalar must be its canonical residue")
        try:
            return ring.coerce(value)
        except ExactArithmeticError as exc:
            raise SchemeIOError(str(exc)) from exc

    data = _require_exact_keys(value, {"numerator", "denominator"}, "rational scalar")
    numerator, denominator = data["numerator"], data["denominator"]
    if (not isinstance(numerator, int) or isinstance(numerator, bool)
            or not isinstance(denominator, int) or isinstance(denominator, bool)):
        raise SchemeIOError("rational numerator and denominator must be JSON integers")
    _require_integer_magnitude(numerator, "rational JSON numerator")
    _require_integer_magnitude(denominator, "rational JSON denominator")
    if denominator <= 0 or gcd(abs(numerator), denominator) != 1:
        raise SchemeIOError("rational scalar must be reduced with positive denominator")
    return Fraction(numerator, denominator)


def scheme_to_data(document: SchemeDocument) -> dict[str, object]:
    """Encode a document as a strict, JSON-compatible data object."""

    if not isinstance(document, SchemeDocument):
        raise SchemeIOError("scheme serialization requires a SchemeDocument")
    _require_decomposition_scalar_bounds(document.decomposition)
    ring = document.ring
    return {
        "schema_version": SCHEMA_VERSION,
        "kind": SCHEMA_KIND,
        "matrix_format": document.matrix_format.to_json(),
        "ring": ring.to_json(),
        "context": document.context.to_json(),
        "source": document.source.to_json(),
        "lift": document.lift.to_json(),
        "terms": [
            {"factors": [
                [_scalar_to_json(value, ring) for value in factor]
                for factor in term.factors
            ]}
            for term in document.decomposition.terms
        ],
    }


def scheme_from_data(value: object) -> SchemeDocument:
    """Decode strict version-1 scheme data, rejecting missing or extra fields."""

    data = _require_exact_keys(value, {
        "schema_version", "kind", "matrix_format", "ring", "context",
        "source", "lift", "terms",
    }, "scheme document")
    version = data["schema_version"]
    if (not isinstance(version, int) or isinstance(version, bool)
            or version != SCHEMA_VERSION):
        raise SchemeIOError(f"unsupported scheme schema version {data['schema_version']!r}")
    if data["kind"] != SCHEMA_KIND:
        raise SchemeIOError(f"unsupported scheme kind {data['kind']!r}")
    try:
        matrix_format = MatrixFormat.from_json(data["matrix_format"])
        ring = BaseRing.from_json(data["ring"])
        context = AnalysisContext.from_json(data["context"])
    except (ExactArithmeticError, TensorTypeError, TypeError) as exc:
        raise SchemeIOError(str(exc)) from exc
    terms_raw = data["terms"]
    if not isinstance(terms_raw, list):
        raise SchemeIOError("terms must be a JSON array")
    _enforce_interchange_bounds(matrix_format, len(terms_raw))
    space = matrix_format.tensor_space(ring)
    terms: list[RankOneTerm] = []
    for term_index, term_raw in enumerate(terms_raw):
        term_data = _require_exact_keys(term_raw, {"factors"}, f"term {term_index}")
        factors_raw = term_data["factors"]
        if not isinstance(factors_raw, list) or len(factors_raw) != 3:
            raise SchemeIOError(f"term {term_index} must have exactly three factors")
        factors: list[tuple[Scalar, ...]] = []
        for factor_index, (factor_raw, dimension) in enumerate(
            zip(factors_raw, matrix_format.factor_dimensions)
        ):
            if not isinstance(factor_raw, list) or len(factor_raw) != dimension:
                raise SchemeIOError(
                    f"term {term_index} factor {factor_index} has the wrong length"
                )
            factors.append(tuple(_scalar_from_json(item, ring) for item in factor_raw))
        try:
            terms.append(RankOneTerm(space, tuple(factors)))
        except (ExactArithmeticError, TensorTypeError) as exc:
            raise SchemeIOError(str(exc)) from exc
    return SchemeDocument(
        Decomposition(space, tuple(terms)),
        matrix_format,
        context,
        SourceMetadata.from_json(data["source"]),
        LiftMetadata.from_json(data["lift"]),
    )


def dumps_scheme(document: SchemeDocument, *, indent: int | None = 2) -> str:
    """Return deterministic UTF-8 JSON (keys sorted, no NaN values)."""

    return json.dumps(
        scheme_to_data(document), sort_keys=True, indent=indent,
        separators=(",", ":") if indent is None else None,
        allow_nan=False,
    ) + ("\n" if indent is not None else "")


def loads_scheme(source: str | bytes) -> SchemeDocument:
    raw = source.encode("utf-8") if isinstance(source, str) else source
    if not isinstance(raw, bytes):
        raise SchemeIOError("JSON source must be text or bytes")
    if len(raw) > MAX_JSON_BYTES:
        raise SchemeIOError(f"JSON input exceeds the {MAX_JSON_BYTES}-byte bound")
    try:
        text = raw.decode("utf-8")
        def reject_duplicate_keys(pairs: Sequence[tuple[str, object]]) -> dict[str, object]:
            result: dict[str, object] = {}
            for key, item in pairs:
                if key in result:
                    raise SchemeIOError(f"duplicate JSON object key {key!r}")
                result[key] = item
            return result

        def reject_nonfinite(token: str) -> object:
            raise SchemeIOError(f"non-finite JSON number {token!r} is forbidden")

        def parse_bounded_integer(token: str) -> int:
            digits = token[1:] if token.startswith("-") else token
            if len(digits) > MAX_INTEGER_DIGITS:
                raise SchemeIOError(
                    "JSON integer exceeds the bounded exact-scalar token length"
                )
            try:
                value = int(token)
            except ValueError as exc:
                raise SchemeIOError("invalid JSON integer") from exc
            _require_integer_magnitude(value, "JSON integer")
            return value

        value = json.loads(
            text,
            object_pairs_hook=reject_duplicate_keys,
            parse_constant=reject_nonfinite,
            parse_int=parse_bounded_integer,
        )
    except SchemeIOError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        raise SchemeIOError(f"invalid UTF-8 JSON: {exc}") from exc
    return scheme_from_data(value)


def load_scheme(path: str | Path) -> SchemeDocument:
    source_path = Path(path)
    with source_path.open("rb") as handle:
        raw = handle.read(MAX_JSON_BYTES + 1)
    return loads_scheme(raw)


def save_scheme(path: str | Path, document: SchemeDocument) -> None:
    """Write deterministic JSON.  Callers control overwrite policy."""

    Path(path).write_text(dumps_scheme(document), encoding="utf-8")


def _variable_vectors(matrix_format: MatrixFormat) -> tuple[dict[str, int], ...]:
    _enforce_interchange_bounds(matrix_format)
    space = matrix_format.tensor_space(Z)
    return tuple({label: index for index, label in enumerate(factor.basis)}
                 for factor in space.factors)


def _parse_linear_form(
    source: str,
    variables: Mapping[str, int],
    dimension: int,
    factor_label: str,
) -> tuple[int, ...]:
    compact = "".join(source.split())
    if not compact:
        raise SchemeIOError(f"{factor_label} linear form is empty")
    if len(compact) > MAX_FORM_CHARACTERS:
        raise SchemeIOError(f"{factor_label} linear form exceeds the character bound")
    pieces: list[tuple[int, str]] = []
    position = 0
    while position < len(compact):
        sign = 1
        if compact[position] in "+-":
            sign = -1 if compact[position] == "-" else 1
            position += 1
        elif position != 0:
            raise SchemeIOError(f"{factor_label} form is missing a plus or minus sign")
        end = position
        while end < len(compact) and compact[end] not in "+-":
            end += 1
        body = compact[position:end]
        if not body:
            raise SchemeIOError(f"{factor_label} form has an empty monomial")
        variable_start = next((index for index, character in enumerate(body)
                               if character.isalpha()), None)
        if variable_start is None:
            raise SchemeIOError(f"{factor_label} form uses an unknown or misplaced variable")
        coefficient_text = body[:variable_start]
        variable = body[variable_start:]
        if variable not in variables:
            raise SchemeIOError(f"{factor_label} form uses an unknown or misplaced variable")
        explicit_multiplication = coefficient_text.endswith("*")
        if explicit_multiplication:
            coefficient_text = coefficient_text[:-1]
            if not coefficient_text:
                raise SchemeIOError(
                    f"{factor_label} form has '*' without an integer coefficient"
                )
        if coefficient_text and re.fullmatch(r"[0-9]+", coefficient_text) is None:
            raise SchemeIOError(f"{factor_label} form has an invalid integer coefficient")
        if len(coefficient_text) > MAX_INTEGER_DIGITS:
            raise SchemeIOError(f"{factor_label} coefficient exceeds the digit bound")
        coefficient = int(coefficient_text) if coefficient_text else 1
        _require_integer_magnitude(coefficient, f"{factor_label} coefficient")
        if coefficient == 0:
            raise SchemeIOError(f"{factor_label} form contains a zero monomial")
        pieces.append((sign * coefficient, variable))
        if len(pieces) > MAX_MONOMIALS_PER_FORM:
            raise SchemeIOError(f"{factor_label} form exceeds the monomial bound")
        position = end
    vector = [0] * dimension
    for coefficient, variable in pieces:
        index = variables[variable]
        vector[index] += coefficient
        _require_integer_magnitude(vector[index], f"{factor_label} aggregate coefficient")
    if not any(vector):
        raise SchemeIOError(f"{factor_label} linear form cancels to zero")
    return tuple(vector)


def parse_published_expression(
    source: str | bytes,
    matrix_format: MatrixFormat,
    *,
    ring: BaseRing = Z,
) -> Decomposition:
    """Parse the bounded publication grammar and coerce it to ``ring``."""

    raw = source.encode("utf-8") if isinstance(source, str) else source
    if not isinstance(raw, bytes):
        raise SchemeIOError("published expression must be text or bytes")
    if len(raw) > MAX_SOURCE_BYTES:
        raise SchemeIOError(f"published expression exceeds the {MAX_SOURCE_BYTES}-byte bound")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise SchemeIOError("published expression must be UTF-8") from exc
    lines = text.splitlines()
    term_count = sum(bool("".join(line.split())) for line in lines)
    if term_count == 0:
        raise SchemeIOError("published expression contains no terms")
    _enforce_interchange_bounds(matrix_format, term_count)
    variables = _variable_vectors(matrix_format)
    integral_space = matrix_format.tensor_space(Z)
    terms: list[RankOneTerm] = []
    for line_number, line in enumerate(lines, 1):
        compact_line = "".join(line.split())
        if not compact_line:
            continue
        match = _TERM_RE.fullmatch(compact_line)
        if match is None:
            raise SchemeIOError(
                f"line {line_number} is not three parenthesized linear forms"
            )
        factors = tuple(
            _parse_linear_form(match.group(factor + 1), variables[factor],
                               matrix_format.factor_dimensions[factor],
                               ("aij", "bjk", "cik")[factor])
            for factor in range(3)
        )
        terms.append(RankOneTerm(integral_space, factors))
        if len(terms) > MAX_TERMS:
            raise SchemeIOError(f"published expression exceeds the {MAX_TERMS}-term bound")
    try:
        return Decomposition(integral_space, tuple(terms)).base_change(ring)
    except (ExactArithmeticError, TensorTypeError) as exc:
        raise SchemeIOError(str(exc)) from exc


def import_published_expression(
    source: str | bytes,
    matrix_format: MatrixFormat,
    *,
    source_label: str,
    ring: BaseRing = Z,
    context: AnalysisContext | None = None,
    lift: LiftMetadata | None = None,
    verify_target: bool = False,
) -> SchemeDocument:
    """Parse a publication fixture and attach honest provenance metadata.

    Imports are unchecked candidates with the broader zero-allowed slot locus
    unless ``verify_target`` requests a canonical coefficientwise check.
    """

    decomposition = parse_published_expression(source, matrix_format, ring=ring)
    verified_context = (
        verified_analysis_context(decomposition, matrix_format)
        if verify_target else None
    )
    return SchemeDocument(
        decomposition,
        matrix_format,
        context or verified_context or default_analysis_context(matrix_format, ring),
        SourceMetadata(source_label, source_sha256(source)),
        lift or LiftMetadata("integral source" if ring == Z else "not established"),
    )


__all__ = [
    "LiftMetadata", "MAX_CANONICAL_TARGET_COEFFICIENTS",
    "MAX_FACTOR_DIMENSION", "MAX_INTERCHANGE_SCALARS",
    "MAX_INTEGER_DIGITS", "MAX_JSON_BYTES", "MAX_SCALAR_BITS",
    "MAX_SOURCE_BYTES", "MAX_TERMS",
    "MAX_TOTAL_FACTOR_DIMENSION", "MAX_VERIFICATION_PRODUCTS",
    "RANK_KIND_PRESENTATION",
    "RELATION_CANDIDATE", "RELATION_VERIFIED",
    "SCHEMA_KIND", "SCHEMA_VERSION", "SchemeDocument", "SchemeIOError",
    "SourceMetadata", "TERM_LOCUS_NONZERO", "TERM_LOCUS_SLOTS",
    "canonical_matrix_format", "default_analysis_context",
    "dumps_scheme", "import_published_expression", "load_scheme", "loads_scheme",
    "parse_published_expression", "save_scheme", "scheme_from_data",
    "scheme_to_data", "source_sha256", "verified_analysis_context",
    "verify_source_hash",
]
