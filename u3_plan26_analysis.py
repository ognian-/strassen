#!/usr/bin/env python3
"""Residual fronts and the single Plan-27 decision for Plan 26."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Sequence

from u3_branch import stable_digest


DECISION_ORDER = ("P", "A", "B", "C", "D", "E", "F", "G")

PLAN27_RECOMMENDATIONS = {
    "P": "plan27_resume_literal_d602_grounding_cursor",
    "A": "plan27_integrate_complete_cominimal_grounded_k4_family",
    "B": "plan27_solve_grounded_post_k4_tail_frontier",
    "C": "plan27_solve_grounded_k4_input_frontier",
    "D": "plan27_test_bounded_supplier_k4_fused_critical_pairs",
    "E": "plan27_add_one_target_restricted_supplier_layer",
    "F": "plan27_test_rational_nonunit_d602_coefficient_fiber",
    "G": "plan27_widen_one_measured_d602_geometric_axis",
}


class Plan26AnalysisError(ValueError):
    """The measured population or total decision is inconsistent."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan26AnalysisError(message)


@dataclass(frozen=True, slots=True)
class CompressedConnectorResidual:
    relation_id: str
    scope: str
    first_failure: str
    service_count: int
    service_selector: tuple[object, ...]
    demand_id: str
    missing_companion_ids: tuple[str, ...]
    cooutput_ids: tuple[str, ...]
    cost: tuple[int, int, int, int, int]
    residual_id: str

    @property
    def residual(self) -> Mapping[str, object]:
        return {
            "scope": self.scope,
            "service_selector": self.service_selector,
            "demand_id": self.demand_id,
            "missing_companion_ids": self.missing_companion_ids,
            "cooutput_ids": self.cooutput_ids,
            "recoverable_from_connector_atlas": True,
        }

    def to_data(self) -> dict[str, object]:
        return {
            "relation_id": self.relation_id, "scope": self.scope,
            "first_failure": self.first_failure,
            "service_count": self.service_count,
            "service_selector": _freeze(self.service_selector),
            "demand_id": self.demand_id,
            "missing_companion_ids": list(self.missing_companion_ids),
            "cooutput_ids": list(self.cooutput_ids),
            "cost": list(self.cost), "residual_id": self.residual_id,
        }


def _field(value: object, name: str, default: object = None) -> object:
    if isinstance(value, Mapping):
        return value.get(name, default)
    return getattr(value, name, default)


def _rows(value: object, *names: str) -> tuple[object, ...]:
    for name in names:
        raw = _field(value, name)
        if isinstance(raw, (tuple, list)):
            return tuple(raw)
    return ()


def _count(value: object, name: str, rows: tuple[object, ...]) -> int:
    raw = _field(value, name)
    return len(rows) if raw is None else int(raw)


def _freeze(value: object) -> object:
    if value is None or isinstance(value, (str, int, bool, float)):
        return value
    if isinstance(value, Mapping):
        return tuple(sorted((str(key), _freeze(item))
                            for key, item in value.items()))
    if isinstance(value, (tuple, list)):
        return tuple(_freeze(row) for row in value)
    method = getattr(value, "to_data", None)
    if method is not None:
        return _freeze(method())
    if hasattr(value, "term_sha256"):
        return (
            _field(value, "term_sha256"), _field(value, "column"),
            _freeze(_field(value, "factors")),
        )
    return repr(value)


def _residual_key(row: object) -> tuple[object, ...]:
    residual = _field(row, "residual", _field(row, "failure_charge"))
    if not isinstance(residual, Mapping):
        residual = {}
    scope = _field(row, "scope")
    if scope is not None:
        return (
            "connector", _field(row, "relation_id"), scope,
            _field(row, "first_failure"),
            _field(row, "demand_id"),
            _freeze(_field(row, "missing_companion_ids")),
            _freeze(_field(row, "cooutput_ids")),
        )
    owner_state = tuple(sorted(
        (_freeze(item[1]), _freeze(item[2]))
        for item in tuple(residual.get("owner_state", ()))
        if isinstance(item, (tuple, list)) and len(item) >= 3
    ))
    attempted = []
    for _stage, rows in tuple(residual.get("attempted_frontiers", ())):
        attempted.extend((
            _freeze(_field(item, "witness")),
            _freeze(_field(item, "owners")),
        ) for item in rows)
    return (
        "replay",
        _field(row, "first_failure", _field(row, "failed_stage")),
        _freeze(_field(row, "missing_witness_ids",
                       _field(row, "missing_terms"))),
        _freeze(_field(row, "collision_columns")),
        _freeze(residual.get("unfinished_suffix", ())),
        owner_state,
        _freeze(residual.get("resource_state", ())),
        _freeze(residual.get("boundary_entries", ())),
        _freeze(residual.get("goal_pairs", ())),
        tuple(sorted(attempted, key=repr)),
    )


