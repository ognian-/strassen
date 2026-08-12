"""Strict persistence boundary for the streamed Plan-13 campaign.

One complete representative root is the support-campaign commit unit.  The
conditional radius-12 diagnostic is persisted in a separate row and shard so
an unfinished diagnostic cannot undo an exact radius-10 result, nor can it
authorize junction steering.  Structural coverage alone is never terminal:
the literal full-row digest must match the measured frozen campaign.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from typing import Iterable

from plan12_records import (
    DOCUMENTED_PLAN12_CAMPAIGN,
    PLAN12_DOCUMENTED_ROWS_SHA256,
)
from u3_anchor import anchored_roots
from u3_branch import stable_digest
from u3_j1m6 import problem_from_root
from u3_plan10_transport import anchor_root_transports, root_transport_report


PLAN13_SCHEMA_VERSION = 1
PLAN13_FAMILY = "J.1m8-RP"
PLAN13_WEIGHT = 23
PLAN13_H = 8
PLAN13_RADIUS = 10
PLAN13_SUPPORT_THRESHOLD = 16
PLAN13_DIAGNOSTIC_RADIUS = 12
PLAN13_DIAGNOSTIC_THRESHOLD = 18
PLAN13_SUPPORT_WEIGHTS = (8, 10, 12, 14, 16)
PLAN13_DIAGNOSTIC_WEIGHTS = (8, 10, 12, 14, 16, 18)
PLAN13_DISTANCE_BANDS = (0, 2, 4, 6, 8, 10)
PLAN13_ROOT_COUNT = 7_633
PLAN13_REPRESENTATIVE_COUNT = 653
PLAN13_TWO_BUFFER_STATUS = "closed_by_plan12"

# Filled only after a measured complete run.  ``None`` is deliberately
# nonauthoritative: a syntactically complete fabricated 653-row shard remains
# a frontier for scientific steering until the literal digest is frozen.
PLAN13_DOCUMENTED_ROWS_SHA256: str | None = (
    "a725b2eddaa4015b1b583cf02a05f4454d70a8b75b310b36eb38a0d78a5d482a"
)
PLAN13_DOCUMENTED_DIAGNOSTIC_ROWS_SHA256: str | None = (
    "05ebfeacf7edc1255aa5e8475ee7ffea73e8ef1cdd02b874652e45de0434f75b"
)

PLAN13_DOCUMENTED_SUPPORT_AGGREGATES = tuple(sorted({
    "GF2_support_word_count": 0,
    "candidate_pair_count": 0,
    "coefficient_attempt_count": 0,
    "coefficient_negative_count": 0,
    "coefficient_positive_count": 0,
    "coefficient_unknown_count": 0,
    "completed_root_count": 653,
    "core_transitions": 6_203_173_201,
    "flexible_reachable_count": 0,
    "frontier_root_count": 0,
    "index_query_count": 50_912_784,
    "oriented_concrete_count": 50_912_784,
    "pair_size_compatible_count": 0,
    "pair_xor_low_band_count": 0,
    "permanent_pruned_core_count": 223_379_331_648,
    "processed_core_count": 223_387_817_112,
    "radius10_concrete_incidence_count": 0,
    "radius10_shadow_incidence_count": 0,
    "retained_core_count": 8_485_464,
    "row_count": 653,
    "shadow_count": 50_912_784,
    "source_bucket_count": 50_912_784,
    "support_replay_count": 0,
    "total_core_count": 223_387_817_112,
    "visited_leaf_count": 8_485_464,
}.items()))

PLAN13_DOCUMENTED_MINIMUM_HISTOGRAM = (
    (None, 3), (14, 630), (18, 20),
)

# Full measured support-campaign projections.  These are recomputed from the
# ordered 653 rows, whose digest is frozen above.  The distance histogram
# counts eligible literal same-port options against retained oriented cores;
# it is deliberately not a support-word population.
PLAN13_DOCUMENTED_DISTANCE_HISTOGRAM = (
    (14, 636_104, 636_104),
    (16, 3_076_800, 3_076_800),
    (18, 42_781_764, 42_781_764),
    (20, 88_576_324, 88_576_324),
    (22, 388_356_351, 388_356_351),
)
PLAN13_DOCUMENTED_RESIDUAL_HISTOGRAM = (
    (12, 141_608), (14, 3_136), (16, 8_340_720),
)
PLAN13_DOCUMENTED_WEIGHT_NU222_HISTOGRAM = (
    (12, 0, 141_608),
    (14, 1, 3_136),
    (16, 1, 8_325_840),
    (16, 2, 14_880),
)
PLAN13_DOCUMENTED_PORT_ORIENTED_HISTOGRAM = (
    (47, 4_386_931), (74, 2_832_213), (101, 4_386_931),
    (134, 192_946), (155, 986_324), (182, 2_832_213),
    (209, 986_324), (217, 146_884), (218, 177_150),
    (219, 301_396), (222, 636_587), (225, 146_884),
    (227, 167_714), (229, 249_626), (232, 782_089),
    (234, 177_150), (235, 167_714), (239, 539_364),
    (242, 135_544), (269, 451_045), (293, 20_188),
    (320, 438_451), (347, 20_188), (377, 328_458),
    (401, 312_242), (428, 438_451), (455, 312_242),
    (459, 301_396), (463, 137_476), (464, 634_467),
    (465, 867_950), (469, 249_626), (471, 137_476),
    (473, 469_879), (475, 509_561), (479, 539_364),
    (480, 634_467), (481, 469_879), (485, 567_894),
    (493, 36_703), (494, 266_193), (501, 36_703),
    (503, 583_407), (509, 451_045), (510, 266_193),
    (511, 583_407), (519, 162_232), (529, 167_653),
    (539, 1_383_499), (546, 532_355), (556, 704_466),
    (566, 483_640), (573, 162_232), (583, 167_653),
    (593, 1_383_499), (601, 45_473), (602, 553_195),
    (609, 45_473), (611, 365_000), (614, 192_946),
    (617, 328_458), (618, 553_195), (619, 365_000),
    (627, 655_404), (637, 475_866), (647, 471_646),
    (654, 532_355), (664, 704_466), (674, 483_640),
    (681, 655_404), (691, 475_866), (701, 471_646),
    (702, 636_587), (705, 867_950), (709, 1_402_329),
    (710, 485_507), (712, 782_089), (715, 509_561),
    (717, 1_402_329), (719, 409_445), (722, 135_544),
    (725, 567_894), (726, 485_507), (727, 409_445),
)

PLAN13_DOCUMENTED_DIAGNOSTIC_AGGREGATES = tuple(sorted({
    "completed_root_count": 653,
    "core_transitions": 14_109_622_642,
    "distance12_concrete_incidence_count": 0,
    "distance12_shadow_incidence_count": 0,
    "frontier_root_count": 0,
    "index_query_count": 69_270_864,
    "oriented_concrete_count": 69_270_864,
    "permanent_pruned_core_count": 223_376_271_968,
    "processed_core_count": 223_387_817_112,
    "retained_core_count": 11_545_144,
    "row_count": 653,
    "total_core_count": 223_387_817_112,
    "visited_leaf_count": 11_545_144,
}.items()))


class Plan13RecordError(ValueError):
    """A Plan-13 manifest, row, shard, frontier, or decision is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan13RecordError(message)


def _is_digest(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def representative_ordinals() -> tuple[int, ...]:
    leaders = tuple(sorted({
        transport.representative_ordinal
        for transport in anchor_root_transports()
    }))
    _require(len(leaders) == PLAN13_REPRESENTATIVE_COUNT,
             "fixed-anchor representative census changed")
    return leaders


PLAN13_REPRESENTATIVE_SHA256 = stable_digest({
    "schema": "plan13_streamed_representative_order_v1",
    "leaders": list(representative_ordinals()),
})


@lru_cache(maxsize=PLAN13_ROOT_COUNT)
def same_port_catalog_sha256(root_ordinal: int) -> str:
    """Rebuild the live six-port literal catalog identity independently."""

    roots = anchored_roots()
    _require(type(root_ordinal) is int and 0 <= root_ordinal < len(roots),
             "same-port catalog root is outside the atlas")
    problem = problem_from_root(roots[root_ordinal])
    return stable_digest({
        "schema": "plan13_same_port_catalog_identity_v1",
        "root_ordinal": root_ordinal,
        "problem_sha256": problem.problem_sha256,
        "ports": [
            [domain.port_cell, [option.to_data() for option in domain.options]]
            for domain in problem.port_domains
        ],
    })


@dataclass(frozen=True, slots=True)
class Plan13ResourceCaps:
    maximum_completed_roots: int = PLAN13_REPRESENTATIVE_COUNT
    maximum_core_transitions: int = 100_000_000_000
    maximum_index_queries: int = 1_000_000_000
    maximum_candidate_incidences: int = 1_000_000_000
    maximum_candidate_pairs: int = 1_000_000_000
    maximum_flexible_expansions: int = 1_000_000_000
    maximum_support_words: int = 1_000_000_000
    maximum_coefficient_attempts: int = 1_000_000
    maximum_diagnostic_incidences: int = 1_000_000_000

    def __post_init__(self) -> None:
        _require(all(type(value) is int and value > 0 for value in (
            self.maximum_completed_roots, self.maximum_core_transitions,
            self.maximum_index_queries, self.maximum_candidate_incidences,
            self.maximum_candidate_pairs, self.maximum_flexible_expansions,
            self.maximum_support_words, self.maximum_coefficient_attempts,
            self.maximum_diagnostic_incidences,
        )), "Plan-13 resource caps must be positive integers")

    def to_data(self) -> dict[str, int]:
        return {
            field: getattr(self, field)
            for field in self.__dataclass_fields__
        }

    @property
    def configuration_sha256(self) -> str:
        return stable_digest({
            "schema": "plan13_resource_caps_v1", **self.to_data(),
        })

    @classmethod
    def from_data(cls, value: object) -> "Plan13ResourceCaps":
        _require(type(value) is dict and set(value) == set(cls().to_data()),
                 "Plan-13 caps have missing or extra fields")
        try:
            return cls(**value)  # type: ignore[arg-type]
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan13RecordError):
                raise
            raise Plan13RecordError("Plan-13 caps are malformed") from exc


