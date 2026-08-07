"""Bounded, import-safe interfaces for the reconciled legacy instruments.

The executable files from plans 1--3 remain historical artifacts.  This
module is the live Phase-7 API: computations are exact, explicitly bounded,
and return frozen results whose public verifiers reconstruct every claim.
Importing this module performs no legacy import, file access, network access,
printing, or computation.

None of the support-derived reports below is a quotient invariant.  Coverage
metadata distinguishes an exhaustive scan of a declared finite selection from
coverage of the ambient research problem, and every serializer emits
``nonclaims`` separately from verified claims.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
from json import dumps
from math import comb
from typing import TypeAlias

from chart_context import (
    ChartContext,
    canonical_analysis_context,
    canonical_chart_context,
    chart_context_for,
)
from tensor_scheme import AnalysisContext


SCHEMA_VERSION = 1
MAX_TEXT_LENGTH = 512
MAX_DUAL_INPUT_SUPPORT = 3
MAX_DUAL_CHARACTERS = 43_744
MAX_CONSERVATION_TERMS = 64
MAX_MASK_BITS = 4_096
MAX_LASSERRE_VARIABLES = 2_048
MAX_LASSERRE_LEVEL = 3
MAX_LASSERRE_AGGREGATE_ITEMS = 20_000
MAX_LASSERRE_TERMS = MAX_LASSERRE_AGGREGATE_ITEMS
MAX_LASSERRE_OPERATIONS = 250_000
MAX_LASSERRE_SCALAR_BITS = 4_096
MAX_COSET_COLUMNS = 1_024
MAX_COSET_WORK = 250_000
MAX_TOWER_LEVEL = 3
MAX_TOWER_POINTS = 256
MAX_TOWER_WORK = 250_000


class LegacyInterfaceError(ValueError):
    """A bounded request, stored result, or exact certificate is invalid."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise LegacyInterfaceError(message)


def _text(value: object, label: str) -> str:
    _require(
        type(value) is str
        and bool(value.strip())
        and len(value) <= MAX_TEXT_LENGTH,
        f"{label} must be a nonempty bounded exact string",
    )
    return value


def _exact_int(value: object, label: str, *, minimum: int = 0) -> int:
    _require(
        type(value) is int and value >= minimum,
        f"{label} must be an exact integer >= {minimum}",
    )
    return value


def _exact_bool(value: object, label: str) -> bool:
    _require(type(value) is bool, f"{label} must be an exact Boolean")
    return value


def _exact_fraction(value: object, label: str) -> Fraction:
    _require(type(value) is Fraction, f"{label} must be an exact Fraction")
    try:
        numerator = value.numerator
        denominator = value.denominator
    except (AttributeError, TypeError, ValueError) as exc:
        raise LegacyInterfaceError(f"{label} storage is malformed") from exc
    _require(
        type(numerator) is int
        and type(denominator) is int
        and denominator > 0,
        f"{label} primitive numerator/denominator storage is malformed",
    )
    try:
        rebuilt = Fraction(numerator, denominator)
    except (OverflowError, TypeError, ValueError, ZeroDivisionError) as exc:
        raise LegacyInterfaceError(f"{label} cannot be reconstructed exactly") from exc
    _require(
        rebuilt.numerator == numerator and rebuilt.denominator == denominator,
        f"{label} is not in canonical reduced form",
    )
    return value


def _strict_string_tuple(value: object, label: str) -> tuple[str, ...]:
    _require(type(value) is tuple, f"{label} must be an exact tuple")
    result = tuple(_text(item, f"{label} item") for item in value)
    _require(len(result) == len(set(result)), f"{label} contains duplicates")
    return result


def _stable_sha256(value: object) -> str:
    try:
        encoded = dumps(
            value,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=True,
        ).encode("ascii")
        return sha256(encoded).hexdigest()
    except (
        AttributeError,
        OverflowError,
        RecursionError,
        TypeError,
        UnicodeError,
        ValueError,
    ) as exc:
        raise LegacyInterfaceError("bounded canonical SHA-256 encoding failed") from exc


def _strict_sha256(value: object, label: str) -> str:
    _require(
        type(value) is str
        and len(value) == 64
        and all(character in "0123456789abcdef" for character in value),
        f"{label} must be a lowercase SHA-256 digest",
    )
    return value


def _fraction_data(value: Fraction) -> dict[str, int]:
    return {"numerator": value.numerator, "denominator": value.denominator}


def _runtime_chart_context(
    manifest_filename: str,
    *,
    chart_id: str,
    provenance: str,
    support_cap: int | str,
    population_kind: str,
    coverage_scope: str,
    population_complete: bool,
    syndrome_enforced: bool,
    analysis_context: AnalysisContext | None = None,
) -> ChartContext:
    """Specialize one closed manifest context without weakening its algebraic scope."""

    try:
        base = chart_context_for(manifest_filename)
        analysis = (
            base.analysis_context
            if analysis_context is None
            else canonical_analysis_context(analysis_context)
        )
        return canonical_chart_context(ChartContext(
            analysis,
            chart_id,
            provenance,
            support_cap,
            population_kind,
            coverage_scope,
            population_complete,
            syndrome_enforced,
            True,
            False,
        ))
    except (TypeError, ValueError, AttributeError) as exc:
        raise LegacyInterfaceError("runtime chart context is malformed") from exc


def _context_key(value: ChartContext) -> str:
    return _stable_sha256(canonical_chart_context(value).to_data())


_GENERIC_BINARY_SUPPORT_CONTEXT = canonical_analysis_context(AnalysisContext(
    "GF(2)",
    2,
    "finite binary support representative",
    "caller-supplied finite binary coordinate set",
    "binary support masks",
    "caller-supplied support representative under explicit bit and term caps",
    "nonzero supplied support masks",
    "identity; no quotient action",
    "representative-level support conservation statistic",
))

_GENERIC_BOOLEAN_CERTIFICATE_CONTEXT = canonical_analysis_context(AnalysisContext(
    "Q",
    0,
    "exact rational Boolean polynomial lower-bound certificate",
    "self-contained caller-supplied Boolean polynomial optimization problem",
    "exact rational coefficients",
    "squarefree Boolean monomials through the declared relaxation degree",
    "bounded sparse objective, equality multipliers, and SOS factors",
    "identity; no external problem symmetry is inferred",
    "exact SOS/ideal identity in the Boolean quotient",
))

_GENERIC_SYNDROME_CONTEXT = canonical_analysis_context(AnalysisContext(
    "GF(2)",
    2,
    "syndrome-valid finite subset Hamming weight",
    "caller-supplied finite binary syndrome space",
    "binary column selection",
    "bounded supplied column list and explicit target syndrome",
    "finite subsets through the declared Hamming-weight cap",
    "identity; no orbit quotient is computed",
    "exact fixed-syndrome subset census",
))


@dataclass(frozen=True)
class CoverageMetadata:
    """Exact coverage of one declared finite selection and its ambient scope."""

    scope: str
    selection_rule: str
    unit: str
    examined: int
    eligible: int
    ambient_total: int | None
    exhaustive_within_selection: bool
    exhaustive_for_ambient: bool

    def __post_init__(self) -> None:
        _text(self.scope, "coverage scope")
        _text(self.selection_rule, "coverage selection rule")
        _text(self.unit, "coverage unit")
        _exact_int(self.examined, "coverage examined")
        _exact_int(self.eligible, "coverage eligible")
        _require(
            self.examined <= self.eligible,
            "coverage examined count exceeds its eligible selection",
        )
        if self.ambient_total is not None:
            _exact_int(self.ambient_total, "coverage ambient total")
            _require(
                self.eligible <= self.ambient_total,
                "coverage selection exceeds the ambient domain",
            )
        _exact_bool(
            self.exhaustive_within_selection,
            "coverage exhaustive-within-selection flag",
        )
        _exact_bool(
            self.exhaustive_for_ambient,
            "coverage exhaustive-for-ambient flag",
        )
        if self.exhaustive_within_selection:
            _require(
                self.examined == self.eligible,
                "exhaustive selected coverage must examine every eligible item",
            )
        if self.exhaustive_for_ambient:
            _require(
                self.ambient_total is not None
                and self.exhaustive_within_selection
                and self.examined == self.ambient_total,
                "ambient coverage cannot be exhaustive for a strict selection",
            )

    def to_data(self) -> dict[str, object]:
        canonical = CoverageMetadata(
            self.scope,
            self.selection_rule,
            self.unit,
            self.examined,
            self.eligible,
            self.ambient_total,
            self.exhaustive_within_selection,
            self.exhaustive_for_ambient,
        )
        return {
            "scope": canonical.scope,
            "selection_rule": canonical.selection_rule,
            "unit": canonical.unit,
            "examined": canonical.examined,
            "eligible": canonical.eligible,
            "ambient_total": canonical.ambient_total,
            "exhaustive_within_selection": canonical.exhaustive_within_selection,
            "exhaustive_for_ambient": canonical.exhaustive_for_ambient,
        }


@dataclass(frozen=True)
class ResourceUsage:
    """Deterministic work and peak-storage accounting under fixed ceilings."""

    work_unit: str
    work_used: int
    work_limit: int
    peak_unit: str
    peak_used: int
    peak_limit: int
    scalar_bits_used: int = 0
    scalar_bits_limit: int = 0

    def __post_init__(self) -> None:
        _text(self.work_unit, "resource work unit")
        _exact_int(self.work_used, "resource work used")
        _exact_int(self.work_limit, "resource work limit")
        _require(
            self.work_used <= self.work_limit,
            "resource work exceeds its fixed limit",
        )
        _text(self.peak_unit, "resource peak unit")
        _exact_int(self.peak_used, "resource peak used")
        _exact_int(self.peak_limit, "resource peak limit")
        _require(
            self.peak_used <= self.peak_limit,
            "resource peak exceeds its fixed limit",
        )
        _exact_int(self.scalar_bits_used, "resource scalar bits used")
        _exact_int(self.scalar_bits_limit, "resource scalar bits limit")
        _require(
            self.scalar_bits_used <= self.scalar_bits_limit,
            "resource exact scalar exceeds its bit-length limit",
        )
        _require(
            (self.scalar_bits_used == 0) is (self.scalar_bits_limit == 0),
            "resource scalar-bit telemetry must be either absent or fully declared",
        )

    def to_data(self) -> dict[str, object]:
        canonical = ResourceUsage(
            self.work_unit,
            self.work_used,
            self.work_limit,
            self.peak_unit,
            self.peak_used,
            self.peak_limit,
            self.scalar_bits_used,
            self.scalar_bits_limit,
        )
        return {
            "work_unit": canonical.work_unit,
            "work_used": canonical.work_used,
            "work_limit": canonical.work_limit,
            "peak_unit": canonical.peak_unit,
            "peak_used": canonical.peak_used,
            "peak_limit": canonical.peak_limit,
            "scalar_bits_used": canonical.scalar_bits_used,
            "scalar_bits_limit": canonical.scalar_bits_limit,
        }


DUAL_NONCLAIMS = (
    "complete_dual_weight_shells",
    "exact_dual_distance_or_any_dual_distance_lower_bound",
    "coverage_of_inputs_above_the_declared_support_bound",
)


