"""Strict persistence records for Plan 11's two-buffer campaign.

This module contains no dictionary compiler, search code, or mathematical
certificate producer.  It binds the declared ``J.1m8-2B`` family to the
completed Plan-10 boundary and provides a small JSON surface for resumable
root-local work, literal support addresses, three-valued coefficient status,
and one terminal steering decision.

The atomic commit unit is one complete canonical six-core ordinal.  If a cap
fires while its buffer-pair queries, flexible continuation, or witness replay
is in progress, that provisional work is discarded and the same core ordinal
is the frontier.  Hashes authenticate records; they never replace the literal
columns, masks, counters, or rational replay referenced by a positive result.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

from u3_branch import stable_digest


PLAN11_SCHEMA_VERSION = 1
PLAN11_ROOT_COUNT = 7_633
PLAN11_REPRESENTATIVE_COUNT = 653
PLAN11_COLUMN_COUNT = 91_125
PLAN11_WEIGHT = 23
PLAN11_H = 8
PLAN11_RESIDUAL_THRESHOLD = 18
PLAN11_FAMILY = "J.1m8-2B"

INHERITED_PLAN10_MANIFEST_ID = (
    "2bdbb726199f94d77763ca05180c7f866c7089eacd8690c5298141e0b138ea33"
)
INHERITED_PLAN10_CAMPAIGN_SHA256 = (
    "964a9ff90586cc387dc69aceda82ab051ebd42852616973c9b35b360373a9bd2"
)
INHERITED_PLAN10_CONFIGURATION_SHA256 = (
    "31c51944b60b2e2c6ec8c209970f3ccb91ac8e3cbd8b006a2f8a08073d0cc8e5"
)

ROOT_ORDER = "lexicographic_three_subsets_of_45_low_edges"
SIX_CORE_ORDER = "canonical_plan9_six_port_distinct_goal_depth_first_column_order"
PAIR_RULE = (
    "two_goal_labelled_seed_boundary_zero_margin_terms_on_distinct_goals;_"
    "unordered_by_goal_pair;_equal_or_overlapping_masks_allowed;_literal_xor"
)
FLEXIBLE_RULE = (
    "one_choice_in_each_of_five_remaining_goal_domains;_full_exact_parity_dp;_"
    "all_syndrome_weights_0_through_5_retained"
)
CONVOLUTION_RULE = (
    "goal_partition_U6_V2_W5;_identity_coefficient_of_C_times_Z_times_F;_"
    "rho_xor_buffer_pair_xor_flexible_syndrome_equals_zero"
)
REPEATED_PORT_STATUS = "not_started"
ATOMIC_CORE_SEMANTICS = (
    "only_whole_six_core_ordinals_commit;_mid_core_cap_discards_all_"
    "provisional_pair_flexible_witness_and_counter_state"
)
CAMPAIGN_ATOMIC_BUCKET_SEMANTICS = (
    "one_complete_aggregate_six_core_bucket;_post_bucket_caps_rollback_"
    "the_entire_provisional_bucket"
)
FROZEN_CAMPAIGN_CAPS_DATA = {
    "maximum_buckets": 100_000,
    "maximum_buffer_left_checks": 1_000_000_000,
    "maximum_demand_queries": 10_000_000_000,
    "maximum_candidate_checks": 1_000_000_000,
    "maximum_support_words": 1_000_000_000_000_000_000,
}
PLAN11_CAMPAIGN_CONFIGURATION_SHA256 = stable_digest({
    "schema": "plan11_campaign_caps_v1",
    "atomic_unit": "one_complete_aggregate_six_core_bucket",
    "caps": FROZEN_CAMPAIGN_CAPS_DATA,
})
PLAN11_REPRESENTATIVE_SHARD_SHA256 = (
    "b938f4307b428e9eec2df01cb0af308e1f7f11a9459cb7957543209e0dcf0711"
)
PLAN11_REPRESENTATIVE_ROOTS_SHA256 = (
    "ea37cafc15e408dfc130fae38b1d7dac1bc704d294d04cdfb2b2a356c2160ac7"
)
PLAN11_ROOT_TRANSPORT_SHA256 = (
    "8d5d900897a19a9569af66e24ef6efee97af04065fad859da4b8da4529b75ee0"
)

PLAN11_CORE_ORDERING_SHA256 = stable_digest({
    "schema": "plan11_six_core_ordering_v1",
    "root_order": ROOT_ORDER,
    "six_core_order": SIX_CORE_ORDER,
    "interval": "half_open_concrete_six_core_ordinal",
})

CAP_REASONS = frozenset({
    "maximum_core_commits",
    "maximum_pair_queries",
    "maximum_candidate_checks",
    "maximum_flexible_transitions",
    "maximum_states",
    "maximum_support_words",
    "maximum_coefficient_attempts",
    "maximum_seconds",
})
COEFFICIENT_OUTCOMES = frozenset({"positive", "negative", "unknown"})
COEFFICIENT_ROUTES = frozenset({
    "not_attempted",
    "affine_separator",
    "affine_projection",
    "all_one",
    "finite_sign",
    "rational_probe",
    "localized_algebraic",
})
COVERAGE_KINDS = frozenset({"pilot", "complete_j1m8_2b"})
STEERING_DECISIONS = frozenset({
    "verified_rational_two_buffer_hit",
    "coefficient_geometry_followup",
    "verified_rational_two_buffer_miss",
    "pinned_absorption_followup",
    "prefer_repeated_port_h8",
    "continue_two_buffer_backend",
    "continue_two_buffer_coverage",
})


class Plan11RecordError(ValueError):
    """A Plan-11 persisted record is malformed or inconsistent."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan11RecordError(message)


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
    _require(all(
        type(item) is int and item >= lower
        and (upper is None or item < upper)
        for item in result
    ), f"{label} contains an invalid integer")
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
    _require(result == tuple(sorted(set(result))),
             f"{label} must be sorted and distinct")
    return result


def _mask(value: object, label: str) -> int:
    _require(type(value) is int and value >= 0 and value.bit_length() <= 729,
             f"{label} is not a literal 729-bit mask")
    return value


@dataclass(frozen=True, slots=True)
class Plan11ResourceCaps:
    """Operational stops.  They are never mathematical assumptions."""

    maximum_core_commits: int = 3_000_000_000
    maximum_pair_queries: int = 10_000_000_000
    maximum_candidate_checks: int = 1_000_000_000
    maximum_flexible_transitions: int = 10_000_000_000
    maximum_states: int = 10_000_000
    maximum_support_words: int = 1_000_000_000_000_000_000
    maximum_coefficient_attempts: int = 1_000_000
    maximum_seconds: int = 7_200

    def __post_init__(self) -> None:
        for name in self.__dataclass_fields__:
            value = getattr(self, name)
            _require(type(value) is int and value >= 1,
                     f"resource cap {name} is malformed")

    def to_data(self) -> dict[str, int]:
        return {name: getattr(self, name) for name in self.__dataclass_fields__}

    @property
    def configuration_sha256(self) -> str:
        return stable_digest({
            "schema": "plan11_j1m8_2b_caps_v1",
            "family": PLAN11_FAMILY,
            "residual_threshold": PLAN11_RESIDUAL_THRESHOLD,
            "atomic_core_semantics": ATOMIC_CORE_SEMANTICS,
            "caps": self.to_data(),
        })

    @classmethod
    def from_data(cls, value: object) -> "Plan11ResourceCaps":
        fields = set(cls.__dataclass_fields__)
        data = _strict_object(value, required=fields, label="Plan-11 resource caps")
        try:
            return cls(**{name: data[name] for name in fields})  # type: ignore[arg-type]
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan11RecordError):
                raise
            raise Plan11RecordError("Plan-11 resource caps are malformed") from exc


