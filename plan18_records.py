#!/usr/bin/env python3
"""Strict compact records for the Plan-18 terminal foundation.

The records in this module deliberately retain literal :class:`TermWitness`
factors.  Constructors replay the rank-one witnesses and coefficientwise
equalities.  The separately pinned whole-fixture digest authenticates the
frozen Plan-17 provenance metadata and route ledgers; only an explicit live
reconciliation independently re-derives those fields from their producer.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import Iterable, Mapping, Sequence

from plan14_records import add_sparse, negate_sparse
from plan17_records import TermKey, TermWitness, term_sum
from u3_branch import stable_digest


PLAN18_TERMINAL_SCHEMA_VERSION = 1
HEX_ID_LENGTH = 64
EXPECTED_TERMINAL_FIXTURE_SHA256 = (
    "8c3982e94fe3af42a718bcb3b9a42ce380927162b9479a8e602ded109bf4a7d2"
)
PARKED_PLAN17_STATE_IDS = (
    "0006f02a8aa8da60a3fb6adf256b18cc7441f3bf6f7a6b08872f4ffb35e3d290",
    "3b1cbb090f55f43082f3aff81759aec01771daab993f07e85e67e4fa1dfcd0a7",
    "59624174d4dac461ad17f6e92bc72edabf9bde35877b2e5ae50f29f49864eb04",
)
PARKED_PLAN17_JOINT_STATE_ID = (
    "c0bd87e17d596f7909dfc855e99721e2ed4bb48879fe904446467a83a4523bfe"
)
PARKED_PLAN17_PREFIX_SHA256 = (
    "3e96da05e1b1d3f3d6d9aa0b2a1d80d56e276e8fc053c9f104c8c31fa2dc2951"
)

PLAN17_ARTIFACT_DIGESTS = (
    ("manifest", "7fb0f8668ade58e40668ebdc68dc06ca86227520d8ba75b1ca1bbd83a6eb491c"),
    ("rooted_replay", "3b4bb5f1a1a3b9ce9bb1ab752b239f65570dad0fb87766f58e72f5abcb90b3fd"),
    ("rooted_orbits", "3f31a2fa99696507cf3b11098bf9aca7804184e01b94dcf222cf1aeb0e0344ba"),
    ("factorization_fibers", "ce018d7f6597883aa9ede988344daad8ccc0850df504ebc8135d36fbc6b22a36"),
    ("three_seed_bridge", "9a74749ff3fa6b6934f7523340e155829d01d9a5481e7979d1c3dc4b47aa72d4"),
    ("calibration", "bb7e6d6dd1de6549aad3f6e43544fba1d45f25d8ce89991fc4df0402cffd7c03"),
    ("steering_report", "c8480c60628929310aeea765485ccb9bdfb57e57b97eef564d9458e1f5950754"),
)


class Plan18RecordError(ValueError):
    """A terminal fixture record is malformed or loses exact authority."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan18RecordError(message)


def _valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == HEX_ID_LENGTH
        and all(character in "0123456789abcdef" for character in value)
    )


def _json_dict(value: object, label: str) -> dict[str, object]:
    _require(type(value) is dict and all(type(key) is str for key in value),
             f"serialized {label} must be a JSON object")
    return value  # type: ignore[return-value]


def _json_list(value: object, label: str) -> list[object]:
    _require(type(value) is list, f"serialized {label} must be a JSON array")
    return value  # type: ignore[return-value]


def _json_str(value: object, label: str) -> str:
    _require(type(value) is str, f"serialized {label} must be a string")
    return value


def _json_int(value: object, label: str) -> int:
    _require(type(value) is int, f"serialized {label} must be an integer")
    return value


def _json_bool(value: object, label: str) -> bool:
    _require(type(value) is bool, f"serialized {label} must be Boolean")
    return value


def _json_str_tuple(value: object, label: str) -> tuple[str, ...]:
    rows = _json_list(value, label)
    _require(all(type(row) is str for row in rows),
             f"serialized {label} contains a non-string")
    return tuple(rows)  # type: ignore[return-value]


def _json_int_tuple(value: object, label: str) -> tuple[int, ...]:
    rows = _json_list(value, label)
    _require(all(type(row) is int for row in rows),
             f"serialized {label} contains a non-integer")
    return tuple(rows)  # type: ignore[return-value]


def _json_exact_equal(left: object, right: object) -> bool:
    """Compare JSON values without Python's ``True == 1`` coercion."""

    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return (left.keys() == right.keys()  # type: ignore[union-attr]
                and all(_json_exact_equal(left[key], right[key])  # type: ignore[index]
                        for key in left))  # type: ignore[union-attr]
    if type(left) is list:
        return (len(left) == len(right)  # type: ignore[arg-type]
                and all(_json_exact_equal(a, b)
                        for a, b in zip(left, right)))  # type: ignore[arg-type]
    return left == right


def _require_json_round_trip(
    supplied: dict[str, object], rebuilt: dict[str, object], label: str,
) -> None:
    _require(_json_exact_equal(supplied, rebuilt),
             f"serialized {label} has a coerced, missing, extra, or stale field")


def _canonical_terms(values: Iterable[TermWitness]) -> tuple[TermWitness, ...]:
    rows = tuple(sorted(values, key=lambda row: row.term_key))
    _require(
        rows
        and len({row.term_key for row in rows}) == len(rows)
        and len({row.column for row in rows}) == len(rows),
        "an exact presentation side is empty or repeats a term/support column",
    )
    return rows


def _term_key_data(term: TermKey) -> list[object]:
    return [term[0], [list(entry) for entry in term[1]]]


def term_key_from_data(value: object) -> TermKey:
    row = _json_list(value, "TermKey")
    _require(len(row) == 2, "serialized TermKey is malformed")
    column = _json_int(row[0], "TermKey column")
    supplied = _json_list(row[1], "TermKey entries")
    parsed = []
    for entry in supplied:
        pair = _json_list(entry, "TermKey sparse entry")
        _require(len(pair) == 2, "serialized TermKey sparse entry is malformed")
        parsed.append((
            _json_int(pair[0], "TermKey cell"),
            _json_int(pair[1], "TermKey coefficient"),
        ))
    entries = tuple(parsed)
    _require(
        entries == tuple(sorted(entries))
        and len({cell for cell, _ in entries}) == len(entries)
        and all(0 <= cell < 729 and coefficient != 0
                for cell, coefficient in entries),
        "serialized TermKey entries are not canonical sparse coordinates",
    )
    return column, entries


def term_witness_to_data(term: TermWitness) -> dict[str, object]:
    _require(type(term) is TermWitness, "literal terminal term has wrong type")
    return term.to_data()


def term_witness_from_data(value: object) -> TermWitness:
    data = _json_dict(value, "TermWitness")
    entries = _json_list(data.get("entries"), "TermWitness entries")
    factors = _json_list(data.get("factors"), "TermWitness factors")
    result = TermWitness(
        _json_int(data.get("column"), "TermWitness column"),
        tuple(term_key_from_data([0, [row]])[1][0] for row in entries),
        tuple(_json_int_tuple(factor, "TermWitness factor")
              for factor in factors),  # type: ignore[arg-type]
        _json_str(data.get("spatial_class"), "TermWitness spatial class"),
        _json_str(data.get("profile"), "TermWitness profile"),
        _json_bool(data.get("flexible"), "TermWitness flexible flag"),
        _json_str(data.get("term_sha256"), "TermWitness digest"),
    )
    _require_json_round_trip(data, result.to_data(), "TermWitness")
    return result