@dataclass(frozen=True)
class DualCharacterWitness:
    """Exact minimum-weight character observed in the bounded U2 dual scan."""

    scan_max_input_support: int
    input_support_coordinates: tuple[int, ...]
    input_word: int
    output_word: int
    sign: int
    output_weight: int

    def __post_init__(self) -> None:
        _exact_int(
            self.scan_max_input_support,
            "dual-witness scan support bound",
            minimum=1,
        )
        _require(
            self.scan_max_input_support <= MAX_DUAL_INPUT_SUPPORT,
            "dual-witness scan support bound exceeds the hard cap",
        )
        _require(
            type(self.input_support_coordinates) is tuple
            and 1 <= len(self.input_support_coordinates) <= self.scan_max_input_support,
            "dual-witness input support is malformed",
        )
        previous = -1
        for coordinate in self.input_support_coordinates:
            _exact_int(coordinate, "dual-witness input coordinate")
            _require(coordinate < 64, "dual-witness input coordinate is outside GF(2)^64")
            _require(coordinate > previous, "dual-witness input support is not sorted")
            previous = coordinate
        _exact_int(self.input_word, "dual-witness input word", minimum=1)
        _require(self.input_word.bit_length() <= 64, "dual-witness input word is too wide")
        _exact_int(self.output_word, "dual-witness output word", minimum=1)
        _require(self.output_word.bit_length() <= 1000, "dual-witness output word is too wide")
        _require(type(self.sign) is int and self.sign in {-1, 1}, "dual-witness sign is invalid")
        _exact_int(self.output_weight, "dual-witness output weight", minimum=1)

    def to_data(self) -> dict[str, object]:
        canonical = verify_dual_character_witness(self)
        return {
            "kind": "bounded_dual_character_witness",
            "scan_max_input_support": canonical.scan_max_input_support,
            "input_support_coordinates": list(canonical.input_support_coordinates),
            "input_word_hex": format(canonical.input_word, "016x"),
            "input_word_width_bits": 64,
            "output_word_hex": format(canonical.output_word, "0250x"),
            "output_word_width_bits": 1000,
            "bit_order": "least_significant_bit_is_coordinate_or_column_zero",
            "sign": canonical.sign,
            "output_weight": canonical.output_weight,
        }


def _dual_witness_key(value: DualCharacterWitness) -> tuple[object, ...]:
    return (
        value.scan_max_input_support,
        value.input_support_coordinates,
        value.input_word,
        value.output_word,
        value.sign,
        value.output_weight,
    )


def _recompute_dual_character_witness(
    max_input_support: int,
) -> DualCharacterWitness:
    _exact_int(max_input_support, "dual-witness support bound", minimum=1)
    _require(
        max_input_support <= MAX_DUAL_INPUT_SUPPORT,
        "dual-witness support bound exceeds the hard cap",
    )
    from gadget_universe import build_universe

    _, columns, goal, _, *_ = build_universe(2, cap=2)
    _require(len(columns) == 1000, "authoritative U2 dual-witness length changed")
    rows = []
    for coordinate in range(64):
        row = 0
        for column_index, column in enumerate(columns):
            if column >> coordinate & 1:
                row |= 1 << column_index
        rows.append(row)

    best: tuple[int, tuple[int, ...], int, int] | None = None
    for support in range(1, max_input_support + 1):
        for coordinates in combinations(range(64), support):
            input_word = sum(1 << coordinate for coordinate in coordinates)
            output_word = 0
            for coordinate in coordinates:
                output_word ^= rows[coordinate]
            candidate = (
                output_word.bit_count(),
                coordinates,
                input_word,
                output_word,
            )
            if best is None or candidate[:2] < best[:2]:
                best = candidate
    _require(best is not None, "dual-witness scan was vacuous")
    output_weight, coordinates, input_word, output_word = best

    direct_output = 0
    for column_index, column in enumerate(columns):
        if (column & input_word).bit_count() & 1:
            direct_output |= 1 << column_index
    _require(
        direct_output == output_word,
        "dual-witness row-XOR and direct character evaluation disagree",
    )
    sign = -1 if (goal & input_word).bit_count() & 1 else 1
    _require(
        coordinates == (0,) and input_word == 1 and sign == -1 and output_weight == 64,
        "reviewed lexicographically-first U2 minimum dual witness changed",
    )
    return DualCharacterWitness(
        max_input_support,
        coordinates,
        input_word,
        output_word,
        sign,
        output_weight,
    )


def verify_dual_character_witness(
    witness: DualCharacterWitness,
) -> DualCharacterWitness:
    _require(
        type(witness) is DualCharacterWitness,
        "dual-character verifier requires its exact witness type",
    )
    try:
        canonical = DualCharacterWitness(
            witness.scan_max_input_support,
            witness.input_support_coordinates,
            witness.input_word,
            witness.output_word,
            witness.sign,
            witness.output_weight,
        )
    except (AttributeError, TypeError, ValueError) as exc:
        raise LegacyInterfaceError("dual-character witness storage is malformed") from exc
    expected = _recompute_dual_character_witness(canonical.scan_max_input_support)
    _require(
        _dual_witness_key(canonical) == _dual_witness_key(expected),
        "dual-character witness does not recompute",
    )
    return expected


@dataclass(frozen=True)
class DualShellResult:
    input_dimension: int
    output_length: int
    max_input_support: int
    signed_shell_counts: tuple[tuple[int, int, int, int], ...]
    observed_minimum_output_weight: int
    minimum_witness: DualCharacterWitness
    context: ChartContext
    coverage: CoverageMetadata
    resources: ResourceUsage
    nonclaims: tuple[str, ...]

    def __post_init__(self) -> None:
        _exact_int(self.input_dimension, "dual input dimension", minimum=1)
        _exact_int(self.output_length, "dual output length", minimum=1)
        _exact_int(self.max_input_support, "dual input-support bound", minimum=1)
        _require(
            type(self.signed_shell_counts) is tuple,
            "dual signed shell counts must be an exact tuple",
        )
        previous: tuple[int, int] | None = None
        for row in self.signed_shell_counts:
            _require(
                type(row) is tuple and len(row) == 4,
                "dual shell rows must be exact four-tuples",
            )
            support, weight, positive, negative = row
            _exact_int(support, "dual row input support", minimum=1)
            _exact_int(weight, "dual row output weight")
            _exact_int(positive, "dual row positive count")
            _exact_int(negative, "dual row negative count")
            _require(positive + negative > 0, "dual shell row is empty")
            key = (support, weight)
            _require(previous is None or previous < key, "dual shell rows are not sorted")
            previous = key
        _exact_int(
            self.observed_minimum_output_weight,
            "observed dual output-weight minimum",
            minimum=1,
        )
        _require(
            type(self.minimum_witness) is DualCharacterWitness,
            "dual minimum witness type is invalid",
        )
        canonical_chart_context(self.context)
        _require(type(self.coverage) is CoverageMetadata, "dual coverage type is invalid")
        _require(type(self.resources) is ResourceUsage, "dual resources type is invalid")
        _strict_string_tuple(self.nonclaims, "dual nonclaims")

    def to_data(self) -> dict[str, object]:
        canonical = verify_dual_shell_result(self)
        return {
            "schema_version": SCHEMA_VERSION,
            "kind": "bounded_dual_shell",
            "chart_context": canonical.context.to_data(),
            "claims": {
                "input_dimension": canonical.input_dimension,
                "output_length": canonical.output_length,
                "max_input_support": canonical.max_input_support,
                "signed_shell_counts": [list(row) for row in canonical.signed_shell_counts],
                "observed_minimum_output_weight": (
                    canonical.observed_minimum_output_weight
                ),
                "minimum_witness": canonical.minimum_witness.to_data(),
                "conclusion": "dual_distance_at_most_observed_minimum",
            },
            "coverage": canonical.coverage.to_data(),
            "resources": canonical.resources.to_data(),
            "nonclaims": list(canonical.nonclaims),
        }


def _dual_key(value: DualShellResult) -> tuple[object, ...]:
    return (
        value.input_dimension,
        value.output_length,
        value.max_input_support,
        value.signed_shell_counts,
        value.observed_minimum_output_weight,
        _dual_witness_key(value.minimum_witness),
        _context_key(value.context),
        tuple(value.coverage.to_data().items()),
        tuple(value.resources.to_data().items()),
        value.nonclaims,
    )


def _compute_dual_shell(max_input_support: int) -> DualShellResult:
    _exact_int(max_input_support, "dual input-support bound", minimum=1)
    _require(
        max_input_support <= MAX_DUAL_INPUT_SUPPORT,
        f"dual input-support bound exceeds {MAX_DUAL_INPUT_SUPPORT}",
    )
    required = sum(comb(64, support) for support in range(1, max_input_support + 1))
    _require(required <= MAX_DUAL_CHARACTERS, "dual request exceeds the hard work cap")

    # Lazy imports keep module import silent and side-effect free.
    from coset_macwilliams import (
        DIM_T_U2,
        EXPECTED_SPARSE_NEGATIVE,
        EXPECTED_SPARSE_POSITIVE,
        echelon_basis,
        tensor_rows,
    )
    from gadget_universe import build_universe, pop

    _, columns, goal, _, *_ = build_universe(2, cap=2)
    _require(
        DIM_T_U2 == 64 and len(columns) == 1000,
        "authoritative U2 dual fixture dimensions changed",
    )
    rows = tensor_rows(columns, DIM_T_U2)
    _require(
        len(echelon_basis(rows)) == DIM_T_U2,
        "the U2 character map is no longer injective",
    )

    positive: dict[int, Counter[int]] = {}
    negative: dict[int, Counter[int]] = {}
    for support in range(1, max_input_support + 1):
        positive[support] = Counter()
        negative[support] = Counter()
        for coordinates in combinations(range(DIM_T_U2), support):
            input_word = 0
            row_word = 0
            for coordinate in coordinates:
                input_word |= 1 << coordinate
                row_word ^= rows[coordinate]
            destination = negative if pop(input_word & goal) & 1 else positive
            destination[support][pop(row_word)] += 1
        _require(
            positive[support] == EXPECTED_SPARSE_POSITIVE[support]
            and negative[support] == EXPECTED_SPARSE_NEGATIVE[support],
            f"registered support-{support} dual-shell fixture changed",
        )

    signed_counts = tuple(
        (support, weight, positive[support][weight], negative[support][weight])
        for support in range(1, max_input_support + 1)
        for weight in sorted(set(positive[support]) | set(negative[support]))
    )
    observed_minimum = min(row[1] for row in signed_counts)
    return DualShellResult(
        DIM_T_U2,
        len(columns),
        max_input_support,
        signed_counts,
        observed_minimum,
        _recompute_dual_character_witness(max_input_support),
        _runtime_chart_context(
            "coset_macwilliams.py",
            chart_id="u2_support3_dual_character_chart",
            provenance="authoritative build_universe(2, cap=2) U2 1000-column fixture",
            support_cap=2,
            population_kind="mixed_scoped_sections",
            coverage_scope=(
                f"all GF(2)^64 character inputs of Hamming support 1 through "
                f"{max_input_support}; not the ambient character population"
            ),
            population_complete=False,
            syndrome_enforced=False,
        ),
        CoverageMetadata(
            "nonzero GF(2)^64 character inputs for the U2 1000-column chart",
            f"Hamming support 1 through {max_input_support}",
            "character inputs",
            required,
            required,
            (1 << DIM_T_U2) - 1,
            True,
            False,
        ),
        ResourceUsage(
            "character images",
            required,
            MAX_DUAL_CHARACTERS,
            "cached tensor rows",
            DIM_T_U2,
            DIM_T_U2,
        ),
        DUAL_NONCLAIMS,
    )


def bounded_dual_shell(
    *,
    max_input_support: int = MAX_DUAL_INPUT_SUPPORT,
    work_limit: int = MAX_DUAL_CHARACTERS,
) -> DualShellResult:
    """Scan every U2 character inside a declared support bound (at most three).

    ``work_limit`` is a caller preflight ceiling.  The returned resource record
    uses the fixed public hard cap, so caller-chosen slack is never serialized
    as evidence.
    """

    _exact_int(max_input_support, "dual input-support bound", minimum=1)
    _require(
        max_input_support <= MAX_DUAL_INPUT_SUPPORT,
        f"dual input-support bound exceeds {MAX_DUAL_INPUT_SUPPORT}",
    )
    _exact_int(work_limit, "dual caller work limit", minimum=1)
    required = sum(comb(64, support) for support in range(1, max_input_support + 1))
    _require(required <= work_limit, "dual request exceeds the caller work limit")
    return _compute_dual_shell(max_input_support)