@dataclass(frozen=True, slots=True)
class Plan13Manifest:
    resource_caps: Plan13ResourceCaps = Plan13ResourceCaps()
    schema_version: int = PLAN13_SCHEMA_VERSION
    family: str = PLAN13_FAMILY
    weight: int = PLAN13_WEIGHT
    h: int = PLAN13_H
    radius: int = PLAN13_RADIUS
    support_threshold: int = PLAN13_SUPPORT_THRESHOLD
    diagnostic_radius: int = PLAN13_DIAGNOSTIC_RADIUS
    diagnostic_threshold: int = PLAN13_DIAGNOSTIC_THRESHOLD
    root_count: int = PLAN13_ROOT_COUNT
    representative_count: int = PLAN13_REPRESENTATIVE_COUNT
    representative_sha256: str = PLAN13_REPRESENTATIVE_SHA256
    two_buffer_status: str = PLAN13_TWO_BUFFER_STATUS

    def __post_init__(self) -> None:
        _require(
            type(self.resource_caps) is Plan13ResourceCaps
            and (
                self.schema_version, self.family, self.weight, self.h,
                self.radius, self.support_threshold, self.diagnostic_radius,
                self.diagnostic_threshold, self.root_count,
                self.representative_count, self.representative_sha256,
                self.two_buffer_status,
            ) == (
                PLAN13_SCHEMA_VERSION, PLAN13_FAMILY, PLAN13_WEIGHT, PLAN13_H,
                PLAN13_RADIUS, PLAN13_SUPPORT_THRESHOLD,
                PLAN13_DIAGNOSTIC_RADIUS, PLAN13_DIAGNOSTIC_THRESHOLD,
                PLAN13_ROOT_COUNT, PLAN13_REPRESENTATIVE_COUNT,
                PLAN13_REPRESENTATIVE_SHA256, PLAN13_TWO_BUFFER_STATUS,
            ),
            "Plan-13 manifest changed its declared family or theorem",
        )

    def to_data(self) -> dict[str, object]:
        return {
            "schema_version": self.schema_version,
            "family": self.family,
            "weight": self.weight,
            "h": self.h,
            "radius": self.radius,
            "distance_bands": list(PLAN13_DISTANCE_BANDS),
            "support_threshold": self.support_threshold,
            "support_weights": list(PLAN13_SUPPORT_WEIGHTS),
            "diagnostic_radius": self.diagnostic_radius,
            "diagnostic_threshold": self.diagnostic_threshold,
            "diagnostic_weights": list(PLAN13_DIAGNOSTIC_WEIGHTS),
            "overlap_rule": "ceil((residual_weight+candidate_size-10)/2)",
            "pair_ceiling_rule": "candidate_size_a+candidate_size_b+4",
            "two_sided_rule": "both_oriented_precursors_have_distance_at_most_10",
            "orientation": "least_concrete_column_of_unordered_same_port_triple",
            "shadow_key": (
                "root_port_used_goals_full_rho_weight_base_column"
            ),
            "goal_partition": "6_oriented_core+2_same_port+5_flexible",
            "root_count": self.root_count,
            "representative_count": self.representative_count,
            "representative_sha256": self.representative_sha256,
            "inherited_plan12_manifest_id": (
                DOCUMENTED_PLAN12_CAMPAIGN.manifest_id
            ),
            "inherited_plan12_rows_sha256": PLAN12_DOCUMENTED_ROWS_SHA256,
            "two_buffer_status": self.two_buffer_status,
            "campaign_commit_unit": "one_complete_representative_root",
            "diagnostic_commit_unit": "one_complete_representative_root",
            "transport_scope": "complete_target_reoriented_mathematical_state_only",
            "resource_caps": self.resource_caps.to_data(),
        }

    @property
    def manifest_id(self) -> str:
        return stable_digest(self.to_data())

    @classmethod
    def from_data(cls, value: object) -> "Plan13Manifest":
        _require(type(value) is dict, "Plan-13 manifest is not an object")
        expected = cls()
        _require(set(value) == set(expected.to_data()),
                 "Plan-13 manifest has missing or extra fields")
        caps = Plan13ResourceCaps.from_data(value["resource_caps"])
        candidate = cls(
            caps, value["schema_version"], value["family"], value["weight"],
            value["h"], value["radius"], value["support_threshold"],
            value["diagnostic_radius"], value["diagnostic_threshold"],
            value["root_count"], value["representative_count"],
            value["representative_sha256"], value["two_buffer_status"],
        )
        _require(candidate.to_data() == value,
                 "Plan-13 manifest formulas or inherited bindings changed")
        return candidate


@dataclass(frozen=True, slots=True)
class Plan13IncidenceWitness:
    """One literal oriented core/candidate distance witness."""

    core_ordinal: int
    core_columns: tuple[int, ...]
    used_goals: tuple[int, ...]
    distinguished_port: int
    base_goal: int
    base_column: int
    base_profile: str
    rho_mask: int
    candidate_goal: int
    candidate_column: int
    candidate_profile: str
    candidate_off_port_mask: int
    distance: int
    overlap: int
    witness_sha256: str

    def __post_init__(self) -> None:
        _require(
            type(self.core_ordinal) is int and self.core_ordinal >= 0
            and type(self.core_columns) is tuple
            and len(self.core_columns) == len(set(self.core_columns)) == 6
            and all(type(column) is int and 0 <= column < 91_125
                    for column in self.core_columns)
            and self.used_goals == tuple(sorted(set(self.used_goals)))
            and len(self.used_goals) == 6
            and all(type(goal) is int and 0 <= goal < 729
                    for goal in self.used_goals)
            and type(self.distinguished_port) is int
            and 0 <= self.distinguished_port < 729
            and self.base_goal in self.used_goals
            and self.base_column in self.core_columns
            and self.base_profile in ("122", "212", "221", "222")
            and type(self.rho_mask) is int and 0 <= self.rho_mask < (1 << 729)
            and type(self.candidate_goal) is int
            and 0 <= self.candidate_goal < 729
            and self.candidate_goal not in self.used_goals
            and type(self.candidate_column) is int
            and self.base_column < self.candidate_column < 91_125
            and self.candidate_column not in self.core_columns
            and self.candidate_profile in ("122", "212", "221", "222")
            and type(self.candidate_off_port_mask) is int
            and 0 < self.candidate_off_port_mask < (1 << 729)
            and self.candidate_off_port_mask.bit_count() in (2, 6)
            and type(self.distance) is int
            and self.distance
            == (self.rho_mask ^ self.candidate_off_port_mask).bit_count()
            and type(self.overlap) is int
            and self.overlap
            == (self.rho_mask & self.candidate_off_port_mask).bit_count()
            and _is_digest(self.witness_sha256),
            "Plan-13 incidence witness is malformed",
        )

    def to_data(self) -> dict[str, object]:
        return {
            "core_ordinal": self.core_ordinal,
            "core_columns": list(self.core_columns),
            "used_goals": list(self.used_goals),
            "distinguished_port": self.distinguished_port,
            "base_goal": self.base_goal,
            "base_column": self.base_column,
            "base_profile": self.base_profile,
            "rho_mask": hex(self.rho_mask),
            "candidate_goal": self.candidate_goal,
            "candidate_column": self.candidate_column,
            "candidate_profile": self.candidate_profile,
            "candidate_off_port_mask": hex(self.candidate_off_port_mask),
            "distance": self.distance,
            "overlap": self.overlap,
            "witness_sha256": self.witness_sha256,
        }

    @classmethod
    def from_data(cls, value: object) -> "Plan13IncidenceWitness":
        expected = set(cls(
            0, (0, 1, 2, 3, 4, 5), (100, 101, 102, 103, 104, 105),
            0, 100, 0, "122", 0, 106, 6, "122", 0b11, 2, 0,
            "0" * 64,
        ).to_data())
        _require(type(value) is dict and set(value) == expected,
                 "Plan-13 witness has missing or extra fields")
        try:
            return cls(
                value["core_ordinal"], tuple(value["core_columns"]),
                tuple(value["used_goals"]), value["distinguished_port"],
                value["base_goal"], value["base_column"],
                value["base_profile"], int(value["rho_mask"], 16),
                value["candidate_goal"], value["candidate_column"],
                value["candidate_profile"],
                int(value["candidate_off_port_mask"], 16),
                value["distance"], value["overlap"],
                value["witness_sha256"],
            )
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan13RecordError):
                raise
            raise Plan13RecordError("Plan-13 witness is malformed") from exc


