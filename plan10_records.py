"""Minimal, literal persistence records for the Plan-10 ``J.1m_7`` campaign.

The module deliberately contains no compiler or solver.  It fixes the inputs
of the campaign, describes one half-open interval of canonical six-port core
ordinals, and stores either an exact terminal result or an atomic frontier at
the first wholly unvisited core.  Buffer joins and flexible-DP work inside a
core are never checkpointed: if a cap fires there, that provisional work is
discarded and the same core ordinal is replayed.

Hashes bind canonical inputs and completed segments.  They do not replace the
literal attrition ledger or concrete 23-column, 729-bit support witnesses.
Exact flexible-DP word multiplicity is counted without enumerating it; one
canonical 729-bit replay is required per successful core-buffer pair.
Split intervals may be useful operationally, but they must be combined into
one terminal full-root work/result pair before an all-root steering record can
claim an exact ``J.1m_7`` miss.

These are the literal raw-root/pilot records.  The completed production run
uses the smaller ``OrbitRepresentativeRun`` contract in
``u3_plan10_campaign.py``: 653 complete leaders plus verified fixed-anchor
transport cover all 7,633 roots.  It deliberately does not fabricate 7,633
duplicate work/result associations merely to satisfy this raw-root steering
shape; partial intervals remain non-transportable in both contracts.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

from u3_branch import stable_digest


PLAN10_SCHEMA_VERSION = 1
PLAN10_ROOT_COUNT = 7_633
PLAN10_COLUMN_COUNT = 91_125
PLAN10_WEIGHT = 23
PLAN10_H = 7
PLAN10_RESIDUAL_THRESHOLD = 12
PLAN10_FAMILY = "J.1m_7"

ROOT_ORDER = "lexicographic_three_subsets_of_45_low_edges"
BUFFER_RULE = (
    "exactly_one_nonlinear_choice_on_an_unused_goal_with_zero_intersection_"
    "with_the_six_seed_boundary_ports"
)
SIX_CORE_ORDER = (
    "canonical_plan9_six_port_distinct_goal_depth_first_column_order"
)
FLEXIBLE_RULE = (
    "one_choice_in_each_of_the_six_remaining_goal_domains_with_exact_parity_dp"
)
ATOMIC_CORE_SEMANTICS = (
    "only_whole_six_core_ordinals_commit;_mid_core_cap_discards_all_"
    "provisional_buffer_flexible_and_counter_state"
)

CAP_REASONS = {
    "maximum_core_commits",
    "maximum_buffer_tests",
    "maximum_transitions",
    "maximum_states",
    "maximum_seconds",
}
COVERAGE_KINDS = {"pilot", "complete_j1m7"}
STEERING_DECISIONS = {
    "verified_rational_h7_hit",
    "rational_geometry_followup",
    "pinned_absorption_followup",
    "prefer_two_buffer_h8",
    "prefer_repeated_port_h8",
    "multilayer_residual_followup",
    "support_backend_followup",
    "continue_j1m7_coverage",
}
EXACT_MISS_DECISIONS = {
    "pinned_absorption_followup",
    "prefer_two_buffer_h8",
    "prefer_repeated_port_h8",
    "multilayer_residual_followup",
}


class Plan10RecordError(ValueError):
    """A Plan-10 persisted record is malformed or inconsistent."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan10RecordError(message)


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
    _require(required <= supplied <= allowed, f"{label} has missing or extra fields")
    return value


def _ints(
    value: object,
    label: str,
    *,
    length: int | None = None,
    lower: int = 0,
    upper: int | None = None,
    distinct: bool = False,
    canonical: bool = False,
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
        f"{label} contains an invalid integer",
    )
    if length is not None:
        _require(len(result) == length, f"{label} has the wrong length")
    if distinct:
        _require(len(set(result)) == len(result), f"{label} repeats a value")
    if canonical:
        _require(result == tuple(sorted(set(result))), f"{label} is not canonical")
    return result


def _digests(value: object, label: str) -> tuple[str, ...]:
    _require(type(value) in (list, tuple), f"{label} must be an array")
    result = tuple(_digest(item, label) for item in value)
    _require(result == tuple(sorted(set(result))), f"{label} must be sorted and distinct")
    return result