def verify_dual_shell_result(result: DualShellResult) -> DualShellResult:
    _require(type(result) is DualShellResult, "dual verifier requires its exact result type")
    try:
        canonical = DualShellResult(
            result.input_dimension,
            result.output_length,
            result.max_input_support,
            result.signed_shell_counts,
            result.observed_minimum_output_weight,
            result.minimum_witness,
            result.context,
            result.coverage,
            result.resources,
            result.nonclaims,
        )
    except (TypeError, AttributeError) as exc:
        raise LegacyInterfaceError("dual result storage is malformed") from exc
    witness = verify_dual_character_witness(canonical.minimum_witness)
    _require(
        witness.scan_max_input_support == canonical.max_input_support
        and witness.output_weight == canonical.observed_minimum_output_weight,
        "dual witness is not linked to the reported scan bound/minimum",
    )
    shell_row = next(
        (
            row
            for row in canonical.signed_shell_counts
            if row[0] == len(witness.input_support_coordinates)
            and row[1] == witness.output_weight
        ),
        None,
    )
    _require(shell_row is not None, "dual witness has no matching shell row")
    signed_count = shell_row[3] if witness.sign == -1 else shell_row[2]  # type: ignore[index]
    _require(signed_count > 0, "dual witness sign has zero reported shell multiplicity")
    expected = _compute_dual_shell(canonical.max_input_support)
    _require(_dual_key(canonical) == _dual_key(expected), "dual result does not recompute")
    return expected


CONSERVATION_NONCLAIMS = (
    "algorithm_or_quotient_invariant",
    "rank_lower_bound_or_weight_six_exclusion",
    "descent_outside_the_supplied_support_chart",
)


@dataclass(frozen=True)
class ConservationResult:
    masks: tuple[int, ...]
    goal: int
    input_sha256: str
    term_weights: tuple[int, ...]
    coverage_histogram: tuple[tuple[int, int], ...]
    support_sum: int
    goal_weight: int
    pair_overlap_weight: int
    parity_lower_bound: int
    tight_cover: bool
    context: ChartContext
    coverage: CoverageMetadata
    resources: ResourceUsage
    nonclaims: tuple[str, ...]

    def __post_init__(self) -> None:
        _require(type(self.masks) is tuple and self.masks, "conservation masks are invalid")
        _require(
            len(self.masks) <= MAX_CONSERVATION_TERMS,
            "conservation term count exceeds its hard cap",
        )
        for mask in self.masks:
            _exact_int(mask, "conservation mask", minimum=1)
            _require(mask.bit_length() <= MAX_MASK_BITS, "conservation mask is too wide")
        _exact_int(self.goal, "conservation goal", minimum=1)
        _require(self.goal.bit_length() <= MAX_MASK_BITS, "conservation goal is too wide")
        _strict_sha256(self.input_sha256, "conservation input digest")
        _require(
            type(self.term_weights) is tuple
            and len(self.term_weights) == len(self.masks)
            and all(type(value) is int and value > 0 for value in self.term_weights),
            "conservation term weights are malformed",
        )
        _require(type(self.coverage_histogram) is tuple, "coverage histogram is invalid")
        previous = 0
        for row in self.coverage_histogram:
            _require(type(row) is tuple and len(row) == 2, "coverage row is malformed")
            multiplicity, cells = row
            _exact_int(multiplicity, "coverage multiplicity", minimum=1)
            _exact_int(cells, "coverage cell count", minimum=1)
            _require(multiplicity > previous, "coverage histogram is not sorted")
            previous = multiplicity
        for value, label in (
            (self.support_sum, "conservation support sum"),
            (self.goal_weight, "conservation goal weight"),
            (self.pair_overlap_weight, "conservation overlap weight"),
            (self.parity_lower_bound, "conservation parity lower bound"),
        ):
            _exact_int(value, label)
        _exact_bool(self.tight_cover, "conservation tight-cover flag")
        canonical_chart_context(self.context)
        _require(type(self.coverage) is CoverageMetadata, "conservation coverage is invalid")
        _require(type(self.resources) is ResourceUsage, "conservation resources are invalid")
        _strict_string_tuple(self.nonclaims, "conservation nonclaims")

    def to_data(self) -> dict[str, object]:
        canonical = verify_conservation_result(self)
        return {
            "schema_version": SCHEMA_VERSION,
            "kind": "exact_support_chart_conservation_profile",
            "chart_context": canonical.context.to_data(),
            "inputs": {
                "masks_hex": [format(mask, "x") for mask in canonical.masks],
                "goal_hex": format(canonical.goal, "x"),
                "sha256": canonical.input_sha256,
            },
            "claims": {
                "term_weights": list(canonical.term_weights),
                "coverage_histogram": [list(row) for row in canonical.coverage_histogram],
                "support_sum": canonical.support_sum,
                "goal_weight": canonical.goal_weight,
                "pair_overlap_weight": canonical.pair_overlap_weight,
                "parity_lower_bound": canonical.parity_lower_bound,
                "tight_cover": canonical.tight_cover,
                "inequality_verified": (
                    canonical.pair_overlap_weight >= canonical.parity_lower_bound
                ),
                "equality_iff_tight_for_this_profile": (
                    (canonical.pair_overlap_weight == canonical.parity_lower_bound)
                    is canonical.tight_cover
                ),
                "chart_only": True,
            },
            "coverage": canonical.coverage.to_data(),
            "resources": canonical.resources.to_data(),
            "nonclaims": list(canonical.nonclaims),
        }


def _conservation_digest(masks: tuple[int, ...], goal: int) -> str:
    return _stable_sha256(
        {"masks_hex": [format(mask, "x") for mask in masks], "goal_hex": format(goal, "x")}
    )


def _conservation_key(value: ConservationResult) -> tuple[object, ...]:
    return (
        value.masks,
        value.goal,
        value.input_sha256,
        value.term_weights,
        value.coverage_histogram,
        value.support_sum,
        value.goal_weight,
        value.pair_overlap_weight,
        value.parity_lower_bound,
        value.tight_cover,
        _context_key(value.context),
        tuple(value.coverage.to_data().items()),
        tuple(value.resources.to_data().items()),
        value.nonclaims,
    )


def _canonical_masks(value: object, label: str) -> tuple[int, ...]:
    _require(type(value) is tuple and value, f"{label} must be a nonempty exact tuple")
    _require(len(value) <= MAX_CONSERVATION_TERMS, f"{label} exceeds the term cap")
    result = []
    for item in value:
        mask = _exact_int(item, f"{label} item", minimum=1)
        _require(mask.bit_length() <= MAX_MASK_BITS, f"{label} item exceeds the bit cap")
        result.append(mask)
    return tuple(result)


def exact_conservation_profile(masks: tuple[int, ...], goal: int) -> ConservationResult:
    """Compute the exact support-overlap conservation identity in one chart."""

    canonical_masks = _canonical_masks(masks, "conservation masks")
    canonical_goal = _exact_int(goal, "conservation goal", minimum=1)
    _require(canonical_goal.bit_length() <= MAX_MASK_BITS, "conservation goal exceeds bit cap")
    xor_total = 0
    coverage_by_cell: Counter[int] = Counter()
    for mask in canonical_masks:
        xor_total ^= mask
        remaining = mask
        while remaining:
            bit = remaining & -remaining
            coverage_by_cell[bit.bit_length() - 1] += 1
            remaining ^= bit
    _require(xor_total == canonical_goal, "support masks do not XOR to the declared goal")

    term_weights = tuple(mask.bit_count() for mask in canonical_masks)
    histogram_counter = Counter(coverage_by_cell.values())
    histogram = tuple(sorted(histogram_counter.items()))
    support_sum = sum(term_weights)
    goal_weight = canonical_goal.bit_count()
    _require((support_sum - goal_weight) % 2 == 0, "parity lower bound is not integral")
    parity_lower_bound = (support_sum - goal_weight) // 2
    pair_overlap = sum(
        (left & right).bit_count()
        for index, left in enumerate(canonical_masks)
        for right in canonical_masks[index + 1 :]
    )
    pair_from_profile = sum(comb(multiplicity, 2) * cells for multiplicity, cells in histogram)
    _require(pair_overlap == pair_from_profile, "pair-overlap accounting failed")
    _require(pair_overlap >= parity_lower_bound, "conservation inequality failed")
    tight = all(multiplicity <= 2 for multiplicity in coverage_by_cell.values())
    _require(
        (pair_overlap == parity_lower_bound) is tight,
        "conservation equality/tightness criterion failed",
    )
    pair_count = comb(len(canonical_masks), 2)
    return ConservationResult(
        canonical_masks,
        canonical_goal,
        _conservation_digest(canonical_masks, canonical_goal),
        term_weights,
        histogram,
        support_sum,
        goal_weight,
        pair_overlap,
        parity_lower_bound,
        tight,
        _runtime_chart_context(
            "knot_invariants.py",
            chart_id=f"runtime_support_profile_{_conservation_digest(canonical_masks, canonical_goal)[:16]}",
            provenance=(
                "caller-supplied nonzero support masks and goal bound by "
                f"SHA-256 {_conservation_digest(canonical_masks, canonical_goal)}"
            ),
            support_cap="runtime_declared",
            population_kind="representative_support",
            coverage_scope="all support cells and unordered term pairs in the supplied representative",
            population_complete=True,
            syndrome_enforced=False,
            analysis_context=_GENERIC_BINARY_SUPPORT_CONTEXT,
        ),
        CoverageMetadata(
            "pairwise intersections of the supplied support representative",
            "all unordered pairs of supplied nonzero masks",
            "mask pairs",
            pair_count,
            pair_count,
            pair_count,
            True,
            True,
        ),
        ResourceUsage(
            "pairwise mask intersections",
            pair_count,
            comb(MAX_CONSERVATION_TERMS, 2),
            "stored masks",
            len(canonical_masks),
            MAX_CONSERVATION_TERMS,
        ),
        CONSERVATION_NONCLAIMS,
    )


def verify_conservation_result(result: ConservationResult) -> ConservationResult:
    _require(
        type(result) is ConservationResult,
        "conservation verifier requires its exact result type",
    )
    try:
        canonical = ConservationResult(
            result.masks,
            result.goal,
            result.input_sha256,
            result.term_weights,
            result.coverage_histogram,
            result.support_sum,
            result.goal_weight,
            result.pair_overlap_weight,
            result.parity_lower_bound,
            result.tight_cover,
            result.context,
            result.coverage,
            result.resources,
            result.nonclaims,
        )
    except (TypeError, AttributeError) as exc:
        raise LegacyInterfaceError("conservation result storage is malformed") from exc
    _require(
        canonical.input_sha256 == _conservation_digest(canonical.masks, canonical.goal),
        "conservation input digest does not bind the stored masks and goal",
    )
    expected = exact_conservation_profile(canonical.masks, canonical.goal)
    _require(
        _conservation_key(canonical) == _conservation_key(expected),
        "conservation result does not recompute",
    )
    return expected


Polynomial: TypeAlias = tuple[tuple[int, Fraction], ...]
LASSERRE_NONCLAIMS = (
    "acceptance_of_floating_point_or_solver_status_output",
    "binding_to_the_U2_or_U3_rank_problem_without_a_separate_exact_reduction",
    "any_lower_bound_stronger_than_the_verified_claimed_constant",
)


def _lasserre_fraction_bits(value: object, label: str) -> int:
    _require(type(value) is Fraction, f"{label} must be an exact Fraction")
    try:
        numerator = value.numerator
        denominator = value.denominator
    except (AttributeError, TypeError, ValueError) as exc:
        raise LegacyInterfaceError(f"{label} primitive storage is malformed") from exc
    _require(
        type(numerator) is int
        and type(denominator) is int
        and denominator > 0,
        f"{label} primitive numerator/denominator storage is malformed",
    )
    bits = max(numerator.bit_length(), denominator.bit_length())
    _require(
        bits <= MAX_LASSERRE_SCALAR_BITS,
        f"{label} exceeds the {MAX_LASSERRE_SCALAR_BITS}-bit scalar ceiling",
    )
    try:
        rebuilt = Fraction(numerator, denominator)
    except (OverflowError, TypeError, ValueError, ZeroDivisionError) as exc:
        raise LegacyInterfaceError(f"{label} cannot be reconstructed exactly") from exc
    _require(
        rebuilt.numerator == numerator and rebuilt.denominator == denominator,
        f"{label} is not in canonical reduced form",
    )
    return bits


