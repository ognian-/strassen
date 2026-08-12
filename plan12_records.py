"""Compact records for the streamed Plan-12 precursor campaign.

These records keep literal scientific populations separate from execution
work.  One complete representative root is the durable commit unit; a shard
frontier is simply the first uncommitted index in the frozen 653-leader list.
No partial row, digest, timeout, or cap can become a mathematical miss.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import Iterable

from u3_anchor import anchored_roots
from u3_branch import stable_digest
from u3_j1m6 import problem_from_root
from u3_j1m7_buffers import root_buffer_catalog
from u3_plan10_transport import anchor_root_transports, root_transport_report


PLAN12_SCHEMA_VERSION = 1
PLAN12_FAMILY = "J.1m8-2B"
PLAN12_WEIGHT = 23
PLAN12_H = 8
PLAN12_PRECURSOR_RADIUS = 11
PLAN12_RESIDUAL_THRESHOLD = 18
PLAN12_DISTANCE_BANDS = (1, 3, 5, 7, 9, 11)
PLAN12_ROOT_COUNT = 7_633
PLAN12_REPRESENTATIVE_COUNT = 653
PLAN12_REPEATED_PORT_STATUS = "not_started"
PLAN12_INHERITED_PLAN11_MANIFEST_ID = (
    "e5b254b9b3de4e9367a857844d98d997b45543bf8664424faca454ed5369e2bc"
)
PLAN12_INHERITED_CZ_TOTAL = 14_246_757_470_904_831_744
PLAN12_INHERITED_CZ_SHA256 = (
    "deabe0fa9e65a25122b236b9f7e158ae6fdff4c5fc2bbde66a94cbe7ed6f12ec"
)


class Plan12RecordError(ValueError):
    """A Plan-12 manifest, row, shard, or steering record is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan12RecordError(message)


def _is_digest(value: object) -> bool:
    return (
        type(value) is str
        and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def representative_ordinals() -> tuple[int, ...]:
    leaders = tuple(sorted({
        transport.representative_ordinal
        for transport in anchor_root_transports()
    }))
    _require(len(leaders) == PLAN12_REPRESENTATIVE_COUNT,
             "fixed-anchor representative census changed")
    return leaders


PLAN12_REPRESENTATIVE_SHA256 = stable_digest({
    "schema": "plan12_streamed_representative_order_v1",
    "leaders": list(representative_ordinals()),
})

PLAN12_DOCUMENTED_ROWS_SHA256 = (
    "ace2e407ca96de1e93e7f8aeeaefd4028cc924643f1be759899ce5fd35f93ee4"
)
PLAN12_DOCUMENTED_AGGREGATES = tuple(sorted({
    "GF2_support_word_count": 0,
    "candidate_pair_count": 0,
    "coefficient_negative_count": 0,
    "coefficient_positive_count": 0,
    "coefficient_unknown_count": 0,
    "completed_root_count": 653,
    "core_transitions": 14_109_622_642,
    "flexible_reachable_count": 0,
    "frontier_root_count": 0,
    "index_query_count": 23_071_104,
    "pair_xor_aligned_count": 0,
    "permanent_pruned_core_count": 223_376_271_968,
    "processed_core_count": 223_387_817_112,
    "radius11_concrete_incidence_count": 0,
    "radius11_shadow_buffer_incidence_count": 0,
    "retained_core_count": 11_545_144,
    "row_count": 653,
    "shadow_count": 11_535_552,
    "source_bucket_count": 11_535_552,
    "support_replay_count": 0,
    "total_core_count": 223_387_817_112,
    "visited_leaf_count": 11_545_144,
}.items()))
PLAN12_DOCUMENTED_MINIMUM_HISTOGRAM = (
    (None, 3), (13, 630), (17, 20),
)


def _documented_complete_coverage_sha256(transport_sha256: str) -> str:
    """Rebuild the exact complete-coverage projection from live transport."""

    return stable_digest({
        "kind": "plan12_complete_coverage",
        "representative_count": PLAN12_REPRESENTATIVE_COUNT,
        "required_representative_count": PLAN12_REPRESENTATIVE_COUNT,
        "covered_raw_root_count": PLAN12_ROOT_COUNT,
        "required_raw_root_count": PLAN12_ROOT_COUNT,
        "representative_sha256": PLAN12_REPRESENTATIVE_SHA256,
        "transport_sha256": transport_sha256,
        "complete": True,
        "execution_counters_transported": False,
        "partial_intervals_transported": False,
    })


@dataclass(frozen=True, slots=True)
class Plan12ResourceCaps:
    maximum_completed_roots: int = PLAN12_REPRESENTATIVE_COUNT
    maximum_core_transitions: int = 100_000_000_000
    maximum_index_queries: int = 100_000_000
    maximum_precursor_incidences: int = 1_000_000_000
    maximum_candidate_pairs: int = 1_000_000_000
    maximum_support_words: int = 1_000_000_000
    maximum_coefficient_attempts: int = 1_000_000

    def __post_init__(self) -> None:
        _require(
            all(type(value) is int and value > 0 for value in (
                self.maximum_completed_roots,
                self.maximum_core_transitions,
                self.maximum_index_queries,
                self.maximum_precursor_incidences,
                self.maximum_candidate_pairs,
                self.maximum_support_words,
                self.maximum_coefficient_attempts,
            )),
            "Plan-12 resource caps must be positive integers",
        )

    @property
    def configuration_sha256(self) -> str:
        return stable_digest({
            "schema": "plan12_resource_caps_v1",
            **self.to_data(),
        })

    def to_data(self) -> dict[str, int]:
        return {
            "maximum_completed_roots": self.maximum_completed_roots,
            "maximum_core_transitions": self.maximum_core_transitions,
            "maximum_index_queries": self.maximum_index_queries,
            "maximum_precursor_incidences": self.maximum_precursor_incidences,
            "maximum_candidate_pairs": self.maximum_candidate_pairs,
            "maximum_support_words": self.maximum_support_words,
            "maximum_coefficient_attempts": self.maximum_coefficient_attempts,
        }

    @classmethod
    def from_data(cls, value: object) -> "Plan12ResourceCaps":
        _require(type(value) is dict and set(value) == set(cls().to_data()),
                 "Plan-12 cap payload has missing or extra fields")
        try:
            return cls(**value)  # type: ignore[arg-type]
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan12RecordError):
                raise
            raise Plan12RecordError("Plan-12 cap payload is malformed") from exc


