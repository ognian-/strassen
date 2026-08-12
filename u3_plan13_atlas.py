"""Strict attrition/distance atlas and one-decision steering for Plan 13.

The implication chain keeps its units explicit.  In particular the enormous
mask-forgetting projection is a conservation population, oriented cores are
concrete six-term objects, incidences and pairs are decorated source rows,
and support entries are deduplicated literal words.  Numerical monotonicity
is enforced only between levels with the same unit.

The exact distance-12 diagnostic shell is deliberately outside the support
chain.  It may teach a later junction campaign after a complete support miss;
it is never counted as a support or called a molecule.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from plan13_records import (
    PLAN13_REPRESENTATIVE_COUNT,
    Plan13CampaignShard,
    Plan13DiagnosticShard,
    Plan13Manifest,
    Plan13SteeringRecord,
    STEERING_DECISIONS,
    build_steering_record,
    complete_coverage_report,
    diagnostic_coverage_report,
)
from u3_branch import stable_digest


PROJECTED_REPEATED_PORT_POPULATION = 586_040_942_026_368

ATLAS_LEVELS = (
    "projected_repeated_port",
    "threshold16_oriented_core",
    "radius10_candidate_incidence",
    "canonical_distinct_goal_pair",
    "pair_size_compatible",
    "pair_xor_low_band",
    "flexible_reachable",
    "GF2_support",
    "rational_positive",
)

ATLAS_LEVEL_UNITS = {
    "projected_repeated_port": "mask_forgetting_role_assignments",
    "threshold16_oriented_core": "concrete_oriented_six_cores",
    "radius10_candidate_incidence": "concrete_core_candidate_incidences",
    "canonical_distinct_goal_pair": "decorated_source_candidate_pairs",
    "pair_size_compatible": "decorated_source_candidate_pairs",
    "pair_xor_low_band": "decorated_source_candidate_pairs",
    "flexible_reachable": "decorated_source_candidate_pairs",
    "GF2_support": "root_local_deduplicated_literal_words",
    "rational_positive": "independently_replayed_rational_words",
}

PLAN13_DECISIONS = STEERING_DECISIONS


class Plan13AtlasError(ValueError):
    """An atlas, diagnostic teacher set, or decision is inconsistent."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan13AtlasError(message)


def _level_counts(
    campaign: Plan13CampaignShard,
) -> tuple[tuple[str, int], ...]:
    aggregate = campaign.aggregates
    counts = {
        "projected_repeated_port": PROJECTED_REPEATED_PORT_POPULATION,
        "threshold16_oriented_core": aggregate["oriented_concrete_count"],
        "radius10_candidate_incidence": aggregate[
            "radius10_concrete_incidence_count"
        ],
        "canonical_distinct_goal_pair": aggregate["candidate_pair_count"],
        "pair_size_compatible": aggregate["pair_size_compatible_count"],
        "pair_xor_low_band": aggregate["pair_xor_low_band_count"],
        "flexible_reachable": aggregate["flexible_reachable_count"],
        "GF2_support": aggregate["GF2_support_word_count"],
        "rational_positive": aggregate["coefficient_positive_count"],
    }
    _require(all(type(value) is int and value >= 0 for value in counts.values()),
             "Plan-13 atlas has a malformed population")
    for earlier, later in zip(ATLAS_LEVELS, ATLAS_LEVELS[1:]):
        _require(counts[later] == 0 or counts[earlier] > 0,
                 "an atlas level is nonempty without its logical parent")
    pair_levels = (
        "canonical_distinct_goal_pair", "pair_size_compatible",
        "pair_xor_low_band", "flexible_reachable",
    )
    _require(all(
        counts[right] <= counts[left]
        for left, right in zip(pair_levels, pair_levels[1:])
    ), "same-unit Plan-13 pair attrition is not monotone")
    _require(counts["rational_positive"] <= counts["GF2_support"],
             "rational positives exceed literal support words")
    return tuple((level, counts[level]) for level in ATLAS_LEVELS)


