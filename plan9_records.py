"""Minimal persisted records for the Plan-9 ``J.1m_6`` campaign.

The records in this module deliberately stop at persistence and validation.
They do not import the unfinished widened-margin compiler.  A checker can
therefore decode campaign data before rebuilding the dictionary, roots,
support equations, affine projection, and final Brent equations through an
independent path.

Four record families are represented:

* :class:`Plan9Manifest` and :class:`Plan9WorkUnit` bind the fixed campaign and
  one exact nonlinear-transversal interval;
* :class:`Plan9SupportResult` contains either a completed exact count or a
  replayable first-unvisited :class:`Plan9SupportFrontier`;
* :class:`Plan9CoefficientAttempt` binds a concrete word, its supplied known
  point, and an exact occurrence-space affine projection; and
* :class:`Plan9SteeringRecord` records literal work-unit coverage and the one
  next-plan decision justified by it.

Hashes authenticate canonical payloads.  They never replace concrete words,
factor coefficients, affine rows, cursor states, or coverage partitions.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from math import gcd
from typing import Mapping, Sequence

from u3_branch import stable_digest


PLAN9_SCHEMA_VERSION = 1
PLAN9_ROOT_COUNT = 7_633
PLAN9_COLUMN_COUNT = 91_125
PLAN9_WEIGHT = 23
PLAN9_H = 6

ROOT_ORDER = "lexicographic_three_subsets_of_45_low_edges"
DOMAIN_RULE = (
    "fixed_base_corner; unique_low_seed_on_three_distance_one_edges; "
    "exactly_six_nonlinear_and_seven_flexible_margin_cover_one_terms"
)
FRONTIER_SEMANTICS = (
    "first unvisited concrete nonlinear transversal; when active, the stored "
    "seven-domain parity table is the exact canonical layer boundary"
)

COEFFICIENT_ROUTES = {
    "all_one",
    "finite_sign",
    "rational_probe",
    "affine_separator",
}
COEFFICIENT_OUTCOMES = {"positive", "negative", "unknown"}
COVERAGE_KINDS = {"pilot", "complete_j1m6"}
STEERING_DECISIONS = {
    "verified_rational_hit",
    "advance_to_h7_after_complete_j1m6_miss",
    "rational_core_followup",
    "support_backend_followup",
    "continue_j1m6_coverage",
}


class Plan9RecordError(ValueError):
    """A persisted Plan-9 record is malformed or internally inconsistent."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan9RecordError(message)


def _digest(value: object, label: str) -> str:
    _require(
        type(value) is str
        and len(value) == 64
        and all(character in "0123456789abcdef" for character in value),
        f"{label} must be a lowercase SHA-256 digest",
    )
    return value


def _strict_object(
    value: object,
    *,
    required: set[str],
    optional: set[str] | None = None,
    label: str,
) -> Mapping[str, object]:
    _require(type(value) is dict, f"{label} JSON must be an object")
    supplied = set(value)
    allowed = required | (set() if optional is None else optional)
    _require(
        required <= supplied <= allowed,
        f"{label} has missing or extra fields",
    )
    return value


def _int_tuple(
    value: object,
    label: str,
    *,
    lower: int = 0,
    upper: int | None = None,
    length: int | None = None,
    canonical: bool = False,
    distinct: bool = False,
) -> tuple[int, ...]:
    _require(type(value) in (list, tuple), f"{label} must be an array")
    result = tuple(value)
    _require(
        all(
            type(item) is int
            and item >= lower
            and (upper is None or item < upper)
            for item in result
        ),
        f"{label} contains an out-of-range or non-integral value",
    )
    if length is not None:
        _require(len(result) == length, f"{label} has the wrong length")
    if distinct:
        _require(len(set(result)) == len(result), f"{label} repeats a value")
    if canonical:
        _require(
            result == tuple(sorted(set(result))),
            f"{label} is not sorted and distinct",
        )
    return result


def _digest_tuple(value: object, label: str) -> tuple[str, ...]:
    _require(type(value) in (list, tuple), f"{label} must be an array")
    result = tuple(_digest(item, label) for item in value)
    _require(
        result == tuple(sorted(set(result))),
        f"{label} must be sorted and distinct",
    )
    return result


RationalPair = tuple[int, int]
FactorData = tuple[RationalPair, ...]
TermFactorData = tuple[int, tuple[FactorData, FactorData, FactorData]]


def _rational_pair(value: object, label: str) -> RationalPair:
    _require(
        type(value) in (list, tuple) and len(value) == 2,
        f"{label} must be a numerator/denominator pair",
    )
    numerator, denominator = value
    _require(
        type(numerator) is int
        and type(denominator) is int
        and denominator > 0
        and gcd(abs(numerator), denominator) == 1,
        f"{label} is not a canonical rational number",
    )
    return numerator, denominator


def _fraction(value: RationalPair) -> Fraction:
    return Fraction(value[0], value[1])


def _rational_vector(value: object, label: str) -> tuple[RationalPair, ...]:
    _require(type(value) in (list, tuple), f"{label} must be an array")
    return tuple(
        _rational_pair(item, f"{label}[{index}]")
        for index, item in enumerate(value)
    )


def _rational_matrix(
    value: object,
    label: str,
    *,
    width: int,
) -> tuple[tuple[RationalPair, ...], ...]:
    _require(type(value) in (list, tuple), f"{label} must be an array")
    rows = tuple(
        _rational_vector(row, f"{label}[{index}]")
        for index, row in enumerate(value)
    )
    _require(
        all(len(row) == width for row in rows),
        f"{label} has a row of the wrong width",
    )
    return rows


def _rank(rows: Sequence[Sequence[Fraction]], width: int) -> int:
    matrix = [list(row) for row in rows]
    pivot_row = 0
    for column in range(width):
        pivot = next(
            (row for row in range(pivot_row, len(matrix)) if matrix[row][column]),
            None,
        )
        if pivot is None:
            continue
        matrix[pivot_row], matrix[pivot] = matrix[pivot], matrix[pivot_row]
        scale = matrix[pivot_row][column]
        matrix[pivot_row] = [value / scale for value in matrix[pivot_row]]
        for row in range(len(matrix)):
            if row == pivot_row or not matrix[row][column]:
                continue
            multiple = matrix[row][column]
            matrix[row] = [
                left - multiple * right
                for left, right in zip(matrix[row], matrix[pivot_row])
            ]
        pivot_row += 1
        if pivot_row == len(matrix):
            break
    return pivot_row


def _encode_rational_vector(vector: Sequence[RationalPair]) -> list[list[int]]:
    return [[numerator, denominator] for numerator, denominator in vector]


def _encode_rational_matrix(
    matrix: Sequence[Sequence[RationalPair]],
) -> list[list[list[int]]]:
    return [_encode_rational_vector(row) for row in matrix]