@dataclass(frozen=True, slots=True)
class Plan10Manifest:
    """Canonical inherited inputs and exact configuration of Plan 10."""

    inherited_plan9_manifest_id: str
    inherited_plan9_campaign_sha256: str
    buffer_catalog_sha256: str
    six_core_ordering_sha256: str
    solver_configuration_sha256: str
    root_order: str = ROOT_ORDER
    buffer_rule: str = BUFFER_RULE
    six_core_order: str = SIX_CORE_ORDER
    flexible_rule: str = FLEXIBLE_RULE
    family: str = PLAN10_FAMILY
    residual_threshold: int = PLAN10_RESIDUAL_THRESHOLD
    schema_version: int = PLAN10_SCHEMA_VERSION

    def __post_init__(self) -> None:
        _require(
            type(self.schema_version) is int
            and self.schema_version == PLAN10_SCHEMA_VERSION,
            "Plan-10 manifest schema version changed",
        )
        for label, value in (
            ("inherited Plan-9 manifest", self.inherited_plan9_manifest_id),
            ("inherited Plan-9 campaign", self.inherited_plan9_campaign_sha256),
            ("buffer catalog", self.buffer_catalog_sha256),
            ("six-core ordering", self.six_core_ordering_sha256),
            ("solver configuration", self.solver_configuration_sha256),
        ):
            _digest(value, label)
        _require(self.root_order == ROOT_ORDER, "Plan-10 root ordering changed")
        _require(self.buffer_rule == BUFFER_RULE, "Plan-10 buffer rule changed")
        _require(self.six_core_order == SIX_CORE_ORDER, "Plan-10 six-core ordering changed")
        _require(self.flexible_rule == FLEXIBLE_RULE, "Plan-10 flexible rule changed")
        _require(self.family == PLAN10_FAMILY, "Plan-10 active family changed")
        _require(
            type(self.residual_threshold) is int
            and self.residual_threshold == PLAN10_RESIDUAL_THRESHOLD,
            "Plan 10 fixes the six-core residual threshold at 12",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema_version": self.schema_version,
            "kind": "plan10_manifest",
            "inherited_plan9_manifest_id": self.inherited_plan9_manifest_id,
            "inherited_plan9_campaign_sha256": self.inherited_plan9_campaign_sha256,
            "buffer_catalog_sha256": self.buffer_catalog_sha256,
            "six_core_ordering_sha256": self.six_core_ordering_sha256,
            "solver_configuration_sha256": self.solver_configuration_sha256,
            "root_order": self.root_order,
            "buffer_rule": self.buffer_rule,
            "six_core_order": self.six_core_order,
            "flexible_rule": self.flexible_rule,
            "family": self.family,
            "residual_threshold": self.residual_threshold,
            "weight": PLAN10_WEIGHT,
            "root_count": PLAN10_ROOT_COUNT,
        }

    @property
    def manifest_id(self) -> str:
        return stable_digest(self._payload())

    def to_data(self) -> dict[str, object]:
        data = self._payload()
        data["manifest_id"] = self.manifest_id
        return data

    @classmethod
    def from_data(cls, value: object) -> "Plan10Manifest":
        data = _strict_object(
            value,
            required={
                "schema_version", "kind", "inherited_plan9_manifest_id",
                "inherited_plan9_campaign_sha256", "buffer_catalog_sha256",
                "six_core_ordering_sha256", "solver_configuration_sha256",
                "root_order", "buffer_rule", "six_core_order", "flexible_rule",
                "family", "residual_threshold", "weight", "root_count",
            },
            optional={"manifest_id"},
            label="Plan-10 manifest",
        )
        _require(data["kind"] == "plan10_manifest", "Plan-10 manifest kind changed")
        _require(
            data["weight"] == PLAN10_WEIGHT and data["root_count"] == PLAN10_ROOT_COUNT,
            "Plan-10 manifest mathematical constants changed",
        )
        try:
            result = cls(
                data["inherited_plan9_manifest_id"],  # type: ignore[arg-type]
                data["inherited_plan9_campaign_sha256"],  # type: ignore[arg-type]
                data["buffer_catalog_sha256"],  # type: ignore[arg-type]
                data["six_core_ordering_sha256"],  # type: ignore[arg-type]
                data["solver_configuration_sha256"],  # type: ignore[arg-type]
                data["root_order"],  # type: ignore[arg-type]
                data["buffer_rule"],  # type: ignore[arg-type]
                data["six_core_order"],  # type: ignore[arg-type]
                data["flexible_rule"],  # type: ignore[arg-type]
                data["family"],  # type: ignore[arg-type]
                data["residual_threshold"],  # type: ignore[arg-type]
                data["schema_version"],  # type: ignore[arg-type]
            )
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan10RecordError):
                raise
            raise Plan10RecordError("Plan-10 manifest fields are malformed") from exc
        if "manifest_id" in data:
            _require(data["manifest_id"] == result.manifest_id, "Plan-10 manifest digest changed")
        return result