ROOT_ROW_FIELDS = (
    "root_ordinal", "root_sha256", "problem_sha256", "catalog_sha256",
    "census_sha256", "report_sha256", "total_core_count",
    "processed_core_count", "permanent_pruned_core_count",
    "visited_leaf_count", "retained_core_count", "oriented_concrete_count",
    "source_bucket_count", "shadow_count", "residual_weight_histogram",
    "weight_nu222_histogram", "port_oriented_histogram",
    "radius10_enumerator", "radius10_shadow_incidence_count",
    "radius10_concrete_incidence_count", "distance_histogram",
    "overlap_histogram", "minimum_distance", "minimum_witness",
    "candidate_pair_count", "pair_size_compatible_count",
    "pair_xor_low_band_count", "flexible_reachable_count",
    "GF2_support_word_count", "support_replay_count",
    "first_support_word_sha256", "coefficient_attempt_count",
    "coefficient_positive_count", "coefficient_negative_count",
    "coefficient_unknown_count", "coefficient_complete",
    "downstream_complete", "core_transitions", "index_query_count",
)


@dataclass(frozen=True, slots=True)
class Plan13RootRow:
    """One fully committed threshold-16/radius-10 leader result."""

    root_ordinal: int
    root_sha256: str
    problem_sha256: str
    catalog_sha256: str
    census_sha256: str
    report_sha256: str
    total_core_count: int
    processed_core_count: int
    permanent_pruned_core_count: int
    visited_leaf_count: int
    retained_core_count: int
    oriented_concrete_count: int
    source_bucket_count: int
    shadow_count: int
    residual_weight_histogram: tuple[tuple[int, int], ...]
    weight_nu222_histogram: tuple[tuple[int, int, int], ...]
    port_oriented_histogram: tuple[tuple[int, int], ...]
    radius10_enumerator: tuple[int, int, int, int, int, int]
    radius10_shadow_incidence_count: int
    radius10_concrete_incidence_count: int
    distance_histogram: tuple[tuple[int, int, int], ...]
    overlap_histogram: tuple[
        tuple[int, int, str, int, str, int, int, int, int], ...
    ]
    minimum_distance: int | None
    minimum_witness: Plan13IncidenceWitness | None
    candidate_pair_count: int
    pair_size_compatible_count: int
    pair_xor_low_band_count: int
    flexible_reachable_count: int
    GF2_support_word_count: int
    support_replay_count: int
    first_support_word_sha256: str | None
    coefficient_attempt_count: int
    coefficient_positive_count: int
    coefficient_negative_count: int
    coefficient_unknown_count: int
    coefficient_complete: bool
    downstream_complete: bool
    core_transitions: int
    index_query_count: int

    def __post_init__(self) -> None:
        roots = anchored_roots()
        problem = problem_from_root(roots[self.root_ordinal]) if (
            type(self.root_ordinal) is int
            and 0 <= self.root_ordinal < len(roots)
        ) else None
        _require(
            problem is not None
            and self.root_sha256 == roots[self.root_ordinal].root_sha256
            and self.problem_sha256 == problem.problem_sha256
            and self.catalog_sha256
            == same_port_catalog_sha256(self.root_ordinal)
            and all(_is_digest(value) for value in (
                self.root_sha256, self.problem_sha256, self.catalog_sha256,
                self.census_sha256, self.report_sha256,
            )),
            "Plan-13 root row identity is foreign or malformed",
        )
        counters = (
            self.total_core_count, self.processed_core_count,
            self.permanent_pruned_core_count, self.visited_leaf_count,
            self.retained_core_count, self.oriented_concrete_count,
            self.source_bucket_count, self.shadow_count,
            self.radius10_shadow_incidence_count,
            self.radius10_concrete_incidence_count,
            self.candidate_pair_count, self.pair_size_compatible_count,
            self.pair_xor_low_band_count, self.flexible_reachable_count,
            self.GF2_support_word_count, self.support_replay_count,
            self.coefficient_attempt_count, self.coefficient_positive_count,
            self.coefficient_negative_count, self.coefficient_unknown_count,
            self.core_transitions, self.index_query_count,
        )
        _require(all(type(value) is int and value >= 0 for value in counters),
                 "Plan-13 row contains a malformed population")
        _require(
            self.processed_core_count == self.total_core_count
            and self.visited_leaf_count + self.permanent_pruned_core_count
            == self.processed_core_count
            and self.retained_core_count
            == sum(count for _, count in self.residual_weight_histogram)
            == sum(count for _, _, count in self.weight_nu222_histogram)
            and self.retained_core_count <= self.visited_leaf_count
            and self.oriented_concrete_count
            == sum(count for _, count in self.port_oriented_histogram)
            == 6 * self.retained_core_count
            and self.shadow_count <= self.source_bucket_count
            <= self.oriented_concrete_count
            and self.radius10_shadow_incidence_count
            <= self.radius10_concrete_incidence_count,
            "Plan-13 root/core/orientation ledger does not close",
        )
        _require(
            self.residual_weight_histogram
            == tuple(sorted(self.residual_weight_histogram))
            and len({weight for weight, _ in self.residual_weight_histogram})
            == len(self.residual_weight_histogram)
            and all(weight in PLAN13_SUPPORT_WEIGHTS
                    and type(count) is int and count > 0
                    for weight, count in self.residual_weight_histogram)
            and self.weight_nu222_histogram
            == tuple(sorted(self.weight_nu222_histogram))
            and len({row[:2] for row in self.weight_nu222_histogram})
            == len(self.weight_nu222_histogram)
            and all(weight in PLAN13_SUPPORT_WEIGHTS
                    and type(nu) is int and 0 <= nu <= 6
                    and type(count) is int and count > 0
                    for weight, nu, count in self.weight_nu222_histogram),
            "Plan-13 residual histograms are malformed",
        )
        projected = Counter()
        for weight, _, count in self.weight_nu222_histogram:
            projected[weight] += count
        _require(tuple(sorted(projected.items()))
                 == self.residual_weight_histogram,
                 "Plan-13 nu222 histogram does not project to core weights")
        boundary_cells = tuple(
            domain.port_cell for domain in problem.port_domains
        )
        _require(
            self.port_oriented_histogram
            == tuple(sorted(self.port_oriented_histogram))
            and len({port for port, _ in self.port_oriented_histogram})
            == len(self.port_oriented_histogram)
            and all(port in boundary_cells and type(count) is int and count > 0
                    for port, count in self.port_oriented_histogram)
            and (self.retained_core_count == 0
                 or (tuple(port for port, _ in self.port_oriented_histogram)
                     == boundary_cells
                     and all(count == self.retained_core_count
                             for _, count in self.port_oriented_histogram))),
            "Plan-13 oriented-port histogram is malformed",
        )
        _require(
            type(self.radius10_enumerator) is tuple
            and len(self.radius10_enumerator) == 6
            and all(type(value) is int and value >= 0
                    for value in self.radius10_enumerator)
            and sum(self.radius10_enumerator)
            == self.radius10_concrete_incidence_count,
            "Plan-13 radius-10 enumerator is not a concrete population",
        )
        _require(
            self.distance_histogram == tuple(sorted(self.distance_histogram))
            and len({row[0] for row in self.distance_histogram})
            == len(self.distance_histogram)
            and all(
                type(distance) is int and distance >= 0 and distance % 2 == 0
                and type(shadows) is int and shadows > 0
                and type(concrete) is int and concrete >= shadows
                for distance, shadows, concrete in self.distance_histogram
            ),
            "Plan-13 distance histogram is malformed",
        )
        within = tuple(row for row in self.distance_histogram if row[0] <= 10)
        _require(
            sum(row[1] for row in within)
            == self.radius10_shadow_incidence_count
            and sum(row[2] for row in within)
            == self.radius10_concrete_incidence_count,
            "Plan-13 distance histogram disagrees with radius-10 incidence",
        )
        _require(
            self.overlap_histogram == tuple(sorted(self.overlap_histogram))
            and len({row[:7] for row in self.overlap_histogram})
            == len(self.overlap_histogram)
            and all(
                port in boundary_cells
                and weight in PLAN13_SUPPORT_WEIGHTS
                and base_profile in ("122", "212", "221", "222")
                and size in (2, 6)
                and candidate_profile in ("122", "212", "221", "222")
                and distance in PLAN13_DISTANCE_BANDS
                and type(overlap) is int and 0 <= overlap <= size
                and type(shadows) is int and shadows > 0
                and type(concrete) is int and concrete >= shadows
                for (port, weight, base_profile, size, candidate_profile,
                     distance, overlap, shadows, concrete)
                in self.overlap_histogram
            )
            and sum(row[-1] for row in self.overlap_histogram)
            == self.radius10_concrete_incidence_count,
            "Plan-13 radius-10 overlap/profile histogram is malformed",
        )
        _require(
            (self.minimum_distance is None and self.minimum_witness is None)
            or (
                type(self.minimum_distance) is int
                and self.minimum_distance >= 0
                and self.minimum_distance % 2 == 0
                and type(self.minimum_witness) is Plan13IncidenceWitness
                and self.minimum_witness.distance == self.minimum_distance
                and self.minimum_witness.distinguished_port in boundary_cells
            ),
            "Plan-13 minimum-distance witness status is inconsistent",
        )
        _require(
            (not self.distance_histogram and self.minimum_distance is None)
            or (
                bool(self.distance_histogram)
                and self.minimum_distance == self.distance_histogram[0][0]
                and self.minimum_witness is not None
            ),
            "Plan-13 minimum distance is not the first exact distance band",
        )
        _require(
            self.candidate_pair_count >= self.pair_size_compatible_count
            >= self.pair_xor_low_band_count
            >= self.flexible_reachable_count
            and self.support_replay_count >= self.GF2_support_word_count
            and ((self.GF2_support_word_count == 0
                  and self.first_support_word_sha256 is None)
                 or (self.GF2_support_word_count > 0
                     and _is_digest(self.first_support_word_sha256)))
            and self.coefficient_attempt_count
            == self.coefficient_positive_count
            + self.coefficient_negative_count
            + self.coefficient_unknown_count
            and self.coefficient_positive_count <= self.GF2_support_word_count
            and type(self.coefficient_complete) is bool
            and type(self.downstream_complete) is bool
            and self.downstream_complete
            and (not self.coefficient_complete
                 or self.coefficient_attempt_count
                 >= self.GF2_support_word_count)
            and (self.GF2_support_word_count > 0
                 or (self.coefficient_attempt_count == 0
                     and self.coefficient_complete)),
            "Plan-13 downstream/support/coefficient ledger is inconsistent",
        )

    @property
    def support_empty(self) -> bool:
        return self.GF2_support_word_count == 0

    def to_data(self) -> dict[str, object]:
        payload: dict[str, object] = {}
        for field in ROOT_ROW_FIELDS:
            value = getattr(self, field)
            if field in {
                "residual_weight_histogram", "weight_nu222_histogram",
                "port_oriented_histogram", "distance_histogram",
                "overlap_histogram",
            }:
                value = [list(row) for row in value]
            elif field == "radius10_enumerator":
                value = list(value)
            elif field == "minimum_witness":
                value = None if value is None else value.to_data()
            payload[field] = value
        return payload

    @classmethod
    def from_data(cls, value: object) -> "Plan13RootRow":
        _require(type(value) is dict and tuple(value) == ROOT_ROW_FIELDS,
                 "Plan-13 row fields are missing, extra, or reordered")
        typed = dict(value)
        for field in (
            "residual_weight_histogram", "weight_nu222_histogram",
            "port_oriented_histogram", "distance_histogram",
            "overlap_histogram",
        ):
            _require(type(typed[field]) in (list, tuple),
                     f"Plan-13 row {field} is malformed")
            typed[field] = tuple(tuple(row) for row in typed[field])
        typed["radius10_enumerator"] = tuple(typed["radius10_enumerator"])
        if typed["minimum_witness"] is not None:
            typed["minimum_witness"] = Plan13IncidenceWitness.from_data(
                typed["minimum_witness"]
            )
        try:
            return cls(**typed)
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan13RecordError):
                raise
            raise Plan13RecordError("Plan-13 row is malformed") from exc