def _lasserre_storage_preflight(
    objective: object,
    constraints: object,
    constraint_multipliers: object,
    sos_polynomials: object,
    claimed_lower_bound: object,
) -> tuple[int, int]:
    """Validate raw shape/count/scalar ceilings before hashing or arithmetic."""

    _require(type(objective) is tuple, "Lasserre objective must be an exact tuple")
    _require(type(constraints) is tuple, "Lasserre constraints must be an exact tuple")
    _require(
        type(constraint_multipliers) is tuple,
        "Lasserre constraint multipliers must be an exact tuple",
    )
    _require(type(sos_polynomials) is tuple, "Lasserre SOS list must be an exact tuple")
    _require(
        len(constraints) == len(constraint_multipliers),
        "Lasserre constraint multipliers do not match the constraints",
    )

    # Count polynomial containers as well as their raw terms.  This prevents
    # a certificate made from a huge number of empty nested tuples from
    # bypassing the stored-item ceiling.
    aggregate_items = 1 + len(constraints) + len(constraint_multipliers) + len(sos_polynomials)
    _require(
        aggregate_items <= MAX_LASSERRE_AGGREGATE_ITEMS,
        "Lasserre certificate exceeds the aggregate raw-item ceiling",
    )
    groups = (
        ("Lasserre objective", (objective,)),
        ("Lasserre constraint", constraints),
        ("Lasserre multiplier", constraint_multipliers),
        ("Lasserre SOS polynomial", sos_polynomials),
    )
    for group_label, polynomials in groups:
        for index, polynomial in enumerate(polynomials):
            _require(
                type(polynomial) is tuple,
                f"{group_label} {index} must be an exact tuple",
            )
            aggregate_items += len(polynomial)
            _require(
                aggregate_items <= MAX_LASSERRE_AGGREGATE_ITEMS,
                "Lasserre certificate exceeds the aggregate raw-item ceiling",
            )

    maximum_scalar_bits = _lasserre_fraction_bits(
        claimed_lower_bound,
        "Lasserre claimed lower bound",
    )
    for group_label, polynomials in groups:
        for polynomial_index, polynomial in enumerate(polynomials):
            for term_index, term in enumerate(polynomial):
                _require(
                    type(term) is tuple and len(term) == 2,
                    f"{group_label} {polynomial_index} term {term_index} is malformed",
                )
                monomial, coefficient = term
                _require(
                    type(monomial) is int and monomial >= 0,
                    f"{group_label} {polynomial_index} monomial is malformed",
                )
                maximum_scalar_bits = max(
                    maximum_scalar_bits,
                    _lasserre_fraction_bits(
                        coefficient,
                        f"{group_label} {polynomial_index} coefficient {term_index}",
                    ),
                )
    return aggregate_items, maximum_scalar_bits


def _canonical_polynomial(
    value: object,
    variable_count: int,
    label: str,
    *,
    degree_limit: int,
) -> Polynomial:
    _require(type(value) is tuple, f"{label} must be an exact tuple")
    _require(len(value) <= MAX_LASSERRE_TERMS, f"{label} exceeds the term cap")
    result: list[tuple[int, Fraction]] = []
    previous = -1
    for term in value:
        _require(
            type(term) is tuple and len(term) == 2,
            f"{label} terms must be exact (monomial, coefficient) pairs",
        )
        monomial, coefficient = term
        _exact_int(monomial, f"{label} monomial")
        _require(
            monomial.bit_length() <= variable_count,
            f"{label} monomial references an undeclared variable",
        )
        _require(
            monomial.bit_count() <= degree_limit,
            f"{label} monomial exceeds the degree limit",
        )
        exact = _exact_fraction(coefficient, f"{label} coefficient")
        _require(exact != 0, f"{label} contains an explicit zero coefficient")
        _require(monomial > previous, f"{label} is not strictly sorted")
        previous = monomial
        result.append((monomial, exact))
    return tuple(result)


def _polynomial_data(value: Polynomial) -> list[dict[str, object]]:
    return [
        {"monomial": monomial, "coefficient": _fraction_data(coefficient)}
        for monomial, coefficient in value
    ]


def _problem_digest(
    problem_label: str,
    variable_count: int,
    level: int,
    objective: Polynomial,
    constraints: tuple[Polynomial, ...],
) -> str:
    return _stable_sha256(
        {
            "problem_label": problem_label,
            "variable_count": variable_count,
            "level": level,
            "objective": _polynomial_data(objective),
            "constraints": [_polynomial_data(polynomial) for polynomial in constraints],
        }
    )


@dataclass(frozen=True)
class RationalLasserreCertificate:
    """Sparse exact SOS/ideal identity in the Boolean squarefree quotient.

    The verified identity is

    ``objective - claimed_lower_bound = sum(q_i^2) + sum(h_j p_j)``.

    Here ``h_j`` are the stored equality constraints.  Each monomial is a
    bit-packed squarefree subset of the declared variables and every
    coefficient is an exact ``Fraction``.  This is a rational certificate
    interface, not a numerical SDP-result adapter.
    """

    problem_label: str
    variable_count: int
    level: int
    objective: Polynomial
    constraints: tuple[Polynomial, ...]
    constraint_multipliers: tuple[Polynomial, ...]
    sos_polynomials: tuple[Polynomial, ...]
    claimed_lower_bound: Fraction
    problem_sha256: str = ""

    def __post_init__(self) -> None:
        label = _text(self.problem_label, "Lasserre problem label")
        variables = _exact_int(
            self.variable_count,
            "Lasserre variable count",
            minimum=1,
        )
        _require(
            variables <= MAX_LASSERRE_VARIABLES,
            "Lasserre variable count exceeds the hard cap",
        )
        level = _exact_int(self.level, "Lasserre level", minimum=1)
        _require(level <= MAX_LASSERRE_LEVEL, "Lasserre level exceeds the hard cap")
        _lasserre_storage_preflight(
            self.objective,
            self.constraints,
            self.constraint_multipliers,
            self.sos_polynomials,
            self.claimed_lower_bound,
        )
        objective = _canonical_polynomial(
            self.objective,
            variables,
            "Lasserre objective",
            degree_limit=2 * level,
        )
        _require(type(self.constraints) is tuple, "Lasserre constraints must be a tuple")
        _require(
            len(self.constraints) <= MAX_LASSERRE_TERMS,
            "Lasserre constraint count exceeds the cap",
        )
        constraints = tuple(
            _canonical_polynomial(
                polynomial,
                variables,
                f"Lasserre constraint {index}",
                degree_limit=2 * level,
            )
            for index, polynomial in enumerate(self.constraints)
        )
        _require(
            type(self.constraint_multipliers) is tuple
            and len(self.constraint_multipliers) == len(constraints),
            "Lasserre constraint multipliers do not match the constraints",
        )
        multipliers = tuple(
            _canonical_polynomial(
                polynomial,
                variables,
                f"Lasserre multiplier {index}",
                degree_limit=2 * level,
            )
            for index, polynomial in enumerate(self.constraint_multipliers)
        )
        _require(type(self.sos_polynomials) is tuple, "Lasserre SOS list must be a tuple")
        _require(
            len(self.sos_polynomials) <= MAX_LASSERRE_TERMS,
            "Lasserre SOS count exceeds the cap",
        )
        sos = tuple(
            _canonical_polynomial(
                polynomial,
                variables,
                f"Lasserre SOS polynomial {index}",
                degree_limit=level,
            )
            for index, polynomial in enumerate(self.sos_polynomials)
        )
        lower_bound = _exact_fraction(
            self.claimed_lower_bound,
            "Lasserre claimed lower bound",
        )
        digest = _problem_digest(label, variables, level, objective, constraints)
        if self.problem_sha256 == "":
            object.__setattr__(self, "problem_sha256", digest)
        else:
            _strict_sha256(self.problem_sha256, "Lasserre problem digest")
        # Canonicalize only values that were already exact; no float/int coercion.
        object.__setattr__(self, "objective", objective)
        object.__setattr__(self, "constraints", constraints)
        object.__setattr__(self, "constraint_multipliers", multipliers)
        object.__setattr__(self, "sos_polynomials", sos)
        object.__setattr__(self, "claimed_lower_bound", lower_bound)

    def to_data(self) -> dict[str, object]:
        verification = verify_rational_lasserre_certificate(self)
        canonical = verification.certificate
        return {
            "schema_version": SCHEMA_VERSION,
            "kind": "exact_rational_boolean_lasserre_certificate",
            "chart_context": verification.context.to_data(),
            "problem": {
                "label": canonical.problem_label,
                "sha256": canonical.problem_sha256,
                "variable_count": canonical.variable_count,
                "level": canonical.level,
                "objective": _polynomial_data(canonical.objective),
                "constraints": [
                    _polynomial_data(polynomial) for polynomial in canonical.constraints
                ],
            },
            "certificate": {
                "constraint_multipliers": [
                    _polynomial_data(polynomial)
                    for polynomial in canonical.constraint_multipliers
                ],
                "sos_polynomials": [
                    _polynomial_data(polynomial) for polynomial in canonical.sos_polynomials
                ],
                "claimed_lower_bound": _fraction_data(canonical.claimed_lower_bound),
            },
            "verification": verification._summary_data(),
            "coverage": verification.coverage.to_data(),
            "resources": verification.resources.to_data(),
            "nonclaims": list(verification.nonclaims),
        }


@dataclass(frozen=True)
class LasserreVerification:
    certificate: RationalLasserreCertificate
    valid: bool
    identity_coefficient_count: int
    multiplication_count: int
    context: ChartContext
    coverage: CoverageMetadata
    resources: ResourceUsage
    nonclaims: tuple[str, ...]

    def __post_init__(self) -> None:
        _require(
            type(self.certificate) is RationalLasserreCertificate,
            "Lasserre verification certificate type is invalid",
        )
        _exact_bool(self.valid, "Lasserre verification validity")
        _require(self.valid, "an invalid Lasserre result cannot be constructed")
        _exact_int(
            self.identity_coefficient_count,
            "Lasserre identity coefficient count",
        )
        _exact_int(self.multiplication_count, "Lasserre multiplication count")
        canonical_chart_context(self.context)
        _require(type(self.coverage) is CoverageMetadata, "Lasserre coverage type is invalid")
        _require(type(self.resources) is ResourceUsage, "Lasserre resources type is invalid")
        _strict_string_tuple(self.nonclaims, "Lasserre nonclaims")

    @property
    def claimed_lower_bound(self) -> Fraction:
        return self.certificate.claimed_lower_bound

    def _summary_data(self) -> dict[str, object]:
        return {
            "valid": self.valid,
            "identity_coefficient_count": self.identity_coefficient_count,
            "multiplication_count": self.multiplication_count,
            "claimed_lower_bound": _fraction_data(self.claimed_lower_bound),
            "arithmetic": "exact_rational",
            "boolean_quotient": "squarefree_union",
        }

    def to_data(self) -> dict[str, object]:
        expected = verify_rational_lasserre_certificate(self.certificate)
        _require(
            _lasserre_verification_key(self) == _lasserre_verification_key(expected),
            "stored Lasserre verification does not recompute",
        )
        return {
            "schema_version": SCHEMA_VERSION,
            "kind": "rational_lasserre_verification",
            "problem_sha256": expected.certificate.problem_sha256,
            "chart_context": expected.context.to_data(),
            "claims": expected._summary_data(),
            "coverage": expected.coverage.to_data(),
            "resources": expected.resources.to_data(),
            "nonclaims": list(expected.nonclaims),
        }


def _certificate_key(value: RationalLasserreCertificate) -> tuple[object, ...]:
    def polynomial_key(polynomial: Polynomial) -> tuple[tuple[int, int, int], ...]:
        return tuple(
            (monomial, coefficient.numerator, coefficient.denominator)
            for monomial, coefficient in polynomial
        )

    return (
        value.problem_label,
        value.variable_count,
        value.level,
        polynomial_key(value.objective),
        tuple(polynomial_key(polynomial) for polynomial in value.constraints),
        tuple(
            polynomial_key(polynomial) for polynomial in value.constraint_multipliers
        ),
        tuple(polynomial_key(polynomial) for polynomial in value.sos_polynomials),
        value.claimed_lower_bound.numerator,
        value.claimed_lower_bound.denominator,
        value.problem_sha256,
    )