@dataclass(frozen=True, slots=True)
class Plan11Manifest:
    """The exact inherited boundary and declared two-buffer family."""

    resource_caps: Plan11ResourceCaps
    inherited_plan10_manifest_id: str = INHERITED_PLAN10_MANIFEST_ID
    inherited_plan10_campaign_sha256: str = INHERITED_PLAN10_CAMPAIGN_SHA256
    inherited_plan10_configuration_sha256: str = INHERITED_PLAN10_CONFIGURATION_SHA256
    root_order: str = ROOT_ORDER
    six_core_order: str = SIX_CORE_ORDER
    pair_rule: str = PAIR_RULE
    flexible_rule: str = FLEXIBLE_RULE
    convolution_rule: str = CONVOLUTION_RULE
    repeated_port_status: str = REPEATED_PORT_STATUS
    family: str = PLAN11_FAMILY
    residual_threshold: int = PLAN11_RESIDUAL_THRESHOLD
    schema_version: int = PLAN11_SCHEMA_VERSION

    def __post_init__(self) -> None:
        _require(type(self.resource_caps) is Plan11ResourceCaps,
                 "Plan-11 manifest resource caps are untyped")
        _require(type(self.schema_version) is int
                 and self.schema_version == PLAN11_SCHEMA_VERSION,
                 "Plan-11 manifest schema changed")
        _require(self.inherited_plan10_manifest_id == INHERITED_PLAN10_MANIFEST_ID,
                 "Plan-10 manifest binding changed")
        _require(self.inherited_plan10_campaign_sha256
                 == INHERITED_PLAN10_CAMPAIGN_SHA256,
                 "Plan-10 campaign binding changed")
        _require(self.inherited_plan10_configuration_sha256
                 == INHERITED_PLAN10_CONFIGURATION_SHA256,
                 "Plan-10 configuration binding changed")
        _require(self.root_order == ROOT_ORDER and self.six_core_order == SIX_CORE_ORDER,
                 "Plan-11 root/core ordering changed")
        _require(self.pair_rule == PAIR_RULE and self.flexible_rule == FLEXIBLE_RULE
                 and self.convolution_rule == CONVOLUTION_RULE,
                 "Plan-11 composition rule changed")
        _require(self.repeated_port_status == REPEATED_PORT_STATUS,
                 "repeated-port h=8 was silently activated")
        _require(self.family == PLAN11_FAMILY,
                 "Plan-11 active family changed")
        _require(type(self.residual_threshold) is int
                 and self.residual_threshold == PLAN11_RESIDUAL_THRESHOLD,
                 "Plan-11 residual threshold must be 18")

    def _payload(self) -> dict[str, object]:
        return {
            "schema_version": self.schema_version,
            "kind": "plan11_manifest",
            "inherited_plan10_manifest_id": self.inherited_plan10_manifest_id,
            "inherited_plan10_campaign_sha256": self.inherited_plan10_campaign_sha256,
            "inherited_plan10_configuration_sha256": (
                self.inherited_plan10_configuration_sha256
            ),
            "root_order": self.root_order,
            "six_core_order": self.six_core_order,
            "core_ordering_sha256": PLAN11_CORE_ORDERING_SHA256,
            "pair_rule": self.pair_rule,
            "flexible_rule": self.flexible_rule,
            "convolution_rule": self.convolution_rule,
            "repeated_port_status": self.repeated_port_status,
            "family": self.family,
            "h": PLAN11_H,
            "weight": PLAN11_WEIGHT,
            "residual_threshold": self.residual_threshold,
            "root_count": PLAN11_ROOT_COUNT,
            "resource_caps": self.resource_caps.to_data(),
            "solver_configuration_sha256": self.resource_caps.configuration_sha256,
            "campaign_atomic_semantics": CAMPAIGN_ATOMIC_BUCKET_SEMANTICS,
            "campaign_configuration_sha256": (
                PLAN11_CAMPAIGN_CONFIGURATION_SHA256
            ),
            "representative_shard_sha256": (
                PLAN11_REPRESENTATIVE_SHARD_SHA256
            ),
        }

    @property
    def manifest_id(self) -> str:
        return stable_digest(self._payload())

    def to_data(self) -> dict[str, object]:
        result = self._payload()
        result["manifest_id"] = self.manifest_id
        return result

    @classmethod
    def from_data(cls, value: object) -> "Plan11Manifest":
        required = {
            "schema_version", "kind", "inherited_plan10_manifest_id",
            "inherited_plan10_campaign_sha256",
            "inherited_plan10_configuration_sha256", "root_order",
            "six_core_order", "core_ordering_sha256", "pair_rule",
            "flexible_rule", "convolution_rule", "repeated_port_status",
            "family", "h", "weight", "residual_threshold", "root_count",
            "resource_caps", "solver_configuration_sha256",
            "campaign_atomic_semantics", "campaign_configuration_sha256",
            "representative_shard_sha256",
        }
        data = _strict_object(value, required=required, optional={"manifest_id"},
                              label="Plan-11 manifest")
        _require(data["kind"] == "plan11_manifest", "Plan-11 manifest kind changed")
        _require(data["h"] == PLAN11_H and data["weight"] == PLAN11_WEIGHT
                 and data["root_count"] == PLAN11_ROOT_COUNT,
                 "Plan-11 manifest mathematical constants changed")
        _require(data["core_ordering_sha256"] == PLAN11_CORE_ORDERING_SHA256,
                 "Plan-11 core-ordering digest changed")
        caps = Plan11ResourceCaps.from_data(data["resource_caps"])
        _require(data["solver_configuration_sha256"] == caps.configuration_sha256,
                 "Plan-11 caps/configuration binding changed")
        _require(data["campaign_atomic_semantics"]
                 == CAMPAIGN_ATOMIC_BUCKET_SEMANTICS
                 and data["campaign_configuration_sha256"]
                 == PLAN11_CAMPAIGN_CONFIGURATION_SHA256,
                 "Plan-11 campaign configuration binding changed")
        _require(data["representative_shard_sha256"]
                 == PLAN11_REPRESENTATIVE_SHARD_SHA256,
                 "Plan-11 representative shard binding changed")
        try:
            result = cls(
                caps,
                data["inherited_plan10_manifest_id"],
                data["inherited_plan10_campaign_sha256"],
                data["inherited_plan10_configuration_sha256"],
                data["root_order"], data["six_core_order"], data["pair_rule"],
                data["flexible_rule"], data["convolution_rule"],
                data["repeated_port_status"], data["family"],
                data["residual_threshold"], data["schema_version"],
            )
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan11RecordError):
                raise
            raise Plan11RecordError("Plan-11 manifest fields are malformed") from exc
        if "manifest_id" in data:
            _require(data["manifest_id"] == result.manifest_id,
                     "Plan-11 manifest digest changed")
        return result


