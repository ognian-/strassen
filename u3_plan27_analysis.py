#!/usr/bin/env python3
"""Residual fronts, ambiguity relations, and Plan-28 steering for Plan 27."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterator, Sequence as SequenceABC
from contextlib import closing
from dataclasses import dataclass, field, replace
from functools import lru_cache
import hashlib
import json
import os
import pickle
import sqlite3
import tempfile
from typing import Iterable, Mapping, Sequence

from u3_branch import stable_digest
from u3_plan27_replay import AUTHORITIES
from u3_plan27_spool import (
    finalize_append_tables, register_append_tables, require_finalized_table,
)


POPULATION_NAMES = ("D", "A", "Q", "S", "M", "K", "Z", "L")
DECISION_ORDER = ("P", "A", "B", "C", "D", "E", "F", "G", "H", "I")

PLAN28_RECOMMENDATIONS = {
    "P": "plan28_resume_target_rooted_two_supplier_cursor",
    "A": "plan28_integrate_complete_cominimal_two_supplier_routes",
    "B": "plan28_solve_two_supplier_post_k4_frontier",
    "C": "plan28_solve_two_supplier_collapsed_k4_input_frontier",
    "D": "plan28_resolve_two_supplier_occurrence_materialization_frontier",
    "E": "plan28_add_one_third_demand_indexed_supplier_layer",
    "F": "plan28_test_one_measured_peak_ceiling_increase",
    "G": "plan28_synthesize_one_exact_missing_interface_atom",
    "H": "plan28_resolve_smallest_two_supplier_interface_conflict",
    "I": "plan28_replace_blind_depth_with_demand_targeted_atom_alphabet",
}

STEERING_STRATA = (
    "depth_three", "alphabet_hole", "peak_only", "interface_conflict",
    "no_target_rooted_two_hop_path",
)


class Plan27AnalysisError(ValueError):
    """A residual population or Plan-28 recommendation is inconsistent."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan27AnalysisError(message)


def _field(value: object, name: str, default: object = None) -> object:
    if isinstance(value, Mapping):
        return value.get(name, default)
    return getattr(value, name, default)


def _packed_id(value: object) -> object:
    """Store SHA-256 identities as 32 bytes; retain hostile text controls."""

    text = str(value)
    if len(text) == 64 and all(character in "0123456789abcdef"
                               for character in text):
        return sqlite3.Binary(bytes.fromhex(text))
    return text


def _unpacked_id(value: object) -> str:
    if isinstance(value, memoryview):
        value = value.tobytes()
    if isinstance(value, bytes):
        _require(len(value) == 32, "compact identity blob is not SHA-256")
        return value.hex()
    return str(value)


def _rows(value: object, *names: str) -> Sequence[object]:
    for name in names:
        rows = _field(value, name)
        if isinstance(rows, SequenceABC) and not isinstance(
            rows, (str, bytes, bytearray)
        ):
            return rows
    return ()


def _grouped_rows(value: object, *names: str) -> Iterable[object]:
    """Prefer a fibre-grouped exact stream over canonical random rebuilds."""

    rows = _rows(value, *names)
    grouped = getattr(rows, "iter_compose_order", None)
    return grouped() if callable(grouped) else iter(rows)


def _freeze(value: object) -> object:
    if value is None or isinstance(value, (str, int, bool, float)):
        return value
    if isinstance(value, Mapping):
        return tuple(sorted((str(key), _freeze(item))
                            for key, item in value.items()))
    if isinstance(value, (tuple, list, set, frozenset)):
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


def _cost(value: object) -> tuple[int, ...] | None:
    raw = _field(value, "cost", _field(value, "cost_vector"))
    if not isinstance(raw, (tuple, list)):
        return None
    result = tuple(int(row) for row in raw)
    return result if result and all(row >= 0 for row in result) else None


def _missing_ids(value: object) -> tuple[str, ...]:
    raw = _field(value, "missing_witness_ids", _field(
        value, "missing_source_witness_ids", None,
    ))
    if raw is None:
        counter = _field(value, "missing_source_counter", ())
        return tuple(sorted(
            str(identifier) for identifier, count in counter
            for _ordinal in range(int(count))
        ))
    return tuple(sorted(str(row) for row in raw))


def _residual_key(value: object) -> tuple[object, ...]:
    residual = _field(value, "residual", {})
    if not isinstance(residual, Mapping):
        residual = {}
    return (
        str(_field(value, "relation_id", residual.get("relation_id", ""))),
        str(_field(value, "demand_id", residual.get("demand_id", ""))),
        str(_field(value, "authority", residual.get("authority", ""))),
        str(_field(value, "first_failure", _field(value, "failure", ""))),
        _missing_ids(value),
        _freeze(_field(value, "external_required_counter",
                       residual.get("external_required_counter", ()))),
        _freeze(_field(value, "external_produced_counter",
                       residual.get("external_produced_counter", ()))),
        _freeze(_field(value, "collision_columns",
                       residual.get("collision_columns", ()))),
        _freeze(residual.get("protected_m_damage", _field(
            value, "protected_m_damage", False,
        ))),
        _freeze(residual.get("anchor_damage", _field(
            value, "anchor_damage", False,
        ))),
        _freeze(residual.get("ownerless_components", _field(
            value, "ownerless_components", ()),
        )),
        _freeze(residual.get("resource_reuse", _field(
            value, "resource_reuse", ()),
        )),
        _freeze(residual.get("unfinished_suffix", ())),
    )


def co_minimal_residuals(rows: Sequence[object]) -> tuple[object, ...]:
    """Keep every Pareto tie within the same exact failure interface."""

    groups: dict[tuple[object, ...], list[object]] = {}
    for row in rows:
        groups.setdefault(_residual_key(row), []).append(row)
    output = []
    for key in sorted(groups, key=repr):
        values = [(row, _cost(row)) for row in groups[key]]
        for row, cost in values:
            if cost is None or not any(
                other is not None and len(other) == len(cost)
                and all(left <= right for left, right in zip(other, cost))
                and any(left < right for left, right in zip(other, cost))
                for candidate, other in values if candidate is not row
            ):
                output.append(row)
    return tuple(sorted(output, key=lambda row: stable_digest(_freeze(row))))


def _producer_witness_ids(interfaces: object) -> frozenset[str]:
    result = set()
    services = _rows(interfaces, "services")
    for service in services:
        operation = _field(service, "operation", service)
        result.update(str(_field(row, "term_sha256")) for row in _field(
            operation, "produced_terms", (),
        ))
    if result:
        return frozenset(result)
    for posting in _rows(interfaces, "postings"):
        direction = str(_field(posting, "direction", _field(
            posting, "side", "",
        )))
        if direction in {"produced", "output", "producer"}:
            result.add(str(_field(posting, "witness_id", _field(
                posting, "term_sha256", "",
            ))))
    return frozenset(row for row in result if row)


INTERFACE_FAILURE_WORDS = (
    "target", "protected", "anchor", "owner", "cycle", "circular",
    "resource", "collision", "provenance", "multiplicity", "essential",
)


def classify_steering_stratum(
    row: object, *, producer_witness_ids: frozenset[str],
) -> str:
    declared = str(_field(row, "steering_stratum", ""))
    if declared:
        _require(declared in STEERING_STRATA,
                 "residual declares an unknown steering stratum")
        return declared
    reason = str(_field(row, "first_failure", _field(row, "failure", "")))
    missing = _missing_ids(row)
    peak_excess = int(_field(row, "peak_excess", 0) or 0)
    residual = _field(row, "residual", {})
    if not isinstance(residual, Mapping):
        residual = {}
    other_charges = bool(
        _field(row, "collision_columns", residual.get("collision_columns", ()))
        or residual.get("protected_m_damage", False)
        or residual.get("anchor_damage", False)
        or residual.get("ownerless_components", ())
        or residual.get("resource_reuse", ())
    )
    if peak_excess > 0 and not missing and not other_charges:
        return "peak_only"
    if missing:
        if all(identifier in producer_witness_ids for identifier in missing):
            return "depth_three"
        return "alphabet_hole"
    if any(word in reason for word in INTERFACE_FAILURE_WORDS) or other_charges:
        return "interface_conflict"
    return "no_target_rooted_two_hop_path"


