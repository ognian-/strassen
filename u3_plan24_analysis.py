#!/usr/bin/env python3
"""Pure Plan-24 steering reducer implementing the ordered A--I ladder.

This module intentionally imports no Plan-24 producer.  Coordinators adapt
their live route, service, and frontier records into the small measurements
below, then call :func:`decide_plan25`.  Stable IDs order complete tied
families for serialization; they never select one scientific representative.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Sequence

from plan24_fixture_data import EXPECTED_DIRECT_TRIAL_COUNT
from u3_branch import stable_digest


DECISIONS = tuple("ABCDEFGHI")
DIRECT_MODES = frozenset({"R_then_X", "X_then_R", "atomic"})
PROVIDER_READINESS = frozenset({
    "source_ready", "context_blocked", "no_provider",
    "not_queried_zero_witness",
})
PROVIDER_FAILURES = frozenset({
    "source_missing", "protected_context_blocked", "gauge_mismatch",
    "collision", "extra_output_obstruction", "later_pair_failure",
    "repair_failure",
})

RECOMMENDATIONS = {
    "A": (
        "Resume original-hole ingress/signing only for the complete measured "
        "compatible suffix family."
    ),
    "B": (
        "Ground only the successful literal arm family and retain its "
        "cooutput as part of the gadget grammar."
    ),
    "C": (
        "Ground the corresponding original-hole plus exact inherited-service "
        "obligations and replay only that finite route family."
    ),
    "D": (
        "Resume Plan 24 at the inclusive first-unvisited service join; do not "
        "widen the experiment."
    ),
    "E": (
        "Run one effect-indexed context-lift experiment for exactly the tied "
        "zero-witness obstruction charges."
    ),
    "F": (
        "Resolve the complete tied provider family at its first exact "
        "source/context/gauge/collision/extra-output/downstream/repair failure."
    ),
    "G": (
        "Return to the measured T/clean-R2 bypass instead of deepening this "
        "alphabet."
    ),
    "H": (
        "Synthesize the complete tied suffix-companion family, not the seven "
        "original entrance holes."
    ),
    "I": (
        "Add one bounded composition layer around the complete co-minimal "
        "interface antichain."
    ),
}


class Plan24AnalysisError(ValueError):
    """Measured populations are incomplete, contradictory, or undecidable."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan24AnalysisError(message)


def _valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _ids(values: Iterable[str], *, allow_empty: bool = True) -> tuple[str, ...]:
    rows = tuple(sorted(set(values)))
    _require((allow_empty or bool(rows)) and all(_valid_id(row) for row in rows),
             "measurement contains a malformed stable ID")
    return rows


def _labels(values: Iterable[str]) -> tuple[str, ...]:
    rows = tuple(sorted(set(values)))
    _require(all(type(row) is str and bool(row) for row in rows),
             "measurement contains an empty label")
    return rows


@dataclass(frozen=True, slots=True)
class DirectSuffixSuccess:
    """One eligible direct conditional suffix and its successful variants."""

    route_id: str
    arm_id: str
    arm_kind: str
    mode: str
    successful_variant_ids: tuple[str, ...]

    def __post_init__(self) -> None:
        _require(
            _valid_id(self.route_id) and _valid_id(self.arm_id)
            and self.arm_kind in {"clean", "cooutput"}
            and self.mode in DIRECT_MODES
            and self.successful_variant_ids
            == _ids(self.successful_variant_ids)
            and bool(self.successful_variant_ids) == (self.mode == "atomic"),
            "direct suffix success is malformed or loses atomic variants",
        )

    @classmethod
    def create(
        cls, *, route_id: str, arm_id: str, arm_kind: str, mode: str,
        successful_variant_ids: Sequence[str] = (),
    ) -> "DirectSuffixSuccess":
        return cls(
            route_id, arm_id, arm_kind, mode,
            _ids(successful_variant_ids),
        )

    def to_data(self) -> dict[str, object]:
        return {
            "route_id": self.route_id,
            "arm_id": self.arm_id,
            "arm_kind": self.arm_kind,
            "mode": self.mode,
            "successful_variant_ids": list(self.successful_variant_ids),
        }


