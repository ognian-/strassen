#!/usr/bin/env python3
"""Immutable measurements and the unique successor decision for Plan 28."""

from __future__ import annotations

from dataclasses import dataclass

from plan28_fixture_data import PLAN28_RECOMMENDATIONS
from u3_branch import stable_digest


class Plan28AnalysisRecordError(ValueError):
    """A measurement or Plan-29 decision is incomplete or inconsistent."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan28AnalysisRecordError(message)


@dataclass(frozen=True, slots=True)
class Plan28Measurements:
    families: int
    unit_decoded: int
    localized: int
    deficient: int
    minimum_width: int | None
    maximum_width: int | None
    bridges: int
    source_ready: int
    materialized: int
    complete_routes: int
    ambiguity_total: int
    ambiguities: int
    replay_exhausted: int
    chart_exhausted: bool
    exhausted_selectors: int
    selector_outcomes: int
    strict_full_strata: int
    exceptional_target_hits: int
    family_separator_count: int
    width_exit_count: int
    useful_compression_count: int
    measurement_id: str = ""

    @classmethod
    def create(cls, **values: object) -> "Plan28Measurements":
        row = object.__new__(cls)
        for name in cls.__dataclass_fields__:  # type: ignore[attr-defined]
            if name != "measurement_id":
                object.__setattr__(row, name, values[name])
        object.__setattr__(row, "measurement_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    def __post_init__(self) -> None:
        counts = (
            self.families, self.unit_decoded, self.localized, self.deficient,
            self.bridges, self.source_ready, self.materialized,
            self.complete_routes, self.ambiguities, self.exhausted_selectors,
            self.ambiguity_total, self.replay_exhausted,
            self.selector_outcomes, self.strict_full_strata,
            self.exceptional_target_hits, self.family_separator_count,
            self.width_exit_count, self.useful_compression_count,
        )
        _require(all(type(value) is int and value >= 0 for value in counts),
                 "Plan-28 measurements contain a negative/nonintegral count")
        _require(self.unit_decoded + self.localized + self.deficient
                 <= self.families,
                 "decoder classes exceed the family population")
        _require(self.complete_routes <= self.materialized <= self.source_ready
                 <= self.bridges,
                 "bridge endpoint populations are not nested")
        _require(self.exhausted_selectors <= self.selector_outcomes,
                 "resource exits exceed selector outcomes")
        _require(self.ambiguities <= self.ambiguity_total,
                 "nontrivial ambiguities exceed the complete ambiguity atlas")
        _require(type(self.chart_exhausted) is bool,
                 "chart exhaustion is not an explicit Boolean")
        _require(
            (self.minimum_width is None and self.maximum_width is None)
            or (
                type(self.minimum_width) is int
                and type(self.maximum_width) is int
                and 0 <= self.minimum_width <= self.maximum_width
            ),
            "interface width range is malformed",
        )
        _require(self.measurement_id == stable_digest(self._payload()),
                 "measurement digest does not bind the values")

    @property
    def vector(self) -> tuple[tuple[str, int], ...]:
        return (
            ("F", self.families), ("U", self.unit_decoded),
            ("R", self.localized), ("C", self.deficient),
            # Plan 28 defines W as the smallest observed successful/failed
            # causal bag.  The maximum remains a separately serialized range
            # endpoint and must not silently replace that statistic.
            ("W", 0 if self.minimum_width is None else self.minimum_width),
            ("B", self.bridges), ("S", self.source_ready),
            ("M", self.materialized), ("Z", self.complete_routes),
            ("L", self.ambiguities), ("X", self.exhausted_selectors),
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan28_measurements_v2",
            "vector": [list(row) for row in self.vector],
            "minimum_width": self.minimum_width,
            "maximum_width": self.maximum_width,
            "ambiguity_total": self.ambiguity_total,
            "replay_exhausted": self.replay_exhausted,
            "chart_exhausted": self.chart_exhausted,
            "selector_outcomes": self.selector_outcomes,
            "strict_full_strata": self.strict_full_strata,
            "exceptional_target_hits": self.exceptional_target_hits,
            "family_separator_count": self.family_separator_count,
            "width_exit_count": self.width_exit_count,
            "useful_compression_count": self.useful_compression_count,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "measurement_id": self.measurement_id}


@dataclass(frozen=True, slots=True)
class Plan29Decision:
    code: str
    recommendation: str
    complete: bool
    reason: str
    measurement_id: str
    outcome_ids: tuple[str, ...]
    decision_id: str = ""

    @classmethod
    def create(cls, **values: object) -> "Plan29Decision":
        row = object.__new__(cls)
        for name in cls.__dataclass_fields__:  # type: ignore[attr-defined]
            if name != "decision_id":
                object.__setattr__(row, name, values[name])
        object.__setattr__(row, "decision_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    def __post_init__(self) -> None:
        _require(self.code in tuple("PABCDEFGH"), "unknown Plan-29 decision")
        _require(self.recommendation in PLAN28_RECOMMENDATIONS,
                 "unknown Plan-29 recommendation")
        _require(type(self.complete) is bool and bool(self.reason),
                 "decision lacks completion status or reason")
        _require(len(self.measurement_id) == 64 and self.outcome_ids
                 == tuple(sorted(set(self.outcome_ids))),
                 "decision lacks canonical measurement/outcome binding")
        _require(self.decision_id == stable_digest(self._payload()),
                 "decision digest does not bind the recommendation")

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan28_plan29_decision_v1", "code": self.code,
            "recommendation": self.recommendation, "complete": self.complete,
            "reason": self.reason, "measurement_id": self.measurement_id,
            "outcome_ids": list(self.outcome_ids),
        }

    def to_data(self) -> dict[str, object]:
        return {
            **self._payload(), "decision_id": self.decision_id,
            "exactly_one_recommendation": True,
        }


__all__ = [
    "Plan28AnalysisRecordError", "Plan28Measurements", "Plan29Decision",
]