@dataclass(frozen=True, slots=True)
class Plan11WorkUnit:
    """One root-local half-open interval of canonical six-core ordinals."""

    manifest_id: str
    root_ordinal: int
    root_sha256: str
    problem_sha256: str
    pair_catalog_sha256: str
    flexible_catalog_sha256: str
    interval_start: int
    interval_stop: int
    resource_caps: Plan11ResourceCaps
    ordering_sha256: str = PLAN11_CORE_ORDERING_SHA256
    residual_threshold: int = PLAN11_RESIDUAL_THRESHOLD
    atomic_core_semantics: str = ATOMIC_CORE_SEMANTICS
    schema_version: int = PLAN11_SCHEMA_VERSION

    def __post_init__(self) -> None:
        _require(type(self.schema_version) is int
                 and self.schema_version == PLAN11_SCHEMA_VERSION,
                 "Plan-11 work schema changed")
        for label, value in (
            ("manifest", self.manifest_id), ("root", self.root_sha256),
            ("problem", self.problem_sha256),
            ("pair catalog", self.pair_catalog_sha256),
            ("flexible catalog", self.flexible_catalog_sha256),
            ("ordering", self.ordering_sha256),
        ):
            _digest(value, label)
        _require(type(self.root_ordinal) is int
                 and 0 <= self.root_ordinal < PLAN11_ROOT_COUNT,
                 "Plan-11 root ordinal is out of range")
        _require(type(self.interval_start) is int and type(self.interval_stop) is int
                 and 0 <= self.interval_start < self.interval_stop,
                 "six-core interval must be nonempty and half-open")
        _require(type(self.resource_caps) is Plan11ResourceCaps,
                 "work resource caps are untyped")
        _require(self.ordering_sha256 == PLAN11_CORE_ORDERING_SHA256,
                 "work uses another six-core ordering")
        _require(type(self.residual_threshold) is int
                 and self.residual_threshold == PLAN11_RESIDUAL_THRESHOLD,
                 "work threshold must be 18")
        _require(self.atomic_core_semantics == ATOMIC_CORE_SEMANTICS,
                 "work permits partial core commits")

    @property
    def configuration_sha256(self) -> str:
        return self.resource_caps.configuration_sha256

    def _payload(self) -> dict[str, object]:
        return {
            "schema_version": self.schema_version,
            "kind": "plan11_j1m8_2b_work_unit",
            "manifest_id": self.manifest_id,
            "root_ordinal": self.root_ordinal,
            "root_sha256": self.root_sha256,
            "problem_sha256": self.problem_sha256,
            "pair_catalog_sha256": self.pair_catalog_sha256,
            "flexible_catalog_sha256": self.flexible_catalog_sha256,
            "ordering_sha256": self.ordering_sha256,
            "configuration_sha256": self.configuration_sha256,
            "residual_threshold": self.residual_threshold,
            "atomic_core_semantics": self.atomic_core_semantics,
            "interval": [self.interval_start, self.interval_stop],
            "resource_caps": self.resource_caps.to_data(),
        }

    @property
    def work_unit_id(self) -> str:
        return stable_digest(self._payload())

    def to_data(self) -> dict[str, object]:
        result = self._payload()
        result["work_unit_id"] = self.work_unit_id
        return result

    @classmethod
    def from_data(cls, value: object) -> "Plan11WorkUnit":
        required = {
            "schema_version", "kind", "manifest_id", "root_ordinal",
            "root_sha256", "problem_sha256", "pair_catalog_sha256",
            "flexible_catalog_sha256", "ordering_sha256",
            "configuration_sha256", "residual_threshold",
            "atomic_core_semantics", "interval", "resource_caps",
        }
        data = _strict_object(value, required=required, optional={"work_unit_id"},
                              label="Plan-11 work unit")
        _require(data["kind"] == "plan11_j1m8_2b_work_unit",
                 "Plan-11 work kind changed")
        interval = _ints(data["interval"], "six-core interval", length=2)
        caps = Plan11ResourceCaps.from_data(data["resource_caps"])
        _require(data["configuration_sha256"] == caps.configuration_sha256,
                 "work caps/configuration binding changed")
        try:
            result = cls(
                data["manifest_id"], data["root_ordinal"], data["root_sha256"],
                data["problem_sha256"], data["pair_catalog_sha256"],
                data["flexible_catalog_sha256"], interval[0], interval[1], caps,
                data["ordering_sha256"], data["residual_threshold"],
                data["atomic_core_semantics"], data["schema_version"],
            )
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan11RecordError):
                raise
            raise Plan11RecordError("Plan-11 work fields are malformed") from exc
        if "work_unit_id" in data:
            _require(data["work_unit_id"] == result.work_unit_id,
                     "Plan-11 work digest changed")
        return result


@dataclass(frozen=True, slots=True)
class Plan11Attrition:
    """Exact committed-prefix counters with logically separated gates."""

    completed_core_count: int
    pruned_core_count: int
    visited_leaf_count: int
    six_core_band_count: int
    pair_size_compatible_count: int
    demand_query_count: int
    indexed_candidate_check_count: int
    pair_xor_low_band_count: int
    pinned_flexible_reachable_count: int
    decorated_completion_count: int
    root_local_support_word_count: int
    target_replay_count: int
    coefficient_attempt_count: int
    transitions: int
    peak_states: int

    def __post_init__(self) -> None:
        for name in self.__dataclass_fields__:
            value = getattr(self, name)
            _require(type(value) is int and value >= 0,
                     f"attrition counter {name} is malformed")
        _require(self.pruned_core_count + self.visited_leaf_count
                 == self.completed_core_count,
                 "pruned and visited cores do not partition completed cores")
        _require(self.six_core_band_count <= self.visited_leaf_count,
                 "six-core band exceeds visited leaves")
        _require(self.pair_xor_low_band_count <= self.pair_size_compatible_count,
                 "pair-XOR survivors exceed size-compatible population")
        _require(self.pinned_flexible_reachable_count
                 <= self.pair_xor_low_band_count,
                 "flexible-reachable population exceeds aligned pairs")
        _require((self.pinned_flexible_reachable_count == 0)
                 == (self.decorated_completion_count == 0),
                 "flexible reachability and decorated support disagree on emptiness")
        _require(self.root_local_support_word_count
                 <= self.decorated_completion_count,
                 "deduplicated root-local words exceed decorated completions")
        _require((self.root_local_support_word_count == 0)
                 == (self.decorated_completion_count == 0),
                 "canonical support and decorated support disagree on emptiness")
        _require(self.target_replay_count <= self.root_local_support_word_count,
                 "target replays exceed canonical support words")
        _require(self.root_local_support_word_count == 0
                 or self.target_replay_count >= 1,
                 "a nonempty support prefix lacks a literal replay")
        _require(self.coefficient_attempt_count <= self.root_local_support_word_count,
                 "coefficient attempts exceed canonical support words")

    def to_data(self) -> dict[str, int]:
        return {name: getattr(self, name) for name in self.__dataclass_fields__}

    @classmethod
    def from_data(cls, value: object) -> "Plan11Attrition":
        fields = set(cls.__dataclass_fields__)
        data = _strict_object(value, required=fields,
                              label="Plan-11 attrition ledger")
        try:
            return cls(**{name: data[name] for name in fields})  # type: ignore[arg-type]
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan11RecordError):
                raise
            raise Plan11RecordError("Plan-11 attrition fields are malformed") from exc

    def __add__(self, other: "Plan11Attrition") -> "Plan11Attrition":
        _require(type(other) is Plan11Attrition,
                 "only Plan-11 attrition ledgers can be added")
        return Plan11Attrition(**{
            name: (max(getattr(self, name), getattr(other, name))
                   if name == "peak_states"
                   else getattr(self, name) + getattr(other, name))
            for name in self.__dataclass_fields__
        })