@dataclass(frozen=True, slots=True)
class DirectMeasurements:
    completed_trial_count: int
    atomic_variant_replay_complete: bool
    successes: tuple[DirectSuffixSuccess, ...]
    strict_improvement_ids: tuple[str, ...]

    def __post_init__(self) -> None:
        successes = tuple(sorted(self.successes, key=lambda row: row.route_id))
        _require(
            self.completed_trial_count == EXPECTED_DIRECT_TRIAL_COUNT
            and self.atomic_variant_replay_complete is True
            and self.successes == successes
            and len({row.route_id for row in successes}) == len(successes)
            and self.strict_improvement_ids == _ids(self.strict_improvement_ids),
            "the complete 252-trial direct population was not supplied",
        )

    @classmethod
    def create(
        cls, *, completed_trial_count: int = EXPECTED_DIRECT_TRIAL_COUNT,
        atomic_variant_replay_complete: bool = True,
        successes: Sequence[DirectSuffixSuccess] = (),
        strict_improvement_ids: Sequence[str] = (),
    ) -> "DirectMeasurements":
        return cls(
            completed_trial_count,
            atomic_variant_replay_complete,
            tuple(sorted(successes, key=lambda row: row.route_id)),
            _ids(strict_improvement_ids),
        )

    @property
    def clean_successes(self) -> tuple[DirectSuffixSuccess, ...]:
        return tuple(row for row in self.successes if row.arm_kind == "clean")

    @property
    def cooutput_successes(self) -> tuple[DirectSuffixSuccess, ...]:
        return tuple(row for row in self.successes if row.arm_kind == "cooutput")


@dataclass(frozen=True, slots=True)
class ServiceSuffixSuccess:
    result_id: str
    residual_id: str
    service_id: str

    def __post_init__(self) -> None:
        _require(all(_valid_id(row) for row in (
            self.result_id, self.residual_id, self.service_id,
        )), "service suffix success lost its exact route binding")

    def to_data(self) -> dict[str, object]:
        return {
            "result_id": self.result_id,
            "residual_id": self.residual_id,
            "service_id": self.service_id,
        }


@dataclass(frozen=True, slots=True)
class ServiceMeasurements:
    phase_run: bool
    schedule_complete: bool
    positive_residual_replay_complete: bool
    cursor_id: str | None
    successes: tuple[ServiceSuffixSuccess, ...]

    def __post_init__(self) -> None:
        successes = tuple(sorted(self.successes, key=lambda row: row.result_id))
        _require(
            type(self.phase_run) is bool
            and type(self.schedule_complete) is bool
            and type(self.positive_residual_replay_complete) is bool
            and (self.cursor_id is None or _valid_id(self.cursor_id))
            and self.successes == successes
            and len({row.result_id for row in successes}) == len(successes)
            and (
                not self.phase_run
                and not self.schedule_complete
                and not self.positive_residual_replay_complete
                and self.cursor_id is None and not successes
                or self.phase_run
                and not (self.schedule_complete and self.cursor_id is not None)
                and (
                    self.schedule_complete
                    == self.positive_residual_replay_complete
                )
                and (
                    self.schedule_complete or self.cursor_id is not None
                )
            ),
            "service measurement is skipped, complete, or cursored inconsistently",
        )

    @classmethod
    def skipped(cls) -> "ServiceMeasurements":
        return cls(False, False, False, None, ())

    @classmethod
    def create(
        cls, *, schedule_complete: bool,
        positive_residual_replay_complete: bool,
        cursor_id: str | None = None,
        successes: Sequence[ServiceSuffixSuccess] = (),
    ) -> "ServiceMeasurements":
        return cls(
            True, schedule_complete, positive_residual_replay_complete,
            cursor_id,
            tuple(sorted(successes, key=lambda row: row.result_id)),
        )