def _known_point(value: object, label: str) -> tuple[TermFactorData, ...]:
    _require(type(value) in (list, tuple), f"{label} must be an array")
    terms: list[TermFactorData] = []
    for ordinal, item in enumerate(value):
        row = _strict_object(
            item,
            required={"column", "factors"},
            label=f"{label}[{ordinal}]",
        )
        column = row["column"]
        _require(
            type(column) is int and 0 <= column < PLAN9_COLUMN_COUNT,
            f"{label}[{ordinal}] has an invalid column",
        )
        supplied_factors = row["factors"]
        _require(
            type(supplied_factors) in (list, tuple) and len(supplied_factors) == 3,
            f"{label}[{ordinal}] must contain three factors",
        )
        factors = tuple(
            _rational_vector(factor, f"{label}[{ordinal}].factors[{axis}]")
            for axis, factor in enumerate(supplied_factors)
        )
        _require(
            all(len(factor) == 9 for factor in factors),
            f"{label}[{ordinal}] factor length changed",
        )
        terms.append((column, factors))  # type: ignore[arg-type]
    result = tuple(terms)
    _require(
        tuple(column for column, _ in result)
        == tuple(sorted({column for column, _ in result})),
        f"{label} columns must be sorted and distinct",
    )
    return result


def _encode_known_point(point: Sequence[TermFactorData]) -> list[dict[str, object]]:
    return [
        {
            "column": column,
            "factors": [
                _encode_rational_vector(factor) for factor in factors
            ],
        }
        for column, factors in point
    ]


def _word(value: object, label: str) -> tuple[int, ...]:
    return _int_tuple(
        value,
        label,
        upper=PLAN9_COLUMN_COUNT,
        length=PLAN9_WEIGHT,
        canonical=True,
    )


@dataclass(frozen=True, slots=True)
class Plan9Manifest:
    """Fixed mathematical and compiler inputs of the ``J.1m_6`` campaign."""

    dictionary_sha256: str
    target_sha256: str
    anchor_sha256: str
    root_manifest_sha256: str
    domain_catalog_sha256: str
    root_order: str = ROOT_ORDER
    domain_rule: str = DOMAIN_RULE
    active_h: int = PLAN9_H
    schema_version: int = PLAN9_SCHEMA_VERSION

    def __post_init__(self) -> None:
        _require(
            type(self.schema_version) is int
            and self.schema_version == PLAN9_SCHEMA_VERSION,
            "Plan-9 manifest schema version changed",
        )
        for label, value in (
            ("dictionary", self.dictionary_sha256),
            ("target", self.target_sha256),
            ("anchor", self.anchor_sha256),
            ("root manifest", self.root_manifest_sha256),
            ("domain catalog", self.domain_catalog_sha256),
        ):
            _digest(value, label)
        _require(self.root_order == ROOT_ORDER, "Plan-9 root ordering changed")
        _require(self.domain_rule == DOMAIN_RULE, "Plan-9 domain rule changed")
        _require(
            type(self.active_h) is int and self.active_h == PLAN9_H,
            "Plan 9 activates only h=6",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema_version": self.schema_version,
            "kind": "plan9_manifest",
            "dictionary_sha256": self.dictionary_sha256,
            "target_sha256": self.target_sha256,
            "anchor_sha256": self.anchor_sha256,
            "root_manifest_sha256": self.root_manifest_sha256,
            "domain_catalog_sha256": self.domain_catalog_sha256,
            "root_order": self.root_order,
            "domain_rule": self.domain_rule,
            "active_h": self.active_h,
            "weight": PLAN9_WEIGHT,
            "root_count": PLAN9_ROOT_COUNT,
        }

    @property
    def manifest_id(self) -> str:
        return stable_digest(self._payload())

    def to_data(self) -> dict[str, object]:
        data = self._payload()
        data["manifest_id"] = self.manifest_id
        return data

    @classmethod
    def from_data(cls, value: object) -> "Plan9Manifest":
        data = _strict_object(
            value,
            required={
                "schema_version", "kind", "dictionary_sha256", "target_sha256",
                "anchor_sha256", "root_manifest_sha256", "domain_catalog_sha256",
                "root_order", "domain_rule", "active_h", "weight", "root_count",
            },
            optional={"manifest_id"},
            label="Plan-9 manifest",
        )
        _require(data["kind"] == "plan9_manifest", "Plan-9 manifest kind changed")
        _require(
            data["weight"] == PLAN9_WEIGHT and data["root_count"] == PLAN9_ROOT_COUNT,
            "Plan-9 manifest mathematical constants changed",
        )
        try:
            result = cls(
                data["dictionary_sha256"],  # type: ignore[arg-type]
                data["target_sha256"],  # type: ignore[arg-type]
                data["anchor_sha256"],  # type: ignore[arg-type]
                data["root_manifest_sha256"],  # type: ignore[arg-type]
                data["domain_catalog_sha256"],  # type: ignore[arg-type]
                data["root_order"],  # type: ignore[arg-type]
                data["domain_rule"],  # type: ignore[arg-type]
                data["active_h"],  # type: ignore[arg-type]
                data["schema_version"],  # type: ignore[arg-type]
            )
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan9RecordError):
                raise
            raise Plan9RecordError("Plan-9 manifest fields are malformed") from exc
        if "manifest_id" in data:
            _require(data["manifest_id"] == result.manifest_id,
                     "Plan-9 manifest content digest changed")
        return result