@dataclass(frozen=True, slots=True)
class Plan10WorkUnit:
    """One root-local half-open interval of canonical six-core ordinals."""

    manifest_id: str
    root_ordinal: int
    root_sha256: str
    problem_sha256: str
    buffer_catalog_sha256: str
    ordering_sha256: str
    configuration_sha256: str
    interval_start: int
    interval_stop: int
    maximum_core_commits: int
    maximum_buffer_tests: int
    maximum_transitions: int
    maximum_states: int
    maximum_seconds: int
    source_segment_count: int = 1
    residual_threshold: int = PLAN10_RESIDUAL_THRESHOLD
    atomic_core_semantics: str = ATOMIC_CORE_SEMANTICS
    schema_version: int = PLAN10_SCHEMA_VERSION

    def __post_init__(self) -> None:
        _require(type(self.schema_version) is int
                 and self.schema_version == PLAN10_SCHEMA_VERSION,
                 "Plan-10 work schema changed")
        for label, value in (
            ("manifest", self.manifest_id), ("root", self.root_sha256),
            ("problem", self.problem_sha256), ("buffer catalog", self.buffer_catalog_sha256),
            ("ordering", self.ordering_sha256), ("configuration", self.configuration_sha256),
        ):
            _digest(value, label)
        _require(
            type(self.root_ordinal) is int and 0 <= self.root_ordinal < PLAN10_ROOT_COUNT,
            "Plan-10 root ordinal is out of range",
        )
        _require(
            type(self.interval_start) is int and type(self.interval_stop) is int
            and 0 <= self.interval_start < self.interval_stop,
            "six-core interval must be nonempty and half-open",
        )
        _require(type(self.residual_threshold) is int
                 and self.residual_threshold == PLAN10_RESIDUAL_THRESHOLD,
                 "Plan-10 work threshold must be 12")
        _require(self.atomic_core_semantics == ATOMIC_CORE_SEMANTICS,
                 "Plan-10 atomic core semantics changed")
        for label, value, minimum in (
            ("core-commit cap", self.maximum_core_commits, 1),
            ("buffer-test cap", self.maximum_buffer_tests, 0),
            ("transition cap", self.maximum_transitions, 0),
            ("state cap", self.maximum_states, 1),
            ("time cap", self.maximum_seconds, 1),
        ):
            _require(type(value) is int and value >= minimum, f"{label} is malformed")
        _require(type(self.source_segment_count) is int
                 and self.source_segment_count >= 1,
                 "work source-segment count is malformed")
        for label, value in (
            ("core-commit cap", self.maximum_core_commits),
            ("buffer-test cap", self.maximum_buffer_tests),
            ("transition cap", self.maximum_transitions),
            ("time cap", self.maximum_seconds),
        ):
            _require(value % self.source_segment_count == 0,
                     f"aggregate {label} does not preserve its leaf cap profile")

    @property
    def leaf_cap_profile(self) -> tuple[int, int, int, int, int]:
        """Per-source execution limits retained under repeated combination."""

        count = self.source_segment_count
        return (
            self.maximum_core_commits // count,
            self.maximum_buffer_tests // count,
            self.maximum_transitions // count,
            self.maximum_states,
            self.maximum_seconds // count,
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema_version": self.schema_version,
            "kind": "plan10_j1m7_work_unit",
            "manifest_id": self.manifest_id,
            "root_ordinal": self.root_ordinal,
            "root_sha256": self.root_sha256,
            "problem_sha256": self.problem_sha256,
            "buffer_catalog_sha256": self.buffer_catalog_sha256,
            "ordering_sha256": self.ordering_sha256,
            "configuration_sha256": self.configuration_sha256,
            "residual_threshold": self.residual_threshold,
            "atomic_core_semantics": self.atomic_core_semantics,
            "source_segment_count": self.source_segment_count,
            "interval": [self.interval_start, self.interval_stop],
            "caps": {
                "maximum_core_commits": self.maximum_core_commits,
                "maximum_buffer_tests": self.maximum_buffer_tests,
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
    def from_data(cls, value: object) -> "Plan10WorkUnit":
        data = _strict_object(
            value,
            required={
                "schema_version", "kind", "manifest_id", "root_ordinal",
                "root_sha256", "problem_sha256", "buffer_catalog_sha256",
                "ordering_sha256", "configuration_sha256", "residual_threshold",
                "atomic_core_semantics", "source_segment_count", "interval", "caps",
            },
            optional={"work_unit_id"},
            label="Plan-10 work unit",
        )
        _require(data["kind"] == "plan10_j1m7_work_unit", "Plan-10 work kind changed")
        interval = _ints(data["interval"], "six-core interval", length=2)
        caps = _strict_object(
            data["caps"],
            required={"maximum_core_commits", "maximum_buffer_tests", "maximum_transitions",
                      "maximum_states", "maximum_seconds"},
            label="Plan-10 work caps",
        )
        try:
            result = cls(
                data["manifest_id"], data["root_ordinal"], data["root_sha256"],
                data["problem_sha256"], data["buffer_catalog_sha256"],
                data["ordering_sha256"], data["configuration_sha256"],
                interval[0], interval[1], caps["maximum_core_commits"],
                caps["maximum_buffer_tests"], caps["maximum_transitions"],
                caps["maximum_states"], caps["maximum_seconds"],
                data["source_segment_count"],
                data["residual_threshold"], data["atomic_core_semantics"],
                data["schema_version"],  # type: ignore[arg-type]
            )
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan10RecordError):
                raise
            raise Plan10RecordError("Plan-10 work fields are malformed") from exc
        if "work_unit_id" in data:
            _require(data["work_unit_id"] == result.work_unit_id, "Plan-10 work digest changed")
        return result


@dataclass(frozen=True, slots=True)
class Plan10Attrition:
    """Literal completed-core and support-gate counters for one segment."""

    completed_core_count: int
    pruned_core_count: int
    visited_leaf_count: int
    near_core_count: int
    buffer_tests: int
    overlap_qualified_pairs: int
    buffered_residual_weight_1: int
    buffered_residual_weight_3: int
    buffered_residual_weight_5: int
    flexible_capacity_survivors: int
    flexible_support_cores: int
    concrete_support_words: int
    target_replay_count: int
    transitions: int
    peak_states: int

    def __post_init__(self) -> None:
        for name in self.__dataclass_fields__:
            value = getattr(self, name)
            _require(type(value) is int and value >= 0, f"attrition counter {name} is malformed")
        _require(
            self.pruned_core_count + self.visited_leaf_count == self.completed_core_count,
            "pruned and visited cores do not partition completed core ordinals",
        )
        _require(self.near_core_count <= self.visited_leaf_count,
                 "near-core count exceeds visited leaves")
        _require(self.overlap_qualified_pairs <= self.buffer_tests,
                 "overlap-qualified pairs exceed buffer tests")
        _require(
            self.buffered_residual_weight_1 + self.buffered_residual_weight_3
            + self.buffered_residual_weight_5 == self.overlap_qualified_pairs,
            "buffered residual bands do not partition overlap-qualified pairs",
        )
        _require(self.flexible_capacity_survivors <= self.overlap_qualified_pairs,
                 "flexible capacity survivors exceed aligned pairs")
        _require(self.flexible_support_cores <= self.flexible_capacity_survivors,
                 "support cores exceed flexible-capacity survivors")
        _require(self.flexible_support_cores <= self.concrete_support_words,
                 "each support core must contribute at least one concrete word")
        _require((self.flexible_support_cores == 0)
                 == (self.concrete_support_words == 0),
                 "support cores and concrete word multiplicity disagree on emptiness")
        _require(self.target_replay_count == self.flexible_support_cores,
                 "every successful core-buffer pair needs one canonical 729-bit replay")

    def to_data(self) -> dict[str, int]:
        return {name: getattr(self, name) for name in self.__dataclass_fields__}

    @classmethod
    def from_data(cls, value: object) -> "Plan10Attrition":
        fields = set(cls.__dataclass_fields__)
        data = _strict_object(value, required=fields, label="Plan-10 attrition ledger")
        try:
            return cls(**{name: data[name] for name in fields})  # type: ignore[arg-type]
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan10RecordError):
                raise
            raise Plan10RecordError("Plan-10 attrition fields are malformed") from exc

    def __add__(self, other: "Plan10Attrition") -> "Plan10Attrition":
        _require(type(other) is Plan10Attrition, "only attrition ledgers can be added")
        return Plan10Attrition(**{
            name: (
                max(getattr(self, name), getattr(other, name))
                if name == "peak_states"
                else getattr(self, name) + getattr(other, name)
            )
            for name in self.__dataclass_fields__
        })