@dataclass(frozen=True, slots=True)
class SupplierResidual:
    residual_id: str
    source_id: str
    relation_id: str
    demand_id: str
    authority: str
    first_failure: str
    missing_witness_ids: tuple[str, ...]
    collision_columns: tuple[int, ...]
    peak_excess: int
    strict_improvement: bool
    steering_stratum: str
    cost: tuple[int, ...]
    payload: object

    @classmethod
    def create(
        cls, value: object, *, producer_witness_ids: frozenset[str],
        baseline_missing: Mapping[str, tuple[str, ...]],
    ) -> "SupplierResidual":
        relation_id = str(_field(value, "relation_id", ""))
        demand_id = str(_field(value, "demand_id", ""))
        authority = str(_field(value, "authority", ""))
        failure = str(_field(value, "first_failure", _field(
            value, "failure", "unspecified_failure",
        )))
        missing = _missing_ids(value)
        collisions = tuple(sorted(int(row) for row in _field(
            value, "collision_columns", (),
        )))
        peak_excess = int(_field(value, "peak_excess", 0) or 0)
        baseline = baseline_missing.get(demand_id, ())
        baseline_counter = Counter(baseline)
        missing_counter = Counter(missing)
        declared_improvement = _field(value, "strict_improvement")
        improvement = (
            bool(declared_improvement) if declared_improvement is not None
            else bool(
                baseline_counter
                and missing_counter != baseline_counter
                and not (missing_counter - baseline_counter)
            )
        )
        stratum = classify_steering_stratum(
            value, producer_witness_ids=producer_witness_ids,
        )
        cost = _cost(value) or (
            2, len(missing), len(collisions), peak_excess,
            0 if improvement else 1,
        )
        source_id = str(_field(
            value, "residual_id", _field(value, "replay_id", _field(
                value, "presentation_id", stable_digest(_freeze(value)),
            )),
        ))
        values = {
            "source_id": source_id, "relation_id": relation_id,
            "demand_id": demand_id, "authority": authority,
            "first_failure": failure,
            "missing_witness_ids": missing,
            "collision_columns": collisions, "peak_excess": peak_excess,
            "strict_improvement": improvement,
            "steering_stratum": stratum, "cost": tuple(cost),
        }
        return cls(
            residual_id=stable_digest({
                "schema": "plan27_supplier_residual_v1", **values,
            }), payload=value, **values,
        )

    @property
    def residual(self) -> Mapping[str, object]:
        return {
            "relation_id": self.relation_id, "demand_id": self.demand_id,
            "authority": self.authority,
            "missing_witness_ids": self.missing_witness_ids,
            "collision_columns": self.collision_columns,
            "peak_excess": self.peak_excess,
            "strict_improvement": self.strict_improvement,
            "steering_stratum": self.steering_stratum,
        }

    def to_data(self) -> dict[str, object]:
        return {
            "residual_id": self.residual_id, "source_id": self.source_id,
            "relation_id": self.relation_id, "demand_id": self.demand_id,
            "authority": self.authority,
            "first_failure": self.first_failure,
            "missing_witness_ids": list(self.missing_witness_ids),
            "collision_columns": list(self.collision_columns),
            "peak_excess": self.peak_excess,
            "strict_improvement": self.strict_improvement,
            "steering_stratum": self.steering_stratum,
            "cost": list(self.cost),
        }


def _baseline_missing(interfaces: object) -> Mapping[str, tuple[str, ...]]:
    return {
        str(_field(row, "demand_id")): tuple(sorted(
            str(_field(witness, "term_sha256"))
            for witness in _field(row, "missing_companions", _field(
                row, "missing_terms", (),
            ))
        )) for row in _rows(interfaces, "interfaces", "demands")
    }


def _as_residuals(
    interfaces: object, presentations: object, replay: object,
) -> tuple[SupplierResidual, ...]:
    producers = _producer_witness_ids(interfaces)
    baseline = _baseline_missing(interfaces)
    presentation_by_id = {
        str(_field(row, "presentation_id")): row
        for row in _rows(presentations, "presentations", "rows")
    }
    raw = []
    for row in _rows(presentations, "residuals", "failures"):
        presentation = presentation_by_id.get(str(_field(
            row, "presentation_id", "",
        )))
        if presentation is None:
            raw.append(row)
            continue
        missing = _missing_ids(row)
        raw.append({
            "residual_id": _field(row, "residual_id"),
            "presentation_id": _field(row, "presentation_id"),
            "relation_id": _field(presentation, "relation_id", ""),
            "demand_id": _field(row, "demand_id", _field(
                presentation, "demand_id", "",
            )),
            "authority": _field(row, "authority", _field(
                presentation, "authority", "",
            )),
            "first_failure": _field(row, "first_failure"),
            "missing_witness_ids": missing,
            "collision_columns": _field(row, "collision_columns", ()),
            "peak_excess": max(0, int(_field(
                presentation, "peak_weight", 0,
            )) - 32),
            "cost": (2, len(missing), len(tuple(_field(
                row, "collision_columns", (),
            ))), max(0, int(_field(presentation, "peak_weight", 0)) - 32), 1),
        })
    for row in _rows(replay, "prefix_replays", "replays"):
        materialized = bool(_field(row, "materialized", False))
        boundary_ready = bool(_field(row, "collapsed_boundary_ready", False))
        if materialized and boundary_ready:
            continue
        if materialized:
            raw.append({
                "residual_id": _field(row, "replay_id"),
                "presentation_id": _field(row, "presentation_id"),
                "relation_id": _field(row, "relation_id", ""),
                "demand_id": _field(row, "demand_id", ""),
                "authority": _field(row, "authority", ""),
                "first_failure": _field(
                    row, "collapsed_boundary_failure", "exact_r2_absent",
                ),
                "missing_witness_ids": (),
                "collision_columns": _field(row, "collision_columns", ()),
                "cost": _field(row, "cost", (2, 0, 0, 0, 1)),
            })
        else:
            raw.append(row)
    for row in _rows(replay, "continuations"):
        if bool(_field(row, "coordinate_success", False)):
            continue
        presentation = presentation_by_id.get(str(_field(
            row, "presentation_id", "",
        )))
        raw.append({
            "residual_id": _field(row, "continuation_id", stable_digest(
                _freeze(row),
            )),
            "presentation_id": _field(row, "presentation_id", ""),
            "relation_id": "" if presentation is None else _field(
                presentation, "relation_id", "",
            ),
            "demand_id": "" if presentation is None else _field(
                presentation, "demand_id", "",
            ),
            "authority": _field(row, "authority", ""),
            "first_failure": _field(row, "first_failure", "continuation_failed"),
            "missing_witness_ids": (),
            "collision_columns": (),
            "cost": (2, 0, 0, 0, 1),
        })
    result = [SupplierResidual.create(
        row, producer_witness_ids=producers, baseline_missing=baseline,
    ) for row in raw]
    if not result and not _rows(presentations, "presentations", "rows"):
        for interface in _rows(interfaces, "interfaces", "demands"):
            synthetic = {
                "relation_id": str(_field(interface, "relation_id")),
                "demand_id": str(_field(interface, "demand_id")),
                "first_failure": "no_target_rooted_two_hop_path",
                "steering_stratum": "no_target_rooted_two_hop_path",
                "strict_improvement": False,
            }
            result.append(SupplierResidual.create(
                synthetic, producer_witness_ids=producers,
                baseline_missing=baseline,
            ))
    return tuple(sorted(result, key=lambda row: row.residual_id))


@dataclass(frozen=True, slots=True)
class AmbiguityDifference:
    state_key: str
    presentation_ids: tuple[str, ...]
    replay_ids: tuple[str, ...]
    preimage_pairs: tuple[tuple[str, str, str, str], ...]
    authorities: tuple[str, ...]
    classification: str
    exact_difference_zero: bool
    ambiguity_id: str

    def to_data(self) -> dict[str, object]:
        return {
            "state_key": self.state_key,
            "presentation_ids": list(self.presentation_ids),
            "replay_ids": list(self.replay_ids),
            "preimage_pairs": [list(row) for row in self.preimage_pairs],
            # Pair orientation is left-minus-right.  The replay IDs bind the
            # literal derivations which the checker expands coefficientwise.
            "signed_difference_counter": [],
            "authorities": list(self.authorities),
            "classification": self.classification,
            "exact_difference_zero": self.exact_difference_zero,
            "recursive_promotion": False,
            "ambiguity_id": self.ambiguity_id,
        }


def _ambiguity_member(row: object) -> tuple[str, tuple[str, ...]] | None:
    state = _field(row, "checkpoint")
    if state is None or not bool(_field(row, "materialized", False)):
        return None
    target_occurrence_id = str(_field(row, "target_occurrence_id", ""))
    target_rows = tuple(item for item in _field(state, "occurrences", ())
                        if str(_field(item, "occurrence_id", ""))
                        == target_occurrence_id)
    target_producers = tuple(sorted(str(_field(
        item, "producer_id", "",
    )) for item in target_rows))
    state_key = stable_digest({
        "schema": "plan27_same_boundary_state_v1",
        "target_relation_id": str(_field(row, "relation_id", "")),
        "target_producer_ids": list(target_producers),
        "terms": sorted((
            item.witness.term_sha256, list(item.owners)
        ) for item in _field(state, "occurrences", ())),
        "remaining_resources": list(_field(state, "remaining_resources", ())),
        "used_resources": list(_field(state, "used_resources", ())),
        "boundary_entries": [list(item) for item in _field(
            state, "boundary_entries", (),
        )],
        "goal_pairs": [list(item) for item in _field(state, "goal_pairs", ())],
        "formal_discharged": bool(_field(state, "formal_discharged", False)),
    })
    path = tuple(str(_field(stage, "operation_id", ""))
                 for stage in _field(row, "stages", ()))
    return state_key, path


def _ambiguity_from_members(
    state_key: str,
    members: Sequence[tuple[str, str, str, tuple[str, ...]]],
) -> AmbiguityDifference | None:
    presentation_ids = tuple(sorted({row[1] for row in members}))
    if len(presentation_ids) < 2:
        return None
    replay_ids = tuple(sorted(row[0] for row in members))
    preimages = tuple(sorted((row[0], row[1]) for row in members))
    preimage_pairs = tuple(
        (*left, *right)
        for left_index, left in enumerate(preimages)
        for right in preimages[left_index + 1:]
        if left[1] != right[1]
    )
    authorities = tuple(sorted({row[2] for row in members}))
    paths = {row[3] for row in members}
    if len(authorities) > 1:
        classification = "atomic_versus_sequential_comparison"
    elif len(paths) == 1:
        classification = "provenance_alias"
    elif authorities == ("sequential",) and len({
        tuple(sorted(Counter(path).items())) for path in paths
    }) == 1:
        classification = "order_only_sequential_ambiguity"
    else:
        classification = "nontrivial_critical_pair"
    values = {
        "state_key": state_key,
        "presentation_ids": presentation_ids,
        "replay_ids": replay_ids, "preimage_pairs": preimage_pairs,
        "authorities": authorities, "classification": classification,
        "exact_difference_zero": True,
    }
    return AmbiguityDifference(
        **values, ambiguity_id=stable_digest({
            "schema": "plan27_ambiguity_difference_v1", **values,
        }),
    )


