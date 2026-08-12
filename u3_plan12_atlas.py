"""Distance attrition atlas and evidence-bound steering for Plan 12.

The atlas is a derived view of compact campaign rows.  Its levels form a
logical implication chain, but their counts deliberately retain different
mathematical units: concrete cores, concrete precursor incidences, decorated
candidate pairs, and canonical support words are not interchangeable.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from plan12_records import (
    Plan12CampaignShard,
    Plan12Manifest,
    Plan12SteeringRecord,
    build_steering_record,
    complete_coverage_report,
)
from u3_branch import stable_digest


ATLAS_LEVELS = (
    "six_core_capacity",
    "precursor_incidence",
    "distinct_goal_candidate_pair",
    "pair_xor_aligned",
    "flexible_reachable",
    "GF2_support",
    "rational_positive",
)

ATLAS_LEVEL_UNITS = {
    "six_core_capacity": "concrete_threshold18_six_cores",
    "precursor_incidence": "concrete_core_buffer_incidences",
    "distinct_goal_candidate_pair": "decorated_source_candidate_pairs",
    "pair_xor_aligned": "decorated_source_candidate_pairs",
    "flexible_reachable": "decorated_source_candidate_pairs",
    "GF2_support": "root_local_canonical_words",
    "rational_positive": "verified_rational_canonical_words",
}


class Plan12AtlasError(ValueError):
    """A Plan-12 atlas level, campaign binding, or implication is invalid."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan12AtlasError(message)


def _level_counts(shard: Plan12CampaignShard) -> tuple[tuple[str, int], ...]:
    aggregate = shard.aggregates
    counts = {
        "six_core_capacity": aggregate["retained_core_count"],
        "precursor_incidence": aggregate[
            "radius11_concrete_incidence_count"
        ],
        "distinct_goal_candidate_pair": aggregate["candidate_pair_count"],
        "pair_xor_aligned": aggregate["pair_xor_aligned_count"],
        "flexible_reachable": aggregate["flexible_reachable_count"],
        "GF2_support": aggregate["GF2_support_word_count"],
        "rational_positive": aggregate["coefficient_positive_count"],
    }
    _require(
        all(type(value) is int and value >= 0 for value in counts.values()),
        "Plan-12 atlas contains a malformed level count",
    )
    # Counts across the first two arrows have different units and need not be
    # numerically monotone.  Nonemptiness, however, must flow backward.
    for earlier, later in zip(ATLAS_LEVELS, ATLAS_LEVELS[1:]):
        _require(
            counts[later] == 0 or counts[earlier] > 0,
            "a Plan-12 atlas level is nonempty without its logical parent",
        )
    _require(
        counts["pair_xor_aligned"]
        <= counts["distinct_goal_candidate_pair"]
        and counts["flexible_reachable"] <= counts["pair_xor_aligned"]
        and counts["rational_positive"] <= counts["GF2_support"],
        "same-unit Plan-12 attrition counts are not monotone",
    )
    return tuple((level, counts[level]) for level in ATLAS_LEVELS)


def _first_levels(
    levels: tuple[tuple[str, int], ...],
) -> tuple[str | None, str | None]:
    counts = dict(levels)
    first = next((level for level in ATLAS_LEVELS if counts[level] > 0), None)
    if first is None:
        return None, None
    start = ATLAS_LEVELS.index(first)
    first_empty = next(
        (level for level in ATLAS_LEVELS[start + 1:]
         if counts[level] == 0),
        None,
    )
    return first, first_empty


def _distance_histogram(
    shard: Plan12CampaignShard,
) -> tuple[tuple[int, int, int], ...]:
    counts: Counter[int] = Counter()
    concrete: Counter[int] = Counter()
    for row in shard.rows:
        for distance, shadow_count, concrete_count in row.distance_histogram:
            counts[distance] += shadow_count
            concrete[distance] += concrete_count
    return tuple(
        (distance, counts[distance], concrete[distance])
        for distance in sorted(counts)
    )


def _overlap_histogram(
    shard: Plan12CampaignShard,
) -> tuple[tuple[int, int, int, int, int, int], ...]:
    counts: Counter[tuple[int, int, int, int]] = Counter()
    concrete: Counter[tuple[int, int, int, int]] = Counter()
    for row in shard.rows:
        for (residual_weight, buffer_size, overlap, distance,
             shadow_count, concrete_count) in row.overlap_histogram:
            key = (residual_weight, buffer_size, overlap, distance)
            counts[key] += shadow_count
            concrete[key] += concrete_count
    return tuple(
        (*key, counts[key], concrete[key]) for key in sorted(counts)
    )


def _minimum_histogram(
    shard: Plan12CampaignShard,
) -> tuple[tuple[int | None, int], ...]:
    values = Counter(row.threshold18_minimum_distance for row in shard.rows)
    return tuple(sorted(
        values.items(),
        key=lambda item: (-1 if item[0] is None else item[0]),
    ))