@dataclass(frozen=True, slots=True)
class Plan11SupportWitnessAddress:
    """Literal address of one replayed two-buffer support completion."""

    root_ordinal: int
    root_sha256: str
    problem_sha256: str
    core_ordinal: int
    core_bucket_sha256: str
    fixed_columns: tuple[int, ...]
    port_columns: tuple[int, ...]
    port_goals: tuple[int, ...]
    buffer_columns: tuple[int, ...]
    buffer_goals: tuple[int, ...]
    flexible_columns: tuple[int, ...]
    flexible_goals: tuple[int, ...]
    word: tuple[int, ...]
    rho_mask: int
    buffer_masks: tuple[int, int]
    pair_xor_mask: int
    flexible_syndrome_mask: int
    target_replay_sha256: str
    core_preimage_index: int = 0
    pair_preimage_index: int = 0
    flexible_preimage_index: int = 0
    core_bucket_multiplicity: int = 1
    pair_bucket_multiplicity: int = 1
    flexible_solution_count: int = 1
    equations_verified: int = 729

    def __post_init__(self) -> None:
        _require(type(self.root_ordinal) is int
                 and 0 <= self.root_ordinal < PLAN11_ROOT_COUNT,
                 "witness root ordinal is invalid")
        _require(type(self.core_ordinal) is int and self.core_ordinal >= 0,
                 "witness core ordinal is invalid")
        for label, value, positive in (
            ("core preimage index", self.core_preimage_index, False),
            ("pair preimage index", self.pair_preimage_index, False),
            ("flexible preimage index", self.flexible_preimage_index, False),
            ("core bucket multiplicity", self.core_bucket_multiplicity, True),
            ("pair bucket multiplicity", self.pair_bucket_multiplicity, True),
            ("flexible solution count", self.flexible_solution_count, True),
        ):
            _require(type(value) is int and value >= (1 if positive else 0),
                     f"witness {label} is malformed")
        _require(self.core_preimage_index < self.core_bucket_multiplicity
                 and self.pair_preimage_index < self.pair_bucket_multiplicity
                 and self.flexible_preimage_index < self.flexible_solution_count,
                 "witness preimage index exceeds its exact multiplicity")
        for label, value in (
            ("witness root", self.root_sha256),
            ("witness problem", self.problem_sha256),
            ("core bucket", self.core_bucket_sha256),
            ("target replay", self.target_replay_sha256),
        ):
            _digest(value, label)
        fixed = _ints(self.fixed_columns, "fixed columns", length=10,
                      upper=PLAN11_COLUMN_COUNT, canonical=True)
        ports = _ints(self.port_columns, "port columns", length=6,
                      upper=PLAN11_COLUMN_COUNT, distinct=True)
        buffers = _ints(self.buffer_columns, "buffer columns", length=2,
                        upper=PLAN11_COLUMN_COUNT, distinct=True)
        flexible = _ints(self.flexible_columns, "flexible columns", length=5,
                         upper=PLAN11_COLUMN_COUNT, distinct=True)
        port_goals = _ints(self.port_goals, "port goals", length=6,
                           upper=729, distinct=True)
        buffer_goals = _ints(self.buffer_goals, "buffer goals", length=2,
                             upper=729, canonical=True)
        flexible_goals = _ints(self.flexible_goals, "flexible goals", length=5,
                               upper=729, canonical=True)
        _require(len(set(port_goals + buffer_goals + flexible_goals)) == 13,
                 "witness goal roles do not partition thirteen distinct goals")
        columns = fixed + ports + buffers + flexible
        _require(len(set(columns)) == PLAN11_WEIGHT,
                 "witness roles do not contain 23 distinct columns")
        word = _ints(self.word, "witness word", length=PLAN11_WEIGHT,
                     upper=PLAN11_COLUMN_COUNT, canonical=True)
        _require(word == tuple(sorted(columns)),
                 "witness word differs from its literal role columns")
        rho = _mask(self.rho_mask, "six-core residual")
        _require(rho.bit_count() in (8, 10, 12, 14, 16, 18),
                 "witness residual is outside the threshold-18 bands")
        _require(type(self.buffer_masks) is tuple and len(self.buffer_masks) == 2,
                 "witness needs two buffer masks")
        first = _mask(self.buffer_masks[0], "first buffer")
        second = _mask(self.buffer_masks[1], "second buffer")
        _require(first.bit_count() in (3, 7) and second.bit_count() in (3, 7),
                 "witness buffers must have sizes 3 or 7")
        pair_xor = _mask(self.pair_xor_mask, "pair XOR")
        syndrome = _mask(self.flexible_syndrome_mask, "flexible syndrome")
        _require(pair_xor == first ^ second,
                 "witness pair XOR differs from its two literal masks")
        _require(syndrome == rho ^ pair_xor,
                 "witness flexible syndrome differs from rho XOR pair")
        _require(syndrome.bit_count() in (0, 2, 4),
                 "witness demand is outside five-flexible even capacity")
        _require(type(self.equations_verified) is int
                 and self.equations_verified == 729,
                 "support witness lacks a 729-bit target replay")

    @property
    def support_word_sha256(self) -> str:
        return stable_digest({
            "schema": "plan11_support_word_v1",
            "columns": list(self.word),
        })

    @property
    def concrete_preimage_sha256(self) -> str:
        """Authenticate the exact compressed-factor preimage of this word."""

        return stable_digest({
            "schema": "plan11_concrete_completion_preimage_v1",
            "witness_id": self.witness_id,
            "core_preimage_index": self.core_preimage_index,
            "pair_preimage_index": self.pair_preimage_index,
            "flexible_preimage_index": self.flexible_preimage_index,
            "core_bucket_multiplicity": self.core_bucket_multiplicity,
            "pair_bucket_multiplicity": self.pair_bucket_multiplicity,
            "flexible_solution_count": self.flexible_solution_count,
        })

    def _payload(self) -> dict[str, object]:
        return {
            "root_ordinal": self.root_ordinal,
            "root_sha256": self.root_sha256,
            "problem_sha256": self.problem_sha256,
            "core_ordinal": self.core_ordinal,
            "core_bucket_sha256": self.core_bucket_sha256,
            "fixed_columns": list(self.fixed_columns),
            "port_columns": list(self.port_columns),
            "port_goals": list(self.port_goals),
            "buffer_columns": list(self.buffer_columns),
            "buffer_goals": list(self.buffer_goals),
            "flexible_columns": list(self.flexible_columns),
            "flexible_goals": list(self.flexible_goals),
            "word": list(self.word),
            "rho_mask": self.rho_mask,
            "buffer_masks": list(self.buffer_masks),
            "pair_xor_mask": self.pair_xor_mask,
            "flexible_syndrome_mask": self.flexible_syndrome_mask,
            "target_replay_sha256": self.target_replay_sha256,
            "core_preimage_index": self.core_preimage_index,
            "pair_preimage_index": self.pair_preimage_index,
            "flexible_preimage_index": self.flexible_preimage_index,
            "core_bucket_multiplicity": self.core_bucket_multiplicity,
            "pair_bucket_multiplicity": self.pair_bucket_multiplicity,
            "flexible_solution_count": self.flexible_solution_count,
            "equations_verified": self.equations_verified,
            "support_word_sha256": self.support_word_sha256,
        }

    @property
    def witness_id(self) -> str:
        return stable_digest(self._payload())

    def to_data(self) -> dict[str, object]:
        result = self._payload()
        result["witness_id"] = self.witness_id
        return result

    @classmethod
    def from_data(cls, value: object) -> "Plan11SupportWitnessAddress":
        required = {
            "root_ordinal", "root_sha256", "problem_sha256", "core_ordinal",
            "core_bucket_sha256", "fixed_columns", "port_columns", "port_goals",
            "buffer_columns", "buffer_goals", "flexible_columns",
            "flexible_goals", "word", "rho_mask", "buffer_masks",
            "pair_xor_mask", "flexible_syndrome_mask", "target_replay_sha256",
            "core_preimage_index", "pair_preimage_index",
            "flexible_preimage_index", "core_bucket_multiplicity",
            "pair_bucket_multiplicity", "flexible_solution_count",
            "equations_verified", "support_word_sha256",
        }
        data = _strict_object(value, required=required, optional={"witness_id"},
                              label="Plan-11 support witness address")
        masks = _ints(data["buffer_masks"], "buffer masks", length=2)
        try:
            result = cls(
                data["root_ordinal"], data["root_sha256"], data["problem_sha256"],
                data["core_ordinal"], data["core_bucket_sha256"],
                _ints(data["fixed_columns"], "fixed columns", length=10,
                      upper=PLAN11_COLUMN_COUNT, canonical=True),
                _ints(data["port_columns"], "port columns", length=6,
                      upper=PLAN11_COLUMN_COUNT, distinct=True),
                _ints(data["port_goals"], "port goals", length=6,
                      upper=729, distinct=True),
                _ints(data["buffer_columns"], "buffer columns", length=2,
                      upper=PLAN11_COLUMN_COUNT, distinct=True),
                _ints(data["buffer_goals"], "buffer goals", length=2,
                      upper=729, canonical=True),
                _ints(data["flexible_columns"], "flexible columns", length=5,
                      upper=PLAN11_COLUMN_COUNT, distinct=True),
                _ints(data["flexible_goals"], "flexible goals", length=5,
                      upper=729, canonical=True),
                _ints(data["word"], "witness word", length=PLAN11_WEIGHT,
                      upper=PLAN11_COLUMN_COUNT, canonical=True),
                data["rho_mask"], masks, data["pair_xor_mask"],
                data["flexible_syndrome_mask"], data["target_replay_sha256"],
                data["core_preimage_index"], data["pair_preimage_index"],
                data["flexible_preimage_index"],
                data["core_bucket_multiplicity"],
                data["pair_bucket_multiplicity"],
                data["flexible_solution_count"],
                data["equations_verified"],
            )
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan11RecordError):
                raise
            raise Plan11RecordError("Plan-11 witness fields are malformed") from exc
        _require(data["support_word_sha256"] == result.support_word_sha256,
                 "support-word digest changed")
        if "witness_id" in data:
            _require(data["witness_id"] == result.witness_id,
                     "support-witness digest changed")
        return result