def _terms_to_data(values: Sequence[TermWitness]) -> list[dict[str, object]]:
    return [term_witness_to_data(row) for row in values]


def _terms_from_data(values: object) -> tuple[TermWitness, ...]:
    return tuple(term_witness_from_data(row)
                 for row in _json_list(values, "exact term list"))


def _route_identity_payload(route: "TerminalRoute") -> dict[str, object]:
    """Return the exact payload used by the live route extractor."""

    return {
        "schema": "plan18_terminal_application_route_v1",
        "application_state_id": route.application_state_id,
        "start_state_id": route.start_state_id,
        "seed_id": route.seed_id,
        "orbit_family_id": route.orbit_family_id,
        "origin_authority": route.origin_authority,
        "origin_entry_ids": list(route.origin_entry_ids),
        "state_path_ids": list(route.state_path_ids),
        "move_ids": [row.move_id for row in route.steps],
        "peak_cost": route.peak_cost,
        "resources": list(route.resource_columns),
        "causal": [_term_key_data(row) for row in route.causal_terms],
        "companions": [_term_key_data(row) for row in route.companion_ports],
    }


def _route_term_layers(
    endpoint_terms: Sequence[TermKey], route: "TerminalRoute",
) -> tuple[tuple[TermKey, ...], ...]:
    """Replay an exact route backwards from its bound final endpoint."""

    current = tuple(sorted(endpoint_terms))
    _require(
        len({column for column, _ in current}) == len(current),
        "terminal endpoint repeats a support column",
    )
    reverse_layers = [current]
    for step in reversed(route.steps):
        _require(len(current) == step.result_cost,
                 "terminal route result cost disagrees with its exact endpoint")
        live = set(current)
        produced = set(step.produced_terms)
        _require(produced <= live,
                 "terminal route result lacks the exact produced side")
        remaining = live - produced
        remaining_columns = {column for column, _ in remaining}
        _require(not any(column in remaining_columns
                         for column, _ in step.required_terms),
                 "terminal route reverse step creates a support collision")
        current = tuple(sorted(remaining | set(step.required_terms)))
        _require(
            len(current) == step.source_cost
            and len({column for column, _ in current}) == len(current),
            "terminal route source cost/support does not reverse-replay",
        )
        reverse_layers.append(current)
    layers = tuple(reversed(reverse_layers))
    _require(len(layers) == len(route.steps) + 1,
             "terminal route layer count changed")
    return layers


def _normalize_witness_union(
    values: Iterable[TermWitness],
) -> tuple[TermWitness, ...]:
    """Cancel only literal inverse terms and reject remaining column reuse."""

    pending: dict[TermKey, list[TermWitness]] = {}
    for term in values:
        inverse = (term.column, negate_sparse(term.entries))
        if pending.get(inverse):
            pending[inverse].pop()
            if not pending[inverse]:
                del pending[inverse]
        else:
            pending.setdefault(term.term_key, []).append(term)
    rows = tuple(sorted(
        (term for bucket in pending.values() for term in bucket),
        key=lambda row: row.term_key,
    ))
    _require(len({row.term_key for row in rows}) == len(rows)
             and len({row.column for row in rows}) == len(rows),
             "exact coupled union retains a repeated term/support column")
    return rows


def _apply_exact_direction(
    source: Sequence[TermWitness], direction: "DirectedExactRelation",
) -> tuple[TermWitness, ...]:
    """Apply one literal relation side to a normalized exact union."""

    live = {row.term_key: row for row in source}
    required = {row.term_key: row for row in direction.required_terms}
    _require(set(required) <= set(live),
             "coupled source lacks the exact required occurrence")
    for key in required:
        _require(live[key] == required[key],
                 "coupled required occurrence changed its literal factors")
        del live[key]
    remaining_columns = {row.column for row in live.values()}
    _require(not any(row.column in remaining_columns
                     for row in direction.produced_terms),
             "coupled exact relation creates a target-column collision")
    return _canonical_terms(tuple(live.values()) + direction.produced_terms)


@dataclass(frozen=True, slots=True)
class TerminalStep:
    """One exact relation step in a single-seed application route."""

    move_id: str
    source_state_id: str
    result_state_id: str
    required_terms: tuple[TermKey, ...]
    produced_terms: tuple[TermKey, ...]
    owner_seed_id: str
    source_cost: int
    result_cost: int

    def __post_init__(self) -> None:
        _require(all(_valid_id(value) for value in (
            self.move_id, self.source_state_id, self.result_state_id,
            self.owner_seed_id,
        )), "terminal step ID is malformed")
        _require(
            self.required_terms == tuple(sorted(set(self.required_terms)))
            and self.produced_terms == tuple(sorted(set(self.produced_terms)))
            and bool(self.required_terms) and bool(self.produced_terms),
            "terminal step sides are empty, duplicated, or noncanonical",
        )
        _require(
            type(self.source_cost) is int and self.source_cost >= 1
            and type(self.result_cost) is int and self.result_cost >= 1,
            "terminal step cost is invalid",
        )

    def to_data(self) -> dict[str, object]:
        return {
            "move_id": self.move_id,
            "source_state_id": self.source_state_id,
            "result_state_id": self.result_state_id,
            "required_terms": [_term_key_data(row) for row in self.required_terms],
            "produced_terms": [_term_key_data(row) for row in self.produced_terms],
            "owner_seed_id": self.owner_seed_id,
            "source_cost": self.source_cost,
            "result_cost": self.result_cost,
        }

    @classmethod
    def from_data(cls, value: object) -> "TerminalStep":
        data = _json_dict(value, "terminal step")
        result = cls(
            _json_str(data.get("move_id"), "terminal step move ID"),
            _json_str(data.get("source_state_id"), "terminal step source ID"),
            _json_str(data.get("result_state_id"), "terminal step result ID"),
            tuple(term_key_from_data(row) for row in _json_list(
                data.get("required_terms"), "terminal step required terms"
            )),
            tuple(term_key_from_data(row) for row in _json_list(
                data.get("produced_terms"), "terminal step produced terms"
            )),
            _json_str(data.get("owner_seed_id"), "terminal step owner"),
            _json_int(data.get("source_cost"), "terminal step source cost"),
            _json_int(data.get("result_cost"), "terminal step result cost"),
        )
        _require_json_round_trip(data, result.to_data(), "terminal step")
        return result


