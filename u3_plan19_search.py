#!/usr/bin/env python3
"""Level-synchronous exact closure of Plan 19's affected entrance shell.

The scheduler starts only from already replayed raw cross/coupled results.  It
does not reopen any Plan-18 population.  Exact ``TermKey`` incidence builds a
finite proposal order for each immutable level; cursors name the literal first
unvisited proposal and bind the frontier, retained states, order, and replayed
outcomes.

The small generic kernel (``_run_affected_shell``) is intentional: focused
tests can exercise transaction and cursor laws without constructing the real
729-coordinate fixture.  ``compile_affected_shell`` supplies the strict
Plan-19 coordinate-state operations and the frozen 516-relation registry.
"""

from __future__ import annotations

from collections import Counter, defaultdict, deque
from dataclasses import dataclass, replace
from functools import lru_cache
from typing import Callable, Iterable, Mapping, Sequence

from plan17_records import TermKey
from u3_branch import stable_digest


MAX_TOTAL_RELATION_DEPTH = 3
MAX_RELATION_ATTEMPTS = 250_000
MAX_RETAINED_STATES = 50_000
MAX_TRANSIENT_WEIGHT = 32
EXPECTED_RELATION_COUNT = 516


class Plan19SearchError(ValueError):
    """An entrance, exact schedule, cap, or resume cursor is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan19SearchError(message)


def _valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _term_data(value: TermKey) -> list[object]:
    return [value[0], [list(row) for row in value[1]]]


def _state_future_id(state: object) -> str:
    value = getattr(state, "future_id", None)
    _require(_valid_id(value), "search state has no algebraic future identity")
    return value


def _state_id(state: object) -> str:
    value = getattr(state, "state_id", None)
    _require(_valid_id(value), "search state has no exact certificate identity")
    return value


def _state_terms(state: object) -> tuple[object, ...]:
    rows = tuple(getattr(state, "terms", ()))
    keys = tuple(getattr(row, "term_key", None) for row in rows)
    _require(
        rows and all(type(key) is tuple and len(key) == 2 for key in keys)
        and keys == tuple(sorted(keys)) and len(set(keys)) == len(keys),
        "search state terms are not canonical exact occurrences",
    )
    _require(
        all(tuple(getattr(row, "owners", ()))
            == tuple(sorted(set(getattr(row, "owners", ()))))
            and bool(getattr(row, "owners", ())) for row in rows),
        "search state lost a canonical nonempty owner set",
    )
    return rows


def _state_depth(state: object) -> int:
    value = getattr(state, "relation_depth", None)
    _require(type(value) is int and value >= 0,
             "search state has no exact relation depth")
    return value


def _state_weight(state: object) -> int:
    return len(_state_terms(state))


def _defect_key(state: object) -> tuple[int, int, int]:
    defect = getattr(state, "defect", None)
    _require(defect is not None, "search state has no compact exact defect")
    rows = tuple(tuple(getattr(defect, name, ()))
                 for name in ("v_cells", "u0_cells", "u1_cells"))
    _require(all(values == tuple(sorted(set(values))) for values in rows),
             "search state defect masks are noncanonical")
    return tuple(len(values) for values in rows)  # type: ignore[return-value]


def _core_id(state: object) -> str:
    value = getattr(state, "core_id", None)
    _require(_valid_id(value), "search state has no exact raw core")
    return value


def _step_cancellations(state: object) -> int:
    steps = tuple(getattr(state, "steps", ()))
    return 0 if not steps else len(tuple(getattr(steps[-1], "canceled_pairs", ())))


def _entrance_source_signature(
    state: object,
) -> tuple[tuple[int, int, int, int] | None, int]:
    """Reconstruct the pre-interaction score when the last step is clean.

    Plan-19's prescribed cross/coupled entrances have zero cancellation, so
    their exact consumed/produced witnesses determine the full source word.
    A cancellation-bearing future entrance remains measurable (the returned
    pair count) but is not assigned a fabricated source defect.
    """

    steps = tuple(getattr(state, "steps", ()))
    if not steps:
        return None, 0
    step = steps[-1]
    cancellations = len(tuple(getattr(step, "canceled_pairs", ())))
    if getattr(step, "step_kind", None) != "exact_relation" or cancellations:
        return None, cancellations
    produced = tuple(getattr(step, "produced_terms", ()))
    consumed = tuple(getattr(step, "consumed_terms", ()))
    if not produced or not consumed:
        return None, cancellations
    produced_keys = {getattr(row, "term_key") for row in produced}
    live_witnesses = tuple(getattr(row, "witness")
                           for row in _state_terms(state))
    if not produced_keys <= {getattr(row, "term_key")
                             for row in live_witnesses}:
        return None, cancellations
    source = tuple(sorted(
        (tuple(row for row in live_witnesses
               if getattr(row, "term_key") not in produced_keys) + consumed),
        key=lambda row: getattr(row, "term_key"),
    ))
    if (len({getattr(row, "term_key") for row in source}) != len(source)
            or len({getattr(row, "column") for row in source}) != len(source)):
        return None, cancellations
    try:
        from u3_plan18_cover import defect_profile
        profile = defect_profile(
            source, boundary_entries=getattr(state, "boundary_entries"),
        )
    except (ImportError, TypeError, ValueError, AttributeError):
        # Synthetic scheduler tests intentionally use minimal fake witnesses.
        return None, cancellations
    return (
        (len(profile.v_cells), len(profile.u0_cells), len(profile.u1_cells),
         len(source)),
        cancellations,
    )


def _witness_data(value: object) -> dict[str, object]:
    method = getattr(value, "to_data", None)
    if callable(method):
        return method()
    key = getattr(value, "term_key")
    return {"term_key": _term_data(key)}


@dataclass(frozen=True, slots=True)
class ExactStateHook:
    """Compact but literal source/result hook for an improvement witness."""

    core_id: str
    lane: str
    boundary_entries: tuple[tuple[int, int], ...]
    term_rows: tuple[tuple[object, tuple[str, ...]], ...]
    defect_signature: tuple[int, int, int, int]
    relation_depth: int
    peak_weight: int
    certificate_state_id: str
    hook_id: str

    def __post_init__(self) -> None:
        payload = self._payload()
        keys = tuple(getattr(row, "term_key") for row, _ in self.term_rows)
        _require(
            _valid_id(self.core_id) and type(self.lane) is str and self.lane
            and self.boundary_entries == tuple(sorted(self.boundary_entries))
            and self.term_rows
            and keys == tuple(sorted(set(keys)))
            and all(owners == tuple(sorted(set(owners))) and owners
                    for _, owners in self.term_rows)
            and len(self.defect_signature) == 4
            and self.defect_signature[3] == len(self.term_rows)
            and all(type(row) is int and row >= 0
                    for row in self.defect_signature)
            and type(self.relation_depth) is int and self.relation_depth >= 0
            and type(self.peak_weight) is int
            and self.peak_weight >= len(self.term_rows)
            and _valid_id(self.certificate_state_id)
            and self.hook_id == stable_digest(payload),
            "exact improvement state hook is malformed or unbound",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan19_exact_improvement_state_hook_v1",
            "core_id": self.core_id, "lane": self.lane,
            "boundary_entries": [list(row) for row in self.boundary_entries],
            "term_rows": [[_witness_data(row), list(owners)]
                          for row, owners in self.term_rows],
            "defect_signature": list(self.defect_signature),
            "relation_depth": self.relation_depth,
            "peak_weight": self.peak_weight,
            "certificate_state_id": self.certificate_state_id,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "hook_id": self.hook_id}


def _state_hook(state: object) -> ExactStateHook:
    terms = tuple((getattr(row, "witness"), tuple(getattr(row, "owners")))
                  for row in _state_terms(state))
    boundary = tuple(getattr(state, "boundary_entries", ()))
    signature = _defect_key(state) + (_state_weight(state),)
    payload = {
        "schema": "plan19_exact_improvement_state_hook_v1",
        "core_id": _core_id(state),
        "lane": str(getattr(state, "lane", "synthetic")),
        "boundary_entries": [list(row) for row in boundary],
        "term_rows": [[_witness_data(row), list(owners)]
                      for row, owners in terms],
        "defect_signature": list(signature),
        "relation_depth": _state_depth(state),
        "peak_weight": int(getattr(state, "peak_weight")),
        "certificate_state_id": _state_id(state),
    }
    return ExactStateHook(
        _core_id(state), str(getattr(state, "lane", "synthetic")),
        boundary, terms, signature, _state_depth(state),
        int(getattr(state, "peak_weight")), _state_id(state),
        stable_digest(payload),
    )


def _entrance_source_hook(
    state: object, source_signature: tuple[int, int, int, int] | None = None,
) -> ExactStateHook | None:
    steps = tuple(getattr(state, "steps", ()))
    if not steps or getattr(steps[-1], "step_kind", None) != "exact_relation":
        return None
    step = steps[-1]
    if tuple(getattr(step, "canceled_pairs", ())):
        return None
    produced_keys = {getattr(row, "term_key")
                     for row in getattr(step, "produced_terms", ())}
    live = tuple(_state_terms(state))
    if not produced_keys <= {getattr(row, "term_key") for row in live}:
        return None
    rows = [
        (getattr(row, "witness"), tuple(getattr(row, "owners")))
        for row in live if getattr(row, "term_key") not in produced_keys
    ]
    owner_map = dict(getattr(step, "owner_assignment", ()))
    for witness in getattr(step, "consumed_terms", ()):
        key = getattr(witness, "term_key")
        if key not in owner_map:
            return None
        rows.append((witness, tuple(owner_map[key])))
    rows_tuple = tuple(sorted(rows, key=lambda row: getattr(row[0], "term_key")))
    if len({getattr(row, "term_key") for row, _ in rows_tuple}) != len(rows_tuple):
        return None
    if source_signature is None:
        source_signature, _ = _entrance_source_signature(state)
    if source_signature is None:
        return None
    boundary = tuple(getattr(state, "boundary_entries", ()))
    lane = str(getattr(state, "lane", "synthetic"))
    source_peak = max(
        23, len(rows_tuple),
        *(int(getattr(row, "path_peak_weight", 0)) for row in steps[:-1]),
    )
    payload = {
        "schema": "plan19_exact_improvement_state_hook_v1",
        "core_id": _core_id(state), "lane": lane,
        "boundary_entries": [list(row) for row in boundary],
        "term_rows": [[_witness_data(row), list(owners)]
                      for row, owners in rows_tuple],
        "defect_signature": list(source_signature),
        "relation_depth": max(0, _state_depth(state) - 1),
        "peak_weight": source_peak,
        "certificate_state_id": _state_id(state),
    }
    return ExactStateHook(
        _core_id(state), lane, boundary, rows_tuple, source_signature,
        max(0, _state_depth(state) - 1),
        source_peak,
        _state_id(state), stable_digest(payload),
    )


@dataclass(frozen=True, slots=True)
class EntranceAttribution:
    """One prescribed certificate landing at a canonical raw future."""

    interaction_id: str
    interaction_kind: str
    lift_tier: int
    source_signature: tuple[int, int, int, int] | None
    source_hook: ExactStateHook | None
    cancellation_pair_count: int
    certificate_state_id: str
    attribution_id: str

    def __post_init__(self) -> None:
        payload = {
            "schema": "plan19_entrance_attribution_v2",
            "interaction": self.interaction_id,
            "kind": self.interaction_kind,
            "lift_tier": self.lift_tier,
            "source_signature": (None if self.source_signature is None
                                 else list(self.source_signature)),
            "source_hook": (None if self.source_hook is None
                            else self.source_hook.to_data()),
            "cancellation_pairs": self.cancellation_pair_count,
            "certificate_state": self.certificate_state_id,
        }
        _require(
            _valid_id(self.interaction_id)
            and self.interaction_kind in {"cross", "coupled"}
            and type(self.lift_tier) is int and 0 <= self.lift_tier <= 3
            and (self.source_signature is None or (
                type(self.source_signature) is tuple
                and len(self.source_signature) == 4
                and all(type(row) is int and row >= 0
                        for row in self.source_signature)
            ))
            and (self.source_hook is None or (
                type(self.source_hook) is ExactStateHook
                and self.source_hook.defect_signature == self.source_signature
            ))
            and type(self.cancellation_pair_count) is int
            and self.cancellation_pair_count >= 0
            and _valid_id(self.certificate_state_id)
            and self.attribution_id == stable_digest(payload),
            "raw entrance interaction attribution is malformed or unbound",
        )

    @classmethod
    def bind(
        cls, state: object, interaction_id: str, interaction_kind: str,
        lift_tier: int,
    ) -> "EntranceAttribution":
        source, cancellations = _entrance_source_signature(state)
        source_hook = _entrance_source_hook(state, source)
        payload = {
            "schema": "plan19_entrance_attribution_v2",
            "interaction": interaction_id, "kind": interaction_kind,
            "lift_tier": lift_tier,
            "source_signature": None if source is None else list(source),
            "source_hook": (None if source_hook is None
                            else source_hook.to_data()),
            "cancellation_pairs": cancellations,
            "certificate_state": _state_id(state),
        }
        return cls(
            interaction_id, interaction_kind, lift_tier, source,
            source_hook, cancellations, _state_id(state),
            stable_digest(payload),
        )

    def to_data(self) -> dict[str, object]:
        return {
            "attribution_id": self.attribution_id,
            "interaction_id": self.interaction_id,
            "interaction_kind": self.interaction_kind,
            "lift_tier": self.lift_tier,
            "source_signature": (None if self.source_signature is None
                                 else list(self.source_signature)),
            "source_hook": (None if self.source_hook is None
                            else self.source_hook.to_data()),
            "cancellation_pair_count": self.cancellation_pair_count,
            "certificate_state_id": self.certificate_state_id,
        }


@dataclass(frozen=True, slots=True)
class SearchEntrance:
    """One raw future with all cross/coupled origins as annotations."""

    state: object
    attributions: tuple[EntranceAttribution, ...]
    provenance_ids: tuple[str, ...]
    action_ids: tuple[str, ...]
    entrance_id: str

    def __post_init__(self) -> None:
        payload = {
            "schema": "plan19_raw_search_entrance_v2",
            "future": _state_future_id(self.state),
            "state": _state_id(self.state),
            "attributions": [row.to_data() for row in self.attributions],
            "provenance": list(self.provenance_ids),
            "actions": list(self.action_ids),
        }
        _require(
            _state_depth(self.state) == 1
            and self.attributions == tuple(sorted(
                self.attributions, key=lambda row: row.attribution_id,
            ))
            and self.attributions
            and len({row.attribution_id for row in self.attributions})
            == len(self.attributions)
            and self.provenance_ids
            == tuple(sorted(set(self.provenance_ids)))
            and all(_valid_id(row) for row in self.provenance_ids)
            and set(self.interaction_ids) <= set(self.provenance_ids)
            and self.action_ids == tuple(sorted(set(self.action_ids)))
            and all(type(row) is str and row for row in self.action_ids)
            and self.entrance_id == stable_digest(payload),
            "raw affected-shell entrance is malformed or unbound",
        )

    @property
    def interaction_ids(self) -> tuple[str, ...]:
        return tuple(sorted({row.interaction_id for row in self.attributions}))

    @property
    def interaction_kinds(self) -> tuple[str, ...]:
        return tuple(sorted({row.interaction_kind for row in self.attributions}))

    @property
    def lift_tiers(self) -> tuple[int, ...]:
        return tuple(sorted({row.lift_tier for row in self.attributions}))

    # Compatibility views for callers constructing a singleton entrance.
    @property
    def interaction_id(self) -> str:
        return self.interaction_ids[0]

    @property
    def interaction_kind(self) -> str:
        return self.interaction_kinds[0] if len(self.interaction_kinds) == 1 \
            else "mixed"

    @property
    def lift_tier(self) -> int:
        return min(self.lift_tiers)

    @classmethod
    def bind_many(
        cls, state: object, attributions: Sequence[EntranceAttribution], *,
        provenance_ids: Sequence[str] = (),
        action_ids: Sequence[str] | None = None,
    ) -> "SearchEntrance":
        rows = tuple(sorted(attributions, key=lambda row: row.attribution_id))
        provenance = tuple(sorted(set(provenance_ids)
                                  | {row.interaction_id for row in rows}))
        actions = tuple(sorted(set(
            getattr(state, "action_ids", ()) if action_ids is None
            else action_ids
        )))
        payload = {
            "schema": "plan19_raw_search_entrance_v2",
            "future": _state_future_id(state), "state": _state_id(state),
            "attributions": [row.to_data() for row in rows],
            "provenance": list(provenance), "actions": list(actions),
        }
        return cls(state, rows, provenance, actions, stable_digest(payload))

    @classmethod
    def bind(
        cls, state: object, interaction_id: str, interaction_kind: str, *,
        lift_tier: int = 0, provenance_ids: Sequence[str] = (),
        action_ids: Sequence[str] | None = None,
    ) -> "SearchEntrance":
        return cls.bind_many(
            state, (EntranceAttribution.bind(
                state, interaction_id, interaction_kind, lift_tier,
            ),), provenance_ids=provenance_ids, action_ids=action_ids,
        )

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "plan19_raw_search_entrance",
            "entrance_id": self.entrance_id,
            "future_id": _state_future_id(self.state),
            "state_id": _state_id(self.state),
            "attributions": [row.to_data() for row in self.attributions],
            "interaction_ids": list(self.interaction_ids),
            "interaction_kinds": list(self.interaction_kinds),
            "lift_tiers": list(self.lift_tiers),
            "provenance_ids": list(self.provenance_ids),
            "action_ids": list(self.action_ids),
        }


@dataclass(frozen=True, slots=True)
class RetainedState:
    """One algebraic future state with every merged derivation annotation."""

    state: object
    minimum_depth: int
    entrance_ids: tuple[str, ...]
    interaction_kinds: tuple[str, ...]
    lift_tiers: tuple[int, ...]
    action_ids: tuple[str, ...]
    provenance_ids: tuple[str, ...]
    producer_proposal_ids: tuple[str, ...]

    @property
    def future_id(self) -> str:
        return _state_future_id(self.state)

    def to_data(self) -> dict[str, object]:
        return {
            "future_id": self.future_id,
            "canonical_state_id": _state_id(self.state),
            "minimum_depth": self.minimum_depth,
            "entrance_ids": list(self.entrance_ids),
            "interaction_kinds": list(self.interaction_kinds),
            "lift_tiers": list(self.lift_tiers),
            "action_ids": list(self.action_ids),
            "provenance_ids": list(self.provenance_ids),
            "producer_proposal_ids": list(self.producer_proposal_ids),
            "core_id": _core_id(self.state),
            "weight": _state_weight(self.state),
            "peak_weight": int(getattr(self.state, "peak_weight")),
            "defect": list(_defect_key(self.state)),
        }


def _merge_retained(
    left: RetainedState, right: RetainedState,
    merge_states: Callable[[object, object], object],
) -> RetainedState:
    _require(left.future_id == right.future_id,
             "attempted to merge continuation-distinct states")
    merged = merge_states(left.state, right.state)
    _require(_state_future_id(merged) == left.future_id,
             "state merge changed algebraic future data")
    return RetainedState(
        merged, min(left.minimum_depth, right.minimum_depth),
        tuple(sorted(set(left.entrance_ids) | set(right.entrance_ids))),
        tuple(sorted(set(left.interaction_kinds)
                     | set(right.interaction_kinds))),
        tuple(sorted(set(left.lift_tiers) | set(right.lift_tiers))),
        tuple(sorted(set(left.action_ids) | set(right.action_ids))),
        tuple(sorted(set(left.provenance_ids) | set(right.provenance_ids))),
        tuple(sorted(set(left.producer_proposal_ids)
                     | set(right.producer_proposal_ids))),
    )


def _annotation_key(row: RetainedState) -> tuple[object, ...]:
    return (
        row.entrance_ids, row.interaction_kinds, row.lift_tiers,
        row.action_ids, row.provenance_ids, row.producer_proposal_ids,
    )


def _inherit_annotations(
    target: RetainedState, source: RetainedState,
) -> RetainedState:
    """Transport ancestry only; never merge continuation-distinct algebra."""

    return RetainedState(
        target.state, target.minimum_depth,
        tuple(sorted(set(target.entrance_ids) | set(source.entrance_ids))),
        tuple(sorted(set(target.interaction_kinds)
                     | set(source.interaction_kinds))),
        tuple(sorted(set(target.lift_tiers) | set(source.lift_tiers))),
        tuple(sorted(set(target.action_ids) | set(source.action_ids))),
        tuple(sorted(set(target.provenance_ids)
                     | set(source.provenance_ids))),
        tuple(sorted(set(target.producer_proposal_ids)
                     | set(source.producer_proposal_ids))),
    )


def _propagate_ancestry(
    states: dict[str, RetainedState],
    adjacency: Mapping[str, set[str]], start_future_id: str,
) -> None:
    """Close newly merged origins through already-known exact graph edges.

    This is bounded metadata propagation.  It does not apply a relation again
    and therefore cannot alter the algebraic state/attempt population.
    """

    queue = deque((start_future_id,))
    pending = {start_future_id}
    while queue:
        source_id = queue.popleft()
        pending.discard(source_id)
        source = states[source_id]
        for target_id in sorted(adjacency.get(source_id, set())):
            target = states[target_id]
            updated = _inherit_annotations(target, source)
            if _annotation_key(updated) == _annotation_key(target):
                continue
            states[target_id] = updated
            if target_id not in pending:
                queue.append(target_id)
                pending.add(target_id)


@dataclass(frozen=True, slots=True)
class RelationProposal:
    source_future_id: str
    source_state_id: str
    raw_core_id: str
    source_depth: int
    result_depth: int
    relation_id: str
    matched_owner_assignment: tuple[tuple[TermKey, tuple[str, ...]], ...]
    required_count: int
    source_class: str
    lift_tier: int
    interaction_kinds: tuple[str, ...]
    defect_bucket: tuple[int, int, int]
    source_weight: int
    proposal_id: str

    def __post_init__(self) -> None:
        payload = self._payload()
        _require(
            all(_valid_id(row) for row in (
                self.source_future_id, self.source_state_id,
                self.raw_core_id, self.relation_id,
            ))
            and self.result_depth == self.source_depth + 1
            and 1 <= self.source_depth < MAX_TOTAL_RELATION_DEPTH
            and self.matched_owner_assignment
            == tuple(sorted(self.matched_owner_assignment))
            and all(owners == tuple(sorted(set(owners))) and owners
                    for _, owners in self.matched_owner_assignment)
            and self.required_count >= 1
            and self.source_class in {"partial", "full"}
            and ((self.source_class == "full"
                  and len(self.matched_owner_assignment) == self.required_count)
                 or (self.source_class == "partial"
                     and 0 < len(self.matched_owner_assignment)
                     < self.required_count))
            and self.interaction_kinds
            == tuple(sorted(set(self.interaction_kinds)))
            and self.proposal_id == stable_digest(payload),
            "exact indexed relation proposal is malformed or unbound",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan19_affected_relation_proposal_v1",
            "source_future": self.source_future_id,
            "raw_core": self.raw_core_id,
            "source_depth": self.source_depth,
            "result_depth": self.result_depth,
            "relation": self.relation_id,
            "matched_owners": [[_term_data(key), list(owners)]
                               for key, owners in self.matched_owner_assignment],
            "required_count": self.required_count,
            "source_class": self.source_class,
        }

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "plan19_affected_relation_proposal",
            **self._payload(),
            # Exact certificate annotation; deliberately excluded from the
            # semantic proposal identity because provenance merges may choose
            # another certificate for the same algebraic future.
            "source_state_id": self.source_state_id,
            "lift_tier": self.lift_tier,
            "interaction_kinds": list(self.interaction_kinds),
            "defect_bucket": list(self.defect_bucket),
            "source_weight": self.source_weight,
            "proposal_id": self.proposal_id,
        }


@dataclass(frozen=True, slots=True)
class Plan19Cursor:
    convention: str
    stage: str
    source_depth: int
    frontier_sha256: str
    retained_state_sha256: str
    ordering_sha256: str
    processed_outcome_sha256: str
    next_index: int
    cumulative_attempt_count: int
    next_proposal: dict[str, object]
    stop_reason: str
    maximum_attempts: int
    maximum_states: int
    maximum_weight: int
    maximum_depth: int
    checkpoint_state_count: int
    checkpoint_future_ids: tuple[str, ...] = ()
    cursor_id: str = ""

    def __post_init__(self) -> None:
        # ``cursor_id`` binds every serialized field.  The empty value is only
        # a constructor convenience for the producer; resume always validates
        # the resulting nonempty digest again, so mutating a nested proposal
        # dictionary after construction cannot evade the check.
        if self.cursor_id == "":
            object.__setattr__(self, "cursor_id", stable_digest(self._payload()))
        self.validate()

    def validate(self) -> None:
        attempt_stop = (
            self.stop_reason == "attempt_cap"
            and type(self.cumulative_attempt_count) is int
            and type(self.maximum_attempts) is int
            and type(self.checkpoint_state_count) is int
            and type(self.maximum_states) is int
            and self.cumulative_attempt_count == self.maximum_attempts
            and self.checkpoint_state_count <= self.maximum_states
        )
        state_stop = (
            self.stop_reason == "retained_state_cap"
            and type(self.cumulative_attempt_count) is int
            and type(self.maximum_attempts) is int
            and type(self.checkpoint_state_count) is int
            and type(self.maximum_states) is int
            and self.checkpoint_state_count == self.maximum_states
            and self.cumulative_attempt_count < self.maximum_attempts
        )
        _require(
            self.convention == "inclusive_first_unvisited_zero_based"
            and self.stage == "affected_relation_closure"
            and type(self.source_depth) is int
            and 1 <= self.source_depth < MAX_TOTAL_RELATION_DEPTH
            and all(_valid_id(row) for row in (
                self.frontier_sha256, self.retained_state_sha256,
                self.ordering_sha256, self.processed_outcome_sha256,
            ))
            and type(self.next_index) is int and self.next_index >= 0
            and type(self.cumulative_attempt_count) is int
            and self.cumulative_attempt_count >= self.next_index
            and type(self.next_proposal) is dict
            and _valid_id(self.next_proposal.get("proposal_id"))
            and type(self.maximum_attempts) is int
            and 0 <= self.maximum_attempts <= MAX_RELATION_ATTEMPTS
            and type(self.maximum_states) is int
            and 0 <= self.maximum_states <= MAX_RETAINED_STATES
            and type(self.maximum_weight) is int
            and 0 <= self.maximum_weight <= MAX_TRANSIENT_WEIGHT
            and type(self.maximum_depth) is int
            and 2 <= self.maximum_depth <= MAX_TOTAL_RELATION_DEPTH
            and self.source_depth < self.maximum_depth
            and type(self.checkpoint_state_count) is int
            and self.checkpoint_state_count >= 1
            and (attempt_stop or state_stop)
            and self.checkpoint_future_ids
            == tuple(sorted(set(self.checkpoint_future_ids)))
            and len(self.checkpoint_future_ids)
            == min(16, self.checkpoint_state_count)
            and all(_valid_id(row) for row in self.checkpoint_future_ids),
            "Plan-19 cursor is not a strict inclusive boundary",
        )

        _require(
            _valid_id(self.cursor_id)
            and self.cursor_id == stable_digest(self._payload()),
            "Plan-19 cursor payload digest changed",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan19_affected_relation_cursor_v2",
            "convention": self.convention, "stage": self.stage,
            "source_depth": self.source_depth,
            "result_depth": self.source_depth + 1,
            "frontier_sha256": self.frontier_sha256,
            "retained_state_sha256": self.retained_state_sha256,
            "ordering_sha256": self.ordering_sha256,
            "processed_outcome_sha256": self.processed_outcome_sha256,
            "next_index": self.next_index,
            "processed_count_at_depth": self.next_index,
            "cumulative_attempt_count": self.cumulative_attempt_count,
            "next_proposal": self.next_proposal,
            "stop_reason": self.stop_reason,
            "maximum_attempts": self.maximum_attempts,
            "maximum_states": self.maximum_states,
            "maximum_weight": self.maximum_weight,
            "maximum_depth": self.maximum_depth,
            "checkpoint_state_count": self.checkpoint_state_count,
            "checkpoint_future_ids": list(self.checkpoint_future_ids),
        }

    def to_data(self) -> dict[str, object]:
        self.validate()
        return {**self._payload(), "cursor_id": self.cursor_id}


@dataclass(frozen=True, slots=True)
class DepthSummary:
    source_depth: int
    frontier_count: int
    frontier_sha256: str
    cartesian_count: int
    indexed_count: int
    all_source_absent_count: int
    partial_count: int
    full_count: int
    ordering_sha256: str
    processed_count: int
    outcome_sha256: str
    accepted_count: int
    retained_new_count: int
    merged_duplicate_count: int
    disposition_histogram: tuple[tuple[str, int], ...]
    inverse_cancellation_pair_count: int
    inverse_cancellation_amount: int
    complete: bool

    def to_data(self) -> dict[str, object]:
        return {
            "source_depth": self.source_depth,
            "result_depth": self.source_depth + 1,
            "frontier_count": self.frontier_count,
            "frontier_sha256": self.frontier_sha256,
            "cartesian_count": self.cartesian_count,
            "indexed_count": self.indexed_count,
            "all_source_absent_count": self.all_source_absent_count,
            "partial_count": self.partial_count,
            "full_count": self.full_count,
            "ordering_sha256": self.ordering_sha256,
            "processed_count": self.processed_count,
            "outcome_sha256": self.outcome_sha256,
            "accepted_count": self.accepted_count,
            "retained_new_count": self.retained_new_count,
            "merged_duplicate_count": self.merged_duplicate_count,
            "disposition_histogram": dict(self.disposition_histogram),
            "inverse_cancellation_pair_count": (
                self.inverse_cancellation_pair_count
            ),
            "inverse_cancellation_amount": self.inverse_cancellation_amount,
            "complete": self.complete,
        }


@dataclass(frozen=True, slots=True)
class PortTypeRecord:
    lane: str
    owner_seed_colors: tuple[str, ...]
    relation_shape: tuple[int, int]
    direction: str
    relation_family_id: str
    relation_kinds: tuple[str, ...]
    relation_move_ids: tuple[str, ...]
    companion_ports: tuple[TermKey, ...]
    incidence_count: int
    source_count: int
    incidence_sha256: str
    first_source_future_id: str
    first_directed_relation_id: str
    port_type_id: str

    def __post_init__(self) -> None:
        payload = self._payload()
        _require(
            type(self.lane) is str and self.lane
            and self.owner_seed_colors
            == tuple(sorted(set(self.owner_seed_colors)))
            and all(row.startswith("seed:") for row in self.owner_seed_colors)
            and len(self.relation_shape) == 2
            and all(type(row) is int and row > 0 for row in self.relation_shape)
            and self.direction in {"fusion", "fission", "neutral"}
            and _valid_id(self.relation_family_id)
            and self.relation_kinds == tuple(sorted(set(self.relation_kinds)))
            and self.relation_move_ids
            == tuple(sorted(set(self.relation_move_ids)))
            and self.relation_move_ids
            and all(_valid_id(row) for row in self.relation_move_ids)
            and self.companion_ports
            == tuple(sorted(set(self.companion_ports)))
            and self.incidence_count >= self.source_count >= 1
            and all(_valid_id(row) for row in (
                self.incidence_sha256, self.first_source_future_id,
                self.first_directed_relation_id, self.port_type_id,
            ))
            and self.port_type_id == stable_digest(payload),
            "port atlas type is malformed or unbound",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan19_exact_port_type_v1",
            "lane": self.lane,
            "owner_seed_colors": list(self.owner_seed_colors),
            "relation_shape": list(self.relation_shape),
            "direction": self.direction,
            "relation_family_id": self.relation_family_id,
            "relation_kinds": list(self.relation_kinds),
            "relation_move_ids": list(self.relation_move_ids),
            "companion_ports": [_term_data(row)
                                for row in self.companion_ports],
            "incidence_count": self.incidence_count,
            "source_count": self.source_count,
            "incidence_sha256": self.incidence_sha256,
            "first_source_future_id": self.first_source_future_id,
            "first_directed_relation_id": self.first_directed_relation_id,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "port_type_id": self.port_type_id}


@dataclass(frozen=True, slots=True)
class ExactPortAtlas:
    scope: str
    frontier_count: int
    frontier_sha256: str
    incidence_ids: tuple[str, ...]
    port_types: tuple[PortTypeRecord, ...]
    complete: bool
    atlas_sha256: str

    def __post_init__(self) -> None:
        payload = self._payload()
        _require(
            self.scope in {"depth_one", "terminal"}
            and self.frontier_count >= 0 and _valid_id(self.frontier_sha256)
            and self.incidence_ids == tuple(sorted(set(self.incidence_ids)))
            and all(_valid_id(row) for row in self.incidence_ids)
            and self.port_types == tuple(sorted(
                self.port_types, key=lambda row: row.port_type_id,
            ))
            and sum(row.incidence_count for row in self.port_types)
            == len(self.incidence_ids)
            and type(self.complete) is bool
            and self.atlas_sha256 == stable_digest(payload),
            "exact port atlas is malformed or unbound",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan19_exact_port_atlas_v1",
            "scope": self.scope,
            "frontier_count": self.frontier_count,
            "frontier_sha256": self.frontier_sha256,
            "incidence_count": len(self.incidence_ids),
            "incidence_sha256": stable_digest(list(self.incidence_ids)),
            "port_types": [row.to_data() for row in self.port_types],
            "complete": self.complete,
        }

    def to_data(self, *, include_incidence_ids: bool = False) -> dict[str, object]:
        data = {**self._payload(), "atlas_sha256": self.atlas_sha256}
        if include_incidence_ids:
            data["incidence_ids"] = list(self.incidence_ids)
        return data


@dataclass(frozen=True, slots=True)
class ImprovementWitness:
    stage: str
    classification: str
    operation_id: str
    source: ExactStateHook
    result: ExactStateHook
    cancellation_pair_count: int
    witness_id: str

    def __post_init__(self) -> None:
        payload = self._payload()
        _require(
            self.stage in {"initial_interaction", "descendant"}
            and self.classification in {"coupled", "cross", "mixed"}
            and _valid_id(self.operation_id)
            and type(self.source) is ExactStateHook
            and type(self.result) is ExactStateHook
            and self.source.core_id == self.result.core_id
            and self.result.defect_signature < self.source.defect_signature
            and self.cancellation_pair_count >= 0
            and self.witness_id == stable_digest(payload),
            "strict-improvement witness is malformed or not an improvement",
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan19_strict_improvement_witness_v1",
            "stage": self.stage, "classification": self.classification,
            "operation_id": self.operation_id,
            "source": self.source.to_data(), "result": self.result.to_data(),
            "cancellation_pair_count": self.cancellation_pair_count,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "witness_id": self.witness_id}


def _improvement_witness(
    stage: str, classification: str, operation_id: str,
    source: ExactStateHook, result: ExactStateHook,
    cancellation_pair_count: int,
) -> ImprovementWitness:
    payload = {
        "schema": "plan19_strict_improvement_witness_v1",
        "stage": stage, "classification": classification,
        "operation_id": operation_id, "source": source.to_data(),
        "result": result.to_data(),
        "cancellation_pair_count": cancellation_pair_count,
    }
    return ImprovementWitness(
        stage, classification, operation_id, source, result,
        cancellation_pair_count, stable_digest(payload),
    )


@dataclass(frozen=True, slots=True)
class AffectedShellCampaign:
    entrances: tuple[SearchEntrance, ...]
    raw_entrance_count: int
    distinct_entrance_count: int
    entrance_sha256: str
    relation_count: int
    maximum_depth: int
    maximum_attempts: int
    maximum_states: int
    maximum_weight: int
    attempt_count: int
    retained_states: tuple[RetainedState, ...]
    depth_summaries: tuple[DepthSummary, ...]
    depth_one_port_atlas: ExactPortAtlas
    terminal_port_atlas: ExactPortAtlas
    defect_histogram: tuple[tuple[tuple[int, int, int], int], ...]
    weight_histogram: tuple[tuple[int, int], ...]
    peak_weight_histogram: tuple[tuple[int, int], ...]
    strict_improvement_count: int
    initial_interaction_improvement_count: int
    descendant_strict_improvement_count: int
    coupled_strict_improvement_count: int
    cross_strict_improvement_count: int
    mixed_strict_improvement_count: int
    other_strict_improvement_count: int
    first_improvement_proposal_id: str | None
    first_improvement_witness: ImprovementWitness | None
    best_improvement_witness: ImprovementWitness | None
    net_cancellation_count: int
    cancellation_interaction_count: int
    coefficient_requests: tuple[object, ...]
    nonlinear_handoffs: tuple[object, ...]
    cursor: Plan19Cursor | None

    @property
    def complete(self) -> bool:
        return self.cursor is None and all(row.complete
                                           for row in self.depth_summaries)

    @property
    def campaign_sha256(self) -> str:
        return self.to_data()["campaign_sha256"]  # type: ignore[return-value]

    def to_data(self, *, include_states: bool = False) -> dict[str, object]:
        support_obstructed = sum(
            bool(_defect_key(row.state)[0]) for row in self.retained_states
        )
        support_feasible_fixed_locus_obstructed = sum(
            _defect_key(row.state)[0] == 0
            and bool(_defect_key(row.state)[1] or _defect_key(row.state)[2])
            and _state_weight(row.state) <= 23
            for row in self.retained_states
        )
        data: dict[str, object] = {
            "kind": "plan19_affected_exact_relation_shell",
            "status": "complete" if self.complete else "unknown_frontier",
            "raw_entrance_count": self.raw_entrance_count,
            "distinct_entrance_count": self.distinct_entrance_count,
            "entrance_sha256": self.entrance_sha256,
            "relation_count": self.relation_count,
            "maximum_depth": self.maximum_depth,
            "maximum_attempts": self.maximum_attempts,
            "maximum_states": self.maximum_states,
            "maximum_weight": self.maximum_weight,
            "attempt_count": self.attempt_count,
            "retained_state_count": len(self.retained_states),
            "retained_state_sha256": _retained_digest(self.retained_states),
            "depth_summaries": [row.to_data()
                                for row in self.depth_summaries],
            "depth_one_port_atlas": self.depth_one_port_atlas.to_data(
                include_incidence_ids=include_states,
            ),
            "terminal_port_atlas": self.terminal_port_atlas.to_data(
                include_incidence_ids=include_states,
            ),
            "defect_histogram": {
                f"{v},{u0},{u1}": count
                for (v, u0, u1), count in self.defect_histogram
            },
            "weight_histogram": dict(self.weight_histogram),
            "peak_weight_histogram": dict(self.peak_weight_histogram),
            "strict_improvement_count": self.strict_improvement_count,
            "initial_interaction_improvement_count": (
                self.initial_interaction_improvement_count
            ),
            "descendant_strict_improvement_count": (
                self.descendant_strict_improvement_count
            ),
            "coupled_strict_improvement_count": (
                self.coupled_strict_improvement_count
            ),
            "cross_strict_improvement_count": (
                self.cross_strict_improvement_count
            ),
            "mixed_strict_improvement_count": (
                self.mixed_strict_improvement_count
            ),
            "other_strict_improvement_count": (
                self.other_strict_improvement_count
            ),
            "first_improvement_proposal_id": (
                self.first_improvement_proposal_id
            ),
            "first_improvement_witness": (
                None if self.first_improvement_witness is None
                else self.first_improvement_witness.to_data()
            ),
            "best_improvement_witness": (
                None if self.best_improvement_witness is None
                else self.best_improvement_witness.to_data()
            ),
            "net_cancellation_count": self.net_cancellation_count,
            "cancellation_interaction_count": (
                self.cancellation_interaction_count
            ),
            "coefficient_request_count": len(self.coefficient_requests),
            "nonlinear_handoff_count": len(self.nonlinear_handoffs),
            "cursor": None if self.cursor is None else self.cursor.to_data(),
            "cursor_can_change_steering": self.cursor is not None,
            "declared_shell_complete": self.complete,
            "support_obstructed_state_count": support_obstructed,
            "support_feasible_fixed_locus_obstructed_count": (
                support_feasible_fixed_locus_obstructed
            ),
            "level_synchronous": True,
            "lossy_pareto_pruning_used": False,
            "unrelated_plan18_population_reopened": False,
            "global_absence_claimed": False,
        }
        if include_states:
            data["entrances"] = [row.to_data() for row in self.entrances]
            data["states"] = [row.to_data() for row in self.retained_states]
            data["coefficient_request_ids"] = sorted(
                getattr(row, "request_id") for row in self.coefficient_requests
            )
            data["nonlinear_handoff_ids"] = sorted(
                getattr(row, "handoff_id") for row in self.nonlinear_handoffs
            )
        data["campaign_sha256"] = stable_digest(data)
        return data


ApplyRelation = Callable[
    [object, object, Mapping[TermKey, Sequence[str]], str, int],
    tuple[object | None, str],
]
MergeStates = Callable[[object, object], object]


def _default_merge(left: object, right: object) -> object:
    from u3_plan19_context import merge_equivalent_states
    return merge_equivalent_states(left, right)  # type: ignore[arg-type]


def _default_apply(
    state: object, relation: object,
    owners: Mapping[TermKey, Sequence[str]], proposal_id: str,
    maximum_weight: int,
) -> tuple[object | None, str]:
    from u3_plan19_context import apply_named_relation
    return apply_named_relation(  # type: ignore[arg-type]
        state, relation, expected_required_owners=owners,
        interaction_kind="descendant", interaction_id=proposal_id,
        maximum_weight=maximum_weight,
    )


def _retained_digest(values: Iterable[RetainedState]) -> str:
    return stable_digest([
        row.to_data() for row in sorted(values, key=lambda value: value.future_id)
    ])


def _frontier_digest(values: Sequence[RetainedState]) -> str:
    return stable_digest([row.to_data() for row in values])


def _outcome_seed(source_depth: int, frontier_sha256: str) -> str:
    return stable_digest({
        "schema": "plan19_relation_outcome_prefix_v1",
        "source_depth": source_depth, "frontier": frontier_sha256,
    })


def _outcome_add(prefix: str, payload: Mapping[str, object]) -> str:
    return stable_digest({
        "schema": "plan19_relation_outcome_step_v1",
        "prefix": prefix, "outcome": dict(payload),
    })


def _fair_interleave(
    buckets: Mapping[tuple[object, ...], Sequence[RelationProposal]],
) -> tuple[RelationProposal, ...]:
    queues = {
        key: deque(sorted(rows, key=lambda row: row.proposal_id))
        for key, rows in sorted(buckets.items()) if rows
    }
    output = []
    while queues:
        for key in tuple(queues):
            output.append(queues[key].popleft())
            if not queues[key]:
                del queues[key]
    _require(len({row.proposal_id for row in output}) == len(output),
             "fair schedule merged two literal proposals")
    return tuple(output)


def _initial_states(
    entrances: Sequence[SearchEntrance], merge_states: MergeStates,
) -> dict[str, RetainedState]:
    output: dict[str, RetainedState] = {}
    for entrance in sorted(entrances, key=lambda row: row.entrance_id):
        state = entrance.state
        row = RetainedState(
            state, 1, (entrance.entrance_id,), entrance.interaction_kinds,
            entrance.lift_tiers, entrance.action_ids,
            entrance.provenance_ids, (),
        )
        old = output.get(row.future_id)
        output[row.future_id] = row if old is None else _merge_retained(
            old, row, merge_states,
        )
    return output


def _relation_index(relations: Sequence[object]) -> tuple[
    Mapping[TermKey, tuple[object, ...]], Mapping[str, object]
]:
    by_term: dict[TermKey, list[object]] = defaultdict(list)
    by_id = {}
    for relation in relations:
        relation_id = getattr(relation, "directed_id", None)
        required = tuple(getattr(relation, "required_terms", ()))
        keys = tuple(getattr(row, "term_key", None) for row in required)
        _require(_valid_id(relation_id) and required
                 and keys == tuple(sorted(set(keys))),
                 "relation registry row has no canonical exact source")
        _require(relation_id not in by_id,
                 "relation registry ID collision")
        by_id[relation_id] = relation
        for key in keys:
            by_term[key].append(relation)
    return (
        {key: tuple(sorted(values, key=lambda row: getattr(row, "directed_id")))
         for key, values in by_term.items()},
        by_id,
    )


@lru_cache(maxsize=1)
def _companion_port_index() -> Mapping[TermKey, tuple[TermKey, ...]]:
    from u3_plan15_signing import regenerated_junction_transports
    from u3_plan17_factorizations import transport_companion_index
    return transport_companion_index(regenerated_junction_transports())


def _seed_colors(
    assignments: Sequence[tuple[TermKey, tuple[str, ...]]],
) -> tuple[str, ...]:
    colors = set()
    for _, owners in assignments:
        for owner in owners:
            fields = owner.split(":")
            if len(fields) == 3 and fields[0] == "seed" and fields[1].isdigit():
                colors.add(f"seed:{fields[1]}")
    return tuple(sorted(colors))


def _build_port_atlas(
    frontier: Sequence[RetainedState], relations: Sequence[object], *,
    scope: str, complete: bool,
) -> ExactPortAtlas:
    """Compile every exact full-source port without applying its relation."""

    _require(scope in {"depth_one", "terminal"},
             "unknown exact port-atlas scope")
    by_term, _ = _relation_index(relations)
    use_companions = all(hasattr(row, "relation_id") for row in relations)
    companions = _companion_port_index() if use_companions else {}
    grouped: dict[tuple[object, ...], dict[str, object]] = {}
    all_incidence_ids = []
    for retained in sorted(frontier, key=lambda row: row.future_id):
        state = retained.state
        live = {getattr(row, "term_key"): row for row in _state_terms(state)}
        candidates = {
            getattr(relation, "directed_id"): relation
            for key in live for relation in by_term.get(key, ())
        }
        for relation in sorted(candidates.values(),
                               key=lambda row: getattr(row, "directed_id")):
            required = tuple(getattr(relation, "required_terms"))
            required_keys = tuple(getattr(row, "term_key") for row in required)
            if any(key not in live for key in required_keys):
                continue
            owners = tuple(sorted(
                (key, tuple(getattr(live[key], "owners")))
                for key in required_keys
            ))
            produced = tuple(getattr(relation, "produced_terms"))
            shape = (len(required), len(produced))
            direction = (
                "fusion" if shape[1] < shape[0]
                else "fission" if shape[1] > shape[0]
                else "neutral"
            )
            family = getattr(relation, "relation_id", stable_digest({
                "synthetic_family": getattr(relation, "directed_id"),
            }))
            kinds = tuple(sorted(set(getattr(relation, "kinds", ("synthetic",)))))
            move_ids = tuple(sorted(set(getattr(
                relation, "move_ids", (getattr(relation, "directed_id"),),
            ))))
            companion_ports = tuple(sorted({
                port for witness in produced
                for port in companions.get(getattr(witness, "term_key"), ())
            }))
            lane = str(getattr(state, "lane", "synthetic"))
            colors = _seed_colors(owners)
            type_key = (
                lane, colors, shape, direction, family, kinds, move_ids,
                companion_ports,
            )
            incidence_id = stable_digest({
                "schema": "plan19_exact_port_incidence_v1",
                "scope": scope, "source_future": retained.future_id,
                "relation": getattr(relation, "directed_id"),
                "owners": [[_term_data(key), list(values)]
                           for key, values in owners],
            })
            all_incidence_ids.append(incidence_id)
            row = grouped.setdefault(type_key, {
                "incidences": [], "sources": set(),
                "directed": set(),
            })
            row["incidences"].append(incidence_id)  # type: ignore[union-attr]
            row["sources"].add(retained.future_id)  # type: ignore[union-attr]
            row["directed"].add(getattr(relation, "directed_id"))  # type: ignore[union-attr]
    _require(len(all_incidence_ids) == len(set(all_incidence_ids)),
             "exact port incidence identity collision")
    types = []
    for key, values in sorted(grouped.items(), key=lambda row: repr(row[0])):
        (lane, colors, shape, direction, family, kinds, move_ids,
         companion_ports) = key
        incidences = tuple(sorted(values["incidences"]))
        sources = tuple(sorted(values["sources"]))
        directed = tuple(sorted(values["directed"]))
        payload = {
            "schema": "plan19_exact_port_type_v1",
            "lane": lane, "owner_seed_colors": list(colors),
            "relation_shape": list(shape), "direction": direction,
            "relation_family_id": family, "relation_kinds": list(kinds),
            "relation_move_ids": list(move_ids),
            "companion_ports": [_term_data(row) for row in companion_ports],
            "incidence_count": len(incidences),
            "source_count": len(sources),
            "incidence_sha256": stable_digest(list(incidences)),
            "first_source_future_id": sources[0],
            "first_directed_relation_id": directed[0],
        }
        types.append(PortTypeRecord(
            lane, colors, shape, direction, family, kinds, move_ids,
            companion_ports,
            len(incidences), len(sources), stable_digest(list(incidences)),
            sources[0], directed[0], stable_digest(payload),
        ))
    frontier_sha = _frontier_digest(tuple(sorted(
        frontier, key=lambda row: row.future_id,
    )))
    temporary = {
        "schema": "plan19_exact_port_atlas_v1", "scope": scope,
        "frontier_count": len(frontier), "frontier_sha256": frontier_sha,
        "incidence_count": len(all_incidence_ids),
        "incidence_sha256": stable_digest(sorted(all_incidence_ids)),
        "port_types": [row.to_data()
                       for row in sorted(types, key=lambda row: row.port_type_id)],
        "complete": complete,
    }
    return ExactPortAtlas(
        scope, len(frontier), frontier_sha,
        tuple(sorted(all_incidence_ids)),
        tuple(sorted(types, key=lambda row: row.port_type_id)), complete,
        stable_digest(temporary),
    )


def _proposal_order(
    frontier: Sequence[RetainedState], relations: Sequence[object],
    source_depth: int,
) -> tuple[tuple[RelationProposal, ...], Mapping[str, tuple[RetainedState, object]]]:
    by_term, _ = _relation_index(relations)
    payload = {}
    buckets: dict[tuple[object, ...], list[RelationProposal]] = defaultdict(list)
    for retained in frontier:
        state = retained.state
        live = {getattr(row, "term_key"): row for row in _state_terms(state)}
        candidates = {
            getattr(relation, "directed_id"): relation
            for key in live for relation in by_term.get(key, ())
        }
        for relation in sorted(candidates.values(),
                               key=lambda row: getattr(row, "directed_id")):
            required = tuple(getattr(relation, "required_terms"))
            required_keys = tuple(getattr(row, "term_key") for row in required)
            matched = tuple(sorted(
                (key, tuple(getattr(live[key], "owners")))
                for key in required_keys if key in live
            ))
            source_class = "full" if len(matched) == len(required) else "partial"
            identity_payload = {
                "schema": "plan19_affected_relation_proposal_v1",
                "source_future": retained.future_id,
                "raw_core": _core_id(state),
                "source_depth": source_depth,
                "result_depth": source_depth + 1,
                "relation": getattr(relation, "directed_id"),
                "matched_owners": [[_term_data(key), list(owners)]
                                   for key, owners in matched],
                "required_count": len(required),
                "source_class": source_class,
            }
            proposal = RelationProposal(
                retained.future_id, _state_id(state), _core_id(state),
                source_depth, source_depth + 1,
                getattr(relation, "directed_id"), matched, len(required),
                source_class, min(retained.lift_tiers),
                retained.interaction_kinds, _defect_key(state),
                _state_weight(state), stable_digest(identity_payload),
            )
            _require(proposal.proposal_id not in payload,
                     "affected relation proposal identity collision")
            payload[proposal.proposal_id] = (retained, relation)
            bucket = (
                proposal.lift_tier, proposal.interaction_kinds,
                proposal.raw_core_id, source_depth,
                proposal.defect_bucket, proposal.source_weight,
            )
            buckets[bucket].append(proposal)
    return _fair_interleave(buckets), payload


def _child_retained(
    parent: RetainedState, result: object, proposal: RelationProposal,
) -> RetainedState:
    _require(_state_depth(result) == proposal.result_depth,
             "accepted relation did not advance exactly one frozen level")
    return RetainedState(
        result, proposal.result_depth, parent.entrance_ids,
        parent.interaction_kinds, parent.lift_tiers,
        tuple(sorted(set(parent.action_ids)
                     | set(getattr(result, "action_ids", ())))),
        parent.provenance_ids,
        tuple(sorted(set(parent.producer_proposal_ids)
                     | {proposal.proposal_id})),
    )


def _cursor(
    *, source_depth: int, frontier_sha256: str,
    states: Mapping[str, RetainedState], order: Sequence[RelationProposal],
    next_index: int, attempts: int, outcome: str, stop_reason: str,
    maximum_attempts: int, maximum_states: int, maximum_weight: int,
    maximum_depth: int,
) -> Plan19Cursor:
    _require(next_index < len(order), "cursor has no first unvisited proposal")
    return Plan19Cursor(
        "inclusive_first_unvisited_zero_based", "affected_relation_closure",
        source_depth, frontier_sha256, _retained_digest(states.values()),
        stable_digest([row.proposal_id for row in order]), outcome,
        next_index, attempts, order[next_index].to_data(), stop_reason,
        maximum_attempts, maximum_states, maximum_weight,
        maximum_depth,
        len(states),
        tuple(sorted(states))[-16:],
    )


def _route_coefficients(
    retained: Sequence[RetainedState], *, enabled: bool,
) -> tuple[tuple[object, ...], tuple[object, ...]]:
    if not enabled:
        return (), ()
    from u3_plan18_coefficients import (
        coefficient_request, nonlinear_fiber_handoff,
    )
    from u3_plan19_context import coefficient_discovery

    requests = []
    handoffs = []
    for row in retained:
        state = row.state
        v, u0, u1 = _defect_key(state)
        if v or _state_weight(state) > 23:
            continue
        discovery = coefficient_discovery(state)  # type: ignore[arg-type]
        if not u0 and not u1:
            requests.append(coefficient_request(discovery))
        else:
            handoffs.append(nonlinear_fiber_handoff(discovery))
    return (
        tuple(sorted(requests, key=lambda row: getattr(row, "request_id"))),
        tuple(sorted(handoffs, key=lambda row: getattr(row, "handoff_id"))),
    )


def _run_affected_shell(
    entrances: Sequence[SearchEntrance], relations: Sequence[object], *,
    maximum_attempts: int = MAX_RELATION_ATTEMPTS,
    maximum_states: int = MAX_RETAINED_STATES,
    maximum_depth: int = MAX_TOTAL_RELATION_DEPTH,
    maximum_weight: int = MAX_TRANSIENT_WEIGHT,
    cursor: Plan19Cursor | None = None,
    apply_relation: ApplyRelation = _default_apply,
    merge_states: MergeStates = _default_merge,
    expected_relation_count: int | None = EXPECTED_RELATION_COUNT,
    route_coefficients: bool = True,
) -> AffectedShellCampaign:
    """Run/replay a cumulative exact prefix of the affected relation shell."""

    entrances = tuple(sorted(tuple(entrances),
                             key=lambda row: getattr(row, "entrance_id", "")))
    relations = tuple(sorted(relations, key=lambda row: getattr(row, "directed_id")))
    _require(
        entrances and all(type(row) is SearchEntrance for row in entrances)
        and len({row.entrance_id for row in entrances}) == len(entrances)
        and type(maximum_attempts) is int
        and 0 <= maximum_attempts <= MAX_RELATION_ATTEMPTS
        and type(maximum_states) is int
        and 0 <= maximum_states <= MAX_RETAINED_STATES
        and type(maximum_depth) is int
        and 2 <= maximum_depth <= MAX_TOTAL_RELATION_DEPTH
        and type(maximum_weight) is int
        and 0 <= maximum_weight <= MAX_TRANSIENT_WEIGHT
        and (expected_relation_count is None
             or len(relations) == expected_relation_count),
        "affected-shell input or cap exceeds the frozen scope",
    )
    if cursor is not None:
        _require(type(cursor) is Plan19Cursor,
                 "resume cursor has the wrong concrete type")
        cursor.validate()
        _require(
            cursor.maximum_depth == maximum_depth
            and cursor.maximum_weight == maximum_weight
            and maximum_attempts >= cursor.cumulative_attempt_count
            and maximum_states >= cursor.checkpoint_state_count,
            "resume cap/depth regresses behind its replayed checkpoint",
        )
    _relation_index(relations)
    states = _initial_states(entrances, merge_states)
    _require(len(states) <= maximum_states,
             "retained-state cap cannot omit mandatory raw entrances")
    initial_frontier = tuple(sorted(
        states.values(), key=lambda row: row.future_id,
    ))
    entrance_digest = stable_digest([
        row.to_data() for row in sorted(entrances, key=lambda value: value.entrance_id)
    ])
    attempts = 0
    summaries = []
    campaign_cursor = None
    entrance_improvements: list[tuple[str, str]] = []
    improvement_witnesses: list[ImprovementWitness] = []
    entrance_cancellation_pairs = 0
    entrance_cancellation_events = 0
    for entrance in entrances:
        entrance_cancellation_pairs += sum(
            row.cancellation_pair_count for row in entrance.attributions
        )
        entrance_cancellation_events += sum(
            bool(row.cancellation_pair_count) for row in entrance.attributions
        )
        result_signature = _defect_key(entrance.state) + (
            _state_weight(entrance.state),
        )
        improving_attributions = tuple(
            row for row in entrance.attributions
            if row.source_signature is not None
            and result_signature < row.source_signature
        )
        improving_kinds = {row.interaction_kind
                           for row in improving_attributions}
        if improving_kinds:
            classification = (
                "coupled" if improving_kinds == {"coupled"}
                else "cross" if improving_kinds == {"cross"}
                else "mixed"
            )
            entrance_improvements.append((entrance.entrance_id, classification))
            hooked = tuple(row for row in improving_attributions
                           if row.source_hook is not None)
            if hooked:
                source_row = min(hooked, key=lambda row: row.attribution_id)
                assert source_row.source_hook is not None
                improvement_witnesses.append(_improvement_witness(
                    "initial_interaction", classification,
                    source_row.attribution_id, source_row.source_hook,
                    _state_hook(entrance.state),
                    source_row.cancellation_pair_count,
                ))
    descendant_improvements: list[tuple[str, str]] = []
    descendant_witness_inputs: list[
        tuple[str, str, ExactStateHook, ExactStateHook, int]
    ] = []
    descendant_cancellation_events = 0
    adjacency: dict[str, set[str]] = defaultdict(set)
    cursor_seen = cursor is None

    for source_depth in range(1, maximum_depth):
        frontier = tuple(sorted(
            (row for row in states.values()
             if row.minimum_depth == source_depth),
            key=lambda row: (
                min(row.lift_tiers), row.interaction_kinds,
                _core_id(row.state), _defect_key(row.state),
                _state_weight(row.state), row.future_id,
            ),
        ))
        frontier_sha = _frontier_digest(frontier)
        order, payload = _proposal_order(frontier, relations, source_depth)
        ordering = stable_digest([row.proposal_id for row in order])
        partial = sum(row.source_class == "partial" for row in order)
        full = len(order) - partial
        cartesian = len(frontier) * len(relations)
        absent = cartesian - len(order)
        _require(absent >= 0 and absent + partial + full == cartesian,
                 "Cartesian absent/partial/full partition is inconsistent")
        outcome = _outcome_seed(source_depth, frontier_sha)
        dispositions: Counter[str] = Counter()
        accepted = retained_new = merged_duplicate = 0
        cancellations = 0
        start = 0

        if cursor is not None and not cursor_seen:
            if source_depth < cursor.source_depth:
                replay_stop = len(order)
            elif source_depth == cursor.source_depth:
                _require(
                    cursor.frontier_sha256 == frontier_sha
                    and cursor.ordering_sha256 == ordering
                    and cursor.next_index < len(order)
                    and cursor.next_proposal == order[cursor.next_index].to_data()
                    and cursor.maximum_weight == maximum_weight,
                    "resume cursor frontier/order/depth/next proposal changed",
                )
                replay_stop = cursor.next_index
                cursor_seen = True
            else:
                raise Plan19SearchError("resume cursor depth was skipped")
        else:
            replay_stop = 0

        # Replay all earlier levels, or the literal current-level prefix.
        target_prefix = replay_stop
        index = 0
        while index < len(order):
            replaying = index < target_prefix
            if not replaying and cursor is not None and not cursor_seen:
                # Earlier cursor levels are replayed completely.
                replaying = True
            if not replaying:
                break
            proposal = order[index]
            parent, relation = payload[proposal.proposal_id]
            result = None
            if proposal.source_class == "partial":
                reason = "required_exact_source_partial"
            else:
                result, reason = apply_relation(
                    parent.state, relation,
                    dict(proposal.matched_owner_assignment),
                    proposal.proposal_id, maximum_weight,
                )
            if result is not None:
                child = _child_retained(parent, result, proposal)
                old = states.get(child.future_id)
                states[child.future_id] = child if old is None else (
                    _merge_retained(old, child, merge_states)
                )
                adjacency[parent.future_id].add(child.future_id)
                _propagate_ancestry(
                    states, adjacency, parent.future_id,
                )
                _propagate_ancestry(
                    states, adjacency, child.future_id,
                )
                accepted += 1
                if old is None:
                    retained_new += 1
                else:
                    merged_duplicate += 1
                cancellations += _step_cancellations(result)
                descendant_cancellation_events += bool(
                    _step_cancellations(result)
                )
                if (_defect_key(result) + (_state_weight(result),)
                        < _defect_key(parent.state)
                          + (_state_weight(parent.state),)):
                    descendant_improvements.append((
                        proposal.proposal_id, parent.future_id,
                    ))
                    descendant_witness_inputs.append((
                        proposal.proposal_id, parent.future_id,
                        _state_hook(parent.state), _state_hook(result),
                        _step_cancellations(result),
                    ))
                disposition = "retained" if old is None else "merged_duplicate"
            else:
                disposition = reason
            dispositions[disposition] += 1
            outcome = _outcome_add(outcome, {
                "proposal_id": proposal.proposal_id,
                "disposition": disposition,
                "result_future_id": (None if result is None
                                     else _state_future_id(result)),
                "cancellation_pairs": (0 if result is None
                                       else _step_cancellations(result)),
            })
            attempts += 1
            index += 1

        if cursor is not None and cursor_seen and source_depth == cursor.source_depth:
            _require(
                index == cursor.next_index
                and attempts == cursor.cumulative_attempt_count
                and outcome == cursor.processed_outcome_sha256
                and _retained_digest(states.values())
                == cursor.retained_state_sha256
                and len(states) == cursor.checkpoint_state_count
                and tuple(sorted(states))[-16:]
                == cursor.checkpoint_future_ids,
                "resume cursor outcome/state/checkpoint/cumulative prefix "
                "does not replay",
            )
            _require(
                len(states) <= maximum_states,
                "lower resume state cap is below the replayed population",
            )
            # A retained-state stop is meaningful only when the literal next
            # proposal would add a new future.  Attempt stops take priority at
            # equality and deliberately do not evaluate that proposal.
            if cursor.stop_reason == "retained_state_cap":
                next_row = order[index]
                next_parent, next_relation = payload[next_row.proposal_id]
                _require(
                    next_row.source_class == "full",
                    "retained-state cursor does not point at an applicable "
                    "full-source proposal",
                )
                next_result, _ = apply_relation(
                    next_parent.state, next_relation,
                    dict(next_row.matched_owner_assignment),
                    next_row.proposal_id, cursor.maximum_weight,
                )
                _require(
                    next_result is not None
                    and _state_future_id(next_result) not in states,
                    "retained-state cursor does not point at a new retained "
                    "future",
                )
            start = index
            cursor = None
        elif index == len(order):
            start = index
        else:
            start = 0

        # Extend this level until a cumulative cap or exact state cap.
        index = start
        while index < len(order):
            if attempts >= maximum_attempts:
                campaign_cursor = _cursor(
                    source_depth=source_depth, frontier_sha256=frontier_sha,
                    states=states, order=order, next_index=index,
                    attempts=attempts, outcome=outcome,
                    stop_reason="attempt_cap",
                    maximum_attempts=maximum_attempts,
                    maximum_states=maximum_states,
                    maximum_weight=maximum_weight,
                    maximum_depth=maximum_depth,
                )
                break
            proposal = order[index]
            parent, relation = payload[proposal.proposal_id]
            result = None
            if proposal.source_class == "partial":
                reason = "required_exact_source_partial"
            else:
                result, reason = apply_relation(
                    parent.state, relation,
                    dict(proposal.matched_owner_assignment),
                    proposal.proposal_id, maximum_weight,
                )
            child = None if result is None else _child_retained(
                parent, result, proposal,
            )
            old = None if child is None else states.get(child.future_id)
            if child is not None and old is None and len(states) >= maximum_states:
                campaign_cursor = _cursor(
                    source_depth=source_depth, frontier_sha256=frontier_sha,
                    states=states, order=order, next_index=index,
                    attempts=attempts, outcome=outcome,
                    stop_reason="retained_state_cap",
                    maximum_attempts=maximum_attempts,
                    maximum_states=maximum_states,
                    maximum_weight=maximum_weight,
                    maximum_depth=maximum_depth,
                )
                break
            if child is not None:
                states[child.future_id] = child if old is None else (
                    _merge_retained(old, child, merge_states)
                )
                adjacency[parent.future_id].add(child.future_id)
                _propagate_ancestry(
                    states, adjacency, parent.future_id,
                )
                _propagate_ancestry(
                    states, adjacency, child.future_id,
                )
                accepted += 1
                if old is None:
                    retained_new += 1
                else:
                    merged_duplicate += 1
                cancellations += _step_cancellations(result)
                descendant_cancellation_events += bool(
                    _step_cancellations(result)
                )
                if (_defect_key(result) + (_state_weight(result),)
                        < _defect_key(parent.state)
                          + (_state_weight(parent.state),)):
                    descendant_improvements.append((
                        proposal.proposal_id, parent.future_id,
                    ))
                    descendant_witness_inputs.append((
                        proposal.proposal_id, parent.future_id,
                        _state_hook(parent.state), _state_hook(result),
                        _step_cancellations(result),
                    ))
                disposition = "retained" if old is None else "merged_duplicate"
            else:
                disposition = reason
            dispositions[disposition] += 1
            outcome = _outcome_add(outcome, {
                "proposal_id": proposal.proposal_id,
                "disposition": disposition,
                "result_future_id": (None if result is None
                                     else _state_future_id(result)),
                "cancellation_pairs": (0 if result is None
                                       else _step_cancellations(result)),
            })
            attempts += 1
            index += 1

        summaries.append(DepthSummary(
            source_depth, len(frontier), frontier_sha, cartesian, len(order),
            absent, partial, full, ordering, index, outcome, accepted,
            retained_new, merged_duplicate, tuple(sorted(dispositions.items())),
            cancellations, 2 * cancellations,
            index == len(order),
        ))
        if campaign_cursor is not None:
            break

    _require(cursor_seen, "resume cursor depth lies outside this campaign")
    ordered_states = tuple(sorted(states.values(), key=lambda row: row.future_id))
    requests, handoffs = _route_coefficients(
        ordered_states, enabled=route_coefficients,
    )
    descendant_classified = []
    for proposal_id, source_future_id in descendant_improvements:
        kinds = states[source_future_id].interaction_kinds
        classification = (
            "coupled" if kinds == ("coupled",)
            else "cross" if kinds == ("cross",)
            else "mixed"
        )
        descendant_classified.append((proposal_id, classification))
    for proposal_id, source_future_id, source_hook, result_hook, pairs \
            in descendant_witness_inputs:
        kinds = states[source_future_id].interaction_kinds
        classification = (
            "coupled" if kinds == ("coupled",)
            else "cross" if kinds == ("cross",)
            else "mixed"
        )
        improvement_witnesses.append(_improvement_witness(
            "descendant", classification, proposal_id, source_hook,
            result_hook, pairs,
        ))
    improvements = entrance_improvements + descendant_classified
    coupled_improvements = sum(kind == "coupled" for _, kind in improvements)
    cross_improvements = sum(kind == "cross" for _, kind in improvements)
    mixed_improvements = sum(kind == "mixed" for _, kind in improvements)
    other_improvements = cross_improvements + mixed_improvements
    descendant_cancellation_pairs = sum(
        row.inverse_cancellation_pair_count for row in summaries
    )
    shell_complete = (
        campaign_cursor is None and len(summaries) == maximum_depth - 1
        and all(row.complete for row in summaries)
    )
    depth_one_ports = _build_port_atlas(
        initial_frontier, relations, scope="depth_one", complete=True,
    )
    terminal_frontier = tuple(
        row for row in ordered_states if row.minimum_depth == maximum_depth
    )
    terminal_ports = _build_port_atlas(
        terminal_frontier, relations, scope="terminal",
        complete=shell_complete,
    )
    first_witness = improvement_witnesses[0] if improvement_witnesses else None
    best_witness = min(
        improvement_witnesses,
        key=lambda row: (
            row.result.defect_signature, row.source.defect_signature,
            row.witness_id,
        ),
    ) if improvement_witnesses else None
    return AffectedShellCampaign(
        tuple(sorted(entrances, key=lambda row: row.entrance_id)),
        len(entrances), len(_initial_states(entrances, merge_states)),
        entrance_digest, len(relations), maximum_depth, maximum_attempts,
        maximum_states, maximum_weight, attempts, ordered_states,
        tuple(summaries), depth_one_ports, terminal_ports,
        tuple(sorted(Counter(
            _defect_key(row.state) for row in ordered_states
        ).items())), tuple(sorted(Counter(
            _state_weight(row.state) for row in ordered_states
        ).items())), tuple(sorted(Counter(
            int(getattr(row.state, "peak_weight")) for row in ordered_states
        ).items())), len({row[0] for row in improvements}),
        len({row[0] for row in entrance_improvements}),
        len({row[0] for row in descendant_classified}),
        coupled_improvements, cross_improvements, mixed_improvements,
        other_improvements,
        None if not improvements else improvements[0][0],
        first_witness, best_witness,
        entrance_cancellation_pairs + descendant_cancellation_pairs,
        entrance_cancellation_events + descendant_cancellation_events,
        requests, handoffs,
        campaign_cursor,
    )


def compile_affected_shell(
    entrances: Sequence[SearchEntrance], *,
    maximum_attempts: int = MAX_RELATION_ATTEMPTS,
    maximum_states: int = MAX_RETAINED_STATES,
    maximum_depth: int = MAX_TOTAL_RELATION_DEPTH,
    maximum_weight: int = MAX_TRANSIENT_WEIGHT,
    cursor: Plan19Cursor | None = None,
) -> AffectedShellCampaign:
    """Run the real 516-row shell from canonical raw interaction entrances."""

    from u3_plan18_terminals import compile_terminal_atlas
    relations = compile_terminal_atlas().directed_relations
    return _run_affected_shell(
        entrances, relations, maximum_attempts=maximum_attempts,
        maximum_states=maximum_states, maximum_depth=maximum_depth,
        maximum_weight=maximum_weight, cursor=cursor,
    )


def bind_coordinate_entrances(
    states: Iterable[object] | object, foundation: object | None = None,
) -> tuple[SearchEntrance, ...]:
    """Bind raw coordinate certificates without making ancestry semantic.

    Cross states carry their demand ID.  Coupled states carry the teacher
    application ID, so the finite foundation supplies that application's old
    missing-route tier.  The exact raw state/core still distinguishes its
    placement and the entrance ID binds the whole certificate.
    """

    if foundation is None:
        from u3_plan19_demands import compile_context_demands
        foundation = compile_context_demands()
    cross_tier = {
        row.demand_id: row.lift_cost
        for row in getattr(foundation, "cross_demands")
    }
    coupled_tier: dict[str, int] = {}
    for row in getattr(foundation, "coupled_demands"):
        value = len(row.missing_terminal_ids)
        old = coupled_tier.setdefault(row.application_id, value)
        _require(old == value,
                 "one coupled teacher has inconsistent context-lift cost")
    if hasattr(states, "raw_entrances"):
        raw_states = tuple(getattr(states, "raw_entrances"))
        # Preserve the separate source certificate for attribution before the
        # context campaign merges coincident cross/coupled raw futures.
        source_certificates = tuple(getattr(states, "cross_images")) \
            + tuple(getattr(states, "coupled_states"))
    else:
        raw_states = tuple(states)  # type: ignore[arg-type]
        source_certificates = raw_states

    by_future: dict[str, dict[str, EntranceAttribution]] = defaultdict(dict)
    for certificate in source_certificates:
        demands = tuple(getattr(certificate, "demand_ids", ()))
        teachers = tuple(getattr(certificate, "teacher_ids", ()))
        _require(demands or teachers,
                 "source certificate names no prescribed interaction")
        for interaction_id in demands:
            _require(interaction_id in cross_tier,
                     "raw cross entrance is outside the frozen demand fixture")
            attribution = EntranceAttribution.bind(
                certificate, interaction_id, "cross", cross_tier[interaction_id],
            )
            by_future[_state_future_id(certificate)][
                attribution.attribution_id
            ] = attribution
        for interaction_id in teachers:
            _require(interaction_id in coupled_tier,
                     "raw coupled entrance is outside the frozen teacher fixture")
            attribution = EntranceAttribution.bind(
                certificate, interaction_id, "coupled",
                coupled_tier[interaction_id],
            )
            by_future[_state_future_id(certificate)][
                attribution.attribution_id
            ] = attribution

    output = []
    for state in raw_states:
        demands = tuple(getattr(state, "demand_ids", ()))
        teachers = tuple(getattr(state, "teacher_ids", ()))
        _require(
            _state_depth(state) == 1 and bool(demands or teachers),
            "raw coordinate entrance does not name prescribed interactions",
        )
        attributions = tuple(sorted(
            by_future.get(_state_future_id(state), {}).values(),
            key=lambda row: row.attribution_id,
        ))
        _require(
            attributions
            and set(demands) <= {row.interaction_id for row in attributions
                                 if row.interaction_kind == "cross"}
            and set(teachers) <= {row.interaction_id for row in attributions
                                  if row.interaction_kind == "coupled"},
            "canonical raw entrance lost a source-certificate attribution",
        )
        output.append(SearchEntrance.bind_many(
            state, attributions, provenance_ids=demands + teachers,
        ))
    result = tuple(sorted(output, key=lambda row: row.entrance_id))
    _require(len({row.entrance_id for row in result}) == len(result),
             "raw coordinate entrance certificate was duplicated")
    return result


def regenerate_affected_shell_summary(
    entrances: Sequence[SearchEntrance], *,
    maximum_attempts: int = MAX_RELATION_ATTEMPTS,
    maximum_states: int = MAX_RETAINED_STATES,
    maximum_depth: int = MAX_TOTAL_RELATION_DEPTH,
    maximum_weight: int = MAX_TRANSIENT_WEIGHT,
    cursor: Plan19Cursor | None = None,
) -> dict[str, object]:
    """Replay the deterministic schedule and return no producer booleans."""

    campaign = compile_affected_shell(
        entrances, maximum_attempts=maximum_attempts,
        maximum_states=maximum_states, maximum_depth=maximum_depth,
        maximum_weight=maximum_weight, cursor=cursor,
    )
    return campaign.to_data(include_states=True)


__all__ = [
    "AffectedShellCampaign", "DepthSummary", "EntranceAttribution",
    "ExactPortAtlas", "ExactStateHook", "EXPECTED_RELATION_COUNT",
    "ImprovementWitness",
    "MAX_RELATION_ATTEMPTS", "MAX_RETAINED_STATES",
    "MAX_TOTAL_RELATION_DEPTH", "MAX_TRANSIENT_WEIGHT", "Plan19Cursor",
    "Plan19SearchError", "PortTypeRecord", "RelationProposal", "RetainedState",
    "SearchEntrance", "compile_affected_shell",
    "bind_coordinate_entrances", "regenerate_affected_shell_summary",
]