@dataclass(frozen=True, slots=True)
class Plan10SupportWitness:
    """A concrete supported word and its literal residual/target replay."""

    root_ordinal: int
    core_ordinal: int
    fixed_columns: tuple[int, ...]
    port_columns: tuple[int, ...]
    port_goals: tuple[int, ...]
    buffer_column: int
    buffer_goal: int
    flexible_columns: tuple[int, ...]
    flexible_goals: tuple[int, ...]
    word: tuple[int, ...]
    six_core_residual_mask: int
    buffer_mask: int
    buffered_residual_mask: int
    target_mask: int
    replayed_target_mask: int

    def __post_init__(self) -> None:
        _require(type(self.root_ordinal) is int and 0 <= self.root_ordinal < PLAN10_ROOT_COUNT,
                 "witness root ordinal is invalid")
        _require(type(self.core_ordinal) is int and self.core_ordinal >= 0,
                 "witness core ordinal is invalid")
        _require(type(self.fixed_columns) is tuple
                 and type(self.port_columns) is tuple
                 and type(self.port_goals) is tuple
                 and type(self.flexible_columns) is tuple
                 and type(self.flexible_goals) is tuple
                 and type(self.word) is tuple,
                 "witness column and goal arrays must be canonical tuples")
        _ints(self.fixed_columns, "fixed witness columns", length=10,
              upper=PLAN10_COLUMN_COUNT, canonical=True)
        _ints(self.port_columns, "port witness columns", length=6,
              upper=PLAN10_COLUMN_COUNT, distinct=True)
        _ints(self.flexible_columns, "flexible witness columns", length=6,
              upper=PLAN10_COLUMN_COUNT, distinct=True)
        port_goals = _ints(self.port_goals, "port witness goals", length=6,
                           upper=729, distinct=True)
        flexible_goals = _ints(self.flexible_goals, "flexible witness goals", length=6,
                               upper=729, distinct=True)
        _require(type(self.buffer_column) is int and 0 <= self.buffer_column < PLAN10_COLUMN_COUNT,
                 "witness buffer column is invalid")
        _require(type(self.buffer_goal) is int and 0 <= self.buffer_goal < 729,
                 "witness buffer goal is invalid")
        _require(len(set(port_goals + (self.buffer_goal,) + flexible_goals)) == 13,
                 "witness completion goal pins are not distinct")
        columns = self.fixed_columns + self.port_columns + (self.buffer_column,) + self.flexible_columns
        _require(len(set(columns)) == PLAN10_WEIGHT,
                 "witness column roles are not a distinct 23-term partition")
        _ints(self.word, "witness word", length=PLAN10_WEIGHT,
              upper=PLAN10_COLUMN_COUNT, canonical=True)
        _require(self.word == tuple(sorted(columns)), "witness word does not match its column roles")
        for label, mask in (
            ("six-core residual", self.six_core_residual_mask),
            ("buffer", self.buffer_mask),
            ("buffered residual", self.buffered_residual_mask),
            ("target", self.target_mask),
            ("replayed target", self.replayed_target_mask),
        ):
            _require(type(mask) is int and mask >= 0 and mask.bit_length() <= 729,
                     f"{label} mask is not a literal 729-bit mask")
        residual_weight = self.six_core_residual_mask.bit_count()
        buffer_size = self.buffer_mask.bit_count()
        _require(residual_weight in (8, 10, 12), "witness core is outside the near bands")
        _require(buffer_size in (3, 7), "witness buffer does not have size 3 or 7")
        _require(self.buffered_residual_mask == self.six_core_residual_mask ^ self.buffer_mask,
                 "witness buffered residual is not the literal XOR")
        _require(self.buffered_residual_mask.bit_count() in (1, 3, 5),
                 "witness buffered residual is outside the six-flexible capacity bands")
        overlap = (self.six_core_residual_mask & self.buffer_mask).bit_count()
        allowed = (
            (residual_weight == 8 and buffer_size == 3 and overlap == 3)
            or (residual_weight == 8 and buffer_size == 7 and overlap >= 5)
            or (residual_weight == 10 and buffer_size == 7 and overlap >= 6)
            or (residual_weight == 12 and buffer_size == 7 and overlap == 7)
        )
        _require(allowed, "witness violates the exact residual/buffer overlap table")
        _require(self.target_mask == self.replayed_target_mask,
                 "witness failed literal 729-bit target replay")

    def _payload(self) -> dict[str, object]:
        return {
            "root_ordinal": self.root_ordinal,
            "core_ordinal": self.core_ordinal,
            "fixed_columns": list(self.fixed_columns),
            "port_columns": list(self.port_columns),
            "port_goals": list(self.port_goals),
            "buffer_column": self.buffer_column,
            "buffer_goal": self.buffer_goal,
            "flexible_columns": list(self.flexible_columns),
            "flexible_goals": list(self.flexible_goals),
            "word": list(self.word),
            "six_core_residual_mask": self.six_core_residual_mask,
            "buffer_mask": self.buffer_mask,
            "buffered_residual_mask": self.buffered_residual_mask,
            "target_mask": self.target_mask,
            "replayed_target_mask": self.replayed_target_mask,
        }

    @property
    def witness_id(self) -> str:
        return stable_digest(self._payload())

    def to_data(self) -> dict[str, object]:
        data = self._payload()
        data["witness_id"] = self.witness_id
        return data

    @classmethod
    def from_data(cls, value: object) -> "Plan10SupportWitness":
        data = _strict_object(
            value,
            required={
                "root_ordinal", "core_ordinal", "fixed_columns", "port_columns",
                "port_goals", "buffer_column", "buffer_goal", "flexible_columns",
                "flexible_goals", "word", "six_core_residual_mask", "buffer_mask",
                "buffered_residual_mask", "target_mask", "replayed_target_mask",
            },
            optional={"witness_id"},
            label="Plan-10 support witness",
        )
        try:
            result = cls(
                data["root_ordinal"], data["core_ordinal"],
                _ints(data["fixed_columns"], "fixed witness columns", length=10,
                      upper=PLAN10_COLUMN_COUNT, canonical=True),
                _ints(data["port_columns"], "port witness columns", length=6,
                      upper=PLAN10_COLUMN_COUNT, distinct=True),
                _ints(data["port_goals"], "port witness goals", length=6,
                      upper=729, distinct=True),
                data["buffer_column"], data["buffer_goal"],
                _ints(data["flexible_columns"], "flexible witness columns", length=6,
                      upper=PLAN10_COLUMN_COUNT, distinct=True),
                _ints(data["flexible_goals"], "flexible witness goals", length=6,
                      upper=729, distinct=True),
                _ints(data["word"], "witness word", length=PLAN10_WEIGHT,
                      upper=PLAN10_COLUMN_COUNT, canonical=True),
                data["six_core_residual_mask"], data["buffer_mask"],
                data["buffered_residual_mask"], data["target_mask"],
                data["replayed_target_mask"],  # type: ignore[arg-type]
            )
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan10RecordError):
                raise
            raise Plan10RecordError("Plan-10 witness fields are malformed") from exc
        if "witness_id" in data:
            _require(data["witness_id"] == result.witness_id, "Plan-10 witness digest changed")
        return result