DIAGNOSTIC_ROW_FIELDS = (
    "root_ordinal", "root_sha256", "problem_sha256", "catalog_sha256",
    "diagnostic_report_sha256", "total_core_count",
    "processed_core_count", "permanent_pruned_core_count",
    "visited_leaf_count", "retained_core_count", "oriented_concrete_count",
    "residual_weight_histogram", "distance12_shadow_incidence_count",
    "distance12_concrete_incidence_count", "radius12_shell_histogram",
    "first_distance12_witness", "core_transitions", "index_query_count",
    "diagnostic_complete",
)


@dataclass(frozen=True, slots=True)
class Plan13DiagnosticRow:
    """One complete threshold-18 exact-distance-12 teacher row."""

    root_ordinal: int
    root_sha256: str
    problem_sha256: str
    catalog_sha256: str
    diagnostic_report_sha256: str
    total_core_count: int
    processed_core_count: int
    permanent_pruned_core_count: int
    visited_leaf_count: int
    retained_core_count: int
    oriented_concrete_count: int
    residual_weight_histogram: tuple[tuple[int, int], ...]
    distance12_shadow_incidence_count: int
    distance12_concrete_incidence_count: int
    radius12_shell_histogram: tuple[
        tuple[int, int, str, int, str, int, int, int], ...
    ]
    first_distance12_witness: Plan13IncidenceWitness | None
    core_transitions: int
    index_query_count: int
    diagnostic_complete: bool = True

    def __post_init__(self) -> None:
        roots = anchored_roots()
        problem = problem_from_root(roots[self.root_ordinal]) if (
            type(self.root_ordinal) is int
            and 0 <= self.root_ordinal < len(roots)
        ) else None
        _require(
            problem is not None
            and self.root_sha256 == roots[self.root_ordinal].root_sha256
            and self.problem_sha256 == problem.problem_sha256
            and self.catalog_sha256
            == same_port_catalog_sha256(self.root_ordinal)
            and all(_is_digest(value) for value in (
                self.root_sha256, self.problem_sha256, self.catalog_sha256,
                self.diagnostic_report_sha256,
            )),
            "Plan-13 diagnostic row identity is foreign or malformed",
        )
        counters = (
            self.total_core_count, self.processed_core_count,
            self.permanent_pruned_core_count, self.visited_leaf_count,
            self.retained_core_count, self.oriented_concrete_count,
            self.distance12_shadow_incidence_count,
            self.distance12_concrete_incidence_count,
            self.core_transitions, self.index_query_count,
        )
        _require(
            all(type(value) is int and value >= 0 for value in counters)
            and self.processed_core_count == self.total_core_count
            and self.visited_leaf_count + self.permanent_pruned_core_count
            == self.processed_core_count
            and self.retained_core_count
            == sum(count for _, count in self.residual_weight_histogram)
            and self.retained_core_count <= self.visited_leaf_count
            and self.oriented_concrete_count == 6 * self.retained_core_count
            and self.distance12_shadow_incidence_count
            <= self.distance12_concrete_incidence_count
            and self.residual_weight_histogram
            == tuple(sorted(self.residual_weight_histogram))
            and len({weight for weight, _ in self.residual_weight_histogram})
            == len(self.residual_weight_histogram)
            and all(weight in PLAN13_DIAGNOSTIC_WEIGHTS
                    and type(count) is int and count > 0
                    for weight, count in self.residual_weight_histogram),
            "Plan-13 diagnostic core ledger does not close",
        )
        boundary_cells = tuple(
            domain.port_cell for domain in problem.port_domains
        )
        _require(
            self.radius12_shell_histogram
            == tuple(sorted(self.radius12_shell_histogram))
            and len({row[:6] for row in self.radius12_shell_histogram})
            == len(self.radius12_shell_histogram)
            and all(
                port in boundary_cells
                and weight in PLAN13_DIAGNOSTIC_WEIGHTS
                and base_profile in ("122", "212", "221", "222")
                and size in (2, 6)
                and candidate_profile in ("122", "212", "221", "222")
                and type(overlap) is int and 0 <= overlap <= size
                and type(shadows) is int and shadows > 0
                and type(concrete) is int and concrete >= shadows
                for (port, weight, base_profile, size, candidate_profile,
                     overlap, shadows, concrete)
                in self.radius12_shell_histogram
            )
            and sum(row[-2] for row in self.radius12_shell_histogram)
            == self.distance12_shadow_incidence_count
            and sum(row[-1] for row in self.radius12_shell_histogram)
            == self.distance12_concrete_incidence_count
            and ((self.distance12_concrete_incidence_count == 0
                  and self.first_distance12_witness is None)
                 or (self.distance12_concrete_incidence_count > 0
                     and type(self.first_distance12_witness)
                     is Plan13IncidenceWitness
                     and self.first_distance12_witness.distance == 12))
            and self.diagnostic_complete is True,
            "Plan-13 exact distance-12 shell or witness is malformed",
        )

    def to_data(self) -> dict[str, object]:
        payload: dict[str, object] = {}
        for field in DIAGNOSTIC_ROW_FIELDS:
            value = getattr(self, field)
            if field in {"residual_weight_histogram", "radius12_shell_histogram"}:
                value = [list(row) for row in value]
            elif field == "first_distance12_witness":
                value = None if value is None else value.to_data()
            payload[field] = value
        return payload

    @classmethod
    def from_data(cls, value: object) -> "Plan13DiagnosticRow":
        _require(type(value) is dict and tuple(value) == DIAGNOSTIC_ROW_FIELDS,
                 "Plan-13 diagnostic row fields changed")
        typed = dict(value)
        for field in ("residual_weight_histogram", "radius12_shell_histogram"):
            _require(type(typed[field]) in (list, tuple),
                     f"Plan-13 diagnostic {field} is malformed")
            typed[field] = tuple(tuple(row) for row in typed[field])
        if typed["first_distance12_witness"] is not None:
            typed["first_distance12_witness"] = (
                Plan13IncidenceWitness.from_data(
                    typed["first_distance12_witness"]
                )
            )
        try:
            return cls(**typed)
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan13RecordError):
                raise
            raise Plan13RecordError(
                "Plan-13 diagnostic row is malformed"
            ) from exc