@dataclass(frozen=True, slots=True)
class Plan11CoefficientStatus:
    """Three-valued coefficient state bound to one concrete support address."""

    witness_id: str
    support_word_sha256: str
    concrete_preimage_sha256: str
    outcome: str
    route: str
    reason: str | None
    proof_sha256: str | None
    equations_verified: int
    assignments_tested: int
    concrete_preimage_scope_complete: bool
    localization_cover_complete: bool

    def __post_init__(self) -> None:
        for label, value in (
            ("coefficient witness", self.witness_id),
            ("coefficient word", self.support_word_sha256),
            ("concrete preimage", self.concrete_preimage_sha256),
        ):
            _digest(value, label)
        _require(self.outcome in COEFFICIENT_OUTCOMES,
                 "coefficient outcome is malformed")
        _require(self.route in COEFFICIENT_ROUTES,
                 "coefficient route is malformed")
        _require(type(self.equations_verified) is int
                 and type(self.assignments_tested) is int
                 and self.equations_verified >= 0 and self.assignments_tested >= 0,
                 "coefficient counters are malformed")
        _require(type(self.concrete_preimage_scope_complete) is bool
                 and type(self.localization_cover_complete) is bool,
                 "coefficient coverage flags are malformed")
        if self.outcome == "positive":
            _require(self.route in {"all_one", "finite_sign", "rational_probe"}
                     and self.reason is None and self.proof_sha256 is not None,
                     "positive coefficient status lacks a rational lift")
            _digest(self.proof_sha256, "positive lift")
            _require(self.equations_verified == 729,
                     "positive coefficient status lacks 729 Brent equations")
        elif self.outcome == "negative":
            _require(self.route in {"affine_separator", "affine_projection",
                                    "localized_algebraic"}
                     and type(self.reason) is str and bool(self.reason.strip())
                     and self.proof_sha256 is not None
                     and self.equations_verified == 0
                     and self.concrete_preimage_scope_complete
                     and self.localization_cover_complete,
                     "negative status lacks a complete exact algebraic cover")
            _digest(self.proof_sha256, "negative identity")
        else:
            _require(type(self.reason) is str and bool(self.reason.strip())
                     and self.proof_sha256 is None
                     and self.equations_verified == 0,
                     "unknown coefficient status needs a scoped reason")

    def _payload(self) -> dict[str, object]:
        return {
            "kind": "plan11_coefficient_status",
            "witness_id": self.witness_id,
            "support_word_sha256": self.support_word_sha256,
            "concrete_preimage_sha256": self.concrete_preimage_sha256,
            "outcome": self.outcome,
            "route": self.route,
            "reason": self.reason,
            "proof_sha256": self.proof_sha256,
            "equations_verified": self.equations_verified,
            "assignments_tested": self.assignments_tested,
            "concrete_preimage_scope_complete": self.concrete_preimage_scope_complete,
            "localization_cover_complete": self.localization_cover_complete,
        }

    @property
    def status_id(self) -> str:
        return stable_digest(self._payload())

    def to_data(self) -> dict[str, object]:
        result = self._payload()
        result["status_id"] = self.status_id
        return result

    @classmethod
    def from_data(cls, value: object) -> "Plan11CoefficientStatus":
        fields = {
            "kind", "witness_id", "support_word_sha256",
            "concrete_preimage_sha256", "outcome", "route", "reason",
            "proof_sha256", "equations_verified", "assignments_tested",
            "concrete_preimage_scope_complete", "localization_cover_complete",
        }
        data = _strict_object(value, required=fields, optional={"status_id"},
                              label="Plan-11 coefficient status")
        _require(data["kind"] == "plan11_coefficient_status",
                 "coefficient status kind changed")
        try:
            result = cls(**{name: data[name] for name in fields if name != "kind"})  # type: ignore[arg-type]
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan11RecordError):
                raise
            raise Plan11RecordError("coefficient status fields are malformed") from exc
        if "status_id" in data:
            _require(data["status_id"] == result.status_id,
                     "coefficient status digest changed")
        return result