@dataclass(frozen=True, slots=True)
class Plan10SupportFrontier:
    """First unvisited whole core and the exact committed-prefix ledger."""

    work_unit_id: str
    problem_sha256: str
    buffer_catalog_sha256: str
    ordering_sha256: str
    configuration_sha256: str
    completed_segment_sha256: str
    first_unvisited_core_ordinal: int
    attrition: Plan10Attrition
    first_support_witness: Plan10SupportWitness | None
    cap_reason: str
    residual_threshold: int = PLAN10_RESIDUAL_THRESHOLD
    atomic_core_semantics: str = ATOMIC_CORE_SEMANTICS
    schema_version: int = PLAN10_SCHEMA_VERSION

    def __post_init__(self) -> None:
        _require(type(self.schema_version) is int
                 and self.schema_version == PLAN10_SCHEMA_VERSION,
                 "Plan-10 frontier schema changed")
        for label, value in (
            ("frontier work", self.work_unit_id), ("frontier problem", self.problem_sha256),
            ("frontier buffer catalog", self.buffer_catalog_sha256),
            ("frontier ordering", self.ordering_sha256),
            ("frontier configuration", self.configuration_sha256),
            ("completed segment", self.completed_segment_sha256),
        ):
            _digest(value, label)
        _require(type(self.first_unvisited_core_ordinal) is int
                 and self.first_unvisited_core_ordinal >= 0,
                 "frontier core ordinal is malformed")
        _require(type(self.attrition) is Plan10Attrition, "frontier attrition is malformed")
        _require(self.cap_reason in CAP_REASONS, "frontier cap reason is unknown")
        _require(type(self.residual_threshold) is int
                 and self.residual_threshold == PLAN10_RESIDUAL_THRESHOLD,
                 "frontier threshold changed")
        _require(self.atomic_core_semantics == ATOMIC_CORE_SEMANTICS,
                 "frontier permits a partial core commit")
        _require(
            (self.attrition.concrete_support_words == 0 and self.first_support_witness is None)
            or (self.attrition.concrete_support_words > 0
                and type(self.first_support_witness) is Plan10SupportWitness),
            "frontier first witness does not match its completed-prefix count",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema_version": self.schema_version,
            "kind": "plan10_j1m7_support_frontier",
            "work_unit_id": self.work_unit_id,
            "problem_sha256": self.problem_sha256,
            "buffer_catalog_sha256": self.buffer_catalog_sha256,
            "ordering_sha256": self.ordering_sha256,
            "configuration_sha256": self.configuration_sha256,
            "completed_segment_sha256": self.completed_segment_sha256,
            "first_unvisited_core_ordinal": self.first_unvisited_core_ordinal,
            "attrition": self.attrition.to_data(),
            "first_support_witness": (
                None if self.first_support_witness is None
                else self.first_support_witness.to_data()
            ),
            "cap_reason": self.cap_reason,
            "residual_threshold": self.residual_threshold,
            "atomic_core_semantics": self.atomic_core_semantics,
        }

    @property
    def frontier_id(self) -> str:
        return stable_digest(self._payload())

    def to_data(self) -> dict[str, object]:
        data = self._payload()
        data["frontier_id"] = self.frontier_id
        return data

    @classmethod
    def from_data(cls, value: object) -> "Plan10SupportFrontier":
        data = _strict_object(
            value,
            required={
                "schema_version", "kind", "work_unit_id", "problem_sha256",
                "buffer_catalog_sha256", "ordering_sha256", "configuration_sha256",
                "completed_segment_sha256", "first_unvisited_core_ordinal", "attrition",
                "first_support_witness", "cap_reason", "residual_threshold",
                "atomic_core_semantics",
            },
            optional={"frontier_id"},
            label="Plan-10 support frontier",
        )
        _require(data["kind"] == "plan10_j1m7_support_frontier",
                 "Plan-10 frontier kind changed")
        witness = None if data["first_support_witness"] is None else Plan10SupportWitness.from_data(data["first_support_witness"])
        try:
            result = cls(
                data["work_unit_id"], data["problem_sha256"], data["buffer_catalog_sha256"],
                data["ordering_sha256"], data["configuration_sha256"],
                data["completed_segment_sha256"], data["first_unvisited_core_ordinal"],
                Plan10Attrition.from_data(data["attrition"]), witness,
                data["cap_reason"], data["residual_threshold"],
                data["atomic_core_semantics"], data["schema_version"],  # type: ignore[arg-type]
            )
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan10RecordError):
                raise
            raise Plan10RecordError("Plan-10 frontier fields are malformed") from exc
        if "frontier_id" in data:
            _require(data["frontier_id"] == result.frontier_id, "Plan-10 frontier digest changed")
        return result