@dataclass(frozen=True, slots=True)
class TerminalRoute:
    """One history-bearing route to a mathematical seed terminal."""

    route_id: str
    application_state_id: str
    start_state_id: str
    seed_id: str
    orbit_family_id: str
    origin_authority: str
    origin_entry_ids: tuple[str, ...]
    state_path_ids: tuple[str, ...]
    steps: tuple[TerminalStep, ...]
    inherited_global_depth: int
    local_depth: int
    peak_cost: int
    resource_columns: tuple[int, ...]
    causal_terms: tuple[TermKey, ...]
    companion_ports: tuple[TermKey, ...]

    def __post_init__(self) -> None:
        _require(all(_valid_id(value) for value in (
            self.route_id, self.application_state_id, self.start_state_id,
            self.seed_id, self.orbit_family_id,
        )), "terminal route identity is malformed")
        _require(self.origin_authority in {
            "fixture_identity_rooted", "H_root_semantic_only",
        }, "terminal route authority was promoted or lost")
        _require(
            self.origin_entry_ids == tuple(sorted(set(self.origin_entry_ids)))
            and self.origin_entry_ids
            and all(_valid_id(value) for value in self.origin_entry_ids),
            "terminal route origins are empty or noncanonical",
        )
        _require(
            self.state_path_ids and self.state_path_ids[0] == self.start_state_id
            and self.state_path_ids[-1] == self.application_state_id
            and len(self.state_path_ids) == len(self.steps) + 1
            and all(_valid_id(value) for value in self.state_path_ids),
            "terminal route state path is malformed",
        )
        _require(
            all(step.source_state_id == self.state_path_ids[index]
                and step.result_state_id == self.state_path_ids[index + 1]
                and step.owner_seed_id == self.seed_id
                for index, step in enumerate(self.steps)),
            "terminal route step chain or tagged owner does not replay",
        )
        _require(
            type(self.inherited_global_depth) is int
            and type(self.local_depth) is int
            and type(self.peak_cost) is int
            and self.inherited_global_depth == 4
            and self.local_depth == len(self.steps)
            and 0 <= self.local_depth <= 3
            and self.peak_cost >= 1,
            "terminal route depth or peak cost is invalid",
        )
        _require(
            self.resource_columns == tuple(sorted(set(self.resource_columns)))
            and all(type(value) is int for value in self.resource_columns)
            and self.causal_terms == tuple(sorted(set(self.causal_terms)))
            and self.companion_ports == tuple(sorted(set(self.companion_ports))),
            "terminal route resource/occurrence ledgers are noncanonical",
        )
        _require(self.route_id == stable_digest(_route_identity_payload(self)),
                 "terminal route ID does not bind its authority/path/ledgers")

    @property
    def declared_grammar_rooted(self) -> bool:
        return self.origin_authority == "fixture_identity_rooted"

    def to_data(self) -> dict[str, object]:
        return {
            "route_id": self.route_id,
            "application_state_id": self.application_state_id,
            "start_state_id": self.start_state_id,
            "seed_id": self.seed_id,
            "orbit_family_id": self.orbit_family_id,
            "origin_authority": self.origin_authority,
            "origin_entry_ids": list(self.origin_entry_ids),
            "state_path_ids": list(self.state_path_ids),
            "steps": [row.to_data() for row in self.steps],
            "inherited_global_depth": self.inherited_global_depth,
            "local_depth": self.local_depth,
            "peak_cost": self.peak_cost,
            "resource_columns": list(self.resource_columns),
            "causal_terms": [_term_key_data(row) for row in self.causal_terms],
            "companion_ports": [_term_key_data(row) for row in self.companion_ports],
            "declared_grammar_rooted": self.declared_grammar_rooted,
        }

    @classmethod
    def from_data(cls, value: object) -> "TerminalRoute":
        data = _json_dict(value, "terminal route")
        result = cls(
            _json_str(data.get("route_id"), "terminal route ID"),
            _json_str(data.get("application_state_id"),
                      "terminal application state ID"),
            _json_str(data.get("start_state_id"), "terminal start state ID"),
            _json_str(data.get("seed_id"), "terminal seed ID"),
            _json_str(data.get("orbit_family_id"), "terminal orbit family ID"),
            _json_str(data.get("origin_authority"), "terminal authority"),
            _json_str_tuple(data.get("origin_entry_ids"),
                            "terminal origin entry IDs"),
            _json_str_tuple(data.get("state_path_ids"),
                            "terminal state path IDs"),
            tuple(TerminalStep.from_data(row) for row in _json_list(
                data.get("steps"), "terminal route steps"
            )),
            _json_int(data.get("inherited_global_depth"),
                      "terminal inherited depth"),
            _json_int(data.get("local_depth"), "terminal local depth"),
            _json_int(data.get("peak_cost"), "terminal peak cost"),
            _json_int_tuple(data.get("resource_columns"),
                            "terminal resource columns"),
            tuple(term_key_from_data(row) for row in _json_list(
                data.get("causal_terms"), "terminal causal terms"
            )),
            tuple(term_key_from_data(row) for row in _json_list(
                data.get("companion_ports"), "terminal companion ports"
            )),
        )
        _require_json_round_trip(data, result.to_data(), "terminal route")
        return result