@dataclass(frozen=True, slots=True)
class Plan12Manifest:
    resource_caps: Plan12ResourceCaps = Plan12ResourceCaps()
    schema_version: int = PLAN12_SCHEMA_VERSION
    family: str = PLAN12_FAMILY
    weight: int = PLAN12_WEIGHT
    h: int = PLAN12_H
    precursor_radius: int = PLAN12_PRECURSOR_RADIUS
    residual_threshold: int = PLAN12_RESIDUAL_THRESHOLD
    root_count: int = PLAN12_ROOT_COUNT
    representative_count: int = PLAN12_REPRESENTATIVE_COUNT
    representative_sha256: str = PLAN12_REPRESENTATIVE_SHA256
    inherited_plan11_manifest_id: str = PLAN12_INHERITED_PLAN11_MANIFEST_ID
    repeated_port_status: str = PLAN12_REPEATED_PORT_STATUS

    def __post_init__(self) -> None:
        _require(
            type(self.resource_caps) is Plan12ResourceCaps
            and self.schema_version == PLAN12_SCHEMA_VERSION
            and self.family == PLAN12_FAMILY
            and self.weight == PLAN12_WEIGHT
            and self.h == PLAN12_H
            and self.precursor_radius == PLAN12_PRECURSOR_RADIUS
            and self.residual_threshold == PLAN12_RESIDUAL_THRESHOLD
            and self.root_count == PLAN12_ROOT_COUNT
            and self.representative_count == PLAN12_REPRESENTATIVE_COUNT
            and self.representative_sha256 == PLAN12_REPRESENTATIVE_SHA256
            and self.inherited_plan11_manifest_id
            == PLAN12_INHERITED_PLAN11_MANIFEST_ID
            and self.repeated_port_status == "not_started",
            "Plan-12 manifest changed its declared family or theorem",
        )

    @property
    def manifest_id(self) -> str:
        return stable_digest(self.to_data())

    def to_data(self) -> dict[str, object]:
        return {
            "schema_version": self.schema_version,
            "family": self.family,
            "weight": self.weight,
            "h": self.h,
            "precursor_radius": self.precursor_radius,
            "residual_threshold": self.residual_threshold,
            "overlap_rule": "ceil((residual_weight+buffer_size-11)/2)",
            "two_sided_rule": "both_zero_port_buffers_have_precursor_weight_at_most_11",
            "shadow_key": "root_used_goals_full_rho_residual_weight",
            "root_count": self.root_count,
            "representative_count": self.representative_count,
            "representative_sha256": self.representative_sha256,
            "inherited_plan11_manifest_id": self.inherited_plan11_manifest_id,
            "inherited_C_times_Z_augmentation": PLAN12_INHERITED_CZ_TOTAL,
            "inherited_C_times_Z_sha256": PLAN12_INHERITED_CZ_SHA256,
            "campaign_commit_unit": "one_complete_representative_root",
            "transport_scope": "complete_mathematical_state_only",
            "repeated_port_status": self.repeated_port_status,
            "resource_caps": self.resource_caps.to_data(),
        }

    @classmethod
    def from_data(cls, value: object) -> "Plan12Manifest":
        _require(type(value) is dict, "Plan-12 manifest payload is not an object")
        expected = cls()
        _require(set(value) == set(expected.to_data()),
                 "Plan-12 manifest has missing or extra fields")
        caps = Plan12ResourceCaps.from_data(value["resource_caps"])
        candidate = cls(
            caps,
            value["schema_version"], value["family"], value["weight"],
            value["h"], value["precursor_radius"],
            value["residual_threshold"], value["root_count"],
            value["representative_count"], value["representative_sha256"],
            value["inherited_plan11_manifest_id"],
            value["repeated_port_status"],
        )
        _require(candidate.to_data() == value,
                 "Plan-12 manifest formula or fixed payload changed")
        return candidate


@dataclass(frozen=True, slots=True)
class Plan12MinimumWitness:
    core_ordinal: int
    core_columns: tuple[int, ...]
    used_goals: tuple[int, ...]
    rho_mask: int
    buffer_goal: int
    buffer_column: int
    buffer_mask: int
    distance: int
    witness_sha256: str

    def __post_init__(self) -> None:
        _require(
            type(self.core_ordinal) is int
            and self.core_ordinal >= 0
            and type(self.core_columns) is tuple
            and len(self.core_columns) == len(set(self.core_columns)) == 6
            and all(type(column) is int and 0 <= column < 91_125
                    for column in self.core_columns)
            and type(self.used_goals) is tuple
            and self.used_goals == tuple(sorted(set(self.used_goals)))
            and len(self.used_goals) == 6
            and all(type(goal) is int and 0 <= goal < 729
                    for goal in self.used_goals)
            and type(self.rho_mask) is int
            and 0 <= self.rho_mask < (1 << 729)
            and type(self.buffer_goal) is int
            and 0 <= self.buffer_goal < 729
            and self.buffer_goal not in self.used_goals
            and type(self.buffer_column) is int
            and 0 <= self.buffer_column < 91_125
            and self.buffer_column not in self.core_columns
            and type(self.buffer_mask) is int
            and 0 < self.buffer_mask < (1 << 729)
            and self.buffer_mask.bit_count() in (3, 7)
            and type(self.distance) is int
            and self.distance == (self.rho_mask ^ self.buffer_mask).bit_count()
            and self.distance > 0
            and self.distance % 2 == 1
            and _is_digest(self.witness_sha256),
            "Plan-12 minimum witness is malformed",
        )

    def to_data(self) -> list[object]:
        return [
            self.core_ordinal, list(self.core_columns), list(self.used_goals),
            hex(self.rho_mask), self.buffer_goal, self.buffer_column,
            hex(self.buffer_mask), self.distance, self.witness_sha256,
        ]

    @classmethod
    def from_data(cls, value: object) -> "Plan12MinimumWitness":
        _require(type(value) in (list, tuple) and len(value) == 9,
                 "minimum-witness payload has the wrong width")
        try:
            return cls(
                value[0], tuple(value[1]), tuple(value[2]),
                int(value[3], 16), value[4], value[5], int(value[6], 16),
                value[7], value[8],
            )
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan12RecordError):
                raise
            raise Plan12RecordError("minimum-witness payload is malformed") from exc


