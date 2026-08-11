"""Lean, digest-bound Plan-7 proof records and the Phase-0 declarations.

The records in this module are deliberately small envelopes.  Later phases
may put richer typed payloads inside them, but cannot omit the mathematical
mode/scope or the artifacts that determine replay.  Resource limits delimit
work; they never become part of a mathematical search domain.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from math import factorial
from typing import Mapping

from u3_branch import (
    branch_compiler_digest,
    candidate_domain_digest,
    search_dictionary_digest,
    stable_digest,
    tight_q_goal_zero_branch,
)
from u3_completion import BoundedSearchOutcome, SearchCursor, bounded_q_goal_zero_search


PLAN7_RECORD_SCHEMA_VERSION = 1
PLAN6_BASELINE_SCHEMA_VERSION = 1
RESOURCE_ENVELOPE_SCHEMA_VERSION = 1
SCIENTIFIC_DOMAIN_SCHEMA_VERSION = 1

PLAN7_RECORD_KINDS = (
    "goal_pair_matching_orbit",
    "concrete_seed_tuple_orbit",
    "active_typed_candidate_domain",
    "propagated_partial_state",
    "projected_sign_state",
    "charged_dependency",
    "deterministic_residual_decoder_interval",
    "move_descent_state",
    "move_descent_parent_edge",
    "completed_search_work_unit",
    "candidate_certificate",
    "exclusion_certificate",
)

BASELINE_NODE_COUNT = 100_000
BASELINE_PRUNING_COUNTS = {
    "clean_multiplicity_overflow": 0,
    "empty_active_domain": 0,
    "residual_hamming_lower_bound": 93_764,
    "sign_inconsistency": 0,
    "terminal_syndrome_mismatch": 0,
}
BASELINE_END_CURSOR_DATA = {
    "schema_version": 1,
    "kind": "u3_q_goal_zero_dfs_cursor",
    "branch_id": "u3-q0-w23-z0-u19-s4-clean-complete-6a0556aea51ad4ff",
    "candidate_domain_sha256": (
        "ef2e51929053467a10191e118ce89e497e7a124dcdeeaf728de02d697b1849f8"
    ),
    "path": [
        0, 46, 92, 2160, 2206, 2252, 4320, 4366, 4412, 6078, 6124, 6170,
        8238, 8284, 8330, 10398, 10444, 10490, 12597, 29573, 90567,
    ],
    "next_choices": [
        1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
        17, 124, 22, 16,
    ],
    "semantics": (
        "deterministic depth-first stack; all earlier branches were visited or "
        "soundly pruned in the recorded mode"
    ),
    "cursor_id": "372c12f8357e5307c4500241bd9b5afd0868ba17bbf66c3e80e7a1a9228583c2",
}
BASELINE_DICTIONARY_SHA256 = (
    "668fac92ddfc480a827f6e6cd75e1e435f8f2f4122fbfdedfc9bdaebc9c8ca9f"
)
BASELINE_COMPILER_SHA256 = (
    "94e6ed4c39af510225c27f94f9a7db41e2cadb5aac9cd5be229c6c6feb9a5e7b"
)


class Plan7RecordError(ValueError):
    """A Phase-0 declaration, proof record, or replay binding is invalid."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan7RecordError(message)