@dataclass(frozen=True, slots=True)
class Plan9WorkUnit:
    """One exact lexicographic interval of concrete nonlinear transversals."""

    manifest_id: str
    root_ordinal: int
    root_sha256: str
    problem_sha256: str
    domain_catalog_sha256: str
    ordering_sha256: str
    configuration_sha256: str
    transversal_prefix: tuple[int, ...]
    interval_start: int
    interval_stop: int
    maximum_transitions: int
    maximum_states: int
    maximum_seconds: int
    h: int = PLAN9_H
    schema_version: int = PLAN9_SCHEMA_VERSION

    def __post_init__(self) -> None:
        _require(
            type(self.schema_version) is int
            and self.schema_version == PLAN9_SCHEMA_VERSION,
            "Plan-9 work-unit schema version changed",
        )
        for label, value in (
            ("manifest", self.manifest_id),
            ("root", self.root_sha256),
            ("problem", self.problem_sha256),
            ("domain catalog", self.domain_catalog_sha256),
            ("ordering", self.ordering_sha256),
            ("configuration", self.configuration_sha256),
        ):
            _digest(value, label)
        _require(
            type(self.root_ordinal) is int
            and 0 <= self.root_ordinal < PLAN9_ROOT_COUNT,
            "Plan-9 root ordinal is out of range",
        )
        _require(
            type(self.h) is int and self.h == PLAN9_H,
            "Plan-9 work units are restricted to h=6",
        )
        _require(
            type(self.transversal_prefix) is tuple
            and len(self.transversal_prefix) <= PLAN9_H
            and len(set(self.transversal_prefix)) == len(self.transversal_prefix)
            and all(
                type(column) is int and 0 <= column < PLAN9_COLUMN_COUNT
                for column in self.transversal_prefix
            ),
            "nonlinear-transversal prefix is malformed",
        )
        _require(
            type(self.interval_start) is int
            and type(self.interval_stop) is int
            and 0 <= self.interval_start < self.interval_stop,
            "nonlinear-transversal interval must be nonempty and half-open",
        )
        if len(self.transversal_prefix) == PLAN9_H:
            _require(
                (self.interval_start, self.interval_stop) == (0, 1),
                "a complete nonlinear transversal has only the interval [0,1)",
            )
        _require(
            type(self.maximum_transitions) is int and self.maximum_transitions >= 0,
            "transition cap must be a nonnegative exact integer",
        )
        _require(
            type(self.maximum_states) is int and self.maximum_states >= 1,
            "state cap must be a positive exact integer",
        )
        _require(
            type(self.maximum_seconds) is int and self.maximum_seconds >= 1,
            "time cap must be a positive exact integer",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema_version": self.schema_version,
            "kind": "plan9_j1m6_work_unit",
            "manifest_id": self.manifest_id,
            "root_ordinal": self.root_ordinal,
            "root_sha256": self.root_sha256,
            "problem_sha256": self.problem_sha256,
            "domain_catalog_sha256": self.domain_catalog_sha256,
            "ordering_sha256": self.ordering_sha256,
            "configuration_sha256": self.configuration_sha256,
            "h": self.h,
            "transversal_prefix": list(self.transversal_prefix),
            "interval": [self.interval_start, self.interval_stop],
            "caps": {
                "maximum_transitions": self.maximum_transitions,
                "maximum_states": self.maximum_states,
                "maximum_seconds": self.maximum_seconds,
            },
        }

    @property
    def work_unit_id(self) -> str:
        return stable_digest(self._payload())

    def to_data(self) -> dict[str, object]:
        data = self._payload()
        data["work_unit_id"] = self.work_unit_id
        return data

    @classmethod
    def from_data(cls, value: object) -> "Plan9WorkUnit":
        data = _strict_object(
            value,
            required={
                "schema_version", "kind", "manifest_id", "root_ordinal",
                "root_sha256", "problem_sha256", "domain_catalog_sha256",
                "ordering_sha256", "configuration_sha256", "h",
                "transversal_prefix", "interval", "caps",
            },
            optional={"work_unit_id"},
            label="Plan-9 work unit",
        )
        _require(data["kind"] == "plan9_j1m6_work_unit",
                 "Plan-9 work-unit kind changed")
        interval = _int_tuple(data["interval"], "work-unit interval", length=2)
        caps = _strict_object(
            data["caps"],
            required={"maximum_transitions", "maximum_states", "maximum_seconds"},
            label="work-unit caps",
        )
        try:
            result = cls(
                data["manifest_id"],  # type: ignore[arg-type]
                data["root_ordinal"],  # type: ignore[arg-type]
                data["root_sha256"],  # type: ignore[arg-type]
                data["problem_sha256"],  # type: ignore[arg-type]
                data["domain_catalog_sha256"],  # type: ignore[arg-type]
                data["ordering_sha256"],  # type: ignore[arg-type]
                data["configuration_sha256"],  # type: ignore[arg-type]
                _int_tuple(
                    data["transversal_prefix"],
                    "nonlinear-transversal prefix",
                    upper=PLAN9_COLUMN_COUNT,
                    distinct=True,
                ),
                interval[0],
                interval[1],
                caps["maximum_transitions"],  # type: ignore[arg-type]
                caps["maximum_states"],  # type: ignore[arg-type]
                caps["maximum_seconds"],  # type: ignore[arg-type]
                data["h"],  # type: ignore[arg-type]
                data["schema_version"],  # type: ignore[arg-type]
            )
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan9RecordError):
                raise
            raise Plan9RecordError("Plan-9 work-unit fields are malformed") from exc
        if "work_unit_id" in data:
            _require(data["work_unit_id"] == result.work_unit_id,
                     "Plan-9 work-unit content digest changed")
        return result