@dataclass(frozen=True, slots=True)
class Plan12Atlas:
    """A strict seven-level view derived from one campaign prefix."""

    manifest: Plan12Manifest
    campaign: Plan12CampaignShard
    level_counts: tuple[tuple[str, int], ...]
    first_nonempty_level: str | None
    first_empty_level_after_nonempty: str | None
    distance_histogram: tuple[tuple[int, int, int], ...]
    overlap_histogram: tuple[tuple[int, int, int, int, int, int], ...]
    threshold18_minimum_histogram: tuple[tuple[int | None, int], ...]
    coverage_complete: bool
    global_precursor_lower_bound: int | None
    global_precursor_exact_minimum: int | None
    steering: Plan12SteeringRecord

    def __post_init__(self) -> None:
        _require(
            type(self.manifest) is Plan12Manifest
            and type(self.campaign) is Plan12CampaignShard
            and self.manifest.resource_caps == self.campaign.caps,
            "Plan-12 atlas manifest and campaign are foreign",
        )
        expected_levels = _level_counts(self.campaign)
        expected_first = _first_levels(expected_levels)
        expected_distance = _distance_histogram(self.campaign)
        expected_overlap = _overlap_histogram(self.campaign)
        expected_minima = _minimum_histogram(self.campaign)
        coverage = complete_coverage_report(self.campaign)
        expected_steering = build_steering_record(
            self.manifest, self.campaign,
        )
        attaining_13 = any(
            row.minimum_witness is not None
            and row.minimum_witness.distance == 13
            for row in self.campaign.rows
        )
        expected_lower = (
            13 if coverage["complete"]
            and self.campaign.aggregates[
                "radius11_concrete_incidence_count"
            ] == 0 else None
        )
        expected_exact = 13 if expected_lower == 13 and attaining_13 else None
        _require(
            self.level_counts == expected_levels
            and (self.first_nonempty_level,
                 self.first_empty_level_after_nonempty) == expected_first
            and self.distance_histogram == expected_distance
            and self.overlap_histogram == expected_overlap
            and self.threshold18_minimum_histogram == expected_minima
            and self.coverage_complete == coverage["complete"]
            and self.global_precursor_lower_bound == expected_lower
            and self.global_precursor_exact_minimum == expected_exact
            and self.steering == expected_steering,
            "Plan-12 atlas differs from its literal campaign rows",
        )

    @property
    def atlas_sha256(self) -> str:
        return stable_digest(self._payload())

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan12_distance_attrition_atlas_v1",
            "manifest_id": self.manifest.manifest_id,
            "campaign_rows_sha256": self.campaign.rows_sha256,
            "campaign_interval": [
                self.campaign.leader_start, self.campaign.leader_stop,
            ],
            "committed_representative_count": len(self.campaign.rows),
            "campaign_complete": self.campaign.complete,
            "levels": list(ATLAS_LEVELS),
            "level_counts": dict(self.level_counts),
            "level_count_units": dict(ATLAS_LEVEL_UNITS),
            "first_nonempty_level": self.first_nonempty_level,
            "first_empty_level_after_nonempty": (
                self.first_empty_level_after_nonempty
            ),
            "distance_histogram": [list(row)
                                   for row in self.distance_histogram],
            "overlap_histogram": [list(row)
                                  for row in self.overlap_histogram],
            "threshold18_minimum_histogram": [
                [distance, count]
                for distance, count in self.threshold18_minimum_histogram
            ],
            "coverage_complete": self.coverage_complete,
            "global_precursor_lower_bound": self.global_precursor_lower_bound,
            "global_precursor_exact_minimum": (
                self.global_precursor_exact_minimum
            ),
            "steering": self.steering.to_data(),
            "execution_counters_used_as_mathematical_counts": False,
            "projected_augmentation_used_as_support_count": False,
            "molecule_claimed": False,
            "repeated_port_h8_started": False,
        }

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "plan12_distance_attrition_atlas",
            **self._payload(),
            "atlas_sha256": self.atlas_sha256,
        }


def build_plan12_atlas(
    manifest: Plan12Manifest,
    campaign: Plan12CampaignShard,
) -> Plan12Atlas:
    """Derive the complete atlas; callers cannot supply level outcomes."""

    _require(type(manifest) is Plan12Manifest
             and type(campaign) is Plan12CampaignShard,
             "Plan-12 atlas builder needs a manifest and campaign shard")
    _require(manifest.resource_caps == campaign.caps,
             "Plan-12 atlas manifest and campaign use different caps")
    levels = _level_counts(campaign)
    first, first_empty = _first_levels(levels)
    coverage = complete_coverage_report(campaign)
    steering = build_steering_record(manifest, campaign)
    lower = (
        13 if coverage["complete"]
        and campaign.aggregates["radius11_concrete_incidence_count"] == 0
        else None
    )
    attaining = any(
        row.minimum_witness is not None and row.minimum_witness.distance == 13
        for row in campaign.rows
    )
    return Plan12Atlas(
        manifest,
        campaign,
        levels,
        first,
        first_empty,
        _distance_histogram(campaign),
        _overlap_histogram(campaign),
        _minimum_histogram(campaign),
        coverage["complete"],
        lower,
        13 if lower == 13 and attaining else None,
        steering,
    )


def atlas_summary(atlas: Plan12Atlas) -> dict[str, object]:
    _require(type(atlas) is Plan12Atlas,
             "Plan-12 atlas summary needs a typed atlas")
    return {
        "kind": "plan12_distance_atlas_summary",
        "atlas_sha256": atlas.atlas_sha256,
        "level_counts": dict(atlas.level_counts),
        "level_count_units": dict(ATLAS_LEVEL_UNITS),
        "first_nonempty_level": atlas.first_nonempty_level,
        "first_empty_level_after_nonempty": (
            atlas.first_empty_level_after_nonempty
        ),
        "threshold18_minimum_histogram": {
            "none" if distance is None else str(distance): count
            for distance, count in atlas.threshold18_minimum_histogram
        },
        "global_precursor_lower_bound": atlas.global_precursor_lower_bound,
        "global_precursor_exact_minimum": (
            atlas.global_precursor_exact_minimum
        ),
        "coverage_complete": atlas.coverage_complete,
        "decision": atlas.steering.decision,
        "molecule_claimed": False,
    }


__all__ = [
    "ATLAS_LEVELS", "ATLAS_LEVEL_UNITS", "Plan12Atlas",
    "Plan12AtlasError", "atlas_summary", "build_plan12_atlas",
]