ROOT_ROW_FIELDS = (
    "root_ordinal", "root_sha256", "problem_sha256", "catalog_sha256",
    "census_sha256", "precursor_report_sha256", "total_core_count",
    "processed_core_count", "permanent_pruned_core_count",
    "visited_leaf_count", "retained_core_count", "source_bucket_count",
    "shadow_count", "residual_weight_histogram", "weight_nu_c_histogram",
    "radius11_enumerator", "radius11_shadow_buffer_incidence_count",
    "radius11_concrete_incidence_count", "distance_histogram",
    "overlap_histogram", "threshold18_minimum_distance", "minimum_witness",
    "candidate_pair_count", "pair_xor_aligned_count",
    "flexible_reachable_count", "GF2_support_word_count",
    "support_replay_count", "coefficient_positive_count",
    "coefficient_negative_count", "coefficient_unknown_count",
    "downstream_complete", "core_transitions", "index_query_count",
)


@dataclass(frozen=True, slots=True)
class Plan12RootRow:
    """One complete representative-root mathematical result."""

    root_ordinal: int
    root_sha256: str
    problem_sha256: str
    catalog_sha256: str
    census_sha256: str
    precursor_report_sha256: str
    total_core_count: int
    processed_core_count: int
    permanent_pruned_core_count: int
    visited_leaf_count: int
    retained_core_count: int
    source_bucket_count: int
    shadow_count: int
    residual_weight_histogram: tuple[tuple[int, int], ...]
    weight_nu_c_histogram: tuple[tuple[int, int, int], ...]
    radius11_enumerator: tuple[int, int, int, int, int, int]
    radius11_shadow_buffer_incidence_count: int
    radius11_concrete_incidence_count: int
    distance_histogram: tuple[tuple[int, int, int], ...]
    overlap_histogram: tuple[tuple[int, int, int, int, int, int], ...]
    threshold18_minimum_distance: int | None
    minimum_witness: Plan12MinimumWitness | None
    candidate_pair_count: int
    pair_xor_aligned_count: int
    flexible_reachable_count: int
    GF2_support_word_count: int
    support_replay_count: int
    coefficient_positive_count: int
    coefficient_negative_count: int
    coefficient_unknown_count: int
    downstream_complete: bool
    core_transitions: int
    index_query_count: int

    def __post_init__(self) -> None:
        roots = anchored_roots()
        problem = problem_from_root(roots[self.root_ordinal]) if (
            type(self.root_ordinal) is int
            and 0 <= self.root_ordinal < len(roots)
        ) else None
        catalog = root_buffer_catalog(self.root_ordinal) if problem is not None else None
        _require(
            type(self.root_ordinal) is int
            and 0 <= self.root_ordinal < len(roots)
            and self.root_sha256 == roots[self.root_ordinal].root_sha256
            and self.problem_sha256 == problem.problem_sha256
            and self.catalog_sha256 == catalog.literal_catalog_sha256
            and all(_is_digest(value) for value in (
                self.problem_sha256, self.catalog_sha256,
                self.census_sha256, self.precursor_report_sha256,
            )),
            "Plan-12 root row identity is foreign or malformed",
        )
        counters = (
            self.total_core_count, self.processed_core_count,
            self.permanent_pruned_core_count, self.visited_leaf_count,
            self.retained_core_count, self.source_bucket_count,
            self.shadow_count, self.radius11_shadow_buffer_incidence_count,
            self.radius11_concrete_incidence_count, self.candidate_pair_count,
            self.pair_xor_aligned_count, self.flexible_reachable_count,
            self.GF2_support_word_count, self.support_replay_count,
            self.coefficient_positive_count, self.coefficient_negative_count,
            self.coefficient_unknown_count, self.core_transitions,
            self.index_query_count,
        )
        _require(all(type(value) is int and value >= 0 for value in counters),
                 "Plan-12 root row contains a malformed counter")
        _require(
            self.processed_core_count == self.total_core_count
            and self.visited_leaf_count + self.permanent_pruned_core_count
            == self.processed_core_count
            and self.retained_core_count
            == sum(count for _, count in self.residual_weight_histogram)
            == sum(count for _, _, count in self.weight_nu_c_histogram)
            and self.retained_core_count <= self.visited_leaf_count
            and self.shadow_count <= self.source_bucket_count
            <= self.retained_core_count,
            "Plan-12 root core ledger does not close",
        )
        _require(
            type(self.residual_weight_histogram) is tuple
            and all(
                type(row) is tuple and len(row) == 2
                and type(row[0]) is int and row[0] in (8, 10, 12, 14, 16, 18)
                and type(row[1]) is int and row[1] > 0
                for row in self.residual_weight_histogram
            )
            and len({row[0] for row in self.residual_weight_histogram})
            == len(self.residual_weight_histogram)
            and type(self.weight_nu_c_histogram) is tuple
            and all(
                type(row) is tuple and len(row) == 3
                and type(row[0]) is int and row[0] in (8, 10, 12, 14, 16, 18)
                and type(row[1]) is int and 0 <= row[1] <= 6
                and type(row[2]) is int and row[2] > 0
                for row in self.weight_nu_c_histogram
            )
            and len({row[:2] for row in self.weight_nu_c_histogram})
            == len(self.weight_nu_c_histogram),
            "Plan-12 threshold histograms are malformed",
        )
        projected_nu = Counter()
        for weight, _, count in self.weight_nu_c_histogram:
            projected_nu[weight] += count
        _require(
            tuple(sorted(projected_nu.items()))
            == self.residual_weight_histogram,
            "Plan-12 weight/nu histogram does not project to the weight census",
        )
        _require(
            self.residual_weight_histogram
            == tuple(sorted(self.residual_weight_histogram))
            and self.weight_nu_c_histogram
            == tuple(sorted(self.weight_nu_c_histogram))
            and len(self.radius11_enumerator) == 6
            and all(type(value) is int and value >= 0
                    for value in self.radius11_enumerator)
            and sum(self.radius11_enumerator)
            == self.radius11_concrete_incidence_count
            and self.distance_histogram == tuple(sorted(self.distance_histogram))
            and self.overlap_histogram == tuple(sorted(self.overlap_histogram)),
            "Plan-12 root histogram or radius enumerator is malformed",
        )
        _require(
            all(
                type(row) is tuple and len(row) == 3
                and type(row[0]) is int and row[0] > 0 and row[0] % 2 == 1
                and type(row[1]) is int and row[1] > 0
                and type(row[2]) is int and row[2] >= row[1]
                for row in self.distance_histogram
            )
            and len({row[0] for row in self.distance_histogram})
            == len(self.distance_histogram)
            and all(
                type(row) is tuple and len(row) == 6
                and type(row[0]) is int and row[0] in (8, 10, 12, 14, 16, 18)
                and type(row[1]) is int and row[1] in (3, 7)
                and type(row[2]) is int
                and 0 <= row[2] <= min(row[0], row[1])
                and type(row[3]) is int
                and row[3] == row[0] + row[1] - 2 * row[2]
                and type(row[4]) is int and row[4] > 0
                and type(row[5]) is int and row[5] >= row[4]
                for row in self.overlap_histogram
            )
            and len({row[:4] for row in self.overlap_histogram})
            == len(self.overlap_histogram),
            "Plan-12 distance/overlap histogram row is malformed",
        )
        projected_overlap = Counter()
        projected_overlap_concrete = Counter()
        for _, _, _, distance, geometry, concrete in self.overlap_histogram:
            projected_overlap[distance] += geometry
            projected_overlap_concrete[distance] += concrete
        distance_geometry = Counter({distance: geometry for
                                     distance, geometry, _ in
                                     self.distance_histogram})
        distance_concrete = Counter({distance: concrete for
                                     distance, _, concrete in
                                     self.distance_histogram})
        _require(
            projected_overlap == distance_geometry
            and projected_overlap_concrete == distance_concrete
            and self.radius11_enumerator
            == tuple(distance_concrete[distance]
                     for distance in PLAN12_DISTANCE_BANDS)
            and self.radius11_shadow_buffer_incidence_count
            == sum(distance_geometry[distance]
                   for distance in PLAN12_DISTANCE_BANDS)
            and self.radius11_shadow_buffer_incidence_count
            <= self.radius11_concrete_incidence_count,
            "Plan-12 diagnostic histograms do not project to the radius ledger",
        )
        _require(
            self.index_query_count == 2 * self.shadow_count
            and (self.shadow_count == 0) == (not self.distance_histogram),
            "Plan-12 index work does not match the shadow census",
        )
        _require(
            self.pair_xor_aligned_count <= self.candidate_pair_count
            and self.flexible_reachable_count <= self.pair_xor_aligned_count
            and (self.flexible_reachable_count != 0
                 or self.GF2_support_word_count == 0)
            and self.support_replay_count <= self.GF2_support_word_count
            and (self.GF2_support_word_count == 0)
            == (self.support_replay_count == 0)
            and self.coefficient_positive_count
            + self.coefficient_negative_count
            + self.coefficient_unknown_count
            <= self.GF2_support_word_count
            and type(self.downstream_complete) is bool,
            "Plan-12 downstream attrition ledger is inconsistent",
        )
        if self.radius11_concrete_incidence_count == 0:
            _require(
                self.candidate_pair_count == self.pair_xor_aligned_count
                == self.flexible_reachable_count
                == self.GF2_support_word_count
                == self.support_replay_count == 0
                and self.downstream_complete,
                "empty precursor row did not close downstream by theorem",
            )
        if self.threshold18_minimum_distance is None:
            _require(self.retained_core_count == 0 and self.minimum_witness is None,
                     "empty root row contains a threshold witness")
        else:
            _require(
                type(self.minimum_witness) is Plan12MinimumWitness
                and self.minimum_witness.distance
                == self.threshold18_minimum_distance,
                "root minimum and witness disagree",
            )
            _require(
                bool(self.distance_histogram)
                and self.threshold18_minimum_distance
                == self.distance_histogram[0][0]
                and self.minimum_witness.core_ordinal < self.total_core_count
                and self.minimum_witness.rho_mask.bit_count()
                in dict(self.residual_weight_histogram),
                "root minimum is not attained in its diagnostic census",
            )

    @property
    def row_sha256(self) -> str:
        return stable_digest({
            "schema": "plan12_compact_root_row_v1",
            "fields": list(ROOT_ROW_FIELDS),
            "row": self.to_data(),
        })

    @property
    def precursor_empty(self) -> bool:
        return self.radius11_concrete_incidence_count == 0

    @property
    def GF2_complete(self) -> bool:
        return self.downstream_complete

    def to_data(self) -> list[object]:
        values = []
        for field in ROOT_ROW_FIELDS:
            value = getattr(self, field)
            if field in {
                "residual_weight_histogram", "weight_nu_c_histogram",
                "distance_histogram", "overlap_histogram",
                "radius11_enumerator",
            }:
                value = [list(row) if isinstance(row, tuple) else row
                         for row in value]
            elif field == "minimum_witness":
                value = None if value is None else value.to_data()
            values.append(value)
        return values

    @classmethod
    def from_data(cls, value: object) -> "Plan12RootRow":
        _require(type(value) in (list, tuple) and len(value) == len(ROOT_ROW_FIELDS),
                 "Plan-12 root row payload has the wrong width")
        rows = dict(zip(ROOT_ROW_FIELDS, value))
        try:
            for field in (
                "residual_weight_histogram", "weight_nu_c_histogram",
                "radius11_enumerator", "distance_histogram", "overlap_histogram",
            ):
                _require(type(rows[field]) in (list, tuple),
                         f"Plan-12 root row {field} is not an array")
                rows[field] = tuple(
                    tuple(item) if isinstance(item, (list, tuple)) else item
                    for item in rows[field]
                )
            rows["minimum_witness"] = (
                None if rows["minimum_witness"] is None
                else Plan12MinimumWitness.from_data(rows["minimum_witness"])
            )
            return cls(**rows)  # type: ignore[arg-type]
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan12RecordError):
                raise
            raise Plan12RecordError("Plan-12 root row is malformed") from exc