@dataclass(frozen=True, slots=True)
class Plan9SupportFrontier:
    """Exact first-unvisited nonlinear/flexible layer boundary."""

    work_unit_id: str
    problem_sha256: str
    segment_sha256: str
    exact_residual_histogram: bool
    use_permanent_prune: bool
    next_transversal_ordinal: int
    completed_support_count: int
    first_support_word: tuple[int, ...] | None
    active_nonlinear_columns: tuple[int, ...]
    flexible_domain_order: tuple[int, ...]
    flexible_next_layer: int
    states: tuple[tuple[int, int, tuple[int, ...]], ...]
    transitions: int
    peak_states: int
    schema_version: int = PLAN9_SCHEMA_VERSION

    def __post_init__(self) -> None:
        _require(
            type(self.schema_version) is int
            and self.schema_version == PLAN9_SCHEMA_VERSION,
            "Plan-9 frontier schema version changed",
        )
        _digest(self.work_unit_id, "frontier work unit")
        _digest(self.problem_sha256, "frontier problem")
        _digest(self.segment_sha256, "frontier completed segment")
        _require(type(self.exact_residual_histogram) is bool
                 and type(self.use_permanent_prune) is bool,
                 "frontier solver modes are malformed")
        _require(
            type(self.next_transversal_ordinal) is int
            and self.next_transversal_ordinal >= 0,
            "frontier transversal ordinal is malformed",
        )
        _require(
            type(self.completed_support_count) is int
            and self.completed_support_count >= 0,
            "frontier partial support count is malformed",
        )
        _require((self.completed_support_count == 0
                  and self.first_support_word is None)
                 or (self.completed_support_count > 0
                     and self.first_support_word is not None),
                 "frontier partial witness status is inconsistent")
        if self.first_support_word is not None:
            _word(self.first_support_word, "frontier first support word")
        _require(
            type(self.active_nonlinear_columns) is tuple
            and len(self.active_nonlinear_columns) in (0, PLAN9_H)
            and len(set(self.active_nonlinear_columns))
            == len(self.active_nonlinear_columns)
            and all(
                type(column) is int and 0 <= column < PLAN9_COLUMN_COUNT
                for column in self.active_nonlinear_columns
            ),
            "frontier active nonlinear transversal is malformed",
        )
        _require(
            type(self.flexible_domain_order) is tuple
            and len(set(self.flexible_domain_order)) == len(self.flexible_domain_order)
            and all(
                type(goal) is int and 0 <= goal < 729
                for goal in self.flexible_domain_order
            ),
            "frontier flexible-domain order is malformed",
        )
        _require(
            type(self.flexible_next_layer) is int
            and 0 <= self.flexible_next_layer <= 7,
            "frontier flexible layer is out of range",
        )
        if not self.active_nonlinear_columns:
            _require(
                not self.flexible_domain_order
                and self.flexible_next_layer == 0
                and not self.states,
                "a transversal-boundary frontier contains flexible DP state",
            )
        else:
            _require(
                len(self.flexible_domain_order) == 7 and self.states,
                "an active transversal frontier omitted its seven-domain state",
            )
            masks = tuple(row[0] for row in self.states if type(row) is tuple and row)
            _require(
                type(self.states) is tuple
                and all(
                    type(row) is tuple
                    and len(row) == 3
                    and type(row[0]) is int
                    and row[0] >= 0
                    and type(row[1]) is int
                    and row[1] > 0
                    and type(row[2]) is tuple
                    and len(row[2]) == self.flexible_next_layer
                    and len(set(row[2])) == len(row[2])
                    and all(
                        type(column) is int and 0 <= column < PLAN9_COLUMN_COUNT
                        for column in row[2]
                    )
                    for row in self.states
                )
                and masks == tuple(sorted(set(masks))),
                "frontier parity states are malformed or noncanonical",
            )
        _require(
            type(self.transitions) is int and self.transitions >= 0
            and type(self.peak_states) is int and self.peak_states >= 1,
            "frontier counters are malformed",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema_version": self.schema_version,
            "kind": "plan9_j1m6_support_frontier",
            "work_unit_id": self.work_unit_id,
            "problem_sha256": self.problem_sha256,
            "segment_sha256": self.segment_sha256,
            "exact_residual_histogram": self.exact_residual_histogram,
            "use_permanent_prune": self.use_permanent_prune,
            "next_transversal_ordinal": self.next_transversal_ordinal,
            "completed_support_count": self.completed_support_count,
            "first_support_word": (None if self.first_support_word is None
                                   else list(self.first_support_word)),
            "active_nonlinear_columns": list(self.active_nonlinear_columns),
            "flexible_domain_order": list(self.flexible_domain_order),
            "flexible_next_layer": self.flexible_next_layer,
            "states": [
                [mask, count, list(witness)] for mask, count, witness in self.states
            ],
            "transitions": self.transitions,
            "peak_states": self.peak_states,
            "semantics": FRONTIER_SEMANTICS,
        }

    @property
    def frontier_id(self) -> str:
        return stable_digest(self._payload())

    def to_data(self) -> dict[str, object]:
        data = self._payload()
        data["frontier_id"] = self.frontier_id
        return data

    @classmethod
    def from_data(cls, value: object) -> "Plan9SupportFrontier":
        data = _strict_object(
            value,
            required={
                "schema_version", "kind", "work_unit_id", "problem_sha256",
                "segment_sha256", "exact_residual_histogram",
                "use_permanent_prune",
                "next_transversal_ordinal", "completed_support_count",
                "first_support_word",
                "active_nonlinear_columns", "flexible_domain_order",
                "flexible_next_layer", "states", "transitions", "peak_states",
                "semantics",
            },
            optional={"frontier_id"},
            label="Plan-9 support frontier",
        )
        _require(data["kind"] == "plan9_j1m6_support_frontier",
                 "Plan-9 frontier kind changed")
        _require(data["semantics"] == FRONTIER_SEMANTICS,
                 "Plan-9 frontier semantics changed")
        _require(type(data["states"]) in (list, tuple),
                 "frontier states must be an array")
        states = []
        for ordinal, row in enumerate(data["states"]):
            _require(type(row) in (list, tuple) and len(row) == 3,
                     f"frontier state {ordinal} is malformed")
            states.append((
                row[0],
                row[1],
                _int_tuple(
                    row[2], f"frontier state {ordinal} witness",
                    upper=PLAN9_COLUMN_COUNT, distinct=True,
                ),
            ))
        try:
            result = cls(
                data["work_unit_id"],  # type: ignore[arg-type]
                data["problem_sha256"],  # type: ignore[arg-type]
                data["segment_sha256"],  # type: ignore[arg-type]
                data["exact_residual_histogram"],  # type: ignore[arg-type]
                data["use_permanent_prune"],  # type: ignore[arg-type]
                data["next_transversal_ordinal"],  # type: ignore[arg-type]
                data["completed_support_count"],  # type: ignore[arg-type]
                (None if data["first_support_word"] is None else _word(
                    data["first_support_word"], "frontier first support word"
                )),
                _int_tuple(
                    data["active_nonlinear_columns"],
                    "frontier nonlinear columns",
                    upper=PLAN9_COLUMN_COUNT,
                    distinct=True,
                ),
                _int_tuple(
                    data["flexible_domain_order"],
                    "frontier flexible-domain order",
                    upper=729,
                    distinct=True,
                ),
                data["flexible_next_layer"],  # type: ignore[arg-type]
                tuple(states),
                data["transitions"],  # type: ignore[arg-type]
                data["peak_states"],  # type: ignore[arg-type]
                data["schema_version"],  # type: ignore[arg-type]
            )
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan9RecordError):
                raise
            raise Plan9RecordError("Plan-9 frontier fields are malformed") from exc
        if "frontier_id" in data:
            _require(data["frontier_id"] == result.frontier_id,
                     "Plan-9 frontier content digest changed")
        return result