def compile_ambiguities(replay: object) -> tuple[AmbiguityDifference, ...]:
    groups: dict[str, list[tuple[str, str, str, tuple[str, ...]]]] = {}
    for row in _rows(replay, "prefix_replays", "replays"):
        member = _ambiguity_member(row)
        if member is None:
            continue
        state_key, path = member
        groups.setdefault(state_key, []).append((
            str(_field(row, "replay_id")),
            str(_field(row, "presentation_id")),
            str(_field(row, "authority")), path,
        ))
    output = []
    for state_key, rows in sorted(groups.items()):
        ambiguity = _ambiguity_from_members(state_key, rows)
        if ambiguity is not None:
            output.append(ambiguity)
    return tuple(output)


@dataclass(frozen=True, slots=True)
class Plan28Decision:
    code: str
    populations: tuple[tuple[str, int], ...]
    recommendation: str
    complete: bool
    stratum_counts: tuple[tuple[str, int], ...]
    frontier_count: int
    frontier_id_sha256: str
    decision_id: str

    def to_data(self) -> dict[str, object]:
        return {
            "schema": "plan27_plan28_decision_v2",
            "identity_protocol": (
                "plan27_plan28_decision_v1_streamed_frontier"
            ),
            "decision": self.code, "populations": dict(self.populations),
            "recommendation": self.recommendation,
            "exactly_one_recommendation": True,
            "complete": self.complete,
            "stratum_counts": dict(self.stratum_counts),
            "frontier_count": self.frontier_count,
            "frontier_id_sha256": self.frontier_id_sha256,
            "decision_id": self.decision_id,
        }


def _frontier_decision_binding(
    values: Mapping[str, object], frontier_ids: Iterable[str],
) -> tuple[int, str, str]:
    """Bind a sorted unique frontier without materializing its ID list.

    ``decision_id`` deliberately remains the exact v1 digest: this routine
    streams the canonical JSON object that formerly contained the expanded
    ``frontier_ids`` list.  The compact v2 report publishes the list's own
    count and digest instead.
    """

    canonical = lambda value: json.dumps(  # noqa: E731
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
    ).encode("ascii")
    list_digest = hashlib.sha256(b"[")
    decision_digest = hashlib.sha256()
    decision_digest.update(b'{"code":')
    decision_digest.update(canonical(values["code"]))
    decision_digest.update(b',"complete":')
    decision_digest.update(b"true" if values["complete"] else b"false")
    decision_digest.update(b',"frontier_ids":[')
    count = 0
    previous: str | None = None
    for identifier in frontier_ids:
        identifier = str(identifier)
        _require(previous is None or previous < identifier,
                 "decision frontier identities are not sorted and unique")
        encoded = canonical(identifier)
        if count:
            list_digest.update(b",")
            decision_digest.update(b",")
        list_digest.update(encoded)
        decision_digest.update(encoded)
        previous = identifier
        count += 1
    list_digest.update(b"]")
    decision_digest.update(b'],"populations":')
    decision_digest.update(canonical(values["populations"]))
    decision_digest.update(b',"recommendation":')
    decision_digest.update(canonical(values["recommendation"]))
    decision_digest.update(b',"schema":"plan27_plan28_decision_v1"')
    decision_digest.update(b',"stratum_counts":')
    decision_digest.update(canonical(values["stratum_counts"]))
    decision_digest.update(b"}")
    return count, list_digest.hexdigest(), decision_digest.hexdigest()


def decide_plan28(
    populations: Mapping[str, int], *, complete: bool,
    stratum_counts: Mapping[str, int] | None = None,
    frontier: Sequence[object] = (), any_strict_improvement: bool = False,
    frontier_id_stream: Iterable[str] | None = None,
) -> Plan28Decision:
    _require(
        set(populations) == set(POPULATION_NAMES)
        and all(type(populations[name]) is int and populations[name] >= 0
                for name in POPULATION_NAMES),
        "D/A/Q/S/M/K/Z/L populations are malformed",
    )
    strata = {name: 0 for name in STEERING_STRATA}
    if stratum_counts is not None:
        _require(set(stratum_counts) <= set(STEERING_STRATA)
                 and all(type(value) is int and value >= 0
                         for value in stratum_counts.values()),
                 "steering-stratum counts are malformed")
        strata.update(stratum_counts)
    q, s, m, k, z = (populations[name] for name in ("Q", "S", "M", "K", "Z"))
    stratum_frontier_count = sum(strata.values())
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
    elif strata["depth_three"] and any_strict_improvement:
        code = "E"
    elif (stratum_frontier_count
          and strata["peak_only"] == stratum_frontier_count):
        code = "F"
    elif strata["alphabet_hole"]:
        code = "G"
    elif q and strata["interface_conflict"]:
        code = "H"
    else:
        _require(q == 0 or not any_strict_improvement,
                 "improved two-hop residual has no total steering stratum")
        code = "I"
    counts = tuple((name, populations[name]) for name in POPULATION_NAMES)
    stratum_rows = tuple((name, strata[name]) for name in STEERING_STRATA)
    if frontier_id_stream is None:
        frontier_id_stream = iter(sorted({str(_field(
            row, "residual_id", stable_digest(_freeze(row)),
        )) for row in frontier}))
    values = {
        "code": code, "populations": [list(row) for row in counts],
        "recommendation": PLAN28_RECOMMENDATIONS[code],
        "complete": complete,
        "stratum_counts": [list(row) for row in stratum_rows],
    }
    bound_count, frontier_id_sha256, decision_id = \
        _frontier_decision_binding(values, frontier_id_stream)
    return Plan28Decision(
        code, counts, PLAN28_RECOMMENDATIONS[code], complete,
        stratum_rows, bound_count, frontier_id_sha256, decision_id,
    )


class _SQLiteAnalysisSequence(SequenceABC):
    _TABLES = frozenset({
        "residuals", "frontier", "frontier_layers", "ambiguities",
    })

    def __init__(
        self, path: str, table: str, count: int, *, layer: str | None = None,
    ) -> None:
        _require(table in self._TABLES, "unknown analysis spool table")
        generation, finalized_count = require_finalized_table(path, table)
        _require(finalized_count == count or table == "frontier_layers",
                 "analysis spool count differs from finalized population")
        self._path = path
        self._table = table
        self._count = count
        self._layer = layer
        self._generation = generation

    def _check_finalized(self, connection: sqlite3.Connection) -> None:
        generation, count = require_finalized_table(
            self._path, self._table, connection=connection,
        )
        _require(
            generation == self._generation
            and (count == self._count or self._table == "frontier_layers"),
            "analysis spool changed after view creation",
        )

    def __len__(self) -> int:
        with closing(sqlite3.connect(self._path)) as connection:
            self._check_finalized(connection)
        return self._count

    def _query(self) -> tuple[str, tuple[object, ...]]:
        if self._table == "ambiguities":
            return "SELECT payload FROM ambiguities ORDER BY state_key", ()
        columns = (
            "r.residual_id,r.source_id,r.c0,r.c1,r.c2,r.c3,r.c4,"
            "r.peak_excess,r.strict,r.stratum,k.key_blob"
        )
        if self._table == "residuals":
            return (
                f"SELECT {columns} FROM residuals r JOIN residual_keys k "
                "USING(key_id) ORDER BY r.residual_id", (),
            )
        if self._table == "frontier":
            return (
                f"SELECT {columns} FROM frontier f JOIN residuals r "
                "ON r.ordinal=f.source_ordinal JOIN residual_keys k "
                "USING(key_id) ORDER BY f.sort_key", (),
            )
        return (
            f"SELECT {columns} FROM frontier_layers f JOIN residuals r "
            "ON r.ordinal=f.source_ordinal JOIN residual_keys k "
            "USING(key_id) WHERE f.layer=? ORDER BY f.sort_key",
            (self._layer,),
        )

    @staticmethod
    def _decode(row: Sequence[object]) -> object:
        if len(row) == 1:
            return pickle.loads(row[0])
        (residual_id, source_id, c0, c1, c2, c3, c4, peak_excess,
         strict, stratum, key_blob) = row
        key = pickle.loads(key_blob)
        _require(
            isinstance(key, tuple) and len(key) == 13
            and isinstance(key[4], tuple) and isinstance(key[7], tuple),
            "compact residual key is malformed",
        )
        result = SupplierResidual(
            _unpacked_id(residual_id), _unpacked_id(source_id),
            str(key[0]), str(key[1]),
            str(key[2]), str(key[3]), tuple(key[4]), tuple(key[7]),
            int(peak_excess), bool(strict), str(stratum),
            (int(c0), int(c1), int(c2), int(c3), int(c4)), None,
        )
        expected_id = stable_digest({
            "schema": "plan27_supplier_residual_v1",
            "source_id": result.source_id,
            "relation_id": result.relation_id,
            "demand_id": result.demand_id,
            "authority": result.authority,
            "first_failure": result.first_failure,
            "missing_witness_ids": result.missing_witness_ids,
            "collision_columns": result.collision_columns,
            "peak_excess": result.peak_excess,
            "strict_improvement": result.strict_improvement,
            "steering_stratum": result.steering_stratum,
            "cost": result.cost,
        })
        _require(result.residual_id == expected_id,
                 "compact residual coordinates do not match residual identity")
        return result

    def __iter__(self) -> Iterator[object]:
        query, parameters = self._query()
        with closing(sqlite3.connect(self._path)) as connection:
            self._check_finalized(connection)
            for row in connection.execute(query, parameters):
                yield self._decode(row)

    def iter_parent(self, parent_id: str) -> Iterator[object]:
        if self._table not in {"residuals", "frontier"}:
            return
        with closing(sqlite3.connect(self._path)) as connection:
            self._check_finalized(connection)
            columns = (
                "r.residual_id,r.source_id,r.c0,r.c1,r.c2,r.c3,r.c4,"
                "r.peak_excess,r.strict,r.stratum,k.key_blob"
            )
            if self._table == "residuals":
                query = (
                    f"SELECT {columns} FROM residuals r "
                    "JOIN residual_keys k USING(key_id) "
                    "WHERE r.parent_id=? ORDER BY r.residual_id"
                )
            else:
                query = (
                    f"SELECT {columns} FROM frontier f JOIN residuals r "
                    "ON r.ordinal=f.source_ordinal JOIN residual_keys k "
                    "USING(key_id) WHERE f.parent_id=? ORDER BY f.sort_key"
                )
            cursor = connection.execute(query, (_packed_id(parent_id),))
            for row in cursor:
                yield self._decode(row)

    def __getitem__(self, index: int | slice) -> object:
        if isinstance(index, slice):
            return tuple(self)[index]
        if index < 0:
            index += self._count
        if not 0 <= index < self._count:
            raise IndexError(index)
        query, parameters = self._query()
        query += " LIMIT 1 OFFSET ?"
        with closing(sqlite3.connect(self._path)) as connection:
            self._check_finalized(connection)
            row = connection.execute(query, (*parameters, index)).fetchone()
        if row is None:
            raise Plan27AnalysisError("finalized analysis spool omitted an ordinal")
        return self._decode(row)