@dataclass(frozen=True, slots=True)
class Plan12DocumentedCampaign:
    """Compact terminal evidence from a complete literal campaign.

    The full 653 rows remain regenerable.  This sidecar binds their ordered
    digest and exact aggregate ledger so read-only status never relaunches
    the producer or pretends that digest text is itself a witness.
    """

    manifest_id: str
    configuration_sha256: str
    representative_sha256: str
    rows_sha256: str
    aggregates: tuple[tuple[str, int], ...]
    threshold18_minimum_histogram: tuple[tuple[int | None, int], ...]
    representatives_with_literal_distance13_witness: int
    coverage_sha256: str
    transport_sha256: str
    covered_raw_root_count: int
    global_precursor_lower_bound: int
    global_precursor_exact_minimum: int
    steering_decision: str

    def __post_init__(self) -> None:
        expected_keys = {
            "row_count", "completed_root_count", "frontier_root_count",
            "total_core_count", "processed_core_count",
            "permanent_pruned_core_count", "visited_leaf_count",
            "retained_core_count", "source_bucket_count", "shadow_count",
            "radius11_shadow_buffer_incidence_count",
            "radius11_concrete_incidence_count", "candidate_pair_count",
            "pair_xor_aligned_count", "flexible_reachable_count",
            "GF2_support_word_count", "support_replay_count",
            "coefficient_positive_count", "coefficient_negative_count",
            "coefficient_unknown_count", "core_transitions",
            "index_query_count",
        }
        aggregate = dict(self.aggregates)
        _require(
            self.manifest_id == Plan12Manifest().manifest_id
            and self.configuration_sha256
            == Plan12ResourceCaps().configuration_sha256
            and self.representative_sha256 == PLAN12_REPRESENTATIVE_SHA256
            and self.rows_sha256 == PLAN12_DOCUMENTED_ROWS_SHA256
            and self.aggregates == PLAN12_DOCUMENTED_AGGREGATES
            and set(aggregate) == expected_keys
            and all(type(value) is int and value >= 0
                    for value in aggregate.values())
            and aggregate["row_count"] == aggregate["completed_root_count"]
            == PLAN12_REPRESENTATIVE_COUNT
            and aggregate["frontier_root_count"] == 0
            and aggregate["processed_core_count"]
            == aggregate["total_core_count"]
            and aggregate["visited_leaf_count"]
            + aggregate["permanent_pruned_core_count"]
            == aggregate["processed_core_count"]
            and aggregate["radius11_concrete_incidence_count"] == 0
            and aggregate["radius11_shadow_buffer_incidence_count"] == 0
            and aggregate["candidate_pair_count"]
            == aggregate["pair_xor_aligned_count"]
            == aggregate["flexible_reachable_count"]
            == aggregate["GF2_support_word_count"]
            == aggregate["support_replay_count"]
            == aggregate["coefficient_positive_count"]
            == aggregate["coefficient_negative_count"]
            == aggregate["coefficient_unknown_count"] == 0
            and self.threshold18_minimum_histogram
            == PLAN12_DOCUMENTED_MINIMUM_HISTOGRAM
            and all(
                (distance is None
                 or (type(distance) is int and distance >= 13
                     and distance % 2 == 1))
                and type(count) is int and count > 0
                for distance, count in self.threshold18_minimum_histogram
            )
            and sum(count for _, count in self.threshold18_minimum_histogram)
            == PLAN12_REPRESENTATIVE_COUNT
            and type(self.representatives_with_literal_distance13_witness)
            is int
            and self.representatives_with_literal_distance13_witness == 630
            and self.transport_sha256
            == root_transport_report()["transport_sha256"]
            and self.coverage_sha256
            == _documented_complete_coverage_sha256(self.transport_sha256)
            and self.covered_raw_root_count == PLAN12_ROOT_COUNT
            and self.global_precursor_lower_bound
            == self.global_precursor_exact_minimum == 13
            and self.steering_decision == "plan13_repeated_port_h8",
            "documented Plan-12 campaign is incomplete or inconsistent",
        )

    @property
    def sidecar_sha256(self) -> str:
        return stable_digest(self.to_data())

    def to_data(self) -> dict[str, object]:
        return {
            "schema": "plan12_documented_complete_campaign_v1",
            "manifest_id": self.manifest_id,
            "configuration_sha256": self.configuration_sha256,
            "representative_sha256": self.representative_sha256,
            "rows_sha256": self.rows_sha256,
            "aggregates": dict(self.aggregates),
            "threshold18_minimum_histogram": [
                [distance, count]
                for distance, count in self.threshold18_minimum_histogram
            ],
            "representatives_with_literal_distance13_witness": (
                self.representatives_with_literal_distance13_witness
            ),
            "coverage_sha256": self.coverage_sha256,
            "transport_sha256": self.transport_sha256,
            "covered_raw_root_count": self.covered_raw_root_count,
            "global_precursor_lower_bound": self.global_precursor_lower_bound,
            "global_precursor_exact_minimum": self.global_precursor_exact_minimum,
            "steering_decision": self.steering_decision,
            "execution_counters_transported": False,
            "full_rows_regenerable_not_embedded": True,
            "repeated_port_h8_started": False,
        }

    @classmethod
    def from_data(cls, value: object) -> "Plan12DocumentedCampaign":
        expected = {
            "schema", "manifest_id", "configuration_sha256",
            "representative_sha256", "rows_sha256", "aggregates",
            "threshold18_minimum_histogram",
            "representatives_with_literal_distance13_witness",
            "coverage_sha256", "transport_sha256",
            "covered_raw_root_count", "global_precursor_lower_bound",
            "global_precursor_exact_minimum", "steering_decision",
            "execution_counters_transported",
            "full_rows_regenerable_not_embedded", "repeated_port_h8_started",
        }
        _require(
            type(value) is dict and set(value) == expected
            and value["schema"] == "plan12_documented_complete_campaign_v1"
            and value["execution_counters_transported"] is False
            and value["full_rows_regenerable_not_embedded"] is True
            and value["repeated_port_h8_started"] is False
            and type(value["aggregates"]) is dict
            and type(value["threshold18_minimum_histogram"]) in (list, tuple),
            "documented Plan-12 campaign payload changed its schema",
        )
        try:
            return cls(
                value["manifest_id"], value["configuration_sha256"],
                value["representative_sha256"], value["rows_sha256"],
                tuple(sorted(value["aggregates"].items())),
                tuple(tuple(row) for row in
                      value["threshold18_minimum_histogram"]),
                value["representatives_with_literal_distance13_witness"],
                value["coverage_sha256"], value["transport_sha256"],
                value["covered_raw_root_count"],
                value["global_precursor_lower_bound"],
                value["global_precursor_exact_minimum"],
                value["steering_decision"],
            )
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan12RecordError):
                raise
            raise Plan12RecordError(
                "documented Plan-12 campaign payload is malformed"
            ) from exc