@dataclass(frozen=True, slots=True)
class Plan10SupportResult:
    """An exact terminal segment result or a replayable atomic frontier."""

    work_unit: Plan10WorkUnit
    completed: bool
    completed_segment_sha256: str
    attrition: Plan10Attrition
    exact_support_count: int | None
    witnesses: tuple[Plan10SupportWitness, ...]
    frontier: Plan10SupportFrontier | None
    schema_version: int = PLAN10_SCHEMA_VERSION

    def __post_init__(self) -> None:
        _require(type(self.schema_version) is int
                 and self.schema_version == PLAN10_SCHEMA_VERSION,
                 "Plan-10 result schema changed")
        _require(type(self.work_unit) is Plan10WorkUnit, "result work unit is malformed")
        _require(type(self.completed) is bool, "result completion flag is malformed")
        _digest(self.completed_segment_sha256, "result completed segment")
        _require(type(self.attrition) is Plan10Attrition, "result attrition is malformed")
        _require(type(self.witnesses) is tuple
                 and all(type(item) is Plan10SupportWitness for item in self.witnesses),
                 "result witnesses are malformed")
        witness_ids = tuple(item.witness_id for item in self.witnesses)
        _require(witness_ids == tuple(sorted(set(witness_ids))),
                 "result witnesses must be canonical and distinct")
        _require(len(self.witnesses) <= self.attrition.concrete_support_words,
                 "result contains more witnesses than counted words")
        _require((self.attrition.concrete_support_words == 0 and not self.witnesses)
                 or (self.attrition.concrete_support_words > 0 and bool(self.witnesses)),
                 "result must retain a concrete witness for a nonempty support prefix")
        for witness in self.witnesses:
            _require(witness.root_ordinal == self.work_unit.root_ordinal,
                     "result contains a witness from another root")

        if self.completed:
            _require(self.frontier is None, "terminal result contains a frontier")
            _require(type(self.exact_support_count) is int
                     and self.exact_support_count == self.attrition.concrete_support_words,
                     "terminal result lacks its exact support count")
            _require(self.attrition.completed_core_count
                     == self.work_unit.interval_stop - self.work_unit.interval_start,
                     "terminal result does not cover its complete core interval")
            completed_stop = self.work_unit.interval_stop
        else:
            _require(self.exact_support_count is None,
                     "unfinished result reports an exact support count")
            _require(type(self.frontier) is Plan10SupportFrontier,
                     "unfinished result lacks an atomic frontier")
            frontier = self.frontier
            _require(frontier.work_unit_id == self.work_unit.work_unit_id,
                     "frontier belongs to another work unit")
            for left, right, label in (
                (frontier.problem_sha256, self.work_unit.problem_sha256, "problem"),
                (frontier.buffer_catalog_sha256, self.work_unit.buffer_catalog_sha256, "buffer catalog"),
                (frontier.ordering_sha256, self.work_unit.ordering_sha256, "ordering"),
                (frontier.configuration_sha256, self.work_unit.configuration_sha256, "configuration"),
            ):
                _require(left == right, f"frontier {label} changed")
            _require(frontier.completed_segment_sha256 == self.completed_segment_sha256,
                     "frontier/result segment digests differ")
            _require(frontier.attrition == self.attrition,
                     "frontier/result attrition ledgers differ")
            _require(self.work_unit.interval_start <= frontier.first_unvisited_core_ordinal
                     < self.work_unit.interval_stop,
                     "unfinished frontier is outside the work interval")
            _require(frontier.first_unvisited_core_ordinal
                     == self.work_unit.interval_start + self.attrition.completed_core_count,
                     "frontier is not the first wholly unvisited core")
            expected_first = None if not self.witnesses else self.witnesses[0]
            _require(frontier.first_support_witness == expected_first,
                     "frontier did not retain the first concrete witness")
            completed_stop = frontier.first_unvisited_core_ordinal

        for witness in self.witnesses:
            _require(self.work_unit.interval_start <= witness.core_ordinal < completed_stop,
                     "result witness lies outside its committed core prefix")

    def _payload(self) -> dict[str, object]:
        return {
            "schema_version": self.schema_version,
            "kind": "plan10_j1m7_support_result",
            "work_unit": self.work_unit.to_data(),
            "completed": self.completed,
            "completed_segment_sha256": self.completed_segment_sha256,
            "attrition": self.attrition.to_data(),
            "exact_support_count": self.exact_support_count,
            "witnesses": [item.to_data() for item in self.witnesses],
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
    def from_data(cls, value: object) -> "Plan10SupportResult":
        data = _strict_object(
            value,
            required={
                "schema_version", "kind", "work_unit", "completed",
                "completed_segment_sha256", "attrition", "exact_support_count",
                "witnesses", "frontier",
            },
            optional={"result_id"},
            label="Plan-10 support result",
        )
        _require(data["kind"] == "plan10_j1m7_support_result", "Plan-10 result kind changed")
        _require(type(data["witnesses"]) in (list, tuple), "result witnesses must be an array")
        frontier = None if data["frontier"] is None else Plan10SupportFrontier.from_data(data["frontier"])
        try:
            result = cls(
                Plan10WorkUnit.from_data(data["work_unit"]),
                data["completed"], data["completed_segment_sha256"],
                Plan10Attrition.from_data(data["attrition"]), data["exact_support_count"],
                tuple(Plan10SupportWitness.from_data(item) for item in data["witnesses"]),
                frontier, data["schema_version"],  # type: ignore[arg-type]
            )
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan10RecordError):
                raise
            raise Plan10RecordError("Plan-10 result fields are malformed") from exc
        if "result_id" in data:
            _require(data["result_id"] == result.result_id, "Plan-10 result digest changed")
        return result


def verify_plan10_result_association(
    manifest: Plan10Manifest,
    result: Plan10SupportResult,
) -> bool:
    """Check manifest-facing bindings not decidable by result decoding."""

    _require(type(manifest) is Plan10Manifest,
             "association requires a Plan-10 manifest")
    _require(type(result) is Plan10SupportResult,
             "association requires a Plan-10 result")
    work = result.work_unit
    _require(work.manifest_id == manifest.manifest_id,
             "result belongs to another Plan-10 manifest")
    _require(work.ordering_sha256 == manifest.six_core_ordering_sha256,
             "result uses another six-core ordering")
    _require(work.configuration_sha256 == manifest.solver_configuration_sha256,
             "result uses another solver configuration")
    _require(work.residual_threshold == manifest.residual_threshold,
             "result uses another residual threshold")
    return True