@dataclass(frozen=True, slots=True)
class Plan27AnalysisAtlas:
    populations: tuple[tuple[str, int], ...]
    authority_populations: tuple[tuple[str, tuple[tuple[str, int], ...]], ...]
    residuals: Sequence[SupplierResidual]
    frontier: Sequence[SupplierResidual]
    frontiers_by_layer: tuple[tuple[str, Sequence[SupplierResidual]], ...]
    stratum_counts: tuple[tuple[str, int], ...]
    ambiguities: Sequence[AmbiguityDifference]
    complete: bool
    decision: Plan28Decision
    analysis_id: str
    cached_summary: Mapping[str, object] | None = field(
        default=None, compare=False, repr=False,
    )
    spool_path: str | None = field(default=None, compare=False, repr=False)
    _temporary_directory: object | None = field(
        default=None, compare=False, repr=False,
    )

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        cached = self.cached_summary or {}
        frontier_hash = (
            cached["frontier_sha256"] if "frontier_sha256" in cached
            else stable_digest([row.to_data() for row in self.frontier])
        )
        ambiguity_hash = (
            cached["ambiguity_sha256"] if "ambiguity_sha256" in cached
            else stable_digest([row.to_data() for row in self.ambiguities])
        )
        layer_counts = cached.get("layer_counts", {})
        layer_hashes = cached.get("layer_hashes", {})
        layer_data = {}
        for name, rows in self.frontiers_by_layer:
            count = int(layer_counts[name]) if name in layer_counts else len(rows)
            digest = (layer_hashes[name] if name in layer_hashes else
                      stable_digest([row.to_data() for row in rows]))
            layer_data[name] = {"count": count, "sha256": digest}
        return {
            "schema": "plan27_analysis_atlas_v1",
            "identity_protocol": "plan27_analysis_atlas_v1",
            "populations": dict(self.populations),
            "authority_populations": {
                authority: dict(rows)
                for authority, rows in self.authority_populations
            },
            "residual_count": len(self.residuals),
            "frontier_count": len(self.frontier),
            "frontier_sha256": frontier_hash,
            "frontiers_by_layer": layer_data,
            "stratum_counts": dict(self.stratum_counts),
            "ambiguity_count": len(self.ambiguities),
            "ambiguity_sha256": ambiguity_hash,
            "ambiguities": ([row.to_data() for row in self.ambiguities]
                            if include_rows else []),
            "complete": self.complete,
            "decision": self.decision.to_data(),
            "frontier_rows": ([row.to_data() for row in self.frontier]
                              if include_rows else []),
            "analysis_id": self.analysis_id,
        }

    def close(self) -> None:
        temporary = self._temporary_directory
        if temporary is not None:
            temporary.cleanup()  # type: ignore[attr-defined]

    def __enter__(self) -> "Plan27AnalysisAtlas":
        return self

    def __exit__(self, *_exc: object) -> None:
        self.close()


def _authority_populations(presentations: object, replay: object) -> tuple[
    tuple[str, tuple[tuple[str, int], ...]], ...
]:
    presentation_rows = _rows(presentations, "presentations", "rows")
    prefix = _rows(replay, "prefix_replays", "replays")
    continuations = _rows(replay, "continuations")
    output = []
    for authority in AUTHORITIES:
        rows = tuple(row for row in presentation_rows
                     if str(_field(row, "authority")) == authority)
        prefixes = tuple(row for row in prefix
                         if str(_field(row, "authority")) == authority)
        tails = tuple(row for row in continuations
                      if str(_field(row, "authority")) == authority)
        values = (
            ("Q", len(rows)),
            ("S", len({str(_field(row, "presentation_id")) for row in prefixes
                       if bool(_field(row, "source_ready", False))})),
            ("M", len({str(_field(row, "presentation_id")) for row in prefixes
                       if bool(_field(row, "materialized", False))})),
            ("K", len({str(_field(row, "presentation_id")) for row in tails
                       if bool(_field(row, "k4_committed", False))})),
            ("Z", sum(bool(_field(row, "coordinate_success", False))
                      for row in tails)),
        )
        output.append((authority, values))
    return tuple(output)


def _prepare_analysis_spool(
    spool_path: str | None,
) -> tuple[str, object | None]:
    temporary = None
    if spool_path is None:
        temporary = tempfile.TemporaryDirectory(prefix="plan27-analysis-")
        spool_path = os.path.join(temporary.name, "analysis.sqlite3")
    path = os.path.abspath(spool_path)
    _require(os.path.isdir(os.path.dirname(path)),
             "analysis spool parent directory is absent")
    _require(not os.path.exists(path) or os.path.getsize(path) == 0,
             "analysis spool path is not fresh")
    return path, temporary


def _analysis_layer_names(row: SupplierResidual) -> tuple[str, ...]:
    names = []
    if row.steering_stratum in {
        "depth_three", "alphabet_hole", "no_target_rooted_two_hop_path",
    }:
        names.append("source_demand")
    if row.steering_stratum == "interface_conflict":
        names.append("occurrence_materialization")
    reason = row.first_failure.lower()
    if "collapsed_k4" in reason or "r2" in reason:
        names.append("k4_readiness")
    if "chart" in reason or "repair" in reason:
        names.append("continuation_repair")
    return tuple(names)


def _dominates(left: tuple[int, ...], right: tuple[int, ...]) -> bool:
    return (
        len(left) == len(right)
        and all(a <= b for a, b in zip(left, right))
        and any(a < b for a, b in zip(left, right))
    )


def _stable_sql_payload_list(
    connection: sqlite3.Connection, query: str,
    parameters: Sequence[object] = (),
) -> str:
    digest = hashlib.sha256(b"[")
    first = True
    for (payload,) in connection.execute(query, tuple(parameters)):
        if not first:
            digest.update(b",")
        first = False
        digest.update(__import__("json").dumps(
            pickle.loads(payload).to_data(), sort_keys=True,
            separators=(",", ":"), ensure_ascii=True,
        ).encode("ascii"))
    digest.update(b"]")
    return digest.hexdigest()


def _stable_sql_residual_list(
    connection: sqlite3.Connection, query: str,
    parameters: Sequence[object] = (),
) -> str:
    """Hash compact residual coordinates as the established ``to_data`` list."""

    digest = hashlib.sha256(b"[")
    first = True
    for row in connection.execute(query, tuple(parameters)):
        if not first:
            digest.update(b",")
        first = False
        residual = _SQLiteAnalysisSequence._decode(row)
        digest.update(__import__("json").dumps(
            residual.to_data(), sort_keys=True, separators=(",", ":"),
            ensure_ascii=True,
        ).encode("ascii"))
    digest.update(b"]")
    return digest.hexdigest()