DOCUMENTED_PLAN12_CAMPAIGN = Plan12DocumentedCampaign(
    manifest_id=(
        "3d9d4bc28687e30ba2c98bc719e006364891fb3e2ba27a9f177951f6172cbef6"
    ),
    configuration_sha256=(
        "5c10a6afcb6e582071aa227dbe7102932fd9848221c988bcdb204aa4aea53c80"
    ),
    representative_sha256=PLAN12_REPRESENTATIVE_SHA256,
    rows_sha256=PLAN12_DOCUMENTED_ROWS_SHA256,
    aggregates=PLAN12_DOCUMENTED_AGGREGATES,
    threshold18_minimum_histogram=PLAN12_DOCUMENTED_MINIMUM_HISTOGRAM,
    representatives_with_literal_distance13_witness=630,
    coverage_sha256=(
        "7a4405f0de2219ac7e8abe935dab862b5001bf4e833a86d84f8030db35acc737"
    ),
    transport_sha256=(
        "8d5d900897a19a9569af66e24ef6efee97af04065fad859da4b8da4529b75ee0"
    ),
    covered_raw_root_count=PLAN12_ROOT_COUNT,
    global_precursor_lower_bound=13,
    global_precursor_exact_minimum=13,
    steering_decision="plan13_repeated_port_h8",
)