def _is_sha256(value: object) -> bool:
    return (
        type(value) is str
        and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _json_shaped(value: object) -> bool:
    if value is None or type(value) in (str, int, bool):
        return True
    if type(value) in (tuple, list):
        return all(_json_shaped(item) for item in value)
    if type(value) is dict:
        return all(type(key) is str and _json_shaped(item)
                   for key, item in value.items())
    return False


@dataclass(frozen=True, slots=True)
class ArtifactBindings:
    """Digests that make a Plan-7 state or proof independently replayable."""

    dictionary_sha256: str
    compiler_sha256: str
    target_action_sha256: str
    active_domain_sha256: str
    closure_sha256: str
    ordering_sha256: str
    decoder_sha256: str
    projected_sign_sha256: str
    move_catalog_sha256: str
    search_configuration_sha256: str

    def __post_init__(self) -> None:
        _require(all(_is_sha256(value) for value in self.to_data().values()),
                 "every artifact binding must be a lowercase SHA-256 digest")

    def to_data(self) -> dict[str, str]:
        return {
            "dictionary_sha256": self.dictionary_sha256,
            "compiler_sha256": self.compiler_sha256,
            "target_action_sha256": self.target_action_sha256,
            "active_domain_sha256": self.active_domain_sha256,
            "closure_sha256": self.closure_sha256,
            "ordering_sha256": self.ordering_sha256,
            "decoder_sha256": self.decoder_sha256,
            "projected_sign_sha256": self.projected_sign_sha256,
            "move_catalog_sha256": self.move_catalog_sha256,
            "search_configuration_sha256": self.search_configuration_sha256,
        }


@lru_cache(maxsize=1)
def target_action_digest() -> str:
    """Bind records to the exact ordered order-1,296 target action."""

    from u3_symmetry import symmetry_group

    return stable_digest({
        "kind": "u3_verified_target_action",
        "schema_version": 1,
        "elements": [{
            "value_permutations": [list(row) for row in element.value_permutations],
            "color_permutation": list(element.color_permutation),
        } for element in symmetry_group()],
        "scope": "implemented_target_preserving_action_not_full_chart_claim",
    })


def closure_contract_digest(active_domain_sha256: str) -> str:
    _require(_is_sha256(active_domain_sha256), "closure domain digest is malformed")
    return stable_digest({
        "kind": "u3_active_domain_closure_contract",
        "schema_version": 1,
        "active_domain_sha256": active_domain_sha256,
        "closure_test": "cell_touching_bitset_intersect_active_domain_is_empty",
        "multiplicity_two_alone_is_not_closure": True,
    })


def decoder_contract_digest() -> str:
    return stable_digest({
        "kind": "u3_residual_decoder_contract",
        "schema_version": 1,
        "current_backend": "ranked_lexicographic_subset_control",
        "interval": "half_open_ordinal_interval",
        "first_unvisited_ordinal_required": True,
        "returned_hits_independently_rexor": True,
    })


def projected_sign_contract_digest() -> str:
    return stable_digest({
        "kind": "u3_projected_sign_contract",
        "schema_version": 1,
        "terminal_backend": "signed_incidence_exact_occurrence_solver",
        "partial_projection": "not_enabled_in_phase_0",
        "charged_dependency_requires_independent_replay": True,
    })


def current_artifact_bindings(
    *, active_domain_sha256: str, ordering: Mapping[str, object],
    configuration: Mapping[str, object],
) -> ArtifactBindings:
    """Build all bindings without pretending an inactive Phase-0 rule fired."""

    _require(_is_sha256(active_domain_sha256), "active-domain digest is malformed")
    _require(_json_shaped(dict(ordering)) and _json_shaped(dict(configuration)),
             "ordering and configuration bindings must be JSON-shaped")
    from u3_moves import EMBEDDED_CATALOG_SHA256

    return ArtifactBindings(
        search_dictionary_digest(),
        branch_compiler_digest(),
        target_action_digest(),
        active_domain_sha256,
        closure_contract_digest(active_domain_sha256),
        stable_digest({"kind": "u3_ordering_policy", **dict(ordering)}),
        decoder_contract_digest(),
        projected_sign_contract_digest(),
        EMBEDDED_CATALOG_SHA256,
        stable_digest({"kind": "u3_search_configuration", **dict(configuration)}),
    )


@dataclass(frozen=True, slots=True)
class RejectionProof:
    """One typed rejecting reason with its exact proof scope and evidence."""

    reason: str
    proof_scope: str
    evidence: Mapping[str, object]

    def __post_init__(self) -> None:
        _require(type(self.reason) is str and self.reason,
                 "rejection reason must be named")
        _require(type(self.proof_scope) is str and self.proof_scope,
                 "rejection proof scope must be named")
        _require(type(self.evidence) is dict and _json_shaped(dict(self.evidence)),
                 "rejection evidence must be a JSON-shaped dictionary")

    def to_data(self) -> dict[str, object]:
        return {
            "reason": self.reason,
            "proof_scope": self.proof_scope,
            "evidence": dict(self.evidence),
        }


@dataclass(frozen=True, slots=True)
class WorkInterval:
    """Root/suffix semantics shared by DFS, decoder, and later work units."""

    root_key: str
    start_key: str
    first_unvisited_key: str | None
    starts_at_root: bool
    completed_remaining_suffix: bool
    completed_root_interval: bool

    def __post_init__(self) -> None:
        _require(all(type(value) is str and value
                     for value in (self.root_key, self.start_key)),
                 "work interval keys must be nonempty")
        _require(self.first_unvisited_key is None
                 or (type(self.first_unvisited_key) is str
                     and self.first_unvisited_key),
                 "first-unvisited key is malformed")
        _require(type(self.starts_at_root) is bool
                 and type(self.completed_remaining_suffix) is bool
                 and type(self.completed_root_interval) is bool,
                 "work interval completion flags must be exact booleans")
        _require(self.completed_root_interval
                 == (self.starts_at_root and self.completed_remaining_suffix),
                 "a resumed suffix cannot be reported as a completed root interval")
        _require((self.first_unvisited_key is None)
                 == self.completed_remaining_suffix,
                 "completion and first-unvisited key disagree")

    @classmethod
    def from_search_outcome(cls, outcome: BoundedSearchOutcome) -> "WorkInterval":
        _require(type(outcome) is BoundedSearchOutcome,
                 "DFS work interval requires a bounded search outcome")
        root = stable_digest({
            "branch_id": outcome.branch.branch_id,
            "candidate_domain_sha256": outcome.domain["candidate_domain_sha256"],
            "cursor": "root",
        })
        start = outcome.start_cursor.cursor_id
        end = None if outcome.end_cursor is None else outcome.end_cursor.cursor_id
        return cls(
            root, start, end, outcome.starts_at_root, outcome.completed,
            outcome.completed_declared_branch_and_domain,
        )

    def to_data(self) -> dict[str, object]:
        return {
            "root_key": self.root_key,
            "start_key": self.start_key,
            "first_unvisited_key": self.first_unvisited_key,
            "starts_at_root": self.starts_at_root,
            "completed_remaining_suffix": self.completed_remaining_suffix,
            "completed_root_interval": self.completed_root_interval,
        }


@dataclass(frozen=True, slots=True)
class Plan7ProofRecord:
    """Versioned envelope for each proof/work object named by Plan 7 section 4."""

    kind: str
    mode: str
    target: str
    proof_scope: str
    bindings: ArtifactBindings
    payload: Mapping[str, object]
    rejection: RejectionProof | None = None
    schema_version: int = PLAN7_RECORD_SCHEMA_VERSION

    def __post_init__(self) -> None:
        _require(self.schema_version == PLAN7_RECORD_SCHEMA_VERSION,
                 "Plan-7 proof-record schema version changed")
        _require(self.kind in PLAN7_RECORD_KINDS, "unknown Plan-7 proof-record kind")
        _require(self.mode in ("clean-signable", "clean-complete", "gf2-complete",
                               "move-descent"),
                 "unknown Plan-7 proof-record mode")
        _require(self.target in ("phi", "complement"), "unknown Plan-7 target")
        _require(type(self.proof_scope) is str and self.proof_scope,
                 "proof-record scope must be named")
        _require(type(self.bindings) is ArtifactBindings,
                 "proof record omitted artifact bindings")
        _require(type(self.payload) is dict and _json_shaped(dict(self.payload)),
                 "proof-record payload must be a JSON-shaped dictionary")
        _require(self.rejection is None or type(self.rejection) is RejectionProof,
                 "proof-record rejection is malformed")

    def _payload(self) -> dict[str, object]:
        return {
            "schema_version": self.schema_version,
            "kind": self.kind,
            "mode": self.mode,
            "target": self.target,
            "proof_scope": self.proof_scope,
            "bindings": self.bindings.to_data(),
            "payload": dict(self.payload),
            "rejection": None if self.rejection is None else self.rejection.to_data(),
        }

    @property
    def record_id(self) -> str:
        return stable_digest(self._payload())

    def to_data(self) -> dict[str, object]:
        data = self._payload()
        data["record_id"] = self.record_id
        return data


def _complete_graph_matching_count(vertices: int, edges: int) -> int:
    return (
        factorial(vertices)
        // (factorial(vertices - 2 * edges) * (2 ** edges) * factorial(edges))
    )


@lru_cache(maxsize=1)
def raw_tight_seed_tuple_count() -> int:
    """Independently count raw concrete four-seed tuples in the tight row.

    Every goal pair has one concrete seed except the 81 Hamming-distance-one
    pairs, which have nine.  Expanding ``9 = 1 + 8`` reduces the weighted
    matching count to the first five matching numbers of the 3x3x3 Hamming
    graph.  This avoids materializing 233,107,875 raw matchings.
    """

    coordinates = tuple((value // 9, (value // 3) % 3, value % 3)
                        for value in range(27))
    special_edges = tuple(
        (left, right) for left in range(27) for right in range(left + 1, 27)
        if sum(a != b for a, b in zip(coordinates[left], coordinates[right])) == 1
    )
    _require(len(special_edges) == 81, "nine-way seed-pair family changed")
    # Tie the short weighted calculation back to the compiled dictionary.  It
    # is not enough for the abstract Hamming graph to have the expected shape
    # if the concrete two-goal seed fibers have drifted.
    from u3_compiler import seed_pair_index
    from u3_symmetry import goal_cells

    goal_ordinal = {cell: ordinal for ordinal, cell in enumerate(goal_cells())}
    pair_index = seed_pair_index()
    _require(len(pair_index) == _complete_graph_matching_count(27, 1),
             "compiled two-goal seed graph is not complete")
    actual_special_edges = tuple(sorted(
        tuple(sorted(goal_ordinal[cell] for cell in pair))
        for pair, candidates in pair_index.items() if len(candidates) == 9
    ))
    _require(actual_special_edges == special_edges
             and all(len(candidates) in (1, 9) for candidates in pair_index.values()),
             "compiled concrete seed fibers differ from the weighted matching model")
    states: list[dict[int, int]] = [{0: 1}] + [{} for _ in range(4)]
    for left, right in special_edges:
        edge_mask = (1 << left) | (1 << right)
        for size in range(4, 0, -1):
            for used, count in tuple(states[size - 1].items()):
                if not used & edge_mask:
                    target = used | edge_mask
                    states[size][target] = states[size].get(target, 0) + count
    special_matching_counts = tuple(sum(layer.values()) for layer in states)
    _require(special_matching_counts == (1, 81, 2_835, 56_403, 706_239),
             "Hamming-graph seed matching numbers changed")
    return sum(
        (8 ** special_count)
        * special_matching_counts[special_count]
        * _complete_graph_matching_count(27 - 2 * special_count, 4 - special_count)
        for special_count in range(5)
    )


def resource_envelope() -> dict[str, object]:
    """The pre-pilot production planning ceiling; it asserts no allocation."""

    data = {
        "schema_version": RESOURCE_ENVELOPE_SCHEMA_VERSION,
        "kind": "plan7_frozen_production_resource_envelope",
        "frozen_revision": "plan-7-phase-0-v1",
        "maximum_wall_clock_seconds": 1_209_600,
        "maximum_aggregate_cpu_hours": 10_000,
        "maximum_parallel_workers": 64,
        "maximum_peak_rss_bytes_per_worker": 17_179_869_184,
        "maximum_persistent_bytes": 1_099_511_627_776,
        "maximum_atomic_work_unit_seconds": 21_600,
        "planning_ceiling_not_resource_allocation": True,
        "limits_end_an_interval_and_do_not_define_its_domain": True,
        "production_search_allowed_in_phase_0": False,
    }
    data["envelope_id"] = stable_digest(data)
    return data


def scientific_domain() -> dict[str, object]:
    """Minimum domain whose exclusion would count as a Plan-7 result."""

    raw_matchings = _complete_graph_matching_count(27, 4)
    raw_tuples = raw_tight_seed_tuple_count()
    _require(raw_matchings == 233_107_875 and raw_tuples == 15_731_678_979,
             "tight-row raw coverage count changed")
    data = {
        "schema_version": SCIENTIFIC_DOMAIN_SCHEMA_VERSION,
        "kind": "plan7_minimum_scientifically_significant_exclusion_domain",
        "target": "phi",
        "mode": "clean-signable",
        "branch": {"weight": 23, "q_goal": 0, "z": 0, "u": 19, "s": 4},
        "minimum_domain": "entire_clean_z0_weight23_stratum",
        "raw_goal_pair_matching_count": raw_matchings,
        "raw_concrete_four_seed_tuple_count": raw_tuples,
        "coverage_required": (
            "all raw matchings, all concrete seed choices, and every bound "
            "deterministic completion interval"
        ),
        "one_matching_or_seed_tuple_is_only_an_integration_unit": True,
        "other_allowed_domain": (
            "a separately frozen theorem-relevant invariant family with exact raw coverage"
        ),
    }
    data["domain_id"] = stable_digest(data)
    return data


def baseline_fixture() -> dict[str, object]:
    """Return the exact measured Plan-6 prefix, including its whole cursor."""

    # Reconstructing through the typed cursor both rechecks the stored digest
    # and returns fresh path/choice lists.  A caller mutating a manifest must
    # not be able to mutate the module-level frozen baseline for later replays.
    cursor_data = SearchCursor.from_data(BASELINE_END_CURSOR_DATA).to_data()
    data = {
        "schema_version": PLAN6_BASELINE_SCHEMA_VERSION,
        "kind": "plan6_exact_100000_node_baseline",
        "target": "phi",
        "mode": "clean-complete",
        "branch": {"weight": 23, "q_goal": 0, "z": 0, "u": 19, "s": 4},
        "candidate_domain": "full_u3_dictionary",
        "nodes_visited": BASELINE_NODE_COUNT,
        "terminal_candidates_checked": 0,
        "hits": [],
        "pruning_counts": dict(BASELINE_PRUNING_COUNTS),
        "stop_reason": "work_bound_reached",
        "start_cursor": "root",
        "first_unvisited_cursor": cursor_data,
        "dictionary_sha256": BASELINE_DICTIONARY_SHA256,
        "branch_compiler_sha256": BASELINE_COMPILER_SHA256,
        "claim_scope": "bounded_dictionary_order_control_only",
        "branch_or_weight_exclusion_claimed": False,
    }
    data["fixture_id"] = stable_digest(data)
    return data


def _assert_baseline_outcome(outcome: BoundedSearchOutcome) -> None:
    _require(type(outcome) is BoundedSearchOutcome,
             "baseline replay returned the wrong outcome type")
    _require(outcome.nodes_visited == BASELINE_NODE_COUNT
             and outcome.terminal_candidates_checked == 0
             and outcome.hits == ()
             and dict(outcome.pruning_counts) == BASELINE_PRUNING_COUNTS
             and outcome.stop_reason == "work_bound_reached",
             "Plan-6 baseline counters changed")
    _require(outcome.starts_at_root and not outcome.completed
             and not outcome.completed_declared_branch_and_domain,
             "Plan-6 bounded prefix acquired invalid completion scope")
    _require(outcome.end_cursor is not None
             and outcome.end_cursor.to_data() == BASELINE_END_CURSOR_DATA,
             "Plan-6 exact first-unvisited cursor changed")
    _require(outcome.domain["dictionary_sha256"] == BASELINE_DICTIONARY_SHA256
             and outcome.domain["branch_compiler_sha256"] == BASELINE_COMPILER_SHA256,
             "Plan-6 replay artifact binding changed")


def verify_plan6_baseline(*, full_replay: bool = False) -> dict[str, object]:
    """Verify the frozen cursor cheaply, or replay all 100,000 nodes exactly."""

    _require(search_dictionary_digest() == BASELINE_DICTIONARY_SHA256,
             "current dictionary differs from the frozen Plan-6 baseline")
    _require(branch_compiler_digest() == BASELINE_COMPILER_SHA256,
             "current branch compiler differs from the frozen Plan-6 baseline")
    cursor = SearchCursor.from_data(BASELINE_END_CURSOR_DATA)
    spec = tight_q_goal_zero_branch(weight=23, z=0, mode="clean-complete")
    # A zero-work resume reconstructs every frame and proves that the stored
    # first-unvisited edge remains meaningful under the current compiler.
    reconstructed = bounded_q_goal_zero_search(
        spec, max_nodes=0, max_hits=1, cursor=cursor,
    )
    _require(reconstructed.start_cursor == cursor
             and reconstructed.end_cursor == cursor
             and not reconstructed.starts_at_root,
             "frozen first-unvisited cursor does not reconstruct exactly")
    replayed = False
    if full_replay:
        outcome = bounded_q_goal_zero_search(
            spec, max_nodes=BASELINE_NODE_COUNT, max_hits=1,
        )
        _assert_baseline_outcome(outcome)
        replayed = True
    result = {
        "fixture": baseline_fixture(),
        "current_cursor_reconstructed": True,
        "full_100000_node_replay_performed": replayed,
        "exact_counters_and_cursor_reproduced": replayed,
        "root_interval_completed": False,
    }
    result["verification_id"] = stable_digest(result)
    return result


def phase0_manifest() -> dict[str, object]:
    data = {
        "schema_version": 1,
        "kind": "plan7_phase0_manifest",
        "baseline": baseline_fixture(),
        "resource_envelope": resource_envelope(),
        "scientific_domain": scientific_domain(),
        "record_kinds": list(PLAN7_RECORD_KINDS),
        "production_search_run": False,
    }
    data["manifest_id"] = stable_digest(data)
    return data


__all__ = [
    "ArtifactBindings", "BASELINE_END_CURSOR_DATA", "BASELINE_NODE_COUNT",
    "BASELINE_PRUNING_COUNTS", "PLAN7_RECORD_KINDS",
    "PLAN7_RECORD_SCHEMA_VERSION", "Plan7ProofRecord", "Plan7RecordError",
    "RejectionProof", "WorkInterval", "baseline_fixture",
    "closure_contract_digest", "current_artifact_bindings",
    "decoder_contract_digest", "phase0_manifest", "projected_sign_contract_digest",
    "raw_tight_seed_tuple_count", "resource_envelope", "scientific_domain",
    "target_action_digest", "verify_plan6_baseline",
]