@dataclass(frozen=True, slots=True)
class SingleSeedTerminal:
    """One exact mathematical presentation with every application route."""

    terminal_id: str
    seed_id: str
    seed_term: TermWitness
    goal_pair: tuple[int, int]
    endpoint_terms: tuple[TermWitness, ...]
    routes: tuple[TerminalRoute, ...]

    def __post_init__(self) -> None:
        _require(_valid_id(self.terminal_id) and _valid_id(self.seed_id),
                 "single-seed terminal identity is malformed")
        terms = _canonical_terms(self.endpoint_terms)
        _require(term_sum(terms) == self.seed_term.entries,
                 "single-seed terminal does not sum to its primitive seed")
        _require(
            type(self.goal_pair) is tuple and len(self.goal_pair) == 2
            and all(type(value) is int for value in self.goal_pair)
            and self.goal_pair[0] < self.goal_pair[1],
            "single-seed terminal goal pair is malformed",
        )
        _require(
            self.routes == tuple(sorted(self.routes, key=lambda row: row.route_id))
            and self.routes
            and len({row.route_id for row in self.routes}) == len(self.routes)
            and all(row.seed_id == self.seed_id for row in self.routes),
            "single-seed terminal routes are absent, duplicated, or misbound",
        )
        expected_seed_id = stable_digest({
            "schema": "plan17_seed_fiber_v1",
            "seed": _term_key_data(self.seed_term.term_key),
            "goal_pair": list(self.goal_pair),
        })
        _require(self.seed_id == expected_seed_id,
                 "single-seed terminal seed ID lost its exact term/goal binding")
        endpoint_keys = tuple(row.term_key for row in terms)
        for route in self.routes:
            layers = _route_term_layers(endpoint_keys, route)
            _require(
                route.peak_cost == max(len(layer) for layer in layers)
                and all(
                    step.source_cost == len(layers[index])
                    and step.result_cost == len(layers[index + 1])
                    for index, step in enumerate(route.steps)
                ),
                "terminal route peak/intermediate costs do not replay",
            )
            state_id = stable_digest({
                "schema": "plan17_occurrence_causal_fiber_state_v1",
                "seed_id": route.seed_id,
                "orbit_family_id": route.orbit_family_id,
                "origin_authority": route.origin_authority,
                "goal_pair": list(self.goal_pair),
                "terms": [_term_key_data(row) for row in endpoint_keys],
                "causal": [_term_key_data(row) for row in route.causal_terms],
                "companion_ports": [
                    _term_key_data(row) for row in route.companion_ports
                ],
                "resources": list(route.resource_columns),
                "origins": list(route.origin_entry_ids),
                "inherited_global_depth": route.inherited_global_depth,
                "local_radius": route.local_depth,
                "history": [row.move_id for row in route.steps],
            })
            _require(route.application_state_id == state_id,
                     "terminal route migrated to another exact endpoint/state")
        expected = stable_digest({
            "schema": "plan18_mathematical_seed_terminal_v1",
            "seed": _term_key_data(self.seed_term.term_key),
            "goal_pair": list(self.goal_pair),
            "endpoint": [_term_key_data(row.term_key) for row in terms],
        })
        _require(self.terminal_id == expected,
                 "single-seed terminal ID does not bind exact mathematics")

    @property
    def cost(self) -> int:
        return len(self.endpoint_terms)

    @property
    def maximum_route_peak_cost(self) -> int:
        return max(row.peak_cost for row in self.routes)

    @property
    def authority_population(self) -> tuple[tuple[str, int], ...]:
        return tuple(sorted(Counter(
            row.origin_authority for row in self.routes
        ).items()))

    @property
    def flexible_count(self) -> int:
        return sum(row.flexible for row in self.endpoint_terms)

    @property
    def nonlinear_count(self) -> int:
        return self.cost - self.flexible_count

    @property
    def junction_count(self) -> int:
        return sum(row.spatial_class == "junction" for row in self.endpoint_terms)

    def to_data(self) -> dict[str, object]:
        return {
            "terminal_id": self.terminal_id,
            "seed_id": self.seed_id,
            "seed_term": term_witness_to_data(self.seed_term),
            "goal_pair": list(self.goal_pair),
            "endpoint_terms": _terms_to_data(self.endpoint_terms),
            "routes": [row.to_data() for row in self.routes],
            "cost": self.cost,
            "maximum_route_peak_cost": self.maximum_route_peak_cost,
            "authority_population": dict(self.authority_population),
            "flexible_count": self.flexible_count,
            "nonlinear_count": self.nonlinear_count,
            "junction_count": self.junction_count,
        }

    @classmethod
    def from_data(cls, value: object) -> "SingleSeedTerminal":
        data = _json_dict(value, "single-seed terminal")
        goal = _json_int_tuple(data.get("goal_pair"), "terminal goal pair")
        _require(len(goal) == 2, "serialized terminal goal pair is malformed")
        result = cls(
            _json_str(data.get("terminal_id"), "terminal ID"),
            _json_str(data.get("seed_id"), "terminal seed ID"),
            term_witness_from_data(data.get("seed_term")),
            goal,  # type: ignore[arg-type]
            _terms_from_data(data.get("endpoint_terms")),
            tuple(TerminalRoute.from_data(row) for row in _json_list(
                data.get("routes"), "terminal routes"
            )),
        )
        _require_json_round_trip(data, result.to_data(), "single-seed terminal")
        return result


@dataclass(frozen=True, slots=True)
class DirectedExactRelation:
    """One exact orientation of a deduplicated zero-boundary relation."""

    directed_id: str
    relation_id: str
    required_terms: tuple[TermWitness, ...]
    produced_terms: tuple[TermWitness, ...]
    move_ids: tuple[str, ...]
    kinds: tuple[str, ...]
    provenance_ids: tuple[str, ...]
    authority: str = "exact_local_substitution"

    def __post_init__(self) -> None:
        _require(_valid_id(self.directed_id) and _valid_id(self.relation_id),
                 "directed exact relation identity is malformed")
        required = _canonical_terms(self.required_terms)
        produced = _canonical_terms(self.produced_terms)
        _require(term_sum(required) == term_sum(produced),
                 "directed exact relation is not coefficientwise zero")
        _require(
            self.move_ids == tuple(sorted(set(self.move_ids)))
            and self.move_ids and all(_valid_id(row) for row in self.move_ids),
            "directed exact relation loses Plan-17 move routes",
        )
        _require(self.kinds == tuple(sorted(set(self.kinds))) and self.kinds,
                 "directed exact relation kinds are absent or noncanonical")
        _require(
            self.provenance_ids == tuple(sorted(set(self.provenance_ids)))
            and self.provenance_ids,
            "directed exact relation provenance is absent or noncanonical",
        )
        _require(self.authority == "exact_local_substitution",
                 "exact relation was promoted to inherited G15 authority")
        expected = stable_digest({
            "schema": "plan18_directed_exact_relation_v1",
            "required": [_term_key_data(row.term_key) for row in required],
            "produced": [_term_key_data(row.term_key) for row in produced],
        })
        _require(self.directed_id == expected,
                 "directed relation ID does not bind its exact sides")

    @property
    def cost_change(self) -> int:
        return len(self.produced_terms) - len(self.required_terms)

    def to_data(self) -> dict[str, object]:
        return {
            "directed_id": self.directed_id,
            "relation_id": self.relation_id,
            "required_terms": _terms_to_data(self.required_terms),
            "produced_terms": _terms_to_data(self.produced_terms),
            "move_ids": list(self.move_ids),
            "kinds": list(self.kinds),
            "provenance_ids": list(self.provenance_ids),
            "authority": self.authority,
            "cost_change": self.cost_change,
        }

    @classmethod
    def from_data(cls, value: object) -> "DirectedExactRelation":
        data = _json_dict(value, "directed relation")
        result = cls(
            _json_str(data.get("directed_id"), "directed relation ID"),
            _json_str(data.get("relation_id"), "unoriented relation ID"),
            _terms_from_data(data.get("required_terms")),
            _terms_from_data(data.get("produced_terms")),
            _json_str_tuple(data.get("move_ids"), "relation move IDs"),
            _json_str_tuple(data.get("kinds"), "relation kinds"),
            _json_str_tuple(data.get("provenance_ids"),
                            "relation provenance IDs"),
            _json_str(data.get("authority"), "relation authority"),
        )
        _require(_json_int(data.get("cost_change"), "relation cost change")
                 == result.cost_change,
                 "serialized relation cost change is not derived")
        _require_json_round_trip(data, result.to_data(), "directed relation")
        return result