@dataclass(frozen=True, slots=True)
class Plan13CampaignFrontier:
    phase: str
    leader_start: int
    leader_stop: int
    next_leader_index: int
    completed_rows_sha256: str
    configuration_sha256: str

    def __post_init__(self) -> None:
        _require(
            self.phase in ("support", "diagnostic")
            and type(self.leader_start) is int
            and type(self.leader_stop) is int
            and type(self.next_leader_index) is int
            and 0 <= self.leader_start <= self.next_leader_index
            < self.leader_stop <= PLAN13_REPRESENTATIVE_COUNT
            and _is_digest(self.completed_rows_sha256)
            and _is_digest(self.configuration_sha256),
            "Plan-13 campaign frontier is malformed",
        )

    def to_data(self) -> dict[str, object]:
        payload = {
            "phase": self.phase,
            "leader_interval": [self.leader_start, self.leader_stop],
            "next_leader_index": self.next_leader_index,
            "completed_rows_sha256": self.completed_rows_sha256,
            "configuration_sha256": self.configuration_sha256,
        }
        payload["frontier_sha256"] = stable_digest(payload)
        return payload

    @classmethod
    def from_data(cls, value: object) -> "Plan13CampaignFrontier":
        _require(type(value) is dict and set(value) == {
            "phase", "leader_interval", "next_leader_index",
            "completed_rows_sha256", "configuration_sha256",
            "frontier_sha256",
        }, "Plan-13 frontier fields changed")
        interval = value["leader_interval"]
        _require(type(interval) in (list, tuple) and len(interval) == 2,
                 "Plan-13 frontier interval is malformed")
        payload = dict(value)
        claimed = payload.pop("frontier_sha256")
        _require(_is_digest(claimed) and claimed == stable_digest(payload),
                 "Plan-13 frontier digest changed")
        try:
            return cls(
                value["phase"], interval[0], interval[1],
                value["next_leader_index"],
                value["completed_rows_sha256"],
                value["configuration_sha256"],
            )
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan13RecordError):
                raise
            raise Plan13RecordError("Plan-13 frontier is malformed") from exc


SUPPORT_AGGREGATE_FIELDS = (
    "total_core_count", "processed_core_count",
    "permanent_pruned_core_count", "visited_leaf_count",
    "retained_core_count", "oriented_concrete_count",
    "source_bucket_count", "shadow_count",
    "radius10_shadow_incidence_count", "radius10_concrete_incidence_count",
    "candidate_pair_count", "pair_size_compatible_count",
    "pair_xor_low_band_count", "flexible_reachable_count",
    "GF2_support_word_count", "support_replay_count",
    "coefficient_attempt_count", "coefficient_positive_count",
    "coefficient_negative_count", "coefficient_unknown_count",
    "core_transitions", "index_query_count",
)