@dataclass(frozen=True, slots=True)
class Plan9SupportResult:
    """Completed exact support count or an explicitly unfinished frontier."""

    work_unit: Plan9WorkUnit
    completed: bool
    exact_support_count: int | None
    witnesses: tuple[tuple[int, ...], ...]
    frontier: Plan9SupportFrontier | None
    schema_version: int = PLAN9_SCHEMA_VERSION

    def __post_init__(self) -> None:
        _require(
            type(self.schema_version) is int
            and self.schema_version == PLAN9_SCHEMA_VERSION,
            "Plan-9 support-result schema version changed",
        )
        _require(type(self.work_unit) is Plan9WorkUnit,
                 "support result requires a typed work unit")
        _require(type(self.completed) is bool,
                 "support completion status must be Boolean")
        _require(
            type(self.witnesses) is tuple
            and all(type(word) is tuple for word in self.witnesses),
            "support witnesses must be a tuple of words",
        )
        for word in self.witnesses:
            _word(word, "support witness")
        _require(
            self.witnesses == tuple(sorted(set(self.witnesses))),
            "support witnesses must be canonical and distinct",
        )
        if self.completed:
            _require(
                type(self.exact_support_count) is int
                and self.exact_support_count >= 0
                and self.frontier is None,
                "completed support result lacks one exact terminal count",
            )
            if self.exact_support_count == 0:
                _require(not self.witnesses,
                         "zero support count contains a witness")
            else:
                _require(
                    bool(self.witnesses)
                    and len(self.witnesses) <= self.exact_support_count,
                    "positive support count omitted its concrete witness",
                )
        else:
            _require(
                self.exact_support_count is None
                and not self.witnesses
                and type(self.frontier) is Plan9SupportFrontier,
                "unfinished support result must contain only a frontier",
            )
            frontier = self.frontier
            _require(
                frontier.work_unit_id == self.work_unit.work_unit_id
                and frontier.problem_sha256 == self.work_unit.problem_sha256,
                "support frontier belongs to another work unit or problem",
            )
            _require(
                self.work_unit.interval_start
                <= frontier.next_transversal_ordinal
                < self.work_unit.interval_stop,
                "support frontier is outside its nonlinear interval",
            )

    def _payload(self) -> dict[str, object]:
        return {
            "schema_version": self.schema_version,
            "kind": "plan9_j1m6_support_result",
            "work_unit": self.work_unit.to_data(),
            "completed": self.completed,
            "exact_support_count": self.exact_support_count,
            "witnesses": [list(word) for word in self.witnesses],
            "frontier": None if self.frontier is None else self.frontier.to_data(),
        }

    @property
    def result_id(self) -> str:
        return stable_digest(self._payload())

    def to_data(self) -> dict[str, object]:
        data = self._payload()
        data["result_id"] = self.result_id
        return data

    @classmethod
    def from_data(cls, value: object) -> "Plan9SupportResult":
        data = _strict_object(
            value,
            required={
                "schema_version", "kind", "work_unit", "completed",
                "exact_support_count", "witnesses", "frontier",
            },
            optional={"result_id"},
            label="Plan-9 support result",
        )
        _require(data["kind"] == "plan9_j1m6_support_result",
                 "Plan-9 support-result kind changed")
        _require(type(data["witnesses"]) in (list, tuple),
                 "support witnesses must be an array")
        witnesses = tuple(
            _word(word, f"support witness {ordinal}")
            for ordinal, word in enumerate(data["witnesses"])
        )
        frontier = (
            None if data["frontier"] is None
            else Plan9SupportFrontier.from_data(data["frontier"])
        )
        try:
            result = cls(
                Plan9WorkUnit.from_data(data["work_unit"]),
                data["completed"],  # type: ignore[arg-type]
                data["exact_support_count"],  # type: ignore[arg-type]
                witnesses,
                frontier,
                data["schema_version"],  # type: ignore[arg-type]
            )
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan9RecordError):
                raise
            raise Plan9RecordError("Plan-9 support-result fields are malformed") from exc
        if "result_id" in data:
            _require(data["result_id"] == result.result_id,
                     "Plan-9 support-result content digest changed")
        return result