@dataclass(frozen=True, slots=True)
class ExactRelation:
    """Both exact orientations of one mathematical equality."""

    relation_id: str
    forward: DirectedExactRelation
    reverse: DirectedExactRelation

    def __post_init__(self) -> None:
        _require(_valid_id(self.relation_id)
                 and self.forward.relation_id == self.relation_id
                 and self.reverse.relation_id == self.relation_id,
                 "unoriented relation identity is malformed")
        _require(
            tuple(row.term_key for row in self.forward.required_terms)
            == tuple(row.term_key for row in self.reverse.produced_terms)
            and tuple(row.term_key for row in self.forward.produced_terms)
            == tuple(row.term_key for row in self.reverse.required_terms),
            "unoriented relation does not retain two inverse exact sides",
        )
        side_a = tuple(row.term_key for row in self.forward.required_terms)
        side_b = tuple(row.term_key for row in self.forward.produced_terms)
        expected = stable_digest({
            "schema": "plan18_unoriented_exact_relation_v1",
            "sides": sorted((
                [_term_key_data(row) for row in side_a],
                [_term_key_data(row) for row in side_b],
            )),
        })
        _require(self.relation_id == expected,
                 "unoriented relation ID does not bind the exact equality")

    @property
    def directions(self) -> tuple[DirectedExactRelation, DirectedExactRelation]:
        return self.forward, self.reverse

    def to_data(self) -> dict[str, object]:
        return {
            "relation_id": self.relation_id,
            "forward": self.forward.to_data(),
            "reverse": self.reverse.to_data(),
        }

    @classmethod
    def from_data(cls, value: object) -> "ExactRelation":
        data = _json_dict(value, "exact relation")
        result = cls(
            _json_str(data.get("relation_id"), "exact relation ID"),
            DirectedExactRelation.from_data(data.get("forward")),
            DirectedExactRelation.from_data(data.get("reverse")),
        )
        _require_json_round_trip(data, result.to_data(), "exact relation")
        return result


@dataclass(frozen=True, slots=True)
class CoupledTeacherApplication:
    """One exact Plan-17 coupled application without rooted promotion."""

    application_id: str
    move_id: str
    source_state_ids: tuple[str, ...]
    source_seed_ids: tuple[str, ...]
    source_route_ids: tuple[str, ...]
    source_authorities: tuple[str, ...]
    required_term_owners: tuple[tuple[TermKey, str], ...]
    source_terms: tuple[TermWitness, ...]
    result_terms: tuple[TermWitness, ...]
    source_cost: int
    result_cost: int
    independent_primitive_cost: int
    resource_disjoint_screen: bool
    interface_changed_at_primitive_cost: bool
    strict_cost_reduction: bool
    authority: str = "abstract_coupled_exact"
    coordinate_context_disposition: str = "not_reconstructed"

    def __post_init__(self) -> None:
        _require(_valid_id(self.application_id) and _valid_id(self.move_id),
                 "coupled teacher identity is malformed")
        _require(
            len(self.source_state_ids) in (2, 3)
            and self.source_state_ids == tuple(sorted(self.source_state_ids))
            and len(set(self.source_seed_ids)) == len(self.source_state_ids)
            and len(self.source_seed_ids) == len(self.source_state_ids)
            and len(self.source_route_ids) == len(self.source_state_ids)
            and all(_valid_id(row) for row in (
                self.source_state_ids + self.source_seed_ids
                + self.source_route_ids
            )),
            "coupled teacher source route binding is malformed",
        )
        _require(
            len(self.source_authorities) == len(self.source_state_ids)
            and all(row in {"fixture_identity_rooted", "H_root_semantic_only"}
                    for row in self.source_authorities),
            "coupled teacher source authority was promoted or lost",
        )
        source = _canonical_terms(self.source_terms)
        result = _canonical_terms(self.result_terms)
        _require(term_sum(source) == term_sum(result),
                 "coupled teacher changes the exact joint tensor")
        _require(
            self.required_term_owners == tuple(sorted(
                self.required_term_owners, key=lambda row: (row[0], row[1])
            ))
            and self.required_term_owners
            and len({term for term, _ in self.required_term_owners})
            == len(self.required_term_owners)
            and {owner for _, owner in self.required_term_owners}
            <= set(self.source_state_ids)
            and len({owner for _, owner in self.required_term_owners}) >= 2,
            "coupled teacher tagged owners are absent or non-injective in seeds",
        )
        _require(
            (self.source_cost, self.result_cost)
            == (len(source), len(result))
            and all(type(value) is int for value in (
                self.source_cost, self.result_cost,
                self.independent_primitive_cost,
            ))
            and self.independent_primitive_cost == len(self.source_state_ids),
            "coupled teacher cost ledger changed",
        )
        _require(all(type(value) is bool for value in (
            self.resource_disjoint_screen,
            self.interface_changed_at_primitive_cost,
            self.strict_cost_reduction,
        )), "coupled teacher flags must be Boolean")
        expected_id = stable_digest({
            "schema": "plan17_coupled_relation_application_v1",
            "move": self.move_id,
            "states": list(self.source_state_ids),
            "owners": [[_term_key_data(term), owner]
                       for term, owner in self.required_term_owners],
            "source": [_term_key_data(row.term_key) for row in source],
            "result": [_term_key_data(row.term_key) for row in result],
        })
        _require(self.application_id == expected_id,
                 "coupled teacher ID does not bind move/sources/owners/result")
        _require(self.strict_cost_reduction
                 == (self.result_cost < self.independent_primitive_cost),
                 "coupled teacher strict-reduction flag is not derived")
        _require(
            self.authority == "abstract_coupled_exact"
            and self.coordinate_context_disposition == "not_reconstructed",
            "coupled teacher was promoted without rooted reconstruction",
        )

    def to_data(self) -> dict[str, object]:
        return {
            "application_id": self.application_id,
            "move_id": self.move_id,
            "source_state_ids": list(self.source_state_ids),
            "source_seed_ids": list(self.source_seed_ids),
            "source_route_ids": list(self.source_route_ids),
            "source_authorities": list(self.source_authorities),
            "required_term_owners": [
                [_term_key_data(term), owner]
                for term, owner in self.required_term_owners
            ],
            "source_terms": _terms_to_data(self.source_terms),
            "result_terms": _terms_to_data(self.result_terms),
            "source_cost": self.source_cost,
            "result_cost": self.result_cost,
            "independent_primitive_cost": self.independent_primitive_cost,
            "resource_disjoint_screen": self.resource_disjoint_screen,
            "interface_changed_at_primitive_cost": (
                self.interface_changed_at_primitive_cost
            ),
            "strict_cost_reduction": self.strict_cost_reduction,
            "authority": self.authority,
            "coordinate_context_disposition": self.coordinate_context_disposition,
        }

    @classmethod
    def from_data(cls, value: object) -> "CoupledTeacherApplication":
        data = _json_dict(value, "coupled teacher")
        owners = _json_list(data.get("required_term_owners"),
                            "coupled required owners")
        parsed_owners = []
        for owner_row in owners:
            pair = _json_list(owner_row, "coupled owner assignment")
            _require(len(pair) == 2,
                     "serialized coupled owner assignment is malformed")
            parsed_owners.append((
                term_key_from_data(pair[0]),
                _json_str(pair[1], "coupled owner state ID"),
            ))
        result = cls(
            _json_str(data.get("application_id"), "coupled application ID"),
            _json_str(data.get("move_id"), "coupled move ID"),
            _json_str_tuple(data.get("source_state_ids"),
                            "coupled source state IDs"),
            _json_str_tuple(data.get("source_seed_ids"),
                            "coupled source seed IDs"),
            _json_str_tuple(data.get("source_route_ids"),
                            "coupled source route IDs"),
            _json_str_tuple(data.get("source_authorities"),
                            "coupled source authorities"),
            tuple(parsed_owners),
            _terms_from_data(data.get("source_terms")),
            _terms_from_data(data.get("result_terms")),
            _json_int(data.get("source_cost"), "coupled source cost"),
            _json_int(data.get("result_cost"), "coupled result cost"),
            _json_int(data.get("independent_primitive_cost"),
                      "coupled primitive baseline"),
            _json_bool(data.get("resource_disjoint_screen"),
                       "coupled resource screen"),
            _json_bool(data.get("interface_changed_at_primitive_cost"),
                       "coupled interface flag"),
            _json_bool(data.get("strict_cost_reduction"),
                       "coupled reduction flag"),
            _json_str(data.get("authority"), "coupled authority"),
            _json_str(data.get("coordinate_context_disposition"),
                      "coupled coordinate disposition"),
        )
        _require_json_round_trip(data, result.to_data(), "coupled teacher")
        return result