@dataclass(frozen=True, slots=True)
class FrontierMeasurement:
    """One co-minimal scientific residual with measured provider status."""

    residual_id: str
    missing_count: int
    context_obstruction_charges: tuple[str, ...]
    provider_readiness: str
    provider_route_ids: tuple[str, ...]
    provider_first_failures: tuple[str, ...]
    nontrivial_atomic_interface: bool

    def __post_init__(self) -> None:
        zero = self.missing_count == 0
        has_provider = self.provider_readiness in {
            "source_ready", "context_blocked",
        }
        _require(
            _valid_id(self.residual_id)
            and type(self.missing_count) is int and self.missing_count >= 0
            and self.context_obstruction_charges
            == _labels(self.context_obstruction_charges)
            and self.provider_readiness in PROVIDER_READINESS
            and self.provider_route_ids == _ids(self.provider_route_ids)
            and self.provider_first_failures
            == _labels(self.provider_first_failures)
            and set(self.provider_first_failures) <= PROVIDER_FAILURES
            and type(self.nontrivial_atomic_interface) is bool
            and (
                zero and bool(self.context_obstruction_charges)
                and self.provider_readiness == "not_queried_zero_witness"
                and not self.provider_route_ids
                and not self.provider_first_failures
                or not zero
                and self.provider_readiness != "not_queried_zero_witness"
                and has_provider == bool(self.provider_route_ids)
                and has_provider
                == bool(self.provider_first_failures)
            ),
            "scientific frontier measurement conflates witness and provider states",
        )

    @classmethod
    def create(
        cls, *, residual_id: str, missing_count: int,
        context_obstruction_charges: Sequence[str] = (),
        provider_readiness: str,
        provider_route_ids: Sequence[str] = (),
        provider_first_failures: Sequence[str] = (),
        nontrivial_atomic_interface: bool = False,
    ) -> "FrontierMeasurement":
        return cls(
            residual_id, missing_count,
            _labels(context_obstruction_charges), provider_readiness,
            _ids(provider_route_ids), _labels(provider_first_failures),
            nontrivial_atomic_interface,
        )

    @property
    def zero_witness_obstruction(self) -> bool:
        return self.missing_count == 0

    @property
    def has_endpoint_provider(self) -> bool:
        return self.provider_readiness in {"source_ready", "context_blocked"}

    def to_data(self) -> dict[str, object]:
        return {
            "residual_id": self.residual_id,
            "missing_count": self.missing_count,
            "context_obstruction_charges": list(
                self.context_obstruction_charges
            ),
            "provider_readiness": self.provider_readiness,
            "provider_route_ids": list(self.provider_route_ids),
            "provider_first_failures": list(self.provider_first_failures),
            "nontrivial_atomic_interface": self.nontrivial_atomic_interface,
        }


@dataclass(frozen=True, slots=True)
class SteeringMeasurements:
    direct: DirectMeasurements
    service: ServiceMeasurements
    scientific_frontier: tuple[FrontierMeasurement, ...]

    def __post_init__(self) -> None:
        frontier = tuple(sorted(
            self.scientific_frontier, key=lambda row: row.residual_id,
        ))
        _require(
            type(self.direct) is DirectMeasurements
            and type(self.service) is ServiceMeasurements
            and self.scientific_frontier == frontier
            and len({row.residual_id for row in frontier}) == len(frontier),
            "steering input repeats or misorders scientific frontier rows",
        )

    @classmethod
    def create(
        cls, *, direct: DirectMeasurements, service: ServiceMeasurements,
        scientific_frontier: Sequence[FrontierMeasurement] = (),
    ) -> "SteeringMeasurements":
        return cls(
            direct, service,
            tuple(sorted(scientific_frontier,
                         key=lambda row: row.residual_id)),
        )