@dataclass(frozen=True, slots=True)
class Plan11SupportFrontier:
    """The first wholly unvisited core and committed-prefix ledger."""

    work_unit_id: str
    problem_sha256: str
    configuration_sha256: str
    completed_segment_sha256: str
    first_unvisited_core_ordinal: int
    attrition: Plan11Attrition
    first_support_witness: Plan11SupportWitnessAddress | None
    cap_reason: str
    atomic_core_semantics: str = ATOMIC_CORE_SEMANTICS
    schema_version: int = PLAN11_SCHEMA_VERSION

    def __post_init__(self) -> None:
        _require(type(self.schema_version) is int
                 and self.schema_version == PLAN11_SCHEMA_VERSION,
                 "Plan-11 frontier schema changed")
        for label, value in (
            ("frontier work", self.work_unit_id),
            ("frontier problem", self.problem_sha256),
            ("frontier configuration", self.configuration_sha256),
            ("completed segment", self.completed_segment_sha256),
        ):
            _digest(value, label)
        _require(type(self.first_unvisited_core_ordinal) is int
                 and self.first_unvisited_core_ordinal >= 0,
                 "frontier core ordinal is malformed")
        _require(type(self.attrition) is Plan11Attrition,
                 "frontier attrition is untyped")
        _require(self.cap_reason in CAP_REASONS,
                 "frontier cap reason is unknown")
        _require(self.atomic_core_semantics == ATOMIC_CORE_SEMANTICS,
                 "frontier permits a partial core commit")
        _require((self.attrition.root_local_support_word_count == 0
                  and self.first_support_witness is None)
                 or (self.attrition.root_local_support_word_count > 0
                     and type(self.first_support_witness)
                     is Plan11SupportWitnessAddress),
                 "frontier first witness disagrees with its support count")

    def _payload(self) -> dict[str, object]:
        return {
            "schema_version": self.schema_version,
            "kind": "plan11_j1m8_2b_frontier",
            "work_unit_id": self.work_unit_id,
            "problem_sha256": self.problem_sha256,
            "configuration_sha256": self.configuration_sha256,
            "completed_segment_sha256": self.completed_segment_sha256,
            "first_unvisited_core_ordinal": self.first_unvisited_core_ordinal,
            "attrition": self.attrition.to_data(),
            "first_support_witness": (None if self.first_support_witness is None
                                      else self.first_support_witness.to_data()),
            "cap_reason": self.cap_reason,
            "atomic_core_semantics": self.atomic_core_semantics,
        }

    @property
    def frontier_id(self) -> str:
        return stable_digest(self._payload())

    def to_data(self) -> dict[str, object]:
        result = self._payload()
        result["frontier_id"] = self.frontier_id
        return result

    @classmethod
    def from_data(cls, value: object) -> "Plan11SupportFrontier":
        required = {
            "schema_version", "kind", "work_unit_id", "problem_sha256",
            "configuration_sha256", "completed_segment_sha256",
            "first_unvisited_core_ordinal", "attrition",
            "first_support_witness", "cap_reason", "atomic_core_semantics",
        }
        data = _strict_object(value, required=required, optional={"frontier_id"},
                              label="Plan-11 support frontier")
        _require(data["kind"] == "plan11_j1m8_2b_frontier",
                 "Plan-11 frontier kind changed")
        witness = (None if data["first_support_witness"] is None
                   else Plan11SupportWitnessAddress.from_data(
                       data["first_support_witness"]))
        try:
            result = cls(
                data["work_unit_id"], data["problem_sha256"],
                data["configuration_sha256"], data["completed_segment_sha256"],
                data["first_unvisited_core_ordinal"],
                Plan11Attrition.from_data(data["attrition"]), witness,
                data["cap_reason"], data["atomic_core_semantics"],
                data["schema_version"],
            )
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan11RecordError):
                raise
            raise Plan11RecordError("Plan-11 frontier fields are malformed") from exc
        if "frontier_id" in data:
            _require(data["frontier_id"] == result.frontier_id,
                     "Plan-11 frontier digest changed")
        return result


@dataclass(frozen=True, slots=True)
class Plan11SupportResult:
    """A terminal exact segment or an atomic replay frontier."""

    work_unit: Plan11WorkUnit
    completed: bool
    completed_segment_sha256: str
    attrition: Plan11Attrition
    exact_decorated_completion_count: int | None
    exact_root_local_support_word_count: int | None
    witness_addresses: tuple[Plan11SupportWitnessAddress, ...]
    frontier: Plan11SupportFrontier | None
    schema_version: int = PLAN11_SCHEMA_VERSION

    def __post_init__(self) -> None:
        _require(type(self.schema_version) is int
                 and self.schema_version == PLAN11_SCHEMA_VERSION,
                 "Plan-11 result schema changed")
        _require(type(self.work_unit) is Plan11WorkUnit,
                 "result work unit is untyped")
        _require(type(self.completed) is bool,
                 "result completion flag is malformed")
        _digest(self.completed_segment_sha256, "result completed segment")
        _require(type(self.attrition) is Plan11Attrition,
                 "result attrition is untyped")
        _require(type(self.witness_addresses) is tuple
                 and all(type(item) is Plan11SupportWitnessAddress
                         for item in self.witness_addresses),
                 "result witness addresses are malformed")
        witness_ids = tuple(item.witness_id for item in self.witness_addresses)
        _require(witness_ids == tuple(sorted(set(witness_ids))),
                 "result witness addresses must be canonical and distinct")
        _require(len(self.witness_addresses)
                 <= self.attrition.root_local_support_word_count,
                 "result retains more witnesses than canonical support words")
        _require((self.attrition.root_local_support_word_count == 0
                  and not self.witness_addresses)
                 or (self.attrition.root_local_support_word_count > 0
                     and bool(self.witness_addresses)),
                 "nonempty support prefix must retain a literal witness")
        for witness in self.witness_addresses:
            _require(witness.root_ordinal == self.work_unit.root_ordinal
                     and witness.root_sha256 == self.work_unit.root_sha256
                     and witness.problem_sha256 == self.work_unit.problem_sha256,
                     "result contains a witness from another root/problem")

        if self.completed:
            _require(self.frontier is None,
                     "terminal result contains a frontier")
            _require(type(self.exact_decorated_completion_count) is int
                     and self.exact_decorated_completion_count
                     == self.attrition.decorated_completion_count,
                     "terminal result lacks exact decorated count")
            _require(type(self.exact_root_local_support_word_count) is int
                     and self.exact_root_local_support_word_count
                     == self.attrition.root_local_support_word_count,
                     "terminal result lacks exact canonical-word count")
            _require(self.attrition.completed_core_count
                     == self.work_unit.interval_stop - self.work_unit.interval_start,
                     "terminal result does not cover its full core interval")
            completed_stop = self.work_unit.interval_stop
        else:
            _require(self.exact_decorated_completion_count is None
                     and self.exact_root_local_support_word_count is None,
                     "unfinished result reports an exact count")
            _require(type(self.frontier) is Plan11SupportFrontier,
                     "unfinished result lacks an atomic frontier")
            frontier = self.frontier
            for actual, expected, label in (
                (frontier.work_unit_id, self.work_unit.work_unit_id, "work"),
                (frontier.problem_sha256, self.work_unit.problem_sha256, "problem"),
                (frontier.configuration_sha256,
                 self.work_unit.configuration_sha256, "configuration"),
                (frontier.completed_segment_sha256,
                 self.completed_segment_sha256, "completed segment"),
                (frontier.attrition, self.attrition, "attrition"),
            ):
                _require(actual == expected,
                         f"frontier/result {label} binding changed")
            _require(frontier.first_unvisited_core_ordinal
                     == self.work_unit.interval_start
                     + self.attrition.completed_core_count,
                     "frontier is not the first wholly unvisited core")
            expected_first = (None if not self.witness_addresses
                              else self.witness_addresses[0])
            _require(frontier.first_support_witness == expected_first,
                     "frontier lost the first literal support witness")
            completed_stop = frontier.first_unvisited_core_ordinal

        for witness in self.witness_addresses:
            _require(self.work_unit.interval_start <= witness.core_ordinal
                     < completed_stop,
                     "witness lies outside the committed core prefix")

    def _payload(self) -> dict[str, object]:
        return {
            "schema_version": self.schema_version,
            "kind": "plan11_j1m8_2b_support_result",
            "work_unit": self.work_unit.to_data(),
            "completed": self.completed,
            "completed_segment_sha256": self.completed_segment_sha256,
            "attrition": self.attrition.to_data(),
            "exact_decorated_completion_count": (
                self.exact_decorated_completion_count
            ),
            "exact_root_local_support_word_count": (
                self.exact_root_local_support_word_count
            ),
            "witness_addresses": [item.to_data()
                                  for item in self.witness_addresses],
            "frontier": None if self.frontier is None else self.frontier.to_data(),
        }

    @property
    def result_id(self) -> str:
        return stable_digest(self._payload())

    def to_data(self) -> dict[str, object]:
        result = self._payload()
        result["result_id"] = self.result_id
        return result

    @classmethod
    def from_data(cls, value: object) -> "Plan11SupportResult":
        required = {
            "schema_version", "kind", "work_unit", "completed",
            "completed_segment_sha256", "attrition",
            "exact_decorated_completion_count",
            "exact_root_local_support_word_count", "witness_addresses",
            "frontier",
        }
        data = _strict_object(value, required=required, optional={"result_id"},
                              label="Plan-11 support result")
        _require(data["kind"] == "plan11_j1m8_2b_support_result",
                 "Plan-11 result kind changed")
        _require(type(data["witness_addresses"]) in (list, tuple),
                 "result witness addresses must be an array")
        frontier = (None if data["frontier"] is None
                    else Plan11SupportFrontier.from_data(data["frontier"]))
        try:
            result = cls(
                Plan11WorkUnit.from_data(data["work_unit"]), data["completed"],
                data["completed_segment_sha256"],
                Plan11Attrition.from_data(data["attrition"]),
                data["exact_decorated_completion_count"],
                data["exact_root_local_support_word_count"],
                tuple(Plan11SupportWitnessAddress.from_data(item)
                      for item in data["witness_addresses"]),
                frontier, data["schema_version"],
            )
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan11RecordError):
                raise
            raise Plan11RecordError("Plan-11 result fields are malformed") from exc
        if "result_id" in data:
            _require(data["result_id"] == result.result_id,
                     "Plan-11 result digest changed")
        return result