@dataclass(frozen=True, slots=True)
class ParkedPlan17Cursor:
    """The literal legacy cursor, parked rather than reinterpreted."""

    convention: str
    cursor_stage: str
    processed_attempt_count: int
    next_move_id: str
    next_state_ids: tuple[str, ...]
    next_required_owner_state_ids: tuple[str, ...]
    next_joint_state_id: str
    processed_prefix_sha256: str
    disposition: str = "parked_not_resumed"

    def __post_init__(self) -> None:
        _require(type(self.processed_attempt_count) is int,
                 "parked Plan-17 cursor count must be an integer")
        _require(
            self.convention == "inclusive_first_unvisited_zero_based"
            and self.cursor_stage == "independent_raw_state_combo"
            and self.processed_attempt_count == 100_000
            and self.next_move_id == "0" * 64
            and self.next_state_ids == PARKED_PLAN17_STATE_IDS
            and not self.next_required_owner_state_ids
            and self.next_joint_state_id == PARKED_PLAN17_JOINT_STATE_ID
            and self.processed_prefix_sha256 == PARKED_PLAN17_PREFIX_SHA256
            and self.disposition == "parked_not_resumed",
            "parked Plan-17 cursor changed or was reinterpreted",
        )

    def to_data(self) -> dict[str, object]:
        return {
            "convention": self.convention,
            "cursor_stage": self.cursor_stage,
            "processed_attempt_count": self.processed_attempt_count,
            "next_move_id": self.next_move_id,
            "next_state_ids": list(self.next_state_ids),
            "next_required_owner_state_ids": list(
                self.next_required_owner_state_ids
            ),
            "next_joint_state_id": self.next_joint_state_id,
            "processed_prefix_sha256": self.processed_prefix_sha256,
            "disposition": self.disposition,
        }

    @classmethod
    def from_data(cls, value: object) -> "ParkedPlan17Cursor":
        data = _json_dict(value, "parked cursor")
        result = cls(
            _json_str(data.get("convention"), "parked cursor convention"),
            _json_str(data.get("cursor_stage"), "parked cursor stage"),
            _json_int(data.get("processed_attempt_count"),
                      "parked cursor count"),
            _json_str(data.get("next_move_id"), "parked cursor move ID"),
            _json_str_tuple(data.get("next_state_ids"),
                            "parked cursor state IDs"),
            _json_str_tuple(data.get("next_required_owner_state_ids"),
                            "parked cursor owner IDs"),
            _json_str(data.get("next_joint_state_id"),
                      "parked cursor joint state ID"),
            _json_str(data.get("processed_prefix_sha256"),
                      "parked cursor prefix digest"),
            _json_str(data.get("disposition"), "parked cursor disposition"),
        )
        _require_json_round_trip(data, result.to_data(), "parked cursor")
        return result


@dataclass(frozen=True, slots=True)
class PremiseMeasurements:
    """Derived maxima and completed Plan-17 populations used by Plan 18."""

    application_state_count: int
    application_route_count: int
    mathematical_terminal_count: int
    relation_move_count: int
    directed_relation_count: int
    unoriented_relation_count: int
    coupled_application_count: int
    maximum_terminal_cost: int
    maximum_positive_relation_delta: int
    maximum_source_depth: int

    def __post_init__(self) -> None:
        _require(all(type(getattr(self, field)) is int for field in (
            "application_state_count", "application_route_count",
            "mathematical_terminal_count", "relation_move_count",
            "directed_relation_count", "unoriented_relation_count",
            "coupled_application_count", "maximum_terminal_cost",
            "maximum_positive_relation_delta", "maximum_source_depth",
        )), "Plan-18 premise fields must be integers")
        _require(
            (
                self.application_state_count,
                self.application_route_count,
                self.mathematical_terminal_count,
                self.relation_move_count,
                self.directed_relation_count,
                self.unoriented_relation_count,
                self.coupled_application_count,
            ) == (2_526, 2_526, 138, 624, 516, 258, 24),
            "Plan-17 terminal/relation populations drifted",
        )
        _require(
            (
                self.maximum_terminal_cost,
                self.maximum_positive_relation_delta,
                self.maximum_source_depth,
            ) == (4, 4, 3),
            "Plan-18 cost/delta/depth premise drifted",
        )

    def to_data(self) -> dict[str, object]:
        return {
            field: getattr(self, field) for field in (
                "application_state_count", "application_route_count",
                "mathematical_terminal_count", "relation_move_count",
                "directed_relation_count", "unoriented_relation_count",
                "coupled_application_count", "maximum_terminal_cost",
                "maximum_positive_relation_delta", "maximum_source_depth",
            )
        }

    @classmethod
    def from_data(cls, value: object) -> "PremiseMeasurements":
        data = _json_dict(value, "premise measurements")
        result = cls(*(_json_int(data.get(field), f"premise {field}") for field in (
            "application_state_count", "application_route_count",
            "mathematical_terminal_count", "relation_move_count",
            "directed_relation_count", "unoriented_relation_count",
            "coupled_application_count", "maximum_terminal_cost",
            "maximum_positive_relation_delta", "maximum_source_depth",
        )))
        _require_json_round_trip(data, result.to_data(), "premise measurements")
        return result