def _cost(row: object) -> tuple[int, ...] | None:
    raw = _field(row, "cost", _field(row, "cost_vector"))
    if not isinstance(raw, (tuple, list)):
        return None
    result = tuple(int(value) for value in raw)
    return result if result and all(value >= 0 for value in result) else None


def co_minimal_residuals(rows: Sequence[object]) -> tuple[object, ...]:
    """Keep all Pareto ties inside the same exact first-failure fibre."""

    groups: dict[tuple[object, ...], list[object]] = {}
    for row in rows:
        groups.setdefault(_residual_key(row), []).append(row)
    retained: list[object] = []
    for key in sorted(groups, key=repr):
        group = groups[key]
        known = [(row, _cost(row)) for row in group]
        for row, cost in known:
            if cost is None or not any(
                other is not None
                and all(left <= right for left, right in zip(other, cost))
                and any(left < right for left, right in zip(other, cost))
                for _, other in known
            ):
                retained.append(row)
    return tuple(retained)


def _connector_residuals(connectors: object) -> tuple[CompressedConnectorResidual, ...]:
    """Expand the compressed coverage *classes*, never millions of rows."""

    service_ids = tuple(_field(connectors, "service_ids", ()))
    universe_id = stable_digest({
        "schema": "plan26_service_universe_v1",
        "service_ids": list(service_ids),
    })
    static = tuple(_field(
        connectors, "static_excluded_service_ids_by_reason", (),
    ))
    static_partition_id = stable_digest({
        "schema": "plan26_static_service_partition_v1",
        "rows": [[reason, list(ids)] for reason, ids in static],
    })
    demands = {
        _field(row, "relation_id"): row
        for row in _rows(connectors, "demands")
    }
    joins = _rows(connectors, "joins")
    result = []

    def add(
        relation_id: str, scope: str, reason: str, count: int,
        selector: Sequence[object],
    ) -> None:
        if count <= 0:
            return
        demand = demands[relation_id]
        missing = tuple(row.term_sha256 for row in _field(
            demand, "missing_companions", (),
        ))
        cooutputs = tuple(row.term_sha256 for row in _field(
            demand, "cooutputs", (),
        ))
        values = {
            "relation_id": relation_id, "scope": scope,
            "first_failure": reason, "service_count": count,
            "service_selector": tuple(selector),
            "demand_id": str(_field(demand, "demand_id")),
            "missing_companion_ids": missing,
            "cooutput_ids": cooutputs,
            "cost": (0 if scope == "identity" else 1,
                     len(missing), len(cooutputs), 0, 1),
        }
        result.append(CompressedConnectorResidual(
            **values, residual_id=stable_digest({
                "schema": "plan26_compressed_connector_residual_v1",
                **values,
            }),
        ))

    static_ids = {identifier for _reason, ids in static for identifier in ids}
    for coverage in _rows(connectors, "coverage"):
        relation_id = str(_field(coverage, "relation_id"))
        identity = str(_field(coverage, "identity_disposition"))
        if identity != "ready":
            add(relation_id, "identity", "identity:" + identity, 1,
                ("identity",))
        for reason, ids in static:
            add(relation_id, "static_service_class", str(reason), len(ids), (
                "service_universe", universe_id, "static_reason", reason,
            ))
        dynamic = tuple(_field(
            coverage, "dynamic_excluded_service_ids_by_reason", (),
        ))
        dynamic_ids = {
            identifier for _reason, ids in dynamic for identifier in ids
        }
        for reason, ids in dynamic:
            add(relation_id, "dynamic_service_class", str(reason), len(ids), (
                "explicit_service_ids", tuple(ids),
            ))
        ready_ids = {
            _field(row, "connector_service_id") for row in joins
            if _field(row, "relation_id") == relation_id
            and _field(row, "connector_service_id") is not None
        }
        default_count = (
            len(service_ids) - len(static_ids) - len(dynamic_ids)
            - len(ready_ids)
        )
        add(
            relation_id, "default_service_class",
            str(_field(coverage, "default_exclusion_reason")), default_count,
            (
                "service_universe", universe_id,
                "minus_static_partition", static_partition_id,
                "minus_dynamic_ids", tuple(sorted(dynamic_ids)),
                "minus_ready_ids", tuple(sorted(ready_ids)),
            ),
        )
    return tuple(sorted(result, key=lambda row: row.residual_id))