def verify_plan11_result_association(
    manifest: Plan11Manifest,
    result: Plan11SupportResult,
) -> bool:
    """Replay manifest-facing bindings absent from isolated result decoding."""

    _require(type(manifest) is Plan11Manifest,
             "association requires a Plan-11 manifest")
    _require(type(result) is Plan11SupportResult,
             "association requires a Plan-11 result")
    work = result.work_unit
    _require(work.manifest_id == manifest.manifest_id,
             "result belongs to another Plan-11 manifest")
    _require(work.ordering_sha256 == PLAN11_CORE_ORDERING_SHA256,
             "result uses another six-core ordering")
    _require(work.configuration_sha256
             == manifest.resource_caps.configuration_sha256,
             "result uses another resource configuration")
    _require(work.residual_threshold == manifest.residual_threshold,
             "result uses another residual threshold")
    return True


def _is_complete_root_cover(
    roots: tuple[int, ...],
    covered_raw_root_count: int,
    transport_sha256: str | None,
) -> bool:
    """Recognize only the two exact declared Plan-11 coverage shapes."""

    if covered_raw_root_count != PLAN11_ROOT_COUNT:
        return False
    if roots == tuple(range(PLAN11_ROOT_COUNT)):
        return transport_sha256 is None
    return (
        len(roots) == PLAN11_REPRESENTATIVE_COUNT
        and stable_digest({
            "schema": "plan11_representative_roots_v1",
            "root_ordinals": list(roots),
        }) == PLAN11_REPRESENTATIVE_ROOTS_SHA256
        and transport_sha256 == PLAN11_ROOT_TRANSPORT_SHA256
    )