@dataclass(frozen=True, slots=True)
class Plan18TerminalFixture:
    """Compact literal foundation, independent of the cold Plan-17 producer."""

    schema_version: int
    plan17_artifact_digests: tuple[tuple[str, str], ...]
    terminals: tuple[SingleSeedTerminal, ...]
    relations: tuple[ExactRelation, ...]
    coupled_applications: tuple[CoupledTeacherApplication, ...]
    premise: PremiseMeasurements
    parked_cursor: ParkedPlan17Cursor

    def __post_init__(self) -> None:
        _require(type(self.schema_version) is int
                 and self.schema_version == PLAN18_TERMINAL_SCHEMA_VERSION,
                 "Plan-18 terminal fixture schema changed")
        _require(self.plan17_artifact_digests == PLAN17_ARTIFACT_DIGESTS,
                 "Plan-18 fixture lost its Plan-17 artifact bindings")
        _require(
            self.terminals == tuple(sorted(
                self.terminals, key=lambda row: row.terminal_id
            )) and len(self.terminals) == self.premise.mathematical_terminal_count
            and len({row.terminal_id for row in self.terminals})
            == len(self.terminals),
            "terminal fixture mathematical rows are unordered or duplicated",
        )
        _require(
            sum(len(row.routes) for row in self.terminals)
            == self.premise.application_route_count,
            "terminal fixture omitted an application route",
        )
        _require(
            self.relations == tuple(sorted(
                self.relations, key=lambda row: row.relation_id
            )) and len(self.relations) == self.premise.unoriented_relation_count
            and len({row.relation_id for row in self.relations})
            == len(self.relations)
            and sum(len(row.directions) for row in self.relations)
            == self.premise.directed_relation_count,
            "terminal fixture relation populations changed",
        )
        directions = tuple(
            direction for relation in self.relations
            for direction in relation.directions
        )
        directed_sides = tuple(
            (
                tuple(row.term_key for row in direction.required_terms),
                tuple(row.term_key for row in direction.produced_terms),
            )
            for direction in directions
        )
        _require(
            len({row.directed_id for row in directions}) == len(directions)
            and len(set(directed_sides)) == len(directed_sides),
            "terminal fixture directed relation IDs/exact sides are duplicated",
        )
        move_ids = tuple(
            move_id for direction in directions for move_id in direction.move_ids
        )
        _require(
            len(move_ids) == self.premise.relation_move_count
            and len(set(move_ids)) == len(move_ids),
            "terminal fixture omitted or duplicated a provenance-rich Plan-17 move",
        )
        _require(
            self.coupled_applications == tuple(sorted(
                self.coupled_applications,
                key=lambda row: row.application_id,
            ))
            and len(self.coupled_applications)
            == self.premise.coupled_application_count
            and len({row.application_id for row in self.coupled_applications})
            == len(self.coupled_applications),
            "terminal fixture coupled rows changed",
        )
        _require(max(row.cost for row in self.terminals)
                 == self.premise.maximum_terminal_cost,
                 "terminal fixture maximum cost disagrees with its premise")
        _require(max(direction.cost_change for relation in self.relations
                     for direction in relation.directions)
                 == self.premise.maximum_positive_relation_delta,
                 "terminal fixture maximum positive relation delta changed")
        _require(max(route.local_depth for terminal in self.terminals
                     for route in terminal.routes)
                 == self.premise.maximum_source_depth,
                 "terminal fixture maximum source depth changed")

        # All 2,526 application routes form a literal prefix DAG.  Every
        # intermediate state is itself retained as a terminal route, so route
        # migration and invented intermediate IDs can be rejected without
        # restarting the Plan-17 transition producer.
        route_rows = [
            (terminal, route)
            for terminal in self.terminals for route in terminal.routes
        ]
        route_by_state = {
            route.application_state_id: (terminal, route)
            for terminal, route in route_rows
        }
        _require(
            len(route_by_state) == len(route_rows)
            and len({route.route_id for _, route in route_rows})
            == len(route_rows),
            "terminal fixture route/state identities are duplicated",
        )
        for terminal, route in route_rows:
            layers = _route_term_layers(
                tuple(row.term_key for row in terminal.endpoint_terms), route,
            )
            _require(all(state_id in route_by_state
                         for state_id in route.state_path_ids),
                     "terminal route names an absent prefix-DAG state")
            for index, state_id in enumerate(route.state_path_ids):
                prefix_terminal, prefix_route = route_by_state[state_id]
                prefix_keys = tuple(
                    row.term_key for row in prefix_terminal.endpoint_terms
                )
                _require(
                    prefix_keys == layers[index]
                    and prefix_route.seed_id == route.seed_id
                    and prefix_route.orbit_family_id == route.orbit_family_id
                    and prefix_route.origin_authority == route.origin_authority
                    and prefix_route.origin_entry_ids == route.origin_entry_ids
                    and prefix_route.start_state_id == route.start_state_id
                    and prefix_route.local_depth == index
                    and prefix_route.steps == route.steps[:index]
                    and prefix_route.state_path_ids
                    == route.state_path_ids[:index + 1],
                    "terminal route prefix/intermediate endpoint does not replay",
                )

        move_direction = {}
        for relation in self.relations:
            for direction in relation.directions:
                for move_id in direction.move_ids:
                    _require(move_id not in move_direction,
                             "one Plan-17 move belongs to two exact directions")
                    move_direction[move_id] = direction
        _require(len(move_direction) == self.premise.relation_move_count,
                 "exact move-to-direction index is incomplete")
        for _, route in route_rows:
            for step in route.steps:
                _require(step.move_id in move_direction,
                         "terminal route step is absent from the exact alphabet")
                direction = move_direction[step.move_id]
                _require(
                    step.required_terms
                    == tuple(row.term_key for row in direction.required_terms)
                    and step.produced_terms
                    == tuple(row.term_key for row in direction.produced_terms),
                    "terminal route step differs from its bound exact relation",
                )

        for coupled in self.coupled_applications:
            _require(coupled.move_id in move_direction,
                     "coupled teacher move is absent from the exact alphabet")
            direction = move_direction[coupled.move_id]
            source_records = []
            for state_id, seed_id, route_id, authority in zip(
                coupled.source_state_ids, coupled.source_seed_ids,
                coupled.source_route_ids, coupled.source_authorities,
            ):
                _require(state_id in route_by_state,
                         "coupled teacher names an absent application state")
                terminal, route = route_by_state[state_id]
                _require(
                    terminal.seed_id == seed_id
                    and route.route_id == route_id
                    and route.origin_authority == authority,
                    "coupled positional state/seed/route/authority binding changed",
                )
                source_records.append((terminal, route))
            normalized_source = _normalize_witness_union(
                term for terminal, _ in source_records
                for term in terminal.endpoint_terms
            )
            _require(normalized_source == coupled.source_terms,
                     "coupled source is not the exact normalized terminal union")
            required_keys = tuple(
                row.term_key for row in direction.required_terms
            )
            _require(tuple(term for term, _ in coupled.required_term_owners)
                     == required_keys,
                     "coupled owner ledger differs from the move required side")
            by_state_terms = {
                state_id: {row.term_key for row in terminal.endpoint_terms}
                for state_id, (terminal, _) in zip(
                    coupled.source_state_ids, source_records
                )
            }
            _require(all(term in by_state_terms[owner]
                         for term, owner in coupled.required_term_owners),
                     "coupled owner does not contain its required occurrence")
            _require(_apply_exact_direction(normalized_source, direction)
                     == coupled.result_terms,
                     "coupled result does not replay its exact union relation")
            resource_disjoint = not any(
                set(left.resource_columns) & set(right.resource_columns)
                for index, (_, left) in enumerate(source_records)
                for _, right in source_records[:index]
            )
            primitive_terms = tuple(sorted(
                terminal.seed_term.term_key for terminal, _ in source_records
            ))
            result_keys = tuple(row.term_key for row in coupled.result_terms)
            interface_changed = (
                coupled.result_cost <= coupled.independent_primitive_cost
                and result_keys != primitive_terms
            )
            _require(
                coupled.resource_disjoint_screen == resource_disjoint
                and coupled.interface_changed_at_primitive_cost
                == interface_changed
                and coupled.strict_cost_reduction
                == (coupled.result_cost
                    < coupled.independent_primitive_cost),
                "coupled resource/interface/cost flags are not derived",
            )

    @property
    def fixture_sha256(self) -> str:
        return stable_digest(self.to_data(include_digest=False))

    def to_data(self, *, include_digest: bool = True) -> dict[str, object]:
        output: dict[str, object] = {
            "kind": "plan18_terminal_fixture",
            "schema_version": self.schema_version,
            "plan17_artifact_digests": dict(self.plan17_artifact_digests),
            "terminals": [row.to_data() for row in self.terminals],
            "relations": [row.to_data() for row in self.relations],
            "coupled_applications": [
                row.to_data() for row in self.coupled_applications
            ],
            "premise": self.premise.to_data(),
            "parked_cursor": self.parked_cursor.to_data(),
        }
        if include_digest:
            output["fixture_sha256"] = self.fixture_sha256
        return output

    @classmethod
    def from_data(cls, value: object) -> "Plan18TerminalFixture":
        data = _json_dict(value, "Plan-18 fixture")
        _require(_json_str(data.get("kind"), "Plan-18 fixture kind")
                 == "plan18_terminal_fixture",
                 "serialized Plan-18 fixture kind changed")
        supplied_digest = _json_str(
            data.get("fixture_sha256"), "Plan-18 fixture digest",
        )
        _require(supplied_digest == EXPECTED_TERMINAL_FIXTURE_SHA256,
                 "serialized fixture digest is not the accepted foundation")
        digests = _json_dict(
            data.get("plan17_artifact_digests"),
            "Plan-17 artifact bindings",
        )
        expected_names = tuple(name for name, _ in PLAN17_ARTIFACT_DIGESTS)
        _require(set(digests) == set(expected_names),
                 "serialized Plan-17 artifact binding names changed")
        result = cls(
            _json_int(data.get("schema_version"), "Plan-18 schema version"),
            tuple((name, _json_str(digests.get(name),
                                   f"Plan-17 {name} artifact digest"))
                  for name in expected_names),
            tuple(SingleSeedTerminal.from_data(row)
                  for row in _json_list(data.get("terminals"),
                                        "Plan-18 terminals")),
            tuple(ExactRelation.from_data(row) for row in _json_list(
                data.get("relations"), "Plan-18 relations"
            )),
            tuple(CoupledTeacherApplication.from_data(row)
                  for row in _json_list(data.get("coupled_applications"),
                                        "Plan-18 coupled applications")),
            PremiseMeasurements.from_data(data.get("premise")),
            ParkedPlan17Cursor.from_data(data.get("parked_cursor")),
        )
        _require(supplied_digest == result.fixture_sha256,
                 "serialized fixture digest does not bind its witnesses")
        _require_json_round_trip(data, result.to_data(), "Plan-18 fixture")
        return result