@dataclass(frozen=True, slots=True)
class Plan12CampaignFrontier:
    leader_start: int
    leader_stop: int
    next_leader_index: int
    completed_rows_sha256: str
    configuration_sha256: str

    def __post_init__(self) -> None:
        _require(
            type(self.leader_start) is int
            and type(self.leader_stop) is int
            and type(self.next_leader_index) is int
            and 0 <= self.leader_start <= self.next_leader_index
            < self.leader_stop <= PLAN12_REPRESENTATIVE_COUNT
            and _is_digest(self.completed_rows_sha256)
            and _is_digest(self.configuration_sha256),
            "Plan-12 campaign frontier is malformed",
        )

    def to_data(self) -> dict[str, object]:
        payload = {
            "leader_interval": [self.leader_start, self.leader_stop],
            "next_leader_index": self.next_leader_index,
            "completed_rows_sha256": self.completed_rows_sha256,
            "configuration_sha256": self.configuration_sha256,
        }
        payload["frontier_sha256"] = stable_digest(payload)
        return payload

    @classmethod
    def from_data(cls, value: object) -> "Plan12CampaignFrontier":
        _require(type(value) is dict and set(value) == {
            "leader_interval", "next_leader_index", "completed_rows_sha256",
            "configuration_sha256", "frontier_sha256",
        }, "Plan-12 frontier payload has missing or extra fields")
        interval = value["leader_interval"]
        _require(type(interval) in (list, tuple) and len(interval) == 2,
                 "Plan-12 frontier interval is malformed")
        payload = dict(value)
        claimed = payload.pop("frontier_sha256")
        _require(_is_digest(claimed) and claimed == stable_digest(payload),
                 "Plan-12 frontier digest changed")
        try:
            return cls(
                interval[0], interval[1], value["next_leader_index"],
                value["completed_rows_sha256"],
                value["configuration_sha256"],
            )
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan12RecordError):
                raise
            raise Plan12RecordError("Plan-12 frontier is malformed") from exc