def _stable_analysis_atlas_id(
    connection: sqlite3.Connection, *,
    populations: tuple[tuple[str, int], ...],
    authority: tuple[tuple[str, tuple[tuple[str, int], ...]], ...],
    layers: Sequence[str], stratum_rows: tuple[tuple[str, int], ...],
    complete: bool, decision_id: str,
) -> str:
    """Stream the established analysis identity JSON in canonical key order."""

    import json

    canonical = lambda value: json.dumps(  # noqa: E731
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
    ).encode("ascii")
    digest = hashlib.sha256()

    def identifiers(query: str, parameters: Sequence[object] = ()) -> None:
        digest.update(b"[")
        first = True
        for (identifier,) in connection.execute(query, tuple(parameters)):
            if not first:
                digest.update(b",")
            first = False
            digest.update(canonical(_unpacked_id(identifier)))
        digest.update(b"]")

    digest.update(b'{"ambiguity_ids":')
    identifiers("SELECT ambiguity_id FROM ambiguities ORDER BY state_key")
    digest.update(b',"authority_populations":')
    digest.update(canonical([[name, [list(row) for row in rows]]
                             for name, rows in authority]))
    digest.update(b',"complete":')
    digest.update(b"true" if complete else b"false")
    digest.update(b',"decision_id":')
    digest.update(canonical(decision_id))
    digest.update(b',"frontier_ids":')
    identifiers(
        "SELECT r.residual_id FROM frontier f JOIN residuals r "
        "ON r.ordinal=f.source_ordinal ORDER BY f.sort_key"
    )
    digest.update(b',"frontiers_by_layer":[')
    for index, name in enumerate(layers):
        if index:
            digest.update(b",")
        digest.update(b"[")
        digest.update(canonical(name))
        digest.update(b",")
        identifiers(
            "SELECT r.residual_id FROM frontier_layers f JOIN residuals r "
            "ON r.ordinal=f.source_ordinal "
            "WHERE f.layer = ? ORDER BY f.sort_key", (name,),
        )
        digest.update(b"]")
    digest.update(b']')
    digest.update(b',"populations":')
    digest.update(canonical([list(row) for row in populations]))
    digest.update(b',"residual_ids":')
    identifiers("SELECT residual_id FROM residuals ORDER BY residual_id")
    digest.update(b',"schema":"plan27_analysis_atlas_v1"')
    digest.update(b',"stratum_counts":')
    digest.update(canonical([list(row) for row in stratum_rows]))
    digest.update(b"}")
    return digest.hexdigest()