@dataclass(frozen=True, slots=True)
class Plan27Decision:
    code: str
    populations: tuple[tuple[str, int], ...]
    recommendation: str
    complete: bool
    frontier_ids: tuple[str, ...]
    decision_id: str

    @classmethod
    def create(
        cls, *, code: str, populations: Mapping[str, int], complete: bool,
        frontier: Sequence[object],
    ) -> "Plan27Decision":
        counts = tuple((name, int(populations[name]))
                       for name in ("I", "E", "S", "M", "K", "Z"))
        frontier_ids = tuple(sorted({str(
            _field(row, "replay_id", _field(
                row, "residual_id", stable_digest(_freeze(row)),
            ))
        ) for row in frontier}))
        payload = {
            "schema": "plan26_plan27_decision_v1", "code": code,
            "populations": [list(row) for row in counts],
            "recommendation": PLAN27_RECOMMENDATIONS[code],
            "complete": complete, "frontier_ids": list(frontier_ids),
        }
        return cls(
            code, counts, PLAN27_RECOMMENDATIONS[code], complete,
            frontier_ids, stable_digest(payload),
        )

    def __post_init__(self) -> None:
        _require(
            self.code in DECISION_ORDER
            and self.recommendation == PLAN27_RECOMMENDATIONS[self.code]
            and self.populations == tuple(sorted(
                self.populations,
                key=lambda row: ("I", "E", "S", "M", "K", "Z").index(
                    row[0]
                ),
            ))
            and all(value >= 0 for _, value in self.populations)
            and self.frontier_ids == tuple(sorted(set(self.frontier_ids)))
            and self.decision_id == stable_digest({
                "schema": "plan26_plan27_decision_v1", "code": self.code,
                "populations": [list(row) for row in self.populations],
                "recommendation": self.recommendation,
                "complete": self.complete,
                "frontier_ids": list(self.frontier_ids),
            }),
            "Plan-27 decision is malformed",
        )

    def to_data(self) -> dict[str, object]:
        return {
            "schema": "plan26_plan27_decision_v1", "decision": self.code,
            "populations": dict(self.populations),
            "recommendation": self.recommendation,
            "exactly_one_recommendation": True, "complete": self.complete,
            "frontier_ids": list(self.frontier_ids),
            "decision_id": self.decision_id,
        }


@dataclass(frozen=True, slots=True)
class Plan26AnalysisAtlas:
    populations: tuple[tuple[str, int], ...]
    complete: bool
    residuals: tuple[object, ...]
    frontier: tuple[object, ...]
    frontiers_by_layer: tuple[tuple[str, tuple[object, ...]], ...]
    decision: Plan27Decision
    analysis_id: str

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        def data(row: object) -> object:
            method = getattr(row, "to_data", None)
            return method() if method is not None else _freeze(row)
        rows = [data(row) for row in self.frontier] if include_rows else []
        return {
            "kind": "plan26_analysis_atlas",
            "populations": dict(self.populations), "complete": self.complete,
            "residual_count": len(self.residuals),
            "frontier_count": len(self.frontier),
            "frontier_rows": rows,
            "frontier_sha256": stable_digest(
                [_freeze(row) for row in self.frontier]
            ),
            "frontiers_by_layer": {
                name: {
                    "count": len(layer_rows),
                    "row_ids": [str(_field(
                        row, "replay_id", _field(row, "residual_id")
                    )) for row in layer_rows],
                    "sha256": stable_digest([
                        _freeze(row) for row in layer_rows
                    ]),
                } for name, layer_rows in self.frontiers_by_layer
            },
            "decision": self.decision.to_data(),
            "analysis_id": self.analysis_id,
        }