@dataclass(frozen=True, slots=True)
class Plan12CampaignShard:
    """A committed prefix of one half-open leader-index interval."""

    leader_start: int
    leader_stop: int
    rows: tuple[Plan12RootRow, ...]
    caps: Plan12ResourceCaps = Plan12ResourceCaps()

    def __post_init__(self) -> None:
        _require(
            type(self.leader_start) is int
            and type(self.leader_stop) is int
            and 0 <= self.leader_start < self.leader_stop
            <= PLAN12_REPRESENTATIVE_COUNT
            and type(self.rows) is tuple
            and all(type(row) is Plan12RootRow for row in self.rows)
            and len(self.rows) <= self.leader_stop - self.leader_start
            and type(self.caps) is Plan12ResourceCaps,
            "Plan-12 campaign shard interval or rows are malformed",
        )
        expected = representative_ordinals()[
            self.leader_start:self.leader_start + len(self.rows)
        ]
        _require(tuple(row.root_ordinal for row in self.rows) == expected,
                 "Plan-12 shard rows are gapped, reordered, or nonleaders")
        _require(all(
            row.core_transitions <= self.caps.maximum_core_transitions
            and row.index_query_count <= self.caps.maximum_index_queries
            and row.radius11_concrete_incidence_count
            <= self.caps.maximum_precursor_incidences
            and row.candidate_pair_count <= self.caps.maximum_candidate_pairs
            and row.GF2_support_word_count <= self.caps.maximum_support_words
            and (row.coefficient_positive_count
                 + row.coefficient_negative_count
                 + row.coefficient_unknown_count)
            <= self.caps.maximum_coefficient_attempts
            for row in self.rows
        ), "Plan-12 shard row exceeds its bound cap profile")

    @property
    def complete(self) -> bool:
        return len(self.rows) == self.leader_stop - self.leader_start

    @property
    def next_leader_index(self) -> int:
        return self.leader_start + len(self.rows)

    @property
    def rows_sha256(self) -> str:
        return stable_digest({
            "schema": "plan12_campaign_rows_v1",
            "configuration_sha256": self.caps.configuration_sha256,
            "leader_interval": [self.leader_start, self.leader_stop],
            "rows": [row.to_data() for row in self.rows],
        })

    @property
    def frontier(self) -> Plan12CampaignFrontier | None:
        if self.complete:
            return None
        return Plan12CampaignFrontier(
            self.leader_start, self.leader_stop, self.next_leader_index,
            self.rows_sha256, self.caps.configuration_sha256,
        )

    @property
    def aggregates(self) -> dict[str, int]:
        fields = (
            "total_core_count", "processed_core_count",
            "permanent_pruned_core_count", "visited_leaf_count",
            "retained_core_count", "source_bucket_count", "shadow_count",
            "radius11_shadow_buffer_incidence_count",
            "radius11_concrete_incidence_count", "candidate_pair_count",
            "pair_xor_aligned_count", "flexible_reachable_count",
            "GF2_support_word_count", "support_replay_count",
            "coefficient_positive_count", "coefficient_negative_count",
            "coefficient_unknown_count", "core_transitions",
            "index_query_count",
        )
        return {
            "row_count": len(self.rows),
            "completed_root_count": len(self.rows),
            "frontier_root_count": int(not self.complete),
            **{field: sum(getattr(row, field) for row in self.rows)
               for field in fields},
        }

    def to_data(self) -> dict[str, object]:
        payload: dict[str, object] = {
            "schema": "plan12_campaign_shard_v1",
            "leader_interval": [self.leader_start, self.leader_stop],
            "caps": self.caps.to_data(),
            "configuration_sha256": self.caps.configuration_sha256,
            "row_fields": list(ROOT_ROW_FIELDS),
            "rows": [row.to_data() for row in self.rows],
            "rows_sha256": self.rows_sha256,
            "aggregates": self.aggregates,
            "complete": self.complete,
            "frontier": None if self.frontier is None else self.frontier.to_data(),
            "partial_rows_count_as_misses": False,
            "execution_counters_transportable": False,
        }
        payload["shard_sha256"] = stable_digest(payload)
        return payload

    @classmethod
    def from_data(cls, value: object) -> "Plan12CampaignShard":
        _require(type(value) is dict, "Plan-12 shard payload is not an object")
        required = {
            "schema", "leader_interval", "caps", "configuration_sha256",
            "row_fields", "rows", "rows_sha256", "aggregates", "complete",
            "frontier", "partial_rows_count_as_misses",
            "execution_counters_transportable", "shard_sha256",
        }
        _require(set(value) == required
                 and value["schema"] == "plan12_campaign_shard_v1"
                 and value["partial_rows_count_as_misses"] is False
                 and value["execution_counters_transportable"] is False
                 and type(value["row_fields"]) in (list, tuple)
                 and tuple(value["row_fields"]) == ROOT_ROW_FIELDS
                 and type(value["rows"]) in (list, tuple),
                 "Plan-12 shard schema or authority boundary changed")
        interval = value["leader_interval"]
        _require(type(interval) in (list, tuple) and len(interval) == 2,
                 "Plan-12 shard interval is malformed")
        caps = Plan12ResourceCaps.from_data(value["caps"])
        rows = tuple(Plan12RootRow.from_data(row) for row in value["rows"])
        shard = cls(interval[0], interval[1], rows, caps)
        payload = dict(value)
        digest = payload.pop("shard_sha256")
        _require(
            value["configuration_sha256"] == caps.configuration_sha256
            and value["rows_sha256"] == shard.rows_sha256
            and value["aggregates"] == shard.aggregates
            and value["complete"] == shard.complete
            and value["frontier"]
            == (None if shard.frontier is None else shard.frontier.to_data())
            and digest == stable_digest(payload),
            "Plan-12 shard payload differs from its literal rows",
        )
        return shard


def combine_campaign_shards(
    shards: Iterable[Plan12CampaignShard],
) -> Plan12CampaignShard:
    typed = tuple(shards)
    _require(typed and all(type(shard) is Plan12CampaignShard for shard in typed),
             "Plan-12 combiner needs typed shards")
    _require(all(shard.complete for shard in typed[:-1]),
             "a frontier-bearing shard may only be the final prefix")
    for left, right in zip(typed, typed[1:]):
        _require(left.leader_stop == right.leader_start,
                 "Plan-12 shards have a gap, overlap, or reordering")
        _require(left.caps == right.caps,
                 "Plan-12 shards use different cap profiles")
    return Plan12CampaignShard(
        typed[0].leader_start,
        typed[-1].leader_stop,
        tuple(row for shard in typed for row in shard.rows),
        typed[0].caps,
    )


def complete_coverage_report(shard: Plan12CampaignShard) -> dict[str, object]:
    _require(type(shard) is Plan12CampaignShard,
             "coverage report needs a typed campaign shard")
    transport = root_transport_report()
    complete = (
        shard.complete
        and shard.leader_start == 0
        and shard.leader_stop == PLAN12_REPRESENTATIVE_COUNT
        and len(shard.rows) == PLAN12_REPRESENTATIVE_COUNT
        # Structural coverage is necessary but not sufficient for a terminal
        # scientific claim.  Bind the literal rows to the frozen full rerun;
        # otherwise an invented 653-row ledger could masquerade as a miss.
        and shard.rows_sha256 == PLAN12_DOCUMENTED_ROWS_SHA256
        and transport["root_count"] == PLAN12_ROOT_COUNT
        and transport["orbit_count"] == PLAN12_REPRESENTATIVE_COUNT
        and sum(
            Counter(item.representative_ordinal
                    for item in anchor_root_transports()).values()
        ) == PLAN12_ROOT_COUNT
    )
    payload = {
        "kind": "plan12_complete_coverage",
        "representative_count": len(shard.rows),
        "required_representative_count": PLAN12_REPRESENTATIVE_COUNT,
        "covered_raw_root_count": PLAN12_ROOT_COUNT if complete else 0,
        "required_raw_root_count": PLAN12_ROOT_COUNT,
        "representative_sha256": PLAN12_REPRESENTATIVE_SHA256,
        "transport_sha256": transport["transport_sha256"],
        "complete": complete,
        "execution_counters_transported": False,
        "partial_intervals_transported": False,
    }
    payload["coverage_sha256"] = stable_digest(payload)
    return payload