def combine_plan10_support_results(
    left: Plan10SupportResult,
    right: Plan10SupportResult,
) -> Plan10SupportResult:
    """Combine adjacent terminal core intervals without hiding provenance.

    Additive execution caps (core commits, buffer tests, transitions, and
    seconds) are summed.  The state cap is a peak and is retained.  Each work
    unit records its source-segment count, so the original leaf cap profile
    remains recoverable and repeated left-to-right combination is sound.
    """

    _require(type(left) is Plan10SupportResult
             and type(right) is Plan10SupportResult,
             "combination requires typed Plan-10 support results")
    _require(left.completed and right.completed
             and left.frontier is None and right.frontier is None,
             "only terminal core intervals can be combined")
    left_work = left.work_unit
    right_work = right.work_unit
    for left_value, right_value, label in (
        (left_work.manifest_id, right_work.manifest_id, "manifest"),
        (left_work.root_ordinal, right_work.root_ordinal, "root ordinal"),
        (left_work.root_sha256, right_work.root_sha256, "root"),
        (left_work.problem_sha256, right_work.problem_sha256, "problem"),
        (left_work.buffer_catalog_sha256, right_work.buffer_catalog_sha256,
         "buffer catalog"),
        (left_work.ordering_sha256, right_work.ordering_sha256, "ordering"),
        (left_work.configuration_sha256, right_work.configuration_sha256,
         "configuration"),
        (left_work.residual_threshold, right_work.residual_threshold, "threshold"),
        (left_work.atomic_core_semantics, right_work.atomic_core_semantics,
         "atomic semantics"),
        (left_work.leaf_cap_profile, right_work.leaf_cap_profile,
         "leaf cap profile"),
    ):
        _require(left_value == right_value,
                 f"combined intervals use different {label}")
    _require(left_work.interval_stop == right_work.interval_start,
             "combined core intervals are reordered, overlapping, or gapped")

    combined_work = Plan10WorkUnit(
        manifest_id=left_work.manifest_id,
        root_ordinal=left_work.root_ordinal,
        root_sha256=left_work.root_sha256,
        problem_sha256=left_work.problem_sha256,
        buffer_catalog_sha256=left_work.buffer_catalog_sha256,
        ordering_sha256=left_work.ordering_sha256,
        configuration_sha256=left_work.configuration_sha256,
        interval_start=left_work.interval_start,
        interval_stop=right_work.interval_stop,
        maximum_core_commits=(left_work.maximum_core_commits
                              + right_work.maximum_core_commits),
        maximum_buffer_tests=(left_work.maximum_buffer_tests
                              + right_work.maximum_buffer_tests),
        maximum_transitions=(left_work.maximum_transitions
                             + right_work.maximum_transitions),
        maximum_states=max(left_work.maximum_states, right_work.maximum_states),
        maximum_seconds=left_work.maximum_seconds + right_work.maximum_seconds,
        source_segment_count=(left_work.source_segment_count
                              + right_work.source_segment_count),
        residual_threshold=left_work.residual_threshold,
        atomic_core_semantics=left_work.atomic_core_semantics,
    )
    combined_attrition = left.attrition + right.attrition
    witnesses_by_id = {
        witness.witness_id: witness
        for witness in left.witnesses + right.witnesses
    }
    combined_witnesses = tuple(
        witnesses_by_id[witness_id]
        for witness_id in sorted(witnesses_by_id)
    )
    combined_segment_sha256 = stable_digest({
        "kind": "plan10_combined_terminal_segment",
        "root_ordinal": combined_work.root_ordinal,
        "combined_interval": [combined_work.interval_start,
                              combined_work.interval_stop],
        "children": [
            {
                "result_id": child.result_id,
                "completed_segment_sha256": child.completed_segment_sha256,
                "interval": [child.work_unit.interval_start,
                             child.work_unit.interval_stop],
            }
            for child in (left, right)
        ],
    })
    # Terminal validation above makes both optional counts exact integers.
    exact_support_count = (
        left.attrition.concrete_support_words
        + right.attrition.concrete_support_words
    )
    return Plan10SupportResult(
        work_unit=combined_work,
        completed=True,
        completed_segment_sha256=combined_segment_sha256,
        attrition=combined_attrition,
        exact_support_count=exact_support_count,
        witnesses=combined_witnesses,
        frontier=None,
    )


def verify_plan10_combination(
    left: Plan10SupportResult,
    right: Plan10SupportResult,
    combined: Plan10SupportResult,
) -> bool:
    """Replay a combined record from its two literal child records."""

    _require(type(combined) is Plan10SupportResult,
             "combination verification requires a typed combined result")
    expected = combine_plan10_support_results(left, right)
    _require(combined == expected,
             "combined result differs from its literal child replay")
    return True