def _lasserre_verification_key(value: LasserreVerification) -> tuple[object, ...]:
    return (
        _certificate_key(value.certificate),
        value.valid,
        value.identity_coefficient_count,
        value.multiplication_count,
        _context_key(value.context),
        tuple(value.coverage.to_data().items()),
        tuple(value.resources.to_data().items()),
        value.nonclaims,
    )


def _canonical_certificate(value: object) -> RationalLasserreCertificate:
    _require(
        type(value) is RationalLasserreCertificate,
        "Lasserre verifier requires the exact certificate type",
    )
    try:
        _strict_sha256(value.problem_sha256, "Lasserre stored problem digest")
        return RationalLasserreCertificate(
            value.problem_label,
            value.variable_count,
            value.level,
            value.objective,
            value.constraints,
            value.constraint_multipliers,
            value.sos_polynomials,
            value.claimed_lower_bound,
            value.problem_sha256,
        )
    except (TypeError, AttributeError) as exc:
        raise LegacyInterfaceError("Lasserre certificate storage is malformed") from exc


def _add_polynomial(
    destination: dict[int, Fraction],
    polynomial: Polynomial,
    scale: Fraction = Fraction(1),
) -> None:
    for monomial, coefficient in polynomial:
        updated = destination.get(monomial, Fraction(0)) + scale * coefficient
        if updated:
            destination[monomial] = updated
        elif monomial in destination:
            del destination[monomial]


def _multiply_polynomials(
    left: Polynomial,
    right: Polynomial,
    *,
    degree_limit: int,
) -> tuple[Polynomial, int]:
    _require(
        len(left) * len(right) <= MAX_LASSERRE_OPERATIONS,
        "one Lasserre polynomial product exceeds the operation cap",
    )
    result: dict[int, Fraction] = {}
    operations = 0
    for left_monomial, left_coefficient in left:
        for right_monomial, right_coefficient in right:
            operations += 1
            monomial = left_monomial | right_monomial
            _require(
                monomial.bit_count() <= degree_limit,
                "Lasserre product exceeds the declared relaxation degree",
            )
            coefficient = left_coefficient * right_coefficient
            updated = result.get(monomial, Fraction(0)) + coefficient
            if updated:
                result[monomial] = updated
            elif monomial in result:
                del result[monomial]
    return tuple(sorted(result.items())), operations


def verify_rational_lasserre_certificate(
    certificate: RationalLasserreCertificate,
) -> LasserreVerification:
    canonical = _canonical_certificate(certificate)
    aggregate_items, scalar_bits = _lasserre_storage_preflight(
        canonical.objective,
        canonical.constraints,
        canonical.constraint_multipliers,
        canonical.sos_polynomials,
        canonical.claimed_lower_bound,
    )
    expected_digest = _problem_digest(
        canonical.problem_label,
        canonical.variable_count,
        canonical.level,
        canonical.objective,
        canonical.constraints,
    )
    _require(
        canonical.problem_sha256 == expected_digest,
        "Lasserre problem digest does not bind the stored exact problem",
    )

    left: dict[int, Fraction] = dict(canonical.objective)
    updated_constant = left.get(0, Fraction(0)) - canonical.claimed_lower_bound
    if updated_constant:
        left[0] = updated_constant
    elif 0 in left:
        del left[0]

    right: dict[int, Fraction] = {}
    operations = 0
    degree_limit = 2 * canonical.level
    for polynomial in canonical.sos_polynomials:
        square, used = _multiply_polynomials(
            polynomial,
            polynomial,
            degree_limit=degree_limit,
        )
        operations += used
        _require(operations <= MAX_LASSERRE_OPERATIONS, "Lasserre work cap exceeded")
        _add_polynomial(right, square)
    for constraint, multiplier in zip(
        canonical.constraints,
        canonical.constraint_multipliers,
    ):
        multiple, used = _multiply_polynomials(
            constraint,
            multiplier,
            degree_limit=degree_limit,
        )
        operations += used
        _require(operations <= MAX_LASSERRE_OPERATIONS, "Lasserre work cap exceeded")
        _add_polynomial(right, multiple)

    _require(left == right, "rational Lasserre polynomial identity failed")
    identity_support = len(set(left) | set(right))
    ambient_monomials = sum(
        comb(canonical.variable_count, degree)
        for degree in range(degree_limit + 1)
    )
    return LasserreVerification(
        canonical,
        True,
        identity_support,
        operations,
        _runtime_chart_context(
            "terry_form_check.py",
            chart_id=f"rational_lasserre_{canonical.problem_sha256[:16]}",
            provenance=(
                "caller-supplied exact Boolean polynomial problem and rational SOS/ideal "
                f"certificate bound by SHA-256 {canonical.problem_sha256}"
            ),
            support_cap="runtime_declared",
            population_kind="representative_support",
            coverage_scope=(
                f"complete exact coefficient identity in the Boolean quotient through degree "
                f"{degree_limit}; no external U2/U3 binding"
            ),
            population_complete=True,
            syndrome_enforced=False,
            analysis_context=_GENERIC_BOOLEAN_CERTIFICATE_CONTEXT,
        ),
        CoverageMetadata(
            "stored sparse Boolean polynomial identity",
            f"all Boolean monomials through degree {degree_limit}, with absent sparse terms zero",
            "polynomial coefficients",
            ambient_monomials,
            ambient_monomials,
            ambient_monomials,
            True,
            True,
        ),
        ResourceUsage(
            "sparse coefficient multiplications",
            operations,
            MAX_LASSERRE_OPERATIONS,
            "aggregate certificate containers and terms",
            aggregate_items,
            MAX_LASSERRE_AGGREGATE_ITEMS,
            scalar_bits,
            MAX_LASSERRE_SCALAR_BITS,
        ),
        LASSERRE_NONCLAIMS,
    )


SUPPORT_FILTRATION_NONCLAIMS = (
    "exact_support_filtration_value_without_matching_bounds",
    "global_bounded_support_theorem",
    "quotient_invariance_of_coordinate_support",
    "coverage_outside_the_requested_field_and_support_cap",
)


def _verified_payload_analysis_context(payload_data: object) -> AnalysisContext:
    _require(
        type(payload_data) is dict,
        "Phase-5 support-filtration payload data must be an exact dictionary",
    )
    try:
        raw_context = payload_data["analysis_context"]
    except (KeyError, TypeError) as exc:
        raise LegacyInterfaceError(
            "Phase-5 support-filtration payload omitted its analysis context"
        ) from exc
    _require(
        type(raw_context) is dict,
        "Phase-5 support-filtration analysis context must be an exact dictionary",
    )
    try:
        return canonical_analysis_context(AnalysisContext.from_json(raw_context))
    except (AttributeError, TypeError, ValueError) as exc:
        raise LegacyInterfaceError(
            "Phase-5 support-filtration analysis context is malformed"
        ) from exc


@dataclass(frozen=True)
class SupportFiltrationAdapter:
    field_kind: str
    field_modulus: int | None
    support_cap: int
    status: str
    lower_bound: int | None
    upper_bound: int | None
    certified_exact: bool
    payload: object
    payload_sha256: str
    context: ChartContext
    coverage: CoverageMetadata
    resources: ResourceUsage
    nonclaims: tuple[str, ...]

    def __post_init__(self) -> None:
        _require(
            type(self.field_kind) is str and self.field_kind in {"Z", "Q", "GF"},
            "support-filtration field kind is invalid",
        )
        if self.field_kind == "GF":
            _exact_int(self.field_modulus, "support-filtration field modulus", minimum=2)
        else:
            _require(
                self.field_modulus is None,
                "Z/Q support-filtration adapters cannot carry a modulus",
            )
        _exact_int(self.support_cap, "support-filtration cap")
        _require(
            type(self.status) is str
            and self.status in {"certified_interval", "incomplete", "inconclusive"},
            "support-filtration adapter status is invalid",
        )
        for value, label in (
            (self.lower_bound, "support-filtration lower bound"),
            (self.upper_bound, "support-filtration upper bound"),
        ):
            if value is not None:
                _exact_int(value, label)
        if self.status == "certified_interval":
            _require(
                self.lower_bound is not None
                and self.upper_bound is not None
                and self.lower_bound <= self.upper_bound,
                "support-filtration interval bounds are invalid",
            )
        else:
            _require(
                self.lower_bound is None and self.upper_bound is None,
                "inconclusive support filtration cannot claim bounds",
            )
        _exact_bool(self.certified_exact, "support-filtration exactness flag")
        _require(
            self.certified_exact is False,
            "Phase-5 support filtration has no certified exact value",
        )
        _strict_sha256(self.payload_sha256, "support-filtration payload digest")
        canonical_chart_context(self.context)
        _require(type(self.coverage) is CoverageMetadata, "filtration coverage is invalid")
        _require(type(self.resources) is ResourceUsage, "filtration resources are invalid")
        _strict_string_tuple(self.nonclaims, "support-filtration nonclaims")

    def to_data(self) -> dict[str, object]:
        canonical = verify_support_filtration_adapter(self)
        payload_data = canonical.payload.to_data()
        return {
            "schema_version": SCHEMA_VERSION,
            "kind": "phase5_support_filtration_adapter",
            "chart_context": canonical.context.to_data(),
            "request": {
                "field_kind": canonical.field_kind,
                "field_modulus": canonical.field_modulus,
                "support_cap": canonical.support_cap,
            },
            "claims": {
                "status": canonical.status,
                "lower_bound": canonical.lower_bound,
                "upper_bound": canonical.upper_bound,
                "certified_exact": canonical.certified_exact,
            },
            "phase5_payload": payload_data,
            "phase5_payload_sha256": canonical.payload_sha256,
            "coverage": canonical.coverage.to_data(),
            "resources": canonical.resources.to_data(),
            "nonclaims": list(canonical.nonclaims),
        }


def _support_adapter_key(value: SupportFiltrationAdapter) -> tuple[object, ...]:
    return (
        value.field_kind,
        value.field_modulus,
        value.support_cap,
        value.status,
        value.lower_bound,
        value.upper_bound,
        value.certified_exact,
        value.payload_sha256,
        _context_key(value.context),
        tuple(value.coverage.to_data().items()),
        tuple(value.resources.to_data().items()),
        value.nonclaims,
    )


def phase5_support_filtration_adapter(
    coefficient_field: object,
    support_cap: int,
) -> SupportFiltrationAdapter:
    """Wrap the Phase-5 field/cap query without promoting an interval to a value."""

    from exact_linalg import BaseRing
    from support_filtration import (
        FiltrationInconclusive,
        MAX_SUPPORT_WITNESS_SLOTS,
        SupportFiltrationRecord,
        support_filtration_query,
        verify_support_filtration_record,
    )

    _require(
        type(coefficient_field) is BaseRing,
        "support-filtration adapter requires an exact BaseRing",
    )
    try:
        ring = BaseRing(coefficient_field.kind, coefficient_field.modulus)
    except (TypeError, ValueError, AttributeError) as exc:
        raise LegacyInterfaceError("support-filtration field storage is malformed") from exc
    cap = _exact_int(support_cap, "support-filtration cap")
    payload = support_filtration_query(ring, cap)
    if type(payload) is SupportFiltrationRecord:
        verification = verify_support_filtration_record(payload)
        _require(verification.valid, "Phase-5 support-filtration verification failed")
        status = payload.bound_status
        lower_bound: int | None = payload.lower_bound
        upper_bound: int | None = payload.upper_bound
        work_used = payload.upper_witness.decomposition.slot_count
    elif type(payload) is FiltrationInconclusive:
        status = payload.status
        lower_bound = None
        upper_bound = None
        work_used = 0
    else:
        raise LegacyInterfaceError("Phase-5 support-filtration result type is invalid")
    payload_data = payload.to_data()
    payload_context = _verified_payload_analysis_context(payload_data)
    payload_digest = _stable_sha256(payload_data)
    return SupportFiltrationAdapter(
        ring.kind,
        ring.modulus,
        cap,
        status,
        lower_bound,
        upper_bound,
        False,
        payload,
        payload_digest,
        _runtime_chart_context(
            "support_filtration.py",
            chart_id=f"u2_support_filtration_{ring.kind.lower()}_{ring.modulus or 0}_cap{cap}",
            provenance=(
                f"Phase-5 support_filtration_query for exact field {ring.label} and "
                f"coordinate-support cap {cap}; payload SHA-256 {payload_digest}"
            ),
            support_cap=cap if cap >= 1 else "runtime_declared",
            population_kind="representative_support",
            coverage_scope="one field-relative U2 coordinate-support filtration query",
            population_complete=False,
            syndrome_enforced=False,
            analysis_context=payload_context,
        ),
        CoverageMetadata(
            "one field-relative U2 coordinate-support filtration query",
            f"coefficient field {ring.label}; per-factor support cap {cap}",
            "field/cap queries",
            1,
            1,
            None,
            True,
            False,
        ),
        ResourceUsage(
            "upper-witness slots verified",
            work_used,
            MAX_SUPPORT_WITNESS_SLOTS,
            "stored upper-witness slots",
            work_used,
            MAX_SUPPORT_WITNESS_SLOTS,
        ),
        SUPPORT_FILTRATION_NONCLAIMS,
    )