@dataclass(frozen=True, slots=True)
class Plan25Recommendation:
    decision: str
    recommendation: str
    trigger_ids: tuple[str, ...]
    retained_route_ids: tuple[str, ...]
    retained_variant_ids: tuple[str, ...]
    retained_arm_ids: tuple[str, ...]
    retained_residual_ids: tuple[str, ...]
    retained_provider_route_ids: tuple[str, ...]
    retained_obstruction_charges: tuple[str, ...]
    retained_provider_failures: tuple[tuple[str, str], ...]
    cursor_id: str | None
    recommendation_id: str

    def __post_init__(self) -> None:
        for values in (
            self.trigger_ids, self.retained_route_ids,
            self.retained_variant_ids, self.retained_arm_ids,
            self.retained_residual_ids,
            self.retained_provider_route_ids,
        ):
            _require(values == _ids(values),
                     "recommendation dropped or duplicated a tied ID")
        failures = tuple(sorted(set(self.retained_provider_failures)))
        _require(
            self.decision in DECISIONS
            and self.recommendation == RECOMMENDATIONS[self.decision]
            and bool(self.trigger_ids)
            and self.retained_obstruction_charges
            == _labels(self.retained_obstruction_charges)
            and self.retained_provider_failures == failures
            and all(_valid_id(residual) and failure in PROVIDER_FAILURES
                    for residual, failure in failures)
            and (self.cursor_id is None or _valid_id(self.cursor_id))
            and (self.decision == "D") == (self.cursor_id is not None)
            and _valid_id(self.recommendation_id)
            and self.recommendation_id == stable_digest(self._payload()),
            "Plan-25 recommendation is not one complete tied decision",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan24_plan25_recommendation_v1",
            "decision": self.decision,
            "recommendation": self.recommendation,
            "trigger_ids": list(self.trigger_ids),
            "retained_route_ids": list(self.retained_route_ids),
            "retained_variant_ids": list(self.retained_variant_ids),
            "retained_arm_ids": list(self.retained_arm_ids),
            "retained_residual_ids": list(self.retained_residual_ids),
            "retained_provider_route_ids": list(
                self.retained_provider_route_ids
            ),
            "retained_obstruction_charges": list(
                self.retained_obstruction_charges
            ),
            "retained_provider_failures": [
                list(row) for row in self.retained_provider_failures
            ],
            "cursor_id": self.cursor_id,
            "exactly_one_recommendation": True,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "recommendation_id": self.recommendation_id}


def _recommendation(
    decision: str, *, trigger_ids: Iterable[str],
    retained_route_ids: Iterable[str] = (),
    retained_variant_ids: Iterable[str] = (),
    retained_arm_ids: Iterable[str] = (),
    retained_residual_ids: Iterable[str] = (),
    retained_provider_route_ids: Iterable[str] = (),
    retained_obstruction_charges: Iterable[str] = (),
    retained_provider_failures: Iterable[tuple[str, str]] = (),
    cursor_id: str | None = None,
) -> Plan25Recommendation:
    triggers = _ids(trigger_ids, allow_empty=False)
    routes = _ids(retained_route_ids)
    variants = _ids(retained_variant_ids)
    arms = _ids(retained_arm_ids)
    residuals = _ids(retained_residual_ids)
    providers = _ids(retained_provider_route_ids)
    charges = _labels(retained_obstruction_charges)
    failures = tuple(sorted(set(retained_provider_failures)))
    payload = {
        "schema": "plan24_plan25_recommendation_v1",
        "decision": decision,
        "recommendation": RECOMMENDATIONS[decision],
        "trigger_ids": list(triggers),
        "retained_route_ids": list(routes),
        "retained_variant_ids": list(variants),
        "retained_arm_ids": list(arms),
        "retained_residual_ids": list(residuals),
        "retained_provider_route_ids": list(providers),
        "retained_obstruction_charges": list(charges),
        "retained_provider_failures": [list(row) for row in failures],
        "cursor_id": cursor_id,
        "exactly_one_recommendation": True,
    }
    return Plan25Recommendation(
        decision, RECOMMENDATIONS[decision], triggers, routes, variants,
        arms, residuals, providers, charges, failures, cursor_id,
        stable_digest(payload),
    )