@dataclass(frozen=True, slots=True)
class Plan13CampaignShard:
    leader_start: int
    leader_stop: int
    rows: tuple[Plan13RootRow, ...]
    caps: Plan13ResourceCaps = Plan13ResourceCaps()

    def __post_init__(self) -> None:
        _require(
            type(self.leader_start) is int and type(self.leader_stop) is int
            and 0 <= self.leader_start < self.leader_stop
            <= PLAN13_REPRESENTATIVE_COUNT
            and type(self.rows) is tuple
            and all(type(row) is Plan13RootRow for row in self.rows)
            and len(self.rows) <= self.leader_stop - self.leader_start
            and type(self.caps) is Plan13ResourceCaps,
            "Plan-13 campaign shard interval or rows are malformed",
        )
        expected = representative_ordinals()[
            self.leader_start:self.leader_start + len(self.rows)
        ]
        _require(tuple(row.root_ordinal for row in self.rows) == expected,
                 "Plan-13 rows are gapped, reordered, or nonleaders")
        _require(all(
            row.core_transitions <= self.caps.maximum_core_transitions
            and row.index_query_count <= self.caps.maximum_index_queries
            and row.radius10_concrete_incidence_count
            <= self.caps.maximum_candidate_incidences
            and row.candidate_pair_count <= self.caps.maximum_candidate_pairs
            and row.flexible_reachable_count
            <= self.caps.maximum_flexible_expansions
            and row.GF2_support_word_count
            <= self.caps.maximum_support_words
            and row.coefficient_attempt_count
            <= self.caps.maximum_coefficient_attempts
            for row in self.rows
        ), "Plan-13 committed row exceeds its cap profile")

    @property
    def complete(self) -> bool:
        return len(self.rows) == self.leader_stop - self.leader_start

    @property
    def next_leader_index(self) -> int:
        return self.leader_start + len(self.rows)

    @property
    def rows_sha256(self) -> str:
        return stable_digest({
            "schema": "plan13_campaign_rows_v1",
            "configuration_sha256": self.caps.configuration_sha256,
            "leader_interval": [self.leader_start, self.leader_stop],
            "rows": [row.to_data() for row in self.rows],
        })

    @property
    def frontier(self) -> Plan13CampaignFrontier | None:
        if self.complete:
            return None
        return Plan13CampaignFrontier(
            "support", self.leader_start, self.leader_stop,
            self.next_leader_index, self.rows_sha256,
            self.caps.configuration_sha256,
        )

    @property
    def aggregates(self) -> dict[str, int]:
        return {
            "row_count": len(self.rows),
            "completed_root_count": len(self.rows),
            "frontier_root_count": int(not self.complete),
            **{field: sum(getattr(row, field) for row in self.rows)
               for field in SUPPORT_AGGREGATE_FIELDS},
        }

    def to_data(self) -> dict[str, object]:
        payload: dict[str, object] = {
            "schema": "plan13_campaign_shard_v1",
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
    def from_data(cls, value: object) -> "Plan13CampaignShard":
        required = {
            "schema", "leader_interval", "caps", "configuration_sha256",
            "row_fields", "rows", "rows_sha256", "aggregates", "complete",
            "frontier", "partial_rows_count_as_misses",
            "execution_counters_transportable", "shard_sha256",
        }
        _require(type(value) is dict and set(value) == required
                 and value["schema"] == "plan13_campaign_shard_v1"
                 and value["row_fields"] == list(ROOT_ROW_FIELDS)
                 and value["partial_rows_count_as_misses"] is False
                 and value["execution_counters_transportable"] is False
                 and type(value["rows"]) in (list, tuple),
                 "Plan-13 shard schema or authority boundary changed")
        interval = value["leader_interval"]
        _require(type(interval) in (list, tuple) and len(interval) == 2,
                 "Plan-13 shard interval is malformed")
        caps = Plan13ResourceCaps.from_data(value["caps"])
        rows = tuple(Plan13RootRow.from_data(row) for row in value["rows"])
        shard = cls(interval[0], interval[1], rows, caps)
        payload = dict(value)
        claimed = payload.pop("shard_sha256")
        _require(
            value["configuration_sha256"] == caps.configuration_sha256
            and value["rows_sha256"] == shard.rows_sha256
            and value["aggregates"] == shard.aggregates
            and value["complete"] == shard.complete
            and value["frontier"]
            == (None if shard.frontier is None else shard.frontier.to_data())
            and claimed == stable_digest(payload),
            "Plan-13 shard differs from its literal rows",
        )
        return shard


@dataclass(frozen=True, slots=True)
class Plan13DiagnosticShard:
    leader_start: int
    leader_stop: int
    rows: tuple[Plan13DiagnosticRow, ...]
    support_campaign_rows_sha256: str
    caps: Plan13ResourceCaps = Plan13ResourceCaps()

    def __post_init__(self) -> None:
        _require(
            type(self.leader_start) is int and type(self.leader_stop) is int
            and 0 <= self.leader_start < self.leader_stop
            <= PLAN13_REPRESENTATIVE_COUNT
            and type(self.rows) is tuple
            and all(type(row) is Plan13DiagnosticRow for row in self.rows)
            and len(self.rows) <= self.leader_stop - self.leader_start
            and _is_digest(self.support_campaign_rows_sha256)
            and type(self.caps) is Plan13ResourceCaps,
            "Plan-13 diagnostic shard is malformed",
        )
        expected = representative_ordinals()[
            self.leader_start:self.leader_start + len(self.rows)
        ]
        _require(tuple(row.root_ordinal for row in self.rows) == expected,
                 "Plan-13 diagnostic rows are gapped or reordered")
        _require(all(
            row.core_transitions <= self.caps.maximum_core_transitions
            and row.index_query_count <= self.caps.maximum_index_queries
            and row.distance12_concrete_incidence_count
            <= self.caps.maximum_diagnostic_incidences
            for row in self.rows
        ), "Plan-13 diagnostic row exceeds its cap profile")

    @property
    def complete(self) -> bool:
        return len(self.rows) == self.leader_stop - self.leader_start

    @property
    def next_leader_index(self) -> int:
        return self.leader_start + len(self.rows)

    @property
    def rows_sha256(self) -> str:
        return stable_digest({
            "schema": "plan13_diagnostic_rows_v1",
            "configuration_sha256": self.caps.configuration_sha256,
            "support_campaign_rows_sha256": self.support_campaign_rows_sha256,
            "leader_interval": [self.leader_start, self.leader_stop],
            "rows": [row.to_data() for row in self.rows],
        })

    @property
    def frontier(self) -> Plan13CampaignFrontier | None:
        if self.complete:
            return None
        return Plan13CampaignFrontier(
            "diagnostic", self.leader_start, self.leader_stop,
            self.next_leader_index, self.rows_sha256,
            self.caps.configuration_sha256,
        )

    @property
    def aggregates(self) -> dict[str, int]:
        fields = (
            "total_core_count", "processed_core_count",
            "permanent_pruned_core_count", "visited_leaf_count",
            "retained_core_count", "oriented_concrete_count",
            "distance12_shadow_incidence_count",
            "distance12_concrete_incidence_count", "core_transitions",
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
            "schema": "plan13_diagnostic_shard_v1",
            "leader_interval": [self.leader_start, self.leader_stop],
            "support_campaign_rows_sha256": self.support_campaign_rows_sha256,
            "caps": self.caps.to_data(),
            "configuration_sha256": self.caps.configuration_sha256,
            "row_fields": list(DIAGNOSTIC_ROW_FIELDS),
            "rows": [row.to_data() for row in self.rows],
            "rows_sha256": self.rows_sha256,
            "aggregates": self.aggregates,
            "complete": self.complete,
            "frontier": None if self.frontier is None else self.frontier.to_data(),
            "partial_rows_count_as_teachers": False,
            "diagnostic_is_support_evidence": False,
        }
        payload["shard_sha256"] = stable_digest(payload)
        return payload

    @classmethod
    def from_data(cls, value: object) -> "Plan13DiagnosticShard":
        required = {
            "schema", "leader_interval", "support_campaign_rows_sha256",
            "caps", "configuration_sha256", "row_fields", "rows",
            "rows_sha256", "aggregates", "complete", "frontier",
            "partial_rows_count_as_teachers", "diagnostic_is_support_evidence",
            "shard_sha256",
        }
        _require(type(value) is dict and set(value) == required
                 and value["schema"] == "plan13_diagnostic_shard_v1"
                 and value["row_fields"] == list(DIAGNOSTIC_ROW_FIELDS)
                 and value["partial_rows_count_as_teachers"] is False
                 and value["diagnostic_is_support_evidence"] is False
                 and type(value["rows"]) in (list, tuple),
                 "Plan-13 diagnostic shard schema changed")
        interval = value["leader_interval"]
        _require(type(interval) in (list, tuple) and len(interval) == 2,
                 "Plan-13 diagnostic interval is malformed")
        caps = Plan13ResourceCaps.from_data(value["caps"])
        rows = tuple(
            Plan13DiagnosticRow.from_data(row) for row in value["rows"]
        )
        shard = cls(
            interval[0], interval[1], rows,
            value["support_campaign_rows_sha256"], caps,
        )
        payload = dict(value)
        claimed = payload.pop("shard_sha256")
        _require(
            value["configuration_sha256"] == caps.configuration_sha256
            and value["rows_sha256"] == shard.rows_sha256
            and value["aggregates"] == shard.aggregates
            and value["complete"] == shard.complete
            and value["frontier"]
            == (None if shard.frontier is None else shard.frontier.to_data())
            and claimed == stable_digest(payload),
            "Plan-13 diagnostic shard differs from its literal rows",
        )
        return shard


def combine_campaign_shards(
    shards: Iterable[Plan13CampaignShard],
) -> Plan13CampaignShard:
    typed = tuple(shards)
    _require(typed and all(type(row) is Plan13CampaignShard for row in typed),
             "Plan-13 support combiner needs typed shards")
    _require(all(shard.complete for shard in typed[:-1]),
             "a frontier-bearing support shard may only be final")
    for left, right in zip(typed, typed[1:]):
        _require(left.leader_stop == right.leader_start,
                 "Plan-13 support shards have a gap, overlap, or reordering")
        _require(left.caps == right.caps,
                 "Plan-13 support shards use mixed cap profiles")
    return Plan13CampaignShard(
        typed[0].leader_start, typed[-1].leader_stop,
        tuple(row for shard in typed for row in shard.rows), typed[0].caps,
    )


def combine_diagnostic_shards(
    shards: Iterable[Plan13DiagnosticShard],
) -> Plan13DiagnosticShard:
    typed = tuple(shards)
    _require(typed and all(type(row) is Plan13DiagnosticShard for row in typed),
             "Plan-13 diagnostic combiner needs typed shards")
    _require(all(shard.complete for shard in typed[:-1]),
             "a frontier-bearing diagnostic shard may only be final")
    for left, right in zip(typed, typed[1:]):
        _require(left.leader_stop == right.leader_start,
                 "Plan-13 diagnostic shards have a gap or overlap")
        _require(left.caps == right.caps
                 and left.support_campaign_rows_sha256
                 == right.support_campaign_rows_sha256,
                 "Plan-13 diagnostic shards use mixed support/cap bindings")
    return Plan13DiagnosticShard(
        typed[0].leader_start, typed[-1].leader_stop,
        tuple(row for shard in typed for row in shard.rows),
        typed[0].support_campaign_rows_sha256, typed[0].caps,
    )


def _transport_coverage_ok() -> tuple[bool, str]:
    transport = root_transport_report()
    orbit_counts = Counter(
        item.representative_ordinal for item in anchor_root_transports()
    )
    return (
        transport["root_count"] == PLAN13_ROOT_COUNT
        and transport["orbit_count"] == PLAN13_REPRESENTATIVE_COUNT
        and len(orbit_counts) == PLAN13_REPRESENTATIVE_COUNT
        and sum(orbit_counts.values()) == PLAN13_ROOT_COUNT,
        transport["transport_sha256"],
    )


def complete_coverage_report(
    shard: Plan13CampaignShard,
) -> dict[str, object]:
    _require(type(shard) is Plan13CampaignShard,
             "Plan-13 coverage needs a support shard")
    transport_ok, transport_sha256 = _transport_coverage_ok()
    structural = (
        shard.complete and shard.leader_start == 0
        and shard.leader_stop == PLAN13_REPRESENTATIVE_COUNT
        and len(shard.rows) == PLAN13_REPRESENTATIVE_COUNT
    )
    frozen = (
        _is_digest(PLAN13_DOCUMENTED_ROWS_SHA256)
        and shard.rows_sha256 == PLAN13_DOCUMENTED_ROWS_SHA256
    )
    complete = structural and frozen and transport_ok
    payload: dict[str, object] = {
        "kind": "plan13_complete_support_coverage_v1",
        "representative_count": len(shard.rows),
        "required_representative_count": PLAN13_REPRESENTATIVE_COUNT,
        "covered_raw_root_count": PLAN13_ROOT_COUNT if complete else 0,
        "required_raw_root_count": PLAN13_ROOT_COUNT,
        "representative_sha256": PLAN13_REPRESENTATIVE_SHA256,
        "transport_sha256": transport_sha256,
        "structurally_complete": structural,
        "frozen_full_row_binding": frozen,
        "complete": complete,
        "partial_intervals_transported": False,
        "execution_counters_transported": False,
    }
    payload["coverage_sha256"] = stable_digest(payload)
    return payload


def diagnostic_coverage_report(
    support: Plan13CampaignShard,
    diagnostic: Plan13DiagnosticShard | None,
) -> dict[str, object]:
    _require(type(support) is Plan13CampaignShard
             and (diagnostic is None
                  or type(diagnostic) is Plan13DiagnosticShard),
             "Plan-13 diagnostic coverage inputs are malformed")
    support_coverage = complete_coverage_report(support)
    support_family_closed = bool(
        support_coverage["complete"]
        and support.aggregates["GF2_support_word_count"] == 0
    )
    structural = bool(
        diagnostic is not None and diagnostic.complete
        and diagnostic.leader_start == 0
        and diagnostic.leader_stop == PLAN13_REPRESENTATIVE_COUNT
        and len(diagnostic.rows) == PLAN13_REPRESENTATIVE_COUNT
        and diagnostic.support_campaign_rows_sha256 == support.rows_sha256
    )
    frozen = bool(
        diagnostic is not None
        and _is_digest(PLAN13_DOCUMENTED_DIAGNOSTIC_ROWS_SHA256)
        and diagnostic.rows_sha256
        == PLAN13_DOCUMENTED_DIAGNOSTIC_ROWS_SHA256
    )
    complete = support_family_closed and structural and frozen
    payload: dict[str, object] = {
        "kind": "plan13_complete_diagnostic_coverage_v1",
        "representative_count": 0 if diagnostic is None else len(diagnostic.rows),
        "required_representative_count": PLAN13_REPRESENTATIVE_COUNT,
        "support_campaign_rows_sha256": support.rows_sha256,
        "support_family_closed": support_family_closed,
        "structurally_complete": structural,
        "frozen_full_row_binding": frozen,
        "complete": complete,
        "diagnostic_is_support_evidence": False,
    }
    payload["coverage_sha256"] = stable_digest(payload)
    return payload


STEERING_DECISIONS = (
    "classify_rational_repeated_port_hit",
    "complete_repeated_port_coefficients",
    "scope_support_wall_enlargement",
    "finish_radius12_diagnostic",
    "scope_bounded_junction_teacher",
    "continue_repeated_port_campaign",
)


@dataclass(frozen=True, slots=True)
class Plan13SteeringRecord:
    manifest_id: str
    campaign_rows_sha256: str
    support_coverage_sha256: str
    support_coverage_complete: bool
    diagnostic_coverage_sha256: str
    diagnostic_coverage_complete: bool
    GF2_support_word_count: int
    coefficient_positive_count: int
    coefficient_negative_count: int
    coefficient_unknown_count: int
    coefficient_complete: bool
    decision: str

    def __post_init__(self) -> None:
        _require(
            all(_is_digest(value) for value in (
                self.manifest_id, self.campaign_rows_sha256,
                self.support_coverage_sha256,
                self.diagnostic_coverage_sha256,
            ))
            and type(self.support_coverage_complete) is bool
            and type(self.diagnostic_coverage_complete) is bool
            and type(self.coefficient_complete) is bool
            and all(type(value) is int and value >= 0 for value in (
                self.GF2_support_word_count,
                self.coefficient_positive_count,
                self.coefficient_negative_count,
                self.coefficient_unknown_count,
            ))
            and self.decision in STEERING_DECISIONS,
            "Plan-13 steering evidence is malformed",
        )
        expected = self.derived_decision(
            self.support_coverage_complete,
            self.diagnostic_coverage_complete,
            self.GF2_support_word_count,
            self.coefficient_positive_count,
            self.coefficient_unknown_count,
            self.coefficient_complete,
        )
        _require(self.decision == expected,
                 "Plan-13 decision is not derived from exact evidence")

    @staticmethod
    def derived_decision(
        support_complete: bool,
        diagnostic_complete: bool,
        support_count: int,
        positive_count: int,
        unknown_count: int,
        coefficient_complete: bool,
    ) -> str:
        if positive_count:
            return "classify_rational_repeated_port_hit"
        if support_count:
            if not coefficient_complete or unknown_count:
                return "complete_repeated_port_coefficients"
            if support_complete:
                return "scope_support_wall_enlargement"
            return "continue_repeated_port_campaign"
        if support_complete:
            if diagnostic_complete:
                return "scope_bounded_junction_teacher"
            return "finish_radius12_diagnostic"
        return "continue_repeated_port_campaign"

    def to_data(self) -> dict[str, object]:
        payload = {
            "schema": "plan13_steering_v1",
            "manifest_id": self.manifest_id,
            "campaign_rows_sha256": self.campaign_rows_sha256,
            "support_coverage_sha256": self.support_coverage_sha256,
            "support_coverage_complete": self.support_coverage_complete,
            "diagnostic_coverage_sha256": self.diagnostic_coverage_sha256,
            "diagnostic_coverage_complete": self.diagnostic_coverage_complete,
            "GF2_support_word_count": self.GF2_support_word_count,
            "coefficient_positive_count": self.coefficient_positive_count,
            "coefficient_negative_count": self.coefficient_negative_count,
            "coefficient_unknown_count": self.coefficient_unknown_count,
            "coefficient_complete": self.coefficient_complete,
            "decision": self.decision,
            "decision_count": 1,
        }
        payload["steering_sha256"] = stable_digest(payload)
        return payload

    @classmethod
    def from_data(cls, value: object) -> "Plan13SteeringRecord":
        required = {
            "schema", "manifest_id", "campaign_rows_sha256",
            "support_coverage_sha256", "support_coverage_complete",
            "diagnostic_coverage_sha256", "diagnostic_coverage_complete",
            "GF2_support_word_count", "coefficient_positive_count",
            "coefficient_negative_count", "coefficient_unknown_count",
            "coefficient_complete", "decision", "decision_count",
            "steering_sha256",
        }
        _require(type(value) is dict and set(value) == required
                 and value["schema"] == "plan13_steering_v1"
                 and value["decision_count"] == 1,
                 "Plan-13 steering schema changed")
        payload = dict(value)
        claimed = payload.pop("steering_sha256")
        _require(_is_digest(claimed) and claimed == stable_digest(payload),
                 "Plan-13 steering digest changed")
        try:
            return cls(
                value["manifest_id"], value["campaign_rows_sha256"],
                value["support_coverage_sha256"],
                value["support_coverage_complete"],
                value["diagnostic_coverage_sha256"],
                value["diagnostic_coverage_complete"],
                value["GF2_support_word_count"],
                value["coefficient_positive_count"],
                value["coefficient_negative_count"],
                value["coefficient_unknown_count"],
                value["coefficient_complete"], value["decision"],
            )
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan13RecordError):
                raise
            raise Plan13RecordError("Plan-13 steering is malformed") from exc