def verify_support_filtration_adapter(
    adapter: SupportFiltrationAdapter,
) -> SupportFiltrationAdapter:
    _require(
        type(adapter) is SupportFiltrationAdapter,
        "support-filtration verifier requires its exact adapter type",
    )
    from support_filtration import FiltrationInconclusive, SupportFiltrationRecord

    _require(
        type(adapter.payload) in {SupportFiltrationRecord, FiltrationInconclusive},
        "support-filtration payload requires an exact Phase-5 result type",
    )
    try:
        canonical = SupportFiltrationAdapter(
            adapter.field_kind,
            adapter.field_modulus,
            adapter.support_cap,
            adapter.status,
            adapter.lower_bound,
            adapter.upper_bound,
            adapter.certified_exact,
            adapter.payload,
            adapter.payload_sha256,
            adapter.context,
            adapter.coverage,
            adapter.resources,
            adapter.nonclaims,
        )
        payload_data = canonical.payload.to_data()
    except LegacyInterfaceError:
        raise
    except (TypeError, ValueError, AttributeError) as exc:
        raise LegacyInterfaceError("support-filtration adapter storage is malformed") from exc
    _require(
        _stable_sha256(payload_data) == canonical.payload_sha256,
        "support-filtration payload digest mismatch",
    )
    payload_context = _verified_payload_analysis_context(payload_data)
    _require(
        canonical.context.analysis_context.to_json() == payload_context.to_json(),
        "support-filtration top-level context differs from its verified Phase-5 payload",
    )
    from exact_linalg import BaseRing

    try:
        ring = BaseRing(canonical.field_kind, canonical.field_modulus)
    except (TypeError, ValueError) as exc:
        raise LegacyInterfaceError("support-filtration field cannot be reconstructed") from exc
    expected = phase5_support_filtration_adapter(ring, canonical.support_cap)
    _require(
        _support_adapter_key(canonical) == _support_adapter_key(expected),
        "support-filtration adapter does not recompute",
    )
    _require(
        payload_data == expected.payload.to_data(),
        "support-filtration payload differs from the Phase-5 query",
    )
    return expected


COSET_BASE_NONCLAIMS = (
    "orbit_count_under_the_full_tensor_stabilizer",
    "infinite_field_moduli_or_stratum_count",
)
TOWER_BASE_NONCLAIMS = (
    "product_action_or_full_stabilizer_orbit_count",
    "infinite_level_generating_function",
    "Meinardus_Hayman_or_other_tower_asymptotics",
)


def _canonical_columns(
    value: object,
    label: str,
    *,
    maximum: int = MAX_COSET_COLUMNS,
) -> tuple[int, ...]:
    _require(type(value) is tuple and value, f"{label} must be a nonempty exact tuple")
    _require(len(value) <= maximum, f"{label} exceeds its point cap")
    result = []
    for column in value:
        exact = _exact_int(column, f"{label} item")
        _require(exact.bit_length() <= MAX_MASK_BITS, f"{label} item exceeds the bit cap")
        result.append(exact)
    return tuple(result)


def _coset_input_digest(
    columns: tuple[int, ...],
    target: int,
    max_weight: int,
) -> str:
    return _stable_sha256(
        {
            "columns_hex": [format(column, "x") for column in columns],
            "target_hex": format(target, "x"),
            "max_weight": max_weight,
        }
    )


def _bounded_syndrome_counts(
    columns: tuple[int, ...],
    target: int,
    max_weight: int,
    *,
    work_cap: int,
) -> tuple[tuple[int, ...], int]:
    count = len(columns)
    _require(0 <= max_weight <= count, "syndrome weight bound is outside 0..N")
    work = sum(comb(count, weight) for weight in range(max_weight + 1))
    _require(work <= work_cap, "syndrome request exceeds its hard work cap")
    counts = []
    for weight in range(max_weight + 1):
        valid = 0
        for indices in combinations(range(count), weight):
            syndrome = 0
            for index in indices:
                syndrome ^= columns[index]
            if syndrome == target:
                valid += 1
        counts.append(valid)
    return tuple(counts), work


@dataclass(frozen=True)
class SyndromeCosetResult:
    columns: tuple[int, ...]
    target: int
    max_weight: int
    input_sha256: str
    valid_counts: tuple[int, ...]
    minimum_valid_weight: int | None
    context: ChartContext
    coverage: CoverageMetadata
    resources: ResourceUsage
    nonclaims: tuple[str, ...]

    def __post_init__(self) -> None:
        _canonical_columns(self.columns, "syndrome columns")
        _exact_int(self.target, "syndrome target")
        _require(self.target.bit_length() <= MAX_MASK_BITS, "syndrome target exceeds bit cap")
        _exact_int(self.max_weight, "syndrome maximum weight")
        _require(self.max_weight <= len(self.columns), "syndrome maximum weight exceeds N")
        _strict_sha256(self.input_sha256, "syndrome input digest")
        _require(
            type(self.valid_counts) is tuple
            and len(self.valid_counts) == self.max_weight + 1
            and all(type(value) is int and value >= 0 for value in self.valid_counts),
            "syndrome valid-count vector is malformed",
        )
        if self.minimum_valid_weight is not None:
            _exact_int(self.minimum_valid_weight, "minimum valid syndrome weight")
            _require(
                self.minimum_valid_weight <= self.max_weight,
                "minimum valid syndrome weight exceeds the scan bound",
            )
        canonical_chart_context(self.context)
        _require(type(self.coverage) is CoverageMetadata, "syndrome coverage is invalid")
        _require(type(self.resources) is ResourceUsage, "syndrome resources are invalid")
        _strict_string_tuple(self.nonclaims, "syndrome nonclaims")

    def to_data(self) -> dict[str, object]:
        canonical = verify_syndrome_valid_coset(self)
        return {
            "schema_version": SCHEMA_VERSION,
            "kind": "bounded_syndrome_valid_coset_census",
            "chart_context": canonical.context.to_data(),
            "inputs": {
                "columns_hex": [format(column, "x") for column in canonical.columns],
                "target_hex": format(canonical.target, "x"),
                "sha256": canonical.input_sha256,
            },
            "claims": {
                "max_weight": canonical.max_weight,
                "valid_counts": list(canonical.valid_counts),
                "minimum_valid_weight": canonical.minimum_valid_weight,
                "syndrome_enforced": True,
                "population_kind": "syndrome_valid_algorithms",
            },
            "coverage": canonical.coverage.to_data(),
            "resources": canonical.resources.to_data(),
            "nonclaims": list(canonical.nonclaims),
        }


def _syndrome_coset_key(value: SyndromeCosetResult) -> tuple[object, ...]:
    return (
        value.columns,
        value.target,
        value.max_weight,
        value.input_sha256,
        value.valid_counts,
        value.minimum_valid_weight,
        _context_key(value.context),
        tuple(value.coverage.to_data().items()),
        tuple(value.resources.to_data().items()),
        value.nonclaims,
    )


def syndrome_valid_coset(
    columns: tuple[int, ...],
    target: int,
    *,
    max_weight: int,
    work_limit: int = MAX_COSET_WORK,
) -> SyndromeCosetResult:
    """Exactly count target-syndrome subsets through a bounded weight.

    Columns are distinct *positions* even when two carry the same syndrome.
    The interface counts valid subsets; it deliberately performs no orbit or
    moduli quotient.
    """

    canonical_columns = _canonical_columns(columns, "syndrome columns")
    canonical_target = _exact_int(target, "syndrome target")
    _require(canonical_target.bit_length() <= MAX_MASK_BITS, "syndrome target exceeds bit cap")
    bound = _exact_int(max_weight, "syndrome maximum weight")
    _require(bound <= len(canonical_columns), "syndrome maximum weight exceeds N")
    caller_limit = _exact_int(work_limit, "syndrome caller work limit", minimum=1)
    required = sum(comb(len(canonical_columns), weight) for weight in range(bound + 1))
    _require(required <= caller_limit, "syndrome request exceeds the caller work limit")
    counts, work = _bounded_syndrome_counts(
        canonical_columns,
        canonical_target,
        bound,
        work_cap=MAX_COSET_WORK,
    )
    minimum = next((weight for weight, count in enumerate(counts) if count), None)
    nonclaims = list(COSET_BASE_NONCLAIMS)
    if bound < len(canonical_columns):
        nonclaims.append("valid_algorithm_counts_above_the_weight_bound")
        if minimum is None:
            nonclaims.append("global_coset_infeasibility")
    return SyndromeCosetResult(
        canonical_columns,
        canonical_target,
        bound,
        _coset_input_digest(canonical_columns, canonical_target, bound),
        counts,
        minimum,
        _runtime_chart_context(
            "orbit_census.py",
            chart_id=f"runtime_syndrome_coset_{_coset_input_digest(canonical_columns, canonical_target, bound)[:16]}",
            provenance=(
                "caller-supplied finite syndrome columns, target, and weight bound; "
                f"request SHA-256 {_coset_input_digest(canonical_columns, canonical_target, bound)}"
            ),
            support_cap="runtime_declared",
            population_kind="syndrome_valid_algorithms",
            coverage_scope=f"all supplied-column subsets of weight 0 through {bound}",
            population_complete=bound == len(canonical_columns),
            syndrome_enforced=True,
            analysis_context=_GENERIC_SYNDROME_CONTEXT,
        ),
        CoverageMetadata(
            "subsets of the supplied finite syndrome-column list",
            f"subset weight 0 through {bound}",
            "column subsets",
            work,
            work,
            1 << len(canonical_columns),
            True,
            bound == len(canonical_columns),
        ),
        ResourceUsage(
            "syndrome subset checks",
            work,
            MAX_COSET_WORK,
            "selected column indices",
            bound,
            MAX_COSET_COLUMNS,
        ),
        tuple(nonclaims),
    )


def verify_syndrome_valid_coset(result: SyndromeCosetResult) -> SyndromeCosetResult:
    _require(
        type(result) is SyndromeCosetResult,
        "syndrome-coset verifier requires its exact result type",
    )
    try:
        canonical = SyndromeCosetResult(
            result.columns,
            result.target,
            result.max_weight,
            result.input_sha256,
            result.valid_counts,
            result.minimum_valid_weight,
            result.context,
            result.coverage,
            result.resources,
            result.nonclaims,
        )
    except (TypeError, AttributeError) as exc:
        raise LegacyInterfaceError("syndrome-coset result storage is malformed") from exc
    _require(
        canonical.input_sha256
        == _coset_input_digest(canonical.columns, canonical.target, canonical.max_weight),
        "syndrome-coset digest does not bind the stored request",
    )
    expected = syndrome_valid_coset(
        canonical.columns,
        canonical.target,
        max_weight=canonical.max_weight,
    )
    _require(
        _syndrome_coset_key(canonical) == _syndrome_coset_key(expected),
        "syndrome-coset result does not recompute",
    )
    return expected