def compile_plan27_analysis_spooled(
    handoff: object, interfaces: object, presentations: object, replay: object,
    *, spool_path: str | None = None,
) -> Plan27AnalysisAtlas:
    """Aggregate exact Plan-27 populations/fronts one replay row at a time."""

    complete = bool(
        _field(interfaces, "complete", True)
        and _field(presentations, "complete", True)
        and _field(presentations, "cursor") is None
        and _field(replay, "complete", True)
    )
    _require(complete, "cannot spool an incomplete Plan-27 analysis")
    path, temporary = _prepare_analysis_spool(spool_path)
    producers = _producer_witness_ids(interfaces)
    baseline = _baseline_missing(interfaces)
    connection = sqlite3.connect(path)
    connection.execute("PRAGMA temp_store=FILE")
    connection.execute("PRAGMA cache_size=-8192")
    residual_ordinal = 0
    try:
        connection.executescript("""
            CREATE TEMP TABLE presentation_index(
                ordinal INTEGER PRIMARY KEY,
                presentation_id TEXT NOT NULL,
                relation_id TEXT NOT NULL,
                demand_id TEXT NOT NULL,
                authority TEXT NOT NULL,
                peak_weight INTEGER NOT NULL
            );
            CREATE TEMP TABLE replay_population(
                ordinal INTEGER PRIMARY KEY,
                replay_id TEXT NOT NULL,
                presentation_id TEXT NOT NULL,
                authority TEXT NOT NULL,
                source_ready INTEGER NOT NULL,
                materialized INTEGER NOT NULL
            );
            CREATE TEMP TABLE continuation_population(
                ordinal INTEGER PRIMARY KEY,
                continuation_id TEXT NOT NULL,
                presentation_id TEXT NOT NULL,
                authority TEXT NOT NULL,
                k4_committed INTEGER NOT NULL,
                success_routes INTEGER NOT NULL
            );
            CREATE TABLE residual_keys(
                key_id INTEGER PRIMARY KEY,
                key_digest TEXT NOT NULL,
                key_blob BLOB NOT NULL
            );
            CREATE TABLE residuals(
                ordinal INTEGER PRIMARY KEY,
                parent_id TEXT NOT NULL,
                residual_id TEXT NOT NULL,
                source_id TEXT NOT NULL,
                key_id INTEGER NOT NULL,
                c0 INTEGER NOT NULL,c1 INTEGER NOT NULL,
                c2 INTEGER NOT NULL,c3 INTEGER NOT NULL,
                c4 INTEGER NOT NULL,
                peak_excess INTEGER NOT NULL,
                strict INTEGER NOT NULL,
                stratum TEXT NOT NULL,
                sort_key TEXT NOT NULL
            );
            CREATE TEMP TABLE ambiguity_members(
                ordinal INTEGER PRIMARY KEY,
                state_key TEXT NOT NULL,
                replay_id TEXT NOT NULL,
                presentation_id TEXT NOT NULL,
                authority TEXT NOT NULL,
                path_blob BLOB NOT NULL
            );
            CREATE TABLE ambiguities(
                ordinal INTEGER PRIMARY KEY,
                state_key TEXT NOT NULL,
                ambiguity_id TEXT NOT NULL,
                payload BLOB NOT NULL
            );
            CREATE TABLE frontier(
                ordinal INTEGER PRIMARY KEY,
                parent_id TEXT NOT NULL,
                source_ordinal INTEGER NOT NULL,
                sort_key TEXT NOT NULL
            );
            CREATE TABLE frontier_layers(
                ordinal INTEGER PRIMARY KEY,
                layer TEXT NOT NULL,
                source_ordinal INTEGER NOT NULL,
                sort_key TEXT NOT NULL
            );
            CREATE TABLE metadata(key TEXT PRIMARY KEY, value BLOB NOT NULL);
        """)
        register_append_tables(connection, (
            "residual_keys", "residuals",
            "ambiguities", "frontier", "frontier_layers",
        ))

        q_counts: Counter[str] = Counter()
        q_count = 0
        for presentation in _grouped_rows(
            presentations, "presentations", "rows",
        ):
            presentation_id = str(_field(presentation, "presentation_id"))
            authority_name = str(_field(presentation, "authority"))
            connection.execute(
                "INSERT INTO presentation_index VALUES(?,?,?,?,?,?)", (
                    q_count, presentation_id,
                    str(_field(presentation, "relation_id", "")),
                    str(_field(presentation, "demand_id", "")), authority_name,
                    int(_field(presentation, "peak_weight", 0) or 0),
                ),
            )
            q_count += 1
            q_counts[authority_name] += 1
        try:
            connection.execute(
                "CREATE UNIQUE INDEX temp.presentation_index_id "
                "ON presentation_index(presentation_id)"
            )
        except sqlite3.IntegrityError as error:
            raise Plan27AnalysisError(
                "analysis presentation index repeats an identity"
            ) from error
        _require(int(connection.execute(
            "SELECT count(*) FROM presentation_index"
        ).fetchone()[0]) == q_count,
            "analysis presentation index changed during finalization")

        connection.execute(
            "CREATE UNIQUE INDEX residual_keys_exact "
            "ON residual_keys(key_digest,key_blob)"
        )

        @lru_cache(maxsize=8192)
        def residual_key_id(key_digest: str, key_blob: bytes) -> int:
            row = connection.execute(
                "SELECT key_id FROM residual_keys "
                "WHERE key_digest=? AND key_blob=?",
                (key_digest, sqlite3.Binary(key_blob)),
            ).fetchone()
            if row is not None:
                return int(row[0])
            cursor = connection.execute(
                "INSERT INTO residual_keys(key_digest,key_blob) VALUES(?,?)",
                (key_digest, sqlite3.Binary(key_blob)),
            )
            return int(cursor.lastrowid)

        def add_residual(raw: object, *, parent_id: str) -> None:
            nonlocal residual_ordinal
            created = SupplierResidual.create(
                raw, producer_witness_ids=producers,
                baseline_missing=baseline,
            )
            compact = replace(created, payload=None)
            key = _residual_key(compact)
            key_blob = pickle.dumps(key, protocol=5)
            key_digest = stable_digest(_freeze(key))
            key_id = residual_key_id(key_digest, key_blob)
            _require(len(compact.cost) == 5,
                     "compact analysis requires the declared five-part cost")
            connection.execute(
                "INSERT INTO residuals VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (
                    residual_ordinal, _packed_id(parent_id),
                    _packed_id(compact.residual_id),
                    _packed_id(compact.source_id), key_id, *compact.cost,
                    compact.peak_excess, int(compact.strict_improvement),
                    compact.steering_stratum,
                    _packed_id(stable_digest(_freeze(compact))),
                ),
            )
            residual_ordinal += 1

        for row in _grouped_rows(presentations, "residuals", "failures"):
            parent_id = str(_field(row, "presentation_id", ""))
            indexed = connection.execute(
                "SELECT relation_id,demand_id,authority,peak_weight "
                "FROM presentation_index WHERE presentation_id = ?",
                (parent_id,),
            ).fetchone()
            relation_id, demand_id, authority_name, peak_weight = (
                indexed if indexed is not None else (
                    "", str(_field(row, "demand_id", "")),
                    str(_field(row, "authority", "")), 0,
                )
            )
            missing = _missing_ids(row)
            collisions = tuple(_field(row, "collision_columns", ()))
            peak_excess = max(0, int(peak_weight) - 32)
            add_residual({
                "residual_id": _field(row, "residual_id"),
                "presentation_id": parent_id, "relation_id": relation_id,
                "demand_id": demand_id, "authority": authority_name,
                "first_failure": _field(row, "first_failure"),
                "missing_witness_ids": missing,
                "collision_columns": collisions, "peak_excess": peak_excess,
                "cost": (2, len(missing), len(collisions), peak_excess, 1),
            }, parent_id=parent_id)

        replay_population_ordinal = ambiguity_member_ordinal = 0
        for row in _grouped_rows(replay, "prefix_replays", "replays"):
            presentation_id = str(_field(row, "presentation_id"))
            authority_name = str(_field(row, "authority"))
            connection.execute(
                "INSERT INTO replay_population VALUES(?,?,?,?,?,?)", (
                    replay_population_ordinal,
                    str(_field(row, "replay_id")), presentation_id,
                    authority_name,
                    int(bool(_field(row, "source_ready", False))),
                    int(bool(_field(row, "materialized", False))),
                ),
            )
            replay_population_ordinal += 1
            member = _ambiguity_member(row)
            if member is not None:
                state_key, member_path = member
                connection.execute(
                    "INSERT INTO ambiguity_members VALUES(?,?,?,?,?,?)", (
                        ambiguity_member_ordinal, state_key,
                        str(_field(row, "replay_id")),
                        presentation_id, authority_name,
                        sqlite3.Binary(pickle.dumps(member_path, protocol=5)),
                    ),
                )
                ambiguity_member_ordinal += 1
            materialized = bool(_field(row, "materialized", False))
            boundary_ready = bool(_field(
                row, "collapsed_boundary_ready", False,
            ))
            if materialized and boundary_ready:
                continue
            if materialized:
                raw = {
                    "residual_id": _field(row, "replay_id"),
                    "presentation_id": presentation_id,
                    "relation_id": _field(row, "relation_id", ""),
                    "demand_id": _field(row, "demand_id", ""),
                    "authority": authority_name,
                    "first_failure": _field(
                        row, "collapsed_boundary_failure", "exact_r2_absent",
                    ),
                    "missing_witness_ids": (),
                    "collision_columns": _field(row, "collision_columns", ()),
                    "cost": _field(row, "cost", (2, 0, 0, 0, 1)),
                }
            else:
                raw = row
            add_residual(raw, parent_id=str(_field(row, "replay_id")))

        continuation_population_ordinal = 0
        for row in _grouped_rows(replay, "continuations"):
            presentation_id = str(_field(row, "presentation_id"))
            authority_name = str(_field(row, "authority"))
            connection.execute(
                "INSERT INTO continuation_population VALUES(?,?,?,?,?,?)", (
                    continuation_population_ordinal,
                    str(_field(row, "continuation_id")), presentation_id,
                    authority_name,
                    int(bool(_field(row, "k4_committed", False))),
                    int(bool(_field(row, "coordinate_success", False))),
                ),
            )
            continuation_population_ordinal += 1
            if bool(_field(row, "coordinate_success", False)):
                continue
            indexed = connection.execute(
                "SELECT relation_id,demand_id FROM presentation_index "
                "WHERE presentation_id = ?", (presentation_id,),
            ).fetchone()
            relation_id, demand_id = indexed if indexed is not None else ("", "")
            add_residual({
                "residual_id": _field(row, "continuation_id"),
                "presentation_id": presentation_id,
                "relation_id": relation_id, "demand_id": demand_id,
                "authority": authority_name,
                "first_failure": _field(
                    row, "first_failure", "continuation_failed",
                ),
                "missing_witness_ids": (), "collision_columns": (),
                "cost": (2, 0, 0, 0, 1),
            }, parent_id=str(_field(
                row, "presentation_replay_id", presentation_id,
            )))

        if residual_ordinal == 0 and q_count == 0:
            for interface in _rows(interfaces, "interfaces", "demands"):
                demand_id = str(_field(interface, "demand_id"))
                add_residual({
                    "relation_id": str(_field(interface, "relation_id")),
                    "demand_id": demand_id,
                    "first_failure": "no_target_rooted_two_hop_path",
                    "steering_stratum": "no_target_rooted_two_hop_path",
                    "strict_improvement": False,
                }, parent_id=demand_id)

        try:
            connection.executescript("""
                CREATE UNIQUE INDEX temp.replay_population_id
                ON replay_population(replay_id);
                CREATE INDEX temp.replay_population_parent
                ON replay_population(presentation_id,replay_id);
                CREATE INDEX temp.replay_population_authority
                ON replay_population(authority,presentation_id);
                CREATE UNIQUE INDEX temp.continuation_population_id
                ON continuation_population(continuation_id);
                CREATE INDEX temp.continuation_population_parent
                ON continuation_population(presentation_id,continuation_id);
                CREATE INDEX temp.continuation_population_authority
                ON continuation_population(authority,presentation_id);
                CREATE UNIQUE INDEX temp.ambiguity_member_id
                ON ambiguity_members(replay_id);
                CREATE INDEX temp.ambiguity_member_state
                ON ambiguity_members(state_key,replay_id);
            """)
        except sqlite3.IntegrityError as error:
            raise Plan27AnalysisError(
                "analysis temporary input population repeats an identity"
            ) from error
        temporary_counts = (
            int(connection.execute(
                "SELECT count(*) FROM replay_population"
            ).fetchone()[0]),
            int(connection.execute(
                "SELECT count(*) FROM continuation_population"
            ).fetchone()[0]),
            int(connection.execute(
                "SELECT count(*) FROM ambiguity_members"
            ).fetchone()[0]),
        )
        _require(temporary_counts == (
            replay_population_ordinal, continuation_population_ordinal,
            ambiguity_member_ordinal,
        ), "analysis temporary populations changed during indexing")
        finalized_inputs = finalize_append_tables(connection, {
            "residual_keys": ((), ()),
            "residuals": (
                (("residual_id",),),
                (("parent_id", "residual_id"),
                 ("key_id", "c0", "c1", "c2", "c3", "c4"),
                 ("sort_key",)),
            ),
        })
        _require(
            finalized_inputs == (
                int(connection.execute(
                    "SELECT count(*) FROM residual_keys"
                ).fetchone()[0]), residual_ordinal,
            ),
            "analysis input populations changed during finalization",
        )

        ambiguity_ordinal = 0
        cursor = connection.execute(
            "SELECT state_key,replay_id,presentation_id,authority,path_blob "
            "FROM ambiguity_members ORDER BY state_key,replay_id"
        )
        current_state: str | None = None
        members: list[tuple[str, str, str, tuple[str, ...]]] = []

        def flush_ambiguity() -> None:
            nonlocal ambiguity_ordinal, members
            if current_state is None:
                return
            ambiguity = _ambiguity_from_members(current_state, members)
            if ambiguity is not None:
                connection.execute(
                    "INSERT INTO ambiguities VALUES(?,?,?,?)", (
                        ambiguity_ordinal, ambiguity.state_key,
                        ambiguity.ambiguity_id,
                        sqlite3.Binary(pickle.dumps(ambiguity, protocol=5)),
                    ),
                )
                ambiguity_ordinal += 1
            members = []

        for state_key, replay_id, presentation_id, authority_name, path_blob in cursor:
            if current_state is not None and state_key != current_state:
                flush_ambiguity()
            current_state = state_key
            members.append((
                replay_id, presentation_id, authority_name,
                pickle.loads(path_blob),
            ))
        flush_ambiguity()

        # Reduce distinct cost classes, not residual rows.  The SQL
        # anti-dominance test is bounded on this usually tiny exact quotient;
        # every residual in a surviving equal-cost class is retained.
        connection.executescript("""
            CREATE TEMP TABLE cost_classes AS
            SELECT DISTINCT key_id,c0,c1,c2,c3,c4 FROM residuals;
            CREATE UNIQUE INDEX temp.cost_classes_exact
            ON cost_classes(key_id,c0,c1,c2,c3,c4);
            CREATE TEMP TABLE nondominated_costs AS
            SELECT c.key_id,c.c0,c.c1,c.c2,c.c3,c.c4
            FROM cost_classes c
            WHERE NOT EXISTS (
                SELECT 1 FROM cost_classes d
                WHERE d.key_id=c.key_id
                AND d.c0<=c.c0 AND d.c1<=c.c1 AND d.c2<=c.c2
                AND d.c3<=c.c3 AND d.c4<=c.c4
                AND (d.c0<c.c0 OR d.c1<c.c1 OR d.c2<c.c2
                     OR d.c3<c.c3 OR d.c4<c.c4)
            );
            CREATE UNIQUE INDEX temp.nondominated_costs_exact
            ON nondominated_costs(key_id,c0,c1,c2,c3,c4);
        """)

        frontier_ordinal = layer_ordinal = 0
        stratum_counts: Counter[str] = Counter()
        any_improvement = False
        frontier_rows = connection.execute("""
            SELECT r.ordinal,r.parent_id,r.residual_id,r.source_id,
                   r.c0,r.c1,r.c2,r.c3,r.c4,r.peak_excess,
                   r.strict,r.stratum,r.sort_key,k.key_blob
            FROM residuals r
            JOIN nondominated_costs n USING(key_id,c0,c1,c2,c3,c4)
            JOIN residual_keys k USING(key_id)
            ORDER BY r.sort_key
        """)
        for row in frontier_rows:
            (source_ordinal, _parent_id, residual_id, source_id,
             c0, c1, c2, c3, c4, peak_excess, strict, stratum,
             sort_key, key_blob) = row
            key = pickle.loads(key_blob)
            residual = SupplierResidual(
                _unpacked_id(residual_id), _unpacked_id(source_id),
                str(key[0]), str(key[1]),
                str(key[2]), str(key[3]), tuple(key[4]), tuple(key[7]),
                int(peak_excess), bool(strict), str(stratum),
                (int(c0), int(c1), int(c2), int(c3), int(c4)), None,
            )
            connection.execute(
                "INSERT INTO frontier VALUES(?,?,?,?)", (
                    frontier_ordinal, _packed_id(residual.source_id),
                    int(source_ordinal), sort_key,
                ),
            )
            frontier_ordinal += 1
            stratum_counts[residual.steering_stratum] += 1
            any_improvement |= residual.strict_improvement
            for layer in _analysis_layer_names(residual):
                connection.execute(
                    "INSERT INTO frontier_layers VALUES(?,?,?,?)", (
                        layer_ordinal, layer, int(source_ordinal),
                        sort_key,
                    ),
                )
                layer_ordinal += 1
        finalized_outputs = finalize_append_tables(connection, {
            "ambiguities": (
                (("state_key",), ("ambiguity_id",)), (),
            ),
            "frontier": (
                (("source_ordinal",),), (("parent_id", "source_ordinal"),
                                      ("sort_key",)),
            ),
            "frontier_layers": (
                (("layer", "source_ordinal"),), (("layer", "sort_key"),),
            ),
        })
        _require(
            finalized_outputs
            == (ambiguity_ordinal, frontier_ordinal, layer_ordinal),
            "analysis output populations changed during finalization",
        )

        def scalar(query: str, parameters: Sequence[object] = ()) -> int:
            row = connection.execute(query, tuple(parameters)).fetchone()
            return 0 if row is None or row[0] is None else int(row[0])

        interface_count = len(_rows(interfaces, "interfaces", "demands"))
        root_presentations = _rows(
            presentations, "root_presentations", "first_stage_presentations",
        )
        plan26_connectors = _field(handoff, "connectors", _field(
            _field(handoff, "plan26_handoff"), "connectors",
        ))
        inherited_a = len(_rows(
            plan26_connectors, "atomic_variant_audits", "atomic_audits",
        ))
        a_count = int(_field(
            presentations, "root_presentation_count",
            _field(presentations, "plan26_atomic_presentation_count",
                   inherited_a or len(root_presentations)),
        ))
        populations_map = {
            "D": interface_count, "A": a_count, "Q": q_count,
            "S": scalar(
                "SELECT count(*) FROM (SELECT presentation_id FROM "
                "replay_population GROUP BY presentation_id "
                "HAVING max(source_ready) = 1)"
            ),
            "M": scalar(
                "SELECT count(*) FROM (SELECT presentation_id FROM "
                "replay_population GROUP BY presentation_id "
                "HAVING max(materialized) = 1)"
            ),
            "K": scalar(
                "SELECT count(*) FROM (SELECT presentation_id FROM "
                "continuation_population GROUP BY presentation_id "
                "HAVING max(k4_committed) = 1)"
            ),
            "Z": scalar("SELECT sum(success_routes) "
                        "FROM continuation_population"),
            "L": scalar("SELECT count(*) FROM ambiguities WHERE "
                        "payload IS NOT NULL AND ambiguity_id IN "
                        "(SELECT ambiguity_id FROM ambiguities)"),
        }
        # L counts only genuinely new critical pairs, not every comparison.
        populations_map["L"] = sum(
            pickle.loads(payload).classification
            == "nontrivial_critical_pair"
            for (payload,) in connection.execute(
                "SELECT payload FROM ambiguities ORDER BY state_key"
            )
        )
        authority_rows = []
        for authority_name in AUTHORITIES:
            values = (
                ("Q", q_counts.get(authority_name, 0)),
                ("S", scalar(
                    "SELECT count(*) FROM (SELECT presentation_id FROM "
                    "replay_population WHERE authority = ? "
                    "GROUP BY presentation_id HAVING max(source_ready) = 1)",
                    (authority_name,),
                )),
                ("M", scalar(
                    "SELECT count(*) FROM (SELECT presentation_id FROM "
                    "replay_population WHERE authority = ? "
                    "GROUP BY presentation_id HAVING max(materialized) = 1)",
                    (authority_name,),
                )),
                ("K", scalar(
                    "SELECT count(*) FROM (SELECT presentation_id FROM "
                    "continuation_population WHERE authority = ? "
                    "GROUP BY presentation_id "
                    "HAVING max(k4_committed) = 1)", (authority_name,),
                )),
                ("Z", scalar(
                    "SELECT sum(success_routes) FROM continuation_population "
                    "WHERE authority = ?", (authority_name,),
                )),
            )
            authority_rows.append((authority_name, values))
        population_rows = tuple(
            (name, populations_map[name]) for name in POPULATION_NAMES
        )
        authority_tuple = tuple(authority_rows)
        stratum_rows = tuple(
            (name, stratum_counts.get(name, 0)) for name in STEERING_STRATA
        )
        layer_names = (
            "source_demand", "occurrence_materialization", "k4_readiness",
            "continuation_repair", "ambiguity",
        )
        layer_counts = {
            name: (0 if name == "ambiguity" else scalar(
                "SELECT count(*) FROM frontier_layers WHERE layer = ?", (name,),
            )) for name in layer_names
        }
        residual_count = scalar("SELECT count(*) FROM residuals")
        frontier_count = scalar("SELECT count(*) FROM frontier")
        ambiguity_count = scalar("SELECT count(*) FROM ambiguities")
        frontier_view = _SQLiteAnalysisSequence(
            path, "frontier", frontier_count,
        )
        frontier_id_stream = (
            _unpacked_id(row[0]) for row in connection.execute(
                "SELECT r.residual_id FROM frontier f JOIN residuals r "
                "ON r.ordinal=f.source_ordinal ORDER BY r.residual_id"
            )
        )
        decision = decide_plan28(
            populations_map, complete=True, stratum_counts=stratum_counts,
            any_strict_improvement=any_improvement,
            frontier_id_stream=frontier_id_stream,
        )
        residual_columns = (
            "r.residual_id,r.source_id,r.c0,r.c1,r.c2,r.c3,r.c4,"
            "r.peak_excess,r.strict,r.stratum,k.key_blob"
        )
        frontier_hash = _stable_sql_residual_list(
            connection,
            f"SELECT {residual_columns} FROM frontier f "
            "JOIN residuals r ON r.ordinal=f.source_ordinal "
            "JOIN residual_keys k USING(key_id) ORDER BY f.sort_key",
        )
        ambiguity_hash = _stable_sql_payload_list(
            connection, "SELECT payload FROM ambiguities ORDER BY state_key",
        )
        layer_hashes = {
            name: stable_digest([]) if name == "ambiguity" else
            _stable_sql_residual_list(
                connection,
                f"SELECT {residual_columns} FROM frontier_layers f "
                "JOIN residuals r ON r.ordinal=f.source_ordinal "
                "JOIN residual_keys k USING(key_id) "
                "WHERE f.layer = ? ORDER BY f.sort_key", (name,),
            ) for name in layer_names
        }
        analysis_id = _stable_analysis_atlas_id(
            connection, populations=population_rows, authority=authority_tuple,
            layers=layer_names, stratum_rows=stratum_rows, complete=True,
            decision_id=decision.decision_id,
        )
        summary = {
            "frontier_sha256": frontier_hash,
            "ambiguity_sha256": ambiguity_hash,
            "layer_counts": layer_counts, "layer_hashes": layer_hashes,
        }
        for key, value in {
            "schema": "plan27_analysis_spool_v2", "complete": True,
            "analysis_id": analysis_id, "summary": summary,
            "state": {
                "populations": population_rows,
                "authority_populations": authority_tuple,
                "stratum_counts": stratum_rows,
                "decision": decision,
            },
        }.items():
            connection.execute(
                "INSERT INTO metadata VALUES(?,?)",
                (key, sqlite3.Binary(pickle.dumps(value, protocol=5))),
            )
        connection.commit()
    except BaseException:
        connection.close()
        if temporary is not None:
            temporary.cleanup()  # type: ignore[attr-defined]
        raise
    finally:
        connection.close()

    residual_view = _SQLiteAnalysisSequence(path, "residuals", residual_count)
    ambiguity_view = _SQLiteAnalysisSequence(
        path, "ambiguities", ambiguity_count,
    )
    layers = tuple((
        name,
        (() if name == "ambiguity" else _SQLiteAnalysisSequence(
            path, "frontier_layers", layer_counts[name], layer=name,
        )),
    ) for name in layer_names)
    return Plan27AnalysisAtlas(
        population_rows, authority_tuple, residual_view, frontier_view, layers,
        stratum_rows, ambiguity_view, True, decision, analysis_id,
        summary, path, temporary,
    )