def build_steering_record(
    manifest: Plan13Manifest,
    support: Plan13CampaignShard,
    diagnostic: Plan13DiagnosticShard | None = None,
) -> Plan13SteeringRecord:
    _require(type(manifest) is Plan13Manifest
             and type(support) is Plan13CampaignShard
             and (diagnostic is None
                  or type(diagnostic) is Plan13DiagnosticShard),
             "Plan-13 steering builder inputs are malformed")
    _require(manifest.resource_caps == support.caps
             and (diagnostic is None or diagnostic.caps == support.caps),
             "Plan-13 steering inputs use mixed cap profiles")
    support_coverage = complete_coverage_report(support)
    diagnostic_coverage = diagnostic_coverage_report(support, diagnostic)
    aggregates = support.aggregates
    coefficient_complete = all(row.coefficient_complete for row in support.rows)
    decision = Plan13SteeringRecord.derived_decision(
        support_coverage["complete"], diagnostic_coverage["complete"],
        aggregates["GF2_support_word_count"],
        aggregates["coefficient_positive_count"],
        aggregates["coefficient_unknown_count"], coefficient_complete,
    )
    return Plan13SteeringRecord(
        manifest.manifest_id, support.rows_sha256,
        support_coverage["coverage_sha256"], support_coverage["complete"],
        diagnostic_coverage["coverage_sha256"],
        diagnostic_coverage["complete"],
        aggregates["GF2_support_word_count"],
        aggregates["coefficient_positive_count"],
        aggregates["coefficient_negative_count"],
        aggregates["coefficient_unknown_count"], coefficient_complete,
        decision,
    )


def _documented_support_coverage() -> dict[str, object]:
    transport = root_transport_report()["transport_sha256"]
    payload: dict[str, object] = {
        "kind": "plan13_complete_support_coverage_v1",
        "representative_count": PLAN13_REPRESENTATIVE_COUNT,
        "required_representative_count": PLAN13_REPRESENTATIVE_COUNT,
        "covered_raw_root_count": PLAN13_ROOT_COUNT,
        "required_raw_root_count": PLAN13_ROOT_COUNT,
        "representative_sha256": PLAN13_REPRESENTATIVE_SHA256,
        "transport_sha256": transport,
        "structurally_complete": True,
        "frozen_full_row_binding": True,
        "complete": True,
        "partial_intervals_transported": False,
        "execution_counters_transported": False,
    }
    payload["coverage_sha256"] = stable_digest(payload)
    return payload


def _documented_diagnostic_coverage() -> dict[str, object]:
    payload: dict[str, object] = {
        "kind": "plan13_complete_diagnostic_coverage_v1",
        "representative_count": PLAN13_REPRESENTATIVE_COUNT,
        "required_representative_count": PLAN13_REPRESENTATIVE_COUNT,
        "support_campaign_rows_sha256": PLAN13_DOCUMENTED_ROWS_SHA256,
        "support_family_closed": True,
        "structurally_complete": True,
        "frozen_full_row_binding": True,
        "complete": True,
        "diagnostic_is_support_evidence": False,
    }
    payload["coverage_sha256"] = stable_digest(payload)
    return payload