def decide_plan27(
    populations: Mapping[str, int], *, complete: bool,
    frontier: Sequence[object] = (), handoff_expected_incidence: bool = True,
) -> Plan27Decision:
    """Apply the total P,A--G ladder in the order frozen by plan-26.md."""

    _require(set(populations) == {"I", "E", "S", "M", "K", "Z"}
             and all(type(value) is int and value >= 0
                     for value in populations.values()),
             "I/E/S/M/K/Z populations are malformed")
    i, e, s, m, k, z = (populations[name]
                         for name in ("I", "E", "S", "M", "K", "Z"))
    # These are typed populations connected by incidence maps, not raw
    # subsets with comparable cardinalities: one prefix can lift to twelve
    # chart/mode routes.  The decision ladder depends only on emptiness.
    if not complete:
        code = "P"
    elif z:
        code = "A"
    elif k:
        code = "B"
    elif m:
        code = "C"
    elif s:
        code = "D"
    elif e:
        code = "E"
    elif i:
        code = "F"
    else:
        _require(not handoff_expected_incidence,
                 "live target incidence vanished against the Plan-23 handoff")
        code = "G"
    return Plan27Decision.create(
        code=code, populations=populations, complete=complete,
        frontier=frontier,
    )


def compile_analysis_atlas(
    shell: object, connectors: object, replay: object,
    *, handoff_expected_incidence: bool = True,
) -> Plan26AnalysisAtlas:
    """Compile nested populations and preserve all co-minimal residual ties."""

    incident = _rows(shell, "incident_supports", "incidents")
    exact = _rows(shell, "exact_toward_target", "exact_relations")
    replays = _rows(replay, "replays", "outcomes", "rows")
    source_ready = tuple(row for row in replays if bool(
        _field(row, "source_ready", False)
    ))
    materialized = tuple(row for row in replays if bool(
        _field(row, "materialized", _field(row, "checkpoint_valid", False))
    ))
    commits = tuple(row for row in replays if bool(
        _field(row, "k4_committed", _field(row, "collapsed_k4_valid", False))
    ))
    successes = tuple(row for row in replays if bool(
        _field(row, "coordinate_success", False)
    ))
    populations = {
        "I": _count(shell, "incident_count", incident),
        "E": _count(shell, "exact_target_count", exact),
        "S": _count(replay, "source_ready_count", source_ready),
        "M": _count(replay, "materialized_count", materialized),
        "K": _count(replay, "k4_commit_count", commits),
        "Z": _count(replay, "success_count", successes),
    }
    connector_residuals = _connector_residuals(connectors)
    replay_residuals = tuple(row for row in replays
                             if not bool(_field(
                                 row, "coordinate_success", False
                             )))
    residuals = (*connector_residuals, *replay_residuals)
    frontier = co_minimal_residuals(residuals)
    layer_rows = (
        ("source_demand", connector_residuals),
        ("materialization", tuple(row for row in replay_residuals
                                  if not bool(_field(row, "materialized")))),
        ("k4_readiness", tuple(row for row in replay_residuals
                               if bool(_field(row, "materialized"))
                               and not bool(_field(row, "k4_committed")))),
        ("continuation", tuple(row for row in replay_residuals
                               if bool(_field(row, "k4_committed")))),
    )
    frontiers_by_layer = tuple(
        (name, co_minimal_residuals(rows)) for name, rows in layer_rows
    )
    complete = bool(
        _field(shell, "complete", _field(shell, "cursor") is None)
        and _field(connectors, "complete", True)
        and _field(replay, "complete", True)
    )
    decision = decide_plan27(
        populations, complete=complete, frontier=frontier,
        handoff_expected_incidence=handoff_expected_incidence,
    )
    counts = tuple((name, populations[name])
                   for name in ("I", "E", "S", "M", "K", "Z"))
    payload = {
        "schema": "plan26_analysis_atlas_v1",
        "populations": [list(row) for row in counts], "complete": complete,
        "frontier": [_freeze(row) for row in frontier],
        "frontiers_by_layer": [[
            name, [_freeze(row) for row in rows]
        ] for name, rows in frontiers_by_layer],
        "decision": decision.to_data(),
    }
    return Plan26AnalysisAtlas(
        counts, complete, residuals, frontier, frontiers_by_layer, decision,
        stable_digest(payload),
    )


__all__ = [
    "DECISION_ORDER", "PLAN27_RECOMMENDATIONS", "Plan26AnalysisAtlas",
    "Plan26AnalysisError", "Plan27Decision", "co_minimal_residuals",
    "compile_analysis_atlas", "decide_plan27",
]