STEERING_DECISIONS = (
    "classify_rational_two_buffer_hit",
    "plan13_concrete_8_plus_5_coefficients",
    "plan13_repeated_port_h8",
    "continue_precursor_campaign",
)


@dataclass(frozen=True, slots=True)
class Plan12SteeringRecord:
    manifest_id: str
    campaign_rows_sha256: str
    coverage_sha256: str
    coverage_complete: bool
    precursor_incidence_count: int
    GF2_support_word_count: int
    coefficient_positive_count: int
    all_downstream_complete: bool
    decision: str

    def __post_init__(self) -> None:
        _require(
            all(_is_digest(value) for value in (
                self.manifest_id, self.campaign_rows_sha256,
                self.coverage_sha256,
            ))
            and type(self.coverage_complete) is bool
            and type(self.all_downstream_complete) is bool
            and all(type(value) is int and value >= 0 for value in (
                self.precursor_incidence_count,
                self.GF2_support_word_count,
                self.coefficient_positive_count,
            ))
            and self.coefficient_positive_count <= self.GF2_support_word_count
            and self.decision in STEERING_DECISIONS,
            "Plan-12 steering identity or counts are malformed",
        )
        expected = self.derived_decision(
            self.coverage_complete,
            self.GF2_support_word_count,
            self.coefficient_positive_count,
            self.all_downstream_complete,
        )
        _require(self.decision == expected,
                 "Plan-12 steering decision is not derived from evidence")

    @staticmethod
    def derived_decision(
        coverage_complete: bool,
        support_count: int,
        positive_count: int,
        downstream_complete: bool,
    ) -> str:
        if positive_count:
            return "classify_rational_two_buffer_hit"
        if support_count:
            return "plan13_concrete_8_plus_5_coefficients"
        if coverage_complete and downstream_complete:
            return "plan13_repeated_port_h8"
        return "continue_precursor_campaign"

    def to_data(self) -> dict[str, object]:
        payload = {
            "schema": "plan12_steering_v1",
            "manifest_id": self.manifest_id,
            "campaign_rows_sha256": self.campaign_rows_sha256,
            "coverage_sha256": self.coverage_sha256,
            "coverage_complete": self.coverage_complete,
            "precursor_incidence_count": self.precursor_incidence_count,
            "GF2_support_word_count": self.GF2_support_word_count,
            "coefficient_positive_count": self.coefficient_positive_count,
            "all_downstream_complete": self.all_downstream_complete,
            "decision": self.decision,
            "decision_count": 1,
            "repeated_port_h8_started": False,
        }
        payload["steering_sha256"] = stable_digest(payload)
        return payload

    @classmethod
    def from_data(cls, value: object) -> "Plan12SteeringRecord":
        required = {
            "schema", "manifest_id", "campaign_rows_sha256",
            "coverage_sha256", "coverage_complete",
            "precursor_incidence_count", "GF2_support_word_count",
            "coefficient_positive_count", "all_downstream_complete",
            "decision", "decision_count", "repeated_port_h8_started",
            "steering_sha256",
        }
        _require(type(value) is dict and set(value) == required
                 and value["schema"] == "plan12_steering_v1"
                 and value["decision_count"] == 1
                 and value["repeated_port_h8_started"] is False,
                 "Plan-12 steering payload changed its schema or scope")
        payload = dict(value)
        claimed = payload.pop("steering_sha256")
        _require(_is_digest(claimed) and claimed == stable_digest(payload),
                 "Plan-12 steering digest changed")
        try:
            return cls(
                value["manifest_id"], value["campaign_rows_sha256"],
                value["coverage_sha256"], value["coverage_complete"],
                value["precursor_incidence_count"],
                value["GF2_support_word_count"],
                value["coefficient_positive_count"],
                value["all_downstream_complete"], value["decision"],
            )
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan12RecordError):
                raise
            raise Plan12RecordError("Plan-12 steering is malformed") from exc


def build_steering_record(
    manifest: Plan12Manifest,
    shard: Plan12CampaignShard,
) -> Plan12SteeringRecord:
    _require(type(manifest) is Plan12Manifest
             and type(shard) is Plan12CampaignShard,
             "steering builder needs a manifest and campaign")
    _require(manifest.resource_caps == shard.caps,
             "steering manifest and campaign use different cap profiles")
    coverage = complete_coverage_report(shard)
    aggregates = shard.aggregates
    downstream_complete = all(row.downstream_complete for row in shard.rows)
    decision = Plan12SteeringRecord.derived_decision(
        coverage["complete"],
        aggregates["GF2_support_word_count"],
        aggregates["coefficient_positive_count"],
        downstream_complete,
    )
    return Plan12SteeringRecord(
        manifest.manifest_id,
        shard.rows_sha256,
        coverage["coverage_sha256"],
        coverage["complete"],
        aggregates["radius11_concrete_incidence_count"],
        aggregates["GF2_support_word_count"],
        aggregates["coefficient_positive_count"],
        downstream_complete,
        decision,
    )


__all__ = [
    "DOCUMENTED_PLAN12_CAMPAIGN", "PLAN12_DISTANCE_BANDS", "PLAN12_FAMILY", "PLAN12_H",
    "PLAN12_INHERITED_CZ_SHA256", "PLAN12_INHERITED_CZ_TOTAL",
    "PLAN12_INHERITED_PLAN11_MANIFEST_ID", "PLAN12_PRECURSOR_RADIUS",
    "PLAN12_REPEATED_PORT_STATUS", "PLAN12_REPRESENTATIVE_COUNT",
    "PLAN12_REPRESENTATIVE_SHA256", "PLAN12_RESIDUAL_THRESHOLD",
    "PLAN12_ROOT_COUNT", "PLAN12_SCHEMA_VERSION", "PLAN12_WEIGHT",
    "Plan12CampaignFrontier", "Plan12CampaignShard",
    "Plan12DocumentedCampaign", "Plan12Manifest",
    "Plan12MinimumWitness", "Plan12RecordError", "Plan12ResourceCaps",
    "Plan12RootRow", "Plan12SteeringRecord", "ROOT_ROW_FIELDS",
    "STEERING_DECISIONS", "build_steering_record",
    "combine_campaign_shards", "complete_coverage_report",
    "representative_ordinals",
]