@dataclass(frozen=True, slots=True)
class Plan13DocumentedOutcome:
    """Strict compact binding of the two complete 653-row campaigns."""

    manifest_id: str
    configuration_sha256: str
    representative_sha256: str
    support_rows_sha256: str
    support_aggregates: tuple[tuple[str, int], ...]
    minimum_distance_histogram: tuple[tuple[int | None, int], ...]
    distance_histogram: tuple[tuple[int, int, int], ...]
    residual_weight_histogram: tuple[tuple[int, int], ...]
    weight_nu222_histogram: tuple[tuple[int, int, int], ...]
    port_oriented_histogram: tuple[tuple[int, int], ...]
    diagnostic_rows_sha256: str
    diagnostic_aggregates: tuple[tuple[str, int], ...]
    support_coverage_sha256: str
    diagnostic_coverage_sha256: str
    transport_sha256: str
    covered_raw_root_count: int
    exact_support_minimum_distance: int
    radius12_teacher_count: int
    decision: str

    def __post_init__(self) -> None:
        support = dict(self.support_aggregates)
        diagnostic = dict(self.diagnostic_aggregates)
        support_coverage = _documented_support_coverage()
        diagnostic_coverage = _documented_diagnostic_coverage()
        _require(
            self.manifest_id == Plan13Manifest().manifest_id
            and self.configuration_sha256
            == Plan13ResourceCaps().configuration_sha256
            and self.representative_sha256 == PLAN13_REPRESENTATIVE_SHA256
            and self.support_rows_sha256 == PLAN13_DOCUMENTED_ROWS_SHA256
            and self.support_aggregates
            == PLAN13_DOCUMENTED_SUPPORT_AGGREGATES
            and self.minimum_distance_histogram
            == PLAN13_DOCUMENTED_MINIMUM_HISTOGRAM
            and sum(count for _, count in self.minimum_distance_histogram)
            == PLAN13_REPRESENTATIVE_COUNT
            and self.distance_histogram
            == PLAN13_DOCUMENTED_DISTANCE_HISTOGRAM
            and all(shadow == concrete for _, shadow, concrete
                    in self.distance_histogram)
            and self.residual_weight_histogram
            == PLAN13_DOCUMENTED_RESIDUAL_HISTOGRAM
            and sum(count for _, count in self.residual_weight_histogram)
            == support["retained_core_count"]
            and self.weight_nu222_histogram
            == PLAN13_DOCUMENTED_WEIGHT_NU222_HISTOGRAM
            and sum(count for _, _, count in self.weight_nu222_histogram)
            == support["retained_core_count"]
            and self.port_oriented_histogram
            == PLAN13_DOCUMENTED_PORT_ORIENTED_HISTOGRAM
            and sum(count for _, count in self.port_oriented_histogram)
            == support["oriented_concrete_count"]
            and self.diagnostic_rows_sha256
            == PLAN13_DOCUMENTED_DIAGNOSTIC_ROWS_SHA256
            and self.diagnostic_aggregates
            == PLAN13_DOCUMENTED_DIAGNOSTIC_AGGREGATES
            and self.support_coverage_sha256
            == support_coverage["coverage_sha256"]
            and self.diagnostic_coverage_sha256
            == diagnostic_coverage["coverage_sha256"]
            and self.transport_sha256
            == root_transport_report()["transport_sha256"]
            and self.covered_raw_root_count == PLAN13_ROOT_COUNT
            and support["row_count"] == support["completed_root_count"]
            == PLAN13_REPRESENTATIVE_COUNT
            and support["frontier_root_count"] == 0
            and support["processed_core_count"] == support["total_core_count"]
            and support["visited_leaf_count"]
            + support["permanent_pruned_core_count"]
            == support["processed_core_count"]
            and support["oriented_concrete_count"]
            == 6 * support["retained_core_count"]
            and support["radius10_concrete_incidence_count"]
            == support["radius10_shadow_incidence_count"]
            == support["candidate_pair_count"]
            == support["pair_size_compatible_count"]
            == support["pair_xor_low_band_count"]
            == support["flexible_reachable_count"]
            == support["GF2_support_word_count"]
            == support["support_replay_count"]
            == support["coefficient_attempt_count"]
            == support["coefficient_positive_count"]
            == support["coefficient_negative_count"]
            == support["coefficient_unknown_count"] == 0
            and diagnostic["row_count"]
            == diagnostic["completed_root_count"]
            == PLAN13_REPRESENTATIVE_COUNT
            and diagnostic["frontier_root_count"] == 0
            and diagnostic["processed_core_count"]
            == diagnostic["total_core_count"]
            and diagnostic["visited_leaf_count"]
            + diagnostic["permanent_pruned_core_count"]
            == diagnostic["processed_core_count"]
            and diagnostic["oriented_concrete_count"]
            == 6 * diagnostic["retained_core_count"]
            and diagnostic["distance12_concrete_incidence_count"]
            == diagnostic["distance12_shadow_incidence_count"]
            == self.radius12_teacher_count == 0
            and self.exact_support_minimum_distance == 14
            and self.decision == "scope_bounded_junction_teacher",
            "documented Plan-13 outcome is incomplete or inconsistent",
        )

    @property
    def sidecar_sha256(self) -> str:
        return stable_digest(self.to_data())

    def to_data(self) -> dict[str, object]:
        return {
            "schema": "plan13_documented_complete_outcome_v1",
            "manifest_id": self.manifest_id,
            "configuration_sha256": self.configuration_sha256,
            "representative_sha256": self.representative_sha256,
            "support_rows_sha256": self.support_rows_sha256,
            "support_aggregates": dict(self.support_aggregates),
            "minimum_distance_histogram": [
                [distance, count]
                for distance, count in self.minimum_distance_histogram
            ],
            "distance_histogram": [
                list(row) for row in self.distance_histogram
            ],
            "residual_weight_histogram": [
                list(row) for row in self.residual_weight_histogram
            ],
            "weight_nu222_histogram": [
                list(row) for row in self.weight_nu222_histogram
            ],
            "port_oriented_histogram": [
                list(row) for row in self.port_oriented_histogram
            ],
            "diagnostic_rows_sha256": self.diagnostic_rows_sha256,
            "diagnostic_aggregates": dict(self.diagnostic_aggregates),
            "support_coverage_sha256": self.support_coverage_sha256,
            "diagnostic_coverage_sha256": self.diagnostic_coverage_sha256,
            "transport_sha256": self.transport_sha256,
            "covered_raw_root_count": self.covered_raw_root_count,
            "exact_support_minimum_distance": (
                self.exact_support_minimum_distance
            ),
            "radius12_teacher_count": self.radius12_teacher_count,
            "decision": self.decision,
            "full_rows_regenerable_not_embedded": True,
            "execution_counters_transported": False,
        }

    @classmethod
    def from_data(cls, value: object) -> "Plan13DocumentedOutcome":
        expected = set(DOCUMENTED_PLAN13_OUTCOME.to_data())
        _require(type(value) is dict and set(value) == expected
                 and value["schema"]
                 == "plan13_documented_complete_outcome_v1"
                 and value["full_rows_regenerable_not_embedded"] is True
                 and value["execution_counters_transported"] is False,
                 "documented Plan-13 outcome schema changed")
        try:
            return cls(
                value["manifest_id"], value["configuration_sha256"],
                value["representative_sha256"],
                value["support_rows_sha256"],
                tuple(sorted(value["support_aggregates"].items())),
                tuple(tuple(row) for row in value[
                    "minimum_distance_histogram"
                ]),
                tuple(tuple(row) for row in value["distance_histogram"]),
                tuple(tuple(row) for row in value[
                    "residual_weight_histogram"
                ]),
                tuple(tuple(row) for row in value[
                    "weight_nu222_histogram"
                ]),
                tuple(tuple(row) for row in value[
                    "port_oriented_histogram"
                ]),
                value["diagnostic_rows_sha256"],
                tuple(sorted(value["diagnostic_aggregates"].items())),
                value["support_coverage_sha256"],
                value["diagnostic_coverage_sha256"],
                value["transport_sha256"], value["covered_raw_root_count"],
                value["exact_support_minimum_distance"],
                value["radius12_teacher_count"], value["decision"],
            )
        except (TypeError, ValueError) as exc:
            if isinstance(exc, Plan13RecordError):
                raise
            raise Plan13RecordError(
                "documented Plan-13 outcome is malformed"
            ) from exc


DOCUMENTED_PLAN13_OUTCOME = Plan13DocumentedOutcome(
    manifest_id=(
        "e728717e4dd6c490580adad6e53a17a6e4e2e348899524ef0587202a2f8a88ed"
    ),
    configuration_sha256=(
        "fcde2788d20924a75c291dbbb0a1867f646129eb5748851d18967bc98b4bdbca"
    ),
    representative_sha256=PLAN13_REPRESENTATIVE_SHA256,
    support_rows_sha256=PLAN13_DOCUMENTED_ROWS_SHA256,
    support_aggregates=PLAN13_DOCUMENTED_SUPPORT_AGGREGATES,
    minimum_distance_histogram=PLAN13_DOCUMENTED_MINIMUM_HISTOGRAM,
    distance_histogram=PLAN13_DOCUMENTED_DISTANCE_HISTOGRAM,
    residual_weight_histogram=PLAN13_DOCUMENTED_RESIDUAL_HISTOGRAM,
    weight_nu222_histogram=PLAN13_DOCUMENTED_WEIGHT_NU222_HISTOGRAM,
    port_oriented_histogram=PLAN13_DOCUMENTED_PORT_ORIENTED_HISTOGRAM,
    diagnostic_rows_sha256=PLAN13_DOCUMENTED_DIAGNOSTIC_ROWS_SHA256,
    diagnostic_aggregates=PLAN13_DOCUMENTED_DIAGNOSTIC_AGGREGATES,
    support_coverage_sha256=(
        "c0357636712311c1fcd684e636dc04c3e5953c5d55724342f67eb2987edc7a90"
    ),
    diagnostic_coverage_sha256=(
        "c7afd4b1f601f479b8b22aa55e0561a29e7c6a6656674b8695118373e03c64de"
    ),
    transport_sha256=(
        "8d5d900897a19a9569af66e24ef6efee97af04065fad859da4b8da4529b75ee0"
    ),
    covered_raw_root_count=PLAN13_ROOT_COUNT,
    exact_support_minimum_distance=14,
    radius12_teacher_count=0,
    decision="scope_bounded_junction_teacher",
)


__all__ = [
    "DIAGNOSTIC_ROW_FIELDS", "DOCUMENTED_PLAN13_OUTCOME",
    "PLAN13_DIAGNOSTIC_RADIUS",
    "PLAN13_DIAGNOSTIC_THRESHOLD", "PLAN13_DIAGNOSTIC_WEIGHTS",
    "PLAN13_DISTANCE_BANDS", "PLAN13_DOCUMENTED_DIAGNOSTIC_ROWS_SHA256",
    "PLAN13_DOCUMENTED_DISTANCE_HISTOGRAM",
    "PLAN13_DOCUMENTED_MINIMUM_HISTOGRAM",
    "PLAN13_DOCUMENTED_PORT_ORIENTED_HISTOGRAM",
    "PLAN13_DOCUMENTED_RESIDUAL_HISTOGRAM",
    "PLAN13_DOCUMENTED_ROWS_SHA256",
    "PLAN13_DOCUMENTED_WEIGHT_NU222_HISTOGRAM", "PLAN13_FAMILY", "PLAN13_H",
    "PLAN13_RADIUS", "PLAN13_REPRESENTATIVE_COUNT",
    "PLAN13_REPRESENTATIVE_SHA256", "PLAN13_ROOT_COUNT",
    "PLAN13_SCHEMA_VERSION", "PLAN13_SUPPORT_THRESHOLD",
    "PLAN13_SUPPORT_WEIGHTS", "PLAN13_TWO_BUFFER_STATUS", "PLAN13_WEIGHT",
    "ROOT_ROW_FIELDS", "STEERING_DECISIONS", "SUPPORT_AGGREGATE_FIELDS",
    "Plan13CampaignFrontier", "Plan13CampaignShard",
    "Plan13DiagnosticRow", "Plan13DiagnosticShard",
    "Plan13DocumentedOutcome",
    "Plan13IncidenceWitness", "Plan13Manifest", "Plan13RecordError",
    "Plan13ResourceCaps", "Plan13RootRow", "Plan13SteeringRecord",
    "build_steering_record", "combine_campaign_shards",
    "combine_diagnostic_shards", "complete_coverage_report",
    "diagnostic_coverage_report", "representative_ordinals",
    "same_port_catalog_sha256",
]