def _tensor_product_mask(factors: tuple[int, ...], base_dimension: int) -> int:
    support_lists = []
    for factor in factors:
        support_lists.append(tuple(index for index in range(base_dimension) if factor >> index & 1))
    if any(not support for support in support_lists):
        return 0
    result = 0
    for coordinates in product(*support_lists):
        index = 0
        for coordinate in coordinates:
            index = index * base_dimension + coordinate
        result |= 1 << index
    return result


def _tower_input_digest(
    columns: tuple[int, ...],
    target: int,
    level: int,
    max_weight: int,
) -> str:
    return _stable_sha256(
        {
            "base_columns_hex": [format(column, "x") for column in columns],
            "base_target_hex": format(target, "x"),
            "level": level,
            "max_weight": max_weight,
        }
    )


@dataclass(frozen=True)
class SyndromeTowerResult:
    base_columns: tuple[int, ...]
    base_target: int
    level: int
    max_weight: int
    input_sha256: str
    product_point_count: int
    tensor_syndrome_dimension: int
    valid_counts: tuple[int, ...]
    minimum_valid_weight: int | None
    context: ChartContext
    coverage: CoverageMetadata
    resources: ResourceUsage
    nonclaims: tuple[str, ...]

    def __post_init__(self) -> None:
        _canonical_columns(self.base_columns, "tower base columns", maximum=MAX_TOWER_POINTS)
        _exact_int(self.base_target, "tower base target")
        _require(self.base_target.bit_length() <= MAX_MASK_BITS, "tower target exceeds bit cap")
        _exact_int(self.level, "tower level", minimum=1)
        _require(self.level <= MAX_TOWER_LEVEL, "tower level exceeds the hard cap")
        _exact_int(self.max_weight, "tower maximum weight")
        _strict_sha256(self.input_sha256, "tower input digest")
        _exact_int(self.product_point_count, "tower product point count", minimum=1)
        _exact_int(
            self.tensor_syndrome_dimension,
            "tower tensor syndrome dimension",
            minimum=1,
        )
        _require(
            type(self.valid_counts) is tuple
            and len(self.valid_counts) == self.max_weight + 1
            and all(type(value) is int and value >= 0 for value in self.valid_counts),
            "tower valid-count vector is malformed",
        )
        if self.minimum_valid_weight is not None:
            _exact_int(self.minimum_valid_weight, "tower minimum valid weight")
        canonical_chart_context(self.context)
        _require(type(self.coverage) is CoverageMetadata, "tower coverage is invalid")
        _require(type(self.resources) is ResourceUsage, "tower resources are invalid")
        _strict_string_tuple(self.nonclaims, "tower nonclaims")

    def to_data(self) -> dict[str, object]:
        canonical = verify_syndrome_aware_tower(self)
        return {
            "schema_version": SCHEMA_VERSION,
            "kind": "bounded_syndrome_aware_tensor_tower",
            "chart_context": canonical.context.to_data(),
            "inputs": {
                "base_columns_hex": [
                    format(column, "x") for column in canonical.base_columns
                ],
                "base_target_hex": format(canonical.base_target, "x"),
                "level": canonical.level,
                "sha256": canonical.input_sha256,
            },
            "claims": {
                "product_point_count": canonical.product_point_count,
                "tensor_syndrome_dimension": canonical.tensor_syndrome_dimension,
                "max_weight": canonical.max_weight,
                "valid_counts": list(canonical.valid_counts),
                "minimum_valid_weight": canonical.minimum_valid_weight,
                "syndrome_enforced": True,
                "population_kind": "syndrome_valid_algorithms",
            },
            "coverage": canonical.coverage.to_data(),
            "resources": canonical.resources.to_data(),
            "nonclaims": list(canonical.nonclaims),
        }


def _syndrome_tower_key(value: SyndromeTowerResult) -> tuple[object, ...]:
    return (
        value.base_columns,
        value.base_target,
        value.level,
        value.max_weight,
        value.input_sha256,
        value.product_point_count,
        value.tensor_syndrome_dimension,
        value.valid_counts,
        value.minimum_valid_weight,
        _context_key(value.context),
        tuple(value.coverage.to_data().items()),
        tuple(value.resources.to_data().items()),
        value.nonclaims,
    )


def syndrome_aware_tower(
    base_columns: tuple[int, ...],
    base_target: int,
    *,
    level: int,
    max_weight: int,
    work_limit: int = MAX_TOWER_WORK,
) -> SyndromeTowerResult:
    """Count bounded-weight valid subsets in a finite tensor-product tower.

    The tower points are ordered products of base positions.  Their syndrome
    columns and the target are tensor powers, not the syndrome-free product
    action counted by ``tower_meinardus.py``.
    """

    columns = _canonical_columns(
        base_columns,
        "tower base columns",
        maximum=MAX_TOWER_POINTS,
    )
    target = _exact_int(base_target, "tower base target")
    _require(target.bit_length() <= MAX_MASK_BITS, "tower base target exceeds bit cap")
    tower_level = _exact_int(level, "tower level", minimum=1)
    _require(tower_level <= MAX_TOWER_LEVEL, "tower level exceeds the hard cap")
    point_count = len(columns) ** tower_level
    _require(point_count <= MAX_TOWER_POINTS, "tower point set exceeds the hard cap")
    base_dimension = max(1, target.bit_length(), *(column.bit_length() for column in columns))
    tensor_dimension = base_dimension**tower_level
    _require(tensor_dimension <= MAX_MASK_BITS, "tower tensor syndrome exceeds the bit cap")
    bound = _exact_int(max_weight, "tower maximum weight")
    _require(bound <= point_count, "tower weight bound exceeds the product point count")
    subset_work = sum(comb(point_count, weight) for weight in range(bound + 1))
    total_work = point_count + 1 + subset_work
    caller_limit = _exact_int(work_limit, "tower caller work limit", minimum=1)
    _require(total_work <= caller_limit, "tower request exceeds the caller work limit")
    _require(total_work <= MAX_TOWER_WORK, "tower request exceeds the hard work cap")

    product_columns = tuple(
        _tensor_product_mask(tuple(factors), base_dimension)
        for factors in product(columns, repeat=tower_level)
    )
    product_target = _tensor_product_mask((target,) * tower_level, base_dimension)
    counts, measured_subset_work = _bounded_syndrome_counts(
        product_columns,
        product_target,
        bound,
        work_cap=MAX_TOWER_WORK,
    )
    _require(measured_subset_work == subset_work, "tower work accounting changed")
    minimum = next((weight for weight, count in enumerate(counts) if count), None)
    nonclaims = list(TOWER_BASE_NONCLAIMS)
    if bound < point_count:
        nonclaims.append("valid_tower_counts_above_the_weight_bound")
        if minimum is None:
            nonclaims.append("global_tower_coset_infeasibility")
    return SyndromeTowerResult(
        columns,
        target,
        tower_level,
        bound,
        _tower_input_digest(columns, target, tower_level, bound),
        point_count,
        tensor_dimension,
        counts,
        minimum,
        _runtime_chart_context(
            "tower_meinardus.py",
            chart_id=f"runtime_syndrome_tower_{_tower_input_digest(columns, target, tower_level, bound)[:16]}",
            provenance=(
                "caller-supplied base syndrome columns and target, tensor-powered exactly; "
                f"request SHA-256 {_tower_input_digest(columns, target, tower_level, bound)}"
            ),
            support_cap="runtime_declared",
            population_kind="syndrome_valid_algorithms",
            coverage_scope=(
                f"all level-{tower_level} product-point subsets of weight 0 through {bound}"
            ),
            population_complete=bound == point_count,
            syndrome_enforced=True,
            analysis_context=_GENERIC_SYNDROME_CONTEXT,
        ),
        CoverageMetadata(
            f"subsets of the supplied level-{tower_level} tensor-product point set",
            f"subset weight 0 through {bound}; tensor syndrome enforced",
            "tower-point subsets",
            subset_work,
            subset_work,
            1 << point_count,
            True,
            bound == point_count,
        ),
        ResourceUsage(
            "tensor columns plus syndrome subset checks",
            total_work,
            MAX_TOWER_WORK,
            "materialized tensor-product columns",
            point_count,
            MAX_TOWER_POINTS,
        ),
        tuple(nonclaims),
    )


def verify_syndrome_aware_tower(result: SyndromeTowerResult) -> SyndromeTowerResult:
    _require(
        type(result) is SyndromeTowerResult,
        "syndrome-tower verifier requires its exact result type",
    )
    try:
        canonical = SyndromeTowerResult(
            result.base_columns,
            result.base_target,
            result.level,
            result.max_weight,
            result.input_sha256,
            result.product_point_count,
            result.tensor_syndrome_dimension,
            result.valid_counts,
            result.minimum_valid_weight,
            result.context,
            result.coverage,
            result.resources,
            result.nonclaims,
        )
    except (TypeError, AttributeError) as exc:
        raise LegacyInterfaceError("syndrome-tower result storage is malformed") from exc
    _require(
        canonical.input_sha256
        == _tower_input_digest(
            canonical.base_columns,
            canonical.base_target,
            canonical.level,
            canonical.max_weight,
        ),
        "syndrome-tower digest does not bind the stored request",
    )
    expected = syndrome_aware_tower(
        canonical.base_columns,
        canonical.base_target,
        level=canonical.level,
        max_weight=canonical.max_weight,
    )
    _require(
        _syndrome_tower_key(canonical) == _syndrome_tower_key(expected),
        "syndrome-tower result does not recompute",
    )
    return expected


DELSARTE_NONCLAIMS = (
    "tensor_rank_lower_bound_beyond_the_tautological_nonzero_bound",
    "failure_of_the_actual_U2_rank_seven_lower_bound",
    "conclusion_for_U3_or_for_any_stronger_relaxation",
)


@dataclass(frozen=True)
class DelsarteNegativeResult:
    length: int
    dual_dimension: int
    certified_lower_bound: int
    underdetermined_from_threshold: int
    counterexample_a1: Fraction
    counterexample_l7: Fraction
    observed_padding: int
    paired_mass: int
    context: ChartContext
    coverage: CoverageMetadata
    resources: ResourceUsage
    nonclaims: tuple[str, ...]

    def __post_init__(self) -> None:
        _exact_int(self.length, "Delsarte length", minimum=1)
        _exact_int(self.dual_dimension, "Delsarte dual dimension", minimum=1)
        _require(self.dual_dimension <= self.length, "Delsarte dimensions are inconsistent")
        _exact_int(self.certified_lower_bound, "Delsarte certified lower bound", minimum=1)
        _exact_int(
            self.underdetermined_from_threshold,
            "Delsarte underdetermination threshold",
            minimum=2,
        )
        _exact_fraction(self.counterexample_a1, "Delsarte counterexample a1")
        _exact_fraction(self.counterexample_l7, "Delsarte counterexample L7")
        _require(
            self.counterexample_a1 > 1 and self.counterexample_l7 >= self.counterexample_a1,
            "Delsarte counterexample low-mass claims are inconsistent",
        )
        _exact_int(self.observed_padding, "Delsarte observed padding")
        _exact_int(self.paired_mass, "Delsarte paired mass", minimum=1)
        canonical_chart_context(self.context)
        _require(type(self.coverage) is CoverageMetadata, "Delsarte coverage is invalid")
        _require(type(self.resources) is ResourceUsage, "Delsarte resources are invalid")
        _strict_string_tuple(self.nonclaims, "Delsarte nonclaims")

    def to_data(self) -> dict[str, object]:
        canonical = verify_delsarte_negative(self)
        return {
            "schema_version": SCHEMA_VERSION,
            "kind": "verified_delsarte_negative_result",
            "chart_context": canonical.context.to_data(),
            "claims": {
                "length": canonical.length,
                "dual_dimension": canonical.dual_dimension,
                "certified_lower_bound": canonical.certified_lower_bound,
                "underdetermined_from_threshold": (
                    canonical.underdetermined_from_threshold
                ),
                "counterexample_a1": _fraction_data(canonical.counterexample_a1),
                "counterexample_l7": _fraction_data(canonical.counterexample_l7),
                "observed_padding": canonical.observed_padding,
                "paired_mass": canonical.paired_mass,
                "conclusion": (
                    "registered_outer_relaxation_proves_only_the_nonzero_coset_bound"
                ),
            },
            "coverage": canonical.coverage.to_data(),
            "resources": canonical.resources.to_data(),
            "nonclaims": list(canonical.nonclaims),
        }