@dataclass(frozen=True, slots=True)
class Plan9CoefficientAttempt:
    """One concrete-word coefficient attempt with exact affine provenance.

    ``fixed_point`` contains the seven anchor and three seed terms.
    ``core_point`` is empty unless one concrete six-term nonlinear point was
    actually attempted; a positive outcome requires it in full.  The affine
    projection is checked here as exact rational linear algebra, while the
    independent mathematical checker remains responsible for rebuilding its
    occurrence equations and the literal rank-one/Brent equations.
    """

    manifest_id: str
    support_result_id: str
    root_sha256: str
    word: tuple[int, ...]
    fixed_indices: tuple[int, ...]
    nonlinear_indices: tuple[int, ...]
    flexible_indices: tuple[int, ...]
    fixed_point: tuple[TermFactorData, ...]
    core_point: tuple[TermFactorData, ...]
    occurrence_order: tuple[tuple[int, int, int], ...]
    affine_rows: tuple[tuple[RationalPair, ...], ...]
    affine_rhs: tuple[RationalPair, ...]
    affine_particular: tuple[RationalPair, ...] | None
    affine_kernel: tuple[tuple[RationalPair, ...], ...]
    affine_separator: tuple[RationalPair, ...] | None
    f1_cells: tuple[int, ...]
    route: str
    outcome: str
    lift_sha256: str | None
    equations_verified: int
    reason: str | None
    schema_version: int = PLAN9_SCHEMA_VERSION

    def __post_init__(self) -> None:
        _require(
            type(self.schema_version) is int
            and self.schema_version == PLAN9_SCHEMA_VERSION,
            "Plan-9 coefficient-attempt schema version changed",
        )
        for label, value in (
            ("manifest", self.manifest_id),
            ("support result", self.support_result_id),
            ("root", self.root_sha256),
        ):
            _digest(value, label)
        _word(self.word, "coefficient word")
        for values, length, label in (
            (self.fixed_indices, 10, "fixed indices"),
            (self.nonlinear_indices, 6, "nonlinear indices"),
            (self.flexible_indices, 7, "flexible indices"),
        ):
            _require(
                type(values) is tuple and len(values) == length
                and values == tuple(sorted(set(values)))
                and all(
                    type(column) is int and 0 <= column < PLAN9_COLUMN_COUNT
                    for column in values
                ),
                f"{label} are malformed",
            )
        _require(
            set(self.fixed_indices).isdisjoint(self.nonlinear_indices)
            and set(self.fixed_indices).isdisjoint(self.flexible_indices)
            and set(self.nonlinear_indices).isdisjoint(self.flexible_indices)
            and set(self.fixed_indices)
            | set(self.nonlinear_indices)
            | set(self.flexible_indices)
            == set(self.word),
            "fixed/nonlinear/flexible indices do not partition the 23-term word",
        )
        _require(
            type(self.fixed_point) is tuple
            and tuple(column for column, _ in self.fixed_point) == self.fixed_indices,
            "fixed known point does not cover the anchor and seeds",
        )
        _known_point(_encode_known_point(self.fixed_point), "fixed point")
        _require(type(self.core_point) is tuple,
                 "core point must be a tuple")
        _known_point(_encode_known_point(self.core_point), "core point")
        _require(
            not self.core_point
            or tuple(column for column, _ in self.core_point) == self.nonlinear_indices,
            "attempted core point does not cover all six nonlinear terms",
        )
        _require(
            type(self.occurrence_order) is tuple
            and self.occurrence_order == tuple(sorted(set(self.occurrence_order)))
            and self.occurrence_order
            and all(
                type(item) is tuple
                and len(item) == 3
                and type(item[0]) is int
                and item[0] in set(self.nonlinear_indices)
                and type(item[1]) is int
                and item[1] >= 0
                and type(item[2]) is int
                and 0 <= item[2] < 729
                for item in self.occurrence_order
            )
            and set(item[0] for item in self.occurrence_order)
            == set(self.nonlinear_indices),
            "tagged nonlinear occurrence order is malformed",
        )
        width = len(self.occurrence_order)
        _require(type(self.affine_rows) is tuple,
                 "affine rows must be a tuple")
        _require(
            all(type(row) is tuple and len(row) == width for row in self.affine_rows),
            "affine row width disagrees with occurrence order",
        )
        _rational_matrix(self.affine_rows, "affine rows", width=width)
        _require(
            type(self.affine_rhs) is tuple
            and len(self.affine_rhs) == len(self.affine_rows),
            "affine RHS length changed",
        )
        _rational_vector(self.affine_rhs, "affine RHS")
        _require(type(self.affine_kernel) is tuple,
                 "affine kernel must be a tuple")
        _rational_matrix(self.affine_kernel, "affine kernel", width=width)
        _require(
            type(self.f1_cells) is tuple
            and self.f1_cells == tuple(sorted(set(self.f1_cells)))
            and all(type(cell) is int and 0 <= cell < 729 for cell in self.f1_cells),
            "f=1 localization cells are malformed",
        )

        matrix = [[_fraction(value) for value in row] for row in self.affine_rows]
        rhs = [_fraction(value) for value in self.affine_rhs]
        rank = _rank(matrix, width)
        if self.affine_particular is None:
            _require(
                not self.affine_kernel and self.affine_separator is not None,
                "inconsistent affine projection requires one charged separator",
            )
            separator_pairs = _rational_vector(
                self.affine_separator, "affine separator"
            )
            _require(
                len(separator_pairs) == len(matrix),
                "affine separator has the wrong row dimension",
            )
            separator = [_fraction(value) for value in separator_pairs]
            annihilator = [
                sum(separator[row] * matrix[row][column]
                    for row in range(len(matrix)))
                for column in range(width)
            ]
            charge = sum(separator[row] * rhs[row] for row in range(len(matrix)))
            _require(
                all(value == 0 for value in annihilator) and charge != 0,
                "affine separator does not replay lambda*A=0, lambda*b!=0",
            )
        else:
            particular_pairs = _rational_vector(
                self.affine_particular, "affine particular solution"
            )
            _require(
                len(particular_pairs) == width and self.affine_separator is None,
                "consistent affine projection has malformed particular/separator data",
            )
            particular = [_fraction(value) for value in particular_pairs]
            _require(
                all(
                    sum(coefficient * particular[column]
                        for column, coefficient in enumerate(row)) == value
                    for row, value in zip(matrix, rhs)
                ),
                "affine particular solution does not satisfy the literal RHS",
            )
            kernel = [
                [_fraction(value) for value in vector]
                for vector in self.affine_kernel
            ]
            _require(
                len(kernel) == width - rank
                and _rank(kernel, width) == len(kernel)
                and all(
                    sum(coefficient * vector[column]
                        for column, coefficient in enumerate(row)) == 0
                    for vector in kernel for row in matrix
                ),
                "affine kernel is not a complete independent nullspace basis",
            )

        _require(self.route in COEFFICIENT_ROUTES,
                 "unknown Plan-9 coefficient route")
        _require(self.outcome in COEFFICIENT_OUTCOMES,
                 "unknown Plan-9 coefficient outcome")
        _require(type(self.equations_verified) is int,
                 "equation count must be an exact integer")
        if self.outcome == "positive":
            _require(
                self.route in {"all_one", "finite_sign", "rational_probe"}
                and tuple(column for column, _ in self.core_point)
                == self.nonlinear_indices
                and self.affine_particular is not None
                and self.lift_sha256 is not None
                and self.equations_verified == 729
                and self.reason is None,
                "positive coefficient result lacks its complete replay witness",
            )
            _digest(self.lift_sha256, "positive lift")
        elif self.outcome == "negative":
            _require(
                self.route == "affine_separator"
                and self.affine_particular is None
                and self.affine_separator is not None
                and self.lift_sha256 is None
                and self.equations_verified == 0
                and type(self.reason) is str
                and bool(self.reason),
                "minimal schema accepts negatives only by a literal affine separator",
            )
        else:
            _require(
                self.route in {"all_one", "finite_sign", "rational_probe"}
                and self.affine_particular is not None
                and self.lift_sha256 is None
                and self.equations_verified == 0
                and type(self.reason) is str
                and bool(self.reason),
                "unknown coefficient result is malformed or overclaims a negative",
            )

    def _projection_payload(self) -> dict[str, object]:
        return {
            "occurrence_order": [list(item) for item in self.occurrence_order],
            "affine_rows": _encode_rational_matrix(self.affine_rows),
            "affine_rhs": _encode_rational_vector(self.affine_rhs),
            "affine_particular": (
                None if self.affine_particular is None
                else _encode_rational_vector(self.affine_particular)
            ),
            "affine_kernel": _encode_rational_matrix(self.affine_kernel),
            "affine_separator": (
                None if self.affine_separator is None
                else _encode_rational_vector(self.affine_separator)
            ),
            "f1_cells": list(self.f1_cells),
        }

    @property
    def fixed_point_sha256(self) -> str:
        return stable_digest(_encode_known_point(self.fixed_point))

    @property
    def core_point_sha256(self) -> str | None:
        return None if not self.core_point else stable_digest(
            _encode_known_point(self.core_point)
        )

    @property
    def projection_sha256(self) -> str:
        return stable_digest(self._projection_payload())

    def _payload(self) -> dict[str, object]:
        return {
            "schema_version": self.schema_version,
            "kind": "plan9_coefficient_attempt",
            "manifest_id": self.manifest_id,
            "support_result_id": self.support_result_id,
            "root_sha256": self.root_sha256,
            "word": list(self.word),
            "fixed_indices": list(self.fixed_indices),
            "nonlinear_indices": list(self.nonlinear_indices),
            "flexible_indices": list(self.flexible_indices),
            "fixed_point": _encode_known_point(self.fixed_point),
            "fixed_point_sha256": self.fixed_point_sha256,
            "core_point": _encode_known_point(self.core_point),
            "core_point_sha256": self.core_point_sha256,
            "projection": self._projection_payload(),
            "projection_sha256": self.projection_sha256,
            "route": self.route,
            "outcome": self.outcome,
            "lift_sha256": self.lift_sha256,
            "equations_verified": self.equations_verified,
            "reason": self.reason,
        }

    @property
    def attempt_id(self) -> str:
        return stable_digest(self._payload())

    def to_data(self) -> dict[str, object]:
        data = self._payload()
        data["attempt_id"] = self.attempt_id
        return data

    @classmethod
    def from_data(cls, value: object) -> "Plan9CoefficientAttempt":
        data = _strict_object(
            value,
            required={
                "schema_version", "kind", "manifest_id", "support_result_id",
                "root_sha256", "word", "fixed_indices", "nonlinear_indices",
                "flexible_indices", "fixed_point", "fixed_point_sha256",
                "core_point", "core_point_sha256", "projection",
                "projection_sha256", "route", "outcome", "lift_sha256",
                "equations_verified", "reason",
            },
            optional={"attempt_id"},
            label="Plan-9 coefficient attempt",
        )
        _require(data["kind"] == "plan9_coefficient_attempt",
                 "Plan-9 coefficient-attempt kind changed")
        projection = _strict_object(
            data["projection"],
            required={
                "occurrence_order", "affine_rows", "affine_rhs",
                "affine_particular", "affine_kernel", "affine_separator",
                "f1_cells",
            },
            label="coefficient affine projection",
        )
        occurrence_order_raw = projection["occurrence_order"]
        _require(type(occurrence_order_raw) in (list, tuple),
                 "occurrence order must be an array")
        occurrence_order = tuple(
            _int_tuple(item, f"occurrence {ordinal}", length=3)
            for ordinal, item in enumerate(occurrence_order_raw)
        )
        width = len(occurrence_order)
        affine_rows = _rational_matrix(
            projection["affine_rows"], "affine rows", width=width
        )
        affine_rhs = _rational_vector(projection["affine_rhs"], "affine RHS")
        affine_particular = (
            None if projection["affine_particular"] is None
            else _rational_vector(
                projection["affine_particular"], "affine particular solution"
            )
        )
        affine_kernel = _rational_matrix(
            projection["affine_kernel"], "affine kernel", width=width
        )
        affine_separator = (
            None if projection["affine_separator"] is None
            else _rational_vector(
                projection["affine_separator"], "affine separator"
            )
        )
        try:
            result = cls(
                data["manifest_id"],  # type: ignore[arg-type]
                data["support_result_id"],  # type: ignore[arg-type]
                data["root_sha256"],  # type: ignore[arg-type]
                _word(data["word"], "coefficient word"),
                _int_tuple(
                    data["fixed_indices"], "fixed indices",
                    upper=PLAN9_COLUMN_COUNT, length=10, canonical=True,
                ),
                _int_tuple(
                    data["nonlinear_indices"], "nonlinear indices",
                    upper=PLAN9_COLUMN_COUNT, length=6, canonical=True,
                ),
                _int_tuple(
                    data["flexible_indices"], "flexible indices",
                    upper=PLAN9_COLUMN_COUNT, length=7, canonical=True,
                ),
                _known_point(data["fixed_point"], "fixed point"),
                _known_point(data["core_point"], "core point"),
                occurrence_order,
                affine_rows,
                affine_rhs,
                affine_particular,
                affine_kernel,
                affine_separator,
                _int_tuple(
                    projection["f1_cells"], "f=1 cells",
                    upper=729, canonical=True,
                ),
                data["route"],  # type: ignore[arg-type]
                data["outcome"],  # type: ignore[arg-type]
                data["lift_sha256"],  # type: ignore[arg-type]
                data["equations_verified"],  # type: ignore[arg-type]
                data["reason"],  # type: ignore[arg-type]
                data["schema_version"],  # type: ignore[arg-type]
            )
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan9RecordError):
                raise
            raise Plan9RecordError(
                "Plan-9 coefficient-attempt fields are malformed"
            ) from exc
        _require(data["fixed_point_sha256"] == result.fixed_point_sha256,
                 "fixed known-point digest changed")
        _require(data["core_point_sha256"] == result.core_point_sha256,
                 "attempted core-point digest changed")
        _require(data["projection_sha256"] == result.projection_sha256,
                 "coefficient projection digest changed")
        if "attempt_id" in data:
            _require(data["attempt_id"] == result.attempt_id,
                     "Plan-9 coefficient-attempt content digest changed")
        return result