@dataclass(frozen=True, slots=True)
class Plan10SteeringRecord:
    """Literal root/work/result coverage and exactly one next-scope decision."""

    manifest_id: str
    coverage_kind: str
    declared_work_unit_ids: tuple[str, ...]
    completed_work_unit_ids: tuple[str, ...]
    frontier_work_unit_ids: tuple[str, ...]
    support_result_ids: tuple[str, ...]
    coverage_entries: tuple[tuple[int, str, str], ...]
    completed_root_ordinals: tuple[int, ...]
    aggregate_attrition: Plan10Attrition
    coefficient_attempt_ids: tuple[str, ...]
    verified_positive_attempt_ids: tuple[str, ...]
    decision: str
    reason: str
    schema_version: int = PLAN10_SCHEMA_VERSION

    def __post_init__(self) -> None:
        _require(type(self.schema_version) is int
                 and self.schema_version == PLAN10_SCHEMA_VERSION,
                 "Plan-10 steering schema changed")
        _digest(self.manifest_id, "steering manifest")
        _require(self.coverage_kind in COVERAGE_KINDS, "unknown Plan-10 coverage kind")
        for values, label in (
            (self.declared_work_unit_ids, "declared work IDs"),
            (self.completed_work_unit_ids, "completed work IDs"),
            (self.frontier_work_unit_ids, "frontier work IDs"),
            (self.support_result_ids, "support result IDs"),
            (self.coefficient_attempt_ids, "coefficient attempt IDs"),
            (self.verified_positive_attempt_ids, "verified positive IDs"),
        ):
            _require(type(values) is tuple, f"{label} must be a tuple")
            _digests(values, label)
        _require(set(self.completed_work_unit_ids).isdisjoint(self.frontier_work_unit_ids)
                 and set(self.completed_work_unit_ids) | set(self.frontier_work_unit_ids)
                 == set(self.declared_work_unit_ids),
                 "completed/frontier work IDs do not partition declared work")
        _require(len(self.support_result_ids) == len(self.declared_work_unit_ids),
                 "steering requires one result per canonical root work unit")
        _require(type(self.coverage_entries) is tuple
                 and all(type(entry) is tuple and len(entry) == 3 for entry in self.coverage_entries),
                 "coverage entries must be root/work/result triples")
        for root, work_id, result_id in self.coverage_entries:
            _require(type(root) is int and 0 <= root < PLAN10_ROOT_COUNT,
                     "coverage root is out of range")
            _digest(work_id, "coverage work")
            _digest(result_id, "coverage result")
        _require(self.coverage_entries == tuple(sorted(self.coverage_entries))
                 and len({row[0] for row in self.coverage_entries}) == len(self.coverage_entries)
                 and len({row[1] for row in self.coverage_entries}) == len(self.coverage_entries)
                 and len({row[2] for row in self.coverage_entries}) == len(self.coverage_entries),
                 "coverage ledger is not canonical one-to-one root/work/result data")
        _require({row[1] for row in self.coverage_entries} == set(self.declared_work_unit_ids)
                 and {row[2] for row in self.coverage_entries} == set(self.support_result_ids),
                 "coverage ledger does not bind all declared work/results")
        _require(type(self.completed_root_ordinals) is tuple
                 and self.completed_root_ordinals == tuple(sorted(set(self.completed_root_ordinals)))
                 and all(type(root) is int and 0 <= root < PLAN10_ROOT_COUNT
                         for root in self.completed_root_ordinals),
                 "completed root ledger is not canonical")
        complete_ids = set(self.completed_work_unit_ids)
        _require(self.completed_root_ordinals == tuple(
            row[0] for row in self.coverage_entries if row[1] in complete_ids
        ), "completed roots do not match completed work/result associations")
        _require(type(self.aggregate_attrition) is Plan10Attrition,
                 "steering attrition is malformed")
        _require(set(self.verified_positive_attempt_ids) <= set(self.coefficient_attempt_ids),
                 "verified positives lie outside coefficient attempts")
        _require(self.decision in STEERING_DECISIONS, "unknown Plan-10 steering decision")
        _require(type(self.reason) is str and bool(self.reason.strip()),
                 "steering requires an evidence-based reason")

        support_count = self.aggregate_attrition.concrete_support_words
        if self.decision == "verified_rational_h7_hit":
            _require(support_count > 0 and bool(self.verified_positive_attempt_ids),
                     "rational-hit steering lacks support and a verified positive")
        elif self.decision == "rational_geometry_followup":
            _require(support_count > 0 and not self.verified_positive_attempt_ids,
                     "rational followup requires support but no verified rational hit")
        elif self.decision in EXACT_MISS_DECISIONS:
            _require(
                self.coverage_kind == "complete_j1m7"
                and not self.frontier_work_unit_ids
                and len(self.coverage_entries) == PLAN10_ROOT_COUNT
                and tuple(row[0] for row in self.coverage_entries) == tuple(range(PLAN10_ROOT_COUNT))
                and self.completed_root_ordinals == tuple(range(PLAN10_ROOT_COUNT))
                and support_count == 0
                and not self.verified_positive_attempt_ids,
                "an all-root h=7 miss requires exactly 7,633 terminal root/work/result associations",
            )
        elif self.decision == "support_backend_followup":
            _require(bool(self.frontier_work_unit_ids),
                     "backend followup requires at least one unresolved frontier")
        else:
            _require(self.coverage_kind == "pilot" and not self.verified_positive_attempt_ids,
                     "continued coverage is a nonterminal pilot decision")

    def _payload(self) -> dict[str, object]:
        return {
            "schema_version": self.schema_version,
            "kind": "plan10_coverage_steering_record",
            "manifest_id": self.manifest_id,
            "coverage_kind": self.coverage_kind,
            "declared_work_unit_ids": list(self.declared_work_unit_ids),
            "completed_work_unit_ids": list(self.completed_work_unit_ids),
            "frontier_work_unit_ids": list(self.frontier_work_unit_ids),
            "support_result_ids": list(self.support_result_ids),
            "coverage_entries": [list(row) for row in self.coverage_entries],
            "completed_root_ordinals": list(self.completed_root_ordinals),
            "aggregate_attrition": self.aggregate_attrition.to_data(),
            "coefficient_attempt_ids": list(self.coefficient_attempt_ids),
            "verified_positive_attempt_ids": list(self.verified_positive_attempt_ids),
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
    def from_data(cls, value: object) -> "Plan10SteeringRecord":
        data = _strict_object(
            value,
            required={
                "schema_version", "kind", "manifest_id", "coverage_kind",
                "declared_work_unit_ids", "completed_work_unit_ids",
                "frontier_work_unit_ids", "support_result_ids", "coverage_entries",
                "completed_root_ordinals", "aggregate_attrition",
                "coefficient_attempt_ids", "verified_positive_attempt_ids",
                "decision", "reason",
            },
            optional={"record_id"},
            label="Plan-10 steering record",
        )
        _require(data["kind"] == "plan10_coverage_steering_record",
                 "Plan-10 steering kind changed")
        _require(type(data["coverage_entries"]) in (list, tuple),
                 "coverage entries must be an array")
        entries: list[tuple[int, str, str]] = []
        for ordinal, row in enumerate(data["coverage_entries"]):
            _require(type(row) in (list, tuple) and len(row) == 3,
                     f"coverage entry {ordinal} is malformed")
            root = _ints(row[:1], f"coverage root {ordinal}", length=1,
                         upper=PLAN10_ROOT_COUNT)[0]
            entries.append((root, _digest(row[1], "coverage work"),
                            _digest(row[2], "coverage result")))
        try:
            result = cls(
                data["manifest_id"], data["coverage_kind"],
                _digests(data["declared_work_unit_ids"], "declared work IDs"),
                _digests(data["completed_work_unit_ids"], "completed work IDs"),
                _digests(data["frontier_work_unit_ids"], "frontier work IDs"),
                _digests(data["support_result_ids"], "support result IDs"),
                tuple(entries),
                _ints(data["completed_root_ordinals"], "completed roots",
                      upper=PLAN10_ROOT_COUNT, canonical=True),
                Plan10Attrition.from_data(data["aggregate_attrition"]),
                _digests(data["coefficient_attempt_ids"], "coefficient attempt IDs"),
                _digests(data["verified_positive_attempt_ids"], "verified positive IDs"),
                data["decision"], data["reason"], data["schema_version"],  # type: ignore[arg-type]
            )
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan10RecordError):
                raise
            raise Plan10RecordError("Plan-10 steering fields are malformed") from exc
        if "record_id" in data:
            _require(data["record_id"] == result.record_id, "Plan-10 steering digest changed")
        return result


__all__ = [
    "ATOMIC_CORE_SEMANTICS", "BUFFER_RULE", "CAP_REASONS", "COVERAGE_KINDS",
    "EXACT_MISS_DECISIONS", "FLEXIBLE_RULE", "PLAN10_COLUMN_COUNT",
    "PLAN10_FAMILY", "PLAN10_H", "PLAN10_RESIDUAL_THRESHOLD",
    "PLAN10_ROOT_COUNT", "PLAN10_SCHEMA_VERSION", "PLAN10_WEIGHT", "ROOT_ORDER",
    "SIX_CORE_ORDER", "STEERING_DECISIONS", "Plan10Attrition", "Plan10Manifest",
    "Plan10RecordError", "Plan10SteeringRecord", "Plan10SupportFrontier",
    "Plan10SupportResult", "Plan10SupportWitness", "Plan10WorkUnit",
    "combine_plan10_support_results", "verify_plan10_combination",
    "verify_plan10_result_association",
]