@dataclass(frozen=True, slots=True)
class Plan11SteeringRecord:
    """One campaign coverage statement and exactly one next-scope decision."""

    manifest_id: str
    coverage_kind: str
    declared_result_ids: tuple[str, ...]
    completed_result_ids: tuple[str, ...]
    frontier_result_ids: tuple[str, ...]
    representative_root_ordinals: tuple[int, ...]
    covered_raw_root_count: int
    transport_sha256: str | None
    aggregate_attrition: Plan11Attrition
    coefficient_witness_universe: tuple[str, ...]
    coefficient_statuses: tuple[Plan11CoefficientStatus, ...]
    coefficient_coverage_complete: bool
    decision: str
    reason: str
    schema_version: int = PLAN11_SCHEMA_VERSION

    def __post_init__(self) -> None:
        _require(type(self.schema_version) is int
                 and self.schema_version == PLAN11_SCHEMA_VERSION,
                 "Plan-11 steering schema changed")
        _digest(self.manifest_id, "steering manifest")
        _require(self.coverage_kind in COVERAGE_KINDS,
                 "unknown Plan-11 coverage kind")
        for values, label in (
            (self.declared_result_ids, "declared result IDs"),
            (self.completed_result_ids, "completed result IDs"),
            (self.frontier_result_ids, "frontier result IDs"),
        ):
            _require(type(values) is tuple, f"{label} must be a tuple")
            _digests(values, label)
        _require(set(self.completed_result_ids).isdisjoint(self.frontier_result_ids)
                 and set(self.completed_result_ids) | set(self.frontier_result_ids)
                 == set(self.declared_result_ids),
                 "completed/frontier results do not partition declared results")
        roots = _ints(self.representative_root_ordinals, "representative roots",
                      upper=PLAN11_ROOT_COUNT, canonical=True)
        _require(len(roots) == len(self.declared_result_ids),
                 "steering needs one declared result per representative root")
        _require(type(self.covered_raw_root_count) is int
                 and 0 <= self.covered_raw_root_count <= PLAN11_ROOT_COUNT,
                 "covered raw-root count is malformed")
        if self.transport_sha256 is not None:
            _digest(self.transport_sha256, "steering transport")
        _require(type(self.aggregate_attrition) is Plan11Attrition,
                 "steering attrition is untyped")
        _require(type(self.coefficient_witness_universe) is tuple,
                 "coefficient witness universe must be a tuple")
        _digests(self.coefficient_witness_universe,
                 "coefficient witness universe")
        _require(
            self.coefficient_witness_universe
            == tuple(sorted(set(self.coefficient_witness_universe))),
            "coefficient witness universe is repeated or noncanonical",
        )
        _require(type(self.coefficient_statuses) is tuple
                 and all(type(item) is Plan11CoefficientStatus
                         for item in self.coefficient_statuses),
                 "coefficient statuses are malformed")
        status_ids = tuple(item.status_id for item in self.coefficient_statuses)
        _require(status_ids == tuple(sorted(set(status_ids))),
                 "coefficient statuses must be canonical and distinct")
        _require(type(self.coefficient_coverage_complete) is bool,
                 "coefficient coverage flag is malformed")
        _require(len(self.coefficient_statuses)
                 <= self.aggregate_attrition.coefficient_attempt_count,
                 "steering contains more statuses than coefficient attempts")
        _require(self.decision in STEERING_DECISIONS,
                 "unknown Plan-11 steering decision")
        _require(type(self.reason) is str and bool(self.reason.strip()),
                 "steering requires a nonempty reason")

        complete = (
            not self.frontier_result_ids
            and _is_complete_root_cover(
                roots, self.covered_raw_root_count, self.transport_sha256,
            )
        )
        _require(
            (self.coverage_kind == "complete_j1m8_2b") == complete,
            "coverage kind is not derived from the exact root cover",
        )
        support_count = self.aggregate_attrition.root_local_support_word_count
        outcomes = tuple(item.outcome for item in self.coefficient_statuses)
        status_witnesses = tuple(sorted(
            item.witness_id for item in self.coefficient_statuses
        ))
        derived_coefficient_complete = (
            roots == tuple(range(PLAN11_ROOT_COUNT))
            and support_count > 0
            and len(self.coefficient_witness_universe) == support_count
            and status_witnesses == self.coefficient_witness_universe
            and len(status_witnesses) == len(set(status_witnesses))
            and all(
                item.outcome == "negative"
                and item.concrete_preimage_scope_complete
                and item.localization_cover_complete
                for item in self.coefficient_statuses
            )
        )
        _require(
            self.coefficient_coverage_complete
            == derived_coefficient_complete,
            "coefficient coverage is not derived from the exact witness universe",
        )
        if self.decision == "verified_rational_two_buffer_hit":
            _require(support_count > 0 and "positive" in outcomes,
                     "rational-hit steering lacks a verified positive")
        elif self.decision == "coefficient_geometry_followup":
            _require(support_count > 0 and "positive" not in outcomes
                     and (not complete
                          or not self.coefficient_coverage_complete
                          or "unknown" in outcomes),
                     "coefficient followup lacks an unresolved rational fiber")
        elif self.decision == "verified_rational_two_buffer_miss":
            _require(complete and support_count > 0
                     and self.coefficient_coverage_complete
                     and bool(outcomes) and set(outcomes) == {"negative"},
                     "rational miss lacks complete all-preimage negative coverage")
        elif self.decision == "pinned_absorption_followup":
            _require(complete and support_count == 0
                     and self.aggregate_attrition.pair_xor_low_band_count > 0
                     and self.aggregate_attrition.pinned_flexible_reachable_count == 0,
                     "absorption steering does not match the first empty gate")
        elif self.decision == "prefer_repeated_port_h8":
            _require(complete and "positive" not in outcomes
                     and (support_count == 0
                          or (self.coefficient_coverage_complete
                              and bool(outcomes)
                              and set(outcomes) == {"negative"})),
                     "repeated-port steering lacks a complete two-buffer miss")
        elif self.decision == "continue_two_buffer_backend":
            _require(bool(self.frontier_result_ids),
                     "backend followup requires an unresolved frontier")
        else:
            _require(self.coverage_kind == "pilot"
                     and "positive" not in outcomes,
                     "continued coverage must remain a nonterminal pilot")

    def _payload(self) -> dict[str, object]:
        return {
            "schema_version": self.schema_version,
            "kind": "plan11_single_steering_record",
            "manifest_id": self.manifest_id,
            "coverage_kind": self.coverage_kind,
            "declared_result_ids": list(self.declared_result_ids),
            "completed_result_ids": list(self.completed_result_ids),
            "frontier_result_ids": list(self.frontier_result_ids),
            "representative_root_ordinals": list(self.representative_root_ordinals),
            "covered_raw_root_count": self.covered_raw_root_count,
            "transport_sha256": self.transport_sha256,
            "aggregate_attrition": self.aggregate_attrition.to_data(),
            "coefficient_witness_universe": list(
                self.coefficient_witness_universe
            ),
            "coefficient_statuses": [item.to_data()
                                     for item in self.coefficient_statuses],
            "coefficient_coverage_complete": self.coefficient_coverage_complete,
            "decision": self.decision,
            "reason": self.reason,
        }

    @property
    def record_id(self) -> str:
        return stable_digest(self._payload())

    def to_data(self) -> dict[str, object]:
        result = self._payload()
        result["record_id"] = self.record_id
        return result

    @classmethod
    def from_data(cls, value: object) -> "Plan11SteeringRecord":
        required = {
            "schema_version", "kind", "manifest_id", "coverage_kind",
            "declared_result_ids", "completed_result_ids",
            "frontier_result_ids", "representative_root_ordinals",
            "covered_raw_root_count", "transport_sha256", "aggregate_attrition",
            "coefficient_witness_universe", "coefficient_statuses",
            "coefficient_coverage_complete",
            "decision", "reason",
        }
        data = _strict_object(value, required=required, optional={"record_id"},
                              label="Plan-11 steering record")
        _require(data["kind"] == "plan11_single_steering_record",
                 "Plan-11 steering kind changed")
        _require(type(data["coefficient_statuses"]) in (list, tuple),
                 "coefficient statuses must be an array")
        try:
            result = cls(
                data["manifest_id"], data["coverage_kind"],
                _digests(data["declared_result_ids"], "declared result IDs"),
                _digests(data["completed_result_ids"], "completed result IDs"),
                _digests(data["frontier_result_ids"], "frontier result IDs"),
                _ints(data["representative_root_ordinals"],
                      "representative roots", upper=PLAN11_ROOT_COUNT,
                      canonical=True),
                data["covered_raw_root_count"], data["transport_sha256"],
                Plan11Attrition.from_data(data["aggregate_attrition"]),
                _digests(data["coefficient_witness_universe"],
                         "coefficient witness universe"),
                tuple(Plan11CoefficientStatus.from_data(item)
                      for item in data["coefficient_statuses"]),
                data["coefficient_coverage_complete"], data["decision"],
                data["reason"], data["schema_version"],
            )
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan11RecordError):
                raise
            raise Plan11RecordError("Plan-11 steering fields are malformed") from exc
        if "record_id" in data:
            _require(data["record_id"] == result.record_id,
                     "Plan-11 steering digest changed")
        return result


__all__ = [
    "ATOMIC_CORE_SEMANTICS", "CAMPAIGN_ATOMIC_BUCKET_SEMANTICS",
    "CAP_REASONS", "COEFFICIENT_OUTCOMES",
    "COEFFICIENT_ROUTES", "CONVOLUTION_RULE", "COVERAGE_KINDS",
    "FLEXIBLE_RULE", "INHERITED_PLAN10_CAMPAIGN_SHA256",
    "INHERITED_PLAN10_CONFIGURATION_SHA256", "INHERITED_PLAN10_MANIFEST_ID",
    "FROZEN_CAMPAIGN_CAPS_DATA", "PAIR_RULE", "PLAN11_COLUMN_COUNT",
    "PLAN11_CAMPAIGN_CONFIGURATION_SHA256", "PLAN11_CORE_ORDERING_SHA256",
    "PLAN11_REPRESENTATIVE_COUNT", "PLAN11_REPRESENTATIVE_ROOTS_SHA256",
    "PLAN11_REPRESENTATIVE_SHARD_SHA256", "PLAN11_ROOT_TRANSPORT_SHA256",
    "PLAN11_FAMILY", "PLAN11_H", "PLAN11_RESIDUAL_THRESHOLD",
    "PLAN11_ROOT_COUNT", "PLAN11_SCHEMA_VERSION", "PLAN11_WEIGHT",
    "REPEATED_PORT_STATUS", "ROOT_ORDER", "SIX_CORE_ORDER",
    "STEERING_DECISIONS", "Plan11Attrition", "Plan11CoefficientStatus",
    "Plan11Manifest", "Plan11RecordError", "Plan11ResourceCaps",
    "Plan11SteeringRecord", "Plan11SupportFrontier", "Plan11SupportResult",
    "Plan11SupportWitnessAddress", "Plan11WorkUnit",
    "verify_plan11_result_association",
]