@dataclass(frozen=True, slots=True)
class Plan9SteeringRecord:
    """Coverage partition and the single next-plan decision it justifies."""

    manifest_id: str
    coverage_kind: str
    declared_work_unit_ids: tuple[str, ...]
    completed_work_unit_ids: tuple[str, ...]
    frontier_work_unit_ids: tuple[str, ...]
    support_result_ids: tuple[str, ...]
    coverage_entries: tuple[tuple[int, str, str], ...]
    completed_root_ordinals: tuple[int, ...]
    completed_support_word_count: int
    coefficient_attempt_ids: tuple[str, ...]
    verified_positive_attempt_ids: tuple[str, ...]
    decision: str
    reason: str
    schema_version: int = PLAN9_SCHEMA_VERSION

    def __post_init__(self) -> None:
        _require(
            type(self.schema_version) is int
            and self.schema_version == PLAN9_SCHEMA_VERSION,
            "Plan-9 steering schema version changed",
        )
        _digest(self.manifest_id, "steering manifest")
        _require(self.coverage_kind in COVERAGE_KINDS,
                 "unknown Plan-9 coverage kind")
        for values, label in (
            (self.declared_work_unit_ids, "declared work-unit IDs"),
            (self.completed_work_unit_ids, "completed work-unit IDs"),
            (self.frontier_work_unit_ids, "frontier work-unit IDs"),
            (self.support_result_ids, "support-result IDs"),
            (self.coefficient_attempt_ids, "coefficient-attempt IDs"),
            (self.verified_positive_attempt_ids, "positive-attempt IDs"),
        ):
            _require(type(values) is tuple, f"{label} must be a tuple")
            _digest_tuple(values, label)
        _require(
            set(self.completed_work_unit_ids).isdisjoint(self.frontier_work_unit_ids)
            and set(self.completed_work_unit_ids) | set(self.frontier_work_unit_ids)
            == set(self.declared_work_unit_ids),
            "completed/frontier work units do not partition declared coverage",
        )
        _require(
            len(self.support_result_ids) == len(self.declared_work_unit_ids),
            "steering coverage requires one support result per declared work unit",
        )
        _require(
            type(self.coverage_entries) is tuple
            and all(type(entry) is tuple and len(entry) == 3
                    for entry in self.coverage_entries),
            "steering coverage entries must be root/work/result triples",
        )
        for root, work_unit_id, result_id in self.coverage_entries:
            _require(type(root) is int and 0 <= root < PLAN9_ROOT_COUNT,
                     "steering coverage entry has an invalid root ordinal")
            _digest(work_unit_id, "coverage work unit")
            _digest(result_id, "coverage support result")
        _require(
            self.coverage_entries
            == tuple(sorted(self.coverage_entries, key=lambda entry: entry[0]))
            and len({entry[0] for entry in self.coverage_entries})
            == len(self.coverage_entries)
            and len({entry[1] for entry in self.coverage_entries})
            == len(self.coverage_entries)
            and len({entry[2] for entry in self.coverage_entries})
            == len(self.coverage_entries),
            "steering coverage entries are not a canonical one-to-one root ledger",
        )
        _require(
            {entry[1] for entry in self.coverage_entries}
            == set(self.declared_work_unit_ids)
            and {entry[2] for entry in self.coverage_entries}
            == set(self.support_result_ids),
            "steering coverage entries do not bind every declared work/result",
        )
        _require(
            set(self.verified_positive_attempt_ids)
            <= set(self.coefficient_attempt_ids),
            "positive attempts are outside the coefficient-attempt ledger",
        )
        _require(
            type(self.completed_root_ordinals) is tuple
            and self.completed_root_ordinals
            == tuple(sorted(set(self.completed_root_ordinals)))
            and all(
                type(root) is int and 0 <= root < PLAN9_ROOT_COUNT
                for root in self.completed_root_ordinals
            ),
            "steering record lacks a canonical completed real-root ledger",
        )
        completed_work_ids = set(self.completed_work_unit_ids)
        _require(
            self.completed_root_ordinals == tuple(
                entry[0] for entry in self.coverage_entries
                if entry[1] in completed_work_ids
            ),
            "completed roots do not match the completed work/result ledger",
        )
        _require(
            type(self.completed_support_word_count) is int
            and self.completed_support_word_count >= 0,
            "completed support-word count is malformed",
        )
        _require(self.decision in STEERING_DECISIONS,
                 "unknown Plan-9 steering decision")
        _require(type(self.reason) is str and bool(self.reason),
                 "Plan-9 steering decision requires a reason")

        if self.decision == "verified_rational_hit":
            _require(
                bool(self.verified_positive_attempt_ids)
                and self.completed_support_word_count > 0,
                "rational-hit steering lacks a positive coefficient witness",
            )
        elif self.decision == "advance_to_h7_after_complete_j1m6_miss":
            _require(
                self.coverage_kind == "complete_j1m6"
                and not self.frontier_work_unit_ids
                and self.completed_root_ordinals == tuple(range(PLAN9_ROOT_COUNT))
                and len(self.coverage_entries) == PLAN9_ROOT_COUNT
                and self.completed_support_word_count == 0
                and not self.verified_positive_attempt_ids,
                "h=7 steering requires a complete exact J.1m6 support miss",
            )
        elif self.decision == "rational_core_followup":
            _require(
                self.completed_support_word_count > 0
                and not self.verified_positive_attempt_ids,
                "rational-core steering requires support hits but no rational hit",
            )
        elif self.decision == "support_backend_followup":
            _require(
                bool(self.frontier_work_unit_ids),
                "support-backend steering requires unfinished exact frontiers",
            )
        else:
            _require(
                self.coverage_kind == "pilot"
                and not self.verified_positive_attempt_ids,
                "continued J.1m6 coverage is only a nonterminal pilot decision",
            )

    def _payload(self) -> dict[str, object]:
        return {
            "schema_version": self.schema_version,
            "kind": "plan9_coverage_steering_record",
            "manifest_id": self.manifest_id,
            "coverage_kind": self.coverage_kind,
            "declared_work_unit_ids": list(self.declared_work_unit_ids),
            "completed_work_unit_ids": list(self.completed_work_unit_ids),
            "frontier_work_unit_ids": list(self.frontier_work_unit_ids),
            "support_result_ids": list(self.support_result_ids),
            "coverage_entries": [list(entry) for entry in self.coverage_entries],
            "completed_root_ordinals": list(self.completed_root_ordinals),
            "completed_support_word_count": self.completed_support_word_count,
            "coefficient_attempt_ids": list(self.coefficient_attempt_ids),
            "verified_positive_attempt_ids": list(
                self.verified_positive_attempt_ids
            ),
            "decision": self.decision,
            "reason": self.reason,
        }

    @property
    def record_id(self) -> str:
        return stable_digest(self._payload())

    def to_data(self) -> dict[str, object]:
        data = self._payload()
        data["record_id"] = self.record_id
        return data

    @classmethod
    def from_data(cls, value: object) -> "Plan9SteeringRecord":
        data = _strict_object(
            value,
            required={
                "schema_version", "kind", "manifest_id", "coverage_kind",
                "declared_work_unit_ids", "completed_work_unit_ids",
                "frontier_work_unit_ids", "support_result_ids",
                "coverage_entries",
                "completed_root_ordinals", "completed_support_word_count",
                "coefficient_attempt_ids", "verified_positive_attempt_ids",
                "decision", "reason",
            },
            optional={"record_id"},
            label="Plan-9 steering record",
        )
        _require(data["kind"] == "plan9_coverage_steering_record",
                 "Plan-9 steering kind changed")
        _require(type(data["coverage_entries"]) in (list, tuple),
                 "steering coverage entries must be an array")
        coverage_entries = []
        for ordinal, entry in enumerate(data["coverage_entries"]):
            _require(type(entry) in (list, tuple) and len(entry) == 3,
                     f"steering coverage entry {ordinal} is malformed")
            coverage_entries.append((
                _int_tuple(entry[:1], f"coverage root {ordinal}",
                           upper=PLAN9_ROOT_COUNT, length=1)[0],
                _digest(entry[1], f"coverage work unit {ordinal}"),
                _digest(entry[2], f"coverage support result {ordinal}"),
            ))
        try:
            result = cls(
                data["manifest_id"],  # type: ignore[arg-type]
                data["coverage_kind"],  # type: ignore[arg-type]
                _digest_tuple(data["declared_work_unit_ids"], "declared work-unit IDs"),
                _digest_tuple(data["completed_work_unit_ids"], "completed work-unit IDs"),
                _digest_tuple(data["frontier_work_unit_ids"], "frontier work-unit IDs"),
                _digest_tuple(data["support_result_ids"], "support-result IDs"),
                tuple(coverage_entries),
                _int_tuple(
                    data["completed_root_ordinals"], "completed root ordinals",
                    upper=PLAN9_ROOT_COUNT, canonical=True,
                ),
                data["completed_support_word_count"],  # type: ignore[arg-type]
                _digest_tuple(data["coefficient_attempt_ids"], "coefficient-attempt IDs"),
                _digest_tuple(
                    data["verified_positive_attempt_ids"], "positive-attempt IDs"
                ),
                data["decision"],  # type: ignore[arg-type]
                data["reason"],  # type: ignore[arg-type]
                data["schema_version"],  # type: ignore[arg-type]
            )
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan9RecordError):
                raise
            raise Plan9RecordError("Plan-9 steering fields are malformed") from exc
        if "record_id" in data:
            _require(data["record_id"] == result.record_id,
                     "Plan-9 steering content digest changed")
        return result


__all__ = [
    "COEFFICIENT_OUTCOMES",
    "COEFFICIENT_ROUTES",
    "COVERAGE_KINDS",
    "DOMAIN_RULE",
    "FRONTIER_SEMANTICS",
    "PLAN9_COLUMN_COUNT",
    "PLAN9_H",
    "PLAN9_ROOT_COUNT",
    "PLAN9_SCHEMA_VERSION",
    "PLAN9_WEIGHT",
    "Plan9CoefficientAttempt",
    "Plan9Manifest",
    "Plan9RecordError",
    "Plan9SteeringRecord",
    "Plan9SupportFrontier",
    "Plan9SupportResult",
    "Plan9WorkUnit",
    "ROOT_ORDER",
    "STEERING_DECISIONS",
]
