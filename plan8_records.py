"""Small deterministic records for the fixed-corner Plan-8 campaign.

Plan 8 ended up having a very small real search surface: the strict J.0
family is rejected by an uncovered-boundary identity.  These records retain
the inputs and coverage needed to replay that fact without reproducing the
much larger Plan-7 proof-record layer.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

from plan7_records import target_action_digest
from u3_branch import search_dictionary_digest, stable_digest


PLAN8_SCHEMA_VERSION = 1


class Plan8RecordError(ValueError):
    """A Plan-8 manifest or result record is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan8RecordError(message)


def resource_envelope() -> dict[str, object]:
    """Return the frozen, deliberately modest Plan-8 exploration ceiling."""

    data: dict[str, object] = {
        "schema_version": PLAN8_SCHEMA_VERSION,
        "kind": "plan8_resource_envelope",
        "maximum_aggregate_cpu_hours": 64,
        "maximum_parallel_workers": 8,
        "maximum_peak_rss_bytes_per_worker": 16 * 1024**3,
        "maximum_persistent_bytes": 20 * 1024**3,
        "maximum_atomic_work_unit_seconds": 2 * 60 * 60,
        "maximum_campaign_wall_seconds": 7 * 24 * 60 * 60,
        "limits_end_work_not_mathematical_domains": True,
    }
    data["envelope_id"] = stable_digest(data)
    return data


@dataclass(frozen=True, slots=True)
class Plan8Manifest:
    """The fixed inputs of the strict anchored campaign."""

    dictionary_sha256: str
    target_action_sha256: str
    anchor_sha256: str
    root_order: str = "lexicographic_three_subsets_of_45_low_edges"
    corner: tuple[tuple[int, int], tuple[int, int], tuple[int, int]] = (
        (0, 1), (0, 1), (0, 1)
    )
    schema_version: int = PLAN8_SCHEMA_VERSION

    def __post_init__(self) -> None:
        _require(self.schema_version == PLAN8_SCHEMA_VERSION,
                 "Plan-8 manifest schema changed")
        for label, value in (
            ("dictionary", self.dictionary_sha256),
            ("target action", self.target_action_sha256),
            ("anchor", self.anchor_sha256),
        ):
            _require(type(value) is str and len(value) == 64
                     and all(character in "0123456789abcdef" for character in value),
                     f"{label} digest is malformed")
        _require(self.corner == ((0, 1), (0, 1), (0, 1)),
                 "Plan 8 currently fixes only the base corner")
        _require(self.root_order == "lexicographic_three_subsets_of_45_low_edges",
                 "Plan-8 root ordering changed")

    def _payload(self) -> dict[str, object]:
        return {
            "schema_version": self.schema_version,
            "kind": "plan8_manifest",
            "dictionary_sha256": self.dictionary_sha256,
            "target_action_sha256": self.target_action_sha256,
            "anchor_sha256": self.anchor_sha256,
            "corner": [list(values) for values in self.corner],
            "root_order": self.root_order,
            "mathematical_domain": {
                "anchor": "fixed_exact_embedded_Strassen_point",
                "residual_edges": "distance_one_only",
                "seed_choice": "unique_rectangle_codimension_one",
                "completion": "thirteen_flexible_margin_cover_one_terms",
                "weight": 23,
                "q_goal": 0,
            },
            "resource_envelope": resource_envelope(),
        }

    @property
    def manifest_id(self) -> str:
        return stable_digest(self._payload())

    def to_data(self) -> dict[str, object]:
        data = self._payload()
        data["manifest_id"] = self.manifest_id
        return data


def current_manifest() -> Plan8Manifest:
    """Bind the manifest to the live dictionary, action, and exact anchor."""

    from u3_anchor import fixed_anchor

    return Plan8Manifest(
        search_dictionary_digest(),
        target_action_digest(),
        fixed_anchor().anchor_sha256,
    )


@dataclass(frozen=True, slots=True)
class Plan8SteeringRecord:
    """Compact terminal decision with exact coverage and no hidden pilot claim."""

    manifest_id: str
    root_count: int
    completed_root_count: int
    solution_root_count: int
    decision: str
    reason: str
    evidence: Mapping[str, object]
    schema_version: int = PLAN8_SCHEMA_VERSION

    def __post_init__(self) -> None:
        _require(self.schema_version == PLAN8_SCHEMA_VERSION,
                 "steering schema changed")
        _require(type(self.manifest_id) is str and len(self.manifest_id) == 64,
                 "steering record manifest digest is malformed")
        _require(all(type(value) is int and value >= 0 for value in (
            self.root_count, self.completed_root_count, self.solution_root_count
        )), "steering coverage counts are malformed")
        _require(self.completed_root_count <= self.root_count,
                 "completed roots exceed the declared root population")
        _require(self.solution_root_count <= self.completed_root_count,
                 "solution roots exceed completed roots")
        _require(type(self.decision) is str and self.decision,
                 "steering decision is unnamed")
        _require(type(self.reason) is str and self.reason,
                 "steering reason is unnamed")
        _require(type(self.evidence) is dict,
                 "steering evidence must be a dictionary")

    def _payload(self) -> dict[str, object]:
        return {
            "schema_version": self.schema_version,
            "kind": "plan8_steering_record",
            "manifest_id": self.manifest_id,
            "root_count": self.root_count,
            "completed_root_count": self.completed_root_count,
            "solution_root_count": self.solution_root_count,
            "decision": self.decision,
            "reason": self.reason,
            "evidence": dict(self.evidence),
        }

    @property
    def record_id(self) -> str:
        return stable_digest(self._payload())

    def to_data(self) -> dict[str, object]:
        data = self._payload()
        data["record_id"] = self.record_id
        return data


__all__ = [
    "PLAN8_SCHEMA_VERSION", "Plan8Manifest", "Plan8RecordError",
    "Plan8SteeringRecord", "current_manifest", "resource_envelope",
]