@dataclass(frozen=True, slots=True)
class TerminalAtlas:
    """Verified in-memory terminal foundation and exact lookup services."""

    fixture: Plan18TerminalFixture
    live_reconciled: bool = False

    def __post_init__(self) -> None:
        _require(type(self.fixture) is Plan18TerminalFixture,
                 "terminal atlas requires the strict fixture record")
        _require(type(self.live_reconciled) is bool,
                 "terminal atlas reconciliation flag must be Boolean")

    @property
    def terminals(self) -> tuple[SingleSeedTerminal, ...]:
        return self.fixture.terminals

    @property
    def relations(self) -> tuple[ExactRelation, ...]:
        return self.fixture.relations

    @property
    def directed_relations(self) -> tuple[DirectedExactRelation, ...]:
        return tuple(sorted(
            (direction for relation in self.relations
             for direction in relation.directions),
            key=lambda row: row.directed_id,
        ))

    @property
    def coupled_applications(self) -> tuple[CoupledTeacherApplication, ...]:
        return self.fixture.coupled_applications

    @property
    def premise(self) -> PremiseMeasurements:
        return self.fixture.premise

    @property
    def parked_cursor(self) -> ParkedPlan17Cursor:
        return self.fixture.parked_cursor

    @property
    def terminal_by_id(self) -> Mapping[str, SingleSeedTerminal]:
        return {row.terminal_id: row for row in self.terminals}

    @property
    def route_by_state_id(self) -> Mapping[str, tuple[SingleSeedTerminal, TerminalRoute]]:
        return {
            route.application_state_id: (terminal, route)
            for terminal in self.terminals for route in terminal.routes
        }

    @property
    def directed_relation_by_id(self) -> Mapping[str, DirectedExactRelation]:
        return {row.directed_id: row for row in self.directed_relations}

    @property
    def atlas_sha256(self) -> str:
        return stable_digest({
            "schema": "plan18_terminal_atlas_v1",
            "fixture": self.fixture.fixture_sha256,
            "live_reconciled": self.live_reconciled,
        })

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        terminal_costs = Counter(row.cost for row in self.terminals)
        route_authorities = Counter(
            route.origin_authority for terminal in self.terminals
            for route in terminal.routes
        )
        relation_shapes = Counter(
            (len(row.required_terms), len(row.produced_terms))
            for row in self.directed_relations
        )
        coupled_shapes = Counter(
            (len(row.source_state_ids), row.source_cost, row.result_cost)
            for row in self.coupled_applications
        )
        return {
            "kind": "plan18_exact_macro_terminal_atlas",
            "status": "complete_frozen_foundation",
            "fixture_sha256": self.fixture.fixture_sha256,
            "atlas_sha256": self.atlas_sha256,
            "live_reconciled": self.live_reconciled,
            "premise": self.premise.to_data(),
            "terminal_cost_histogram": dict(sorted(terminal_costs.items())),
            "route_authority_histogram": dict(sorted(route_authorities.items())),
            "directed_relation_shape_histogram": {
                f"{left}->{right}": count
                for (left, right), count in sorted(relation_shapes.items())
            },
            "coupled_shape_histogram": {
                f"{seeds}:{source}->{target}": count
                for (seeds, source, target), count
                in sorted(coupled_shapes.items())
            },
            "parked_plan17_cursor": self.parked_cursor.to_data(),
            "inherited_g15_authority_promoted": False,
            "digest_only_verification_used": False,
            "literal_fixture_authenticated": True,
            "literal_mathematics_replayed": True,
            "provenance_mode": (
                "independent_live_producer_reconciled"
                if self.live_reconciled
                else "authenticated_frozen_literal"
            ),
            "independent_live_provenance_reconciled": self.live_reconciled,
            "route_ledgers_independently_derived": self.live_reconciled,
            "terminals": ([row.to_data() for row in self.terminals]
                          if include_rows else []),
            "relations": ([row.to_data() for row in self.relations]
                          if include_rows else []),
            "coupled_applications": ([row.to_data()
                                      for row in self.coupled_applications]
                                     if include_rows else []),
        }


__all__ = [
    "PLAN17_ARTIFACT_DIGESTS", "PLAN18_TERMINAL_SCHEMA_VERSION",
    "CoupledTeacherApplication", "DirectedExactRelation", "ExactRelation",
    "ParkedPlan17Cursor", "Plan18RecordError", "Plan18TerminalFixture",
    "PremiseMeasurements", "SingleSeedTerminal", "TerminalAtlas",
    "TerminalRoute", "TerminalStep", "term_key_from_data",
    "term_witness_from_data", "term_witness_to_data",
]