def _first_empty_after_nonempty(
    levels: tuple[tuple[str, int], ...],
) -> tuple[str | None, str | None]:
    counts = dict(levels)
    first = next((name for name in ATLAS_LEVELS if counts[name] > 0), None)
    if first is None:  # projected population makes this defensive only
        return None, None
    first_index = ATLAS_LEVELS.index(first)
    empty = next(
        (name for name in ATLAS_LEVELS[first_index + 1:]
         if counts[name] == 0),
        None,
    )
    return first, empty


def _distance_histogram(
    campaign: Plan13CampaignShard,
) -> tuple[tuple[int, int, int], ...]:
    shadow: Counter[int] = Counter()
    concrete: Counter[int] = Counter()
    for row in campaign.rows:
        for distance, shadow_count, concrete_count in row.distance_histogram:
            shadow[distance] += shadow_count
            concrete[distance] += concrete_count
    return tuple(
        (distance, shadow[distance], concrete[distance])
        for distance in sorted(shadow)
    )


def _minimum_histogram(
    campaign: Plan13CampaignShard,
) -> tuple[tuple[int | None, int], ...]:
    values = Counter(row.minimum_distance for row in campaign.rows)
    return tuple(sorted(
        values.items(), key=lambda row: (-1 if row[0] is None else row[0]),
    ))


def _diagnostic_histogram(
    diagnostic: Plan13DiagnosticShard | None,
) -> tuple[tuple[int, int, str, int, str, int, int, int], ...]:
    if diagnostic is None:
        return ()
    shadow: Counter[tuple[int, int, str, int, str, int]] = Counter()
    concrete: Counter[tuple[int, int, str, int, str, int]] = Counter()
    for row in diagnostic.rows:
        for entry in row.radius12_shell_histogram:
            key = entry[:6]
            shadow[key] += entry[-2]
            concrete[key] += entry[-1]
    return tuple(
        (*key, shadow[key], concrete[key]) for key in sorted(shadow)
    )


Plan13Decision = Plan13SteeringRecord


@dataclass(frozen=True, slots=True)
class Plan13Atlas:
    manifest: Plan13Manifest
    campaign: Plan13CampaignShard
    diagnostic: Plan13DiagnosticShard | None
    level_counts: tuple[tuple[str, int], ...]
    first_nonempty_level: str | None
    first_empty_level_after_nonempty: str | None
    distance_histogram: tuple[tuple[int, int, int], ...]
    minimum_distance_histogram: tuple[tuple[int | None, int], ...]
    diagnostic_distance12_histogram: tuple[
        tuple[int, int, str, int, str, int, int, int], ...
    ]
    support_coverage_complete: bool
    diagnostic_coverage_complete: bool
    decision: Plan13Decision

    def __post_init__(self) -> None:
        _require(
            type(self.manifest) is Plan13Manifest
            and type(self.campaign) is Plan13CampaignShard
            and (self.diagnostic is None
                 or type(self.diagnostic) is Plan13DiagnosticShard)
            and self.manifest.resource_caps == self.campaign.caps
            and (self.diagnostic is None
                 or self.diagnostic.caps == self.campaign.caps),
            "Plan-13 atlas inputs are foreign or use mixed caps",
        )
        levels = _level_counts(self.campaign)
        first = _first_empty_after_nonempty(levels)
        support = complete_coverage_report(self.campaign)
        diagnostic = diagnostic_coverage_report(
            self.campaign, self.diagnostic,
        )
        expected_decision = build_steering_record(
            self.manifest, self.campaign, self.diagnostic,
        )
        _require(
            self.level_counts == levels
            and (self.first_nonempty_level,
                 self.first_empty_level_after_nonempty) == first
            and self.distance_histogram == _distance_histogram(self.campaign)
            and self.minimum_distance_histogram
            == _minimum_histogram(self.campaign)
            and self.diagnostic_distance12_histogram
            == _diagnostic_histogram(self.diagnostic)
            and self.support_coverage_complete == support["complete"]
            and self.diagnostic_coverage_complete == diagnostic["complete"]
            and self.decision == expected_decision,
            "Plan-13 atlas differs from its literal campaign inputs",
        )

    @property
    def atlas_sha256(self) -> str:
        return stable_digest(self._payload())

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan13_attrition_distance_atlas_v1",
            "manifest_id": self.manifest.manifest_id,
            "campaign_rows_sha256": self.campaign.rows_sha256,
            "diagnostic_rows_sha256": (
                None if self.diagnostic is None else self.diagnostic.rows_sha256
            ),
            "campaign_interval": [
                self.campaign.leader_start, self.campaign.leader_stop,
            ],
            "committed_representative_count": len(self.campaign.rows),
            "required_representative_count": PLAN13_REPRESENTATIVE_COUNT,
            "levels": list(ATLAS_LEVELS),
            "level_counts": dict(self.level_counts),
            "level_count_units": dict(ATLAS_LEVEL_UNITS),
            "first_nonempty_level": self.first_nonempty_level,
            "first_empty_level_after_nonempty": (
                self.first_empty_level_after_nonempty
            ),
            "distance_histogram": [list(row) for row in self.distance_histogram],
            "minimum_distance_histogram": [
                [distance, count]
                for distance, count in self.minimum_distance_histogram
            ],
            "diagnostic_distance12_teacher_histogram": [
                list(row) for row in self.diagnostic_distance12_histogram
            ],
            "support_coverage_complete": self.support_coverage_complete,
            "diagnostic_coverage_complete": self.diagnostic_coverage_complete,
            "decision": self.decision.to_data(),
            "projected_population_used_as_support_count": False,
            "unlike_units_compared_numerically": False,
            "distance12_teacher_is_support": False,
            "distance12_teacher_called_molecule": False,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "atlas_sha256": self.atlas_sha256}