def _delsarte_key(value: DelsarteNegativeResult) -> tuple[object, ...]:
    return (
        value.length,
        value.dual_dimension,
        value.certified_lower_bound,
        value.underdetermined_from_threshold,
        value.counterexample_a1.numerator,
        value.counterexample_a1.denominator,
        value.counterexample_l7.numerator,
        value.counterexample_l7.denominator,
        value.observed_padding,
        value.paired_mass,
        _context_key(value.context),
        tuple(value.coverage.to_data().items()),
        tuple(value.resources.to_data().items()),
        value.nonclaims,
    )


def _compute_delsarte_negative() -> DelsarteNegativeResult:
    # Lazy importing preserves the no-computation/no-output import contract.
    from delsarte_lp import (
        build_u2_counter_witness,
        build_u2_problem,
        trivial_r1_certificates,
        verify_farkas_certificate,
        verify_primal,
        verify_upper_certificate,
    )

    problem = build_u2_problem()
    counter = build_u2_counter_witness(problem)
    verified = verify_primal(problem, counter.primal)
    upper, farkas = trivial_r1_certificates(problem)
    upper_value = verify_upper_certificate(problem, upper)
    farkas_value = verify_farkas_certificate(problem, farkas)
    a1 = verified.low_mass(2)
    l7 = verified.low_mass(7)
    _require(
        upper_value == 0 and farkas_value == -1 and a1 > 1 and l7 >= a1,
        "registered Delsarte negative certificate changed",
    )
    return DelsarteNegativeResult(
        problem.length,
        problem.dual_dimension,
        1,
        2,
        a1,
        l7,
        counter.observed_padding,
        counter.paired_mass,
        _runtime_chart_context(
            "delsarte_lp.py",
            chart_id="u2_fixed_coset_outer_lp_negative",
            provenance=(
                "registered exact U2 sparse-character lower bounds and closed-form "
                "m=150/850 primal counter-witness from delsarte_lp.py"
            ),
            support_cap=2,
            population_kind="representative_support",
            coverage_scope=(
                "all 1001 Krawtchouk output coefficients of the registered exact "
                "outer-relaxation counter-witness"
            ),
            population_complete=True,
            syndrome_enforced=False,
        ),
        CoverageMetadata(
            "registered U2 fixed-coset outer relaxation counter-witness",
            "all transformed coefficients a_0 through a_1000",
            "Krawtchouk coefficients",
            problem.length + 1,
            problem.length + 1,
            problem.length + 1,
            True,
            True,
        ),
        ResourceUsage(
            "exact transformed coefficients",
            problem.length + 1,
            problem.length + 1,
            "stored character-weight entries",
            problem.length + 1,
            problem.length + 1,
        ),
        DELSARTE_NONCLAIMS,
    )


def verified_delsarte_negative() -> DelsarteNegativeResult:
    """Recompute the exact negative result for the registered outer relaxation."""

    return _compute_delsarte_negative()


def verify_delsarte_negative(
    result: DelsarteNegativeResult,
) -> DelsarteNegativeResult:
    _require(
        type(result) is DelsarteNegativeResult,
        "Delsarte verifier requires its exact result type",
    )
    try:
        canonical = DelsarteNegativeResult(
            result.length,
            result.dual_dimension,
            result.certified_lower_bound,
            result.underdetermined_from_threshold,
            result.counterexample_a1,
            result.counterexample_l7,
            result.observed_padding,
            result.paired_mass,
            result.context,
            result.coverage,
            result.resources,
            result.nonclaims,
        )
    except (TypeError, AttributeError) as exc:
        raise LegacyInterfaceError("Delsarte result storage is malformed") from exc
    expected = _compute_delsarte_negative()
    _require(
        _delsarte_key(canonical) == _delsarte_key(expected),
        "Delsarte negative result does not recompute",
    )
    return expected


@dataclass(frozen=True)
class LegacyAlias:
    """Closed metadata mapping a preserved historical artifact to live APIs."""

    legacy_filename: str
    disposition: str
    live_symbols: tuple[str, ...]
    preserved_scope: str
    prohibited_claims: tuple[str, ...]

    def __post_init__(self) -> None:
        filename = _text(self.legacy_filename, "legacy filename")
        _require(
            "/" not in filename
            and "\\" not in filename
            and filename.endswith((".py", ".md")),
            "legacy filename must be a plain Python/Markdown basename",
        )
        _require(
            type(self.disposition) is str
            and self.disposition in {"historical_artifact", "live_dependency"},
            "legacy disposition is invalid",
        )
        symbols = _strict_string_tuple(self.live_symbols, "legacy live symbols")
        _require(symbols, "legacy alias must name at least one live symbol")
        for symbol in symbols:
            parts = symbol.split(".")
            _require(
                len(parts) == 2
                and all(part.replace("_", "a").isalnum() for part in parts),
                "legacy live symbol must be module.name",
            )
        _text(self.preserved_scope, "legacy preserved scope")
        _require(
            _strict_string_tuple(self.prohibited_claims, "legacy prohibited claims"),
            "legacy alias must state at least one prohibited claim",
        )

    def to_data(self) -> dict[str, object]:
        canonical = _canonical_alias(self)
        return {
            "legacy_filename": canonical.legacy_filename,
            "disposition": canonical.disposition,
            "live_symbols": list(canonical.live_symbols),
            "preserved_scope": canonical.preserved_scope,
            "prohibited_claims": list(canonical.prohibited_claims),
        }


_LEGACY_ALIAS_ROWS = (
    (
        "coset_macwilliams.py",
        "historical_artifact",
        ("legacy_interfaces.bounded_dual_shell",),
        "exact toy MacWilliams identities and the U2 support-at-most-three character scan",
        ("complete_dual_shells", "exact_dual_distance"),
    ),
    (
        "delsarte_lp.py",
        "historical_artifact",
        ("legacy_interfaces.verified_delsarte_negative",),
        "exact negative result for one registered U2 fixed-coset outer relaxation",
        ("rank_seven_lower_bound", "negative_result_for_stronger_relaxations"),
    ),
    (
        "terry_form_check.py",
        "historical_artifact",
        ("legacy_interfaces.verify_rational_lasserre_certificate",),
        "exact carry/action/size checks for the origin-rooted moment formulation",
        ("acceptance_of_numerical_SDP_output", "U2_rank_bound_without_exact_certificate"),
    ),
    (
        "support_filtration.py",
        "live_dependency",
        ("legacy_interfaces.phase5_support_filtration_adapter",),
        "field-and-coordinate-locus-relative certified intervals for preregistered U2 caps",
        ("exact_cap_two_value", "global_bounded_support_theorem"),
    ),
    (
        "orbit_census.py",
        "historical_artifact",
        ("legacy_interfaces.syndrome_valid_coset",),
        "syndrome-free G16 finite-chart subset counts and four enumerated valid leaders",
        ("complete_valid_algorithm_census", "full_stabilizer_moduli_census"),
    ),
    (
        "tower_meinardus.py",
        "historical_artifact",
        ("legacy_interfaces.syndrome_aware_tower",),
        "finite syndrome-free product-action subset tables for levels one through three",
        ("syndrome_valid_tower_census", "tower_asymptotics"),
    ),
    (
        "geometry_score.py",
        "historical_artifact",
        ("support_gram.build_support_gram_visualization",),
        "bounded sparse-chart destination diagnostics",
        ("algorithm_invariant", "quotient_classification"),
    ),
    (
        "knot_invariants.py",
        "historical_artifact",
        (
            "support_gram.build_support_gram_visualization",
            "legacy_interfaces.exact_conservation_profile",
        ),
        "support-Gram and conservation statistics for named representatives",
        ("knot_invariant", "Reidemeister_invariance", "algorithm_invariant"),
    ),
    (
        "linking_signed.py",
        "historical_artifact",
        ("support_gram.build_support_gram_visualization",),
        "signed support-Gram statistics in the plus-or-minus-one sparse chart",
        ("link_invariant", "descent_to_rational_algorithm_equivalence"),
    ),
    (
        "laderman_link.py",
        "historical_artifact",
        (
            "n3_experiment.build_n3_corpus_report",
            "support_gram.build_support_gram_visualization",
        ),
        "three corrected block-26 local starts retained only as a legacy U3 control",
        ("rank23_corpus_gate", "global_local_minimum", "topological_link"),
    ),
    (
        "lift_check.py",
        "historical_artifact",
        (
            "u3_lift.build_naive_u3_lift_export",
            "u3_lift.verify_u3_lift_export",
        ),
        "historical lift diagnostics superseded by an exact returned-certificate boundary",
        ("general_U3_lifting_theorem", "silent_solver_availability"),
    ),
)


def _alias_key(value: LegacyAlias) -> tuple[object, ...]:
    return (
        value.legacy_filename,
        value.disposition,
        value.live_symbols,
        value.preserved_scope,
        value.prohibited_claims,
    )


def _canonical_alias(value: object) -> LegacyAlias:
    _require(type(value) is LegacyAlias, "legacy alias requires its exact type")
    try:
        canonical = LegacyAlias(
            value.legacy_filename,
            value.disposition,
            value.live_symbols,
            value.preserved_scope,
            value.prohibited_claims,
        )
    except (TypeError, AttributeError) as exc:
        raise LegacyInterfaceError("legacy alias storage is malformed") from exc
    expected_keys = {_alias_key(LegacyAlias(*row)) for row in _LEGACY_ALIAS_ROWS}
    _require(_alias_key(canonical) in expected_keys, "legacy alias is not in the closed manifest")
    return canonical


def legacy_alias_manifest() -> tuple[LegacyAlias, ...]:
    """Return the filename-sorted, closed historical-to-live API map."""

    aliases = tuple(LegacyAlias(*row) for row in _LEGACY_ALIAS_ROWS)
    aliases = tuple(sorted(aliases, key=lambda alias: alias.legacy_filename))
    _require(
        len({alias.legacy_filename for alias in aliases}) == len(aliases),
        "legacy alias manifest contains duplicate filenames",
    )
    return aliases


# Compatibility spellings used by the closed support-script manifest.  The
# canonical Phase-7 names above remain the documented public matrix.
delsarte_negative_result = verified_delsarte_negative
valid_syndrome_coset = syndrome_valid_coset
verify_lasserre_certificate = verify_rational_lasserre_certificate
phase5_support_filtration = phase5_support_filtration_adapter
verify_conservation = verify_conservation_result


__all__ = [
    "ConservationResult",
    "CoverageMetadata",
    "DelsarteNegativeResult",
    "DualCharacterWitness",
    "DualShellResult",
    "LasserreVerification",
    "LegacyAlias",
    "LegacyInterfaceError",
    "MAX_LASSERRE_AGGREGATE_ITEMS",
    "MAX_LASSERRE_OPERATIONS",
    "MAX_LASSERRE_SCALAR_BITS",
    "RationalLasserreCertificate",
    "ResourceUsage",
    "SupportFiltrationAdapter",
    "SyndromeCosetResult",
    "SyndromeTowerResult",
    "bounded_dual_shell",
    "delsarte_negative_result",
    "exact_conservation_profile",
    "legacy_alias_manifest",
    "phase5_support_filtration_adapter",
    "phase5_support_filtration",
    "syndrome_aware_tower",
    "syndrome_valid_coset",
    "valid_syndrome_coset",
    "verified_delsarte_negative",
    "verify_conservation_result",
    "verify_conservation",
    "verify_delsarte_negative",
    "verify_dual_character_witness",
    "verify_dual_shell_result",
    "verify_rational_lasserre_certificate",
    "verify_lasserre_certificate",
    "verify_support_filtration_adapter",
    "verify_syndrome_aware_tower",
    "verify_syndrome_valid_coset",
]