def decide_plan25(measurements: SteeringMeasurements) -> Plan25Recommendation:
    """Return the first matching, mutually exclusive Plan-24 decision A--I."""

    _require(type(measurements) is SteeringMeasurements,
             "decision input was not adapted to SteeringMeasurements")
    direct = measurements.direct
    service = measurements.service
    frontier = measurements.scientific_frontier

    if direct.successes:
        _require(not service.phase_run,
                 "service phase ran despite a complete direct suffix")
        all_route_ids = tuple(row.route_id for row in direct.successes)
        all_variant_ids = tuple(
            variant for row in direct.successes
            for variant in row.successful_variant_ids
        )
        all_arm_ids = tuple(row.arm_id for row in direct.successes)
        if direct.clean_successes:
            return _recommendation(
                "A",
                trigger_ids=(row.route_id for row in direct.clean_successes),
                retained_route_ids=all_route_ids,
                retained_variant_ids=all_variant_ids,
                retained_arm_ids=all_arm_ids,
            )
        _require(direct.cooutput_successes,
                 "direct success belongs to no declared arm kind")
        return _recommendation(
            "B",
            trigger_ids=(row.route_id for row in direct.cooutput_successes),
            retained_route_ids=(row.route_id
                                for row in direct.cooutput_successes),
            retained_variant_ids=(
                variant for row in direct.cooutput_successes
                for variant in row.successful_variant_ids
            ),
            retained_arm_ids=(row.arm_id for row in direct.cooutput_successes),
        )

    _require(service.phase_run,
             "direct closure failed but the one-service phase was not measured")
    if service.schedule_complete and service.successes:
        return _recommendation(
            "C",
            trigger_ids=(row.result_id for row in service.successes),
            retained_route_ids=(row.result_id for row in service.successes),
            retained_residual_ids=(row.residual_id for row in service.successes),
            retained_provider_route_ids=(row.service_id
                                         for row in service.successes),
        )
    if service.cursor_id is not None:
        # An inclusive cursor precedes every negative inference, even if the
        # processed prefix already contains an interesting partial success.
        return _recommendation(
            "D", trigger_ids=(service.cursor_id,), cursor_id=service.cursor_id,
            retained_route_ids=(row.result_id for row in service.successes),
            retained_residual_ids=(row.residual_id for row in service.successes),
            retained_provider_route_ids=(row.service_id
                                         for row in service.successes),
        )

    _require(
        service.schedule_complete
        and service.positive_residual_replay_complete,
        "negative steering requires complete positive-residual service replay",
    )
    _require(not service.successes,
             "a complete service success should have selected Decision C")
    _require(frontier,
             "no success or cursor exists, but the scientific frontier is empty")

    zero_rows = tuple(row for row in frontier
                      if row.zero_witness_obstruction)
    if zero_rows:
        return _recommendation(
            "E",
            trigger_ids=(row.residual_id for row in zero_rows),
            retained_residual_ids=(row.residual_id for row in zero_rows),
            retained_obstruction_charges=(
                charge for row in zero_rows
                for charge in row.context_obstruction_charges
            ),
        )

    provider_rows = tuple(row for row in frontier
                          if row.has_endpoint_provider)
    if provider_rows:
        return _recommendation(
            "F",
            trigger_ids=(row.residual_id for row in provider_rows),
            retained_residual_ids=(row.residual_id for row in provider_rows),
            retained_provider_route_ids=(
                provider for row in provider_rows
                for provider in row.provider_route_ids
            ),
            retained_provider_failures=(
                (row.residual_id, failure)
                for row in provider_rows
                for failure in row.provider_first_failures
            ),
        )

    if not direct.strict_improvement_ids:
        return _recommendation(
            "G",
            trigger_ids=(row.residual_id for row in frontier),
            retained_residual_ids=(row.residual_id for row in frontier),
        )

    ordinary_singletons = all(
        row.missing_count == 1
        and row.provider_readiness == "no_provider"
        and not row.nontrivial_atomic_interface
        for row in frontier
    )
    if ordinary_singletons:
        return _recommendation(
            "H",
            trigger_ids=(row.residual_id for row in frontier),
            retained_residual_ids=(row.residual_id for row in frontier),
        )

    composition_rows = tuple(
        row for row in frontier
        if row.missing_count > 1 or row.nontrivial_atomic_interface
    )
    if composition_rows:
        return _recommendation(
            "I",
            trigger_ids=(row.residual_id for row in composition_rows),
            retained_residual_ids=(row.residual_id for row in frontier),
        )
    raise Plan24AnalysisError(
        "complete measurements match no disjoint Plan-25 decision"
    )


def analysis_report(measurements: SteeringMeasurements) -> dict[str, object]:
    """Serialize exactly one recommendation for the coordinator/report."""

    return decide_plan25(measurements).to_data()


__all__ = [
    "DECISIONS", "DirectMeasurements", "DirectSuffixSuccess",
    "FrontierMeasurement", "Plan24AnalysisError", "Plan25Recommendation",
    "PROVIDER_FAILURES", "PROVIDER_READINESS", "RECOMMENDATIONS",
    "ServiceMeasurements", "ServiceSuffixSuccess", "SteeringMeasurements",
    "analysis_report", "decide_plan25",
]