def build_plan13_atlas(
    manifest: Plan13Manifest,
    campaign: Plan13CampaignShard,
    diagnostic: Plan13DiagnosticShard | None = None,
) -> Plan13Atlas:
    """Derive every atlas field and exactly one evidence-bound decision."""

    _require(type(manifest) is Plan13Manifest
             and type(campaign) is Plan13CampaignShard,
             "Plan-13 atlas builder needs typed inputs")
    _require(manifest.resource_caps == campaign.caps,
             "Plan-13 atlas manifest/campaign caps differ")
    levels = _level_counts(campaign)
    first, first_empty = _first_empty_after_nonempty(levels)
    support = complete_coverage_report(campaign)
    diagnostic_coverage = diagnostic_coverage_report(campaign, diagnostic)
    decision = build_steering_record(
        manifest, campaign, diagnostic,
    )
    return Plan13Atlas(
        manifest,
        campaign,
        diagnostic,
        levels,
        first,
        first_empty,
        _distance_histogram(campaign),
        _minimum_histogram(campaign),
        _diagnostic_histogram(diagnostic),
        support["complete"],
        diagnostic_coverage["complete"],
        decision,
    )


def atlas_summary(atlas: Plan13Atlas) -> dict[str, object]:
    _require(type(atlas) is Plan13Atlas,
             "Plan-13 atlas summary needs a typed atlas")
    return {
        "kind": "plan13_attrition_distance_atlas_summary",
        "atlas_sha256": atlas.atlas_sha256,
        "level_counts": dict(atlas.level_counts),
        "level_count_units": dict(ATLAS_LEVEL_UNITS),
        "first_nonempty_level": atlas.first_nonempty_level,
        "first_empty_level_after_nonempty": (
            atlas.first_empty_level_after_nonempty
        ),
        "support_coverage_complete": atlas.support_coverage_complete,
        "diagnostic_coverage_complete": atlas.diagnostic_coverage_complete,
        "diagnostic_distance12_teacher_count": sum(
            row[-1] for row in atlas.diagnostic_distance12_histogram
        ),
        "decision": atlas.decision.decision,
        "decision_count": 1,
        "distance12_teacher_called_molecule": False,
    }


__all__ = [
    "ATLAS_LEVELS", "ATLAS_LEVEL_UNITS", "PLAN13_DECISIONS",
    "PROJECTED_REPEATED_PORT_POPULATION", "Plan13Atlas",
    "Plan13AtlasError", "Plan13Decision", "atlas_summary",
    "build_plan13_atlas",
]