def load_plan27_analysis_spooled(
    handoff: object, interfaces: object, presentations: object, replay: object,
    *, spool_path: str,
) -> Plan27AnalysisAtlas:
    """Open a finalized analysis atlas, rebuilding only omitted v2 metadata.

    Early Plan-27 v2 spools predate the compact ``state`` metadata record.
    Their scientific tables are complete, so the fallback streams the frozen
    frontier identities once to recover the decision binding; it never
    regenerates residuals or changes the database.
    """

    path = os.path.abspath(spool_path)
    _require(os.path.isfile(path) and os.path.getsize(path) > 0,
             "finalized analysis spool is absent")
    connection = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        try:
            metadata = {
                str(key): pickle.loads(value.tobytes() if isinstance(
                    value, memoryview,
                ) else value)
                for key, value in connection.execute(
                    "SELECT key,value FROM metadata"
                )
            }
        except (sqlite3.Error, pickle.PickleError, EOFError, ValueError) as error:
            raise Plan27AnalysisError(
                "finalized analysis metadata is malformed"
            ) from error
        _require(
            metadata.get("schema") == "plan27_analysis_spool_v2"
            and metadata.get("complete") is True,
            "analysis spool is not a complete v2 atlas",
        )
        residual_count = require_finalized_table(
            path, "residuals", connection=connection,
        )[1]
        frontier_count = require_finalized_table(
            path, "frontier", connection=connection,
        )[1]
        ambiguity_count = require_finalized_table(
            path, "ambiguities", connection=connection,
        )[1]
        require_finalized_table(
            path, "frontier_layers", connection=connection,
        )
        summary = metadata.get("summary")
        analysis_id = str(metadata.get("analysis_id", ""))
        _require(
            isinstance(summary, Mapping)
            and len(analysis_id) == 64
            and all(character in "0123456789abcdef" for character in analysis_id),
            "finalized analysis summary or identity is malformed",
        )
        layer_counts = summary.get("layer_counts")
        _require(isinstance(layer_counts, Mapping),
                 "finalized analysis lost its layer counts")
        layer_names = (
            "source_demand", "occurrence_materialization", "k4_readiness",
            "continuation_repair", "ambiguity",
        )
        _require(set(layer_counts) == set(layer_names),
                 "finalized analysis layer registry changed")

        state = metadata.get("state")
        if isinstance(state, Mapping):
            population_rows = tuple(state.get("populations", ()))
            authority_tuple = tuple(state.get("authority_populations", ()))
            stratum_rows = tuple(state.get("stratum_counts", ()))
            decision = state.get("decision")
            _require(isinstance(decision, Plan28Decision),
                     "finalized analysis decision state is malformed")
        else:
            # Recover the compact state omitted by the first v2 writer.
            interface_count = len(_rows(interfaces, "interfaces", "demands"))
            plan26_connectors = _field(handoff, "connectors", _field(
                _field(handoff, "plan26_handoff"), "connectors",
            ))
            inherited_a = len(_rows(
                plan26_connectors, "atomic_variant_audits", "atomic_audits",
            ))
            a_count = int(_field(
                presentations, "root_presentation_count",
                _field(presentations, "plan26_atomic_presentation_count",
                       inherited_a),
            ))
            ambiguity_view_for_count = _SQLiteAnalysisSequence(
                path, "ambiguities", ambiguity_count,
            )
            l_count = sum(
                row.classification == "nontrivial_critical_pair"
                for row in ambiguity_view_for_count
            )
            populations_map = {
                "D": interface_count, "A": a_count,
                "Q": len(_rows(presentations, "presentations", "rows")),
                "S": int(_field(replay, "source_ready_count", 0)),
                "M": int(_field(replay, "materialized_count", 0)),
                "K": int(_field(replay, "k4_commit_count", 0)),
                "Z": int(_field(replay, "success_count", 0)),
                "L": l_count,
            }
            population_rows = tuple(
                (name, populations_map[name]) for name in POPULATION_NAMES
            )
            q_by_authority = dict(_field(
                presentations, "kind_counts", (),
            ))
            replay_authority = _field(replay, "authority_counts", {})
            authority_tuple = tuple((authority, (
                ("Q", int(q_by_authority.get(authority, 0))),
                ("S", int(replay_authority[authority]["source_ready"])),
                ("M", int(replay_authority[authority]["materialized"])),
                ("K", int(replay_authority[authority]["k4_commits"])),
                ("Z", int(replay_authority[authority]["success_routes"])),
            )) for authority in AUTHORITIES)
            measured_strata = {
                str(name): int(count) for name, count in connection.execute(
                    "SELECT r.stratum,count(*) FROM frontier f "
                    "JOIN residuals r ON r.ordinal=f.source_ordinal "
                    "GROUP BY r.stratum"
                )
            }
            _require(set(measured_strata) <= set(STEERING_STRATA),
                     "finalized analysis contains an unknown steering stratum")
            stratum_rows = tuple(
                (name, measured_strata.get(name, 0))
                for name in STEERING_STRATA
            )
            strict = connection.execute(
                "SELECT max(r.strict) FROM frontier f "
                "JOIN residuals r ON r.ordinal=f.source_ordinal"
            ).fetchone()
            frontier_ids = (
                _unpacked_id(row[0]) for row in connection.execute(
                    "SELECT r.residual_id FROM frontier f "
                    "JOIN residuals r ON r.ordinal=f.source_ordinal "
                    "ORDER BY r.residual_id"
                )
            )
            decision = decide_plan28(
                populations_map, complete=True,
                stratum_counts=dict(stratum_rows),
                any_strict_improvement=bool(strict and strict[0]),
                frontier_id_stream=frontier_ids,
            )
            _require(decision.frontier_count == frontier_count,
                     "recovered decision does not bind the finalized frontier")
    finally:
        connection.close()

    residual_view = _SQLiteAnalysisSequence(path, "residuals", residual_count)
    frontier_view = _SQLiteAnalysisSequence(path, "frontier", frontier_count)
    ambiguity_view = _SQLiteAnalysisSequence(
        path, "ambiguities", ambiguity_count,
    )
    layers = tuple((
        name,
        (() if name == "ambiguity" else _SQLiteAnalysisSequence(
            path, "frontier_layers", int(layer_counts[name]), layer=name,
        )),
    ) for name in layer_names)
    return Plan27AnalysisAtlas(
        population_rows, authority_tuple, residual_view, frontier_view, layers,
        stratum_rows, ambiguity_view, True, decision, analysis_id,
        summary, path, None,
    )


def compile_plan27_analysis(
    handoff: object, interfaces: object, presentations: object, replay: object,
    *, spool_path: str | None = None,
) -> Plan27AnalysisAtlas:
    """Rebuild typed populations, exact fronts, and the sole Plan-28 branch."""

    if spool_path is not None:
        return compile_plan27_analysis_spooled(
            handoff, interfaces, presentations, replay, spool_path=spool_path,
        )

    interface_rows = _rows(interfaces, "interfaces", "demands")
    presentation_rows = _rows(presentations, "presentations", "rows")
    prefix = _rows(replay, "prefix_replays", "replays")
    continuations = _rows(replay, "continuations")
    ambiguities = compile_ambiguities(replay)
    root_presentations = _rows(
        presentations, "root_presentations", "first_stage_presentations",
    )
    plan26_connectors = _field(handoff, "connectors", _field(
        _field(handoff, "plan26_handoff"), "connectors",
    ))
    inherited_a = len(_rows(
        plan26_connectors, "atomic_variant_audits", "atomic_audits",
    ))
    a_count = int(_field(
        presentations, "root_presentation_count",
        _field(presentations, "plan26_atomic_presentation_count",
               inherited_a or len(root_presentations)),
    ))
    populations = {
        "D": len(interface_rows), "A": a_count,
        "Q": len(presentation_rows),
        "S": len({str(_field(row, "presentation_id")) for row in prefix
                  if bool(_field(row, "source_ready", False))}),
        "M": len({str(_field(row, "presentation_id")) for row in prefix
                  if bool(_field(row, "materialized", False))}),
        "K": len({str(_field(row, "presentation_id")) for row in continuations
                  if bool(_field(row, "k4_committed", False))}),
        "Z": sum(bool(_field(row, "coordinate_success", False))
                 for row in continuations),
        "L": sum(
            row.classification == "nontrivial_critical_pair"
            for row in ambiguities
        ),
    }
    residuals = _as_residuals(interfaces, presentations, replay)
    frontier = tuple(co_minimal_residuals(residuals))
    layers = (
        ("source_demand", tuple(row for row in frontier
                                if row.steering_stratum in {
                                    "depth_three", "alphabet_hole",
                                    "no_target_rooted_two_hop_path",
                                })),
        ("occurrence_materialization", tuple(row for row in frontier
                                             if row.steering_stratum
                                             == "interface_conflict")),
        ("k4_readiness", tuple(row for row in frontier
                               if "collapsed_k4" in row.first_failure.lower()
                               or "r2" in row.first_failure.lower())),
        ("continuation_repair", tuple(row for row in frontier
                                      if "chart" in row.first_failure
                                      or "repair" in row.first_failure)),
        ("ambiguity", ()),
    )
    stratum_counts = Counter(row.steering_stratum for row in frontier)
    complete = bool(
        _field(interfaces, "complete", True)
        and _field(presentations, "complete", True)
        and _field(presentations, "cursor") is None
        and _field(replay, "complete", True)
    )
    decision = decide_plan28(
        populations, complete=complete, stratum_counts=stratum_counts,
        frontier=frontier,
        any_strict_improvement=any(row.strict_improvement for row in frontier),
    )
    population_rows = tuple((name, populations[name]) for name in POPULATION_NAMES)
    authority = _authority_populations(presentations, replay)
    stratum_rows = tuple((name, stratum_counts.get(name, 0))
                         for name in STEERING_STRATA)
    values = {
        "populations": [list(row) for row in population_rows],
        "authority_populations": [[name, [list(row) for row in rows]]
                                  for name, rows in authority],
        "residual_ids": [row.residual_id for row in residuals],
        "frontier_ids": [row.residual_id for row in frontier],
        "frontiers_by_layer": [[name, [row.residual_id for row in rows]]
                               for name, rows in layers],
        "stratum_counts": [list(row) for row in stratum_rows],
        "ambiguity_ids": [row.ambiguity_id for row in ambiguities],
        "complete": complete, "decision_id": decision.decision_id,
    }
    return Plan27AnalysisAtlas(
        population_rows, authority, residuals, frontier, layers,
        stratum_rows, ambiguities, complete, decision,
        stable_digest({"schema": "plan27_analysis_atlas_v1", **values}),
    )


compile_analysis_atlas = compile_plan27_analysis


__all__ = [
    "DECISION_ORDER", "PLAN28_RECOMMENDATIONS", "POPULATION_NAMES",
    "STEERING_STRATA", "AmbiguityDifference", "Plan27AnalysisAtlas",
    "Plan27AnalysisError", "Plan28Decision", "SupplierResidual",
    "classify_steering_stratum", "co_minimal_residuals",
    "compile_ambiguities", "compile_plan27_analysis",
    "compile_plan27_analysis_spooled",
    "compile_analysis_atlas", "decide_plan28",
    "load_plan27_analysis_spooled",
]
